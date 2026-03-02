# OpenClaw Token Optimizer 🪄

A skill for [OpenClaw](https://github.com/openclaw) that audits your workspace context overhead and reduces per-session token usage.

## The Problem

Every message to your OpenClaw bot re-sends everything: workspace files (AGENTS.md, TOOLS.md, MEMORY.md, SOUL.md, IDENTITY.md), every skill's SKILL.md, and loose .md files in your workspace root. The more you've customized OpenClaw, the more tokens are wasted before your first word.

**Real example on this server:**
| | Tokens |
|---|---|
| Before optimization | ~20,800/session |
| After optimization | ~14,500/session |
| **Saved** | **~6,300 (30%)** |

## What It Does

One command — the bot runs `measure.py` and gives you a prioritized breakdown:

```
📊 OpenClaw Context Budget
  Per-session overhead: ~14,500 tokens
  ├── Workspace files:  7,639 tokens
  └── Skills:           6,890 tokens

💡 Quick wins:
  • Trim homeassistant-skill SKILL.md (5,347 → 1,057 tokens)
  • Archive stale root .md files (~8,000 tokens recovered)
  • Slim SOUL.md (2,726 tokens)
```

Everything gets backed up before any change.

## Install

```bash
# Clone into your openclaw workspace skills folder
git clone https://github.com/shaike1/openclaw-token-optimizer \
  ~/.openclaw/workspace/skills/token-optimizer
```

## Usage

Ask your OpenClaw bot:
- `"audit workspace tokens"`
- `"how much context am I using"`
- `"optimize context"`
- `"token overhead"`

## How It Works

### `scripts/measure.py`

Scans your openclaw workspace and estimates per-session token overhead:
- **Always-on files** — `AGENTS.md`, `TOOLS.md`, `MEMORY.md`, `SOUL.md`, `IDENTITY.md`, `USER.md`, `SKILL.md`
- **Skills** — each skill's `SKILL.md` frontmatter + content
- **Loose .md files** — anything in workspace root that may be loaded on demand

Run manually:
```bash
python3 scripts/measure.py report   # full breakdown
python3 scripts/measure.py quick    # one-liner
```

### `SKILL.md`

Agent instructions that tell OpenClaw how to:
1. Run the measurement script
2. Present results clearly
3. Backup before changes
4. Archive stale files and trim bloated SKILL.md files

## What We Optimized

| File | Before | After | Saved |
|---|---|---|---|
| `homeassistant-skill` SKILL.md | 5,347 tokens | 1,057 tokens | −4,290 |
| `google-calendar-api` SKILL.md | 2,614 tokens | 611 tokens | −2,003 |
| Stale root `.md` files (13 files) | ~9,700 tokens | moved to `archive/` | −8,000 |

**Technique:** Per-domain/per-operation example sections were replaced with a single reference table + one reusable code pattern. The model is smart enough to construct the right calls from a compact reference.

## Requirements

- Python 3.8+
- OpenClaw workspace at `~/.openclaw/workspace/` (configurable via `OPENCLAW_WORKSPACE` env var)

## License

MIT
