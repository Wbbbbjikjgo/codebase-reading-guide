#!/usr/bin/env python3
"""Coverage + fidelity verifier for codebase-reading-guide deliverables.

Usage:
    python verify_guide.py <guide.md> <file1> [file2 ...]

Checks (all must pass for a complete guide):
  1. Every expected source-file PATH is referenced somewhere in the guide.
  2. Line-by-line fidelity: every non-empty source line of each file appears
     verbatim in the guide (so the reader never needs the original files).
     Prefix a path with `!` to skip fidelity for files you summarized.
  3. Markdown code fences are balanced (even count), so no unclosed ``` blocks.

Note: if a source file holds a real secret (API key/password), read tools may
mask it as `***`. A fidelity mismatch on such a line is a FALSE POSITIVE if the
guide still carries the masked placeholder — confirm, don't "fix" by pasting the
secret into the guide.
"""
import sys


def norm(s: str) -> str:
    return s.replace("\r\n", "\n").rstrip()


def main() -> int:
    if len(sys.argv) < 3:
        print(__doc__)
        return 2
    guide_path = sys.argv[1]
    files = sys.argv[2:]

    guide = open(guide_path, encoding="utf-8").read()
    guide_norm = norm(guide)

    ok = True

    # 3. fence balance
    fences = [l for l in guide.split("\n") if l.strip().startswith("```")]
    if len(fences) % 2:
        print(f"[FAIL] 代码围栏未配对: {len(fences)} 个 ```")
        ok = False
    else:
        print(f"[OK] 代码围栏配对 ({len(fences)} 个)")

    for entry in files:
        skip_fidelity = entry.startswith("!")
        path = entry.lstrip("!") if skip_fidelity else entry

        # 1. path coverage
        if path not in guide:
            print(f"[FAIL] 路径未出现在文档: {path}")
            ok = False
            continue

        if skip_fidelity:
            print(f"[OK] 路径覆盖: {path} (跳过逐行校验)")
            continue

        # 2. line-by-line fidelity
        try:
            src = open(path, encoding="utf-8").read()
        except Exception as e:
            print(f"[WARN] 无法读取 {path}: {e}")
            continue
        missing = [norm(l) for l in src.split("\n")
                   if norm(l).strip() and norm(l) not in guide_norm]
        if missing:
            print(f"[FAIL] {path}: {len(missing)} 行未匹配, 首例: {missing[0][:60]!r}")
            ok = False
        else:
            print(f"[OK] 完整覆盖: {path}")

    print("RESULT:", "PASS" if ok else "FAIL")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
