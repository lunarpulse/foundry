#define _GNU_SOURCE
#include <errno.h>
#include <fcntl.h>
#include <linux/audit.h>
#include <linux/sched.h>
#include <poll.h>
#include <signal.h>
#include <stdbool.h>
#include <stddef.h>
#include <stdint.h>
#include <sys/stat.h>
#include <sys/ptrace.h>
#include <sys/syscall.h>
#include <sys/wait.h>
#include <sys/utsname.h>
#include <time.h>
#include <unistd.h>

#define D3A_READER
#include "holder.c"

/* Native acquisition primitives. PIDs enter this set from the creation
 * return or from a classified fork notification of that same child. */
struct reader {
    pid_t helper;
    pid_t child;
    int helper_handle;
    int child_handle;
    bool seized;
    bool release_issued;
    bool disarmed;
};

struct stop {
    pid_t tid;
    int status;
    unsigned event;
    uint64_t stop_ns;
    struct clock_sample clock;
    long info_len;
    struct __ptrace_syscall_info info;
    unsigned long event_msg;
    bool have_msg;
};

/* design choice: v7:104,174,183-186. One serialized wait may be consumed
 * before its normal row is complete. Keep its native operands until append. */
static struct stop unframed_wait;
static bool have_unframed_wait;

const unsigned long reader_options =
    PTRACE_O_TRACESYSGOOD | PTRACE_O_TRACEFORK | PTRACE_O_TRACEVFORK |
    PTRACE_O_TRACECLONE | PTRACE_O_TRACEEXEC | PTRACE_O_TRACEEXIT | PTRACE_O_EXITKILL;

/* v7:26-28,114,129. No descriptor staging may intervene between the
 * entrance inventory and fork. Set up the three image ABI slots in the child. */
pid_t reader_create_helper(struct reader *r, const struct startup *self, int gate, int image, int program, struct interval *creation)
{
    if (r->helper || r->disarmed)
        return invalid(EALREADY);
    struct custody_cut pre = {0};
    if (creation_inventory(self,"reader",NULL,0,&pre) ||
        park_at_cut("pre_helper_create",&pre.inventory,NULL)) {
        r->disarmed = true;
        return -1;
    }
    if (take_clock(&creation->begin))
        return -1;
    pid_t child = result(K0(fork));
    if (!child) {
        char *const argv[] = {"b4-fixture-launcher",NULL};
        const int fds[] = {gate,image,program};
        int staged[3];
        /* design choice: v7:27. Private child staging starts at 10.
         * Setup and exec errors leave the prefix with exits 125 and 126. */
        for (int i = 0; i < 3; ++i) {
            staged[i] = result(K3(fcntl,fds[i],F_DUPFD_CLOEXEC,10));
            if (staged[i] < 0)
                finish(125);
        }
        if (K3(dup3,staged[0],3,0) < 0 || K3(dup3,staged[1],4,0) < 0 ||
            K3(dup3,staged[2],5,O_CLOEXEC) < 0 || K3(close_range,6,~0U,0) < 0 ||
            K3(close_range,0,2,0) < 0)
            finish(125);
        K5(execveat,5,"",argv,0,AT_EMPTY_PATH);
        finish(126);
    }
    end_call(creation,child < 0 ? -errno : child); /* v7:27-28. Locally staged fork return. */
    if (child > 0)
        r->helper = child;
    else
        r->disarmed = true;
    return child;
}

long reader_seize(struct reader *r)
{
    if (ABSENT(r->helper > 0,"helper_pid") || ABSENT(!r->disarmed,"armed_reader") || OUTSIDE("F2",r->seized,!=,0))
        return invalid(EINVAL);
    long rc = result(K4(ptrace, PTRACE_SEIZE, r->helper, NULL, reader_options));
    if (rc == 0)
        r->seized = true;
    return rc;
}

long reader_interrupt(const struct reader *r)
{
    if (ABSENT(r->seized,"seized_helper") || ABSENT(!r->disarmed,"armed_reader"))
        return invalid(EINVAL);
    return result(K4(ptrace, PTRACE_INTERRUPT, r->helper, NULL, NULL));
}

/* Inspect only stopped waits, so a terminal is still available for the
 * pidfd WNOWAIT inspection and the subsequent bound waitpid. */
static int stop_wait_budget(uint64_t cutoff)
{
    if (!cutoff) return 0;
    uint64_t now;
    if (clock_word(CLOCK_MONOTONIC,&now)) return -1;
    return now >= cutoff ? EXPIRED("exit_stop",now,cutoff) : 0;
}

static int next_stop(struct stop *s, const struct child_account *draining, size_t count,
                     uint64_t cutoff)
{
    siginfo_t info = {0};
    if (stop_wait_budget(cutoff)) return -1;
    if (result(K5(waitid, P_ALL, 0, &info, WSTOPPED | WNOHANG | WNOWAIT | __WALL, 0)) < 0)
        return -1;
    if (info.si_pid == 0)
        return 0;
    if (info.si_code != CLD_TRAPPED && info.si_code != CLD_STOPPED)
        return 0;
    for (size_t i = 0; i < count; ++i) {
        const struct child_account *c = &draining[i];
        if (info.si_pid != c->pid || (!c->exit_attempted && !c->inspected))
            continue;
        /* A separately observed stop of another class after a successful
         * exit continuation contradicts the classified stop. Never clear
         * a repeated exit notification with a consuming wait here. */
        if (c->exit_attempted && c->continuation.returned && !c->continuation.error &&
            c->observed.si_code == CLD_TRAPPED && c->observed.si_status == info.si_status &&
            CONTRADICTS("F2","continued_stop_status",info.si_status,!=,(PTRACE_EVENT_EXIT << 8 | SIGTRAP)))
            return measured_native("waitid",0);
        return 0;
    }
    *s = (struct stop){0};
    if (stop_wait_budget(cutoff)) return -1;
    s->tid = result(K4(wait4, info.si_pid, &s->status, __WALL | WNOHANG, 0));
    if (s->tid <= 0)
        return s->tid;
    unframed_wait = (struct stop){.tid=s->tid,.status=s->status,.event=(unsigned)s->status >> 16};
    have_unframed_wait = true;
    if (OUTSIDE("F2",s->tid,!=,info.si_pid))
        return measured_native("waitpid",s->tid);
    if (OUTSIDE("F2",(s->status & 0xff),!=,0x7f))
        return measured_native("waitpid",s->tid);
    s->event = (unsigned)s->status >> 16;
    if (take_clock(&s->clock) < 0)
        return -1;
    s->stop_ns = s->clock.m0;
    unframed_wait = *s;
    return 1;
}

int reader_next_stop(struct stop *s)
{
    return next_stop(s,NULL,0,0);
}

int reader_event(struct reader *r, struct stop *s)
{
    if (OUTSIDE("F2",s->tid,<=,0) ||
            outside_set("owned_wait_tid",SOURCE_SITE,s->tid,(long[]){r->helper,r->child},r->child ? 2 : 1) ||
            OUTSIDE("F2",(s->status & 0xff),!=,0x7f) ||
            OUTSIDE("F2",WSTOPSIG(s->status),!=,SIGTRAP) ||
            outside_set("event_code",SOURCE_SITE,s->event,(long[]){PTRACE_EVENT_FORK,PTRACE_EVENT_EXEC,PTRACE_EVENT_EXIT},3))
        return invalid(EPROTO);
    if (result(K4(ptrace, PTRACE_GETEVENTMSG, s->tid, NULL, &s->event_msg)) < 0)
        return -1;
    s->have_msg = true;
    unframed_wait = *s;
    if (s->event == PTRACE_EVENT_FORK) {
        if (OUTSIDE("F2",s->tid,!=,r->helper) ||
            OUTSIDE("F2",r->child,!=,0) ||
            OUTSIDE("F2",s->event_msg,==,0) ||
            OUTSIDE("F2",s->event_msg,>,INT32_MAX))
            return invalid(EPROTO);
        r->child = (pid_t)s->event_msg;
    }
    return 0;
}

#define END_MEMBER(field) (offsetof(struct __ptrace_syscall_info, field) + sizeof(((struct __ptrace_syscall_info *)0)->field))

int reader_syscall(const struct reader *r, struct stop *s)
{
    if (OUTSIDE("F2",s->tid,<=,0) ||
            outside_set("owned_wait_tid",SOURCE_SITE,s->tid,(long[]){r->helper,r->child},r->child ? 2 : 1) ||
            OUTSIDE("F2",(s->status & 0xff),!=,0x7f) ||
            OUTSIDE("F2",s->event,!=,0) ||
            OUTSIDE("F2",WSTOPSIG(s->status),!=,(SIGTRAP | 0x80)))
        return invalid(EPROTO);
    s->info_len = result(K4(ptrace, PTRACE_GET_SYSCALL_INFO, s->tid, sizeof(s->info), &s->info));
    unframed_wait = *s;
    if (s->info_len < 0)
        return -1;
    if ((size_t)s->info_len < END_MEMBER(instruction_pointer))
        return SHORT("syscall_info_header","PTRACE_GET_SYSCALL_INFO",s->info_len);
    if (OUTSIDE("F2",s->info.arch,!=,AUDIT_ARCH_X86_64))
        return measured_native("PTRACE_GET_SYSCALL_INFO",s->info_len);
    if (s->info.op == PTRACE_SYSCALL_INFO_ENTRY)
        return (size_t)s->info_len >= END_MEMBER(entry.args) ? 0 : SHORT("entry_args","PTRACE_GET_SYSCALL_INFO",s->info_len);
    if (s->info.op == PTRACE_SYSCALL_INFO_EXIT)
        return (size_t)s->info_len >= END_MEMBER(exit.is_error) ? 0 : SHORT("exit_result","PTRACE_GET_SYSCALL_INFO",s->info_len);
    outside_set("syscall_info_op",SOURCE_SITE,s->info.op,(long[]){PTRACE_SYSCALL_INFO_ENTRY,PTRACE_SYSCALL_INFO_EXIT},2);
    return measured_native("PTRACE_GET_SYSCALL_INFO",s->info_len);
}

long reader_exit_only(const struct reader *r, const struct stop *s)
{
    if (OUTSIDE("F2",s->tid,<=,0) ||
            outside_set("owned_wait_tid",SOURCE_SITE,s->tid,(long[]){r->helper,r->child},r->child ? 2 : 1) ||
            OUTSIDE("F2",(s->status & 0xff),!=,0x7f) ||
            OUTSIDE("F2",WSTOPSIG(s->status),!=,SIGTRAP) ||
            OUTSIDE("F2",((unsigned)s->status >> 16),!=,PTRACE_EVENT_EXIT))
        return invalid(EPROTO);
    return result(K4(ptrace, PTRACE_CONT, s->tid, NULL, NULL));
}

int reader_terminal(int pidfd, siginfo_t *observed)
{
    return result(K5(waitid, P_PIDFD, pidfd, observed, WEXITED | WNOWAIT | WNOHANG, 0));
}

pid_t reader_reap(pid_t bound, const siginfo_t *terminal, int *status)
{
    if (ABSENT(bound > 0,"owned_child") || OUTSIDE("F2",terminal->si_pid,!=,bound) ||
        outside_set("terminal_code",SOURCE_SITE,terminal->si_code,(long[]){CLD_EXITED,CLD_KILLED,CLD_DUMPED},3))
        return invalid(EINVAL);
    return result(K4(wait4, bound, status, WNOHANG, 0));
}

/* v7:43-45,54-56. Root and each component have distinct expected and
 * observed identities. Never follow a link or accept a short leaf hash. */
struct dir_identity {
    struct stat stat;
    uint64_t mount;
};

static int check_dir(int fd, const struct dir_identity *expected, struct dir_identity *actual)
{
    if (fd_stat(fd, &actual->stat) || local_mount(fd, &actual->mount))
        return -1;
    const struct stat *s = &actual->stat;
    if (OUTSIDE("F3",s->st_dev,!=,expected->stat.st_dev) ||
            OUTSIDE("F3",s->st_ino,!=,expected->stat.st_ino) ||
            OUTSIDE("F3",s->st_uid,!=,expected->stat.st_uid) ||
            OUTSIDE("F3",s->st_mode,!=,expected->stat.st_mode) ||
            OUTSIDE("F3",(s->st_mode & S_IFMT),!=,S_IFDIR) ||
            OUTSIDE("F1",s->st_mode & 0022,!=,0) ||
            OUTSIDE("F3",actual->mount,!=,expected->mount))
        return invalid(ESTALE);
    return 0;
}

struct pack_pin {
    struct dir_identity chain[5];
    struct file_view leaf;
    uint64_t prepare_mount;
    int fd;
};

int pin_pack(int root, const struct dir_identity expected[5], const struct file_view *frozen,
             const char manifest_hash[65], const char readiness_hash[65], const uint64_t *run_mount,
             struct pack_pin *pin)
{
    const char *const names[] = { "docs", "acceptance", "w3", "w23cand-host" };
    pin->fd = -1;
    if (check_dir(root, expected, &pin->chain[0]))
        return -1;
    int dir = root;
    for (size_t i = 0; i < sizeof(names)/sizeof(names[0]); ++i) {
        int next = fd_open(dir, names[i], DIRECTORY);
        long closed = dir != root ? K1(close, dir) : 0;
        if (next < 0)
            return -1;
        if (result(closed) < 0 || check_dir(next, &expected[i+1], &pin->chain[i+1])) {
            K1(close, next);
            return -1;
        }
        dir = next;
    }
    pin->fd = fd_open(dir, "qualification.pack", READONLY);
    long closed = K1(close, dir);
    if (pin->fd < 0)
        return -1;
    int rc = result(closed);
    if (!rc)
        rc = hash_file(pin->fd, &pin->leaf, 588);
    const struct stat *s = &pin->leaf.before;
    if (!rc && (OUTSIDE("F3",s->st_uid,!=,1000) ||
            OUTSIDE("F3",(s->st_mode & 07777),!=,0600) ||
            OUTSIDE("F3",s->st_nlink,!=,1) ||
            OUTSIDE("F3",s->st_dev,!=,frozen->before.st_dev) ||
            OUTSIDE("F3",s->st_ino,!=,frozen->before.st_ino) ||
            OUTSIDE("F3",s->st_mode,!=,frozen->before.st_mode) ||
            OUTSIDE("F3",s->st_size,!=,frozen->before.st_size) ||
            OUTSIDE("F3",s->st_mtim.tv_sec,!=,frozen->before.st_mtim.tv_sec) ||
            OUTSIDE("F3",s->st_mtim.tv_nsec,!=,frozen->before.st_mtim.tv_nsec) ||
            (run_mount && (differs_stat(s,&frozen->before,SOURCE_SITE) ||
                           OUTSIDE("F3",pin->leaf.mount,!=,*run_mount))) ||
            OUTSIDE("F1",pin->leaf.bytes,!=,frozen->bytes) ||
            differs_bytes(pin->leaf.sha256, frozen->sha256, 64,SOURCE_SITE) ||
            differs_bytes(pin->leaf.sha256, manifest_hash, 64,SOURCE_SITE) ||
            differs_bytes(pin->leaf.sha256, readiness_hash, 64,SOURCE_SITE)))
        rc = invalid(ESTALE);
    if (rc) {
        K1(close, pin->fd);
        pin->fd = -1;
    }
    return rc;
}

int recheck_pack(int root, const struct pack_pin *pin, const char manifest_hash[65],
                 const char readiness_hash[65], struct file_view *retained, struct pack_pin *named)
{
    int rc = hash_file(pin->fd, retained, 588);
    if (!rc && (differs_stat(&pin->leaf.after, &retained->before,SOURCE_SITE) ||
            OUTSIDE("F3",pin->leaf.mount,!=,retained->mount) ||
            differs_bytes(pin->leaf.sha256, retained->sha256, 64,SOURCE_SITE)))
        rc = invalid(ESTALE);
    int retained_error = errno;
    struct comparison_fault retained_fault = fault;
    struct native_failure retained_native = last_native_failure;
    fault = (struct comparison_fault){0};
    last_native_failure = (struct native_failure){0};
    int reopen = pin_pack(root, pin->chain, &pin->leaf, manifest_hash, readiness_hash, &pin->leaf.mount, named);
    if (!reopen) {
        reopen = fd_close(named->fd);
        named->fd = -1;
    }
    if (rc) {
        if (reopen) {
            independent_fault.problem = fault;
            independent_fault.native = last_native_failure;
            independent_fault.error = errno;
            independent_fault.present = true;
        }
        fault = retained_fault;
        last_native_failure = retained_native;
        return invalid(retained_error);
    }
    return reopen;
}

/* v7:19,54-55,86-88,96. Only numeric maps projections and permissions
 * are retained. Path text is skipped, never copied to a record. */
struct mapping {
    uint64_t start, end, offset, ino;
    dev_t dev;
    char perms[5];
};

static int parse_mapping(const char *line, struct mapping *m)
{
    uint64_t major, minor;
    const char *p = line;
    if (number(&p,16,&m->start) || *p++ != '-' || number(&p,16,&m->end) ||
        *p++ != ' ' || OUTSIDE("F3",m->end,<=,m->start))
        return MISSING("mapping_projection","read_maps",ENODATA);
    for (size_t i = 0; i < 4; ++i) {
        if (!*p || space(*p))
            return MISSING("mapping_projection","read_maps",ENODATA);
        m->perms[i] = *p++;
    }
    m->perms[4] = 0;
    if (number(&p,16,&m->offset) || number(&p,16,&major) ||
        *p++ != ':' || number(&p,16,&minor) || number(&p,10,&m->ino) ||
        (*p && !space(*p)) || OUTSIDE("F5",major,>,UINT32_MAX) || OUTSIDE("F5",minor,>,UINT32_MAX))
        return MISSING("mapping_projection","read_maps",ENODATA);
    /* Linux dev_t encoding, sys/sysmacros.h and bits/sysmacros.h:55-72. */
    m->dev = ((major & 0xfff) << 8) | (minor & 0xff) |
             ((minor & ~UINT64_C(0xff)) << 12) | ((major & ~UINT64_C(0xfff)) << 32);
    return 0;
}

struct literal_view {
    struct mapping selected, aliases[32];
    size_t aliases_seen;
    bool selected_found;
    uint64_t computed;
};

struct reviewed_range {
    uint64_t offset, length;
    const unsigned char *bytes;
};

static int map_piece(const struct mapping *m, const struct file_view *image,
                     const struct reviewed_range *range, uint64_t ptr,
                     bool instruction, struct literal_view *v)
{
    uint64_t limit = ptr + range->length;
    bool contains = m->start <= ptr && limit <= m->end;
    bool backed = m->dev == image->before.st_dev && m->ino == image->before.st_ino;
    if (contains) {
        if (CONTRADICTS("F3","mapping_count",1+(int)v->selected_found,>,1))
            return invalid(EPROTO);
        v->selected_found = true;
        v->selected = *m;
        if (OUTSIDE("F3",m->dev,!=,image->before.st_dev) || OUTSIDE("F3",m->ino,!=,image->before.st_ino) ||
            OUTSIDE("F3",m->perms[0],!=,'r') ||
            OUTSIDE("F3",m->perms[1],!=,'-') ||
            (instruction && OUTSIDE("F3",m->perms[2],!=,'x')))
            return invalid(EPROTO);
        if (OUTSIDE("F5",m->offset,>,UINT64_MAX-(ptr-m->start)) ||
            __builtin_add_overflow(m->offset,ptr-m->start,&v->computed) ||
            OUTSIDE("F3",v->computed,!=,range->offset))
            return invalid(ERANGE);
    }
    if (backed) {
        uint64_t high;
        if (OUTSIDE("F5",m->offset,>,UINT64_MAX-(m->end-m->start)) ||
            __builtin_add_overflow(m->offset,m->end-m->start,&high))
            return invalid(EOVERFLOW);
        if (!contains && m->offset < range->offset + range->length && range->offset < high) {
            if (OUTSIDE("F3",++v->aliases_seen,>,32))
                return invalid(E2BIG);
            v->aliases[v->aliases_seen-1] = *m;
            if (OUTSIDE("F3",m->perms[1],==,'w'))
                return invalid(EPROTO);
        }
    }
    return 0;
}

