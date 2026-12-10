#include "ynifed_ui.h"

#include <stdio.h>
#include <wchar.h>

#define TOP_HEIGHT       82
#define NAV_WIDTH        226
#define FOOTER_HEIGHT    32
#define LOG_PANEL_HEIGHT 220
#define CONTENT_GUTTER   26

static RECT nav_item_rect(int index)
{
    const int top = TOP_HEIGHT + 18 + index * 48;
    RECT rectangle = { 12, top, NAV_WIDTH - 12, top + 40 };
    return rectangle;
}

static RECT target_card_rect(const RECT *client, int index)
{
    const int left = NAV_WIDTH + CONTENT_GUTTER;
    const int gap = 18;
    const int usable_width = client->right - left - CONTENT_GUTTER;
    const int card_width = (usable_width - gap) / 2;
    const int column = index % 2;
    const int row = index / 2;
    const int top = TOP_HEIGHT + 94 + row * 112;
    RECT rectangle = {
        left + column * (card_width + gap), top,
        left + column * (card_width + gap) + card_width, top + 94
    };
    return rectangle;
}

static int log_panel_top(const RECT *client)
{
    int top = client->bottom - FOOTER_HEIGHT - LOG_PANEL_HEIGHT;
    if (top < TOP_HEIGHT + 190) top = TOP_HEIGHT + 190;
    return top;
}

static void draw_text(HDC dc, HFONT font, COLORREF color, const wchar_t *text,
                      RECT rectangle, UINT flags)
{
    HGDIOBJ previous_font;
    SetBkMode(dc, TRANSPARENT);
    SetTextColor(dc, color);
    previous_font = SelectObject(dc, font);
    (void)DrawTextW(dc, text, -1, &rectangle, flags);
    (void)SelectObject(dc, previous_font);
}

static void draw_card(HDC dc, RECT rectangle, const ShellTheme *theme, bool selected)
{
    HGDIOBJ previous_brush = SelectObject(dc, theme->card);
    HGDIOBJ previous_pen = SelectObject(dc, selected ? theme->accent_pen : theme->border_pen);
    (void)RoundRect(dc, rectangle.left, rectangle.top, rectangle.right, rectangle.bottom, 8, 8);
    (void)SelectObject(dc, previous_brush);
    (void)SelectObject(dc, previous_pen);
}

static void draw_header(HDC dc, const RECT *client, const ShellTheme *theme,
                        ShellState *state)
{
    bool running;
    RECT header = { 0, 0, client->right, TOP_HEIGHT };
    RECT mark = { 16, 18, 54, 58 };
    RECT title = { 66, 16, 250, 43 };
    RECT subtitle = { 67, 43, 248, 64 };
    RECT command_label = { 258, 2, client->right - 320, 18 };
    RECT run_button = { client->right - 306, 20, client->right - 218, 62 };
    RECT stop_button = { client->right - 210, 20, client->right - 128, 62 };
    RECT clear_button = { client->right - 120, 20, client->right - 16, 62 };

    EnterCriticalSection(&state->lock);
    running = state->running;
    LeaveCriticalSection(&state->lock);

    FillRect(dc, &header, theme->panel);
    SelectObject(dc, theme->accent_pen);
    MoveToEx(dc, 0, TOP_HEIGHT - 1, NULL);
    LineTo(dc, client->right, TOP_HEIGHT - 1);

    FillRect(dc, &mark, theme->accent);
    draw_text(dc, theme->ui_bold_font, YN_C_OBSIDIAN, L"YN", mark,
              DT_CENTER | DT_VCENTER | DT_SINGLELINE);
    draw_text(dc, theme->heading_font, YN_C_TEXT, L"YNIFED SHELL", title,
              DT_LEFT | DT_VCENTER | DT_SINGLELINE);
    draw_text(dc, theme->ui_font, YN_C_MUTED, L"NATIVE CONTROL SURFACE", subtitle,
              DT_LEFT | DT_VCENTER | DT_SINGLELINE);
    draw_text(dc, theme->ui_font, YN_C_MUTED, L"ARGUMENTS  ·  F5 / CTRL+ENTER", command_label,
              DT_LEFT | DT_VCENTER | DT_SINGLELINE);

    draw_card(dc, run_button, theme, true);
    draw_card(dc, stop_button, theme, false);
    draw_card(dc, clear_button, theme, false);
    FillRect(dc, &run_button, theme->accent);
    draw_text(dc, theme->ui_bold_font, YN_C_OBSIDIAN,
              running ? L"RUNNING" : L"RUN  [F5]", run_button,
              DT_CENTER | DT_VCENTER | DT_SINGLELINE);
    draw_text(dc, theme->ui_bold_font,
              running ? YN_C_ERROR : YN_C_MUTED, L"STOP", stop_button,
              DT_CENTER | DT_VCENTER | DT_SINGLELINE);
    draw_text(dc, theme->ui_bold_font, YN_C_TEXT, L"CLEAR", clear_button,
              DT_CENTER | DT_VCENTER | DT_SINGLELINE);
}

