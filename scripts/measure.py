#!/usr/bin/env python3
"""
Token Optimizer - Openclaw workspace token usage measurer.
Usage:
  python3 measure.py report        — full report
  python3 measure.py quick         — one-line summary
"""

import os
import sys
from pathlib import Path

WORKSPACE = Path(os.environ.get("OPENCLAW_WORKSPACE", Path.home() / ".openclaw" / "workspace"))
CHARS_PER_TOKEN = 4  # rough estimate

# Files loaded every session (always-on context)
ALWAYS_ON = ["AGENTS.md", "TOOLS.md", "MEMORY.md", "IDENTITY.md", "SOUL.md", "USER.md", "SKILL.md"]

# These are reference/archive files — not loaded automatically
SKIP_PATTERNS = ["memory/", ".git/", "__pycache__", ".pyc", "venv/", "node_modules/"]


def tokens(path: Path) -> int:
    try:
        return len(path.read_bytes()) // CHARS_PER_TOKEN
    except Exception:
        return 0


def should_skip(path: Path) -> bool:
    s = str(path)
    return any(p in s for p in SKIP_PATTERNS)


def report():
    print("\n🔍 OpenClaw Token Optimizer — Workspace Audit\n")
    total = 0

    # Always-on workspace files
    print("📄 Always-on workspace files:")
    always_total = 0
    for name in ALWAYS_ON:
        p = WORKSPACE / name
        if p.exists():
            t = tokens(p)
            always_total += t
            flag = " ⚠️  (>1000)" if t > 1000 else ""
            print(f"   {t:>6} tokens  {name}{flag}")
    print(f"   {'─'*30}")
    print(f"   {always_total:>6} tokens  subtotal\n")
    total += always_total

    # Skills
    skills_dir = WORKSPACE / "skills"
    print("🧠 Skills (SKILL.md loaded per session):")
    skills_total = 0
    if skills_dir.exists():
        for skill in sorted(skills_dir.iterdir()):
            skill_md = skill / "SKILL.md"
            if skill_md.exists():
                t = tokens(skill_md)
                skills_total += t
                flag = " ⚠️  (>2000)" if t > 2000 else ""
                print(f"   {t:>6} tokens  {skill.name}{flag}")
    print(f"   {'─'*30}")
    print(f"   {skills_total:>6} tokens  subtotal\n")
    total += skills_total

    # Loose .md files in workspace root that are NOT always-on
    print("📁 Other .md files in workspace root (may be loaded on demand):")
    other_total = 0
    other_files = []
    for p in sorted(WORKSPACE.glob("*.md")):
        if p.name not in ALWAYS_ON and not should_skip(p):
            t = tokens(p)
            other_total += t
            other_files.append((t, p.name))
    if other_files:
        for t, name in sorted(other_files, reverse=True)[:10]:
            flag = " ⚠️  (large)" if t > 1500 else ""
            print(f"   {t:>6} tokens  {name}{flag}")
        if len(other_files) > 10:
            remaining = sum(t for t, _ in other_files[10:])
            print(f"   {remaining:>6} tokens  ...and {len(other_files)-10} more files")
    else:
        print("   (none)")
    print(f"   {'─'*30}")
    print(f"   {other_total:>6} tokens  subtotal (not all loaded per session)\n")

    print(f"{'═'*44}")
    print(f"   {always_total + skills_total:>6} tokens  per-session overhead (workspace + skills)")
    print(f"   {total + other_total:>6} tokens  total workspace size")
    print()

    # Quick wins
    wins = []
    for name in ALWAYS_ON:
        p = WORKSPACE / name
        if p.exists() and tokens(p) > 1000:
            wins.append(f"Slim {name} ({tokens(p)} tokens)")
    if skills_dir.exists():
        for skill in skills_dir.iterdir():
            skill_md = skill / "SKILL.md"
            if skill_md.exists() and tokens(skill_md) > 2000:
                wins.append(f"Trim {skill.name} SKILL.md ({tokens(skill_md)} tokens)")
    for t, name in sorted(other_files, reverse=True)[:3]:
        if t > 1500:
            wins.append(f"Archive or move {name} ({t} tokens, not always needed)")

    if wins:
        print("💡 Quick wins:")
        for w in wins:
            print(f"   • {w}")
    else:
        print("✅ Setup looks lean — no obvious quick wins.")
    print()


def quick():
    always_total = sum(
        tokens(WORKSPACE / name)
        for name in ALWAYS_ON
        if (WORKSPACE / name).exists()
    )
    skills_dir = WORKSPACE / "skills"
    skills_total = sum(
        tokens(skill / "SKILL.md")
        for skill in skills_dir.iterdir()
        if (skill / "SKILL.md").exists()
    ) if skills_dir.exists() else 0
    total = always_total + skills_total
    print(f"~{total} tokens per-session overhead ({always_total} workspace + {skills_total} skills)")


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "report"
    if cmd == "quick":
        quick()
    else:
        report()
