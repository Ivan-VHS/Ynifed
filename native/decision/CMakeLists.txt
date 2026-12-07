cmake_minimum_required(VERSION 3.16)
project(YnifedNativeDecisionCore LANGUAGES C)

set(CMAKE_C_STANDARD 11)
set(CMAKE_C_STANDARD_REQUIRED ON)
set(CMAKE_C_EXTENSIONS OFF)

add_library(ynifed_decision STATIC src/decision.c include/ynifed/decision.h)
target_include_directories(ynifed_decision PUBLIC include)
if(MSVC)
    target_compile_options(ynifed_decision PRIVATE /W4 /sdl /utf-8)
else()
    target_compile_options(ynifed_decision PRIVATE
        -Wall -Wextra -Wpedantic -Wconversion -Wshadow
    )
endif()

include(CTest)
if(BUILD_TESTING)
    add_executable(ynifed_decision_tests tests/test_decision.c)
    target_link_libraries(ynifed_decision_tests PRIVATE ynifed_decision)
    add_test(NAME ynifed_decision_contracts COMMAND ynifed_decision_tests)
endif()
