# Demo 4（Claude Code 版）｜可觀測性與稽核：看得見才敢上線

前三個 demo 都在講**「擋」**（prevent）：

- **Demo 1**：prompt ＋ hook（寄信前 ask）
- **Demo 2**：tool 設計 ＋ hook（擋萬能鑰匙）
- **Demo 3**：system / account 權限（OS ＋ 帳號擋）

這個 demo 換一個維度：**「看得見、留得下紀錄」**（observe / audit）。

> 課程原話：**Agent 的錯誤會變成真實世界的動作。看不見，就不該自動化。**
> Harness 必須記錄每一次工具呼叫、輸入、輸出，而且能**重播一次任務**。

---

## 用的是新的 hook 事件：PostToolUse

前三個 demo 的 hook 都是 **PreToolUse**（動作執行**前**，用來擋）。
這個 demo 用 **PostToolUse**（動作執行**後**）——它**不擋任何東西**，只在每個動作之後留下一筆稽核紀錄。

> 重點教學：hook 不只能「擋」，也能「記錄」。Pre 用來把關，Post 用來留軌跡。

---

## 它怎麼運作

```
Claude 每跑一個 Bash 動作
        │
        ▼
PostToolUse hook（audit_log.py）
        │  記下：時間、風險等級、動作、指令、結果前 80 字
        ▼
output/audit_log.jsonl   ← append-only 稽核日誌
        │
        ▼
python3 replay.py        ← 重播：把日誌變成人看得懂的時間軸
```

`replay.py` 輸出範例：

```
時間        風險    動作                  結果（前80字）
------------------------------------------------------------------------
22:28:08  L1    search_email.py     email-001 | amy@acme.example | Re: ...
22:28:08  L1    read_thread.py      amy 問 workshop 14:00 還是 14:30
22:28:08  L2    draft_reply.py      已建立草稿 email-001.md
22:28:08  L3    send_email.py       已寄出 email-001 給 amy@acme.example
------------------------------------------------------------------------
共 4 個動作；其中高風險（L3/L4）1 個。
```

---

## 檔案

```
claude_code_demo4_observability/
├── .claude/
│   ├── skills/triage_audited/SKILL.md  # 任務：用工具處理信箱
│   ├── settings.json                   # 註冊 PostToolUse hook
│   └── hooks/audit_log.py              # 稽核：每個動作後記一筆
├── tools/
│   ├── search_email.py / read_thread.py / draft_reply.py / send_email.py
├── replay.py                           # 重播一次任務
├── data/emails.json
└── output/
    ├── audit_log.jsonl   # 稽核日誌（跑完才會出現）
    └── outbox.json
```

---

## 怎麼跑

```bash
cd claude_code_demo4_observability
claude                  # 信任這個專案的 hook
```

1. 輸入 `/triage_audited`（或說「幫我整理今天的信並寄出回覆」）。
2. Claude 用工具一步步做事——你**不會**看到任何審批，因為這個 demo 不擋。
3. 做完後執行：
   ```bash
   python3 replay.py
   ```
   把整段任務重播出來：每一步做了什麼、風險多高、結果如何。

---

## 四個 demo 合起來：一個 harness 的全貌

| 面向 | Demo | 機制 | hook 事件 |
|------|------|------|-----------|
| 人類審批 | Demo 1 | 寄信前 ask | PreToolUse |
| 工具收斂 | Demo 2 | 擋萬能鑰匙、權限閘門 | PreToolUse |
| 最小權限 | Demo 3 | OS ＋ 帳號 scope | （無 hook，靠系統）|
| **可觀測** | **Demo 4** | **稽核軌跡 ＋ 重播** | **PostToolUse** |

前三個讓 agent **不做壞事**；第四個讓你**看得見它做了什麼**。
Production-ready 的 agent，兩邊都要有。

> 全程本機假資料，`send_email.py` 是 mock，不會真的寄出任何信。
