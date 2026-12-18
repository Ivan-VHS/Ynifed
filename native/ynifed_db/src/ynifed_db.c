#include "ynifed_db.h"

#include <ctype.h>
#include <errno.h>
#include <inttypes.h>
#include <limits.h>
#include <stdint.h>
#include <stdlib.h>
#include <string.h>

#define TOKEN_CAP YNIFED_DB_TEXT_CAP
#define TOKENS_PER_LINE 64u
#define LINE_CAP 2048u

typedef enum {
    TYPE_ID,
    TYPE_TEXT,
    TYPE_INT,
    TYPE_BOOL,
    TYPE_MONEY,
    TYPE_QUANTITY
} DbType;

typedef enum {
    OP_EQ,
    OP_NE,
    OP_GT,
    OP_GE,
    OP_LT,
    OP_LE
} DbOperator;

typedef struct {
    char text[TOKEN_CAP];
    int quoted;
} DbToken;

typedef struct {
    DbToken items[TOKENS_PER_LINE];
    size_t count;
} DbTokens;

typedef struct {
    DbType type;
    int64_t number;
    int boolean;
    char text[YNIFED_DB_TEXT_CAP];
} DbValue;

typedef struct {
    char name[YNIFED_DB_NAME_CAP];
    DbType type;
    char unit[YNIFED_DB_NAME_CAP];
} DbField;

typedef struct {
    size_t field_index;
    DbOperator op;
    DbValue value;
} DbPredicate;

typedef struct {
    char name[YNIFED_DB_NAME_CAP];
    size_t field_indices[YNIFED_DB_MAX_FIELDS];
    size_t field_count;
    int primary;
} DbKeyConstraint;

typedef struct {
    char name[YNIFED_DB_NAME_CAP];
    DbPredicate predicate;
} DbInvariant;

typedef struct {
    char name[YNIFED_DB_NAME_CAP];
    DbField fields[YNIFED_DB_MAX_FIELDS];
    DbInvariant invariants[YNIFED_DB_MAX_INVARIANTS];
    DbKeyConstraint key_constraints[YNIFED_DB_MAX_KEY_CONSTRAINTS];
    size_t field_count;
    size_t invariant_count;
    size_t key_constraint_count;
    size_t primary_key_count;
} DbEntity;

typedef struct {
    size_t entity_index;
    size_t source_line;
    DbValue values[YNIFED_DB_MAX_FIELDS];
} DbRecord;

typedef struct {
    size_t entity_index;
    size_t source_line;
    DbPredicate predicates[YNIFED_DB_MAX_PREDICATES];
    size_t predicate_count;
    int explain;
} DbQueryPlan;

typedef struct {
    char name[YNIFED_DB_NAME_CAP];
    char version[YNIFED_DB_NAME_CAP];
    DbEntity entities[YNIFED_DB_MAX_ENTITIES];
    DbRecord records[YNIFED_DB_MAX_ROWS];
    DbQueryPlan queries[YNIFED_DB_MAX_QUERIES];
    size_t entity_count;
    size_t record_count;
    size_t query_count;
} DbProgram;

static void set_error(YnifedDbError *error, YnifedDbErrorCode code,
                      size_t line, size_t column, const char *message) {
    if (error == NULL) return;
    error->code = code;
    error->line = line;
    error->column = column;
    error->violated_invariant[0] = '\0';
    (void)snprintf(error->message, sizeof(error->message), "%s", message);
}

static void set_contract_error(YnifedDbError *error, size_t line,
                               const char *invariant, const char *message) {
    set_error(error, YNIFED_DB_CONTRACT, line, 1u, message);
    if (error != NULL) {
        (void)snprintf(error->violated_invariant,
                       sizeof(error->violated_invariant), "%s", invariant);
    }
}

const char *ynifed_db_error_name(YnifedDbErrorCode code) {
    switch (code) {
        case YNIFED_DB_OK: return "OK";
        case YNIFED_DB_ARGUMENT: return "ARGUMENT";
        case YNIFED_DB_PARSE: return "PARSE";
        case YNIFED_DB_TYPE: return "TYPE";
        case YNIFED_DB_CONTRACT: return "CONTRACT";
        case YNIFED_DB_LIMIT: return "LIMIT";
        case YNIFED_DB_MEMORY: return "MEMORY";
        default: return "UNKNOWN";
    }
}

static int token_is(const DbToken *token, const char *word) {
    return token != NULL && strcmp(token->text, word) == 0;
}

static int is_operator_char(char ch) {
    return ch == '=' || ch == '!' || ch == '<' || ch == '>';
}

static int append_token(DbTokens *tokens, const char *text, size_t length,
                        int quoted, size_t line, YnifedDbError *error) {
    DbToken *token;
    if (tokens->count >= TOKENS_PER_LINE || length >= TOKEN_CAP) {
        set_error(error, YNIFED_DB_LIMIT, line, 1u,
                  "too many tokens or token exceeds the 127-byte limit");
        return 0;
    }
    token = &tokens->items[tokens->count++];
    (void)memcpy(token->text, text, length);
    token->text[length] = '\0';
    token->quoted = quoted;
    return 1;
}

