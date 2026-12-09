#ifndef YNIFED_SHELL_UI_H
#define YNIFED_SHELL_UI_H

#include "app_state.h"

typedef enum ShellHit {
    HIT_NONE = 0,
    HIT_RUN,
    HIT_STOP,
    HIT_CLEAR,
    HIT_NAV_BASE = 100,
    HIT_TARGET_BASE = 200
} ShellHit;

void shell_ui_paint(HWND window, HDC dc, const RECT *client,
                    const ShellTheme *theme, ShellState *state);
void shell_ui_layout(HWND window, const RECT *client, ShellState *state);
ShellHit shell_ui_hit(const RECT *client, POINT point, const ShellState *state);

#endif