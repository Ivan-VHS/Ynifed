#include "ynifed_source_preflight.h"

#include <stdio.h>

int ynifed_source_preflight(
    const char *path,
    uint64_t max_bytes,
    uint64_t *out_bytes,
    uint64_t *out_lines
) {
    FILE *input;
    unsigned char buffer[4096];
    uint64_t bytes = 0u;
    uint64_t line_breaks = 0u;
    int previous_was_cr = 0;
    int last_was_line_break = 0;
    size_t count;

    if (path == NULL || out_bytes == NULL || out_lines == NULL || max_bytes == 0u) {
        return YNIFED_PREFLIGHT_INVALID_ARGUMENT;
    }
    *out_bytes = 0u;
    *out_lines = 0u;

    input = fopen(path, "rb");
    if (input == NULL) return YNIFED_PREFLIGHT_OPEN_FAILED;

    while ((count = fread(buffer, 1u, sizeof(buffer), input)) > 0u) {
        if ((uint64_t)count > max_bytes - bytes) {
            (void)fclose(input);
            return YNIFED_PREFLIGHT_TOO_LARGE;
        }

        for (size_t i = 0u; i < count; ++i) {
            const unsigned char value = buffer[i];
            if (value == 0u ||
                (value < 0x20u && value != (unsigned char)'\n' &&
                 value != (unsigned char)'\r' && value != (unsigned char)'\t')) {
                (void)fclose(input);
                return YNIFED_PREFLIGHT_CONTROL_BYTE;
            }

            if (value == (unsigned char)'\r') {
                ++line_breaks;
                previous_was_cr = 1;
                last_was_line_break = 1;
            } else if (value == (unsigned char)'\n') {
                if (!previous_was_cr) ++line_breaks;
                previous_was_cr = 0;
                last_was_line_break = 1;
            } else {
                previous_was_cr = 0;
                last_was_line_break = 0;
            }
        }
        bytes += (uint64_t)count;
    }

    if (ferror(input)) {
        (void)fclose(input);
        return YNIFED_PREFLIGHT_READ_FAILED;
    }
    if (fclose(input) != 0) return YNIFED_PREFLIGHT_READ_FAILED;

    *out_bytes = bytes;
    *out_lines = bytes == 0u ? 0u : line_breaks + (last_was_line_break ? 0u : 1u);
    return YNIFED_PREFLIGHT_OK;
}