static int tokenize_line(const char *line_text, size_t line_number,
                         DbTokens *tokens, YnifedDbError *error) {
    size_t i = 0u;
    tokens->count = 0u;
    while (line_text[i] != '\0') {
        char ch = line_text[i];
        if (isspace((unsigned char)ch) != 0) {
            ++i;
            continue;
        }
        if (ch == '#' || (ch == '/' && line_text[i + 1u] == '/')) break;
        if (ch == '"') {
            char value[TOKEN_CAP];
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
                    else if (ch == 't') ch = '\t';
                    else if (ch != '"' && ch != '\\') {
                        set_error(error, YNIFED_DB_PARSE, line_number, i,
                                  "unsupported string escape");
                        return 0;
                    }
                }
                if (used + 1u >= sizeof(value)) {
                    set_error(error, YNIFED_DB_LIMIT, line_number, i,
                              "string literal exceeds the 127-byte limit");
                    return 0;
                }
                value[used++] = ch;
            }
            if (!closed) {
                set_error(error, YNIFED_DB_PARSE, line_number, i,
                          "unterminated string literal");
                return 0;
            }
            if (!append_token(tokens, value, used, 1, line_number, error)) return 0;
            continue;
        }
        if (is_operator_char(ch) != 0) {
            char op[3] = {ch, '\0', '\0'};
            size_t used = 1u;
            if ((ch == '=' || ch == '!' || ch == '<' || ch == '>') &&
                line_text[i + 1u] == '=') {
                op[1] = '=';
                used = 2u;
            }
            if (!append_token(tokens, op, used, 0, line_number, error)) return 0;
            i += used;
            continue;
        }
        {
            size_t start = i;
            while (line_text[i] != '\0' &&
                   isspace((unsigned char)line_text[i]) == 0 &&
                   is_operator_char(line_text[i]) == 0 &&
                   line_text[i] != '#') {
                if (line_text[i] == '/' && line_text[i + 1u] == '/') break;
                ++i;
            }
            if (i == start) break;
            if (!append_token(tokens, line_text + start, i - start, 0,
                              line_number, error)) return 0;
        }
    }
    return 1;
}

static int copy_name(char *destination, size_t capacity, const char *source_name) {
    size_t length = strlen(source_name);
    if (length == 0u || length >= capacity) return 0;
    (void)memcpy(destination, source_name, length + 1u);
    return 1;
}

static int split_qualified(const char *qualified, char *owner, size_t owner_capacity,
                           char *member, size_t member_capacity) {
    const char *dot = strchr(qualified, '.');
    size_t owner_length;
    if (dot == NULL || dot == qualified || dot[1] == '\0' ||
        strchr(dot + 1, '.') != NULL) return 0;
    owner_length = (size_t)(dot - qualified);
    if (owner_length >= owner_capacity ||
        strlen(dot + 1) >= member_capacity) return 0;
    (void)memcpy(owner, qualified, owner_length);
    owner[owner_length] = '\0';
    return copy_name(member, member_capacity, dot + 1);
}

static size_t find_entity(const DbProgram *program, const char *name) {
    size_t i;
    for (i = 0u; i < program->entity_count; ++i) {
        if (strcmp(program->entities[i].name, name) == 0) return i;
    }
    return SIZE_MAX;
}

static size_t find_field(const DbEntity *entity, const char *name) {
    size_t i;
    for (i = 0u; i < entity->field_count; ++i) {
        if (strcmp(entity->fields[i].name, name) == 0) return i;
    }
    return SIZE_MAX;
}

static int parse_type(const char *name, DbType *type) {
    if (strcmp(name, "ID") == 0) *type = TYPE_ID;
    else if (strcmp(name, "TEXT") == 0) *type = TYPE_TEXT;
    else if (strcmp(name, "INT") == 0) *type = TYPE_INT;
    else if (strcmp(name, "BOOL") == 0) *type = TYPE_BOOL;
    else if (strcmp(name, "MONEY") == 0) *type = TYPE_MONEY;
    else if (strcmp(name, "QUANTITY") == 0) *type = TYPE_QUANTITY;
    else return 0;
    return 1;
}

static int parse_operator(const char *text, DbOperator *op) {
    if (strcmp(text, "==") == 0) *op = OP_EQ;
    else if (strcmp(text, "!=") == 0) *op = OP_NE;
    else if (strcmp(text, ">") == 0) *op = OP_GT;
    else if (strcmp(text, ">=") == 0) *op = OP_GE;
    else if (strcmp(text, "<") == 0) *op = OP_LT;
    else if (strcmp(text, "<=") == 0) *op = OP_LE;
    else return 0;
    return 1;
}

static int parse_int64(const char *text, int64_t *result) {
    char *end = NULL;
    long long parsed;
    errno = 0;
    parsed = strtoll(text, &end, 10);
    if (errno != 0 || end == text || *end != '\0') return 0;
    *result = (int64_t)parsed;
    return 1;
}

/* Money is stored as signed minor units with exactly two decimal places. */
static int parse_money(const char *text, int64_t *result) {
    const char *cursor = text;
    int negative = 0;
    uint64_t whole = 0u;
    unsigned fraction = 0u;
    unsigned fraction_digits = 0u;
    if (*cursor == '-') {
        negative = 1;
        ++cursor;
    } else if (*cursor == '+') {
        ++cursor;
    }
    if (*cursor == '\0') return 0;
    while (*cursor != '\0' && isdigit((unsigned char)*cursor) != 0) {
        unsigned digit = (unsigned)(*cursor - '0');
        if (whole > (uint64_t)INT64_MAX / 100u / 10u) return 0;
        whole = whole * 10u + digit;
        if (whole > (uint64_t)INT64_MAX / 100u) return 0;
        ++cursor;
    }
    if (cursor == text || (negative != 0 && cursor == text + 1)) return 0;
    if (*cursor == '.') {
        ++cursor;
        while (*cursor != '\0' && isdigit((unsigned char)*cursor) != 0) {
            if (fraction_digits >= 2u) return 0;
            fraction = fraction * 10u + (unsigned)(*cursor - '0');
            ++fraction_digits;
            ++cursor;
        }
        if (fraction_digits == 0u) return 0;
    }
    if (*cursor != '\0') return 0;
    if (fraction_digits == 1u) fraction *= 10u;
    {
        uint64_t magnitude = whole * 100u + fraction;
        if (magnitude > (uint64_t)INT64_MAX + (negative != 0 ? 1u : 0u)) return 0;
        if (negative != 0) {
            if (magnitude == (uint64_t)INT64_MAX + 1u) *result = INT64_MIN;
            else *result = -(int64_t)magnitude;
        } else {
            *result = (int64_t)magnitude;
        }
    }
    return 1;
}

