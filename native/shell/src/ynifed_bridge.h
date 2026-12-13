#ifndef YNIFED_SHELL_BRIDGE_H
#define YNIFED_SHELL_BRIDGE_H

#include "app_state.h"

bool shell_bridge_run(ShellState *state);
void shell_bridge_stop(ShellState *state);
void shell_bridge_reap(ShellState *state);
void shell_bridge_cleanup(ShellState *state);

#endif