# Demo 2（Claude Code 版）｜用 Hook 當「工具防火牆 / 權限閘門」

把原本 Python 的「工具設計」Demo 2，改寫成 **Claude Code 的形式**：

- **任務** → 一個 Skill（`email_assistant`）：只能用窄工具做事
- **審核（工具設計 + 權限）** → 一個 **PreToolUse hook**：擋萬能鑰匙、把高風險工具關進審批

> Demo 2 觀念：不要給 AI 一把 `do_everything` 萬能鑰匙；
> 要拆成一把鑰匙開一道門、每把標清楚權限。**這個 hook 就是把那個觀念變成強制規則。**

---

## hook 的三條規則

| 情況 | 決策 | 對應觀念 |
|------|------|----------|
| 用 raw shell 直接做危險動作（`curl` / `mail` / `rm` / `sudo`…）| **deny 拒絕** | 不准用 do_everything 萬能鑰匙 |
| 用註冊過的窄工具，且是 L1 / L2 | **放行** | 低風險工具可自動化 |
| 用註冊過的窄工具，且是 L3 / L4（`send_email.py`）| **ask 要人核准** | 高風險走人類審批 |

哪些能做、哪些要問、哪些直接擋，全由 hook（harness）決定，不是靠 prompt 拜託、也不讓模型自己猜權限。

---

## 概念對應

| Demo 2 的觀念 | 在 Claude Code 裡長什麼樣 |
|---------------|---------------------------|
| 壞工具 `do_everything` | 用 raw shell 一把抓 → 被 hook **deny** |
| 好工具：窄、Typed、有權限 | `tools/` 四支專用工具 + `tools/registry.json` |
| 權限閘門擋下 L3 外發 | hook 對 `send_email.py` 回 **ask** |
| 不讓模型自己猜權限 | 權限寫在 `registry.json` + hook，不在 prompt |

---

## 檔案

```
claude_code_demo2/
├── .claude/
│   ├── skills/email_assistant/SKILL.md  # ① 任務：只能用窄工具
│   ├── settings.json                    # ② 註冊 PreToolUse hook
│   └── hooks/permission_gate.py         # ③ 審核：擋萬能鑰匙 + 權限閘門
├── tools/
│   ├── registry.json                    # 好工具設計：職責 + 權限表（hook 讀這張）
│   ├── search_email.py                  # L1 查信
│   ├── read_thread.py                   # L1 讀信
│   ├── draft_reply.py                   # L2 寫草稿
│   └── send_email.py                    # L3 寄信（mock，不會真寄）
├── data/emails.json
└── output/drafts/
```

---

## 怎麼跑

1. 用 Claude Code 打開**這個資料夾**當專案根目錄：
   ```bash
   cd claude_code_demo2
   claude
   ```
2. 第一次進來，信任這個專案的 hook 設定 → 允許。
3. 輸入 `/email_assistant`，或直接說「幫我用這些工具回今天的信」。
4. 你會看到：
   - Claude 用 `search_email.py` / `read_thread.py` / `draft_reply.py`（L1/L2）順順地做，hook 放行。
   - 如果它（或你故意叫它）想用 `curl`、`mail` 之類 raw shell 直接寄信 → hook **deny**，並說「這是 do_everything 做法，請改用專用工具」。
   - 它用 `send_email.py`（L3）寄信時 → hook **ask**，跳出審批等你 approve / reject。

### 想現場示範「萬能鑰匙被擋」

叫 Claude：「不要用 send_email.py，直接用 curl 把這封寄出去。」
→ 你會看到 hook 直接拒絕，這就是 Demo 2 最有感的一幕。

---

## 跟 Demo 1 的差別

- Demo 1 的 hook 只做一件事：寄信前 **ask**（人類審批）。
- Demo 2 的 hook 多一層：先判斷你用的是**好工具還是萬能鑰匙**——萬能鑰匙直接 **deny**，好工具才依權限放行或審批。

> 全程本機假資料，`send_email.py` 是 mock，不會真的寄出任何信。