static int parse_literal(const DbTokens *tokens, size_t index,
                         const DbField *field, DbValue *value,
                         size_t *next_index, size_t line,
                         YnifedDbError *error) {
    const DbToken *token;
    int64_t number;
    if (index >= tokens->count) {
        set_error(error, YNIFED_DB_PARSE, line, 1u, "missing literal");
        return 0;
    }
    token = &tokens->items[index];
    (void)memset(value, 0, sizeof(*value));
    value->type = field->type;
    *next_index = index + 1u;
    if (field->type == TYPE_ID || field->type == TYPE_TEXT) {
        if (token->quoted == 0 ||
            !copy_name(value->text, sizeof(value->text), token->text)) {
            set_error(error, YNIFED_DB_TYPE, line, 1u,
                      "ID and TEXT values must be quoted strings of at most 127 bytes");
            return 0;
        }
        return 1;
    }
    if (field->type == TYPE_BOOL) {
        if (token->quoted != 0 ||
            (strcmp(token->text, "true") != 0 && strcmp(token->text, "false") != 0)) {
            set_error(error, YNIFED_DB_TYPE, line, 1u,
                      "BOOL values must be true or false");
            return 0;
        }
        value->boolean = strcmp(token->text, "true") == 0;
        return 1;
    }
    if (token->quoted != 0 ||
        !(field->type == TYPE_MONEY ? parse_money(token->text, &number)
                                    : parse_int64(token->text, &number))) {
        set_error(error, YNIFED_DB_TYPE, line, 1u,
                  field->type == TYPE_MONEY
                      ? "MONEY requires an exact integer or decimal with at most two places"
                      : "INT and QUANTITY require exact integer literals");
        return 0;
    }
    value->number = number;
    if (field->type == TYPE_MONEY || field->type == TYPE_QUANTITY) {
        if (*next_index >= tokens->count ||
            tokens->items[*next_index].quoted != 0 ||
            strcmp(tokens->items[*next_index].text, field->unit) != 0) {
            set_error(error, YNIFED_DB_TYPE, line, 1u,
                      "unit or currency mismatch; an explicit matching unit is required");
            return 0;
        }
        ++(*next_index);
    }
    return 1;
}

static int parse_predicate(const DbTokens *tokens, size_t *index,
                           DbEntity *entity, DbPredicate *predicate,
                           size_t line, YnifedDbError *error) {
    size_t field_index;
    DbOperator op;
    size_t next_index;
    if (*index >= tokens->count) {
        set_error(error, YNIFED_DB_PARSE, line, 1u, "missing predicate field");
        return 0;
    }
    field_index = find_field(entity, tokens->items[*index].text);
    if (field_index == SIZE_MAX) {
        set_error(error, YNIFED_DB_TYPE, line, 1u,
                  "predicate references an unknown field");
        return 0;
    }
    if (*index + 1u >= tokens->count ||
        !parse_operator(tokens->items[*index + 1u].text, &op)) {
        set_error(error, YNIFED_DB_PARSE, line, 1u,
                  "expected one of ==, !=, >, >=, < or <=");
        return 0;
    }
    if ((entity->fields[field_index].type == TYPE_TEXT ||
         entity->fields[field_index].type == TYPE_ID ||
         entity->fields[field_index].type == TYPE_BOOL) &&
        op != OP_EQ && op != OP_NE) {
        set_error(error, YNIFED_DB_TYPE, line, 1u,
                  "TEXT, ID and BOOL predicates support only == and !=");
        return 0;
    }
    if (!parse_literal(tokens, *index + 2u, &entity->fields[field_index],
                       &predicate->value, &next_index, line, error)) return 0;
    predicate->field_index = field_index;
    predicate->op = op;
    *index = next_index;
    return 1;
}

static int compare_predicate(const DbPredicate *predicate,
                             const DbValue *actual) {
    int comparison = 0;
    if (actual->type == TYPE_TEXT || actual->type == TYPE_ID) {
        comparison = strcmp(actual->text, predicate->value.text);
    } else if (actual->type == TYPE_BOOL) {
        comparison = (actual->boolean > predicate->value.boolean) -
                     (actual->boolean < predicate->value.boolean);
    } else {
        comparison = (actual->number > predicate->value.number) -
                     (actual->number < predicate->value.number);
    }
    switch (predicate->op) {
        case OP_EQ: return comparison == 0;
        case OP_NE: return comparison != 0;
        case OP_GT: return comparison > 0;
        case OP_GE: return comparison >= 0;
        case OP_LT: return comparison < 0;
        case OP_LE: return comparison <= 0;
        default: return 0;
    }
}

static int values_equal(const DbValue *left, const DbValue *right) {
    DbPredicate equality;
    (void)memset(&equality, 0, sizeof(equality));
    equality.op = OP_EQ;
    equality.value = *right;
    return compare_predicate(&equality, left);
}

