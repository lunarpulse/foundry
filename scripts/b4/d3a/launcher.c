/* The parked launcher has only fd 3 (gate read end) and fd 4 (subject).
 * The caller arranges those slots before exec. The newborn sets FD_CLOEXEC
 * on its sole inherited fd before the reviewed execveat.
 */
#include <asm/unistd_64.h>
#include <asm/fcntl.h>
#include <linux/sched.h>

#define STR_IMPL(x) #x
#define STR(x) STR_IMPL(x)
#define SITE(label) ".global " #label "\n" #label ": syscall\n"

__asm__(
    ".section .rodata\n"
    ".global exec_path,subject_name,subject_argv\n"
    ".type exec_path,@object\n"
    "exec_path: .byte 0\n"
    ".size exec_path,.-exec_path\n"
    ".type subject_name,@object\n"
    "subject_name: .asciz \"b4-fixture-subject\"\n"
    ".size subject_name,.-subject_name\n"
    ".balign 8\n"
    ".type subject_argv,@object\n"
    "subject_argv: .quad subject_name,0\n"
    ".size subject_argv,.-subject_argv\n"
    ".text\n"
    ".global _start\n"
    ".type _start,@function\n"
    "_start:\n"
    "sub $8,%rsp\n"
    "mov $" STR(__NR_read) ",%eax\n"
    "mov $3,%edi\n"
    "mov %rsp,%rsi\n"
    "mov $1,%edx\n"
    SITE(launcher_gate_read)
    "cmp $1,%rax\n"
    "jne 1f\n"
    "cmpb $0xa5,(%rsp)\n"
    "jne 1f\n"
    "mov $" STR(__NR_close) ",%eax\n"
    "mov $3,%edi\n"
    SITE(launcher_gate_close)
    "test %rax,%rax\n"
    "jnz 1f\n"
    "mov $" STR(__NR_clone) ",%eax\n"
    "mov $(" STR(CLONE_PARENT) "|17),%edi\n"
    "xor %esi,%esi\n"
    "xor %edx,%edx\n"
    "xor %r10d,%r10d\n"
    "xor %r8d,%r8d\n"
    SITE(launcher_clone)
    "test %rax,%rax\n"
    "js 1f\n"
    "jnz 2f\n"
    "mov $" STR(__NR_fcntl) ",%eax\n"
    "mov $4,%edi\n"
    "mov $" STR(F_SETFD) ",%esi\n"
    "mov $" STR(FD_CLOEXEC) ",%edx\n"
    SITE(launcher_cloexec)
    "test %rax,%rax\n"
    "jnz 1f\n"
    "mov $" STR(__NR_execveat) ",%eax\n"
    "mov $4,%edi\n"
    "lea exec_path(%rip),%rsi\n"
    "lea subject_argv(%rip),%rdx\n"
    "xor %r10d,%r10d\n"
    "mov $0x1000,%r8d\n"
    SITE(launcher_exec)
    "1: mov $1,%edi\n"
    "jmp 3f\n"
    "2: xor %edi,%edi\n"
    "3: mov $" STR(__NR_exit_group) ",%eax\n"
    SITE(launcher_exit)
    "ud2\n"
    ".size _start,.-_start\n"
);
