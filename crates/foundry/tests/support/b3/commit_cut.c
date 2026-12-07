// Interrupt SQLite itself, after the selected successful OS operation.
// Only a child launched for one private database loads this fixture.
#define _GNU_SOURCE
#include <dlfcn.h>
#include <limits.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <unistd.h>

static const char *cut_target(char target[PATH_MAX]) {
    const char *db = getenv("B3_CUT_DB");
    const char *target_file = getenv("B3_CUT_TARGET_FILE");
    if (!db && target_file) {
        FILE *file = fopen(target_file, "r");
        if (!file) return NULL;
        db = fgets(target, PATH_MAX, file);
        fclose(file);
    }
    return db;
}

static void after_sync(int fd, int rc) {
    char target[PATH_MAX];
    const char *db = cut_target(target);
    const char *phase = getenv("B3_CUT_PHASE");
    if (rc || !db || !phase || strcmp(phase, "db-sync")) return;
    char descriptor[64], path[PATH_MAX];
    snprintf(descriptor, sizeof(descriptor), "/proc/self/fd/%d", fd);
    ssize_t n = readlink(descriptor, path, sizeof(path) - 1);
    if (n < 0) return;
    path[n] = 0;
    if (!strcmp(path, db)) _exit(81);
}
int fdatasync(int fd) {
    int (*next)(int) = dlsym(RTLD_NEXT, "fdatasync");
    int rc = next(fd);
    after_sync(fd, rc);
    return rc;
}
int fsync(int fd) {
    int (*next)(int) = dlsym(RTLD_NEXT, "fsync");
    int rc = next(fd);
    after_sync(fd, rc);
    return rc;
}
int unlink(const char *path) {
    int (*next)(const char *) = dlsym(RTLD_NEXT, "unlink");
    int rc = next(path);
    char target[PATH_MAX];
    const char *db = cut_target(target);
    const char *phase = getenv("B3_CUT_PHASE");
    if (!rc && db && phase && !strcmp(phase, "unlink") &&
        !strncmp(path, db, strlen(db)) && !strcmp(path + strlen(db), "-journal"))
        _exit(82);
    return rc;
}
