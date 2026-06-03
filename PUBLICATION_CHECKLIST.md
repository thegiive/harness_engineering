# Public GitHub Checklist

Run this before creating a public GitHub repository.

## Content

- [ ] Confirm the four intended demo folders are present:
  - `claude_code_demo1/`
  - `claude_code_demo2/`
  - `claude_code_demo3_account_permission/`
  - `claude_code_demo4_observability/`
- [ ] Confirm all sample emails, names, domains, tokens, and customer records are fake.
- [ ] Confirm no course-private PDFs, decks, screenshots, recordings, or customer files are inside this folder.
- [ ] Confirm generated `output/` files are not committed, unless intentionally moved into a `sample_output/` folder.

## Safety

- [ ] Confirm tools do not send real email.
- [ ] Confirm tools do not call real external APIs.
- [ ] Confirm `.claude/settings.local.json` is not committed.
- [ ] Confirm no API keys, OAuth tokens, cookies, or real credentials exist:

```bash
rg -n "api[_-]?key|secret|token|password|authorization|bearer|cookie|sk-" .
```

## Validation

```bash
python3 -m py_compile \
  claude_code_demo1/.claude/hooks/approve_send.py \
  claude_code_demo1/tools/send_email.py \
  claude_code_demo2/.claude/hooks/permission_gate.py \
  claude_code_demo2/tools/*.py \
  claude_code_demo3_account_permission/tools/*.py \
  claude_code_demo4_observability/.claude/hooks/audit_log.py \
  claude_code_demo4_observability/tools/*.py \
  claude_code_demo4_observability/replay.py
```

```bash
for file in \
  claude_code_demo1/.claude/settings.json \
  claude_code_demo2/.claude/settings.json \
  claude_code_demo2/tools/registry.json \
  claude_code_demo3_account_permission/account/policy.json \
  claude_code_demo3_account_permission/account/token.json \
  claude_code_demo4_observability/.claude/settings.json \
  data/emails.json
do
  python3 -m json.tool "$file" >/dev/null
done
```

## Suggested Publish Commands

From this folder:

```bash
git init
git add .
git status
git commit -m "Add agent harness engineering demos"
git branch -M main
git remote add origin git@github.com:<owner>/<repo>.git
git push -u origin main
```

