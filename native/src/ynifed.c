#include "ynifed.h"

#include <errno.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#define TOKEN_CAP 1024u
#define ERROR_CAP 256u

typedef enum { TOK_EOF = 0, TOK_WORD, TOK_STRING, TOK_NUMBER, TOK_LBRACE,
               TOK_RBRACE, TOK_SEMI, TOK_ARROW } TokenKind;

typedef struct {
    TokenKind kind;
    char text[TOKEN_CAP];
    size_t line;
    size_t column;
} Token;

typedef struct {
    const char *source;
    size_t length;
    size_t offset;
    size_t line;
    size_t column;
    Token token;
    char *error;
    size_t error_capacity;
} Parser;

static void set_error(char *out, size_t capacity, const char *message) {
    if (out != NULL && capacity > 0u) {
        (void)snprintf(out, capacity, "%s", message != NULL ? message : "unknown error");
    }
}

static int ascii_space(unsigned char c) {
    return c == (unsigned char)' ' || c == (unsigned char)'\t' || c == (unsigned char)'\n' ||
           c == (unsigned char)'\r' || c == (unsigned char)'\v' || c == (unsigned char)'\f';
}

static int ascii_digit(unsigned char c) { return c >= (unsigned char)'0' && c <= (unsigned char)'9'; }
static int ascii_alpha(unsigned char c) {
    return (c >= (unsigned char)'A' && c <= (unsigned char)'Z') ||
           (c >= (unsigned char)'a' && c <= (unsigned char)'z');
}
static int ascii_alnum(unsigned char c) { return ascii_alpha(c) || ascii_digit(c); }

static int fixed_string(const char *value, size_t capacity) {
    return value != NULL && capacity > 0u && memchr(value, '\0', capacity) != NULL;
}

static int parser_error(Parser *parser, const char *message) {
    if (parser != NULL && parser->error != NULL && parser->error_capacity > 0u) {
        (void)snprintf(parser->error, parser->error_capacity,
                       "line %zu, column %zu: %s",
                       parser->token.line, parser->token.column, message);
    }
    return 0;
}

static char peek_char(const Parser *parser) {
    return parser->offset < parser->length ? parser->source[parser->offset] : '\0';
}

static char take_char(Parser *parser) {
    char c = peek_char(parser);
    if (c != '\0') {
        parser->offset++;
        if (c == '\n') {
            parser->line++;
            parser->column = 1u;
        } else {
            parser->column++;
        }
    }
    return c;
}

static int append_token_char(Parser *parser, size_t *used, char c) {
    if (*used + 1u >= sizeof(parser->token.text)) {
        return parser_error(parser, "token exceeds 1023 bytes");
    }
    parser->token.text[(*used)++] = c;
    parser->token.text[*used] = '\0';
    return 1;
}

static int lex_next(Parser *parser) {
    char c;
    size_t used = 0u;
    parser->token.text[0] = '\0';
    for (;;) {
        c = peek_char(parser);
        if (c == '\0') break;
        if (ascii_space((unsigned char)c)) {
            (void)take_char(parser);
            continue;
        }
        if (c == '#') {
            while (peek_char(parser) != '\0' && peek_char(parser) != '\n') (void)take_char(parser);
            continue;
        }
        if (c == '/' && parser->offset + 1u < parser->length && parser->source[parser->offset + 1u] == '/') {
            (void)take_char(parser); (void)take_char(parser);
            while (peek_char(parser) != '\0' && peek_char(parser) != '\n') (void)take_char(parser);
            continue;
        }
        break;
    }
    parser->token.line = parser->line;
    parser->token.column = parser->column;
    c = take_char(parser);
    if (c == '\0') { parser->token.kind = TOK_EOF; return 1; }
    if (c == '{') { parser->token.kind = TOK_LBRACE; return 1; }
    if (c == '}') { parser->token.kind = TOK_RBRACE; return 1; }
    if (c == ';') { parser->token.kind = TOK_SEMI; return 1; }
    if (c == '-' && peek_char(parser) == '>') {
        (void)take_char(parser); parser->token.kind = TOK_ARROW; return 1;
    }
    if (c == '"') {
        parser->token.kind = TOK_STRING;
        while ((c = take_char(parser)) != '\0' && c != '"') {
            if (c == '\\') {
                c = take_char(parser);
                if (c == '\0') return parser_error(parser, "unterminated string escape");
                if (c == 'n') c = '\n';
                else if (c == 't') c = '\t';
                else if (c != '\\' && c != '"') return parser_error(parser, "unsupported string escape");
            }
            if ((unsigned char)c < 0x20u && c != '\n' && c != '\t')
                return parser_error(parser, "control character in string");
            if (!append_token_char(parser, &used, c)) return 0;
        }
        if (c != '"') return parser_error(parser, "unterminated string");
        return 1;
    }
    if (ascii_digit((unsigned char)c)) {
        parser->token.kind = TOK_NUMBER;
        if (!append_token_char(parser, &used, c)) return 0;
        while (ascii_digit((unsigned char)peek_char(parser))) {
            if (!append_token_char(parser, &used, take_char(parser))) return 0;
        }
        return 1;
    }
    if (ascii_alpha((unsigned char)c) || c == '_') {
        parser->token.kind = TOK_WORD;
        if (!append_token_char(parser, &used, c)) return 0;
        while (ascii_alnum((unsigned char)peek_char(parser)) || peek_char(parser) == '_' ||
               peek_char(parser) == '-' || peek_char(parser) == '.') {
            if (!append_token_char(parser, &used, take_char(parser))) return 0;
        }
        return 1;
    }
    return parser_error(parser, "unexpected character");
}

