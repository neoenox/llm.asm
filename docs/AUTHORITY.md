# Authoritative Implementations — "which one do I use?"

Single source of truth for picking the standard implementation of each
cross-cutting concept. When you change a business concept, change it **here**
(and only here). `scripts/check_arch.py` (`make arch-check`) enforces the
machine-checkable rows; the rest are review-enforced.

| Concept | Use this | Do NOT use | Enforced by |
|---|---|---|---|
| 8x8 ASCII bitmap font (dhepper `font8x8_basic`) | `shared/font8x8.inc` | per-phase copies (`02-baremetal-os/`, `00-engine/baremetal/`) | `check_arch.py` |
| 8x8 ASCII bitmap font (classic font8x8 typeface) | `06-zero-app-os/src/font8x8.inc` | — (different typeface, intentional) | review |
| CPU matmul / transformer (phases 01–03) | `shared/matmul.asm` (+ `matmul_sse2.asm` for `SSE2=1`), `shared/transformer.asm` | phase-local copies | review + `test_math`/`test_q4` |
| Training math (phase 03) | `03-minigpt-train/sgemm.asm`, `kernels.asm` | inference kernels | review |
| SM86 GPU kernels — dense Qwen3 | `00-engine/kernels/sm86/dense/` | `base_kernels/` snapshots for new work | review (pins documented in ADR-0003) |
| SM86 GPU kernels — multi-arch / MoE variants | `00-engine/kernels/sm86/{multi-arch,qwen35-moe}/` incl. `base_kernels/` pins | editing pins without recording rev | `check_arch.py` duplicate allowlist |
| GGUF constants | `dense/gguf_consts.inc` is base; `multi-arch/gguf_consts.inc` extends with MoE slots | third copies | review |
| Unicode categories (CPU pretokenizer) | `shared/unicode.inc` via `shared/pretok.asm` | `qwen35-moe/unicode.inc`, `dense/unicode_categories.inc` pending batch 6 | review |
| GGUF tokenizer (GPU) | `dense/tokenizer_gguf.asm` pending batch 7 diff-judgment | — | review |
| AP startup trampoline | `04-ring1-kernel-surgeon/hv/ap_trampoline.asm` vs `06-zero-app-os/src/ap_trampoline.asm` — **divergent (CR0.WP), pending owner decision** | — | review |

## Rules for agents

1. Before writing a new implementation of anything in the left column, open the
   file in the "Use this" column. If it doesn't fit, extend it — don't fork it.
2. `00-engine/kernels/sm86/*/base_kernels/` files are **pinned snapshots**.
   They exist because NASM builds need per-variant overrides; they are not the
   place to land kernel fixes (fix `dense/` first, then decide rebase per ADR).
3. Exact-duplicate files are only allowed where `check_arch.py` allowlists them.
   Adding a duplicate requires updating the allowlist **and** an ADR entry.
