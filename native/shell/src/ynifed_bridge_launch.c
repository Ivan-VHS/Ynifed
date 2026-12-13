#include "ynifed_bridge_internal.h"

#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <wchar.h>

bool shell_bridge_run(ShellState *state)
{
    ShellTarget target;
    SECURITY_ATTRIBUTES security;
    HANDLE pipe_read = NULL;
    HANDLE pipe_write = NULL;
    HANDLE null_input = NULL;
    HANDLE job = NULL;
    HANDLE reader_thread = NULL;
    PROCESS_INFORMATION process_info;
    STARTUPINFOEXW startup;
    SIZE_T attribute_bytes = 0u;
    LPPROC_THREAD_ATTRIBUTE_LIST attributes = NULL;
    HANDLE inherited_handles[2];
    wchar_t executable[SHELL_MAX_PATH];
    wchar_t working_directory[SHELL_MAX_PATH];
    wchar_t command_line[SHELL_MAX_PATH + SHELL_MAX_CMD + 32u];
    wchar_t log_line[SHELL_MAX_LINE];
    wchar_t profile_path[SHELL_MAX_PATH];
    wchar_t profile_workdir[SHELL_MAX_PATH];
    size_t command_used = 0u;
    DWORD attributes_error;
    DWORD create_error;
    DWORD file_attributes;
    BOOL created;
    PipeReaderArgs *context = NULL;
    JOBOBJECT_EXTENDED_LIMIT_INFORMATION job_limits;

    if (state == NULL || !state->lock_initialized) return false;
    if (state->active_target < 0 || state->active_target >= SHELL_MAX_TARGETS) return false;

    EnterCriticalSection(&state->lock);
    if (state->running) {
        LeaveCriticalSection(&state->lock);
        shell_state_log(state, ENTRY_WARNING, L"A Ynifed operation is already running.");
        return false;
    }
    target = state->targets[state->active_target];
    (void)wcsncpy_s(profile_path, SHELL_COUNTOF(profile_path), target.executable, _TRUNCATE);
    (void)wcsncpy_s(profile_workdir, SHELL_COUNTOF(profile_workdir),
                    target.working_directory, _TRUNCATE);
    LeaveCriticalSection(&state->lock);

    if (profile_path[0] == L'\0') {
        shell_state_log(state, ENTRY_ERROR, L"Executable path is empty. Configure this target in Profiles.");
        return false;
    }
    if (profile_workdir[0] == L'\0') {
        (void)wcsncpy_s(profile_workdir, SHELL_COUNTOF(profile_workdir), state->repository_root, _TRUNCATE);
    }

    if (is_absolute_path(profile_path) || wcschr(profile_path, L'\\') != NULL ||
        wcschr(profile_path, L'/') != NULL) {
        if (!join_path(executable, SHELL_COUNTOF(executable), state->repository_root, profile_path)) {
            shell_state_log(state, ENTRY_ERROR, L"Executable path is too long.");
            return false;
        }
        file_attributes = GetFileAttributesW(executable);
        if (file_attributes == INVALID_FILE_ATTRIBUTES ||
            (file_attributes & FILE_ATTRIBUTE_DIRECTORY) != 0u) {
            wchar_t message[SHELL_MAX_LINE];
            (void)_snwprintf_s(message, SHELL_COUNTOF(message), _TRUNCATE,
                L"Executable does not exist: %s", executable);
            shell_state_log(state, ENTRY_ERROR, message);
            return false;
        }
    } else {
        (void)wcsncpy_s(executable, SHELL_COUNTOF(executable), profile_path, _TRUNCATE);
    }

    if (!join_path(working_directory, SHELL_COUNTOF(working_directory),
                   state->repository_root, profile_workdir)) {
        shell_state_log(state, ENTRY_ERROR, L"Working-directory path is too long.");
        return false;
    }
    file_attributes = GetFileAttributesW(working_directory);
    if (file_attributes == INVALID_FILE_ATTRIBUTES ||
        (file_attributes & FILE_ATTRIBUTE_DIRECTORY) == 0u) {
        wchar_t message[SHELL_MAX_LINE];
        (void)_snwprintf_s(message, SHELL_COUNTOF(message), _TRUNCATE,
                           L"Working directory does not exist: %s", working_directory);
        shell_state_log(state, ENTRY_ERROR, message);
        return false;
    }

    command_line[0] = L'\0';
    if (!append_quoted_argument(command_line, SHELL_COUNTOF(command_line), &command_used, executable)) {
        shell_state_log(state, ENTRY_ERROR, L"Executable path does not fit the CreateProcess command buffer.");
        return false;
    }
    if (target.arguments[0] != L'\0') {
        const size_t argument_length = wcslen(target.arguments);
        if (command_used + argument_length + 2u >= SHELL_COUNTOF(command_line)) {
            shell_state_log(state, ENTRY_ERROR, L"Argument string is too long.");
            return false;
        }
        command_line[command_used++] = L' ';
        memcpy(command_line + command_used, target.arguments,
               (argument_length + 1u) * sizeof(wchar_t));
        command_used += argument_length;
    }

    (void)_snwprintf_s(log_line, SHELL_COUNTOF(log_line), _TRUNCATE,
        L"$ [%s] %s %s", target.id, executable, target.arguments);
    shell_state_log(state, ENTRY_COMMAND, log_line);

    memset(&security, 0, sizeof(security));
    security.nLength = (DWORD)sizeof(security);
    security.bInheritHandle = TRUE;
    if (!CreatePipe(&pipe_read, &pipe_write, &security, 0u)) {
        bridge_log_win32_error(state, L"CreatePipe", GetLastError());
        return false;
    }
    if (!SetHandleInformation(pipe_read, HANDLE_FLAG_INHERIT, 0u)) {
        create_error = GetLastError();
        CloseHandle(pipe_read);
        CloseHandle(pipe_write);
        bridge_log_win32_error(state, L"SetHandleInformation", create_error);
        return false;
    }

    null_input = CreateFileW(L"NUL", GENERIC_READ, FILE_SHARE_READ | FILE_SHARE_WRITE,
                             &security, OPEN_EXISTING, FILE_ATTRIBUTE_NORMAL, NULL);
    if (null_input == INVALID_HANDLE_VALUE) null_input = NULL;
    if (null_input == NULL) {
        create_error = GetLastError();
        CloseHandle(pipe_read);
        CloseHandle(pipe_write);
        bridge_log_win32_error(state, L"Open NUL input", create_error);
        return false;
    }

    (void)InitializeProcThreadAttributeList(NULL, 1u, 0u, &attribute_bytes);
    attributes_error = GetLastError();
    if (attribute_bytes == 0u || attributes_error != ERROR_INSUFFICIENT_BUFFER) {
        CloseHandle(null_input);
        CloseHandle(pipe_read);
        CloseHandle(pipe_write);
        bridge_log_win32_error(state, L"InitializeProcThreadAttributeList(size)", attributes_error);
        return false;
    }
    attributes = (LPPROC_THREAD_ATTRIBUTE_LIST)HeapAlloc(GetProcessHeap(), 0u, attribute_bytes);
    if (attributes == NULL || !InitializeProcThreadAttributeList(attributes, 1u, 0u, &attribute_bytes)) {
        create_error = GetLastError();
        if (attributes != NULL) HeapFree(GetProcessHeap(), 0u, attributes);
        CloseHandle(null_input);
        CloseHandle(pipe_read);
        CloseHandle(pipe_write);
        bridge_log_win32_error(state, L"InitializeProcThreadAttributeList", create_error);
        return false;
    }

    inherited_handles[0] = pipe_write;
    inherited_handles[1] = null_input;
    if (!UpdateProcThreadAttribute(attributes, 0u, PROC_THREAD_ATTRIBUTE_HANDLE_LIST,
                                   inherited_handles, sizeof(inherited_handles), NULL, NULL)) {
        create_error = GetLastError();
        DeleteProcThreadAttributeList(attributes);
        HeapFree(GetProcessHeap(), 0u, attributes);
        CloseHandle(null_input);
        CloseHandle(pipe_read);
        CloseHandle(pipe_write);
        bridge_log_win32_error(state, L"UpdateProcThreadAttribute", create_error);
        return false;
    }

    memset(&startup, 0, sizeof(startup));
    startup.StartupInfo.cb = (DWORD)sizeof(startup);
    startup.StartupInfo.dwFlags = STARTF_USESTDHANDLES | STARTF_USESHOWWINDOW;
    startup.StartupInfo.hStdOutput = pipe_write;
    startup.StartupInfo.hStdError = pipe_write;
    startup.StartupInfo.hStdInput = null_input;
    startup.StartupInfo.wShowWindow = SW_HIDE;
    startup.lpAttributeList = attributes;
    memset(&process_info, 0, sizeof(process_info));

    context = (PipeReaderArgs *)calloc(1u, sizeof(*context));
    if (context == NULL) {
        DeleteProcThreadAttributeList(attributes);
        HeapFree(GetProcessHeap(), 0u, attributes);
        CloseHandle(null_input);
        CloseHandle(pipe_read);
        CloseHandle(pipe_write);
        shell_state_log(state, ENTRY_ERROR, L"Unable to allocate the output-reader context.");
        return false;
    }

    {
        const wchar_t *application_name =
            (wcschr(profile_path, L'\\') != NULL || wcschr(profile_path, L'/') != NULL ||
             is_absolute_path(profile_path)) ? executable : NULL;
        created = CreateProcessW(application_name, command_line, NULL, NULL, TRUE,
            CREATE_NO_WINDOW | CREATE_SUSPENDED | EXTENDED_STARTUPINFO_PRESENT,
            NULL, working_directory, &startup.StartupInfo, &process_info);
    }
    create_error = created ? ERROR_SUCCESS : GetLastError();

    DeleteProcThreadAttributeList(attributes);
    HeapFree(GetProcessHeap(), 0u, attributes);
    CloseHandle(null_input);
    CloseHandle(pipe_write);

    if (!created) {
        free(context);
        CloseHandle(pipe_read);
        bridge_log_win32_error(state, L"CreateProcessW", create_error);
        return false;
    }

    job = CreateJobObjectW(NULL, NULL);
    if (job != NULL) {
        memset(&job_limits, 0, sizeof(job_limits));
        job_limits.BasicLimitInformation.LimitFlags = JOB_OBJECT_LIMIT_KILL_ON_JOB_CLOSE;
        if (!SetInformationJobObject(job, JobObjectExtendedLimitInformation,
                                     &job_limits, (DWORD)sizeof(job_limits)) ||
            !AssignProcessToJobObject(job, process_info.hProcess)) {
            create_error = GetLastError();
            CloseHandle(job);
            job = NULL;
            shell_state_log(state, ENTRY_WARNING,
                L"Process-tree job control is unavailable; STOP will terminate the main process only.");
            (void)create_error;
        }
    } else {
        shell_state_log(state, ENTRY_WARNING,
            L"Job creation failed; STOP will terminate the main process only.");
    }

    if (ResumeThread(process_info.hThread) == (DWORD)-1) {
        create_error = GetLastError();
        if (job != NULL) (void)TerminateJobObject(job, 1u);
        else (void)TerminateProcess(process_info.hProcess, 1u);
        (void)WaitForSingleObject(process_info.hProcess, INFINITE);
        CloseHandle(process_info.hThread);
        CloseHandle(process_info.hProcess);
        if (job != NULL) CloseHandle(job);
        CloseHandle(pipe_read);
        free(context);
        bridge_log_win32_error(state, L"ResumeThread", create_error);
        return false;
    }
    CloseHandle(process_info.hThread);

    context->window = state->window;
    context->state = state;
    context->pipe_read = pipe_read;
    context->process = process_info.hProcess;
    context->job = job;
    context->started_tick = GetTickCount64();

    EnterCriticalSection(&state->lock);
    state->running = true;
    state->pid = process_info.dwProcessId;
    state->started_tick = context->started_tick;
    state->process_handle = process_info.hProcess;
    state->job_handle = job;
    ++state->run_count;
    LeaveCriticalSection(&state->lock);

    reader_thread = CreateThread(NULL, 0u, pipe_reader_thread, context, 0u, NULL);
    if (reader_thread == NULL) {
        create_error = GetLastError();
        if (job != NULL) (void)TerminateJobObject(job, 1u);
        else (void)TerminateProcess(process_info.hProcess, 1u);
        (void)WaitForSingleObject(process_info.hProcess, INFINITE);
        CloseHandle(pipe_read);
        CloseHandle(process_info.hProcess);
        if (job != NULL) CloseHandle(job);
        free(context);
        EnterCriticalSection(&state->lock);
        state->running = false;
        state->pid = 0u;
        state->process_handle = NULL;
        state->job_handle = NULL;
        LeaveCriticalSection(&state->lock);
        bridge_log_win32_error(state, L"CreateThread", create_error);
        return false;
    }
    EnterCriticalSection(&state->lock);
    state->reader_thread = reader_thread;
    LeaveCriticalSection(&state->lock);
    return true;
}
