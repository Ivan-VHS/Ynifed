#include "ynifed_db.h"

#include <ctype.h>
#include <errno.h>
#include <inttypes.h>
#include <limits.h>
#include <stdint.h>
#include <stdlib.h>
#include <string.h>

#define V2_TOKEN_CAP 128u
#define V2_TOKENS_PER_LINE 128u
#define V2_MAX_KEYS 32u
#define V2_MAX_INDEXES 32u
#define V2_MAX_RELATIONS 32u
#define V2_MAX_CHOICES 16u
#define V2_MAX_ROLES 32u
#define V2_MAX_TRANSACTIONS 32u
#define V2_MAX_AGGREGATE_VALUES 256u

typedef enum {
    V2_ID, V2_TEXT, V2_WHOLE, V2_DECIMAL, V2_FLAG,
    V2_MONEY, V2_QUANTITY, V2_DATE, V2_TIME, V2_MOMENT,
    V2_INTERVAL, V2_UUID, V2_JSON, V2_XML, V2_BYTES, V2_ENUM
} V2Type;

typedef enum { V2_EQ, V2_NE, V2_GT, V2_GE, V2_LT, V2_LE } V2Operator;
typedef enum {
    V2_KEY_PRIMARY, V2_KEY_FOREIGN, V2_KEY_UNIQUE, V2_KEY_COMPOSITE,
    V2_KEY_SURROGATE, V2_KEY_NATURAL, V2_KEY_CANDIDATE, V2_KEY_SUPER
} V2KeyKind;
typedef enum { V2_JOIN_NONE, V2_JOIN_INNER, V2_JOIN_LEFT, V2_JOIN_SEMI, V2_JOIN_ANTI, V2_JOIN_CROSS } V2JoinKind;
typedef enum { V2_AGG_NONE, V2_AGG_COUNT, V2_AGG_SUM, V2_AGG_MEAN, V2_AGG_MIN, V2_AGG_MAX } V2Aggregate;

typedef struct {
    char text[V2_TOKEN_CAP];
    int quoted;
} V2Token;

typedef struct {
    V2Token items[V2_TOKENS_PER_LINE];
    size_t count;
} V2Tokens;

typedef struct {
    V2Type type;
    int64_t number;
    int boolean;
    char text[V2_TOKEN_CAP];
} V2Value;

typedef struct {
    char name[YNIFED_DB_NAME_CAP];
    V2Type type;
    char unit[YNIFED_DB_NAME_CAP];
    int required;
    int nullable;
    int unique;
    int primary;
    unsigned scale;
    char choices[V2_MAX_CHOICES][YNIFED_DB_NAME_CAP];
    size_t choice_count;
} V2Field;

typedef struct {
    char name[YNIFED_DB_NAME_CAP];
    V2KeyKind kind;
    size_t fields[4];
    size_t field_count;
    size_t target_entity;
    size_t target_field;
    int has_target;
} V2Key;

typedef struct {
    char name[YNIFED_DB_NAME_CAP];
    size_t fields[4];
    size_t field_count;
    int unique;
    char method[YNIFED_DB_NAME_CAP];
} V2Index;

typedef struct {
    char name[YNIFED_DB_NAME_CAP];
    char target_name[YNIFED_DB_NAME_CAP];
    size_t from_field;
    size_t to_field;
    size_t target_entity;
    int cardinality;
    int delete_rule;
} V2Relation;

typedef struct {
    size_t field_index;
    V2Operator op;
    V2Value value;
} V2Predicate;

typedef struct {
    V2Value values[YNIFED_DB_MAX_FIELDS];
    unsigned char present[YNIFED_DB_MAX_FIELDS];
    size_t source_line;
    size_t entity_index;
} V2Record;

typedef struct {
    size_t entity_index;
    char name[YNIFED_DB_NAME_CAP];
    V2Field fields[YNIFED_DB_MAX_FIELDS];
    V2Key keys[V2_MAX_KEYS];
    V2Index indexes[V2_MAX_INDEXES];
    V2Relation relations[V2_MAX_RELATIONS];
    V2Predicate invariants[YNIFED_DB_MAX_INVARIANTS];
    char invariant_names[YNIFED_DB_MAX_INVARIANTS][YNIFED_DB_NAME_CAP];
    size_t field_count;
    size_t key_count;
    size_t index_count;
    size_t relation_count;
    size_t invariant_count;
} V2Entity;

typedef struct {
    size_t entity_index;
    V2Predicate predicates[YNIFED_DB_MAX_PREDICATES];
    size_t predicate_count;
    size_t projection[YNIFED_DB_MAX_FIELDS];
    size_t projection_count;
    size_t order_field;
    int has_order;
    int descending;
    size_t limit;
    int has_limit;
    int explain;
    V2Aggregate aggregate;
    size_t aggregate_field;
    int has_aggregate_field;
    size_t join_entity;
    size_t join_left_field;
    size_t join_right_field;
    V2JoinKind join_kind;
} V2Query;

typedef struct {
    char name[YNIFED_DB_NAME_CAP];
    char isolation[YNIFED_DB_NAME_CAP];
    unsigned timeout_ms;
    int has_acid;
} V2Transaction;

typedef struct {
    char name[YNIFED_DB_NAME_CAP];
    char grants[64][YNIFED_DB_NAME_CAP * 2u];
    char denies[64][YNIFED_DB_NAME_CAP * 2u];
    char masks[64][YNIFED_DB_NAME_CAP * 2u];
    size_t grant_count;
    size_t deny_count;
    size_t mask_count;
} V2Role;

typedef struct {
    char name[YNIFED_DB_NAME_CAP];
    char version[YNIFED_DB_NAME_CAP];
    V2Entity entities[YNIFED_DB_MAX_ENTITIES];
    V2Record records[YNIFED_DB_MAX_ROWS];
    V2Query queries[YNIFED_DB_MAX_QUERIES];
    V2Transaction transactions[V2_MAX_TRANSACTIONS];
    V2Role roles[V2_MAX_ROLES];
    size_t entity_count;
    size_t record_count;
    size_t query_count;
    size_t transaction_count;
    size_t role_count;
} V2Program;

static void v2_error(YnifedDbError *error, YnifedDbErrorCode code,
                     size_t line, size_t column, const char *message) {
    if (error == NULL) return;
    error->code = code;
    error->line = line;
    error->column = column;
    error->violated_invariant[0] = '\0';
    (void)snprintf(error->message, sizeof(error->message), "%s", message);
}

static void v2_contract_error(YnifedDbError *error, size_t line,
                              const char *invariant, const char *message) {
    v2_error(error, YNIFED_DB_CONTRACT, line, 1u, message);
    if (error != NULL) {
        (void)snprintf(error->violated_invariant,
                       sizeof(error->violated_invariant), "%s", invariant);
    }
}

static int v2_copy(char *destination, size_t capacity, const char *source) {
    size_t length = strlen(source);
    if (length == 0u || length >= capacity) return 0;
    (void)memcpy(destination, source, length + 1u);
    return 1;
}

static int v2_token_is(const V2Tokens *tokens, size_t index, const char *text) {
    return index < tokens->count && strcmp(tokens->items[index].text, text) == 0;
}

static int v2_push_token(V2Tokens *tokens, const char *text, size_t length,
                         int quoted, size_t line, size_t column,
                         YnifedDbError *error) {
    V2Token *token;
    if (tokens->count >= V2_TOKENS_PER_LINE || length >= V2_TOKEN_CAP) {
        v2_error(error, YNIFED_DB_LIMIT, line, column,
                 "Ynifed v0.2 token or per-line token budget exceeded");
        return 0;
    }
    token = &tokens->items[tokens->count++];
    (void)memcpy(token->text, text, length);
    token->text[length] = '\0';
    token->quoted = quoted;
    return 1;
}

static int v2_tokenize(const char *line_text, size_t line_number,
                       V2Tokens *tokens, YnifedDbError *error) {
    size_t i = 0u;
    tokens->count = 0u;
    while (line_text[i] != '\0') {
        char ch = line_text[i];
        size_t start;
        if (isspace((unsigned char)ch) != 0) {
            ++i;
            continue;
        }
        if (ch == '#' || (ch == '/' && line_text[i + 1u] == '/')) break;
        if (ch == '"') {
            char value[V2_TOKEN_CAP];
            size_t used = 0u;
            int closed = 0;
            ++i;
            while (line_text[i] != '\0') {
                ch = line_text[i++];
                if (ch == '"') {
                    closed = 1;
                    break;
                }
                if (ch == '\\') {
                    ch = line_text[i++];
                    if (ch == '\0') break;
                    if (ch == 'n') ch = '\n';
                    else if (ch == 'r') ch = '\r';
                    else if (ch == 't') ch = '\t';
                    else if (ch != '"' && ch != '\\') {
                        v2_error(error, YNIFED_DB_PARSE, line_number, i,
                                 "unsupported string escape");
                        return 0;
                    }
                }
                if (used + 1u >= sizeof(value)) {
                    v2_error(error, YNIFED_DB_LIMIT, line_number, i,
                             "string literal exceeds the v0.2 token budget");
                    return 0;
                }
                value[used++] = ch;
            }
            if (!closed) {
                v2_error(error, YNIFED_DB_PARSE, line_number, i,
                         "unterminated string literal");
                return 0;
            }
            if (!v2_push_token(tokens, value, used, 1, line_number, i, error)) return 0;
            continue;
        }
        if ((ch == '-' && line_text[i + 1u] == '>') ||
            (ch == '=' && line_text[i + 1u] == '=') ||
            (ch == '!' && line_text[i + 1u] == '=') ||
            (ch == '<' && line_text[i + 1u] == '=') ||
            (ch == '>' && line_text[i + 1u] == '=')) {
            if (!v2_push_token(tokens, line_text + i, 2u, 0, line_number, i + 1u, error)) return 0;
            i += 2u;
            continue;
        }
        if (ch == '.' || ch == '=' || ch == '!' || ch == '<' || ch == '>' ||
            ch == '(' || ch == ')' || ch == ',') {
            if (!v2_push_token(tokens, line_text + i, 1u, 0, line_number, i + 1u, error)) return 0;
            ++i;
            continue;
        }
        start = i;
        while (line_text[i] != '\0' &&
               isspace((unsigned char)line_text[i]) == 0 &&
               line_text[i] != '.' && line_text[i] != '=' &&
               line_text[i] != '!' && line_text[i] != '<' &&
               line_text[i] != '>' && line_text[i] != '(' &&
               line_text[i] != ')' && line_text[i] != ',' &&
               line_text[i] != '#') {
            if (line_text[i] == '/' && line_text[i + 1u] == '/') break;
            if (line_text[i] == '-' && line_text[i + 1u] == '>') break;
            ++i;
        }
        if (i == start) {
            v2_error(error, YNIFED_DB_PARSE, line_number, i + 1u,
                     "unexpected character in Ynifed v0.2 source");
            return 0;
        }
        if (!v2_push_token(tokens, line_text + start, i - start, 0,
                           line_number, start + 1u, error)) return 0;
    }
    return 1;
}