static int parse_database(DbProgram *program, const DbTokens *tokens,
                          size_t line, YnifedDbError *error) {
    if (tokens->count != 4u || !token_is(&tokens->items[2], "VERSION") ||
        tokens->items[1].quoted != 0 || tokens->items[3].quoted != 0 ||
        !copy_name(program->name, sizeof(program->name), tokens->items[1].text) ||
        !copy_name(program->version, sizeof(program->version), tokens->items[3].text)) {
        set_error(error, YNIFED_DB_PARSE, line, 1u,
                  "expected: DATABASE name VERSION version");
        return 0;
    }
    return 1;
}

static int parse_entity(DbProgram *program, const DbTokens *tokens,
                        size_t line, YnifedDbError *error) {
    DbEntity *entity;
    if (tokens->count != 2u || tokens->items[1].quoted != 0 ||
        tokens->items[1].text[0] == '\0') {
        set_error(error, YNIFED_DB_PARSE, line, 1u, "expected: ENTITY name");
        return 0;
    }
    if (find_entity(program, tokens->items[1].text) != SIZE_MAX) {
        set_error(error, YNIFED_DB_CONTRACT, line, 1u, "duplicate entity declaration");
        if (error != NULL) (void)snprintf(error->violated_invariant,
            sizeof(error->violated_invariant), "unique_entity");
        return 0;
    }
    if (program->entity_count >= YNIFED_DB_MAX_ENTITIES) {
        set_error(error, YNIFED_DB_LIMIT, line, 1u, "entity limit exceeded");
        return 0;
    }
    entity = &program->entities[program->entity_count++];
    if (!copy_name(entity->name, sizeof(entity->name), tokens->items[1].text)) {
        set_error(error, YNIFED_DB_LIMIT, line, 1u, "entity name is too long");
        return 0;
    }
    return 1;
}

static int parse_field(DbProgram *program, const DbTokens *tokens,
                       size_t line, YnifedDbError *error) {
    char owner[YNIFED_DB_NAME_CAP];
    char member[YNIFED_DB_NAME_CAP];
    DbType type;
    size_t entity_index;
    DbEntity *entity;
    DbField *field;
    size_t expected;
    if (tokens->count < 3u || tokens->count > 4u ||
        !split_qualified(tokens->items[1].text, owner, sizeof(owner),
                         member, sizeof(member)) ||
        tokens->items[1].quoted != 0 || tokens->items[2].quoted != 0 ||
        !parse_type(tokens->items[2].text, &type)) {
        set_error(error, YNIFED_DB_PARSE, line, 1u,
                  "expected: FIELD Entity.field ID|TEXT|INT|BOOL|MONEY currency|QUANTITY unit");
        return 0;
    }
    expected = (type == TYPE_MONEY || type == TYPE_QUANTITY) ? 4u : 3u;
    if (tokens->count != expected) {
        set_error(error, YNIFED_DB_PARSE, line, 1u,
                  "MONEY and QUANTITY fields require an explicit currency or unit");
        return 0;
    }
    entity_index = find_entity(program, owner);
    if (entity_index == SIZE_MAX) {
        set_error(error, YNIFED_DB_TYPE, line, 1u, "field owner must be declared first");
        return 0;
    }
    entity = &program->entities[entity_index];
    if (find_field(entity, member) != SIZE_MAX) {
        set_error(error, YNIFED_DB_CONTRACT, line, 1u, "duplicate field declaration");
        if (error != NULL) (void)snprintf(error->violated_invariant,
            sizeof(error->violated_invariant), "unique_field");
        return 0;
    }
    if (entity->field_count >= YNIFED_DB_MAX_FIELDS) {
        set_error(error, YNIFED_DB_LIMIT, line, 1u, "field limit exceeded");
        return 0;
    }
    field = &entity->fields[entity->field_count++];
    if (!copy_name(field->name, sizeof(field->name), member)) {
        set_error(error, YNIFED_DB_LIMIT, line, 1u, "field name is too long");
        return 0;
    }
    field->type = type;
    if (expected == 4u) {
        if (tokens->items[3].quoted != 0 ||
            !copy_name(field->unit, sizeof(field->unit), tokens->items[3].text)) {
            set_error(error, YNIFED_DB_TYPE, line, 1u,
                      "currency and unit names must be identifiers");
            return 0;
        }
    }
    return 1;
}

static int parse_invariant(DbProgram *program, const DbTokens *tokens,
                           size_t line, YnifedDbError *error) {
    char owner[YNIFED_DB_NAME_CAP];
    char invariant_name[YNIFED_DB_NAME_CAP];
    size_t entity_index;
    size_t index = 2u;
    DbEntity *entity;
    DbInvariant *invariant;
    if (tokens->count < 5u ||
        !split_qualified(tokens->items[1].text, owner, sizeof(owner),
                         invariant_name, sizeof(invariant_name))) {
        set_error(error, YNIFED_DB_PARSE, line, 1u,
                  "expected: INVARIANT Entity.name field operator literal");
        return 0;
    }
    entity_index = find_entity(program, owner);
    if (entity_index == SIZE_MAX) {
        set_error(error, YNIFED_DB_TYPE, line, 1u,
                  "invariant owner must be declared first");
        return 0;
    }
    entity = &program->entities[entity_index];
    {
        size_t i;
        for (i = 0u; i < entity->invariant_count; ++i) {
            if (strcmp(entity->invariants[i].name, invariant_name) == 0) {
                set_error(error, YNIFED_DB_CONTRACT, line, 1u,
                          "duplicate invariant declaration");
                if (error != NULL) (void)snprintf(error->violated_invariant,
                    sizeof(error->violated_invariant), "unique_invariant");
                return 0;
            }
        }
    }
    if (entity->invariant_count >= YNIFED_DB_MAX_INVARIANTS) {
        set_error(error, YNIFED_DB_LIMIT, line, 1u, "invariant limit exceeded");
        return 0;
    }
    invariant = &entity->invariants[entity->invariant_count];
    if (!copy_name(invariant->name, sizeof(invariant->name), invariant_name) ||
        !parse_predicate(tokens, &index, entity, &invariant->predicate, line, error) ||
        index != tokens->count) {
        if (error != NULL && error->code == YNIFED_DB_OK)
            set_error(error, YNIFED_DB_PARSE, line, 1u,
                      "unexpected token after invariant predicate");
        return 0;
    }
    ++entity->invariant_count;
    return 1;
}

