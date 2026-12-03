# AGENTS.md

Guidance for AI agents working in this repository.

## Read first

- `docs/AUTHORITY.md` — **which implementation to use** for each shared concept.
  Check it before writing any new kernel/utility/font/tokenizer code.
- `TASK_POOL.md` — ranked entropy-reduction work; pick from the top.
- `PROGRESS.md` — what has already been done and verified.
- `CONTRIBUTING.md` — project ethos (phases 01–03 are 100% NASM, zero libc;
  hard verification for every math/format/perf claim).

## Hard rules

1. Never create a second implementation of something listed in
   `docs/AUTHORITY.md`. Extend the canonical one.
2. `make arch-check` (`scripts/check_arch.py`) must pass; it enforces canonical
   paths and the exact-duplicate allowlist. Worsening the allowlist requires an
   ADR in `docs/adr/`.
3. Architectural decisions go in `docs/adr/` (see `0001` for format).
4. Phases 01–03 stay pure x86-64 NASM. No C/C++/libc/runtime deps.
5. Verification: `make all && make check-all` locally; CI runs the same on
   every PR. `00-engine` GPU kernels verify via `make -C 00-engine` sub-makes
   and the SASS audit scripts in each kernel dir.
