#include "ynifed/decision.h"

#include <ctype.h>
#include <stdio.h>
#include <string.h>

static size_t text_length(const char *text, size_t capacity)
{
    size_t length = 0u;
    if (text == NULL) return capacity;
    while (length < capacity && text[length] != '\0') ++length;
    return length;
}

static int text_valid(const char *text, size_t capacity, int allow_empty)
{
    const size_t length = text_length(text, capacity);
    return length < capacity && (allow_empty || length > 0u);
}

static int valid_snapshot_id(const char *value)
{
    size_t index;
    if (text_length(value, YN_ID_CAP) != 32u) return 0;
    for (index = 0u; index < 32u; ++index) {
        if (!isxdigit((unsigned char)value[index])) return 0;
    }
    return 1;
}

static size_t snapshot_index(const yn_workspace *workspace,
                             const char *snapshot_id)
{
    size_t index;
    for (index = 0u; index < workspace->snapshot_count; ++index) {
        if (strcmp(workspace->snapshots[index].id, snapshot_id) == 0) {
            return index;
        }
    }
    return YN_MAX_SNAPSHOTS;
}

const yn_snapshot *yn_workspace_find(const yn_workspace *workspace,
                                     const char *snapshot_id)
{
    size_t index;
    if (workspace == NULL || snapshot_id == NULL || snapshot_id[0] == '\0') {
        return NULL;
    }
    index = snapshot_index(workspace, snapshot_id);
    return index == YN_MAX_SNAPSHOTS ? NULL : &workspace->snapshots[index];
}

void yn_workspace_init(yn_workspace *workspace)
{
    if (workspace != NULL) memset(workspace, 0, sizeof(*workspace));
}

yn_result yn_snapshot_validate(const yn_snapshot *snapshot)
{
    if (snapshot == NULL) return YN_INVALID_ARGUMENT;
    if (!valid_snapshot_id(snapshot->id) ||
        !text_valid(snapshot->content, sizeof(snapshot->content), 0) ||
        !text_valid(snapshot->author, sizeof(snapshot->author), 0) ||
        !text_valid(snapshot->project, sizeof(snapshot->project), 0) ||
        snapshot->created_ms > snapshot->updated_ms ||
        snapshot->version == 0u ||
        snapshot->status > (uint8_t)YN_STATUS_SUPERSEDED) {
        return YN_INVALID_RECORD;
    }
    return YN_OK;
}

static int transition_allowed(yn_status from, yn_status to)
{
    switch (from) {
    case YN_STATUS_PROPOSED:
        return to == YN_STATUS_ACTIVE || to == YN_STATUS_ABANDONED;
    case YN_STATUS_ACTIVE:
        return to == YN_STATUS_ACCEPTED || to == YN_STATUS_ABANDONED ||
               to == YN_STATUS_SUPERSEDED;
    case YN_STATUS_ACCEPTED:
        return to == YN_STATUS_SUPERSEDED;
    case YN_STATUS_ABANDONED:
        return to == YN_STATUS_ACTIVE || to == YN_STATUS_SUPERSEDED;
    case YN_STATUS_SUPERSEDED:
    default:
        return 0;
    }
}

yn_result yn_workspace_add_snapshot(yn_workspace *workspace,
                                    const yn_snapshot *snapshot)
{
    yn_result validation;
    yn_revision *revision;

    if (workspace == NULL || snapshot == NULL) return YN_INVALID_ARGUMENT;
    validation = yn_snapshot_validate(snapshot);
    if (validation != YN_OK) return validation;
    if (yn_workspace_find(workspace, snapshot->id) != NULL) return YN_DUPLICATE_ID;
    if (workspace->snapshot_count >= YN_MAX_SNAPSHOTS ||
        workspace->revision_count >= YN_MAX_REVISIONS) return YN_LIMIT_REACHED;
    if (snapshot->version != 1u || snapshot->status != YN_STATUS_PROPOSED) {
        return YN_INVALID_RECORD;
    }

    workspace->snapshots[workspace->snapshot_count] = *snapshot;
    ++workspace->snapshot_count;

    revision = &workspace->revisions[workspace->revision_count++];
    memset(revision, 0, sizeof(*revision));
    (void)snprintf(revision->snapshot_id, sizeof(revision->snapshot_id),
                   "%s", snapshot->id);
    (void)snprintf(revision->content, sizeof(revision->content),
                   "%s", snapshot->content);
    revision->modified_ms = snapshot->updated_ms;
    revision->version = 1u;
    ++workspace->revision;
    return YN_OK;
}

