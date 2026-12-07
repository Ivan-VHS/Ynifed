#ifndef YNIFED_H
#define YNIFED_H

#include <stddef.h>
#include <stdint.h>

#define YNIFED_VERSION "0.3.0-native-preview"
#define YNIFED_MAX_BUNDLE_BYTES UINT64_C(524288000)
#define YNIFED_MAX_SOURCE_BYTES UINT64_C(8388608)
#define YNIFED_MAX_REPOSITORIES 64u
#define YNIFED_MAX_LINKS 4096u
#define YNIFED_MAX_CONTRACTS 1024u
#define YNIFED_MAX_PENETRATIONS 256u
#define YNIFED_MAX_CONTRACT_ITEMS 8u
#define YNIFED_ID_CAP 64u
#define YNIFED_TEXT_CAP 256u
#define YNIFED_EFFECT_CAP 64u
#define YNIFED_PATH_CAP 64u
#define YNIFED_MAX_TRACE_DEPTH (YNIFED_PATH_CAP - 1u)

typedef struct {
    char id[YNIFED_ID_CAP];
    char url[YNIFED_TEXT_CAP];
    char role[YNIFED_ID_CAP];
} YnifedRepository;

typedef struct {
    char source[YNIFED_ID_CAP];
    char target[YNIFED_ID_CAP];
    char transport[YNIFED_ID_CAP];
    char interface_id[YNIFED_TEXT_CAP];
    char maturity[YNIFED_ID_CAP];
} YnifedLink;

typedef struct {
    char id[YNIFED_ID_CAP];
    char source[YNIFED_ID_CAP];
    char target[YNIFED_ID_CAP];
    char version[YNIFED_ID_CAP];
    char status[YNIFED_ID_CAP];
    char requires[YNIFED_MAX_CONTRACT_ITEMS][YNIFED_TEXT_CAP];
    char ensures[YNIFED_MAX_CONTRACT_ITEMS][YNIFED_TEXT_CAP];
    char effects[YNIFED_MAX_CONTRACT_ITEMS][YNIFED_EFFECT_CAP];
    size_t require_count;
    size_t ensure_count;
    size_t effect_count;
} YnifedContract;

typedef struct {
    char id[YNIFED_ID_CAP];
    char source[YNIFED_ID_CAP];
    char target[YNIFED_ID_CAP];
    uint32_t max_depth;
    char mode[YNIFED_ID_CAP];
} YnifedPenetration;

typedef struct {
    uint64_t bundle_bytes;
    uint32_t max_repositories;
    uint32_t max_links;
    uint32_t max_contracts;
    uint32_t max_depth;
} YnifedLimits;

typedef struct {
    char name[YNIFED_ID_CAP];
    char version[YNIFED_ID_CAP];
    int complete_matrix;
    YnifedLimits limits;
    YnifedRepository repositories[YNIFED_MAX_REPOSITORIES];
    YnifedLink links[YNIFED_MAX_LINKS];
    YnifedContract contracts[YNIFED_MAX_CONTRACTS];
    YnifedPenetration penetrations[YNIFED_MAX_PENETRATIONS];
    size_t repository_count;
    size_t link_count;
    size_t contract_count;
    size_t penetration_count;
} YnifedDocument;

/*
 * File parsing is a host-I/O boundary. It owns a bounded temporary allocation
 * (at most YNIFED_MAX_SOURCE_BYTES + 1 bytes) and frees it before returning.
 * The caller owns document and error storage. On failure document is zeroed.
 * error may be NULL when error_capacity is zero.
 */
int ynifed_parse_file(const char *path, YnifedDocument *document,
                      char *error, size_t error_capacity);
int ynifed_validate(const YnifedDocument *document,
                    char *error, size_t error_capacity);

/*
 * Returns a shortest directed route as repository indices. max_depth is the
 * maximum number of edges and must be <= YNIFED_MAX_TRACE_DEPTH. route and
 * route_length are caller-owned; route_length is set to zero on failure.
 */
int ynifed_trace(const YnifedDocument *document,
                 const char *source_id, const char *target_id,
                 size_t max_depth, size_t *route, size_t route_capacity,
                 size_t *route_length);

#endif
