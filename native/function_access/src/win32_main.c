#define WIN32_LEAN_AND_MEAN
#include <windows.h>
#include <stdio.h>
#include <string.h>
#include <wchar.h>

#include "ivh/function_access.h"

enum {
    ID_SEARCH = 1001,
    ID_RESULTS = 1002,
    ID_DETAILS = 1003,
    ID_REQUEST_LABEL = 1004,
    ID_REQUEST = 1005,
    ID_RUN = 1006,
    ID_THEME = 1007
};

static HWND g_search;
static HWND g_results;
static HWND g_details;
static HWND g_request_label;
static HWND g_request;
static HWND g_run;
static HWND g_theme_button;


typedef struct fa_theme_palette {
    COLORREF page, surface, text, muted, accent, on_accent, border, selection;
} fa_theme_palette;
static const fa_theme_palette g_fa_palettes[9] = {
    {RGB(10,11,14),RGB(33,34,37),RGB(255,255,255),RGB(182,182,183),RGB(255,184,0),RGB(0,0,0),RGB(47,48,51),RGB(71,54,10)},
    {RGB(13,27,42),RGB(34,47,62),RGB(255,255,255),RGB(182,187,191),RGB(255,107,53),RGB(0,0,0),RGB(47,59,73),RGB(74,47,45)},
    {RGB(17,34,27),RGB(40,55,48),RGB(255,255,255),RGB(184,189,187),RGB(242,169,0),RGB(0,0,0),RGB(54,68,61),RGB(73,68,20)},
    {RGB(248,250,252),RGB(225,227,231),RGB(0,0,0),RGB(74,75,76),RGB(0,102,255),RGB(255,255,255),RGB(211,214,218),RGB(186,213,253)},
    {RGB(250,246,240),RGB(229,225,219),RGB(0,0,0),RGB(75,74,72),RGB(217,78,52),RGB(0,0,0),RGB(216,212,207),RGB(242,204,193)},
    {RGB(238,244,242),RGB(216,223,222),RGB(0,0,0),RGB(71,73,73),RGB(255,79,94),RGB(0,0,0),RGB(203,211,211),RGB(242,203,205)},
    {RGB(6,18,30),RGB(28,41,51),RGB(255,255,255),RGB(180,184,188),RGB(0,229,168),RGB(0,0,0),RGB(42,54,64),RGB(4,71,64)},
    {RGB(27,16,38),RGB(49,39,58),RGB(255,255,255),RGB(187,183,190),RGB(245,183,0),RGB(0,0,0),RGB(63,53,71),RGB(82,58,28)},
    {RGB(12,15,13),RGB(35,38,36),RGB(255,255,255),RGB(182,183,182),RGB(163,230,53),RGB(0,0,0),RGB(49,52,50),RGB(50,69,23)}
};
static int g_theme_index = 4;
static HBRUSH g_page_brush, g_surface_brush, g_accent_brush;

static const fa_theme_palette *active_theme(void)
{
    return &g_fa_palettes[g_theme_index < 0 || g_theme_index >= 9 ? 0 : g_theme_index];
}
static void rebuild_theme_brushes(void)
{
    HBRUSH page = CreateSolidBrush(active_theme()->page);
    HBRUSH surface = CreateSolidBrush(active_theme()->surface);
    HBRUSH accent = CreateSolidBrush(active_theme()->accent);
    if (page != NULL) { if (g_page_brush) DeleteObject(g_page_brush); g_page_brush = page; }
    if (surface != NULL) { if (g_surface_brush) DeleteObject(g_surface_brush); g_surface_brush = surface; }
    if (accent != NULL) { if (g_accent_brush) DeleteObject(g_accent_brush); g_accent_brush = accent; }
}
static void load_theme_state(void)
{
    HKEY key;
    DWORD value = (DWORD)DEFAULT_THEME_INDEX, size = sizeof(value), type = REG_DWORD;
    if (RegOpenKeyExW(HKEY_CURRENT_USER, L"Software\\Ivan-VHS\\Ynifed\\FunctionAccess\\UI", 0, KEY_QUERY_VALUE, &key) == ERROR_SUCCESS) {
        if (RegQueryValueExW(key, L"NaturalTriad", NULL, &type, (LPBYTE)&value, &size) == ERROR_SUCCESS
            && type == REG_DWORD && value < 9u) g_theme_index = (int)value;
        RegCloseKey(key);
    }
}
static void save_theme_state(void)
{
    HKEY key;
    DWORD disposition = 0, value = (DWORD)g_theme_index;
    if (RegCreateKeyExW(HKEY_CURRENT_USER, L"Software\\Ivan-VHS\\Ynifed\\FunctionAccess\\UI", 0, NULL, 0,
                        KEY_SET_VALUE, NULL, &key, &disposition) != ERROR_SUCCESS) return;
    (void)RegSetValueExW(key, L"NaturalTriad", 0, REG_DWORD,
                         (const BYTE *)&value, sizeof(value));
    RegCloseKey(key);
}
static void update_theme_button(void)
{
    wchar_t label[32];
    (void)swprintf(label, sizeof(label) / sizeof(label[0]), L"Theme %02d / 09", g_theme_index + 1);
    if (g_theme_button != NULL) SetWindowTextW(g_theme_button, label);
}

