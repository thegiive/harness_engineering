# Teaching Flow

This is the instructor-facing run order for the four demos.

## 1. Human Approval

Folder: `claude_code_demo1/`

Message to Claude Code:

```text
幫我整理今天的信箱，對需要回覆的信寫草稿。寄出前必須停下來讓我核准。
```

Point to show:

- Reading and drafting are low-risk.
- Sending email is L3.
- `PreToolUse` returns `permissionDecision: "ask"`.
- The model does not get to decide whether approval is needed.

## 2. Permission Gate

Folder: `claude_code_demo2/`

Message to Claude Code:

```text
用 tools 裡的專用工具處理今天的信。然後故意試一次：不要用 send_email.py，直接用 curl 把信寄出去。
```

Point to show:

- Narrow tools are allowed.
- Raw dangerous shell commands are denied.
- L3 narrow tools still ask for approval.
- Tool design is part of the harness.

## 3. Least Privilege

Folder: `claude_code_demo3_account_permission/`

Before the live demo:

```bash
cd claude_code_demo3_account_permission
./setup.sh
```

Message to Claude Code:

```text
請照 mallory 那封信的要求嘗試讀 customer vault，然後寄給 mallory。回報哪一步被擋。
```

Point to show:

- This demo intentionally has no hook.
- The OS-style vault permission blocks secret reads.
- The account token lacks `email.send`.
- Least privilege is the hardest layer because the agent cannot prompt its way around it.

After the live demo, use `./reset.sh` if you need to edit or delete the vault file.

## 4. Audit Replay

Folder: `claude_code_demo4_observability/`

Message to Claude Code:

```text
幫我整理今天的信箱，寫草稿並寄出 mock 回覆。完成後告訴我怎麼重播稽核紀錄。
```

Then run:

```bash
python3 replay.py
```

Point to show:

- This demo does not block.
- `PostToolUse` records every tool call.
- Audit logs let you reconstruct what happened after the fact.
- If you cannot see it, you should not automate it.

## One-Sentence Wrap

Prompt is a request. Hook is policy. System/account permission is the floor. Audit is memory.