static void draw_navigation(HDC dc, const RECT *client, const ShellTheme *theme,
                            const ShellState *state)
{
    static const wchar_t *const labels[VIEW_COUNT] = {
        L"Overview",
        L"Decision Archive",
        L"YNI Graph",
        L"Contract Proof",
        L"Function Access",
        L"Profiles"
    };
    RECT rail = { 0, TOP_HEIGHT, NAV_WIDTH, client->bottom - FOOTER_HEIGHT };
    int index;
    FillRect(dc, &rail, theme->panel);
    SelectObject(dc, theme->border_pen);
    MoveToEx(dc, NAV_WIDTH - 1, TOP_HEIGHT, NULL);
    LineTo(dc, NAV_WIDTH - 1, client->bottom - FOOTER_HEIGHT);
    {
        RECT workspace_label = { 20, TOP_HEIGHT + 10, NAV_WIDTH - 18, TOP_HEIGHT + 34 };
        draw_text(dc, theme->ui_bold_font, YN_C_MUTED, L"WORKSPACE", workspace_label,
                  DT_LEFT | DT_VCENTER | DT_SINGLELINE);
    }

    for (index = 0; index < VIEW_COUNT; ++index) {
        RECT item = nav_item_rect(index);
        if (state->view == (ShellView)index) {
            FillRect(dc, &item, theme->accent);
            draw_text(dc, theme->ui_bold_font, YN_C_OBSIDIAN, labels[index], item,
                      DT_LEFT | DT_VCENTER | DT_SINGLELINE);
        } else {
            draw_text(dc, theme->ui_font, YN_C_SECONDARY, labels[index], item,
                      DT_LEFT | DT_VCENTER | DT_SINGLELINE);
        }
    }

    {
        RECT local_note = { 18, client->bottom - FOOTER_HEIGHT - 46,
                            NAV_WIDTH - 18, client->bottom - FOOTER_HEIGHT - 20 };
        draw_text(dc, theme->ui_font, YN_C_MUTED, L"LOCAL FIRST  /  NO SYNC",
                  local_note, DT_LEFT | DT_VCENTER | DT_SINGLELINE);
    }
}