static int next(Parser *p) { return lex_next(p); }

static int expect_kind(Parser *p, TokenKind kind, const char *description) {
    if (p->token.kind != kind) return parser_error(p, description);
    return next(p);
}

static int expect_word(Parser *p, const char *word) {
    if (p->token.kind != TOK_WORD || strcmp(p->token.text, word) != 0)
        return parser_error(p, "unexpected keyword");
    return next(p);
}

static int valid_utf8(const unsigned char *text, size_t length)
{
    size_t index = 0u;
    if (text == NULL) return 0;
    while (index < length) {
        const unsigned char first = text[index];
        if (first <= 0x7fu) {
            ++index;
        } else if (first >= 0xc2u && first <= 0xdfu) {
            if (index + 1u >= length || text[index + 1u] < 0x80u ||
                text[index + 1u] > 0xbfu) return 0;
            index += 2u;
        } else if (first == 0xe0u) {
            if (index + 2u >= length || text[index + 1u] < 0xa0u ||
                text[index + 1u] > 0xbfu || text[index + 2u] < 0x80u ||
                text[index + 2u] > 0xbfu) return 0;
            index += 3u;
        } else if ((first >= 0xe1u && first <= 0xecu) ||
                   (first >= 0xeeu && first <= 0xefu)) {
            if (index + 2u >= length || text[index + 1u] < 0x80u ||
                text[index + 1u] > 0xbfu || text[index + 2u] < 0x80u ||
                text[index + 2u] > 0xbfu) return 0;
            index += 3u;
        } else if (first == 0xedu) {
            if (index + 2u >= length || text[index + 1u] < 0x80u ||
                text[index + 1u] > 0x9fu || text[index + 2u] < 0x80u ||
                text[index + 2u] > 0xbfu) return 0;
            index += 3u;
        } else if (first == 0xf0u) {
            if (index + 3u >= length || text[index + 1u] < 0x90u ||
                text[index + 1u] > 0xbfu || text[index + 2u] < 0x80u ||
                text[index + 2u] > 0xbfu || text[index + 3u] < 0x80u ||
                text[index + 3u] > 0xbfu) return 0;
            index += 4u;
        } else if (first >= 0xf1u && first <= 0xf3u) {
            if (index + 3u >= length || text[index + 1u] < 0x80u ||
                text[index + 1u] > 0xbfu || text[index + 2u] < 0x80u ||
                text[index + 2u] > 0xbfu || text[index + 3u] < 0x80u ||
                text[index + 3u] > 0xbfu) return 0;
            index += 4u;
        } else if (first == 0xf4u) {
            if (index + 3u >= length || text[index + 1u] < 0x80u ||
                text[index + 1u] > 0x8fu || text[index + 2u] < 0x80u ||
                text[index + 2u] > 0xbfu || text[index + 3u] < 0x80u ||
                text[index + 3u] > 0xbfu) return 0;
            index += 4u;
        } else {
            return 0;
        }
    }
    return 1;
}

static int read_text(Parser *p, char *out, size_t capacity, const char *description) {
    size_t length;
    if (out == NULL || capacity == 0u || p->token.kind != TOK_STRING)
        return parser_error(p, description);
    length = strlen(p->token.text);
    if (length == 0u || length >= capacity) return parser_error(p, "string is empty or exceeds field capacity");
    if (!valid_utf8((const unsigned char *)p->token.text, length))
        return parser_error(p, "string is not valid UTF-8");
    (void)memcpy(out, p->token.text, length + 1u);
    return next(p);
}

static int read_number(Parser *p, uint64_t *out) {
    char *end = NULL;
    unsigned long long value;
    if (p->token.kind != TOK_NUMBER) return parser_error(p, "expected unsigned integer");
    errno = 0;
    value = strtoull(p->token.text, &end, 10);
    if (errno != 0 || end == p->token.text || *end != '\0') return parser_error(p, "integer is out of range");
    if (value > UINT64_MAX) return parser_error(p, "integer exceeds uint64 range");
    *out = (uint64_t)value;
    return next(p);
}

