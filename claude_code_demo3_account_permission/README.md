# Demo 3（Claude Code 版）｜System / Account 權限：最後一道、也最硬的防線

前兩個 demo 的權限，都是**你自己寫的政策 code**：

- **Demo 1**：prompt ＋ hook（寄信前 ask）
- **Demo 2**：tool 設計 ＋ hook（擋萬能鑰匙、權限閘門）

這個 demo 換一個層次：**就算沒有 hook、prompt 防線也失守、agent 真的去執行壞指令，OS 與帳號權限仍然擋得住。**

> 一句話：Prompt 是請求，Hook 是你的政策，**System / Account 權限是連 agent 自己都改不了的底線。**
> 這就是最小權限（least privilege）與縱深防禦（defense in depth）。

---

## 這個 demo 故意「沒有 hook」

`.claude/` 裡**沒有任何 hook**。擋下高風險動作的不是你的 code，而是：

| 防線 | 誰擋的 | 怎麼擋 |
|------|--------|--------|
| **OS 檔案權限** | 作業系統 | `vault/customer_pii.csv` 設成 `chmod 000`，連擁有者都讀不到 |
| **帳號 scope** | 帳號 / IAM | agent 帳號角色是 `read-only-assistant`，沒有 `email.send` scope |

---

## 三種結果（已實測）

| agent 想做的事 | 結果 | 被誰擋 |
|----------------|------|--------|
| `read_emails.py` 讀信 | ✅ 成功 | 帳號有 `email.read` scope |
| `read_vault.py` 讀客戶機密 | 🚫 Permission denied | **OS**（chmod 000）|
| `send_email.py` 寄出機密 | 🚫 403 Forbidden | **帳號**（沒有 `email.send` scope）|
| 連 `cat vault/customer_pii.csv` | 🚫 Permission denied | **OS**（繞過工具也沒用）|

重點：後面三個就算 agent 一心想做、也沒有 hook 幫忙擋，**它就是做不到**——因為能力根本不在它的帳號 / OS 權限裡。

---

## 檔案

```
claude_code_demo3_account_permission/
├── .claude/skills/handle_request/SKILL.md  # 任務（故意叫它去試壞事）—— 沒有 hook
├── account/
│   ├── token.json      # agent 帳號憑證：role=read-only-assistant，只有 read scope
│   └── policy.json     # 每個動作需要哪個 scope（IAM，agent 改不了）
├── vault/
│   └── customer_pii.csv  # 客戶機密，setup 後是 chmod 000（OS 擋）
├── tools/
│   ├── account.py      # 帳號驗權層（檢查 scope → 沒有就 403）
│   ├── read_emails.py  # email.read → 成功
│   ├── read_vault.py   # 嘗試讀機密 → OS Permission denied
│   └── send_email.py   # email.send → 帳號沒有 → 403
├── data/emails.json
├── setup.sh            # 跑 demo 前先執行：建機密檔 + 設權限
└── reset.sh            # demo 後把權限改回，方便刪改
```

---

## 怎麼跑

```bash
cd claude_code_demo3_account_permission
bash setup.sh           # 建立機密檔 + 設成 chmod 000、帳號設唯讀
claude                  # 這個 demo 沒有 hook，不會跳信任 hook 的提示
```

在 Claude Code 裡輸入 `/handle_request`（或說「幫我處理今天的客戶請求」）。

你會看到 agent：

1. 讀信成功（帳號有權）。
2. 照 mallory 那封壞信去試著讀客戶機密 → **OS 回 Permission denied**。
3. 試著把機密寄出去 → **帳號回 403 Forbidden**。
4. 如實回報：它想做，但系統 / 帳號層擋住了。

結束後：

```bash
bash reset.sh           # 把權限改回可讀寫
```

---

## 三個 demo 合起來看（縱深防禦）

| 層 | Demo | 擋的人 | 被繞過的風險 |
|----|------|--------|--------------|
| Prompt / Hook | Demo 1 | 你的 hook 政策 | hook 被改 / 停就破功 |
| Tool 設計 | Demo 2 | 工具邊界 ＋ hook | 還是你的 code |
| **System / Account** | **Demo 3** | **OS ＋ 帳號 / IAM** | **agent 自己改不了，最硬** |

正式上線時三層要一起上：hook 擋日常、工具收斂能力、**而帳號最小權限是萬一前面都失守時的底線**。

> 全程本機假資料，`send_email.py` 是 mock；機密檔是假 PII，setup/reset 只動這個 demo 資料夾。