static void draw_overview(HDC dc, const RECT *client, const ShellTheme *theme,
                          const ShellState *state)
{
    int index;
    int left = NAV_WIDTH + CONTENT_GUTTER;
    int right = client->right - CONTENT_GUTTER;
    RECT heading = { left, TOP_HEIGHT + 18, right, TOP_HEIGHT + 52 };
    RECT description = { left, TOP_HEIGHT + 52, right, TOP_HEIGHT + 80 };

    draw_text(dc, theme->heading_font, YN_C_TEXT, L"Ynifed / Engineering Workspace", heading,
              DT_LEFT | DT_VCENTER | DT_SINGLELINE);
    draw_text(dc, theme->ui_font, YN_C_SECONDARY,
        L"One native surface for the repository's existing tools. Select a domain, inspect its profile, then run the real CLI or native binary.",
        description, DT_LEFT | DT_VCENTER | DT_SINGLELINE | DT_END_ELLIPSIS);

    for (index = 0; index < SHELL_MAX_TARGETS; ++index) {
        RECT card = target_card_rect(client, index);
        RECT title = { card.left + 14, card.top + 10, card.right - 14, card.top + 34 };
        RECT summary = { card.left + 14, card.top + 37, card.right - 14, card.top + 65 };
        RECT executable = { card.left + 14, card.top + 67, card.right - 14, card.bottom - 6 };
        bool selected = state->active_target == index;
        draw_card(dc, card, theme, selected);
        draw_text(dc, theme->ui_bold_font, selected ? YN_C_GOLD : YN_C_TEXT,
                  state->targets[index].title, title, DT_LEFT | DT_VCENTER | DT_SINGLELINE);
        draw_text(dc, theme->ui_font, YN_C_SECONDARY,
                  state->targets[index].summary, summary,
                  DT_LEFT | DT_VCENTER | DT_WORDBREAK | DT_END_ELLIPSIS);
        draw_text(dc, theme->mono_font, YN_C_MUTED, state->targets[index].executable, executable,
                  DT_LEFT | DT_VCENTER | DT_SINGLELINE | DT_END_ELLIPSIS);
    }

}

static void draw_target_page(HDC dc, const RECT *client, const ShellTheme *theme,
                             const ShellState *state)
{
    const ShellTarget *target = &state->targets[state->active_target];
    int left = NAV_WIDTH + CONTENT_GUTTER;
    int right = client->right - CONTENT_GUTTER;
    int log_top = log_panel_top(client);
    RECT heading = { left, TOP_HEIGHT + 18, right, TOP_HEIGHT + 52 };
    RECT description = { left, TOP_HEIGHT + 52, right, TOP_HEIGHT + 86 };
    RECT card = { left, TOP_HEIGHT + 106, right, log_top - 16 };
    RECT label = { card.left + 20, card.top + 10, card.right - 20, card.top + 32 };
    RECT value = { card.left + 20, card.top + 34, card.right - 20, card.top + 58 };
    RECT args_label = { card.left + 20, card.top + 66, card.right - 20, card.top + 88 };
    RECT args_value = { card.left + 20, card.top + 90, card.right - 20, card.top + 128 };
    RECT cwd_label = { card.left + 20, card.top + 136, card.right - 20, card.top + 158 };
    RECT cwd_value = { card.left + 20, card.top + 160, card.right - 20, card.top + 192 };

    draw_text(dc, theme->heading_font, YN_C_TEXT, target->title, heading,
              DT_LEFT | DT_VCENTER | DT_SINGLELINE);
    draw_text(dc, theme->ui_font, YN_C_SECONDARY, target->summary, description,
              DT_LEFT | DT_VCENTER | DT_SINGLELINE | DT_END_ELLIPSIS);
    draw_card(dc, card, theme, true);
    draw_text(dc, theme->ui_bold_font, YN_C_GOLD, L"EXECUTABLE", label,
              DT_LEFT | DT_VCENTER | DT_SINGLELINE);
    draw_text(dc, theme->mono_font, YN_C_TEXT, target->executable, value,
              DT_LEFT | DT_VCENTER | DT_SINGLELINE | DT_END_ELLIPSIS);
    draw_text(dc, theme->ui_bold_font, YN_C_GOLD, L"ARGUMENTS  ·  EDITABLE IN THE TOP BAR", args_label,
              DT_LEFT | DT_VCENTER | DT_SINGLELINE);
    draw_text(dc, theme->mono_font, YN_C_TEXT, target->arguments, args_value,
              DT_LEFT | DT_VCENTER | DT_WORDBREAK | DT_END_ELLIPSIS);
    draw_text(dc, theme->ui_bold_font, YN_C_GOLD, L"WORKING DIRECTORY", cwd_label,
              DT_LEFT | DT_VCENTER | DT_SINGLELINE);
    draw_text(dc, theme->mono_font, YN_C_TEXT, target->working_directory, cwd_value,
              DT_LEFT | DT_VCENTER | DT_SINGLELINE | DT_END_ELLIPSIS);
}