static int read_semicolon(Parser *p) { return expect_kind(p, TOK_SEMI, "expected ';'"); }
static int read_open(Parser *p) { return expect_kind(p, TOK_LBRACE, "expected '{'"); }
static int read_close(Parser *p) { return expect_kind(p, TOK_RBRACE, "expected '}'"); }

static int parse_limits(Parser *p, YnifedDocument *doc) {
    uint64_t value;
    unsigned seen = 0u;
    if (!read_open(p)) return 0;
    while (p->token.kind != TOK_RBRACE && p->token.kind != TOK_EOF) {
        if (p->token.kind != TOK_WORD) return parser_error(p, "expected limit name");
        if (strcmp(p->token.text, "bundle_bytes") == 0) {
            if ((seen & 1u) != 0u) return parser_error(p, "duplicate bundle_bytes limit");
            seen |= 1u;
            if (!next(p) || !read_number(p, &doc->limits.bundle_bytes) || !read_semicolon(p)) return 0;
        } else if (strcmp(p->token.text, "max_repositories") == 0) {
            if ((seen & 2u) != 0u) return parser_error(p, "duplicate max_repositories limit");
            seen |= 2u;
            if (!next(p) || !read_number(p, &value) || value > UINT32_MAX) return parser_error(p, "invalid max_repositories");
            doc->limits.max_repositories = (uint32_t)value;
            if (!read_semicolon(p)) return 0;
        } else if (strcmp(p->token.text, "max_links") == 0) {
            if ((seen & 4u) != 0u) return parser_error(p, "duplicate max_links limit");
            seen |= 4u;
            if (!next(p) || !read_number(p, &value) || value > UINT32_MAX) return parser_error(p, "invalid max_links");
            doc->limits.max_links = (uint32_t)value;
            if (!read_semicolon(p)) return 0;
        } else if (strcmp(p->token.text, "max_contracts") == 0) {
            if ((seen & 8u) != 0u) return parser_error(p, "duplicate max_contracts limit");
            seen |= 8u;
            if (!next(p) || !read_number(p, &value) || value > UINT32_MAX) return parser_error(p, "invalid max_contracts");
            doc->limits.max_contracts = (uint32_t)value;
            if (!read_semicolon(p)) return 0;
        } else if (strcmp(p->token.text, "max_depth") == 0) {
            if ((seen & 16u) != 0u) return parser_error(p, "duplicate max_depth limit");
            seen |= 16u;
            if (!next(p) || !read_number(p, &value) || value > UINT32_MAX) return parser_error(p, "invalid max_depth");
            doc->limits.max_depth = (uint32_t)value;
            if (!read_semicolon(p)) return 0;
        } else {
            return parser_error(p, "unknown limit name");
        }
    }
    if (seen != 31u) return parser_error(p, "all five resource limits are required");
    return read_close(p);
}

static int parse_repository(Parser *p, YnifedDocument *doc) {
    YnifedRepository *r;
    if (doc->repository_count >= YNIFED_MAX_REPOSITORIES) return parser_error(p, "repository hard limit exceeded");
    r = &doc->repositories[doc->repository_count];
    if (!read_text(p, r->id, sizeof(r->id), "expected repository ID string") ||
        !expect_word(p, "url") || !read_text(p, r->url, sizeof(r->url), "expected repository URL") ||
        !expect_word(p, "role") || !read_text(p, r->role, sizeof(r->role), "expected repository role") ||
        !read_semicolon(p)) return 0;
    doc->repository_count++;
    return 1;
}

static int parse_link(Parser *p, YnifedDocument *doc) {
    YnifedLink *link;
    if (doc->link_count >= YNIFED_MAX_LINKS) return parser_error(p, "link hard limit exceeded");
    link = &doc->links[doc->link_count];
    if (!read_text(p, link->source, sizeof(link->source), "expected source repository") ||
        !expect_kind(p, TOK_ARROW, "expected '->'") ||
        !read_text(p, link->target, sizeof(link->target), "expected target repository") ||
        !expect_word(p, "transport") || !read_text(p, link->transport, sizeof(link->transport), "expected transport") ||
        !expect_word(p, "interface") || !read_text(p, link->interface_id, sizeof(link->interface_id), "expected interface ID") ||
        !expect_word(p, "maturity") || !read_text(p, link->maturity, sizeof(link->maturity), "expected maturity") ||
        !read_semicolon(p)) return 0;
    doc->link_count++;
    return 1;
}

