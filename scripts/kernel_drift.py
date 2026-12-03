#!/usr/bin/env python3
"""Report drift between 00-engine sm86 base_kernels pins and dense/.

For every file under */base_kernels/, find the dense/ counterpart and count
differing lines (CRLF-normalized). Report-only: always exits 0. See
docs/adr/0003-sm86-base-kernels-pins.md.
"""

import difflib
import os
import sys

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
KERNELS = os.path.join(REPO, "00-engine", "kernels", "sm86")
DENSE = os.path.join(KERNELS, "dense")


def read_lines(path):
    with open(path, "rb") as f:
        return f.read().decode("utf-8", "replace").replace("\r\n", "\n").splitlines()


def dense_counterpart(rel):
    """rel is path under base_kernels/, e.g. 'q4k/kernels_q4k_sm86.asm'."""
    base = os.path.basename(rel)
    candidates = [
        os.path.join(DENSE, rel),
        os.path.join(DENSE, "q4k", base),
        os.path.join(DENSE, base),
    ]
    for c in candidates:
        if os.path.isfile(c):
            return c
    return None


def main():
    rows = []
    for variant in ("multi-arch", "qwen35-moe"):
        bk = os.path.join(KERNELS, variant, "base_kernels")
        if not os.path.isdir(bk):
            continue
        for dirpath, _, files in os.walk(bk):
            for name in sorted(files):
                pin = os.path.join(dirpath, name)
                rel = os.path.relpath(pin, bk).replace(os.sep, "/")
                dense = dense_counterpart(rel)
                if dense is None:
                    rows.append((variant, rel, "NO dense counterpart", "-", "-"))
                    continue
                a, b = read_lines(pin), read_lines(dense)
                diff = sum(
                    1 for line in difflib.unified_diff(a, b, lineterm="")
                    if line.startswith(("+", "-")) and not line.startswith(("+++", "---"))
                )
                rows.append((variant, rel, os.path.relpath(dense, KERNELS).replace(os.sep, "/"), diff, f"{len(a)}->{len(b)}"))

    w = [max(len(str(r[i])) for r in rows) for i in range(3)] if rows else [0] * 3
    print(f"{'variant':<{w[0]}}  {'pin file':<{w[1]}}  {'dense counterpart':<{w[2]}}  diff  lines")
    for variant, rel, dense, diff, lines in rows:
        print(f"{variant:<{w[0]}}  {rel:<{w[1]}}  {dense:<{w[2]}}  {str(diff):>4}  {lines}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
