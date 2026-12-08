#ifdef NDEBUG
#undef NDEBUG
#endif

#include "ivh/function_access.h"

#include <assert.h>
#include <stdio.h>
#include <stddef.h>
#include <string.h>

int main(void)
{
    size_t count = 0u;
    const fa_item *items = fa_registry_items(&count);
    const fa_item *matches[8];
    char output[8192];

    assert(fa_registry_validate());
    assert(items != NULL);
    assert(count > 0u);
    assert(fa_registry_find(items[0].id) == &items[0]);
    assert(fa_registry_find(NULL) == NULL);
    assert(fa_registry_find("ivh-id-that-does-not-exist") == NULL);
    assert(fa_registry_find_matches("", matches, 8u) == count);
    assert(fa_registry_find_matches("this-string-should-not-match", matches, 8u) == 0u);
    assert(strcmp(fa_status_name(FA_STATUS_C_NATIVE), "c-native") == 0);
    assert(strcmp(fa_route_name(FA_ROUTE_NONE), "none") == 0);
    assert(fa_registry_action_available("decision-create") == 1);
    assert(fa_registry_action_available("ivh-id-that-does-not-exist") == 0);
    assert(fa_registry_execute("ivh-id-that-does-not-exist", "", output,
                               sizeof(output)) == FA_ACTION_NOT_FOUND);
    assert(strstr(output, "Unknown function ID") != NULL);

    assert(fa_registry_execute("decision-create",
        "0123456789abcdef0123456789abcdef|Native C validation|tester|Ynifed|100",
        output, sizeof(output)) == FA_ACTION_OK);
    assert(strstr(output, "decision-create: ok") != NULL);
    assert(fa_registry_execute("decision-evolve",
        "0123456789abcdef0123456789abcdef|1|Updated decision|-1",
        output, sizeof(output)) == FA_ACTION_INVALID_ARGUMENT);
    assert(fa_registry_execute("decision-evolve",
        "0123456789abcdef0123456789abcdef|1|Updated decision|18446744073709551616",
        output, sizeof(output)) == FA_ACTION_INVALID_ARGUMENT);
    assert(fa_registry_execute("decision-evolve",
        "0123456789abcdef0123456789abcdef|1|Updated decision|200",
        output, sizeof(output)) == FA_ACTION_OK);
    assert(fa_registry_execute("decision-evolve",
        "0123456789abcdef0123456789abcdef|1|Stale update|210",
        output, sizeof(output)) == FA_ACTION_FAILED);
    assert(fa_registry_execute("decision-create",
        "1123456789abcdef0123456789abcdef|Second decision|tester|Ynifed|220",
        output, sizeof(output)) == FA_ACTION_OK);
    assert(fa_registry_execute("decision-branch",
        "branch-1|0123456789abcdef0123456789abcdef|Alternative path|test branch|180",
        output, sizeof(output)) == FA_ACTION_OK);
    assert(fa_registry_execute("decision-relate",
        "1123456789abcdef0123456789abcdef|0123456789abcdef0123456789abcdef|extends|contract test relation",
        output, sizeof(output)) == FA_ACTION_OK);
    assert(fa_registry_execute("decision-transition",
        "0123456789abcdef0123456789abcdef|active|activate for test|240",
        output, sizeof(output)) == FA_ACTION_OK);
    assert(fa_registry_execute("decision-transition",
        "0123456789abcdef0123456789abcdef|accepted|accept test decision|250",
        output, sizeof(output)) == FA_ACTION_OK);
    {
        const fa_action_result result = fa_registry_execute(
            "decision-list", "", output, sizeof(output));
        if (result != FA_ACTION_OK) {
            (void)fprintf(stderr, "decision-list returned %s: %s\\n",
                fa_action_result_name(result), output);
        }
        assert(result == FA_ACTION_OK);
    }
    assert(strstr(output, "Updated decision") != NULL);
    assert(strstr(output, "Second decision") != NULL);
    return 0;
}