static int parse_contract(Parser *p, YnifedDocument *doc) {
    YnifedContract *c;
    if (doc->contract_count >= YNIFED_MAX_CONTRACTS) return parser_error(p, "contract hard limit exceeded");
    c = &doc->contracts[doc->contract_count];
    if (!read_text(p, c->id, sizeof(c->id), "expected contract ID") ||
        !expect_word(p, "from") || !read_text(p, c->source, sizeof(c->source), "expected contract source") ||
        !expect_word(p, "to") || !read_text(p, c->target, sizeof(c->target), "expected contract target") ||
        !expect_word(p, "version") || !read_text(p, c->version, sizeof(c->version), "expected contract version") ||
        !expect_word(p, "status") || !read_text(p, c->status, sizeof(c->status), "expected contract status") ||
        !read_open(p)) return 0;
    while (p->token.kind != TOK_RBRACE && p->token.kind != TOK_EOF) {
        if (p->token.kind != TOK_WORD) return parser_error(p, "expected contract clause");
        if (strcmp(p->token.text, "requires") == 0) {
            if (c->require_count >= YNIFED_MAX_CONTRACT_ITEMS) return parser_error(p, "too many requires clauses");
            if (!next(p) || !read_text(p, c->requires[c->require_count], YNIFED_TEXT_CAP, "expected requires string") || !read_semicolon(p)) return 0;
            c->require_count++;
        } else if (strcmp(p->token.text, "ensures") == 0) {
            if (c->ensure_count >= YNIFED_MAX_CONTRACT_ITEMS) return parser_error(p, "too many ensures clauses");
            if (!next(p) || !read_text(p, c->ensures[c->ensure_count], YNIFED_TEXT_CAP, "expected ensures string") || !read_semicolon(p)) return 0;
            c->ensure_count++;
        } else if (strcmp(p->token.text, "effect") == 0) {
            if (c->effect_count >= YNIFED_MAX_CONTRACT_ITEMS) return parser_error(p, "too many effect clauses");
            if (!next(p) || !read_text(p, c->effects[c->effect_count], YNIFED_EFFECT_CAP, "expected effect string") || !read_semicolon(p)) return 0;
            c->effect_count++;
        } else {
            return parser_error(p, "unknown contract clause");
        }
    }
    if (!read_close(p)) return 0;
    doc->contract_count++;
    return 1;
}

static int parse_penetration(Parser *p, YnifedDocument *doc) {
    YnifedPenetration *item;
    uint64_t depth;
    if (doc->penetration_count >= YNIFED_MAX_PENETRATIONS) return parser_error(p, "penetration hard limit exceeded");
    item = &doc->penetrations[doc->penetration_count];
    if (!read_text(p, item->id, sizeof(item->id), "expected penetration ID") ||
        !expect_word(p, "from") || !read_text(p, item->source, sizeof(item->source), "expected penetration source") ||
        !expect_word(p, "to") || !read_text(p, item->target, sizeof(item->target), "expected penetration target") ||
        !expect_word(p, "max_depth") || !read_number(p, &depth) || depth > UINT32_MAX) return parser_error(p, "invalid penetration depth");
    item->max_depth = (uint32_t)depth;
    if (!expect_word(p, "mode") || !read_text(p, item->mode, sizeof(item->mode), "expected penetration mode") ||
        !read_semicolon(p)) return 0;
    doc->penetration_count++;
    return 1;
}

static int read_file(const char *path, char **buffer, size_t *length, char *error, size_t error_capacity) {
    FILE *file;
    long end;
    size_t count;
    char *data;
    if (buffer != NULL) *buffer = NULL;
    if (length != NULL) *length = 0u;
    if (path == NULL || buffer == NULL || length == NULL) { set_error(error, error_capacity, "invalid file arguments"); return 0; }
    file = fopen(path, "rb");
    if (file == NULL) { set_error(error, error_capacity, "cannot open source file"); return 0; }
    if (fseek(file, 0L, SEEK_END) != 0 || (end = ftell(file)) < 0L || (uint64_t)end > YNIFED_MAX_SOURCE_BYTES) {
        (void)fclose(file); set_error(error, error_capacity, "source exceeds 8 MiB or cannot be sized"); return 0;
    }
    if (fseek(file, 0L, SEEK_SET) != 0) { (void)fclose(file); set_error(error, error_capacity, "cannot rewind source file"); return 0; }
    data = (char *)malloc((size_t)end + 1u);
    if (data == NULL) { (void)fclose(file); set_error(error, error_capacity, "out of memory"); return 0; }
    count = fread(data, 1u, (size_t)end, file);
    if (count != (size_t)end || ferror(file)) {
        free(data); (void)fclose(file); set_error(error, error_capacity, "source read failed"); return 0;
    }
    if (fclose(file) != 0) { free(data); set_error(error, error_capacity, "source close failed"); return 0; }
    if (memchr(data, '\0', count) != NULL) {
        free(data); set_error(error, error_capacity, "embedded NUL byte in source"); return 0;
    }
    data[count] = '\0';
    *buffer = data; *length = count;
    return 1;
}

