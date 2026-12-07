// In the L03 subprocess only. Count libc socket operations while a GET is
// in flight. Never record addresses, descriptors, or buffer contents.
#define _GNU_SOURCE
#include <dlfcn.h>
#include <errno.h>
#include <fcntl.h>
#include <stdlib.h>
#include <sys/socket.h>
#include <unistd.h>

static void observe(void) {
    int saved = errno;
    const char *armed = getenv("B3_RETRO_ARMED");
    if (armed && access(armed, F_OK) == 0) {
        int fd = open(getenv("B3_RETRO_OBSERVATIONS"), O_WRONLY | O_APPEND | O_CLOEXEC);
        if (fd < 0 || write(fd, "x", 1) != 1) _exit(86);
        close(fd);
    }
    errno = saved;
}

#define OBSERVE(result, name, args, call) \
    result name args { \
        result (*next) args = dlsym(RTLD_NEXT, #name); \
        observe(); \
        return next call; \
    }

OBSERVE(int, socket, (int domain, int type, int protocol), (domain, type, protocol))
OBSERVE(int, socketpair, (int domain, int type, int protocol, int pair[2]),
        (domain, type, protocol, pair))
OBSERVE(int, connect, (int fd, const struct sockaddr *address, socklen_t length),
        (fd, address, length))
OBSERVE(ssize_t, send, (int fd, const void *buf, size_t len, int flags), (fd, buf, len, flags))
OBSERVE(ssize_t, sendto, (int fd, const void *buf, size_t len, int flags,
        const struct sockaddr *address, socklen_t length), (fd, buf, len, flags, address, length))
OBSERVE(ssize_t, sendmsg, (int fd, const struct msghdr *msg, int flags), (fd, msg, flags))
OBSERVE(int, sendmmsg, (int fd, struct mmsghdr *msg, unsigned count, int flags),
        (fd, msg, count, flags))
