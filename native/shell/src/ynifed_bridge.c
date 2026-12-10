#include "ynifed_bridge_internal.h"

#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <wchar.h>

bool is_absolute_path(const wchar_t *path)
{
    if (path == NULL) return false;
    if (path[0] == L'\\' || path[0] == L'/') return true;
    return wcslen(path) >= 2u && path[1] == L':';
}

bool join_path(wchar_t *out, size_t capacity,
                      const wchar_t *root, const wchar_t *path)
{
    int written;
    size_t root_length;
    if (out == NULL || capacity == 0u || root == NULL || path == NULL) return false;
    if (is_absolute_path(path)) {
        written = _snwprintf_s(out, capacity, _TRUNCATE, L"%s", path);
        return written >= 0;
    }
    root_length = wcslen(root);
    if (root_length > 0u && (root[root_length - 1u] == L'\\' || root[root_length - 1u] == L'/')) {
        written = _snwprintf_s(out, capacity, _TRUNCATE, L"%s%s", root, path);
    } else {
        written = _snwprintf_s(out, capacity, _TRUNCATE, L"%s\\%s", root, path);
    }
    return written >= 0;
}

bool append_quoted_argument(wchar_t *out, size_t capacity,
                                   size_t *used, const wchar_t *argument)
{
    size_t index = 0u;
    size_t slash_count = 0u;
    if (out == NULL || used == NULL || argument == NULL || *used >= capacity) return false;
    if (*used + 1u >= capacity) return false;
    out[(*used)++] = L'"';

    while (argument[index] != L'\0') {
        if (argument[index] == L'\\') {
            ++slash_count;
            ++index;
            continue;
        }
        if (argument[index] == L'"') {
            size_t count;
            for (count = 0u; count < slash_count * 2u + 1u; ++count) {
                if (*used + 1u >= capacity) return false;
                out[(*used)++] = L'\\';
            }
            if (*used + 1u >= capacity) return false;
            out[(*used)++] = L'"';
            slash_count = 0u;
            ++index;
            continue;
        }
        while (slash_count > 0u) {
            if (*used + 1u >= capacity) return false;
            out[(*used)++] = L'\\';
            --slash_count;
        }
        if (*used + 1u >= capacity) return false;
        out[(*used)++] = argument[index++];
    }

    while (slash_count > 0u) {
        if (*used + 2u >= capacity) return false;
        out[(*used)++] = L'\\';
        out[(*used)++] = L'\\';
        --slash_count;
    }
    if (*used + 1u >= capacity) return false;
    out[(*used)++] = L'"';
    out[*used] = L'\0';
    return true;
}

static EntryLevel classify_line(const wchar_t *line)
{
    if (line == NULL) return ENTRY_INFO;
    if (wcsstr(line, L"ERROR") != NULL || wcsstr(line, L"FAIL") != NULL ||
        wcsstr(line, L"error:") != NULL) return ENTRY_ERROR;
    if (wcsstr(line, L"WARN") != NULL || wcsstr(line, L"WARNING") != NULL) return ENTRY_WARNING;
    return ENTRY_INFO;
}

void push_decoded_line(ShellState *state, const char *raw, size_t byte_count)
{
    wchar_t line[SHELL_MAX_LINE];
    char bounded[SHELL_MAX_LINE * 2u];
    size_t length = byte_count;
    int converted;

    if (length >= sizeof(bounded)) length = sizeof(bounded) - 1u;
    if (length == 0u) return;
    memcpy(bounded, raw, length);
    bounded[length] = '\0';

    converted = MultiByteToWideChar(CP_UTF8, MB_ERR_INVALID_CHARS, bounded, -1,
                                    line, (int)SHELL_COUNTOF(line));
    if (converted <= 0) {
        converted = MultiByteToWideChar(CP_ACP, 0, bounded, -1,
                                        line, (int)SHELL_COUNTOF(line));
    }
    if (converted <= 0) {
        line[0] = L'\0';
        return;
    }

    length = wcslen(line);
    while (length > 0u && (line[length - 1u] == L'\r' || line[length - 1u] == L'\n')) {
        line[--length] = L'\0';
    }
    if (length > 0u) shell_state_log(state, classify_line(line), line);
}

void consume_output(ShellState *state, const char *bytes, DWORD byte_count,
                           char *line, size_t line_capacity,
                           size_t *line_length, bool *truncating)
{
    DWORD index;
    for (index = 0u; index < byte_count; ++index) {
        const char ch = bytes[index];
        if (ch == '\n') {
            if (!*truncating) {
                push_decoded_line(state, line, *line_length);
            } else {
                shell_state_log(state, ENTRY_WARNING,
                    L"[output line truncated: exceeded shell line limit]");
            }
            *line_length = 0u;
            *truncating = false;
        } else if (*line_length + 1u < line_capacity) {
            line[(*line_length)++] = ch;
        } else {
            *truncating = true;
        }
    }
}

void bridge_log_win32_error(ShellState *state, const wchar_t *operation, DWORD error_code)
{
    wchar_t message[SHELL_MAX_LINE];
    (void)_snwprintf_s(message, SHELL_COUNTOF(message), _TRUNCATE,
                       L"%s failed (Win32 error %lu). Check the executable and working directory.",
                       operation, (unsigned long)error_code);
    shell_state_log(state, ENTRY_ERROR, message);
}
