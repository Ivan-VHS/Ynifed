#include "RepoBridge.h"
#include <stddef.h>
#include <stdint.h>
#include <limits.h>
#if defined(YNIFED_USE_X86_64_ASM) && defined(__x86_64__)
extern ptrdiff_t ynifed_find_byte_x86_64(const unsigned char *, size_t, int);
#endif

ptrdiff_t ynifed_find_byte(const unsigned char *bytes, size_t length, unsigned char value)
{
#if !defined(YNIFED_USE_X86_64_ASM) || !defined(__x86_64__)
    size_t index;
#endif
    if (bytes == NULL || length == 0 || length > (size_t)PTRDIFF_MAX) return -1;
#if defined(YNIFED_USE_X86_64_ASM) && defined(__x86_64__)
    return ynifed_find_byte_x86_64(bytes, length, (int)value);
#else
    for (index = 0; index < length; ++index) {
        if (bytes[index] == value) return (ptrdiff_t)index;
    }
    return -1;
#endif
}

int ynifed_snapshot_id_valid(const char *identifier, size_t capacity)
{
    ptrdiff_t end;
    size_t index;
    if (identifier == NULL || capacity < 2 || capacity > 98) return 0;
    end = ynifed_find_byte((const unsigned char *)identifier, capacity, 0);
    if (end < 1 || end > 96) return 0;
    for (index = 0; index < (size_t)end; ++index) {
        unsigned char ch = (unsigned char)identifier[index];
        if (!((ch >= 'A' && ch <= 'Z') || (ch >= 'a' && ch <= 'z') || (ch >= '0' && ch <= '9') || ch == '-' || ch == '_' || ch == '.')) return 0;
    }
    return 1;
}

#ifdef REPO_BRIDGE_TEST_MAIN
#include <assert.h>
int main(void)
{
    assert(ynifed_snapshot_id_valid("snapshot-2026.12.07", 20));
    assert(ynifed_snapshot_id_valid("A_17", 5));
    assert(!ynifed_snapshot_id_valid("../escape", 10));
    assert(!ynifed_snapshot_id_valid("bad id", 7));
    assert(!ynifed_snapshot_id_valid("", 1));
    return 0;
}
#endif