static int utf8_to_wide(const char *source, wchar_t *destination, int capacity)
{
    if (source == NULL || destination == NULL || capacity <= 0) return 0;
    return MultiByteToWideChar(CP_UTF8, MB_ERR_INVALID_CHARS, source, -1,
                               destination, capacity);
}

static int wide_to_utf8(const wchar_t *source, char *destination, int capacity)
{
    if (source == NULL || destination == NULL || capacity <= 0) return 0;
    return WideCharToMultiByte(CP_UTF8, WC_ERR_INVALID_CHARS, source, -1,
                               destination, capacity, NULL, NULL);
}

static const fa_item *selected_item(void)
{
    const LRESULT selected = SendMessageW(g_results, LB_GETCURSEL, 0, 0);
    const LRESULT stored_index = selected == LB_ERR
        ? LB_ERR : SendMessageW(g_results, LB_GETITEMDATA, (WPARAM)selected, 0);
    size_t count;
    const fa_item *items = fa_registry_items(&count);

    if (stored_index == LB_ERR || stored_index < 0 ||
        (size_t)stored_index >= count) return NULL;
    return &items[(size_t)stored_index];
}

static void show_selected(void)
{
    const fa_item *item = selected_item();
    char text[4096];
    wchar_t wide_text[4096];

    if (item == NULL) {
        EnableWindow(g_run, FALSE);
        SetWindowTextW(g_details, L"Select a function to inspect its route and maturity.");
        return;
    }

    (void)snprintf(text, sizeof(text),
        "FUNCTION: %s\r\n"
        "AREA: %s\r\n"
        "MATURITY: %s\r\n"
        "ROUTE: %s\r\n"
        "C ACTION: %s\r\n"
        "ENTRY POINT: %s\r\n\r\n"
        "BOUNDARY / LIMITATION:\r\n%s\r\n\r\n"
        "Only actions connected to a native C handler can be run here. "
        "Host-only and planned routes remain visible but do not get a fake Run button.",
        item->name, item->area, fa_status_name(item->status),
        fa_route_name(item->route),
        fa_registry_action_available(item->id) ? "CONNECTED" : "NOT CONNECTED",
        item->entry_point, item->boundary);

    if (utf8_to_wide(text, wide_text,
                     (int)(sizeof(wide_text) / sizeof(wide_text[0]))) > 0) {
        SetWindowTextW(g_details, wide_text);
    }
    EnableWindow(g_run, fa_registry_action_available(item->id) ? TRUE : FALSE);
}