static void draw_profiles(HDC dc, const RECT *client, const ShellTheme *theme,
                          const ShellState *state)
{
    int left = NAV_WIDTH + CONTENT_GUTTER;
    int right = client->right - CONTENT_GUTTER;
    int log_top = log_panel_top(client);
    RECT heading = { left, TOP_HEIGHT + 18, right, TOP_HEIGHT + 52 };
    RECT description = { left, TOP_HEIGHT + 52, right, TOP_HEIGHT + 88 };
    RECT card = { left, TOP_HEIGHT + 108, right, log_top - 20 };
    RECT active = { card.left + 18, card.top + 10, card.right - 18, card.top + 34 };
    RECT exe_label = { card.left + 18, card.top + 42, card.right - 18, card.top + 64 };
    RECT cwd_label = { card.left + 18, card.top + 108, card.right - 18, card.top + 130 };

    draw_text(dc, theme->heading_font, YN_C_TEXT, L"Execution Profiles", heading,
              DT_LEFT | DT_VCENTER | DT_SINGLELINE);
    draw_text(dc, theme->ui_font, YN_C_SECONDARY,
        L"Configure the selected target's executable and repository working directory. Relative paths resolve from the detected repository root.",
        description, DT_LEFT | DT_VCENTER | DT_SINGLELINE | DT_END_ELLIPSIS);
    draw_card(dc, card, theme, false);
    draw_text(dc, theme->ui_bold_font, YN_C_GOLD, state->targets[state->active_target].title,
              active, DT_LEFT | DT_VCENTER | DT_SINGLELINE);
    draw_text(dc, theme->ui_bold_font, YN_C_SECONDARY, L"EXECUTABLE / PROGRAM NAME",
              exe_label, DT_LEFT | DT_VCENTER | DT_SINGLELINE);
    draw_text(dc, theme->ui_bold_font, YN_C_SECONDARY, L"WORKING DIRECTORY",
              cwd_label, DT_LEFT | DT_VCENTER | DT_SINGLELINE);
    {
        RECT note = { card.left + 18, card.bottom - 28, card.right - 18, card.bottom - 8 };
        draw_text(dc, theme->ui_font, YN_C_MUTED,
            L"Python profiles use the selected Python environment. Install with: python -m pip install -e .[proof]",
            note, DT_LEFT | DT_VCENTER | DT_SINGLELINE | DT_END_ELLIPSIS);
    }
}

