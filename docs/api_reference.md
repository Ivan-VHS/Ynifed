# API reference

## Core

- Storage(path): open SQLite database, apply schema migrations and close deterministically as a context manager.
- capture_snapshot(content, author, project_context="default", emotions=(), metadata=None): create a snapshot and version-1 revision.
- load_snapshot(snapshot_id), load_all_snapshots(project_context=None): read snapshots in chronological order.
- add_branch(snapshot_id, content, rejection_reason): store a rejected alternative with required reason.
- add_relation(source_id, target_id, relation_type, context_note=""): validate relation target, time order and cycle constraints.
- evolve(snapshot_id, new_content, expected_version=None): append a content revision with optimistic version check.
- set_metadata(snapshot_id, values): atomically merge string metadata.
- bind_git_commit(snapshot_id, repository_path, commit_hash), find_snapshots_for_commit(commit_hash): persistent Git bindings.
- statistics(project_context=None), export_json(...), export_graphml(...), backup(destination).

## Modules

- JsonGraphBackend(path): read/write ynifed.graph/v1 JSON interchange.
- verify_pact_implementation(snapshot, diff, declared_deviations=None): explicit required concept checks.
- analyze_logic_evolution(old_snapshot, new_snapshot), lexical_similarity(old_content, new_content), render_evolution_svg(chain).
- find_ghosts(repo_path, inactive_days=90, now=None, storage=None, include_remote=False): read-only Git ref inspection.
- calculate_health(snapshots): voluntary-marker project aggregates.
- AuditTrail(storage).sign_snapshot(snapshot_id, signer, key), verify_chain(key).
- handle_hover_request(storage, params), serve_lsp(storage).
- assess_risk(new_snapshot, history, now_us=None): heuristic score and factors.
- bind_to_commit(storage, snapshot_id, repo_path, commit_ref="HEAD"), get_project_commits(repo_path, limit=100).

## CLI

Use ynifed --help for the full parser. Every database command accepts --db and honors YNIFED_DB.

## Reaper contracts

.rpr public contract files are executed by the pinned Reaper v1 interpreter in CI. They validate canonical input rules; Python remains the application runtime and persistence adapter.
