#include "ynifed_db.h"

#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#define CHECK(condition, message) do { \
    if (!(condition)) { \
        (void)fprintf(stderr, "FAIL: %s\n", message); \
        return 1; \
    } \
} while (0)

static const char valid_program[] =
    "DATABASE Ynifed VERSION 0.1\n"
    "ENTITY Account\n"
    "FIELD Account.id ID\n"
    "FIELD Account.balance MONEY USD\n"
    "FIELD Account.owner TEXT\n"
    "INVARIANT Account.nonnegative_balance balance >= 0.00 USD\n"
    "RECORD Account id = \"acct-1\" balance = 1250.50 USD owner = \"core\"\n"
    "RECORD Account id = \"acct-2\" balance = 25.00 USD owner = \"utility\"\n"
    "PROBE Account FILTER_PREDICATE balance >= 100.00 USD AND owner == \"core\" EXPLAIN\n";

static int run_capture(const char *source, size_t length,
                       char *captured, size_t capacity,
                       YnifedDbError *error) {
    FILE *temporary = tmpfile();
    size_t read_size;
    int ok;
    if (temporary == NULL) return 0;
    ok = ynifed_db_execute_source(source, length, temporary, error);
    if (fflush(temporary) != 0 || fseek(temporary, 0L, SEEK_SET) != 0) {
        (void)fclose(temporary);
        return 0;
    }
    read_size = fread(captured, 1u, capacity - 1u, temporary);
    captured[read_size] = '\0';
    (void)fclose(temporary);
    return ok;
}

int main(void) {
    YnifedDbError error = {0};
    char output[8192];
    static const char invalid_contract[] =
        "DATABASE Ynifed VERSION 0.1\n"
        "ENTITY Account\n"
        "FIELD Account.id ID\n"
        "FIELD Account.balance MONEY USD\n"
        "INVARIANT Account.balance_nonnegative balance >= 0.00 USD\n"
        "RECORD Account id = \"acct-bad\" balance = -1.00 USD\n";
    static const char invalid_unit[] =
        "DATABASE Ynifed VERSION 0.1\n"
        "ENTITY Account\n"
        "FIELD Account.id ID\n"
        "FIELD Account.balance MONEY USD\n"
        "RECORD Account id = \"acct-1\" balance = 10.00 USD\n"
        "PROBE Account FILTER_PREDICATE balance >= 1.00 EUR\n";
    static const char missing_field[] =
        "DATABASE Ynifed VERSION 0.1\n"
        "ENTITY Account\n"
        "FIELD Account.id ID\n"
        "FIELD Account.balance MONEY USD\n"
        "RECORD Account id = \"acct-1\"\n";

    CHECK(ynifed_db_validate_source(valid_program, sizeof(valid_program) - 1u, &error),
          "valid program should type-check");
    CHECK(run_capture(valid_program, sizeof(valid_program) - 1u,
                      output, sizeof(output), &error),
          "valid program should execute");
    CHECK(strstr(output, "QUERY entity=Account matched=1 explain=true") != NULL,
          "query should return exactly the matching row");
    CHECK(strstr(output, "EXPLAIN cause=RECORD") != NULL,
          "EXPLAIN should expose the source record");
    CHECK(strstr(output, "EXPLAIN invariant[0] nonnegative_balance result=TRUE") != NULL,
          "EXPLAIN should expose the checked invariant");
    CHECK(strstr(output, "1250.50 USD") != NULL,
          "money should retain exact two-decimal precision");

    CHECK(!ynifed_db_validate_source(invalid_contract,
          sizeof(invalid_contract) - 1u, &error),
          "negative balance must violate its invariant");
    CHECK(error.code == YNIFED_DB_CONTRACT,
          "invariant failure must be a contract error");
    CHECK(strcmp(error.violated_invariant, "balance_nonnegative") == 0,
          "contract diagnostic must identify the violated invariant");

    CHECK(!ynifed_db_validate_source(invalid_unit,
          sizeof(invalid_unit) - 1u, &error),
          "currency mismatch must fail during type-checking");
    CHECK(error.code == YNIFED_DB_TYPE,
          "currency mismatch must be a type error");

    CHECK(!ynifed_db_validate_source(missing_field,
          sizeof(missing_field) - 1u, &error),
          "missing required fields must fail");
    CHECK(error.code == YNIFED_DB_CONTRACT,
          "missing field must be a contract error");
    CHECK(strcmp(error.violated_invariant, "complete_record") == 0,
          "missing-field diagnostic must name complete_record");

    (void)puts("YNIFED_DB_TESTS:PASS cases=4");
    return 0;
}
