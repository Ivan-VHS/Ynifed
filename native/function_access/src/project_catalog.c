#include "ivh/function_access.h"

const fa_item fa_project_items[] = {
    {"snapshot-capture", "Decision snapshot capture", "Archive", FA_STATUS_PARTIAL, FA_ROUTE_C_API, "native/decision/src/decision.c · yn_workspace_add_snapshot", "C11 in-memory typed snapshot and version-1 creation; persistent SQLite store and full metadata/emotion fields remain host-only."},
    {"decision-graph", "Branches, relations and temporal graph", "Archive", FA_STATUS_PARTIAL, FA_ROUTE_C_API, "yn_workspace_add_branch / yn_workspace_add_relation", "C11 bounded branch and relation model validates endpoints, temporal order and extends/depends_on acyclicity; graph persistence and traversal exports remain host-only."},
    {"lifecycle", "Snapshot lifecycle", "Archive", FA_STATUS_PARTIAL, FA_ROUTE_C_API, "yn_workspace_transition", "C11 lifecycle transition validator and in-memory event records; durable SQLite transaction adapter remains host-only."},
    {"temporal-diff", "Temporal diff and SVG export", "Analysis", FA_STATUS_HOST_ONLY, FA_ROUTE_CLI, "ynifed logic-diff", "Current lexical diff and SVG exports remain in the existing host adapter."},
    {"covenant", "Covenant review", "Analysis", FA_STATUS_HOST_ONLY, FA_ROUTE_CLI, "ynifed covenant-check", "Advisory matching is not a merge gate."},
    {"ghost-branches", "Read-only Git branch inventory", "Git", FA_STATUS_HOST_ONLY, FA_ROUTE_CLI, "ynifed ghost-branches", "No Git mutation or branch deletion."},
    {"project-signals", "Project signals and rule-based risk", "Analysis", FA_STATUS_HOST_ONLY, FA_ROUTE_CLI, "ynifed signals / risk", "Not ML or human/team health diagnosis."},
    {"audit-chain", "SHA-256 audit and optional GPG", "Security", FA_STATUS_HOST_ONLY, FA_ROUTE_CLI, "ynifed audit seal/verify", "SHA-256 alone does not authenticate the author."},
    {"evsp-archive", "EVSP binary archive", "Archive", FA_STATUS_HOST_ONLY, FA_ROUTE_CLI, "ynifed archive", "CRC32 detects accidental corruption, not malicious tampering."},
    {"ide-context", "IDE context and LSP hover", "Integration", FA_STATUS_HOST_ONLY, FA_ROUTE_CLI, "ynifed context-bind/context-at/ide-server", "Current implementation is LSP hover primitive, not full IDE extension."},
    {"decision-native-c", "Ynifed native C11 decision core", "Archive", FA_STATUS_C_NATIVE, FA_ROUTE_C_API, "native/decision/include/ynifed/decision.h", "Bounded in-memory snapshot, branch/relation, evolve and lifecycle operations are callable from the C action panel; SQLite, EVSP, filesystem, Git and GPG adapters remain separate."},
    {"decision-create", "Create an in-memory decision snapshot", "Archive", FA_STATUS_PARTIAL, FA_ROUTE_C_API, "Function Access → decision-create", "C session memory only; no SQLite persistence in this native action host."},
    {"decision-evolve", "Evolve a decision snapshot", "Archive", FA_STATUS_PARTIAL, FA_ROUTE_C_API, "Function Access → decision-evolve", "Expected-version checks apply; changes are volatile until a native durable store is ported."},
    {"decision-branch", "Create an alternative branch", "Archive", FA_STATUS_PARTIAL, FA_ROUTE_C_API, "Function Access → decision-branch", "Branch is attached to an in-memory snapshot."},
    {"decision-relate", "Create a typed decision relation", "Graph", FA_STATUS_PARTIAL, FA_ROUTE_C_API, "Function Access → decision-relate", "Typed relation validation is available; no graph file is persisted."},
    {"decision-transition", "Change decision lifecycle state", "Lifecycle", FA_STATUS_PARTIAL, FA_ROUTE_C_API, "Function Access → decision-transition", "Lifecycle event is retained only in the in-memory C workspace."},
    {"decision-list", "List current decision snapshots", "Archive", FA_STATUS_C_NATIVE, FA_ROUTE_C_API, "Function Access → decision-list", "Lists current in-memory snapshots and current workspace counters; no SQLite persistence is implied."},
    {"function-access-c", "Native C function access registry", "Developer tools", FA_STATUS_C_NATIVE, FA_ROUTE_C_API, "native/function_access", "Searchable C11 inventory with direct dispatch into the bounded decision core; durable host adapters remain separate."},
};
const size_t fa_project_item_count = sizeof(fa_project_items) / sizeof(fa_project_items[0]);
