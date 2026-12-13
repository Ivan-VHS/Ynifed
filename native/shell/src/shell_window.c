#include <windows.h>
#include <windowsx.h>
#include <stdio.h>
#include <wchar.h>

#include "main.h"
#include "ynifed_bridge.h"
#include "ynifed_ui.h"

#define ID_COMMAND_EDIT 1001
#define ID_EXECUTABLE_EDIT 1002
#define ID_WORKDIR_EDIT 1003
#define ID_BROWSE_BUTTON 1004

static void paint_window(HWND window)
{
    PAINTSTRUCT paint;
    RECT client;
    HDC target_dc = BeginPaint(window, &paint);
    HDC memory_dc;
    HBITMAP bitmap;
    HGDIOBJ previous_bitmap;

    GetClientRect(window, &client);
    memory_dc = CreateCompatibleDC(target_dc);
    if (memory_dc == NULL) {
        shell_ui_paint(window, target_dc, &client, &g_state.theme, &g_state);
        EndPaint(window, &paint);
        return;
    }
    bitmap = CreateCompatibleBitmap(target_dc,
        client.right > 0 ? client.right : 1,
        client.bottom > 0 ? client.bottom : 1);
    if (bitmap == NULL) {
        DeleteDC(memory_dc);
        shell_ui_paint(window, target_dc, &client, &g_state.theme, &g_state);
        EndPaint(window, &paint);
        return;
    }
    previous_bitmap = SelectObject(memory_dc, bitmap);
    shell_ui_paint(window, memory_dc, &client, &g_state.theme, &g_state);
    (void)BitBlt(target_dc, 0, 0, client.right, client.bottom,
                 memory_dc, 0, 0, SRCCOPY);
    (void)SelectObject(memory_dc, previous_bitmap);
    DeleteObject(bitmap);
    DeleteDC(memory_dc);
    EndPaint(window, &paint);
}

