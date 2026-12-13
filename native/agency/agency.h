#ifndef YNIFED_AGENCY_H
#define YNIFED_AGENCY_H

#include <stdbool.h>
#include <stddef.h>
#include <stdint.h>

#define YFA_ID_MAX 32u
#define YFA_VALUE_MAX 80u
#define YFA_ACTOR_MAX 24u
#define YFA_RECORD_MAX 24u
#define YFA_HISTORY_MAX 32u
#define YFA_CAP_READ  0x01u
#define YFA_CAP_WRITE 0x02u
#define YFA_CAP_SHARE 0x04u

typedef enum {
    YFA_OK = 0, YFA_INVALID, YFA_STALE, YFA_FULL, YFA_MISSING,
    YFA_DENIED, YFA_CONFIRM, YFA_BUFFER_SMALL
} yfa_status;

typedef struct {
    char id[YFA_ID_MAX];
    char value[YFA_VALUE_MAX];
    char actor[YFA_ACTOR_MAX];
    uint64_t logical_clock;
    bool present;
} yfa_record;

typedef struct {
    uint64_t revision;
    yfa_record records[YFA_RECORD_MAX];
    size_t count;
    char actor[YFA_ACTOR_MAX];
    char operation[YFA_VALUE_MAX];
} yfa_snapshot;

typedef struct {
    yfa_record records[YFA_RECORD_MAX];
    size_t count;
    yfa_snapshot history[YFA_HISTORY_MAX];
    size_t history_count;
    yfa_record preview;
    uint64_t preview_base;
    bool preview_ready;
    unsigned attention_used;
    char attention_day[YFA_ID_MAX];
} yfa_store;

typedef struct {
    char source_id[YFA_ID_MAX];
    char predicate[YFA_VALUE_MAX];
    uint64_t record_clock;
    bool matched;
} yfa_explanation;

typedef struct {
    char key[YFA_ID_MAX];
    char value[YFA_VALUE_MAX];
    char scope[YFA_ID_MAX];
    char consumer[YFA_ID_MAX];
    uint64_t expiry_ms;
    bool present;
} yfa_memory;

typedef struct {
    char subject[YFA_ID_MAX];
    char field[YFA_ID_MAX];
    char purpose[YFA_VALUE_MAX];
    char destination[YFA_ID_MAX];
    bool present;
} yfa_privacy;

void yfa_init(yfa_store *store);
yfa_status yfa_upsert(yfa_store *store, const char *id, const char *value,
    const char *actor, uint64_t clock, uint64_t expected_revision);
yfa_status yfa_preview_upsert(yfa_store *store, const char *id, const char *value,
    const char *actor, uint64_t clock);
yfa_status yfa_accept_preview(yfa_store *store);
yfa_status yfa_restore(yfa_store *store, uint64_t revision, const char *actor);
yfa_status yfa_merge(yfa_store *store, const yfa_record *incoming);
yfa_status yfa_export_open(const yfa_store *store, char *out, size_t capacity);
yfa_status yfa_explain_probe(const yfa_store *store, const char *id,
    const char *expected_value, yfa_explanation *out);
yfa_status yfa_plan_actions(const char *const *actions, size_t count,
    uint32_t requested, uint32_t granted, size_t max_steps);
bool yfa_attention_allow(yfa_store *store, const char *day, unsigned budget, bool urgent);
yfa_status yfa_memory_put(yfa_memory *memory, const char *key, const char *value,
    const char *scope, const char *consumer, uint64_t expiry_ms);
const char *yfa_memory_get(const yfa_memory *memory, const char *scope,
    const char *consumer, uint64_t now_ms);
void yfa_memory_forget(yfa_memory *memory);
yfa_status yfa_privacy_add(yfa_privacy *row, const char *subject, const char *field,
    const char *purpose, const char *destination);
void yfa_privacy_forget(yfa_privacy *rows, size_t count, const char *subject);

#endif
