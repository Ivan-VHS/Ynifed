#include "ivh/function_access.h"
#include "ynifed/decision.h"

#include <inttypes.h>
#include <stdio.h>
#include <string.h>

static yn_workspace g_workspace;
static int g_workspace_ready;

static void ensure_workspace(void)
{
    if (!g_workspace_ready) {
        yn_workspace_init(&g_workspace);
        g_workspace_ready = 1;
    }
}

static size_t split_fields(char *text, char **fields, size_t capacity)
{
    size_t count = 0u;
    char *cursor = text;
    if (text == NULL || fields == NULL || capacity == 0u) return 0u;
    fields[count++] = cursor;
    while (*cursor != '\0') {
        if (*cursor == '|') {
            *cursor = '\0';
            if (count >= capacity) return 0u;
            fields[count++] = cursor + 1;
        }
        ++cursor;
    }
    return count;
}

static int parse_u64(const char *text, uint64_t *value)
{
    const unsigned char *cursor = (const unsigned char *)text;
    uint64_t parsed = 0u;

    if (text == NULL || value == NULL || *cursor == '\0') return 0;
    while (*cursor != '\0') {
        uint64_t digit;
        if (*cursor < (unsigned char)'0' || *cursor > (unsigned char)'9') return 0;
        digit = (uint64_t)(*cursor - (unsigned char)'0');
        if (parsed > (UINT64_MAX - digit) / 10u) return 0;
        parsed = parsed * 10u + digit;
        ++cursor;
    }
    *value = parsed;
    return 1;
}

static int copy_text(char *destination, size_t capacity, const char *source)
{
    const size_t length = source != NULL ? strlen(source) : 0u;
    if (destination == NULL || capacity == 0u || length >= capacity) return 0;
    memcpy(destination, source != NULL ? source : "", length + 1u);
    return 1;
}

static int parse_status(const char *text, yn_status *status)
{
    if (strcmp(text, "proposed") == 0) *status = YN_STATUS_PROPOSED;
    else if (strcmp(text, "active") == 0) *status = YN_STATUS_ACTIVE;
    else if (strcmp(text, "accepted") == 0) *status = YN_STATUS_ACCEPTED;
    else if (strcmp(text, "abandoned") == 0) *status = YN_STATUS_ABANDONED;
    else if (strcmp(text, "superseded") == 0) *status = YN_STATUS_SUPERSEDED;
    else return 0;
    return 1;
}

static int parse_relation(const char *text, yn_relation_kind *kind)
{
    if (strcmp(text, "extends") == 0) *kind = YN_RELATION_EXTENDS;
    else if (strcmp(text, "depends_on") == 0) *kind = YN_RELATION_DEPENDS_ON;
    else if (strcmp(text, "contradicts") == 0) *kind = YN_RELATION_CONTRADICTS;
    else if (strcmp(text, "inspired_by") == 0) *kind = YN_RELATION_INSPIRED_BY;
    else if (strcmp(text, "replaces") == 0) *kind = YN_RELATION_REPLACES;
    else if (strcmp(text, "parallel") == 0) *kind = YN_RELATION_PARALLEL;
    else return 0;
    return 1;
}

int fa_project_action_available(const char *id)
{
    return id != NULL &&
        (strcmp(id, "decision-create") == 0 ||
         strcmp(id, "decision-evolve") == 0 ||
         strcmp(id, "decision-branch") == 0 ||
         strcmp(id, "decision-relate") == 0 ||
         strcmp(id, "decision-transition") == 0 ||
         strcmp(id, "decision-list") == 0);
}

