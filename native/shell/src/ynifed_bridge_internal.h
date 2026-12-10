#ifndef YNIFED_BRIDGE_INTERNAL_H
#define YNIFED_BRIDGE_INTERNAL_H

#include "ynifed_bridge.h"

#include <windows.h>
#include <stdbool.h>
#include <stddef.h>

typedef struct PipeReaderArgs {
    HWND window;
    ShellState *state;
    HANDLE pipe_read;
    HANDLE process;
    HANDLE job;
    ULONGLONG started_tick;
} PipeReaderArgs;

bool is_absolute_path(const wchar_t *path);
bool join_path(wchar_t *out, size_t capacity, const wchar_t *root, const wchar_t *path);
bool append_quoted_argument(wchar_t *out, size_t capacity, size_t *used, const wchar_t *argument);
void bridge_log_win32_error(ShellState *state, const wchar_t *operation, DWORD error_code);
void push_decoded_line(ShellState *state, const char *raw, size_t byte_count);
void consume_output(ShellState *state, const char *bytes, DWORD byte_count,
                    char *line, size_t line_capacity, size_t *line_length, bool *truncating);
DWORD WINAPI pipe_reader_thread(LPVOID parameter);

#endif