static void refresh_results(void)
{
    wchar_t wide_query[256];
    char query[1024];
    const fa_item *matches[256];
    const size_t visible = sizeof(matches) / sizeof(matches[0]);
    size_t found;
    size_t index;

    if (g_search == NULL || g_results == NULL) return;
    GetWindowTextW(g_search, wide_query,
                   (int)(sizeof(wide_query) / sizeof(wide_query[0])));
    if (!wide_to_utf8(wide_query, query, (int)sizeof(query))) query[0] = '\0';

    SendMessageW(g_results, LB_RESETCONTENT, 0, 0);
    found = fa_registry_find_matches(query, matches, visible);
    for (index = 0u; index < found && index < visible; ++index) {
        char line[1024];
        wchar_t wide_line[1024];
        const fa_item *item = matches[index];
        size_t item_index;
        size_t all_count;
        const fa_item *all_items = fa_registry_items(&all_count);
        LRESULT row;

        (void)snprintf(line, sizeof(line), "%s  [%s]  [%s]  %s",
            item->id, fa_status_name(item->status),
            fa_registry_action_available(item->id) ? "RUN" : "INFO", item->name);
        if (!utf8_to_wide(line, wide_line,
                          (int)(sizeof(wide_line) / sizeof(wide_line[0])))) continue;
        row = SendMessageW(g_results, LB_ADDSTRING, 0, (LPARAM)wide_line);
        if (row == LB_ERR || row == LB_ERRSPACE) continue;
        for (item_index = 0u; item_index < all_count; ++item_index) {
            if (&all_items[item_index] == item) {
                SendMessageW(g_results, LB_SETITEMDATA,
                             (WPARAM)row, (LPARAM)item_index);
                break;
            }
        }
    }

    if (found == 0u) {
        SetWindowTextW(g_details, L"No matching functions. Try a different search.");
        EnableWindow(g_run, FALSE);
    } else {
        SendMessageW(g_results, LB_SETCURSEL, 0, 0);
        show_selected();
        if (found > visible) {
            wchar_t note[160];
            (void)swprintf(note, sizeof(note) / sizeof(note[0]),
                L"\r\n\r\nShowing the first %zu of %zu matching functions.",
                visible, found);
            SendMessageW(g_details, EM_SETSEL, (WPARAM)-1, (LPARAM)-1);
            SendMessageW(g_details, EM_REPLACESEL, FALSE, (LPARAM)note);
        }
    }
}

static void run_selected(void)
{
    const fa_item *item = selected_item();
    wchar_t wide_request[1024];
    char request[4096];
    char output[16384];
    char combined[17408];
    wchar_t wide_output[17408];
    fa_action_result result;

    if (item == NULL) return;
    if (!fa_registry_action_available(item->id)) {
        EnableWindow(g_run, FALSE);
        return;
    }
    GetWindowTextW(g_request, wide_request,
                   (int)(sizeof(wide_request) / sizeof(wide_request[0])));
    if (!wide_to_utf8(wide_request, request, (int)sizeof(request))) {
        SetWindowTextW(g_details, L"Request input is not valid UTF-8.");
        return;
    }
    result = fa_registry_execute(item->id, request, output, sizeof(output));
    (void)snprintf(combined, sizeof(combined),
        "ACTION: %s\r\nFUNCTION: %s\r\n\r\n%s",
        fa_action_result_name(result), item->name, output);
    if (utf8_to_wide(combined, wide_output,
                     (int)(sizeof(wide_output) / sizeof(wide_output[0]))) > 0) {
        SetWindowTextW(g_details, wide_output);
    }
}

static void layout_controls(HWND window)
{
    RECT client;
    int width;
    int height;
    int left_width;
    int right_x;
    int right_width;

    GetClientRect(window, &client);
    width = client.right - client.left;
    height = client.bottom - client.top;
    left_width = width * 48 / 100;
    right_x = left_width;
    right_width = width - right_x - 16;

    MoveWindow(g_search, 16, 16, width - 148, 30, TRUE);
    if (g_theme_button != NULL) MoveWindow(g_theme_button, width - 124, 16, 108, 30, TRUE);
    MoveWindow(g_results, 16, 58, left_width - 24, height - 74, TRUE);
    MoveWindow(g_details, right_x, 58, right_width, height - 150, TRUE);
    MoveWindow(g_request_label, right_x, height - 82, right_width, 20, TRUE);
    MoveWindow(g_request, right_x, height - 56, right_width - 106, 28, TRUE);
    MoveWindow(g_run, width - 108, height - 56, 92, 28, TRUE);
}

