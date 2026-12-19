#define _GNU_SOURCE
#include <errno.h>
#include <linux/audit.h>
#include <linux/random.h>
#include <sys/ptrace.h>
#include <fcntl.h>
#include <poll.h>
#include <signal.h>
#include <stddef.h>
#include <stdint.h>
#include <string.h>
#include <sys/prctl.h>
#include <sys/socket.h>
#include <sys/stat.h>
#include <sys/types.h>
#include <sys/wait.h>
#include <unistd.h>

/* Shared native observations are compiled into each principal. The only
 * shared state at runtime is that explicitly described by v7:11,26-28.
 * Installed UAPI operands: linux/ptrace.h:53-54,76-105,160-182,
 * linux/wait.h:5-13, asm-generic/signal.h:15,28, signal-defs.h:33,
 * linux/time.h:47-54, linux/prctl.h:158-159, linux/sched.h:18,
 * linux/fcntl.h:29,94,125, asm-generic/fcntl.h:18-19,37-38,52-62,99,
 * asm-generic/socket.h:13,29-30, bits/socket.h:219-226,241-242,
 * 256-259,368-382, linux/random.h:54. The ancillary fd array bound
 * is SCM_MAX_FD from include/net/scm.h:18 in the installed kernel tree.
 */
#include <asm/unistd_64.h>
#include <limits.h>
#include <stdbool.h>
#include <time.h>

#define WORD(x) ((long)(x))

/* Linux x86-64 system-call ABI. Numbers below are from asm/unistd_64.h
 * lines 4-11,21,43,50-61,65,76-78,105,161,221,232-235,251,261-266,
 * 296-297,326,340,350-352. Socket, umask, getppid, ppoll, accept4 and
 * getrandom are lines 45-59,99,114,275,292,322. No vDSO, libc TLS or syscall emulation. */
#define STRING_INNER(x) #x
#define STRING_VALUE(x) STRING_INNER(x)
#define SOURCE_SITE __FILE_NAME__ ":" STRING_VALUE(__LINE__)
struct native_failure {
    const char *op, *target, *site;
    long raw, target_number;
    bool have_target;
};
static struct native_failure last_native_failure;

/* v7:36,127. Argument labels identify the scoped object. Do not dereference
 * a syscall argument in the refusal recorder. */
static inline long kernel_at(const char *op, const char *target, const char *site, long nr, long a, long b, long c, long d, long e, long f)
{
    register long r10 __asm__("r10") = d;
    register long r8 __asm__("r8") = e;
    register long r9 __asm__("r9") = f;
    long rc;
    __asm__ volatile("syscall" : "=a"(rc)
                     : "0"(nr), "D"(a), "S"(b), "d"(c),
                       "r"(r10), "r"(r8), "r"(r9)
                     : "rcx", "r11", "cc", "memory");
    if (rc < 0) {
        last_native_failure = (struct native_failure){.op=op,.target=target,.site=site,.raw=rc};
        switch (nr) {
        case __NR_read: case __NR_write: case __NR_pread64: case __NR_close: case __NR_fstat:
        case __NR_fsync: case __NR_newfstatat: case __NR_openat: case __NR_getdents64:
        case __NR_getsockopt: case __NR_setsockopt: case __NR_recvmsg: case __NR_sendmsg:
        case __NR_pidfd_open: case __NR_pidfd_send_signal: case __NR_wait4: case __NR_fcntl:
        case __NR_clock_gettime:
            last_native_failure.target_number = a;
            last_native_failure.have_target = true;
            break;
        case __NR_ptrace: case __NR_waitid:
            last_native_failure.target_number = b;
            last_native_failure.have_target = true;
            break;
        }
    }
    return rc;
}

#define K0(n) kernel_at(#n,"self",SOURCE_SITE,__NR_##n, 0, 0, 0, 0, 0, 0)
#define K1(n,a) kernel_at(#n,#a,SOURCE_SITE,__NR_##n, WORD(a), 0, 0, 0, 0, 0)
#define K2(n,a,b) kernel_at(#n,#a,SOURCE_SITE,__NR_##n, WORD(a), WORD(b), 0, 0, 0, 0)
#define K3(n,a,b,c) kernel_at(#n,#a,SOURCE_SITE,__NR_##n, WORD(a), WORD(b), WORD(c), 0, 0, 0)
#define K4(n,a,b,c,d) kernel_at(#n,#a,SOURCE_SITE,__NR_##n, WORD(a), WORD(b), WORD(c), WORD(d), 0, 0)
#define K5(n,a,b,c,d,e) kernel_at(#n,#a,SOURCE_SITE,__NR_##n, WORD(a), WORD(b), WORD(c), WORD(d), WORD(e), 0)

/* v7:113. Translate the Linux negative errno convention once for callers
 * recording a libc-style rc/errno pair. Only consult errno on failure. */
static int saved_error;
#undef errno
#define errno saved_error
static long result(long rc)
{
    if (rc < 0) {
        errno = (int)-rc;
        return -1;
    }
    return rc;
}

/* design choice: v7:35-37,127. Freeze comparison operands at the branch that consumed
 * them. Never attach a parser errno to an unissued kernel call. */
struct comparison_fault {
    const char *class_id, *predicate, *site, *op, *relation;
    __int128 expected, actual;
    long native_rc;
    int native_errno;
    bool returned;
    size_t expected_bytes, actual_bytes, byte_index;
    char expected_json[512], actual_json[512];
    bool byte_mismatch, have_poll, have_encoding;
    const char *barrier;
    int barrier_errno;
    int poll_fd, revents;
    size_t capacity, used, requested;
};

static struct comparison_fault fault;
static struct {
    struct comparison_fault problem;
    struct native_failure native;
    int error;
    bool present;
} independent_fault; /* v7:35-37. Returned independent shutdown observations. */

static bool wrong_value(const char *class_id, const char *predicate, const char *site,
                        __int128 expected, __int128 actual)
{
    fault = (struct comparison_fault){.class_id=class_id,.predicate=predicate,.site=site,
                                      .expected=expected,.actual=actual,.op="compare"};
    return true;
}

/* The comparison is performed on the acquisition's native integer types.
 * Conversion for retention is lossless for the signed/unsigned ABI words. */
#define CONTRADICTS(cls,field,actual,op,expected) \
    ({ __auto_type measured_ = (actual); __auto_type frozen_ = (expected); \
       (__int128)measured_ op (__int128)frozen_ && \
           (wrong_value(cls,field,SOURCE_SITE,frozen_,measured_), fault.relation = #op, true); })
#define OUTSIDE(cls,actual,op,frozen) CONTRADICTS(cls,#actual,actual,op,frozen)


static int invalid_at(int error, const char *operation, const char *site)
{
    errno = error;
    if (!fault.class_id && !fault.predicate) {
        fault.op = operation;
        fault.site = site;
    }
    return -1;
}
#define invalid(error) invalid_at((error),__func__,SOURCE_SITE)

static int unavailable_at(const char *operand, const char *op, const char *site,
                          int error, bool returned, long rc, int native_errno)
{
    if (!fault.class_id)
        fault = (struct comparison_fault){.predicate=operand,.site=site,.op=op,.returned=returned,
                                          .native_rc=rc,.native_errno=native_errno};
    errno = error;
    return -1;
}

#define MISSING(operand,op,error) unavailable_at(operand,op,SOURCE_SITE,error,false,0,0)
#define ABSENT(value,operand) (!(value) && MISSING(operand,__func__,ENODATA))
#define SHORT(operand,op,rc) unavailable_at(operand,op,SOURCE_SITE,ENODATA,true,rc,0)

static int measured_native(const char *op, long rc)
{
    fault.op = op;
    fault.native_rc = rc;
    fault.returned = true;
    return invalid(EPROTO);
}

/* v7:35-37,127. One serialized refusal batch. Authentication can contribute
 * at most one outcome per socket, stat, status, namespace, image and poll
 * predicate below (at most 22). Clone return contributes at most six. */
struct predicate_outcome {
    struct comparison_fault problem;
    struct native_failure native;
    int error;
};
static struct predicate_outcome predicates[24];
static size_t predicate_count, primary_predicate;

static void save_predicate(int error)
{
    predicates[predicate_count++] = (struct predicate_outcome){fault,last_native_failure,error};
    fault = (struct comparison_fault){0};
    last_native_failure = (struct native_failure){0};
}

static void check_word(const char *cls, const char *name, const char *site,
                       __int128 expected, __int128 actual, const char *op, long rc)
{
    if (actual == expected)
        return;
    wrong_value(cls,name,site,expected,actual);
    fault.op = op;
    fault.native_rc = rc;
    fault.returned = true;
    save_predicate(ESTALE);
}

static int reduce_predicates(void)
{
    if (!predicate_count)
        return 0;
    primary_predicate = 0;
    for (size_t i=0; i<predicate_count; ++i) {
        if (predicates[i].problem.class_id) {
            primary_predicate = i;
            break;
        }
    }
    const struct predicate_outcome *primary = &predicates[primary_predicate];
    fault = primary->problem;
    last_native_failure = primary->native;
    errno = primary->error;
    return -1;
}

static inline void finish(int code)
{
    K1(exit_group, code);
    __builtin_unreachable();
}

/* All four prepare recipes are freestanding. Both principals enter main through this stub. */
__asm__(".text\n.weak _start\n.type _start,@function\n_start:\n"
        "xor %ebp,%ebp\nmov (%rsp),%rdi\nlea 8(%rsp),%rsi\n"
        "and $-16,%rsp\ncall main\nmov %eax,%edi\nmov $231,%eax\nsyscall\nud2\n");

static inline int fd_close(int fd)
{
    return result(K1(close, fd));
}

static inline int fd_open(int dir, const char *name, int flags)
{
    return result(K4(openat, dir, name, flags, 0));
}

static inline int fd_stat(int fd, struct stat *st)
{
    return result(K2(fstat, fd, st));
}

static int same_bytes(const void *lhs, const void *rhs, size_t n)
{
    const unsigned char *a = lhs, *b = rhs;
    for (size_t i = 0; i < n; i++)
        if (a[i] != b[i])
            return 0;
    return 1;
}

static bool differs_bytes(const void *actual, const void *expected, size_t length,
                          const char *site)
{
    const unsigned char *a = actual, *e = expected;
    for (size_t i=0; i<length; ++i) {
        if (e[i] != a[i]) {
            wrong_value("F6","byte_equality",site,e[i],a[i]);
            fault.byte_mismatch = true;
            fault.byte_index = i;
            return true;
        }
    }
    return false;
}

static size_t str_length(const char *s)
{
    size_t n = 0;
    while (s[n])
        n++;
    return n;
}

static bool same_string(const char *a, const char *b)
{
    size_t n = str_length(a);
    return n == str_length(b) && same_bytes(a, b, n);
}

static inline int poll_handle(int fd, short *bits)
{
    struct pollfd p = { .fd = fd, .events = POLLIN };
    long rc = result(K3(poll, &p, 1, 0));
    *bits = p.revents;
    return rc;
}

/* v7:62,77,89. All intervals use the origin sample. */
struct clock_sample {
    uint64_t seq, m0, r, b, m1;
};

static int clock_word(int clock_id, uint64_t *ns)
{
    struct timespec t;
    if (result(K2(clock_gettime, clock_id, &t)) < 0)
        return -1;
    if (OUTSIDE("F5",t.tv_sec,<,0) || OUTSIDE("F5",t.tv_nsec,<,0) || OUTSIDE("F5",t.tv_nsec,>=,1000000000) ||
        OUTSIDE("F5",(uint64_t)t.tv_sec,>,(UINT64_MAX-(uint64_t)t.tv_nsec)/UINT64_C(1000000000)) ||
        __builtin_mul_overflow((uint64_t)t.tv_sec, UINT64_C(1000000000), ns) ||
        __builtin_add_overflow(*ns, (uint64_t)t.tv_nsec, ns)) {
        fault.returned = true;
        fault.op = "clock_gettime";
        fault.native_rc = 0;
        return invalid(EOVERFLOW);
    }
    return 0;
}

static uint64_t sample_seq;
static struct clock_sample previous_sample;
int compare_clock(const struct clock_sample *a, const struct clock_sample *b, bool local);

/* design choice: v7:36,62,176. A sequence allocated to a partial clock is not a
 * completed interval. Retain exactly the words returned before the loss. */
static struct clock_sample partial_clock;
static unsigned partial_clock_words;
static bool clock_incomplete;

static int take_clock(struct clock_sample *out)
{
    if (OUTSIDE("F5",sample_seq,==,UINT64_MAX))
        return invalid(EOVERFLOW);
    struct clock_sample sample = {.seq=++sample_seq};
    const int ids[] = {CLOCK_MONOTONIC,CLOCK_REALTIME,CLOCK_BOOTTIME,CLOCK_MONOTONIC};
    uint64_t *const words[] = {&sample.m0,&sample.r,&sample.b,&sample.m1};
    for (unsigned i=0; i<4; ++i) {
        if (clock_word(ids[i],words[i])) {
            if (!clock_incomplete) {
                partial_clock = sample;
                partial_clock_words = i;
                clock_incomplete = true;
            }
            return -1;
        }
    }
    if (OUTSIDE("F5",sample.m1,<,sample.m0) ||
        OUTSIDE("F5",sample.m1-sample.m0,>,5000000) ||
        (previous_sample.seq && compare_clock(&previous_sample,&sample,true))) {
        if (!clock_incomplete) {
            partial_clock = sample;
            partial_clock_words = 4;
            clock_incomplete = true;
        }
        return invalid(ERANGE);
    }
    *out = sample;
    previous_sample = sample;
    return 0;
}

static bool offsets_agree(uint64_t x, const struct clock_sample *a,
                          uint64_t y, const struct clock_sample *b)
{
    __int128 low_a = (__int128)x - a->m1, high_a = (__int128)x - a->m0;
    __int128 low_b = (__int128)y - b->m1, high_b = (__int128)y - b->m0;
    return !(OUTSIDE("F5",low_a,<,INT64_MIN) || OUTSIDE("F5",high_a,>,INT64_MAX) ||
             OUTSIDE("F5",low_b,<,INT64_MIN) || OUTSIDE("F5",high_b,>,INT64_MAX) ||
             OUTSIDE("F5",low_b-high_a,>,10000000) || OUTSIDE("F5",low_a-high_b,>,10000000));
}

int compare_clock(const struct clock_sample *a, const struct clock_sample *b, bool local)
{
    if (OUTSIDE("F5",a->m1,<,a->m0) ||
            OUTSIDE("F5",b->m1,<,b->m0) ||
            OUTSIDE("F5",a->m1 - a->m0,>,5000000) ||
            OUTSIDE("F5",b->m1 - b->m0,>,5000000) ||
            (local && (OUTSIDE("F5",a->seq,>=,b->seq) || OUTSIDE("F5",a->m1,>,b->m0))) ||
            !offsets_agree(a->r, a, b->r, b) ||
            !offsets_agree(a->b, a, b->b, b))
        return invalid(ERANGE);
    return 0;
}

struct interval {
    struct clock_sample begin, end;
    long rc;
    int error;
    bool returned, timed;
};

/* v7:160,168-170. Save the last completed bracket separately from a
 * call whose native return survived its completion clock. */
static struct interval last_completed, loss_call;
static const char *loss_operation;
static struct clock_sample loss_detection;
static bool channel_loss;
static uint64_t loss_cutoff, expiry_observed;
static int expired_at(const char *pending, uint64_t now, uint64_t cutoff, const char *site)
{
    loss_cutoff = cutoff;
    expiry_observed = now;
    return unavailable_at(pending,pending,site,ETIMEDOUT,false,0,0);
}
#define EXPIRED(action,now,limit) expired_at(action,now,limit,SOURCE_SITE)

static int end_call(struct interval *i, long raw)
{
    i->rc = raw < 0 ? -1 : raw;
    i->error = raw < 0 ? (int)-raw : 0;
    i->returned = true;
    if (take_clock(&i->end) || compare_clock(&i->begin, &i->end, true))
        return -1;
    i->timed = true;
    last_completed = *i;
    return raw < 0 ? invalid(i->error) : 0;
}

/* v7:28,36,113,168. Keep the native live-handle test at its actual target. */
static int missing_live_poll(const char *operand, const char *site, int fd, int rc, short events)
{
    unavailable_at(operand,"poll",site,ESRCH,true,rc,0);
    fault.have_poll = true;
    fault.poll_fd = fd;
    fault.revents = events;
    return -1;
}

/* v7:18,56,98-100. Only fixed scoped proc leaves are read. */
#define DIRECTORY (O_RDONLY | O_DIRECTORY | O_NOFOLLOW | O_CLOEXEC)
#define READONLY (O_RDONLY | O_NOFOLLOW | O_CLOEXEC)
#define PROC_CAP 8192 /* design choice: v7:36,98; missing on an incomplete proc projection. */

struct read_result {
    bool attempted;
    long raw;
};

static int read_text_result(int dir, const char *leaf, char *buf, size_t cap, struct read_result *read)
{
    if (read) *read = (struct read_result){0};
    int fd = fd_open(dir, leaf, READONLY);
    if (fd < 0)
        return -1;
    size_t n = 0;
    long rc = 0;
    while (n < cap) {
        rc = K3(read, fd, buf + n, cap - n);
        if (rc <= 0)
            break;
        n += (size_t)rc;
    }
    if (read) *read = (struct read_result){true,rc < 0 ? rc : (long)n};
    long close_rc = K1(close, fd);
    if (rc < 0 || close_rc < 0)
        return result(rc < 0 ? rc : close_rc);
    if (n == cap)
        return unavailable_at("complete_proc_projection","read",SOURCE_SITE,ENOBUFS,true,(long)n,0);
    buf[n] = 0;
    return (int)n;
}

static int read_text(int dir, const char *leaf, char *buf, size_t cap)
{
    return read_text_result(dir,leaf,buf,cap,NULL);
}

static char *decimal_end(char *end, uint64_t v)
{
    *--end = 0;
    do {
        *--end = (char)('0' + v % 10);
        v /= 10;
    } while (v);
    return end;
}

static bool space(char c)
{
    return c == ' ' || c == '\t' || c == '\n';
}

static int number(const char **p, unsigned base, uint64_t *value)
{
    const char *s = *p;
    while (space(*s))
        ++s;
    if (base == 16 && s[0] == '0' && s[1] == 'x')
        s += 2;
    const char *start = s;
    uint64_t n = 0;
    for (;; ++s) {
        unsigned d;
        if (*s >= '0' && *s <= '9')
            d = (unsigned)(*s - '0');
        else if (*s >= 'a' && *s <= 'f')
            d = (unsigned)(*s - 'a') + 10;
        else
            break;
        if (d >= base)
            break;
        if (OUTSIDE("F5",n,>,(UINT64_MAX - d) / base))
            return invalid(EOVERFLOW);
        n = n * base + d;
    }
    if (s == start)
        return MISSING("numeric_projection","parse",ENODATA);
    *value = n;
    *p = s;
    return 0;
}

static int field(const char *buf, const char *label, unsigned base, uint64_t *value)
{
    size_t length = str_length(label);
    while (*buf) {
        const char *end = buf;
        while (*end && *end != '\n')
            ++end;
        if ((size_t)(end - buf) >= length && same_bytes(buf, label, length)) {
            const char *p = buf + length;
            while (p < end && space(*p))
                ++p;
            if (p == end || number(&p, base, value) || (p != end && !space(*p)))
                return MISSING(label,"proc_projection",ENODATA);
            return 0;
        }
        buf = *end ? end + 1 : end;
    }
    return MISSING(label,"proc_projection",ENODATA);
}

struct proc_stat {
    struct read_result read;
    uint64_t pid, ppid, ticks;
    char state;
    unsigned fields_read;
};

static int proc_stat(int dir, struct proc_stat *st)
{
    char buf[PROC_CAP];
    st->fields_read = 0;
    if (read_text_result(dir,"stat",buf,sizeof(buf),&st->read) < 0)
        return -1;
    const char *p = buf, *last = NULL;
    if (number(&p, 10, &st->pid))
        return -1;
    st->fields_read = 1;
    if (p[0] != ' ' || p[1] != '(')
        return MISSING("stat_projection","read_stat",ENODATA);
    for (; *p; ++p)
        if (*p == ')')
            last = p;
    if (!last || last[1] != ' ' || !last[2] || last[3] != ' ')
        return MISSING("stat_projection","read_stat",ENODATA);
    st->state = last[2];
    st->fields_read = 2;
    p = last + 4;
    if (number(&p, 10, &st->ppid))
        return -1;
    st->fields_read = 3;
    for (int f = 5; f <= 21; ++f) {
        if (*p != ' ')
            return MISSING("stat_projection","read_stat",ENODATA);
        ++p;
        while (*p && !space(*p))
            ++p;
    }
    if (number(&p, 10, &st->ticks))
        return -1;
    st->fields_read = 4;
    if (!space(*p))
        return MISSING("stat_projection","read_stat",ENODATA);
    return 0;
}

struct task_view {
    struct proc_stat stat, recheck;
    uint64_t tid, tgid, tracer, uid, gid, pidns, mntns;
    int poll_rc;
    short revents;
    struct stat exe;
    unsigned fields_read;
};

static int stat_at(int dir, const char *leaf, struct stat *st)
{
    return result(K4(newfstatat, dir, leaf, st, 0));
}

/* Caller establishes parenthood/registration before acquiring this scoped
 * directory. No observer takes an arbitrary PID as a launch argument. */
int sample_task(int dir, int bound_pidfd, pid_t bound, struct task_view *v)
{
    char text[PROC_CAP];
    struct proc_stat *after = &v->recheck;
    struct stat ns;
    v->fields_read = 0;
    if (proc_stat(dir,&v->stat) || read_text(dir,"status",text,sizeof(text)) < 0)
        return -1;
    uint64_t *const values[] = {&v->tid,&v->tgid,&v->tracer,&v->uid,&v->gid};
    const char *const names[] = {"Pid:","Tgid:","TracerPid:","Uid:","Gid:"};
    for (unsigned i=0; i<5; ++i) {
        if (field(text,names[i],10,values[i]))
            return MISSING(names[i],"read_status",ENODATA);
        ++v->fields_read;
    }
    if (stat_at(dir,"ns/pid",&ns))
        return -1;
    v->pidns = ns.st_ino;
    ++v->fields_read;
    if (stat_at(dir,"ns/mnt",&ns))
        return -1;
    v->mntns = ns.st_ino;
    ++v->fields_read;
    if (stat_at(dir,"exe",&v->exe))
        return -1;
    ++v->fields_read;
    if (proc_stat(dir,after))
        return -1;
    v->poll_rc = poll_handle(bound_pidfd,&v->revents);
    ++v->fields_read;
    if (v->poll_rc < 0)
        return -1;
    if (OUTSIDE("F2",v->tid,!=,(uint64_t)bound) || OUTSIDE("F2",v->stat.pid,!=,v->tid) ||
        OUTSIDE("F2",after->pid,!=,v->tid) || OUTSIDE("F2",after->ticks,!=,v->stat.ticks))
        return invalid(ESTALE);
    return 0;
}

/* v7:56,123. Preserve a signed nr and the register word actually read.
 * A task with no active syscall can supply -1 without a first argument. */
static int proc_pair_bytes(int dir, int64_t *nr, uint64_t *arg0, int *bytes)
{
    char buf[PROC_CAP];
    *bytes = read_text(dir,"syscall",buf,sizeof(buf));
    if (*bytes < 0)
        return -1;
    if (same_string(buf, "running\n"))
        return MISSING("stopped_syscall","read_syscall",EAGAIN);
    const char *p = buf;
    bool neg = *p == '-';
    if (neg)
        ++p;
    uint64_t magnitude;
    if (number(&p, 10, &magnitude) || OUTSIDE("F5",magnitude,>,INT64_MAX) || *p != ' ')
        return MISSING("syscall_projection","read_syscall",ENODATA);
    *nr = neg ? -(int64_t)magnitude : (int64_t)magnitude;
    if (*nr < 0)
        return MISSING("syscall_arg0","read_syscall",ENODATA);
    if (number(&p, 16, arg0) || !space(*p))
        return MISSING("syscall_projection","read_syscall",ENODATA);
    return 0;
}

static int proc_pair(int dir, int64_t *nr, uint64_t *arg0) /* v7:56,123 */
{ /* v7:56,123 */
    int bytes; /* v7:56,123 */
    return proc_pair_bytes(dir,nr,arg0,&bytes); /* v7:56,123 */
} /* v7:56,123 */

/* v7:83-85,96,108,114. Use separate stat and fdinfo observations. */
struct slot {
    int number;
    struct stat target;
    uint64_t ino, mount, flags;
    bool cloexec;
};

static int slot_in_dirs(int fds, int info, int fd, bool self, struct slot *s)
{
    char text[PROC_CAP], digits[21];
    const char *n = decimal_end(digits + sizeof(digits), (unsigned)fd);
    s->number = fd;
    if (stat_at(fds, n, &s->target) ||
            read_text(info, n, text, sizeof(text)) < 0 ||
            field(text, "ino:", 10, &s->ino) ||
            field(text, "mnt_id:", 10, &s->mount) ||
            field(text, "flags:", 8, &s->flags))
        return -1;
    s->cloexec = (s->flags & O_CLOEXEC) != 0;
    if (self) {
        long flags = result(K3(fcntl, fd, F_GETFD, 0));
        if (flags < 0)
            return -1;
        if (OUTSIDE("F1",((flags & FD_CLOEXEC) != 0),!=,s->cloexec))
            return invalid(EPROTO);
    }
    return 0;
}

struct dirent64 {
    uint64_t ino;
    int64_t offset;
    unsigned short reclen;
    unsigned char type;
    char name[];
};

/* v7:114,127,129. These brackets belong to the three opens performed by
 * this scan. Resolve identity from their exact numbers in the complete list. */
struct enumerator {
    int number;
    uint64_t open_begin, open_end, close_begin, close_end;
    uint64_t mode, dev, ino, mount;
};

static int open_enum_dir(int parent, const char *name, struct enumerator *e)
{
    if (e && clock_word(CLOCK_MONOTONIC,&e->open_begin))
        return -1;
    int fd = fd_open(parent,name,DIRECTORY);
    if (e && fd >= 0) {
        e->number = fd;
        if (clock_word(CLOCK_MONOTONIC,&e->open_end)) {
            K1(close,fd);
            return -1;
        }
    }
    return fd;
}

static int close_enum_dir(int fd, struct enumerator *e)
{
    int rc = e ? clock_word(CLOCK_MONOTONIC,&e->close_begin) : 0;
    long closed = K1(close,fd);
    if (rc || result(closed) < 0)
        return -1;
    if (!e) return 0;
    if (clock_word(CLOCK_MONOTONIC,&e->close_end))
        return -1;
    if (OUTSIDE("F5",e->open_end,<,e->open_begin) || OUTSIDE("F5",e->close_begin,<,e->open_end) ||
        OUTSIDE("F5",e->close_end,<,e->close_begin))
        return invalid(ERANGE);
    return 0;
}

struct inventory {
    struct enumerator enumerators[3]; /* proc/PID, fd, fdinfo */
    size_t count, sampled;
    struct slot slots[16];
};

static int collect_numbers(int dir, struct inventory *v)
{
    /* design choice: v7:114; multiple getdents64 batches, never truncate the list. */
    _Alignas(8) char batch[1024];
    for (;;) {
        long size = result(K3(getdents64, dir, batch, sizeof(batch)));
        if (size <= 0)
            return (int)size;
        for (size_t i = 0; i < (size_t)size;) {
            const size_t header = offsetof(struct dirent64, name);
            struct dirent64 *d = (void *)(batch + i);
            size_t remaining = (size_t)size - i;
            if (remaining <= header || d->reclen <= header || d->reclen > remaining ||
                (d->reclen & 7))
                return MISSING("directory_entry_length","getdents64",EPROTO);
            size_t bound = d->reclen - header, n = 0;
            while (n < bound && d->name[n])
                ++n;
            if (n == bound)
                return MISSING("directory_entry_name","getdents64",EPROTO);
            i += d->reclen;
            const char *p = d->name;
            if (same_string(p, ".") || same_string(p, ".."))
                continue;
            uint64_t fd;
            if (number(&p, 10, &fd) || *p || fd > INT_MAX)
                return MISSING("fd_number","getdents64",EPROTO);
            if (OUTSIDE("F5",++v->count,>,16))
                return invalid(E2BIG);
            size_t j = v->count - 1;
            while (j && v->slots[j-1].number > (int)fd) {
                v->slots[j].number = v->slots[j-1].number;
                --j;
            }
            if (j && OUTSIDE("F1",v->slots[j-1].number,==,(int)fd))
                return invalid(ESTALE);
            v->slots[j].number = (int)fd;
        }
    }
}

int inventory_slots(int dir, bool self, struct inventory *v)
{
    v->count = v->sampled = 0;
    int fds = open_enum_dir(dir,"fd",self ? &v->enumerators[1] : NULL);
    if (fds < 0)
        return -1;
    int info = open_enum_dir(dir,"fdinfo",self ? &v->enumerators[2] : NULL);
    int rc = info < 0 ? -1 : collect_numbers(fds, v);
    while (!rc && v->sampled < v->count) {
        struct slot *s = &v->slots[v->sampled];
        rc = slot_in_dirs(fds, info, s->number, self, s);
        if (!rc)
            ++v->sampled;
    }
    for (unsigned i=0; self && !rc && i<3; ++i) {
        struct enumerator *e = &v->enumerators[i];
        size_t j = 0;
        while (j < v->sampled && v->slots[j].number != e->number)
            ++j;
        if (j == v->sampled) {
            wrong_value("F1","enumerator_membership",SOURCE_SITE,e->number,-1);
            rc = invalid(ESTALE);
            break;
        }
        const struct slot *slot = &v->slots[j];
        e->mode = slot->flags & O_ACCMODE;
        e->dev = slot->target.st_dev;
        e->ino = slot->target.st_ino;
        e->mount = slot->mount;
        if (OUTSIDE("F1",e->mode,!=,O_RDONLY) ||
            OUTSIDE("F1",slot->target.st_mode & S_IFMT,!=,S_IFDIR))
            rc = invalid(ESTALE);
    }
    int close_info = info < 0 ? 0 : close_enum_dir(info,self ? &v->enumerators[2] : NULL);
    int close_fds = close_enum_dir(fds,self ? &v->enumerators[1] : NULL);
    return rc || close_info || close_fds ? -1 : 0;
}

static bool equal_slot(const struct slot *a, const struct slot *b)
{
    return a->number == b->number && a->target.st_dev == b->target.st_dev &&
           a->target.st_ino == b->target.st_ino && a->target.st_mode == b->target.st_mode &&
           a->ino == b->ino && a->mount == b->mount &&
           a->flags == b->flags && a->cloexec == b->cloexec;
}

struct held_view {
    struct task_view task;
    struct slot slot;
    int64_t nr;
    uint64_t arg0;
};

int observe_held(int dir, int pidfd, pid_t tid, int fd, struct held_view *h)
{
    if (sample_task(dir, pidfd, tid, &h->task) || proc_pair(dir, &h->nr, &h->arg0))
        return -1;
    int fds = fd_open(dir, "fd", DIRECTORY);
    if (fds < 0)
        return -1;
    int info = fd_open(dir, "fdinfo", DIRECTORY);
    int rc = info < 0 ? -1 : slot_in_dirs(fds, info, fd, false, &h->slot);
    long c1 = info < 0 ? 0 : K1(close, info), c2 = K1(close, fds);
    return rc < 0 ? -1 : (int)result(c1 < 0 ? c1 : c2);
}

/* v7:68,96,102. SHA-256 on original octets, including the journal LF.
 * The 64 round constants and eight initial words are SHA-256 parameters. */
struct sha256 {
    uint32_t state[8];
    uint64_t bytes;
    unsigned char block[64];
};

static uint32_t rotate(uint32_t x, unsigned n)
{
    return (x >> n) | (x << (32 - n));
}

static void compress(struct sha256 *s)
{
    static const uint32_t k[64] = {
        0x428a2f98,0x71374491,0xb5c0fbcf,0xe9b5dba5,0x3956c25b,0x59f111f1,0x923f82a4,0xab1c5ed5,
        0xd807aa98,0x12835b01,0x243185be,0x550c7dc3,0x72be5d74,0x80deb1fe,0x9bdc06a7,0xc19bf174,
        0xe49b69c1,0xefbe4786,0x0fc19dc6,0x240ca1cc,0x2de92c6f,0x4a7484aa,0x5cb0a9dc,0x76f988da,
        0x983e5152,0xa831c66d,0xb00327c8,0xbf597fc7,0xc6e00bf3,0xd5a79147,0x06ca6351,0x14292967,
        0x27b70a85,0x2e1b2138,0x4d2c6dfc,0x53380d13,0x650a7354,0x766a0abb,0x81c2c92e,0x92722c85,
        0xa2bfe8a1,0xa81a664b,0xc24b8b70,0xc76c51a3,0xd192e819,0xd6990624,0xf40e3585,0x106aa070,
        0x19a4c116,0x1e376c08,0x2748774c,0x34b0bcb5,0x391c0cb3,0x4ed8aa4a,0x5b9cca4f,0x682e6ff3,
        0x748f82ee,0x78a5636f,0x84c87814,0x8cc70208,0x90befffa,0xa4506ceb,0xbef9a3f7,0xc67178f2
    };
    uint32_t w[64];
    for (size_t i = 0; i < 16; ++i) {
        const unsigned char *p = &s->block[i*4];
        w[i] = (uint32_t)p[0] << 24 | (uint32_t)p[1] << 16 | (uint32_t)p[2] << 8 | p[3];
    }
    for (size_t i = 16; i < 64; ++i) {
        uint32_t x = w[i-15], y = w[i-2];
        w[i] = w[i-16] + (rotate(x,7) ^ rotate(x,18) ^ (x >> 3)) +
               w[i-7] + (rotate(y,17) ^ rotate(y,19) ^ (y >> 10));
    }
    uint32_t a=s->state[0], b=s->state[1], c=s->state[2], d=s->state[3];
    uint32_t e=s->state[4], f=s->state[5], g=s->state[6], h=s->state[7];
    for (size_t i = 0; i < 64; ++i) {
        uint32_t t1 = h + (rotate(e,6) ^ rotate(e,11) ^ rotate(e,25)) +
                      ((e & f) ^ (~e & g)) + k[i] + w[i];
        uint32_t t2 = (rotate(a,2) ^ rotate(a,13) ^ rotate(a,22)) +
                      ((a & b) ^ (a & c) ^ (b & c));
        h=g; g=f; f=e; e=d+t1; d=c; c=b; b=a; a=t1+t2;
    }
    s->state[0]+=a; s->state[1]+=b; s->state[2]+=c; s->state[3]+=d;
    s->state[4]+=e; s->state[5]+=f; s->state[6]+=g; s->state[7]+=h;
}

static struct sha256 hash_start(void)
{
    return (struct sha256){ .state = {0x6a09e667,0xbb67ae85,0x3c6ef372,0xa54ff53a,
                                      0x510e527f,0x9b05688c,0x1f83d9ab,0x5be0cd19} };
}

static void hash_add(struct sha256 *s, const unsigned char *p, size_t n)
{
    while (n) {
        size_t used = s->bytes % 64, take = 64 - used;
        if (take > n)
            take = n;
        for (size_t i = 0; i < take; ++i)
            s->block[used+i] = p[i];
        s->bytes += take;
        p += take;
        n -= take;
        if (!(s->bytes % 64))
            compress(s);
    }
}

static void hash_end(struct sha256 s, char hex[65])
{
    static const char digits[] = "0123456789abcdef";
    unsigned char pad[64] = {0x80}, len[8];
    uint64_t bits = s.bytes * 8;
    for (size_t i = 0; i < 8; ++i)
        len[7-i] = (unsigned char)(bits >> (8*i));
    size_t used = s.bytes % 64;
    hash_add(&s, pad, used < 56 ? 56-used : 120-used);
    hash_add(&s, len, sizeof(len));
    for (size_t i = 0; i < 64; ++i)
        hex[i] = digits[(s.state[i/8] >> (28 - (i%8)*4)) & 15];
    hex[64] = 0;
}

struct original_pin {
    dev_t dir_dev, dev;
    ino_t dir_ino, ino;
    uint64_t mount;
};

struct prefix {
    uint64_t length;
    char digest[65], proof[65];
};

struct readback {
    struct stat parent, opened;
    uint64_t mount;
    struct prefix actual;
    struct interval open_call, read_call;
};

static int local_mount(int fd, uint64_t *mnt)
{
    int dir = fd_open(AT_FDCWD, "/proc/self/fdinfo", DIRECTORY);
    if (dir < 0)
        return -1;
    char digits[21], buf[PROC_CAP];
    int n = read_text(dir, decimal_end(digits+sizeof(digits), (unsigned)fd), buf, sizeof(buf));
    long closed = K1(close, dir);
    if (n < 0 ||
            result(closed) < 0)
        return -1;
    return field(buf, "mnt_id:", 10, mnt);
}

#define ROW_LIMIT (1U << 20)
#define STREAM_LIMIT (16U << 20)

/* v7:124,145-147. Read exactly [0,q.length). Further rows may already
 * exist. The LF ending each row belongs to that row's own proof. */
static long read_prefix(int fd, uint64_t length, struct prefix *p)
{
    unsigned char block[4096]; /* design choice: v7:145-147; bounded pread chunk. */
    struct sha256 through = hash_start(), row = hash_start();
    p->length = 0;
    while (p->length < length) {
        uint64_t want = length - p->length;
        if (want > sizeof(block))
            want = sizeof(block);
        long n = K4(pread64, fd, block, want, p->length);
        if (n <= 0)
            return n < 0 ? n : (long)p->length;
        hash_add(&through, block, n);
        p->length += n;
        size_t start = 0;
        for (size_t i = 0; i < (size_t)n; ++i) {
            if (block[i] != '\n')
                continue;
            hash_add(&row, block+start, i+1-start);
            if (OUTSIDE("F5",row.bytes,>=,ROW_LIMIT))
                return -E2BIG;
            if (p->length == length && i+1 == (size_t)n)
                hash_end(row, p->proof);
            row = hash_start();
            start = i+1;
        }
        hash_add(&row, block+start, (size_t)n-start);
        if (OUTSIDE("F5",row.bytes,>=,ROW_LIMIT))
            return -E2BIG;
    }
    hash_end(through, p->digest);
    if (row.bytes) { SHORT("final_row_lf","pread64",p->length); return -EBADMSG; }
    return (long)p->length;
}

int original_check(int dir, const struct original_pin *pin,
                   const struct prefix *q, struct readback *out)
{
    if (OUTSIDE("F5",q->length,==,0) ||
            OUTSIDE("F5",q->length,>,STREAM_LIMIT))
        return invalid(ERANGE);
    if (fd_stat(dir, &out->parent))
        return -1;
    if (OUTSIDE("F4",out->parent.st_dev,!=,pin->dir_dev) ||
            OUTSIDE("F4",out->parent.st_ino,!=,pin->dir_ino))
        return invalid(ESTALE);
    if (take_clock(&out->open_call.begin))
        return -1;
    long fd = K4(openat, dir, "events.jsonl", READONLY | O_NONBLOCK, 0);
    int rc = end_call(&out->open_call, fd);
    if (fd < 0)
        return -1;
    if (!rc && (fd_stat(fd, &out->opened) || local_mount(fd, &out->mount)))
        rc = -1;
    if (!rc && (OUTSIDE("F4",(out->opened.st_mode & S_IFMT),!=,S_IFREG) ||
            OUTSIDE("F4",out->opened.st_dev,!=,pin->dev) ||
            OUTSIDE("F4",out->opened.st_ino,!=,pin->ino) ||
            OUTSIDE("F4",out->mount,!=,pin->mount)))
        rc = invalid(ESTALE);
    if (!rc)
        rc = take_clock(&out->read_call.begin);
    if (!rc) {
        long count = read_prefix(fd, q->length, &out->actual);
        int error = 0;
        if (count >= 0 && (uint64_t)count != q->length)
            error = ENODATA;
        else if (count >= 0 && (differs_bytes(out->actual.digest,q->digest,64,SOURCE_SITE) ||
                                differs_bytes(out->actual.proof,q->proof,64,SOURCE_SITE)))
            error = EBADMSG;
        if (count < 0 && (fault.class_id || fault.predicate) && (count == -E2BIG || count == -EBADMSG)) {
            error = (int)-count;
            count = (long)out->actual.length;
        }
        rc = end_call(&out->read_call,count);
        if (!rc && error)
            rc = error == ENODATA ? SHORT("complete_original_prefix","pread64",count) : invalid(error);
    }
    long closed = K1(close, fd);
    return rc < 0 ? -1 : (int)result(closed);
}

struct receipt {
    struct interval file_sync, dir_sync;
    struct readback readback;
};

static int sync_call(int fd, struct interval *i)
{
    if (take_clock(&i->begin))
        return -1;
    return end_call(i, K1(fsync, fd));
}

int durable_prefix(int writer, int dir, const struct original_pin *pin,
                   const struct prefix *q, struct receipt *r)
{
    if (sync_call(writer,&r->file_sync) || sync_call(dir,&r->dir_sync) ||
        original_check(dir,pin,q,&r->readback))
        return -1;
    if (OUTSIDE("F5",r->file_sync.end.m1,>,r->dir_sync.begin.m0) ||
            OUTSIDE("F5",r->dir_sync.end.m1,>,r->readback.open_call.begin.m0) ||
            OUTSIDE("F5",r->readback.open_call.end.m1,>,r->readback.read_call.begin.m0))
        return invalid(ERANGE);
    return 0;
}

static bool same_stat(const struct stat *a, const struct stat *b)
{
    return a->st_dev == b->st_dev && a->st_ino == b->st_ino &&
           a->st_uid == b->st_uid && a->st_gid == b->st_gid &&
           a->st_mode == b->st_mode && a->st_nlink == b->st_nlink &&
           a->st_size == b->st_size && a->st_mtim.tv_sec == b->st_mtim.tv_sec &&
           a->st_mtim.tv_nsec == b->st_mtim.tv_nsec;
}

struct file_view {
    struct stat before, after;
    uint64_t mount, bytes;
    char sha256[65];
};

static bool differs_stat(const struct stat *, const struct stat *, const char *);

static int hash_file(int fd, struct file_view *v, uint64_t expected_length)
{
    if (fd_stat(fd, &v->before) || local_mount(fd, &v->mount))
        return -1;
    if (OUTSIDE("F4",(v->before.st_mode & S_IFMT),!=,S_IFREG) ||
            OUTSIDE("F4",v->before.st_size,<,0) ||
            OUTSIDE("F4",(uint64_t)v->before.st_size,!=,expected_length))
        return invalid(ESTALE);
    struct sha256 hash = hash_start();
    unsigned char buf[4096]; /* design choice: v7:45; public file hashing chunk. */
    v->bytes = 0;
    while (v->bytes < expected_length) {
        size_t n = sizeof(buf);
        if (n > expected_length - v->bytes)
            n = expected_length - v->bytes;
        long rc = result(K4(pread64, fd, buf, n, v->bytes));
        if (rc <= 0)
            return rc < 0 ? -1 : SHORT("file_bytes","pread64",rc);
        hash_add(&hash, buf, rc);
        v->bytes += rc;
    }
    hash_end(hash, v->sha256);
    if (fd_stat(fd, &v->after))
        return -1;
    return differs_stat(&v->after,&v->before,SOURCE_SITE) ? invalid(ESTALE) : 0;
}

/* v7:68,72-96,102,149-158. These are canonical byte writers; structure
 * members are emitted in unsigned ASCII order, with no implicit newline. */
struct bytes {
    char *p;
    size_t used, cap, requested;
    int error;
};

static void put(struct bytes *b, const char *p, size_t len)
{
    if (b->error)
        return;
    if (len > b->cap-b->used) {
        b->requested = len;
        b->error = E2BIG;
        return;
    }
    for (size_t i = 0; i < len; ++i)
        b->p[b->used++] = p[i];
}

#define LIT(b,s) put((b),(s),sizeof(s)-1)

static void quoted(struct bytes *b, const char *s)
{
    LIT(b,"\"");
    for (; !b->error && *s; ++s) {
        if ((unsigned char)*s < 32 || (unsigned char)*s > 126 || *s == '\\' || *s == '"') {
            b->requested = 1;
            b->error = EILSEQ;
            return;
        }
        put(b,s,1);
    }
    LIT(b,"\"");
}

static void u64_json(struct bytes *b, uint64_t value)
{
    char digits[21];
    char *n = decimal_end(digits+sizeof(digits),value);
    put(b,n,(size_t)(digits+sizeof(digits)-1-n));
}

static void i64_json(struct bytes *b, int64_t n)
{
    if (n < 0) {
        LIT(b,"-");
        u64_json(b,0-(uint64_t)n);
    } else {
        u64_json(b,(uint64_t)n);
    }
}

static void abi_integer_json(struct bytes *b, __int128 value)
{
    if (value < INT64_MIN || value > UINT64_MAX) {
        unsigned __int128 magnitude = value < 0 ? -(unsigned __int128)value : (unsigned __int128)value;
        LIT(b,"{\"high\":"); u64_json(b,(uint64_t)(magnitude>>64));
        LIT(b,",\"low\":"); u64_json(b,(uint64_t)magnitude);
        LIT(b,",\"negative\":"); put(b,value < 0 ? "true" : "false",value < 0 ? 4 : 5);
        LIT(b,"}");
    } else if (value < 0)
        i64_json(b,(int64_t)value);
    else
        u64_json(b,(uint64_t)value);
}

struct fields {
    struct bytes data;
    size_t count;
};

static void fields_start(struct fields *f, char *raw, size_t cap)
{
    *f = (struct fields){.data={.p=raw,.cap=cap}};
    LIT(&f->data,"[");
}

static struct bytes *field_value(struct fields *f, const char *name)
{
    if (f->count++)
        LIT(&f->data,",");
    LIT(&f->data,"{\"field\":"); quoted(&f->data,name); LIT(&f->data,",\"value\":");
    return &f->data;
}

static void field_uint(struct fields *f, const char *name, uint64_t value)
{
    u64_json(field_value(f,name),value); LIT(&f->data,"}");
}

static void field_int(struct fields *f, const char *name, int64_t value)
{
    i64_json(field_value(f,name),value); LIT(&f->data,"}");
}

static void field_text(struct fields *f, const char *name, const char *value)
{
    quoted(field_value(f,name),value); LIT(&f->data,"}");
}

static void hex_json(struct bytes *b, const unsigned char *p, size_t n)
{
    static const char digits[] = "0123456789abcdef";
    LIT(b,"\"");
    for (size_t i = 0; i < n; ++i) {
        char pair[] = { digits[p[i] >> 4], digits[p[i] & 15] };
        put(b,pair,2);
    }
    LIT(b,"\"");
}

struct birth {
    uint64_t pid, ticks, uid, gid;
    char digest[65];
};

static void birth_json(struct bytes *b, const struct birth *p)
{
    LIT(b,"{\"cred_source\":\"proc_status_real\",\"exe_sha256\":"); quoted(b,p->digest);
    LIT(b,",\"gid\":"); u64_json(b,p->gid);
    LIT(b,",\"pid\":"); u64_json(b,p->pid);
    LIT(b,",\"start_ticks\":"); u64_json(b,p->ticks);
    LIT(b,",\"uid\":"); u64_json(b,p->uid);
    LIT(b,"}");
}

struct ref {
    const char *writer;
    uint64_t seq, cursor, loss;
    char previous[65];
    struct prefix prefix;
};

static void ref_json(struct bytes *b, const struct ref *r)
{
    LIT(b,"{\"cursor_end\":"); u64_json(b,r->cursor);
    LIT(b,",\"loss_end\":"); u64_json(b,r->loss);
    LIT(b,",\"previous\":"); quoted(b,r->previous);
    LIT(b,",\"proof\":"); quoted(b,r->prefix.proof);
    LIT(b,",\"seq\":"); u64_json(b,r->seq);
    LIT(b,",\"through_len\":"); u64_json(b,r->prefix.length);
    LIT(b,",\"through_sha256\":"); quoted(b,r->prefix.digest);
    LIT(b,",\"writer\":"); quoted(b,r->writer);
    LIT(b,"}");
}

static void field_ref(struct fields *f, const char *name, const struct ref *ref)
{
    if (ref->seq) {
        ref_json(field_value(f,name),ref);
        LIT(&f->data,"}");
    }
}

static bool same_ref(const struct ref *a, const struct ref *b)
{
    return same_string(a->writer,b->writer) && a->seq == b->seq &&
           a->cursor == b->cursor && a->loss == b->loss &&
           a->prefix.length == b->prefix.length && same_bytes(a->previous,b->previous,64) &&
           same_bytes(a->prefix.proof,b->prefix.proof,64) &&
           same_bytes(a->prefix.digest,b->prefix.digest,64);
}

/* v7:35,174. An observed TID or event can have more than one permitted value. */
static bool outside_set(const char *predicate, const char *site, long actual,
                        const long *allowed, size_t count)
{
    for (size_t i=0; i<count; ++i)
        if (actual == allowed[i]) return false;
    wrong_value("F2",predicate,site,0,actual);
    struct bytes e={.p=fault.expected_json,.cap=sizeof(fault.expected_json)};
    struct bytes a={.p=fault.actual_json,.cap=sizeof(fault.actual_json)};
    LIT(&e,"[");
    for (size_t i=0; i<count; ++i) {
        if (i) LIT(&e,",");
        i64_json(&e,allowed[i]);
    }
    LIT(&e,"]");
    i64_json(&a,actual);
    fault.expected_bytes=e.used;
    fault.actual_bytes=a.used;
    return true;
}

static void slot_json(struct bytes *b, const struct slot *s)
{
    LIT(b,"{\"cloexec\":");
    if (s->cloexec) { LIT(b,"true"); } else { LIT(b,"false"); }
    LIT(b,",\"fdinfo_flags\":"); u64_json(b,s->flags);
    LIT(b,",\"fdinfo_ino\":"); u64_json(b,s->ino);
    LIT(b,",\"fdinfo_mnt_id\":"); u64_json(b,s->mount);
    LIT(b,",\"number\":"); u64_json(b,s->number);
    LIT(b,",\"target_mode\":"); u64_json(b,s->target.st_mode);
    LIT(b,",\"target_stat_dev\":"); u64_json(b,s->target.st_dev);
    LIT(b,",\"target_stat_ino\":"); u64_json(b,s->target.st_ino);
    LIT(b,"}");
}

static void stat_json(struct bytes *, const struct stat *);

static bool differs_slot(const struct slot *actual, const struct slot *expected,
                           const char *site)
{
    if (equal_slot(actual,expected))
        return false;
    wrong_value("F1","slot",site,0,0);
    struct bytes e = {.p=fault.expected_json,.cap=sizeof(fault.expected_json)};
    struct bytes a = {.p=fault.actual_json,.cap=sizeof(fault.actual_json)};
    slot_json(&e,expected); slot_json(&a,actual);
    if (!e.error && !a.error) {
        fault.expected_bytes=e.used;
        fault.actual_bytes=a.used;
    }
    return true;
}
static bool differs_ref(const struct ref *actual, const struct ref *expected,
                           const char *site)
{
    if (same_ref(actual,expected))
        return false;
    wrong_value("F6","ref",site,0,0);
    struct bytes e = {.p=fault.expected_json,.cap=sizeof(fault.expected_json)};
    struct bytes a = {.p=fault.actual_json,.cap=sizeof(fault.actual_json)};
    ref_json(&e,expected); ref_json(&a,actual);
    if (!e.error && !a.error) {
        fault.expected_bytes=e.used;
        fault.actual_bytes=a.used;
    }
    return true;
}
static bool differs_stat(const struct stat *actual, const struct stat *expected,
                           const char *site)
{
    if (same_stat(actual,expected))
        return false;
    wrong_value("F1","stat",site,0,0);
    struct bytes e = {.p=fault.expected_json,.cap=sizeof(fault.expected_json)};
    struct bytes a = {.p=fault.actual_json,.cap=sizeof(fault.actual_json)};
    stat_json(&e,expected); stat_json(&a,actual);
    if (!e.error && !a.error) {
        fault.expected_bytes=e.used;
        fault.actual_bytes=a.used;
    }
    return true;
}
static void clock_json(struct bytes *b, const struct clock_sample *c)
{
    LIT(b,"{\"b\":"); u64_json(b,c->b);
    LIT(b,",\"m0\":"); u64_json(b,c->m0);
    LIT(b,",\"m1\":"); u64_json(b,c->m1);
    LIT(b,",\"r\":"); u64_json(b,c->r);
    LIT(b,",\"sample_seq\":"); u64_json(b,c->seq);
    LIT(b,"}");
}

/* Array order is proc/PID, fd, fdinfo. Each interval brackets one native
 * call. Store the last three times as ns offsets from this open_begin
 * to limit the size of the parked frame (v7:68,114,129). */
static void enumerators_json(struct bytes *b, const struct inventory *inventory)
{
    LIT(b,"[");
    for (unsigned i=0; i<3; ++i) {
        const struct enumerator *e = &inventory->enumerators[i];
        if (i) { LIT(b,","); }
        LIT(b,"["); u64_json(b,e->number); LIT(b,","); u64_json(b,e->mode);
        LIT(b,","); u64_json(b,e->dev); LIT(b,","); u64_json(b,e->ino);
        LIT(b,","); u64_json(b,e->mount); LIT(b,","); u64_json(b,e->open_begin);
        LIT(b,","); u64_json(b,e->open_end-e->open_begin); LIT(b,","); u64_json(b,e->close_begin-e->open_begin);
        LIT(b,","); u64_json(b,e->close_end-e->open_begin); LIT(b,"]");
    }
    LIT(b,"]");
}

/* design choice: v7:62,89,164; last pre-call MONOTONIC and first post-call MONOTONIC. */
static void inventory_call_json(struct bytes *b, const struct interval *i, const char *op,
                                const char *object, const char *cut, const struct inventory *inventory)
{
    if (!i->returned || !i->timed) {
        if (!b->error) b->error = ENODATA;
        return;
    }
    LIT(b,"{\"begin_clock\":"); clock_json(b,&i->begin);
    LIT(b,",\"begin_ns\":"); u64_json(b,i->begin.m1);
    LIT(b,",\"cut\":"); quoted(b,cut);
    LIT(b,",\"end_clock\":"); clock_json(b,&i->end);
    LIT(b,",\"end_ns\":"); u64_json(b,i->end.m0);
    if (inventory) {
        LIT(b,",\"enumerators\":"); enumerators_json(b,inventory);
    }
    LIT(b,",\"errno\":");
    if (i->error) { u64_json(b,i->error); } else { LIT(b,"null"); }
    LIT(b,",\"object\":"); quoted(b,object);
    LIT(b,",\"op\":"); quoted(b,op);
    LIT(b,",\"rc\":"); i64_json(b,i->rc);
    LIT(b,"}");
}

static void call_json(struct bytes *b, const struct interval *i, const char *op,
                      const char *object, const char *cut)
{
    inventory_call_json(b,i,op,object,cut,NULL);
}

struct binding {
    const char *boot, *run, *stimulus;
    struct birth reader, holder, subject;
};

struct registration {
    struct binding binding;
    struct ref registration, generation;
    struct slot slot;
    char challenge[65];
    uint64_t tid;
};

struct transfer {
    struct ref arm, held, durable, consume, consume_durable;
    char ack_hash[65];
    uint64_t run_start, arm_begin, stop_ns, fsynced_ns, consumed_ns;
};

static int deadline(uint64_t start, uint64_t arm, uint64_t *limit)
{
    uint64_t run, edge;
    if (OUTSIDE("F5",start,>,UINT64_MAX-UINT64_C(10000000000)) ||
        OUTSIDE("F5",arm,>,UINT64_MAX-UINT64_C(2000000000)) ||
        __builtin_add_overflow(start,UINT64_C(10000000000),&run) ||
        __builtin_add_overflow(arm,UINT64_C(2000000000),&edge))
        return invalid(EOVERFLOW);
    *limit = run < edge ? run : edge;
    return 0;
}

static void fd_json(struct bytes *b, const struct ref *generation, const struct slot *s)
{
    LIT(b,"{\"generation_ref\":"); ref_json(b,generation);
    LIT(b,",\"slot\":"); slot_json(b,s);
    LIT(b,"}");
}

/* Each receiver rebuilds the expected frame from the verified originals
 * and local registration. Comparing length and *all* bytes rejects extra,
 * duplicate, unsorted, noncanonical, stale or swapped fields. */
int wire_packet(struct bytes *b, bool response, const struct registration *r, const struct transfer *t)
{
    uint64_t limit;
    if (deadline(t->run_start,t->arm_begin,&limit))
        return -1;
    LIT(b,"{");
    if (response) {
        LIT(b,"\"ack_sha256\":"); quoted(b,t->ack_hash);
    } else {
        LIT(b,"\"arm\":"); ref_json(b,&t->arm);
    }
    LIT(b,",\"boot\":"); quoted(b,r->binding.boot);
    LIT(b,",\"challenge\":"); quoted(b,r->challenge);
    if (response) {
        LIT(b,",\"consume\":"); ref_json(b,&t->consume);
        LIT(b,",\"consume_durable\":"); ref_json(b,&t->consume_durable);
        LIT(b,",\"consumed_ns\":"); u64_json(b,t->consumed_ns);
    }
    LIT(b,",\"deadline_ns\":"); u64_json(b,limit);
    LIT(b,",\"domain\":\"b4.d3a.fixture.v3\"");
    if (!response) {
        LIT(b,",\"durable\":"); ref_json(b,&t->durable);
        LIT(b,",\"edge\":\"fixture.close\",\"fd\":"); fd_json(b,&r->generation,&r->slot);
        LIT(b,",\"fsynced_ns\":"); u64_json(b,t->fsynced_ns);
    }
    LIT(b,",\"held\":"); ref_json(b,&t->held);
    LIT(b,",\"holder\":"); birth_json(b,&r->binding.holder);
    LIT(b,",\"kind\":"); quoted(b,response ? "consumed" : "ack");
    if (!response) { LIT(b,",\"phase\":\"entry\""); }
    LIT(b,",\"reader\":"); birth_json(b,&r->binding.reader);
    if (response) { LIT(b,",\"registration\":"); }
    else { LIT(b,",\"reg\":"); }
    ref_json(b,&r->registration);
    LIT(b,",\"run_nonce\":"); quoted(b,r->binding.run);
    LIT(b,",\"schema_version\":1,\"stimulus_nonce\":"); quoted(b,r->binding.stimulus);
    if (!response) { LIT(b,",\"stop_ns\":"); u64_json(b,t->stop_ns); }
    LIT(b,",\"subject\":"); birth_json(b,&r->binding.subject);
    if (!response) { LIT(b,",\"syscall\":3"); }
    LIT(b,",\"tid\":"); u64_json(b,r->tid);
    LIT(b,"}");
    if (b->error ||
            OUTSIDE("F4",b->used,==,0) ||
            OUTSIDE("F4",b->used,>,4096))
        return invalid(b->error ? b->error : EMSGSIZE);
    return 0;
}

int check_held(const struct registration *r, uint64_t wait_tid, uint64_t entry_nr, uint64_t arg0,
               const struct held_view *reader, const struct held_view *holder,
               const struct ref *reader_gen, const struct ref *holder_gen,
               const struct ref *held, const struct ref *holder_held)
{
    if (OUTSIDE("F4",wait_tid,!=,r->tid) ||
            OUTSIDE("F4",entry_nr,!=,__NR_close) ||
            OUTSIDE("F4",arg0,!=,(uint64_t)r->slot.number) ||
            OUTSIDE("F4",r->binding.subject.pid,!=,r->tid) ||
            differs_ref(reader_gen,&r->generation,SOURCE_SITE) ||
            differs_ref(holder_gen,&r->generation,SOURCE_SITE) ||
            differs_ref(held,holder_held,SOURCE_SITE))
        return invalid(EPROTO);
    const struct held_view *observed[2] = { reader, holder };
    for (size_t i = 0; i < 2; ++i) {
        const struct held_view *h = observed[i];
        const struct task_view *v = &h->task;
        if (OUTSIDE("F4",v->tid,!=,r->tid) ||
            OUTSIDE("F4",v->stat.pid,!=,r->tid) ||
            OUTSIDE("F4",v->tgid,!=,r->tid) ||
            OUTSIDE("F4",v->stat.ticks,!=,r->binding.subject.ticks) ||
            OUTSIDE("F4",v->stat.ppid,!=,r->binding.reader.pid) ||
            OUTSIDE("F4",v->tracer,!=,r->binding.reader.pid) ||
            OUTSIDE("F4",v->stat.state,!=,'t') ||
            OUTSIDE("F4",v->poll_rc,!=,0) ||
            OUTSIDE("F4",v->revents,!=,0) ||
            OUTSIDE("F4",v->uid,!=,r->binding.subject.uid) ||
            OUTSIDE("F4",v->gid,!=,r->binding.subject.gid) ||
            OUTSIDE("F4",h->nr,!=,__NR_close) ||
            OUTSIDE("F4",h->arg0,!=,(uint64_t)r->slot.number) ||
            differs_slot(&h->slot,&r->slot,SOURCE_SITE))
            return invalid(EPROTO);
    }
    if (OUTSIDE("F4",reader->task.pidns,!=,holder->task.pidns) ||
            OUTSIDE("F4",reader->task.mntns,!=,holder->task.mntns) ||
            differs_stat(&reader->task.exe,&holder->task.exe,SOURCE_SITE))
        return invalid(ESTALE);
    return 0;
}

/* v7:68,73-78,98-104. Row and prefix hashes advance only after a complete
 * append. A partial append poisons the writer permanently. */
struct origin {
    const char *source;
    const struct birth *actor, *subject;
    uint64_t tid, task_seq, cursor_start, cursor_end, loss_start, loss_end;
    uint64_t from, through;
    struct clock_sample clock;
    bool has_tid;
};

struct journal {
    struct ref pre_close;
    int fd, dir;
    struct binding binding;
    struct original_pin pin;
    struct sha256 hash;
    struct ref tip;
    struct clock_sample last_origin;
    const char *sources[3]; /* v7:102-104,126. Per-source tips before shutdown. */
    struct ref source_tips[3];
    bool poisoned;
};

static void genesis(struct ref *ref, const char *writer)
{
    *ref = (struct ref){.writer=writer};
    const struct sha256 empty = hash_start();
    hash_end(empty,ref->previous);
    hash_end(empty,ref->prefix.proof);
    hash_end(empty,ref->prefix.digest);
}

int create_original(struct journal *j, int dir, const char *writer, const struct binding *binding)
{
    if (!same_string(writer,"reader") && !same_string(writer,"holder"))
        return invalid(EINVAL);
    j->dir = dir;
    j->binding = *binding;
    j->hash = hash_start();
    genesis(&j->tip,writer);
    struct stat ds, st;
    if (fd_stat(dir,&ds))
        return -1;
    if (OUTSIDE("F1",ds.st_mode & S_IFMT,!=,S_IFDIR) || OUTSIDE("F1",ds.st_mode & 07777,!=,0700) || OUTSIDE("F1",ds.st_uid,!=,1000))
        return invalid(EPROTO);
    j->fd = result(K4(openat,dir,"events.jsonl",O_CREAT | O_EXCL | O_APPEND |
                       O_CLOEXEC | O_NOFOLLOW | O_WRONLY,0600));
    if (j->fd < 0)
        return -1;
    j->poisoned = true;
    if (fd_stat(j->fd,&st) || local_mount(j->fd,&j->pin.mount))
        return -1;
    if (OUTSIDE("F1",st.st_mode & S_IFMT,!=,S_IFREG) || OUTSIDE("F1",st.st_mode & 07777,!=,0600) ||
        OUTSIDE("F1",st.st_uid,!=,1000) || OUTSIDE("F1",st.st_nlink,!=,1) || OUTSIDE("F1",st.st_size,!=,0))
        return invalid(EPROTO);
    j->pin.dir_dev = ds.st_dev;
    j->pin.dir_ino = ds.st_ino;
    j->pin.dev = st.st_dev;
    j->pin.ino = st.st_ino;
    j->poisoned = false;
    return 0;
}

static char frame[ROW_LIMIT];

int append_original(struct journal *j, const char *kind, const struct origin *o,
                    const struct bytes *data, struct interval *call, struct ref *ref)
{
    if (data->error) return MISSING("encoded_row_data","encode_row",data->error);
    if (j->poisoned || j->fd < 0)
        return MISSING("usable_journal_writer","append_original",EBADF);
    size_t source = 0;
    while (source < 3 && j->sources[source] && !same_string(j->sources[source],o->source))
        ++source;
    if (OUTSIDE("F5",source+1,>,3))
        return invalid(E2BIG);
    struct bytes b = {.p=frame,.cap=sizeof(frame)-1};
    const struct ref *last = &j->tip;
    if (OUTSIDE("F5",last->seq,==,UINT64_MAX) || OUTSIDE("F6",o->from,>,o->through) ||
        OUTSIDE("F6",o->cursor_start,>,o->cursor_end) || OUTSIDE("F6",o->loss_start,>,o->loss_end))
        return invalid(ERANGE);
    LIT(&b,"{\"actor\":"); birth_json(&b,o->actor);
    LIT(&b,",\"boot\":"); quoted(&b,j->binding.boot);
    LIT(&b,",\"clock\":"); clock_json(&b,&o->clock);
    LIT(&b,",\"cursor_end\":"); u64_json(&b,o->cursor_end);
    LIT(&b,",\"cursor_start\":"); u64_json(&b,o->cursor_start);
    LIT(&b,",\"data\":"); put(&b,data->p,data->used);
    LIT(&b,",\"domain\":\"b4.d3a.fixture.v3\",\"from_ns\":"); u64_json(&b,o->from);
    LIT(&b,",\"kind\":"); quoted(&b,kind);
    LIT(&b,",\"loss_end\":"); u64_json(&b,o->loss_end);
    LIT(&b,",\"loss_start\":"); u64_json(&b,o->loss_start);
    LIT(&b,",\"prefix_len\":"); u64_json(&b,last->prefix.length);
    LIT(&b,",\"previous\":"); quoted(&b,last->prefix.proof);
    LIT(&b,",\"prior_prefix_sha256\":"); quoted(&b,last->prefix.digest);
    LIT(&b,",\"run_nonce\":"); quoted(&b,j->binding.run);
    LIT(&b,",\"schema_version\":1,\"seq\":"); u64_json(&b,last->seq+1);
    LIT(&b,",\"source\":"); quoted(&b,o->source);
    LIT(&b,",\"stimulus_nonce\":"); quoted(&b,j->binding.stimulus);
    LIT(&b,",\"subject\":");
    if (o->subject) { birth_json(&b,o->subject); } else { LIT(&b,"null"); }
    LIT(&b,",\"task_seq\":");
    if (o->has_tid) { u64_json(&b,o->task_seq); } else { LIT(&b,"null"); }
    LIT(&b,",\"through_ns\":"); u64_json(&b,o->through);
    LIT(&b,",\"tid\":");
    if (o->has_tid) { u64_json(&b,o->tid); } else { LIT(&b,"null"); }
    LIT(&b,",\"writer\":"); quoted(&b,last->writer);
    LIT(&b,"}\n");
    if (b.error) {
        if (b.error == E2BIG && OUTSIDE("F5",b.used+b.requested,>,(size_t)ROW_LIMIT))
            return invalid(E2BIG);
        MISSING("complete_encoded_frame","encode_row",b.error);
        fault.have_encoding = true;
        fault.capacity = b.cap;
        fault.used = b.used;
        fault.requested = b.requested;
        return -1;
    }
    if (OUTSIDE("F5",b.used,>,STREAM_LIMIT - last->prefix.length))
        return invalid(E2BIG);
    /* design choice: v7:36,66-70,126-127,176. With a missing clock, a
     * refusal may retain a previous origin and the actual new write count.
     * Never issue another write after a short or ambiguous native write. */
    bool refusal = same_string(kind,"missing") || same_string(kind,"violation") || same_string(kind,"disarm");
    bool bracket = !take_clock(&call->begin);
    if (!bracket && (!refusal || !o->clock.seq))
        return -1;
    j->poisoned = true;
    long n = K3(write,j->fd,b.p,b.used);
    if (bracket) {
        if (end_call(call,n) && (!refusal || n < 0)) return -1;
    } else {
        call->returned = true;
        call->rc = n < 0 ? -1 : n;
        call->error = n < 0 ? (int)-n : 0;
        if (n < 0) return result(n);
    }
    if ((size_t)n != b.used)
        return SHORT("complete_original_row","write",n);
    struct sha256 row = hash_start();
    hash_add(&row,(const unsigned char *)frame,n);
    hash_add(&j->hash,(const unsigned char *)frame,n);
    ++j->tip.seq;
    __builtin_memcpy(j->tip.previous,j->tip.prefix.proof,65);
    j->tip.cursor = o->cursor_end;
    j->tip.loss = o->loss_end;
    j->tip.prefix.length += n;
    hash_end(row,j->tip.prefix.proof);
    hash_end(j->hash,j->tip.prefix.digest);
    *ref = j->tip;
    j->last_origin = o->clock;
    j->sources[source] = o->source;
    j->source_tips[source] = *ref;
    j->poisoned = false;
    return 0;
}

static void stat_json(struct bytes *b, const struct stat *s)
{
    LIT(b,"{\"dev\":"); u64_json(b,s->st_dev);
    LIT(b,",\"gid\":"); u64_json(b,s->st_gid);
    LIT(b,",\"ino\":"); u64_json(b,s->st_ino);
    LIT(b,",\"mode\":"); u64_json(b,s->st_mode);
    LIT(b,",\"mtime_nsec\":"); i64_json(b,s->st_mtim.tv_nsec);
    LIT(b,",\"mtime_sec\":"); i64_json(b,s->st_mtim.tv_sec);
    LIT(b,",\"nlink\":"); u64_json(b,s->st_nlink);
    LIT(b,",\"size\":"); u64_json(b,s->st_size);
    LIT(b,",\"uid\":"); u64_json(b,s->st_uid);
    LIT(b,"}");
}

static void original_json(struct bytes *b, const struct original_pin *pin, const struct ref *ref)
{
    LIT(b,"{\"dev\":"); u64_json(b,pin->dev);
    LIT(b,",\"dir_dev\":"); u64_json(b,pin->dir_dev);
    LIT(b,",\"dir_ino\":"); u64_json(b,pin->dir_ino);
    LIT(b,",\"ino\":"); u64_json(b,pin->ino);
    LIT(b,",\"length\":"); u64_json(b,ref->prefix.length);
    LIT(b,",\"mnt_id\":"); u64_json(b,pin->mount);
    LIT(b,",\"offset\":0,\"path\":");
    quoted(b,same_string(ref->writer,"reader") ? "run/reader/events.jsonl" : "run/holder/events.jsonl");
    LIT(b,",\"ref\":"); ref_json(b,ref);
    LIT(b,",\"sha256\":"); quoted(b,ref->prefix.digest);
    LIT(b,",\"writer\":"); quoted(b,ref->writer);
    LIT(b,"}");
}

/* v7:124. Receipts are serialized only from completed operations. */
void receipt_json(struct bytes *b, const struct original_pin *pin, const struct ref *ref,
                  const struct interval *append, const struct receipt *r, bool consume)
{
    const char *cut = consume ? "consume_durable" : "durable";
    LIT(b,"{\"append_call\":"); call_json(b,append,"write","events.jsonl",consume ? "consumed" : "held_close");
    if (consume) { LIT(b,",\"consumed_ns\":"); u64_json(b,r->dir_sync.end.m0); }
    LIT(b,",\"dir_sync\":"); call_json(b,&r->dir_sync,"fsync",ref->writer,cut);
    LIT(b,",\"file_sync\":"); call_json(b,&r->file_sync,"fsync","events.jsonl",cut);
    LIT(b,",\"fsynced_ns\":"); u64_json(b,r->dir_sync.end.m0);
    LIT(b,",\"original\":"); original_json(b,pin,ref);
    LIT(b,",\"read_bytes\":"); u64_json(b,r->readback.actual.length);
    LIT(b,",\"read_sha256\":"); quoted(b,r->readback.actual.digest);
    LIT(b,",\"readback_call\":"); call_json(b,&r->readback.read_call,"pread","events.jsonl",cut);
    LIT(b,",\"readback_end_ns\":"); u64_json(b,r->readback.read_call.end.m0);
    LIT(b,"}");
}

void original_check_json(struct bytes *b, const struct original_pin *pin, const struct ref *q,
                         const struct readback *o, const char *purpose, bool holder)
{
    LIT(b,"{");
    if (holder) { LIT(b,"\"actual_final_proof\":"); quoted(b,o->actual.proof); LIT(b,","); }
    LIT(b,"\"actual_length\":"); u64_json(b,o->actual.length);
    LIT(b,",\"actual_sha256\":"); quoted(b,o->actual.digest);
    LIT(b,",\"completed_ns\":"); u64_json(b,o->read_call.end.m0);
    LIT(b,",\"open_call\":"); call_json(b,&o->open_call,"openat","events.jsonl","original_check");
    LIT(b,",\"opened_mnt_id\":"); u64_json(b,o->mount);
    LIT(b,",\"opened_stat\":"); stat_json(b,&o->opened);
    LIT(b,",\"original\":"); original_json(b,pin,q);
    LIT(b,",\"purpose\":"); quoted(b,purpose);
    LIT(b,",\"read_call\":"); call_json(b,&o->read_call,"pread","events.jsonl","original_check");
    LIT(b,"}");
}

void packet_json(struct bytes *b, const unsigned char *p, size_t n)
{
    if (n < 1 || n > 4096) {
        b->error = EMSGSIZE;
        return;
    }
    struct sha256 h = hash_start();
    char digest[65];
    hash_add(&h,p,n);
    hash_end(h,digest);
    LIT(b,"{\"hex\":"); hex_json(b,p,n);
    LIT(b,",\"length\":"); u64_json(b,n);
    LIT(b,",\"sha256\":"); quoted(b,digest);
    LIT(b,"}");
}

/* v7:68,96. Consume one canonical value without allocating a token
 * tree. Views point only into the pinned input buffer. */
struct view { const char *p; size_t n; };
struct input { const char *p, *end; };

static int order(struct view a, struct view b)
{
    size_t n = a.n < b.n ? a.n : b.n;
    for (size_t i = 0; i < n; ++i)
        if (a.p[i] != b.p[i])
            return (unsigned char)a.p[i] - (unsigned char)b.p[i];
    return (a.n > b.n) - (a.n < b.n);
}

/* v7:35-36,68,127. Distinguish a missing suffix from an observed byte
 * that contradicts the closed grammar. Retain only the compared byte. */
static int delimiter(struct input *in, unsigned char expected)
{
    if (in->p == in->end)
        return MISSING("delimiter","decode",ENODATA);
    unsigned char actual = *in->p++;
    return CONTRADICTS("F6","delimiter",actual,!=,expected) ? invalid(EBADMSG) : 0;
}

static int string_view(struct input *in, struct view *v)
{
    if (delimiter(in,'"'))
        return -1;
    v->p = in->p;
    while (in->p < in->end && *in->p != '"') {
        unsigned char c = (unsigned char)*in->p++;
        if (OUTSIDE("F6",c,<,32) || OUTSIDE("F6",c,>,126) || OUTSIDE("F6",c,==,92))
            return invalid(EBADMSG);
    }
    v->n = in->p - v->p;
    if (in->p == in->end)
        return MISSING("complete_value","decode",ENODATA);
    ++in->p;
    return 0;
}

static int scan_value(struct input *in, unsigned depth, struct view *v)
{
    v->p = in->p;
    if (in->p == in->end)
        return MISSING("complete_value","decode",ENODATA);
    /* design choice: v7:68,70-92; explicit parser stack bound for nested inputs. */
    if (depth > 64)
        return MISSING("complete_projection","decode",ENOBUFS);
    char c = *in->p;
    if (c == '{' || c == '[') {
        char end = c == '{' ? '}' : ']';
        struct view prev = {0}, key, value;
        ++in->p;
        if (in->p < in->end && *in->p != end) {
            for (;;) {
                if (c == '{') {
                    if (string_view(in,&key) || (prev.p && OUTSIDE("F6",order(prev,key),>=,0)) ||
                        delimiter(in,':'))
                        return invalid(EBADMSG);
                    prev = key;
                }
                if (scan_value(in,depth+1,&value))
                    return -1;
                if (in->p == in->end || *in->p != ',')
                    break;
                ++in->p;
            }
        }
        if (delimiter(in,end))
            return -1;
    } else if (c == '"') {
        struct view text;
        if (string_view(in,&text))
            return -1;
    } else if (c == '-' || (c >= '0' && c <= '9')) {
        bool negative = c == '-';
        if (negative)
            ++in->p;
        if (in->p == in->end)
            return MISSING("integer_digit","decode",ENODATA);
        if (OUTSIDE("F6",*in->p,<,'0') || OUTSIDE("F6",*in->p,>,'9'))
            return invalid(EBADMSG);
        if (*in->p == '0' && (OUTSIDE("F6",negative,!=,0) || (in->p+1 != in->end &&
            in->p[1] >= '0' && in->p[1] <= '9' && wrong_value("F6","leading_zero_digits",SOURCE_SITE,1,2))))
            return invalid(EBADMSG);
        uint64_t value = 0;
        do {
            unsigned d = *in->p++ - '0';
            if (OUTSIDE("F5",value,>,(UINT64_MAX-d)/10))
                return invalid(EOVERFLOW);
            value = value*10 + d;
        } while (in->p != in->end && *in->p >= '0' && *in->p <= '9');
        if (negative && OUTSIDE("F5",value,>,(uint64_t)INT64_MAX+1))
            return invalid(EOVERFLOW);
    } else {
        const char *word = c == 'n' ? "null" : c == 't' ? "true" : "false";
        size_t n = str_length(word);
        size_t available = (size_t)(in->end-in->p);
        if (differs_bytes(in->p,word,available < n ? available : n,SOURCE_SITE))
            return invalid(EBADMSG);
        if (available < n)
            return MISSING("complete_literal","decode",ENODATA);
        in->p += n;
    }
    v->n = (size_t)(in->p-v->p);
    return 0;
}

static int member(struct view object, const char *name, struct view *value)
{
    struct input in = {object.p,object.p+object.n};
    struct view wanted = {name,str_length(name)};
    if (delimiter(&in,'{'))
        return -1;
    while (in.p != in.end && *in.p != '}') {
        struct view key;
        if (string_view(&in,&key) || delimiter(&in,':') || scan_value(&in,0,value))
            return invalid(EBADMSG);
        if (order(key,wanted) == 0)
            return 0;
        if (in.p == in.end || *in.p != ',')
            break;
        ++in.p;
    }
    return MISSING(name,"original_field",ENODATA);
}

static int uint_field(struct view obj, const char *name, uint64_t *out)
{
    struct view v;
    if (member(obj,name,&v))
        return -1;
    uint64_t n = 0;
    if (v.n == 4 && same_bytes(v.p,"null",4))
        return MISSING(name,"original_field",ENODATA);
    for (size_t i = 0; i < v.n; ++i) {
        if (OUTSIDE("F6",v.p[i],<,'0') || OUTSIDE("F6",v.p[i],>,'9'))
            return invalid(EBADMSG);
        unsigned d = v.p[i]-'0';
        if (OUTSIDE("F5",n,>,(UINT64_MAX-d)/10))
            return invalid(EOVERFLOW);
        n = n*10+d;
    }
    *out = n;
    return 0;
}

static int text_field(struct view obj, const char *key, const char *expected)
{
    struct view v;
    if (member(obj,key,&v))
        return -1;
    size_t n = str_length(expected);
    if (OUTSIDE("F6",v.n,!=,n+2) || OUTSIDE("F6",v.p[0],!=,'"') ||
        OUTSIDE("F6",v.p[v.n-1],!=,'"') || differs_bytes(v.p+1,expected,n,SOURCE_SITE)) {
        fault.predicate = key;
        return invalid(EBADMSG);
    }
    return 0;
}

/* v7:102-104. Nonmatching scanned rows have no disposition. */
static bool matches_text(struct view obj, const char *key, const char *expected)
{
    struct comparison_fault before = fault;
    int saved = errno;
    bool matched = !text_field(obj,key,expected);
    fault = before;
    errno = saved;
    return matched;
}

struct peer_row {
    char storage[ROW_LIMIT];
    struct view envelope, data;
};

static uint64_t cleanup_read_cutoff; /* v7:176,185. Applies to takeover prefix reads. */

int resolve_original(int dir, const struct original_pin *pin, const struct ref *q,
                     const struct binding *session, const char *kind,
                     struct readback *observation, struct peer_row *row)
{
    if (ABSENT(q->seq,"original_ref") || ABSENT(q->prefix.length,"original_prefix") || OUTSIDE("F5",q->prefix.length,>,STREAM_LIMIT))
        return invalid(ERANGE);
    if (fd_stat(dir,&observation->parent))
        return -1;
    if (OUTSIDE("F4",observation->parent.st_dev,!=,pin->dir_dev) || OUTSIDE("F4",observation->parent.st_ino,!=,pin->dir_ino))
        return invalid(ESTALE);
    if (take_clock(&observation->open_call.begin))
        return -1;
    long fd = K4(openat,dir,"events.jsonl",READONLY | O_NONBLOCK,0);
    int rc = end_call(&observation->open_call,fd);
    if (fd < 0)
        return -1;
    if (!rc && (fd_stat(fd,&observation->opened) || local_mount(fd,&observation->mount)))
        rc = -1;
    if (!rc && (OUTSIDE("F4",(observation->opened.st_mode & S_IFMT),!=,S_IFREG) ||
                OUTSIDE("F4",observation->opened.st_dev,!=,pin->dev) || OUTSIDE("F4",observation->opened.st_ino,!=,pin->ino) ||
                OUTSIDE("F4",observation->mount,!=,pin->mount)))
        rc = invalid(ESTALE);
    if (!rc)
        rc = take_clock(&observation->read_call.begin);
    if (rc) {
        K1(close,fd);
        return -1;
    }
    long read_error = 0;
    uint64_t read_bytes = 0;
    struct sha256 total = hash_start();
    char previous[65], prior[65];
    hash_end(total,previous);
    uint64_t nrow = 0, offset = 0;
    size_t used = 0;
    while (!rc && offset < q->prefix.length) {
        unsigned char chunk[4096];
        uint64_t want = q->prefix.length-offset;
        if (want > sizeof(chunk))
            want = sizeof(chunk);
        if (cleanup_read_cutoff) {
            uint64_t now;
            if (clock_word(CLOCK_MONOTONIC,&now)) { rc=-1; break; }
            if (now >= cleanup_read_cutoff) { rc=EXPIRED("read_original",now,cleanup_read_cutoff); break; }
        }
        long n = result(K4(pread64,fd,chunk,want,offset));
        if (n <= 0) {
            read_error = n < 0 ? -errno : 0;
            rc = n < 0 ? -1 : SHORT("original_suffix","pread64",n);
            break;
        }
        read_bytes += n;
        for (long i = 0; !rc && i < n; ++i) {
            if (OUTSIDE("F5",used+1,>=,sizeof(row->storage))) {
                rc = invalid(E2BIG);
                break;
            }
            row->storage[used++] = chunk[i];
            ++offset;
            if (chunk[i] != '\n')
                continue;
            ++nrow;
            struct input in = {row->storage,row->storage+used-1};
            uint64_t seq, prefix, schema;
            hash_end(total,prior);
            if (scan_value(&in,0,&row->envelope) || OUTSIDE("F6",(size_t)(in.end-in.p),!=,0) ||
                uint_field(row->envelope,"schema_version",&schema) || OUTSIDE("F6",schema,!=,1) ||
                text_field(row->envelope,"domain","b4.d3a.fixture.v3") ||
                text_field(row->envelope,"writer",q->writer) ||
                text_field(row->envelope,"boot",session->boot) ||
                text_field(row->envelope,"run_nonce",session->run) ||
                text_field(row->envelope,"stimulus_nonce",session->stimulus) ||
                uint_field(row->envelope,"seq",&seq) || OUTSIDE("F6",seq,!=,nrow) ||
                uint_field(row->envelope,"prefix_len",&prefix) || OUTSIDE("F6",prefix,!=,offset-used) ||
                text_field(row->envelope,"previous",previous) ||
                text_field(row->envelope,"prior_prefix_sha256",prior)) {
                rc = invalid(EBADMSG);
                break;
            }
            struct sha256 just = hash_start();
            hash_add(&just,(unsigned char *)row->storage,used);
            hash_add(&total,(unsigned char *)row->storage,used);
            if (offset == q->prefix.length && differs_bytes(previous,q->previous,64,SOURCE_SITE))
                rc = invalid(EBADMSG);
            hash_end(just,previous);
            used = 0;
        }
    }
    if (!rc) {
        uint64_t cursor, loss;
        hash_end(total,prior);
        if (ABSENT(!used,"complete_final_row") || OUTSIDE("F6",nrow,!=,q->seq) || differs_bytes(previous,q->prefix.proof,64,SOURCE_SITE) ||
            differs_bytes(prior,q->prefix.digest,64,SOURCE_SITE) || text_field(row->envelope,"kind",kind) ||
            uint_field(row->envelope,"cursor_end",&cursor) || OUTSIDE("F6",cursor,!=,q->cursor) ||
            uint_field(row->envelope,"loss_end",&loss) || OUTSIDE("F6",loss,!=,q->loss) ||
            member(row->envelope,"data",&row->data))
            rc = invalid(EBADMSG);
    }
    observation->actual.length = read_bytes;
    hash_end(total,observation->actual.digest);
    __builtin_memcpy(observation->actual.proof,previous,65);
    int comparison_error = rc ? errno : 0;
    rc = end_call(&observation->read_call,read_error ? read_error : (long)read_bytes);
    if (comparison_error && !rc)
        rc = invalid(comparison_error);
    long closed = K1(close,fd);
    return rc ? -1 : (int)result(closed);
}

struct message {
    struct ucred credential;
    unsigned credentials;
    unsigned rights;
    unsigned others;
    int msg_flags;
    ssize_t length;
    unsigned char bytes[4097];
};

#ifndef D3A_READER
int holder_set_subreaper(void)
{
    return result(K5(prctl, PR_SET_CHILD_SUBREAPER, 1, 0, 0, 0));
}

int holder_get_subreaper(int *observed)
{
    return result(K5(prctl, PR_GET_CHILD_SUBREAPER, observed, 0, 0, 0));
}

int holder_gate(int descriptors[2])
{
    return result(K2(pipe2, descriptors, O_CLOEXEC));
}

#endif

int holder_peer_identity(int sock, struct ucred *peer, int *type, int *passcred)
{
    socklen_t size = sizeof(*type);
    if (result(K5(getsockopt, sock, SOL_SOCKET, SO_TYPE, type, &size)) < 0)
        return -1;
    if (OUTSIDE("F4",size,!=,sizeof(*type)))
        return measured_native("getsockopt",0);
    size = sizeof(*passcred);
    if (result(K5(getsockopt, sock, SOL_SOCKET, SO_PASSCRED, passcred, &size)) < 0)
        return -1;
    if (OUTSIDE("F4",size,!=,sizeof(*passcred)))
        return measured_native("getsockopt",0);
    size = sizeof(*peer);
    if (result(K5(getsockopt, sock, SOL_SOCKET, SO_PEERCRED, peer, &size)) < 0)
        return -1;
    if (OUTSIDE("F4",size,!=,sizeof(*peer)))
        return measured_native("getsockopt",0);
    return 0;
}

ssize_t holder_receive(int sock, struct message *out)
{
    union {
        struct cmsghdr alignment;
        unsigned char bytes[CMSG_SPACE(sizeof(struct ucred)) + CMSG_SPACE(253 * sizeof(int))];
    } ancillary;
    out->credentials = out->rights = out->others = 0;
    out->msg_flags = 0;
    struct iovec vec = { .iov_base = out->bytes, .iov_len = sizeof(out->bytes) };
    struct msghdr msg = { .msg_iov = &vec, .msg_iovlen = 1, .msg_control = ancillary.bytes,
                          .msg_controllen = sizeof(ancillary.bytes) };
    out->length = result(K3(recvmsg, sock, &msg, MSG_CMSG_CLOEXEC | MSG_DONTWAIT));
    if (out->length < 0)
        return -1;
    out->msg_flags = msg.msg_flags;
    for (size_t pos = 0; pos + sizeof(struct cmsghdr) <= msg.msg_controllen;) {
        struct cmsghdr *c = (void *)(ancillary.bytes + pos);
        if (c->cmsg_len < CMSG_LEN(0) || c->cmsg_len > msg.msg_controllen - pos) {
            ++out->others;
            break;
        }
        pos += CMSG_ALIGN(c->cmsg_len);
        if (c->cmsg_level == SOL_SOCKET && c->cmsg_type == SCM_CREDENTIALS &&
            c->cmsg_len == CMSG_LEN(sizeof(struct ucred))) {
            __builtin_memcpy(&out->credential, CMSG_DATA(c), sizeof(out->credential));
            ++out->credentials;
        } else if (c->cmsg_level == SOL_SOCKET && c->cmsg_type == SCM_RIGHTS && c->cmsg_len >= CMSG_LEN(0)) {
            size_t count = (c->cmsg_len - CMSG_LEN(0)) / sizeof(int);
            out->rights += count;
            for (size_t i = 0; i < count; ++i) {
                int unwanted;
                __builtin_memcpy(&unwanted, CMSG_DATA(c) + i * sizeof(int), sizeof(unwanted));
                fd_close(unwanted);
            }
        } else {
            ++out->others;
        }
    }
    return out->length;
}

int holder_live_poll(int pidfd, short *returned)
{
    return poll_handle(pidfd, returned);
}

int holder_open_original(int directory, const char *fixed_leaf, struct stat *observed)
{
    if (!same_string(fixed_leaf, "events.jsonl")) {
        errno = EINVAL;
        return -1;
    }
    int fd = fd_open(directory, fixed_leaf, O_RDONLY | O_NOFOLLOW | O_NONBLOCK | O_CLOEXEC);
    if (fd >= 0 && fd_stat(fd, observed) < 0) {
        int saved = errno;
        fd_close(fd);
        errno = saved;
        return -1;
    }
    return fd;
}

/* v7:143. File-system socket addressed relative to the independently
 * pinned ipc directory on both sides. A stale socket is never unlinked. */
#include <sys/un.h>

struct endpoint {
    struct sockaddr_un address;
    socklen_t length;
    int connection, listener;
    struct stat inode;
    struct ucred peer;
    int type, passcred;
    short peer_revents;
};

static int address_of(int dir, struct endpoint *e)
{
    struct stat st;
    if (fd_stat(dir,&st))
        return -1;
    if (OUTSIDE("F4",(st.st_mode & S_IFMT),!=,S_IFDIR) ||
            OUTSIDE("F4",(st.st_mode & 07777),!=,0700) ||
            OUTSIDE("F4",st.st_uid,!=,1000))
        return invalid(ESTALE);
    struct bytes b = {.p=e->address.sun_path,.cap=sizeof(e->address.sun_path)};
    LIT(&b,"/proc/self/fd/");
    u64_json(&b,(unsigned)dir);
    LIT(&b,"/ack"); /* design choice: v7:143; fixed socket basename in run/ipc. */
    put(&b,"",1);
    if (b.error)
        return MISSING("socket_address","encode_address",ENAMETOOLONG);
    e->address.sun_family = AF_UNIX;
    e->length = offsetof(struct sockaddr_un,sun_path) + b.used;
    return 0;
}

static int private_socket(void)
{
    long fd = result(K3(socket,AF_UNIX,SOCK_SEQPACKET | SOCK_NONBLOCK | SOCK_CLOEXEC,0));
    if (fd < 0)
        return -1;
    int on = 1;
    if (result(K5(setsockopt,fd,SOL_SOCKET,SO_PASSCRED,&on,sizeof(on))) < 0) {
        K1(close,fd);
        return -1;
    }
    return fd;
}

static int socket_inode(int dir, struct stat *st)
{
    if (result(K4(newfstatat,dir,"ack",st,AT_SYMLINK_NOFOLLOW)) < 0)
        return -1;
    if (OUTSIDE("F4",(st->st_mode & S_IFMT),!=,S_IFSOCK) ||
            OUTSIDE("F4",(st->st_mode & 07777),!=,0600) ||
            OUTSIDE("F4",st->st_uid,!=,1000))
        return invalid(ESTALE);
    return 0;
}

#ifndef D3A_READER
int serve_peer(int dir, struct endpoint *e)
{
    if (address_of(dir,e))
        return -1;
    e->listener = private_socket();
    if (e->listener < 0)
        return -1;
    long mask = K1(umask,0177);
    long bound = K3(bind,e->listener,&e->address,e->length);
    K1(umask,mask);
    if (result(bound) < 0 || socket_inode(dir,&e->inode) ||
        result(K2(listen,e->listener,1)) < 0) {
        K1(close,e->listener);
        e->listener = -1;
        return -1;
    }
    return 0;
}

int accept_peer(struct endpoint *e)
{
    if (e->listener < 0)
        return MISSING("listening_socket","accept4",EBADF);
    e->connection = result(K4(accept4,e->listener,0,0,SOCK_NONBLOCK | SOCK_CLOEXEC));
    if (e->connection < 0)
        return -1;
    int on = 1; /* v7:143. Enable credentials on the accepted endpoint before release. */
    if (result(K5(setsockopt,e->connection,SOL_SOCKET,SO_PASSCRED,&on,sizeof(on))) < 0)
        return -1;
    long rc = K1(close,e->listener);
    e->listener = -1;
    return result(rc);
}
#else
int connect_peer(int dir, struct endpoint *e)
{
    if (address_of(dir,e) || socket_inode(dir,&e->inode))
        return -1;
    /* v7:27,143. This endpoint was created after the helper gated. */
    if (e->connection < 0)
        return MISSING("registered_socket","connect",EBADF);
    struct stat after;
    int rc = result(K3(connect,e->connection,&e->address,e->length));
    if (!rc) {
        if (!socket_inode(dir,&after)) {
            if (same_stat(&after,&e->inode))
                return 0;
            differs_stat(&after,&e->inode,SOURCE_SITE);
            errno = ESTALE;
        }
    }
    K1(close,e->connection);
    e->connection = -1;
    return -1;
}
#endif

static bool wrong_credentials(const char *source, const struct ucred *actual,
                              const struct birth *expected)
{
    if (actual->pid > 0 && (uint64_t)actual->pid == expected->pid &&
        actual->uid == expected->uid && actual->gid == expected->gid)
        return false;
    wrong_value("F4",source,SOURCE_SITE,0,0);
    struct bytes e = {.p=fault.expected_json,.cap=sizeof(fault.expected_json)};
    struct bytes a = {.p=fault.actual_json,.cap=sizeof(fault.actual_json)};
    LIT(&e,"["); u64_json(&e,expected->pid); LIT(&e,","); u64_json(&e,expected->uid);
    LIT(&e,","); u64_json(&e,expected->gid); LIT(&e,"]");
    LIT(&a,"["); i64_json(&a,actual->pid); LIT(&a,","); u64_json(&a,actual->uid);
    LIT(&a,","); u64_json(&a,actual->gid); LIT(&a,"]");
    fault.expected_bytes=e.used; fault.actual_bytes=a.used;
    return true;
}

static void save_projection(const struct read_result *read, const char *op)
{
    if (read->attempted) {
        fault.op = op;
        fault.returned = true;
        fault.native_rc = read->raw < 0 ? -1 : read->raw;
        fault.native_errno = read->raw < 0 ? -read->raw : 0;
    }
    save_predicate(errno);
}

int authenticate_peer(struct endpoint *e, const struct birth *reg, int proc, int pidfd)
{
    if (holder_peer_identity(e->connection,&e->peer,&e->type,&e->passcred))
        return -1;
    check_word("F4","socket_type",SOURCE_SITE,SOCK_SEQPACKET,e->type,"getsockopt",0);
    check_word("F4","passcred",SOURCE_SITE,1,e->passcred,"getsockopt",0);
    check_word("F4","peer_pid",SOURCE_SITE,reg->pid,e->peer.pid,"getsockopt",0);
    check_word("F4","peer_uid",SOURCE_SITE,reg->uid,e->peer.uid,"getsockopt",0);
    check_word("F4","peer_gid",SOURCE_SITE,reg->gid,e->peer.gid,"getsockopt",0);

    /* proc and pidfd are the enrolled handles, even on a credential mismatch. */
    struct proc_stat before = {0}, after = {0};
    if (proc_stat(proc,&before))
        save_projection(&before.read,"read_stat");
    if (before.fields_read >= 1)
        check_word("F4","stat_pid",SOURCE_SITE,reg->pid,before.pid,"read_stat",before.read.raw);
    if (before.fields_read >= 4)
        check_word("F4","start_ticks",SOURCE_SITE,reg->ticks,before.ticks,"read_stat",before.read.raw);

    char text[PROC_CAP];
    struct read_result status;
    if (read_text_result(proc,"status",text,sizeof(text),&status) < 0) {
        save_projection(&status,"read_status");
    } else {
        const char *const labels[] = {"Pid:","Tgid:","TracerPid:","Uid:","Gid:"};
        const char *const names[] = {"status_pid","tgid","tracer_pid","uid","gid"};
        const uint64_t expected[] = {reg->pid,0,0,reg->uid,reg->gid};
        for (unsigned i=0; i<5; ++i) {
            uint64_t actual;
            if (field(text,labels[i],10,&actual))
                save_projection(&status,"read_status");
            else if (i == 0 || i >= 3)
                check_word("F4",names[i],SOURCE_SITE,expected[i],actual,"read_status",status.raw);
        }
    }
    struct stat st;
    const char *const projections[] = {"ns/pid","ns/mnt","exe"};
    for (unsigned i=0; i<3; ++i)
        if (stat_at(proc,projections[i],&st))
            save_predicate(errno);
    if (proc_stat(proc,&after))
        save_projection(&after.read,"read_stat");
    if (after.fields_read >= 1)
        check_word("F4","recheck_pid",SOURCE_SITE,reg->pid,after.pid,"read_stat",after.read.raw);
    if (after.fields_read >= 4)
        check_word("F4","recheck_ticks",SOURCE_SITE,reg->ticks,after.ticks,"read_stat",after.read.raw);
    short events;
    int rc = poll_handle(pidfd,&events);
    if (rc < 0)
        save_predicate(errno);
    else if (rc || events) {
        channel_loss = true;
        loss_operation = "poll";
        missing_live_poll("live_peer",SOURCE_SITE,pidfd,rc,events);
        save_predicate(errno);
    }
    return reduce_predicates();
}

int receive_bound(struct endpoint *e, const struct birth *registered,
                  struct message *msg, struct interval *io)
{
    if (take_clock(&io->begin))
        return -1;
    long n = holder_receive(e->connection,msg);
    bool bad_message = n > 0 && (OUTSIDE("F4",n,>,4096) ||
            OUTSIDE("F4",msg->credentials,!=,1) ||
            OUTSIDE("F4",msg->rights,!=,0) ||
            OUTSIDE("F4",msg->others,!=,0) ||
            OUTSIDE("F4",(msg->msg_flags & (MSG_TRUNC | MSG_CTRUNC)),!=,0) ||
            wrong_credentials("socket_peer",&e->peer,registered) ||
            wrong_credentials("scm_credentials",&msg->credential,registered));
    struct comparison_fault mismatch = fault;
    int completed = end_call(io,n < 0 ? -errno : n);
    if (bad_message) {
        fault = mismatch;
        loss_call = *io;
        loss_operation = "recvmsg";
        if (io->timed) loss_detection = io->end;
        return measured_native("recvmsg",n);
    }
    if (completed || !n) {
        loss_call = *io;
        loss_operation = "recvmsg";
        channel_loss = !n || (n < 0 && (io->error == ECONNRESET || io->error == EPIPE));
        if (io->timed)
            loss_detection = io->end;
        return completed ? -1 : unavailable_at("complete_peer_packet","recvmsg",SOURCE_SITE,EPIPE,true,n,0);
    }
    return 0;
}

int send_bound(struct endpoint *e, struct bytes *packet, struct interval *io, uint64_t limit)
{
    if (packet->error) return MISSING("encoded_packet","encode_packet",packet->error);
    if (OUTSIDE("F4",packet->used,<,1) ||
            OUTSIDE("F4",packet->used,>,4096))
        return invalid(EMSGSIZE);
    struct iovec v = {.iov_base=packet->p,.iov_len=packet->used};
    struct msghdr msg = {.msg_iov=&v,.msg_iovlen=1};
    if (take_clock(&io->begin))
        return -1;
    if (io->begin.m1 >= limit)
        return EXPIRED(__func__,io->begin.m1,limit);
    if (end_call(io,K3(sendmsg,e->connection,&msg,MSG_DONTWAIT | MSG_NOSIGNAL))) {
        if (io->error == EPIPE || io->error == ECONNRESET || io->error == ENOTCONN) {
            channel_loss = true;
            loss_operation = "sendmsg";
            loss_call = *io;
            if (io->timed) loss_detection = io->end;
        }
        return -1;
    }
    if (OUTSIDE("F4",(uint64_t)io->rc,!=,packet->used))
        return measured_native("sendmsg",io->rc);
    return OUTSIDE("F5",io->end.m0,>=,limit) ? measured_native("sendmsg",io->rc) : 0;
}

int verify_received(const struct registration *reg, const struct transfer *t, bool response,
                    const struct message *observed, struct interval *check)
{
    char storage[4096];
    struct bytes expected = {.p=storage,.cap=sizeof(storage)};
    if (take_clock(&check->begin))
        return -1;
    int rc = wire_packet(&expected,response,reg,t);
    if (!rc && (OUTSIDE("F4",observed->length,<,1) ||
            OUTSIDE("F4",(size_t)observed->length,!=,expected.used) ||
            differs_bytes(observed->bytes,expected.p,expected.used,SOURCE_SITE)))
        rc = invalid(EBADMSG);
    return end_call(check,rc < 0 ? -errno : 0);
}

/* v7:104,123-125. One emitter per enrolled subject in each original. */
struct enrolled_stream {
    struct journal *journal;
    const struct birth *actor, *subject;
    uint64_t task_seq, control_cursor, proc_cursor;
    pid_t pending_tid;
};

static int emit_enrolled(struct enrolled_stream *s, const char *kind, const struct bytes *data,
                         const struct clock_sample *begin, const struct clock_sample *end,
                         bool fresh_control, bool proc_source, struct ref *ref, struct interval *append)
{
    uint64_t *cursor = proc_source ? &s->proc_cursor : &s->control_cursor;
    uint64_t old = *cursor;
    if ((fresh_control && OUTSIDE("F5",old,==,UINT64_MAX)) ||
            OUTSIDE("F4",s->task_seq,==,UINT64_MAX))
        return invalid(EOVERFLOW);
    bool reader = same_string(s->journal->tip.writer,"reader");
    const char *source = proc_source ? (reader ? "reader_proc_pidfd" : "holder_proc_pidfd") :
        (same_string(s->journal->tip.writer,"reader") ? "reader_control" : "holder_control");
    struct origin o = {
        .source=source, .actor=s->actor, .subject=s->subject, .tid=s->subject ? s->subject->pid : (uint64_t)s->pending_tid,
        .has_tid=s->subject || s->pending_tid, .task_seq=(s->subject || s->pending_tid) ? s->task_seq+1 : 0, .cursor_start=old, .cursor_end=old+fresh_control,
        .from=begin == end ? begin->m0 : begin->m1, .through=begin == end ? end->m1 : end->m0, .clock=*end
    };
    for (unsigned i=0; i<3; ++i)
        if (s->journal->sources[i] && same_string(source,s->journal->sources[i]))
            o.loss_start = s->journal->source_tips[i].loss;
    o.loss_end = o.loss_start;
    if (same_string(kind,"peer_loss")) {
        if (OUTSIDE("F5",o.loss_end,==,UINT64_MAX)) return invalid(EOVERFLOW);
        ++o.loss_end;
    }
    if (append_original(s->journal,kind,&o,data,append,ref))
        return -1;
    *cursor = o.cursor_end;
    s->task_seq = o.task_seq;
    return 0;
}

static void task_json(struct bytes *b, const struct task_view *t)
{
    char state[] = { t->stat.state, 0 };
    LIT(b,"{\"mntns_ino\":"); u64_json(b,t->mntns);
    LIT(b,",\"pidfd_live\":");
    if (!t->poll_rc && !t->revents) { LIT(b,"true"); } else { LIT(b,"false"); }
    LIT(b,",\"pidns_ino\":"); u64_json(b,t->pidns);
    LIT(b,",\"proc_tid\":"); u64_json(b,t->tid);
    LIT(b,",\"stat_pid\":"); u64_json(b,t->stat.pid);
    LIT(b,",\"stat_ppid\":"); u64_json(b,t->stat.ppid);
    LIT(b,",\"stat_start_ticks\":"); u64_json(b,t->stat.ticks);
    LIT(b,",\"stat_state\":"); quoted(b,state);
    LIT(b,",\"status_tgid\":"); u64_json(b,t->tgid);
    LIT(b,",\"status_tracer_pid\":"); u64_json(b,t->tracer);
    LIT(b,"}");
}

static void message_json(struct bytes *b, bool holder, const struct birth *registered,
                         struct endpoint *e, const struct message *m, const struct ref *handle,
                         const struct interval *io)
{
    LIT(b,"{");
    if (m) { LIT(b,"\"byte_count\":"); i64_json(b,m->length); LIT(b,","); }
    LIT(b,"\"call\":"); call_json(b,io,m ? "recvmsg" : "getsockopt","socket",m ? "peer_message" : "peer_socket");
    if (m) { LIT(b,",\"cred_count\":"); u64_json(b,m->credentials); }
    LIT(b,",\"handle_ref\":"); ref_json(b,handle);
    if (m) {
        LIT(b,",\"msg_flags\":"); u64_json(b,m->msg_flags);
        LIT(b,",\"other_count\":"); u64_json(b,m->others);
    }
    LIT(b,",\"passcred\":"); u64_json(b,e->passcred);
    LIT(b,",\"peer_gid\":"); u64_json(b,e->peer.gid);
    LIT(b,",\"peer_pid\":"); u64_json(b,e->peer.pid);
    LIT(b,",\"peer_uid\":"); u64_json(b,e->peer.uid);
    LIT(b,",\"registered_birth\":"); birth_json(b,registered);
    if (m) {
        LIT(b,",\"rights_count\":"); u64_json(b,m->rights);
        LIT(b,",\"scm_gid\":"); u64_json(b,m->credential.gid);
        LIT(b,",\"scm_pid\":"); u64_json(b,m->credential.pid);
        LIT(b,",\"scm_uid\":"); u64_json(b,m->credential.uid);
    }
    LIT(b,",\"side\":"); quoted(b,holder ? "holder" : "reader");
    LIT(b,",\"socket_stat\":"); stat_json(b,&e->inode);
    LIT(b,",\"socket_type\":"); u64_json(b,e->type);
    LIT(b,",\"start_ticks\":"); u64_json(b,registered->ticks);
    LIT(b,"}");
}

static int digest_field(struct view v, const char *field_name, char out[65])
{
    struct view d;
    if (member(v,field_name,&d))
        return -1;
    if (OUTSIDE("F4",d.n,!=,66) ||
            OUTSIDE("F4",d.p[0],!=,'"') ||
            OUTSIDE("F4",d.p[65],!=,'"'))
        return invalid(EBADMSG);
    for (size_t i = 0; i < 64; ++i) {
        char c = d.p[i+1];
        if ((c < '0' || c > '9') && (OUTSIDE("F4",c,<,'a') ||
            OUTSIDE("F4",c,>,'f')))
            return invalid(EBADMSG);
        out[i] = c;
    }
    out[64] = 0;
    return 0;
}

static int read_ref(struct view v, const char *key, const char *writer, struct ref *r)
{
    struct view value;
    r->writer = writer;
    if (member(v,key,&value) || text_field(value,"writer",writer) ||
        uint_field(value,"seq",&r->seq) || !r->seq || uint_field(value,"cursor_end",&r->cursor) ||
        uint_field(value,"loss_end",&r->loss) || uint_field(value,"through_len",&r->prefix.length) ||
        digest_field(value,"previous",r->previous) || digest_field(value,"proof",r->prefix.proof) ||
        digest_field(value,"through_sha256",r->prefix.digest))
        return -1;
    char raw[512]; /* design choice: v7:78,96; four decimal u64s, three SHA-256s and the role. */
    struct bytes b = {.p=raw,.cap=sizeof(raw)};
    ref_json(&b,r);
    return b.error || OUTSIDE("F6",value.n,!=,b.used) || differs_bytes(value.p,b.p,b.used,SOURCE_SITE) ? invalid(EBADMSG) : 0;
}

static int field_bytes(struct view v, const char *key, const struct bytes *expected)
{
    struct view actual;
    if (expected->error || member(v,key,&actual))
        return -1;
    return OUTSIDE("F6",actual.n,!=,expected->used) || differs_bytes(actual.p,expected->p,actual.n,SOURCE_SITE) ? invalid(EBADMSG) : 0;
}

struct release_sample {
    uint64_t tid, arg;
    int64_t nr;
    struct proc_stat stat;
    short revents;
    bool have_tid, have_nr, have_arg;
    struct interval status_call, stat_call, syscall_call, poll_call;
};

struct peer_exchange {
    struct release_sample current_tuple;
    struct enrolled_stream stream;
    struct registration registration;
    struct transfer transfer;
    struct endpoint socket;
    struct ref transfer_reader_registration;
    struct ref handle, socket_ref, message_ref, received_ref, sent_ref, checks[2];
    struct original_pin peer_pin;
    int peer_dir, peer_proc, peer_pidfd, subject_proc, subject_pidfd;
    bool received, spent, veto;
    uint64_t last_live, peer_verified_ns;
    struct interval release;
    struct ref pending_original;
    struct readback failed_readback;
    bool release_issued;
    uint64_t close_return_ns, held_sample_ns;
    struct ref peer_verified, held_sample, release_ref, close_return; /* v7:104,126,188. */
    struct message message;
    struct interval receive_call, check_call;
};

static char payload[ROW_LIMIT];
static struct peer_row peer_record;

static struct bytes payload_buffer(void)
{
    return (struct bytes){.p=payload,.cap=sizeof(payload)};
}

int record_peer_socket(struct peer_exchange *x, bool holder)
{
    struct interval io = {0}, append = {0};
    const struct birth *reg = holder ? &x->registration.binding.reader : &x->registration.binding.holder;
    if (take_clock(&io.begin))
        return -1;
    int rc = authenticate_peer(&x->socket,reg,x->peer_proc,x->peer_pidfd);
    if (end_call(&io,rc < 0 ? -errno : 0)) {
        if (channel_loss && io.timed) loss_detection = io.end;
        return -1;
    }
    struct bytes b = payload_buffer();
    x->last_live = io.end.m0;
    message_json(&b,holder,reg,&x->socket,NULL,&x->handle,&io);
    return emit_enrolled(&x->stream,"peer_socket",&b,&io.begin,&io.end,false,false,&x->socket_ref,&append);
}

/* v7:35-37,160,168-170. A returned failed observation can also be late.
 * Preserve its primary evidence and the independently measured timing. */
static void failed_exchange_timing(const struct transfer *t, const struct interval *io, const char *operation)
{
    if (!t->arm_begin) return;
    struct comparison_fault primary = fault;
    int primary_error = errno;
    uint64_t limit;
    if (!deadline(t->run_start,t->arm_begin,&limit)) {
        loss_cutoff = limit;
        if (io->timed && OUTSIDE("F5",io->end.m0,>=,limit)) {
            fault.op = operation;
            fault.native_rc = io->rc;
            fault.native_errno = io->error;
            fault.returned = io->returned;
            independent_fault.problem = fault;
            independent_fault.native = (struct native_failure){0};
            independent_fault.error = ETIME;
            independent_fault.present = true;
        }
    }
    fault = primary;
    errno = primary_error;
}

static int receive_peer(struct peer_exchange *x, bool holder, struct view *packet)
{
    if (OUTSIDE("F4",x->received,!=,0) || ABSENT(!x->veto,"live_peer"))
        return invalid(EALREADY);
    const struct birth *remote = holder ? &x->registration.binding.reader : &x->registration.binding.holder;
    if (receive_bound(&x->socket,remote,&x->message,&x->receive_call)) {
        failed_exchange_timing(&x->transfer,&x->receive_call,"recvmsg");
        return -1;
    }
    x->received = true;
    struct bytes b = payload_buffer();
    message_json(&b,holder,remote,&x->socket,&x->message,&x->handle,&x->receive_call);
    struct interval append = {0};
    if (emit_enrolled(&x->stream,"peer_message",&b,&x->receive_call.begin,&x->receive_call.end,
                      true,false,&x->message_ref,&append))
        return -1;
    if (!holder && x->transfer.arm_begin) {
        uint64_t limit;
        if (deadline(x->transfer.run_start,x->transfer.arm_begin,&limit))
            return -1;
        if (OUTSIDE("F5",x->receive_call.end.m0,>=,limit)) {
            loss_call = x->receive_call;
            loss_cutoff = limit;
            loss_detection = loss_call.end;
            loss_operation = "recvmsg";
            fault.op = "recvmsg"; fault.returned = true; fault.native_rc = loss_call.rc;
            return invalid(ETIME);
        }
    }
    struct input in = {(const char *)x->message.bytes,(const char *)x->message.bytes+x->message.length};
    if (scan_value(&in,0,packet) || OUTSIDE("F6",(size_t)(in.end-in.p),!=,0))
        return invalid(EBADMSG);
    return 0;
}

static int check_remote(struct peer_exchange *x, const struct ref *q, const char *kind,
                        bool holder, struct ref *check)
{
    struct readback r = {0};
    if (resolve_original(x->peer_dir,&x->peer_pin,q,&x->registration.binding,kind,&r,&peer_record)) {
        x->pending_original = *q;
        x->failed_readback = r;
        loss_call = r.read_call.begin.seq ? r.read_call : r.open_call;
        loss_operation = "original_check";
        if (loss_call.timed)
            loss_detection = loss_call.end;
        failed_exchange_timing(&x->transfer,&loss_call,"original_check");
        return -1;
    }
    struct bytes b = payload_buffer();
    x->peer_verified = *q;
    x->peer_verified_ns = r.read_call.end.m0;
    uint64_t limit;
    if (x->transfer.arm_begin && !deadline(x->transfer.run_start,x->transfer.arm_begin,&limit) &&
        OUTSIDE("F5",r.read_call.end.m0,>=,limit)) {
        loss_operation = "original_check";
        loss_call = r.read_call;
        loss_cutoff = limit;
        loss_detection = r.read_call.end;
        return measured_native("original_check",r.read_call.rc);
    }
    original_check_json(&b,&x->peer_pin,q,&r,kind,holder);
    struct interval append = {0};
    return emit_enrolled(&x->stream,"original_check",&b,&r.open_call.begin,&r.read_call.end,
                         false,false,check,&append);
}

static int received_record(struct peer_exchange *x, bool response)
{
    struct bytes b = payload_buffer();
    struct transfer *t = &x->transfer;
    const char *kind = response ? "consume_received" : "ack_received";
    LIT(&b,"{\"check_call\":"); call_json(&b,&x->check_call,"check","packet",kind);
    LIT(&b,",\"checked_ns\":"); u64_json(&b,x->check_call.end.m0);
    if (response) { LIT(&b,",\"consume_ref\":"); ref_json(&b,&t->consume); }
    LIT(&b,",\"held_ref\":"); ref_json(&b,&t->held);
    LIT(&b,",\"io\":"); call_json(&b,&x->receive_call,"recvmsg","socket",kind);
    LIT(&b,",\"original_check_refs\":["); ref_json(&b,&x->checks[0]); LIT(&b,","); ref_json(&b,&x->checks[1]);
    LIT(&b,"],\"packet\":"); packet_json(&b,x->message.bytes,x->message.length);
    LIT(&b,",\"peer_message_ref\":"); ref_json(&b,&x->message_ref);
    LIT(&b,",\"received_ns\":"); u64_json(&b,x->receive_call.end.m0);
    LIT(&b,",\"registration_ref\":"); ref_json(&b,&x->registration.registration);
    LIT(&b,"}");
    struct interval append = {0};
    return emit_enrolled(&x->stream,kind,&b,&x->receive_call.begin,&x->check_call.end,
                         false,false,&x->received_ref,&append);
}

static int publish_receipt(struct peer_exchange *x, const struct ref *q, const struct interval *write_call,
                           bool consume, struct ref *receipt_ref, uint64_t *synced, uint64_t limit)
{
    struct journal *j = x->stream.journal;
    struct receipt r = {0};
    if (durable_prefix(j->fd,j->dir,&j->pin,&q->prefix,&r)) {
        loss_call = r.readback.read_call.begin.seq ? r.readback.read_call :
                    r.readback.open_call.begin.seq ? r.readback.open_call :
                    r.dir_sync.begin.seq ? r.dir_sync : r.file_sync;
        loss_operation = "durable_prefix";
        if (loss_call.timed)
            loss_detection = loss_call.end;
        return -1;
    }
    *synced = r.dir_sync.end.m0;
    if (OUTSIDE("F5",r.readback.read_call.end.m0,>=,limit)) {
        loss_call = r.readback.read_call;
        loss_detection = loss_call.end;
        loss_operation = "pread64";
        loss_cutoff = limit;
        return invalid(ETIME);
    }
    struct bytes b = payload_buffer();
    receipt_json(&b,&j->pin,q,write_call,&r,consume);
    struct interval append = {0};
    const char *kind = consume ? "consume_durable" : "durable";
    if (emit_enrolled(&x->stream,kind,&b,&r.file_sync.begin,&r.readback.read_call.end,
                      false,false,receipt_ref,&append))
        return -1;
    if (OUTSIDE("F5",append.begin.m1,<,r.readback.read_call.end.m0) ||
            OUTSIDE("F5",append.end.m0,>=,limit))
        return invalid(ERANGE);
    struct interval syncs[2] = {0};
    for (int i = 0; i < 2; ++i) {
        if (sync_call(i ? j->dir : j->fd,&syncs[i]))
            return -1;
        if (OUTSIDE("F5",syncs[i].end.m0,>=,limit))
            return invalid(ETIME);
        struct ref ref;
        b = payload_buffer();
        LIT(&b,"{\"call\":"); call_json(&b,&syncs[i],"fsync",i ? j->tip.writer : "events.jsonl",kind);
        if (i == 0) {
            LIT(&b,",\"receipt_append_call\":"); call_json(&b,&append,"write","events.jsonl",kind);
        }
        LIT(&b,"}");
        if (emit_enrolled(&x->stream,"native",&b,&syncs[i].begin,&syncs[i].end,false,false,&ref,&append))
            return -1;
    }
    return 0;
}

static int transmit(struct peer_exchange *x, bool response, uint64_t limit)
{
    if (OUTSIDE("F4",x->sent_ref.seq,!=,0) || ABSENT(!x->veto,"live_peer"))
        return invalid(EALREADY);
    char wire[4096];
    struct bytes packet = {.p=wire,.cap=sizeof(wire)};
    if (wire_packet(&packet,response,&x->registration,&x->transfer))
        return -1;
    struct interval io = {0}, append = {0};
    if (send_bound(&x->socket,&packet,&io,limit))
        return -1;
    struct sha256 hash = hash_start();
    if (!response) {
        hash_add(&hash,(unsigned char *)wire,packet.used);
        hash_end(hash,x->transfer.ack_hash);
    }
    struct bytes b = payload_buffer();
    LIT(&b,"{");
    if (response) { LIT(&b,"\"consume_ref\":"); ref_json(&b,&x->transfer.consume); LIT(&b,","); }
    LIT(&b,"\"held_ref\":"); ref_json(&b,&x->transfer.held);
    const char *kind = response ? "response_sent" : "ack_sent";
    LIT(&b,",\"io\":"); call_json(&b,&io,"sendmsg","socket",kind);
    LIT(&b,",\"packet\":"); packet_json(&b,(unsigned char *)wire,packet.used);
    LIT(&b,",\"peer_socket_ref\":"); ref_json(&b,&x->socket_ref);
    LIT(&b,",\"registration_ref\":"); ref_json(&b,&x->registration.registration);
    LIT(&b,",\"sent_ns\":"); u64_json(&b,io.begin.m1);
    LIT(&b,"}");
    return emit_enrolled(&x->stream,kind,&b,&io.begin,&io.end,false,false,&x->sent_ref,&append);
}


static void file_json(struct bytes *b, const struct file_view *file)
{
    LIT(b,"{\"bytes\":"); u64_json(b,file->bytes);
    LIT(b,",\"mnt_id\":"); u64_json(b,file->mount);
    LIT(b,",\"sha256\":"); quoted(b,file->sha256);
    LIT(b,",\"stat\":"); stat_json(b,&file->after);
    LIT(b,"}");
}

static int require_ref(struct view object, const char *field_name, const struct ref *expected)
{
    struct ref ref;
    if (read_ref(object,field_name,expected->writer,&ref))
        return -1;
    return differs_ref(&ref,expected,SOURCE_SITE) ? invalid(EBADMSG) : 0;
}

static int clock_fields(struct view object, const char *field_name, struct clock_sample *clock)
{
    struct view v;
    if (member(object,field_name,&v) || uint_field(v,"sample_seq",&clock->seq) ||
        uint_field(v,"m0",&clock->m0) || uint_field(v,"m1",&clock->m1) ||
        uint_field(v,"r",&clock->r) || uint_field(v,"b",&clock->b))
        return -1;
    return 0;
}

struct success_bounds { uint64_t begin, end, count; };

static int success_call(struct view data, const char *field_name, const char *op,
                        struct success_bounds *bounds)
{
    struct view call, error;
    struct clock_sample begin, end;
    if (member(data,field_name,&call) || text_field(call,"op",op) || member(call,"errno",&error))
        return -1;
    if (error.n != 4 || !same_bytes(error.p,"null",4)) {
        struct view rc;
        uint64_t native;
        if (uint_field(call,"errno",&native) || member(call,"rc",&rc)) return -1;
        if (OUTSIDE("F6",rc.n,!=,2) || differs_bytes(rc.p,"-1",2,SOURCE_SITE) ||
            OUTSIDE("F6",native,>,INT_MAX)) return invalid(EBADMSG);
        return unavailable_at(field_name,op,SOURCE_SITE,(int)native,true,-1,(int)native);
    }
    if (uint_field(call,"rc",&bounds->count) ||
            uint_field(call,"begin_ns",&bounds->begin) ||
            uint_field(call,"end_ns",&bounds->end) ||
            clock_fields(call,"begin_clock",&begin) ||
            clock_fields(call,"end_clock",&end) ||
            compare_clock(&begin,&end,true) ||
            OUTSIDE("F4",bounds->begin,!=,begin.m1) ||
            OUTSIDE("F4",bounds->end,!=,end.m0))
        return invalid(EPROTO);
    return 0;
}

/* v7:124,145-147. Check the completed receipt against the designated
 * marker on the independently reopened writer identity. */
static int compare_receipt(struct peer_exchange *x, struct view data, bool consume, uint64_t *time)
{
    struct bytes b = payload_buffer();
    const struct ref *marker = consume ? &x->transfer.consume : &x->transfer.held;
    original_json(&b,&x->peer_pin,marker);
    uint64_t count, synced, read_end, consume_time;
    struct success_bounds append, file, dir, read;
    if (field_bytes(data,"original",&b) ||
            uint_field(data,"read_bytes",&count) ||
            OUTSIDE("F4",count,!=,marker->prefix.length) ||
            text_field(data,"read_sha256",marker->prefix.digest) ||
            uint_field(data,"fsynced_ns",&synced) ||
            uint_field(data,"readback_end_ns",&read_end) ||
            success_call(data,"append_call","write",&append) ||
            OUTSIDE("F4",append.count,==,0) ||
            success_call(data,"file_sync","fsync",&file) ||
            OUTSIDE("F4",file.count,!=,0) ||
            success_call(data,"dir_sync","fsync",&dir) ||
            OUTSIDE("F4",dir.count,!=,0) ||
            success_call(data,"readback_call","pread",&read) ||
            OUTSIDE("F4",read.count,!=,count) ||
            OUTSIDE("F4",append.end,>,file.begin) ||
            OUTSIDE("F4",file.end,>,dir.begin) ||
            OUTSIDE("F4",dir.end,!=,synced) ||
            OUTSIDE("F4",dir.end,>,read.begin) ||
            OUTSIDE("F4",read.end,!=,read_end))
        return invalid(EPROTO);
    if (consume && (uint_field(data,"consumed_ns",&consume_time) ||
            OUTSIDE("F4",consume_time,!=,synced)))
        return invalid(EPROTO);
    *time = synced;
    return 0;
}

static int validate_frame_header(struct peer_exchange *x, struct view packet, bool response)
{
    uint64_t schema, tid;
    const struct registration *r = &x->registration;
    if (uint_field(packet,"schema_version",&schema) ||
            OUTSIDE("F4",schema,!=,1) ||
            text_field(packet,"domain","b4.d3a.fixture.v3") ||
            text_field(packet,"kind",response ? "consumed" : "ack") ||
            text_field(packet,"boot",r->binding.boot) ||
            text_field(packet,"run_nonce",r->binding.run) ||
            text_field(packet,"stimulus_nonce",r->binding.stimulus) ||
            text_field(packet,"challenge",r->challenge) ||
            uint_field(packet,"tid",&tid) ||
            OUTSIDE("F4",tid,!=,r->tid) ||
            require_ref(packet,response ? "registration" : "reg",&r->registration))
        return invalid(EPROTO);
    return 0;
}

#ifndef D3A_READER
static void registration_data(struct bytes *, const struct registration *, const struct ref *);

static int resolve_held_registration(struct peer_exchange *x, struct view held)
{
    static struct peer_row enrollment;
    struct readback read = {0};
    struct ref echo;
    if (read_ref(held,"registration_ref","reader",&echo) ||
        resolve_original(x->peer_dir,&x->peer_pin,&echo,&x->registration.binding,"registration",&read,&enrollment))
        return -1;
    struct bytes expected = payload_buffer();
    registration_data(&expected,&x->registration,&x->registration.registration);
    if (expected.error ||
            OUTSIDE("F4",expected.used,!=,enrollment.data.n) ||
            differs_bytes(enrollment.data.p,expected.p,expected.used,SOURCE_SITE))
        return invalid(EPROTO);
    x->transfer_reader_registration = echo;
    return 0;
}

static int independent_held(struct peer_exchange *x, int image_fd, const struct file_view *expected,
                            struct view reader)
{
    const struct registration *reg = &x->registration;
    struct held_view h = {0};
    struct file_view image;
    struct interval sample = {0}, append = {0};
    if (take_clock(&sample.begin))
        return -1;
    int rc = observe_held(x->subject_proc,x->subject_pidfd,reg->tid,reg->slot.number,&h);
    if (!rc)
        rc = hash_file(image_fd,&image,expected->bytes);
    if (end_call(&sample,rc < 0 ? -errno : 0))
        return -1;
    if (differs_stat(&image.after,&expected->after,SOURCE_SITE) ||
            differs_stat(&image.after,&h.task.exe,SOURCE_SITE) ||
            differs_bytes(image.sha256,reg->binding.subject.digest,64,SOURCE_SITE))
        return invalid(ESTALE);
    struct view stop, fd;
    uint64_t wait, nr, arg, proc_nr, proc_arg, arch, op;
    if (member(reader,"stop",&stop) ||
            uint_field(stop,"wait_tid",&wait) ||
            uint_field(stop,"op",&op) ||
            OUTSIDE("F4",op,!=,1) ||
            uint_field(stop,"arch",&arch) ||
            OUTSIDE("F4",arch,!=,AUDIT_ARCH_X86_64) ||
            uint_field(stop,"nr",&nr) ||
            uint_field(stop,"arg0",&arg) ||
            uint_field(reader,"proc_syscall_nr",&proc_nr) ||
            uint_field(reader,"proc_syscall_arg0",&proc_arg) ||
            member(reader,"fd",&fd) ||
            require_ref(fd,"generation_ref",&reg->generation) ||
            require_ref(reader,"registration_ref",&x->transfer_reader_registration))
        return invalid(EPROTO);
    struct bytes b = payload_buffer();
    task_json(&b,&h.task);
    if (field_bytes(reader,"task",&b))
        return -1;
    /* Equality above proves the complete reader Task against our own
     * separate proc acquisition. Keep the reader wait source separate. */
    if (OUTSIDE("F4",wait,!=,reg->tid) ||
            OUTSIDE("F4",h.task.tid,!=,reg->tid) ||
            OUTSIDE("F4",h.task.tgid,!=,reg->tid) ||
            OUTSIDE("F4",h.task.stat.pid,!=,reg->tid) ||
            OUTSIDE("F4",h.task.stat.ticks,!=,reg->binding.subject.ticks) ||
            OUTSIDE("F4",h.task.stat.ppid,!=,reg->binding.reader.pid) ||
            OUTSIDE("F4",h.task.tracer,!=,reg->binding.reader.pid) ||
            OUTSIDE("F4",h.task.stat.state,!=,'t') ||
            OUTSIDE("F4",h.task.poll_rc,!=,0) ||
            OUTSIDE("F4",h.task.revents,!=,0) ||
            OUTSIDE("F4",reg->binding.subject.pid,!=,reg->tid) ||
            OUTSIDE("F4",h.nr,!=,__NR_close) ||
            OUTSIDE("F4",nr,!=,__NR_close) ||
            OUTSIDE("F4",proc_nr,!=,__NR_close) ||
            OUTSIDE("F4",proc_arg,!=,h.arg0) ||
            OUTSIDE("F4",arg,!=,h.arg0) ||
            OUTSIDE("F4",h.arg0,!=,(uint64_t)reg->slot.number) ||
            differs_slot(&h.slot,&reg->slot,SOURCE_SITE))
        return invalid(EPROTO);
    b = payload_buffer();
    slot_json(&b,&h.slot);
    if (field_bytes(fd,"slot",&b))
        return -1;
    b = payload_buffer();
    file_json(&b,&image);
    if (field_bytes(reader,"exe",&b))
        return -1;
    b = payload_buffer();
    LIT(&b,"{\"exe\":"); file_json(&b,&image);
    LIT(&b,",\"generation_ref\":"); ref_json(&b,&reg->generation);
    LIT(&b,",\"held_ref\":"); ref_json(&b,&x->transfer.held);
    LIT(&b,",\"proc_syscall_arg0\":"); u64_json(&b,h.arg0);
    LIT(&b,",\"proc_syscall_nr\":"); i64_json(&b,h.nr);
    LIT(&b,",\"registration_ref\":"); ref_json(&b,&reg->registration);
    LIT(&b,",\"sample_call\":"); call_json(&b,&sample,"read","proc","holder_held");
    LIT(&b,",\"slot\":"); slot_json(&b,&h.slot);
    LIT(&b,",\"task\":"); task_json(&b,&h.task);
    LIT(&b,"}");
    x->held_sample_ns = sample.end.m0;
    return emit_enrolled(&x->stream,"holder_held",&b,&sample.begin,&sample.end,false,true,&x->held_sample,&append);
}

/* v7:144-160. Receive one ACK. Build deadlines, references and both
 * prefix checks independently of copied sender assertions. */
static int consume_one_ack(struct peer_exchange *x, int image_fd, const struct file_view *image)
{
    if (OUTSIDE("F4",x->spent,!=,0) || ABSENT(!x->veto,"live_peer") || ABSENT(x->registration.registration.seq,"registration_ref"))
        return invalid(EALREADY);
    struct view packet;
    if (receive_peer(x,true,&packet) || validate_frame_header(x,packet,false))
        return -1;
    struct transfer *t = &x->transfer;
    if (read_ref(packet,"arm","reader",&t->arm) ||
            read_ref(packet,"held","reader",&t->held) ||
            read_ref(packet,"durable","reader",&t->durable) ||
            OUTSIDE("F4",t->arm.seq,>=,t->held.seq) ||
            OUTSIDE("F4",t->held.seq,>=,t->durable.seq))
        return invalid(EPROTO);
    struct readback arm = {0};
    if (resolve_original(x->peer_dir,&x->peer_pin,&t->arm,&x->registration.binding,"resume",&arm,&peer_record))
        return -1;
    uint64_t rc, end, tid, request;
    if (text_field(peer_record.data,"purpose","arm_after_sleep") ||
            uint_field(peer_record.data,"resume_begin_ns",&t->arm_begin) ||
            uint_field(peer_record.data,"resume_end_ns",&end) ||
            OUTSIDE("F4",t->arm_begin,>,end) ||
            uint_field(peer_record.data,"resume_rc",&rc) ||
            OUTSIDE("F4",rc,!=,0) ||
            uint_field(peer_record.data,"target_tid",&tid) ||
            OUTSIDE("F4",tid,!=,x->registration.tid) ||
            uint_field(peer_record.data,"request",&request) ||
            OUTSIDE("F4",request,!=,PTRACE_SYSCALL))
        return invalid(EPROTO);
    uint64_t limit;
    if (deadline(t->run_start,t->arm_begin,&limit) ||
            OUTSIDE("F5",end,>=,limit))
        return invalid(ETIME);
    if (check_remote(x,&t->held,"held_close",true,&x->checks[0]) ||
        uint_field(peer_record.data,"stop_ns",&t->stop_ns) ||
        resolve_held_registration(x,peer_record.data) ||
        independent_held(x,image_fd,image,peer_record.data) ||
        check_remote(x,&t->durable,"durable",true,&x->checks[1]) ||
        compare_receipt(x,peer_record.data,false,&t->fsynced_ns))
        return -1;
    if (verify_received(&x->registration,t,false,&x->message,&x->check_call))
        return -1;
    if (OUTSIDE("F5",end,>,t->stop_ns) ||
            OUTSIDE("F5",t->stop_ns,>,t->fsynced_ns) ||
            OUTSIDE("F5",t->fsynced_ns,>,x->receive_call.end.m0) ||
            OUTSIDE("F5",x->receive_call.end.m0,>,x->check_call.end.m0) ||
            OUTSIDE("F5",x->check_call.end.m0,>=,limit))
        return invalid(ERANGE);
    if (received_record(x,false))
        return -1;
    struct sha256 hash = hash_start();
    hash_add(&hash,x->message.bytes,x->message.length);
    hash_end(hash,t->ack_hash);
    struct bytes b = payload_buffer();
    LIT(&b,"{\"ack_received_ref\":"); ref_json(&b,&x->received_ref);
    LIT(&b,",\"ack_sha256\":"); quoted(&b,t->ack_hash);
    LIT(&b,",\"challenge\":"); quoted(&b,x->registration.challenge);
    LIT(&b,",\"checked_ns\":"); u64_json(&b,x->check_call.end.m0);
    LIT(&b,",\"deadline_ns\":"); u64_json(&b,limit);
    LIT(&b,",\"held_ref\":"); ref_json(&b,&t->held);
    LIT(&b,",\"received_ns\":"); u64_json(&b,x->receive_call.end.m0);
    LIT(&b,",\"registration_ref\":"); ref_json(&b,&x->registration.registration);
    LIT(&b,"}");
    struct interval append = {0};
    struct clock_sample cut;
    if (take_clock(&cut))
        return -1;
    if (cut.m1 >= limit)
        return EXPIRED(__func__,cut.m1,limit);
    x->spent = true;
    if (emit_enrolled(&x->stream,"consumed",&b,&x->check_call.begin,&cut,false,false,&t->consume,&append) ||
        publish_receipt(x,&t->consume,&append,true,&t->consume_durable,&t->consumed_ns,limit))
        return -1;
    return transmit(x,true,limit);
}
int consume_ack(struct peer_exchange *x, int image_fd, const struct file_view *image)
{
    int rc = consume_one_ack(x,image_fd,image);
    if (rc)
        x->veto = true;
    return rc;
}
#else
int send_ack(struct peer_exchange *x, const struct interval *held_append)
{
    uint64_t limit;
    struct transfer *t = &x->transfer;
    if (deadline(t->run_start,t->arm_begin,&limit) || ABSENT(!x->veto,"live_peer") || OUTSIDE("F4",x->sent_ref.seq,!=,0))
        return invalid(EPROTO);
    if (publish_receipt(x,&t->held,held_append,false,&t->durable,&t->fsynced_ns,limit))
        return -1;
    return transmit(x,false,limit);
}

static int receive_one_response(struct peer_exchange *x)
{
    struct transfer *t = &x->transfer;
    struct view packet;
    if (!x->sent_ref.seq ||
            receive_peer(x,false,&packet) ||
            validate_frame_header(x,packet,true) ||
            read_ref(packet,"consume","holder",&t->consume) ||
            read_ref(packet,"consume_durable","holder",&t->consume_durable) ||
            OUTSIDE("F4",t->consume.seq,>=,t->consume_durable.seq) ||
            text_field(packet,"ack_sha256",t->ack_hash) ||
            require_ref(packet,"held",&t->held))
        return -1;
    if (check_remote(x,&t->consume,"consumed",false,&x->checks[0]) ||
        require_ref(peer_record.data,"held_ref",&t->held) ||
        require_ref(peer_record.data,"registration_ref",&x->registration.registration) ||
        text_field(peer_record.data,"ack_sha256",t->ack_hash) ||
        text_field(peer_record.data,"challenge",x->registration.challenge))
        return -1;
    uint64_t received, checked, marker_limit, limit;
    if (uint_field(peer_record.data,"received_ns",&received) ||
            uint_field(peer_record.data,"checked_ns",&checked) ||
            uint_field(peer_record.data,"deadline_ns",&marker_limit) ||
            deadline(t->run_start,t->arm_begin,&limit) ||
            OUTSIDE("F4",limit,!=,marker_limit) ||
            OUTSIDE("F4",t->fsynced_ns,>,received) ||
            OUTSIDE("F4",received,>,checked))
        return invalid(EPROTO);
    if (check_remote(x,&t->consume_durable,"consume_durable",false,&x->checks[1]) ||
        compare_receipt(x,peer_record.data,true,&t->consumed_ns) ||
        verify_received(&x->registration,t,true,&x->message,&x->check_call))
        return -1;
    if (OUTSIDE("F5",checked,>,t->consumed_ns) ||
            OUTSIDE("F5",t->consumed_ns,>,x->receive_call.end.m0) ||
            OUTSIDE("F5",x->receive_call.end.m0,>,x->check_call.end.m0) ||
            OUTSIDE("F5",x->check_call.end.m0,>=,limit))
        return invalid(ERANGE);
    return received_record(x,true);
}

int receive_response(struct peer_exchange *x)
{
    int rc = receive_one_response(x);
    if (rc)
        x->veto = true;
    return rc;
}
#endif


/* v7:174-188. Linux waitpid on amd64 uses wait4 with no rusage.
 * A pending observation is retained separately from a terminal/reap.
 * Only the established parent consumes this status. */
struct child_account {
    const char *role;
    pid_t pid;
    int pidfd;
    struct ref identity, terminal, reap;
    struct ref reader_handle;
    uint64_t owner_exit_ns, reconciliation_cut;
    struct interval owner_read;
    struct ref pending_inspection, pending_reap;
    siginfo_t pending_info;
    siginfo_t observed;
    int status;
    bool inspected, reaped, kill_attempted, scheduled_wait;
    const struct birth *birth;
    uint64_t task_sequence;
    uint64_t ticks;
    bool ticks_verified;
    struct ref outstanding, exit_event;
    bool stop_pending, exit_attempted;
    long continuation_request;
    int raw_stop;
    struct interval inspect_call, reap_call, kill_call, handle_call, continuation;
    struct comparison_fault wait_fault;
    struct interval contradiction_call;
    struct proc_stat cleanup_before, cleanup_after;
    struct interval adoption_wait, cleanup_poll, cleanup_proc;
    short cleanup_revents;
    siginfo_t adoption_status;
};

static int log_action(struct enrolled_stream *s, const char *kind, struct bytes *data,
                      const struct interval *io, struct ref *ref)
{
    struct interval append = {0};
    return emit_enrolled(s,kind,data,&io->begin,&io->end,false,false,ref,&append);
}

/* v7:98,174. Share the original's control cursor and keep the helper's
 * own task sequence across wait stops, terminal inspection and reap. */
static int log_wait(struct enrolled_stream *s, struct child_account *c, const char *kind,
                    struct bytes *b, const struct interval *call, struct ref *ref)
{
    if (c->birth && c->birth == s->subject)
        return log_action(s,kind,b,call,ref);
    struct enrolled_stream task = *s;
    task.subject = c->birth;
    task.pending_tid = c->birth ? 0 : c->pid;
    task.task_seq = c->task_sequence;
    int rc = log_action(&task,kind,b,call,ref);
    if (!rc) {
        c->task_sequence = task.task_seq;
        s->control_cursor = task.control_cursor;
    }
    return rc;
}

static bool scheduled_exit(const struct child_account *c)
{
    return c->scheduled_wait && c->inspected && c->observed.si_code == CLD_EXITED &&
           c->observed.si_status == 0 && (!c->reaped || c->status == 0);
}

static int pending_wait(struct child_account *c, struct enrolled_stream *s, bool reap)
{
    const struct interval *call = reap ? &c->reap_call : &c->inspect_call;
    struct ref *ref = reap ? &c->pending_reap : &c->pending_inspection;
    *ref = (struct ref){0};
    if (!reap) c->pending_info = c->observed;
    if (!s) return 0;
    struct bytes b = payload_buffer();
    LIT(&b,"{\"call\":");
    call_json(&b,call,reap ? "waitpid" : "waitid",c->role,reap ? "reap" : "terminal");
    LIT(&b,"}");
    return log_wait(s,c,"native",&b,call,ref);
}

static const struct child_account *expired_wait;

static int wait_expiry(struct child_account *c, uint64_t now, uint64_t cutoff)
{
    expired_wait = c;
    return EXPIRED(c->inspected ? "reap" : "terminal",now,cutoff);
}

int account_terminal(struct child_account *c, struct enrolled_stream *s, uint64_t cutoff)
{
    if (c->pid <= 0 || c->pidfd < 0 || c->reaped)
        return MISSING("owned_waitable_child","waitid",EINVAL);
    struct bytes b = payload_buffer();
    if (!c->inspected) {
        struct clock_sample inspect_begin;
        if (take_clock(&inspect_begin))
            return -1;
        if (inspect_begin.m1 >= cutoff)
            return wait_expiry(c,inspect_begin.m1,cutoff);
        c->inspect_call = (struct interval){.begin=inspect_begin};
        /* v7:174,186. The next call now owns this interval. */
        c->observed = (siginfo_t){0};
        long rc = K5(waitid,P_PIDFD,c->pidfd,&c->observed,WEXITED|WNOWAIT|WNOHANG,0);
        int ended = end_call(&c->inspect_call,rc);
        if (rc < 0)
            return -1;
        if (c->observed.si_pid && CONTRADICTS("F3","terminal_pid",c->observed.si_pid,!=,c->pid)) {
            c->pending_inspection = (struct ref){0};
            c->wait_fault = fault;
            c->contradiction_call = c->inspect_call;
            return invalid(EPROTO);
        }
        if (!c->observed.si_pid || c->observed.si_code == CLD_TRAPPED)
            return ended ? -1 : pending_wait(c,s,false);
        c->pending_inspection = (struct ref){0};
        if (outside_set("terminal_code",SOURCE_SITE,c->observed.si_code,(long[]){CLD_EXITED,CLD_KILLED,CLD_DUMPED},3)) {
            c->wait_fault = fault;
            c->contradiction_call = c->inspect_call;
            return invalid(EPROTO);
        }
        c->inspected = true;
        if (ended) return -1;
        if (s && c->identity.seq) { /* v7:174-176. Preserve native cleanup if the writer was lost. */
            LIT(&b,"{\"identity_ref\":"); ref_json(&b,&c->identity);
            LIT(&b,",\"role\":"); quoted(&b,c->role);
            if (c->scheduled_wait) {
                LIT(&b,",\"scheduled_exit\":");
                if (scheduled_exit(c)) { LIT(&b,"true"); } else { LIT(&b,"false"); }
            }
            LIT(&b,",\"si_code\":"); i64_json(&b,c->observed.si_code);
            LIT(&b,",\"si_pid\":"); u64_json(&b,c->observed.si_pid);
            LIT(&b,",\"si_status\":"); i64_json(&b,c->observed.si_status);
            LIT(&b,",\"wait_owner\":"); birth_json(&b,s->actor);
            LIT(&b,",\"waitid_call\":"); call_json(&b,&c->inspect_call,"waitid",c->role,"terminal"); LIT(&b,"}");
            if (log_wait(s,c,"terminal",&b,&c->inspect_call,&c->terminal))
                return -1;
        }
        if (CONTRADICTS("F5","terminal_completion",c->inspect_call.end.m0,>,cutoff)) {
            c->wait_fault = fault;
            c->contradiction_call = c->inspect_call;
            return invalid(ETIME);
        }
    }
    struct clock_sample reap_begin;
    if (take_clock(&reap_begin))
        return -1;
    if (reap_begin.m1 >= cutoff)
        return wait_expiry(c,reap_begin.m1,cutoff);
    c->reap_call = (struct interval){.begin=reap_begin};
    /* v7:174,186. The next call now owns this interval. */
    long rc = K4(wait4,c->pid,&c->status,WNOHANG,0);
    int ended = end_call(&c->reap_call,rc);
    if (rc < 0)
        return -1;
    if (!rc)
        return ended ? -1 : pending_wait(c,s,true);
    c->pending_reap = (struct ref){0};
    if (CONTRADICTS("F3","reap_pid",rc,!=,c->pid)) {
        c->wait_fault = fault;
        c->contradiction_call = c->reap_call;
        return invalid(EPROTO);
    }
    c->reaped = true;
    int expected = c->observed.si_code == CLD_EXITED ? c->observed.si_status << 8 :
                   c->observed.si_status | (c->observed.si_code == CLD_DUMPED ? 0x80 : 0);
    if (CONTRADICTS("F3","terminal_reap_status",c->status,!=,expected)) {
        fault.returned = true;
        fault.native_rc = rc;
        c->wait_fault = fault;
        c->contradiction_call = c->reap_call;
    }
    if (ended)
        return -1;
    if (s && c->terminal.seq) {
        b = payload_buffer();
        LIT(&b,"{\"raw_status\":"); u64_json(&b,(unsigned)c->status);
        LIT(&b,",\"role\":"); quoted(&b,c->role);
        if (c->scheduled_wait) {
            LIT(&b,",\"scheduled_exit\":");
            if (scheduled_exit(c)) { LIT(&b,"true"); } else { LIT(&b,"false"); }
        }
        LIT(&b,",\"terminal_ref\":"); ref_json(&b,&c->terminal);
        LIT(&b,",\"wait_owner\":"); birth_json(&b,s->actor);
        LIT(&b,",\"waitpid_call\":"); call_json(&b,&c->reap_call,"waitpid",c->role,"reap"); LIT(&b,"}");
        if (log_wait(s,c,"reap",&b,&c->reap_call,&c->reap))
            return -1;
    }
    if (c->wait_fault.class_id)
        return invalid(EPROTO);
    if (CONTRADICTS("F5","reap_completion",c->reap_call.end.m0,>,cutoff)) {
        c->wait_fault = fault;
        c->contradiction_call = c->reap_call;
        return invalid(ETIME);
    }
    return 1;
}

int signal_bound(struct child_account *c, struct enrolled_stream *s, uint64_t cutoff)
{
    if (ABSENT(c->pid > 0,"owned_child") || ABSENT(c->pidfd >= 0,"owned_pidfd") ||
        ABSENT(!c->inspected && !c->reaped,"live_child") || ABSENT(!c->kill_attempted,"unspent_kill"))
        return -1;
    struct clock_sample kill_begin;
    if (take_clock(&kill_begin))
        return -1;
    if (kill_begin.m1 >= cutoff)
        return EXPIRED(__func__,kill_begin.m1,cutoff);
    c->kill_call = (struct interval){.begin=kill_begin};
    /* v7:174,186. The next call now owns this interval. */
    c->kill_attempted = true;
    int rc = end_call(&c->kill_call,K4(pidfd_send_signal,c->pidfd,SIGKILL,0,0));
    if (!c->kill_call.timed)
        return -1;
    int saved = errno;
    if (!s)
        return rc;
    struct bytes b = payload_buffer();
    LIT(&b,"{\"call\":"); call_json(&b,&c->kill_call,"pidfd_send_signal",c->role,"kill");
    LIT(&b,",\"identity_ref\":"); ref_json(&b,&c->identity);
    LIT(&b,",\"role\":"); quoted(&b,c->role);
    LIT(&b,",\"signal\":"); u64_json(&b,SIGKILL); LIT(&b,"}");
    struct ref ref;
    if (log_wait(s,c,"kill",&b,&c->kill_call,&ref))
        return -1;
    return rc ? invalid(saved) : 0;
}

static int open_task_dir(pid_t pid, struct enumerator *e)
{
    if (pid <= 0)
        return MISSING("owned_pid","open_proc",EINVAL);
    int proc = fd_open(AT_FDCWD,"/proc",DIRECTORY);
    if (proc < 0)
        return -1;
    char digits[21];
    int dir = open_enum_dir(proc,decimal_end(digits+sizeof(digits),(unsigned)pid),e);
    long closed = K1(close,proc);
    if (dir >= 0 && closed < 0) {
        K1(close,dir);
        return result(closed);
    }
    return dir;
}

static int direct_proc(pid_t pid)
{
    return open_task_dir(pid,NULL);
}

/* v7:28,30,181. Binds a caller-observed birth to a fresh pidfd. The
 * caller also retains its native creation/event/wait result. */
struct bound_task {
    int proc, handle;
    struct proc_stat before;
    struct task_view after;
    struct interval open;
};

int bind_child(pid_t pid, pid_t parent, uint64_t start, struct bound_task *bound)
{
    bound->handle = -1;
    bound->proc = direct_proc(pid);
    if (bound->proc < 0)
        return -1;
    if (proc_stat(bound->proc,&bound->before))
        return -1;
    if (OUTSIDE("F2",bound->before.pid,!=,(uint64_t)pid) ||
            OUTSIDE("F2",bound->before.ppid,!=,(uint64_t)parent) ||
            OUTSIDE("F2",bound->before.ticks,!=,start))
        return invalid(ESTALE);
    if (take_clock(&bound->open.begin))
        return -1;
    long handle = K2(pidfd_open,pid,0);
    bound->handle = handle < 0 ? -1 : (int)handle;
    if (end_call(&bound->open,handle) || sample_task(bound->proc,bound->handle,pid,&bound->after))
        return -1;
    if (OUTSIDE("F2",bound->after.stat.ticks,!=,start) ||
            OUTSIDE("F2",bound->after.stat.ppid,!=,(uint64_t)parent))
        return invalid(ESTALE);
    if (bound->after.poll_rc || bound->after.revents)
        return missing_live_poll("live_pidfd",SOURCE_SITE,bound->handle,bound->after.poll_rc,bound->after.revents);
    return 0;
}

#ifndef D3A_READER
/* With an empty gate and the reader already accounted for, waitid(P_ALL)
 * may identify an adopted zombie before a helper registration exists.
 * A zombie has no readable exe; bind by PPID, stat/start and namespace
 * while the sole waiter leaves it waitable. */
int bind_adopted_terminal(pid_t self, ino_t pidns, struct child_account *c, uint64_t cutoff,
                          struct proc_stat *before, struct proc_stat *after)
{
    struct clock_sample now;
    if (take_clock(&now))
        return -1;
    if (now.m1 >= cutoff)
        return EXPIRED(__func__,now.m1,cutoff);
    c->inspect_call = (struct interval){.begin=now};
    siginfo_t si = {0};
    long rc = K5(waitid,P_ALL,0,&si,WEXITED|WNOWAIT|WNOHANG,0);
    c->observed = si;
    if (!rc && si.si_pid)
        c->pid = si.si_pid;
    int inspected = end_call(&c->inspect_call,rc);
    c->adoption_wait = c->inspect_call;
    c->adoption_status = si;
    if (inspected) return -1;
    if (!si.si_pid)
        return 0;
    int proc = direct_proc(si.si_pid);
    if (proc < 0)
        return -1;
    struct stat ns;
    *before = (struct proc_stat){0};
    *after = (struct proc_stat){0};
    int error = proc_stat(proc,before) || stat_at(proc,"ns/pid",&ns);
    if (!error && (OUTSIDE("F2",before->pid,!=,(uint64_t)si.si_pid) ||
            OUTSIDE("F2",before->ppid,!=,(uint64_t)self) ||
            OUTSIDE("F2",ns.st_ino,!=,pidns) ||
            OUTSIDE("F2",before->state,!=,'Z')))
        error = invalid(ESTALE);
    long handle = -1;
    if (!error) {
        if (take_clock(&c->handle_call.begin)) {
            error = -1;
        } else {
            long raw = K2(pidfd_open,si.si_pid,0);
            handle = raw < 0 ? -1 : raw;
            error = end_call(&c->handle_call,raw) || proc_stat(proc,after);
        }
    }
    if (!error && (OUTSIDE("F2",before->pid,!=,after->pid) ||
            OUTSIDE("F2",before->ticks,!=,after->ticks) ||
            OUTSIDE("F2",before->ppid,!=,after->ppid) ||
            OUTSIDE("F2",after->state,!=,'Z')))
        error = invalid(ESTALE);
    long closed = K1(close,proc);
    c->cleanup_before = *before;
    c->cleanup_after = *after;
    if (error || result(closed) < 0) {
        if (fault.class_id) c->wait_fault = fault;
        if (handle >= 0)
            K1(close,handle);
        return -1;
    }
    c->pid = si.si_pid;
    c->pidfd = handle;
    return 1;
}
#endif


/* v7:114,129-139. Inventories compare slot identities from the kernel,
 * including duplicates in the same owner, before considering CLOEXEC. */
struct original_owner {
    const char *role;
    struct original_pin pin;
    int number;
    bool open, gate;
};

struct custody_cut {
    struct interval enumeration;
    struct proc_stat before, after;
    struct inventory inventory;
    uint64_t writes[5];
    char list_digest[65];
};

/* Amendment 1, A-1. Byte counts exclude a C terminator. For a nonempty
 * object, start with one byte, then count a comma, quoted key and colon per
 * member. The spare first comma accounts for the second brace. Arrays use
 * the same convention. Frames additionally count their final LF. */
#define MEMBER(key, value) (sizeof(#key) + 3 + (value))
#define Q(literal) (sizeof(literal) + 1)
#define ARRAY_WIDTH(n, value) (1 + (n) * (1 + (value)))
#define PARKED_WITH(cut, width) (PARKED_FIXED + sizeof(cut) + MEMBER(operands, (width)))
enum {
    PARKED_FRAME_CAP = 16384,
    U = 20, I = 21, DIGEST = 2 + 64, WRITER = Q("reader"),
    SLOT_COUNT = sizeof(((struct inventory *)0)->slots) / sizeof(struct slot),
    ENUM_COUNT = sizeof(((struct inventory *)0)->enumerators) / sizeof(struct enumerator),
    MAX_CLOCK = 1 + MEMBER(b, U) + MEMBER(m0, U) + MEMBER(m1, U) + MEMBER(r, U) + MEMBER(sample_seq, U),
    MAX_SLOT = 1 + MEMBER(cloexec, 5) + MEMBER(fdinfo_flags, U) + MEMBER(fdinfo_ino, U)
        + MEMBER(fdinfo_mnt_id, U) + MEMBER(number, U) + MEMBER(target_mode, U)
        + MEMBER(target_stat_dev, U) + MEMBER(target_stat_ino, U),
    MAX_SLOTS = ARRAY_WIDTH(SLOT_COUNT, MAX_SLOT),
    MAX_ENUM_INTERVALS = ARRAY_WIDTH(ENUM_COUNT, ARRAY_WIDTH(9, U)),
    MAX_REF = 1 + MEMBER(cursor_end, U) + MEMBER(loss_end, U) + MEMBER(previous, DIGEST)
        + MEMBER(proof, DIGEST) + MEMBER(seq, U) + MEMBER(through_len, U)
        + MEMBER(through_sha256, DIGEST) + MEMBER(writer, WRITER),
    MAX_BIRTH = 1 + MEMBER(cred_source, Q("proc_status_real")) + MEMBER(exe_sha256, DIGEST)
        + MEMBER(gid, U) + MEMBER(pid, U) + MEMBER(start_ticks, U) + MEMBER(uid, U),
    MAX_STAT = 1 + MEMBER(dev, U) + MEMBER(gid, U) + MEMBER(ino, U) + MEMBER(mode, U)
        + MEMBER(mtime_nsec, I) + MEMBER(mtime_sec, I) + MEMBER(nlink, U) + MEMBER(size, U)
        + MEMBER(uid, U),
    MAX_PARKED_TASK = 1 + MEMBER(birth, MAX_BIRTH) + MEMBER(exe, MAX_STAT) + MEMBER(mntns_ino, U)
        + MEMBER(pidns_ino, U) + MEMBER(ppid, U) + MEMBER(slots, MAX_SLOTS),
    MAX_TASK = 1 + MEMBER(mntns_ino, U) + MEMBER(pidfd_live, 5) + MEMBER(pidns_ino, U)
        + MEMBER(proc_tid, U) + MEMBER(stat_pid, U) + MEMBER(stat_ppid, U) + MEMBER(stat_start_ticks, U)
        + MEMBER(stat_state, 3) + MEMBER(status_tgid, U) + MEMBER(status_tracer_pid, U),
    MAX_FILE = 1 + MEMBER(bytes, U) + MEMBER(mnt_id, U) + MEMBER(sha256, DIGEST)
        + MEMBER(stat, MAX_STAT),
    MAX_FD = 1 + MEMBER(generation_ref, MAX_REF) + MEMBER(slot, MAX_SLOT),
    MAX_HELPER_REG = 1 + MEMBER(exe_dev, U) + MEMBER(exe_ino, U) + MEMBER(mntns_ino, U) + MEMBER(pid, U)
        + MEMBER(pidns_ino, U) + MEMBER(pipe, MAX_SLOT) + MEMBER(ppid, U) + MEMBER(start_ticks, U),
    MAX_PRE_CLOSE = 1 + MEMBER(pre_inventory_ref, MAX_REF),
    MAX_PRE_READER_CREATE = 1 + MEMBER(owner, MAX_BIRTH) + MEMBER(pipe_dev, U) + MEMBER(pipe_ino, U)
        + MEMBER(read_fd, U) + MEMBER(write_fd, U),
    MAX_READER_SPAWNED = 1 + MEMBER(blocked_fd, U) + MEMBER(fd_map, ARRAY_WIDTH(7,ARRAY_WIDTH(2,U)))
        + MEMBER(reader, MAX_PARKED_TASK),
    MAX_AWAITING_CHECKPOINT = 1 + MEMBER(pidfd_number, U) + MEMBER(recheck_ref, MAX_REF)
        + MEMBER(registration, MAX_HELPER_REG),
    MAX_GATE_REFS = 1 + MEMBER(checkpoint_ref, MAX_REF) + MEMBER(driver_handle_ref, MAX_REF)
        + MEMBER(pidfd_number, U) + MEMBER(reader_handle_ref, MAX_REF),
    MAX_HOLDER_HELD_ENTRY = 1 + MEMBER(peer_socket_ref, MAX_REF) + MEMBER(registration_ref, MAX_REF),
    MAX_HOLDER_PRE_RELEASE = 1 + MEMBER(consume_durable_ref, MAX_REF) + MEMBER(consume_ref, MAX_REF)
        + MEMBER(response_ref, MAX_REF),
    MAX_READER_PRE_RELEASE = 1 + MEMBER(release_check_ref, MAX_REF),
    MAX_READER_HELD_ENTRY = 1 + MEMBER(fd, MAX_FD) + MEMBER(peer_gid, U) + MEMBER(peer_pid, U)
        + MEMBER(peer_socket_ref, MAX_REF) + MEMBER(peer_uid, U) + MEMBER(proc_syscall_arg0, U)
        + MEMBER(proc_syscall_nr, I) + MEMBER(task, MAX_TASK) + MEMBER(wait_tid, U),
    MAX_HELPER_PRE_CLONE = 1 + MEMBER(helper_slots, MAX_SLOTS),
    MAX_CHILD_INITIAL_STOP = 1 + MEMBER(boot, 38) + MEMBER(handle_ref, MAX_REF)
        + MEMBER(pidfd_number, U) + MEMBER(registration, MAX_BIRTH) + MEMBER(task, MAX_TASK)
        + MEMBER(wait_tid, U),
    MAX_CHILD_PRE_EXEC = 1 + MEMBER(exec_entry_ref, MAX_REF) + MEMBER(pre_fd_list, MAX_SLOTS),
    MAX_CHILD_POST_EXEC = 1 + MEMBER(exec_event_ref, MAX_REF) + MEMBER(former_tid, U)
        + MEMBER(image, MAX_FILE) + MEMBER(post_fd_list, MAX_SLOTS),
    MAX_HELPER_STOPPED = 1 + MEMBER(checkpoint_ref, MAX_REF) + MEMBER(registration, MAX_PARKED_TASK),
    MAX_HELPER_GATED = 1 + MEMBER(blocked_fd, U) + MEMBER(handle_ref, MAX_REF)
        + MEMBER(helper, MAX_PARKED_TASK) + MEMBER(observed, MAX_CLOCK) + MEMBER(syscall_nr, I),
    MAX_CLOSE_CALL = 1 + MEMBER(begin_clock, MAX_CLOCK) + MEMBER(begin_ns, U)
        + MEMBER(cut, Q("post_close")) + MEMBER(end_clock, MAX_CLOCK) + MEMBER(end_ns, U)
        + MEMBER(errno, U) + MEMBER(object, Q("events.jsonl")) + MEMBER(op, Q("close")) + MEMBER(rc, I),
    MAX_ORIGINAL = 1 + MEMBER(dev, U) + MEMBER(dir_dev, U) + MEMBER(dir_ino, U) + MEMBER(ino, U)
        + MEMBER(length, U) + MEMBER(mnt_id, U) + MEMBER(offset, 1)
        + MEMBER(path, Q("run/holder/events.jsonl")) + MEMBER(ref, MAX_REF) + MEMBER(sha256, DIGEST)
        + MEMBER(writer, WRITER),
    PARKED_FIXED = 1 + MEMBER(barrier, 2) + MEMBER(clock, MAX_CLOCK)
        + MEMBER(domain, Q("b4.d3a.fixture.v3"))
        + MEMBER(enum_call, (1+MEMBER(enumerators,MAX_ENUM_INTERVALS))) + MEMBER(kind, Q("parked"))
        + MEMBER(schema_version, 1) + MEMBER(self_inventory, MAX_SLOTS),
    MAX_PARKED_NO_DELIVERY = PARKED_WITH("helper_gated", MAX_HELPER_GATED),
    MAX_PARKED_DELIVERY = PARKED_FIXED + sizeof("writer_close")
        + MEMBER(close_call, MAX_CLOSE_CALL) + MEMBER(original, MAX_ORIGINAL),

    MAX_STARTUP_IDENTITY = 1 + MEMBER(birth_pid, U) + MEMBER(first_pid, U) + MEMBER(first_ppid, U)
        + MEMBER(last_pid, U) + MEMBER(last_ppid, U) + MEMBER(last_ticks, U) + MEMBER(uid, U),
    MAX_SIGNAL_DISPOSITION = 1 + MEMBER(handler, U) + MEMBER(no_cldwait, U),
    MAX_SOURCE_LINE = Q("holder.c:9999")
};
#define KNOWN_WIDTH(key, width) (1 + MEMBER(field, Q(key)) + MEMBER(value, (width)))
#define BOOT_KNOWN(object) (3 + KNOWN_WIDTH("object", Q(object)) + KNOWN_WIDTH("source_line", MAX_SOURCE_LINE))
#define BOOT_FRAME(pair, known, op, pred, rc) (BOOT_FIXED + 2 * (pair) + (known) + Q(op) + Q(pred) + (rc))
enum {
    /* The refusal has two comparison values. Remaining variable widths are
     * supplied together for each reachable case, never mixed across cases. */
    BOOT_DATA_FIXED = 1 + MEMBER(actual, 0) + MEMBER(class, Q("F1")) + MEMBER(cut, Q("bootstrap"))
        + MEMBER(errno, 4) + MEMBER(expected, 0) + MEMBER(known_fields, 0) + MEMBER(last_cursor, 1)
        + MEMBER(last_good, 4) + MEMBER(native_rc, 0) + MEMBER(operation, 0) + MEMBER(predicate, 0)
        + MEMBER(source, Q("build_input")) + MEMBER(unknown_from_ns, 4) + MEMBER(unknown_through_ns, 4),
    BOOT_OBJECT = 1 + MEMBER(data, BOOT_DATA_FIXED) + MEMBER(domain, Q("b4.d3a.fixture.v3"))
        + MEMBER(kind, Q("violation")) + MEMBER(schema_version, 1),
    BOOT_FIXED = BOOT_OBJECT + 1,
    MAX_BOOT_KNOWN = BOOT_KNOWN("manifest.json") + 1 + KNOWN_WIDTH("contradicted_when", Q("!=")),
    MAX_BOOTSTRAP_VIOLATION = BOOT_FRAME(MAX_STAT, BOOT_KNOWN("launcher"), "compare", "stat", 4)
};
_Static_assert(BOOT_FRAME(MAX_STARTUP_IDENTITY, BOOT_KNOWN("startup"), "compare", "startup_identity", 4)
               <= MAX_BOOTSTRAP_VIOLATION, "bootstrap identity");
_Static_assert(BOOT_FRAME(MAX_SIGNAL_DISPOSITION, BOOT_KNOWN("startup"), "rt_sigaction",
                          "sigchld_disposition", I) <= MAX_BOOTSTRAP_VIOLATION, "bootstrap signal");
_Static_assert(BOOT_FRAME(DIGEST, BOOT_KNOWN("launcher"), "sha256", "image_sha256", 4)
               <= MAX_BOOTSTRAP_VIOLATION, "bootstrap digest");
_Static_assert(BOOT_FRAME(I, MAX_BOOT_KNOWN, "compare", "(v->before.st_mode & S_IFMT)", I)
               <= MAX_BOOTSTRAP_VIOLATION, "bootstrap scalar");
_Static_assert(MAX_STAT <= sizeof(fault.actual_json) && MAX_STAT <= sizeof(fault.expected_json)
               && MAX_STARTUP_IDENTITY <= MAX_STAT && MAX_SIGNAL_DISPOSITION <= MAX_STAT
               && DIGEST <= MAX_STAT, "bootstrap typed comparisons");

static char cut_operands[MAX_HELPER_GATED];
#define CHECK_CUT(cut, width) \
    _Static_assert((width) <= sizeof(cut_operands) && PARKED_WITH(cut, width) <= MAX_PARKED_NO_DELIVERY, cut)
CHECK_CUT("pre_close", MAX_PRE_CLOSE);
CHECK_CUT("pre_reader_create", MAX_PRE_READER_CREATE);
CHECK_CUT("reader_spawned", MAX_READER_SPAWNED);
CHECK_CUT("awaiting_checkpoint", MAX_AWAITING_CHECKPOINT);
CHECK_CUT("pre_gate_permit", MAX_GATE_REFS);
CHECK_CUT("awaiting_ack", MAX_GATE_REFS);
CHECK_CUT("held_entry", MAX_HOLDER_HELD_ENTRY);
CHECK_CUT("pre_release", MAX_HOLDER_PRE_RELEASE);
CHECK_CUT("pre_release", MAX_READER_PRE_RELEASE);
CHECK_CUT("held_entry", MAX_READER_HELD_ENTRY);
CHECK_CUT("helper_pre_clone", MAX_HELPER_PRE_CLONE);
CHECK_CUT("child_initial_stop", MAX_CHILD_INITIAL_STOP);
CHECK_CUT("child_pre_exec", MAX_CHILD_PRE_EXEC);
CHECK_CUT("child_post_exec", MAX_CHILD_POST_EXEC);
CHECK_CUT("helper_stopped", MAX_HELPER_STOPPED);
CHECK_CUT("helper_gated", MAX_HELPER_GATED);
/* The longest empty entrance is pre_helper_create. */
_Static_assert(PARKED_FIXED + sizeof("pre_helper_create") <= MAX_PARKED_NO_DELIVERY, "empty park");

static void slots_json(struct bytes *b, const struct inventory *v)
{
    LIT(b,"[");
    for (size_t i = 0; i < v->sampled; ++i) {
        if (i) { LIT(b,","); }
        slot_json(b,&v->slots[i]);
    }
    LIT(b,"]");
}

int custody_inventory(int proc, const struct birth *birth, const char *role, bool self,
                      const struct original_owner *originals, size_t count,
                      const struct inventory *expected, struct custody_cut *cut)
{
    if (OUTSIDE("F1",count,>,5) ||
            take_clock(&cut->enumeration.begin))
        return -1;
    int rc = proc_stat(proc,&cut->before);
    if (!rc && (OUTSIDE("F1",cut->before.pid,!=,birth->pid) ||
            OUTSIDE("F1",cut->before.ticks,!=,birth->ticks)))
        rc = invalid(ESTALE);
    if (!rc)
        rc = inventory_slots(proc,self,&cut->inventory);
    if (!rc)
        rc = proc_stat(proc,&cut->after);
    int observed = end_call(&cut->enumeration,rc ? -errno : 0);
    if (observed)
        return -1;
    if (OUTSIDE("F1",cut->after.pid,!=,birth->pid) ||
            OUTSIDE("F1",cut->after.ticks,!=,birth->ticks) ||
            OUTSIDE("F1",cut->after.state,!=,cut->before.state) ||
            OUTSIDE("F1",cut->after.ppid,!=,cut->before.ppid))
        return invalid(ESTALE);
    char list[MAX_SLOTS]; /* v7:114. Private scratch preserves the pending held row. */
    _Static_assert(MAX_SLOTS <= sizeof(list), "complete_slot_list");
    struct bytes b = {.p=list,.cap=sizeof(list)};
    slots_json(&b,&cut->inventory);
    if (b.error) {
        MISSING("complete_slot_list","encode_inventory",b.error);
        fault.have_encoding = true;
        fault.capacity = b.cap;
        fault.used = b.used;
        fault.requested = b.requested;
        return -1;
    }
    struct sha256 hash = hash_start();
    hash_add(&hash,(unsigned char *)b.p,b.used);
    hash_end(hash,cut->list_digest);
    for (size_t j = 0; j < count; ++j) {
        cut->writes[j] = 0;
        const struct original_owner *o = &originals[j];
        for (size_t i = 0; i < cut->inventory.count; ++i) {
            const struct slot *s = &cut->inventory.slots[i];
            if (s->target.st_dev != o->pin.dev || s->target.st_ino != o->pin.ino ||
                s->mount != o->pin.mount || (s->flags & O_ACCMODE) == O_RDONLY)
                continue;
            ++cut->writes[j];
            if (OUTSIDE("F1",same_string(o->role,role),!=,1) ||
            OUTSIDE("F1",o->open,!=,1) ||
            OUTSIDE("F1",o->number,!=,s->number))
                return invalid(EPROTO);
        }
        if (CONTRADICTS("F1","writable_slot_count",cut->writes[j],!=,(uint64_t)(o->open && same_string(o->role,role))))
            return invalid(EPROTO);
    }
    /* v7:114,129,139. At entrance the driver compares the frozen slot table. */
    if (!expected)
        return 0;
    if (OUTSIDE("F1",expected->count,!=,cut->inventory.count))
        return invalid(EPROTO);
    for (size_t i = 0; i < expected->count; ++i)
        if (differs_slot(&expected->slots[i],&cut->inventory.slots[i],SOURCE_SITE))
            return invalid(ESTALE);
    return 0;
}

/* v7:115,131. The departing writer returns only the final Original and
 * the measured close Call. Post-close inventory, departure and terminal
 * references belong to the driver, which observes them after this call. */
struct close_delivery {
    struct ref final;
    struct original_pin pin;
    struct slot closed_slot;
    struct interval close_call;
};

/* v7:115,129-131. Close and release are distinct native outcomes. */
static int park_at_cut(const char *, const struct inventory *, const struct close_delivery *);

static struct bytes *entrance_fields(void);

int close_original(struct journal *j, const struct custody_cut *pre, struct close_delivery *out)
{
    if (j->poisoned ||
            j->fd < 0 ||
            !j->tip.seq)
        return invalid(EBADF);
    const struct inventory *v = &pre->inventory;
    const struct slot *slot = NULL;
    for (size_t i = 0; i < v->sampled; ++i)
        if (v->slots[i].number == j->fd)
            slot = &v->slots[i];
    if (CONTRADICTS("F1","writer_slot_present",slot != NULL,!=,true) ||
            OUTSIDE("F1",(slot->flags & O_ACCMODE),==,O_RDONLY) ||
            OUTSIDE("F1",slot->target.st_dev,!=,j->pin.dev) ||
            OUTSIDE("F1",slot->target.st_ino,!=,j->pin.ino) ||
            OUTSIDE("F1",slot->mount,!=,j->pin.mount))
        return invalid(ESTALE);
    struct stat st;
    if (fd_stat(j->fd,&st))
        return -1;
    uint64_t mount;
    if (local_mount(j->fd,&mount))
        return -1;
    if (OUTSIDE("F1",st.st_dev,!=,j->pin.dev) ||
            OUTSIDE("F1",st.st_ino,!=,j->pin.ino) ||
            OUTSIDE("F1",mount,!=,j->pin.mount) ||
            OUTSIDE("F1",st.st_size,<,0) ||
            OUTSIDE("F1",(uint64_t)st.st_size,!=,j->tip.prefix.length))
        return invalid(ESTALE);
    j->pre_close = j->tip;
    out->final = j->pre_close;
    out->pin = j->pin;
    out->closed_slot = *slot;
    /* design choice: v7:129-133. Name the entrance operand pre_inventory_ref as in post_close. */
    struct bytes *fields = entrance_fields();
    LIT(fields,"{\"pre_inventory_ref\":"); ref_json(fields,&out->final); LIT(fields,"}");
    if (park_at_cut("pre_close",v,NULL))
        return -1;
    if (take_clock(&out->close_call.begin))
        return -1;
    long rc = K1(close,j->fd);
    j->fd = -1;
    j->poisoned = true;
    int close_status = end_call(&out->close_call,rc);
    int close_error = errno;
    /* v7:115,129-131. Even a returned close error is evidence. Never
     * retry the close or synthesize a completion time after a clock loss. */
    if (!out->close_call.timed || park_at_cut("writer_close",NULL,out))
        return -1;
    return close_status ? invalid(close_error) : 0;
}

void close_delivery_json(struct bytes *b, const struct close_delivery *v)
{
    LIT(b,"{\"close_call\":"); call_json(b,&v->close_call,"close","events.jsonl","post_close");
    LIT(b,",\"original\":"); original_json(b,&v->pin,&v->final);
    LIT(b,"}");
}

/* v7:35-39,126-127,168-188. A teardown never creates another arm or
 * releases a stopped syscall. The initiating cutoff survives adoption. */
struct cleanup {
    uint64_t began, until;
    const char *origin;
    struct ref handoff, checked_disarm, predicate_prefix;
    struct comparison_fault peer_fault;
    bool peer_disarm_checked;
    int peer_disarm_error;
    bool disarmed;
    struct ref disarm;
};

int disarm_stream(struct cleanup *c, struct enrolled_stream *s, const struct ref *cause,
                  const struct clock_sample *trigger, uint64_t inherited)
{
    if (c->disarmed)
        return invalid(EALREADY);
    c->disarmed = true;
    c->until = inherited;
    c->began = inherited-UINT64_C(2000000000);
    struct bytes b = payload_buffer();
    LIT(&b,"{\"cause_ref\":"); ref_json(&b,cause);
    LIT(&b,",\"cleanup_deadline_ns\":"); u64_json(&b,c->until);
    LIT(&b,",\"start_ns\":"); u64_json(&b,c->began); LIT(&b,"}");
    struct clock_sample end;
    bool sampled = !take_clock(&end);
    if (!sampled && !trigger->seq) return -1;
    struct interval append = {0};
    return emit_enrolled(s,"disarm",&b,trigger,sampled ? &end : trigger,false,false,&c->disarm,&append);
}

/* Caller supplies the source's last proved prefix and actual typed
 * operands. Missing suffix bounds are never interpreted as zero events. */
struct refusal {
    const char *class_id, *predicate, *operation, *source, *cut;
    struct view known, expected, actual;
    const struct ref *last_good;
    const struct origin *wait_origin;
    uint64_t last_cursor, unknown_from, unknown_through;
    bool known_interval, open_interval, returned;
    long rc;
    int error;
};

static void value_or_null(struct bytes *b, struct view value)
{
    if (value.p) { put(b,value.p,value.n); } else { LIT(b,"null"); }
}

static void refusal_data(struct bytes *b, const struct refusal *f)
{
    LIT(b,"{\"actual\":"); value_or_null(b,f->actual);
    LIT(b,",\"class\":"); quoted(b,f->class_id);
    LIT(b,",\"cut\":"); quoted(b,f->cut);
    LIT(b,",\"errno\":");
    if (f->returned && f->error) { u64_json(b,f->error); } else { LIT(b,"null"); }
    LIT(b,",\"expected\":"); value_or_null(b,f->expected);
    LIT(b,",\"known_fields\":");
    if (f->known.p) { put(b,f->known.p,f->known.n); } else { LIT(b,"[]"); }
    LIT(b,",\"last_cursor\":"); u64_json(b,f->last_cursor);
    LIT(b,",\"last_good\":"); if (f->last_good) { ref_json(b,f->last_good); } else { LIT(b,"null"); }
    LIT(b,",\"native_rc\":");
    if (f->returned) { i64_json(b,f->rc); } else { LIT(b,"null"); }
    LIT(b,",\"operation\":"); quoted(b,f->operation);
    LIT(b,",\"predicate\":"); quoted(b,f->predicate);
    LIT(b,",\"source\":"); quoted(b,f->source);
    LIT(b,",\"unknown_from_ns\":");
    if (f->known_interval) { u64_json(b,f->unknown_from); } else { LIT(b,"null"); }
    LIT(b,",\"unknown_through_ns\":");
    if (f->known_interval && !f->open_interval && f->unknown_through >= f->unknown_from) { u64_json(b,f->unknown_through); } else { LIT(b,"null"); }
    LIT(b,"}");
}

int refusal_record(struct enrolled_stream *s, bool violation, const struct refusal *f,
                   const struct clock_sample *trigger, struct ref *ref)
{
    struct clock_sample end;
    bool sampled = !take_clock(&end);
    if (!sampled && !trigger->seq) return -1;
    if (violation && (!f->actual.p || !f->expected.p))
        return MISSING("comparison_operands","append_violation",ENODATA);
    struct bytes b = payload_buffer();
    refusal_data(&b,f);
    struct interval append = {0};
    if (f->wait_origin)
        return append_original(s->journal,violation ? "violation" : "missing",
                               f->wait_origin,&b,&append,ref);
    return emit_enrolled(s,violation ? "violation" : "missing",&b,trigger,sampled ? &end : trigger,false,false,ref,&append);
}

/* v7:26,28,98,100. Clean exec specifies no environment. Extract the
 * kernel-provided clock tick rate used by sysconf(_SC_CLK_TCK) from
 * AT_CLKTCK (linux/auxvec.h:26) without inspecting environment strings. */
#include <linux/auxvec.h>
struct startup {
    pid_t pid, parent;
    uint64_t ticks_per_second;
    struct clock_sample clock;
    struct proc_stat first, last;
    struct birth birth;
    struct stat exe;
    char boot[37];
    ino_t pidns, mntns;
    struct inventory slots;
    struct interval signal_call, set_subreaper, get_subreaper;
    int subreaper;
};

/* amd64 rt_sigaction layout: asm/signal.h:91-98, signal mask is one kernel word. */
struct sigaction_amd64 {
    unsigned long handler, flags, restorer, mask;
};

enum { BR_IN = 10, BR_OUT = 11, READER_BR_IN = 12, READER_BR_OUT = 13 };

static int bootstrap_violation(const char *, const char *, bool, long);

/* One pre-writer frame carries both sides of every sampled projection. */
static int startup_conflict(const char *predicate, const char *site, const char *op,
                            bool returned, long rc, const char *const names[],
                            const uint64_t expected[], const uint64_t actual[], size_t count)
{
    for (size_t i=0; i<count; ++i) {
        if (expected[i] == actual[i])
            continue;
        wrong_value("F1",predicate,site,expected[i],actual[i]);
        struct bytes e = {.p=fault.expected_json,.cap=sizeof(fault.expected_json)};
        struct bytes a = {.p=fault.actual_json,.cap=sizeof(fault.actual_json)};
        LIT(&e,"{"); LIT(&a,"{");
        for (size_t k=0; k<count; ++k) {
            if (k) { LIT(&e,","); LIT(&a,","); }
            quoted(&e,names[k]); LIT(&e,":"); u64_json(&e,expected[k]);
            quoted(&a,names[k]); LIT(&a,":"); u64_json(&a,actual[k]);
        }
        LIT(&e,"}"); LIT(&a,"}");
        fault.expected_bytes=e.used;
        fault.actual_bytes=a.used;
        /* Startup can refuse before the normal inherited-slot census. */
        struct stat out;
        long flags = K2(fcntl,BR_OUT,F_GETFL);
        if (fd_stat(BR_OUT,&out) || !S_ISFIFO(out.st_mode) || flags < 0 ||
            (flags & (O_ACCMODE | O_NONBLOCK)) != O_WRONLY)
            return -1;
        return bootstrap_violation("startup",op,returned,rc);
    }
    return 0;
}

static int start_principal(int argc, char **argv, const char *name, struct startup *s)
{
    if (argc != 1 || !same_string(argv[0],name) || argv[1] != NULL || argv[2] != NULL)
        return invalid(EINVAL);
    const unsigned long *aux = (const void *)(argv+3);
    for (; aux[0] != AT_NULL; aux += 2)
        if (aux[0] == AT_CLKTCK)
            s->ticks_per_second = aux[1];
    if (!s->ticks_per_second || take_clock(&s->clock))
        return -1;
    char boot[38];
    int boot_length = read_text(AT_FDCWD,"/proc/sys/kernel/random/boot_id",boot,sizeof(boot));
    if (boot_length != 37 || boot[36] != '\n')
        return invalid(ENODATA);
    for (size_t i = 0; i < 36; ++i) {
        bool dash = i == 8 || i == 13 || i == 18 || i == 23;
        char c = boot[i];
        if (dash ? c != '-' : !((c >= '0' && c <= '9') || (c >= 'a' && c <= 'f')))
            return invalid(EBADMSG);
        s->boot[i] = c;
    }
    s->boot[36] = 0;
    s->pid = (pid_t)K0(getpid);
    s->parent = (pid_t)K0(getppid);
    if (s->pid <= 0 || s->parent <= 0)
        return invalid(ESRCH);
    struct sigaction_amd64 disposition = {0};
    if (take_clock(&s->signal_call.begin) ||
        end_call(&s->signal_call,K4(rt_sigaction,SIGCHLD,0,&disposition,sizeof(disposition.mask))))
        return -1;
    if (startup_conflict("sigchld_disposition",SOURCE_SITE,"rt_sigaction",true,s->signal_call.rc,
            (const char *[]){"handler","no_cldwait"},(uint64_t[]){(unsigned long)SIG_DFL,0},
            (uint64_t[]){disposition.handler, disposition.flags & SA_NOCLDWAIT},2))
        return -1;
    int proc = open_task_dir(s->pid,&s->slots.enumerators[0]);
    if (proc < 0)
        return -1;
    char buf[PROC_CAP];
    struct stat ns;
    int rc = proc_stat(proc,&s->first);
    if (!rc && (read_text(proc,"status",buf,sizeof(buf)) < 0 || field(buf,"Pid:",10,&s->birth.pid) ||
        field(buf,"Uid:",10,&s->birth.uid) || field(buf,"Gid:",10,&s->birth.gid) || stat_at(proc,"ns/pid",&ns)))
        rc = -1;
    if (!rc) {
        s->pidns = ns.st_ino;
        rc = stat_at(proc,"ns/mnt",&ns);
    }
    if (!rc) {
        s->mntns = ns.st_ino;
        rc = stat_at(proc,"exe",&s->exe);
    }
    if (!rc) {
        int fd = fd_open(proc,"exe",O_RDONLY|O_CLOEXEC);
        if (fd < 0) {
            rc = -1;
        } else {
            struct file_view image;
            rc = hash_file(fd,&image,s->exe.st_size);
            if (!rc && !same_stat(&s->exe,&image.before))
                rc = invalid(ESTALE);
            if (!rc)
                __builtin_memcpy(s->birth.digest,image.sha256,65);
            long closed = K1(close,fd);
            if (!rc)
                rc = result(closed);
        }
    }
    if (!rc && (inventory_slots(proc,true,&s->slots) || proc_stat(proc,&s->last)))
        rc = -1;
    int closed = close_enum_dir(proc,&s->slots.enumerators[0]);
    if (rc || closed)
        return -1;
    s->birth.ticks = s->first.ticks;
    return startup_conflict("startup_identity",SOURCE_SITE,"compare",false,0,
            (const char *[]){"birth_pid","first_pid","first_ppid","last_pid","last_ppid","last_ticks","uid"},
            (uint64_t[]){s->first.pid,s->pid,s->parent,s->first.pid,s->first.ppid,s->first.ticks,1000},
            (uint64_t[]){s->birth.pid,s->first.pid,s->first.ppid,s->last.pid,s->last.ppid,s->last.ticks,s->birth.uid},7);
}

static void registration_data(struct bytes *b, const struct registration *r, const struct ref *other)
{
    LIT(b,"{\"challenge\":"); quoted(b,r->challenge);
    LIT(b,",\"edge\":\"fixture.close\",\"fd\":"); fd_json(b,&r->generation,&r->slot);
    LIT(b,",\"holder\":"); birth_json(b,&r->binding.holder);
    if (other) { LIT(b,",\"other_registration\":"); ref_json(b,other); }
    LIT(b,",\"phase\":\"entry\",\"reader\":"); birth_json(b,&r->binding.reader);
    LIT(b,",\"subject\":"); birth_json(b,&r->binding.subject);
    LIT(b,",\"tid\":"); u64_json(b,r->tid); LIT(b,"}");
}

static int enroll_one_close(struct peer_exchange *x, bool holder, const struct ref *other)
{
    struct registration *r = &x->registration;
    if (ABSENT(r->generation.seq,"open_generation") || OUTSIDE("F2",r->tid,!=,r->binding.subject.pid) ||
        OUTSIDE("F2",r->tid,==,0) || OUTSIDE("F3",r->slot.number,<,0) || OUTSIDE("F4",r->registration.seq,!=,0) ||
        OUTSIDE("F4",x->spent,!=,0) || ABSENT(!x->veto,"live_peer") || OUTSIDE("F4",(other != NULL),==,holder))
        return invalid(EINVAL);
    struct clock_sample begin, end;
    if (take_clock(&begin))
        return -1;
    if (holder) {
        unsigned char nonce[32];
        long n = result(K3(getrandom,nonce,sizeof(nonce),GRND_NONBLOCK));
        if (n != sizeof(nonce))
            return n < 0 ? -1 : SHORT("challenge_bytes","getrandom",n);
        static const char digits[] = "0123456789abcdef";
        for (size_t i = 0; i < sizeof(nonce); ++i) {
            r->challenge[2*i] = digits[nonce[i] >> 4];
            r->challenge[2*i+1] = digits[nonce[i] & 15];
        }
        r->challenge[64] = 0;
    } else {
        struct readback check = {0};
        if (OUTSIDE("F4",str_length(other->writer),!=,6) || differs_bytes(other->writer,"holder",6,SOURCE_SITE) ||
            resolve_original(x->peer_dir,&x->peer_pin,other,&r->binding,"registration",&check,&peer_record) ||
            digest_field(peer_record.data,"challenge",r->challenge))
            return -1;
        struct bytes expected = payload_buffer();
        registration_data(&expected,r,NULL);
        if (expected.error ||
            OUTSIDE("F4",expected.used,!=,peer_record.data.n) ||
            differs_bytes(peer_record.data.p,expected.p,expected.used,SOURCE_SITE))
            return invalid(EBADMSG);
    }
    if (take_clock(&end))
        return -1;
    struct bytes b = payload_buffer();
    registration_data(&b,r,other);
    struct interval append = {0};
    struct ref local;
    if (emit_enrolled(&x->stream,"registration",&b,&begin,&end,false,false,&local,&append))
        return -1;
    r->registration = holder ? local : *other;
    if (!holder)
        x->transfer_reader_registration = local;
    return 0;
}

int enroll_close(struct peer_exchange *x, bool holder, const struct ref *other)
{
    int rc = enroll_one_close(x,holder,other);
    if (rc)
        x->veto = true;
    return rc;
}

#ifndef D3A_READER
int establish_subreaper(struct startup *s)
{
    if (take_clock(&s->set_subreaper.begin) ||
        end_call(&s->set_subreaper,K5(prctl,PR_SET_CHILD_SUBREAPER,1,0,0,0)) ||
        take_clock(&s->get_subreaper.begin) ||
        end_call(&s->get_subreaper,K5(prctl,PR_GET_CHILD_SUBREAPER,&s->subreaper,0,0,0)))
        return -1;
    return OUTSIDE("F1",s->subreaper,!=,1) ? invalid(EPROTO) : 0;
}
#endif

/* design choice: v7:11,26,45,129; inherited fd 6 is the read-only pinned
 * journal root in both principals. Never obtain evidence paths from argv.
 * The reader inherits the launcher's gate/image slots 3,4 and launcher 5.
 */
enum { GATE_READ = 3, SUBJECT_IMAGE = 4, LAUNCHER_IMAGE = 5, JOURNAL_ROOT = 6 };

/* design choice: v7:26-27,129-131. Both principals use 10/11.
 * The holder receives the reader's dedicated pair at 12/13.
 * Slot 9 is reserved for the driver's separate final custody object. */
static int bootstrap_barriers(const struct startup *self, bool reader)
{
    /* v7:26-27,96,129. Each inherited end must be a distinct blocking
     * pipe with its exec flag clear on arrival. Preset CLOEXEC for children. */
    const int ends[] = {BR_IN,BR_OUT,READER_BR_IN,READER_BR_OUT};
    const struct slot *found[4] = {0};
    size_t count = reader ? 2 : 4;
    for (size_t i = 0; i < count; ++i) {
        for (size_t j = 0; j < self->slots.sampled; ++j)
            if (self->slots.slots[j].number == ends[i])
                found[i] = &self->slots.slots[j];
        const struct slot *slot = found[i];
        if (!slot || !S_ISFIFO(slot->target.st_mode) || slot->cloexec ||
            (slot->flags & (O_ACCMODE | O_NONBLOCK)) != ((i & 1) ? O_WRONLY : O_RDONLY))
            return invalid(EPROTO);
        for (size_t j = 0; j < i; ++j)
            if (slot->target.st_dev == found[j]->target.st_dev && slot->target.st_ino == found[j]->target.st_ino)
                return invalid(EPROTO);
        if (result(K3(fcntl,ends[i],F_SETFD,FD_CLOEXEC)) < 0)
            return -1;
    }
    return 0;
}

/* v7:89,91,115,129-131. Transport spelling is the round-four ruling.
 * The original's retained prefix and native call supply every value. */
static void parked_close_json(struct bytes *b, const struct close_delivery *d) /* v7:115,131 */
{ /* v7:115,131 */
    LIT(b,",\"close_call\":"); call_json(b,&d->close_call,"close","events.jsonl","post_close"); /* v7:115,131 */
} /* v7:115,131 */

static void parked_original_json(struct bytes *b, const struct close_delivery *d) /* v7:91,115,131 */
{ /* v7:91,115,131 */
    LIT(b,",\"original\":"); original_json(b,&d->pin,&d->final); /* v7:91,115,131 */
} /* v7:91,115,131 */

/* v7:98-104,129. Keep frame operands separate from journal serialization.
 * All parks take a fresh self-inventory; pre-sampled entrances pass theirs. */
static const struct startup *principal_self;
static const char *last_cut;
static struct interval barrier_io;
static bool barrier_read;
static unsigned char barrier_byte;
static int creation_inventory(const struct startup *, const char *, const struct original_owner *,
                              size_t, struct custody_cut *);
/* v7:28,144,168,180. Reader loss must wake an empty-gate holder
 * even when the driver has not released its barrier pipe. */
static int park_peer = -1;
static uint64_t park_until;
static int await_release(void) /* v7:129,168,180 */
{ /* v7:129,168,180 */
    if (park_peer < 0 && !park_until) /* v7:129,168,180 */
        return 0; /* v7:129,168,180 */
    struct pollfd fds[] = {{.fd=BR_IN,.events=POLLIN},{.fd=park_peer,.events=POLLIN}}; /* v7:129,168,180 */
    for (;;) { /* v7:129,168,180 */
        struct timespec timeout, *limit = NULL; /* v7:129,168,180 */
        if (park_until) { /* v7:129,168,180 */
            uint64_t now; /* v7:129,168,180 */
            if (clock_word(CLOCK_MONOTONIC,&now))
                return -1;
            if (now >= park_until)
                return EXPIRED(__func__,now,park_until); /* v7:129,168,180 */
            uint64_t left = park_until-now; /* v7:129,168,180 */
            timeout = (struct timespec){.tv_sec=left/1000000000,.tv_nsec=left%1000000000}; /* v7:129,168,180 */
            limit = &timeout; /* v7:129,168,180 */
        } /* v7:129,168,180 */
        int rc = result(K5(ppoll,fds,2,limit,NULL,0)); /* v7:129,168,180 */
        if (rc < 0 && errno == EINTR) {
            last_native_failure = (struct native_failure){0};
            continue;
        }
        if (rc < 0) /* v7:129,168,180 */
            return -1; /* v7:129,168,180 */
        if (fds[1].revents) {
            channel_loss = true;
            loss_operation = "ppoll";
            struct clock_sample seen;
            if (!take_clock(&seen)) loss_detection = seen;
            return unavailable_at("peer_liveness","ppoll",SOURCE_SITE,EPIPE,true,rc,0);
        }
        if (fds[0].revents) /* v7:129,168,180 */
            return 0; /* v7:129,168,180 */
        if (!rc) /* v7:129,168,180 */
            return unavailable_at("barrier_release","ppoll",SOURCE_SITE,ETIMEDOUT,true,rc,0); /* v7:129,168,180 */
    } /* v7:129,168,180 */
} /* v7:129,168,180 */

static struct bytes cut_fields;

static struct bytes *entrance_fields(void) /* v7:129 */
{ /* v7:129 */
    cut_fields = (struct bytes){.p=cut_operands,.cap=sizeof(cut_operands)}; /* v7:129 */
    return &cut_fields; /* v7:129 */
} /* v7:129 */

/* Freeze the failing builder or the single write result at its producing
 * boundary. A pre-writer violation remains the primary comparison. */
static int barrier_failure(const char *name, const char *predicate, const char *site,
                           const struct bytes *b, bool writing, long rc)
{
    int error = writing ? (rc < 0 ? (int)-rc : 0) : b->error;
    struct comparison_fault problem = {
        .predicate=predicate, .site=site, .op=writing ? "write" : "encode_park",
        .barrier=name, .barrier_errno=error, .have_encoding=true, .capacity=b->cap,
        .used=b->used, .requested=writing ? b->used : b->requested,
        .returned=writing, .native_rc=rc < 0 ? -1 : rc, .native_errno=writing ? error : 0
    };
    if (fault.class_id) {
        if (!independent_fault.present) {
            independent_fault.problem = problem;
            independent_fault.native = writing && rc < 0 ? last_native_failure : (struct native_failure){0};
            independent_fault.error = error ? error : ENODATA;
            independent_fault.present = true;
        }
    } else {
        fault = problem;
    }
    errno = error ? error : ENODATA;
    return -1;
}

static int write_barrier_frame(const char *name, const struct bytes *b)
{
    struct sigaction_amd64 ignore = {.handler=(unsigned long)SIG_IGN}, previous;
    if (result(K4(rt_sigaction,SIGPIPE,&ignore,&previous,sizeof(ignore.mask))) < 0)
        return -1;
    long wrote = K3(write,BR_OUT,b->p,b->used);
    bool failed = wrote != (long)b->used;
    if (failed) {
        const char *predicate = wrote == -EPIPE ? "parked_frame_torn" : "complete_parked_frame";
        barrier_failure(name,predicate,SOURCE_SITE,b,true,wrote);
    }
    long restored = K4(rt_sigaction,SIGPIPE,&previous,0,sizeof(ignore.mask));
    return failed ? -1 : (int)result(restored);
}

/* A-1. One write per entrance. Refuse a short count as B2. The sole
 * reader assembles through LF under the cutoff before releasing the writer. */
static int park_at_cut(const char *name, const struct inventory *inventory,
                       const struct close_delivery *delivery)
{
    last_cut = name; /* v7:33-36,62,129. Stage the native entrance and release. */
    barrier_read = false;
    if (cut_fields.error)
        return barrier_failure(name,"parked_operands",SOURCE_SITE,&cut_fields,false,0);
    struct clock_sample entrance;
    if (take_clock(&entrance))
        return -1;
    struct custody_cut fresh = {0};
    if (!inventory) {
        if (!principal_self || creation_inventory(principal_self,
#ifdef D3A_READER
            "reader",
#else
            "holder",
#endif
            NULL,0,&fresh))
            return -1;
        inventory = &fresh.inventory;
    }
    char line[PARKED_FRAME_CAP];
    _Static_assert(MAX_PARKED_NO_DELIVERY < sizeof(line), "parked without delivery including LF");
    _Static_assert(MAX_PARKED_DELIVERY < sizeof(line), "parked with delivery including LF");
    struct bytes b = {.p=line,.cap=sizeof(line)};
    LIT(&b,"{\"barrier\":"); quoted(&b,name);
    LIT(&b,",\"clock\":"); clock_json(&b,&entrance);
    if (delivery)
        parked_close_json(&b,delivery);
    LIT(&b,",\"domain\":\"b4.d3a.fixture.v3\",\"enum_call\":{\"enumerators\":");
    enumerators_json(&b,inventory);
    LIT(&b,"},\"kind\":\"parked\"");
    if (cut_fields.used) {
        LIT(&b,",\"operands\":"); put(&b,cut_fields.p,cut_fields.used);
        cut_fields.used = 0;
    }
    if (delivery)
        parked_original_json(&b,delivery);
    LIT(&b,",\"schema_version\":1");
    if (inventory) {
        LIT(&b,",\"self_inventory\":"); slots_json(&b,inventory);
    }
    LIT(&b,"}\n");
    if (b.error)
        return barrier_failure(name,"complete_parked_frame",SOURCE_SITE,&b,false,0);
    if (write_barrier_frame(name,&b))
        return -1;
    if (await_release())
        return -1;
    barrier_io = (struct interval){0};
    if (take_clock(&barrier_io.begin))
        return -1;
    barrier_read = true;
    long n = K3(read,BR_IN,&barrier_byte,1);
    int ended = end_call(&barrier_io,n);
    if (n == 1 && CONTRADICTS("F4","barrier_release_byte",barrier_byte,!=,1))
        return measured_native("read",n);
    if (ended) return -1;
    if (!n) {
        loss_detection = barrier_io.end;
        loss_operation = "barrier_read";
        loss_call = barrier_io;
        return unavailable_at("barrier_release","read",SOURCE_SITE,EPIPE,true,n,0);
    }
    if (OUTSIDE("F4",n,!=,1))
        return measured_native("read",n);
    barrier_read = false;
    return 0;
}

/* v7:26-28,114,129. Scope the entrance inventory to the principal's
 * stable PID/start, including the enumeration descriptors and both pipes. */
static int creation_inventory(const struct startup *self, const char *role,
                              const struct original_owner *owners, size_t count,
                              struct custody_cut *cut)
{
    struct enumerator *e = &cut->inventory.enumerators[0];
    struct clock_sample begin;
    if (take_clock(&begin))
        return -1;
    int proc = open_task_dir(self->pid,e);
    if (proc < 0)
        return -1;
    int rc = custody_inventory(proc,&self->birth,role,true,owners,count,NULL,cut);
    int closed = close_enum_dir(proc,e);
    if (rc || closed)
        return -1;
    cut->enumeration.begin = begin;
    return end_call(&cut->enumeration,0);
}

struct inputs {
    int build;
    struct file_view holder, reader, launcher, subject;
    struct stat root;
    struct slot gate;
};

static char manifest_bytes[ROW_LIMIT];

/* v7:27,35-37,127. These pins precede child creation and the local
 * original. Deliver the observation on the already checked barrier output.
 * Only the driver owns a last-good original prefix at this cut. */
static int bootstrap_violation(const char *object, const char *operation, bool returned, long native_rc)
{
    char raw[PARKED_FRAME_CAP], known[512], actual[128], expected[128];
    _Static_assert(MAX_BOOTSTRAP_VIOLATION < sizeof(raw), "bootstrap violation including LF");
    _Static_assert(MAX_BOOT_KNOWN <= sizeof(known), "bootstrap known_fields");
    _Static_assert(I <= sizeof(actual) && I <= sizeof(expected), "bootstrap scalar comparison");
    struct bytes b = {.p=raw,.cap=sizeof(raw)}, a = {.p=actual,.cap=sizeof(actual)};
    struct bytes e = {.p=expected,.cap=sizeof(expected)};
    struct fields fields;
    fields_start(&fields,known,sizeof(known));
    field_text(&fields,"object",object);
    field_text(&fields,"source_line",fault.site);
    if (fault.relation) field_text(&fields,"contradicted_when",fault.relation);
    LIT(&fields.data,"]");
    if (fields.data.error) {
        barrier_failure("bootstrap","bootstrap_known_fields",SOURCE_SITE,&fields.data,false,0);
        return invalid(ESTALE);
    }
    abi_integer_json(&a,fault.actual);
    abi_integer_json(&e,fault.expected);
    if (a.error || e.error) {
        barrier_failure("bootstrap","bootstrap_comparison",SOURCE_SITE,a.error ? &a : &e,false,0);
        return invalid(ESTALE);
    }
    struct refusal f = {.class_id=fault.class_id,.predicate=fault.predicate,.operation=operation,
        .source="build_input",.cut="bootstrap",.known={known,fields.data.used},
        .actual={actual,a.used},.expected={expected,e.used},.returned=returned,.rc=native_rc};
    if (fault.actual_bytes && fault.expected_bytes) {
        f.actual = (struct view){fault.actual_json,fault.actual_bytes};
        f.expected = (struct view){fault.expected_json,fault.expected_bytes};
    }
    LIT(&b,"{\"data\":"); refusal_data(&b,&f);
    LIT(&b,",\"domain\":\"b4.d3a.fixture.v3\",\"kind\":\"violation\",\"schema_version\":1}\n");
    if (b.error)
        barrier_failure("bootstrap","complete_parked_frame",SOURCE_SITE,&b,false,0);
    else
        write_barrier_frame("bootstrap",&b);
    errno = ESTALE;
    return -1;
}

static int read_manifest(int build, struct view *manifest)
{
    int fd = fd_open(build,"manifest.json",READONLY | O_NONBLOCK);
    if (fd < 0)
        return -1;
    struct stat first, last;
    int rc = fd_stat(fd,&first);
    if (!rc && (OUTSIDE("F1",first.st_mode & S_IFMT,!=,S_IFREG) ||
                OUTSIDE("F1",first.st_uid,!=,1000) || OUTSIDE("F1",first.st_nlink,!=,1) ||
                CONTRADICTS("F1","manifest_mode",first.st_mode & 07777,!=,0600) ||
                OUTSIDE("F1",first.st_size,<,2) || OUTSIDE("F5",first.st_size,>=,ROW_LIMIT)))
        rc = bootstrap_violation("manifest.json","fstat",true,0);
    size_t n = 0;
    while (!rc && n < (size_t)first.st_size) {
        long got = result(K4(pread64,fd,manifest_bytes+n,(size_t)first.st_size-n,n));
        if (got <= 0)
            rc = got < 0 ? -1 : invalid(ENODATA);
        else
            n += (size_t)got;
    }
    if (!rc && (fd_stat(fd,&last) || !same_stat(&first,&last)))
        rc = invalid(ESTALE);
    long closed = K1(close,fd);
    if (rc || result(closed) < 0)
        return -1;
    if (manifest_bytes[n-1] != '\n')
        return invalid(EBADMSG);
    struct input in = {manifest_bytes,manifest_bytes+n-1};
    uint64_t schema;
    if (scan_value(&in,0,manifest) || OUTSIDE("F6",(size_t)(in.end-in.p),!=,0) || uint_field(*manifest,"schema_version",&schema) ||
        schema != 1 || text_field(*manifest,"domain","b4.d3a.fixture.v3") ||
        text_field(*manifest,"stage","prepare") || text_field(*manifest,"decision","COMPLETED"))
        return invalid(EBADMSG);
    return 0;
}

static int confirm_image(struct view images, const char *role, int fd, struct file_view *v)
{
    struct view image, file;
    char digest[65];
    uint64_t bytes;
    if (member(images,role,&image) || member(image,"file",&file) || uint_field(file,"bytes",&bytes) ||
        digest_field(file,"sha256",digest))
        return -1;
    if (hash_file(fd,v,bytes)) {
        if (fault.class_id)
            return bootstrap_violation(role,fault.op,fault.returned,fault.native_rc);
        return -1;
    }
    int rc = 0;
    if (!same_bytes(digest,v->sha256,64)) {
        wrong_value("F1","image_sha256",SOURCE_SITE,0,0);
        struct bytes expected = {.p=fault.expected_json,.cap=sizeof(fault.expected_json)};
        struct bytes actual = {.p=fault.actual_json,.cap=sizeof(fault.actual_json)};
        quoted(&expected,digest);
        quoted(&actual,v->sha256);
        fault.expected_bytes = expected.used;
        fault.actual_bytes = actual.used;
        rc = bootstrap_violation(role,"sha256",false,0);
        if (independent_fault.problem.barrier)
            return rc;
    }
    if (OUTSIDE("F1",v->before.st_uid,!=,1000) || OUTSIDE("F1",v->before.st_nlink,!=,1) ||
        CONTRADICTS("F1","image_mode",v->before.st_mode & 07777,!=,0700))
        rc = bootstrap_violation(role,"fstat",true,0);
    if (rc) return -1;
    struct bytes b = payload_buffer();
    stat_json(&b,&v->before);
    return field_bytes(file,"stat",&b);
}

static int checked_input_dir(int parent, const char *name)
{
    int child = fd_open(parent,name,DIRECTORY);
    if (child < 0)
        return -1;
    struct stat st;
    int rc = fd_stat(child,&st);
    if (!rc && (OUTSIDE("F1",st.st_uid,!=,1000) || OUTSIDE("F1",st.st_mode & 07777,!=,0700)))
        rc = invalid(EPROTO);
    if (rc) {
        K1(close,child);
        return -1;
    }
    return child;
}

static int bootstrap_inputs(const struct startup *self, struct inputs *inputs, bool reader)
{
    long access = result(K3(fcntl,JOURNAL_ROOT,F_GETFL,0));
    /* v7:26-27,129. Check the bootstrap pipes before opening build inputs. */
    if (access < 0 || bootstrap_barriers(self,reader) || fd_stat(JOURNAL_ROOT,&inputs->root))
        return -1;
    if ((access & O_ACCMODE) != O_RDONLY || !S_ISDIR(inputs->root.st_mode) ||
        inputs->root.st_uid != 1000 || (inputs->root.st_mode & 07777) != 0700)
        return invalid(EPROTO);
    inputs->build = checked_input_dir(JOURNAL_ROOT,"build");
    if (inputs->build < 0)
        return -1;
    struct view manifest, images;
    if (read_manifest(inputs->build,&manifest) || member(manifest,"images",&images))
        return -1;
    const char *name = reader ? "reader" : "holder";
    struct file_view *image = reader ? &inputs->reader : &inputs->holder;
    int fd = fd_open(inputs->build,name,READONLY);
    if (fd < 0)
        return -1;
    int rc = confirm_image(images,name,fd,image);
    long closed = K1(close,fd);
    if (rc || result(closed) < 0)
        return -1;
    if (!same_stat(&self->exe,&image->after) || !same_bytes(self->birth.digest,image->sha256,64))
        return invalid(ESTALE);
    if (reader) {
        if (confirm_image(images,"subject",SUBJECT_IMAGE,&inputs->subject) ||
            confirm_image(images,"launcher",LAUNCHER_IMAGE,&inputs->launcher))
            return -1;
        const struct slot *gate = NULL;
        for (size_t i = 0; i < self->slots.sampled; ++i)
            if (self->slots.slots[i].number == GATE_READ)
                gate = &self->slots.slots[i];
        if (!gate || !S_ISFIFO(gate->target.st_mode) ||
            (gate->flags & (O_ACCMODE|O_NONBLOCK)) != O_RDONLY || gate->cloexec)
            return invalid(EPROTO);
        inputs->gate = *gate;
    }
    return 0;
}

/* v7:26-31,98-104,129. The birth and fd table belong to the same parked
 * task. A pidfd is opened only at the later handle cut. */
struct parked_task { /* v7:28,100 */
    struct birth birth; /* v7:28,100 */
    struct proc_stat stat; /* v7:28,100 */
    struct stat image; /* v7:28,100 */
    uint64_t pidns, mntns; /* v7:28,100 */
    struct inventory slots; /* v7:28,100 */
}; /* v7:28,100 */

static int parked_task_at(int proc, pid_t pid, pid_t parent, const struct file_view *image, /* v7:28,100 */
                          struct parked_task *out) /* v7:28,100 */
{ /* v7:28,100 */
    struct proc_stat last; /* v7:28,100 */
    char status[PROC_CAP]; /* v7:28,100 */
    struct stat ns; /* v7:28,100 */
    if (proc_stat(proc,&out->stat) ||
            OUTSIDE("F4",out->stat.pid,!=,(uint64_t)pid) ||
            OUTSIDE("F4",out->stat.ppid,!=,(uint64_t)parent)) /* v7:28,100 */
        return invalid(ESTALE); /* v7:28,100 */
    if (read_text(proc,"status",status,sizeof(status)) < 0 ||
            field(status,"Pid:",10,&out->birth.pid) ||
            field(status,"Uid:",10,&out->birth.uid) ||
            field(status,"Gid:",10,&out->birth.gid) ||
            stat_at(proc,"ns/pid",&ns)) /* v7:28,100 */
        return -1; /* v7:28,100 */
    out->pidns = ns.st_ino; /* v7:28,100 */
    if (stat_at(proc,"ns/mnt",&ns)) /* v7:28,100 */
        return -1; /* v7:28,100 */
    out->mntns = ns.st_ino; /* v7:28,100 */
    if (stat_at(proc,"exe",&out->image) || inventory_slots(proc,false,&out->slots) || /* v7:28,100 */
        proc_stat(proc,&last)) /* v7:28,100 */
        return -1; /* v7:28,100 */
    if (OUTSIDE("F4",out->birth.pid,!=,(uint64_t)pid) ||
            OUTSIDE("F4",out->stat.pid,!=,out->birth.pid) ||
            OUTSIDE("F4",out->stat.ppid,!=,(uint64_t)parent) ||
            OUTSIDE("F4",last.ticks,!=,out->stat.ticks) ||
            OUTSIDE("F4",last.pid,!=,out->stat.pid) ||
            OUTSIDE("F4",last.ppid,!=,out->stat.ppid) ||
            differs_stat(&out->image,&image->after,SOURCE_SITE)) /* v7:28,100 */
        return invalid(ESTALE); /* v7:28,100 */
    out->birth.ticks = last.ticks; /* v7:28,100 */
    __builtin_memcpy(out->birth.digest,image->sha256,65); /* v7:28,100 */
    return 0; /* v7:28,100 */
} /* v7:28,100 */

/* v7:27-28,33-36,144. Observe the newly created child at its blocking
 * read before sampling its slots. Never infer a read from its state. */
struct blocked_read { /* v7:27-28 */
    struct interval read; /* v7:27-28 */
    int64_t nr; /* v7:27-28 */
    uint64_t arg; /* v7:27-28 */
}; /* v7:27-28 */

static int await_child_read(int proc, int fd, uint64_t until, struct blocked_read *cut) /* v7:27-28,36 */
{ /* v7:27-28,36 */
    for (;;) { /* v7:27-28,36 */
        uint64_t now, arg; /* v7:27-28,36 */
        int64_t nr; /* v7:27-28,36 */
        if (clock_word(CLOCK_MONOTONIC,&now)) /* v7:27-28,36 */
            return -1; /* v7:27-28,36 */
        if (now >= until) /* v7:27-28,36 */
            return EXPIRED(__func__,now,until); /* v7:27-28,36 */
        int bytes; /* v7:27-28,36 */
        if (take_clock(&cut->read.begin)) /* v7:27-28,36 */
            return -1; /* v7:27-28,36 */
        int rc = proc_pair_bytes(proc,&nr,&arg,&bytes); /* v7:27-28,36 */
        int error = errno; /* v7:27-28,36 */
        if (end_call(&cut->read,bytes < 0 ? -error : bytes)) /* v7:27-28,36 */
            return -1; /* v7:27-28,36 */
        if (!rc) { /* v7:27-28,36 */
            if (nr == __NR_read && arg == (uint64_t)fd) { /* v7:27-28,36 */
                cut->nr = nr; /* v7:27-28,36 */
                cut->arg = arg; /* v7:27-28,36 */
                return 0; /* v7:27-28,36 */
            } /* v7:27-28,36 */
        } else if (error != EAGAIN && error != ENODATA) { /* v7:27-28,36 */
            return invalid(error); /* v7:27-28,36 */
        } else {
            fault = (struct comparison_fault){0};
        } /* v7:27-28,36 */
    } /* v7:27-28,36 */
} /* v7:27-28,36 */

static void parked_task_json(struct bytes *b, const struct parked_task *p) /* v7:28,100,114 */
{ /* v7:28,100,114 */
    LIT(b,"{\"birth\":"); birth_json(b,&p->birth); /* v7:28,100,114 */
    LIT(b,",\"exe\":"); stat_json(b,&p->image); /* v7:28,100,114 */
    LIT(b,",\"mntns_ino\":"); u64_json(b,p->mntns); /* v7:28,100,114 */
    LIT(b,",\"pidns_ino\":"); u64_json(b,p->pidns); /* v7:28,100,114 */
    LIT(b,",\"ppid\":"); u64_json(b,p->stat.ppid); /* v7:28,100,114 */
    LIT(b,",\"slots\":"); slots_json(b,&p->slots); LIT(b,"}"); /* v7:28,100,114 */
} /* v7:28,100,114 */

/* v7:27-28,96,129,268-273. Both principals read the same fixed operand
 * through their journal root. Only the two public nonces are projected. */
static char operand_bytes[ROW_LIMIT]; /* v7:268,284. Retained fixed operand. */
struct principal_run { /* v7:11,27,96 */
    bool have_leaf_mount;
    uint64_t prepare_leaf_mount, run_leaf_mount;
    struct view operand; /* v7:11,27,96 */
    struct startup *self; /* v7:11,27,96 */
    struct journal journal; /* v7:11,27,96 */
    struct peer_exchange exchange; /* v7:11,27,96 */
    struct binding binding; /* v7:11,27,96 */
    char run_nonce[65], stimulus[65]; /* v7:11,27,96 */
    const char *role; /* v7:11,27,96 */
}; /* v7:11,27,96 */

static int run_directory(const char *name) /* v7:143,268-273 */
{ /* v7:143,268-273 */
    int run = checked_input_dir(JOURNAL_ROOT,"run"); /* v7:143,268-273 */
    if (run < 0) /* v7:143,268-273 */
        return -1; /* v7:143,268-273 */
    if (!name) /* v7:143,268-273 */
        return run; /* v7:143,268-273 */
    int fd = checked_input_dir(run,name); /* v7:143,268-273 */
    long closed = K1(close,run); /* v7:143,268-273 */
    return fd < 0 ? -1 : (result(closed) < 0 ? -1 : fd); /* v7:143,268-273 */
} /* v7:143,268-273 */

static int open_writer(struct principal_run *p) /* v7:27,96,139 */
{ /* v7:27,96,139 */
    int run = run_directory(NULL); /* v7:27,96,139 */
    if (run < 0) /* v7:27,96,139 */
        return -1; /* v7:27,96,139 */
    /* design choice: v7:96,268,284. Read the public nonce fields of the
     * canonical operand, with a single LF and the journal record bound. */
    int fd = fd_open(run,"operand.json",READONLY|O_NONBLOCK); /* v7:27,96,139 */
    if (fd < 0) /* v7:27,96,139 */
        return -1; /* v7:27,96,139 */
    struct stat st; /* v7:27,96,139 */
    if (fd_stat(fd,&st) ||
            OUTSIDE("F4",(st.st_mode & S_IFMT),!=,S_IFREG) ||
            OUTSIDE("F4",st.st_uid,!=,1000) ||
            OUTSIDE("F4",(st.st_mode & 07777),!=,0600) ||
            OUTSIDE("F4",st.st_nlink,!=,1) ||
            OUTSIDE("F4",st.st_size,<,2) ||
            OUTSIDE("F4",st.st_size,>=,ROW_LIMIT)) /* v7:27,96,139 */
        return invalid(EPROTO); /* v7:27,96,139 */
    long n = result(K4(pread64,fd,operand_bytes,st.st_size,0)); /* v7:27,96,139 */
    if (fd_close(fd) || n < 0) return -1;
    if (n != st.st_size) return SHORT("operand_bytes","pread64",n);
    if (OUTSIDE("F6",operand_bytes[n-1],!=,'\n')) return measured_native("pread64",n); /* v7:27,96,139 */
    struct input in = {operand_bytes,operand_bytes+n-1}; /* v7:27,96,139 */
    struct view operand; /* v7:27,96,139 */
    if (scan_value(&in,0,&operand) || OUTSIDE("F6",(size_t)(in.end-in.p),!=,0) || /* v7:27,96,139 */
        digest_field(operand,"run_nonce",p->run_nonce) || digest_field(operand,"stimulus_nonce",p->stimulus)) /* v7:27,96,139 */
        return -1; /* v7:27,96,139 */
    p->operand = operand; /* v7:27,96,139 */
    p->binding.boot = p->self->boot; /* v7:27,96,139 */
    p->binding.run = p->run_nonce; /* v7:27,96,139 */
    p->binding.stimulus = p->stimulus; /* v7:27,96,139 */
    int dir = checked_input_dir(run,p->role); /* v7:27,96,139 */
    if (dir < 0 || fd_close(run) || create_original(&p->journal,dir,p->role,&p->binding)) /* v7:27,96,139 */
        return -1; /* v7:27,96,139 */
    p->exchange.stream.journal = &p->journal; /* v7:27,96,139 */
    p->exchange.stream.actor = &p->self->birth; /* v7:27,96,139 */
    p->exchange.registration.binding = p->binding; /* v7:27,96,139 */
    return 0; /* v7:27,96,139 */
} /* v7:27,96,139 */

/* v7:102,113,122. Staged operations keep their native origin clocks. */
static int native_row(struct principal_run *p, const char *op, const char *object, /* v7:27,113 */
                      const char *cut, const struct interval *call, struct ref *ref) /* v7:27,113 */
{ /* v7:27,113 */
    struct bytes b = payload_buffer(); /* v7:27,113 */
    LIT(&b,"{\"call\":"); call_json(&b,call,op,object,cut); LIT(&b,"}"); /* v7:27,113 */
    struct interval append = {0}; /* v7:27,113 */
    return emit_enrolled(&p->exchange.stream,"native",&b,&call->begin,&call->end,false,false,ref,&append); /* v7:27,113 */
} /* v7:27,113 */

static int setup_row(struct principal_run *p, const char *op, long requested, long observed, /* v7:26-28,113 */
                     const struct interval *call) /* v7:26-28,113 */
{ /* v7:26-28,113 */
    struct bytes b = payload_buffer(); /* v7:26-28,113 */
    LIT(&b,"{\"call\":"); call_json(&b,call,op,p->role,"setup"); /* v7:26-28,113 */
    LIT(&b,",\"observed\":"); i64_json(&b,observed); /* v7:26-28,113 */
    LIT(&b,",\"op\":"); quoted(&b,op); /* v7:26-28,113 */
    LIT(&b,",\"requested\":"); i64_json(&b,requested); /* v7:26-28,113 */
    LIT(&b,",\"role\":"); quoted(&b,p->role);
    if (same_string(op,"rt_sigaction")) {
        LIT(&b,",\"startup_inventory\":{\"enum_call\":{\"enumerators\":");
        enumerators_json(&b,&p->self->slots);
        LIT(&b,"},\"slots\":"); slots_json(&b,&p->self->slots); LIT(&b,"}");
    }
    LIT(&b,"}");
    struct interval append = {0}; /* v7:26-28,113 */
    struct ref ref; /* v7:26-28,113 */
    return emit_enrolled(&p->exchange.stream,"setup",&b,&call->begin,&call->end,false,false,&ref,&append); /* v7:26-28,113 */
} /* v7:26-28,113 */

/* v7:28,100,113. Re-observe the image, namespace and complete registered
 * fd table on both sides of the pidfd_open, under the same park. */
static int bind_parked(struct principal_run *p, const char *role, const struct parked_task *reg, /* v7:28,100,113 */
                       const struct file_view *image, struct bound_task *bound, struct ref *ref) /* v7:28,100,113 */
{ /* v7:28,100,113 */
    int proc = direct_proc(reg->birth.pid); /* v7:28,100,113 */
    if (proc < 0) /* v7:28,100,113 */
        return -1; /* v7:28,100,113 */
    struct parked_task before, after; /* v7:28,100,113 */
    if (parked_task_at(proc,reg->birth.pid,reg->stat.ppid,image,&before) || fd_close(proc) || /* v7:28,100,113 */
        bind_child(reg->birth.pid,reg->stat.ppid,reg->birth.ticks,bound) || /* v7:28,100,113 */
        parked_task_at(bound->proc,reg->birth.pid,reg->stat.ppid,image,&after)) /* v7:28,100,113 */
        return -1; /* v7:28,100,113 */
    const struct parked_task *samples[] = {&before,&after}; /* v7:28,100,113 */
    for (unsigned i = 0; i < 2; ++i) { /* v7:28,100,113 */
        const struct parked_task *q = samples[i]; /* v7:28,100,113 */
        if (OUTSIDE("F4",q->birth.ticks,!=,reg->birth.ticks) ||
            OUTSIDE("F4",q->birth.uid,!=,reg->birth.uid) ||
            OUTSIDE("F4",q->birth.gid,!=,reg->birth.gid) ||
            OUTSIDE("F4",q->pidns,!=,reg->pidns) ||
            OUTSIDE("F4",q->mntns,!=,reg->mntns)) /* v7:28,100,113 */
            return invalid(ESTALE); /* v7:28,100,113 */
        /* v7:28. The reader can have opened its own journal since birth.
         * The gated helper must still have precisely its original slots. */
        if (same_string(role,"helper")) { /* v7:28,100,113 */
            if (OUTSIDE("F4",q->slots.count,!=,reg->slots.count)) /* v7:28,100,113 */
                return invalid(ESTALE); /* v7:28,100,113 */
            for (size_t j = 0; j < reg->slots.count; ++j) /* v7:28,100,113 */
                if (differs_slot(&q->slots.slots[j],&reg->slots.slots[j],SOURCE_SITE)) /* v7:28,100,113 */
                    return invalid(ESTALE); /* v7:28,100,113 */
        } /* v7:28,100,113 */
    } /* v7:28,100,113 */
    struct interval poll = {0}, append = {0}; /* v7:28,100,113 */
    short events; /* v7:28,100,113 */
    if (take_clock(&poll.begin)) /* v7:28,100,113 */
        return -1; /* v7:28,100,113 */
    int rc = poll_handle(bound->handle,&events); /* v7:28,100,113 */
    int ended = end_call(&poll,rc < 0 ? -errno : rc);
    if (rc >= 0 && (rc || events))
        return missing_live_poll("live_pidfd",SOURCE_SITE,bound->handle,rc,events);
    if (ended) return -1;
    if (same_string(role,"reader")) p->exchange.last_live = poll.end.m0;
    struct bytes b = payload_buffer(); /* v7:28,100,113 */
    LIT(&b,"{\"birth\":"); birth_json(&b,&reg->birth); /* v7:28,100,113 */
    LIT(&b,",\"observer\":"); birth_json(&b,&p->self->birth); /* v7:28,100,113 */
    LIT(&b,",\"open_call\":"); call_json(&b,&bound->open,"pidfd_open",role,"handle"); /* v7:28,100,113 */
    LIT(&b,",\"pidfd_number\":"); u64_json(&b,bound->handle); /* v7:28,100,113 */
    LIT(&b,",\"poll_call\":"); call_json(&b,&poll,"poll",role,"handle"); /* v7:28,100,113 */
    LIT(&b,",\"proc_after\":"); parked_task_json(&b,&after); /* v7:28,100,113 */
    LIT(&b,",\"proc_before\":"); parked_task_json(&b,&before); /* v7:28,100,113 */
    LIT(&b,",\"role\":"); quoted(&b,role); LIT(&b,"}"); /* v7:28,100,113 */
    return emit_enrolled(&p->exchange.stream,"handle",&b,&bound->open.begin,&poll.end,false,false,ref,&append); /* v7:28,100,113 */
} /* v7:28,100,113 */

/* v7:102-104,122,145-147. Locate a named complete row in the original.
 * Acquire the Ref from its original bytes, including LF. The durable
 * protocol subsequently reopens its bounded prefixes independently. */
/* A takeover visits each verified row of the pinned original once. Normal
 * lookups stop at the first matching row. */
struct prefix_visitor {
    const struct original_pin *pin;
    int (*row)(void *, const struct peer_row *, const struct ref *);
    void *context;
};

static int scan_rows(int dir, const char *writer, const char *kind, const char *key,
                       const char *value, const char *item, uint64_t sequence, bool wait, /* v7:102-104,145-147 */
                    const struct binding *session, uint64_t until, struct ref *q,
                    const struct prefix_visitor *visitor)
{ /* v7:102-104,145-147 */
    const char *leaf = same_string(writer,"driver") ? "commands.jsonl" : "events.jsonl"; /* v7:102-104,145-147 */
    int fd = fd_open(dir,leaf,READONLY|O_NONBLOCK); /* v7:102-104,145-147 */
    if (fd < 0) /* v7:102-104,145-147 */
        return -1; /* v7:102-104,145-147 */
    struct stat st; /* v7:102-104,145-147 */
    int rc = fd_stat(fd,&st); /* v7:102-104,145-147 */
    if (!rc && visitor) {
        struct stat parent;
        uint64_t mount;
        const struct original_pin *pin = visitor->pin;
        rc = fd_stat(dir,&parent) || local_mount(fd,&mount) ||
             OUTSIDE("F4",parent.st_dev,!=,pin->dir_dev) || OUTSIDE("F4",parent.st_ino,!=,pin->dir_ino) ||
             OUTSIDE("F4",st.st_dev,!=,pin->dev) || OUTSIDE("F4",st.st_ino,!=,pin->ino) ||
             OUTSIDE("F4",mount,!=,pin->mount);
    }
    if (!rc && (OUTSIDE("F4",(st.st_mode & S_IFMT),!=,S_IFREG) ||
            OUTSIDE("F4",(st.st_mode & 07777),!=,0600) ||
            OUTSIDE("F4",st.st_uid,!=,1000) ||
            OUTSIDE("F4",st.st_nlink,!=,1))) /* v7:102-104,145-147 */
        rc = invalid(ESTALE); /* v7:102-104,145-147 */
    genesis(q,writer); /* v7:102-104,145-147 */
    struct sha256 total = hash_start(); /* v7:102-104,145-147 */
    size_t used = 0; /* v7:102-104,145-147 */
    unsigned char chunk[4096]; /* v7:102-104,145-147 */
    uint64_t offset = 0; /* v7:102-104,145-147 */
    bool found = false; /* v7:102-104,145-147 */
    while (!rc && !found) { /* v7:102-104,145-147 */
        uint64_t now; /* v7:102-104,145-147 */
        if (clock_word(CLOCK_MONOTONIC,&now)) { rc = -1; break; }
        if (now >= until) {
            rc = EXPIRED("read_original",now,until); /* v7:102-104,145-147 */
            break; /* v7:102-104,145-147 */
        } /* v7:102-104,145-147 */
        long n = result(K4(pread64,fd,chunk,sizeof(chunk),offset)); /* v7:102-104,145-147 */
        if (n < 0) { /* v7:102-104,145-147 */
            rc = -1; /* v7:102-104,145-147 */
            break; /* v7:102-104,145-147 */
        } /* v7:102-104,145-147 */
        if (!n && !wait) { /* v7:102-104,145-147 */
            if (!visitor || used)
                rc = SHORT(visitor ? "complete_final_row" : kind,"pread64",n);
            break; /* v7:102-104,145-147 */
        } /* v7:102-104,145-147 */
        for (long i = 0; i < n; ++i) { /* v7:102-104,145-147 */
            if (OUTSIDE("F5",++offset,>,STREAM_LIMIT) ||
            OUTSIDE("F5",used+1,>=,sizeof(peer_record.storage))) { /* v7:102-104,145-147 */
                rc = invalid(E2BIG); /* v7:102-104,145-147 */
                break; /* v7:102-104,145-147 */
            } /* v7:102-104,145-147 */
            peer_record.storage[used++] = chunk[i]; /* v7:102-104,145-147 */
            if (chunk[i] != '\n') /* v7:102-104,145-147 */
                continue; /* v7:102-104,145-147 */
            struct input in = {peer_record.storage,peer_record.storage+used-1}; /* v7:102-104,145-147 */
            struct view *row = &peer_record.envelope; /* v7:102-104,145-147 */
            uint64_t seq, prefix, schema; /* v7:102-104,145-147 */
            if (scan_value(&in,0,row) ||
            OUTSIDE("F6",(size_t)(in.end-in.p),!=,0) ||
            uint_field(*row,"schema_version",&schema) ||
            OUTSIDE("F4",schema,!=,1) ||
            text_field(*row,"domain","b4.d3a.fixture.v3") ||
            text_field(*row,"writer",writer) ||
            text_field(*row,"boot",session->boot) ||
            text_field(*row,"run_nonce",session->run) ||
            text_field(*row,"stimulus_nonce",session->stimulus) ||
            uint_field(*row,"prefix_len",&prefix) ||
            OUTSIDE("F4",prefix,!=,q->prefix.length) ||
            uint_field(*row,"seq",&seq) ||
            OUTSIDE("F4",seq,!=,q->seq+1) ||
            text_field(*row,"previous",q->prefix.proof) ||
            text_field(*row,"prior_prefix_sha256",q->prefix.digest) ||
            uint_field(*row,"cursor_end",&q->cursor) ||
            uint_field(*row,"loss_end",&q->loss) ||
            member(*row,"data",&peer_record.data)) { /* v7:102-104,145-147 */
                rc = invalid(EBADMSG); /* v7:102-104,145-147 */
                break; /* v7:102-104,145-147 */
            } /* v7:102-104,145-147 */
            __builtin_memcpy(q->previous,q->prefix.proof,65); /* v7:102-104,145-147 */
            struct sha256 row_hash = hash_start(); /* v7:102-104,145-147 */
            hash_add(&row_hash,(unsigned char *)peer_record.storage,used); /* v7:102-104,145-147 */
            hash_add(&total,(unsigned char *)peer_record.storage,used); /* v7:102-104,145-147 */
            hash_end(row_hash,q->prefix.proof); /* v7:102-104,145-147 */
            hash_end(total,q->prefix.digest); /* v7:102-104,145-147 */
            q->prefix.length = offset; /* v7:102-104,145-147 */
            q->seq = seq; /* v7:102-104,145-147 */
            used = 0; /* v7:102-104,145-147 */
            if (visitor) {
                rc = visitor->row(visitor->context,&peer_record,q);
                if (rc) break;
                continue;
            }
            if ((!sequence || sequence == seq) && matches_text(*row,"kind",kind) && (!value || matches_text(peer_record.data,key,value)) && /* v7:102-104,145-147 */
                (!item || matches_text(peer_record.data,"item",item))) { /* v7:102-104,145-147 */
                found = true; /* v7:102-104,145-147 */
                break; /* v7:102-104,145-147 */
            } /* v7:102-104,145-147 */
        } /* v7:102-104,145-147 */
    } /* v7:102-104,145-147 */
    long closed = K1(close,fd); /* v7:102-104,145-147 */
    return rc ? rc : (int)result(closed); /* v7:102-104,145-147 */
} /* v7:102-104,145-147 */

static int find_row_by(int dir, const char *writer, const char *kind, const char *key,
                       const char *value, const char *item, uint64_t sequence, bool wait,
                       const struct binding *session, uint64_t until, struct ref *q)
{
    return scan_rows(dir,writer,kind,key,value,item,sequence,wait,session,until,q,NULL);
}

static int find_row(int dir, const char *writer, const char *kind, const char *role, /* v7:102-104 */
                    const struct binding *session, uint64_t until, struct ref *q) /* v7:102-104 */
{ /* v7:102-104 */
    return find_row_by(dir,writer,kind,"role",role,NULL,0,true,session,until,q); /* v7:102-104 */
} /* v7:102-104 */

/* v7:122,145. A checkpoint names the writer-fstat identity and the
 * preceding prefix. The checkpoint row itself is synced before delivery. */
static int start_checkpoint(struct principal_run *p, const struct clock_sample *origin, struct ref *checkpoint) /* v7:28,122,144 */
{ /* v7:28,122,144 */
    struct bytes b = payload_buffer(); /* v7:28,122,144 */
    LIT(&b,"{\"cut\":\"start\",\"original\":"); /* v7:28,122,144 */
    original_json(&b,&p->journal.pin,&p->journal.tip); LIT(&b,"}"); /* v7:28,122,144 */
    struct clock_sample begin, end; /* v7:28,122,144 */
    struct interval append = {0}, file = {0}, dir = {0}; /* v7:28,122,144 */
    if (origin) /* v7:28,122,144 */
        begin = *origin; /* v7:28,122,144 */
    else if (take_clock(&begin)) /* v7:28,122,144 */
        return -1; /* v7:28,122,144 */
    if (take_clock(&end) || /* v7:28,122,144 */
        emit_enrolled(&p->exchange.stream,"checkpoint",&b,&begin,&end,false,false,checkpoint,&append) || /* v7:28,122,144 */
        sync_call(p->journal.fd,&file) || sync_call(p->journal.dir,&dir)) /* v7:28,122,144 */
        return -1; /* v7:28,122,144 */
    struct ref sync_ref; /* v7:28,122,144 */
    if (native_row(p,"fsync","events.jsonl","start",&file,&sync_ref) || /* v7:28,122,144 */
        native_row(p,"fsync",p->role,"start",&dir,&sync_ref)) /* v7:28,122,144 */
        return -1; /* v7:28,122,144 */
    p->exchange.transfer.run_start = begin.m1; /* v7:28,122,144 */
    return 0; /* v7:28,122,144 */
} /* v7:28,122,144 */

static int read_checkpoint(struct principal_run *p, const char *writer, uint64_t until, struct ref *ref) /* v7:28,122,145 */
{ /* v7:28,122,145 */
    struct peer_exchange *x = &p->exchange; /* v7:28,122,145 */
    if (find_row(x->peer_dir,writer,"checkpoint",NULL,&p->binding,until,ref)) /* v7:28,122,145 */
        return -1; /* v7:28,122,145 */
    struct view original; /* v7:28,122,145 */
    struct original_pin *pin = &x->peer_pin; /* v7:28,122,145 */
    if (text_field(peer_record.data,"cut","start") || member(peer_record.data,"original",&original) || /* v7:28,122,145 */
        text_field(original,"writer",writer) || uint_field(original,"dir_dev",&pin->dir_dev) || /* v7:28,122,145 */
        uint_field(original,"dir_ino",&pin->dir_ino) || uint_field(original,"dev",&pin->dev) || /* v7:28,122,145 */
        uint_field(original,"ino",&pin->ino) || uint_field(original,"mnt_id",&pin->mount)) /* v7:28,122,145 */
        return -1; /* v7:28,122,145 */
    struct ref prior; /* v7:28,122,145 */
    struct readback prior_check = {0}; /* v7:28,122,145 */
    uint64_t offset, length; /* v7:28,122,145 */
    if (read_ref(original,"ref",writer,&prior) ||
            OUTSIDE("F4",prior.seq+1,!=,ref->seq) ||
            differs_bytes(prior.prefix.proof,ref->previous,64,SOURCE_SITE) ||
            uint_field(original,"offset",&offset) ||
            OUTSIDE("F4",offset,!=,0) ||
            uint_field(original,"length",&length) ||
            OUTSIDE("F4",length,!=,prior.prefix.length) ||
            text_field(original,"sha256",prior.prefix.digest) ||
            text_field(peer_record.envelope,"prior_prefix_sha256",prior.prefix.digest) ||
            original_check(x->peer_dir,pin,&prior.prefix,&prior_check)) /* v7:28,122,145 */
        return invalid(EBADMSG); /* v7:28,122,145 */
    struct readback rb = {0}; /* v7:28,122,145 */
    if (resolve_original(x->peer_dir,pin,ref,&p->binding,"checkpoint",&rb,&peer_record)) /* v7:28,122,145 */
        return -1; /* v7:28,122,145 */
    if (same_string(writer,"reader")) {
        if (uint_field(peer_record.envelope,"from_ns",&x->transfer.run_start) ||
            OUTSIDE("F5",x->transfer.run_start,>,UINT64_MAX-UINT64_C(10000000000)))
            return -1;
        until = x->transfer.run_start + UINT64_C(10000000000);
        park_until = until;
    }
    /* v7:28,104,122. Resolve the actual file and directory syncs before
     * accepting the checkpoint. Restore the checkpoint as the returned row. */
    uint64_t previous = 0; /* v7:28,122,145 */
    for (unsigned i = 0; i < 2; ++i) { /* v7:28,122,145 */
        struct ref sync; /* v7:28,122,145 */
        struct success_bounds bounds; /* v7:28,122,145 */
        struct view call; /* v7:28,122,145 */
        if (find_row_by(x->peer_dir,writer,"native",NULL,NULL,NULL,ref->seq+i+1,true,&p->binding,until,&sync) ||
            member(peer_record.data,"call",&call) ||
            text_field(call,"cut","start") ||
            text_field(call,"object",i ? writer : "events.jsonl") ||
            success_call(peer_record.data,"call","fsync",&bounds) ||
            OUTSIDE("F4",bounds.count,!=,0) ||
            OUTSIDE("F4",bounds.begin,<,previous)) /* v7:28,122,145 */
            return invalid(EPROTO); /* v7:28,122,145 */
        previous = bounds.end; /* v7:28,122,145 */
    } /* v7:28,122,145 */
    if (resolve_original(x->peer_dir,pin,ref,&p->binding,"checkpoint",&rb,&peer_record))
        return -1;
    x->peer_verified = *ref;
    x->peer_verified_ns = rb.read_call.end.m0;
    return 0; /* v7:28,122,145 */
} /* v7:28,122,145 */

/* v7:114,129. The owner checks its single writable original at open. */
static int writer_open_cut(struct principal_run *p) /* v7:114,129,139 */
{ /* v7:114,129,139 */
    struct original_owner owner = {.role=p->role,.number=p->journal.fd,.open=true,.pin=p->journal.pin}; /* v7:114,129,139 */
    struct custody_cut cut = {0}; /* v7:114,129,139 */
    if (creation_inventory(p->self,p->role,&owner,1,&cut)) /* v7:114,129,139 */
        return -1; /* v7:114,129,139 */
    return park_at_cut("writer_open",&cut.inventory,NULL); /* v7:114,129,139 */
} /* v7:114,129,139 */

/* v7:33-39,126-127,176. A returned bad release byte is a measured
 * contradiction. EOF and a budget exhausted before action are missing
 * edges. Preserve the native barrier read separately from parser errors. */
static void interval_fields(struct fields *f, const struct interval *call)
{
    if (call->begin.seq)
        field_uint(f,"call_begin_ns",call->begin.m1);
    if (call->returned) {
        field_int(f,"call_rc",call->rc);
        if (call->error)
            field_int(f,"call_errno",call->error);
    }
    if (call->timed)
        field_uint(f,"call_end_ns",call->end.m0);
}


static void wait_fields(struct fields *f, const struct child_account *c)
{
    field_ref(f,"waitid_call_ref",c->inspected ? &c->terminal : &c->pending_inspection);
    field_ref(f,"waitpid_call_ref",c->reap.seq ? &c->reap : &c->pending_reap);
    const siginfo_t *si = NULL;
    if (c->inspect_call.returned && !c->inspect_call.error)
        si = &c->observed;
    else if (c->pending_inspection.seq)
        si = &c->pending_info;
    if (si) {
        field_int(f,"si_pid",si->si_pid);
        field_int(f,"si_code",si->si_code);
        field_int(f,"si_status",si->si_status);
    }
}

static int record_fault(struct principal_run *p, const struct comparison_fault *problem,
                        const struct native_failure *native, const struct interval *completed, int error,
                        const struct clock_sample *trigger, const struct cleanup *cleanup,
                        struct ref *cause)
{
    struct journal *j = &p->journal;
    char known[16384], expected[128], actual[128];
    struct bytes e = {.p=expected,.cap=sizeof(expected)}, a = {.p=actual,.cap=sizeof(actual)};
    struct fields fields;
    fields_start(&fields,known,sizeof(known));
    if (expired_wait && error == ETIMEDOUT) {
        const struct child_account *c = expired_wait;
        const struct interval *io = c->reap_call.begin.seq ? &c->reap_call : &c->inspect_call;
        field_text(&fields,"role",c->role);
        field_int(&fields,"pid",c->pid);
        field_ref(&fields,"identity_ref",&c->identity);
        if (io->begin.seq) {
            field_text(&fields,"last_operation",io == &c->reap_call ? "waitpid" : "waitid");
            interval_fields(&fields,io);
        }
        wait_fields(&fields,c);
    }
    expired_wait = NULL;
    field_text(&fields,"design","v7:35-37,126-127,160-170,176");
    if (p->have_leaf_mount) {
        field_text(&fields,"leaf_mount_comparison","observed_not_compared_across_stages");
        field_uint(&fields,"prepare_leaf_mnt_id",p->prepare_leaf_mount);
        field_uint(&fields,"run_leaf_mnt_id",p->run_leaf_mount);
    }
    field_uint(&fields,"cleanup_deadline_ns",cleanup->until);
    field_text(&fields,"start_origin",cleanup->origin);
    if (cleanup->peer_disarm_checked && !cleanup->checked_disarm.seq)
        field_text(&fields,"peer_cutoff","unavailable");
    field_uint(&fields,"start_ns",cleanup->began);
    if (trigger->seq) {
        field_uint(&fields,"disarm_sample_m0",trigger->m0);
        field_uint(&fields,"disarm_sample_m1",trigger->m1);
    }
    clock_json(field_value(&fields,"surviving_clock"),trigger); LIT(&fields.data,"}");
    field_ref(&fields,"takeover_disarm_ref",&cleanup->handoff);
    field_ref(&fields,"last_peer_ref",&p->exchange.peer_verified);
    field_ref(&fields,"arm_ref",&p->exchange.transfer.arm);
    if (last_cut && same_string(last_cut,"pre_close"))
        field_ref(&fields,"pre_inventory_ref",&j->pre_close);
    if (j->last_origin.seq) {
        clock_json(field_value(&fields,"last_prefix_clock"),&j->last_origin);
        LIT(&fields.data,"}");
    }
    if (loss_cutoff) field_uint(&fields,"cutoff_ns",loss_cutoff);
    if (expiry_observed) field_uint(&fields,"expiry_observed_ns",expiry_observed);
    if (completed->timed) {
        field_uint(&fields,"last_completed_begin_ns",completed->begin.m1);
        field_uint(&fields,"last_completed_end_ns",completed->end.m0);
        field_int(&fields,"last_completed_rc",completed->rc);
    }
    if (loss_operation) {
        field_text(&fields,"pending_operation",loss_operation);
        field_text(&fields,"loss_source",channel_loss ? "channel_or_pidfd" : "operation_coverage");
        interval_fields(&fields,&loss_call);
        if (loss_detection.seq) {
            field_uint(&fields,"detected_ns",loss_detection.m0);
            clock_json(field_value(&fields,"detection_clock"),&loss_detection); LIT(&fields.data,"}");
        }
        if (loss_cutoff)
            field_uint(&fields,"operation_cutoff_ns",loss_cutoff);
    }
    const struct peer_exchange *x = &p->exchange;
    const struct release_sample *tuple = &x->current_tuple;
    if (tuple->status_call.begin.seq) {
        field_ref(&fields,"peer_handle_ref",&x->handle);
        if (tuple->have_tid) field_uint(&fields,"proc_tid",tuple->tid);
        if (tuple->stat.fields_read > 1) field_int(&fields,"stat_state",tuple->stat.state);
        if (tuple->have_nr) field_int(&fields,"syscall_nr",tuple->nr);
        if (tuple->have_arg) field_uint(&fields,"fd_number",tuple->arg);
        if (tuple->poll_call.returned && !tuple->poll_call.error)
            field_uint(&fields,"revents",tuple->revents);
        const struct interval *calls[] = {&tuple->status_call,&tuple->stat_call,&tuple->syscall_call,&tuple->poll_call};
        const char *const names[] = {"status_call","stat_call","syscall_call","poll_call"};
        for (unsigned i=0; i<4; ++i) {
            if (!calls[i]->begin.seq) continue;
            char raw[384];
            struct fields partial;
            fields_start(&partial,raw,sizeof(raw));
            interval_fields(&partial,calls[i]);
            LIT(&partial.data,"]");
            put(field_value(&fields,names[i]),raw,partial.data.used); LIT(&fields.data,"}");
        }
    }
    if (same_string(p->role,"reader"))
        field_uint(&fields,"release_calls_issued",x->release_issued ? 1 : 0);
    if (x->release.begin.seq) {
        field_uint(&fields,"release_begin_ns",x->release.begin.m1);
        if (x->release.returned) {
            field_int(&fields,"release_rc",x->release.rc);
            if (x->release.error)
                field_int(&fields,"release_errno",x->release.error);
        }
        if (x->release.timed)
            field_uint(&fields,"release_end_ns",x->release.end.m0);
    }
    if (x->receive_call.returned) {
        field_int(&fields,"recvmsg_rc",x->receive_call.rc);
        field_uint(&fields,"recvmsg_begin_ns",x->receive_call.begin.m1);
        if (x->receive_call.timed)
            field_uint(&fields,"recvmsg_end_ns",x->receive_call.end.m0);
        if (x->message.length > 0 && x->message.length <= 4096) {
            hex_json(field_value(&fields,"packet_hex"),x->message.bytes,x->message.length);
            LIT(&fields.data,"}");
            field_int(&fields,"peer_pid",x->socket.peer.pid);
            field_uint(&fields,"peer_uid",x->socket.peer.uid);
            field_uint(&fields,"peer_gid",x->socket.peer.gid);
            if (x->message.credentials) {
                field_int(&fields,"scm_pid",x->message.credential.pid);
                field_uint(&fields,"scm_uid",x->message.credential.uid);
                field_uint(&fields,"scm_gid",x->message.credential.gid);
            }
            field_uint(&fields,"credential_count",x->message.credentials);
            field_uint(&fields,"rights_count",x->message.rights);
            field_uint(&fields,"other_count",x->message.others);
            field_int(&fields,"msg_flags",x->message.msg_flags);
        }
    }
    field_ref(&fields,"pending_original_ref",&x->pending_original);
    if (x->pending_original.seq && x->failed_readback.read_call.returned) {
        field_uint(&fields,"readback_bytes",x->failed_readback.actual.length);
        if (x->failed_readback.actual.digest[0])
            field_text(&fields,"readback_complete_rows_sha256",x->failed_readback.actual.digest);
    }
    field_ref(&fields,"release_ref",&x->release_ref);
    field_ref(&fields,"held_ref",&x->transfer.held);
    field_ref(&fields,"consume_durable_ref",&x->transfer.consume_durable);
    if (x->transfer.arm_begin) {
        field_uint(&fields,"arm_begin_ns",x->transfer.arm_begin);
        uint64_t limit;
        if (!deadline(x->transfer.run_start,x->transfer.arm_begin,&limit))
            field_uint(&fields,"release_deadline_ns",limit);
    }
    if (clock_incomplete) {
        const uint64_t words[] = {partial_clock.m0,partial_clock.r,partial_clock.b,partial_clock.m1};
        const char *const names[] = {"partial_m0","partial_r","partial_b","partial_m1"};
        field_uint(&fields,"partial_clock_seq",partial_clock.seq);
        for (unsigned i=0; i<partial_clock_words; ++i) field_uint(&fields,names[i],words[i]);
        if (partial_clock_words < 4) field_text(&fields,"missing_clock_word",names[partial_clock_words]);
    }
    if (native->op && same_string(native->op,"clock_gettime")) {
        field_text(&fields,"missing_clock_site",native->site);
        field_int(&fields,"clock_errno",-native->raw);
    }
    bool measured = problem->class_id != NULL;
    bool failed_call = !measured && native->op && !problem->returned && !problem->predicate;
    const char *site = failed_call ? native->site : problem->site;
    if (problem->relation)
        field_text(&fields,"contradicted_when",problem->relation);
    if (problem->have_poll) {
        field_int(&fields,"pidfd",problem->poll_fd);
        field_int(&fields,"revents",problem->revents);
    }
    if (problem->barrier) {
        field_text(&fields,"barrier",problem->barrier);
        struct bytes *value = field_value(&fields,"errno");
        if (problem->barrier_errno) { u64_json(value,problem->barrier_errno); } else { LIT(value,"null"); }
        LIT(value,"}");
    }
    if (problem->have_encoding) {
        field_uint(&fields,"capacity",problem->capacity);
        field_uint(&fields,"encoded_bytes",problem->used);
        field_uint(&fields,"requested_bytes",problem->requested);
    }
    if (problem->byte_mismatch)
        field_uint(&fields,"byte_index",problem->byte_index);
    if (site)
        field_text(&fields,"source_line",site);
    if (!failed_call)
        field_text(&fields,"target",p->role);
    if (failed_call) {
        field_text(&fields,"target",native->target);
        if (native->have_target) field_int(&fields,"target_number",native->target_number);
    }
    struct refusal f = {.class_id=measured ? problem->class_id :
        (failed_call ? "B1" : error == ETIMEDOUT ? "B3" : "B2"),
        .predicate=problem->predicate ? problem->predicate : loss_operation ? loss_operation : failed_call ? native->op :
                   problem->op ? problem->op : "required_operand",
        .source=p->role,.cut=last_cut ? last_cut : "startup",
        .operation=failed_call ? native->op : problem->op ? problem->op : "observe",
        .last_good=predicate_count ? &cleanup->predicate_prefix : &j->tip,
        .last_cursor=predicate_count ? cleanup->predicate_prefix.cursor : j->tip.cursor,.known_interval=true,
        .unknown_from=loss_operation && x->peer_verified_ns ? x->peer_verified_ns :
                      j->last_origin.seq ? j->last_origin.m0 : trigger->m0,
        .unknown_through=trigger->m1,.returned=failed_call || problem->returned,
        .rc=failed_call ? -1 : problem->native_rc,
        .error=failed_call ? (int)-native->raw : problem->native_errno};
    if (barrier_read && (!problem->predicate || same_string(problem->predicate,"barrier_release") ||
        same_string(problem->predicate,"barrier_release_byte"))) {
        f.operation = "read";
        f.predicate = "barrier_release";
        f.rc = barrier_io.rc;
        f.returned = barrier_io.returned;
        f.error = barrier_io.error;
        interval_fields(&fields,&barrier_io);
        field_uint(&fields,"target_fd",BR_IN);
        if (measured) {
            abi_integer_json(&e,problem->expected);
            abi_integer_json(&a,problem->actual);
        } else if (barrier_io.returned && barrier_io.rc == 1 && barrier_byte != 1) {
            measured = true;
            f.class_id = "F4";
            u64_json(&a,barrier_byte); u64_json(&e,1);
        }
    } else if (measured) {
        abi_integer_json(&e,problem->expected);
        abi_integer_json(&a,problem->actual);
    }
    if (measured) {
        f.expected = (struct view){e.p,e.used};
        f.actual = (struct view){a.p,a.used};
        if (problem->expected_bytes && problem->actual_bytes) {
            f.expected = (struct view){problem->expected_json,problem->expected_bytes};
            f.actual = (struct view){problem->actual_json,problem->actual_bytes};
        }
    }
    LIT(&fields.data,"]");
    f.known = (struct view){known,fields.data.used};
    return fields.data.error ? -1 : refusal_record(&p->exchange.stream,measured,&f,trigger,cause);
}

/* v7:36,126,176. Lack of a new clock cannot grant two more seconds.
 * Keep the last complete sample for framing and identify its provenance. */
static struct clock_sample disarm_clock(bool *fresh)
{
    struct clock_sample before = previous_sample, now = {0};
    struct comparison_fault first = fault;
    struct native_failure prior = last_native_failure;
    *fresh = !take_clock(&now);
    if (first.class_id || first.predicate || first.site)
        fault = first;
    if (prior.op) last_native_failure = prior;
    return *fresh ? now : before;
}

/* design choice: v7:176,185. Probe the pinned original without waiting for a row. */
static void inherit_disarm(struct principal_run *p, struct cleanup *cleanup)
{
    uint64_t saved_cutoff = loss_cutoff, saved_expiry = expiry_observed;
    struct interval completed = last_completed;
    int prior_errno = errno;
    errno = 0;
    struct comparison_fault saved = fault;
    struct native_failure native = last_native_failure;
    const char *peer = same_string(p->role,"reader") ? "holder" : "reader";
    struct ref disarm;
    cleanup->peer_disarm_checked = p->exchange.peer_pin.ino && p->exchange.peer_dir >= 0;
    fault = (struct comparison_fault){0};
    if (cleanup->peer_disarm_checked &&
        !find_row_by(p->exchange.peer_dir,peer,"disarm",NULL,NULL,NULL,0,false,
                     &p->binding,cleanup->until,&disarm)) {
        struct readback proof = {0};
        uint64_t earlier, from;
        if (!resolve_original(p->exchange.peer_dir,&p->exchange.peer_pin,&disarm,&p->binding,
                              "disarm",&proof,&peer_record) &&
            !uint_field(peer_record.data,"start_ns",&from) &&
            !uint_field(peer_record.data,"cleanup_deadline_ns",&earlier) &&
            !OUTSIDE("F5",earlier,<,from) &&
            !CONTRADICTS("F6","cleanup_duration",earlier-from,!=,UINT64_C(2000000000))) {
            cleanup->checked_disarm = disarm;
            if (earlier <= cleanup->until) {
                cleanup->began = from;
                cleanup->until = earlier;
                cleanup->handoff = disarm;
                cleanup->origin = "peer_disarm";
            }
        }
    }
    if (fault.class_id) cleanup->peer_fault = fault;
    if (cleanup->peer_disarm_checked && !cleanup->checked_disarm.seq) cleanup->peer_disarm_error = errno;
    errno = prior_errno;
    last_completed = completed;
    loss_cutoff = saved_cutoff;
    expiry_observed = saved_expiry;
    fault = saved;
    last_native_failure = native;
}

static int begin_refusal(struct principal_run *p, int error, struct cleanup *cleanup,
                         const struct clock_sample *trigger, bool fresh)
{
    struct interval completed = last_completed;
    struct comparison_fault problem = fault;
    struct native_failure native = last_native_failure;
    struct journal *j = &p->journal;
    if (!trigger->seq && !j->last_origin.seq && !p->exchange.last_live) {
        cleanup->disarmed = true;
        cleanup->origin = "missing_start_bound";
        return -1;
    }
    uint64_t start = trigger->seq ? trigger->m0 : j->last_origin.seq ?
                     j->last_origin.m0 : p->exchange.last_live;
    cleanup->origin = fresh ? "trigger_clock" : "last_completed_clock";
    bool clock_missing = !fresh || clock_incomplete || (native.op && same_string(native.op,"clock_gettime"));
    bool original_missing = (native.op && (same_string(native.op,"pread64") ||
                            (same_string(native.op,"openat") && loss_operation))) ||
                            (loss_operation && (same_string(loss_operation,"original_check") ||
                                                same_string(loss_operation,"durable_prefix")));
    if (clock_incomplete && partial_clock_words && partial_clock.m0 < start) {
        start = partial_clock.m0;
        cleanup->origin = "partial_trigger_m0";
    }
    if ((clock_missing || original_missing) && j->last_origin.seq && j->last_origin.m0 < start) {
        start = j->last_origin.m0;
        cleanup->origin = "last_verified_prefix";
    }
    if (p->exchange.peer_pin.ino && (error == EPIPE || error == ENODATA) &&
        !loss_detection.seq && p->exchange.last_live && p->exchange.last_live < start) {
        start = p->exchange.last_live;
        cleanup->origin = "last_peer_live_poll";
    }
    if (original_missing && p->exchange.peer_verified_ns && p->exchange.peer_verified_ns < start) {
        start = p->exchange.peer_verified_ns;
        cleanup->origin = "last_verified_peer_prefix";
    }
    if ((error == ETIMEDOUT || clock_missing) && park_until && park_until < start) {
        start = park_until;
        cleanup->origin = "run_or_arm_cutoff";
    }
    if (loss_detection.seq && loss_detection.m0 < start) {
        start = loss_detection.m0;
        cleanup->origin = "exchange_detection";
    }
    if (error == ETIMEDOUT && loss_cutoff && loss_cutoff < start) {
        start = loss_cutoff;
        cleanup->origin = "operation_cutoff";
    }
    if (barrier_read && barrier_io.timed && barrier_io.end.m0 < start) {
        start = barrier_io.end.m0;
        cleanup->origin = "barrier_read_completion";
    }
    if (__builtin_add_overflow(start,UINT64_C(2000000000),&cleanup->until)) {
        cleanup->disarmed = true;
        cleanup->until = start;
        return -1;
    }
    cleanup->began = start;
    cleanup_read_cutoff = cleanup->until;
    inherit_disarm(p,cleanup);
    cleanup_read_cutoff = cleanup->until;
    cleanup->disarmed = true;
    if (!trigger->seq || !p->exchange.stream.journal || j->poisoned || j->fd < 0)
        return -1;
    struct ref cause = j->tip;
    if (predicate_count) {
        const struct predicate_outcome *primary = &predicates[primary_predicate];
        /* The observation window may fail to close independently. */
        if (problem.site != primary->problem.site && (problem.predicate || native.op)) {
            predicates[predicate_count++] = (struct predicate_outcome){problem,native,error};
        }
        problem = primary->problem;
        native = primary->native;
        error = primary->error;
    }
    cleanup->predicate_prefix = j->tip;
    int cause_status = record_fault(p,&problem,&native,&completed,error,trigger,cleanup,&cause);
    barrier_read = false;
    if (cause_status) return -1;
    for (size_t i=0; i<predicate_count; ++i) {
        if (i == primary_predicate) continue;
        struct ref other;
        const struct predicate_outcome *o = &predicates[i];
        if (record_fault(p,&o->problem,&o->native,&completed,o->error,trigger,cleanup,&other))
            return -1;
    }
    predicate_count = 0;
    if (independent_fault.present) {
        struct ref other;
        record_fault(p,&independent_fault.problem,&independent_fault.native,&completed,
                     independent_fault.error,trigger,cleanup,&other);
        independent_fault.present = false;
    }
    if (cleanup->peer_fault.class_id) {
        struct ref other;
        struct native_failure none = {0};
        record_fault(p,&cleanup->peer_fault,&none,&completed,EPROTO,trigger,cleanup,&other);
    }
    cleanup->disarmed = false;
    return disarm_stream(cleanup,&p->exchange.stream,&cause,trigger,cleanup->until);
}

/* v7:104,126,188. Count only rows backed by the observing principal,
 * or by a bounded original it verified. Each count retains that source. */
struct counter_evidence { /* v7:126,188 */
    const char *name, *source; /* v7:126,188 */
    struct ref row; /* v7:126,188 */
    uint64_t count, from, through; /* v7:126,188 */
}; /* v7:126,188 */

static void counters_json(struct bytes *b, const struct counter_evidence *c, size_t n) /* v7:126,188 */
{ /* v7:126,188 */
    LIT(b,"{"); /* v7:126,188 */
    for (size_t i = 0; i < n; ++i) { /* v7:126,188 */
        if (i) /* v7:126,188 */
            LIT(b,","); /* v7:126,188 */
        quoted(b,c[i].name); /* v7:126,188 */
        LIT(b,":{\"count\":"); u64_json(b,c[i].count); /* v7:126,188 */
        LIT(b,",\"from_ns\":"); u64_json(b,c[i].from); /* v7:126,188 */
        LIT(b,",\"ref\":"); ref_json(b,&c[i].row); /* v7:126,188 */
        LIT(b,",\"source\":"); quoted(b,c[i].source); /* v7:126,188 */
        LIT(b,",\"through_ns\":"); u64_json(b,c[i].through); LIT(b,"}"); /* v7:126,188 */
    } /* v7:126,188 */
    LIT(b,"}"); /* v7:126,188 */
} /* v7:126,188 */

/* v7:98,104,126. Publish each independent local cursor's latest Ref. */
static void source_tips_json(struct bytes *b, const struct journal *j) /* v7:104,126 */
{ /* v7:104,126 */
    LIT(b,"["); /* v7:104,126 */
    bool comma = false; /* v7:104,126 */
    for (unsigned i = 0; i < 3; ++i) { /* v7:104,126 */
        if (!j->sources[i]) /* v7:104,126 */
            continue; /* v7:104,126 */
        if (comma) /* v7:104,126 */
            LIT(b,","); /* v7:104,126 */
        comma = true; /* v7:104,126 */
        LIT(b,"{\"ref\":"); ref_json(b,&j->source_tips[i]); /* v7:104,126 */
        LIT(b,",\"source\":"); quoted(b,j->sources[i]); LIT(b,"}"); /* v7:104,126 */
    } /* v7:104,126 */
    LIT(b,"]"); /* v7:104,126 */
} /* v7:104,126 */

/* v7:126,166-170. Record observed detection independently of its cause.
 * A detection timestamp alone never establishes when the peer died. */
static int peer_loss_row(struct principal_run *p, const struct clock_sample *detected, /* v7:126,166-170 */
                         const struct interval *release, uint64_t no_release_through) /* v7:126,166-170 */
{ /* v7:126,166-170 */
    struct peer_exchange *x = &p->exchange; /* v7:126,166-170 */
    uint64_t detection = detected && detected->seq ? detected->m0 : 0;
    uint64_t begin = release && release->begin.seq ? release->begin.m1 : 0;
    uint64_t release_end = release && release->timed ? release->end.m0 : 0;
    const char *order = "unknown";
    if (detection && ((begin && detection <= begin) ||
                      (!begin && detection <= no_release_through)))
        order = "before_release";
    else if (release_end && x->last_live >= release_end)
        order = "after_release";
    else if (begin && release_end && x->last_live && detection && x->last_live <= detection &&
             x->last_live < release_end && begin < detection)
        order = "overlap";
    struct bytes b = payload_buffer(); /* v7:126,166-170 */
    LIT(&b,"{\"detected\":");
    if (detected && detected->seq) { u64_json(&b,detected->m0); } else { LIT(&b,"null"); } /* v7:126,166-170 */
    LIT(&b,",\"last_live\":"); /* v7:126,166-170 */
    if (x->last_live) /* v7:126,166-170 */
        u64_json(&b,x->last_live); /* v7:126,166-170 */
    else /* v7:126,166-170 */
        LIT(&b,"null"); /* v7:126,166-170 */
    LIT(&b,",\"ordering\":"); quoted(&b,order); /* v7:126,166-170 */
    LIT(&b,",\"release_begin\":"); /* v7:126,166-170 */
    if (release && release->begin.seq) /* v7:126,166-170 */
        u64_json(&b,release->begin.m1); /* v7:126,166-170 */
    else /* v7:126,166-170 */
        LIT(&b,"null"); /* v7:126,166-170 */
    LIT(&b,",\"release_end\":"); /* v7:126,166-170 */
    if (release && release->timed) /* v7:126,166-170 */
        u64_json(&b,release->end.m0); /* v7:126,166-170 */
    else /* v7:126,166-170 */
        LIT(&b,"null"); /* v7:126,166-170 */
    LIT(&b,",\"role\":"); quoted(&b,same_string(p->role,"reader") ? "holder" : "reader"); LIT(&b,"}"); /* v7:126,166-170 */
    struct clock_sample end; /* v7:126,166-170 */
    struct interval append = {0}; /* v7:126,166-170 */
    struct ref ref; /* v7:126,166-170 */
    struct clock_sample origin = detected && detected->seq ? *detected : previous_sample;
    return take_clock(&end) || emit_enrolled(&x->stream,"peer_loss",&b,&origin,&end,true,false,&ref,&append) ? -1 : 0; /* v7:126,166-170 */
} /* v7:126,166-170 */


/* v7:174,184-188. Preserve each returned operand even if a later clock,
 * terminal inspection, reap or durable append was lost. */
static int child_suffix(struct principal_run *p, struct child_account *c,
                        const struct cleanup *cut, const struct clock_sample *end, bool fresh,
                        struct ref *ref)
{
    char raw[8192], expected[128], actual[128];
    struct fields f;
    fields_start(&f,raw,sizeof(raw));
    field_text(&f,"design","v7:174,183-186");
    field_text(&f,"role",c->role);
    if (c->pid > 0) field_int(&f,"pid",c->pid);
    else field_text(&f,"missing_operand","adopted_pid");
    if (c->pidfd >= 0)
        field_int(&f,"pidfd",c->pidfd);
    field_ref(&f,"identity_ref",&c->identity);
    field_ref(&f,"exit_event_ref",&c->exit_event);
    const struct proc_stat *samples[] = {&c->cleanup_before,&c->cleanup_after};
    const char *const sample_keys[] = {"cleanup_proc_before","cleanup_proc_after"};
    for (unsigned i=0; i<2; ++i) {
        const struct proc_stat *sample = samples[i];
        if (!sample->fields_read && !sample->read.attempted) continue;
        char data[512];
        struct fields partial;
        fields_start(&partial,data,sizeof(data));
        if (sample->fields_read) field_uint(&partial,"pid",sample->pid);
        if (sample->fields_read > 1) field_int(&partial,"state",sample->state);
        if (sample->read.attempted) field_int(&partial,"read_result",sample->read.raw);
        if (sample->fields_read > 2) field_uint(&partial,"ppid",sample->ppid);
        if (sample->fields_read > 3) field_uint(&partial,"start_ticks",sample->ticks);
        LIT(&partial.data,"]");
        if (partial.data.error) return -1;
        put(field_value(&f,sample_keys[i]),partial.data.p,partial.data.used);
        LIT(&f.data,"}");
    }
    if (c->stop_pending) {
        field_int(&f,"outstanding_wait_status",c->raw_stop);
        field_ref(&f,"outstanding_stop_ref",&c->outstanding);
    }
    field_text(&f,"phase",c->reaped ? "reaped" : c->inspected ? "terminal" :
               c->stop_pending ? "stopped" : c->kill_attempted ? "signal_attempted" :
               c->identity.seq ? "registered" : c->pid > 0 ? "pending_identity" : "pending_adoption");
    field_uint(&f,"cleanup_deadline_ns",cut->until);
    field_ref(&f,"terminal_ref",&c->terminal);
    field_ref(&f,"reap_ref",&c->reap);
    if (c->kill_call.returned) {
        field_int(&f,"signal_rc",c->kill_call.rc);
        if (c->kill_call.error) field_int(&f,"signal_errno",c->kill_call.error);
    }
    if (c->handle_call.returned) {
        field_int(&f,"pidfd_open_rc",c->handle_call.rc);
        if (c->handle_call.error) field_int(&f,"pidfd_open_errno",c->handle_call.error);
    }
    field_text(&f,"target",c->role);
    if (c->cleanup_poll.returned && !c->cleanup_poll.error)
        field_int(&f,"cleanup_revents",c->cleanup_revents);
    if (c->adoption_wait.returned) {
        field_int(&f,"adoption_wait_rc",c->adoption_wait.rc);
        if (c->adoption_wait.error)
            field_int(&f,"adoption_wait_errno",c->adoption_wait.error);
        else
            field_int(&f,"adoption_si_pid",c->adoption_status.si_pid);
        if (!c->adoption_wait.error && c->adoption_status.si_pid) {
            field_int(&f,"adoption_si_code",c->adoption_status.si_code);
            field_int(&f,"adoption_si_status",c->adoption_status.si_status);
        }
    }
    if (c->inspect_call.returned && c->inspect_call.error)
        field_int(&f,"waitid_errno",c->inspect_call.error);
    wait_fields(&f,c);
    if (c->reap_call.returned && c->reap_call.rc > 0)
        field_int(&f,"raw_status",c->status);
    const struct interval *calls[] = {&c->handle_call,&c->kill_call,&c->continuation,
                                       &c->inspect_call,&c->reap_call,&c->cleanup_poll,&c->cleanup_proc};
    const char *const ops[] = {"pidfd_open","pidfd_send_signal",
        c->continuation_request == PTRACE_SYSCALL ? "PTRACE_SYSCALL" : "PTRACE_CONT","waitid","waitpid","poll","proc_stat"};
    unsigned latest = 0;
    for (unsigned i = 1; i < sizeof(calls)/sizeof(calls[0]); ++i)
        if (calls[i]->begin.seq > calls[latest]->begin.seq)
            latest = i;
    const struct interval *io = calls[latest];
    if (io->begin.seq) {
        field_text(&f,"last_operation",ops[latest]);
        interval_fields(&f,io);
    }
    field_ref(&f,"last_peer_ref",&p->exchange.peer_verified);
    struct bytes e={.p=expected,.cap=sizeof(expected)}, a={.p=actual,.cap=sizeof(actual)};
    struct refusal loss = {.class_id="B2",.predicate=c->terminal.seq ? "reap" : "terminal",
        .operation=io->begin.seq ? ops[latest] : c->inspected ? "waitpid" : "waitid",.source=p->role,.cut="cleanup",
        .last_good=&p->journal.tip,.last_cursor=p->journal.tip.cursor,.known_interval=true,
        .unknown_from=io->timed ? io->end.m0 : cut->began,.unknown_through=end->m1,.open_interval=!fresh,
        .returned=io->returned,.rc=io->rc,.error=io->error};
    if (c->wait_fault.class_id) {
        loss.class_id = c->wait_fault.class_id;
        loss.returned = c->contradiction_call.returned;
        loss.rc = c->contradiction_call.rc;
        loss.error = c->contradiction_call.error;
        loss.predicate = c->wait_fault.predicate;
        field_text(&f,"source_line",c->wait_fault.site);
        abi_integer_json(&e,c->wait_fault.expected); abi_integer_json(&a,c->wait_fault.actual);
        loss.expected=(struct view){e.p,e.used}; loss.actual=(struct view){a.p,a.used};
        if (c->wait_fault.expected_bytes && c->wait_fault.actual_bytes) {
            loss.expected = (struct view){c->wait_fault.expected_json,c->wait_fault.expected_bytes};
            loss.actual = (struct view){c->wait_fault.actual_json,c->wait_fault.actual_bytes};
        }
    }
    LIT(&f.data,"]");
    loss.known = (struct view){raw,f.data.used};
    return f.data.error ? -1 : refusal_record(&p->exchange.stream,c->wait_fault.class_id != NULL,
                                              &loss,end,ref);
}

/* v7:45,126,186-188. Keep each shutdown lookup and its failure independent. */
struct shutdown_checks {
    char encoded[2][3072];
    struct view value[2];
    struct comparison_fault problem[2];
    struct native_failure native[2];
    int error[2];
};

static bool check_budget(uint64_t until, unsigned i)
{
    uint64_t now;
    if (clock_word(CLOCK_MONOTONIC,&now)) return false;
    if (now >= until) {
        EXPIRED(i ? "name_recheck" : "fd_recheck",now,until);
        return false;
    }
    return true;
}

static void finish_check(struct shutdown_checks *checks, unsigned i, const struct bytes *b, int rc)
{
    if (!rc && !b->error) checks->value[i] = (struct view){b->p,b->used};
    else {
        checks->problem[i] = fault;
        checks->native[i] = last_native_failure;
        checks->error[i] = b->error ? b->error : errno;
    }
}

static void refusal_shutdown(struct principal_run *p, const struct cleanup *cut,
                             struct child_account **children, size_t n, const char *gate,
                             const struct shutdown_checks *checks)
{
    if (!p->exchange.stream.journal || p->journal.poisoned || p->journal.fd < 0)
        return;
    struct clock_sample end;
    bool fresh;
    end = disarm_clock(&fresh);
    if (!end.seq)
        return;
    struct ref uncovered[16];
    size_t gaps = 0;
    bool killed = false;
    const struct ref *exit = NULL;
    uint64_t exit_ns = 0;
    for (size_t i = 0; i < n; ++i) {
        struct child_account *c = children[i];
        if (c->pid <= 0 && !c->adoption_wait.begin.seq && !c->inspect_call.begin.seq)
            continue;
        killed |= c->kill_attempted;
        if (same_string(c->role,"subject") && c->terminal.seq && !c->wait_fault.class_id) {
            exit = &c->terminal; exit_ns = c->owner_read.timed ? c->owner_exit_ns : c->inspect_call.end.m0;
        }
        if (c->wait_fault.class_id) {
            if (!child_suffix(p,c,cut,&end,fresh,&uncovered[gaps])) ++gaps;
        }
        if (!c->terminal.seq || !c->reap.seq) {
            struct comparison_fault contradiction = c->wait_fault;
            c->wait_fault = (struct comparison_fault){0};
            if (!child_suffix(p,c,cut,&end,fresh,&uncovered[gaps])) ++gaps;
            c->wait_fault = contradiction;
        }
    }
    const char *const missing[] = {"fd_recheck","name_recheck","count_coverage"};
    for (unsigned i=0; i<3; ++i) {
        if (i < 2 && checks->value[i].p) continue;
        if (i < 2 && (checks->problem[i].class_id || checks->problem[i].predicate || checks->native[i].op)) {
            if (!record_fault(p,&checks->problem[i],&checks->native[i],&last_completed,
                              checks->error[i],&end,cut,&uncovered[gaps])) ++gaps;
        }
        char raw[1536];
        struct fields known;
        fields_start(&known,raw,sizeof(raw));
        field_text(&known,"design","v7:45,126,186-188");
        field_uint(&known,"cleanup_deadline_ns",cut->until);
        field_ref(&known,"last_peer_ref",&p->exchange.peer_verified);
        field_ref(&known,"arm_ref",&p->exchange.transfer.arm);
        field_text(&known,"target",p->role);
        LIT(&known.data,"]");
        struct refusal f = {.class_id="B4",.predicate=missing[i],.operation="shutdown",
            .source=p->role,.cut="cleanup",.last_good=&p->journal.tip,.last_cursor=p->journal.tip.cursor,
            .known={raw,known.data.used},.known_interval=true,.unknown_from=cut->began,
            .unknown_through=end.m1,.open_interval=!fresh};
        if (!known.data.error && !refusal_record(&p->exchange.stream,false,&f,&end,&uncovered[gaps]))
            ++gaps;
    }
    const struct peer_exchange *x = &p->exchange;
    bool reader = same_string(p->role,"reader");
    const struct ref *refs[] = {&x->close_return,&x->transfer.consume,exit,
                                 reader ? &x->transfer.held : &x->held_sample,&x->release_ref};
    const char *const names[] = {"close_successes","consumed","exits","held_entries","release_resumes"};
    uint64_t bounds[] = {x->close_return_ns,x->transfer.consumed_ns,exit_ns,
                         reader ? x->transfer.stop_ns : x->held_sample_ns,
                         x->release.timed ? x->release.end.m0 : 0};
    const bool reader_exit = exit ? same_string(exit->writer,"reader") : reader;
    const char *const sources[] = {"reader_wait","holder_control",reader_exit ? "reader_control" : "holder_control",
                                   reader ? "reader_wait" : "holder_proc_pidfd","reader_control"};
    struct bytes b = payload_buffer();
    LIT(&b,"{\"counts\":{");
    for (size_t i=0; i<5; ++i) {
        if (i) LIT(&b,",");
        quoted(&b,names[i]); LIT(&b,":{\"count\":");
        /* Only a positively sourced event proves a count over its covered prefix. */
        bool proved = refs[i] && refs[i]->seq && (i != 4 || (!x->release.error && x->release.returned));
        if (i == 1 && reader)
            proved = x->checks[0].seq && x->transfer.consume.seq;
        if (i == 4 && x->release.returned && !x->release.error)
            proved = true;
        bool zero = i == 4 && cut->disarm.seq &&
                    ((reader && !x->release_issued) || (x->release.returned && x->release.rc < 0));
        if (proved) { LIT(&b,"1"); } else if (zero) { LIT(&b,"0"); } else { LIT(&b,"null"); }
        LIT(&b,",\"from_ns\":");
        if (x->transfer.run_start) { u64_json(&b,x->transfer.run_start); } else { LIT(&b,"null"); }
        LIT(&b,",\"ref\":");
        if (proved && refs[i] && refs[i]->seq) { ref_json(&b,refs[i]); }
        else if (zero || (proved && i == 4 && cut->disarm.seq)) { ref_json(&b,&cut->disarm); }
        else { LIT(&b,"null"); }
        LIT(&b,",\"source\":"); quoted(&b,sources[i]);
        LIT(&b,",\"through_ns\":");
        if (proved && bounds[i]) { u64_json(&b,bounds[i]); }
        else if (zero) { u64_json(&b,end.m0); } else { LIT(&b,"null"); }
        LIT(&b,"}");
    }
    LIT(&b,"},\"cut\":\"cleanup\",\"end_ns\":");
    struct clock_sample done;
    bool finished = !take_clock(&done);
    if (finished) { u64_json(&b,done.m0); } else { LIT(&b,"null"); }
    LIT(&b,",\"fd_recheck\":"); value_or_null(&b,checks->value[0]);
    LIT(&b,",\"gate_disposition\":"); quoted(&b,gate);
    LIT(&b,",\"kill_disposition\":"); quoted(&b,killed ? "attempted" : "none");
    LIT(&b,",\"name_recheck\":"); value_or_null(&b,checks->value[1]);
    LIT(&b,",\"source_tips\":"); source_tips_json(&b,&p->journal);
    LIT(&b,",\"uncovered\":[");
    for (size_t i=0; i<gaps; ++i) {
        if (i) LIT(&b,",");
        ref_json(&b,&uncovered[i]);
    }
    LIT(&b,"],\"wait_refs\":[");
    bool comma = false;
    for (size_t i=0; i<n; ++i) {
        const struct ref *waits[] = {&children[i]->terminal,&children[i]->reap};
        for (size_t k=0; k<2; ++k) {
            if (!waits[k]->seq) continue;
            if (comma) LIT(&b,",");
            ref_json(&b,waits[k]); comma = true;
        }
    }
    LIT(&b,"]}");
    struct interval append={0};
    struct ref ref;
    if (finished) {
        emit_enrolled(&p->exchange.stream,"shutdown",&b,&end,&done,false,false,&ref,&append);
    } else {
        /* v7:36,70,126-127,186-188. A missing shutdown clock has no end_ns.
         * Preserve the complete available shutdown projection in missing. */
        char raw[32768];
        struct fields partial;
        fields_start(&partial,raw,sizeof(raw));
        field_text(&partial,"design","v7:126-127,186-188");
        field_uint(&partial,"cleanup_deadline_ns",cut->until);
        field_text(&partial,"target","shutdown_end_ns");
        put(field_value(&partial,"shutdown_projection"),b.p,b.used); LIT(&partial.data,"}]");
        struct refusal row = {.class_id="B1",.predicate="shutdown_end_ns",.operation="clock_gettime",
            .source=p->role,.cut="cleanup",.known={raw,partial.data.used},.last_good=&p->journal.tip,
            .last_cursor=p->journal.tip.cursor,.known_interval=true,.unknown_from=end.m0,.open_interval=true};
        if (last_native_failure.op && same_string(last_native_failure.op,"clock_gettime")) {
            row.returned = true; row.rc = -1; row.error = (int)-last_native_failure.raw;
        }
        if (!b.error && !partial.data.error) refusal_record(&p->exchange.stream,false,&row,&end,&ref);
    }
}

/* design choice: v7:114,129-131,139. Obtain the registered writer slots from the
 * driver's last shared cut. At holder close the reader has already been
 * reaped. Its original must have zero matching writable slots. */
static int closing_owners(struct principal_run *p, struct original_owner owners[3]) /* v7:114,129-131,139 */
{ /* v7:114,129-131,139 */
    int run = run_directory(NULL); /* v7:114,129-131,139 */
    struct ref inventory; /* v7:114,129-131,139 */
    struct view ids; /* v7:114,129-131,139 */
    uint64_t until = p->exchange.transfer.run_start+UINT64_C(10000000000); /* v7:114,129-131,139 */
    if (run < 0 ||
            find_row_by(run,"driver","writer_inventory","cut","pre_release",NULL,0,true, &p->binding,until,&inventory) ||
            member(peer_record.data,"original_ids",&ids) ||
            OUTSIDE("F1",ids.n,<,2) ||
            OUTSIDE("F1",ids.p[0],!=,'[')) /* v7:114,129-131,139 */
        return -1; /* v7:114,129-131,139 */
    int fd = fd_open(run,"commands.jsonl",READONLY); /* v7:114,129-131,139 */
    struct original_pin driver = {0}; /* v7:114,129-131,139 */
    struct stat st; /* v7:114,129-131,139 */
    if (fd < 0 || fd_stat(fd,&st) || local_mount(fd,&driver.mount) || fd_close(fd) || fd_close(run)) /* v7:114,129-131,139 */
        return -1; /* v7:114,129-131,139 */
    driver.dev = st.st_dev; /* v7:114,129-131,139 */
    driver.ino = st.st_ino; /* v7:114,129-131,139 */
    struct input list = {ids.p+1,ids.p+ids.n-1}; /* v7:114,129-131,139 */
    const char *const roles[] = {"driver","holder","reader"}; /* v7:114,129-131,139 */
    for (unsigned i = 0; i < 3; ++i) { /* v7:114,129-131,139 */
        struct view item; /* v7:114,129-131,139 */
        uint64_t slot; /* v7:114,129-131,139 */
        if ((i && (delimiter(&list,','))) || scan_value(&list,0,&item)) /* v7:114,129-131,139 */
            return invalid(EBADMSG); /* v7:114,129-131,139 */
        unsigned j; /* v7:114,129-131,139 */
        for (j = 0; j < 3; ++j) /* v7:114,129-131,139 */
            if (matches_text(item,"role",roles[j])) /* v7:114,129-131,139 */
                break; /* v7:114,129-131,139 */
        if (OUTSIDE("F1",j,>=,3) ||
            OUTSIDE("F1",(owners[j].role != NULL),!=,0) ||
            uint_field(item,"number",&slot) ||
            OUTSIDE("F1",slot,>,INT_MAX)) /* v7:114,129-131,139 */
            return invalid(EPROTO); /* v7:114,129-131,139 */
        struct original_owner *o = &owners[j]; /* v7:114,129-131,139 */
        o->role = roles[j]; /* v7:114,129-131,139 */
        o->number = slot; /* v7:114,129-131,139 */
        bool self = same_string(p->role,o->role); /* v7:114,129-131,139 */
        o->open = self || j == 0 || same_string(p->role,"reader"); /* v7:114,129-131,139 */
        const struct original_pin *expected = self ? &p->journal.pin : (j == 0 ? &driver : &p->exchange.peer_pin); /* v7:114,129-131,139 */
        if (uint_field(item,"dev",&o->pin.dev) ||
            uint_field(item,"ino",&o->pin.ino) ||
            uint_field(item,"mnt_id",&o->pin.mount) ||
            OUTSIDE("F1",o->pin.dev,!=,expected->dev) ||
            OUTSIDE("F1",o->pin.ino,!=,expected->ino) ||
            OUTSIDE("F1",o->pin.mount,!=,expected->mount) ||
            (self && OUTSIDE("F1",o->number,!=,p->journal.fd))) /* v7:114,129-131,139 */
            return invalid(ESTALE); /* v7:114,129-131,139 */
    } /* v7:114,129-131,139 */
    return OUTSIDE("F1",(size_t)(list.end-list.p),!=,0) ? invalid(EBADMSG) : 0; /* v7:114,129-131,139 */
} /* v7:114,129-131,139 */

/* v7:104,114-115,126,129-131. Finish the journal while the other owner
 * is parked. Retain the last pre-close inventory as the final row. */
static int final_original(struct principal_run *p, struct bytes *shutdown, /* v7:115,126,129-131 */
                          const struct clock_sample *begin) /* v7:115,126,129-131 */
{ /* v7:115,126,129-131 */
    struct clock_sample end; /* v7:115,126,129-131 */
    struct interval append = {0}; /* v7:115,126,129-131 */
    struct ref shut, last; /* v7:115,126,129-131 */
    if (take_clock(&end) || /* v7:115,126,129-131 */
        emit_enrolled(&p->exchange.stream,"shutdown",shutdown,begin,&end,false,false,&shut,&append)) /* v7:115,126,129-131 */
        return -1; /* v7:115,126,129-131 */
    struct original_owner owners[3] = {0}; /* v7:115,126,129-131 */
    struct custody_cut cut = {0}; /* v7:115,126,129-131 */
    if (closing_owners(p,owners) || creation_inventory(p->self,p->role,owners,3,&cut)) /* v7:115,126,129-131 */
        return -1; /* v7:115,126,129-131 */
    struct bytes b = payload_buffer(); /* v7:115,126,129-131 */
    LIT(&b,"{\"barrier_ref\":"); ref_json(&b,&shut); /* v7:115,126,129-131 */
    LIT(&b,",\"cut\":\"pre_close\",\"enum_call\":"); /* v7:115,126,129-131 */
    inventory_call_json(&b,&cut.enumeration,"getdents64",p->role,"pre_close",&cut.inventory); /* v7:115,126,129-131 */
    LIT(&b,",\"list_sha256\":"); quoted(&b,cut.list_digest); /* v7:115,126,129-131 */
    LIT(&b,",\"observer\":"); birth_json(&b,&p->self->birth); /* v7:115,126,129-131 */
    LIT(&b,",\"original_ids\":["); /* v7:115,126,129-131 */
    bool comma = false; /* v7:115,126,129-131 */
    for (unsigned i = 0; i < 3; ++i) { /* v7:115,126,129-131 */
        const struct original_owner *owner = &owners[i]; /* v7:115,126,129-131 */
        if (!owner->open) /* v7:115,126,129-131 */
            continue; /* v7:115,126,129-131 */
        if (comma) /* v7:115,126,129-131 */
            LIT(&b,","); /* v7:115,126,129-131 */
        comma = true; /* v7:115,126,129-131 */
        LIT(&b,"{\"dev\":"); u64_json(&b,owner->pin.dev); /* v7:115,126,129-131 */
        LIT(&b,",\"ino\":"); u64_json(&b,owner->pin.ino); /* v7:115,126,129-131 */
        LIT(&b,",\"mnt_id\":"); u64_json(&b,owner->pin.mount); /* v7:115,126,129-131 */
        LIT(&b,",\"number\":"); u64_json(&b,owner->number); /* v7:115,126,129-131 */
        LIT(&b,",\"role\":"); quoted(&b,owner->role); LIT(&b,"}"); /* v7:115,126,129-131 */
    } /* v7:115,126,129-131 */
    LIT(&b,"]"); /* v7:115,126,129-131 */
    LIT(&b,",\"slot_count\":"); u64_json(&b,cut.inventory.count); /* v7:115,126,129-131 */
    LIT(&b,",\"slots\":"); slots_json(&b,&cut.inventory); /* v7:115,126,129-131 */
    LIT(&b,",\"target_birth\":"); birth_json(&b,&p->self->birth); /* v7:115,126,129-131 */
    LIT(&b,",\"target_role\":"); quoted(&b,p->role); LIT(&b,"}"); /* v7:115,126,129-131 */
    struct interval file = {0}, dir = {0}; /* v7:115,126,129-131 */
    if (emit_enrolled(&p->exchange.stream,"writer_inventory",&b,&cut.enumeration.begin, /* v7:115,126,129-131 */
                      &cut.enumeration.end,false,false,&last,&append) || /* v7:115,126,129-131 */
        sync_call(p->journal.fd,&file) || sync_call(p->journal.dir,&dir)) /* v7:115,126,129-131 */
        return -1; /* v7:115,126,129-131 */
    struct close_delivery delivery; /* v7:115,126,129-131 */
    return close_original(&p->journal,&cut,&delivery); /* v7:115,126,129-131 */
} /* v7:115,126,129-131 */

/* v7:28,100,113,143. Project only the registered birth from the named row. */
static int birth_field(struct view object, const char *key, struct birth *birth) /* v7:98-100 */
{ /* v7:98-100 */
    struct view child; /* v7:98-100 */
    if (member(object,key,&child) ||
            text_field(child,"cred_source","proc_status_real") ||
            uint_field(child,"pid",&birth->pid) ||
            uint_field(child,"uid",&birth->uid) ||
            uint_field(child,"gid",&birth->gid) ||
            uint_field(child,"start_ticks",&birth->ticks) ||
            digest_field(child,"exe_sha256",birth->digest) ||
            OUTSIDE("F2",birth->pid,==,0) ||
            OUTSIDE("F4",birth->pid,>,INT_MAX)) /* v7:98-100 */
        return invalid(EBADMSG); /* v7:98-100 */
    return 0; /* v7:98-100 */
} /* v7:98-100 */

/* v7:143-147,158,168. A ready peer pidfd vetoes the pending operation;
 * no packet is consumed at the listening or held-entry cut. */
/* v7:174-185. A cleanup handle is bound only to the holder's own
 * unreaped creation return, including a zombie that no longer has exe. */
static int bind_owned_cleanup(struct startup *self, struct child_account *c, /* v7:174-185 */
                              struct proc_stat *first, struct proc_stat *last) /* v7:174-185 */
{ /* v7:174-185 */
    *first = (struct proc_stat){0};
    *last = (struct proc_stat){0};
    int proc = direct_proc(c->pid); /* v7:174-185 */
    if (proc < 0) /* v7:174-185 */
        return -1; /* v7:174-185 */
    struct stat ns; /* v7:174-185 */
    int rc = proc_stat(proc,first) || OUTSIDE("F2",first->pid,!=,(uint64_t)c->pid) ||
             (c->ticks_verified && OUTSIDE("F2",first->ticks,!=,c->ticks)) ||
             OUTSIDE("F2",first->ppid,!=,(uint64_t)self->pid) || stat_at(proc,"ns/pid",&ns) ||
             OUTSIDE("F2",ns.st_ino,!=,self->pidns);
    if (!rc) { /* v7:174-185 */
        if (take_clock(&c->handle_call.begin)) /* v7:174-185 */
            rc = -1; /* v7:174-185 */
        else { /* v7:174-185 */
            long native = K2(pidfd_open,c->pid,0); /* v7:174-185 */
            c->pidfd = native < 0 ? -1 : (int)native; /* v7:174-185 */
            rc = end_call(&c->handle_call,native); /* v7:174-185 */
        } /* v7:174-185 */
    } /* v7:174-185 */
    if (!rc) /* v7:174-185 */
        rc = proc_stat(proc,last) || OUTSIDE("F2",last->pid,!=,first->pid) ||
             OUTSIDE("F2",last->ppid,!=,first->ppid) || OUTSIDE("F2",last->ticks,!=,first->ticks); /* v7:174-185 */
    long closed = K1(close,proc); /* v7:174-185 */
    c->cleanup_before = *first;
    c->cleanup_after = *last;
    if (rc && c->pidfd >= 0) {
        K1(close,c->pidfd);
        c->pidfd = -1;
    }
    if (rc && fault.class_id) c->wait_fault = fault;
    return rc ? -1 : (int)result(closed);
} /* v7:174-185 */

/* v7:126-127,180-186. The positive WNOWAIT is still outstanding.
 * Journal the actual adoption operands without inventing an exe digest
 * for a zombie or using the reader's reap as the helper identity. */
static int adoption_ref(struct principal_run *p, struct child_account *c, /* v7:126-127,180-185 */
                        const struct proc_stat *first, const struct proc_stat *last) /* v7:126-127,180-185 */
{ /* v7:126-127,180-185 */
    struct ref native; /* v7:126-127,180-185 */
    if (native_row(p,"pidfd_open",c->role,"adoption",&c->handle_call,&native)) /* v7:126-127,180-185 */
        return -1; /* v7:126-127,180-185 */
    char raw[3072];
    struct fields known;
    fields_start(&known,raw,sizeof(raw));
    field_text(&known,"design","v7:174,181-185");
    field_uint(&known,"pid",first->pid);
    field_uint(&known,"ppid",last->ppid);
    field_uint(&known,"start_ticks",last->ticks);
    field_uint(&known,"pidns_ino",p->self->pidns);
    field_int(&known,"pidfd_number",c->pidfd);
    if (c->adoption_wait.timed) {
        call_json(field_value(&known,"adoption_wait"),&c->adoption_wait,"waitid",c->role,"adoption");
        LIT(&known.data,"}");
        field_int(&known,"si_pid",c->adoption_status.si_pid);
        field_int(&known,"si_code",c->adoption_status.si_code);
        field_int(&known,"si_status",c->adoption_status.si_status);
    }
    field_ref(&known,"pending_child_ref",&c->identity);
    field_text(&known,"target",c->role);
    LIT(&known.data,"]");
    struct refusal f = {.class_id="B2",.predicate="unregistered_birth",.source=p->role,
        .cut="adoption",.operation="pidfd_open",.known={raw,known.data.used},.last_good=&native,
        .last_cursor=native.cursor,.returned=true,.rc=c->handle_call.rc,
        .known_interval=true,.unknown_from=c->handle_call.begin.m1,.unknown_through=c->handle_call.end.m0};
    return known.data.error ? -1 :
        refusal_record(&p->exchange.stream,false,&f,&c->handle_call.end,&c->identity);
} /* v7:126-127,180-185 */

static int await_readable(int fd, int peer, uint64_t until)
{
    struct pollfd fds[] = {{.fd=fd,.events=POLLIN},{.fd=peer,.events=POLLIN}};
    for (;;) {
        struct interval call = {0};
        if (take_clock(&call.begin))
            return -1;
        if (call.begin.m1 >= until) {
            loss_detection = call.begin;
            loss_operation = "ppoll";
            loss_cutoff = until;
            return EXPIRED("receive_packet",call.begin.m1,until);
        }
        uint64_t left = until-call.begin.m1;
        struct timespec timeout = {.tv_sec=left/1000000000,.tv_nsec=left%1000000000};
        long raw = K5(ppoll,fds,2,&timeout,NULL,0);
        int ended = end_call(&call,raw);
        if (call.timed && raw == -EINTR) {
            last_native_failure = (struct native_failure){0};
            continue;
        }
        if (!ended && raw > 0 && !fds[1].revents &&
            !(fds[0].revents & (POLLHUP|POLLERR|POLLNVAL)) && (fds[0].revents & POLLIN))
            return 0;
        loss_operation = "ppoll";
        loss_cutoff = until;
        loss_call = call;
        if (call.timed)
            loss_detection = call.end;
        channel_loss = raw > 0 && (fds[1].revents || (fds[0].revents & (POLLHUP|POLLERR)));
        return ended ? -1 : unavailable_at("readable_peer","ppoll",SOURCE_SITE,raw ? EPIPE : ETIMEDOUT,true,raw,0);
    }
}

#ifndef D3A_READER
/* v7:26-28,180. Only the holder can create, permit or abandon the gate.
 * Write is one-shot even if its completion is ambiguous. */
struct gate_owner {
    int read, write;
    struct stat identity;
    uint64_t permits;
    bool write_attempted;
    struct interval create_call, read_close, write_call, write_close, forwarded_close[2];
    struct birth helper_birth;
    struct child_account descendants[2];
};

int make_gate(struct gate_owner *g, const struct startup *s)
{
    if (OUTSIDE("F4",s->subreaper,!=,1))
        return invalid(EPROTO);
    int ends[2] = {-1,-1};
    if (take_clock(&g->create_call.begin) || end_call(&g->create_call,K2(pipe2,ends,O_CLOEXEC)))
        return -1;
    g->read = ends[0];
    g->write = ends[1];
    /* v7:26. Only the read end is eligible for the reader exec. */
    if (result(K3(fcntl,g->read,F_SETFD,0)) < 0)
        return -1;
    struct stat reader;
    if (fd_stat(g->read,&reader) || fd_stat(g->write,&g->identity))
        return -1;
    long r = result(K3(fcntl,g->read,F_GETFL,0)), w = result(K3(fcntl,g->write,F_GETFL,0));
    long wfd = result(K3(fcntl,g->write,F_GETFD,0));
    if (r < 0 ||
            w < 0 ||
            wfd < 0)
        return -1;
    if (OUTSIDE("F4",(reader.st_mode & S_IFMT),!=,S_IFIFO) ||
            OUTSIDE("F4",reader.st_dev,!=,g->identity.st_dev) ||
            OUTSIDE("F4",reader.st_ino,!=,g->identity.st_ino) ||
            OUTSIDE("F4",(r & (O_ACCMODE|O_NONBLOCK)),!=,O_RDONLY) ||
            OUTSIDE("F4",(w & (O_ACCMODE|O_NONBLOCK)),!=,O_WRONLY) ||
            !(wfd & FD_CLOEXEC))
        return invalid(EPROTO);
    return 0;
}

static int close_gate_writer(struct gate_owner *g)
{
    if (g->write < 0)
        return MISSING("gate_writer","close",EBADF);
    if (take_clock(&g->write_close.begin))
        return -1;
    long rc = K1(close,g->write);
    g->write = -1;
    return end_call(&g->write_close,rc);
}

int abandon_gate(struct gate_owner *g)
{
    return close_gate_writer(g);
}

struct helper_registration {
    pid_t pid, parent;
    uint64_t ticks, pidns, mntns;
    dev_t image_dev;
    ino_t image_ino;
    struct slot pipe;
};

static bool registered_handle(const struct bound_task *h, const struct helper_registration *reg)
{
    const struct task_view *v = &h->after;
    if (h->handle < 0 || !h->open.returned || v->poll_rc < 0) {
        MISSING("registered_pidfd","permit_gate",ENODATA);
        return false;
    }
    if (v->poll_rc || v->revents) {
        unavailable_at("live_helper","poll",SOURCE_SITE,ESRCH,true,v->poll_rc,0);
        return false;
    }
    return !(OUTSIDE("F2",h->open.rc,!=,h->handle) ||
             OUTSIDE("F2",h->before.pid,!=,reg->pid) ||
             OUTSIDE("F2",h->before.ppid,!=,reg->parent) ||
             OUTSIDE("F2",h->before.ticks,!=,reg->ticks) ||
             OUTSIDE("F2",v->stat.pid,!=,reg->pid) ||
             OUTSIDE("F2",v->tid,!=,v->stat.pid) ||
             OUTSIDE("F2",v->stat.ppid,!=,reg->parent) ||
             OUTSIDE("F2",v->stat.ticks,!=,reg->ticks) ||
             OUTSIDE("F2",v->pidns,!=,reg->pidns) ||
             OUTSIDE("F2",v->mntns,!=,reg->mntns) ||
             OUTSIDE("F2",v->exe.st_dev,!=,reg->image_dev) ||
             OUTSIDE("F2",v->exe.st_ino,!=,reg->image_ino));
}

/* Caller resolves the driver's handle record against its original, and
 * the inventoried gate writer against the same pipe, before this cut. */
int permit_gate(struct gate_owner *g, const struct helper_registration *reg,
                const struct bound_task *local, const struct ref *driver,
                const struct custody_cut *holder_slots, const struct custody_cut *helper_slots,
                int reader_dir, const struct original_pin *pin, const struct ref *checkpoint,
                const struct binding *binding)
{
    if (ABSENT(g->write >= 0,"gate_writer") ||
            OUTSIDE("F4",g->read,>=,0) ||
            OUTSIDE("F4",g->write_attempted,!=,0) ||
            OUTSIDE("F4",g->permits,!=,0) ||
            !registered_handle(local,reg) ||
            (ABSENT(driver->seq,"driver_handle") ||
            OUTSIDE("F4",str_length(driver->writer),!=,6) || differs_bytes(driver->writer,"driver",6,SOURCE_SITE)) ||
            OUTSIDE("F4",holder_slots->after.pid,!=,binding->holder.pid) ||
            OUTSIDE("F4",helper_slots->after.pid,!=,(uint64_t)reg->pid) ||
            OUTSIDE("F4",helper_slots->after.ticks,!=,reg->ticks) ||
            (OUTSIDE("F4",str_length(checkpoint->writer),!=,6) || differs_bytes(checkpoint->writer,"reader",6,SOURCE_SITE)))
        return invalid(EPROTO);
    const struct inventory *inv = &holder_slots->inventory;
    size_t writers = 0;
    for (size_t i = 0; i < inv->sampled; ++i) {
        const struct slot *s = &inv->slots[i];
        if (s->target.st_dev == g->identity.st_dev && s->target.st_ino == g->identity.st_ino &&
            (s->flags & O_ACCMODE) != O_RDONLY) {
            ++writers;
            if (OUTSIDE("F4",s->number,!=,g->write) ||
            OUTSIDE("F4",s->cloexec,!=,1) ||
            OUTSIDE("F4",(s->flags & O_ACCMODE),!=,O_WRONLY))
                return invalid(EPROTO);
        }
    }
    if (OUTSIDE("F4",writers,!=,1) ||
            OUTSIDE("F4",helper_slots->inventory.count,!=,2) ||
            differs_slot(&helper_slots->inventory.slots[0],&reg->pipe,SOURCE_SITE) ||
            OUTSIDE("F4",reg->pipe.number,!=,3) ||
            OUTSIDE("F4",reg->pipe.target.st_dev,!=,g->identity.st_dev) ||
            OUTSIDE("F4",reg->pipe.target.st_ino,!=,g->identity.st_ino) ||
            OUTSIDE("F4",(reg->pipe.flags & O_ACCMODE),!=,O_RDONLY))
        return invalid(EPROTO);
    struct readback rb = {0};
    if (resolve_original(reader_dir,pin,checkpoint,binding,"checkpoint",&rb,&peer_record) ||
        text_field(peer_record.data,"cut","start"))
        return -1;
    /* v7:28,129. Both registrations and the durable start checkpoint
     * were checked before entrance. Check liveness again on departure. */
    if (park_at_cut("pre_gate_permit",&holder_slots->inventory,NULL))
        return -1;
    short ready;
    if (park_peer < 0) return MISSING("registered_reader_handle","permit_gate",ENODATA);
    const int handles[] = {park_peer,local->handle};
    for (unsigned i=0; i<2; ++i) {
        int rc = poll_handle(handles[i],&ready);
        if (rc < 0) return -1;
        if (rc || ready)
            return missing_live_poll(i ? "live_helper" : "live_reader",SOURCE_SITE,handles[i],rc,ready);
    }
    unsigned char permit = 0xa5;
    /* v7:28,180. Capture EPIPE if the last reader dies during the call. */
    struct sigaction_amd64 ignored = {.handler=(unsigned long)SIG_IGN}, previous;
    if (result(K4(rt_sigaction,SIGPIPE,&ignored,&previous,sizeof(ignored.mask))) < 0 ||
            take_clock(&g->write_call.begin))
        return -1;
    g->write_attempted = true;
    long n = K3(write,g->write,&permit,1);
    if (n == 1)
        ++g->permits;
    int rc = end_call(&g->write_call,n);
    int saved = errno;
    long restore = K4(rt_sigaction,SIGPIPE,&previous,0,sizeof(ignored.mask));
    int close_rc = close_gate_writer(g);
    if (result(restore) < 0)
        return -1;
    if (rc)
        return invalid(saved);
    if (OUTSIDE("F1",n,!=,1))
        return measured_native("write",n);
    return close_rc;
}

/* v7:26,28,96,114,129. Retain the complete gate cut (including the
 * origin clock and birth) until opening the holder original is safe. */
static int pre_reader_create(const struct startup *self, struct gate_owner *gate,
                             struct custody_cut *cut)
{
    struct original_owner owner = {.role="holder",.number=gate->write,.open=true,.gate=true};
    owner.pin.dev = gate->identity.st_dev;
    owner.pin.ino = gate->identity.st_ino;
    if (local_mount(gate->write,&owner.pin.mount) ||
        creation_inventory(self,"holder",&owner,1,cut))
        return -1;
    unsigned ends = 0;
    for (size_t i = 0; i < cut->inventory.sampled; ++i) {
        const struct slot *s = &cut->inventory.slots[i];
        if (s->target.st_dev != owner.pin.dev || s->target.st_ino != owner.pin.ino)
            continue;
        if (OUTSIDE("F4",s->mount,!=,owner.pin.mount) ||
            OUTSIDE("F4",s->ino,!=,owner.pin.ino) ||
            (s->flags & O_NONBLOCK))
            return invalid(ESTALE);
        if (s->number == gate->read && !s->cloexec && (s->flags & O_ACCMODE) == O_RDONLY)
            ends |= 1;
        else if (s->number == gate->write && s->cloexec && (s->flags & O_ACCMODE) == O_WRONLY)
            ends |= 2;
        else
            return invalid(EPROTO);
    }
    if (ends != 3)
        return invalid(ENODATA);
    struct bytes *fields = entrance_fields();
    LIT(fields,"{\"owner\":"); birth_json(fields,&self->birth);
    LIT(fields,",\"pipe_dev\":"); u64_json(fields,gate->identity.st_dev);
    LIT(fields,",\"pipe_ino\":"); u64_json(fields,gate->identity.st_ino);
    LIT(fields,",\"read_fd\":"); u64_json(fields,gate->read);
    LIT(fields,",\"write_fd\":"); u64_json(fields,gate->write); LIT(fields,"}");
    return park_at_cut("pre_reader_create",&cut->inventory,NULL);
}

/* v7:26-27. The writer fd stays solely in the holder after exec. Reader
 * gets gate=3 and the two pinned image fds for the existing helper ABI.
 * No journal writer, control socket or final driver handoff is inherited. */
pid_t spawn_reader(struct gate_owner *g, const struct startup *self, int subject, int launcher,
                   int reader, const struct custody_cut *pre, struct interval *spawned)
{
    if (OUTSIDE("F4",self->subreaper,!=,1) ||
            OUTSIDE("F4",pre->after.pid,!=,self->birth.pid) ||
            OUTSIDE("F4",pre->after.ticks,!=,self->birth.ticks) ||
            g->read < 0 ||
            g->write < 0 ||
            g->write_attempted)
        return invalid(EPROTO);
    /* design choice: v7:26-27,129. Remap in the child. Save only sources
     * that would be overwritten, above the highest reserved slot. */
    const int targets[] = {3,4,5,6,7,BR_IN,BR_OUT};
    int sources[] = {g->read,subject,launcher,JOURNAL_ROOT,reader,READER_BR_IN,READER_BR_OUT};
    size_t count = sizeof(targets)/sizeof(targets[0]);
    pid_t child = result(K0(fork));
    if (!child) {
        char *const argv[] = {"b4-fixture-reader",NULL};
        for (size_t i = 0; i < count; ++i) {
            for (size_t j = 0; j < i; ++j) {
                if (sources[i] == targets[j]) {
                    sources[i] = result(K3(fcntl,sources[i],F_DUPFD_CLOEXEC,READER_BR_OUT+1));
                    if (sources[i] < 0)
                        finish(125);
                    break;
                }
            }
        }
        for (size_t i = 0; i < count; ++i) {
            bool image = targets[i] == 7;
            long rc = sources[i] == targets[i]
                ? K3(fcntl,targets[i],F_SETFD,image ? FD_CLOEXEC : 0)
                : K3(dup3,sources[i],targets[i],image ? O_CLOEXEC : 0);
            if (rc < 0)
                finish(125);
        }
        if (K3(close_range,0,2,0) < 0 || K3(close_range,8,9,0) < 0 || K3(close_range,BR_OUT+1,~0U,0) < 0)
            finish(125);
        K5(execveat,7,"",argv,0,AT_EMPTY_PATH);
        finish(126);
    }
    if (end_call(spawned,child < 0 ? -errno : child))
        return child;
    if (child > 0) {
        /* v7:26-28,129. Only the reader keeps its driver channel. */
        for (unsigned i = 0; i < 2; ++i) {
            if (!take_clock(&g->forwarded_close[i].begin))
                end_call(&g->forwarded_close[i],K1(close,READER_BR_IN+i));
        }
        if (!take_clock(&g->read_close.begin)) {
            long rc = K1(close,g->read);
            g->read = -1;
            end_call(&g->read_close,rc);
        }
    }
    return child;
}
#endif

#ifndef D3A_READER
/* v7:26-28,113. Preserve each call interval and the pipe identity even
 * after both numbered slots have been closed. */
static int gate_row(struct principal_run *p, const struct gate_owner *gate, const char *action, /* v7:26-28,113 */
                    bool writer, int number, unsigned count, const struct interval *io) /* v7:26-28,113 */
{ /* v7:26-28,113 */
    struct bytes b = payload_buffer(); /* v7:26-28,113 */
    const char *op = same_string(action,"create") ? "pipe2" : action; /* v7:26-28,113 */
    LIT(&b,"{\"access_mode\":"); u64_json(&b,writer ? O_WRONLY : O_RDONLY); /* v7:26-28,113 */
    LIT(&b,",\"action\":"); quoted(&b,action); /* v7:26-28,113 */
    LIT(&b,",\"call\":"); call_json(&b,io,op,"gate",action); /* v7:26-28,113 */
    LIT(&b,",\"end\":"); quoted(&b,writer ? "write" : "read"); /* v7:26-28,113 */
    LIT(&b,",\"fd\":"); u64_json(&b,number); /* v7:26-28,113 */
    LIT(&b,",\"owner\":"); birth_json(&b,&p->self->birth); /* v7:26-28,113 */
    LIT(&b,",\"permit_bytes\":"); u64_json(&b,count); /* v7:26-28,113 */
    LIT(&b,",\"pipe_dev\":"); u64_json(&b,gate->identity.st_dev); /* v7:26-28,113 */
    LIT(&b,",\"pipe_ino\":"); u64_json(&b,gate->identity.st_ino); LIT(&b,"}"); /* v7:26-28,113 */
    struct ref ref; /* v7:26-28,113 */
    return log_action(&p->exchange.stream,"gate",&b,io,&ref); /* v7:26-28,113 */
} /* v7:26-28,113 */

/* v7:28,102,113. Compare each independently published handle to the
 * locally inventoried helper. The driver's fd number belongs to the
 * driver; never poll that number in the holder's descriptor table. */
static int verified_helper_row(const struct parked_task *helper, pid_t observer) /* v7:28,113 */
{ /* v7:28,113 */
    struct birth owner; /* v7:28,113 */
    struct view data = peer_record.data, before, after, call; /* v7:28,113 */
    uint64_t handle, opened, rc; /* v7:28,113 */
    struct bytes b = payload_buffer(); /* v7:28,113 */
    birth_json(&b,&helper->birth); /* v7:28,113 */
    if (field_bytes(data,"birth",&b) ||
            birth_field(data,"observer",&owner) ||
            OUTSIDE("F4",owner.pid,!=,(uint64_t)observer) ||
            member(data,"proc_before",&before) ||
            member(data,"proc_after",&after) ||
            uint_field(data,"pidfd_number",&handle) ||
            member(data,"open_call",&call) ||
            uint_field(call,"rc",&opened) ||
            OUTSIDE("F4",opened,!=,handle) ||
            member(data,"poll_call",&call) ||
            uint_field(call,"rc",&rc) ||
            OUTSIDE("F2",rc,!=,0)) /* v7:28,113 */
        return invalid(ESTALE); /* v7:28,113 */
    b = payload_buffer(); /* v7:28,113 */
    parked_task_json(&b,helper); /* v7:28,113 */
    return b.error || OUTSIDE("F2",before.n,!=,b.used) || OUTSIDE("F2",after.n,!=,b.used) ||
           differs_bytes(before.p,b.p,b.used,SOURCE_SITE) || differs_bytes(after.p,b.p,b.used,SOURCE_SITE)
           ? invalid(ESTALE) : 0; /* v7:28,113 */
} /* v7:28,113 */

/* v7:162-170,185,188. Only a release in the bound reader original supplies this count. */
static int read_release(struct principal_run *p, uint64_t until)
{
    struct peer_exchange *x = &p->exchange;
    struct interval released = {0};
    struct ref release_ref; /* v7:126,166-170,174 */
    struct readback proof = {0}; /* v7:126,166-170,174 */
    uint64_t tid, request, from, through;
    if (find_row_by(x->peer_dir,"reader","resume","purpose","release_close",NULL,0,false,&p->binding,until,&release_ref) || /* v7:126,166-170,174 */
        resolve_original(x->peer_dir,&x->peer_pin,&release_ref,&p->binding,"resume",&proof,&peer_record) || /* v7:126,166-170,174 */
        text_field(peer_record.data,"purpose","release_close") ||
        require_ref(peer_record.data,"consume_ref",&x->transfer.consume) ||
        require_ref(peer_record.data,"stop_ref",&x->transfer.held) ||
        uint_field(peer_record.data,"target_tid",&tid) || OUTSIDE("F2",tid,!=,x->registration.tid) ||
        uint_field(peer_record.data,"request",&request) || OUTSIDE("F4",request,!=,PTRACE_SYSCALL) ||
        clock_fields(peer_record.data,"begin_clock",&released.begin) ||
        uint_field(peer_record.data,"resume_begin_ns",&from) || OUTSIDE("F6",from,!=,released.begin.m1))
        return -1;
    x->release.begin = released.begin;
    if (clock_fields(peer_record.data,"end_clock",&released.end) ||
        uint_field(peer_record.data,"resume_end_ns",&through) || OUTSIDE("F6",through,!=,released.end.m0) ||
        compare_clock(&released.begin,&released.end,true))
        return -1;
    released.timed = true;
    x->release = released;
    struct view result_word;
    if (member(peer_record.data,"resume_rc",&result_word))
        return -1;
    bool native_error = result_word.n == 2 && same_bytes(result_word.p,"-1",2);
    uint64_t value;
    if (native_error) {
        if (uint_field(peer_record.data,"resume_errno",&value) || OUTSIDE("F6",value,>,INT_MAX))
            return -1;
        x->release.rc = -1;
        x->release.error = (int)value;
    } else {
        if (uint_field(peer_record.data,"resume_rc",&value) || OUTSIDE("F6",value,!=,0))
            return -1;
        x->release.rc = 0;
    }
    x->release.returned = true;
    x->release_ref = release_ref;
    x->peer_verified = release_ref;
    x->peer_verified_ns = proof.read_call.end.m0;
    return 0;
}

static int holder_protocol(struct principal_run *p, struct gate_owner *g, const struct inputs *in, /* v7:26-28,129 */
                           const int pins[3], const struct custody_cut *pre, struct child_account *reader) /* v7:26-28,129 */
{ /* v7:26-28,129 */
    int gate_read = g->read, gate_write = g->write; /* v7:26-28,129 */
    struct interval spawned = {0}; /* v7:26-28,129 */
    if (take_clock(&spawned.begin)) /* v7:26-28,129 */
        return -1; /* v7:26-28,129 */
    pid_t pid = spawn_reader(g,p->self,pins[0],pins[1],pins[2],pre,&spawned); /* v7:26-28,129 */
    reader->pid = pid; /* v7:26-28,129 */
    if (pid <= 0 ||
            !spawned.timed ||
            !g->read_close.timed ||
            g->read_close.rc ||
            !g->forwarded_close[0].timed ||
            g->forwarded_close[0].rc ||
            !g->forwarded_close[1].timed ||
            g->forwarded_close[1].rc) /* v7:26-28,129 */
        return -1; /* v7:26-28,129 */
    /* design choice: v7:26-28,36,144. Bound the first exec/park by the run duration. */
    uint64_t until = spawned.begin.m1+UINT64_C(10000000000); /* v7:26-28,129 */
    int proc = direct_proc(pid); /* v7:26-28,129 */
    struct parked_task born = {0}; /* v7:26-28,129 */
    struct blocked_read blocked; /* v7:26-28,129 */
    if (proc < 0 || await_child_read(proc,BR_IN,until,&blocked) || /* v7:26-28,129 */
        parked_task_at(proc,pid,p->self->pid,&in->reader,&born) || fd_close(proc)) /* v7:26-28,129 */
        return -1; /* v7:26-28,129 */
    p->binding.reader = born.birth; /* v7:26-28,129 */
    p->binding.holder = p->self->birth; /* v7:26-28,129 */
    struct bytes *fields = entrance_fields(); /* v7:26-28,129 */
    LIT(fields,"{\"blocked_fd\":"); u64_json(fields,blocked.arg); /* v7:26-28,129 */
    LIT(fields,",\"fd_map\":["); /* v7:26-28,129 */
    const int source[] = {gate_read,pins[0],pins[1],JOURNAL_ROOT,pins[2],READER_BR_IN,READER_BR_OUT}; /* v7:26-28,129 */
    const int target[] = {3,4,5,6,7,BR_IN,BR_OUT}; /* v7:26-28,129 */
    for (size_t i = 0; i < sizeof(source)/sizeof(source[0]); ++i) { /* v7:26-28,129 */
        if (i) /* v7:26-28,129 */
            LIT(fields,","); /* v7:26-28,129 */
        LIT(fields,"["); u64_json(fields,source[i]); LIT(fields,","); u64_json(fields,target[i]); LIT(fields,"]"); /* v7:26-28,129 */
    } /* v7:26-28,129 */
    LIT(fields,"],\"reader\":"); parked_task_json(fields,&born); LIT(fields,"}"); /* v7:26-28,129 */
    if (park_at_cut("reader_spawned",NULL,NULL) || fd_close(pins[2]) || /* v7:26-28,129 */
        open_writer(p) || writer_open_cut(p)) /* v7:26-28,129 */
        return -1; /* v7:26-28,129 */
    struct ref creation, checkpoint; /* v7:26-28,129 */
    if (setup_row(p,"rt_sigaction",0,0,&p->self->signal_call) || /* v7:26-28,129 */
        setup_row(p,"PR_SET_CHILD_SUBREAPER",1,p->self->subreaper,&p->self->set_subreaper) || /* v7:26-28,129 */
        setup_row(p,"PR_GET_CHILD_SUBREAPER",1,p->self->subreaper,&p->self->get_subreaper) || /* v7:26-28,129 */
        gate_row(p,g,"create",false,gate_read,0,&g->create_call) || /* v7:26-28,129 */
        gate_row(p,g,"create",true,gate_write,0,&g->create_call) || /* v7:26-28,129 */
        native_row(p,"fork","reader","pre_reader_create",&spawned,&creation) || /* v7:26-28,129 */
        native_row(p,"close","reader_br_in","reader_spawned",&g->forwarded_close[0],&creation) || /* v7:26-28,129 */
        native_row(p,"close","reader_br_out","reader_spawned",&g->forwarded_close[1],&creation) || /* v7:26-28,129 */
        gate_row(p,g,"close",false,gate_read,0,&g->read_close)) /* v7:26-28,129 */
        return -1; /* v7:26-28,129 */
    struct peer_exchange *x = &p->exchange; /* v7:26-28,129 */
    struct bound_task peer = {.handle=-1}; /* v7:26-28,129 */
    int bound = bind_parked(p,"reader",&born,&in->reader,&peer,&x->handle); /* v7:26-28,129 */
    reader->pidfd = bound ? -1 : peer.handle; /* v7:26-28,129 */
    reader->identity = x->handle;
    if (!bound) reader->birth = &p->binding.reader; /* v7:26-28,129 */
    if (bound || start_checkpoint(p,NULL,&checkpoint)) /* v7:26-28,129 */
        return -1; /* v7:26-28,129 */
    park_peer = peer.handle; /* v7:26-28,129 */
    x->peer_pidfd = peer.handle; /* v7:26-28,129 */
    x->peer_proc = peer.proc; /* v7:26-28,129 */
    x->peer_dir = run_directory("reader"); /* v7:26-28,129 */
    park_until = until; /* v7:26-28,129 */
    struct ref reader_checkpoint, reader_helper, driver_helper, holder_helper;
    if (x->peer_dir < 0)
        return -1;
    struct ref fork; /* v7:28,129 */
    struct view call; /* v7:28,129 */
    uint64_t created_pid; /* v7:28,129 */
    if (find_row(x->peer_dir,"reader","native",NULL,&p->binding,until,&fork) ||
            member(peer_record.data,"call",&call) ||
            text_field(call,"op","fork") ||
            text_field(call,"object","helper") ||
            uint_field(call,"rc",&created_pid)) /* v7:28,129 */
        return invalid(ESTALE); /* v7:28,129 */
    if (find_row(x->peer_dir,"reader","handle","helper",&p->binding,until,&reader_helper))
        return -1;
    struct birth announced; /* v7:28,129 */
    struct bytes observer = payload_buffer(); /* v7:28,129 */
    birth_json(&observer,&born.birth); /* v7:28,129 */
    if (field_bytes(peer_record.envelope,"actor",&observer) || birth_field(peer_record.data,"birth",&announced) ||
        OUTSIDE("F4",announced.pid,!=,created_pid)) /* v7:28,129 */
        return -1; /* v7:28,129 */
    struct parked_task helper; /* v7:28,129 */
    proc = direct_proc(announced.pid); /* v7:28,129 */
    if (proc < 0 ||
            parked_task_at(proc,announced.pid,pid,&in->launcher,&helper) ||
            fd_close(proc) ||
            verified_helper_row(&helper,pid) ||
            OUTSIDE("F4",helper.slots.count,!=,2) ||
            OUTSIDE("F4",helper.slots.slots[0].number,!=,3) ||
            OUTSIDE("F4",helper.slots.slots[0].target.st_dev,!=,g->identity.st_dev) ||
            OUTSIDE("F4",helper.slots.slots[0].target.st_ino,!=,g->identity.st_ino) ||
            OUTSIDE("F4",helper.slots.slots[0].flags & O_ACCMODE,!=,O_RDONLY)) /* v7:28,129 */
        return -1; /* v7:28,129 */
    struct bound_task live = {.handle=-1}; /* v7:28,129 */
    int helper_bound = bind_parked(p,"helper",&helper,&in->launcher,&live,&holder_helper); /* v7:28,129 */
    if (helper_bound) /* v7:28,129 */
        return -1; /* v7:28,129 */
    g->helper_birth = helper.birth;
    g->descendants[0] = (struct child_account){.birth=&g->helper_birth,.pid=announced.pid,.ticks=announced.ticks, /* v7:28,129 */
        .pidfd=live.handle,.role="helper",.identity=holder_helper,.reader_handle=reader_helper}; /* v7:28,129 */
    fields = entrance_fields();
    LIT(fields,"{\"pidfd_number\":"); u64_json(fields,live.handle);
    LIT(fields,",\"recheck_ref\":"); ref_json(fields,&holder_helper);
    LIT(fields,",\"registration\":{\"exe_dev\":"); u64_json(fields,helper.image.st_dev);
    LIT(fields,",\"exe_ino\":"); u64_json(fields,helper.image.st_ino);
    LIT(fields,",\"mntns_ino\":"); u64_json(fields,helper.mntns);
    LIT(fields,",\"pid\":"); u64_json(fields,helper.birth.pid);
    LIT(fields,",\"pidns_ino\":"); u64_json(fields,helper.pidns);
    LIT(fields,",\"pipe\":"); slot_json(fields,&helper.slots.slots[0]);
    LIT(fields,",\"ppid\":"); u64_json(fields,helper.stat.ppid);
    LIT(fields,",\"start_ticks\":"); u64_json(fields,helper.birth.ticks); LIT(fields,"}}");
    /* The driver releases this park after accepting the reader checkpoint.
     * Its barrier EOF supervises bootstrap. The latest possible valid run
     * ends ten seconds after the bootstrap bound, even if release is delayed. */
    if (OUTSIDE("F5",until,>,UINT64_MAX-UINT64_C(10000000000)))
        return -1;
    park_until = until + UINT64_C(10000000000);
    if (park_at_cut("awaiting_checkpoint",NULL,NULL) ||
        read_checkpoint(p,"reader",park_until,&reader_checkpoint))
        return -1;
    until = park_until;
    int run = run_directory(NULL); /* v7:28,129 */
    if (run < 0 || find_row(run,"driver","handle","helper",&p->binding,until,&driver_helper) || /* v7:28,129 */
        fd_close(run) || verified_helper_row(&helper,p->self->parent)) /* v7:28,129 */
        return -1; /* v7:28,129 */
    if (sample_task(live.proc,live.handle,announced.pid,&live.after))
        return -1;
    struct custody_cut ours = {0}, theirs = {0}; /* v7:28,129 */
    if (creation_inventory(p->self,"holder",NULL,0,&ours) || /* v7:28,129 */
        custody_inventory(live.proc,&helper.birth,"helper",false,NULL,0,&helper.slots,&theirs)) /* v7:28,129 */
        return -1; /* v7:28,129 */
    struct helper_registration reg = {.pid=helper.birth.pid,.parent=pid,.ticks=helper.birth.ticks, /* v7:28,129 */
        .pidns=helper.pidns,.mntns=helper.mntns,.image_dev=helper.image.st_dev, /* v7:28,129 */
        .image_ino=helper.image.st_ino,.pipe=helper.slots.slots[0]}; /* v7:28,129 */
    fields = entrance_fields(); /* v7:28,129 */
    LIT(fields,"{\"checkpoint_ref\":"); ref_json(fields,&reader_checkpoint); /* v7:28,129 */
    LIT(fields,",\"driver_handle_ref\":"); ref_json(fields,&driver_helper); /* v7:28,129 */
    LIT(fields,",\"pidfd_number\":"); u64_json(fields,live.handle); /* v7:28,129 */
    LIT(fields,",\"reader_handle_ref\":"); ref_json(fields,&reader_helper); LIT(fields,"}"); /* v7:28,129 */
    if (permit_gate(g,&reg,&live,&driver_helper,&ours,&theirs,x->peer_dir,&x->peer_pin, /* v7:28,129 */
                    &reader_checkpoint,&p->binding) || /* v7:28,129 */
        gate_row(p,g,"write",true,gate_write,g->permits,&g->write_call) || /* v7:28,129 */
        gate_row(p,g,"close",true,gate_write,g->permits,&g->write_close) || /* v7:28,129 */
        fd_close(live.proc) || fd_close(pins[1]) || park_at_cut("awaiting_ack",NULL,NULL)) /* v7:28,129 */
        return -1; /* v7:28,129 */
    int ipc = run_directory("ipc"); /* v7:143-144 */
    if (ipc < 0 ||
            serve_peer(ipc,&x->socket) ||
            fd_close(ipc) ||
            park_at_cut("ack_listening",NULL,NULL) ||
            await_readable(x->socket.listener,peer.handle,until) ||
            accept_peer(&x->socket) ||
            record_peer_socket(x,true)) /* v7:143-144 */
        return -1; /* v7:143-144 */

    /* v7:54,143-144. The reader has opened the public fixture and is
     * holding the sleep entry. Bind the actual open-return generation. */
    struct readback opened = {0}; /* v7:143-144 */
    if (find_row(x->peer_dir,"reader","open_return",NULL,&p->binding,until,&x->registration.generation) || /* v7:143-144 */
        resolve_original(x->peer_dir,&x->peer_pin,&x->registration.generation,&p->binding,"open_return",&opened,&peer_record) || /* v7:143-144 */
        birth_field(peer_record.envelope,"subject",&x->registration.binding.subject)) /* v7:143-144 */
        return -1; /* v7:143-144 */
    struct birth *subject = &x->registration.binding.subject; /* v7:143-144 */
    struct bound_task child = {.handle=-1}; /* v7:143-144 */
    if (bind_child(subject->pid,pid,subject->ticks,&child)) /* v7:143-144 */
        return -1; /* v7:143-144 */
    g->descendants[1] = (struct child_account){.birth=subject,.pid=subject->pid,.ticks=subject->ticks, /* v7:143-144 */
        .pidfd=child.handle,.role="subject",.identity=x->registration.generation}; /* v7:143-144 */
    x->subject_proc = child.proc; /* v7:143-144 */
    x->subject_pidfd = child.handle; /* v7:143-144 */
    x->registration.tid = subject->pid; /* v7:143-144 */
    x->stream.subject = subject; /* v7:143-144 */
    struct inventory slots; /* v7:143-144 */
    if (inventory_slots(child.proc,false,&slots) ||
            OUTSIDE("F4",slots.count,!=,1)) /* v7:143-144 */
        return invalid(EPROTO); /* v7:143-144 */
    struct bytes b = payload_buffer(); /* v7:143-144 */
    slot_json(&b,&slots.slots[0]); /* v7:143-144 */
    if (field_bytes(peer_record.data,"slot",&b)) /* v7:143-144 */
        return -1; /* v7:143-144 */
    x->registration.slot = slots.slots[0]; /* v7:143-144 */
    if (enroll_close(x,true,NULL)) /* v7:143-144 */
        return -1; /* v7:143-144 */
    /* Enrollment releases the reader to arm. Resolve its actual successful
     * call before supervising the held-entry park or waiting for the ACK. */
    struct ref arm_ref;
    struct readback arm_check = {0};
    uint64_t arm, target_tid, request, rc;
    if (find_row_by(x->peer_dir,"reader","resume","purpose","arm_after_sleep",NULL,0,true,
                    &p->binding,until,&arm_ref) ||
        resolve_original(x->peer_dir,&x->peer_pin,&arm_ref,&x->registration.binding,"resume",
                         &arm_check,&peer_record) ||
        uint_field(peer_record.data,"target_tid",&target_tid) ||
        OUTSIDE("F4",target_tid,!=,subject->pid) ||
        uint_field(peer_record.data,"request",&request) ||
        OUTSIDE("F4",request,!=,PTRACE_SYSCALL) ||
        uint_field(peer_record.data,"resume_rc",&rc) || OUTSIDE("F4",rc,!=,0) ||
        uint_field(peer_record.data,"resume_begin_ns",&arm) ||
        deadline(x->transfer.run_start,arm,&park_until))
        return -1;
    fields = entrance_fields(); /* v7:143-144 */
    LIT(fields,"{\"peer_socket_ref\":"); ref_json(fields,&x->socket_ref); /* v7:143-144 */
    LIT(fields,",\"registration_ref\":"); ref_json(fields,&x->registration.registration); LIT(fields,"}"); /* v7:143-144 */
    if (park_at_cut("held_entry",NULL,NULL) || /* v7:145-147,158 */
        await_readable(x->socket.connection,peer.handle,park_until) || consume_ack(x,pins[0],&in->subject)) /* v7:145-147,158 */
        return -1; /* v7:145-147,158 */
    fields = entrance_fields(); /* v7:145-147,158 */
    LIT(fields,"{\"consume_durable_ref\":"); ref_json(fields,&x->transfer.consume_durable); /* v7:145-147,158 */
    LIT(fields,",\"consume_ref\":"); ref_json(fields,&x->transfer.consume); /* v7:145-147,158 */
    LIT(fields,",\"response_ref\":"); ref_json(fields,&x->sent_ref); LIT(fields,"}"); /* v7:145-147,158 */
    park_until = until; /* The driver retains the holder here through scheduled reader exit. */
    park_peer = -1; /* v7:131,174. Reader exits before the holder is released. */
    if (park_at_cut("pre_release",NULL,NULL)) /* v7:145-147,158 */
        return -1; /* v7:145-147,158 */

    reader->scheduled_wait = true;
    /* v7:126,131,174. The driver releases this owner after the reader's
     * final close cut and exit. Inspect the retained pidfds first. */
    struct clock_sample begin; /* v7:126,166-170,174 */
    if (take_clock(&begin)) /* v7:126,166-170,174 */
        return -1; /* v7:126,166-170,174 */
    for (;;) { /* v7:126,166-170,174 */
        int rc = account_terminal(reader,&x->stream,until); /* v7:126,166-170,174 */
        if (rc < 0) /* v7:126,166-170,174 */
            return -1; /* v7:126,166-170,174 */
        if (rc) /* v7:126,166-170,174 */
            break; /* v7:126,166-170,174 */
    } /* v7:126,166-170,174 */
    if (OUTSIDE("F4",reader->status,!=,0) ||
        OUTSIDE("F4",reader->observed.si_code,!=,CLD_EXITED))
        return measured_native("waitpid",reader->reap_call.rc);
    struct ref release_ref, close_ref, terminal; /* v7:126,166-170,174 */
    struct readback proof = {0};
    if (read_release(p,until))
        return -1;
    struct interval released = x->release;
    bool native_error = released.rc < 0;
    release_ref = x->release_ref;
    if (native_error)
        return unavailable_at("successful_release","PTRACE_SYSCALL",SOURCE_SITE,x->release.error,true,-1,x->release.error);
    uint64_t release_limit;
    if (deadline(x->transfer.run_start,x->transfer.arm_begin,&release_limit) ||
        OUTSIDE("F5",released.end.m0,>=,release_limit))
        return -1;
    if (find_row(x->peer_dir,"reader","close_return",NULL,&p->binding,until,&close_ref) ||
        resolve_original(x->peer_dir,&x->peer_pin,&close_ref,&p->binding,"close_return",&proof,&peer_record))
        return -1;
    x->close_return = close_ref;
    x->close_return_ns = proof.read_call.end.m0;
    x->peer_verified = close_ref;
    x->peer_verified_ns = proof.read_call.end.m0;
    if (find_row(x->peer_dir,"reader","terminal","subject",&p->binding,until,&terminal) ||
        resolve_original(x->peer_dir,&x->peer_pin,&terminal,&p->binding,"terminal",&proof,&peer_record))
        return -1;
    x->peer_verified = terminal;
    x->peer_verified_ns = proof.read_call.end.m0;
    if (fd_close(live.handle) ||
            fd_close(child.proc) ||
            fd_close(child.handle)) /* v7:126,166-170,174 */
        return invalid(EPROTO); /* v7:126,166-170,174 */
    /* v7:104,126. Recheck this writer and its actual named prefix. */
    struct stat writer_stat; /* v7:126,166-170,174 */
    struct readback named = {0}; /* v7:126,166-170,174 */
    if (fd_stat(p->journal.fd,&writer_stat) || /* v7:126,166-170,174 */
        original_check(p->journal.dir,&p->journal.pin,&p->journal.tip.prefix,&named)) /* v7:126,166-170,174 */
        return -1; /* v7:126,166-170,174 */
    struct clock_sample end; /* v7:126,166-170,174 */
    if (take_clock(&end) ||
            OUTSIDE("F5",end.m0,>,until)) /* v7:126,166-170,174 */
        return invalid(ETIME); /* v7:126,166-170,174 */
    g->descendants[0].pidfd = g->descendants[1].pidfd = -1; /* v7:126,166-170,174 */
    const struct counter_evidence counts[] = { /* v7:126,166-170,174 */
        {"close_successes","reader_wait",close_ref,1,x->transfer.stop_ns,end.m0}, /* v7:126,166-170,174 */
        {"consumed","holder_control",x->transfer.consume,1,x->transfer.stop_ns,x->transfer.consumed_ns}, /* v7:126,166-170,174 */
        {"exits","reader_control",terminal,1,x->transfer.run_start,end.m0}, /* v7:126,166-170,174 */
        {"held_entries","holder_proc_pidfd",x->held_sample,1,x->transfer.stop_ns,x->transfer.consumed_ns}, /* v7:126,166-170,174 */
        {"release_resumes","reader_control",release_ref,1,released.begin.m1,released.end.m0} /* v7:126,166-170,174 */
    }; /* v7:126,166-170,174 */
    b = payload_buffer(); /* v7:126,166-170,174 */
    LIT(&b,"{\"counts\":"); counters_json(&b,counts,sizeof(counts)/sizeof(counts[0])); /* v7:126,166-170,174 */
    LIT(&b,",\"cut\":\"shutdown\",\"end_ns\":"); u64_json(&b,end.m0); /* v7:126,166-170,174 */
    LIT(&b,",\"fd_recheck\":"); stat_json(&b,&writer_stat); /* v7:126,166-170,174 */
    LIT(&b,",\"gate_disposition\":\"permitted\",\"kill_disposition\":\"none\",\"name_recheck\":"); /* v7:126,166-170,174 */
    original_check_json(&b,&p->journal.pin,&p->journal.tip,&named,"shutdown",true); /* v7:126,166-170,174 */
    LIT(&b,",\"source_tips\":"); source_tips_json(&b,&p->journal); /* v7:126,166-170,174 */
    LIT(&b,",\"uncovered\":[],\"wait_refs\":["); ref_json(&b,&reader->terminal); /* v7:126,166-170,174 */
    LIT(&b,","); ref_json(&b,&reader->reap); LIT(&b,"]}"); /* v7:126,166-170,174 */
    return final_original(p,&b,&begin); /* v7:126,166-170,174 */
} /* v7:126,166-170,174 */

/* A-3. The reader has already been reaped. A single pass over its pinned
 * original therefore covers all final reader actions available at takeover.
 * Each candidate is keyed to a registered birth, never to a P_ALL result. */
struct owner_pair {
    struct child_account *child;
    struct ref handle, terminal;
    bool transitioned, registered, incompatible;
    uint64_t terminal_end, expected_status;
};

struct owner_scan {
    struct owner_pair pair[2];
    const struct birth *reader, *launcher;
    struct principal_run *run;
    uint64_t cut, deadline;
};

static int check_birth(struct view object, const char *name, const struct birth *birth)
{
    struct view actual;
    if (member(object,name,&actual)) return -1;
    if (actual.n == 4 && same_bytes(actual.p,"null",4))
        return MISSING(name,"owner_birth",ENODATA);
    struct bytes expected = payload_buffer();
    birth_json(&expected,birth);
    return expected.error || OUTSIDE("F6",actual.n,!=,expected.used) ||
           differs_bytes(actual.p,expected.p,actual.n,SOURCE_SITE) ? invalid(ESTALE) : 0;
}

static int bound_word(struct view object, const char *name, uint64_t expected)
{
    uint64_t actual;
    if (uint_field(object,name,&actual)) return -1;
    return CONTRADICTS("F3",name,actual,!=,expected) ? invalid(ESTALE) : 0;
}

static int check_owner_call(const struct peer_row *row, const char *role, bool reap,
                            const struct owner_scan *scan, struct success_bounds *bounds)
{
    struct view call;
    const char *key = reap ? "waitpid_call" : "waitid_call";
    if (success_call(row->data,key,reap ? "waitpid" : "waitid",bounds) ||
        member(row->data,key,&call) || text_field(call,"object",role) ||
        text_field(call,"cut",reap ? "reap" : "terminal") ||
        bound_word(row->envelope,"from_ns",bounds->begin) ||
        bound_word(row->envelope,"through_ns",bounds->end) ||
        OUTSIDE("F5",bounds->end,>,scan->cut) || OUTSIDE("F5",bounds->end,>,scan->deadline))
        return -1;
    return 0;
}

static int visit_owner_birth(struct owner_scan *scan, struct owner_pair *pair,
                             const struct peer_row *row, const struct ref *q)
{
    struct child_account *c = pair->child;
    struct view envelope = row->envelope, data = row->data;
    bool subject = same_string(c->role,"subject");
    if (matches_text(envelope,"kind","handle") && matches_text(data,"role",c->role)) {
        struct birth initial = *c->birth;
        if (subject) __builtin_memcpy(initial.digest,scan->launcher->digest,65);
        if (check_birth(envelope,"actor",scan->reader) || check_birth(data,"observer",scan->reader) ||
            check_birth(data,"birth",&initial) ||
            (c->reader_handle.seq && differs_ref(q,&c->reader_handle,SOURCE_SITE))) return -1;
        pair->handle = *q;
        if (!subject) pair->registered = true;
        return 0;
    }
    if (subject && matches_text(envelope,"kind","exec_event") && pair->handle.seq) {
        struct view image, stop;
        if (check_birth(envelope,"actor",scan->reader) || check_birth(envelope,"subject",c->birth) ||
            bound_word(envelope,"tid",c->pid) || bound_word(data,"former_tid",c->pid) ||
            member(data,"image",&image) || text_field(image,"sha256",c->birth->digest) ||
            member(data,"stop",&stop) || bound_word(stop,"event_code",PTRACE_EVENT_EXEC) ||
            bound_word(stop,"wait_tid",c->pid) || bound_word(stop,"event_msg",c->pid) ||
            bound_word(stop,"raw_wait_status",(PTRACE_EVENT_EXEC << 16) | (SIGTRAP << 8) | 0x7f))
            return -1;
        pair->transitioned = true;
        return 0;
    }
    if (subject && q->seq == c->identity.seq) {
        if (differs_ref(q,&c->identity,SOURCE_SITE) || text_field(envelope,"kind","open_return") ||
            check_birth(envelope,"actor",scan->reader) || check_birth(envelope,"subject",c->birth) ||
            bound_word(envelope,"tid",c->pid)) return -1;
        pair->registered = pair->transitioned;
        return 0;
    }
    bool terminal = matches_text(envelope,"kind","terminal");
    if (!terminal && !matches_text(envelope,"kind","reap")) return 0;
    if (!matches_text(data,"role",c->role)) {
        struct view tid;
        if (member(envelope,"tid",&tid) || (tid.n == 4 && same_bytes(tid.p,"null",4))) return 0;
        uint64_t other;
        if (uint_field(envelope,"tid",&other)) return -1;
        if (other != (uint64_t)c->pid) return 0;
        return text_field(data,"role",c->role);
    }
    if (!pair->registered) return 0;
    if (text_field(envelope,"source","reader_control") ||
        check_birth(envelope,"actor",scan->reader) || check_birth(data,"wait_owner",scan->reader) ||
        check_birth(envelope,"subject",c->birth) || bound_word(envelope,"tid",c->pid))
        return -1;
    struct success_bounds call;
    if (check_owner_call(row,c->role,!terminal,scan,&call)) return -1;
    if (terminal) {
        uint64_t code, status;
        if (CONTRADICTS("F3","duplicate_owner_terminal",pair->terminal.seq,!=,0) ||
            bound_word(data,"si_pid",c->pid) || OUTSIDE("F3",call.count,!=,0) ||
            uint_field(data,"si_code",&code) ||
            outside_set("terminal_code",SOURCE_SITE,code,(long[]){CLD_EXITED,CLD_KILLED,CLD_DUMPED},3) ||
            uint_field(data,"si_status",&status) ||
            (code == CLD_EXITED ? OUTSIDE("F3",status,>,255) :
             (OUTSIDE("F3",status,==,0) || OUTSIDE("F3",status,>=,_NSIG)))) return -1;
        struct ref id;
        if (read_ref(data,"identity_ref","reader",&id)) return -1;
        const struct ref *bound = &pair->handle;
        if (subject && id.seq == c->identity.seq) bound = &c->identity;
        if (id.seq != bound->seq) {
            /* A verified handle of the other birth is a contradiction.
             * An unresolved reference leaves this birth pending. */
            const struct ref *other = &scan->pair[subject ? 0 : 1].handle;
            if (other->seq && same_ref(&id,other) && differs_ref(&id,bound,SOURCE_SITE))
                return invalid(ESTALE);
            return MISSING("owner_identity_ref","reconcile",ENODATA);
        }
        if (differs_ref(&id,bound,SOURCE_SITE)) return invalid(ESTALE);
        pair->terminal = *q;
        pair->terminal_end = call.end;
        pair->expected_status = code == CLD_EXITED ? status << 8 : status | (code == CLD_DUMPED ? 0x80 : 0);
        return 0;
    }
    if (!pair->terminal.seq) return MISSING("owner_terminal","reconcile",ENODATA);
    if (CONTRADICTS("F3","duplicate_owner_reap",c->reap.seq,!=,0) ||
        require_ref(data,"terminal_ref",&pair->terminal) ||
        OUTSIDE("F3",call.count,!=,(uint64_t)c->pid) ||
        OUTSIDE("F3",pair->terminal_end,>,call.begin) ||
        bound_word(data,"raw_status",pair->expected_status)) return -1;
    /* Reopen through the independently computed full Ref(r), including
     * the chained bytes of t. Keep the scanner's current row intact. */
    static struct peer_row reopened;
    struct readback proof = {0};
    struct peer_exchange *x = &scan->run->exchange;
    if (resolve_original(x->peer_dir,&x->peer_pin,q,&scan->run->binding,"reap",&proof,&reopened) ||
        require_ref(reopened.data,"terminal_ref",&pair->terminal)) return -1;
    if (proof.read_call.end.m1 >= scan->deadline)
        return EXPIRED("owner_reap",proof.read_call.end.m1,scan->deadline);
    c->terminal = pair->terminal;
    c->reap = *q;
    c->owner_exit_ns = pair->terminal_end;
    c->reconciliation_cut = scan->cut;
    c->owner_read = proof.read_call;
    return 0;
}

static int visit_owner_row(void *context, const struct peer_row *row, const struct ref *q)
{
    struct owner_scan *scan = context;
    for (size_t i=0; i<2; ++i) {
        struct owner_pair *pair = &scan->pair[i];
        struct child_account *c = pair->child;
        if (!c->birth || !c->identity.seq || pair->incompatible) continue;
        fault = (struct comparison_fault){0};
        if (visit_owner_birth(scan,pair,row,q)) {
            if (fault.class_id) {
                c->wait_fault = fault;
                c->owner_exit_ns = 0;
                c->terminal = c->reap = (struct ref){0};
            }
            pair->incompatible = true;
        }
    }
    fault = (struct comparison_fault){0};
    return 0;
}

static void reconcile_reader(struct principal_run *p, struct gate_owner *g,
                             const struct cleanup *cleanup, struct enrolled_stream *s)
{
    struct peer_exchange *x = &p->exchange;
    if (x->peer_dir < 0 || !x->peer_pin.ino || !p->binding.reader.pid) return;
    struct owner_scan scan = {.run=p,.reader=&p->binding.reader,.launcher=&g->helper_birth,
                              .deadline=cleanup->until};
    if (clock_word(CLOCK_MONOTONIC,&scan.cut) || scan.cut >= scan.deadline) return;
    for (size_t i=0; i<2; ++i) scan.pair[i].child = &g->descendants[i];
    struct prefix_visitor visitor = {&x->peer_pin,visit_owner_row,&scan};
    struct ref tip;
    fault = (struct comparison_fault){0};
    last_native_failure = (struct native_failure){0};
    if (scan_rows(x->peer_dir,"reader",NULL,NULL,NULL,NULL,0,false,&p->binding,
                  scan.deadline,&tip,&visitor) && s) {
        struct ref gap;
        struct clock_sample observed = previous_sample;
        record_fault(p,&fault,&last_native_failure,&last_completed,errno,&observed,cleanup,&gap);
    }
    fault = (struct comparison_fault){0};
    last_native_failure = (struct native_failure){0};
}

static void holder_teardown(struct principal_run *p, struct gate_owner *g, struct child_account *reader,
                            int failure, const struct clock_sample *trigger, bool fresh)
{
    struct cleanup cleanup = {0};
    struct enrolled_stream *s = NULL;
    if (!begin_refusal(p,failure,&cleanup,trigger,fresh))
        s = &p->exchange.stream;
    int number = g->write;
    bool abandoned = number >= 0 && !abandon_gate(g);
    if (abandoned && s)
        gate_row(p,g,"close",true,number,g->permits,&g->write_close);
    fd_close(BR_OUT);
    if (p->exchange.socket.connection >= 0)
        fd_close(p->exchange.socket.connection);
    static struct child_account adopted[2]; /* One terminal teardown per principal. */
    struct child_account *children[] = {reader,&g->descendants[0],&g->descendants[1],
                                        &adopted[0],&adopted[1]};
    size_t children_seen = 3;
    struct proc_stat first, last;
    fault = (struct comparison_fault){0};
    if (reader->pid <= 0)
        goto shutdown;
    if (reader->pidfd < 0) {
        uint64_t now;
        if (clock_word(CLOCK_MONOTONIC,&now) || now >= cleanup.until ||
            bind_owned_cleanup(p->self,reader,&first,&last))
            goto shutdown;
        if (s) adoption_ref(p,reader,&first,&last);
    }
    if (reader->wait_fault.class_id) goto shutdown;
    while (!reader->reaped)
        if (account_terminal(reader,s,cleanup.until) < 0)
            goto shutdown;
    /* v7:176,185. The reader may have appended disarm while the holder was
     * accounting for it. Reconcile the earlier absolute bound at adoption. */
    inherit_disarm(p,&cleanup);
    cleanup_read_cutoff = cleanup.until;
    reconcile_reader(p,g,&cleanup,s);
    if (s && !p->exchange.release_ref.seq && p->exchange.transfer.consume.seq &&
        p->exchange.transfer.held.seq) {
        fault = (struct comparison_fault){0};
        last_native_failure = (struct native_failure){0};
        int result = read_release(p,cleanup.until);
        const struct interval *release = &p->exchange.release;
        if (!result) {
            bool success = release->returned && !release->rc;
            uint64_t limit;
            result = deadline(p->exchange.transfer.run_start,p->exchange.transfer.arm_begin,&limit);
            if (!result && success && OUTSIDE("F5",release->end.m0,>=,limit))
                result = measured_native("PTRACE_SYSCALL",release->rc);
        }
        if (result) {
            struct ref observation;
            struct clock_sample origin = previous_sample;
            record_fault(p,&fault,&last_native_failure,&last_completed,errno,&origin,&cleanup,&observation);
        }
        fault = (struct comparison_fault){0};
        last_native_failure = (struct native_failure){0};
    }
    if (s && cleanup.peer_fault.class_id) {
        struct ref other;
        struct native_failure none = {0};
        struct clock_sample now = previous_sample;
        record_fault(p,&cleanup.peer_fault,&none,&last_completed,EPROTO,&now,&cleanup,&other);
    }
    if (s) {
        char raw[8192];
        struct fields f;
        fields_start(&f,raw,sizeof(raw));
        field_text(&f,"design","v7:176,185,188");
        for (size_t i=0; i<2; ++i) {
            const struct child_account *c = &g->descendants[i];
            if (!c->reap.seq) continue;
            struct bytes *entry = field_value(&f,c->role);
            LIT(entry,"{\"read_call\":");
            call_json(entry,&c->owner_read,"pread","reader/events.jsonl","adoption");
            LIT(entry,",\"reap_ref\":"); ref_json(entry,&c->reap);
            LIT(entry,",\"reconciliation_cut_ns\":"); u64_json(entry,c->reconciliation_cut);
            LIT(entry,",\"terminal_ref\":"); ref_json(entry,&c->terminal);
            LIT(entry,"}}");
        }
        field_ref(&f,"reader_disarm_ref",&cleanup.checked_disarm);
        if (!cleanup.checked_disarm.seq) {
            field_text(&f,"missing_operand","reader_disarm_ref");
            field_text(&f,"target","reader_original");
            field_text(&f,"lookup",cleanup.peer_disarm_checked ? "attempted" : "unbound");
            if (cleanup.peer_disarm_error) field_int(&f,"lookup_error",cleanup.peer_disarm_error);
        }
        field_ref(&f,"holder_disarm_ref",&cleanup.disarm);
        field_text(&f,"deadline_origin",cleanup.origin);
        field_uint(&f,"start_ns",cleanup.began);
        field_uint(&f,"cleanup_deadline_ns",cleanup.until);
        LIT(&f.data,"]");
        struct refusal handoff = {.class_id="B4",.predicate="reader_coverage",.operation="takeover",
            .source="holder_control",.cut="adoption",.known={raw,f.data.used},
            .last_good=&p->journal.tip,.last_cursor=p->journal.tip.cursor,.known_interval=true,
            .unknown_from=cleanup.began,.unknown_through=previous_sample.m1};
        struct ref ref;
        struct clock_sample now = previous_sample;
        if (!f.data.error) refusal_record(s,false,&handoff,&now,&ref);
    }
    for (unsigned i=0; i<2; ++i) {
        struct child_account *c = &g->descendants[i];
        uint64_t now;
        if (clock_word(CLOCK_MONOTONIC,&now) || now >= cleanup.until)
            goto shutdown;
        if (c->reap.seq || c->wait_fault.class_id || c->pidfd < 0) continue;
        if (take_clock(&c->cleanup_poll.begin) || c->cleanup_poll.begin.m1 >= cleanup.until)
            goto shutdown;
        int polled = poll_handle(c->pidfd,&c->cleanup_revents);
        if (end_call(&c->cleanup_poll,polled < 0 ? -errno : polled) || polled || c->cleanup_revents)
            continue;
        if (take_clock(&c->cleanup_proc.begin) || c->cleanup_proc.begin.m1 >= cleanup.until)
            goto shutdown;
        int proc = direct_proc(c->pid);
        if (proc < 0) {
            end_call(&c->cleanup_proc,-errno);
            continue;
        }
        int rc = proc_stat(proc,&first);
        c->cleanup_before = first;
        long raw = first.read.attempted ? first.read.raw : -errno;
        int sampled = end_call(&c->cleanup_proc,raw);
        fd_close(proc);
        if (rc || sampled) continue;
        if (OUTSIDE("F2",first.pid,!=,(uint64_t)c->pid) || OUTSIDE("F2",first.ticks,!=,c->ticks)) {
            c->wait_fault = fault;
            c->contradiction_call = c->cleanup_proc;
            continue;
        }
        if (first.ppid == (uint64_t)p->self->pid)
            signal_bound(c,c->identity.seq ? s : NULL,cleanup.until);
    }
    unsigned pending = g->permits ? 2U : 1U;
    for (size_t i=0; i<2; ++i)
        if (g->descendants[i].reap.seq) --pending;
    for (unsigned i=0; i<pending; ++i) {
        struct child_account *c = &adopted[i];
        c->role = g->permits ? "pending_child" : "helper";
        c->pidfd = -1;
        int got;
        do {
            got = bind_adopted_terminal(p->self->pid,p->self->pidns,c,cleanup.until,&first,&last);
        } while (!got);
        if (got < 0) {
            if (c->pid > 0 || c->inspect_call.begin.seq)
                children[children_seen++] = c;
            goto shutdown;
        }
        unsigned matched = 2;
        for (unsigned j=0; j<2; ++j) {
            struct child_account *known = &g->descendants[j];
            if (known->pid == c->pid && known->identity.seq &&
                OUTSIDE("F2",first.ticks,!=,known->ticks)) {
                known->wait_fault = fault;
                break;
            }
            if (known->pid == c->pid && known->ticks == first.ticks && known->identity.seq) {
                if (CONTRADICTS("F3","adopted_owner_reaped_birth",known->reap.seq,!=,0)) {
                    known->wait_fault = fault;
                    known->contradiction_call = c->adoption_wait;
                    children[children_seen++] = c;
                    goto shutdown;
                }
                matched = j;
                c->role = known->role;
                c->identity = known->identity;
                c->birth = known->birth;
                c->task_sequence = known->task_sequence;
                c->wait_fault = known->wait_fault;
                c->kill_attempted = known->kill_attempted;
                c->kill_call = known->kill_call;
                break;
            }
        }
        if (matched < 2)
            children[matched+1] = c;
        else
            children[children_seen++] = c;
        if (s && !c->identity.seq)
            adoption_ref(p,c,&first,&last);
        while (!c->reaped)
            if (account_terminal(c,s,cleanup.until) < 0)
                goto shutdown;
        fd_close(c->pidfd);
        c->pidfd = -1;
    }
shutdown:;
    if (s && (channel_loss || (reader->inspected && !scheduled_exit(reader)))) {
        const struct clock_sample *detected = channel_loss ? &loss_detection : &reader->inspect_call.end;
        /* v7:98,169-170. The reader authored its verified resume row after
         * the call. This bounds reader death, independently of the return word.
         * It supplies no liveness observation for an ACK-channel loss. */
        if (!channel_loss && p->exchange.release_ref.seq && p->exchange.release.timed &&
            p->exchange.last_live < p->exchange.release.end.m0)
            p->exchange.last_live = p->exchange.release.end.m0;
        uint64_t no_release_through = !g->permits && !g->write_attempted ? previous_sample.m1 : 0;
        peer_loss_row(p,detected,&p->exchange.release,no_release_through);
    }
    static struct shutdown_checks checks;
    if (s && p->journal.fd >= 0 && !p->journal.poisoned) {
        for (unsigned i=0; i<2; ++i) {
            struct bytes bytes = {.p=checks.encoded[i],.cap=sizeof(checks.encoded[i])};
            fault = (struct comparison_fault){0};
            last_native_failure = (struct native_failure){0};
            int rc = -1;
            if (check_budget(cleanup.until,i)) {
                if (!i) {
                    struct stat st;
                    rc = fd_stat(p->journal.fd,&st);
                    if (!rc && (OUTSIDE("F1",st.st_dev,!=,p->journal.pin.dev) ||
                                OUTSIDE("F1",st.st_ino,!=,p->journal.pin.ino))) rc=invalid(ESTALE);
                    if (!rc) stat_json(&bytes,&st);
                } else {
                    struct readback named = {0};
                    rc = original_check(p->journal.dir,&p->journal.pin,&p->journal.tip.prefix,&named);
                    if (!rc) original_check_json(&bytes,&p->journal.pin,&p->journal.tip,&named,"shutdown",true);
                }
            }
            finish_check(&checks,i,&bytes,rc);
        }
    }
    refusal_shutdown(p,&cleanup,children,children_seen,g->permits ? "permitted" :
                     abandoned ? "closed_without_permit" : "unknown",&checks);
}

int main(int argc, char **argv)
{
    struct startup self = {0};
    /* design choice: v7:11,26; fixed holder argv[0], no other arguments. */
    struct inputs inputs = {.build=-1};
    if (start_principal(argc,argv,"b4-fixture-holder",&self) || establish_subreaper(&self) ||
        bootstrap_inputs(&self,&inputs,false))
        return 2;
    /* v7:11,26-28,129. Pin every child input before the entrance cut.
     * The holder has opened neither an evidentiary writer nor an endpoint. */
    static struct gate_owner gate = {.read=-1,.write=-1,.descendants={{.pidfd=-1},{.pidfd=-1}}};
    if (make_gate(&gate,&self))
        return 2;
    struct view manifest, images;
    if (read_manifest(inputs.build,&manifest) || member(manifest,"images",&images))
        return 2;
    const char *const names[] = {"subject","launcher","reader"};
    struct file_view *const files[] = {&inputs.subject,&inputs.launcher,&inputs.reader};
    int pinned[3];
    for (size_t i = 0; i < 3; ++i) {
        pinned[i] = fd_open(inputs.build,names[i],READONLY);
        if (pinned[i] < 0 || confirm_image(images,names[i],pinned[i],files[i]))
            return 2;
    }
    if (fd_close(inputs.build))
        return 2;
    struct custody_cut pre = {0};
    principal_self = &self; /* v7:26,129. Source of all holder entrance inventories. */
    static struct principal_run run = {.role="holder",.journal={.fd=-1}}; /* v7:26-28,129,180-185 */
    run.self = &self; /* v7:26-28,129,180-185 */
    run.exchange.socket.connection = -1; /* v7:26-28,129,180-185 */
    run.exchange.peer_pidfd = -1; /* v7:26-28,129,180-185 */
    struct child_account reader = {.role="reader",.pidfd=-1}; /* v7:26-28,129,180-185 */
    if (!pre_reader_create(&self,&gate,&pre) && /* v7:26-28,129,180-185 */
        !holder_protocol(&run,&gate,&inputs,pinned,&pre,&reader)) /* v7:26-28,129,180-185 */
        return 0; /* v7:26-28,129,180-185 */
    /* v7:176,180-182. Closing an empty gate is mandatory even before
     * registration. The first cutoff covers both the reader and adoptee. */
    int failure = errno;
    bool fresh;
    struct clock_sample trigger = disarm_clock(&fresh);
    holder_teardown(&run,&gate,&reader,failure,&trigger,fresh);
    return 2; /* v7:26-28,129,180-185 */
} /* v7:26-28,129,180-185 */
#endif

_Static_assert(Q(SOURCE_SITE) <= MAX_SOURCE_LINE, "bootstrap source_line width");
