"""Run: python -m unittest discover tests

Fake tokens are built from pieces at run time so no real-looking secret sits in this file.
"""
import json
import pathlib
import subprocess
import sys
import unittest

GUARD = pathlib.Path(__file__).resolve().parent.parent / "hooks" / "guard.py"
A = "a" * 40

TOKENS = {
    "hf": "hf_" + A,
    "github": "gh" + "p_" + A,
    "github_pat": "github" + "_pat_" + A,
    "aws": "AK" + "IA" + "ABCDEFGHIJKLMNOP",
    "google": "AI" + "za" + A[:35],
    "slack": "xo" + "xb-" + "1234567890-abc",
    "anthropic": "sk-" + "ant-" + A,
    "openai": "sk-" + "proj-" + A,
    "private_key": "-----BEGIN " + "RSA PRIVATE KEY-----",
    "jwt": "ey" + "J" + "abcdefghijk" + ".ey" + "J" + "abcdefghijk" + ".abcdefghijk",
}


def run(tool_input, raw=None):
    payload = raw if raw is not None else json.dumps({"tool_input": tool_input}).encode("utf-8")
    return subprocess.run([sys.executable, str(GUARD)], input=payload, capture_output=True)


class GuardTest(unittest.TestCase):
    def test_each_token_is_blocked_without_leaking_it(self):
        for name, token in TOKENS.items():
            with self.subTest(name):
                p = run({"content": "x = '" + token + "'"})
                self.assertEqual(p.returncode, 2)
                self.assertNotIn(token, p.stderr.decode("utf-8", "replace"))

    def test_token_inside_nested_tool_input_is_blocked(self):
        multi = {"edits": [{"old_string": "a", "new_string": TOKENS["hf"]}]}
        self.assertEqual(run(multi).returncode, 2)
        self.assertEqual(run({"new_source": TOKENS["github"]}).returncode, 2)

    def test_secret_files_cannot_be_committed(self):
        for cmd in ["git add .env", "git add .env.local", "git commit -m x .env.production",
                    "git add key.pem", "git add certs/server.key", "git add id_rsa",
                    "git add C:\\x\\.env.local", "git add -f a.txt"]:
            with self.subTest(cmd):
                self.assertEqual(run({"command": cmd}).returncode, 2)

    def test_normal_input_passes(self):
        for ti in [{"command": "git add .env.example"}, {"command": "git status"},
                   {"command": "git add app.py"}, {"command": "git commit -m 'msg'"},
                   {"content": "hello \ud55c\uae00 sk-abc"}]:
            with self.subTest(ti):
                self.assertEqual(run(ti).returncode, 0)

    def test_korean_text_with_token_is_blocked(self):
        self.assertEqual(run({"content": "\ud55c\uae00 " + TOKENS["hf"]}).returncode, 2)

    def test_broken_input_passes(self):
        self.assertEqual(run(None, raw=b"not json \xff").returncode, 0)


if __name__ == "__main__":
    unittest.main()
