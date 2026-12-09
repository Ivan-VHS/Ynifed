#include "app_state.h"

#include <stdio.h>
#include <wchar.h>
#include <string.h>

static bool path_join(wchar_t *out, size_t capacity, const wchar_t *left, const wchar_t *right)
{
    int written;
    size_t left_length;
    if (out == NULL || capacity == 0u || left == NULL || right == NULL) return false;
    left_length = wcslen(left);
    if (left_length == 0u) return false;
    if (left[left_length - 1u] == L'\\' || left[left_length - 1u] == L'/') {
        written = _snwprintf_s(out, capacity, _TRUNCATE, L"%s%s", left, right);
    } else {
        written = _snwprintf_s(out, capacity, _TRUNCATE, L"%s\\%s", left, right);
    }
    return written >= 0;
}

static bool file_exists_at(const wchar_t *directory, const wchar_t *relative)
{
    wchar_t path[SHELL_MAX_PATH];
    DWORD attributes;
    if (!path_join(path, SHELL_COUNTOF(path), directory, relative)) return false;
    attributes = GetFileAttributesW(path);
    return attributes != INVALID_FILE_ATTRIBUTES &&
           (attributes & FILE_ATTRIBUTE_DIRECTORY) == 0u;
}

static void parent_directory(wchar_t *path)
{
    wchar_t *slash;
    if (path == NULL) return;
    slash = wcsrchr(path, L'\\');
    if (slash == NULL) slash = wcsrchr(path, L'/');
    if (slash == NULL) return;
    if (slash == path) {
        path[1] = L'\0';
    } else if (slash == path + 2 && path[1] == L':') {
        slash[1] = L'\0';
    } else {
        *slash = L'\0';
    }
}

void shell_state_find_repository_root(wchar_t *destination, size_t capacity)
{
    wchar_t module_path[SHELL_MAX_PATH];
    DWORD length;
    unsigned int depth;

    if (destination == NULL || capacity == 0u) return;
    destination[0] = L'\0';
    length = GetModuleFileNameW(NULL, module_path, (DWORD)SHELL_COUNTOF(module_path));
    if (length == 0u || length >= SHELL_COUNTOF(module_path)) {
        (void)GetCurrentDirectoryW((DWORD)capacity, destination);
        return;
    }
    parent_directory(module_path);

    for (depth = 0u; depth < 10u; ++depth) {
        if (file_exists_at(module_path, L"pyproject.toml") &&
            file_exists_at(module_path, L"native\\CMakeLists.txt")) {
            (void)wcsncpy_s(destination, capacity, module_path, _TRUNCATE);
            return;
        }
        {
            wchar_t previous[SHELL_MAX_PATH];
            (void)wcsncpy_s(previous, SHELL_COUNTOF(previous), module_path, _TRUNCATE);
            parent_directory(module_path);
            if (wcscmp(previous, module_path) == 0) break;
        }
    }
    (void)GetCurrentDirectoryW((DWORD)capacity, destination);
}


static bool profile_file_init(ShellState *state)
{
    wchar_t local_data[SHELL_MAX_PATH];
    wchar_t vendor_directory[SHELL_MAX_PATH];
    wchar_t app_directory[SHELL_MAX_PATH];
    DWORD length;
    DWORD attributes;

    length = GetEnvironmentVariableW(L"LOCALAPPDATA", local_data,
                                     (DWORD)SHELL_COUNTOF(local_data));
    if (length == 0u || length >= SHELL_COUNTOF(local_data)) return false;
    if (_snwprintf_s(vendor_directory, SHELL_COUNTOF(vendor_directory), _TRUNCATE,
                     L"%s\\Ivan-VHS", local_data) < 0) return false;
    if (!CreateDirectoryW(vendor_directory, NULL) && GetLastError() != ERROR_ALREADY_EXISTS) {
        return false;
    }
    if (_snwprintf_s(app_directory, SHELL_COUNTOF(app_directory), _TRUNCATE,
                     L"%s\\Ynifed", vendor_directory) < 0) return false;
    if (!CreateDirectoryW(app_directory, NULL) && GetLastError() != ERROR_ALREADY_EXISTS) {
        return false;
    }
    attributes = GetFileAttributesW(app_directory);
    if (attributes == INVALID_FILE_ATTRIBUTES ||
        (attributes & FILE_ATTRIBUTE_DIRECTORY) == 0u) return false;
    if (_snwprintf_s(state->profile_file, SHELL_COUNTOF(state->profile_file), _TRUNCATE,
                     L"%s\\shell.ini", app_directory) < 0) return false;
    return true;
}