fa_action_result fa_project_action(const char *id, const char *request,
                                   char *output, size_t output_capacity)
{
    char buffer[4096];
    char *fields[8];
    size_t field_count;
    yn_result result;

    if (id == NULL || request == NULL || output == NULL || output_capacity == 0u) {
        return FA_ACTION_INVALID_ARGUMENT;
    }
    if (!fa_project_action_available(id)) return FA_ACTION_NOT_AVAILABLE;
    ensure_workspace();

    if (strcmp(id, "decision-list") == 0) {
        size_t index;
        size_t used;
        (void)snprintf(output, output_capacity,
            "Ynifed C11 session workspace (volatile, not saved to SQLite).\n"
            "Snapshots: %zu | Branches: %zu | Relations: %zu | Revision: %" PRIu64 "\n",
            g_workspace.snapshot_count, g_workspace.branch_count,
            g_workspace.relation_count, g_workspace.revision);
        for (index = 0u; index < g_workspace.snapshot_count && index < 32u; ++index) {
            const yn_snapshot *item = &g_workspace.snapshots[index];
            used = strlen(output);
            if (used >= output_capacity) return FA_ACTION_BUFFER_TOO_SMALL;
            (void)snprintf(output + used, output_capacity - used,
                "%s  [%s]  %s\n", item->id, yn_status_name((yn_status)item->status),
                item->content);
        }
        return FA_ACTION_OK;
    }

    if (strlen(request) >= sizeof(buffer)) {
        (void)snprintf(output, output_capacity, "Request exceeds 4095 bytes.");
        return FA_ACTION_INVALID_ARGUMENT;
    }
    memcpy(buffer, request, strlen(request) + 1u);
    field_count = split_fields(buffer, fields, sizeof(fields) / sizeof(fields[0]));

    if (strcmp(id, "decision-create") == 0) {
        yn_snapshot snapshot;
        uint64_t created_ms;
        if (field_count != 5u || !parse_u64(fields[4], &created_ms)) {
            (void)snprintf(output, output_capacity,
                "Usage: decision-create id|content|author|project|created_ms");
            return FA_ACTION_INVALID_ARGUMENT;
        }
        memset(&snapshot, 0, sizeof(snapshot));
        if (!copy_text(snapshot.id, sizeof(snapshot.id), fields[0]) ||
            !copy_text(snapshot.content, sizeof(snapshot.content), fields[1]) ||
            !copy_text(snapshot.author, sizeof(snapshot.author), fields[2]) ||
            !copy_text(snapshot.project, sizeof(snapshot.project), fields[3])) {
            (void)snprintf(output, output_capacity, "A field exceeds its bounded C contract.");
            return FA_ACTION_INVALID_ARGUMENT;
        }
        snapshot.created_ms = created_ms;
        snapshot.updated_ms = created_ms;
        snapshot.version = 1u;
        snapshot.status = YN_STATUS_PROPOSED;
        result = yn_workspace_add_snapshot(&g_workspace, &snapshot);
        (void)snprintf(output, output_capacity, "decision-create: %s; workspace revision: %" PRIu64,
                       yn_result_name(result), g_workspace.revision);
        return result == YN_OK ? FA_ACTION_OK : FA_ACTION_FAILED;
    }

    if (strcmp(id, "decision-evolve") == 0) {
        uint64_t version64;
        uint64_t modified_ms;
        if (field_count != 4u || !parse_u64(fields[1], &version64) ||
            version64 > UINT32_MAX || !parse_u64(fields[3], &modified_ms)) {
            (void)snprintf(output, output_capacity,
                "Usage: decision-evolve id|expected_version|new_content|modified_ms");
            return FA_ACTION_INVALID_ARGUMENT;
        }
        result = yn_workspace_evolve(&g_workspace, fields[0], (uint32_t)version64,
                                     fields[2], modified_ms);
        (void)snprintf(output, output_capacity, "decision-evolve: %s", yn_result_name(result));
        return result == YN_OK ? FA_ACTION_OK : FA_ACTION_FAILED;
    }

    if (strcmp(id, "decision-branch") == 0) {
        yn_branch branch;
        uint64_t created_ms;
        if (field_count != 5u || !parse_u64(fields[4], &created_ms)) {
            (void)snprintf(output, output_capacity,
                "Usage: decision-branch branch_id|snapshot_id|content|reason|created_ms");
            return FA_ACTION_INVALID_ARGUMENT;
        }
        memset(&branch, 0, sizeof(branch));
        if (!copy_text(branch.id, sizeof(branch.id), fields[0]) ||
            !copy_text(branch.snapshot_id, sizeof(branch.snapshot_id), fields[1]) ||
            !copy_text(branch.content, sizeof(branch.content), fields[2]) ||
            !copy_text(branch.reason, sizeof(branch.reason), fields[3])) {
            (void)snprintf(output, output_capacity, "A branch field exceeds its bounded C contract.");
            return FA_ACTION_INVALID_ARGUMENT;
        }
        branch.created_ms = created_ms;
        result = yn_workspace_add_branch(&g_workspace, &branch);
        (void)snprintf(output, output_capacity, "decision-branch: %s", yn_result_name(result));
        return result == YN_OK ? FA_ACTION_OK : FA_ACTION_FAILED;
    }

    if (strcmp(id, "decision-relate") == 0) {
        yn_relation relation;
        yn_relation_kind kind;
        if (field_count != 4u || !parse_relation(fields[2], &kind)) {
            (void)snprintf(output, output_capacity,
                "Usage: decision-relate source_id|target_id|extends/depends_on/contradicts/inspired_by/replaces/parallel|note");
            return FA_ACTION_INVALID_ARGUMENT;
        }
        memset(&relation, 0, sizeof(relation));
        if (!copy_text(relation.source_id, sizeof(relation.source_id), fields[0]) ||
            !copy_text(relation.target_id, sizeof(relation.target_id), fields[1]) ||
            !copy_text(relation.note, sizeof(relation.note), fields[3])) {
            (void)snprintf(output, output_capacity, "A relation field exceeds its bounded C contract.");
            return FA_ACTION_INVALID_ARGUMENT;
        }
        relation.kind = (uint8_t)kind;
        result = yn_workspace_add_relation(&g_workspace, &relation);
        (void)snprintf(output, output_capacity, "decision-relate: %s", yn_result_name(result));
        return result == YN_OK ? FA_ACTION_OK : FA_ACTION_FAILED;
    }

    if (strcmp(id, "decision-transition") == 0) {
        yn_status status;
        uint64_t changed_ms;
        if (field_count != 4u || !parse_status(fields[1], &status) ||
            !parse_u64(fields[3], &changed_ms)) {
            (void)snprintf(output, output_capacity,
                "Usage: decision-transition snapshot_id|status|reason|changed_ms");
            return FA_ACTION_INVALID_ARGUMENT;
        }
        result = yn_workspace_transition(&g_workspace, fields[0], status,
                                        fields[2], changed_ms);
        (void)snprintf(output, output_capacity, "decision-transition: %s", yn_result_name(result));
        return result == YN_OK ? FA_ACTION_OK : FA_ACTION_FAILED;
    }

    return FA_ACTION_NOT_AVAILABLE;
}