int literal_at(int proc, int image_fd, const struct file_view *expected,
               const struct reviewed_range *range, uint64_t pointer,
               bool instruction, struct literal_view *v, struct file_view *actual)
{
    if (!range->length ||
            OUTSIDE("F3",range->offset,>,expected->bytes) ||
            OUTSIDE("F3",range->length,>,expected->bytes-range->offset) ||
            OUTSIDE("F3",pointer,>,UINT64_MAX-range->length))
        return invalid(ERANGE);
    if (hash_file(image_fd, actual, expected->bytes))
        return -1;
    if (differs_stat(&actual->before,&expected->before,SOURCE_SITE) ||
            differs_bytes(actual->sha256,expected->sha256,64,SOURCE_SITE))
        return invalid(ESTALE);
    unsigned char buf[256]; /* design choice: v7:54; compare long ranges in chunks. */
    for (uint64_t n = 0; n < range->length;) {
        size_t want = sizeof(buf);
        if (want > range->length-n)
            want = range->length-n;
        long got = result(K4(pread64,image_fd,buf,want,range->offset+n));
        if (got <= 0)
            return got < 0 ? -1 : SHORT("mapped_literal","pread64",got);
        if (differs_bytes(buf,range->bytes+n,got,SOURCE_SITE))
            return invalid(EBADMSG);
        n += got;
    }
    char text[PROC_CAP];
    if (read_text(proc,"maps",text,sizeof(text)) < 0)
        return -1;
    v->selected_found = false;
    v->aliases_seen = 0;
    char *p = text;
    while (*p) {
        char *end = p;
        while (*end && *end != '\n')
            ++end;
        if (!*end)
            return MISSING("complete_mapping_line","read_maps",ENODATA);
        *end = 0;
        struct mapping m;
        if (parse_mapping(p,&m) || map_piece(&m,actual,range,pointer,instruction,v))
            return -1;
        p = end+1;
    }
    return v->selected_found ? 0 : MISSING("selected_mapping","read_maps",ENODATA);
}

/* v7:53,56-58,116,120-123. Write only the variant classified by the
 * native wait. A syscall-exit Stop always points to its outstanding entry. */
static void stop_json(struct bytes *b, const struct stop *s, bool syscall,
                      bool message, bool held, const char *site, const struct ref *entry)
{
    LIT(b,"{");
    if (syscall) { LIT(b,"\"arch\":"); u64_json(b,s->info.arch); LIT(b,","); }
    if (syscall && held) { LIT(b,"\"arg0\":"); u64_json(b,s->info.entry.args[0]); LIT(b,","); }
    if (syscall && entry) { LIT(b,"\"entry_ref\":"); ref_json(b,entry); LIT(b,","); }
    LIT(b,"\"event_code\":"); u64_json(b,s->event);
    if (message) { LIT(b,",\"event_msg\":"); u64_json(b,s->event_msg); }
    if (syscall) {
        LIT(b,",\"info_len\":"); i64_json(b,s->info_len);
        LIT(b,",\"ip\":"); u64_json(b,s->info.instruction_pointer);
        if (entry) {
            LIT(b,",\"is_error\":");
            if (s->info.exit.is_error) { LIT(b,"true"); } else { LIT(b,"false"); }
        } else {
            LIT(b,",\"nr\":"); u64_json(b,s->info.entry.nr);
        }
        LIT(b,",\"op\":"); u64_json(b,s->info.op);
    }
    LIT(b,",\"raw_wait_status\":"); u64_json(b,(unsigned)s->status);
    if (syscall && entry) { LIT(b,",\"rval\":"); i64_json(b,s->info.exit.rval); }
    if (syscall && !entry) { LIT(b,",\"site_id\":"); quoted(b,site); }
    LIT(b,",\"wait_tid\":"); u64_json(b,s->tid);
    LIT(b,"}");
}

static void map_json(struct bytes *b, const struct mapping *m)
{
    LIT(b,"{\"dev\":"); u64_json(b,m->dev);
    LIT(b,",\"end\":"); u64_json(b,m->end);
    LIT(b,",\"file_offset\":"); u64_json(b,m->offset);
    LIT(b,",\"ino\":"); u64_json(b,m->ino);
    LIT(b,",\"perms\":"); quoted(b,m->perms);
    LIT(b,",\"start\":"); u64_json(b,m->start);
    LIT(b,"}");
}

static void literal_json(struct bytes *b, const struct literal_view *v, const char *id,
                         uint64_t addr, const struct file_view *image, const struct reviewed_range *range)
{
    LIT(b,"{\"aliases\":[");
    for (size_t i = 0; i < v->aliases_seen; ++i) {
        if (i) { LIT(b,","); }
        map_json(b,&v->aliases[i]);
    }
    LIT(b,"],\"computed_offset\":"); u64_json(b,v->computed);
    LIT(b,",\"id\":"); quoted(b,id);
    LIT(b,",\"image_sha256\":"); quoted(b,image->sha256);
    LIT(b,",\"length\":"); u64_json(b,range->length);
    LIT(b,",\"mapping\":"); map_json(b,&v->selected);
    LIT(b,",\"pointer\":"); u64_json(b,addr);
    LIT(b,",\"reviewed_hex\":"); hex_json(b,range->bytes,range->length);
    LIT(b,",\"reviewed_offset\":"); u64_json(b,range->offset);
    LIT(b,"}");
}

struct subject_image {
    int fd;
    struct file_view image;
    struct reviewed_range open, sleep, close, exit, path, timespec;
};

struct lifetime {
    struct reader *reader;
    struct peer_exchange *exchange;
    struct subject_image *subject;
    struct pack_pin *pack;
    struct child_account *account;
    struct ref handle, entry;
    struct slot opened;
    uint64_t open_return_ns, wait_cursor;
    int slot;
};

static int wait_record(struct lifetime *l, const struct stop *s, const char *kind, struct bytes *data,
                       struct ref *ref, struct interval *append)
{
    struct enrolled_stream *stream = &l->exchange->stream;
    struct origin o = {.source="reader_wait",.actor=stream->actor,.subject=stream->subject,
                       .has_tid=true,.tid=s->tid,.task_seq=stream->task_seq+1,
                       .cursor_start=l->wait_cursor,.cursor_end=l->wait_cursor+1,
                       .from=s->stop_ns,.through=s->stop_ns,.clock=s->clock};
    if (append_original(stream->journal,kind,&o,data,append,ref))
        return -1;
    have_unframed_wait = false;
    ++stream->task_seq;
    ++l->wait_cursor;
    l->account->outstanding = *ref;
    l->account->stop_pending = true;
    l->account->raw_stop = s->status;
    if (s->event == PTRACE_EVENT_EXIT)
        l->account->exit_event = *ref;
    return 0;
}

static int read_live_slot(struct lifetime *l, struct slot *out)
{
    struct peer_exchange *x = l->exchange;
    int fds = fd_open(x->subject_proc,"fd",DIRECTORY);
    if (fds < 0)
        return -1;
    int info = fd_open(x->subject_proc,"fdinfo",DIRECTORY);
    int rc = info < 0 ? -1 : slot_in_dirs(fds,info,l->slot,false,out);
    long close_info = info < 0 ? 0 : K1(close,info), close_fds = K1(close,fds);
    return rc ? -1 : (int)result(close_info < 0 ? close_info : close_fds);
}

/* A single Stop is outstanding for the enrolled subject. Guard the
 * release on the two originals, current stop, peer and one-use state. */
static int sample_tuple(struct lifetime *l, struct release_sample *v)
{
    struct peer_exchange *x = l->exchange;
    char buf[PROC_CAP];
    if (take_clock(&v->status_call.begin))
        return -1;
    int n = read_text(x->subject_proc,"status",buf,sizeof(buf));
    v->have_tid = n >= 0 && !field(buf,"Pid:",10,&v->tid);
    if (end_call(&v->status_call,n < 0 ? -errno : n) || !v->have_tid)
        return -1;
    if (take_clock(&v->stat_call.begin))
        return -1;
    int rc = proc_stat(x->subject_proc,&v->stat);
    if (!v->stat.read.attempted || end_call(&v->stat_call,v->stat.read.raw) ||
        rc || take_clock(&v->syscall_call.begin))
        return -1;
    int count;
    v->nr = INT64_MIN;
    rc = proc_pair_bytes(x->subject_proc,&v->nr,&v->arg,&count);
    v->have_nr = v->nr != INT64_MIN;
    v->have_arg = !rc;
    if (end_call(&v->syscall_call,count < 0 ? -errno : count) || rc || take_clock(&v->poll_call.begin))
        return -1;
    rc = poll_handle(x->peer_pidfd,&v->revents);
    if (rc || v->revents)
        x->veto = true;
    if (end_call(&v->poll_call,rc < 0 ? -errno : rc))
        return -1;
    if (x->veto) {
        loss_detection = v->poll_call.end;
        loss_operation = "poll";
        loss_call = v->poll_call;
        channel_loss = true;
        return unavailable_at("live_holder","poll",SOURCE_SITE,EPIPE,true,rc,0);
    }
    x->last_live = v->poll_call.end.m0;
    uint64_t limit;
    if (deadline(x->transfer.run_start,x->transfer.arm_begin,&limit))
        return -1;
    if (OUTSIDE("F5",v->poll_call.end.m0,>=,limit)) {
        loss_call = v->poll_call;
        loss_detection = loss_call.end;
        loss_operation = "poll";
        loss_cutoff = limit;
        return measured_native("poll",v->poll_call.rc);
    }
    return 0;
}

/* v7:123,160-170. Keep all returned projections when a later bound is missing. */
static int final_tuple(struct lifetime *l, struct release_sample *v)
{
    int rc = sample_tuple(l,v);
    struct peer_exchange *x = l->exchange;
    x->current_tuple = *v;
    if (rc)
        save_predicate(errno);
    const struct registration *reg = &x->registration;
    if (v->have_tid)
        check_word("F3","status_pid",SOURCE_SITE,reg->tid,v->tid,"read",v->status_call.rc);
    if (v->stat.fields_read >= 1)
        check_word("F3","stat_pid",SOURCE_SITE,reg->tid,v->stat.pid,"read",v->stat.read.raw);
    if (v->stat.fields_read >= 2)
        check_word("F3","stat_state",SOURCE_SITE,'t',v->stat.state,"read",v->stat.read.raw);
    if (v->stat.fields_read >= 4)
        check_word("F3","start_ticks",SOURCE_SITE,reg->binding.subject.ticks,v->stat.ticks,"read",v->stat.read.raw);
    if (v->have_nr)
        check_word("F3","syscall_nr",SOURCE_SITE,__NR_close,v->nr,"read",v->syscall_call.rc);
    if (v->have_arg)
        check_word("F3","syscall_arg0",SOURCE_SITE,reg->slot.number,v->arg,"read",v->syscall_call.rc);
    return reduce_predicates();
}

static int release_record(struct lifetime *l, struct ref *ref)
{
    struct peer_exchange *x = l->exchange;
    struct release_sample v = {0};
    if (!x->received_ref.seq ||
            differs_ref(&l->entry,&x->transfer.held,SOURCE_SITE) ||
            final_tuple(l,&v))
        return -1;
    if (OUTSIDE("F3",x->check_call.end.m0,>,v.status_call.begin.m1))
        return invalid(ERANGE);
    struct bytes b = payload_buffer();
    LIT(&b,"{\"fd_number\":"); u64_json(&b,v.arg);
    LIT(&b,",\"generation_ref\":"); ref_json(&b,&x->registration.generation);
    LIT(&b,",\"peer_handle_ref\":"); ref_json(&b,&x->handle);
    LIT(&b,",\"peer_live\":true,\"poll_call\":"); call_json(&b,&v.poll_call,"poll","holder","release_check");
    LIT(&b,",\"proc_tid\":"); u64_json(&b,v.tid);
    LIT(&b,",\"response_ref\":"); ref_json(&b,&x->received_ref);
    LIT(&b,",\"revents\":"); u64_json(&b,v.revents);
    LIT(&b,",\"stat_call\":"); call_json(&b,&v.stat_call,"read","stat","release_check");
    LIT(&b,",\"stat_state\":\"t\",\"status_call\":"); call_json(&b,&v.status_call,"read","status","release_check");
    LIT(&b,",\"stop_ref\":"); ref_json(&b,&x->transfer.held);
    LIT(&b,",\"syscall_call\":"); call_json(&b,&v.syscall_call,"read","syscall","release_check");
    LIT(&b,",\"syscall_nr\":"); i64_json(&b,v.nr); LIT(&b,"}");
    struct interval append = {0};
    return emit_enrolled(&x->stream,"release_check",&b,&v.status_call.begin,&v.poll_call.end,
                         false,true,ref,&append);
}

static void resume_data(struct bytes *b, const struct interval *io, const char *purpose,
                        pid_t tid, const struct ref *stop, long request,
                        const struct ref *release_check, const struct ref *consume)
{
    LIT(b,"{\"begin_clock\":"); clock_json(b,&io->begin);
    if (release_check) { LIT(b,",\"consume_ref\":"); ref_json(b,consume); }
    LIT(b,",\"end_clock\":"); clock_json(b,&io->end);
    LIT(b,",\"purpose\":"); quoted(b,purpose);
    if (release_check) { LIT(b,",\"release_check_ref\":"); ref_json(b,release_check); }
    LIT(b,",\"request\":"); i64_json(b,request);
    LIT(b,",\"resume_begin_ns\":"); u64_json(b,io->begin.m1);
    LIT(b,",\"resume_end_ns\":"); u64_json(b,io->end.m0);
    LIT(b,",\"resume_errno\":");
    if (io->error) { u64_json(b,io->error); } else { LIT(b,"null"); }
    LIT(b,",\"resume_rc\":"); i64_json(b,io->rc);
    LIT(b,",\"stop_ref\":"); ref_json(b,stop);
    LIT(b,",\"target_tid\":"); u64_json(b,tid); LIT(b,"}");
}

static int subject_resume(struct lifetime *l, const struct stop *s, const struct ref *stop_ref,
                          const char *purpose, struct ref *out)
{
    struct peer_exchange *x = l->exchange;
    struct reader *r = l->reader;
    bool release = same_string(purpose,"release_close"), arm = same_string(purpose,"arm_after_sleep");
    bool exiting = same_string(purpose,"exit_only");
    if (OUTSIDE("F3",s->tid,<=,0) ||
            OUTSIDE("F3",s->tid,!=,r->child) ||
            ABSENT(r->seized,"seized_tracee"))
        return invalid(EPROTO);
    if (!exiting && (ABSENT(!r->disarmed,"armed_reader") || ABSENT(!x->veto,"live_holder")))
        return invalid(ECANCELED);
    bool close_entry = s->event == 0 && s->info.op == PTRACE_SYSCALL_INFO_ENTRY &&
                       s->info.entry.nr == __NR_close;
    if (OUTSIDE("F3",release,!=,close_entry) ||
            (release && (OUTSIDE("F4",r->release_issued,!=,0) || differs_ref(stop_ref,&x->transfer.held,SOURCE_SITE))))
        return invalid(EPROTO);
    if (exiting && (OUTSIDE("F2",(s->status & 0xff),!=,0x7f) ||
            OUTSIDE("F3",WSTOPSIG(s->status),!=,SIGTRAP) ||
            OUTSIDE("F3",(unsigned)s->status >> 16,!=,PTRACE_EVENT_EXIT) ||
            OUTSIDE("F2",l->account->exit_attempted,!=,false) ||
            ABSENT(l->account->stop_pending,"outstanding_exit_stop") ||
            differs_ref(stop_ref,&l->account->exit_event,SOURCE_SITE)))
        return invalid(EPROTO);
    struct ref check;
    /* v7:122-123,129,158-164. The durable stream orders the completed
     * check before the entrance. Only a driver release permits the call. */
    if (release) {
        if (release_record(l,&check))
            return -1;
        struct bytes *fields = entrance_fields();
        LIT(fields,"{\"release_check_ref\":"); ref_json(fields,&check); LIT(fields,"}");
        if (deadline(x->transfer.run_start,x->transfer.arm_begin,&park_until) ||
            park_at_cut("pre_release",NULL,NULL))
            return -1;
        struct release_sample at_release = {0}; /* v7:123,160,164 */
        if (final_tuple(l,&at_release)) /* v7:123,160,164 */
            return -1; /* v7:123,160,164 */
        const struct interval *calls[] = {&at_release.status_call,&at_release.stat_call, /* v7:123 */
            &at_release.syscall_call,&at_release.poll_call}; /* v7:123 */
        const char *const objects[] = {"status","stat","syscall","holder"}; /* v7:123 */
        for (unsigned i = 0; i < 4; ++i) { /* v7:123,160 */
            struct bytes observed = payload_buffer(); /* v7:113,123 */
            LIT(&observed,"{\"call\":"); /* v7:113 */
            call_json(&observed,calls[i],i == 3 ? "poll" : "read",objects[i],"pre_release"); /* v7:113,123 */
            LIT(&observed,"}"); /* v7:113 */
            struct ref ref; /* v7:78 */
            if (log_action(&x->stream,"native",&observed,calls[i],&ref)) /* v7:113,160 */
                return -1; /* v7:36 */
        } /* v7:123,160 */
    }
    uint64_t limit;
    if (OUTSIDE("F5",x->transfer.run_start,>,UINT64_MAX-UINT64_C(10000000000)) ||
        __builtin_add_overflow(x->transfer.run_start,UINT64_C(10000000000),&limit) ||
        (release && deadline(x->transfer.run_start,x->transfer.arm_begin,&limit)))
        return invalid(EOVERFLOW);
    struct interval io = {0}, append = {0};
    if (take_clock(&io.begin))
        return -1;
    if (io.begin.m1 >= limit)
        return EXPIRED(purpose,io.begin.m1,limit);
    if (!exiting && x->veto)
        return MISSING("live_peer","poll",ECANCELED);
    long request = exiting ? PTRACE_CONT : PTRACE_SYSCALL;
    if (release) {
        r->release_issued = true;
        x->release_issued = true;
    }
    long native = K4(ptrace,request,s->tid,0,0);
    int rc = end_call(&io,native);
    l->account->continuation_request = request;
    if (exiting) l->account->exit_attempted = true;
    l->account->continuation = io;
    if (!native)
        l->account->stop_pending = false;
    if (release) {
        x->release = io;
        if (!io.timed) {
            loss_operation = "PTRACE_SYSCALL";
            loss_call = io;
        }
    }
    if (arm) {
        x->transfer.arm_begin = io.begin.m1;
        if (!io.timed) {
            loss_operation = "arm_after_sleep";
            loss_call = io;
        }
    }
    if (!io.timed)
        return -1;
    int saved = errno;
    struct bytes b = payload_buffer();
    resume_data(&b,&io,purpose,s->tid,stop_ref,request,release ? &check : NULL,&x->transfer.consume);
    if (emit_enrolled(&x->stream,"resume",&b,&io.begin,&io.end,false,false,out,&append))
        return -1;
    if (release)
        x->release_ref = *out;
    if (rc)
        return unavailable_at("successful_resume","ptrace",SOURCE_SITE,saved,true,io.rc,io.error);
    if (release) {
        park_until = x->transfer.run_start+UINT64_C(10000000000);
    }
    if (arm) {
        x->transfer.arm = *out;
        x->transfer.arm_begin = io.begin.m1;
        if (deadline(x->transfer.run_start,x->transfer.arm_begin,&limit))
            return -1;
    }
    if (OUTSIDE("F5",io.end.m0,>=,limit))
        return measured_native("ptrace",io.rc);
    return 0;
}

