# Ynifed — FAQ

## Are the Decision Archive, YNI, and Ynifed-Core one runtime?
No. They are separate components with different data and execution models.

## Does YNI connect to GitHub or fetch repository source?
No. YNI describes repository identities and typed relationships, validates manifests, and traces bounded declared graphs. It does not authenticate with Git hosting, fetch source, or mutate remote repositories.

## What does the audit command guarantee?
The append-only SHA-256 chain links record integrity and helps detect changes. It is not a digital signature or proof of who authored a record.

## What does `PROVEN` mean?
The solver established the obligation under the generated assumptions and configuration. The result is bound to the source hash and proof configuration; it is not an independently checkable proof certificate.

## What do `REFUTED` and `UNKNOWN` mean?
`REFUTED` means the solver found a counterexample. `UNKNOWN` means no result was established, for example because the solver timed out or was unavailable. Only `PROVEN` passes the strict gate.

## Does Ynifed-Core accept general-purpose source code?
No. It accepts a constrained alpha subset of pure scalar functions and contracts. Unsupported syntax is rejected rather than assigned guessed semantics.

## Can YNI trace a path through repositories?
Yes, within the declared manifest graph and the supplied path-depth bound. A trace does not inspect code in the referenced repositories.