static LRESULT CALLBACK window_proc(HWND window, UINT message,
                                    WPARAM wparam, LPARAM lparam)
{
    switch (message) {
    case WM_CREATE: {
        HFONT font = (HFONT)GetStockObject(DEFAULT_GUI_FONT);
        load_theme_state();
        rebuild_theme_brushes();
        g_theme_button = CreateWindowExW(0, L"BUTTON", L"Theme 01 / 09",
            WS_CHILD | WS_VISIBLE | WS_TABSTOP | BS_PUSHBUTTON,
            0, 0, 10, 10, window, (HMENU)(INT_PTR)ID_THEME, GetModuleHandleW(NULL), NULL);
        g_search = CreateWindowExW(WS_EX_CLIENTEDGE, L"EDIT", L"",
            WS_CHILD | WS_VISIBLE | WS_TABSTOP | ES_AUTOHSCROLL,
            0, 0, 10, 10, window, (HMENU)(INT_PTR)ID_SEARCH,
            GetModuleHandleW(NULL), NULL);
        g_results = CreateWindowExW(WS_EX_CLIENTEDGE, L"LISTBOX", L"",
            WS_CHILD | WS_VISIBLE | WS_TABSTOP | WS_VSCROLL |
            LBS_NOTIFY | LBS_NOINTEGRALHEIGHT,
            0, 0, 10, 10, window, (HMENU)(INT_PTR)ID_RESULTS,
            GetModuleHandleW(NULL), NULL);
        g_details = CreateWindowExW(WS_EX_CLIENTEDGE, L"EDIT", L"",
            WS_CHILD | WS_VISIBLE | WS_TABSTOP | WS_VSCROLL |
            ES_MULTILINE | ES_AUTOVSCROLL | ES_READONLY,
            0, 0, 10, 10, window, (HMENU)(INT_PTR)ID_DETAILS,
            GetModuleHandleW(NULL), NULL);
        g_request_label = CreateWindowExW(0, L"STATIC",
            L"Native C action request (path or bounded arguments)",
            WS_CHILD | WS_VISIBLE | SS_LEFT,
            0, 0, 10, 10, window, (HMENU)(INT_PTR)ID_REQUEST_LABEL,
            GetModuleHandleW(NULL), NULL);
        g_request = CreateWindowExW(WS_EX_CLIENTEDGE, L"EDIT", L"",
            WS_CHILD | WS_VISIBLE | WS_TABSTOP | ES_AUTOHSCROLL,
            0, 0, 10, 10, window, (HMENU)(INT_PTR)ID_REQUEST,
            GetModuleHandleW(NULL), NULL);
        g_run = CreateWindowExW(0, L"BUTTON", L"Run C action",
            WS_CHILD | WS_VISIBLE | WS_TABSTOP | BS_DEFPUSHBUTTON,
            0, 0, 10, 10, window, (HMENU)(INT_PTR)ID_RUN,
            GetModuleHandleW(NULL), NULL);
        if (g_search == NULL || g_results == NULL || g_details == NULL ||
            g_request_label == NULL || g_request == NULL || g_run == NULL || g_theme_button == NULL) {
            return -1;
        }
        SendMessageW(g_search, WM_SETFONT, (WPARAM)font, TRUE);
        SendMessageW(g_results, WM_SETFONT, (WPARAM)font, TRUE);
        SendMessageW(g_details, WM_SETFONT, (WPARAM)font, TRUE);
        SendMessageW(g_request_label, WM_SETFONT, (WPARAM)font, TRUE);
        SendMessageW(g_request, WM_SETFONT, (WPARAM)font, TRUE);
        SendMessageW(g_run, WM_SETFONT, (WPARAM)font, TRUE);
        SendMessageW(g_theme_button, WM_SETFONT, (WPARAM)font, TRUE);
        update_theme_button();
        refresh_results();
        return 0;
    }
    case WM_SIZE:
        if (g_search != NULL && g_results != NULL && g_details != NULL &&
            g_request != NULL && g_run != NULL && g_theme_button != NULL) layout_controls(window);
        return 0;
    case WM_COMMAND:
        if (LOWORD(wparam) == ID_SEARCH && HIWORD(wparam) == EN_CHANGE) {
            refresh_results();
            return 0;
        }
        if (LOWORD(wparam) == ID_RESULTS &&
            (HIWORD(wparam) == LBN_SELCHANGE || HIWORD(wparam) == LBN_DBLCLK)) {
            show_selected();
            return 0;
        }
        if (LOWORD(wparam) == ID_RUN && HIWORD(wparam) == BN_CLICKED) {
            run_selected();
            return 0;
        }
        if (LOWORD(wparam) == ID_THEME && HIWORD(wparam) == BN_CLICKED) {
            g_theme_index = (g_theme_index + 1) % 9;
            rebuild_theme_brushes();
            save_theme_state();
            update_theme_button();
            InvalidateRect(window, NULL, TRUE);
            RedrawWindow(window, NULL, NULL, RDW_INVALIDATE | RDW_ALLCHILDREN);
            return 0;
        }
        break;
    case WM_KEYDOWN:
        if (wparam == VK_F5) {
            run_selected();
            return 0;
        }
        break;
    case WM_ERASEBKGND: {
        RECT area;
        GetClientRect(window, &area);
        if (g_page_brush != NULL) FillRect((HDC)wparam, &area, g_page_brush);
        return 1;
    }
    case WM_CTLCOLORSTATIC: {
        HDC dc = (HDC)wparam;
        SetTextColor(dc, active_theme()->text);
        SetBkMode(dc, TRANSPARENT);
        return (LRESULT)(g_page_brush != NULL ? g_page_brush : GetStockObject(WHITE_BRUSH));
    }
    case WM_CTLCOLOREDIT:
    case WM_CTLCOLORLISTBOX: {
        HDC dc = (HDC)wparam;
        SetTextColor(dc, active_theme()->text);
        SetBkColor(dc, active_theme()->surface);
        return (LRESULT)(g_surface_brush != NULL ? g_surface_brush : GetStockObject(WHITE_BRUSH));
    }
    case WM_CTLCOLORBTN: {
        HDC dc = (HDC)wparam;
        SetTextColor(dc, active_theme()->on_accent);
        SetBkColor(dc, active_theme()->accent);
        return (LRESULT)(g_accent_brush != NULL ? g_accent_brush : GetStockObject(BLACK_BRUSH));
    }
    case WM_DESTROY:
        if (g_page_brush != NULL) DeleteObject(g_page_brush);
        if (g_surface_brush != NULL) DeleteObject(g_surface_brush);
        if (g_accent_brush != NULL) DeleteObject(g_accent_brush);
        PostQuitMessage(0);
        return 0;
    default:
        break;
    }
    return DefWindowProcW(window, message, wparam, lparam);
}