int ynifed_parse_file(const char *path, YnifedDocument *document, char *error, size_t error_capacity) {
    char *source = NULL;
    size_t length = 0u;
    Parser p;
    int ok = 0;
    int limits_seen = 0;
    if (error != NULL && error_capacity > 0u) error[0] = '\0';
    if (document == NULL) { set_error(error, error_capacity, "document is null"); return 0; }
    (void)memset(document, 0, sizeof(*document));
    if (!read_file(path, &source, &length, error, error_capacity)) return 0;
    (void)memset(&p, 0, sizeof(p));
    p.source = source; p.length = length; p.line = 1u; p.column = 1u;
    p.error = error; p.error_capacity = error_capacity;
    if (!next(&p) || !expect_word(&p, "federation") ||
        !read_text(&p, document->name, sizeof(document->name), "expected federation name") ||
        !expect_word(&p, "version") ||
        !read_text(&p, document->version, sizeof(document->version), "expected federation version") ||
        !read_open(&p)) goto done;
    while (p.token.kind != TOK_RBRACE && p.token.kind != TOK_EOF) {
        if (p.token.kind != TOK_WORD) { (void)parser_error(&p, "expected top-level declaration"); goto done; }
        if (strcmp(p.token.text, "matrix") == 0) {
            if (!next(&p) || !expect_word(&p, "directed_complete") || !read_semicolon(&p)) goto done;
            if (document->complete_matrix) { (void)parser_error(&p, "duplicate matrix declaration"); goto done; }
            document->complete_matrix = 1;
        }
        else if (strcmp(p.token.text, "limits") == 0) {
            if (limits_seen) { (void)parser_error(&p, "duplicate limits block"); goto done; }
            limits_seen = 1;
            if (!next(&p) || !parse_limits(&p, document)) goto done;
        }
        else if (strcmp(p.token.text, "repository") == 0) { if (!next(&p) || !parse_repository(&p, document)) goto done; }
        else if (strcmp(p.token.text, "link") == 0) { if (!next(&p) || !parse_link(&p, document)) goto done; }
        else if (strcmp(p.token.text, "contract") == 0) { if (!next(&p) || !parse_contract(&p, document)) goto done; }
        else if (strcmp(p.token.text, "penetration") == 0) { if (!next(&p) || !parse_penetration(&p, document)) goto done; }
        else { (void)parser_error(&p, "unknown top-level declaration"); goto done; }
    }
    if (!read_close(&p)) goto done;
    if (p.token.kind != TOK_EOF) { (void)parser_error(&p, "trailing tokens after federation block"); goto done; }
    ok = 1;
done:
    free(source);
    if (!ok) (void)memset(document, 0, sizeof(*document));
    if (!ok && error != NULL && error_capacity > 0u && error[0] == '\0') set_error(error, error_capacity, "parse failed");
    return ok;
}

static int valid_id(const char *s) {
    size_t i;
    if (s == NULL || *s == '\0') return 0;
    for (i = 0u; s[i] != '\0'; ++i) {
        unsigned char c = (unsigned char)s[i];
        if (!(ascii_alnum(c) || c == '_' || c == '-' || c == '.')) return 0;
    }
    return 1;
}

static int valid_status(const char *s) {
    return strcmp(s, "implemented") == 0 || strcmp(s, "partial") == 0 ||
           strcmp(s, "source_pinned_only") == 0 || strcmp(s, "specified_only") == 0 ||
           strcmp(s, "planned") == 0 || strcmp(s, "not_applicable") == 0;
}

static int repository_index(const YnifedDocument *d, const char *id) {
    size_t i;
    if (d == NULL || id == NULL) return -1;
    for (i = 0u; i < d->repository_count; ++i) if (strcmp(d->repositories[i].id, id) == 0) return (int)i;
    return -1;
}

static int link_index(const YnifedDocument *d, const char *source, const char *target) {
    size_t i;
    if (d == NULL || source == NULL || target == NULL) return -1;
    for (i = 0u; i < d->link_count; ++i)
        if (strcmp(d->links[i].source, source) == 0 && strcmp(d->links[i].target, target) == 0) return (int)i;
    return -1;
}

static int valid_effect(const char *effect) {
    return strcmp(effect, "read_only") == 0 || strcmp(effect, "bounded_json") == 0 ||
           strcmp(effect, "native_ffi_opt_in") == 0 || strcmp(effect, "git_pin_read_only") == 0 ||
           strcmp(effect, "artifact_only") == 0;
}

