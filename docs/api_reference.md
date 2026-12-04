# API reference

The package exposes Storage from ynifed.storage and immutable domain records from ynifed.domain.

- Storage(path): open or initialize a database.
- capture_snapshot(content, author, project_context="default", emotions=(), metadata=None): create a snapshot and version-1 revision.
- load_snapshot(snapshot_id): return Snapshot or None.
- load_all_snapshots(project_context=None): return chronologically ordered snapshots.
- add_branch(snapshot_id, content, rejection_reason): add a rejected alternative.
- add_relation(source_id, target_id, relation_type, context_note=""): validate and persist a relation.
- mark_emotion(snapshot_id, emotion): add a validated marker.
- evolve(snapshot_id, new_content, expected_version=None, emotion=None): atomically add a content revision and optional validated emotion marker.
- revision_history(snapshot_id): return the complete version sequence.
- get_evolution_chain(snapshot_id): follow extends relations from oldest to newest.
- remove_snapshot(snapshot_id): delete a snapshot and cascade dependent records.
- statistics(project_context=None): return counts and emotion distribution.
- export_json(project_context=None), export_graphml(project_context=None): serialize a graph.
- backup(destination): make a consistent online backup.

Use Storage as a context manager so the SQLite connection is closed deterministically.
