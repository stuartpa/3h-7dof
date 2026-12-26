# Register schemas

All registers are Markdown files containing one Markdown table each (plus an optional `## Notes` section of dated notes). Append rows; never delete. `scripts/coverage.py` parses these tables, so keep the header row exactly as written.

## Idea Register (`10 Idea Register.md`)

| ID | Title | Contributor | Source | Date | Horizon | DOF | Disposition | Coverage | Doc section | Related | Notes |
|---|---|---|---|---|---|---|---|---|---|---|---|

- `ID`: `I-0001`, sequential, never reused.
- `Contributor`: person's name, or `Copilot` for AI-originated ideas.
- `Source`: where it was said or written. `?` if unknown.
- `Horizon`: `H1`, `H2`, `H3`, combinations such as `H1;H2`, or `?`. First value is primary.
- `DOF`: `DOF1`..`DOF7`, combinations such as `DOF4;DOF2`, or `?`. First value is primary.
- `Disposition`: `proposed`, `accepted`, `rejected`, `deferred`, `superseded`, `merged`.
- `Coverage`: `not-assessed`, `represented`, `partial`, `missing`, `n/a`.
- `Doc section`: heading or section number where it appears.
- `Related`: other IDs separated by `;`.

## Decision Register (`11 Decision Register.md`)

| ID | Date | Decision | Ideas | Decided by | Status | Rationale |
|---|---|---|---|---|---|---|

- `ID`: `D-0001`. `Ideas`: idea IDs separated by `;`.
- `Decided by`: must be a named author from the charter.
- `Status`: `accepted`, `rejected`, `deferred`, `superseded`.

## Evidence Register (`12 Evidence Register.md`)

| ID | Date | Evidence | Source link | Supports | Challenges | Added by |
|---|---|---|---|---|---|---|

## Open Questions (`13 Open Questions.md`)

| ID | Date | Question | Ideas | Raised by | Owner | Status |
|---|---|---|---|---|---|---|

`Status`: `open`, `answered`, `dropped`. Record the answer as a dated note.

## Validation rules enforced by `scripts/coverage.py`

- IDs are unique and well-formed.
- Horizon, DOF, Disposition and Coverage use allowed values.
- `accepted` or `rejected` ideas are referenced by at least one decision with a matching status.
- Every idea referenced by a decision exists.
- `represented` and `partial` ideas name a Doc section.
