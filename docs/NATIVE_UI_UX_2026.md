# Ynifed — Native UI/UX Standard 2026

## Product surface
Ynifed is a local-first decision archive backed by SQLite. Its canonical interface is the Tkinter desktop workbench. The primary workflow is capture a decision, browse/filter the timeline, inspect a record, evolve a revision and preserve rejected alternatives.

## Visual system — IVHS Triad 22
Use Bright Ivory (#FCFBF7) page, white decision content (#FFFFFF), Alabaster panels (#F2F2F0), Pitch Black text (#0A0A0A), Iron Fog secondary text (#4A4A4A), Silver Hairline borders (#D4D4D4), Solar Punch (#FFE600) for primary actions and Lemon Mist (#FFF9B0) for selected rows. Decision text is a reading surface and must remain white with dark text; do not style it like a terminal.

## Information architecture
- Decision timeline with date, project and revision.
- Project filter and quick refresh.
- Decision content reader/editor.
- Revision history and alternative branch inspection.
- Capture/evolve workflow with clear provenance.
- Local database path and storage status.

## Interaction contract
- Explicitly show that storage is local and network sync is not active.
- Preserve complete before/after snapshots and relationships for undo/revision actions.
- Distinguish an empty archive from a failed database read.
- Protect unsaved edits before changing selection or closing.
- Keyboard navigation, accessible control names and scalable text are mandatory.

## Native implementation
Continue with Python + Tkinter/ttk and the existing SQLite storage adapter. Do not add cloud transport or a browser framework as a visual shortcut.

## Acceptance checks
Run Python syntax checks and storage/revision tests, including malformed database, interrupted save, stale revision and duplicate input cases. Verify reading contrast, keyboard-only workflows and 200% text scaling.
