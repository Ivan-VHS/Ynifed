#include "ynifed/decision.h"

#include <assert.h>
#include <stdio.h>
#include <string.h>

static yn_snapshot make_snapshot(const char *id, uint64_t created,
                                 const char *content)
{
    yn_snapshot snapshot;
    memset(&snapshot, 0, sizeof(snapshot));
    (void)snprintf(snapshot.id, sizeof(snapshot.id), "%s", id);
    (void)snprintf(snapshot.content, sizeof(snapshot.content), "%s", content);
    (void)snprintf(snapshot.author, sizeof(snapshot.author), "%s", "test-user");
    (void)snprintf(snapshot.project, sizeof(snapshot.project), "%s", "DAK");
    snapshot.created_ms = created;
    snapshot.updated_ms = created;
    snapshot.version = 1u;
    snapshot.status = (uint8_t)YN_STATUS_PROPOSED;
    return snapshot;
}


static void test_workspace_rejects_corrupt_public_counts(void)
{
    static yn_workspace workspace;
    const yn_snapshot snapshot = make_snapshot(
        "00000000000000000000000000000003", 300u, "Bounded workspace");
    yn_branch branch;
    yn_relation relation;

    yn_workspace_init(&workspace);
    workspace.snapshot_count = YN_MAX_SNAPSHOTS + 1u;
    assert(yn_workspace_find(&workspace, snapshot.id) == NULL);
    assert(yn_workspace_add_snapshot(&workspace, &snapshot) == YN_INVALID_RECORD);
    assert(workspace.snapshot_count == YN_MAX_SNAPSHOTS + 1u);
    assert(workspace.revision == 0u);

    yn_workspace_init(&workspace);
    workspace.revision_count = YN_MAX_REVISIONS + 1u;
    assert(yn_workspace_evolve(&workspace, snapshot.id, 1u,
        "Must not reach an array access", 301u) == YN_INVALID_RECORD);
    assert(workspace.revision_count == YN_MAX_REVISIONS + 1u);
    assert(workspace.revision == 0u);

    memset(&branch, 0, sizeof(branch));
    (void)snprintf(branch.id, sizeof(branch.id), "%s", "branch-guard");
    (void)snprintf(branch.snapshot_id, sizeof(branch.snapshot_id), "%s", snapshot.id);
    (void)snprintf(branch.content, sizeof(branch.content), "%s", "Alternative");
    (void)snprintf(branch.reason, sizeof(branch.reason), "%s", "Boundary fixture");
    branch.created_ms = 300u;

    yn_workspace_init(&workspace);
    workspace.branch_count = YN_MAX_BRANCHES + 1u;
    assert(yn_workspace_add_branch(&workspace, &branch) == YN_INVALID_RECORD);
    assert(workspace.branch_count == YN_MAX_BRANCHES + 1u);
    assert(workspace.revision == 0u);

    memset(&relation, 0, sizeof(relation));
    (void)snprintf(relation.source_id, sizeof(relation.source_id), "%s", snapshot.id);
    (void)snprintf(relation.target_id, sizeof(relation.target_id), "%s", snapshot.id);
    relation.kind = (uint8_t)YN_RELATION_PARALLEL;

    yn_workspace_init(&workspace);
    workspace.relation_count = YN_MAX_RELATIONS + 1u;
    assert(yn_workspace_add_relation(&workspace, &relation) == YN_INVALID_RECORD);
    assert(workspace.relation_count == YN_MAX_RELATIONS + 1u);
    assert(workspace.revision == 0u);

    yn_workspace_init(&workspace);
    workspace.status_event_count = YN_MAX_STATUS_EVENTS + 1u;
    assert(yn_workspace_transition(&workspace, snapshot.id, YN_STATUS_ACTIVE,
        "Must not append status event", 301u) == YN_INVALID_RECORD);
    assert(workspace.status_event_count == YN_MAX_STATUS_EVENTS + 1u);
    assert(workspace.revision == 0u);
}

int main(void)
{
    static yn_workspace workspace;
    yn_snapshot older = make_snapshot("00000000000000000000000000000001", 100u, "Arena allocator");
    yn_snapshot newer = make_snapshot("00000000000000000000000000000002", 200u, "Fixed arena");
    yn_branch branch;
    yn_relation relation;
    
    test_workspace_rejects_corrupt_public_counts();

    yn_workspace_init(&workspace);
    assert(yn_workspace_add_snapshot(&workspace, &older) == YN_OK);
    assert(yn_workspace_add_snapshot(&workspace, &older) == YN_DUPLICATE_ID);
    assert(yn_workspace_add_snapshot(&workspace, &newer) == YN_OK);

    memset(&branch, 0, sizeof(branch));
    (void)snprintf(branch.id, sizeof(branch.id), "%s", "alt-1");
    (void)snprintf(branch.snapshot_id, sizeof(branch.snapshot_id), "%s", older.id);
    (void)snprintf(branch.content, sizeof(branch.content), "%s", "Linked list");
    (void)snprintf(branch.reason, sizeof(branch.reason), "%s", "Exceeds memory budget");
    branch.created_ms = 100u;
    assert(yn_workspace_add_branch(&workspace, &branch) == YN_OK);

    memset(&relation, 0, sizeof(relation));
    (void)snprintf(relation.source_id, sizeof(relation.source_id), "%s", newer.id);
    (void)snprintf(relation.target_id, sizeof(relation.target_id), "%s", older.id);
    relation.kind = (uint8_t)YN_RELATION_EXTENDS;
    assert(yn_workspace_add_relation(&workspace, &relation) == YN_OK);

    relation.source_id[0] = '0';
    (void)snprintf(relation.source_id, sizeof(relation.source_id), "%s", older.id);
    (void)snprintf(relation.target_id, sizeof(relation.target_id), "%s", newer.id);
    assert(yn_workspace_add_relation(&workspace, &relation) == YN_TEMPORAL_ORDER_VIOLATION);

    assert(yn_workspace_evolve(&workspace, older.id, 1u,
        "Arena allocator with guards", 110u) == YN_OK);
    assert(yn_workspace_evolve(&workspace, older.id, 1u,
        "Stale edit", 120u) == YN_VERSION_CONFLICT);

    assert(yn_workspace_transition(&workspace, older.id, YN_STATUS_ACTIVE,
        "work started", 120u) == YN_OK);
    assert(yn_workspace_transition(&workspace, older.id, YN_STATUS_ACCEPTED,
        "review passed", 130u) == YN_OK);
    assert(yn_workspace_transition(&workspace, older.id, YN_STATUS_ACTIVE,
        "invalid transition", 140u) == YN_INVALID_TRANSITION);
    assert(yn_workspace_transition(&workspace, older.id, YN_STATUS_SUPERSEDED,
        "replaced by newer design", 140u) == YN_OK);
    assert(yn_workspace_transition(&workspace, older.id, YN_STATUS_ACTIVE,
        "terminal", 150u) == YN_INVALID_TRANSITION);
    assert(yn_status_name(YN_STATUS_ABANDONED)[0] == 'a');
    assert(yn_relation_name(YN_RELATION_DEPENDS_ON)[0] == 'd');
    return 0;
}
