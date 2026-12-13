#include <windows.h>
#include <stdbool.h>
#include <string.h>

#include "main.h"

#define WINDOW_CLASS_NAME L"YnifedNativeShellWindow"
#define WINDOW_TITLE L"Ynifed Native Shell"

ShellState g_state;
bool g_state_ready;
const wchar_t *g_application_name = L"Ynifed";

LRESULT CALLBACK window_proc(HWND window, UINT message, WPARAM wparam, LPARAM lparam);

int WINAPI wWinMain(HINSTANCE instance, HINSTANCE previous_instance,
                    PWSTR command_line, int show_command)
{
    WNDCLASSEXW window_class;
    HWND window;
    HACCEL accelerators;
    ACCEL accelerator_entries[4];
    MSG message;
    int message_result;

    (void)previous_instance;
    (void)command_line;
    (void)SetProcessDPIAware();

    memset(&window_class, 0, sizeof(window_class));
    window_class.cbSize = (UINT)sizeof(window_class);
    window_class.style = CS_HREDRAW | CS_VREDRAW;
    window_class.lpfnWndProc = window_proc;
    window_class.hInstance = instance;
    window_class.hCursor = LoadCursorW(NULL, IDC_ARROW);
    window_class.hIcon = LoadIconW(NULL, IDI_APPLICATION);
    window_class.hbrBackground = (HBRUSH)(COLOR_WINDOW + 1);
    window_class.lpszClassName = WINDOW_CLASS_NAME;
    if (RegisterClassExW(&window_class) == 0u) {
        MessageBoxW(NULL, L"Unable to register the Ynifed shell window class.",
                    g_application_name, MB_OK | MB_ICONERROR);
        return 1;
    }

    window = CreateWindowExW(0, WINDOW_CLASS_NAME, WINDOW_TITLE,
        WS_OVERLAPPEDWINDOW | WS_CLIPCHILDREN,
        CW_USEDEFAULT, CW_USEDEFAULT, 1320, 860,
        NULL, NULL, instance, NULL);
    if (window == NULL) {
        MessageBoxW(NULL, L"Unable to create the Ynifed shell window.",
                    g_application_name, MB_OK | MB_ICONERROR);
        return 1;
    }

    accelerator_entries[0].fVirt = FVIRTKEY;
    accelerator_entries[0].key = VK_F5;
    accelerator_entries[0].cmd = ID_RUN_COMMAND;
    accelerator_entries[1].fVirt = FVIRTKEY | FCONTROL;
    accelerator_entries[1].key = VK_RETURN;
    accelerator_entries[1].cmd = ID_RUN_COMMAND;
    accelerator_entries[2].fVirt = FVIRTKEY | FCONTROL;
    accelerator_entries[2].key = L'L';
    accelerator_entries[2].cmd = ID_CLEAR_COMMAND;
    accelerator_entries[3].fVirt = FVIRTKEY;
    accelerator_entries[3].key = VK_ESCAPE;
    accelerator_entries[3].cmd = ID_STOP_COMMAND;
    accelerators = CreateAcceleratorTableW(accelerator_entries, (int)SHELL_COUNTOF(accelerator_entries));

    ShowWindow(window, show_command);
    UpdateWindow(window);
    while ((message_result = (int)GetMessageW(&message, NULL, 0u, 0u)) > 0) {
        if (accelerators == NULL || !TranslateAcceleratorW(window, accelerators, &message)) {
            TranslateMessage(&message);
            DispatchMessageW(&message);
        }
    }
    if (accelerators != NULL) DestroyAcceleratorTable(accelerators);
    return message_result == -1 ? 1 : (int)message.wParam;
}