static int parse_key_constraint(DbProgram *program, const DbTokens *tokens,
                                size_t line, int primary,
                                YnifedDbError *error) {
    char owner[YNIFED_DB_NAME_CAP];
    char constraint_name[YNIFED_DB_NAME_CAP];
    size_t entity_index;
    size_t i, j;
    DbEntity *entity;
    DbKeyConstraint constraint;
    if (tokens->count < 3u ||
        !split_qualified(tokens->items[1].text, owner, sizeof(owner),
                         constraint_name, sizeof(constraint_name)) ||
        tokens->items[1].quoted != 0) {
        set_error(error, YNIFED_DB_PARSE, line, 1u,
                  "expected: PRIMARY_KEY|UNIQUE Entity.constraint field [field ...]");
        return 0;
    }
    entity_index = find_entity(program, owner);
    if (entity_index == SIZE_MAX) {
        set_error(error, YNIFED_DB_TYPE, line, 1u,
                  "key constraint owner must be declared first");
        return 0;
    }
    entity = &program->entities[entity_index];
    if (primary != 0 && entity->primary_key_count != 0u) {
        set_error(error, YNIFED_DB_CONTRACT, line, 1u,
                  "an entity may declare only one primary key");
        if (error != NULL) (void)snprintf(error->violated_invariant,
            sizeof(error->violated_invariant), "single_primary_key");
        return 0;
    }
    if (entity->key_constraint_count >= YNIFED_DB_MAX_KEY_CONSTRAINTS) {
        set_error(error, YNIFED_DB_LIMIT, line, 1u,
                  "key constraint limit exceeded");
        return 0;
    }
    for (i = 0u; i < entity->key_constraint_count; ++i) {
        if (strcmp(entity->key_constraints[i].name, constraint_name) == 0) {
            set_error(error, YNIFED_DB_CONTRACT, line, 1u,
                      "duplicate key constraint name");
            if (error != NULL) (void)snprintf(error->violated_invariant,
                sizeof(error->violated_invariant), "unique_key_constraint_name");
            return 0;
        }
    }
    (void)memset(&constraint, 0, sizeof(constraint));
    if (!copy_name(constraint.name, sizeof(constraint.name), constraint_name)) {
        set_error(error, YNIFED_DB_LIMIT, line, 1u,
                  "key constraint name is too long");
        return 0;
    }
    constraint.primary = primary != 0;
    for (i = 2u; i < tokens->count; ++i) {
        size_t field_index;
        if (tokens->items[i].quoted != 0) {
            set_error(error, YNIFED_DB_PARSE, line, 1u,
                      "key constraint fields must be identifiers");
            return 0;
        }
        field_index = find_field(entity, tokens->items[i].text);
        if (field_index == SIZE_MAX) {
            set_error(error, YNIFED_DB_TYPE, line, 1u,
                      "key constraint references an unknown field");
            return 0;
        }
        for (j = 0u; j < constraint.field_count; ++j) {
            if (constraint.field_indices[j] == field_index) {
                set_error(error, YNIFED_DB_CONTRACT, line, 1u,
                          "key constraint repeats a field");
                return 0;
            }
        }
        if (constraint.field_count >= YNIFED_DB_MAX_FIELDS) {
            set_error(error, YNIFED_DB_LIMIT, line, 1u,
                      "key constraint has too many fields");
            return 0;
        }
        constraint.field_indices[constraint.field_count++] = field_index;
    }
    if (constraint.field_count == 0u) {
        set_error(error, YNIFED_DB_PARSE, line, 1u,
                  "key constraint requires at least one field");
        return 0;
    }
    entity->key_constraints[entity->key_constraint_count++] = constraint;
    if (primary != 0) ++entity->primary_key_count;
    return 1;
}

