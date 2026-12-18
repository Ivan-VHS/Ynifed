# NEXT-10 — Ynifed decision workspace shell

| Stage / outcome | Dependency and reason | Acceptance gate | Risk / contingency | Confidence | Status |
|---|---|---|---|---|---|
| 1. Inspect Ynifed scope and YNI maturity | Preserve single-owner semantics | Shell models archive and decision pages, not a new language runtime | Desktop currently has a host adapter | High | Verified |
| 2. Add Reaper navigation and capability contract | Portable product workflow | Unknown pages fail closed | Reaper runtime not connected to UI yet | High | Ready |
| 3. Define snapshot/alternative/relation actions | Core archive interaction | Preview and confirmed mutation separated | Transactional semantics remain host-owned | High | Ready |
| 4. Guard network and repository writes | Preserve read-only federation boundary | Both capability checks remain false | A future transport needs versioned adapter | High | Ready |
| 5. Add decision shell regression fixtures | Catch policy drift | Page/action/permission assertions pass | Runtime unavailable locally | Medium | Ready |
| 6. Run Reaper reference checks | Validates executable semantics | Fixture passes on connected runner | DNS prevents local checkout | Medium | Blocked |
| 7. Bind existing desktop workspace | Host integration milestone | Desktop consumes page ids without changing YNI | Need adapter inspection | Medium | Predicted |
| 8. Test lifecycle and audit timeline projections | Data integrity is core | No hidden wall clock or state mutation in view | Requires archive fixtures | Medium | Predicted |
| 9. Validate large snapshots and accessibility | Durable browsing | Keyboard navigation and paging checks pass | Needs large fixture set | Low | Predicted |
| 10. Promote application-shell integration | Final maturity gate | Host UI and CI evidence recorded | Keep archive and language status unchanged | High | Predicted |

## Known / Inferred / Unknown
- **Known:** Ynifed owns decision snapshots, alternatives, relations, lifecycle, provenance and audit; YNI is not an arbitrary program runtime.
- **Inferred:** A Reaper interaction contract can guide desktop views without moving Ynifed's archive semantics.
- **Unknown:** Whether the current desktop adapter can load Reaper modules directly; this commit does not claim that integration.
