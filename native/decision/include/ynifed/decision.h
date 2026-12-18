#ifndef YNIFED_DECISION_H
#define YNIFED_DECISION_H

#include <stddef.h>
#include <stdint.h>

#ifdef __cplusplus
extern "C" {
#endif

#define YN_MAX_SNAPSHOTS 128u
#define YN_MAX_BRANCHES 1024u
#define YN_MAX_RELATIONS 4096u
#define YN_MAX_REVISIONS 4096u
#define YN_MAX_STATUS_EVENTS 2048u
#define YN_ID_CAP 33u
#define YN_TEXT_CAP 1025u
#define YN_AUTHOR_CAP 129u
#define YN_PROJECT_CAP 129u
#define YN_BRANCH_ID_CAP 129u
#define YN_REASON_CAP 513u
#define YN_NOTE_CAP 513u

typedef enum yn_status {
    YN_STATUS_PROPOSED = 0,
    YN_STATUS_ACTIVE,
    YN_STATUS_ACCEPTED,
    YN_STATUS_ABANDONED,
    YN_STATUS_SUPERSEDED
} yn_status;

typedef enum yn_relation_kind {
    YN_RELATION_EXTENDS = 0,
    YN_RELATION_DEPENDS_ON,
    YN_RELATION_CONTRADICTS,
    YN_RELATION_INSPIRED_BY,
    YN_RELATION_REPLACES,
    YN_RELATION_PARALLEL
} yn_relation_kind;

typedef enum yn_result {
    YN_OK = 0,
    YN_INVALID_ARGUMENT,
    YN_INVALID_RECORD,
    YN_DUPLICATE_ID,
    YN_NOT_FOUND,
    YN_LIMIT_REACHED,
    YN_INVALID_TRANSITION,
    YN_TEMPORAL_ORDER_VIOLATION,
    YN_CYCLE_DETECTED,
    YN_VERSION_CONFLICT
} yn_result;

typedef struct yn_snapshot {
    char id[YN_ID_CAP];
    char content[YN_TEXT_CAP];
    char author[YN_AUTHOR_CAP];
    char project[YN_PROJECT_CAP];
    uint64_t created_ms;
    uint64_t updated_ms;
    uint32_t version;
    uint8_t status;
} yn_snapshot;

typedef struct yn_branch {
    char id[YN_BRANCH_ID_CAP];
    char snapshot_id[YN_ID_CAP];
    char content[YN_TEXT_CAP];
    char reason[YN_REASON_CAP];
    uint64_t created_ms;
} yn_branch;

typedef struct yn_relation {
    char source_id[YN_ID_CAP];
    char target_id[YN_ID_CAP];
    char note[YN_NOTE_CAP];
    uint8_t kind;
} yn_relation;

typedef struct yn_revision {
    char snapshot_id[YN_ID_CAP];
    char content[YN_TEXT_CAP];
    uint64_t modified_ms;
    uint32_t version;
} yn_revision;

typedef enum yn_merge_state {
    YN_MERGE_READY = 0,
    YN_MERGE_NOOP,
    YN_MERGE_CONFLICT
} yn_merge_state;

typedef struct yn_merge_preview {
    char content[YN_TEXT_CAP];
    uint8_t state;
} yn_merge_preview;

typedef struct yn_status_event {
    char snapshot_id[YN_ID_CAP];
    char reason[YN_NOTE_CAP];
    uint64_t changed_ms;
    uint8_t from_status;
    uint8_t to_status;
} yn_status_event;

typedef struct yn_workspace {
    yn_snapshot snapshots[YN_MAX_SNAPSHOTS];
    yn_branch branches[YN_MAX_BRANCHES];
    yn_relation relations[YN_MAX_RELATIONS];
    yn_revision revisions[YN_MAX_REVISIONS];
    yn_status_event status_events[YN_MAX_STATUS_EVENTS];
    size_t snapshot_count;
    size_t branch_count;
    size_t relation_count;
    size_t revision_count;
    size_t status_event_count;
    uint64_t revision;
} yn_workspace;

void yn_workspace_init(yn_workspace *workspace);
yn_result yn_snapshot_validate(const yn_snapshot *snapshot);
yn_result yn_workspace_add_snapshot(yn_workspace *workspace,
                                    const yn_snapshot *snapshot);
yn_result yn_workspace_evolve(yn_workspace *workspace,
                              const char *snapshot_id,
                              uint32_t expected_version,
                              const char *new_content,
                              uint64_t modified_ms);
yn_result yn_workspace_add_branch(yn_workspace *workspace,
                                  const yn_branch *branch);
/* Read-only atomic three-way merge preview; never mutates archive state. */
yn_result yn_workspace_merge_preview(const char *base_content,
                                     const char *current_content,
                                     const char *branch_content,
                                     yn_merge_preview *preview);
yn_result yn_workspace_add_relation(yn_workspace *workspace,
                                    const yn_relation *relation);
yn_result yn_workspace_transition(yn_workspace *workspace,
                                   const char *snapshot_id,
                                   yn_status target,
                                   const char *reason,
                                   uint64_t changed_ms);
const yn_snapshot *yn_workspace_find(const yn_workspace *workspace,
                                     const char *snapshot_id);
const char *yn_status_name(yn_status status);
const char *yn_relation_name(yn_relation_kind kind);
const char *yn_result_name(yn_result result);

#ifdef __cplusplus
}
#endif

#endif