yn_result yn_workspace_evolve(yn_workspace *workspace,
                              const char *snapshot_id,
                              uint32_t expected_version,
                              const char *new_content,
                              uint64_t modified_ms)
{
    size_t index;
    yn_snapshot *snapshot;
    yn_revision *revision;

    if (workspace == NULL || snapshot_id == NULL ||
        !text_valid(new_content, YN_TEXT_CAP, 0)) return YN_INVALID_ARGUMENT;
    index = snapshot_index(workspace, snapshot_id);
    if (index == YN_MAX_SNAPSHOTS) return YN_NOT_FOUND;
    snapshot = &workspace->snapshots[index];

    if (snapshot->version != expected_version) return YN_VERSION_CONFLICT;
    if (snapshot->status == YN_STATUS_SUPERSEDED) return YN_INVALID_TRANSITION;
    if (modified_ms < snapshot->updated_ms) return YN_INVALID_RECORD;
    if (workspace->revision_count >= YN_MAX_REVISIONS ||
        snapshot->version == UINT32_MAX) return YN_LIMIT_REACHED;

    revision = &workspace->revisions[workspace->revision_count];
    memset(revision, 0, sizeof(*revision));
    (void)snprintf(revision->snapshot_id, sizeof(revision->snapshot_id),
                   "%s", snapshot_id);
    (void)snprintf(revision->content, sizeof(revision->content),
                   "%s", new_content);
    revision->modified_ms = modified_ms;
    revision->version = snapshot->version + 1u;

    (void)snprintf(snapshot->content, sizeof(snapshot->content), "%s",
                   new_content);
    snapshot->updated_ms = modified_ms;
    ++snapshot->version;
    ++workspace->revision_count;
    ++workspace->revision;
    return YN_OK;
}

yn_result yn_workspace_add_branch(yn_workspace *workspace,
                                  const yn_branch *branch)
{
    const yn_snapshot *snapshot;
    if (workspace == NULL || branch == NULL) return YN_INVALID_ARGUMENT;
    if (!text_valid(branch->id, sizeof(branch->id), 0) ||
        !text_valid(branch->snapshot_id, sizeof(branch->snapshot_id), 0) ||
        !text_valid(branch->content, sizeof(branch->content), 0) ||
        !text_valid(branch->reason, sizeof(branch->reason), 0)) {
        return YN_INVALID_RECORD;
    }
    snapshot = yn_workspace_find(workspace, branch->snapshot_id);
    if (snapshot == NULL) return YN_NOT_FOUND;
    if (branch->created_ms < snapshot->created_ms ||
        branch->created_ms > snapshot->updated_ms) return YN_TEMPORAL_ORDER_VIOLATION;
    if (workspace->branch_count >= YN_MAX_BRANCHES) return YN_LIMIT_REACHED;

    {
        size_t index;
        for (index = 0u; index < workspace->branch_count; ++index) {
            if (strcmp(workspace->branches[index].id, branch->id) == 0) {
                return YN_DUPLICATE_ID;
            }
        }
    }
    workspace->branches[workspace->branch_count++] = *branch;
    ++workspace->revision;
    return YN_OK;
}

static int relation_is_acyclic_kind(yn_relation_kind kind)
{
    return kind == YN_RELATION_EXTENDS || kind == YN_RELATION_DEPENDS_ON;
}

