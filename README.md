# secret-guard

A Claude Code plugin with one `PreToolUse` hook. It blocks API tokens and keys from being written into files or commands, and blocks `.env` and key files from being committed.

## Install

```
/plugin marketplace add Hira7388/secret-guard
/plugin install secret-guard@secret-guard
```

Requires **Python 3.8+** (`python3` or `python` on your PATH) and `bash` (Git Bash on Windows). If Python is not found, the hook skips the check and prints a warning instead of failing.

## What it blocks

The hook scans every string in the tool input of `Write`, `Edit`, `MultiEdit`, `NotebookEdit`, `Bash` and `PowerShell`.

| Kind | Pattern starts with |
| --- | --- |
| Hugging Face token | `hf_...` |
| GitHub token | `ghp_...`, `gho_...`, `ghu_...`, `ghs_...`, `ghr_...`, `github_pat_...` |
| AWS access key | `AKIA...`, `ASIA...` |
| Google API key | `AIza...` |
| Slack token | `xoxb-...`, `xoxp-...` and similar |
| Anthropic API key | `sk-ant-...` |
| OpenAI API key | `sk-...`, `sk-proj-...` (32+ chars) |
| Private key | a PEM `BEGIN ... PRIVATE KEY` header |
| JWT | three base64url parts starting with `eyJ` |

It also blocks `git add` and `git commit` commands that name `.env`, `.env.*` (except `.env.example`), `*.pem`, `*.key` or `id_rsa*`, and any `git add -f` / `--force`.

A block exits with code 2 and names only the kind of secret, never the value.

## Limits

- `git add .` and `git add -A` do not name the file, so the hook cannot see them. Keep secret files in `.gitignore`.
- Only known prefixes are matched. A plain password with no prefix is not caught.
- A commit message that contains a word like `.env` can cause a false block.
- There is no config or allow list in v0.1. If a false block gets in your way, disable the plugin in `/plugin` and open an issue.

## Test

```
python -m unittest discover tests
```

## License

MIT

---

## 한국어 요약

Claude Code가 API 토큰·키를 파일이나 명령에 쓰는 것, 그리고 `.env`·키 파일을 커밋하는 것을 막는 hook 플러그인입니다.

- 설치: 위 `Install`의 두 줄을 실행합니다. Python 3.8+와 bash가 필요합니다.
- 차단 대상: Hugging Face, GitHub, AWS, Google, Slack, Anthropic, OpenAI 키, 비공개 키 헤더, JWT. `.env`, `.env.*`(`.env.example` 제외), `*.pem`, `*.key`, `id_rsa*` 커밋과 `git add -f`도 막습니다.
- 한계: `git add .`와 `git add -A`는 못 잡으므로 `.gitignore`를 함께 쓰세요. 접두사 없는 비밀번호는 못 잡습니다. v0.1에는 설정이 없습니다.
- 테스트: `python -m unittest discover tests`
