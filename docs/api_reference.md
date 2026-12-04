# API reference

The package exposes Storage from ynifed.storage, immutable domain records from ynifed.domain, EVSP serialization from ynifed.archive, LSP transport from ynifed.lsp and deterministic analysis from ynifed.insights.

## Storage

- Storage(path): open or initialize a database.
- capture_snapshot(content, author, project_context="default", emotions=(), metadata=None): create a snapshot and version-1 revision. New snapshots start in lifecycle state proposed.
- load_snapshot(snapshot_id): return Snapshot or None.
- load_all_snapshots(project_context=None): return chronologically ordered snapshots.
- add_branch(snapshot_id, content, rejection_reason): add a rejected alternative.
- add_relation(source_id, target_id, relation_type, context_note=""): validate and persist a relation.
- evolve(snapshot_id, new_content, expected_version=None, emotion=None): atomically add a content revision and optional validated emotion marker.
- set_lifecycle_status(snapshot_id, new_status, reason=""): validate and persist a state transition.
- get_lifecycle_status(snapshot_id), lifecycle_history(snapshot_id): read current state and its transition log.
- bind_context(snapshot_id, file_path, start_line, end_line, context_kind="decision"): bind a repo-relative source range.
- contexts_for_line(file_path, line): return snapshots mapped to a source line.
- seal_snapshot(snapshot_id), seal_unsealed_snapshots(project_context=None): append SHA-256 integrity records.
- verify_audit_chain(): validate stored payload hashes, entry hashes and previous-hash continuity.
- sign_audit_entry(sequence, signer_key_id): create/store an optional GPG detached signature.
- verify_audit_signatures(): verify stored signatures using the local GPG keyring.
- audit_signatures(sequence=None): list stored signature records.
- revision_history(snapshot_id): return the complete content version sequence.
- get_evolution_chain(snapshot_id): follow extends relations from oldest to newest.
- remove_snapshot(snapshot_id): delete a snapshot and cascade dependent records; audit entries intentionally remain independent.
- statistics(project_context=None): return counts and emotion distribution.
- export_json(project_context=None), export_graphml(project_context=None): serialize a graph.
- backup(destination): make a consistent online backup.

Use Storage as a context manager so the SQLite connection is closed deterministically.

## EVSP

- encode_evs(snapshot): return a deterministic EVSP v1 byte sequence.
- decode_evs(data): validate header, lengths, CRC32, emotion mask and metadata, then return Snapshot.
- write_evs(snapshot, destination): atomically write one archive.
- read_evs(source): read and validate an archive.

CRC32 provides accidental-corruption detection, not authenticity.

## Insights and reports

- evaluate_covenant(snapshot, diff, linked_snapshot_id): exact ID link check plus advisory lexical coverage.
- analyze_logic_evolution(old, new): deterministic lexical and emotion-marker comparison.
- render_logic_evolution_svg(report): render logic-change observations as an SVG map.
- aggregate_project_signals(snapshots, project_context): aggregate marker counts/ratios and weekly uncertainty trend.
- render_project_signals_html(report): create a self-contained HTML dashboard.
- assess_architecture_risk(snapshot, history, now_us=None): deterministic, explainable rule score.
- inspect_git_branches(repo_path, storage, stale_days=90, now_seconds=None, protected_branches=()): read-only local Git branch inventory.

Heuristic outputs are not semantic proofs, calibrated probabilities, personnel assessments or merge-policy decisions.

## IDE / LSP

- DecisionContextLsp(storage, repo_root): create a read-only stdio LSP service.
- hover(params): resolve a local file URI and return decision-context Markdown for the zero-based line.
- serve(input_stream=None, output_stream=None): handle Content-Length-framed JSON-RPC messages.
- serve_lsp(storage, repo_root, input_stream=None, output_stream=None): CLI adapter for editors.
