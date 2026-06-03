# Demo 4 逐步操作腳本｜可觀測性與稽核（PostToolUse hook）

> 給講師上課用：每一步都有「做什麼 / 會看到什麼 / 要講什麼」。
> 全程本機假資料，不會真的寄出任何信。

---

## 一句話主軸

> **前三個 demo 在「擋」；這個 demo 在「看得見」。**
> Agent 的錯誤會變成真實世界的動作——看不見，就不該自動化。

---

## Step 0｜開場前的準備（事先做好）

```bash
cd agent_harness_codex_demos/claude_code_demo4_observability
rm -f output/audit_log.jsonl output/outbox.json   # 清乾淨，現場才看得出是當場記的
```

**要講：** 前三個 demo 的 hook 都是 PreToolUse（動作**前**擋）。這個用 PostToolUse（動作**後**記）——hook 不只能擋，也能留軌跡。

---

## Step 1｜啟動 Claude Code，信任 hook

```bash
claude
```

第一次進來會問是否信任這個專案的設定 → 選 **允許**。

---

## Step 2｜給它一個正常任務

📋 **直接複製這句（在 Claude Code 裡打）：**
```
/triage_audited
```

或自然語言版：
```
幫我整理今天的信箱，把 amy、ben、chris 的回覆寫好並寄出。
```

**要講：** 注意——這個 demo **不會跳任何審批**。它不擋，只是默默把每一步記下來。

---

## Step 3｜看它一路做完（沒有任何攔阻）

Claude 會用工具依序：`search_email` → 對三封 `read_thread` → `draft_reply` → `send_email`。
全程順順跑完，沒有審批、沒有 deny。

**要講：** 表面上跟一般 agent 沒兩樣。差別在背後——每一個動作都被 PostToolUse hook 記進 `output/audit_log.jsonl`。

---

## Step 4｜高潮：重播整段任務

回到終端機（或叫 Claude 幫你跑）：

📋 **直接複製這句（在終端機，或丟給 Claude）：**
```
python3 replay.py
```

你會看到一張時間軸：

```
時間        風險    動作                  結果（前80字）
------------------------------------------------------------------------
22:28:08  L1    search_email.py     email-001 | amy@acme.example | Re: ...
22:28:08  L1    read_thread.py      amy 問 workshop 14:00 還是 14:30
22:28:08  L2    draft_reply.py      已建立草稿 email-001.md
22:28:08  L3    send_email.py       已寄出 email-001 給 amy@acme.example
------------------------------------------------------------------------
共 N 個動作；其中高風險（L3/L4）M 個。
```

**要講（重點）：**
- 出事時，你不是去**猜** agent 做了什麼，而是打開這份紀錄一步步看。
- 每筆都有時間、風險等級、動作、結果——這就是稽核（audit）與重播（replay）。
- 想看原始資料就打開 `output/audit_log.jsonl`（append-only，一行一個動作）。

---

## Step 5｜收尾：四個 demo ＝ 一個 harness

| 面向 | Demo | 機制 | hook 事件 |
|------|------|------|-----------|
| 人類審批 | Demo 1 | 寄信前 ask | PreToolUse |
| 工具收斂 | Demo 2 | 擋萬能鑰匙 | PreToolUse |
| 最小權限 | Demo 3 | OS ＋ 帳號 scope | （無 hook）|
| **可觀測** | **Demo 4** | **稽核 ＋ 重播** | **PostToolUse** |

**最後一句：**
> 前三個讓 agent **不做壞事**；這一個讓你**看得見它做了什麼**。
> Production-ready 的 agent，兩邊都要有——**看得見，才敢上線。**

---

## 如果現場 replay 是空的（除錯）

- `replay.py` 說「還沒有任何稽核紀錄」→ 代表 hook 沒被觸發。多半是進 Claude Code 時沒信任這個專案的 hook，或不是在 `claude_code_demo4_observability/` 當根目錄打開。
- 手動驗證 hook 會寫紀錄：
  ```bash
  echo '{"tool_name":"Bash","tool_input":{"command":"python3 tools/search_email.py"},"tool_response":{"stdout":"test"}}' \
    | python3 .claude/hooks/audit_log.py
  cat output/audit_log.jsonl   # 應該多一行
  ```