static int observed_task(struct lifetime *l, struct task_view *task, struct file_view *image)
{
    struct peer_exchange *x = l->exchange;
    if (sample_task(x->subject_proc,x->subject_pidfd,l->reader->child,task) ||
        hash_file(l->subject->fd,image,l->subject->image.bytes))
        return -1;
    if (OUTSIDE("F3",task->stat.state,!=,'t') ||
            OUTSIDE("F3",task->stat.ticks,!=,x->stream.subject->ticks) ||
            OUTSIDE("F3",task->stat.ppid,!=,x->stream.actor->pid) ||
            OUTSIDE("F3",task->tracer,!=,x->stream.actor->pid) ||
            OUTSIDE("F3",task->tgid,!=,(uint64_t)l->reader->child) ||
            differs_stat(&task->exe,&image->after,SOURCE_SITE) ||
            differs_stat(&image->after,&l->subject->image.after,SOURCE_SITE) ||
            differs_bytes(image->sha256,l->subject->image.sha256,64,SOURCE_SITE))
        return invalid(ESTALE);
    if (task->poll_rc || task->revents)
        return missing_live_poll("live_subject",SOURCE_SITE,x->subject_pidfd,task->poll_rc,task->revents);
    return 0;
}

enum subject_cut { OPEN_ENTRY, OPEN_RETURN, SLEEP_ENTRY, SLEEP_RETURN, CLOSE_ENTRY, CLOSE_RETURN, EXIT_ENTRY };

static int lookup_closed(struct lifetime *l, struct interval *io)
{
    int dir = fd_open(l->exchange->subject_proc,"fd",DIRECTORY);
    if (dir < 0)
        return -1;
    char digits[21];
    const char *leaf = decimal_end(digits+sizeof(digits),(unsigned)l->slot);
    struct stat st;
    if (take_clock(&io->begin)) {
        K1(close,dir);
        return -1;
    }
    long rc = K4(newfstatat,dir,leaf,&st,0);
    int complete = end_call(io,rc);
    long closed = K1(close,dir);
    if (rc == -ENOENT && complete < 0 && errno == ENOENT && io->timed) {
        last_native_failure = (struct native_failure){0};
        return result(closed);
    }
    if (rc < 0)
        return -1;
    wrong_value("F3","closed_slot_present",SOURCE_SITE,0,1);
    return measured_native("newfstatat",rc);
}

int observe_subject_cut(struct lifetime *l, struct stop *s, enum subject_cut cut, struct ref *ref,
                        struct interval *append)
{
    static const char *const names[] = {"open_entry","open_return","hold_entry","hold_return",
                                         "held_close","close_return","exit_entry"};
    static const long numbers[] = {__NR_openat,__NR_openat,__NR_clock_nanosleep,__NR_clock_nanosleep,
                                   __NR_close,__NR_close,__NR_exit_group};
    static const char *const sites[] = {"subject_openat","subject_openat","subject_sleep","subject_sleep",
                                         "subject_close","subject_close","subject_exit"};
    if (OUTSIDE("F3",(unsigned)cut,>=,sizeof(numbers)/sizeof(numbers[0])) ||
            OUTSIDE("F3",s->tid,!=,l->reader->child))
        return invalid(EPROTO);
    if (reader_syscall(l->reader,s))
        return -1;
    struct peer_exchange *x = l->exchange;
    bool entry = (cut % 2) == 0;
    if (OUTSIDE("F3",s->info.op,!=,(entry ? PTRACE_SYSCALL_INFO_ENTRY : PTRACE_SYSCALL_INFO_EXIT)) ||
            (entry && OUTSIDE("F3",s->info.entry.nr,!=,(uint64_t)numbers[cut])) ||
            (!entry && (OUTSIDE("F3",s->info.exit.is_error,!=,0) || ABSENT(l->entry.seq,"matched_entry"))))
        return invalid(EPROTO);
    struct task_view task;
    struct file_view img;
    if (observed_task(l,&task,&img))
        return -1;
    struct subject_image *im = l->subject;
    const struct reviewed_range *site[] = {&im->open,&im->open,&im->sleep,&im->sleep,&im->close,&im->close,&im->exit};
    struct literal_view instruction;
    if (OUTSIDE("F3",s->info.instruction_pointer,<,2) ||
            literal_at(x->subject_proc,im->fd,&im->image,site[cut],s->info.instruction_pointer-2,true,&instruction,&img))
        return -1;
    struct bytes b = payload_buffer();
    struct literal_view literal;
    struct slot slot;
    const struct ref *gen = &x->registration.generation;
    LIT(&b,"{");
    if (cut == OPEN_ENTRY) {
        const uint64_t *a = s->info.entry.args;
        if (OUTSIDE("F3",(int64_t)a[0],!=,AT_FDCWD) ||
            OUTSIDE("F3",a[2],!=,(O_RDONLY|O_CLOEXEC|O_NOFOLLOW)) ||
            OUTSIDE("F3",a[3],!=,0))
            return invalid(EPROTO);
        if (literal_at(x->subject_proc,im->fd,&im->image,&im->path,a[1],false,&literal,&img))
            return -1;
        int cwd = fd_open(x->subject_proc,"cwd",O_DIRECTORY | O_RDONLY | O_CLOEXEC);
        if (cwd < 0)
            return -1;
        struct stat st;
        uint64_t mnt;
        int rc = fd_stat(cwd,&st) || local_mount(cwd,&mnt);
        long closed = K1(close,cwd);
        if (rc ||
            result(closed) < 0)
            return -1;
        if (OUTSIDE("F3",st.st_dev,!=,l->pack->chain[0].stat.st_dev) ||
            OUTSIDE("F3",st.st_ino,!=,l->pack->chain[0].stat.st_ino) ||
            OUTSIDE("F3",mnt,!=,l->pack->chain[0].mount))
            return invalid(ESTALE);
        LIT(&b,"\"cwd\":"); stat_json(&b,&st);
        LIT(&b,",\"cwd_mnt_id\":"); u64_json(&b,mnt);
        LIT(&b,",\"dirfd\":"); i64_json(&b,(int64_t)a[0]);
        LIT(&b,",\"exe\":"); file_json(&b,&img);
        LIT(&b,",\"flags\":"); u64_json(&b,a[2]);
        LIT(&b,",\"mode\":"); u64_json(&b,a[3]);
        LIT(&b,",\"path_literal\":"); literal_json(&b,&literal,"fixture_path",a[1],&img,&im->path);
        LIT(&b,",\"site_map\":"); map_json(&b,&instruction.selected);
    } else if (cut == OPEN_RETURN) {
        if (OUTSIDE("F3",s->info.exit.rval,<,0) ||
            OUTSIDE("F3",s->info.exit.rval,>,INT_MAX))
            return invalid(EPROTO);
        l->slot = (int)s->info.exit.rval;
        if (read_live_slot(l,&l->opened))
            return -1;
        const struct slot *o = &l->opened;
        if (differs_stat(&o->target,&l->pack->leaf.after,SOURCE_SITE) ||
            OUTSIDE("F3",o->mount,!=,l->pack->leaf.mount) ||
            OUTSIDE("F3",o->ino,!=,o->target.st_ino) ||
            OUTSIDE("F3",(o->flags & O_ACCMODE),!=,O_RDONLY) ||
            OUTSIDE("F3",o->cloexec,!=,1))
            return invalid(ESTALE);
        LIT(&b,"\"exe\":"); file_json(&b,&img);
        LIT(&b,",\"site_map\":"); map_json(&b,&instruction.selected);
        LIT(&b,",\"slot\":"); slot_json(&b,o);
        l->open_return_ns = s->stop_ns;
    } else if (cut == SLEEP_ENTRY || cut == SLEEP_RETURN) {
        if (read_live_slot(l,&slot))
            return -1;
        if (differs_slot(&slot,&l->opened,SOURCE_SITE))
            return invalid(ESTALE);
        const uint64_t *a = s->info.entry.args;
        if (entry) {
            if (OUTSIDE("F3",a[0],!=,CLOCK_MONOTONIC) ||
            OUTSIDE("F3",a[1],!=,0) ||
            OUTSIDE("F3",a[3],!=,0))
                return invalid(EPROTO);
            if (literal_at(x->subject_proc,im->fd,&im->image,&im->timespec,a[2],false,&literal,&img))
                return -1;
            LIT(&b,"\"clock_id\":"); u64_json(&b,a[0]); LIT(&b,",");
        } else if (OUTSIDE("F3",s->info.exit.rval,!=,0)) {
            return invalid(EPROTO);
        }
        LIT(&b,"\"exe\":"); file_json(&b,&img);
        LIT(&b,",\"fd\":"); fd_json(&b,gen,&slot);
        if (entry) {
            int64_t times[2];
            if (OUTSIDE("F3",im->timespec.length,!=,sizeof(times)))
                return invalid(EPROTO);
            __builtin_memcpy(times,im->timespec.bytes,sizeof(times));
            if (OUTSIDE("F3",times[0],!=,0) ||
            OUTSIDE("F3",times[1],!=,50000000))
                return invalid(EPROTO);
            LIT(&b,",\"flags\":"); u64_json(&b,a[1]);
            LIT(&b,",\"nsec\":"); i64_json(&b,times[1]);
            LIT(&b,",\"rem_word\":"); u64_json(&b,a[3]);
            LIT(&b,",\"sec\":"); i64_json(&b,times[0]);
        }
        LIT(&b,",\"site_map\":"); map_json(&b,&instruction.selected);
    } else if (cut == CLOSE_ENTRY) {
        struct held_view h;
        if (observe_held(x->subject_proc,x->subject_pidfd,s->tid,l->slot,&h))
            return -1;
        if (OUTSIDE("F3",s->info.entry.args[0],!=,(uint64_t)l->slot) ||
            OUTSIDE("F3",h.arg0,!=,(uint64_t)l->slot) ||
            OUTSIDE("F3",h.nr,!=,__NR_close) ||
            differs_slot(&h.slot,&l->opened,SOURCE_SITE) ||
            OUTSIDE("F3",h.task.tid,!=,(uint64_t)s->tid) ||
            OUTSIDE("F3",s->stop_ns,<,l->open_return_ns) ||
            OUTSIDE("F3",s->stop_ns-l->open_return_ns,<,50000000))
            return invalid(EPROTO);
        /* v7:56,129,145. The outstanding close is matched and stopped.
         * Take the independent cut before appending the held evidence. */
        struct bytes *fields = entrance_fields(); /* v7:56,129,143. */
        LIT(fields,"{\"fd\":"); fd_json(fields,gen,&h.slot);
        LIT(fields,",\"peer_gid\":"); u64_json(fields,x->socket.peer.gid);
        LIT(fields,",\"peer_pid\":"); u64_json(fields,x->socket.peer.pid);
        LIT(fields,",\"peer_socket_ref\":"); ref_json(fields,&x->socket_ref);
        LIT(fields,",\"peer_uid\":"); u64_json(fields,x->socket.peer.uid);
        LIT(fields,",\"proc_syscall_arg0\":"); u64_json(fields,h.arg0);
        LIT(fields,",\"proc_syscall_nr\":"); i64_json(fields,h.nr);
        LIT(fields,",\"task\":"); task_json(fields,&h.task);
        LIT(fields,",\"wait_tid\":"); u64_json(fields,s->tid); LIT(fields,"}");
        if (deadline(x->transfer.run_start,x->transfer.arm_begin,&park_until) ||
            park_at_cut("held_entry",NULL,NULL))
            return -1;
        task = h.task;
        LIT(&b,"\"exe\":"); file_json(&b,&img);
        LIT(&b,",\"fd\":"); fd_json(&b,gen,&h.slot);
        LIT(&b,",\"proc_syscall_arg0\":"); u64_json(&b,h.arg0);
        LIT(&b,",\"proc_syscall_nr\":"); i64_json(&b,h.nr);
        LIT(&b,",\"registration_ref\":"); ref_json(&b,&x->transfer_reader_registration);
    } else if (cut == CLOSE_RETURN) {
        struct interval lookup = {0};
        if (OUTSIDE("F3",l->reader->release_issued,!=,1) ||
            OUTSIDE("F3",s->info.exit.rval,!=,0))
            return invalid(EPROTO);
        if (lookup_closed(l,&lookup) || observed_task(l,&task,&img))
            return -1;
        LIT(&b,"\"fd\":"); fd_json(&b,gen,&l->opened);
        LIT(&b,",\"handle_ref\":"); ref_json(&b,&l->handle);
        LIT(&b,",\"lookup_call\":"); call_json(&b,&lookup,"stat","fd","close_return");
    } else {
        if (OUTSIDE("F3",s->info.entry.args[0],!=,0))
            return invalid(EPROTO);
        LIT(&b,"\"status_arg\":"); u64_json(&b,s->info.entry.args[0]);
    }
    LIT(&b,",\"stop\":"); stop_json(&b,s,true,false,cut == CLOSE_ENTRY,sites[cut],entry ? NULL : &l->entry);
    LIT(&b,",\"stop_ns\":"); u64_json(&b,s->stop_ns);
    if (cut != EXIT_ENTRY) { LIT(&b,",\"task\":"); task_json(&b,&task); }
    if (cut == SLEEP_ENTRY) {
        LIT(&b,",\"timespec_literal\":");
        literal_json(&b,&literal,"sleep_interval",s->info.entry.args[2],&img,&im->timespec);
    }
    LIT(&b,"}");
    if (wait_record(l,s,names[cut],&b,ref,append))
        return -1;
    if (entry)
        l->entry = *ref;
    if (cut == OPEN_RETURN) {
        x->registration.generation = *ref;
        x->registration.slot = l->opened;
    }
    if (cut == CLOSE_RETURN) {
        x->close_return = *ref;
        x->close_return_ns = s->stop_ns;
    }
    if (cut == CLOSE_ENTRY) {
        x->transfer.held = *ref;
        x->transfer.stop_ns = s->stop_ns;
    }
    return 0;
}

/* v7:26-31,53. The kernel may report the newborn before the creator.
 * A pending initial stop does not authorize any resume or target access. */
struct birth_evidence {
    struct stop clone, fork, initial, returned;
    bool have_clone, have_fork, have_initial, have_return, joined;
    struct bound_task child;
    struct stop pending;
    struct proc_stat proc_first;
    bool have_pending;
    uint64_t pending_cursor;
    struct task_view initial_task;
};

int birth_notification(struct reader *r, struct birth_evidence *b, struct stop *s,
                       uint64_t clone_ip, pid_t self)
{
    if (OUTSIDE("F2",s->tid,<=,0) ||
            OUTSIDE("F2",(s->status & 0xff),!=,0x7f) ||
            OUTSIDE("F2",b->joined,!=,0))
        return invalid(EPROTO);
    if (s->tid != r->helper) {
        if (ABSENT(b->have_clone,"clone_entry") ||
            OUTSIDE("F2",b->have_initial,!=,0) ||
            OUTSIDE("F2",s->event,!=,PTRACE_EVENT_STOP) ||
            OUTSIDE("F2",WSTOPSIG(s->status),!=,SIGTRAP) ||
            (b->have_fork && OUTSIDE("F2",s->tid,!=,r->child)))
            return invalid(EPROTO);
        b->initial = *s;
        b->have_initial = true;
        return 0;
    }
    if (s->event == PTRACE_EVENT_FORK) {
        if (ABSENT(b->have_clone,"clone_entry") ||
            OUTSIDE("F2",b->have_fork,!=,0) ||
            reader_event(r,s))
            return invalid(EPROTO);
        b->fork = *s;
        b->have_fork = true;
        if (b->have_initial && OUTSIDE("F2",b->initial.tid,!=,r->child))
            return invalid(EPROTO);
        return 0;
    }
    if (reader_syscall(r,s))
        return -1;
    if (OUTSIDE("F2",s->info.instruction_pointer,!=,clone_ip))
        return measured_native("PTRACE_GET_SYSCALL_INFO",s->info_len);
    if (s->info.op == PTRACE_SYSCALL_INFO_ENTRY) {
        if (OUTSIDE("F2",b->have_clone,!=,0) ||
            OUTSIDE("F2",s->info.entry.nr,!=,__NR_clone) ||
            CONTRADICTS("F2","clone_flags",s->info.entry.args[0],!=,(CLONE_PARENT | SIGCHLD)))
            return measured_native("PTRACE_GET_SYSCALL_INFO",s->info_len);
        b->clone = *s;
        b->have_clone = true;
        return 0;
    }
    long bytes = s->info_len;
    int64_t returned = s->info.exit.rval;
    check_word("F2","duplicate_clone_return",SOURCE_SITE,0,b->have_return,"PTRACE_GET_SYSCALL_INFO",bytes);
    check_word("F2","clone_return_is_error",SOURCE_SITE,0,s->info.exit.is_error,"PTRACE_GET_SYSCALL_INFO",bytes);
    if (returned <= 0 || returned > INT_MAX) {
        wrong_value("F2","positive_clone_pid",SOURCE_SITE,returned <= 0 ? 1 : INT_MAX,returned);
        fault.relation = returned <= 0 ? "<" : ">";
        fault.op = "PTRACE_GET_SYSCALL_INFO";
        fault.returned = true;
        fault.native_rc = bytes;
        save_predicate(EPROTO);
    }
    if (returned == self) {
        wrong_value("F2","distinct_child_pid",SOURCE_SITE,self,returned);
        fault.relation = "==";
        fault.op = "PTRACE_GET_SYSCALL_INFO";
        fault.returned = true;
        fault.native_rc = bytes;
        save_predicate(EPROTO);
    }
    if (b->have_initial)
        check_word("F2","initial_wait_tid",SOURCE_SITE,b->initial.tid,returned,"PTRACE_GET_SYSCALL_INFO",bytes);
    if (b->have_fork)
        check_word("F2","fork_child_pid",SOURCE_SITE,r->child,returned,"PTRACE_GET_SYSCALL_INFO",bytes);
    else {
        MISSING("creator_event","birth_notification",ENODATA);
        save_predicate(ENODATA);
    }
    if (reduce_predicates())
        return -1;
    b->returned = *s;
    b->have_return = true;
    return 0;
}

int join_birth(struct reader *r, struct birth_evidence *b, pid_t self, ino_t pidns, ino_t mntns)
{
    if (ABSENT(b->have_fork,"creator_event") || ABSENT(b->have_return,"clone_return") ||
        ABSENT(b->have_initial,"newborn_stop") || OUTSIDE("F2",b->joined,!=,0) || ABSENT(!r->disarmed,"armed_reader"))
        return invalid(ENODATA);
    if (OUTSIDE("F2",b->initial.tid,!=,(pid_t)b->fork.event_msg) ||
            OUTSIDE("F2",b->returned.info.exit.rval,!=,b->initial.tid) ||
            OUTSIDE("F2",r->child,!=,b->initial.tid))
        return invalid(EPROTO);
    /* v7:30. Recheck the independently opened initial-wait handle. */
    if (sample_task(b->child.proc,b->child.handle,r->child,&b->initial_task) ||
            OUTSIDE("F2",b->initial_task.stat.ticks,!=,b->child.before.ticks) ||
            OUTSIDE("F2",b->initial_task.stat.ppid,!=,(uint64_t)self))
        return invalid(ESTALE);
    const struct task_view *v = &b->initial_task;
    if (OUTSIDE("F2",v->tid,!=,(uint64_t)r->child) ||
            OUTSIDE("F2",v->tgid,!=,v->tid) ||
            OUTSIDE("F2",v->tracer,!=,(uint64_t)self) ||
            OUTSIDE("F2",v->stat.state,!=,'t') ||
            OUTSIDE("F2",v->pidns,!=,pidns) ||
            OUTSIDE("F2",v->mntns,!=,mntns))
        return invalid(EPROTO);
    r->child_handle = b->child.handle;
    b->joined = true;
    /* v7:30-31,129. Caller appends the observation and parks before resume. */
    return 0;
}