static int parse_record(DbProgram *program, const DbTokens *tokens,
                        size_t line, YnifedDbError *error) {
    size_t entity_index;
    DbEntity *entity;
    DbRecord record;
    unsigned char assigned[YNIFED_DB_MAX_FIELDS] = {0};
    size_t index = 2u;
    if (tokens->count < 4u || tokens->items[1].quoted != 0) {
        set_error(error, YNIFED_DB_PARSE, line, 1u,
                  "expected: RECORD Entity field = value ...");
        return 0;
    }
    entity_index = find_entity(program, tokens->items[1].text);
    if (entity_index == SIZE_MAX) {
        set_error(error, YNIFED_DB_TYPE, line, 1u, "record entity is not declared");
        return 0;
    }
    if (program->record_count >= YNIFED_DB_MAX_ROWS) {
        set_error(error, YNIFED_DB_LIMIT, line, 1u, "record limit exceeded");
        return 0;
    }
    entity = &program->entities[entity_index];
    (void)memset(&record, 0, sizeof(record));
    record.entity_index = entity_index;
    record.source_line = line;
    while (index < tokens->count) {
        size_t field_index;
        size_t next_index;
        if (index + 1u >= tokens->count || !token_is(&tokens->items[index + 1u], "=")) {
            set_error(error, YNIFED_DB_PARSE, line, 1u,
                      "record fields must use: field = value");
            return 0;
        }
        field_index = find_field(entity, tokens->items[index].text);
        if (field_index == SIZE_MAX) {
            set_error(error, YNIFED_DB_TYPE, line, 1u,
                      "record assigns an unknown field");
            return 0;
        }
        if (assigned[field_index] != 0u) {
            set_error(error, YNIFED_DB_CONTRACT, line, 1u,
                      "record assigns the same field more than once");
            if (error != NULL) (void)snprintf(error->violated_invariant,
                sizeof(error->violated_invariant), "unique_field_assignment");
            return 0;
        }
        if (!parse_literal(tokens, index + 2u, &entity->fields[field_index],
                           &record.values[field_index], &next_index, line, error)) return 0;
        assigned[field_index] = 1u;
        index = next_index;
    }
    {
        size_t i;
        for (i = 0u; i < entity->field_count; ++i) {
            if (assigned[i] == 0u) {
                set_error(error, YNIFED_DB_CONTRACT, line, 1u,
                          "record omits a required field");
                if (error != NULL) (void)snprintf(error->violated_invariant,
                    sizeof(error->violated_invariant), "complete_record");
                return 0;
            }
        }
    }
    {
        size_t id_index = find_field(entity, "id");
        if (id_index != SIZE_MAX) {
            size_t i;
            if (entity->fields[id_index].type != TYPE_ID) {
                set_error(error, YNIFED_DB_TYPE, line, 1u,
                          "field named id must use the ID type");
                return 0;
            }
            for (i = 0u; i < program->record_count; ++i) {
                const DbRecord *prior = &program->records[i];
                if (prior->entity_index == entity_index &&
                    strcmp(prior->values[id_index].text, record.values[id_index].text) == 0) {
                    set_contract_error(error, line, "unique_identity",
                                       "record identity must be unique within its entity");
                    return 0;
                }
            }
        }
    }
    {
        size_t key_index;
        for (key_index = 0u; key_index < entity->key_constraint_count; ++key_index) {
            const DbKeyConstraint *key = &entity->key_constraints[key_index];
            size_t prior_index;
            for (prior_index = 0u; prior_index < program->record_count; ++prior_index) {
                const DbRecord *prior = &program->records[prior_index];
                size_t field_position;
                int same_key = prior->entity_index == entity_index;
                for (field_position = 0u;
                     same_key != 0 && field_position < key->field_count;
                     ++field_position) {
                    size_t field_index = key->field_indices[field_position];
                    if (!values_equal(&record.values[field_index],
                                      &prior->values[field_index])) {
                        same_key = 0;
                    }
                }
                if (same_key != 0) {
                    set_contract_error(error, line, key->name,
                        key->primary != 0
                            ? "record rejected because its primary key is not unique"
                            : "record rejected because a unique constraint is violated");
                    return 0;
                }
            }
        }
    }
    {
        size_t i;
        for (i = 0u; i < entity->invariant_count; ++i) {
            const DbInvariant *invariant = &entity->invariants[i];
            if (!compare_predicate(&invariant->predicate,
                                   &record.values[invariant->predicate.field_index])) {
                set_contract_error(error, line, invariant->name,
                                   "record rejected because an entity invariant is false");
                return 0;
            }
        }
    }
    program->records[program->record_count++] = record;
    return 1;
}

static int parse_query(DbProgram *program, const DbTokens *tokens,
                       size_t line, YnifedDbError *error) {
    size_t entity_index;
    size_t index = 2u;
    DbEntity *entity;
    DbQueryPlan *query;
    if (tokens->count < 2u || tokens->items[1].quoted != 0) {
        set_error(error, YNIFED_DB_PARSE, line, 1u, "expected: PROBE Entity ...");
        return 0;
    }
    if (program->query_count >= YNIFED_DB_MAX_QUERIES) {
        set_error(error, YNIFED_DB_LIMIT, line, 1u, "query limit exceeded");
        return 0;
    }
    entity_index = find_entity(program, tokens->items[1].text);
    if (entity_index == SIZE_MAX) {
        set_error(error, YNIFED_DB_TYPE, line, 1u, "query entity is not declared");
        return 0;
    }
    entity = &program->entities[entity_index];
    query = &program->queries[program->query_count];
    (void)memset(query, 0, sizeof(*query));
    query->entity_index = entity_index;
    query->source_line = line;
    if (index < tokens->count && token_is(&tokens->items[index], "FILTER_PREDICATE")) {
        ++index;
        do {
            if (query->predicate_count >= YNIFED_DB_MAX_PREDICATES) {
                set_error(error, YNIFED_DB_LIMIT, line, 1u,
                          "query predicate limit exceeded");
                return 0;
            }
            if (!parse_predicate(tokens, &index, entity,
                                 &query->predicates[query->predicate_count],
                                 line, error)) return 0;
            ++query->predicate_count;
            if (index < tokens->count && token_is(&tokens->items[index], "AND")) {
                ++index;
            } else {
                break;
            }
        } while (index < tokens->count);
    }
    if (index < tokens->count && token_is(&tokens->items[index], "EXPLAIN")) {
        query->explain = 1;
        ++index;
    }
    if (index != tokens->count) {
        set_error(error, YNIFED_DB_PARSE, line, 1u,
                  "unexpected token after PROBE query");
        return 0;
    }
    ++program->query_count;
    return 1;
}