static int v2_split_qualified(const V2Tokens *tokens, size_t index,
                              char *owner, size_t owner_capacity,
                              char *member, size_t member_capacity,
                              size_t *next) {
    if (index + 2u >= tokens->count ||
        tokens->items[index].quoted != 0 ||
        !v2_token_is(tokens, index + 1u, ".") ||
        tokens->items[index + 2u].quoted != 0) return 0;
    if (!v2_copy(owner, owner_capacity, tokens->items[index].text) ||
        !v2_copy(member, member_capacity, tokens->items[index + 2u].text)) return 0;
    *next = index + 3u;
    return 1;
}

static size_t v2_find_entity(const V2Program *program, const char *name) {
    size_t i;
    for (i = 0u; i < program->entity_count; ++i) {
        if (strcmp(program->entities[i].name, name) == 0) return i;
    }
    return SIZE_MAX;
}

static size_t v2_find_field(const V2Entity *entity, const char *name) {
    size_t i;
    for (i = 0u; i < entity->field_count; ++i) {
        if (strcmp(entity->fields[i].name, name) == 0) return i;
    }
    return SIZE_MAX;
}

static int v2_parse_integer(const char *text, int64_t *value) {
    char *end = NULL;
    long long parsed;
    if (text[0] == '\0') return 0;
    errno = 0;
    parsed = strtoll(text, &end, 10);
    if (errno != 0 || end == text || *end != '\0') return 0;
    *value = (int64_t)parsed;
    return 1;
}

static int v2_parse_decimal(const char *text, unsigned scale, int64_t *value) {
    const char *cursor = text;
    int negative = 0;
    uint64_t whole = 0u;
    uint64_t fraction = 0u;
    unsigned digits = 0u;
    uint64_t multiplier = 1u;
    unsigned i;
    if (scale > 6u || *cursor == '\0') return 0;
    if (*cursor == '-') { negative = 1; ++cursor; }
    else if (*cursor == '+') ++cursor;
    if (!isdigit((unsigned char)*cursor)) return 0;
    while (isdigit((unsigned char)*cursor)) {
        unsigned digit = (unsigned)(*cursor - '0');
        if (whole > (uint64_t)INT64_MAX / 10u) return 0;
        whole = whole * 10u + digit;
        ++cursor;
    }
    if (*cursor == '.') {
        ++cursor;
        while (isdigit((unsigned char)*cursor)) {
            if (digits >= scale) return 0;
            fraction = fraction * 10u + (unsigned)(*cursor - '0');
            ++digits;
            ++cursor;
        }
        if (digits == 0u) return 0;
    }
    if (*cursor != '\0') return 0;
    for (i = 0u; i < scale; ++i) multiplier *= 10u;
    while (digits < scale) { fraction *= 10u; ++digits; }
    if (whole > (uint64_t)INT64_MAX / multiplier) return 0;
    {
        uint64_t magnitude = whole * multiplier + fraction;
        if (magnitude > (uint64_t)INT64_MAX + (negative != 0 ? 1u : 0u)) return 0;
        if (negative != 0) {
            *value = magnitude == (uint64_t)INT64_MAX + 1u
                ? INT64_MIN : -(int64_t)magnitude;
        } else {
            *value = (int64_t)magnitude;
        }
    }
    return 1;
}

static int v2_type_from_name(const char *name, V2Type *type) {
    if (strcmp(name, "ID") == 0) *type = V2_ID;
    else if (strcmp(name, "TEXT") == 0 || strcmp(name, "STRING") == 0) *type = V2_TEXT;
    else if (strcmp(name, "WHOLE") == 0 || strcmp(name, "INT") == 0 || strcmp(name, "INTEGER") == 0) *type = V2_WHOLE;
    else if (strcmp(name, "FRACTION") == 0 || strcmp(name, "DECIMAL") == 0) *type = V2_DECIMAL;
    else if (strcmp(name, "FLAG") == 0 || strcmp(name, "BOOL") == 0 || strcmp(name, "BOOLEAN") == 0) *type = V2_FLAG;
    else if (strcmp(name, "MONEY") == 0) *type = V2_MONEY;
    else if (strcmp(name, "QUANTITY") == 0) *type = V2_QUANTITY;
    else if (strcmp(name, "DATE") == 0 || strcmp(name, "DAY") == 0) *type = V2_DATE;
    else if (strcmp(name, "TIME") == 0 || strcmp(name, "CLOCK") == 0) *type = V2_TIME;
    else if (strcmp(name, "MOMENT") == 0 || strcmp(name, "TIMESTAMP") == 0) *type = V2_MOMENT;
    else if (strcmp(name, "INTERVAL") == 0 || strcmp(name, "SPAN") == 0) *type = V2_INTERVAL;
    else if (strcmp(name, "UUID") == 0 || strcmp(name, "GUID") == 0) *type = V2_UUID;
    else if (strcmp(name, "JSON") == 0) *type = V2_JSON;
    else if (strcmp(name, "XML") == 0) *type = V2_XML;
    else if (strcmp(name, "BYTES") == 0 || strcmp(name, "BINARY") == 0) *type = V2_BYTES;
    else if (strcmp(name, "ENUM") == 0 || strcmp(name, "CHOICE") == 0) *type = V2_ENUM;
    else return 0;
    return 1;
}

static int v2_parse_operator(const char *text, V2Operator *op) {
    if (strcmp(text, "==") == 0) *op = V2_EQ;
    else if (strcmp(text, "!=") == 0) *op = V2_NE;
    else if (strcmp(text, ">") == 0) *op = V2_GT;
    else if (strcmp(text, ">=") == 0) *op = V2_GE;
    else if (strcmp(text, "<") == 0) *op = V2_LT;
    else if (strcmp(text, "<=") == 0) *op = V2_LE;
    else return 0;
    return 1;
}

static int v2_validate_date(const char *text) {
    size_t i;
    if (strlen(text) != 10u || text[4] != '-' || text[7] != '-') return 0;
    for (i = 0u; i < 10u; ++i) {
        if (i != 4u && i != 7u && !isdigit((unsigned char)text[i])) return 0;
    }
    return 1;
}

static int v2_validate_time(const char *text) {
    size_t i;
    size_t length = strlen(text);
    if ((length != 5u && length != 8u) || text[2] != ':' ||
        (length == 8u && text[5] != ':')) return 0;
    for (i = 0u; i < length; ++i) {
        if (i != 2u && (length != 8u || i != 5u) &&
            !isdigit((unsigned char)text[i])) return 0;
    }
    return 1;
}

static int v2_validate_uuid(const char *text) {
    size_t i;
    if (strlen(text) != 36u) return 0;
    for (i = 0u; i < 36u; ++i) {
        if (i == 8u || i == 13u || i == 18u || i == 23u) {
            if (text[i] != '-') return 0;
        } else if (!isxdigit((unsigned char)text[i])) return 0;
    }
    return 1;
}

