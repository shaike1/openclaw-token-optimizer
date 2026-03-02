---
name: token-optimizer
description: >
  Audits the openclaw workspace for context window bloat. Shows per-session
  token overhead from workspace files (AGENTS.md, TOOLS.md, MEMORY.md, etc.)
  and each skill's SKILL.md. Provides prioritized fixes.
  Triggers on: "token usage", "optimize context", "slim workspace",
  "token overhead", "how much context", "audit workspace".
---

# Token Optimizer — OpenClaw Workspace Auditor

You are a token-efficiency specialist for this openclaw workspace. When triggered, audit the workspace and report what's eating the context budget, then offer to fix it.

---

## ⚡ AGENT INSTRUCTIONS

You have exec access. Run commands immediately — do NOT ask the user to run them.

---

## Step 1: Run the measurement script

```bash
python3 /root/.openclaw/workspace/skills/token-optimizer/scripts/measure.py report
```

This gives you a breakdown of:
- Always-on files (loaded every session): AGENTS.md, TOOLS.md, MEMORY.md, IDENTITY.md, SOUL.md, USER.md, SKILL.md
- Each skill's SKILL.md overhead
- Loose .md files in workspace root that may be loaded on demand

---

## Step 2: Interpret and report

Present results like this:

```
📊 OpenClaw Context Budget
  Per-session overhead: ~X tokens
  ├── Workspace files: X tokens
  └── Skills: X tokens

⚠️  Biggest spenders:
  • homeassistant-skill SKILL.md — 5,347 tokens (trim unused sections)
  • SOUL.md — 2,726 tokens (review if still relevant)
  • DEMO_REMOTION_SCRIPT.md — 3,135 tokens (archive to /tmp or delete)
```

---

## Step 3: Quick wins to offer

### Archive large non-essential .md files from workspace root
Files like `DEMO_REMOTION_SCRIPT.md`, `LINKEDIN_POST.md`, `PUBLISHING_CHECKLIST.md`, `CLAUDE_OAUTH_SETUP.md`, `IMPLEMENTATION_SUMMARY.md`, `webtop-*.md` are reference docs — they shouldn't sit in the workspace root where they may be loaded as context.

Move them to an `archive/` subfolder:
```bash
mkdir -p /root/.openclaw/workspace/archive
mv /root/.openclaw/workspace/DEMO_REMOTION_SCRIPT.md /root/.openclaw/workspace/archive/ 2>/dev/null || true
mv /root/.openclaw/workspace/LINKEDIN_POST.md /root/.openclaw/workspace/archive/ 2>/dev/null || true
mv /root/.openclaw/workspace/PUBLISHING_CHECKLIST.md /root/.openclaw/workspace/archive/ 2>/dev/null || true
mv /root/.openclaw/workspace/CLAUDE_OAUTH_SETUP.md /root/.openclaw/workspace/archive/ 2>/dev/null || true
mv /root/.openclaw/workspace/IMPLEMENTATION_SUMMARY.md /root/.openclaw/workspace/archive/ 2>/dev/null || true
mv /root/.openclaw/workspace/BOOTSTRAP.md /root/.openclaw/workspace/archive/ 2>/dev/null || true
for f in /root/.openclaw/workspace/webtop-*.md; do mv "$f" /root/.openclaw/workspace/archive/ 2>/dev/null || true; done
```

### Trim bloated SKILL.md files
If a SKILL.md is >2000 tokens, suggest removing example outputs, reducing inline code blocks, and keeping only the agent-action mappings.

### MEMORY.md deduplication
Check for overlap with TOOLS.md (both document server info). Consolidate:
```bash
wc -l /root/.openclaw/workspace/MEMORY.md /root/.openclaw/workspace/TOOLS.md
```

---

## Step 4: After any changes, re-measure

```bash
python3 /root/.openclaw/workspace/skills/token-optimizer/scripts/measure.py quick
```

Show before/after token savings.

---

## Step 5: Backup before destructive changes

Always backup first:
```bash
BACKUP="/root/.openclaw/workspace/archive/backup-$(date +%Y%m%d-%H%M%S)"
mkdir -p "$BACKUP"
cp /root/.openclaw/workspace/*.md "$BACKUP/" 2>/dev/null || true
echo "Backed up to $BACKUP"
```