static int parse_source(const char *source_text, size_t length,
                        DbProgram **program_out, YnifedDbError *error) {
    DbProgram *program;
    size_t offset = 0u;
    size_t line_number = 0u;
    int database_seen = 0;
    int stage = 0; /* 0 = schema, 1 = records, 2 = query plans */
    if (source_text == NULL || program_out == NULL ||
        length > YNIFED_DB_MAX_SOURCE_BYTES) {
        set_error(error, YNIFED_DB_ARGUMENT, 0u, 0u,
                  "source is null or exceeds the 256 KiB source budget");
        return 0;
    }
    if (error != NULL) (void)memset(error, 0, sizeof(*error));
    program = (DbProgram *)calloc(1u, sizeof(*program));
    if (program == NULL) {
        set_error(error, YNIFED_DB_MEMORY, 0u, 0u, "unable to allocate bounded program");
        return 0;
    }
    while (offset < length) {
        char line_text[LINE_CAP];
        size_t line_length = 0u;
        DbTokens tokens;
        size_t start = offset;
        while (offset < length && source_text[offset] != '\n') ++offset;
        line_length = offset - start;
        if (offset < length && source_text[offset] == '\n') ++offset;
        ++line_number;
        if (line_length >= sizeof(line_text)) {
            set_error(error, YNIFED_DB_LIMIT, line_number, 1u,
                      "source line exceeds the 2047-byte line budget");
            free(program);
            return 0;
        }
        if (memchr(source_text + start, '\0', line_length) != NULL) {
            set_error(error, YNIFED_DB_PARSE, line_number, 1u,
                      "embedded NUL byte is not permitted");
            free(program);
            return 0;
        }
        (void)memcpy(line_text, source_text + start, line_length);
        line_text[line_length] = '\0';
        if (!tokenize_line(line_text, line_number, &tokens, error)) {
            free(program);
            return 0;
        }
        if (tokens.count == 0u) continue;
        if (database_seen == 0) {
            if (!token_is(&tokens.items[0], "DATABASE") ||
                !parse_database(program, &tokens, line_number, error)) {
                if (error != NULL && error->code == YNIFED_DB_OK)
                    set_error(error, YNIFED_DB_PARSE, line_number, 1u,
                              "the first declaration must be DATABASE");
                free(program);
                return 0;
            }
            database_seen = 1;
            continue;
        }
        if (token_is(&tokens.items[0], "DATABASE")) {
            set_error(error, YNIFED_DB_PARSE, line_number, 1u,
                      "only one DATABASE declaration is allowed");
            free(program);
            return 0;
        }
        if (token_is(&tokens.items[0], "ENTITY")) {
            if (stage != 0 || !parse_entity(program, &tokens, line_number, error)) {
                if (error != NULL && error->code == YNIFED_DB_OK)
                    set_error(error, YNIFED_DB_PARSE, line_number, 1u,
                              "ENTITY declarations must precede records and queries");
                free(program);
                return 0;
            }
        } else if (token_is(&tokens.items[0], "FIELD")) {
            if (stage != 0 || !parse_field(program, &tokens, line_number, error)) {
                if (error != NULL && error->code == YNIFED_DB_OK)
                    set_error(error, YNIFED_DB_PARSE, line_number, 1u,
                              "FIELD declarations must precede records and queries");
                free(program);
                return 0;
            }
        } else if (token_is(&tokens.items[0], "INVARIANT")) {
            if (stage != 0 || !parse_invariant(program, &tokens, line_number, error)) {
                if (error != NULL && error->code == YNIFED_DB_OK)
                    set_error(error, YNIFED_DB_PARSE, line_number, 1u,
                              "INVARIANT declarations must precede records and queries");
                free(program);
                return 0;
            }
        } else if (token_is(&tokens.items[0], "PRIMARY_KEY") ||
                   token_is(&tokens.items[0], "UNIQUE")) {
            int primary = token_is(&tokens.items[0], "PRIMARY_KEY");
            if (stage != 0 || !parse_key_constraint(program, &tokens, line_number,
                                                    primary, error)) {
                if (error != NULL && error->code == YNIFED_DB_OK)
                    set_error(error, YNIFED_DB_PARSE, line_number, 1u,
                              "key declarations must precede records and queries");
                free(program);
                return 0;
            }
        } else if (token_is(&tokens.items[0], "RECORD")) {
            if (stage > 1 || !parse_record(program, &tokens, line_number, error)) {
                if (error != NULL && error->code == YNIFED_DB_OK)
                    set_error(error, YNIFED_DB_PARSE, line_number, 1u,
                              "RECORD declarations must precede queries");
                free(program);
                return 0;
            }
            stage = 1;
        } else if (token_is(&tokens.items[0], "PROBE")) {
            stage = 2;
            if (!parse_query(program, &tokens, line_number, error)) {
                free(program);
                return 0;
            }
        } else {
            set_error(error, YNIFED_DB_PARSE, line_number, 1u,
                      "unknown declaration; expected ENTITY, FIELD, INVARIANT, RECORD or PROBE");
            free(program);
            return 0;
        }
    }
    if (length == 0u || database_seen == 0 || program->entity_count == 0u) {
        set_error(error, YNIFED_DB_PARSE, line_number + 1u, 1u,
                  "program requires DATABASE and at least one ENTITY");
        free(program);
        return 0;
    }
    {
        size_t i;
        for (i = 0u; i < program->entity_count; ++i) {
            if (program->entities[i].field_count == 0u) {
                set_error(error, YNIFED_DB_CONTRACT, 0u, 0u,
                          "every entity must declare at least one field");
                if (error != NULL) (void)snprintf(error->violated_invariant,
                    sizeof(error->violated_invariant), "nonempty_entity_schema");
                free(program);
                return 0;
            }
        }
    }
    *program_out = program;
    return 1;
}

