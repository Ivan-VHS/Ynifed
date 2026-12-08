#include "ynifed_source_preflight.h"
#include <stdio.h>
int ynifed_source_preflight(const char *path, uint64_t max_bytes, uint64_t *out_bytes, uint64_t *out_lines)
{
    FILE *input; unsigned char buffer[4096]; uint64_t bytes = 0u, newlines = 0u; int last = -1; size_t count;
    if (!path || !out_bytes || !out_lines || max_bytes == 0u) return YNIFED_PREFLIGHT_INVALID_ARGUMENT;
    *out_bytes = 0u; *out_lines = 0u;
    input = fopen(path, "rb"); if (!input) return YNIFED_PREFLIGHT_OPEN_FAILED;
    while ((count = fread(buffer, 1u, sizeof(buffer), input)) > 0u) {
        if ((uint64_t)count > max_bytes - bytes) { (void)fclose(input); return YNIFED_PREFLIGHT_TOO_LARGE; }
        for (size_t i = 0u; i < count; ++i) {
            unsigned char c = buffer[i];
            if (c == 0u || (c < 0x20u && c != (unsigned char)'\n' && c != (unsigned char)'\r' && c != (unsigned char)'\t')) { (void)fclose(input); return YNIFED_PREFLIGHT_CONTROL_BYTE; }
            if (c == (unsigned char)'\n') ++newlines;
            last = (int)c;
        }
        bytes += (uint64_t)count;
    }
    if (ferror(input)) { (void)fclose(input); return YNIFED_PREFLIGHT_READ_FAILED; }
    (void)fclose(input);
    *out_bytes = bytes; *out_lines = bytes == 0u ? 0u : newlines + (last == '\n' ? 0u : 1u);
    return YNIFED_PREFLIGHT_OK;
}