struct exec_evidence {
    struct literal_view empty, argv_table, name, site;
    struct inventory before, after;
    struct task_view pre_task, post_task;
    struct file_view pre_image, post_image;
    uint64_t argv[2], former_tid;
    bool entry, event;
};

struct launcher_image {
    int fd;
    struct file_view file;
    struct reviewed_range exec_site, empty, argv, name;
};

int exec_entry(struct reader *r, const struct birth_evidence *birth, struct stop *s,
               const struct launcher_image *im, const struct file_view *subject, struct exec_evidence *v)
{
    if (r->disarmed ||
            !birth->joined ||
            v->entry ||
            OUTSIDE("F2",s->tid,!=,r->child) ||
            reader_syscall(r,s))
        return -1;
    const uint64_t *a = s->info.entry.args;
    if (OUTSIDE("F2",s->info.op,!=,PTRACE_SYSCALL_INFO_ENTRY) ||
            OUTSIDE("F2",s->info.entry.nr,!=,__NR_execveat) ||
            OUTSIDE("F2",a[0],!=,4) ||
            OUTSIDE("F2",a[3],!=,0) ||
            OUTSIDE("F2",a[4],!=,AT_EMPTY_PATH) ||
            OUTSIDE("F2",s->info.instruction_pointer,<,2))
        return invalid(EPROTO);
    int dir = birth->child.proc;
    if (sample_task(dir,r->child_handle,r->child,&v->pre_task) ||
            differs_stat(&v->pre_task.exe,&im->file.after,SOURCE_SITE) ||
            literal_at(dir,im->fd,&im->file,&im->exec_site,s->info.instruction_pointer-2,true,&v->site,&v->pre_image) ||
            literal_at(dir,im->fd,&im->file,&im->empty,a[1],false,&v->empty,&v->pre_image) ||
            literal_at(dir,im->fd,&im->file,&im->argv,a[2],false,&v->argv_table,&v->pre_image))
        return -1;
    if (OUTSIDE("F2",im->empty.length,!=,1) ||
            OUTSIDE("F2",im->empty.bytes[0],!=,0) ||
            OUTSIDE("F2",im->argv.length,!=,sizeof(v->argv)))
        return invalid(EPROTO);
    __builtin_memcpy(v->argv,im->argv.bytes,sizeof(v->argv));
    if (OUTSIDE("F2",v->argv[1],!=,0) ||
            OUTSIDE("F2",im->name.length,!=,sizeof("b4-fixture-subject")) ||
            differs_bytes(im->name.bytes,"b4-fixture-subject",im->name.length,SOURCE_SITE))
        return invalid(EPROTO);
    if (literal_at(dir,im->fd,&im->file,&im->name,v->argv[0],false,&v->name,&v->pre_image) ||
        inventory_slots(dir,false,&v->before))
        return -1;
    const struct slot *slot = &v->before.slots[0];
    if (OUTSIDE("F2",v->before.count,!=,1) ||
            OUTSIDE("F2",slot->number,!=,4) ||
            OUTSIDE("F2",slot->cloexec,!=,1) ||
            differs_stat(&slot->target,&subject->after,SOURCE_SITE) ||
            OUTSIDE("F2",slot->mount,!=,subject->mount) ||
            OUTSIDE("F2",slot->ino,!=,subject->after.st_ino))
        return invalid(EPROTO);
    v->entry = true;
    /* v7:30-31,129. Caller appends the observation and parks before resume. */
    return 0;
}

int exec_event(struct reader *r, const struct birth_evidence *birth, struct stop *s,
               const struct subject_image *im, struct exec_evidence *v)
{
    if (ABSENT(birth->joined,"birth_join") ||
            ABSENT(v->entry,"exec_entry") ||
            OUTSIDE("F2",v->event,!=,0) ||
            OUTSIDE("F2",s->tid,!=,r->child) ||
            OUTSIDE("F2",s->event,!=,PTRACE_EVENT_EXEC) ||
            reader_event(r,s))
        return invalid(EPROTO);
    v->former_tid = s->event_msg;
    if (sample_task(birth->child.proc,r->child_handle,r->child,&v->post_task) ||
        inventory_slots(birth->child.proc,false,&v->after) || hash_file(im->fd,&v->post_image,im->image.bytes))
        return -1;
    if (OUTSIDE("F2",v->former_tid,!=,(uint64_t)s->tid) ||
            OUTSIDE("F2",v->after.count,!=,0) ||
            differs_stat(&v->post_task.exe,&im->image.after,SOURCE_SITE) ||
            differs_bytes(v->post_image.sha256,im->image.sha256,64,SOURCE_SITE) ||
            OUTSIDE("F2",v->post_task.stat.ticks,!=,birth->initial_task.stat.ticks))
        return invalid(ESTALE);
    v->event = true;
    /* v7:30-31,129. Caller appends the observation and parks before resume. */
    return 0;
}

/* v7:54-58,143-164. Called with a joined, post-exec subject and the
 * driver/peers parked at the appropriate custody cut. A caller must
 * complete each named inter-principal barrier before supplying the next
 * continuation. No generic trace_step is allowed on a held close. */
int advance_subject(struct lifetime *l, struct stop *s, enum subject_cut cut,
                    struct ref *stop, struct interval *append)
{
    if (ABSENT(!l->reader->disarmed,"armed_reader") || ABSENT(!l->exchange->veto,"live_holder") || ABSENT(l->reader->seized,"seized_tracee"))
        return invalid(ECANCELED);
    int rc = observe_subject_cut(l,s,cut,stop,append);
    if (rc)
        l->reader->disarmed = true;
    return rc;
}

int continue_subject(struct lifetime *l, const struct stop *s, enum subject_cut cut,
                     const struct ref *stop_ref, struct ref *resume)
{
    const char *purpose = "trace_step";
    if (cut == SLEEP_RETURN)
        purpose = "arm_after_sleep";
    if (cut == CLOSE_ENTRY) {
        if (ABSENT(l->exchange->received_ref.seq,"response_ref") || ABSENT(l->exchange->transfer.consume_durable.seq,"consume_durable_ref"))
            return invalid(ENODATA);
        purpose = "release_close";
    }
    int rc = subject_resume(l,s,stop_ref,purpose,resume);
    if (rc)
        l->reader->disarmed = true;
    return rc;
}

/* v7:28,129,144. These barrier operations are supplied by the parked
 * principals. The wait loop cannot advance an outstanding stop until the
 * required custody and registration evidence has returned. */
struct parked_operations {
    int (*register_fd)(struct lifetime *);
    int (*helper_stop)(struct lifetime *, struct stop *);
};

static int next_subject(struct lifetime *l, const struct parked_operations *barriers,
                        uint64_t until, struct stop *s)
{
    for (;;) {
        uint64_t now;
        if (clock_word(CLOCK_MONOTONIC,&now))
            return -1;
        if (now >= until)
            return EXPIRED(__func__,now,until);
        short ready;
        int poll_rc = poll_handle(l->exchange->peer_pidfd,&ready);
        if (poll_rc || ready) {
            l->exchange->veto = true;
            if (poll_rc >= 0) {
                channel_loss = true;
                loss_operation = "poll";
                struct clock_sample seen;
                if (!take_clock(&seen)) loss_detection = seen;
            }
            return poll_rc < 0 ? -1 : missing_live_poll("live_holder",SOURCE_SITE,l->exchange->peer_pidfd,poll_rc,ready);
        }
        /* v7:168-170. This successful poll proves liveness through at least
         * its monotonic lower bound, including polls after release. */
        l->exchange->last_live = now;
        int rc = reader_next_stop(s);
        if (rc < 0)
            return -1;
        if (!rc)
            continue;
        if (s->tid == l->reader->child)
            return 0;
        if (OUTSIDE("F3",s->tid,!=,l->reader->helper))
            return invalid(EPROTO);
        if (!barriers->helper_stop || barriers->helper_stop(l,s))
            return -1;
    }
}

/* v7:158,168. Await the one packet or a known veto within the original
 * budget. A ready peer pidfd wins even when the socket is also readable. */
static int await_packet(struct peer_exchange *x, uint64_t until)
{
    return await_readable(x->socket.connection,x->peer_pidfd,until); /* v7:158,168 */
}

int trace_subject(struct lifetime *l, const struct parked_operations *barriers,
                  struct stop *first, struct child_account *child)
{
    struct peer_exchange *x = l->exchange;
    struct reader *r = l->reader;
    if (ABSENT(barriers,"custody_barriers") || ABSENT(barriers->register_fd,"registration_operation") ||
        ABSENT(r->seized,"seized_tracee") || ABSENT(!r->disarmed,"armed_reader") ||
        ABSENT(!x->veto,"live_holder") || OUTSIDE("F2",first->tid,!=,r->child))
        return invalid(EINVAL);
    uint64_t run_limit;
    if (OUTSIDE("F5",x->transfer.run_start,>,UINT64_MAX-UINT64_C(10000000000)) ||
        __builtin_add_overflow(x->transfer.run_start,UINT64_C(10000000000),&run_limit))
        return invalid(EOVERFLOW);
    uint64_t stop_limit = run_limit;
    struct stop s = *first;
    struct ref ref, resume;
    struct interval append = {0};
    for (enum subject_cut cut = OPEN_ENTRY; cut <= EXIT_ENTRY; ++cut) {
        if (cut != OPEN_ENTRY && next_subject(l,barriers,stop_limit,&s))
            goto disarm;
        if (advance_subject(l,&s,cut,&ref,&append))
            goto disarm;
        if (cut == SLEEP_ENTRY && barriers->register_fd(l))
            goto disarm;
        if (cut == CLOSE_ENTRY) {
            if (send_ack(x,&append) || await_packet(x,stop_limit) || receive_response(x))
                goto disarm;
        }
        if (continue_subject(l,&s,cut,&ref,&resume))
            goto disarm;
        if (cut == SLEEP_RETURN && deadline(x->transfer.run_start,x->transfer.arm_begin,&stop_limit))
            goto disarm;
        if (cut == CLOSE_ENTRY)
            stop_limit = run_limit;
    }
    if (next_subject(l,barriers,run_limit,&s) || OUTSIDE("F3",s.event,!=,PTRACE_EVENT_EXIT) ||
        reader_event(r,&s))
        goto disarm;
    struct bytes b = payload_buffer();
    LIT(&b,"{\"stop\":"); stop_json(&b,&s,false,true,false,NULL,NULL);
    LIT(&b,",\"stop_ns\":"); u64_json(&b,s.stop_ns); LIT(&b,"}");
    if (wait_record(l,&s,"exit_event",&b,&ref,&append) || OUTSIDE("F3",s.event_msg,!=,0) ||
        subject_resume(l,&s,&ref,"exit_only",&resume))
        goto disarm;
    for (;;) {
        int rc = account_terminal(child,&x->stream,run_limit);
        if (rc < 0)
            goto disarm;
        if (rc == 1)
            break;
    }
    if (child->observed.si_code == CLD_EXITED && !child->observed.si_status && !child->status)
        return 0;
    if (OUTSIDE("F3",child->observed.si_code,!=,CLD_EXITED) ||
        OUTSIDE("F3",child->observed.si_status,!=,0) || OUTSIDE("F3",child->status,!=,0))
        child->wait_fault = fault;
    errno = EPROTO;
disarm:
    r->disarmed = true;
    return -1;
}

/* v7:24,29-31,43-55. Use the prepare manifest's opcode and literal
 * ranges. Never fetch pointed-to bytes out of either task's memory. */
struct measurement { /* v7:11,24-31,144 */
    struct principal_run run; /* v7:11,24-31,144 */
    struct reader r; /* v7:11,24-31,144 */
    struct lifetime life; /* v7:11,24-31,144 */
    struct subject_image subject; /* v7:11,24-31,144 */
    struct launcher_image launcher; /* v7:11,24-31,144 */
    struct reviewed_range clone; /* v7:11,24-31,144 */
    uint64_t clone_ip, until; /* v7:11,24-31,144 */
    unsigned char path[sizeof("docs/acceptance/w3/w23cand-host/qualification.pack")]; /* v7:11,24-31,144 */
    unsigned char sleep_words[16], exec_name[sizeof("b4-fixture-subject")], empty[1], argv_words[16]; /* v7:11,24-31,144 */
    struct pack_pin pack; /* v7:11,24-31,144 */
    char manifest_hash[65], readiness_hash[65]; /* v7:11,24-31,144 */
    struct bound_task helper; /* v7:11,24-31,144 */
    struct parked_task gated; /* v7:11,24-31,144 */
    struct file_view holder_image; /* v7:11,24-31,144 */
    struct birth_evidence birth; /* v7:11,24-31,144 */
    struct exec_evidence exec; /* v7:11,24-31,144 */
    struct child_account children[2]; /* v7:11,24-31,144 */
    struct ref gate_read, clone_entry, fork, initial, returned, joined, exec_ref; /* v7:11,24-31,144 */
    const struct task_view *suffix_task; /* v7:11,24-31,144 */
}; /* v7:11,24-31,144 */

static int range_at(struct view table, const char *key, struct reviewed_range *range, /* v7:31,54-55 */
                    unsigned char *storage, size_t cap, uint64_t *ip) /* v7:31,54-55 */
{ /* v7:31,54-55 */
    static const unsigned char opcode[] = {0x0f,0x05}; /* v7:31,54-55 */
    struct view v, hex; /* v7:31,54-55 */
    if (member(table,key,&v) || uint_field(v,"offset",&range->offset)) /* v7:31,54-55 */
        return -1; /* v7:31,54-55 */
    if (!storage) { /* v7:31,54-55 */
        uint64_t address, end; /* v7:31,54-55 */
        if (text_field(v,"hex","0f05") ||
            uint_field(v,"address",&address) ||
            uint_field(v,"ip",&end) ||
            OUTSIDE("F3",address,>,UINT64_MAX-2) ||
            OUTSIDE("F3",end,!=,address+2)) /* v7:31,54-55 */
            return invalid(EBADMSG); /* v7:31,54-55 */
        if (ip) /* v7:31,54-55 */
            *ip = end;
        range->bytes = opcode; /* v7:31,54-55 */
        range->length = sizeof(opcode); /* v7:31,54-55 */
        return 0; /* v7:31,54-55 */
    } /* v7:31,54-55 */
    if (uint_field(v,"length",&range->length) ||
            !range->length ||
            OUTSIDE("F3",range->length,>,cap) ||
            member(v,"hex",&hex) ||
            OUTSIDE("F3",hex.n,!=,2*range->length+2) ||
            OUTSIDE("F3",*hex.p,!=,'"')) /* v7:31,54-55 */
        return invalid(EBADMSG); /* v7:31,54-55 */
    for (size_t i = 0; i < range->length; ++i) { /* v7:31,54-55 */
        uint64_t byte; /* v7:31,54-55 */
        char pair[] = {hex.p[1+2*i],hex.p[2+2*i],0}; /* v7:31,54-55 */
        const char *digits = pair; /* v7:31,54-55 */
        if (number(&digits,16,&byte) || OUTSIDE("F6",digits-pair,!=,2)) /* v7:31,54-55 */
            return invalid(EBADMSG); /* v7:31,54-55 */
        storage[i] = byte; /* v7:31,54-55 */
    } /* v7:31,54-55 */
    range->bytes = storage; /* v7:31,54-55 */
    return 0; /* v7:31,54-55 */
} /* v7:31,54-55 */

static int reviewed_images(struct measurement *m, struct inputs *in, struct view *manifest) /* v7:24,31,54-55 */
{ /* v7:24,31,54-55 */
    struct view images, subject, launcher, sites, literals; /* v7:24,31,54-55 */
    if (read_manifest(in->build,manifest) || member(*manifest,"images",&images) || /* v7:24,31,54-55 */
        member(images,"subject",&subject) || member(images,"launcher",&launcher) || /* v7:24,31,54-55 */
        member(subject,"sites",&sites) || member(subject,"literals",&literals)) /* v7:24,31,54-55 */
        return -1; /* v7:24,31,54-55 */
    int holder = fd_open(in->build,"holder",READONLY); /* v7:24,31,54-55 */
    if (holder < 0 ||
            confirm_image(images,"holder",holder,&m->holder_image) ||
            fd_close(holder)) /* v7:24,31,54-55 */
        return -1; /* v7:24,31,54-55 */
    struct subject_image *s = &m->subject; /* v7:24,31,54-55 */
    s->image = in->subject; /* v7:24,31,54-55 */
    s->fd = SUBJECT_IMAGE; /* v7:24,31,54-55 */
    if (range_at(sites,"subject_openat",&s->open,NULL,0,NULL) ||
            range_at(sites,"subject_close",&s->close,NULL,0,NULL) ||
            range_at(sites,"subject_sleep",&s->sleep,NULL,0,NULL) ||
            range_at(sites,"subject_exit",&s->exit,NULL,0,NULL) ||
            range_at(literals,"fixture_path",&s->path,m->path,sizeof(m->path),NULL) ||
            range_at(literals,"sleep_interval",&s->timespec,m->sleep_words,sizeof(m->sleep_words),NULL) ||
            OUTSIDE("F3",s->path.length,!=,sizeof(m->path)) ||
            differs_bytes(s->path.bytes,"docs/acceptance/w3/w23cand-host/qualification.pack",sizeof(m->path),SOURCE_SITE) ||
            member(launcher,"sites",&sites) ||
            member(launcher,"literals",&literals)) /* v7:24,31,54-55 */
        return -1; /* v7:24,31,54-55 */
    struct launcher_image *l = &m->launcher; /* v7:24,31,54-55 */
    l->file = in->launcher; /* v7:24,31,54-55 */
    l->fd = LAUNCHER_IMAGE; /* v7:24,31,54-55 */
    return range_at(sites,"launcher_clone",&m->clone,NULL,0,&m->clone_ip) || /* v7:24,31,54-55 */
           range_at(sites,"launcher_exec",&l->exec_site,NULL,0,NULL) || /* v7:24,31,54-55 */
           range_at(literals,"subject_name",&l->name,m->exec_name,sizeof(m->exec_name),NULL) || /* v7:24,31,54-55 */
           range_at(literals,"exec_path",&l->empty,m->empty,sizeof(m->empty),NULL) || /* v7:24,31,54-55 */
           range_at(literals,"subject_argv",&l->argv,m->argv_words,sizeof(m->argv_words),NULL) ? -1 : 0; /* v7:24,31,54-55 */
} /* v7:24,31,54-55 */

/* design choice: v7:45,112,268. Freeze the five public directory
 * identities in operand.pin_chain in root-to-leaf order. */
