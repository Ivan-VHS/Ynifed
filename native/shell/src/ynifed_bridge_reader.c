#include "ynifed_bridge_internal.h"

#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <wchar.h>

DWORD WINAPI pipe_reader_thread(LPVOID parameter)
{
    PipeReaderArgs *context = (PipeReaderArgs *)parameter;
    ShellState *state = context->state;
    char bytes[1024];
    char line[SHELL_MAX_LINE * 2u];
    size_t line_length = 0u;
    bool truncating = false;
    bool process_exited = false;
    bool pipe_closed = false;
    size_t post_exit_bytes = 0u;
    DWORD exit_code = 1u;
    DWORD elapsed;

    /*
     * Poll the anonymous pipe instead of blocking forever in ReadFile.
     * A child may inherit stdout/stderr and keep the pipe open after the
     * configured process exits. Once the direct child exits, terminate any
     * remaining job members and drain bytes already written; never let an
     * orphaned writer hold the shell's reader thread open indefinitely.
     */
    for (;;) {
        DWORD available = 0u;
        BOOL peek_ok = FALSE;

        if (!pipe_closed) {
            peek_ok = PeekNamedPipe(context->pipe_read, NULL, 0u, NULL,
                                    &available, NULL);
            if (!peek_ok) {
                const DWORD pipe_error = GetLastError();
                pipe_closed = true;
                if (pipe_error != ERROR_BROKEN_PIPE && pipe_error != ERROR_NO_DATA) {
                    wchar_t message[SHELL_MAX_LINE];
                    (void)_snwprintf_s(message, SHELL_COUNTOF(message), _TRUNCATE,
                        L"Output pipe closed unexpectedly (Win32 error %lu).",
                        (unsigned long)pipe_error);
                    shell_state_log(state, ENTRY_WARNING, message);
                }
            } else if (available > 0u) {
                DWORD read_count = 0u;
                const DWORD request = available < (DWORD)sizeof(bytes)
                    ? available : (DWORD)sizeof(bytes);
                if (!ReadFile(context->pipe_read, bytes, request, &read_count, NULL) ||
                    read_count == 0u) {
                    const DWORD pipe_error = GetLastError();
                    if (pipe_error != ERROR_BROKEN_PIPE && pipe_error != ERROR_NO_DATA) {
                        wchar_t message[SHELL_MAX_LINE];
                        (void)_snwprintf_s(message, SHELL_COUNTOF(message), _TRUNCATE,
                            L"Output pipe read failed (Win32 error %lu).",
                            (unsigned long)pipe_error);
                        shell_state_log(state, ENTRY_WARNING, message);
                    }
                    pipe_closed = true;
                } else {
                    consume_output(state, bytes, read_count, line, sizeof(line),
                                   &line_length, &truncating);
                    if (process_exited && context->job == NULL) {
                        post_exit_bytes += (size_t)read_count;
                    }
                }
            }
        }

        if (!process_exited) {
            const DWORD wait_result = WaitForSingleObject(context->process, 20u);
            if (wait_result == WAIT_OBJECT_0) {
                process_exited = true;
                if (!GetExitCodeProcess(context->process, &exit_code)) {
                    exit_code = GetLastError();
                }
                if (context->job != NULL) {
                    (void)TerminateJobObject(context->job, exit_code);
                }
            } else if (wait_result == WAIT_FAILED) {
                const DWORD wait_error = GetLastError();
                bridge_log_win32_error(state, L"WaitForSingleObject(process)", wait_error);
                (void)WaitForSingleObject(context->process, INFINITE);
                process_exited = true;
                if (!GetExitCodeProcess(context->process, &exit_code)) {
                    exit_code = GetLastError();
                }
                if (context->job != NULL) {
                    (void)TerminateJobObject(context->job, exit_code);
                }
            }
        }

        if (process_exited) {
            if (pipe_closed || (context->job == NULL && post_exit_bytes >= 65536u)) break;
            if (!PeekNamedPipe(context->pipe_read, NULL, 0u, NULL, &available, NULL)) {
                pipe_closed = true;
                break;
            }
            if (available == 0u) break;
        }
        if (!peek_ok || available == 0u) Sleep(10u);
    }

    if (line_length > 0u && !truncating) {
        push_decoded_line(state, line, line_length);
    } else if (truncating) {
        shell_state_log(state, ENTRY_WARNING,
            L"[final output line truncated: exceeded shell line limit]");
    }
    if (!process_exited) {
        (void)WaitForSingleObject(context->process, INFINITE);
        if (!GetExitCodeProcess(context->process, &exit_code)) exit_code = GetLastError();
    }
    elapsed = (DWORD)(GetTickCount64() - context->started_tick);

    EnterCriticalSection(&state->lock);
    state->last_exit_code = exit_code;
    state->last_elapsed_ms = elapsed;
    state->has_last_run = true;
    /* Keep RUN locked out until the UI joins and reaps this reader thread. */
    state->pid = 0u;
    state->process_handle = NULL;
    state->job_handle = NULL;
    LeaveCriticalSection(&state->lock);

    if (context->pipe_read != NULL) CloseHandle(context->pipe_read);
    if (context->process != NULL) CloseHandle(context->process);
    if (context->job != NULL) CloseHandle(context->job);

    (void)PostMessageW(context->window, WM_SHELL_RUN_DONE, (WPARAM)exit_code, (LPARAM)elapsed);
    free(context);
    return 0u;
}