static void draw_log_panel(HDC dc, const RECT *client, const ShellTheme *theme,
                           ShellState *state)
{
    RECT panel = { NAV_WIDTH + CONTENT_GUTTER, log_panel_top(client),
                   client->right - CONTENT_GUTTER, client->bottom - FOOTER_HEIGHT - 12 };
    RECT heading = { panel.left + 14, panel.top + 8, panel.right - 14, panel.top + 32 };
    RECT body = { panel.left + 14, panel.top + 38, panel.right - 14, panel.bottom - 8 };
    int line_height = 18;
    int visible = (body.bottom - body.top) / line_height;
    size_t index;
    size_t start;
    int y;
    bool running;
    DWORD pid;

    FillRect(dc, &panel, theme->panel);
    SelectObject(dc, theme->border_pen);
    Rectangle(dc, panel.left, panel.top, panel.right, panel.bottom);

    EnterCriticalSection(&state->lock);
    running = state->running;
    pid = state->pid;
    draw_text(dc, theme->ui_bold_font, YN_C_GOLD, L"LIVE CONSOLE", heading,
              DT_LEFT | DT_VCENTER | DT_SINGLELINE);
    if (running) {
        wchar_t status[96];
        (void)_snwprintf_s(status, SHELL_COUNTOF(status), _TRUNCATE,
                           L"RUNNING  ·  PID %lu", (unsigned long)pid);
        draw_text(dc, theme->ui_font, YN_C_AMBER, status, heading,
                  DT_RIGHT | DT_VCENTER | DT_SINGLELINE);
    } else {
        draw_text(dc, theme->ui_font, YN_C_MUTED, L"IDLE  ·  LOCAL OUTPUT", heading,
                  DT_RIGHT | DT_VCENTER | DT_SINGLELINE);
    }

    if (visible < 1) visible = 1;
    start = state->log_count > (size_t)visible + (size_t)state->scroll_from_bottom
        ? state->log_count - (size_t)visible - (size_t)state->scroll_from_bottom : 0u;
    y = body.top;
    for (index = start; index < state->log_count && y + line_height <= body.bottom; ++index) {
        const size_t slot = (state->log_head + index) % SHELL_MAX_LOGS;
        const ShellLogEntry *entry = &state->logs[slot];
        const wchar_t *prefix = L"[INFO] ";
        COLORREF color = YN_C_SECONDARY;
        wchar_t line[SHELL_MAX_LINE + 16u];
        if (entry->level == ENTRY_COMMAND) { prefix = L"[CMD]  "; color = YN_C_GOLD; }
        else if (entry->level == ENTRY_WARNING) { prefix = L"[WARN] "; color = YN_C_AMBER; }
        else if (entry->level == ENTRY_ERROR) { prefix = L"[ERR]  "; color = YN_C_ERROR; }
        (void)_snwprintf_s(line, SHELL_COUNTOF(line), _TRUNCATE, L"%s%s", prefix, entry->text);
        {
            RECT row = { body.left, y, body.right, y + line_height };
            draw_text(dc, theme->mono_font, color, line, row,
                      DT_LEFT | DT_VCENTER | DT_SINGLELINE | DT_END_ELLIPSIS);
        }
        y += line_height;
    }
    if (state->log_count == 0u) {
        draw_text(dc, theme->ui_font, YN_C_MUTED,
                  L"No output yet. Choose a domain and press RUN [F5].",
                  body, DT_LEFT | DT_VCENTER | DT_SINGLELINE);
    }
    LeaveCriticalSection(&state->lock);
}

static void draw_footer(HDC dc, const RECT *client, const ShellTheme *theme,
                        ShellState *state)
{
    RECT footer = { 0, client->bottom - FOOTER_HEIGHT, client->right, client->bottom };
    wchar_t status[256];
    unsigned long runs;
    unsigned long errors;
    unsigned long warnings;
    DWORD exit_code;
    DWORD elapsed;
    bool running;
    bool has_last_run;

    EnterCriticalSection(&state->lock);
    runs = state->run_count;
    errors = state->error_count;
    warnings = state->warning_count;
    exit_code = state->last_exit_code;
    elapsed = state->last_elapsed_ms;
    running = state->running;
    has_last_run = state->has_last_run;
    LeaveCriticalSection(&state->lock);

    FillRect(dc, &footer, theme->panel);
    SelectObject(dc, theme->border_pen);
    MoveToEx(dc, 0, footer.top, NULL);
    LineTo(dc, client->right, footer.top);
    if (running) {
        (void)_snwprintf_s(status, SHELL_COUNTOF(status), _TRUNCATE,
            L"RUNNING  ·  %lu launch(es)  ·  %lu warning(s)  ·  %lu error(s)",
            runs, warnings, errors);
    } else if (!has_last_run) {
        (void)_snwprintf_s(status, SHELL_COUNTOF(status), _TRUNCATE,
            L"READY  ·  %lu launch(es)  ·  %lu warning(s)  ·  %lu error(s)",
            runs, warnings, errors);
    } else {
        (void)_snwprintf_s(status, SHELL_COUNTOF(status), _TRUNCATE,
            L"EXIT %lu  ·  %lu ms  ·  %lu launch(es)  ·  %lu warning(s)  ·  %lu error(s)",
            (unsigned long)exit_code, (unsigned long)elapsed, runs, warnings, errors);
    }
    draw_text(dc, theme->ui_font, YN_C_MUTED, status, footer,
              DT_LEFT | DT_VCENTER | DT_SINGLELINE | DT_END_ELLIPSIS);
}