static void profile_file_load(ShellState *state)
{
    unsigned int index;
    if (state == NULL || state->profile_file[0] == L'\0') return;
    for (index = 0u; index < SHELL_MAX_TARGETS; ++index) {
        wchar_t value[SHELL_MAX_PATH];
        const ShellTarget *target = &state->targets[index];
        GetPrivateProfileStringW(L"executables", target->id, target->executable,
                                 value, (DWORD)SHELL_COUNTOF(value), state->profile_file);
        (void)wcsncpy_s(state->targets[index].executable,
                        SHELL_COUNTOF(state->targets[index].executable), value, _TRUNCATE);
        GetPrivateProfileStringW(L"working-directories", target->id,
                                 target->working_directory, value,
                                 (DWORD)SHELL_COUNTOF(value), state->profile_file);
        (void)wcsncpy_s(state->targets[index].working_directory,
                        SHELL_COUNTOF(state->targets[index].working_directory), value, _TRUNCATE);
    }
}

static void target_set(ShellTarget *target, const wchar_t *id,
                       const wchar_t *title, const wchar_t *summary,
                       const wchar_t *executable, const wchar_t *arguments,
                       const wchar_t *working_directory)
{
    (void)wcsncpy_s(target->id, SHELL_COUNTOF(target->id), id, _TRUNCATE);
    (void)wcsncpy_s(target->title, SHELL_COUNTOF(target->title), title, _TRUNCATE);
    (void)wcsncpy_s(target->summary, SHELL_COUNTOF(target->summary), summary, _TRUNCATE);
    (void)wcsncpy_s(target->executable, SHELL_COUNTOF(target->executable), executable, _TRUNCATE);
    (void)wcsncpy_s(target->arguments, SHELL_COUNTOF(target->arguments), arguments, _TRUNCATE);
    (void)wcsncpy_s(target->working_directory, SHELL_COUNTOF(target->working_directory),
                    working_directory, _TRUNCATE);
}

bool shell_state_init(ShellState *state, HWND window)
{
    unsigned int index;
    if (state == NULL) return false;
    memset(state, 0, sizeof(*state));
    InitializeCriticalSection(&state->lock);
    state->lock_initialized = true;
    state->window = window;
    state->view = VIEW_OVERVIEW;
    state->active_target = 0;
    state->last_exit_code = STILL_ACTIVE;

    shell_state_find_repository_root(state->repository_root, SHELL_COUNTOF(state->repository_root));
    if (state->repository_root[0] == L'\0') return false;

    target_set(&state->targets[0], L"ARCHIVE", L"Decision Archive",
        L"Python CLI · local SQLite decision history, revisions and audit chain",
        L"python", L"-m ynifed timeline --format list", state->repository_root);
    target_set(&state->targets[1], L"YNI", L"YNI Repository Graph",
        L"Native C11 parser, validator and bounded read-only graph tracing",
        L"build\\native\\Release\\ynifed-native.exe",
        L"validate language\\examples\\ivan-vhs-federation.yni", state->repository_root);
    target_set(&state->targets[2], L"PROOF", L"Ynifed-Core Proof",
        L"Python frontend and contract proof prototype; UNKNOWN is not treated as proven",
        L"python", L"-m ynifed_core prove examples\\safe_increment.ynf --target-bits 64 --timeout-ms 5000 --json",
        state->repository_root);
    target_set(&state->targets[3], L"ACCESS", L"Function Access Registry",
        L"Native C11 registry; INFO entries stay non-executable unless a C action is connected",
        L"build\\function-access\\Release\\function_access.exe", L"check",
        state->repository_root);

    for (index = 0u; index < SHELL_MAX_TARGETS; ++index) {
        if (state->targets[index].working_directory[0] == L'\0') {
            (void)wcsncpy_s(state->targets[index].working_directory,
                SHELL_COUNTOF(state->targets[index].working_directory),
                state->repository_root, _TRUNCATE);
        }
    }

    if (profile_file_init(state)) {
        profile_file_load(state);
        shell_state_log(state, ENTRY_INFO, L"Execution profiles loaded from the local user configuration.");
    } else {
        shell_state_log(state, ENTRY_WARNING,
            L"Local profile storage is unavailable; executable edits will last for this session only.");
    }

    if (!shell_theme_init(&state->theme)) return false;
    shell_state_log(state, ENTRY_INFO, L"Ynifed Native Shell initialized.");
    shell_state_log(state, ENTRY_INFO, L"Local execution only. No remote repository mutation or background sync is performed.");
    shell_state_log(state, ENTRY_INFO, L"Python targets require the project package to be installed in the selected Python environment.");
    return true;
}