static int pin_public_input(struct measurement *m, struct view manifest, struct view operand) /* v7:43-45,112 */
{ /* v7:43-45,112 */
    struct view chain, fixture, st; /* v7:43-45,112 */
    if (member(operand,"pin_chain",&chain) ||
            OUTSIDE("F3",chain.n,<,2) ||
            OUTSIDE("F1",chain.p[0],!=,'[') ||
            member(manifest,"fixture",&fixture) ||
            member(fixture,"stat",&st) ||
            digest_field(manifest,"fixture_manifest_sha256",m->manifest_hash) ||
            digest_field(manifest,"fixture_readiness_sha256",m->readiness_hash)) /* v7:43-45,112 */
        return -1; /* v7:43-45,112 */
    struct input list = {chain.p+1,chain.p+chain.n-1}; /* v7:43-45,112 */
    struct dir_identity dirs[5] = {0}; /* v7:43-45,112 */
    for (unsigned i = 0; i < 5; ++i) { /* v7:43-45,112 */
        struct view item, stat; /* v7:43-45,112 */
        uint64_t uid, mode; /* v7:43-45,112 */
        if ((i && (delimiter(&list,','))) ||
            scan_value(&list,0,&item) ||
            member(item,"stat",&stat) ||
            uint_field(item,"mnt_id",&dirs[i].mount) ||
            uint_field(stat,"dev",&dirs[i].stat.st_dev) ||
            uint_field(stat,"ino",&dirs[i].stat.st_ino) ||
            uint_field(stat,"mode",&mode) ||
            OUTSIDE("F3",mode,>,UINT_MAX) ||
            uint_field(stat,"uid",&uid) ||
            OUTSIDE("F3",uid,!=,1000)) /* v7:43-45,112 */
            return invalid(EBADMSG); /* v7:43-45,112 */
        dirs[i].stat.st_mode = mode; /* v7:43-45,112 */
        dirs[i].stat.st_uid = uid; /* v7:43-45,112 */
    } /* v7:43-45,112 */
    struct file_view frozen = {0}; /* v7:43-45,112 */
    struct stat *f = &frozen.before; /* v7:43-45,112 */
    uint64_t mode, size, sec, nsec; /* v7:43-45,112 */
    if (OUTSIDE("F1",(size_t)(list.end-list.p),!=,0) || uint_field(st,"dev",&f->st_dev) || uint_field(st,"ino",&f->st_ino) || /* v7:43-45,112 */
        uint_field(st,"mode",&mode) || /* v7:43-45,112 */
        uint_field(st,"size",&size) || /* v7:43-45,112 */
        uint_field(st,"mtime_sec",&sec) || uint_field(st,"mtime_nsec",&nsec) || /* v7:43-45,112 */
        uint_field(fixture,"bytes",&frozen.bytes) ||
        uint_field(fixture,"mnt_id",&frozen.mount) || digest_field(fixture,"sha256",frozen.sha256)) /* v7:43-45,112 */
        return -1; /* v7:43-45,112 */
    f->st_mode = mode; /* v7:43-45,112 */
    f->st_size = size; /* v7:43-45,112 */
    f->st_mtim = (struct timespec){.tv_sec=sec,.tv_nsec=nsec}; /* v7:43-45,112 */
    int root = fd_open(AT_FDCWD,".",DIRECTORY); /* v7:43-45,112 */
    if (root < 0) /* v7:43-45,112 */
        return -1; /* v7:43-45,112 */
    m->pack.prepare_mount = frozen.mount;
    int rc = pin_pack(root,dirs,&frozen,m->manifest_hash,m->readiness_hash,NULL,&m->pack); /* v7:43-45,112 */
    if (m->pack.leaf.sha256[0]) {
        m->run.have_leaf_mount = true;
        m->run.prepare_leaf_mount = frozen.mount;
        m->run.run_leaf_mount = m->pack.leaf.mount;
    }
    long closed = K1(close,root); /* v7:43-45,112 */
    return rc ? rc : (int)result(closed); /* v7:43-45,112 */
} /* v7:43-45,112 */

/* v7:28-31,53,58,116-122. Only classified, referenced stops of the
 * bootstrap helper and the joined, pre-exec child enter this continuation.
 * The subject close can only be released by subject_resume. */
static int bootstrap_step(struct measurement *m, const struct stop *stop, const struct ref *ref, /* v7:28-31,116,122 */
                          bool exiting) /* v7:28-31,116,122 */
{ /* v7:28-31,116,122 */
    struct child_account *account = &m->children[stop->tid == m->r.helper ? 0 : 1];
    if (ABSENT(!m->r.disarmed,"armed_reader") || ABSENT(m->r.seized,"seized_helper") || (stop->tid != m->r.helper && /* v7:28-31,116,122 */
        (OUTSIDE("F2",stop->tid,!=,m->r.child) || ABSENT(m->birth.joined,"birth_join") || OUTSIDE("F2",m->exec.event,!=,0))) || /* v7:28-31,116,122 */
        (exiting && (OUTSIDE("F2",stop->event,!=,PTRACE_EVENT_EXIT) ||
                     OUTSIDE("F2",account->exit_attempted,!=,false) ||
                     ABSENT(account->stop_pending,"outstanding_exit_stop") ||
                     differs_ref(ref,&account->exit_event,SOURCE_SITE)))) /* v7:28-31,116,122 */
        return invalid(EPROTO); /* v7:28-31,116,122 */
    struct interval io = {0}; /* v7:28-31,116,122 */
    if (take_clock(&io.begin))
        return -1;
    if (io.begin.m1 >= m->until)
        return EXPIRED(__func__,io.begin.m1,m->until); /* v7:28-31,116,122 */
    long request = exiting ? PTRACE_CONT : PTRACE_SYSCALL; /* v7:28-31,116,122 */
    long rc = exiting ? reader_exit_only(&m->r,stop) : result(K4(ptrace,request,stop->tid,0,0)); /* v7:28-31,116,122 */
    int ended = end_call(&io,rc < 0 ? -errno : rc);
    account->continuation_request = request;
    if (exiting) account->exit_attempted = true;
    account->continuation = io;
    if (!rc)
        account->stop_pending = false;
    struct bytes b = payload_buffer(); /* v7:28-31,116,122 */
    resume_data(&b,&io,exiting ? "exit_only" : "setup",stop->tid,ref,request,NULL,NULL); /* v7:28-31,116,122 */
    struct ref resume; /* v7:28-31,116,122 */
    if (!io.timed || log_wait(&m->run.exchange.stream,account,"resume",&b,&io,&resume)) /* v7:28-31,116,122 */
        return -1; /* v7:28-31,116,122 */
    return ended ? -1 : 0; /* v7:28-31,116,122 */
} /* v7:28-31,116,122 */

static int wait_stop(struct measurement *m, struct stop *s) /* v7:28-31,116 */
{ /* v7:28-31,116 */
    for (;;) { /* v7:28-31,116 */
        uint64_t now; /* v7:28-31,116 */
        if (clock_word(CLOCK_MONOTONIC,&now))
            return -1;
        if (now >= m->until)
            return EXPIRED(__func__,now,m->until); /* v7:28-31,116 */
        *s = (struct stop){0};
        int rc = reader_next_stop(s); /* v7:28-31,116 */
        if (rc) /* v7:28-31,116 */
            return rc < 0 ? -1 : 0; /* v7:28-31,116 */
    } /* v7:28-31,116 */
} /* v7:28-31,116 */

/* v7:53,98,102-104,116. Keep actual notification order on one wait
 * cursor. Before enrollment each pending TID has its own task sequence. */
static int bootstrap_record(struct measurement *m, const char *kind, struct stop *s, /* v7:98,102-104,116-118 */
                            const char *site, const struct ref *entry, struct bytes *b, struct ref *out) /* v7:98,102-104,116-118 */
{ /* v7:98,102-104,116-118 */
    bool syscall = s->info_len > 0; /* v7:98,102-104,116-118 */
    bool msg = s->have_msg; /* v7:98,102-104,116-118 */
    if (b->used > 1) /* v7:98,102-104,116-118 */
        LIT(b,","); /* v7:98,102-104,116-118 */
    LIT(b,"\"stop\":"); stop_json(b,s,syscall,msg,false,site,entry); /* v7:98,102-104,116-118 */
    LIT(b,",\"stop_ns\":"); u64_json(b,s->stop_ns); /* v7:98,102-104,116-118 */
    if (m->suffix_task) { /* v7:98,102-104,116-118 */
        LIT(b,",\"task\":"); task_json(b,m->suffix_task); /* v7:98,102-104,116-118 */
        m->suffix_task = NULL; /* v7:98,102-104,116-118 */
    } /* v7:98,102-104,116-118 */
    LIT(b,"}"); /* v7:98,102-104,116-118 */
    struct enrolled_stream *stream = &m->run.exchange.stream; /* v7:98,102-104,116-118 */
    const struct birth *enrolled = s->tid == m->r.helper ? m->children[0].birth :
                                   s->tid == m->r.child ? stream->subject : NULL; /* v7:98,102-104,116-118 */
    uint64_t *seq = s->tid == m->r.child && enrolled ? &stream->task_seq : /* v7:98,102-104,116-118 */
        (s->tid == m->r.helper ? &m->children[0].task_sequence : &m->children[1].task_sequence); /* v7:98,102-104,116-118 */
    struct origin origin = {.source="reader_wait",.actor=stream->actor,.subject=enrolled, /* v7:98,102-104,116-118 */
        .has_tid=true,.tid=s->tid,.task_seq=*seq+1,.cursor_start=m->life.wait_cursor, /* v7:98,102-104,116-118 */
        .cursor_end=m->life.wait_cursor+1,.from=s->stop_ns,.through=s->stop_ns,.clock=s->clock}; /* v7:98,102-104,116-118 */
    struct interval append = {0}; /* v7:98,102-104,116-118 */
    if (append_original(&m->run.journal,kind,&origin,b,&append,out)) /* v7:98,102-104,116-118 */
        return -1; /* v7:98,102-104,116-118 */
    have_unframed_wait = false;
    ++*seq; /* v7:98,102-104,116-118 */
    ++m->life.wait_cursor;
    if (m->birth.have_pending && m->birth.pending_cursor == origin.cursor_start)
        m->birth.have_pending = false;
    struct child_account *child = &m->children[s->tid == m->r.helper ? 0 : 1];
    child->outstanding = *out;
    child->stop_pending = true;
    child->raw_stop = s->status;
    if (s->event == PTRACE_EVENT_EXIT)
        child->exit_event = *out; /* v7:98,102-104,116-118 */
    return 0; /* v7:98,102-104,116-118 */
} /* v7:98,102-104,116-118 */

/* v7:174-188. Bind kill and wait separately. Even a successful signal
 * does not entitle the reader to consume a terminal in the ptrace loop. */
/* v7:174,184-186. Resume only an outstanding classified exit stop, once. */
static int drain_exit(struct reader *r, struct child_account *c, const struct stop *s,
                      struct enrolled_stream *log, uint64_t cutoff)
{
    struct interval call = {0};
    if (CONTRADICTS("F2","exit_only_attempt_spent",c->exit_attempted,!=,false))
        return invalid(EPROTO);
    if (take_clock(&call.begin)) return -1;
    if (call.begin.m1 >= cutoff) return EXPIRED("exit_only",call.begin.m1,cutoff);
    c->exit_attempted = true;
    long rc = reader_exit_only(r,s);
    int ended = end_call(&call,rc < 0 ? -errno : rc);
    c->continuation = call;
    c->continuation_request = PTRACE_CONT;
    if (!rc) c->stop_pending = false;
    if (!log || !call.timed || !c->exit_event.seq) return ended;
    int saved = errno;
    struct bytes b = payload_buffer();
    struct ref ref;
    resume_data(&b,&call,"exit_only",s->tid,&c->exit_event,PTRACE_CONT,NULL,NULL);
    if (log_wait(log,c,"resume",&b,&call,&ref))
        return -1;
    return ended ? invalid(saved) : 0;
}

static int drain_known(struct measurement *m, struct enrolled_stream *stream, const struct cleanup *cleanup)
{
    struct reader *r = &m->r;
    struct child_account *children = m->children;
    const size_t count = 2;
    if (!cleanup->disarmed)
        return MISSING("disarm","drain_known",EINVAL);
    r->disarmed = true;
    int first_error = 0;
    for (size_t i = 0; i < count; ++i) {
        struct child_account *c = &children[i];
        if (c->pidfd < 0 || c->reaped)
            continue;
        if (CONTRADICTS("F2","cleanup_pid",c->pid,!=,i ? r->child : r->helper)) {
            c->wait_fault = fault;
            if (!first_error) first_error = EPROTO;
            continue;
        }
        if (!c->reaped && !c->inspected && !c->kill_attempted &&
            signal_bound(c,c->identity.seq ? stream : NULL,cleanup->until) && !first_error)
            first_error = errno;
        if (c->stop_pending && c->exit_event.seq && !c->exit_attempted &&
            same_ref(&c->outstanding,&c->exit_event)) {
            struct stop exit = {.tid=c->pid,.status=c->raw_stop,.event=PTRACE_EVENT_EXIT};
            if (drain_exit(r,c,&exit,stream,cleanup->until) && !first_error) first_error = errno;
        }
    }
    for (;;) {
        uint64_t now;
        if (clock_word(CLOCK_MONOTONIC,&now))
            return -1;
        if (now >= cleanup->until)
            return EXPIRED("drain_known",now,cleanup->until);
        size_t remaining = 0;
        for (size_t i = 0; i < count; ++i) {
            struct child_account *c = &children[i];
            if (c->reaped || c->pidfd < 0 || c->wait_fault.class_id)
                continue;
            int rc = account_terminal(c,stream,cleanup->until);
            if (rc < 0 && !first_error)
                first_error = errno;
            if (!c->reaped)
                ++remaining;
        }
        if (!remaining)
            return first_error ? invalid(first_error) : 0;
        struct stop s = {0};
        int got = next_stop(&s,children,count,cleanup->until);
        if (!got)
            continue;
        if (got < 0)
            return -1;
        if (outside_set("owned_wait_tid",SOURCE_SITE,s.tid,(long[]){r->helper,r->child},r->child ? 2 : 1)) {
            fault.op = "waitpid"; fault.native_rc = s.tid; fault.returned = true;
            if (stream) {
                struct ref ref;
                record_fault(&m->run,&fault,&last_native_failure,&last_completed,
                             EPROTO,&s.clock,cleanup,&ref);
            }
            return invalid(EPROTO);
        }
        struct child_account *c = NULL;
        for (size_t i=0; i<count; ++i)
            if (children[i].pid == s.tid)
                c = &children[i];
        if (!c)
            return MISSING("owned_child","drain_known",ENODATA);
        c->stop_pending = true;
        c->raw_stop = s.status;
        c->outstanding = (struct ref){0};
        if (s.event != PTRACE_EVENT_EXIT || !WIFSTOPPED(s.status) || WSTOPSIG(s.status) != SIGTRAP) {
            /* Pending non-exit stop stays held. SIGKILL and the pidfd wait
             * determine the outcome. There is no normal continuation. */
            if (stream) {
                struct ref ref;
                char raw[512];
                struct fields known;
                fields_start(&known,raw,sizeof(raw));
                field_text(&known,"design","v7:104,174,184-186");
                field_int(&known,"wait_tid",s.tid);
                field_int(&known,"raw_status",s.status);
                field_uint(&known,"event_code",s.event);
                field_uint(&known,"cleanup_deadline_ns",cleanup->until);
                LIT(&known.data,"]");
                const struct birth *enrolled = s.tid == r->child ? stream->subject : m->children[0].birth;
                uint64_t *seq = s.tid == r->child && enrolled ? &stream->task_seq :
                    s.tid == r->helper ? &m->children[0].task_sequence : &m->children[1].task_sequence;
                struct origin wait = {.source="reader_wait",.actor=stream->actor,.subject=enrolled,
                    .has_tid=true,.tid=s.tid,.task_seq=*seq+1,.cursor_start=m->life.wait_cursor,
                    .cursor_end=m->life.wait_cursor+1,.from=s.stop_ns,.through=s.stop_ns,.clock=s.clock};
                struct refusal missing = {.class_id="B2",.predicate="exit_stop",.source="reader_wait",
                    .operation="waitpid",.cut="cleanup",.known={raw,known.data.used},.wait_origin=&wait,
                    .last_good=&m->run.journal.tip,.last_cursor=m->life.wait_cursor,
                    .known_interval=true,.unknown_from=s.stop_ns,.unknown_through=s.stop_ns,
                    .returned=true,.rc=s.tid};
                if (known.data.error || refusal_record(stream,false,&missing,&s.clock,&ref))
                    return -1;
                ++*seq;
                ++m->life.wait_cursor;
                c->outstanding = ref;
                have_unframed_wait = false;
            }
            if (!first_error)
                first_error = ENODATA;
            continue;
        }
        if (reader_event(r,&s))
            return -1;
        if (stream) {
            struct bytes b = payload_buffer();
            LIT(&b,"{");
            struct ref event;
            m->suffix_task = NULL;
            if (bootstrap_record(m,"exit_event",&s,NULL,NULL,&b,&event))
                return -1;
        }
        if (drain_exit(r,c,&s,stream,cleanup->until) && !first_error)
            first_error = errno;
    }
}

static int simple_stop(struct measurement *m, struct stop *s, const char *kind, /* v7:116 */
                       const char *site, const struct ref *entry, struct ref *out) /* v7:116 */
{ /* v7:116 */
    struct bytes b = payload_buffer(); /* v7:116 */
    LIT(&b,"{"); /* v7:116 */
    return bootstrap_record(m,kind,s,site,entry,&b,out); /* v7:116 */
} /* v7:116 */

static int gated_prefix(struct measurement *m, const struct stop *interrupt, const struct ref *ref) /* v7:27-28,116,129 */
{ /* v7:27-28,116,129 */
    /* v7:27-28,116. INTERRUPT of a blocked read may yield a restarted
     * read entry before its successful exit. Keep whichever was observed. */
    if (bootstrap_step(m,interrupt,ref,false)) /* v7:27-28,116,129 */
        return -1; /* v7:27-28,116,129 */
    struct stop s; /* v7:27-28,116,129 */
    struct ref read = m->gate_read, returned, close; /* v7:27-28,116,129 */
    if (wait_stop(m,&s) ||
            OUTSIDE("F2",s.tid,!=,m->r.helper) ||
            reader_syscall(&m->r,&s)) /* v7:27-28,116,129 */
        return -1; /* v7:27-28,116,129 */
    if (s.info.op == PTRACE_SYSCALL_INFO_ENTRY) { /* v7:27-28,116,129 */
        if (OUTSIDE("F2",s.info.entry.nr,!=,__NR_read) ||
            OUTSIDE("F2",s.info.entry.args[0],!=,3) ||
            OUTSIDE("F2",s.info.entry.args[2],!=,1) ||
            simple_stop(m,&s,"stop","launcher_gate_read",NULL,&read) ||
            bootstrap_step(m,&s,&read,false) ||
            wait_stop(m,&s) ||
            OUTSIDE("F2",s.tid,!=,m->r.helper) ||
            reader_syscall(&m->r,&s)) /* v7:27-28,116,129 */
            return invalid(EPROTO); /* v7:27-28,116,129 */
    } /* v7:27-28,116,129 */
    if (OUTSIDE("F2",s.info.op,!=,PTRACE_SYSCALL_INFO_EXIT) ||
            OUTSIDE("F2",s.info.exit.is_error,!=,0) ||
            OUTSIDE("F2",s.info.exit.rval,!=,1) ||
            simple_stop(m,&s,"stop",NULL,&read,&returned) ||
            bootstrap_step(m,&s,&returned,false) ||
            wait_stop(m,&s) ||
            OUTSIDE("F2",s.tid,!=,m->r.helper) ||
            reader_syscall(&m->r,&s) ||
            OUTSIDE("F2",s.info.op,!=,PTRACE_SYSCALL_INFO_ENTRY) ||
            OUTSIDE("F2",s.info.entry.nr,!=,__NR_close) ||
            OUTSIDE("F2",s.info.entry.args[0],!=,3) ||
            simple_stop(m,&s,"stop","launcher_gate_close",NULL,&close) ||
            bootstrap_step(m,&s,&close,false) ||
            wait_stop(m,&s) ||
            OUTSIDE("F2",s.tid,!=,m->r.helper) ||
            reader_syscall(&m->r,&s) ||
            OUTSIDE("F2",s.info.op,!=,PTRACE_SYSCALL_INFO_EXIT) ||
            OUTSIDE("F2",s.info.exit.is_error,!=,0) ||
            OUTSIDE("F2",s.info.exit.rval,!=,0) ||
            simple_stop(m,&s,"stop",NULL,&close,&returned)) /* v7:27-28,116,129 */
        return -1; /* v7:27-28,116,129 */
    struct inventory inv; /* v7:27-28,116,129 */
    if (inventory_slots(m->helper.proc,false,&inv) ||
            OUTSIDE("F2",inv.count,!=,1) ||
            differs_slot(&inv.slots[0],&m->gated.slots.slots[1],SOURCE_SITE)) /* v7:27-28,116,129 */
        return invalid(ESTALE); /* v7:27-28,116,129 */
    struct bytes *fields = entrance_fields(); /* v7:27-28,116,129 */
    LIT(fields,"{\"helper_slots\":"); slots_json(fields,&inv); LIT(fields,"}"); /* v7:27-28,116,129 */
    return park_at_cut("helper_pre_clone",NULL,NULL) || bootstrap_step(m,&s,&returned,false) ? -1 : 0; /* v7:27-28,116,129 */
} /* v7:27-28,116,129 */

