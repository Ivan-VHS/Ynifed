#include "ynifed.h"

#include <stdio.h>
#include <stdlib.h>
#include <string.h>

static void usage(const char *program) {
    (void)fprintf(stderr,
        "Ynifed Native Federation Language %s\n"
        "Usage:\n"
        "  %s validate <file.yni>\n"
        "  %s trace <file.yni> <source-id> <target-id> [max-depth]\n",
        YNIFED_VERSION, program, program);
}

int main(int argc, char **argv) {
    YnifedDocument *document = (YnifedDocument *)calloc(1u, sizeof(*document));
    char error[256] = {0};
    if (document == NULL) { (void)fprintf(stderr, "YNIFED_INIT:FAIL: out of memory\n"); return 1; }
    if (argc < 3) { usage(argv[0]); free(document); return 2; }
    if (!ynifed_parse_file(argv[2], document, error, sizeof(error))) {
        (void)fprintf(stderr, "YNIFED_PARSE:FAIL: %s\n", error);
        free(document);
        return 1;
    }
    if (!ynifed_validate(document, error, sizeof(error))) {
        (void)fprintf(stderr, "YNIFED_VALIDATE:FAIL: %s\n", error);
        free(document);
        return 1;
    }
    if (strcmp(argv[1], "validate") == 0 && argc == 3) {
        (void)printf("YNIFED_NATIVE:PASS federation=%s version=%s repositories=%zu links=%zu contracts=%zu penetrations=%zu bundle_limit=%llu\n",
            document->name, document->version, document->repository_count, document->link_count,
            document->contract_count, document->penetration_count,
            (unsigned long long)document->limits.bundle_bytes);
        free(document);
        return 0;
    }
    if (strcmp(argv[1], "trace") == 0 && (argc == 5 || argc == 6)) {
        size_t max_depth = document->limits.max_depth;
        size_t route[YNIFED_PATH_CAP], route_length = 0u, i;
        if (argc == 6) {
            char *end = NULL;
            unsigned long parsed = strtoul(argv[5], &end, 10);
            if (end == argv[5] || *end != '\0' || parsed == 0ul || parsed > document->limits.max_depth) {
                (void)fprintf(stderr, "YNIFED_TRACE:FAIL: invalid depth\n"); free(document); return 2;
            }
            max_depth = (size_t)parsed;
        }
        if (!ynifed_trace(document, argv[3], argv[4], max_depth, route, YNIFED_PATH_CAP, &route_length)) {
            (void)fprintf(stderr, "YNIFED_TRACE:NOT_FOUND\n"); free(document); return 3;
        }
        (void)printf("YNIFED_TRACE:PASS depth=%zu route=", route_length - 1u);
        for (i = 0u; i < route_length; ++i) {
            if (i != 0u) (void)printf(" -> ");
            (void)printf("%s", document->repositories[route[i]].id);
        }
        (void)printf("\n");
        free(document);
        return 0;
    }
    usage(argv[0]);
    free(document);
    return 2;
}