void shell_state_destroy(ShellState *state)
{
    if (state == NULL) return;
    shell_theme_destroy(&state->theme);
    if (state->lock_initialized) {
        DeleteCriticalSection(&state->lock);
        state->lock_initialized = false;
    }
}

void shell_state_log(ShellState *state, EntryLevel level, const wchar_t *line)
{
    size_t slot;
    if (state == NULL || line == NULL || !state->lock_initialized) return;

    EnterCriticalSection(&state->lock);
    if (level == ENTRY_ERROR) ++state->error_count;
    if (level == ENTRY_WARNING) ++state->warning_count;

    if (state->log_count < SHELL_MAX_LOGS) {
        slot = (state->log_head + state->log_count) % SHELL_MAX_LOGS;
        ++state->log_count;
    } else {
        slot = state->log_head;
        state->log_head = (state->log_head + 1u) % SHELL_MAX_LOGS;
    }
    state->logs[slot].level = level;
    (void)wcsncpy_s(state->logs[slot].text, SHELL_COUNTOF(state->logs[slot].text),
                    line, _TRUNCATE);
    state->scroll_from_bottom = 0;
    LeaveCriticalSection(&state->lock);

    if (state->window != NULL) (void)PostMessageW(state->window, WM_SHELL_OUTPUT, 0, 0);
}

void shell_state_clear_logs(ShellState *state)
{
    if (state == NULL || !state->lock_initialized) return;
    EnterCriticalSection(&state->lock);
    state->log_head = 0u;
    state->log_count = 0u;
    state->scroll_from_bottom = 0;
    state->error_count = 0u;
    state->warning_count = 0u;
    LeaveCriticalSection(&state->lock);
    if (state->window != NULL) InvalidateRect(state->window, NULL, FALSE);
}

void shell_state_set_target(ShellState *state, int index)
{
    if (state == NULL || index < 0 || index >= SHELL_MAX_TARGETS) return;
    state->active_target = index;
}

void shell_state_save_profiles(ShellState *state)
{
    unsigned int index;
    bool success = true;
    if (state == NULL || state->profile_file[0] == L'\0') return;

    for (index = 0u; index < SHELL_MAX_TARGETS; ++index) {
        const ShellTarget *target = &state->targets[index];
        if (!WritePrivateProfileStringW(L"executables", target->id,
                                        target->executable, state->profile_file)) {
            success = false;
        }
        if (!WritePrivateProfileStringW(L"working-directories", target->id,
                                        target->working_directory, state->profile_file)) {
            success = false;
        }
    }
    (void)WritePrivateProfileStringW(NULL, NULL, NULL, state->profile_file);
    if (!success) {
        shell_state_log(state, ENTRY_WARNING,
            L"Could not persist every execution profile to the local user configuration.");
    }
}