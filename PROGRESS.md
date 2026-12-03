# Architecture Governance — Progress

Branch: `entropy-governance` (work happens here; merge via PR per CONTRIBUTING.md)

## Status

- [x] Phase 1: current-state analysis (hotspots / duplicates / deviations)
- [x] Phase 1: task pool ranked (see `TASK_POOL.md`)
- [x] Batch 1: `font8x8.inc` dedup → `shared/font8x8.inc` + `scripts/check_arch.py`
  (`make arch-check`, wired into `check-all` + CI). 06 keeps its own typeface.
- [ ] Batch 2: CI job for `00-engine` builds (currently zero automated verification)
- [ ] ...

## Environment note

This Windows workstation has **no nasm/ld/python toolchain and no WSL distro**.
Local `make` verification is impossible; verification is via GitHub Actions CI on
`neoenox/llm.asm` (branch pushes) until a toolchain is available.

## Findings log

### 2026-12-03 — Phase 1 analysis

**Hotspots (commits, last 60 days):** `scripts/` 58, `02-baremetal-os/` 45,
`01-qwen3-inference/` 33, `shared/` 28, `Makefile` 20, `03-minigpt-train/` 20.
Top files: `02-baremetal-os/kernel.asm` (21), `shared/transformer.asm` (16),
`shared/constants.inc` (13), `scripts/export_weights.py` (10),
`03-minigpt-train/main.asm` (10), `01-qwen3-inference/main.asm` (10).

**Biggest structural finding:** `00-engine/kernels/sm86/{dense,multi-arch,qwen35-moe}`
are three kernel trees. `multi-arch/base_kernels/` and `qwen35-moe/base_kernels/`
are **pinned snapshot copies** of `dense/` kernels (pinned at rev `97b9944` per
commit `2d07f6e`, before the 2026-12-01 K-quant acceleration `991a121`).
Drift vs `dense/`: `kernels_prefill_sm86.asm` ~318 diff lines,
`q4k/kernels_q4k_prefill_sm86.asm` ~865, `q4k/kernels_q4k_dp4a_sm86.asm` ~497.
Bug fixes landing in `dense/` do NOT reach the pinned variants, and nothing
records which base rev each pin tracks except one commit message.

**Exact duplicates (md5):** `multi-arch/base_kernels/kernels_prefill_sm86.asm` ==
`qwen35-moe/base_kernels/kernels_prefill_sm86.asm`;
`multi-arch/base_kernels/q4k/kernels_q4k_dp4a_sm86.asm` ==
`qwen35-moe/base_kernels/q4k/kernels_q4k_dp4a_sm86.asm`.

**Near-duplicates across phases:** `font8x8.inc` ×3 (00-engine/baremetal and
02-baremetal-os are data-identical, whitespace-only diff; 06-zero-app-os is a
*different typeface* — classic font8x8 vs dhepper font8x8_basic — keep separate),
`ap_trampoline.asm` ×2 (04 hv vs 06; **divergence: 06 sets CR0.WP, 04 does not**),
`unicode` category tables ×3, `serve_abi.inc` ×3, `tokenizer_gguf.asm` ×2,
`pretokenizer.inc` ×2, `gguf_loader.asm` ×2, `sampling` ×3.

**Convention deviations:** none found in phases 01–03 (still 100% NASM, no C).
Only 6 TODO/FIXME markers repo-wide, all in `00-engine/baremetal`.

**Verification gap:** CI (`.github/workflows/ci.yml`) builds/tests phases 01–03
and 06 only. `00-engine` (the largest, most complex code) has **no CI build**.
`00-engine/baremetal` `make all` additionally needs a `.asmbin` model, GSP
firmware and NVIDIA kernel sources — not CI-buildable as-is.