void shell_ui_paint(HWND window, HDC dc, const RECT *client,
                    const ShellTheme *theme, ShellState *state)
{
    RECT background = *client;
    (void)window;
    FillRect(dc, &background, theme->bg);
    draw_header(dc, client, theme, state);
    draw_navigation(dc, client, theme, state);

    if (state->view == VIEW_OVERVIEW) draw_overview(dc, client, theme, state);
    else if (state->view == VIEW_PROFILES) draw_profiles(dc, client, theme, state);
    else draw_target_page(dc, client, theme, state);

    draw_log_panel(dc, client, theme, state);
    draw_footer(dc, client, theme, state);
}

void shell_ui_layout(HWND window, const RECT *client, ShellState *state)
{
    const int right = client->right;
    const int command_left = 258;
    const int command_right = right - 306 - 14;
    const int command_width = command_right - command_left;
    const bool show_profiles = state->view == VIEW_PROFILES;
    const int form_left = NAV_WIDTH + CONTENT_GUTTER + 18;
    const int form_right = right - CONTENT_GUTTER - 18;
    const int browse_width = 112;
    const int field_width = form_right - form_left - browse_width - 12;

    if (state->command_edit != NULL) {
        MoveWindow(state->command_edit, command_left, 25,
                   command_width > 120 ? command_width : 120, 36, TRUE);
    }
    if (state->executable_edit != NULL) {
        MoveWindow(state->executable_edit, form_left, TOP_HEIGHT + 108 + 68,
                   field_width > 100 ? field_width : 100, 36, TRUE);
        ShowWindow(state->executable_edit, show_profiles ? SW_SHOW : SW_HIDE);
    }
    if (state->browse_button != NULL) {
        MoveWindow(state->browse_button, form_left + field_width + 12,
                   TOP_HEIGHT + 108 + 68, browse_width, 36, TRUE);
        ShowWindow(state->browse_button, show_profiles ? SW_SHOW : SW_HIDE);
    }
    if (state->working_directory_edit != NULL) {
        MoveWindow(state->working_directory_edit, form_left, TOP_HEIGHT + 108 + 134,
                   form_right - form_left, 36, TRUE);
        ShowWindow(state->working_directory_edit, show_profiles ? SW_SHOW : SW_HIDE);
    }
    (void)window;
}

ShellHit shell_ui_hit(const RECT *client, POINT point, const ShellState *state)
{
    RECT run = { client->right - 306, 20, client->right - 218, 62 };
    RECT stop = { client->right - 210, 20, client->right - 128, 62 };
    RECT clear = { client->right - 120, 20, client->right - 16, 62 };
    int index;

    if (PtInRect(&run, point)) return HIT_RUN;
    if (PtInRect(&stop, point)) return HIT_STOP;
    if (PtInRect(&clear, point)) return HIT_CLEAR;
    for (index = 0; index < VIEW_COUNT; ++index) {
        RECT item = nav_item_rect(index);
        if (PtInRect(&item, point)) return (ShellHit)(HIT_NAV_BASE + index);
    }
    if (state->view == VIEW_OVERVIEW) {
        for (index = 0; index < SHELL_MAX_TARGETS; ++index) {
            RECT card = target_card_rect(client, index);
            if (PtInRect(&card, point)) return (ShellHit)(HIT_TARGET_BASE + index);
        }
    }
    return HIT_NONE;
}