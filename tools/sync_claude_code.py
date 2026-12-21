"""Rebuild claude-code/skills from skills, the Codex version.

python tools/sync_claude_code.py          rewrite the Claude Code copy
python tools/sync_claude_code.py --check  exit with 1 if the copy is out of date

Edit skills/ only. The Claude Code copy differs in two ways: skills are called with
/name instead of $name, and the Codex agents/ metadata is left out.
"""
from pathlib import Path
import re
import shutil
import sys

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "skills"
TARGET = ROOT / "claude-code" / "skills"


def files(root):
    return {p.relative_to(root): p.read_bytes() for p in sorted(root.rglob("*"))
            if p.is_file() and "__pycache__" not in p.parts and p.name != ".DS_Store"}


def build():
    names = "|".join(re.escape(p.parent.name) for p in sorted(SOURCE.glob("*/SKILL.md")))
    mention = re.compile(rf"\$({names})\b".encode())
    return {path: mention.sub(rb"/\1", data) if path.suffix == ".md" else data
            for path, data in files(SOURCE).items() if path.parts[1] != "agents"}


def main():
    wanted, current = build(), files(TARGET)
    changed = sorted(p.as_posix() for p in wanted.keys() | current.keys() if wanted.get(p) != current.get(p))
    if sys.argv[1:] == ["--check"]:
        if changed:
            sys.exit("Out of date, run python tools/sync_claude_code.py: " + ", ".join(changed))
        return
    if sys.argv[1:]:
        sys.exit(__doc__)
    if TARGET.exists():
        shutil.rmtree(TARGET)
    for path, data in wanted.items():
        (TARGET / path).parent.mkdir(parents=True, exist_ok=True)
        (TARGET / path).write_bytes(data)
    print(f"{len(wanted)} files in {TARGET.relative_to(ROOT).as_posix()}, {len(changed)} changed")


if __name__ == "__main__":
    main()
