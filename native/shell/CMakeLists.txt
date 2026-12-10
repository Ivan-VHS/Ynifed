cmake_minimum_required(VERSION 3.20)

if(NOT WIN32)
    message(STATUS "Ynifed Native Shell is a Win32 desktop target; skipping on this platform.")
    return()
endif()

add_executable(ynifed-shell WIN32
    src/main.c
    src/shell_actions.c
    src/shell_window.c
    src/app_state.c
    src/theme.c
    src/ynifed_bridge.c
    src/ynifed_bridge_reader.c
    src/ynifed_bridge_launch.c
    src/ynifed_bridge_control.c
    src/ynifed_ui.c
)

target_include_directories(ynifed-shell PRIVATE src)
target_compile_definitions(ynifed-shell PRIVATE
    UNICODE
    _UNICODE
    WIN32_LEAN_AND_MEAN
    _WIN32_WINNT=0x0601
)
target_link_libraries(ynifed-shell PRIVATE
    user32
    gdi32
    comdlg32
    shell32
)

if(MSVC)
    target_compile_options(ynifed-shell PRIVATE /W4 /WX /sdl /utf-8)
else()
    target_compile_options(ynifed-shell PRIVATE -Wall -Wextra -Wpedantic -Wconversion -Wshadow)
endif()