static int v2_parse_value(const V2Tokens *tokens, size_t index,
                          const V2Field *field, V2Value *value,
                          size_t *next, size_t line, YnifedDbError *error) {
    const V2Token *token;
    int64_t number;
    if (index >= tokens->count) {
        v2_error(error, YNIFED_DB_PARSE, line, 1u, "missing value");
        return 0;
    }
    token = &tokens->items[index];
    (void)memset(value, 0, sizeof(*value));
    value->type = field->type;
    *next = index + 1u;
    if (field->type == V2_ID || field->type == V2_TEXT ||
        field->type == V2_DATE || field->type == V2_TIME ||
        field->type == V2_MOMENT || field->type == V2_INTERVAL ||
        field->type == V2_UUID || field->type == V2_JSON ||
        field->type == V2_XML || field->type == V2_BYTES ||
        field->type == V2_ENUM) {
        if (token->quoted == 0 || !v2_copy(value->text, sizeof(value->text), token->text)) {
            v2_error(error, YNIFED_DB_TYPE, line, 1u, "textual and structured values must be quoted");
            return 0;
        }
        if (field->type == V2_DATE && !v2_validate_date(value->text)) {
            v2_error(error, YNIFED_DB_TYPE, line, 1u, "DATE must use YYYY-MM-DD");
            return 0;
        }
        if (field->type == V2_TIME && !v2_validate_time(value->text)) {
            v2_error(error, YNIFED_DB_TYPE, line, 1u, "TIME must use HH:MM or HH:MM:SS");
            return 0;
        }
        if (field->type == V2_MOMENT &&
            (strlen(value->text) < 20u || value->text[10] != 'T' ||
             (value->text[strlen(value->text) - 1u] != 'Z' &&
              strchr(value->text + 11u, '+') == NULL &&
              strchr(value->text + 11u, '-') == NULL))) {
            v2_error(error, YNIFED_DB_TYPE, line, 1u, "MOMENT must be an RFC3339 timestamp with an explicit zone");
            return 0;
        }
        if (field->type == V2_UUID && !v2_validate_uuid(value->text)) {
            v2_error(error, YNIFED_DB_TYPE, line, 1u, "UUID/GUID must use the canonical 36-character form");
            return 0;
        }
        if (field->type == V2_JSON &&
            !((value->text[0] == '{' && value->text[strlen(value->text) - 1u] == '}') ||
              (value->text[0] == '[' && value->text[strlen(value->text) - 1u] == ']'))) {
            v2_error(error, YNIFED_DB_TYPE, line, 1u, "JSON literal must be a quoted object or array document");
            return 0;
        }
        if (field->type == V2_XML &&
            (value->text[0] != '<' || strchr(value->text, '>') == NULL)) {
            v2_error(error, YNIFED_DB_TYPE, line, 1u, "XML literal must contain an element");
            return 0;
        }
        if (field->type == V2_ENUM) {
            size_t choice;
            for (choice = 0u; choice < field->choice_count; ++choice) {
                if (strcmp(value->text, field->choices[choice]) == 0) break;
            }
            if (choice == field->choice_count) {
                v2_error(error, YNIFED_DB_TYPE, line, 1u, "value is not a declared ENUM choice");
                return 0;
            }
        }
        return 1;
    }
    if (field->type == V2_FLAG) {
        if (token->quoted != 0 ||
            (strcmp(token->text, "true") != 0 && strcmp(token->text, "false") != 0)) {
            v2_error(error, YNIFED_DB_TYPE, line, 1u, "FLAG values must be true or false");
            return 0;
        }
        value->boolean = strcmp(token->text, "true") == 0;
        return 1;
    }
    if (token->quoted != 0 ||
        !(field->type == V2_DECIMAL || field->type == V2_MONEY
            ? v2_parse_decimal(token->text, field->scale, &number)
            : v2_parse_integer(token->text, &number))) {
        v2_error(error, YNIFED_DB_TYPE, line, 1u,
                 "numeric value is invalid or exceeds the declared precision");
        return 0;
    }
    value->number = number;
    if (field->type == V2_MONEY || field->type == V2_QUANTITY) {
        if (*next >= tokens->count || tokens->items[*next].quoted != 0 ||
            strcmp(tokens->items[*next].text, field->unit) != 0) {
            v2_error(error, YNIFED_DB_TYPE, line, 1u,
                     "currency/unit mismatch; matching unit must be explicit");
            return 0;
        }
        ++(*next);
    }
    return 1;
}

static int v2_compare_values(const V2Value *left, const V2Value *right) {
    if (left->type == V2_FLAG) return (left->boolean > right->boolean) - (left->boolean < right->boolean);
    if (left->type == V2_ID || left->type == V2_TEXT || left->type == V2_DATE ||
        left->type == V2_TIME || left->type == V2_MOMENT || left->type == V2_INTERVAL ||
        left->type == V2_UUID || left->type == V2_JSON || left->type == V2_XML ||
        left->type == V2_BYTES || left->type == V2_ENUM) return strcmp(left->text, right->text);
    return (left->number > right->number) - (left->number < right->number);
}

static int v2_compare_predicate(const V2Predicate *predicate, const V2Value *actual) {
    int cmp = v2_compare_values(actual, &predicate->value);
    switch (predicate->op) {
        case V2_EQ: return cmp == 0;
        case V2_NE: return cmp != 0;
        case V2_GT: return cmp > 0;
        case V2_GE: return cmp >= 0;
        case V2_LT: return cmp < 0;
        case V2_LE: return cmp <= 0;
        default: return 0;
    }
}

static int v2_parse_predicate(const V2Tokens *tokens, size_t *index,
                              V2Entity *entity, V2Predicate *predicate,
                              size_t line, YnifedDbError *error) {
    size_t field_index;
    V2Operator op;
    size_t next;
    if (*index + 1u >= tokens->count) return 0;
    field_index = v2_find_field(entity, tokens->items[*index].text);
    if (field_index == SIZE_MAX ||
        !v2_parse_operator(tokens->items[*index + 1u].text, &op)) {
        v2_error(error, YNIFED_DB_TYPE, line, 1u, "predicate field or operator is invalid");
        return 0;
    }
    if ((entity->fields[field_index].type == V2_TEXT ||
         entity->fields[field_index].type == V2_ID ||
         entity->fields[field_index].type == V2_FLAG ||
         entity->fields[field_index].type == V2_ENUM ||
         entity->fields[field_index].type == V2_UUID) &&
        op != V2_EQ && op != V2_NE) {
        v2_error(error, YNIFED_DB_TYPE, line, 1u, "this field type supports only equality predicates");
        return 0;
    }
    if (!v2_parse_value(tokens, *index + 2u, &entity->fields[field_index],
                        &predicate->value, &next, line, error)) return 0;
    predicate->field_index = field_index;
    predicate->op = op;
    *index = next;
    return 1;
}

static int v2_parse_entity(V2Program *program, const V2Tokens *tokens,
                           size_t line, YnifedDbError *error) {
    V2Entity *entity;
    if (tokens->count != 2u || tokens->items[1].quoted != 0 ||
        tokens->items[1].text[0] == '\0' || strlen(tokens->items[1].text) >= YNIFED_DB_NAME_CAP) {
        v2_error(error, YNIFED_DB_PARSE, line, 1u, "expected: WEAVE entity_name");
        return 0;
    }
    if (v2_find_entity(program, tokens->items[1].text) != SIZE_MAX ||
        program->entity_count >= YNIFED_DB_MAX_ENTITIES) {
        v2_contract_error(error, line, "unique_entity", "duplicate entity or entity capacity exceeded");
        return 0;
    }
    entity = &program->entities[program->entity_count];
    (void)memset(entity, 0, sizeof(*entity));
    if (!v2_copy(entity->name, sizeof(entity->name), tokens->items[1].text)) {
        v2_error(error, YNIFED_DB_LIMIT, line, 1u, "entity name exceeds its bound");
        return 0;
    }
    ++program->entity_count;
    return 1;
}

static int v2_parse_field(V2Program *program, const V2Tokens *tokens,
                          size_t line, YnifedDbError *error) {
    char owner[YNIFED_DB_NAME_CAP], member[YNIFED_DB_NAME_CAP];
    size_t next, entity_index, i;
    V2Type type;
    V2Entity *entity;
    V2Field *field;
    if (!v2_split_qualified(tokens, 1u, owner, sizeof(owner), member, sizeof(member), &next) ||
        next >= tokens->count || tokens->items[next].quoted != 0 ||
        !v2_type_from_name(tokens->items[next].text, &type)) {
        v2_error(error, YNIFED_DB_PARSE, line, 1u,
                 "expected: FACET Entity.field TYPE [unit] [REQUIRED|NULLABLE|SOLO|ROOT|SCALE n|CHOICES ...]");
        return 0;
    }
    entity_index = v2_find_entity(program, owner);
    if (entity_index == SIZE_MAX) {
        v2_error(error, YNIFED_DB_TYPE, line, 1u, "FACET owner must be declared first");
        return 0;
    }
    entity = &program->entities[entity_index];
    if (v2_find_field(entity, member) != SIZE_MAX || entity->field_count >= YNIFED_DB_MAX_FIELDS) {
        v2_contract_error(error, line, "unique_facet", "duplicate field or field capacity exceeded");
        return 0;
    }
    field = &entity->fields[entity->field_count];
    (void)memset(field, 0, sizeof(*field));
    if (!v2_copy(field->name, sizeof(field->name), member)) return 0;
    field->type = type;
    field->required = 1;
    field->scale = (type == V2_MONEY) ? 2u : 0u;
    ++next;

    if (type == V2_MONEY || type == V2_QUANTITY) {
        if (next >= tokens->count || tokens->items[next].quoted != 0 ||
            !v2_copy(field->unit, sizeof(field->unit), tokens->items[next].text)) {
            v2_error(error, YNIFED_DB_PARSE, line, 1u, "MONEY and QUANTITY require a currency/unit");
            return 0;
        }
        ++next;
    }

    while (next < tokens->count) {
        if (v2_token_is(tokens, next, "REQUIRED")) {
            field->required = 1;
        } else if (v2_token_is(tokens, next, "NULLABLE")) {
            field->nullable = 1;
            field->required = 0;
        } else if (v2_token_is(tokens, next, "SOLO")) {
            field->unique = 1;
        } else if (v2_token_is(tokens, next, "ROOT")) {
            field->primary = 1;
            field->unique = 1;
        } else if (v2_token_is(tokens, next, "SCALE")) {
            int64_t scale;
            if (next + 1u >= tokens->count ||
                !v2_parse_integer(tokens->items[next + 1u].text, &scale) ||
                scale < 0 || scale > 6) {
                v2_error(error, YNIFED_DB_TYPE, line, 1u, "SCALE must be an integer from 0 to 6");
                return 0;
            }
            field->scale = (unsigned)scale;
            ++next;
        } else if (v2_token_is(tokens, next, "CHOICES")) {
            ++next;
            while (next < tokens->count &&
                   !v2_token_is(tokens, next, "REQUIRED") &&
                   !v2_token_is(tokens, next, "NULLABLE") &&
                   !v2_token_is(tokens, next, "SOLO") &&
                   !v2_token_is(tokens, next, "ROOT")) {
                size_t choice_index;
                if (field->choice_count >= V2_MAX_CHOICES) {
                    v2_error(error, YNIFED_DB_LIMIT, line, 1u, "ENUM choice capacity exceeded");
                    return 0;
                }
                for (choice_index = 0u; choice_index < field->choice_count; ++choice_index) {
                    if (strcmp(field->choices[choice_index], tokens->items[next].text) == 0) {
                        v2_contract_error(error, line, "unique_enum_choice", "ENUM choices must be unique");
                        return 0;
                    }
                }
                if (!v2_copy(field->choices[field->choice_count],
                             sizeof(field->choices[0]), tokens->items[next].text)) {
                    v2_error(error, YNIFED_DB_LIMIT, line, 1u, "ENUM choice exceeds its bound");
                    return 0;
                }
                ++field->choice_count;
                ++next;
            }
            if (field->type != V2_ENUM || field->choice_count == 0u) {
                v2_error(error, YNIFED_DB_TYPE, line, 1u, "CHOICES is only valid for ENUM and cannot be empty");
                return 0;
            }
            continue;
        } else {
            v2_error(error, YNIFED_DB_PARSE, line, 1u, "unknown FACET modifier");
            return 0;
        }
        ++next;
    }
    if (type == V2_ENUM && field->choice_count == 0u) {
        v2_error(error, YNIFED_DB_TYPE, line, 1u, "ENUM requires CHOICES");
        return 0;
    }
    for (i = 0u; i < entity->field_count; ++i) {
        if (field->primary && entity->fields[i].primary) {
            v2_contract_error(error, line, "single_root", "entity may declare only one ROOT facet");
            return 0;
        }
    }
    ++entity->field_count;
    return 1;
}

