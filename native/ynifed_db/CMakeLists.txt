add_library(ynifed_db STATIC src/ynifed_db.c src/ynifed_db_v2.c)
target_include_directories(ynifed_db PUBLIC include)

add_executable(ynifed-db src/main.c)
target_link_libraries(ynifed-db PRIVATE ynifed_db)

if(MSVC)
    target_compile_options(ynifed_db PRIVATE /W4 /WX)
    target_compile_options(ynifed-db PRIVATE /W4 /WX)
else()
    target_compile_options(ynifed_db PRIVATE -Wall -Wextra -Wpedantic -Werror)
    target_compile_options(ynifed-db PRIVATE -Wall -Wextra -Wpedantic -Werror)
endif()

if(BUILD_TESTING)
    add_executable(ynifed-db-tests tests/test_ynifed_db.c)
    target_link_libraries(ynifed-db-tests PRIVATE ynifed_db)

    add_executable(ynifed-db-v2-tests tests/test_ynifed_db_v2.c)
    target_link_libraries(ynifed-db-v2-tests PRIVATE ynifed_db)
    if(MSVC)
        target_compile_options(ynifed-db-tests PRIVATE /W4 /WX)
        target_compile_options(ynifed-db-v2-tests PRIVATE /W4 /WX)
    else()
        target_compile_options(ynifed-db-tests PRIVATE -Wall -Wextra -Wpedantic -Werror)
        target_compile_options(ynifed-db-v2-tests PRIVATE -Wall -Wextra -Wpedantic -Werror)
    endif()
    add_test(NAME ynifed-data-language COMMAND ynifed-db-tests)
    add_test(NAME ynifed-database-language-v02 COMMAND ynifed-db-v2-tests)
    add_test(NAME ynifed-database-language-v02-example-validate
        COMMAND ynifed-db validate "${CMAKE_SOURCE_DIR}/../database/examples/commerce.ynq")
    add_test(NAME ynifed-database-language-v02-example-run
        COMMAND ynifed-db run "${CMAKE_SOURCE_DIR}/../database/examples/commerce.ynq")
endif()