int ynifed_trace(const YnifedDocument *d, const char *source_id, const char *target_id,
                 size_t max_depth, size_t *route, size_t route_capacity, size_t *route_length) {
    size_t queue[YNIFED_MAX_REPOSITORIES];
    size_t previous[YNIFED_MAX_REPOSITORIES];
    size_t distance[YNIFED_MAX_REPOSITORIES];
    size_t head = 0u, tail = 0u, i;
    int source, target;
    if (route_length == NULL) return 0;
    *route_length = 0u;
    if (d == NULL || route == NULL || source_id == NULL || target_id == NULL ||
        d->repository_count == 0u || d->repository_count > YNIFED_MAX_REPOSITORIES ||
        d->link_count > YNIFED_MAX_LINKS || max_depth > YNIFED_MAX_TRACE_DEPTH) return 0;
    for (i = 0u; i < d->repository_count; ++i)
        if (!fixed_string(d->repositories[i].id, sizeof(d->repositories[i].id))) return 0;
    for (i = 0u; i < d->link_count; ++i)
        if (!fixed_string(d->links[i].source, sizeof(d->links[i].source)) ||
            !fixed_string(d->links[i].target, sizeof(d->links[i].target)) ||
            !fixed_string(d->links[i].transport, sizeof(d->links[i].transport))) return 0;
    source = repository_index(d, source_id); target = repository_index(d, target_id);
    if (source < 0 || target < 0) return 0;
    for (i = 0u; i < d->repository_count; ++i) { previous[i] = SIZE_MAX; distance[i] = SIZE_MAX; }
    distance[(size_t)source] = 0u; queue[tail++] = (size_t)source;
    while (head < tail) {
        size_t current = queue[head++];
        if (current == (size_t)target) break;
        if (distance[current] >= max_depth) continue;
        for (i = 0u; i < d->link_count; ++i) {
            const YnifedLink *edge = &d->links[i];
            int next_index;
            if (strcmp(edge->source, d->repositories[current].id) != 0 || strcmp(edge->transport, "none") == 0) continue;
            next_index = repository_index(d, edge->target);
            if (next_index < 0 || distance[(size_t)next_index] != SIZE_MAX) continue;
            distance[(size_t)next_index] = distance[current] + 1u;
            previous[(size_t)next_index] = current;
            queue[tail++] = (size_t)next_index;
        }
    }
    if (distance[(size_t)target] == SIZE_MAX) return 0;
    {
        size_t reverse[YNIFED_MAX_REPOSITORIES], count = 0u, cursor = (size_t)target;
        while (cursor != SIZE_MAX && count < YNIFED_MAX_REPOSITORIES) {
            reverse[count++] = cursor;
            if (cursor == (size_t)source) break;
            cursor = previous[cursor];
        }
        if (count == 0u || reverse[count - 1u] != (size_t)source || count > route_capacity) return 0;
        for (i = 0u; i < count; ++i) route[i] = reverse[count - 1u - i];
        *route_length = count;
    }
    return 1;
}