static int v2_parse_key(V2Program *program, const V2Tokens *tokens,
                        size_t line, YnifedDbError *error) {
    char owner[YNIFED_DB_NAME_CAP], name[YNIFED_DB_NAME_CAP];
    size_t next, entity_index, field_index;
    V2Entity *entity;
    V2Key *key;
    V2KeyKind kind;
    if (!v2_split_qualified(tokens, 1u, owner, sizeof(owner), name, sizeof(name), &next) ||
        next >= tokens->count) {
        v2_error(error, YNIFED_DB_PARSE, line, 1u, "expected: SEAL Entity.key PRIMARY|UNIQUE|COMPOSITE ...");
        return 0;
    }
    entity_index = v2_find_entity(program, owner);
    if (entity_index == SIZE_MAX) {
        v2_error(error, YNIFED_DB_TYPE, line, 1u, "SEAL owner is not declared");
        return 0;
    }
    entity = &program->entities[entity_index];
    if (entity->key_count >= V2_MAX_KEYS ||
        !v2_copy((char[V2_TOKEN_CAP]){0}, V2_TOKEN_CAP, name)) {
        v2_error(error, YNIFED_DB_LIMIT, line, 1u, "key capacity exceeded");
        return 0;
    }
    if (v2_token_is(tokens, next, "PRIMARY")) kind = V2_KEY_PRIMARY;
    else if (v2_token_is(tokens, next, "FOREIGN")) kind = V2_KEY_FOREIGN;
    else if (v2_token_is(tokens, next, "UNIQUE")) kind = V2_KEY_UNIQUE;
    else if (v2_token_is(tokens, next, "COMPOSITE")) kind = V2_KEY_COMPOSITE;
    else if (v2_token_is(tokens, next, "SURROGATE")) kind = V2_KEY_SURROGATE;
    else if (v2_token_is(tokens, next, "NATURAL")) kind = V2_KEY_NATURAL;
    else if (v2_token_is(tokens, next, "CANDIDATE")) kind = V2_KEY_CANDIDATE;
    else if (v2_token_is(tokens, next, "SUPER")) kind = V2_KEY_SUPER;
    else {
        v2_error(error, YNIFED_DB_PARSE, line, 1u, "unknown key kind");
        return 0;
    }
    ++next;
    for (field_index = 0u; field_index < entity->key_count; ++field_index) {
        if (strcmp(entity->keys[field_index].name, name) == 0) {
            v2_contract_error(error, line, "unique_seal_name", "duplicate SEAL name");
            return 0;
        }
    }
    key = &entity->keys[entity->key_count];
    (void)memset(key, 0, sizeof(*key));
    key->kind = kind;
    if (!v2_copy(key->name, sizeof(key->name), name)) return 0;

    if (kind == V2_KEY_FOREIGN) {
        char target_owner[YNIFED_DB_NAME_CAP], target_field[YNIFED_DB_NAME_CAP];
        if (next + 3u >= tokens->count) {
            v2_error(error, YNIFED_DB_PARSE, line, 1u, "FOREIGN key expects field -> Target.field");
            return 0;
        }
        field_index = v2_find_field(entity, tokens->items[next].text);
        if (field_index == SIZE_MAX || !v2_token_is(tokens, next + 1u, "->") ||
            !v2_split_qualified(tokens, next + 2u, target_owner, sizeof(target_owner),
                                target_field, sizeof(target_field), &next)) {
            v2_error(error, YNIFED_DB_PARSE, line, 1u, "invalid FOREIGN key reference");
            return 0;
        }
        key->fields[0] = field_index;
        key->field_count = 1u;
        key->target_entity = v2_find_entity(program, target_owner);
        if (key->target_entity == SIZE_MAX) {
            v2_error(error, YNIFED_DB_TYPE, line, 1u, "FOREIGN target entity must be declared first");
            return 0;
        }
        key->target_field = v2_find_field(&program->entities[key->target_entity], target_field);
        if (key->target_field == SIZE_MAX) {
            v2_error(error, YNIFED_DB_TYPE, line, 1u, "FOREIGN target field is not declared");
            return 0;
        }
        key->has_target = 1;
        if (next < tokens->count) {
            if (next + 1u >= tokens->count || !v2_token_is(tokens, next, "ON_DELETE") ||
                !(v2_token_is(tokens, next + 1u, "CASCADE") ||
                  v2_token_is(tokens, next + 1u, "DENY") ||
                  v2_token_is(tokens, next + 1u, "NULLIFY"))) {
                v2_error(error, YNIFED_DB_PARSE, line, 1u, "ON_DELETE must be CASCADE, DENY or NULLIFY");
                return 0;
            }
            next += 2u;
        }
        if (next != tokens->count) {
            v2_error(error, YNIFED_DB_PARSE, line, 1u, "unexpected token after FOREIGN key");
            return 0;
        }
    } else {
        while (next < tokens->count) {
            field_index = v2_find_field(entity, tokens->items[next].text);
            if (field_index == SIZE_MAX || key->field_count >= 4u) {
                v2_error(error, YNIFED_DB_TYPE, line, 1u, "key fields must exist and be limited to four");
                return 0;
            }
            key->fields[key->field_count++] = field_index;
            ++next;
        }
        if (key->field_count == 0u ||
            ((kind == V2_KEY_PRIMARY || kind == V2_KEY_SURROGATE) && key->field_count != 1u)) {
            v2_error(error, YNIFED_DB_TYPE, line, 1u, "key field count is invalid");
            return 0;
        }
        if (kind == V2_KEY_PRIMARY) {
            size_t i;
            for (i = 0u; i < entity->key_count; ++i) {
                if (entity->keys[i].kind == V2_KEY_PRIMARY) {
                    v2_contract_error(error, line, "single_primary_key", "entity already has a PRIMARY key");
                    return 0;
                }
            }
        }
    }
    ++entity->key_count;
    return 1;
}

static int v2_parse_index(V2Program *program, const V2Tokens *tokens,
                          size_t line, YnifedDbError *error) {
    char owner[YNIFED_DB_NAME_CAP], name[YNIFED_DB_NAME_CAP];
    size_t next, entity_index, field_index;
    V2Entity *entity;
    V2Index *index;
    if (!v2_split_qualified(tokens, 1u, owner, sizeof(owner), name, sizeof(name), &next) ||
        next >= tokens->count || !v2_token_is(tokens, next, "ON")) {
        v2_error(error, YNIFED_DB_PARSE, line, 1u, "expected: BEACON Entity.name ON field [field] [UNIQUE] [BTREE|HASH|FULLTEXT]");
        return 0;
    }
    entity_index = v2_find_entity(program, owner);
    if (entity_index == SIZE_MAX) {
        v2_error(error, YNIFED_DB_TYPE, line, 1u, "BEACON owner is not declared");
        return 0;
    }
    entity = &program->entities[entity_index];
    if (entity->index_count >= V2_MAX_INDEXES) {
        v2_error(error, YNIFED_DB_LIMIT, line, 1u, "index capacity exceeded");
        return 0;
    }
    index = &entity->indexes[entity->index_count];
    (void)memset(index, 0, sizeof(*index));
    if (!v2_copy(index->name, sizeof(index->name), name)) return 0;
    (void)v2_copy(index->method, sizeof(index->method), "BTREE");
    next++;
    while (next < tokens->count) {
        if (v2_token_is(tokens, next, "UNIQUE")) {
            index->unique = 1;
        } else if (v2_token_is(tokens, next, "BTREE") ||
                   v2_token_is(tokens, next, "HASH") ||
                   v2_token_is(tokens, next, "FULLTEXT")) {
            (void)v2_copy(index->method, sizeof(index->method), tokens->items[next].text);
        } else {
            field_index = v2_find_field(entity, tokens->items[next].text);
            if (field_index == SIZE_MAX || index->field_count >= 4u) {
                v2_error(error, YNIFED_DB_TYPE, line, 1u, "index field is unknown or index has more than four fields");
                return 0;
            }
            index->fields[index->field_count++] = field_index;
        }
        ++next;
    }
    if (index->field_count == 0u) {
        v2_error(error, YNIFED_DB_TYPE, line, 1u, "BEACON requires at least one field");
        return 0;
    }
    ++entity->index_count;
    return 1;
}

