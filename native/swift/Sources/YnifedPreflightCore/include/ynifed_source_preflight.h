#ifndef YNIFED_SOURCE_PREFLIGHT_H
#define YNIFED_SOURCE_PREFLIGHT_H
#include <stdint.h>
#ifdef __cplusplus
extern "C" {
#endif
enum { YNIFED_PREFLIGHT_OK = 0, YNIFED_PREFLIGHT_INVALID_ARGUMENT = -1, YNIFED_PREFLIGHT_OPEN_FAILED = -2, YNIFED_PREFLIGHT_TOO_LARGE = -3, YNIFED_PREFLIGHT_CONTROL_BYTE = -4, YNIFED_PREFLIGHT_READ_FAILED = -5 };
/* Bounded byte-level preflight only; grammar and semantic validation remain in YNI. */
int ynifed_source_preflight(const char *path, uint64_t max_bytes, uint64_t *out_bytes, uint64_t *out_lines);
#ifdef __cplusplus
}
#endif
#endif