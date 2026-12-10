cmake_minimum_required(VERSION 3.16)
project(YnifedNativeAccess LANGUAGES C)
set(CMAKE_C_STANDARD 11)
set(CMAKE_C_STANDARD_REQUIRED ON)
set(CMAKE_C_EXTENSIONS OFF)

include(CTest)
add_subdirectory(native/decision)
add_subdirectory(native/function_access)