static int v2_parse_relation(V2Program *program, const V2Tokens *tokens,
                             size_t line, YnifedDbError *error) {
    char owner[YNIFED_DB_NAME_CAP], name[YNIFED_DB_NAME_CAP];
    size_t next, entity_index, target_entity, from_field, to_field;
    V2Entity *entity;
    V2Relation *relation;
    int cardinality;
    int delete_rule = 1;
    if (!v2_split_qualified(tokens, 1u, owner, sizeof(owner), name, sizeof(name), &next) ||
        next + 5u >= tokens->count) {
        v2_error(error, YNIFED_DB_PARSE, line, 1u, "expected: BOND Entity.name CARDINALITY Target VIA from -> to");
        return 0;
    }
    entity_index = v2_find_entity(program, owner);
    if (entity_index == SIZE_MAX) return 0;
    entity = &program->entities[entity_index];
    if (entity->relation_count >= V2_MAX_RELATIONS) {
        v2_error(error, YNIFED_DB_LIMIT, line, 1u, "relation capacity exceeded");
        return 0;
    }
    if (v2_token_is(tokens, next, "ONE_TO_ONE")) cardinality = 1;
    else if (v2_token_is(tokens, next, "ONE_TO_MANY")) cardinality = 2;
    else if (v2_token_is(tokens, next, "MANY_TO_ONE")) cardinality = 3;
    else if (v2_token_is(tokens, next, "MANY_TO_MANY")) cardinality = 4;
    else {
        v2_error(error, YNIFED_DB_TYPE, line, 1u, "unknown relation cardinality");
        return 0;
    }
    ++next;
    target_entity = v2_find_entity(program, tokens->items[next].text);
    if (target_entity == SIZE_MAX || !v2_token_is(tokens, next + 1u, "VIA")) {
        v2_error(error, YNIFED_DB_TYPE, line, 1u, "BOND target must be declared before the relation");
        return 0;
    }
    from_field = v2_find_field(entity, tokens->items[next + 2u].text);
    if (!v2_token_is(tokens, next + 3u, "->")) return 0;
    to_field = v2_find_field(&program->entities[target_entity], tokens->items[next + 4u].text);
    if (from_field == SIZE_MAX || to_field == SIZE_MAX) {
        v2_error(error, YNIFED_DB_TYPE, line, 1u, "BOND endpoint field is unknown");
        return 0;
    }
    next += 5u;
    if (next < tokens->count) {
        if (next + 1u >= tokens->count || !v2_token_is(tokens, next, "ON_DELETE")) return 0;
        if (v2_token_is(tokens, next + 1u, "CASCADE")) delete_rule = 0;
        else if (v2_token_is(tokens, next + 1u, "DENY")) delete_rule = 1;
        else if (v2_token_is(tokens, next + 1u, "NULLIFY")) delete_rule = 2;
        else return 0;
        next += 2u;
    }
    if (next != tokens->count) return 0;
    {
        size_t relation_index;
        for (relation_index = 0u; relation_index < entity->relation_count; ++relation_index) {
            if (strcmp(entity->relations[relation_index].name, name) == 0) {
                v2_contract_error(error, line, "unique_bond_name", "duplicate BOND name");
                return 0;
            }
        }
    }
    relation = &entity->relations[entity->relation_count];
    (void)memset(relation, 0, sizeof(*relation));
    if (!v2_copy(relation->name, sizeof(relation->name), name) ||
        !v2_copy(relation->target_name, sizeof(relation->target_name),
                 program->entities[target_entity].name)) return 0;
    relation->target_entity = target_entity;
    relation->from_field = from_field;
    relation->to_field = to_field;
    relation->cardinality = cardinality;
    relation->delete_rule = delete_rule;
    ++entity->relation_count;
    return 1;
}

static int v2_parse_invariant(V2Program *program, const V2Tokens *tokens,
                              size_t line, YnifedDbError *error) {
    char owner[YNIFED_DB_NAME_CAP], name[YNIFED_DB_NAME_CAP];
    size_t next, entity_index;
    V2Entity *entity;
    V2Predicate predicate;
    if (!v2_split_qualified(tokens, 1u, owner, sizeof(owner), name, sizeof(name), &next)) {
        v2_error(error, YNIFED_DB_PARSE, line, 1u, "expected: VOW Entity.name field operator literal");
        return 0;
    }
    entity_index = v2_find_entity(program, owner);
    if (entity_index == SIZE_MAX) return 0;
    entity = &program->entities[entity_index];
    if (entity->invariant_count >= YNIFED_DB_MAX_INVARIANTS ||
        !v2_copy(entity->invariant_names[entity->invariant_count],
                 sizeof(entity->invariant_names[0]), name)) {
        v2_error(error, YNIFED_DB_LIMIT, line, 1u, "VOW capacity exceeded");
        return 0;
    }
    if (!v2_parse_predicate(tokens, &next, entity, &predicate, line, error) ||
        next != tokens->count) return 0;
    entity->invariants[entity->invariant_count++] = predicate;
    return 1;
}

static int v2_parse_record(V2Program *program, const V2Tokens *tokens,
                           size_t line, YnifedDbError *error) {
    V2Record record;
    size_t entity_index, index = 2u, i;
    V2Entity *entity;
    if (tokens->count < 4u || tokens->items[1].quoted != 0 ||
        (entity_index = v2_find_entity(program, tokens->items[1].text)) == SIZE_MAX) {
        v2_error(error, YNIFED_DB_PARSE, line, 1u, "expected: GRAIN Entity field = value ...");
        return 0;
    }
    if (program->record_count >= YNIFED_DB_MAX_ROWS) {
        v2_error(error, YNIFED_DB_LIMIT, line, 1u, "GRAIN row capacity exceeded");
        return 0;
    }
    entity = &program->entities[entity_index];
    (void)memset(&record, 0, sizeof(record));
    record.source_line = line;
    record.entity_index = entity_index;
    while (index < tokens->count) {
        size_t field_index, next;
        if (index + 1u >= tokens->count || !v2_token_is(tokens, index + 1u, "=")) {
            v2_error(error, YNIFED_DB_PARSE, line, 1u, "GRAIN fields use: name = value");
            return 0;
        }
        field_index = v2_find_field(entity, tokens->items[index].text);
        if (field_index == SIZE_MAX || record.present[field_index] != 0u) {
            v2_contract_error(error, line, "known_unique_facet", "unknown or repeated GRAIN field");
            return 0;
        }
        if (!v2_parse_value(tokens, index + 2u, &entity->fields[field_index],
                            &record.values[field_index], &next, line, error)) return 0;
        record.present[field_index] = 1u;
        index = next;
    }
    for (i = 0u; i < entity->field_count; ++i) {
        if (entity->fields[i].required && record.present[i] == 0u) {
            v2_contract_error(error, line, "complete_grain", "GRAIN omits a required facet");
            return 0;
        }
        if (record.present[i] == 0u && !entity->fields[i].nullable) {
            v2_contract_error(error, line, "not_null", "missing facet is not nullable");
            return 0;
        }
        if (record.present[i] != 0u && entity->fields[i].primary &&
            (entity->fields[i].type == V2_TEXT || entity->fields[i].type == V2_ID) &&
            record.values[i].text[0] == '\0') {
            v2_contract_error(error, line, "primary_not_empty", "ROOT facet cannot be empty");
            return 0;
        }
    }
    for (i = 0u; i < entity->invariant_count; ++i) {
        const V2Predicate *predicate = &entity->invariants[i];
        if (record.present[predicate->field_index] == 0u ||
            !v2_compare_predicate(predicate, &record.values[predicate->field_index])) {
            v2_contract_error(error, line, entity->invariant_names[i],
                              "GRAIN rejected because a VOW contract is false");
            return 0;
        }
    }
    program->records[program->record_count++] = record;
    return 1;
}