int WINAPI WinMain(HINSTANCE instance, HINSTANCE previous,
                   LPSTR command_line, int show_command)
{
    WNDCLASSW window_class;
    HWND window;
    MSG message;
    (void)previous;
    (void)command_line;

    if (!fa_registry_validate()) {
        MessageBoxW(NULL, L"The function registry failed validation.",
                    L"Function Access", MB_ICONERROR | MB_OK);
        return 2;
    }

    ZeroMemory(&window_class, sizeof(window_class));
    window_class.lpfnWndProc = window_proc;
    window_class.hInstance = instance;
    window_class.hCursor = LoadCursorW(NULL, MAKEINTRESOURCEW(32512));
    window_class.hbrBackground = (HBRUSH)(COLOR_WINDOW + 1);
    window_class.lpszClassName = L"IVHFunctionAccessWindow";
    if (RegisterClassW(&window_class) == 0) return 2;

    window = CreateWindowExW(0, window_class.lpszClassName,
        L"Function Access // Native C11",
        WS_OVERLAPPEDWINDOW, CW_USEDEFAULT, CW_USEDEFAULT,
        1180, 780, NULL, NULL, instance, NULL);
    if (window == NULL) return 2;
    ShowWindow(window, show_command);
    UpdateWindow(window);

    while (GetMessageW(&message, NULL, 0, 0) > 0) {
        TranslateMessage(&message);
        DispatchMessageW(&message);
    }
    return (int)message.wParam;
}
