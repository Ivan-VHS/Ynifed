cmake_minimum_required(VERSION 3.20)
project(YnifedNative VERSION 0.3.0 LANGUAGES C)

include(CTest)

set(YNIFED_C_STANDARD "11" CACHE STRING "Native frontend C standard (11 or 17)")
if(NOT YNIFED_C_STANDARD MATCHES "^(11|17)$")
    message(FATAL_ERROR "YNIFED_C_STANDARD must be 11 or 17")
endif()
set(CMAKE_C_STANDARD ${YNIFED_C_STANDARD})
set(CMAKE_C_STANDARD_REQUIRED ON)
set(CMAKE_C_EXTENSIONS OFF)

option(YNIFED_ENABLE_SANITIZERS "Enable AddressSanitizer and UndefinedBehaviorSanitizer" OFF)

add_library(ynifed STATIC src/ynifed.c)
target_include_directories(ynifed PUBLIC include)

add_executable(ynifed-native src/main.c)
target_link_libraries(ynifed-native PRIVATE ynifed)

if(WIN32)
    add_subdirectory(shell)
endif()

if(BUILD_TESTING)
    add_executable(ynifed-native-tests tests/test_native.c)
    target_link_libraries(ynifed-native-tests PRIVATE ynifed)
    add_test(NAME ynifed-native-contracts COMMAND ynifed-native-tests)
    set_tests_properties(ynifed-native-contracts PROPERTIES
        WORKING_DIRECTORY "${CMAKE_CURRENT_SOURCE_DIR}")

    add_test(NAME ynifed-native-manifest
        COMMAND ynifed-native validate ../language/examples/ivan-vhs-federation.yni)
    set_tests_properties(ynifed-native-manifest PROPERTIES
        WORKING_DIRECTORY "${CMAKE_CURRENT_SOURCE_DIR}")

    add_test(NAME ynifed-native-route
        COMMAND ynifed-native trace ../language/examples/ivan-vhs-federation.yni dak pytyliki 2)
    set_tests_properties(ynifed-native-route PROPERTIES
        WORKING_DIRECTORY "${CMAKE_CURRENT_SOURCE_DIR}")
endif()

if(MSVC)
    target_compile_definitions(ynifed PRIVATE _CRT_SECURE_NO_WARNINGS)
    target_compile_definitions(ynifed-native PRIVATE _CRT_SECURE_NO_WARNINGS)
    if(BUILD_TESTING)
        target_compile_definitions(ynifed-native-tests PRIVATE _CRT_SECURE_NO_WARNINGS)
    endif()
    foreach(target ynifed ynifed-native)
        target_compile_options(${target} PRIVATE /W4 /WX)
    endforeach()
    if(BUILD_TESTING)
        target_compile_options(ynifed-native-tests PRIVATE /W4 /WX)
    endif()
else()
    foreach(target ynifed ynifed-native)
        target_compile_options(${target} PRIVATE -Wall -Wextra -Wpedantic -Werror)
    endforeach()
    if(BUILD_TESTING)
        target_compile_options(ynifed-native-tests PRIVATE -Wall -Wextra -Wpedantic -Werror)
    endif()
endif()

if(YNIFED_ENABLE_SANITIZERS)
    if(CMAKE_C_COMPILER_ID MATCHES "GNU|Clang")
        foreach(target ynifed ynifed-native)
            target_compile_options(${target} PRIVATE -fsanitize=address,undefined -fno-omit-frame-pointer)
            target_link_options(${target} PRIVATE -fsanitize=address,undefined)
        endforeach()
        if(BUILD_TESTING)
            target_compile_options(ynifed-native-tests PRIVATE -fsanitize=address,undefined -fno-omit-frame-pointer)
            target_link_options(ynifed-native-tests PRIVATE -fsanitize=address,undefined)
        endif()
    else()
        message(FATAL_ERROR "YNIFED_ENABLE_SANITIZERS requires GCC or Clang")
    endif()
endif()