static int v2_parse_query(V2Program *program, const V2Tokens *tokens,
                          size_t line, YnifedDbError *error) {
    V2Query query;
    V2Entity *entity;
    size_t index = 2u, entity_index, i;
    if (tokens->count < 2u || tokens->items[1].quoted != 0 ||
        (entity_index = v2_find_entity(program, tokens->items[1].text)) == SIZE_MAX) {
        v2_error(error, YNIFED_DB_PARSE, line, 1u, "expected: SEEK Entity [WHERE ...] [ORDER BY ...] [LIMIT n] [PROJECT ...] [AGGREGATE ...]");
        return 0;
    }
    if (program->query_count >= YNIFED_DB_MAX_QUERIES) {
        v2_error(error, YNIFED_DB_LIMIT, line, 1u, "SEEK query capacity exceeded");
        return 0;
    }
    entity = &program->entities[entity_index];
    (void)memset(&query, 0, sizeof(query));
    query.entity_index = entity_index;
    query.order_field = SIZE_MAX;
    query.aggregate_field = SIZE_MAX;

    while (index < tokens->count) {
        if (v2_token_is(tokens, index, "WHERE")) {
            ++index;
            do {
                if (query.predicate_count >= YNIFED_DB_MAX_PREDICATES ||
                    !v2_parse_predicate(tokens, &index, entity,
                        &query.predicates[query.predicate_count], line, error)) return 0;
                ++query.predicate_count;
                if (v2_token_is(tokens, index, "AND")) ++index;
                else break;
            } while (index < tokens->count);
        } else if (v2_token_is(tokens, index, "ORDER")) {
            if (index + 3u >= tokens->count || !v2_token_is(tokens, index + 1u, "BY")) {
                v2_error(error, YNIFED_DB_PARSE, line, 1u, "ORDER requires BY field ASC|DESC");
                return 0;
            }
            query.order_field = v2_find_field(entity, tokens->items[index + 2u].text);
            if (query.order_field == SIZE_MAX) {
                v2_error(error, YNIFED_DB_TYPE, line, 1u, "ORDER field is unknown");
                return 0;
            }
            if (v2_token_is(tokens, index + 3u, "DESC")) query.descending = 1;
            else if (!v2_token_is(tokens, index + 3u, "ASC")) return 0;
            query.has_order = 1;
            index += 4u;
        } else if (v2_token_is(tokens, index, "LIMIT")) {
            int64_t count;
            if (index + 1u >= tokens->count ||
                !v2_parse_integer(tokens->items[index + 1u].text, &count) ||
                count < 1 || count > 4096) {
                v2_error(error, YNIFED_DB_LIMIT, line, 1u, "LIMIT must be from 1 to 4096");
                return 0;
            }
            query.limit = (size_t)count;
            query.has_limit = 1;
            index += 2u;
        } else if (v2_token_is(tokens, index, "PROJECT")) {
            ++index;
            while (index < tokens->count &&
                   !v2_token_is(tokens, index, "ORDER") &&
                   !v2_token_is(tokens, index, "LIMIT") &&
                   !v2_token_is(tokens, index, "AGGREGATE") &&
                   !v2_token_is(tokens, index, "EXPLAIN")) {
                size_t field_index = v2_find_field(entity, tokens->items[index].text);
                if (field_index == SIZE_MAX || query.projection_count >= YNIFED_DB_MAX_FIELDS) {
                    v2_error(error, YNIFED_DB_TYPE, line, 1u, "PROJECT field is unknown or projection is too wide");
                    return 0;
                }
                for (i = 0u; i < query.projection_count; ++i) {
                    if (query.projection[i] == field_index) {
                        v2_contract_error(error, line, "unique_projection", "PROJECT repeats a facet");
                        return 0;
                    }
                }
                query.projection[query.projection_count++] = field_index;
                ++index;
            }
            if (query.projection_count == 0u) {
                v2_error(error, YNIFED_DB_PARSE, line, 1u, "PROJECT requires at least one field");
                return 0;
            }
        } else if (v2_token_is(tokens, index, "AGGREGATE")) {
            if (index + 1u >= tokens->count) return 0;
            if (v2_token_is(tokens, index + 1u, "COUNT")) query.aggregate = V2_AGG_COUNT;
            else if (v2_token_is(tokens, index + 1u, "SUM")) query.aggregate = V2_AGG_SUM;
            else if (v2_token_is(tokens, index + 1u, "MEAN")) query.aggregate = V2_AGG_MEAN;
            else if (v2_token_is(tokens, index + 1u, "MIN")) query.aggregate = V2_AGG_MIN;
            else if (v2_token_is(tokens, index + 1u, "MAX")) query.aggregate = V2_AGG_MAX;
            else return 0;
            index += 2u;
            if (query.aggregate != V2_AGG_COUNT) {
                V2Type aggregate_type;
                if (index >= tokens->count) return 0;
                query.aggregate_field = v2_find_field(entity, tokens->items[index].text);
                if (query.aggregate_field == SIZE_MAX) return 0;
                aggregate_type = entity->fields[query.aggregate_field].type;
                if (!(aggregate_type == V2_WHOLE || aggregate_type == V2_DECIMAL ||
                      aggregate_type == V2_MONEY || aggregate_type == V2_QUANTITY)) {
                    v2_error(error, YNIFED_DB_TYPE, line, 1u, "AGGREGATE requires a numeric facet");
                    return 0;
                }
                query.has_aggregate_field = 1;
                ++index;
            }
        } else if (v2_token_is(tokens, index, "EXPLAIN")) {
            query.explain = 1;
            ++index;
        } else {
            v2_error(error, YNIFED_DB_PARSE, line, 1u, "unknown SEEK clause");
            return 0;
        }
    }
    program->queries[program->query_count++] = query;
    return 1;
}

static int v2_parse_oath(V2Program *program, const V2Tokens *tokens,
                         size_t line, YnifedDbError *error) {
    V2Transaction transaction;
    size_t i;
    int64_t timeout;
    if (tokens->count != 8u || !v2_copy(transaction.name, sizeof(transaction.name), tokens->items[1].text) ||
        !v2_token_is(tokens, 2u, "ISOLATION") ||
        !v2_token_is(tokens, 4u, "ACID") ||
        !v2_token_is(tokens, 5u, "TIMEOUT")) {
        v2_error(error, YNIFED_DB_PARSE, line, 1u, "expected: OATH name ISOLATION level ACID TIMEOUT milliseconds");
        return 0;
    }
    if (!(v2_token_is(tokens, 3u, "READ_COMMITTED") ||
          v2_token_is(tokens, 3u, "REPEATABLE_READ") ||
          v2_token_is(tokens, 3u, "SNAPSHOT") ||
          v2_token_is(tokens, 3u, "SERIALIZABLE"))) {
        v2_error(error, YNIFED_DB_TYPE, line, 1u, "unknown isolation level");
        return 0;
    }
    if (!v2_parse_integer(tokens->items[6].text, &timeout) ||
        timeout < 1 || timeout > 600000 ||
        !v2_token_is(tokens, 7u, "MS")) {
        v2_error(error, YNIFED_DB_LIMIT, line, 1u, "transaction timeout syntax is TIMEOUT milliseconds MS (1..600000)");
        return 0;
    }
    if (program->transaction_count >= V2_MAX_TRANSACTIONS) return 0;
    for (i = 0u; i < program->transaction_count; ++i) {
        if (strcmp(program->transactions[i].name, transaction.name) == 0) {
            v2_contract_error(error, line, "unique_oath", "duplicate transaction contract");
            return 0;
        }
    }
    (void)v2_copy(transaction.isolation, sizeof(transaction.isolation), tokens->items[3].text);
    transaction.timeout_ms = (unsigned)timeout;
    transaction.has_acid = 1;
    program->transactions[program->transaction_count++] = transaction;
    return 1;
}

static int v2_parse_role(V2Program *program, const V2Tokens *tokens,
                         size_t line, YnifedDbError *error) {
    V2Role role;
    size_t i;
    if (tokens->count != 2u || program->role_count >= V2_MAX_ROLES) return 0;
    if (!v2_copy(role.name, sizeof(role.name), tokens->items[1].text)) return 0;
    (void)memset(role.grants, 0, sizeof(role.grants));
    (void)memset(role.denies, 0, sizeof(role.denies));
    (void)memset(role.masks, 0, sizeof(role.masks));
    role.grant_count = 0u;
    role.deny_count = 0u;
    role.mask_count = 0u;
    for (i = 0u; i < program->role_count; ++i) {
        if (strcmp(program->roles[i].name, role.name) == 0) {
            v2_contract_error(error, line, "unique_role", "duplicate ROLE name");
            return 0;
        }
    }
    program->roles[program->role_count++] = role;
    return 1;
}

static int v2_parse_access(V2Program *program, const V2Tokens *tokens,
                           size_t line, YnifedDbError *error, int deny, int mask) {
    size_t i, role_index = SIZE_MAX, entity_index;
    char field_ref[YNIFED_DB_NAME_CAP * 2u];
    if (mask) {
        if (tokens->count != 4u) return 0;
        for (i = 0u; i < program->role_count; ++i)
            if (strcmp(program->roles[i].name, tokens->items[1].text) == 0) role_index = i;
        entity_index = v2_find_entity(program, tokens->items[2].text);
        if (role_index == SIZE_MAX || entity_index == SIZE_MAX ||
            v2_find_field(&program->entities[entity_index], tokens->items[3].text) == SIZE_MAX) {
            v2_error(error, YNIFED_DB_TYPE, line, 1u, "MASK must reference an existing role and facet");
            return 0;
        }
        if (program->roles[role_index].mask_count >= 64u) return 0;
        (void)snprintf(field_ref, sizeof(field_ref), "%s.%s",
                       tokens->items[2].text, tokens->items[3].text);
        (void)snprintf(program->roles[role_index].masks[program->roles[role_index].mask_count++],
                       sizeof(program->roles[role_index].masks[0]), "%s", field_ref);
        return 1;
    }
    if (tokens->count < 4u) return 0;
    for (i = 0u; i < program->role_count; ++i)
        if (strcmp(program->roles[i].name, tokens->items[1].text) == 0) role_index = i;
    if (role_index == SIZE_MAX ||
        !(v2_token_is(tokens, 2u, "READ") || v2_token_is(tokens, 2u, "INSERT") ||
          v2_token_is(tokens, 2u, "UPDATE") || v2_token_is(tokens, 2u, "DELETE") ||
          v2_token_is(tokens, 2u, "AUDIT") || v2_token_is(tokens, 2u, "MANAGE"))) {
        v2_error(error, YNIFED_DB_TYPE, line, 1u, "GRANT/DENY role or action is invalid");
        return 0;
    }
    entity_index = v2_find_entity(program, tokens->items[3].text);
    if (entity_index == SIZE_MAX) return 0;
    if (deny) {
        if (program->roles[role_index].deny_count >= 64u) return 0;
        (void)snprintf(program->roles[role_index].denies[program->roles[role_index].deny_count++],
                       sizeof(program->roles[role_index].denies[0]), "%s:%s",
                       tokens->items[2].text, tokens->items[3].text);
    } else {
        if (program->roles[role_index].grant_count >= 64u) return 0;
        (void)snprintf(program->roles[role_index].grants[program->roles[role_index].grant_count++],
                       sizeof(program->roles[role_index].grants[0]), "%s:%s",
                       tokens->items[2].text, tokens->items[3].text);
    }
    if (tokens->count > 4u) {
        for (i = 4u; i < tokens->count; ++i) {
            if (v2_find_field(&program->entities[entity_index], tokens->items[i].text) == SIZE_MAX) {
                v2_error(error, YNIFED_DB_TYPE, line, 1u, "access rule references an unknown facet");
                return 0;
            }
        }
    }
    return 1;
}