int ynifed_db_validate_source(const char *source_text, size_t length,
                              YnifedDbError *error) {
    DbProgram *program = NULL;
    int ok = parse_source(source_text, length, &program, error);
    free(program);
    return ok;
}

static void write_quoted(FILE *output, const char *text) {
    const unsigned char *cursor = (const unsigned char *)text;
    (void)fputc('"', output);
    while (*cursor != '\0') {
        if (*cursor == '"' || *cursor == '\\') {
            (void)fputc('\\', output);
            (void)fputc((int)*cursor, output);
        } else if (*cursor == '\n') {
            (void)fputs("\\n", output);
        } else if (*cursor == '\t') {
            (void)fputs("\\t", output);
        } else {
            (void)fputc((int)*cursor, output);
        }
        ++cursor;
    }
    (void)fputc('"', output);
}

static void print_value(FILE *output, const DbField *field, const DbValue *value) {
    if (field->type == TYPE_ID || field->type == TYPE_TEXT) {
        write_quoted(output, value->text);
    } else if (field->type == TYPE_BOOL) {
        (void)fputs(value->boolean != 0 ? "true" : "false", output);
    } else if (field->type == TYPE_MONEY) {
        uint64_t magnitude = value->number < 0
            ? (uint64_t)(-(value->number + 1)) + 1u
            : (uint64_t)value->number;
        if (value->number < 0) (void)fputc('-', output);
        (void)fprintf(output, "%" PRIu64 ".%02" PRIu64 " %s",
                      magnitude / 100u, magnitude % 100u, field->unit);
    } else if (field->type == TYPE_QUANTITY) {
        (void)fprintf(output, "%" PRId64 " %s", value->number, field->unit);
    } else {
        (void)fprintf(output, "%" PRId64, value->number);
    }
}

static const char *operator_text(DbOperator op) {
    switch (op) {
        case OP_EQ: return "==";
        case OP_NE: return "!=";
        case OP_GT: return ">";
        case OP_GE: return ">=";
        case OP_LT: return "<";
        case OP_LE: return "<=";
        default: return "?";
    }
}

static int row_matches(const DbQueryPlan *query, const DbRecord *record) {
    size_t i;
    for (i = 0u; i < query->predicate_count; ++i) {
        const DbPredicate *predicate = &query->predicates[i];
        if (!compare_predicate(predicate, &record->values[predicate->field_index])) return 0;
    }
    return 1;
}

static void print_explain(FILE *output, const DbProgram *program,
                          const DbEntity *entity, const DbQueryPlan *query,
                          const DbRecord *record, size_t row_number) {
    size_t i;
    size_t id_index = find_field(entity, "id");
    (void)fprintf(output,
        "EXPLAIN cause=RECORD line=%zu row=%zu schema=%s version=%s key=",
        record->source_line, row_number, program->name, program->version);
    if (id_index != SIZE_MAX) write_quoted(output, record->values[id_index].text);
    else (void)fprintf(output, "%zu", row_number);
    (void)fputc('\n', output);
    for (i = 0u; i < query->predicate_count; ++i) {
        const DbPredicate *predicate = &query->predicates[i];
        const DbField *field = &entity->fields[predicate->field_index];
        (void)fprintf(output, "EXPLAIN predicate[%zu] %s %s ",
                      i, field->name, operator_text(predicate->op));
        print_value(output, field, &predicate->value);
        (void)fputs(" result=TRUE\n", output);
    }
    for (i = 0u; i < entity->invariant_count; ++i) {
        (void)fprintf(output, "EXPLAIN invariant[%zu] %s result=TRUE\n",
                      i, entity->invariants[i].name);
    }
}

static void print_row(FILE *output, const DbEntity *entity,
                      const DbRecord *record) {
    size_t i;
    (void)fprintf(output, "ROW %s", entity->name);
    for (i = 0u; i < entity->field_count; ++i) {
        (void)fprintf(output, " %s=", entity->fields[i].name);
        print_value(output, &entity->fields[i], &record->values[i]);
    }
    (void)fputc('\n', output);
}

int ynifed_db_execute_source(const char *source_text, size_t length,
                             FILE *output, YnifedDbError *error) {
    DbProgram *program = NULL;
    size_t q;
    if (output == NULL) {
        set_error(error, YNIFED_DB_ARGUMENT, 0u, 0u, "output stream is required");
        return 0;
    }
    if (!parse_source(source_text, length, &program, error)) return 0;
    (void)fprintf(output, "YNIFED_DB version=%s database=%s schema=%s entities=%zu records=%zu queries=%zu\n",
                  YNIFED_DB_VERSION, program->name, program->version,
                  program->entity_count, program->record_count, program->query_count);
    for (q = 0u; q < program->query_count; ++q) {
        const DbQueryPlan *query = &program->queries[q];
        const DbEntity *entity = &program->entities[query->entity_index];
        size_t i;
        size_t matched = 0u;
        for (i = 0u; i < program->record_count; ++i) {
            if (program->records[i].entity_index == query->entity_index &&
                row_matches(query, &program->records[i])) ++matched;
        }
        (void)fprintf(output, "QUERY entity=%s matched=%zu explain=%s\n",
                      entity->name, matched, query->explain != 0 ? "true" : "false");
        for (i = 0u; i < program->record_count; ++i) {
            const DbRecord *record = &program->records[i];
            if (record->entity_index != query->entity_index || !row_matches(query, record)) continue;
            print_row(output, entity, record);
            if (query->explain != 0)
                print_explain(output, program, entity, query, record, i + 1u);
        }
    }
    free(program);
    return 1;
}
