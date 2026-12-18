#include "ynifed.h"

#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#define CHECK(condition) do { \
    if (!(condition)) { \
        (void)fprintf(stderr, "CHECK failed at %s:%d: %s\\n", __FILE__, __LINE__, #condition); \
        exit(EXIT_FAILURE); \
    } \
} while (0)

static void write_fixture(const char *path, const void *data, size_t size) {
    FILE *file = fopen(path, "wb");
    CHECK(file != NULL);
    CHECK(fwrite(data, 1u, size, file) == size);
    CHECK(fclose(file) == 0);
}

int main(void) {
    YnifedDocument *document = (YnifedDocument *)calloc(1u, sizeof(*document));
    char error[256] = {0};
    CHECK(document != NULL);
    size_t route[YNIFED_PATH_CAP], route_length = 0u;
    size_t implemented = 0u, partial = 0u, pinned = 0u, specified = 0u, planned = 0u, not_applicable = 0u;
    size_t i;
    CHECK(ynifed_parse_file("../language/examples/ivan-vhs-federation.yni", document, error, sizeof(error)));
    CHECK(ynifed_validate(document, error, sizeof(error)));
    /* Public validation rejects hostile counters before indexing fixed arrays. */
    {
        YnifedDocument *invalid = (YnifedDocument *)malloc(sizeof(*invalid));
        CHECK(invalid != NULL); *invalid = *document;
        invalid->contracts[0].effect_count = YNIFED_MAX_CONTRACT_ITEMS + 1u;
        CHECK(!ynifed_validate(invalid, error, sizeof(error))); free(invalid);
    }
    {
        YnifedDocument *invalid = (YnifedDocument *)malloc(sizeof(*invalid));
        CHECK(invalid != NULL); *invalid = *document;
        memset(invalid->repositories[0].id, 'X', sizeof(invalid->repositories[0].id));
        CHECK(!ynifed_validate(invalid, error, sizeof(error))); free(invalid);
    }
    CHECK(!ynifed_trace(document, NULL, "dak", 1u, route, YNIFED_PATH_CAP, &route_length));
    CHECK(!ynifed_trace(document, "dak", "pytyliki", YNIFED_PATH_CAP, route, YNIFED_PATH_CAP, &route_length));
    CHECK(!ynifed_trace(document, "dak", "pytyliki", 2u, route, 0u, &route_length));
    CHECK(route_length == 0u);
    CHECK(document->repository_count == 6u);
    CHECK(document->link_count == 30u);
    CHECK(document->contract_count == 15u);
    CHECK(document->penetration_count == 3u);
    CHECK(document->limits.bundle_bytes == YNIFED_MAX_BUNDLE_BYTES);
    for (i = 0u; i < document->link_count; ++i) {
        const char *status = document->links[i].maturity;
        if (strcmp(status, "implemented") == 0) implemented++;
        else if (strcmp(status, "partial") == 0) partial++;
        else if (strcmp(status, "source_pinned_only") == 0) pinned++;
        else if (strcmp(status, "specified_only") == 0) specified++;
        else if (strcmp(status, "planned") == 0) planned++;
        else if (strcmp(status, "not_applicable") == 0) not_applicable++;
    }
    CHECK(implemented == 6u && partial == 2u && pinned == 2u);
    CHECK(specified == 1u && planned == 4u && not_applicable == 15u);

    CHECK(ynifed_trace(document, "dak", "pytyliki", 2u, route, YNIFED_PATH_CAP, &route_length));
    CHECK(route_length == 3u);
    CHECK(strcmp(document->repositories[route[0]].id, "dak") == 0);
    CHECK(strcmp(document->repositories[route[1]].id, "reaper") == 0);
    CHECK(strcmp(document->repositories[route[2]].id, "pytyliki") == 0);
    CHECK(!ynifed_trace(document, "ventusample", "oplague", 1u, route, YNIFED_PATH_CAP, &route_length));

    /* Hard bounds reject a package budget above 500 MiB. */
    {
        YnifedDocument *invalid = (YnifedDocument *)malloc(sizeof(*invalid));
        CHECK(invalid != NULL); *invalid = *document;
        invalid->limits.bundle_bytes = YNIFED_MAX_BUNDLE_BYTES + 1u;
        CHECK(!ynifed_validate(invalid, error, sizeof(error))); free(invalid);
    }
    /* A complete directed matrix cannot silently omit an ordered pair. */
    {
        YnifedDocument *invalid = (YnifedDocument *)malloc(sizeof(*invalid));
        CHECK(invalid != NULL); *invalid = *document;
        invalid->link_count--;
        CHECK(!ynifed_validate(invalid, error, sizeof(error))); free(invalid);
    }
    /* Duplicate edges are rejected even when the edge count is unchanged. */
    {
        YnifedDocument *invalid = (YnifedDocument *)malloc(sizeof(*invalid));
        CHECK(invalid != NULL); *invalid = *document;
        invalid->links[29] = invalid->links[0];
        CHECK(!ynifed_validate(invalid, error, sizeof(error))); free(invalid);
    }
    /* Effects are an allowlist; no ambient network or write capability exists. */
    {
        YnifedDocument *invalid = (YnifedDocument *)malloc(sizeof(*invalid));
        CHECK(invalid != NULL); *invalid = *document;
        (void)snprintf(invalid->contracts[0].effects[0], YNIFED_EFFECT_CAP, "network_connect");
        CHECK(!ynifed_validate(invalid, error, sizeof(error))); free(invalid);
    }
    /* Penetration declarations are impact traces and must stay read-only. */
    {
        YnifedDocument *invalid = (YnifedDocument *)malloc(sizeof(*invalid));
        CHECK(invalid != NULL); *invalid = *document;
        (void)snprintf(invalid->penetrations[0].mode, YNIFED_ID_CAP, "write");
        CHECK(!ynifed_validate(invalid, error, sizeof(error))); free(invalid);
    }
    /* Invalid UTF-8 must not enter the typed federation model. */
    {
        static const char invalid_utf8[] =
            "federation \"\xc0\xaf\" version \"1\" { }";
        write_fixture("native-invalid-utf8.yni", invalid_utf8, sizeof(invalid_utf8) - 1u);
        CHECK(!ynifed_parse_file("native-invalid-utf8.yni", document, error, sizeof(error)));
        (void)remove("native-invalid-utf8.yni");
    }
    /* Embedded NUL bytes must not truncate source parsing. */
    {
        static const char nul_source[] =
            "federation \"nul\" version \"1\" { }\0ignored";
        write_fixture("native-embedded-nul.yni", nul_source, sizeof(nul_source) - 1u);
        CHECK(!ynifed_parse_file("native-embedded-nul.yni", document, error, sizeof(error)));
        (void)remove("native-embedded-nul.yni");
    }
    /* Duplicate resource blocks are ambiguous and must fail closed. */
    {
        static const char duplicate_limits[] =
            "federation \"duplicate\" version \"1\" {"
            "limits { bundle_bytes 100; max_repositories 1; max_links 1; max_contracts 1; max_depth 1; }"
            "limits { bundle_bytes 100; max_repositories 1; max_links 1; max_contracts 1; max_depth 1; }"
            "}";
        write_fixture("native-duplicate-limits.yni", duplicate_limits, sizeof(duplicate_limits) - 1u);
        CHECK(!ynifed_parse_file("native-duplicate-limits.yni", document, error, sizeof(error)));
        (void)remove("native-duplicate-limits.yni");
    }
    /* Direction and interface identity are both part of the Kaskad boundary. */
    {
        YnifedDocument *invalid = (YnifedDocument *)malloc(sizeof(*invalid));
        CHECK(invalid != NULL); *invalid = *document;
        (void)snprintf(invalid->links[25].interface_id, YNIFED_TEXT_CAP, "reaper.kaskad.math-input.v1");
        CHECK(!ynifed_validate(invalid, error, sizeof(error))); free(invalid);
    }
    /* Transport and maturity must agree: source pins are not runtime integrations. */
    {
        YnifedDocument *invalid = (YnifedDocument *)malloc(sizeof(*invalid));
        CHECK(invalid != NULL); *invalid = *document;
        (void)snprintf(invalid->links[10].transport, YNIFED_ID_CAP, "native-ffi");
        CHECK(!ynifed_validate(invalid, error, sizeof(error))); free(invalid);
    }
    (void)printf("YNIFED_NATIVE_TESTS:PASS\n");
    free(document);
    return 0;
}