LRESULT CALLBACK window_proc(HWND window, UINT message,
                                    WPARAM wparam, LPARAM lparam)
{
    switch (message) {
    case WM_CREATE: {
        HFONT edit_font;
        if (!shell_state_init(&g_state, window)) {
            shell_state_destroy(&g_state);
            MessageBoxW(window, L"The Ynifed shell could not initialize its theme or repository context.",
                         g_application_name, MB_OK | MB_ICONERROR);
            return -1;
        }
        g_state_ready = true;
        g_state.command_edit = CreateWindowExW(WS_EX_CLIENTEDGE, L"EDIT", L"",
            WS_CHILD | WS_VISIBLE | WS_TABSTOP | ES_AUTOHSCROLL,
            0, 0, 100, 32, window, (HMENU)(INT_PTR)ID_COMMAND_EDIT,
            GetModuleHandleW(NULL), NULL);
        g_state.executable_edit = CreateWindowExW(WS_EX_CLIENTEDGE, L"EDIT", L"",
            WS_CHILD | WS_TABSTOP | ES_AUTOHSCROLL,
            0, 0, 100, 32, window, (HMENU)(INT_PTR)ID_EXECUTABLE_EDIT,
            GetModuleHandleW(NULL), NULL);
        g_state.working_directory_edit = CreateWindowExW(WS_EX_CLIENTEDGE, L"EDIT", L"",
            WS_CHILD | WS_TABSTOP | ES_AUTOHSCROLL,
            0, 0, 100, 32, window, (HMENU)(INT_PTR)ID_WORKDIR_EDIT,
            GetModuleHandleW(NULL), NULL);
        g_state.browse_button = CreateWindowExW(0, L"BUTTON", L"Browse executable…",
            WS_CHILD | WS_TABSTOP | BS_PUSHBUTTON,
            0, 0, 100, 32, window, (HMENU)(INT_PTR)ID_BROWSE_BUTTON,
            GetModuleHandleW(NULL), NULL);
        if (g_state.command_edit == NULL || g_state.executable_edit == NULL ||
            g_state.working_directory_edit == NULL || g_state.browse_button == NULL) {
            shell_state_log(&g_state, ENTRY_ERROR, L"Unable to create one or more native controls.");
            shell_state_destroy(&g_state);
            g_state_ready = false;
            return -1;
        }
        edit_font = g_state.theme.mono_font;
        SendMessageW(g_state.command_edit, WM_SETFONT, (WPARAM)edit_font, TRUE);
        SendMessageW(g_state.executable_edit, WM_SETFONT, (WPARAM)edit_font, TRUE);
        SendMessageW(g_state.working_directory_edit, WM_SETFONT, (WPARAM)edit_font, TRUE);
        SendMessageW(g_state.browse_button, WM_SETFONT, (WPARAM)g_state.theme.ui_bold_font, TRUE);
        load_target_controls();
        {
            RECT client;
            GetClientRect(window, &client);
            shell_ui_layout(window, &client, &g_state);
        }
        return 0;
    }
    case WM_SIZE:
        if (g_state_ready) {
            RECT client;
            GetClientRect(window, &client);
            shell_ui_layout(window, &client, &g_state);
            InvalidateRect(window, NULL, FALSE);
        }
        return 0;
    case WM_GETMINMAXINFO: {
        MINMAXINFO *minimum = (MINMAXINFO *)lparam;
        minimum->ptMinTrackSize.x = 1000;
        minimum->ptMinTrackSize.y = 660;
        return 0;
    }
    case WM_CTLCOLOREDIT:
        if (g_state_ready) {
            HDC dc = (HDC)wparam;
            SetTextColor(dc, YN_C_TEXT);
            SetBkColor(dc, YN_C_GRAPHITE);
            return (LRESULT)g_state.theme.input;
        }
        break;
    case WM_CTLCOLORBTN:
        if (g_state_ready) {
            HDC dc = (HDC)wparam;
            SetTextColor(dc, YN_C_TEXT);
            SetBkColor(dc, YN_C_PANEL);
            return (LRESULT)g_state.theme.panel;
        }
        break;
    case WM_COMMAND:
        switch (LOWORD(wparam)) {
        case ID_COMMAND_EDIT:
            if (HIWORD(wparam) == EN_CHANGE) update_target_from_controls();
            return 0;
        case ID_EXECUTABLE_EDIT:
        case ID_WORKDIR_EDIT:
            if (HIWORD(wparam) == EN_CHANGE) update_target_from_controls();
            return 0;
        case ID_BROWSE_BUTTON:
            if (HIWORD(wparam) == BN_CLICKED) browse_executable(window);
            return 0;
        case ID_RUN_COMMAND:
            run_current_target();
            return 0;
        case ID_STOP_COMMAND:
            shell_bridge_stop(&g_state);
            return 0;
        case ID_CLEAR_COMMAND:
            shell_state_clear_logs(&g_state);
            return 0;
        default:
            break;
        }
        break;
    case WM_LBUTTONDOWN:
        if (g_state_ready) {
            RECT client;
            POINT point;
            ShellHit hit;
            GetClientRect(window, &client);
            point.x = GET_X_LPARAM(lparam);
            point.y = GET_Y_LPARAM(lparam);
            hit = shell_ui_hit(&client, point, &g_state);
            if (hit == HIT_RUN) run_current_target();
            else if (hit == HIT_STOP) shell_bridge_stop(&g_state);
            else if (hit == HIT_CLEAR) shell_state_clear_logs(&g_state);
            else if (hit >= HIT_NAV_BASE && hit < HIT_NAV_BASE + VIEW_COUNT)
                select_view((ShellView)(hit - HIT_NAV_BASE));
            else if (hit >= HIT_TARGET_BASE && hit < HIT_TARGET_BASE + SHELL_MAX_TARGETS)
                select_target((int)(hit - HIT_TARGET_BASE));
        }
        return 0;
    case WM_MOUSEWHEEL:
        if (g_state_ready) {
            const int delta = GET_WHEEL_DELTA_WPARAM(wparam);
            EnterCriticalSection(&g_state.lock);
            if (delta > 0) {
                g_state.scroll_from_bottom += 3;
                if ((size_t)g_state.scroll_from_bottom > g_state.log_count)
                    g_state.scroll_from_bottom = (int)g_state.log_count;
            } else {
                g_state.scroll_from_bottom -= 3;
                if (g_state.scroll_from_bottom < 0) g_state.scroll_from_bottom = 0;
            }
            LeaveCriticalSection(&g_state.lock);
            InvalidateRect(window, NULL, FALSE);
        }
        return 0;
    case WM_SHELL_OUTPUT:
        InvalidateRect(window, NULL, FALSE);
        return 0;
    case WM_SHELL_RUN_DONE:
        if (g_state_ready) {
            wchar_t message_text[160];
            const DWORD code = (DWORD)wparam;
            const DWORD elapsed = (DWORD)lparam;
            shell_bridge_reap(&g_state);
            (void)_snwprintf_s(message_text, SHELL_COUNTOF(message_text), _TRUNCATE,
                L"Process finished: exit code %lu, elapsed %lu ms.",
                (unsigned long)code, (unsigned long)elapsed);
            shell_state_log(&g_state, code == 0u ? ENTRY_INFO : ENTRY_ERROR, message_text);
            if (g_state.closing) PostMessageW(window, WM_CLOSE, 0, 0);
            InvalidateRect(window, NULL, FALSE);
        }
        return 0;
    case WM_ERASEBKGND:
        return 1;
    case WM_PAINT:
        if (g_state_ready) paint_window(window);
        else {
            PAINTSTRUCT paint;
            (void)BeginPaint(window, &paint);
            EndPaint(window, &paint);
        }
        return 0;
    case WM_CLOSE:
        if (g_state_ready) {
            bool is_running;
            EnterCriticalSection(&g_state.lock);
            is_running = g_state.running;
            LeaveCriticalSection(&g_state.lock);
            if (is_running) {
                g_state.closing = true;
                shell_state_log(&g_state, ENTRY_WARNING,
                                L"Window close requested. Stopping the active child process before exit.");
                shell_bridge_stop(&g_state);
                return 0;
            }
        }
        if (g_state_ready) {
            update_target_from_controls();
            shell_state_save_profiles(&g_state);
        }
        DestroyWindow(window);
        return 0;
    case WM_DESTROY:
        if (g_state_ready) {
            shell_bridge_cleanup(&g_state);
            shell_state_destroy(&g_state);
            g_state_ready = false;
        }
        PostQuitMessage(0);
        return 0;
    default:
        break;
    }
    return DefWindowProcW(window, message, wparam, lparam);
}
