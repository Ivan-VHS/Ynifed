#ifndef YNIFED_SHELL_APP_STATE_H
#define YNIFED_SHELL_APP_STATE_H

#include <windows.h>
#include <stdbool.h>
#include <stddef.h>

#include "theme.h"

#define SHELL_MAX_LOGS       600u
#define SHELL_MAX_LINE       768u
#define SHELL_MAX_CMD        2048u
#define SHELL_MAX_PATH       1024u
#define SHELL_MAX_TARGETS    4
#define SHELL_COUNTOF(array) (sizeof(array) / sizeof((array)[0]))

#define WM_SHELL_OUTPUT     (WM_APP + 41)
#define WM_SHELL_RUN_DONE   (WM_APP + 42)

typedef enum ShellView {
    VIEW_OVERVIEW = 0,
    VIEW_ARCHIVE,
    VIEW_YNI,
    VIEW_PROOF,
    VIEW_FUNCTION_ACCESS,
    VIEW_PROFILES,
    VIEW_COUNT
} ShellView;

typedef enum EntryLevel {
    ENTRY_INFO = 0,
    ENTRY_COMMAND,
    ENTRY_WARNING,
    ENTRY_ERROR
} EntryLevel;

typedef struct ShellTarget {
    wchar_t id[24];
    wchar_t title[80];
    wchar_t summary[200];
    wchar_t executable[SHELL_MAX_PATH];
    wchar_t arguments[SHELL_MAX_CMD];
    wchar_t working_directory[SHELL_MAX_PATH];
} ShellTarget;

typedef struct ShellLogEntry {
    EntryLevel level;
    wchar_t text[SHELL_MAX_LINE];
} ShellLogEntry;

typedef struct ShellState {
    CRITICAL_SECTION lock;
    bool lock_initialized;
    bool running;
    bool has_last_run;
    bool closing;

    ShellView view;
    int active_target;

    DWORD pid;
    DWORD last_exit_code;
    DWORD last_elapsed_ms;
    ULONGLONG started_tick;
    unsigned long run_count;
    unsigned long error_count;
    unsigned long warning_count;

    wchar_t repository_root[SHELL_MAX_PATH];
    wchar_t profile_file[SHELL_MAX_PATH];
    ShellTarget targets[SHELL_MAX_TARGETS];

    ShellLogEntry logs[SHELL_MAX_LOGS];
    size_t log_head;
    size_t log_count;
    int scroll_from_bottom;

    HANDLE process_handle;
    HANDLE job_handle;
    HANDLE reader_thread;

    HWND window;
    HWND command_edit;
    HWND executable_edit;
    HWND working_directory_edit;
    HWND browse_button;

    ShellTheme theme;
} ShellState;

bool shell_state_init(ShellState *state, HWND window);
void shell_state_destroy(ShellState *state);
void shell_state_log(ShellState *state, EntryLevel level, const wchar_t *line);
void shell_state_clear_logs(ShellState *state);
void shell_state_set_target(ShellState *state, int index);
void shell_state_save_profiles(ShellState *state);
void shell_state_find_repository_root(wchar_t *destination, size_t capacity);

#endif