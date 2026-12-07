#ifndef YNIFED_NATIVE_BRIDGE_H
#define YNIFED_NATIVE_BRIDGE_H
#include <stddef.h>
#ifdef __cplusplus
extern "C" {
#endif
int ynifed_snapshot_id_valid(const char *identifier, size_t capacity);
ptrdiff_t ynifed_find_byte(const unsigned char *bytes, size_t length, unsigned char value);
#ifdef __cplusplus
}
#endif
#endif
