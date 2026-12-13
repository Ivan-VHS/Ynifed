#include "ynifed_db.h"

#include <stdio.h>
#include <stdlib.h>
#include <string.h>

static void usage(const char *program) {
    (void)fprintf(stderr,
        "Ynifed Data Language %s\n"
        "Usage:\n"
        "  %s validate <file.ynq>\n"
        "  %s run <file.ynq>\n",
        YNIFED_DB_VERSION, program, program);
}

static char *read_source(const char *path, size_t *length, YnifedDbError *error) {
    FILE *file = fopen(path, "rb");
    long file_size;
    char *buffer;
    size_t read_size;
    if (file == NULL) {
        error->code = YNIFED_DB_ARGUMENT;
        (void)snprintf(error->message, sizeof(error->message), "cannot open source file");
        return NULL;
    }
    if (fseek(file, 0L, SEEK_END) != 0 || (file_size = ftell(file)) < 0L ||
        (unsigned long)file_size > (unsigned long)YNIFED_DB_MAX_SOURCE_BYTES ||
        fseek(file, 0L, SEEK_SET) != 0) {
        (void)fclose(file);
        error->code = YNIFED_DB_LIMIT;
        (void)snprintf(error->message, sizeof(error->message), "source file exceeds 256 KiB or cannot be sized");
        return NULL;
    }
    buffer = (char *)malloc((size_t)file_size + 1u);
    if (buffer == NULL) {
        (void)fclose(file);
        error->code = YNIFED_DB_MEMORY;
        (void)snprintf(error->message, sizeof(error->message), "cannot allocate source buffer");
        return NULL;
    }
    read_size = fread(buffer, 1u, (size_t)file_size, file);
    (void)fclose(file);
    if (read_size != (size_t)file_size) {
        free(buffer);
        error->code = YNIFED_DB_ARGUMENT;
        (void)snprintf(error->message, sizeof(error->message), "short read while loading source");
        return NULL;
    }
    buffer[read_size] = '\0';
    *length = read_size;
    return buffer;
}

int main(int argc, char **argv) {
    YnifedDbError error = {0};
    size_t length = 0u;
    char *source;
    int ok;
    if (argc != 3 || (strcmp(argv[1], "validate") != 0 && strcmp(argv[1], "run") != 0)) {
        usage(argv[0]);
        return 2;
    }
    source = read_source(argv[2], &length, &error);
    if (source == NULL) {
        (void)fprintf(stderr, "YNIFED_DB_ERROR code=%s message=%s\n",
                      ynifed_db_error_name(error.code), error.message);
        return 1;
    }
    if (strcmp(argv[1], "validate") == 0) {
        ok = ynifed_db_validate_source(source, length, &error);
        if (ok != 0) {
            (void)printf("YNIFED_DB_VALIDATE:PASS bytes=%zu\n", length);
        }
    } else {
        ok = ynifed_db_execute_source(source, length, stdout, &error);
    }
    free(source);
    if (ok == 0) {
        (void)fprintf(stderr,
            "YNIFED_DB_ERROR code=%s line=%zu column=%zu violated_invariant=%s message=%s\n",
            ynifed_db_error_name(error.code), error.line, error.column,
            error.violated_invariant[0] != '\0' ? error.violated_invariant : "-",
            error.message);
        return 1;
    }
    return 0;
}
