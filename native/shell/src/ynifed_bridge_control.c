#include "ynifed_bridge_internal.h"

void shell_bridge_stop(ShellState *state)
{
    HANDLE process = NULL;
    HANDLE job = NULL;
    BOOL stopped = FALSE;
    DWORD duplicate_error = ERROR_SUCCESS;

    if (state == NULL || !state->lock_initialized) return;
    EnterCriticalSection(&state->lock);
    if (state->process_handle != NULL &&
        !DuplicateHandle(GetCurrentProcess(), state->process_handle,
                         GetCurrentProcess(), &process, 0u, FALSE,
                         DUPLICATE_SAME_ACCESS)) {
        duplicate_error = GetLastError();
    }
    if (state->job_handle != NULL &&
        !DuplicateHandle(GetCurrentProcess(), state->job_handle,
                         GetCurrentProcess(), &job, 0u, FALSE,
                         DUPLICATE_SAME_ACCESS) && duplicate_error == ERROR_SUCCESS) {
        duplicate_error = GetLastError();
    }
    LeaveCriticalSection(&state->lock);

    if (job != NULL) stopped = TerminateJobObject(job, 130u);
    if (!stopped && process != NULL) {
        const DWORD wait_result = WaitForSingleObject(process, 0u);
        if (wait_result == WAIT_OBJECT_0) {
            stopped = TRUE;
        } else if (wait_result == WAIT_TIMEOUT) {
            stopped = TerminateProcess(process, 130u);
            if (!stopped) duplicate_error = GetLastError();
        } else if (wait_result == WAIT_FAILED) {
            duplicate_error = GetLastError();
        }
    }
    if (job != NULL) CloseHandle(job);
    if (process != NULL) CloseHandle(process);

    if (stopped) {
        shell_state_log(state, ENTRY_WARNING,
            L"Stop requested; terminating the active local process.");
    } else if (duplicate_error != ERROR_SUCCESS) {
        bridge_log_win32_error(state, L"Stop process", duplicate_error);
    }
}

void shell_bridge_reap(ShellState *state)
{
    HANDLE thread;
    if (state == NULL || !state->lock_initialized) return;
    EnterCriticalSection(&state->lock);
    thread = state->reader_thread;
    LeaveCriticalSection(&state->lock);
    if (thread != NULL && WaitForSingleObject(thread, INFINITE) == WAIT_OBJECT_0) {
        EnterCriticalSection(&state->lock);
        if (state->reader_thread == thread) {
            state->reader_thread = NULL;
            state->running = false;
        }
        LeaveCriticalSection(&state->lock);
        CloseHandle(thread);
    }
}

void shell_bridge_cleanup(ShellState *state)
{
    HANDLE thread;
    HANDLE process;
    HANDLE job;
    if (state == NULL || !state->lock_initialized) return;

    EnterCriticalSection(&state->lock);
    thread = state->reader_thread;
    process = state->process_handle;
    job = state->job_handle;
    LeaveCriticalSection(&state->lock);

    if (process != NULL) shell_bridge_stop(state);
    if (thread != NULL) (void)WaitForSingleObject(thread, INFINITE);

    EnterCriticalSection(&state->lock);
    state->reader_thread = NULL;
    state->process_handle = NULL;
    state->job_handle = NULL;
    state->running = false;
    LeaveCriticalSection(&state->lock);

    if (thread != NULL) CloseHandle(thread);
    /* The reader owns process/job handles once its thread has started. */
    if (thread == NULL) {
        if (process != NULL) CloseHandle(process);
        if (job != NULL) CloseHandle(job);
    }
}