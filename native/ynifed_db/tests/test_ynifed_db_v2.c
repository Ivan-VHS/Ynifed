#include "ynifed_db.h"

#include <stdio.h>
#include <string.h>

#define CHECK(condition, message) do { \
    if (!(condition)) { \
        (void)fprintf(stderr, "FAIL: %s\n", message); \
        return 1; \
    } \
} while (0)

static const char valid_program[] =
    "VAULT Commerce VERSION 2\n"
    "WEAVE Customer\n"
    "WEAVE Order\n"
    "FACET Customer.id UUID ROOT\n"
    "FACET Customer.email TEXT SOLO\n"
    "FACET Customer.name TEXT REQUIRED\n"
    "FACET Customer.age WHOLE REQUIRED\n"
    "FACET Customer.active FLAG\n"
    "FACET Customer.balance MONEY UAH\n"
    "FACET Customer.status ENUM CHOICES active blocked REQUIRED\n"
    "FACET Customer.joined MOMENT\n"
    "FACET Customer.profile JSON\n"
    "FACET Order.id UUID ROOT\n"
    "FACET Order.customer_id UUID REQUIRED\n"
    "FACET Order.total MONEY UAH\n"
    "FACET Order.status ENUM CHOICES new paid cancelled REQUIRED\n"
    "SEAL Customer.identity PRIMARY id\n"
    "SEAL Customer.email_key UNIQUE email\n"
    "SEAL Customer.name_age COMPOSITE name age\n"
    "SEAL Order.identity PRIMARY id\n"
    "SEAL Order.customer FOREIGN customer_id -> Customer.id ON_DELETE DENY\n"
    "BEACON Customer.email_index ON email UNIQUE BTREE\n"
    "BEACON Order.status_index ON status HASH\n"
    "BOND Customer.orders ONE_TO_MANY Order VIA id -> customer_id ON_DELETE CASCADE\n"
    "VOW Customer.adult age >= 18\n"
    "VOW Customer.balance_nonnegative balance >= 0.00 UAH\n"
    "GRAIN Customer id = \"00000000-0000-4000-8000-000000000001\" email = \"ada@example.test\" name = \"Ada\" age = 37 active = true balance = 1250.50 UAH status = \"active\" joined = \"2026-12-13T08:00:00Z\" profile = \"{\\\"tier\\\":\\\"gold\\\"}\"\n"
    "GRAIN Customer id = \"00000000-0000-4000-8000-000000000002\" email = \"lin@example.test\" name = \"Lin\" age = 22 active = false balance = 42.00 UAH status = \"blocked\" joined = \"2026-12-12T08:00:00Z\" profile = \"{\\\"tier\\\":\\\"basic\\\"}\"\n"
    "GRAIN Order id = \"10000000-0000-4000-8000-000000000001\" customer_id = \"00000000-0000-4000-8000-000000000001\" total = 950.00 UAH status = \"paid\"\n"
    "SEEK Customer WHERE age >= 21 ORDER BY name ASC LIMIT 10 PROJECT id name email EXPLAIN\n"
    "SEEK Order AGGREGATE SUM total\n"
    "SEEK Order AGGREGATE MEAN total\n"
    "OATH transfer ISOLATION SERIALIZABLE ACID TIMEOUT 5000 MS\n"
    "ROLE analyst\n"
    "GRANT analyst READ Customer id name\n"
    "DENY analyst READ Customer email\n"
    "MASK analyst Customer email\n";

static const char duplicate_unique[] =
    "VAULT Uniqueness VERSION 2\n"
    "WEAVE Customer\n"
    "FACET Customer.id ID ROOT\n"
    "FACET Customer.email TEXT SOLO\n"
    "GRAIN Customer id = \"c-1\" email = \"same@example.test\"\n"
    "GRAIN Customer id = \"c-2\" email = \"same@example.test\"\n";

