# ADR-0003: sm86 `base_kernels/` pins are a 26b042b snapshot of `dense/`

- Status: accepted (provenance documented; rebase decisions pending)
- Date: 2026-12-03

## Context

`00-engine/kernels/sm86/{multi-arch,qwen35-moe}/base_kernels/` contain copies of
kernel files that also exist in `dense/`. Commit `2d07f6e` described them as
"pin 97b9944 base kernels", which was ambiguous about *which content* was
pinned.

## Finding (verified mechanically)

Every `base_kernels/` file is **byte-identical (modulo CRLF) to
`07-gpu-sass/` @ `26b042b`** — i.e. the state right before commit `991a121`
("Accelerate SM86 K-quant prefill and decode and add seeded sampling").
`dense/` today equals `991a121`+ for these files; nothing else touched them
afterwards except the path-only reorg `e528cec`.

Drift vs `dense/` (diff lines, CRLF-normalized):

| pin file | dense counterpart | diff lines |
|---|---|---|
| `kernels_prefill_sm86.asm` | `dense/kernels_prefill_sm86.asm` | 318 |
| `kernels_sm86.asm` (multi-arch only) | `dense/kernels_sm86.asm` | 32 |
| `q4k/kernels_q4k_dp4a_sm86.asm` | `dense/q4k/kernels_q4k_dp4a_sm86.asm` | 497 |
| `q4k/kernels_q4k_prefill_sm86.asm` (multi-arch only) | `dense/q4k/kernels_q4k_prefill_sm86.asm` | 865 |
| `q4k/kernels_q4k_sm86.asm` (multi-arch only) | `dense/q4k/kernels_q4k_sm86.asm` | 150 |

`qwen35-moe/base_kernels/` holds only `kernels_prefill_sm86.asm` and
`kernels_q4k_dp4a_sm86.asm`, byte-identical to the multi-arch pins.

## Decision

1. The pins are **intentional frozen snapshots**, not accidental drift.
   `scripts/kernel_drift.py` reports their divergence from `dense/` so the
   gap is visible in every review.
2. **Do not rebase pins to `dense/` blindly.** `991a121` changed kernel slot
   numbering and added seeded sampling; `qwen35-moe/Makefile` extracts kernels
   by slot ID via `awk`, and `multi-arch` pairs pins with its own
   `grouped_*/moe_*` sources. A rebase must go through:
   diff review of `991a121` → port or confirm slot compatibility →
   `make -C <variant> verify|audit` (CI `engine` job) → record here.
3. New kernel fixes land in `dense/` first (AUTHORITY.md). Whether to propagate
   to pins is decided per-file, per-batch, and recorded in this ADR.

## Consequences

- multi-arch / qwen35-moe binaries intentionally run pre-`991a121` kernels
  until a rebase batch proves compatibility.
- `check_arch.py` allowlists the two byte-identical pin pairs; any *new*
  identical copy fails CI.
