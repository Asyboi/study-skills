#!/usr/bin/env python3
"""Package each skill under skills/ into dist/<name>.skill for uploading to Chat.

A .skill file is a zip holding the skill's folder. Test cases (evals/) and
local clutter are left out, since only the skill itself gets uploaded.

Usage: python3 scripts/package_skills.py [skill-name ...]
"""
import re
import sys
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SKILLS = ROOT / "skills"
DIST = ROOT / "dist"
SKIP_DIRS = {"evals", "__pycache__", ".git"}
SKIP_FILES = {".DS_Store"}


def check(skill: Path) -> str | None:
    md = skill / "SKILL.md"
    if not md.is_file():
        return "no SKILL.md"
    head = re.match(r"---\n(.*?)\n---\n", md.read_text(encoding="utf-8"), re.S)
    if not head:
        return "SKILL.md has no frontmatter"
    name = re.search(r"^name:\s*(.+)$", head.group(1), re.M)
    if not name or name.group(1).strip() != skill.name:
        return f"frontmatter name doesn't match the folder name '{skill.name}'"
    if not re.search(r"^description:\s*\S", head.group(1), re.M):
        return "frontmatter has no description"
    return None


def package(skill: Path) -> Path:
    out = DIST / f"{skill.name}.skill"
    files = sorted(
        p for p in skill.rglob("*")
        if p.is_file() and p.name not in SKIP_FILES
        and not SKIP_DIRS.intersection(p.relative_to(skill).parts)
    )
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
        for p in files:
            # Fixed timestamps, so an unchanged skill packages to identical bytes.
            info = zipfile.ZipInfo(str(p.relative_to(SKILLS)), date_time=(1980, 1, 1, 0, 0, 0))
            info.compress_type = zipfile.ZIP_DEFLATED
            info.external_attr = 0o644 << 16
            z.writestr(info, p.read_bytes())
    return out


def main() -> int:
    names = sys.argv[1:] or sorted(p.name for p in SKILLS.iterdir() if p.is_dir())
    DIST.mkdir(exist_ok=True)
    failed = False
    for name in names:
        skill = SKILLS / name
        problem = check(skill) if skill.is_dir() else "no such skill"
        if problem:
            print(f"✘ {name}: {problem}", file=sys.stderr)
            failed = True
            continue
        out = package(skill)
        print(f"✔ {out.relative_to(ROOT)}")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
