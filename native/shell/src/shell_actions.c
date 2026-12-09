#include <windows.h>
#include <commdlg.h>
#include <string.h>
#include <wchar.h>

#include "main.h"
#include "ynifed_bridge.h"
#include "ynifed_ui.h"


void update_target_from_controls(void)
{
    ShellTarget *target;
    if (!g_state_ready || g_state.active_target < 0 ||
        g_state.active_target >= SHELL_MAX_TARGETS) return;
    target = &g_state.targets[g_state.active_target];

    if (g_state.command_edit != NULL) {
        (void)GetWindowTextW(g_state.command_edit, target->arguments,
                            (int)SHELL_COUNTOF(target->arguments));
    }
    if (g_state.executable_edit != NULL) {
        (void)GetWindowTextW(g_state.executable_edit, target->executable,
                            (int)SHELL_COUNTOF(target->executable));
    }
    if (g_state.working_directory_edit != NULL) {
        (void)GetWindowTextW(g_state.working_directory_edit, target->working_directory,
                            (int)SHELL_COUNTOF(target->working_directory));
    }
}

void load_target_controls(void)
{
    const ShellTarget *target;
    if (!g_state_ready || g_state.active_target < 0 ||
        g_state.active_target >= SHELL_MAX_TARGETS) return;
    target = &g_state.targets[g_state.active_target];
    if (g_state.command_edit != NULL) SetWindowTextW(g_state.command_edit, target->arguments);
    if (g_state.executable_edit != NULL) SetWindowTextW(g_state.executable_edit, target->executable);
    if (g_state.working_directory_edit != NULL) SetWindowTextW(g_state.working_directory_edit,
                                                                target->working_directory);
}

void select_view(ShellView view)
{
    if (!g_state_ready || view < VIEW_OVERVIEW || view >= VIEW_COUNT) return;
    update_target_from_controls();
    shell_state_save_profiles(&g_state);
    g_state.view = view;
    switch (view) {
    case VIEW_ARCHIVE: shell_state_set_target(&g_state, 0); break;
    case VIEW_YNI: shell_state_set_target(&g_state, 1); break;
    case VIEW_PROOF: shell_state_set_target(&g_state, 2); break;
    case VIEW_FUNCTION_ACCESS: shell_state_set_target(&g_state, 3); break;
    case VIEW_OVERVIEW:
    case VIEW_PROFILES:
    default: break;
    }
    load_target_controls();
    {
        RECT client;
        GetClientRect(g_state.window, &client);
        shell_ui_layout(g_state.window, &client, &g_state);
    }
    InvalidateRect(g_state.window, NULL, FALSE);
}

void select_target(int index)
{
    ShellView view;
    if (!g_state_ready || index < 0 || index >= SHELL_MAX_TARGETS) return;
    update_target_from_controls();
    shell_state_save_profiles(&g_state);
    shell_state_set_target(&g_state, index);
    switch (index) {
    case 0: view = VIEW_ARCHIVE; break;
    case 1: view = VIEW_YNI; break;
    case 2: view = VIEW_PROOF; break;
    case 3: view = VIEW_FUNCTION_ACCESS; break;
    default: view = VIEW_OVERVIEW; break;
    }
    g_state.view = view;
    load_target_controls();
    {
        RECT client;
        GetClientRect(g_state.window, &client);
        shell_ui_layout(g_state.window, &client, &g_state);
    }
    InvalidateRect(g_state.window, NULL, FALSE);
}

void run_current_target(void)
{
    update_target_from_controls();
    shell_state_save_profiles(&g_state);
    if (!shell_bridge_run(&g_state)) {
        InvalidateRect(g_state.window, NULL, FALSE);
    }
}

void browse_executable(HWND window)
{
    OPENFILENAMEW dialog;
    wchar_t path[SHELL_MAX_PATH];
    memset(&dialog, 0, sizeof(dialog));
    memset(path, 0, sizeof(path));
    update_target_from_controls();
    (void)wcsncpy_s(path, SHELL_COUNTOF(path),
        g_state.targets[g_state.active_target].executable, _TRUNCATE);

    dialog.lStructSize = (DWORD)sizeof(dialog);
    dialog.hwndOwner = window;
    dialog.lpstrFilter = L"Windows executable (*.exe)\0*.exe\0All files (*.*)\0*.*\0\0";
    dialog.lpstrFile = path;
    dialog.nMaxFile = (DWORD)SHELL_COUNTOF(path);
    dialog.lpstrInitialDir = g_state.repository_root;
    dialog.Flags = OFN_FILEMUSTEXIST | OFN_PATHMUSTEXIST | OFN_NOCHANGEDIR | OFN_HIDEREADONLY;
    dialog.lpstrTitle = L"Select Ynifed target executable";

    if (GetOpenFileNameW(&dialog)) {
        SetWindowTextW(g_state.executable_edit, path);
        update_target_from_controls();
        InvalidateRect(window, NULL, FALSE);
    }
}
