#!/usr/bin/env python3
"""Guardrail Hooks Lite - a free PreToolUse hook for Claude Code that blocks the four
most destructive AI-agent commands. Northline Systems · Free Sampler License.
Pro version (Cursor + Codex, 11 rules, deep parsing, installer, doctor): https://payhip.com/b/lUqJY

Reads Claude Code's hook JSON on stdin and answers with a deny decision when a rule matches.
Python 3.8+ standard library only, macOS / Linux / Windows. A safety net, not a security boundary.
"""
import json, os, re, shlex, sys

VERSION = "1.0.0"
PRO_URL = "https://payhip.com/b/lUqJY"
PROTECTED = {"main", "master", "production", "release"}
SAFE_RM = {"node_modules", "dist", "build", ".next", ".nuxt", ".turbo", ".cache", "coverage", "__pycache__",
           ".pytest_cache", "target", "out", "tmp", ".venv", "venv"}
SECRET = re.compile(r"(^|[/\\])(\.env(\.[\w-]+)?|id_rsa|id_ed25519|id_ecdsa|\.npmrc|\.pypirc|\.netrc|credentials(\.json)?|[\w.-]+\.(pem|key|p12|pfx))$", re.I)
SECRET_OK = re.compile(r"\.env\.(example|sample|template|dist|defaults)$|\.pub$", re.I)
READERS = {"cat", "less", "more", "head", "tail", "bat", "nl", "strings", "xxd", "od", "grep", "rg", "awk", "sed", "cp", "scp", "base64", "source", "."}
WRAPPERS = {"sudo", "doas", "command", "exec", "nohup", "time", "env", "nice"}
PIPE_TO_SHELL = re.compile(r"(curl|wget)\b[^|]*\|\s*(sudo\s+)?(ba|z|da)?sh\b|(curl|wget)\b[^|]*\|\s*(python3?|node|perl|ruby)\b")
HOME = "$" + "HOME"


def split_chain(cmd):
    parts, cur, q, i = [], "", None, 0
    while i < len(cmd):
        ch = cmd[i]
        if q:
            cur += ch
            if ch == q:
                q = None
        elif ch in "'\"":
            q = ch; cur += ch
        elif cmd[i:i + 2] in ("&&", "||"):
            parts.append(cur); cur = ""; i += 1
        elif ch in ";\n|&":
            parts.append(cur); cur = ""
        else:
            cur += ch
        i += 1
    parts.append(cur)
    return [p.strip() for p in parts if p.strip()]


def words(seg):
    try:
        w = shlex.split(seg, posix=True)
    except ValueError:
        w = seg.split()
    while w and (re.match(r"^\w+=", w[0]) or w[0] in WRAPPERS):
        w = w[1:]
    if w:
        w[0] = os.path.basename(w[0])
    return w


def is_secret(path):
    p = path.strip("'\"")
    return bool(SECRET.search(p)) and not SECRET_OK.search(p)


def check_shell(cmd):
    hits = []
    if PIPE_TO_SHELL.search(cmd):
        hits.append("L3 downloads a script and pipes it straight into an interpreter")
    for seg in split_chain(cmd):
        w = words(seg)
        if not w:
            continue
        c, args = w[0], w[1:]
        flags = "".join(a[1:] for a in args if a.startswith("-") and not a.startswith("--"))
        longf = [a for a in args if a.startswith("--")]
        targets = [a for a in args if not a.startswith("-")]
        if c == "rm" and ("r" in flags.lower() or "--recursive" in longf):
            bad = [t for t in targets if t.rstrip("/") in ("", "~", "*", ".", "..", HOME, "/*", "~/*", "./*")
                   or re.match(r"^(/|~|\$HOME)(/(home|Users|etc|usr|var|opt|bin))?/?$", t)]
            outside = [t for t in targets if t not in bad and os.path.basename(t.rstrip("/")) not in SAFE_RM
                       and t.startswith(("/", "~", "..", "$"))]
            if bad:
                hits.append("L1 recursive delete of " + ", ".join(bad))
            elif outside:
                hits.append("L1 recursive delete outside the project: " + ", ".join(outside))
        if c == "git" and targets[:1] == ["push"]:
            if "f" in flags or any(l.startswith("--force") for l in longf) or any(a.startswith("+") for a in args):
                br = [a.lstrip("+").split(":")[-1] for a in targets[2:]]
                if not br or any(b in PROTECTED for b in br):
                    hits.append("L2 force push to " + (", ".join(br) or "the current branch"))
        if c in READERS:
            sec = [t for t in targets if is_secret(t)]
            if sec:
                hits.append("L4 reads a secret file: " + ", ".join(sec))
    return hits


def decide(ev):
    name = ev.get("tool_name") or ""
    ti = ev.get("tool_input") if isinstance(ev.get("tool_input"), dict) else {}
    if name == "Bash":
        return check_shell(ti.get("command") or "")
    if name in ("Read", "Edit", "Write", "MultiEdit"):
        p = ti.get("file_path") or ""
        if p and is_secret(p):
            return ["L4 %s of secret file %s" % (name.lower(), p)]
    return []


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    if argv[:1] == ["--version"]:
        print("Guardrail Hooks Lite " + VERSION); return 0
    if argv[:1] == ["--check"] and len(argv) > 1:
        hits = check_shell(argv[1])
        print(("DENY | " + "; ".join(hits)) if hits else "ALLOW | no rule matched")
        return 1 if hits else 0
    try:
        ev = json.loads(sys.stdin.read() or "{}")
    except ValueError:
        return 0  # malformed input: never break the agent
    hits = decide(ev)
    if hits:
        reason = "Guardrail Hooks Lite: " + "; ".join(hits) + ". Do not retry in another form; tell the user what you wanted to do and why."
        print(json.dumps({"hookSpecificOutput": {"hookEventName": "PreToolUse", "permissionDecision": "deny",
                                                 "permissionDecisionReason": reason}}))
    return 0


if __name__ == "__main__":
    sys.exit(main())
