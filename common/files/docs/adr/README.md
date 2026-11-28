# Architecture decision records

One record, one decision. A record states the decision and why, not the discussion that led to it. When a decision
changes, a new record replaces it and the two link each other (`Supersedes`, `Superseded by`).

Read [INDEX.md](INDEX.md) before changing the layout, the contracts in `specs/`, CI or the runtime: it lists the
records in force and what each one governs.

## Format

Files are `NNNN-short-title.md`, numbered in order. Each record has:

- `Status` — Proposed, Accepted, Rejected, Deprecated or Superseded
- `Date`
- `Deciders`
- `Supersedes` / `Superseded by`
- `Context`
- `Decision`
- `Consequences`
- `Alternatives considered`

Write records without product or brand names: they describe roles, constraints and rules.
