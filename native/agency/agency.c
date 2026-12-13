#include "agency.h"

#include <stdio.h>
#include <string.h>

static bool copy_text(char *dst, size_t cap, const char *src) {
    size_t i, n;
    if (dst == NULL || src == NULL || cap == 0u) return false;
    n = strlen(src);
    if (n == 0u || n >= cap) return false;
    for (i = 0u; i < n; ++i) {
        unsigned char ch = (unsigned char)src[i];
        if (!((ch >= 'a' && ch <= 'z') || (ch >= 'A' && ch <= 'Z') ||
              (ch >= '0' && ch <= '9') || ch == '_' || ch == '-' || ch == '.' || ch == ' '))
            return false;
    }
    memcpy(dst, src, n + 1u);
    return true;
}

static uint64_t revision(const yfa_store *store) {
    return (store == NULL || store->history_count == 0u) ? 0u :
        store->history[store->history_count - 1u].revision;
}

static size_t find_record(const yfa_record *records, size_t count, const char *id) {
    size_t i;
    for (i = 0u; i < count; ++i)
        if (records[i].present && strcmp(records[i].id, id) == 0) return i;
    return count;
}

static yfa_status append_history(yfa_store *store, const char *actor, const char *operation) {
    yfa_snapshot *row;
    if (store->history_count >= YFA_HISTORY_MAX) return YFA_FULL;
    row = &store->history[store->history_count];
    memset(row, 0, sizeof(*row));
    row->revision = revision(store) + 1u;
    row->count = store->count;
    memcpy(row->records, store->records, sizeof(store->records));
    if (!copy_text(row->actor, sizeof(row->actor), actor) ||
        !copy_text(row->operation, sizeof(row->operation), operation)) return YFA_INVALID;
    store->history_count++;
    return YFA_OK;
}

void yfa_init(yfa_store *store) {
    if (store == NULL) return;
    memset(store, 0, sizeof(*store));
    store->history_count = 1u;
    store->history[0].revision = 0u;
    store->history[0].count = 0u;
    (void)copy_text(store->history[0].actor, sizeof(store->history[0].actor), "system");
    (void)copy_text(store->history[0].operation, sizeof(store->history[0].operation), "initial");
}

static yfa_status apply_record(yfa_store *store, const yfa_record *record, const char *op) {
    size_t index;
    if (store == NULL || record == NULL || !record->present) return YFA_INVALID;
    if (store->history_count >= YFA_HISTORY_MAX) return YFA_FULL;
    index = find_record(store->records, store->count, record->id);
    if (index == store->count) {
        if (store->count >= YFA_RECORD_MAX) return YFA_FULL;
        index = store->count++;
    }
    store->records[index] = *record;
    return append_history(store, record->actor, op);
}

yfa_status yfa_upsert(yfa_store *store, const char *id, const char *value,
    const char *actor, uint64_t clock, uint64_t expected_revision) {
    yfa_record row = {0};
    if (store == NULL || store->history_count == 0u ||
        !copy_text(row.id, sizeof(row.id), id) ||
        !copy_text(row.value, sizeof(row.value), value) ||
        !copy_text(row.actor, sizeof(row.actor), actor)) return YFA_INVALID;
    if (expected_revision != UINT64_MAX && expected_revision != revision(store)) return YFA_STALE;
    row.logical_clock = clock; row.present = true;
    return apply_record(store, &row, "upsert");
}

yfa_status yfa_preview_upsert(yfa_store *store, const char *id, const char *value,
    const char *actor, uint64_t clock) {
    if (store == NULL || !copy_text(store->preview.id, sizeof(store->preview.id), id) ||
        !copy_text(store->preview.value, sizeof(store->preview.value), value) ||
        !copy_text(store->preview.actor, sizeof(store->preview.actor), actor)) return YFA_INVALID;
    store->preview.logical_clock = clock;
    store->preview.present = true;
    store->preview_base = revision(store);
    store->preview_ready = true;
    return YFA_OK;
}

yfa_status yfa_accept_preview(yfa_store *store) {
    yfa_status result;
    if (store == NULL || !store->preview_ready) return YFA_MISSING;
    if (store->preview_base != revision(store)) {
        store->preview_ready = false;
        return YFA_STALE;
    }
    result = apply_record(store, &store->preview, "preview-commit");
    if (result == YFA_OK) store->preview_ready = false;
    return result;
}

yfa_status yfa_restore(yfa_store *store, uint64_t target, const char *actor) {
    size_t i;
    const yfa_snapshot *snapshot = NULL;
    if (store == NULL) return YFA_INVALID;
    for (i = 0u; i < store->history_count; ++i)
        if (store->history[i].revision == target) snapshot = &store->history[i];
    if (snapshot == NULL) return YFA_MISSING;
    if (store->history_count >= YFA_HISTORY_MAX) return YFA_FULL;
    memcpy(store->records, snapshot->records, sizeof(store->records));
    store->count = snapshot->count;
    return append_history(store, actor, "restore");
}