/* Returns true when target can already reach source through acyclic edge kinds. */
static int would_create_cycle(const yn_workspace *workspace,
                              size_t source_index,
                              size_t target_index)
{
    size_t queue[YN_MAX_SNAPSHOTS];
    uint8_t visited[YN_MAX_SNAPSHOTS];
    size_t read_index = 0u;
    size_t write_index = 0u;

    memset(visited, 0, sizeof(visited));
    queue[write_index++] = target_index;
    visited[target_index] = 1u;

    while (read_index < write_index) {
        const size_t current = queue[read_index++];
        size_t edge_index;
        if (current == source_index) return 1;

        for (edge_index = 0u; edge_index < workspace->relation_count; ++edge_index) {
            const yn_relation *edge = &workspace->relations[edge_index];
            size_t from;
            size_t to;
            if (!relation_is_acyclic_kind((yn_relation_kind)edge->kind)) continue;
            from = snapshot_index(workspace, edge->source_id);
            to = snapshot_index(workspace, edge->target_id);
            if (from != current || to == YN_MAX_SNAPSHOTS || visited[to]) continue;
            visited[to] = 1u;
            if (write_index < YN_MAX_SNAPSHOTS) queue[write_index++] = to;
        }
    }
    return 0;
}

yn_result yn_workspace_add_relation(yn_workspace *workspace,
                                    const yn_relation *relation)
{
    size_t source_index;
    size_t target_index;
    const yn_snapshot *source;
    const yn_snapshot *target;
    size_t index;

    if (workspace == NULL || relation == NULL) return YN_INVALID_ARGUMENT;
    if (!text_valid(relation->source_id, sizeof(relation->source_id), 0) ||
        !text_valid(relation->target_id, sizeof(relation->target_id), 0) ||
        !text_valid(relation->note, sizeof(relation->note), 1) ||
        relation->kind > (uint8_t)YN_RELATION_PARALLEL) {
        return YN_INVALID_RECORD;
    }
    source_index = snapshot_index(workspace, relation->source_id);
    target_index = snapshot_index(workspace, relation->target_id);
    if (source_index == YN_MAX_SNAPSHOTS ||
        target_index == YN_MAX_SNAPSHOTS) return YN_NOT_FOUND;
    if (source_index == target_index) return YN_INVALID_RECORD;

    source = &workspace->snapshots[source_index];
    target = &workspace->snapshots[target_index];
    if (relation_is_acyclic_kind((yn_relation_kind)relation->kind) &&
        target->created_ms > source->created_ms) {
        return YN_TEMPORAL_ORDER_VIOLATION;
    }
    if (relation_is_acyclic_kind((yn_relation_kind)relation->kind) &&
        would_create_cycle(workspace, source_index, target_index)) {
        return YN_CYCLE_DETECTED;
    }
    for (index = 0u; index < workspace->relation_count; ++index) {
        const yn_relation *existing = &workspace->relations[index];
        if (existing->kind == relation->kind &&
            strcmp(existing->source_id, relation->source_id) == 0 &&
            strcmp(existing->target_id, relation->target_id) == 0) {
            return YN_DUPLICATE_ID;
        }
    }
    if (workspace->relation_count >= YN_MAX_RELATIONS) return YN_LIMIT_REACHED;

    workspace->relations[workspace->relation_count++] = *relation;
    ++workspace->revision;
    return YN_OK;
}

yn_result yn_workspace_transition(yn_workspace *workspace,
                                   const char *snapshot_id,
                                   yn_status target,
                                   const char *reason,
                                   uint64_t changed_ms)
{
    size_t index;
    yn_snapshot *snapshot;
    yn_status_event *event;

    if (workspace == NULL || snapshot_id == NULL ||
        target < YN_STATUS_PROPOSED || target > YN_STATUS_SUPERSEDED ||
        !text_valid(reason, YN_NOTE_CAP, 0)) return YN_INVALID_ARGUMENT;
    index = snapshot_index(workspace, snapshot_id);
    if (index == YN_MAX_SNAPSHOTS) return YN_NOT_FOUND;
    snapshot = &workspace->snapshots[index];
    if (!transition_allowed((yn_status)snapshot->status, target)) {
        return YN_INVALID_TRANSITION;
    }
    if (changed_ms < snapshot->updated_ms) return YN_INVALID_RECORD;
    if (workspace->status_event_count >= YN_MAX_STATUS_EVENTS) {
        return YN_LIMIT_REACHED;
    }

    event = &workspace->status_events[workspace->status_event_count++];
    memset(event, 0, sizeof(*event));
    (void)snprintf(event->snapshot_id, sizeof(event->snapshot_id), "%s", snapshot_id);
    (void)snprintf(event->reason, sizeof(event->reason), "%s", reason);
    event->changed_ms = changed_ms;
    event->from_status = snapshot->status;
    event->to_status = (uint8_t)target;

    snapshot->status = (uint8_t)target;
    snapshot->updated_ms = changed_ms;
    ++workspace->revision;
    return YN_OK;
}