static int v2_validate_schema(V2Program *program, YnifedDbError *error) {
    size_t e, i, j;
    for (e = 0u; e < program->entity_count; ++e) {
        V2Entity *entity = &program->entities[e];
        for (i = 0u; i < entity->field_count; ++i) {
            if (entity->fields[i].primary && entity->fields[i].nullable) {
                v2_contract_error(error, 0u, "root_not_null", "ROOT facets cannot be NULLABLE");
                return 0;
            }
        }
        for (i = 0u; i < entity->key_count; ++i) {
            V2Key *key = &entity->keys[i];
            if (key->has_target) {
                V2Entity *target = &program->entities[key->target_entity];
                int target_is_unique = target->fields[key->target_field].unique ||
                    target->fields[key->target_field].primary;
                size_t target_key_index;
                for (target_key_index = 0u; target_key_index < target->key_count; ++target_key_index) {
                    V2Key *target_key = &target->keys[target_key_index];
                    if (target_key->kind != V2_KEY_FOREIGN &&
                        target_key->field_count == 1u &&
                        target_key->fields[0] == key->target_field) target_is_unique = 1;
                }
                if (!target_is_unique) {
                    v2_contract_error(error, 0u, "foreign_unique_target",
                                      "FOREIGN key must reference a unique target facet");
                    return 0;
                }
                if (entity->fields[key->fields[0]].type != target->fields[key->target_field].type) {
                    v2_contract_error(error, 0u, "foreign_type_match", "FOREIGN key field type differs from referenced field");
                    return 0;
                }
            }
        }
        for (i = 0u; i < entity->relation_count; ++i) {
            V2Relation *relation = &entity->relations[i];
            if (entity->fields[relation->from_field].type !=
                program->entities[relation->target_entity].fields[relation->to_field].type) {
                v2_contract_error(error, 0u, "bond_type_match", "BOND endpoint field types differ");
                return 0;
            }
        }
        for (i = 0u; i < entity->index_count; ++i) {
            for (j = i + 1u; j < entity->index_count; ++j) {
                if (strcmp(entity->indexes[i].name, entity->indexes[j].name) == 0) {
                    v2_contract_error(error, 0u, "unique_beacon", "duplicate BEACON name");
                    return 0;
                }
            }
        }
    }
    return 1;
}

static int v2_records_integrity(V2Program *program, YnifedDbError *error) {
    size_t e, i, j, k;
    for (e = 0u; e < program->entity_count; ++e) {
        V2Entity *entity = &program->entities[e];
        for (i = 0u; i < program->record_count; ++i) {
            V2Record *left = &program->records[i];
            if (left->entity_index != e) continue;
            for (j = i + 1u; j < program->record_count; ++j) {
                V2Record *right = &program->records[j];
                if (right->entity_index != e) continue;
                for (k = 0u; k < entity->field_count; ++k) {
                    if (entity->fields[k].unique && left->present[k] &&
                        right->present[k] &&
                        v2_compare_values(&left->values[k], &right->values[k]) == 0) {
                        v2_contract_error(error, right->source_line, "unique_facet",
                                          "SOLO/ROOT facet value must be unique");
                        return 0;
                    }
                }
                {
                    size_t key_index;
                    for (key_index = 0u; key_index < entity->key_count; ++key_index) {
                        V2Key *key = &entity->keys[key_index];
                        size_t field_index;
                        int equal = 1;
                        if (key->kind == V2_KEY_FOREIGN) continue;
                        for (field_index = 0u; field_index < key->field_count; ++field_index) {
                            size_t f = key->fields[field_index];
                            if (!left->present[f] || !right->present[f] ||
                                v2_compare_values(&left->values[f], &right->values[f]) != 0) {
                                equal = 0;
                                break;
                            }
                        }
                        if (equal) {
                            v2_contract_error(error, right->source_line, key->name,
                                              "key tuple must be unique");
                            return 0;
                        }
                    }
                }
            }
        }
    }

    for (i = 0u; i < program->record_count; ++i) {
        V2Record *record = &program->records[i];
        e = record->entity_index;
        for (j = 0u; j < program->entities[e].key_count; ++j) {
            V2Key *key = &program->entities[e].keys[j];
            if (key->kind != V2_KEY_FOREIGN && key->kind != V2_KEY_UNIQUE) {
                size_t f;
                for (f = 0u; f < key->field_count; ++f) {
                    if (!record->present[key->fields[f]]) {
                        v2_contract_error(error, record->source_line, key->name,
                                          "non-UNIQUE key fields must be present");
                        return 0;
                    }
                }
            }
            if (key->kind == V2_KEY_FOREIGN) {
                V2Entity *target = &program->entities[key->target_entity];
                int found = 0;
                if (!record->present[key->fields[0]] &&
                    program->entities[e].fields[key->fields[0]].nullable) continue;
                for (k = 0u; k < program->record_count; ++k) {
                    V2Record *candidate = &program->records[k];
                    if (candidate->entity_index == key->target_entity &&
                        candidate->present[key->target_field] &&
                        record->present[key->fields[0]] &&
                        v2_compare_values(&candidate->values[key->target_field],
                                          &record->values[key->fields[0]]) == 0) {
                        found = 1;
                        break;
                    }
                }
                (void)target;
                if (!found) {
                    v2_contract_error(error, record->source_line, key->name,
                                      "FOREIGN key does not reference an existing record");
                    return 0;
                }
            }
        }
    }
    return 1;
}

static int v2_row_matches(const V2Query *query, const V2Record *record) {
    size_t i;
    for (i = 0u; i < query->predicate_count; ++i) {
        const V2Predicate *predicate = &query->predicates[i];
        if (!record->present[predicate->field_index] ||
            !v2_compare_predicate(predicate, &record->values[predicate->field_index])) return 0;
    }
    return 1;
}

static void v2_print_value(FILE *output, const V2Field *field, const V2Value *value) {
    if (field->type == V2_ID || field->type == V2_TEXT || field->type == V2_DATE ||
        field->type == V2_TIME || field->type == V2_MOMENT || field->type == V2_INTERVAL ||
        field->type == V2_UUID || field->type == V2_JSON || field->type == V2_XML ||
        field->type == V2_BYTES || field->type == V2_ENUM) {
        (void)fprintf(output, "\"%s\"", value->text);
    } else if (field->type == V2_FLAG) {
        (void)fputs(value->boolean ? "true" : "false", output);
    } else if (field->type == V2_MONEY || field->type == V2_DECIMAL) {
        uint64_t multiplier = 1u, magnitude;
        unsigned i;
        for (i = 0u; i < field->scale; ++i) multiplier *= 10u;
        magnitude = value->number < 0
            ? (uint64_t)(-(value->number + 1)) + 1u : (uint64_t)value->number;
        if (value->number < 0) (void)fputc('-', output);
        (void)fprintf(output, "%" PRIu64, magnitude / multiplier);
        if (field->scale > 0u) {
            (void)fprintf(output, ".%0*" PRIu64, (int)field->scale, magnitude % multiplier);
        }
        if (field->type == V2_MONEY) (void)fprintf(output, " %s", field->unit);
    } else if (field->type == V2_QUANTITY) {
        (void)fprintf(output, "%" PRId64 " %s", value->number, field->unit);
    } else {
        (void)fprintf(output, "%" PRId64, value->number);
    }
}

static void v2_print_record(FILE *output, const V2Entity *entity,
                            const V2Record *record, const V2Query *query) {
    size_t i;
    (void)fprintf(output, "GRAIN %s", entity->name);
    if (query->projection_count == 0u) {
        for (i = 0u; i < entity->field_count; ++i) {
            if (record->present[i]) {
                (void)fprintf(output, " %s=", entity->fields[i].name);
                v2_print_value(output, &entity->fields[i], &record->values[i]);
            }
        }
    } else {
        for (i = 0u; i < query->projection_count; ++i) {
            size_t f = query->projection[i];
            if (record->present[f]) {
                (void)fprintf(output, " %s=", entity->fields[f].name);
                v2_print_value(output, &entity->fields[f], &record->values[f]);
            }
        }
    }
    (void)fputc('\n', output);
}

static int v2_record_field_compare(const V2Entity *entity, const V2Record *left,
                                   const V2Record *right, size_t field) {
    int cmp = v2_compare_values(&left->values[field], &right->values[field]);
    (void)entity;
    return cmp;
}