yfa_status yfa_merge(yfa_store *store, const yfa_record *incoming) {
    size_t index;
    if (store == NULL || incoming == NULL || !incoming->present) return YFA_INVALID;
    index = find_record(store->records, store->count, incoming->id);
    if (index == store->count || incoming->logical_clock > store->records[index].logical_clock ||
        (incoming->logical_clock == store->records[index].logical_clock &&
         strcmp(incoming->actor, store->records[index].actor) > 0)) {
        return apply_record(store, incoming, "merge");
    }
    return YFA_OK;
}

yfa_status yfa_export_open(const yfa_store *store, char *out, size_t capacity) {
    size_t i, used = 0u;
    int n;
    if (store == NULL || out == NULL || capacity == 0u) return YFA_INVALID;
    n = snprintf(out, capacity, "YNIFED-AGENCY-V1\nrevision=%llu\n",
                 (unsigned long long)revision(store));
    if (n < 0 || (size_t)n >= capacity) return YFA_BUFFER_SMALL;
    used = (size_t)n;
    for (i = 0u; i < store->count; ++i) {
        const yfa_record *row = &store->records[i];
        n = snprintf(out + used, capacity - used, "record=%s|%s|%s|%llu\n",
            row->id, row->value, row->actor, (unsigned long long)row->logical_clock);
        if (n < 0 || (size_t)n >= capacity - used) return YFA_BUFFER_SMALL;
        used += (size_t)n;
    }
    return YFA_OK;
}

yfa_status yfa_explain_probe(const yfa_store *store, const char *id,
    const char *expected_value, yfa_explanation *out) {
    size_t index;
    if (store == NULL || out == NULL || id == NULL || expected_value == NULL) return YFA_INVALID;
    index = find_record(store->records, store->count, id);
    if (index == store->count) return YFA_MISSING;
    memset(out, 0, sizeof(*out));
    if (!copy_text(out->source_id, sizeof(out->source_id), id) ||
        !copy_text(out->predicate, sizeof(out->predicate), expected_value)) return YFA_INVALID;
    out->record_clock = store->records[index].logical_clock;
    out->matched = strcmp(store->records[index].value, expected_value) == 0;
    return YFA_OK;
}

yfa_status yfa_plan_actions(const char *const *actions, size_t count,
    uint32_t requested, uint32_t granted, size_t max_steps) {
    static const char *const allowlist[] = {
        "record.read", "record.compare", "record.export", "probe.explain"
    };
    size_t i, j;
    if (actions == NULL || count == 0u || count > max_steps) return YFA_INVALID;
    if ((requested & granted) != requested) return YFA_DENIED;
    for (i = 0u; i < count; ++i) {
        bool found = false;
        for (j = 0u; j < sizeof(allowlist) / sizeof(allowlist[0]); ++j)
            if (strcmp(actions[i], allowlist[j]) == 0) found = true;
        if (!found) return YFA_DENIED;
    }
    return YFA_OK;
}

bool yfa_attention_allow(yfa_store *store, const char *day, unsigned budget, bool urgent) {
    if (store == NULL || day == NULL || day[0] == '\0') return false;
    if (strcmp(store->attention_day, day) != 0) {
        if (!copy_text(store->attention_day, sizeof(store->attention_day), day)) return false;
        store->attention_used = 0u;
    }
    if (urgent) return true;
    if (store->attention_used >= budget) return false;
    store->attention_used++;
    return true;
}

yfa_status yfa_memory_put(yfa_memory *memory, const char *key, const char *value,
    const char *scope, const char *consumer, uint64_t expiry_ms) {
    if (memory == NULL) return YFA_INVALID;
    memset(memory, 0, sizeof(*memory));
    if (!copy_text(memory->key, sizeof(memory->key), key) ||
        !copy_text(memory->value, sizeof(memory->value), value) ||
        !copy_text(memory->scope, sizeof(memory->scope), scope) ||
        !copy_text(memory->consumer, sizeof(memory->consumer), consumer)) return YFA_INVALID;
    memory->expiry_ms = expiry_ms; memory->present = true;
    return YFA_OK;
}

const char *yfa_memory_get(const yfa_memory *memory, const char *scope,
    const char *consumer, uint64_t now_ms) {
    if (memory == NULL || !memory->present || memory->expiry_ms < now_ms ||
        strcmp(memory->scope, scope) != 0 || strcmp(memory->consumer, consumer) != 0) return NULL;
    return memory->value;
}

void yfa_memory_forget(yfa_memory *memory) {
    if (memory != NULL) memset(memory, 0, sizeof(*memory));
}

yfa_status yfa_privacy_add(yfa_privacy *row, const char *subject, const char *field,
    const char *purpose, const char *destination) {
    if (row == NULL) return YFA_INVALID;
    memset(row, 0, sizeof(*row));
    if (!copy_text(row->subject, sizeof(row->subject), subject) ||
        !copy_text(row->field, sizeof(row->field), field) ||
        !copy_text(row->purpose, sizeof(row->purpose), purpose) ||
        !copy_text(row->destination, sizeof(row->destination), destination)) return YFA_INVALID;
    row->present = true;
    return YFA_OK;
}

void yfa_privacy_forget(yfa_privacy *rows, size_t count, const char *subject) {
    size_t i;
    if (rows == NULL || subject == NULL) return;
    for (i = 0u; i < count; ++i)
        if (rows[i].present && strcmp(rows[i].subject, subject) == 0)
            memset(&rows[i], 0, sizeof(rows[i]));
}
