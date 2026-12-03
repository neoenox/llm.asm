#!/usr/bin/env python3
"""Architecture entropy gate.

Two mechanical checks, both derived from docs/AUTHORITY.md:

1. CANONICAL_PATHS — for shared data/include files that exist in exactly one
   canonical location, no other copy may exist (except explicitly allowlisted
   paths, e.g. a deliberately different typeface).
2. EXACT_DUPLICATES — no two files in the repo may be byte-identical unless
   the pair is allowlisted (the sm86 base_kernels pins). Growing either
   allowlist requires an ADR in docs/adr/ (see ADR-0001).

Exit 0 = clean, 1 = violations.
"""

import hashlib
import os
import sys

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

SOURCE_EXTS = {".asm", ".inc", ".c", ".h", ".py", ".sh", ".ld", ".mk", ".S"}
SKIP_DIRS = {".git", "build", "bin", "node_modules", "__pycache__"}

# basename -> allowed repo-relative paths. Anything else with this basename
# is a violation. First entry is the canonical location.
CANONICAL_PATHS = {
    "font8x8.inc": [
        "shared/font8x8.inc",                # dhepper font8x8_basic (canonical)
        "06-zero-app-os/src/font8x8.inc",    # classic font8x8 typeface — different glyphs, intentional
    ],
}

# Allowlisted byte-identical file pairs (repo-relative, sorted tuple).
# 00-engine/kernels/sm86/*/base_kernels/ are pinned snapshots of dense/ kernels
# (see docs/adr/0001-entropy-governance.md and TASK_POOL.md #4).
ALLOWLIST_DUPLICATE_PAIRS = {
    (
        "00-engine/kernels/sm86/multi-arch/base_kernels/kernels_prefill_sm86.asm",
        "00-engine/kernels/sm86/qwen35-moe/base_kernels/kernels_prefill_sm86.asm",
    ),
    (
        "00-engine/kernels/sm86/multi-arch/base_kernels/q4k/kernels_q4k_dp4a_sm86.asm",
        "00-engine/kernels/sm86/qwen35-moe/base_kernels/q4k/kernels_q4k_dp4a_sm86.asm",
    ),
}


def iter_files():
    for dirpath, dirnames, filenames in os.walk(REPO):
        dirnames[:] = [d for d in dirnames if d not in SKIP_DIRS]
        for name in filenames:
            yield os.path.join(dirpath, name)


def rel(path):
    return os.path.relpath(path, REPO).replace(os.sep, "/")


def main():
    files = [rel(p) for p in iter_files()]
    errors = []

    # Check 1: canonical paths
    for base, allowed in CANONICAL_PATHS.items():
        allowed_set = set(allowed)
        for path in files:
            if os.path.basename(path) == base and path not in allowed_set:
                errors.append(
                    f"canonical-path violation: {path} duplicates {base} "
                    f"(allowed: {', '.join(allowed)})"
                )
        for want in allowed:
            if want not in files:
                errors.append(f"canonical file missing: {want}")

    # Check 2: exact duplicates among source files
    by_hash = {}
    for path in files:
        if os.path.splitext(path)[1] not in SOURCE_EXTS:
            continue
        h = hashlib.md5()
        with open(os.path.join(REPO, path), "rb") as f:
            for chunk in iter(lambda: f.read(1 << 20), b""):
                h.update(chunk)
        by_hash.setdefault(h.hexdigest(), []).append(path)

    for group in by_hash.values():
        if len(group) < 2:
            continue
        group = sorted(group)
        # every pair in the group must be allowlisted
        for i, a in enumerate(group):
            for b in group[i + 1:]:
                if (a, b) not in ALLOWLIST_DUPLICATE_PAIRS:
                    errors.append(
                        f"exact-duplicate violation: {a} == {b} "
                        "(add an ADR + allowlist entry if intentional)"
                    )

    if errors:
        print("arch-check FAILED:")
        for e in errors:
            print(f"  - {e}")
        return 1
    print(f"arch-check OK ({len(files)} files scanned)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