static const char missing_foreign[] =
    "VAULT ForeignKeys VERSION 2\n"
    "WEAVE Customer\n"
    "WEAVE Order\n"
    "FACET Customer.id UUID ROOT\n"
    "FACET Order.id UUID ROOT\n"
    "FACET Order.customer_id UUID\n"
    "SEAL Customer.identity PRIMARY id\n"
    "SEAL Order.identity PRIMARY id\n"
    "SEAL Order.customer FOREIGN customer_id -> Customer.id\n"
    "GRAIN Customer id = \"00000000-0000-4000-8000-000000000001\"\n"
    "GRAIN Order id = \"10000000-0000-4000-8000-000000000001\" customer_id = \"00000000-0000-4000-8000-000000000099\"\n";

static const char invalid_isolation[] =
    "VAULT Transactions VERSION 2\n"
    "WEAVE Account\n"
    "FACET Account.id ID ROOT\n"
    "OATH settlement ISOLATION READ_UNCOMMITTED ACID TIMEOUT 1000 MS\n";

static const char invalid_contract[] =
    "VAULT Contracts VERSION 2\n"
    "WEAVE Account\n"
    "FACET Account.id ID ROOT\n"
    "FACET Account.balance MONEY UAH\n"
    "VOW Account.nonnegative balance >= 0.00 UAH\n"
    "GRAIN Account id = \"acct-1\" balance = -1.00 UAH\n";

static int capture(const char *source, size_t length, char *buffer,
                   size_t capacity, YnifedDbError *error) {
    FILE *file = tmpfile();
    size_t count;
    int ok;
    if (file == NULL) return 0;
    ok = ynifed_db_execute_source(source, length, file, error);
    if (fflush(file) != 0 || fseek(file, 0L, SEEK_SET) != 0) {
        (void)fclose(file);
        return 0;
    }
    count = fread(buffer, 1u, capacity - 1u, file);
    buffer[count] = '\0';
    (void)fclose(file);
    return ok;
}

int main(void) {
    YnifedDbError error = {0};
    char output[8192];

    CHECK(ynifed_db_v2_is_source(valid_program, sizeof(valid_program) - 1u),
          "VAULT source should select the v0.2 profile");
    CHECK(ynifed_db_validate_source(valid_program, sizeof(valid_program) - 1u, &error),
          "valid v0.2 program should validate through the public API");
    CHECK(capture(valid_program, sizeof(valid_program) - 1u,
                  output, sizeof(output), &error),
          "valid v0.2 program should execute");
    CHECK(strstr(output, "YNIFED_DATABASE_LANGUAGE version=0.2 vault=Commerce") != NULL,
          "execution should identify the v0.2 language profile");
    CHECK(strstr(output, "SEEK[1] entity=Customer matched=2") != NULL,
          "SEEK should return both matching customers");
    CHECK(strstr(output, "GRAIN Customer id=") != NULL,
          "PROJECT should emit selected facets");
    CHECK(strstr(output, "ROLLUP function=SUM value=950.00 UAH") != NULL,
          "money sum should retain exact scale and currency");
    CHECK(strstr(output, "ROLLUP function=MEAN numerator=95000 denominator=1 scale=2 unit=UAH") != NULL,
          "mean should preserve an exact rational representation");
    CHECK(strstr(output, "OATH name=transfer isolation=SERIALIZABLE") != NULL,
          "OATH should emit a validated transaction contract");
    CHECK(!ynifed_db_validate_source(duplicate_unique,
          sizeof(duplicate_unique) - 1u, &error),
          "SOLO facet must reject duplicate values");
    CHECK(error.code == YNIFED_DB_CONTRACT,
          "duplicate unique values must be a contract failure");
    CHECK(!ynifed_db_validate_source(missing_foreign,
          sizeof(missing_foreign) - 1u, &error),
          "FOREIGN key must reference an existing row");
    CHECK(error.code == YNIFED_DB_CONTRACT,
          "missing foreign reference must be a contract failure");
    CHECK(!ynifed_db_validate_source(invalid_isolation,
          sizeof(invalid_isolation) - 1u, &error),
          "unsupported isolation level must be rejected");
    CHECK(!ynifed_db_validate_source(invalid_contract,
          sizeof(invalid_contract) - 1u, &error),
          "VOW must reject a negative balance");
    CHECK(error.code == YNIFED_DB_CONTRACT,
          "VOW failure must be a contract error");

    (void)puts("YNIFED_DB_V2_TESTS:PASS cases=7");
    return 0;
}