/* v7:29-31,116-118. Match the event and wait halves in arrival order,
 * leaving the newborn stopped until the independently bound join. */
static int followed_birth(struct measurement *m) /* v7:29-30,117,129 */
{ /* v7:29-30,117,129 */
    struct birth_evidence *birth = &m->birth; /* v7:29-30,117,129 */
    struct reader *r = &m->r; /* v7:29-30,117,129 */
    struct principal_run *p = &m->run; /* v7:29-30,117,129 */
    struct stop s = {0}; /* v7:29-30,117,129 */
    while (!birth->have_initial || !birth->have_return) { /* v7:29-30,117,129 */
        s = (struct stop){0};
        if (wait_stop(m,&s)) {
            if (s.tid > 0) {
                birth->pending_cursor = m->life.wait_cursor;
                birth->pending = s;
                birth->have_pending = true;
            }
            return -1;
        }
        birth->pending_cursor = m->life.wait_cursor;
        int notified = birth_notification(r,birth,&s,m->clone_ip,p->self->pid);
        birth->pending = s;
        birth->have_pending = true;
        if (notified)
            return -1; /* v7:29-30,117,129 */
        struct bytes b = payload_buffer(); /* v7:29-30,117,129 */
        LIT(&b,"{"); /* v7:29-30,117,129 */
        if (s.tid != r->helper) { /* v7:29-30,117,129 */
            int proc = direct_proc(s.tid); /* v7:29-30,117,129 */
            if (proc < 0) /* v7:29-30,117,129 */
                return -1; /* v7:29-30,117,129 */
            struct proc_stat first = {0}; /* v7:29-30,117,129 */
            int sampled = proc_stat(proc,&first);
            birth->proc_first = first;
            int closed = fd_close(proc);
            if (sampled || closed ||
                CONTRADICTS("F2","child_real_ppid",first.ppid,!=,(uint64_t)p->self->pid))
                return -1; /* v7:29-30,117,129 */
            LIT(&b,"\"observed_child_pid\":"); u64_json(&b,s.tid); /* v7:29-30,117,129 */
            /* v7:30,117. Bind the observed child's handle while stopped.
             * Its existence alone gives no permission to continue it. */
            if (bind_child(s.tid,p->self->pid,first.ticks,&birth->child)) /* v7:29-30,117,129 */
                return -1; /* v7:29-30,117,129 */
            m->children[1].pid = s.tid; /* v7:29-30,117,129 */
            m->children[1].pidfd = birth->child.handle; /* v7:29-30,117,129 */
            m->suffix_task = &birth->child.after; /* v7:29-30,117,129 */
            if (bootstrap_record(m,"birth_stop",&s,NULL,NULL,&b,&m->initial)) /* v7:29-30,117,129 */
                return -1; /* v7:29-30,117,129 */
            m->children[1].identity = m->initial; /* v7:29-30,117,129 */
            continue; /* v7:29-30,117,129 */
        } /* v7:29-30,117,129 */
        if (s.event == PTRACE_EVENT_FORK) { /* v7:29-30,117,129 */
            LIT(&b,"\"child_pid_from_msg\":"); u64_json(&b,s.event_msg); /* v7:29-30,117,129 */
            LIT(&b,",\"creator\":"); birth_json(&b,&m->gated.birth); /* v7:29-30,117,129 */
            if (bootstrap_record(m,"birth_event",&s,NULL,NULL,&b,&m->fork) || /* v7:29-30,117,129 */
                bootstrap_step(m,&s,&m->fork,false)) /* v7:29-30,117,129 */
                return -1; /* v7:29-30,117,129 */
        } else if (s.info.op == PTRACE_SYSCALL_INFO_ENTRY) { /* v7:29-30,117,129 */
            struct literal_view site; /* v7:29-30,117,129 */
            struct file_view file; /* v7:29-30,117,129 */
            if (literal_at(m->helper.proc,m->launcher.fd,&m->launcher.file,&m->clone, /* v7:29-30,117,129 */
                           s.info.instruction_pointer-2,true,&site,&file)) /* v7:29-30,117,129 */
                return -1; /* v7:29-30,117,129 */
            LIT(&b,"\"creator\":"); birth_json(&b,&m->gated.birth); /* v7:29-30,117,129 */
            LIT(&b,",\"flags\":"); u64_json(&b,s.info.entry.args[0]); /* v7:29-30,117,129 */
            LIT(&b,",\"site_map\":"); map_json(&b,&site.selected); /* v7:29-30,117,129 */
            if (bootstrap_record(m,"clone_entry",&s,"launcher_clone",NULL,&b,&m->clone_entry) || /* v7:29-30,117,129 */
                bootstrap_step(m,&s,&m->clone_entry,false)) /* v7:29-30,117,129 */
                return -1; /* v7:29-30,117,129 */
        } else { /* v7:29-30,117,129 */
            LIT(&b,"\"child_pid_from_return\":"); i64_json(&b,s.info.exit.rval); /* v7:29-30,117,129 */
            LIT(&b,",\"creator\":"); birth_json(&b,&m->gated.birth); /* v7:29-30,117,129 */
            if (bootstrap_record(m,"clone_return",&s,NULL,&m->clone_entry,&b,&m->returned)) /* v7:29-30,117,129 */
                return -1; /* v7:29-30,117,129 */
        } /* v7:29-30,117,129 */
    } /* v7:29-30,117,129 */
    if (join_birth(r,birth,p->self->pid,p->self->pidns,p->self->mntns)) /* v7:29-30,117,129 */
        return -1; /* v7:29-30,117,129 */
    struct peer_exchange *x = &p->exchange; /* v7:29-30,117,129 */
    struct birth *child = &x->registration.binding.subject; /* v7:29-30,117,129 */
    const struct task_view *v = &birth->initial_task; /* v7:29-30,117,129 */
    *child = (struct birth){.pid=v->tid,.ticks=v->stat.ticks,.uid=v->uid,.gid=v->gid};
    __builtin_memcpy(child->digest,m->launcher.file.sha256,65); /* v7:29-30,117,129 */
    x->subject_proc = birth->child.proc; /* v7:29-30,117,129 */
    x->subject_pidfd = r->child_handle; /* v7:29-30,117,129 */
    x->registration.tid = child->pid; /* v7:29-30,117,129 */
    m->children[1].birth = child;
    x->stream.subject = child; /* v7:29-30,117,129 */
    struct bytes b = payload_buffer(); /* v7:29-30,117,129 */
    struct interval poll = {0}, append = {0}; /* v7:29-30,117,129 */
    short events; /* v7:29-30,117,129 */
    if (take_clock(&poll.begin)) /* v7:29-30,117,129 */
        return -1; /* v7:29-30,117,129 */
    int live = poll_handle(r->child_handle,&events); /* v7:29-30,117,129 */
    int poll_status = end_call(&poll,live < 0 ? -errno : live);
    if (live >= 0 && (live || events))
        return missing_live_poll("live_subject",SOURCE_SITE,r->child_handle,live,events);
    if (poll_status) /* v7:29-30,117,129 */
        return -1; /* v7:29-30,117,129 */
    LIT(&b,"{\"birth\":"); birth_json(&b,child); /* v7:29-30,117,129 */
    LIT(&b,",\"observer\":"); birth_json(&b,&p->self->birth); /* v7:29-30,117,129 */
    LIT(&b,",\"open_call\":"); call_json(&b,&birth->child.open,"pidfd_open","subject","handle"); /* v7:29-30,117,129 */
    LIT(&b,",\"pidfd_number\":"); u64_json(&b,r->child_handle); /* v7:29-30,117,129 */
    LIT(&b,",\"poll_call\":"); call_json(&b,&poll,"poll","subject","handle"); /* v7:29-30,117,129 */
    LIT(&b,",\"proc_after\":"); task_json(&b,v); /* v7:29-30,117,129 */
    LIT(&b,",\"proc_before\":{\"pid\":"); u64_json(&b,birth->child.before.pid); /* v7:29-30,117,129 */
    LIT(&b,",\"ppid\":"); u64_json(&b,birth->child.before.ppid); /* v7:29-30,117,129 */
    LIT(&b,",\"start_ticks\":"); u64_json(&b,birth->child.before.ticks); LIT(&b,"},\"role\":\"subject\"}"); /* v7:29-30,117,129 */
    if (emit_enrolled(&x->stream,"handle",&b,&birth->child.open.begin,&poll.end,false,false,&m->life.handle,&append)) /* v7:29-30,117,129 */
        return -1; /* v7:29-30,117,129 */
    b = payload_buffer(); /* v7:29-30,117,129 */
    LIT(&b,"{\"child\":"); birth_json(&b,child); /* v7:29-30,117,129 */
    LIT(&b,",\"creator\":"); birth_json(&b,&m->gated.birth); /* v7:29-30,117,129 */
    LIT(&b,",\"fork_ref\":"); ref_json(&b,&m->fork); /* v7:29-30,117,129 */
    LIT(&b,",\"handle_ref\":"); ref_json(&b,&m->life.handle); /* v7:29-30,117,129 */
    LIT(&b,",\"initial_ref\":"); ref_json(&b,&m->initial); /* v7:29-30,117,129 */
    LIT(&b,",\"return_ref\":"); ref_json(&b,&m->returned); /* v7:29-30,117,129 */
    LIT(&b,",\"task\":"); task_json(&b,v); LIT(&b,"}"); /* v7:29-30,117,129 */
    if (emit_enrolled(&x->stream,"birth_join",&b,&birth->child.open.begin,&poll.end,false,false,&m->joined,&append)) /* v7:29-30,117,129 */
        return -1; /* v7:29-30,117,129 */
    m->children[1].identity = m->life.handle; /* v7:29-30,117,129 */
    struct bytes *fields = entrance_fields(); /* v7:29-30,117,129 */
    LIT(fields,"{\"boot\":"); quoted(fields,p->self->boot); /* v7:29-30,117,129 */
    LIT(fields,",\"handle_ref\":"); ref_json(fields,&m->life.handle); /* v7:29-30,117,129 */
    LIT(fields,",\"pidfd_number\":"); u64_json(fields,r->child_handle); /* v7:29-30,117,129 */
    LIT(fields,",\"registration\":"); birth_json(fields,child); /* v7:29-30,117,129 */
    LIT(fields,",\"task\":"); task_json(fields,v); /* v7:29-30,117,129 */
    LIT(fields,",\"wait_tid\":"); u64_json(fields,birth->initial.tid); LIT(fields,"}"); /* v7:29-30,117,129 */
    return park_at_cut("child_initial_stop",NULL,NULL); /* v7:29-30,117,129 */
} /* v7:29-30,117,129 */

static int finish_helper(struct measurement *m) /* v7:28,58,174 */
{ /* v7:28,58,174 */
    struct stop s; /* v7:28,58,174 */
    struct ref entry, event; /* v7:28,58,174 */
    if (bootstrap_step(m,&m->birth.returned,&m->returned,false) ||
            wait_stop(m,&s) ||
            OUTSIDE("F3",s.tid,!=,m->r.helper) ||
            reader_syscall(&m->r,&s) ||
            OUTSIDE("F3",s.info.op,!=,PTRACE_SYSCALL_INFO_ENTRY) ||
            OUTSIDE("F3",s.info.entry.nr,!=,__NR_exit_group) ||
            OUTSIDE("F3",s.info.entry.args[0],!=,0) ||
            simple_stop(m,&s,"stop","launcher_exit",NULL,&entry) ||
            bootstrap_step(m,&s,&entry,false) ||
            wait_stop(m,&s) ||
            OUTSIDE("F3",s.tid,!=,m->r.helper) ||
            OUTSIDE("F3",s.event,!=,PTRACE_EVENT_EXIT) ||
            reader_event(&m->r,&s) ||
            OUTSIDE("F3",s.event_msg,!=,0) ||
            simple_stop(m,&s,"exit_event",NULL,NULL,&event) ||
            bootstrap_step(m,&s,&event,true)) /* v7:28,58,174 */
        return -1; /* v7:28,58,174 */
    int rc; /* v7:28,58,174 */
    do { /* v7:28,58,174 */
        rc = account_terminal(&m->children[0],&m->run.exchange.stream,m->until); /* v7:28,58,174 */
    } while (!rc); /* v7:28,58,174 */
    if (rc < 0 || OUTSIDE("F3",m->children[0].status,!=,0) || fd_close(m->helper.proc) || fd_close(m->helper.handle)) /* v7:28,58,174 */
        return -1; /* v7:28,58,174 */
    return 0; /* v7:28,58,174 */
} /* v7:28,58,174 */

static void list_hash(struct bytes *b, const struct inventory *inv) /* v7:114,118 */
{ /* v7:114,118 */
    char raw[MAX_SLOTS], digest[65];
    _Static_assert(MAX_SLOTS <= sizeof(raw), "list_hash slot list"); /* v7:114,118 */
    struct bytes list = {.p=raw,.cap=sizeof(raw)}; /* v7:114,118 */
    slots_json(&list,inv); /* v7:114,118 */
    if (list.error) { /* v7:114,118 */
        b->error = list.error; /* v7:114,118 */
        return; /* v7:114,118 */
    } /* v7:114,118 */
    struct sha256 hash = hash_start(); /* v7:114,118 */
    hash_add(&hash,(unsigned char *)raw,list.used); /* v7:114,118 */
    hash_end(hash,digest); /* v7:114,118 */
    quoted(b,digest); /* v7:114,118 */
} /* v7:114,118 */

static int clean_exec(struct measurement *m, struct stop *first) /* v7:31,118,129 */
{ /* v7:31,118,129 */
    struct stop s; /* v7:31,118,129 */
    struct ref entry, returned, event; /* v7:31,118,129 */
    if (bootstrap_step(m,&m->birth.initial,&m->initial,false) ||
            wait_stop(m,&s) ||
            OUTSIDE("F3",s.tid,!=,m->r.child) ||
            reader_syscall(&m->r,&s) ||
            OUTSIDE("F3",s.info.op,!=,PTRACE_SYSCALL_INFO_ENTRY) ||
            OUTSIDE("F3",s.info.entry.nr,!=,__NR_fcntl) ||
            OUTSIDE("F3",s.info.entry.args[0],!=,4) ||
            OUTSIDE("F3",s.info.entry.args[1],!=,F_SETFD) ||
            OUTSIDE("F3",s.info.entry.args[2],!=,FD_CLOEXEC) ||
            simple_stop(m,&s,"stop","launcher_cloexec",NULL,&entry) ||
            bootstrap_step(m,&s,&entry,false) ||
            wait_stop(m,&s) ||
            OUTSIDE("F3",s.tid,!=,m->r.child) ||
            reader_syscall(&m->r,&s) ||
            OUTSIDE("F3",s.info.op,!=,PTRACE_SYSCALL_INFO_EXIT) ||
            OUTSIDE("F3",s.info.exit.is_error,!=,0) ||
            OUTSIDE("F3",s.info.exit.rval,!=,0) ||
            simple_stop(m,&s,"stop",NULL,&entry,&returned) ||
            bootstrap_step(m,&s,&returned,false) ||
            wait_stop(m,&s) ||
            exec_entry(&m->r,&m->birth,&s,&m->launcher,&m->subject.image,&m->exec)) /* v7:31,118,129 */
        return -1; /* v7:31,118,129 */
    struct exec_evidence *v = &m->exec; /* v7:31,118,129 */
    struct launcher_image *im = &m->launcher; /* v7:31,118,129 */
    struct bytes b = payload_buffer(); /* v7:31,118,129 */
    LIT(&b,"{\"argv_literals\":["); /* v7:31,118,129 */
    literal_json(&b,&v->name,"subject_name",v->argv[0],&im->file,&im->name); /* v7:31,118,129 */
    LIT(&b,"],\"argv_table\":{\"literal\":"); /* v7:31,118,129 */
    literal_json(&b,&v->argv_table,"subject_argv",s.info.entry.args[2],&im->file,&im->argv); /* v7:31,118,129 */
    LIT(&b,",\"words\":["); u64_json(&b,v->argv[0]); LIT(&b,",0]}"); /* v7:31,118,129 */
    LIT(&b,",\"envp_word\":"); u64_json(&b,s.info.entry.args[3]); /* v7:31,118,129 */
    LIT(&b,",\"exec_fd\":"); u64_json(&b,s.info.entry.args[0]); /* v7:31,118,129 */
    LIT(&b,",\"exec_flags\":"); u64_json(&b,s.info.entry.args[4]); /* v7:31,118,129 */
    LIT(&b,",\"list_sha256\":"); list_hash(&b,&v->before); /* v7:31,118,129 */
    LIT(&b,",\"path_literal\":"); /* v7:31,118,129 */
    literal_json(&b,&v->empty,"exec_path",s.info.entry.args[1],&im->file,&im->empty); /* v7:31,118,129 */
    LIT(&b,",\"pre_fd_list\":"); slots_json(&b,&v->before); /* v7:31,118,129 */
    m->suffix_task = &v->pre_task; /* v7:31,118,129 */
    if (bootstrap_record(m,"exec_entry",&s,"launcher_exec",NULL,&b,&m->exec_ref)) /* v7:31,118,129 */
        return -1; /* v7:31,118,129 */
    struct bytes *fields = entrance_fields(); /* v7:31,118,129 */
    LIT(fields,"{\"exec_entry_ref\":"); ref_json(fields,&m->exec_ref); /* v7:31,118,129 */
    LIT(fields,",\"pre_fd_list\":"); slots_json(fields,&v->before); LIT(fields,"}"); /* v7:31,118,129 */
    if (park_at_cut("child_pre_exec",NULL,NULL) || bootstrap_step(m,&s,&m->exec_ref,false) || /* v7:31,118,129 */
        wait_stop(m,&s) || exec_event(&m->r,&m->birth,&s,&m->subject,v)) /* v7:31,118,129 */
        return -1; /* v7:31,118,129 */
    __builtin_memcpy(m->run.exchange.registration.binding.subject.digest,m->subject.image.sha256,65); /* v7:31,118,129 */
    b = payload_buffer(); /* v7:31,118,129 */
    LIT(&b,"{\"former_tid\":"); u64_json(&b,v->former_tid); /* v7:31,118,129 */
    LIT(&b,",\"image\":"); file_json(&b,&v->post_image); /* v7:31,118,129 */
    LIT(&b,",\"list_sha256\":"); list_hash(&b,&v->after); /* v7:31,118,129 */
    LIT(&b,",\"post_fd_list\":"); slots_json(&b,&v->after); /* v7:31,118,129 */
    m->suffix_task = &v->post_task; /* v7:31,118,129 */
    if (bootstrap_record(m,"exec_event",&s,NULL,NULL,&b,&event) || fd_close(m->launcher.fd)) /* v7:31,118,129 */
        return -1; /* v7:31,118,129 */
    fields = entrance_fields(); /* v7:31,118,129 */
    LIT(fields,"{\"exec_event_ref\":"); ref_json(fields,&event); /* v7:31,118,129 */
    LIT(fields,",\"former_tid\":"); u64_json(fields,v->former_tid); /* v7:31,118,129 */
    LIT(fields,",\"image\":"); file_json(fields,&v->post_image); /* v7:31,118,129 */
    LIT(fields,",\"post_fd_list\":"); slots_json(fields,&v->after); LIT(fields,"}"); /* v7:31,118,129 */
    if (park_at_cut("child_post_exec",NULL,NULL) || subject_resume(&m->life,&s,&event,"trace_step",&returned) || /* v7:31,118,129 */
        wait_stop(m,first) || reader_syscall(&m->r,first)) /* v7:31,118,129 */
        return -1; /* v7:31,118,129 */
    if (first->info.op == PTRACE_SYSCALL_INFO_EXIT) { /* v7:31,118,129 */
        if (first->info.exit.is_error || first->info.exit.rval || /* v7:31,118,129 */
            simple_stop(m,first,"exec_return",NULL,&m->exec_ref,&entry) || /* v7:31,118,129 */
            subject_resume(&m->life,first,&entry,"trace_step",&returned) || wait_stop(m,first)) /* v7:31,118,129 */
            return -1; /* v7:31,118,129 */
    } /* v7:31,118,129 */
    return 0; /* v7:31,118,129 */
} /* v7:31,118,129 */

