# ADR-0001: Architecture entropy governance workflow

- Status: accepted
- Date: 2026-12-03

## Context

The repo grew from independent phase projects (`01`–`06`) plus a consolidated
`00-engine` GPU tree. Kernel code exists as canonical sources plus **pinned
snapshot copies** (`00-engine/kernels/sm86/*/base_kernels/`), and a few data
files (fonts, unicode tables) were copied per phase. Nothing recorded which
copy is canonical, so fixes land in one place and silently miss the others.

## Decision

1. All entropy work happens on branch `entropy-governance`, one commit per
   batch, merged via PR (per `CONTRIBUTING.md`).
2. `docs/AUTHORITY.md` is the single "which implementation do I use" table;
   `AGENTS.md` points agents at it.
3. `scripts/check_arch.py` (`make arch-check`, wired into `check-all` and CI)
   mechanically enforces: canonical paths for shared data files, and an
   exact-duplicate allowlist. Growing the allowlist requires an ADR.
4. `00-engine/kernels/sm86/*/base_kernels/` pins are treated as intentional
   versioned snapshots, not drift to blindly merge. Each pin's base rev and
   per-file divergence is documented (ADR-0003) before any rebase.
5. Concepts that are genuinely different (training vs inference math,
different OS kernels, different font typefaces) are recorded as
   "do not merge" in `TASK_POOL.md` — merging them would be worse than the
duplication.

## Consequences

- Reviewers/agents can find the standard implementation in one table.
- A concept change touches one canonical file; variants are explicit,
  documented deltas.
- CI fails on new exact duplicates outside the allowlist.
