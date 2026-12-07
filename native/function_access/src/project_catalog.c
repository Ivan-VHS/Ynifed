#include "ivh/function_access.h"

const fa_item fa_project_items[] = {
    {"snapshot-capture", "Decision snapshot capture", "Archive", FA_STATUS_HOST_ONLY, FA_ROUTE_CLI, "ynifed capture", "Current host backend is Python/SQLite; C domain/storage port outstanding."},
    {"decision-graph", "Branches, relations and temporal graph", "Archive", FA_STATUS_HOST_ONLY, FA_ROUTE_CLI, "ynifed branch/relate/evolve/timeline", "Typed relation and cycle validation are in the current host implementation."},
    {"lifecycle", "Snapshot lifecycle", "Archive", FA_STATUS_HOST_ONLY, FA_ROUTE_CLI, "ynifed status", "Transitions are versioned and audited by current host."},
    {"temporal-diff", "Temporal diff and SVG export", "Analysis", FA_STATUS_HOST_ONLY, FA_ROUTE_CLI, "ynifed logic-diff", "Deterministic lexical analysis, not semantic proof."},
    {"covenant", "Covenant review", "Analysis", FA_STATUS_HOST_ONLY, FA_ROUTE_CLI, "ynifed covenant-check", "Advisory matching is not a merge gate."},
    {"ghost-branches", "Read-only Git branch inventory", "Git", FA_STATUS_HOST_ONLY, FA_ROUTE_CLI, "ynifed ghost-branches", "No Git mutation or branch deletion."},
    {"project-signals", "Project signals and rule-based risk", "Analysis", FA_STATUS_HOST_ONLY, FA_ROUTE_CLI, "ynifed signals / risk", "Not ML or human/team health diagnosis."},
    {"audit-chain", "SHA-256 audit and optional GPG", "Security", FA_STATUS_HOST_ONLY, FA_ROUTE_CLI, "ynifed audit seal/verify", "SHA-256 alone does not authenticate the author."},
    {"evsp-archive", "EVSP binary archive", "Archive", FA_STATUS_HOST_ONLY, FA_ROUTE_CLI, "ynifed archive", "CRC32 detects accidental corruption, not malicious tampering."},
    {"ide-context", "IDE context and LSP hover", "Integration", FA_STATUS_HOST_ONLY, FA_ROUTE_CLI, "ynifed context-bind/context-at/ide-server", "Current implementation is LSP hover primitive, not full IDE extension."},
    {"function-access-c", "Native C function access registry", "Developer tools", FA_STATUS_C_NATIVE, FA_ROUTE_C_API, "native/function_access", "Searchable C11 inventory; no domain handler is fabricated."}
};
const size_t fa_project_item_count = sizeof(fa_project_items) / sizeof(fa_project_items[0]);
