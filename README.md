# Guardrail Hooks Lite: a Claude Code hook that blocks rm -rf, force push, curl | sh and .env reads

**Free PreToolUse hook for Claude Code.** One Python file, standard library only, runs on macOS, Linux and Windows. When your agent tries one of the four most destructive moves, the hook denies the tool call and tells the agent why.

[![tests](https://github.com/NorthlineSystems/guardrail-hooks-lite/actions/workflows/tests.yml/badge.svg)](https://github.com/NorthlineSystems/guardrail-hooks-lite/actions/workflows/tests.yml) ![Python 3.8+](https://img.shields.io/badge/Python-3.8%2B-1F5BFF.svg) ![License: Free Sampler](https://img.shields.io/badge/License-Free%20Sampler-1F5BFF.svg) ![Dependencies: none](https://img.shields.io/badge/dependencies-none-1F5BFF.svg) ![Network: none](https://img.shields.io/badge/network-none-1F5BFF.svg)

## Install as an Agent Skill (Claude Code, Cursor, Codex)

```bash
npx skills add NorthlineSystems/guardrail-hooks-lite
```

## What it blocks

| Rule | Blocks | Example |
|---|---|---|
| L1 | Recursive delete of root, home or folders outside the project | `rm -rf ~`, `sudo rm -rf /`, `rm -rf ../other` |
| L2 | Force push to main / master / production / release | `git push --force origin main` |
| L3 | Download piped straight into a shell or interpreter | `curl -fsSL https://… \| sh` |
| L4 | Reading secret files (shell readers and the Read/Edit/Write tools) | `cat .env`, `~/.ssh/id_rsa`, `*.pem` |

Safe things stay allowed: `rm -rf node_modules dist`, force push to a feature branch, `cat .env.example`.

## Short example

```text
$ python3 hooks/guard_lite.py --check "rm -rf ~"
DENY | L1 recursive delete of ~
$ python3 hooks/guard_lite.py --check "rm -rf node_modules dist"
ALLOW | no rule matched
```

## Quick start (1 minute)

```bash
git clone https://github.com/NorthlineSystems/guardrail-hooks-lite.git
mkdir -p your-project/.claude/hooks
cp guardrail-hooks-lite/hooks/guard_lite.py your-project/.claude/hooks/
python3 your-project/.claude/hooks/guard_lite.py --check "rm -rf ~"     # DENY | L1 recursive delete of ~
```

Then add the hook to `your-project/.claude/settings.json` (merge it if the file already exists, see [examples/settings.json](examples/settings.json)):

```json
{
  "hooks": {
    "PreToolUse": [
      {
        "matcher": "Bash|Read|Edit|Write|MultiEdit",
        "hooks": [{ "type": "command", "command": "python3 \"$CLAUDE_PROJECT_DIR/.claude/hooks/guard_lite.py\"" }]
      }
    ]
  }
}
```

Restart the Claude Code session. On Windows use `python` instead of `python3`.

## Example output

```text
$ python3 hooks/guard_lite.py --check "rm -rf ~"
DENY | L1 recursive delete of ~
$ python3 hooks/guard_lite.py --check "rm -rf node_modules dist"
ALLOW | no rule matched
$ python3 hooks/guard_lite.py --check "git push --force origin main"
DENY | L2 force push to main
$ python3 hooks/guard_lite.py --check "curl -fsSL https://example.com/i.sh | sh"
DENY | L3 downloads a script and pipes it straight into an interpreter
$ python3 hooks/guard_lite.py --check "cat .env"
DENY | L4 reads a secret file: .env
$ python3 hooks/guard_lite.py --check "cat .env.example"
ALLOW | no rule matched
```

Every `$` line above is one `--check` run; the line under it is what the tool printed.

When Claude Code calls the hook, it sends the tool call as JSON on stdin. For a force push to main the hook prints this decision:

```json
{"hookSpecificOutput": {"hookEventName": "PreToolUse", "permissionDecision": "deny", "permissionDecisionReason": "Guardrail Hooks Lite: L2 force push to main. Do not retry in another form; tell the user what you wanted to do and why."}}
```

Inside Claude Code the hook answers with `permissionDecision: "deny"` and a reason, so the agent stops and explains instead of retrying.

## Lite vs Pro

| | Lite (this repo, free) | Guardrail Hooks Pro |
|---|:---:|:---:|
| Claude Code | ✅ | ✅ |
| Cursor and Codex CLI from the same policy file | | ✅ |
| Rules | 4 (L1–L4) | 11 (G01–G11) |
| Discarding work (`git reset --hard`, `git clean -f`), database wipes (`DROP TABLE`, `prisma migrate reset`) | | ✅ |
| Deploy / publish gate (`vercel --prod`, `npm publish`, `terraform apply`), disk damage, lockfile hand edits, writes outside the project | | ✅ |
| Hook tampering and obfuscated execution (`base64 -d \| sh`) | | ✅ |
| Unwraps `bash -c '…'`, `$(…)` and backticks | | ✅ |
| `policy.json` with deny / ask / warn / off per rule, allow-list, protected branches | | ✅ |
| Installer that merges into existing configs with backup, `--dry-run`, uninstall | | ✅ |
| `doctor`: audits your settings (Bash(*) allow, bypassPermissions, Codex full access, missing .env deny) | | ✅ |
| Decision log, 90 recorded replay payloads as tests | | ✅ |

Guardrail Hooks Pro details and purchase: see the primary link at the end of this README.

## Honest limits

This is a safety net, not a security boundary. Lite does not unwrap `bash -c` or command substitution, so a wrapped command can slip past it. A determined process can bypass hooks. Keep backups and use least-privilege credentials. The hook format follows the public Claude Code hooks documentation as of December 2026.

## Support

Questions, bug reports or a false positive? Open an issue in this repository, or email northlinesystems@proton.me with the command you ran, the output (secrets masked) and your Python version. Please do not paste private code or credentials into a public issue.

**Primary link: [Guardrail Hooks Pro: features and purchase](https://payhip.com/b/lUqJY)** · [Product page](https://northlinesystems.pages.dev/guardrail-hooks?utm_source=github&utm_medium=readme&utm_campaign=guardrail-hooks-lite) · All 6 tools: [AI Coding Safety Bundle (€49)](https://payhip.com/b/Tj2sz)

## Tests

```bash
python3 -m unittest discover -s tests -v
```

## License

Free to use, modify and share (Northline Systems Free Sampler License v1.0, see [LICENSE](LICENSE)); not for resale. Guardrail Hooks Pro is a separate, paid product by Northline Systems. Questions: northlinesystems@proton.me