const char *yn_status_name(yn_status status)
{
    switch (status) {
    case YN_STATUS_PROPOSED: return "proposed";
    case YN_STATUS_ACTIVE: return "active";
    case YN_STATUS_ACCEPTED: return "accepted";
    case YN_STATUS_ABANDONED: return "abandoned";
    case YN_STATUS_SUPERSEDED: return "superseded";
    default: return "invalid";
    }
}

const char *yn_relation_name(yn_relation_kind kind)
{
    switch (kind) {
    case YN_RELATION_EXTENDS: return "extends";
    case YN_RELATION_DEPENDS_ON: return "depends_on";
    case YN_RELATION_CONTRADICTS: return "contradicts";
    case YN_RELATION_INSPIRED_BY: return "inspired_by";
    case YN_RELATION_REPLACES: return "replaces";
    case YN_RELATION_PARALLEL: return "parallel";
    default: return "invalid";
    }
}

const char *yn_result_name(yn_result result)
{
    switch (result) {
    case YN_OK: return "ok";
    case YN_INVALID_ARGUMENT: return "invalid-argument";
    case YN_INVALID_RECORD: return "invalid-record";
    case YN_DUPLICATE_ID: return "duplicate-id";
    case YN_NOT_FOUND: return "not-found";
    case YN_LIMIT_REACHED: return "limit-reached";
    case YN_INVALID_TRANSITION: return "invalid-transition";
    case YN_TEMPORAL_ORDER_VIOLATION: return "temporal-order-violation";
    case YN_CYCLE_DETECTED: return "cycle-detected";
    case YN_VERSION_CONFLICT: return "version-conflict";
    default: return "unknown";
    }
}


/*
 * Whole-snapshot three-way merge policy. The domain archive keeps immutable
 * alternatives; this function only decides whether a branch can be adopted
 * without overwriting a concurrent edit. Line-level merges belong to an
 * explicitly versioned editor adapter.
 */
yn_result yn_workspace_merge_preview(const char *base_content,
                                     const char *current_content,
                                     const char *branch_content,
                                     yn_merge_preview *preview)
{
    if (preview == NULL) return YN_INVALID_ARGUMENT;
    memset(preview, 0, sizeof(*preview));
    if (!text_valid(base_content, YN_TEXT_CAP, 0) ||
        !text_valid(current_content, YN_TEXT_CAP, 0) ||
        !text_valid(branch_content, YN_TEXT_CAP, 0)) {
        return YN_INVALID_ARGUMENT;
    }

    if (strcmp(current_content, branch_content) == 0) {
        (void)snprintf(preview->content, sizeof(preview->content), "%s", current_content);
        preview->state = (uint8_t)YN_MERGE_NOOP;
        return YN_OK;
    }
    if (strcmp(current_content, base_content) == 0) {
        (void)snprintf(preview->content, sizeof(preview->content), "%s", branch_content);
        preview->state = (uint8_t)YN_MERGE_READY;
        return YN_OK;
    }
    if (strcmp(branch_content, base_content) == 0) {
        (void)snprintf(preview->content, sizeof(preview->content), "%s", current_content);
        preview->state = (uint8_t)YN_MERGE_NOOP;
        return YN_OK;
    }

    preview->state = (uint8_t)YN_MERGE_CONFLICT;
    return YN_OK;
}
