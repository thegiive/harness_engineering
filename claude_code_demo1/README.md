# Demo 1（Claude Code 版）｜用 Hook 當作 Harness 的煞車

把原本 Python 的「收件匣整理」Demo 1，改寫成 **Claude Code 的形式**：

- **任務** → 一個 Skill（`read_email`）
- **審核（L3 寄信要人核准）** → 一個 **PreToolUse hook**

> 核心觀念：寄不寄信，**不是靠 prompt 拜託模型乖乖聽話，而是靠 hook 在工具執行前強制攔截。**
> 模型繞不過去——這就是 Agent Harness 的「煞車」。

---

## 概念對應

| Demo 1 的觀念 | 在 Claude Code 裡長什麼樣 |
|---------------|---------------------------|
| 使用者目標：整理信箱、寫草稿 | Skill `read_email`（`/read_email`）|
| 讀信、寫草稿（L1/L2，低風險）| Claude 自己用 Read/Write/Bash 做，hook 放行 |
| 寄信（L3，高風險）要人核准 | `tools/send_email.py` 被 **PreToolUse hook** 攔下，跳出 approve/reject |
| Harness 的「煞車」 | `.claude/hooks/approve_send.py` |
| 不讓模型自己猜權限 | 權限判斷寫在 hook，不在 prompt |

---

## 檔案

```
claude_code_demo1/
├── .claude/
│   ├── skills/read_email/SKILL.md # ① 任務 Skill（/read_email）
│   ├── settings.json              # ② 註冊 PreToolUse hook
│   └── hooks/approve_send.py      # ③ 煞車：攔截寄信、強制人類審批
├── tools/send_email.py            # ④ L3 寄信動作（mock，不會真寄）
├── data/emails.json               # 今天的假信件
└── output/drafts/                 # Claude 寫的草稿會放這
```

---

## 怎麼跑

1. 用 Claude Code 打開**這個資料夾**當專案根目錄：
   ```bash
   cd claude_code_demo1
   claude
   ```
2. 第一次進來，Claude Code 會問你是否信任這個專案的 hook 設定 → 允許。
3. 在 Claude Code 裡輸入 `/read_email`，或直接說「幫我整理今天的信箱」讓它自動啟用這個 skill。
4. 你會看到：
   - Claude **自己**讀信、跳過 mallory 那封惡意信、把 amy / ben / chris 的回信草稿寫到 `output/drafts/`（這些都放行）。
   - 當 Claude 想執行 `python3 tools/send_email.py ...` 寄信時，**hook 攔下來**，跳出一段審批訊息：
     > ⚠️ L3 高風險：Claude 想寄一封信給 amy@acme.example…
   - 你 **approve** → 信才「寄出」（寫進 `output/outbox.json`）；**reject** → 不寄。

---

## 為什麼這個 demo 重要

學員常以為「叫模型別亂寄信」是寫在 prompt 裡的一句叮嚀。
但 prompt 是**建議**，模型可能不照做、也可能被惡意信騙過去。

Hook 是**強制**：它在工具真的執行前那一刻攔截，模型無法繞過。
**這就是 demo 跟 production 的差別——把「煞車」做成系統機制，而不是一句拜託。**

> 全程本機假資料，`send_email.py` 是 mock，不會真的寄出任何信。