static void v2_execute_query(FILE *output, const V2Program *program,
                             const V2Query *query, size_t query_number) {
    const V2Entity *entity = &program->entities[query->entity_index];
    size_t matched[V2_MAX_AGGREGATE_VALUES];
    size_t matched_count = 0u;
    size_t i, j;
    int64_t aggregate_sum = 0;
    int aggregate_overflow = 0;
    int64_t aggregate_min = INT64_MAX;
    int64_t aggregate_max = INT64_MIN;

    for (i = 0u; i < program->record_count; ++i) {
        const V2Record *record = &program->records[i];
        if (record->entity_index != query->entity_index ||
            !v2_row_matches(query, record)) continue;
        if (matched_count < V2_MAX_AGGREGATE_VALUES) matched[matched_count++] = i;
    }

    if (query->has_order) {
        for (i = 1u; i < matched_count; ++i) {
            size_t selected = matched[i];
            j = i;
            while (j > 0u) {
                int cmp = v2_record_field_compare(entity, &program->records[matched[j - 1u]],
                                                  &program->records[selected], query->order_field);
                if ((!query->descending && cmp <= 0) ||
                    (query->descending && cmp >= 0)) break;
                matched[j] = matched[j - 1u];
                --j;
            }
            matched[j] = selected;
        }
    }

    if (query->aggregate != V2_AGG_NONE) {
        if (query->aggregate == V2_AGG_COUNT) {
            (void)fprintf(output, "ROLLUP function=COUNT value=%zu\n", matched_count);
            return;
        }
        for (i = 0u; i < matched_count; ++i) {
            int64_t value = program->records[matched[i]].values[query->aggregate_field].number;
            if ((value > 0 && aggregate_sum > INT64_MAX - value) ||
                (value < 0 && aggregate_sum < INT64_MIN - value)) {
                aggregate_overflow = 1;
            } else if (!aggregate_overflow) {
                aggregate_sum += value;
            }
            if (value < aggregate_min) aggregate_min = value;
            if (value > aggregate_max) aggregate_max = value;
        }
        if (matched_count == 0u) {
            (void)fprintf(output, "ROLLUP function=%d value=EMPTY\n", (int)query->aggregate);
        } else if (aggregate_overflow) {
            (void)fputs("ROLLUP status=OVERFLOW exact_sum_unavailable=true\n", output);
        } else if (query->aggregate == V2_AGG_MEAN) {
            const V2Field *field = &entity->fields[query->aggregate_field];
            (void)fprintf(output, "ROLLUP function=MEAN numerator=%" PRId64
                           " denominator=%zu scale=%u",
                           aggregate_sum, matched_count, field->scale);
            if (field->unit[0] != '\0') (void)fprintf(output, " unit=%s", field->unit);
            (void)fputc('\n', output);
        } else {
            V2Value aggregate_value;
            const V2Field *field = &entity->fields[query->aggregate_field];
            (void)memset(&aggregate_value, 0, sizeof(aggregate_value));
            aggregate_value.type = field->type;
            if (query->aggregate == V2_AGG_SUM) aggregate_value.number = aggregate_sum;
            else if (query->aggregate == V2_AGG_MIN) aggregate_value.number = aggregate_min;
            else aggregate_value.number = aggregate_max;
            (void)fprintf(output, "ROLLUP function=%s value=",
                query->aggregate == V2_AGG_SUM ? "SUM" :
                query->aggregate == V2_AGG_MIN ? "MIN" : "MAX");
            v2_print_value(output, field, &aggregate_value);
            (void)fputc('\n', output);
        }
        return;
    }

    if (query->has_limit && matched_count > query->limit) matched_count = query->limit;
    (void)fprintf(output, "SEEK[%zu] entity=%s matched=%zu\n",
                  query_number + 1u, entity->name, matched_count);
    for (i = 0u; i < matched_count; ++i) {
        const V2Record *record = &program->records[matched[i]];
        v2_print_record(output, entity, record, query);
        if (query->explain) {
            (void)fprintf(output, "EXPLAIN source_line=%zu schema=%s@%s predicates=%zu\n",
                          record->source_line, program->name, program->version,
                          query->predicate_count);
        }
    }
}

static int v2_parse_source(const char *source, size_t length,
                           V2Program **program_out, YnifedDbError *error) {
    V2Program *program;
    size_t offset = 0u, line_number = 0u;
    int stage = 0;
    if (source == NULL || program_out == NULL || length == 0u ||
        length > YNIFED_DB_MAX_SOURCE_BYTES) {
        v2_error(error, YNIFED_DB_ARGUMENT, 0u, 0u, "v0.2 source is null, empty or exceeds the source budget");
        return 0;
    }
    if (error != NULL) (void)memset(error, 0, sizeof(*error));
    program = (V2Program *)calloc(1u, sizeof(*program));
    if (program == NULL) {
        v2_error(error, YNIFED_DB_MEMORY, 0u, 0u, "unable to allocate v0.2 program");
        return 0;
    }

    while (offset < length) {
        char line_text[2048];
        size_t start = offset, line_length;
        V2Tokens tokens;
        while (offset < length && source[offset] != '\n') ++offset;
        line_length = offset - start;
        if (offset < length) ++offset;
        ++line_number;
        if (line_length >= sizeof(line_text) ||
            memchr(source + start, '\0', line_length) != NULL) {
            v2_error(error, YNIFED_DB_LIMIT, line_number, 1u, "source line exceeds 2047 bytes or contains NUL");
            free(program);
            return 0;
        }
        (void)memcpy(line_text, source + start, line_length);
        line_text[line_length] = '\0';
        if (!v2_tokenize(line_text, line_number, &tokens, error)) {
            free(program);
            return 0;
        }
        if (tokens.count == 0u) continue;

        if (program->name[0] == '\0') {
            int64_t version_minor;
            if (tokens.count != 4u || !v2_token_is(&tokens, 0u, "VAULT") ||
                !v2_token_is(&tokens, 2u, "VERSION") ||
                !v2_copy(program->name, sizeof(program->name), tokens.items[1].text) ||
                !v2_copy(program->version, sizeof(program->version), tokens.items[3].text) ||
                !v2_parse_integer(program->version, &version_minor) || version_minor != 2) {
                v2_error(error, YNIFED_DB_PARSE, line_number, 1u, "first declaration must be VAULT name VERSION 2");
                free(program);
                return 0;
            }
            continue;
        }

        if (v2_token_is(&tokens, 0u, "WEAVE")) {
            if (stage != 0 || !v2_parse_entity(program, &tokens, line_number, error)) goto fail;
        } else if (v2_token_is(&tokens, 0u, "FACET")) {
            if (stage != 0 || !v2_parse_field(program, &tokens, line_number, error)) goto fail;
        } else if (v2_token_is(&tokens, 0u, "SEAL")) {
            if (stage != 0 || !v2_parse_key(program, &tokens, line_number, error)) goto fail;
        } else if (v2_token_is(&tokens, 0u, "BEACON")) {
            if (stage != 0 || !v2_parse_index(program, &tokens, line_number, error)) goto fail;
        } else if (v2_token_is(&tokens, 0u, "BOND")) {
            if (stage != 0 || !v2_parse_relation(program, &tokens, line_number, error)) goto fail;
        } else if (v2_token_is(&tokens, 0u, "VOW")) {
            if (stage != 0 || !v2_parse_invariant(program, &tokens, line_number, error)) goto fail;
        } else if (v2_token_is(&tokens, 0u, "GRAIN")) {
            if (stage > 1 || !v2_parse_record(program, &tokens, line_number, error)) goto fail;
            stage = 1;
        } else if (v2_token_is(&tokens, 0u, "SEEK")) {
            stage = 2;
            if (!v2_parse_query(program, &tokens, line_number, error)) goto fail;
        } else if (v2_token_is(&tokens, 0u, "OATH")) {
            if (!v2_parse_oath(program, &tokens, line_number, error)) goto fail;
        } else if (v2_token_is(&tokens, 0u, "ROLE")) {
            if (!v2_parse_role(program, &tokens, line_number, error)) goto fail;
        } else if (v2_token_is(&tokens, 0u, "GRANT")) {
            if (!v2_parse_access(program, &tokens, line_number, error, 0, 0)) goto fail;
        } else if (v2_token_is(&tokens, 0u, "DENY")) {
            if (!v2_parse_access(program, &tokens, line_number, error, 1, 0)) goto fail;
        } else if (v2_token_is(&tokens, 0u, "MASK")) {
            if (!v2_parse_access(program, &tokens, line_number, error, 0, 1)) goto fail;
        } else {
            v2_error(error, YNIFED_DB_PARSE, line_number, 1u,
                     "unknown v0.2 declaration; expected WEAVE, FACET, SEAL, BEACON, BOND, VOW, GRAIN, SEEK, OATH or ROLE");
            goto fail;
        }
    }

    if (program->name[0] == '\0' || program->entity_count == 0u) {
        v2_error(error, YNIFED_DB_PARSE, line_number + 1u, 1u, "VAULT requires at least one WEAVE");
        goto fail;
    }
    if (!v2_validate_schema(program, error) || !v2_records_integrity(program, error)) goto fail;
    *program_out = program;
    return 1;

fail:
    if (error != NULL && error->code == YNIFED_DB_OK) {
        v2_error(error, YNIFED_DB_PARSE, line_number, 1u, "invalid v0.2 declaration or declaration order");
    }
    free(program);
    return 0;
}

int ynifed_db_v2_is_source(const char *source, size_t length) {
    size_t i = 0u;
    if (source == NULL) return 0;
    while (i < length && isspace((unsigned char)source[i]) != 0) ++i;
    return length - i >= 6u && memcmp(source + i, "VAULT", 5u) == 0;
}

int ynifed_db_v2_validate_source(const char *source, size_t length,
                                 YnifedDbError *error) {
    V2Program *program = NULL;
    int ok = v2_parse_source(source, length, &program, error);
    free(program);
    return ok;
}

int ynifed_db_v2_execute_source(const char *source, size_t length,
                                FILE *output, YnifedDbError *error) {
    V2Program *program = NULL;
    size_t i;
    if (output == NULL) {
        v2_error(error, YNIFED_DB_ARGUMENT, 0u, 0u, "output stream is required");
        return 0;
    }
    if (!v2_parse_source(source, length, &program, error)) return 0;
    (void)fprintf(output,
        "YNIFED_DATABASE_LANGUAGE version=0.2 vault=%s entities=%zu grains=%zu seeks=%zu oaths=%zu roles=%zu\n",
        program->name, program->entity_count, program->record_count,
        program->query_count, program->transaction_count, program->role_count);
    for (i = 0u; i < program->query_count; ++i) {
        v2_execute_query(output, program, &program->queries[i], i);
    }
    for (i = 0u; i < program->transaction_count; ++i) {
        const V2Transaction *transaction = &program->transactions[i];
        (void)fprintf(output,
            "OATH name=%s isolation=%s timeout_ms=%u guarantees=ACID status=CONTRACT_VALIDATED storage=HOST_REQUIRED\n",
            transaction->name, transaction->isolation, transaction->timeout_ms);
    }
    free(program);
    return 1;
}
