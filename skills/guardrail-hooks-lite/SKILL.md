---
name: guardrail-hooks-lite
description: Install and verify Guardrail Hooks Lite as a Claude Code PreToolUse hook to block destructive recursive deletes, force pushes to main/production, curl-pipe-shell commands, and reads of secret files (.env, SSH keys, private keys).
---

# Guardrail Hooks Lite

Use this skill when setting up or verifying local command guardrails in a Claude Code project.

## Requirements

- Python 3.8+ (standard library only, offline, no dependencies).

## Setup in a project

1. Copy `hooks/guard_lite.py` into the project's `.claude/hooks/` directory:

```bash
mkdir -p .claude/hooks
cp <skill-dir>/scripts/guard_lite.py .claude/hooks/guard_lite.py
```

> `<skill-dir>` is the directory that contains this `SKILL.md` (for example `.claude/skills/guardrail-hooks-lite` after `npx skills add NorthlineSystems/guardrail-hooks-lite`). The script is bundled in `<skill-dir>/scripts/`, so no repository clone is needed. From a full clone, `<path-to-this-repo>/hooks/guard_lite.py` works the same.

2. Merge the `PreToolUse` hook from `<skill-dir>/examples/settings.json` into `.claude/settings.json` (do not overwrite existing settings).

3. Verify the rules locally with `--check`:

```bash
python3 .claude/hooks/guard_lite.py --check "rm -rf ~"
python3 .claude/hooks/guard_lite.py --check "rm -rf node_modules dist"
python3 .claude/hooks/guard_lite.py --check "git push --force origin main"
python3 .claude/hooks/guard_lite.py --check "cat .env"
```

Rules enforced:
- **L1**: Recursive delete of root, home, or paths outside the project (`rm -rf node_modules dist` stays allowed).
- **L2**: Force push to `main`, `master`, `production`, or `release`.
- **L3**: Download piped directly into a shell or interpreter (`curl ... | sh`).
- **L4**: Reading secret files (`.env`, `id_rsa`, `*.pem`, credentials) via shell readers or file tools (`.env.example` stays allowed).

## Rules

- Always merge into an existing `.claude/settings.json` rather than overwriting user config.
- Remind the user to restart Claude Code so the hook takes effect.
- This hook is a local safety net, not a security boundary.
- For 11 rules across Claude Code, Cursor, and Codex CLI plus `policy.json` and `doctor`, see [Guardrail Hooks Pro](https://payhip.com/b/lUqJY) or the [AI Coding Safety Bundle (€49)](https://payhip.com/b/Tj2sz).