/* v7:143-144. This callback is reached at sleep entry, after open_return
 * has a generation. The holder can now accept and publish its challenge. */
static int register_at_sleep(struct lifetime *l) /* v7:143-144 */
{ /* v7:143-144 */
    struct peer_exchange *x = l->exchange; /* v7:143-144 */
    int ipc = run_directory("ipc"); /* v7:143-144 */
    if (ipc < 0 ||
            connect_peer(ipc,&x->socket) ||
            fd_close(ipc) ||
            record_peer_socket(x,false)) /* v7:143-144 */
        return -1; /* v7:143-144 */
    struct ref registration; /* v7:143-144 */
    uint64_t until = x->transfer.run_start+UINT64_C(10000000000); /* v7:143-144 */
    if (find_row(x->peer_dir,"holder","registration",NULL,&x->registration.binding,until,&registration)) /* v7:143-144 */
        return -1; /* v7:143-144 */
    return enroll_close(x,false,&registration); /* v7:143-144 */
} /* v7:143-144 */

static int bind_holder(struct measurement *m) /* v7:100,113,143 */
{ /* v7:100,113,143 */
    struct principal_run *p = &m->run; /* v7:100,113,143 */
    struct peer_exchange *x = &p->exchange; /* v7:100,113,143 */
    x->peer_dir = run_directory("holder"); /* v7:100,113,143 */
    struct ref ref; /* v7:100,113,143 */
    if (x->peer_dir < 0 ||
            read_checkpoint(p,"holder",m->until,&ref) ||
            birth_field(peer_record.envelope,"actor",&p->binding.holder) ||
            OUTSIDE("F3",p->binding.holder.pid,!=,(uint64_t)p->self->parent)) /* v7:100,113,143 */
        return -1; /* v7:100,113,143 */
    const struct birth *birth = &p->binding.holder; /* v7:100,113,143 */
    x->registration.binding.holder = *birth; /* v7:100,113,143 */
    int proc = direct_proc(p->self->parent); /* v7:100,113,143 */
    struct proc_stat stat; /* v7:100,113,143 */
    if (proc < 0 || proc_stat(proc,&stat) || fd_close(proc)) /* v7:100,113,143 */
        return -1; /* v7:100,113,143 */
    struct bound_task h = {.handle=-1}; /* v7:100,113,143 */
    if (bind_child(birth->pid,stat.ppid,birth->ticks,&h) ||
            OUTSIDE("F3",h.after.uid,!=,birth->uid) ||
            OUTSIDE("F3",h.after.gid,!=,birth->gid) ||
            OUTSIDE("F3",h.after.pidns,!=,p->self->pidns) ||
            differs_stat(&h.after.exe,&m->holder_image.after,SOURCE_SITE) ||
            differs_bytes(birth->digest,m->holder_image.sha256,64,SOURCE_SITE)) /* v7:100,113,143 */
        return invalid(ESTALE); /* v7:100,113,143 */
    park_peer = h.handle; /* v7:100,113,143 */
    x->peer_pidfd = h.handle; /* v7:100,113,143 */
    x->peer_proc = h.proc; /* v7:100,113,143 */
    struct interval poll = {0}, append = {0}; /* v7:100,113,143 */
    short events; /* v7:100,113,143 */
    if (take_clock(&poll.begin)) /* v7:100,113,143 */
        return -1; /* v7:100,113,143 */
    int rc = poll_handle(h.handle,&events); /* v7:100,113,143 */
    int ended = end_call(&poll,rc < 0 ? -errno : rc);
    if (rc >= 0 && (rc || events)) {
        channel_loss = true;
        loss_operation = "poll";
        if (poll.timed) loss_detection = poll.end;
        return missing_live_poll("live_pidfd",SOURCE_SITE,h.handle,rc,events);
    }
    if (ended) return -1;
    x->last_live = poll.end.m0;
    struct bytes b = payload_buffer(); /* v7:100,113,143 */
    LIT(&b,"{\"birth\":"); birth_json(&b,birth); /* v7:100,113,143 */
    LIT(&b,",\"observer\":"); birth_json(&b,&p->self->birth); /* v7:100,113,143 */
    LIT(&b,",\"open_call\":"); call_json(&b,&h.open,"pidfd_open","holder","handle"); /* v7:100,113,143 */
    LIT(&b,",\"pidfd_number\":"); u64_json(&b,h.handle); /* v7:100,113,143 */
    LIT(&b,",\"poll_call\":"); call_json(&b,&poll,"poll","holder","handle"); /* v7:100,113,143 */
    LIT(&b,",\"proc_after\":"); task_json(&b,&h.after); /* v7:100,113,143 */
    LIT(&b,",\"proc_before\":{\"pid\":"); u64_json(&b,h.before.pid); /* v7:100,113,143 */
    LIT(&b,",\"ppid\":"); u64_json(&b,h.before.ppid); /* v7:100,113,143 */
    LIT(&b,",\"start_ticks\":"); u64_json(&b,h.before.ticks); LIT(&b,"},\"role\":\"holder\"}"); /* v7:100,113,143 */
    struct enrolled_stream holder_stream = x->stream;
    holder_stream.subject = birth;
    holder_stream.task_seq = 0; /* Only reader control row targeting the holder task. */
    return emit_enrolled(&holder_stream,"handle",&b,&h.open.begin,&poll.end,false,false,&x->handle,&append); /* v7:100,113,143 */
} /* v7:100,113,143 */

/* design choice: v7:102,112,144,282-284. manifest_ref selects the driver's
 * prepare SHA-256 stage pin; rubric_ref selects the design-review SHA-256
 * pin for the original containing the accepted rubric. */
static int reader_start(struct measurement *m, struct view manifest, struct clock_sample *checkpoint_origin) /* v7:45,112,144 */
{ /* v7:45,112,144 */
    struct principal_run *p = &m->run; /* v7:45,112,144 */
    int run = run_directory(NULL); /* v7:45,112,144 */
    if (run < 0) /* v7:45,112,144 */
        return -1; /* v7:45,112,144 */
    struct ref build, rubric, start; /* v7:45,112,144 */
    struct sha256 hash = hash_start(); /* v7:45,112,144 */
    char digest[65]; /* v7:45,112,144 */
    hash_add(&hash,(unsigned char *)manifest.p,manifest.n+1); /* v7:45,112,144 */
    hash_end(hash,digest); /* v7:45,112,144 */
    struct view reviewed; /* v7:45,112,144 */
    if (find_row_by(run,"driver","stage_pin","stage","prepare","sha256",0,true,&p->binding,m->until,&build) || /* v7:45,112,144 */
        text_field(peer_record.data,"actual",digest) || text_field(peer_record.data,"expected",digest) || /* v7:45,112,144 */
        member(manifest,"design_review",&reviewed) || digest_field(reviewed,"sha256",digest) || /* v7:45,112,144 */
        find_row_by(run,"driver","stage_pin","stage","design_review","sha256",0,true,&p->binding,m->until,&rubric) || /* v7:45,112,144 */
        text_field(peer_record.data,"actual",digest) || text_field(peer_record.data,"expected",digest) || /* v7:45,112,144 */
        fd_close(run)) /* v7:45,112,144 */
        return -1; /* v7:45,112,144 */
    struct utsname system; /* v7:45,112,144 */
    if (result(K1(uname,&system)) < 0 ||
            take_clock(checkpoint_origin)) /* v7:45,112,144 */
        return -1; /* v7:45,112,144 */
    struct bytes b = payload_buffer(); /* v7:45,112,144 */
    LIT(&b,"{\"fixture\":"); file_json(&b,&m->pack.leaf); /* v7:45,112,144 */
    LIT(&b,",\"kernel_release\":"); quoted(&b,system.release); /* v7:45,112,144 */
    LIT(&b,",\"leaf_mount\":{\"comparison\":\"observed_not_compared_across_stages\",\"prepare\":");
    u64_json(&b,m->pack.prepare_mount); LIT(&b,",\"run\":"); u64_json(&b,m->pack.leaf.mount); LIT(&b,"}");
    LIT(&b,",\"manifest_ref\":"); ref_json(&b,&build); /* v7:45,112,144 */
    LIT(&b,",\"mntns_ino\":"); u64_json(&b,p->self->mntns); /* v7:45,112,144 */
    LIT(&b,",\"pidns_ino\":"); u64_json(&b,p->self->pidns); /* v7:45,112,144 */
    LIT(&b,",\"pin_chain\":["); /* v7:45,112,144 */
    for (unsigned i = 0; i < 5; ++i) { /* v7:45,112,144 */
        if (i) /* v7:45,112,144 */
            LIT(&b,","); /* v7:45,112,144 */
        LIT(&b,"{\"mnt_id\":"); u64_json(&b,m->pack.chain[i].mount); /* v7:45,112,144 */
        LIT(&b,",\"stat\":"); stat_json(&b,&m->pack.chain[i].stat); LIT(&b,"}"); /* v7:45,112,144 */
    } /* v7:45,112,144 */
    LIT(&b,"],\"root\":"); stat_json(&b,&m->pack.chain[0].stat); /* v7:45,112,144 */
    LIT(&b,",\"root_mnt_id\":"); u64_json(&b,m->pack.chain[0].mount); /* v7:45,112,144 */
    LIT(&b,",\"rubric_ref\":"); ref_json(&b,&rubric); /* v7:45,112,144 */
    LIT(&b,",\"run_deadline_ns\":"); u64_json(&b,checkpoint_origin->m1+UINT64_C(10000000000)); /* v7:45,112,144 */
    LIT(&b,",\"run_start_ns\":"); u64_json(&b,checkpoint_origin->m1); /* v7:45,112,144 */
    LIT(&b,",\"ticks_per_sec\":"); u64_json(&b,p->self->ticks_per_second); LIT(&b,"}"); /* v7:45,112,144 */
    struct clock_sample end; /* v7:45,112,144 */
    struct interval append = {0}; /* v7:45,112,144 */
    return take_clock(&end) || emit_enrolled(&p->exchange.stream,"start",&b,checkpoint_origin,&end, /* v7:45,112,144 */
                                             false,false,&start,&append) ? -1 : 0; /* v7:45,112,144 */
} /* v7:45,112,144 */

static int reader_protocol(struct measurement *m, struct inputs *inputs) /* v7:27-28,129 */
{ /* v7:27-28,129 */
    struct principal_run *p = &m->run; /* v7:27-28,129 */
    struct peer_exchange *x = &p->exchange; /* v7:27-28,129 */
    struct interval fork = {0}; /* v7:27-28,129 */
    struct view manifest; /* v7:27-28,129 */
    if (reviewed_images(m,inputs,&manifest) ||
            fd_close(inputs->build) ||
            reader_create_helper(&m->r,p->self,GATE_READ,SUBJECT_IMAGE,LAUNCHER_IMAGE,&fork) <= 0) /* v7:27-28,129 */
        return -1; /* v7:27-28,129 */
    m->children[0].pid = m->r.helper; /* v7:27-28,129 */
    struct interval gate_close = {0}; /* v7:27-28,129 */
    if (!fork.timed || take_clock(&gate_close.begin) || end_call(&gate_close,K1(close,GATE_READ))) /* v7:27-28,129 */
        return -1; /* v7:27-28,129 */
    /* design choice: v7:27-28,36,144. Use the run duration as the maximum pre-checkpoint gate wait. */
    m->until = fork.begin.m1+UINT64_C(10000000000); /* v7:27-28,129 */
    park_until = m->until; /* v7:27-28,129 */
    int proc = direct_proc(m->r.helper); /* v7:27-28,129 */
    struct blocked_read blocked; /* v7:27-28,129 */
    if (proc < 0 || await_child_read(proc,3,m->until,&blocked) || /* v7:27-28,129 */
        parked_task_at(proc,m->r.helper,p->self->pid,&inputs->launcher,&m->gated) || fd_close(proc)) /* v7:27-28,129 */
        return -1; /* v7:27-28,129 */
    const struct inventory *slots = &m->gated.slots; /* v7:27-28,129 */
    if (OUTSIDE("F3",slots->count,!=,2) ||
            differs_slot(&slots->slots[0],&inputs->gate,SOURCE_SITE) ||
            OUTSIDE("F3",slots->slots[1].number,!=,4) ||
            differs_stat(&slots->slots[1].target,&inputs->subject.after,SOURCE_SITE) ||
            OUTSIDE("F1",slots->slots[1].cloexec,!=,0)) /* v7:27-28,129 */
        return invalid(ESTALE); /* v7:27-28,129 */
    p->binding.reader = p->self->birth; /* v7:27-28,129 */
    if (open_writer(p)) /* v7:27-28,129 */
        return -1; /* v7:27-28,129 */
    x->socket.connection = private_socket(); /* v7:27-28,129 */
    if (x->socket.connection < 0 ||
            writer_open_cut(p)) /* v7:27-28,129 */
        return -1; /* v7:27-28,129 */
    struct ref created; /* v7:27-28,113 */
    if (setup_row(p,"rt_sigaction",0,0,&p->self->signal_call) || /* v7:27-28,113 */
        native_row(p,"fork","helper","pre_helper_create",&fork,&created) || /* v7:27-28,113 */
        native_row(p,"close","gate_read","helper_gated",&gate_close,&created)) /* v7:27-28,113 */
        return -1; /* v7:27-28,113 */
    /* v7:27-28,113,116. Keep the observed outstanding gate read even
     * when the first syscall notification after interrupt is its return. */
    struct bytes gate = payload_buffer(); /* v7:27-28,113 */
    LIT(&gate,"{\"access_mode\":"); u64_json(&gate,inputs->gate.flags & O_ACCMODE); /* v7:27-28,113 */
    LIT(&gate,",\"action\":\"observe_read\",\"call\":"); /* v7:27-28,113 */
    call_json(&gate,&blocked.read,"read","syscall","helper_gated"); /* v7:27-28,113 */
    LIT(&gate,",\"end\":\"read\",\"fd\":"); u64_json(&gate,blocked.arg); /* v7:27-28,113 */
    LIT(&gate,",\"owner\":"); birth_json(&gate,&m->gated.birth); /* v7:27-28,113 */
    LIT(&gate,",\"permit_bytes\":0,\"pipe_dev\":"); u64_json(&gate,inputs->gate.target.st_dev); /* v7:27-28,113 */
    LIT(&gate,",\"pipe_ino\":"); u64_json(&gate,inputs->gate.target.st_ino); LIT(&gate,"}"); /* v7:27-28,113 */
    if (log_action(&x->stream,"gate",&gate,&blocked.read,&m->gate_read)) /* v7:27-28,113 */
        return -1; /* v7:27-28,113 */
    int rc = bind_parked(p,"helper",&m->gated,&inputs->launcher,&m->helper,&m->children[0].identity); /* v7:27-28,113 */
    if (rc) /* v7:27-28,113 */
        return -1; /* v7:27-28,113 */
    m->r.helper_handle = m->helper.handle; /* v7:27-28,113 */
    m->children[0].pidfd = m->helper.handle; /* v7:27-28,113 */
    m->children[0].birth = &m->gated.birth;
    struct bytes *fields = entrance_fields(); /* v7:27-28,129 */
    LIT(fields,"{\"blocked_fd\":"); u64_json(fields,blocked.arg); /* v7:27-28,129 */
    LIT(fields,",\"handle_ref\":"); ref_json(fields,&m->children[0].identity);
    LIT(fields,",\"helper\":"); parked_task_json(fields,&m->gated); /* v7:27-28,129 */
    LIT(fields,",\"observed\":"); clock_json(fields,&blocked.read.end); /* v7:27-28,129 */
    LIT(fields,",\"syscall_nr\":"); i64_json(fields,blocked.nr); LIT(fields,"}"); /* v7:27-28,129 */
    if (park_at_cut("helper_gated",NULL,NULL))
        return -1;
    if (pin_public_input(m,manifest,p->operand)) /* v7:27-28,113 */
        return -1; /* v7:27-28,113 */
    struct interval seize = {0}, interrupt = {0}; /* v7:28,116,122 */
    if (take_clock(&seize.begin)) /* v7:28,116,122 */
        return -1; /* v7:28,116,122 */
    long native = reader_seize(&m->r); /* v7:28,116,122 */
    if (end_call(&seize,native < 0 ? -errno : native) || /* v7:28,116,122 */
        setup_row(p,"PTRACE_SEIZE",reader_options,native,&seize) || take_clock(&interrupt.begin)) /* v7:28,116,122 */
        return -1; /* v7:28,116,122 */
    native = reader_interrupt(&m->r); /* v7:28,116,122 */
    struct stop s; /* v7:28,116,122 */
    struct ref stop, checkpoint; /* v7:28,116,122 */
    struct clock_sample checkpoint_origin; /* v7:28,116,122 */
    if (end_call(&interrupt,native < 0 ? -errno : native) ||
            setup_row(p,"PTRACE_INTERRUPT",0,native,&interrupt) ||
            wait_stop(m,&s) ||
            OUTSIDE("F3",s.tid,!=,m->r.helper) ||
            OUTSIDE("F3",s.event,!=,PTRACE_EVENT_STOP) ||
            OUTSIDE("F3",WSTOPSIG(s.status),!=,SIGTRAP) ||
            simple_stop(m,&s,"stop",NULL,NULL,&stop) ||
            reader_start(m,manifest,&checkpoint_origin) ||
            start_checkpoint(p,&checkpoint_origin,&checkpoint)) /* v7:28,116,122 */
        return -1; /* v7:28,116,122 */
    m->until = x->transfer.run_start+UINT64_C(10000000000); /* v7:28,116,122 */
    park_until = m->until; /* v7:28,116,122 */
    fields = entrance_fields(); /* v7:28,116,122 */
    LIT(fields,"{\"checkpoint_ref\":"); ref_json(fields,&checkpoint); /* v7:28,116,122 */
    LIT(fields,",\"registration\":"); parked_task_json(fields,&m->gated); LIT(fields,"}"); /* v7:28,116,122 */
    if (park_at_cut("helper_stopped",NULL,NULL) || gated_prefix(m,&s,&stop) || /* v7:28-31,129 */
        followed_birth(m) || finish_helper(m) || clean_exec(m,&s)) /* v7:28-31,129 */
        return -1; /* v7:28-31,129 */
    if (bind_holder(m)) /* v7:143-164 */
        return -1; /* v7:143-164 */
    const struct parked_operations operations = {.register_fd=register_at_sleep}; /* v7:143-164 */
    if (trace_subject(&m->life,&operations,&s,&m->children[1])) /* v7:143-164 */
        return -1; /* v7:143-164 */
    /* v7:45,104,126,174. Re-open the same public name and independently
     * hash the retained pin after terminal inspection and reap. */
    struct clock_sample begin,end; /* v7:143-164 */
    struct file_view retained; /* v7:45,126,174 */
    struct pack_pin named; /* v7:45,126,174 */
    int root = fd_open(AT_FDCWD,".",DIRECTORY); /* v7:45,126,174 */
    if (root < 0 || take_clock(&begin) || /* v7:45,126,174 */
        recheck_pack(root,&m->pack,m->manifest_hash,m->readiness_hash,&retained,&named) || /* v7:45,126,174 */
        fd_close(root) || take_clock(&end)) /* v7:45,126,174 */
        return -1; /* v7:45,126,174 */
    if (OUTSIDE("F3",end.m0,>,m->until)) /* v7:45,126,174 */
        return invalid(ETIME); /* v7:45,126,174 */
    const struct counter_evidence counts[] = { /* v7:45,126,174 */
        {"close_successes","reader_wait",x->close_return,1,x->transfer.stop_ns,end.m0}, /* v7:45,126,174 */
        {"consumed","holder_control",x->transfer.consume,1,x->transfer.stop_ns,x->transfer.consumed_ns}, /* v7:45,126,174 */
        {"exits","reader_control",m->children[1].terminal,1,x->transfer.run_start,end.m0}, /* v7:45,126,174 */
        {"held_entries","reader_wait",x->transfer.held,1,x->transfer.run_start,x->transfer.stop_ns}, /* v7:45,126,174 */
        {"release_resumes","reader_control",x->release_ref,1,x->release.begin.m1,x->release.end.m0} /* v7:45,126,174 */
    }; /* v7:45,126,174 */
    struct bytes b = payload_buffer(); /* v7:45,126,174 */
    LIT(&b,"{\"counts\":"); counters_json(&b,counts,sizeof(counts)/sizeof(counts[0])); /* v7:45,126,174 */
    LIT(&b,",\"cut\":\"shutdown\",\"end_ns\":"); u64_json(&b,end.m0); /* v7:45,126,174 */
    LIT(&b,",\"fd_recheck\":"); file_json(&b,&retained); /* v7:45,126,174 */
    LIT(&b,",\"gate_disposition\":\"permitted\",\"kill_disposition\":\"none\",\"name_recheck\":"); /* v7:45,126,174 */
    file_json(&b,&named.leaf); /* v7:45,126,174 */
    LIT(&b,",\"source_tips\":"); source_tips_json(&b,&p->journal); /* v7:45,126,174 */
    LIT(&b,",\"uncovered\":[],\"wait_refs\":["); ref_json(&b,&m->children[0].terminal); /* v7:45,126,174 */
    LIT(&b,","); ref_json(&b,&m->children[0].reap); LIT(&b,","); ref_json(&b,&m->children[1].terminal); /* v7:45,126,174 */
    LIT(&b,","); ref_json(&b,&m->children[1].reap); LIT(&b,"]}"); /* v7:45,126,174 */
    return final_original(p,&b,&begin); /* v7:45,126,174 */
} /* v7:45,126,174 */

