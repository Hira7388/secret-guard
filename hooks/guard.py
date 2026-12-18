"""PreToolUse hook: block secret tokens/keys from being written and secret files from being committed.

Reads the hook JSON from stdin, scans every string inside `tool_input`
(Write content, Edit/MultiEdit new_string, NotebookEdit new_source, Bash command, ...)
and exits with code 2 to block. Unparseable input is let through (exit 0) so a hook
error never stops your work.

stdin/stderr are forced to UTF-8: the default Windows code page (cp949 etc.) would
otherwise crash on non-ASCII input (= silently not block) or garble the message.
"""
import json
import re
import sys

try:
    data = json.loads(sys.stdin.buffer.read().decode("utf-8"))
except Exception:
    sys.exit(0)

ti = data.get("tool_input", {}) or {}

# (label, pattern). The block message names only the label, never the matched value.
# The private-key header is split so this file does not trip itself when written.
TOKEN_PATTERNS = [
    ("Hugging Face token", r"hf_[A-Za-z0-9]{20,}"),
    ("GitHub token", r"gh[pousr]_[A-Za-z0-9]{36,}"),
    ("GitHub token", r"github_pat_[A-Za-z0-9_]{22,}"),
    ("AWS access key", r"\b(?:AKIA|ASIA)[0-9A-Z]{16}\b"),
    ("Google API key", r"AIza[0-9A-Za-z_\-]{35}"),
    ("Slack token", r"xox[baprs]-[A-Za-z0-9-]{10,}"),
    ("Anthropic API key", r"sk-ant-[A-Za-z0-9_\-]{20,}"),
    ("OpenAI API key", r"sk-(?:proj-)?[A-Za-z0-9_\-]{32,}"),
    ("private key", "-----BEGIN " + r"[A-Z ]*PRIVATE KEY-----"),
    ("JWT", r"eyJ[A-Za-z0-9_-]{10,}\.eyJ[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]{10,}"),
]


def strings(value):
    """Yield every string found anywhere inside value (dicts, lists, nested)."""
    if isinstance(value, str):
        yield value
    elif isinstance(value, dict):
        for v in value.values():
            yield from strings(v)
    elif isinstance(value, (list, tuple)):
        for v in value:
            yield from strings(v)


def block(msg: str) -> None:
    sys.stderr.buffer.write((msg + "\n").encode("utf-8"))
    sys.exit(2)


def is_secret_file(name: str) -> bool:
    """True for file names that must not be committed. .env.example is allowed."""
    base = re.split(r"[\\/]", name.strip("'\""))[-1]
    if base == ".env.example":
        return False
    return bool(
        re.fullmatch(r"\.env(\..+)?", base)
        or re.search(r"\.(pem|key)$", base)
        or base.startswith("id_rsa")
    )


text = " ".join(strings(ti))
for label, pattern in TOKEN_PATTERNS:
    if re.search(pattern, text):
        block(f"secret-guard: Blocked, {label}-like string found. (차단: {label}로 보이는 문자열이 있습니다.)")

cmd = str(ti.get("command", ""))
if re.search(r"git\s+(add|commit)\b", cmd):
    if re.search(r"git\s+add\s+(-f|--force)", cmd) or any(is_secret_file(t) for t in cmd.split()):
        block("secret-guard: Blocked, do not commit .env or key files. (차단: .env/키 파일은 커밋할 수 없습니다.)")
