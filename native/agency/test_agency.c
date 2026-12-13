#include "agency.h"

#include <assert.h>
#include <string.h>

int main(void) {
    yfa_store store;
    yfa_explanation why;
    yfa_memory memory = {0};
    yfa_privacy privacy[1] = {{0}};
    const char *actions[] = {"record.read", "probe.explain"};
    char exported[4096];

    yfa_init(&store);
    assert(yfa_upsert(&store, "claim-1", "under-review", "reviewer", 1u, 0u) == YFA_OK);
    assert(yfa_preview_upsert(&store, "claim-1", "approved", "reviewer", 2u) == YFA_OK);
    assert(strcmp(store.records[0].value, "under-review") == 0);
    assert(yfa_accept_preview(&store) == YFA_OK);
    assert(yfa_restore(&store, 1u, "reviewer") == YFA_OK);
    assert(strcmp(store.records[0].value, "under-review") == 0);
    assert(yfa_explain_probe(&store, "claim-1", "under-review", &why) == YFA_OK);
    assert(why.matched && strcmp(why.source_id, "claim-1") == 0);
    assert(yfa_export_open(&store, exported, sizeof(exported)) == YFA_OK);
    assert(strstr(exported, "YNIFED-AGENCY-V1") != NULL);
    assert(yfa_plan_actions(actions, 2u, YFA_CAP_READ, YFA_CAP_READ, 8u) == YFA_OK);
    assert(yfa_plan_actions((const char *const[]){"driver.install"}, 1u,
        YFA_CAP_WRITE, YFA_CAP_WRITE, 8u) == YFA_DENIED);
    assert(yfa_attention_allow(&store, "day-1", 1u, false));
    assert(!yfa_attention_allow(&store, "day-1", 1u, false));
    assert(yfa_attention_allow(&store, "day-1", 1u, true));
    assert(yfa_memory_put(&memory, "topic", "K3", "research", "workbench", 50u) == YFA_OK);
    assert(strcmp(yfa_memory_get(&memory, "research", "workbench", 20u), "K3") == 0);
    yfa_memory_forget(&memory);
    assert(yfa_privacy_add(&privacy[0], "session-1", "search", "local-index", "local") == YFA_OK);
    yfa_privacy_forget(privacy, 1u, "session-1");
    assert(!privacy[0].present);
    return 0;
}
