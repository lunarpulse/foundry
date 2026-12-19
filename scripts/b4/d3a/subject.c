/* Linux amd64 process entry. No runtime, stack reads, loader, or output. */
#include <asm/unistd_64.h>
#include <asm/fcntl.h>

#define STR_IMPL(x) #x
#define STR(x) STR_IMPL(x)
#define SITE(label) ".global " #label "\n" #label ": syscall\n"

__asm__(
    ".section .rodata\n"
    ".global fixture_path\n"
    ".type fixture_path,@object\n"
    "fixture_path: .asciz \"docs/acceptance/w3/w23cand-host/qualification.pack\"\n"
    ".size fixture_path,.-fixture_path\n"
    ".balign 8\n"
    ".global sleep_interval\n"
    ".type sleep_interval,@object\n"
    "sleep_interval: .quad 0,50000000\n"
    ".size sleep_interval,.-sleep_interval\n"
    ".text\n"
    ".global _start\n"
    ".type _start,@function\n"
    "_start:\n"
    "mov $" STR(__NR_openat) ",%eax\n"
    "mov $-100,%rdi\n"
    "lea fixture_path(%rip),%rsi\n"
    "mov $(" STR(O_NOFOLLOW) "|" STR(O_CLOEXEC) "|" STR(O_RDONLY) "),%edx\n"
    "xor %r10d,%r10d\n"
    SITE(subject_openat)
    "test %rax,%rax\n"
    "js 1f\n"
    "mov %rax,%r12\n"
    "mov $" STR(__NR_clock_nanosleep) ",%eax\n"
    "mov $1,%edi\n"
    "xor %esi,%esi\n"
    "lea sleep_interval(%rip),%rdx\n"
    "xor %r10d,%r10d\n"
    SITE(subject_sleep)
    "test %rax,%rax\n"
    "jnz 2f\n"
    "mov $" STR(__NR_close) ",%eax\n"
    "mov %r12,%rdi\n"
    SITE(subject_close)
    "test %rax,%rax\n"
    "jnz 3f\n"
    "xor %edi,%edi\n"
    "jmp 4f\n"
    "1: mov $1,%edi\n"
    "jmp 4f\n"
    "2: mov $2,%edi\n"
    "jmp 4f\n"
    "3: mov $3,%edi\n"
    "4: mov $" STR(__NR_exit_group) ",%eax\n"
    SITE(subject_exit)
    "ud2\n"
    ".size _start,.-_start\n"
);
