#ifndef YNIFED_SHELL_MAIN_H
#define YNIFED_SHELL_MAIN_H

#include "app_state.h"

#define ID_RUN_COMMAND 1101
#define ID_STOP_COMMAND 1102
#define ID_CLEAR_COMMAND 1103

extern ShellState g_state;
extern bool g_state_ready;
extern const wchar_t *g_application_name;

void update_target_from_controls(void);
void load_target_controls(void);
void select_view(ShellView view);
void select_target(int index);
void run_current_target(void);
void browse_executable(HWND window);
LRESULT CALLBACK window_proc(HWND window, UINT message, WPARAM wparam, LPARAM lparam);

#endif