int ynifed_validate(const YnifedDocument *d, char *error, size_t error_capacity) {
    size_t i, j;
    size_t route[YNIFED_PATH_CAP], route_length = 0u;
    if (d == NULL) { set_error(error, error_capacity, "document is null"); return 0; }
    if (!valid_id(d->name) || !valid_id(d->version)) { set_error(error, error_capacity, "invalid federation identity/version"); return 0; }
    if (d->limits.bundle_bytes == 0u || d->limits.bundle_bytes > YNIFED_MAX_BUNDLE_BYTES ||
        d->limits.max_repositories == 0u || d->limits.max_repositories > YNIFED_MAX_REPOSITORIES ||
        d->limits.max_links == 0u || d->limits.max_links > YNIFED_MAX_LINKS ||
        d->limits.max_contracts > YNIFED_MAX_CONTRACTS || d->limits.max_depth == 0u ||
        d->limits.max_depth > YNIFED_MAX_TRACE_DEPTH) {
        set_error(error, error_capacity, "resource limits are invalid or exceed native hard bounds"); return 0;
    }
    if (d->repository_count == 0u || d->repository_count > d->limits.max_repositories ||
        d->link_count > d->limits.max_links || d->contract_count > d->limits.max_contracts ||
        d->penetration_count > YNIFED_MAX_PENETRATIONS || d->complete_matrix < 0 || d->complete_matrix > 1) {
        set_error(error, error_capacity, "declared counts or matrix flag exceed bounds"); return 0;
    }
    if (!fixed_string(d->name, sizeof(d->name)) || !fixed_string(d->version, sizeof(d->version))) {
        set_error(error, error_capacity, "federation strings are not terminated"); return 0;
    }
    for (i = 0u; i < d->repository_count; ++i) {
        const YnifedRepository *r = &d->repositories[i];
        if (!fixed_string(r->id, sizeof(r->id)) || !fixed_string(r->url, sizeof(r->url)) || !fixed_string(r->role, sizeof(r->role))) {
            set_error(error, error_capacity, "repository string is not terminated"); return 0;
        }
    }
    for (i = 0u; i < d->link_count; ++i) {
        const YnifedLink *e = &d->links[i];
        if (!fixed_string(e->source, sizeof(e->source)) || !fixed_string(e->target, sizeof(e->target)) ||
            !fixed_string(e->transport, sizeof(e->transport)) || !fixed_string(e->interface_id, sizeof(e->interface_id)) ||
            !fixed_string(e->maturity, sizeof(e->maturity))) {
            set_error(error, error_capacity, "link string is not terminated"); return 0;
        }
    }
    for (i = 0u; i < d->contract_count; ++i) {
        const YnifedContract *c = &d->contracts[i];
        if (c->require_count > YNIFED_MAX_CONTRACT_ITEMS || c->ensure_count > YNIFED_MAX_CONTRACT_ITEMS ||
            c->effect_count > YNIFED_MAX_CONTRACT_ITEMS || !fixed_string(c->id, sizeof(c->id)) ||
            !fixed_string(c->source, sizeof(c->source)) || !fixed_string(c->target, sizeof(c->target)) ||
            !fixed_string(c->version, sizeof(c->version)) || !fixed_string(c->status, sizeof(c->status))) {
            set_error(error, error_capacity, "contract counts or strings exceed bounds"); return 0;
        }
        for (j = 0u; j < c->require_count; ++j) if (!fixed_string(c->requires[j], sizeof(c->requires[j]))) {
            set_error(error, error_capacity, "requires string is not terminated"); return 0;
        }
        for (j = 0u; j < c->ensure_count; ++j) if (!fixed_string(c->ensures[j], sizeof(c->ensures[j]))) {
            set_error(error, error_capacity, "ensures string is not terminated"); return 0;
        }
        for (j = 0u; j < c->effect_count; ++j) if (!fixed_string(c->effects[j], sizeof(c->effects[j]))) {
            set_error(error, error_capacity, "effect string is not terminated"); return 0;
        }
    }
    for (i = 0u; i < d->penetration_count; ++i) {
        const YnifedPenetration *p = &d->penetrations[i];
        if (!fixed_string(p->id, sizeof(p->id)) || !fixed_string(p->source, sizeof(p->source)) ||
            !fixed_string(p->target, sizeof(p->target)) || !fixed_string(p->mode, sizeof(p->mode))) {
            set_error(error, error_capacity, "penetration string is not terminated"); return 0;
        }
    }
    for (i = 0u; i < d->repository_count; ++i) {
        const YnifedRepository *r = &d->repositories[i];
        if (!valid_id(r->id) || strlen(r->url) <= 19u || strncmp(r->url, "https://github.com/", 19u) != 0 || !valid_id(r->role)) {
            set_error(error, error_capacity, "repository identity, URL or role is invalid"); return 0;
        }
        for (j = i + 1u; j < d->repository_count; ++j)
            if (strcmp(r->id, d->repositories[j].id) == 0) { set_error(error, error_capacity, "duplicate repository ID"); return 0; }
    }
    for (i = 0u; i < d->link_count; ++i) {
        const YnifedLink *e = &d->links[i];
        if (repository_index(d, e->source) < 0 || repository_index(d, e->target) < 0 ||
            strcmp(e->source, e->target) == 0 || !valid_id(e->transport) ||
            !valid_id(e->interface_id) || !valid_status(e->maturity)) {
            set_error(error, error_capacity, "link endpoint, identity or maturity is invalid"); return 0;
        }
        if (strcmp(e->transport, "none") != 0 && strcmp(e->transport, "bounded-json") != 0 &&
            strcmp(e->transport, "native-ffi") != 0 && strcmp(e->transport, "git-submodule-pin") != 0 &&
            strcmp(e->transport, "mathematical-artifact") != 0 &&
            strcmp(e->transport, "reaper-language-contract") != 0) {
            set_error(error, error_capacity, "unsupported transport type"); return 0;
        }
        for (j = i + 1u; j < d->link_count; ++j)
            if (strcmp(e->source, d->links[j].source) == 0 && strcmp(e->target, d->links[j].target) == 0) {
                set_error(error, error_capacity, "duplicate directed repository link"); return 0;
            }
        if (strcmp(e->transport, "none") == 0) {
            if (strcmp(e->interface_id, "not-applicable.v1") != 0 || strcmp(e->maturity, "not_applicable") != 0) {
                set_error(error, error_capacity, "absent link must use not-applicable.v1 and not_applicable"); return 0;
            }
        } else {
            if (strcmp(e->interface_id, "not-applicable.v1") == 0 || strcmp(e->maturity, "not_applicable") == 0) {
                set_error(error, error_capacity, "declared link cannot be marked not-applicable"); return 0;
            }
            if (strcmp(e->transport, "git-submodule-pin") == 0 && strcmp(e->maturity, "source_pinned_only") != 0) {
                set_error(error, error_capacity, "a source pin is not an implemented integration"); return 0;
            }
            if (strcmp(e->maturity, "source_pinned_only") == 0 && strcmp(e->transport, "git-submodule-pin") != 0) {
                set_error(error, error_capacity, "source_pinned_only requires git-submodule-pin transport"); return 0;
            }
        }
        if (strcmp(e->transport, "mathematical-artifact") == 0) {
            int kaskad_to_reaper = strcmp(e->source, "kaskad") == 0 && strcmp(e->target, "reaper") == 0 &&
                                  strcmp(e->interface_id, "kaskad.reaper.math-evidence.v1") == 0;
            int reaper_to_kaskad = strcmp(e->source, "reaper") == 0 && strcmp(e->target, "kaskad") == 0 &&
                                  strcmp(e->interface_id, "reaper.kaskad.math-input.v1") == 0;
            if (!kaskad_to_reaper && !reaper_to_kaskad) {
                set_error(error, error_capacity, "Kaskad links are restricted to direction-specific Reaper mathematical artifacts"); return 0;
            }
        }
        if ((strcmp(e->source, "kaskad") == 0 || strcmp(e->target, "kaskad") == 0) &&
            strcmp(e->transport, "none") != 0 && strcmp(e->transport, "mathematical-artifact") != 0) {
            set_error(error, error_capacity, "Kaskad cannot gain runtime, native ABI or hardware dependencies"); return 0;
        }
    }
    if (d->complete_matrix) {
        if (d->link_count != d->repository_count * (d->repository_count - 1u)) {
            set_error(error, error_capacity, "directed_complete matrix has missing or extra links"); return 0;
        }
        for (i = 0u; i < d->repository_count; ++i) {
            for (j = 0u; j < d->repository_count; ++j) {
                if (i != j && link_index(d, d->repositories[i].id, d->repositories[j].id) < 0) {
                    set_error(error, error_capacity, "directed_complete matrix is missing an ordered pair"); return 0;
                }
            }
        }
    }
    for (i = 0u; i < d->contract_count; ++i) {
        const YnifedContract *c = &d->contracts[i];
        if (!valid_id(c->id) || !valid_id(c->version) || !valid_status(c->status) ||
            repository_index(d, c->source) < 0 || repository_index(d, c->target) < 0 ||
            link_index(d, c->source, c->target) < 0 || c->require_count == 0u || c->ensure_count == 0u || c->effect_count == 0u) {
            set_error(error, error_capacity, "contract identity, endpoints or clauses are incomplete"); return 0;
        }
        {
            const YnifedLink *edge = &d->links[(size_t)link_index(d, c->source, c->target)];
            if (strcmp(c->status, edge->maturity) != 0 || strcmp(edge->transport, "none") == 0) {
                set_error(error, error_capacity, "contract status must match a declared non-empty link"); return 0;
            }
            if ((strcmp(edge->transport, "native-ffi") == 0 && strcmp(c->effects[0], "native_ffi_opt_in") != 0) ||
                (strcmp(edge->transport, "git-submodule-pin") == 0 && strcmp(c->effects[0], "git_pin_read_only") != 0) ||
                (strcmp(edge->transport, "mathematical-artifact") == 0 && strcmp(c->effects[0], "artifact_only") != 0) ||
                (strcmp(edge->transport, "bounded-json") == 0 && strcmp(c->effects[0], "bounded_json") != 0) ||
                (strcmp(edge->transport, "reaper-language-contract") == 0 && strcmp(c->effects[0], "read_only") != 0)) {
                set_error(error, error_capacity, "contract effect does not match its transport boundary"); return 0;
            }
        }
        for (j = i + 1u; j < d->contract_count; ++j)
            if (strcmp(c->id, d->contracts[j].id) == 0) { set_error(error, error_capacity, "duplicate contract ID"); return 0; }
        for (j = 0u; j < c->effect_count; ++j)
            if (!valid_effect(c->effects[j])) { set_error(error, error_capacity, "contract declares an unsupported host effect"); return 0; }
    }
    for (i = 0u; i < d->link_count; ++i) {
        if (strcmp(d->links[i].transport, "none") != 0) {
            int found = 0;
            for (j = 0u; j < d->contract_count; ++j)
                if (strcmp(d->links[i].source, d->contracts[j].source) == 0 &&
                    strcmp(d->links[i].target, d->contracts[j].target) == 0) { found = 1; break; }
            if (!found) { set_error(error, error_capacity, "every non-empty link requires an explicit contract"); return 0; }
        }
    }
    for (i = 0u; i < d->penetration_count; ++i) {
        const YnifedPenetration *p = &d->penetrations[i];
        if (!valid_id(p->id) || strcmp(p->mode, "read_only") != 0 || p->max_depth == 0u ||
            p->max_depth > d->limits.max_depth ||
            !ynifed_trace(d, p->source, p->target, p->max_depth, route, YNIFED_PATH_CAP, &route_length)) {
            set_error(error, error_capacity, "penetration must be a reachable, bounded, read_only route"); return 0;
        }
        for (j = i + 1u; j < d->penetration_count; ++j)
            if (strcmp(p->id, d->penetrations[j].id) == 0) { set_error(error, error_capacity, "duplicate penetration ID"); return 0; }
    }
    if (error != NULL && error_capacity > 0u) error[0] = '\0';
    return 1;
}