/* design choice: v7:30,98,117,183. A wait with no completed normal row still advances
 * its original wait cursor exactly once. Other projections retain their Ref. */
static void partial_proc(struct fields *f, const struct proc_stat *stat)
{
    if (stat->fields_read > 0) field_uint(f,"proc_pid",stat->pid);
    if (stat->fields_read > 1) field_int(f,"proc_state",stat->state);
    if (stat->fields_read > 2) field_uint(f,"proc_ppid",stat->ppid);
    if (stat->fields_read > 3) field_uint(f,"proc_start_ticks",stat->ticks);
}

static void partial_task(struct fields *f, const struct task_view *v, const char *projection)
{
    if (!v->fields_read && !v->stat.fields_read) return;
    char raw[2048];
    struct fields nested;
    fields_start(&nested,raw,sizeof(raw));
    struct fields *parent = f;
    f = &nested;
    partial_proc(f,&v->stat);
    if (v->recheck.fields_read) {
        char raw_recheck[512];
        struct fields recheck;
        fields_start(&recheck,raw_recheck,sizeof(raw_recheck));
        partial_proc(&recheck,&v->recheck);
        LIT(&recheck.data,"]");
        put(field_value(f,"proc_recheck"),raw_recheck,recheck.data.used); LIT(&f->data,"}");
    }
    const char *const names[] = {"proc_tid","proc_tgid","tracer_pid","uid","gid","pidns","mntns"};
    const uint64_t values[] = {v->tid,v->tgid,v->tracer,v->uid,v->gid,v->pidns,v->mntns};
    for (unsigned i=0; i<7 && i<v->fields_read; ++i)
        field_uint(f,names[i],values[i]);
    if (v->fields_read >= 8) {
        stat_json(field_value(f,"exe"),&v->exe); LIT(&f->data,"}");
    }
    if (v->fields_read >= 9) {
        field_int(f,"poll_rc",v->poll_rc);
        if (v->poll_rc >= 0) field_int(f,"revents",v->revents);
    }
    LIT(&f->data,"]");
    if (f->data.error) { parent->data.error = f->data.error; return; }
    put(field_value(parent,projection),raw,f->data.used); LIT(&parent->data,"}");
}

/* v7:104,174,184-186. A consumed notification retains its own wait cursor
 * even if the next projection, comparison or completion clock failed. */
static void keep_last_wait(struct measurement *m, struct enrolled_stream *log,
                           const struct cleanup *cut)
{
    if (!have_unframed_wait) return;
    struct stop *s = &unframed_wait;
    struct child_account *c = s->tid == m->r.helper ? &m->children[0] :
                              s->tid == m->r.child ? &m->children[1] : NULL;
    if (c) {
        c->raw_stop = s->status;
        c->stop_pending = true;
        c->outstanding = (struct ref){0};
    }
    if (!log) return;
    if (c && s->stop_ns && s->have_msg && s->event == PTRACE_EVENT_EXIT &&
        WIFSTOPPED(s->status) && WSTOPSIG(s->status) == SIGTRAP) {
        struct bytes b = payload_buffer();
        struct ref ref;
        LIT(&b,"{");
        m->suffix_task = NULL;
        bootstrap_record(m,"exit_event",s,NULL,NULL,&b,&ref);
        return;
    }
    char raw[1024];
    struct fields fields;
    fields_start(&fields,raw,sizeof(raw));
    field_text(&fields,"design","v7:104,174,183-186");
    field_int(&fields,"wait_tid",s->tid);
    field_int(&fields,"raw_status",s->status);
    field_uint(&fields,"event_code",s->event);
    if (s->have_msg) field_uint(&fields,"event_msg",s->event_msg);
    if (s->info_len > 0) field_int(&fields,"info_len",s->info_len);
    if (s->info_len >= (long)END_MEMBER(exit.is_error) && s->info.op == PTRACE_SYSCALL_INFO_EXIT)
        field_int(&fields,"return_value",s->info.exit.rval);
    if (s->info_len >= (long)END_MEMBER(entry.args) && s->info.op == PTRACE_SYSCALL_INFO_ENTRY)
        field_uint(&fields,"syscall_nr",s->info.entry.nr);
    field_uint(&fields,"cleanup_deadline_ns",cut->until);
    field_text(&fields,"origin_clock",s->stop_ns ? "wait_stop" : "last_surviving_clock");
    LIT(&fields.data,"]");
    const struct birth *birth = s->tid == m->r.child ? log->subject :
                                s->tid == m->r.helper ? m->children[0].birth : NULL;
    uint64_t *seq = s->tid == m->r.child && birth ? &log->task_seq : s->tid == m->r.helper ? &m->children[0].task_sequence : &m->children[1].task_sequence;
    struct clock_sample clock = s->stop_ns ? s->clock : previous_sample;
    struct origin origin = {.source="reader_wait",.actor=log->actor,.subject=birth,.has_tid=true,
        .tid=s->tid,.task_seq=*seq+1,.cursor_start=m->life.wait_cursor,.cursor_end=m->life.wait_cursor+1,
        .from=clock.m0,.through=clock.m1,.clock=clock};
    struct refusal row = {.class_id="B2",.predicate="complete_stop_projection",.operation="waitpid",
        .source="reader_wait",.cut="cleanup",.known={raw,fields.data.used},.wait_origin=&origin,
        .last_good=&m->run.journal.tip,.last_cursor=m->life.wait_cursor,.known_interval=true,
        .unknown_from=clock.m0,.unknown_through=clock.m1,.returned=true,.rc=s->tid};
    struct ref ref;
    if (!clock.seq || fields.data.error || refusal_record(log,false,&row,&clock,&ref)) return;
    have_unframed_wait = false;
    ++*seq;
    ++m->life.wait_cursor;
    if (c) c->outstanding = ref;
}

static void pending_birth(struct measurement *m, struct enrolled_stream *log,
                          const struct cleanup *cut, const struct clock_sample *trigger)
{
    struct birth_evidence *b = &m->birth;
    if (m->joined.seq || (!b->have_pending && !b->have_initial && !b->have_fork && !b->have_clone))
        return;
    struct child_account *c = &m->children[1];
    struct ref partial = {0};
    if (log) {
        char raw[8192];
        struct fields f;
        fields_start(&f,raw,sizeof(raw));
        field_text(&f,"design","v7:30,117,183");
        field_ref(&f,"clone_entry_ref",&m->clone_entry);
        field_ref(&f,"creator_event_ref",&m->fork);
        field_ref(&f,"newborn_wait_ref",&m->initial);
        field_ref(&f,"clone_return_ref",&m->returned);
        if (b->have_initial) {
            field_int(&f,"newborn_tid",b->initial.tid);
            if (!c->pid) c->pid = b->initial.tid;
        }
        if (b->have_fork)
            field_uint(&f,"fork_message",b->fork.event_msg);
        if (b->have_return)
            field_int(&f,"clone_return",b->returned.info.exit.rval);
        if (b->proc_first.fields_read)
            partial_proc(&f,&b->proc_first);
        if (b->child.before.fields_read) {
            char before_raw[384];
            struct fields before;
            fields_start(&before,before_raw,sizeof(before_raw));
            partial_proc(&before,&b->child.before);
            LIT(&before.data,"]");
            put(field_value(&f,"before_pidfd_open"),before_raw,before.data.used); LIT(&f.data,"}");
        }
        partial_task(&f,&b->child.after,"after_pidfd_open");
        partial_task(&f,&b->initial_task,"join_recheck");
        if (b->child.handle >= 0)
            field_int(&f,"pidfd_number",b->child.handle);
        interval_fields(&f,&b->child.open);
        if (b->have_initial && b->child.handle >= 0)
            field_text(&f,"pidfd_binding",c->pidfd >= 0 ? "verified" : "incomplete");
        field_uint(&f,"cleanup_deadline_ns",cut->until);
        struct origin origin;
        const struct stop *s = &b->pending;
        struct refusal missing = {.class_id="B2",.predicate="birth_join",.operation="join",
            .source="reader_wait",.cut="pending_child",.last_good=&m->run.journal.tip,
            .last_cursor=m->life.wait_cursor,.known_interval=true,
            .unknown_from=b->have_pending ? s->stop_ns : cut->began,.unknown_through=trigger->m1};
        if (b->have_pending) {
            field_int(&f,"wait_tid",s->tid);
            field_int(&f,"raw_status",s->status);
            if (s->have_msg)
                field_uint(&f,"event_msg",s->event_msg);
            if (s->info_len >= (long)END_MEMBER(exit.is_error) && s->info.op == PTRACE_SYSCALL_INFO_EXIT)
                field_int(&f,"clone_return",s->info.exit.rval);
            if (s->info_len >= (long)END_MEMBER(entry.args) && s->info.op == PTRACE_SYSCALL_INFO_ENTRY)
                field_uint(&f,"clone_flags",s->info.entry.args[0]);
            if (!s->stop_ns)
                field_text(&f,"missing_operand","wait_origin_clock");
            origin=(struct origin){.source="reader_wait",.actor=log->actor,.has_tid=true,.tid=s->tid,
                .subject=s->tid == m->r.helper ? m->children[0].birth : NULL,
                .task_seq=1+(s->tid == m->r.helper ? m->children[0].task_sequence : m->children[1].task_sequence),
                .cursor_start=b->pending_cursor,.cursor_end=b->pending_cursor+1,
                .from=s->stop_ns ? s->stop_ns : trigger->m0,
                .through=s->stop_ns ? s->stop_ns : trigger->m1,.clock=s->stop_ns ? s->clock : *trigger};
            missing.wait_origin = &origin;
        }
        LIT(&f.data,"]");
        missing.known=(struct view){raw,f.data.used};
        if (!f.data.error && !refusal_record(log,false,&missing,trigger,&partial) && b->have_pending) {
            ++m->life.wait_cursor;
            have_unframed_wait = false;
            if (s->tid == m->r.helper) ++m->children[0].task_sequence;
            else ++m->children[1].task_sequence;
            struct child_account *pending = &m->children[s->tid == m->r.helper ? 0 : 1];
            pending->outstanding = partial;
            pending->raw_stop = s->status;
            pending->stop_pending = true;
        }
    }
    if (c->pidfd >= 0) {
        if (b->have_initial && c->pid == b->initial.tid && (!m->r.child || m->r.child == c->pid))
            m->r.child = c->pid;
        if (!c->identity.seq && partial.seq) c->identity = partial;
        return;
    }
    pid_t reported = b->have_fork ? (pid_t)b->fork.event_msg : 0;
    if (!reported && b->have_initial)
        reported = b->initial.tid;
    if (reported <= 0 || reported == m->run.self->pid || reported == m->r.helper ||
        (b->have_initial && b->initial.tid != reported))
        return;
    c->pid = reported;
    if (b->proc_first.fields_read >= 4 && b->proc_first.pid == (uint64_t)reported) {
        c->ticks = b->proc_first.ticks;
        c->ticks_verified = true;
    }
    struct proc_stat first, last;
    uint64_t now;
    if (clock_word(CLOCK_MONOTONIC,&now) || now >= cut->until ||
        bind_owned_cleanup(m->run.self,c,&first,&last))
        return;
    m->r.child = reported;
    if (log) {
        c->identity = partial;
        adoption_ref(&m->run,c,&first,&last);
    }
}

int main(int argc, char **argv) /* v7:11,26-31,176-184 */
{ /* v7:11,26-31,176-184 */
    struct startup self = {0}; /* v7:11,26-31,176-184 */
    /* design choice: v7:11,26; fixed reader argv[0], no other arguments. */
    struct inputs inputs = {.build=-1}; /* v7:11,26-31,176-184 */
    if (start_principal(argc,argv,"b4-fixture-reader",&self) || bootstrap_inputs(&self,&inputs,true)) /* v7:11,26-31,176-184 */
        return 2; /* v7:11,26-31,176-184 */
    principal_self = &self; /* v7:11,26-31,176-184 */
    static struct measurement m; /* v7:11,26-31,176-184 */
    m.run.self = &self; /* v7:11,26-31,176-184 */
    m.run.role = "reader"; /* v7:11,26-31,176-184 */
    m.run.journal.fd = -1; /* v7:11,26-31,176-184 */
    m.run.exchange.peer_pidfd = -1; /* v7:11,26-31,176-184 */
    m.pack.fd = -1;
    m.helper.handle = -1; /* v7:11,26-31,176-184 */
    m.birth.child.handle = -1;
    m.life = (struct lifetime){.account=&m.children[1],.reader=&m.r,.exchange=&m.run.exchange,.subject=&m.subject,.pack=&m.pack}; /* v7:11,26-31,176-184 */
    m.children[0] = (struct child_account){.role="helper",.pidfd=-1}; /* v7:11,26-31,176-184 */
    m.children[1] = (struct child_account){.role="subject",.pidfd=-1}; /* v7:11,26-31,176-184 */
    if (!reader_protocol(&m,&inputs)) /* v7:11,26-31,176-184 */
        return 0; /* v7:11,26-31,176-184 */
    /* v7:176,180-184. Disarm before cleanup. No failed continuation is
     * retried. An unregistered gated helper falls to the holder on EOF. */
    int failed = errno; /* v7:11,26-31,176-184 */
    m.r.disarmed = true; /* v7:11,26-31,176-184 */
    struct cleanup cleanup = {0};
    bool fresh;
    struct clock_sample trigger = disarm_clock(&fresh);
    struct enrolled_stream *log = NULL;
    if (!begin_refusal(&m.run,failed,&cleanup,&trigger,fresh))
        log = &m.run.exchange.stream;
    struct peer_exchange *x = &m.run.exchange;
    if (log && channel_loss)
        peer_loss_row(&m.run,&loss_detection,&x->release,m.r.release_issued ? 0 : trigger.m1);
    fd_close(BR_OUT);
    fault = (struct comparison_fault){0};
    pending_birth(&m,log,&cleanup,&trigger);
    keep_last_wait(&m,log,&cleanup);
    fault = (struct comparison_fault){0};
    last_native_failure = (struct native_failure){0};
    if (drain_known(&m,log,&cleanup) && log) {
        /* v7:36,184,186. The serialized stop wait has no child target until
         * waitid returns one. Keep its own attempted target and native result. */
        int trace_error = errno;
        struct comparison_fault problem = fault;
        struct native_failure native = last_native_failure;
        struct interval completed = last_completed;
        struct clock_sample stopped = disarm_clock(&fresh);
        struct ref stop_ref;
        if (stopped.seq)
            record_fault(&m.run,&problem,&native,&completed,trace_error,&stopped,&cleanup,&stop_ref);
    }
    keep_last_wait(&m,log,&cleanup);
    static struct shutdown_checks checks;
    if (log && m.pack.fd >= 0 && m.pack.leaf.sha256[0]) {
        for (unsigned i=0; i<2; ++i) {
            struct bytes bytes = {.p=checks.encoded[i],.cap=sizeof(checks.encoded[i])};
            fault = (struct comparison_fault){0};
            last_native_failure = (struct native_failure){0};
            int rc = -1;
            if (check_budget(cleanup.until,i)) {
                if (!i) {
                    struct file_view retained = {0};
                    rc = hash_file(m.pack.fd,&retained,588);
                    if (!rc && (differs_stat(&retained.before,&m.pack.leaf.after,SOURCE_SITE) ||
                        OUTSIDE("F1",retained.mount,!=,m.pack.leaf.mount) ||
                        differs_bytes(retained.sha256,m.pack.leaf.sha256,64,SOURCE_SITE))) rc=invalid(ESTALE);
                    if (!rc) file_json(&bytes,&retained);
                } else {
                    struct pack_pin named = {.fd=-1};
                    int root = fd_open(AT_FDCWD,".",DIRECTORY);
                    if (root >= 0) {
                        rc = pin_pack(root,m.pack.chain,&m.pack.leaf,m.manifest_hash,m.readiness_hash,&m.pack.leaf.mount,&named);
                        if (named.fd >= 0 && fd_close(named.fd)) rc=-1;
                        if (fd_close(root)) rc=-1;
                        if (!rc) file_json(&bytes,&named.leaf);
                    }
                }
            }
            finish_check(&checks,i,&bytes,rc);
        }
    }
    struct child_account *children[] = {&m.children[0],&m.children[1]};
    refusal_shutdown(&m.run,&cleanup,children,2,m.gate_read.seq ? "gate_read_observed" : "unknown",&checks);
    return 2;
}
