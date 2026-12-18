#ifndef YNIFED_DB_H
#define YNIFED_DB_H

#include <stddef.h>
#include <stdio.h>

#define YNIFED_DB_VERSION "0.2.0-alpha"
#define YNIFED_DB_MAX_SOURCE_BYTES (256u * 1024u)
#define YNIFED_DB_MAX_ENTITIES 16u
#define YNIFED_DB_MAX_FIELDS 16u
#define YNIFED_DB_MAX_INVARIANTS 16u
#define YNIFED_DB_MAX_ROWS 256u
#define YNIFED_DB_MAX_QUERIES 16u
#define YNIFED_DB_MAX_PREDICATES 8u
#define YNIFED_DB_NAME_CAP 48u
#define YNIFED_DB_TEXT_CAP 128u
#define YNIFED_DB_ERROR_CAP 192u

typedef enum {
    YNIFED_DB_OK = 0,
    YNIFED_DB_ARGUMENT,
    YNIFED_DB_PARSE,
    YNIFED_DB_TYPE,
    YNIFED_DB_CONTRACT,
    YNIFED_DB_LIMIT,
    YNIFED_DB_MEMORY
} YnifedDbErrorCode;

typedef struct {
    YnifedDbErrorCode code;
    size_t line;
    size_t column;
    char violated_invariant[YNIFED_DB_NAME_CAP];
    char message[YNIFED_DB_ERROR_CAP];
} YnifedDbError;

/* v0.1 parser and compatible v0.2 VAULT profile share this public entrypoint. */
int ynifed_db_v2_is_source(const char *source, size_t length);
int ynifed_db_v2_validate_source(const char *source, size_t length,
                                 YnifedDbError *error);
int ynifed_db_v2_execute_source(const char *source, size_t length,
                                FILE *output, YnifedDbError *error);

/* The source is parsed and type-checked before any query is evaluated. */
int ynifed_db_validate_source(const char *source, size_t length,
                             YnifedDbError *error);

/* Executes the bounded, deterministic, in-memory .ynq profile selected by source header. */
int ynifed_db_execute_source(const char *source, size_t length,
                             FILE *output, YnifedDbError *error);

const char *ynifed_db_error_name(YnifedDbErrorCode code);

#endif
