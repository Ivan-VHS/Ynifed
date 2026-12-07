#include "ynifed.h"

#include <assert.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

static void write_fixture(const char *path, const void *data, size_t size) {
    FILE *file = fopen(path, "wb");
    assert(file != NULL);
    assert(fwrite(data, 1u, size, file) == size);
    assert(fclose(file) == 0);
}

int main(void) {
    YnifedDocument *document = (YnifedDocument *)calloc(1u, sizeof(*document));
    char error[256] = {0};
    assert(document != NULL);
    size_t route[YNIFED_PATH_CAP], route_length = 0u;
    size_t implemented = 0u, partial = 0u, pinned = 0u, specified = 0u, planned = 0u, not_applicable = 0u;
    size_t i;
    assert(ynifed_parse_file("../language/examples/ivan-vhs-federation.yni", document, error, sizeof(error)));
    assert(ynifed_validate(document, error, sizeof(error)));
    assert(document->repository_count == 6u);
    assert(document->link_count == 30u);
    assert(document->contract_count == 15u);
    assert(document->penetration_count == 3u);
    assert(document->limits.bundle_bytes == YNIFED_MAX_BUNDLE_BYTES);
    for (i = 0u; i < document->link_count; ++i) {
        const char *status = document->links[i].maturity;
        if (strcmp(status, "implemented") == 0) implemented++;
        else if (strcmp(status, "partial") == 0) partial++;
        else if (strcmp(status, "source_pinned_only") == 0) pinned++;
        else if (strcmp(status, "specified_only") == 0) specified++;
        else if (strcmp(status, "planned") == 0) planned++;
        else if (strcmp(status, "not_applicable") == 0) not_applicable++;
    }
    assert(implemented == 6u && partial == 2u && pinned == 2u);
    assert(specified == 1u && planned == 4u && not_applicable == 15u);

    assert(ynifed_trace(document, "dak", "pytyliki", 2u, route, YNIFED_PATH_CAP, &route_length));
    assert(route_length == 3u);
    assert(strcmp(document->repositories[route[0]].id, "dak") == 0);
    assert(strcmp(document->repositories[route[1]].id, "reaper") == 0);
    assert(strcmp(document->repositories[route[2]].id, "pytyliki") == 0);
    assert(!ynifed_trace(document, "ventusample", "oplague", 1u, route, YNIFED_PATH_CAP, &route_length));

    /* Hard bounds reject a package budget above 500 MiB. */
    {
        YnifedDocument *invalid = (YnifedDocument *)malloc(sizeof(*invalid));
        assert(invalid != NULL); *invalid = *document;
        invalid->limits.bundle_bytes = YNIFED_MAX_BUNDLE_BYTES + 1u;
        assert(!ynifed_validate(invalid, error, sizeof(error))); free(invalid);
    }
    /* A complete directed matrix cannot silently omit an ordered pair. */
    {
        YnifedDocument *invalid = (YnifedDocument *)malloc(sizeof(*invalid));
        assert(invalid != NULL); *invalid = *document;
        invalid->link_count--;
        assert(!ynifed_validate(invalid, error, sizeof(error))); free(invalid);
    }
    /* Duplicate edges are rejected even when the edge count is unchanged. */
    {
        YnifedDocument *invalid = (YnifedDocument *)malloc(sizeof(*invalid));
        assert(invalid != NULL); *invalid = *document;
        invalid->links[29] = invalid->links[0];
        assert(!ynifed_validate(invalid, error, sizeof(error))); free(invalid);
    }
    /* Effects are an allowlist; no ambient network or write capability exists. */
    {
        YnifedDocument *invalid = (YnifedDocument *)malloc(sizeof(*invalid));
        assert(invalid != NULL); *invalid = *document;
        (void)snprintf(invalid->contracts[0].effects[0], YNIFED_EFFECT_CAP, "network_connect");
        assert(!ynifed_validate(invalid, error, sizeof(error))); free(invalid);
    }
    /* Penetration is a read-only local graph trace, not a remote action. */
    {
        YnifedDocument *invalid = (YnifedDocument *)malloc(sizeof(*invalid));
        assert(invalid != NULL); *invalid = *document;
        (void)snprintf(invalid->penetrations[0].mode, YNIFED_ID_CAP, "write");
        assert(!ynifed_validate(invalid, error, sizeof(error))); free(invalid);
    }

    /* NUL bytes and trailing tokens cannot be hidden from the parser. */
    write_fixture("build/invalid-nul.yni", "federation x version \"1\" {}\0ignored", 37u);
    {
        YnifedDocument *invalid = (YnifedDocument *)calloc(1u, sizeof(*invalid));
        assert(invalid != NULL);
        assert(!ynifed_parse_file("build/invalid-nul.yni", invalid, error, sizeof(error)));
        free(invalid);
    }
    write_fixture("build/invalid-tail.yni", "federation x version \"1\" {} trailing", 36u);
    {
        YnifedDocument *invalid = (YnifedDocument *)calloc(1u, sizeof(*invalid));
        assert(invalid != NULL);
        assert(!ynifed_parse_file("build/invalid-tail.yni", invalid, error, sizeof(error)));
        free(invalid);
    }
    free(document);
    (void)puts("YNIFED_NATIVE_TESTS:PASS");
    return 0;
}
