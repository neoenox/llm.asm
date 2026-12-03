# Task Pool — Architecture Entropy (ranked)

Score = hotspot heat × implementation count × per-impl skew ÷ risk.
Status: `[ ]` todo · `[~]` in progress · `[x]` done · `[?]` needs human decision.

| # | Task | Concept | Impl count → target | Risk | Status |
|---|------|---------|--------------------|------|--------|
| 1 | Dedup `font8x8.inc` (dhepper font8x8_basic) | 8x8 ASCII bitmap font | 2 identical copies (00 baremetal, 02) → `shared/font8x8.inc`; 06 keeps its own different typeface | Low | [x] |
| 2 | Add `00-engine` build to CI | GPU engine verification | 0 automated checks → `make -C 00-engine/kernels/sm86/{dense,multi-arch,qwen35-moe}` + runtime + `make -C 00-engine` kernel-tree targets that don't need firmware/model | Low | [ ] |
| 3 | `scripts/check_arch.py` + `make arch-check` | Machine enforcement of canonical paths & exact-duplicate allowlist | new | Low | [x] (landed with #1) |
| 4 | sm86 `base_kernels` pin governance | Pinned kernel snapshots | 2 pinned trees vs `dense/` → document pinned rev per file, add drift-report script; per-file rebase decisions in ADR | Med | [ ] |
| 5 | `sampling` triple implementation | Seeded sampling for SM86/host | 3 (dense `sampling.asm`+`kernels_sample_sm86.inc`, multi-arch `sampling.inc`, qwen35-moe `host_sampling.asm`) → compare, unify or document boundary | Med | [ ] |
| 6 | Unicode category tables | Unicode general categories for pretokenizer | 3 (`shared/unicode.inc`, `qwen35-moe/unicode.inc`, `dense/unicode_categories.inc`) → compare tables, single canonical + variants only if data differs | Med | [ ] |
| 7 | `tokenizer_gguf.asm` + `pretokenizer.inc` drift (dense vs multi-arch) | GGUF tokenizer / pretokenizer | 2 each, ~226/~25 diff lines → diff-judge, migrate loser | Med | [ ] |
| 8 | `gguf_loader.asm` drift (dense vs multi-arch) | GGUF model loader | 2, ~352 diff lines → diff-judge | Med | [ ] |
| 9 | `serve_abi.inc` ×3 | SM86 serve ABI | 3, up to 315 diff lines → compare, canonical + per-arch deltas | Med | [ ] |
| 10 | `ap_trampoline.asm` CR0.WP divergence | AP startup trampoline | 2 (04 hv, 06) — 06 sets WP, 04 doesn't → **bug candidate**, needs owner decision | Med | [?] |
| 11 | `02-baremetal-os/kernel.asm` characterization | Bare-metal OS kernel (top file hotspot, 21 changes/60d) | 1 impl, no unit tests → add QEMU/host-side seam tests before touching | High | [ ] |
| 12 | `shared/transformer.asm` + `shared/matmul.asm` guard | CPU transformer/matmul kernels | already canonical; hotspot (16/8 changes) → ensure `test_math`/`test_q4` cover changed paths, document in AUTHORITY | Low | [ ] |
| 13 | `scripts/` helper duplication | Model export/eval/imatrix tooling | 58 commits/60d → inventory for duplicated helpers (merge_safetensors, export_weights, eval_quant, make_imatrix) | Low-Med | [ ] |
| 14 | `boot.asm`/`kernel.asm`/`drivers.asm` across 02/04/06 | Boot/kernel/driver code | 3 different OSes — **different concepts, record only, do not merge** | — | [x] record-only |
| 15 | `00-engine/baremetal/boot-legacy/` reachability | Legacy boot trees | boot-iso still built (`asm-llm-gpu-os`); boot-studio? → verify references, delete only if unreachable | Med | [ ] |

## Record-only (evaluated, intentionally not merged)

- `03-minigpt-train/sgemm.asm` + `kernels.asm`: training math — different concept from inference `shared/matmul.asm`.
- `shared/matmul.asm` vs `shared/matmul_sse2.asm`: intentional `FAST_Q8`/`SSE2` baseline variants, both canonical.
- `06-zero-app-os/src/font8x8.inc`: different typeface (classic font8x8), not the dhepper font — visual difference is user-visible.
- `02` vs `06` `kernel.asm`/`drivers.asm`/`boot.asm`: different operating systems.
- `dense/gguf_consts.inc` vs `multi-arch/gguf_consts.inc`: multi-arch is a superset (adds MoE arch slots) — verify direction in batch 7/8.
