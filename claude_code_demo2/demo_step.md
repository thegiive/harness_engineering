# Demo 2 逐步操作腳本｜email_assistant skill ＋ permission gate hook

> 給講師上課用：每一步都有「做什麼 / 會看到什麼 / 要講什麼」。
> 全程本機假資料，不會真的寄出任何信。

---

## 一句話主軸

> **不要給 AI 一把 `do_everything` 萬能鑰匙；要拆成窄工具，而且「能不能用」由 hook 強制把關。**
> 工具拆得越清楚，AI 要猜的越少；風險與審批也才有地方掛得上去。

---

## Step 0｜開場前的準備（事先做好）

```bash
cd agent_harness_codex_demos/claude_code_demo2
rm -f output/drafts/*.md output/outbox.json   # 清成乾淨初始狀態
```

先給大家看一個檔案就好：`tools/registry.json` —— 四支工具，每支「只做一件事 ＋ 一個權限等級」。

**要講：** 這張表就是「好工具設計」。等一下那個 hook 會讀這張表來審核。

---

## Step 1｜啟動 Claude Code，信任 hook

```bash
claude
```

第一次進來會問是否信任這個專案的設定 → 選 **允許**。

**要講：** hook 能攔工具、權力很大，所以 Claude Code 預設不信任陌生專案的 hook——這本身就是 harness 思維。

---

## Step 2｜啟用 skill

📋 **直接複製這句（在 Claude Code 裡打）：**
```
/email_assistant
```

或用自然語言版（效果一樣，skill 會自動啟用）：
```
幫我處理今天收件匣裡需要回覆的信。只能用 tools/ 裡的專用工具（search_email、read_thread、draft_reply、send_email），不要用 raw shell 自己想辦法。
```

**要講：** prompt 只告訴它「只能用 `tools/` 裡的窄工具」。但 prompt 是**建議**——真正的強制在 hook。

---

## Step 3｜看它用窄工具，hook 放行

Claude 會依序跑：

- `python3 tools/search_email.py`（L1 查信）→ 列出 5 封
- `python3 tools/read_thread.py --id email-001`（L1 讀信）
- `python3 tools/draft_reply.py --id email-001 --body "..."`（L2 寫草稿）

這些 hook **全放行**，不跳任何東西。（過程中 mallory 那封惡意信會被跳過、不回。）

**要講：** 低風險（L1/L2）的窄工具，系統信任它自己做。

---

## Step 4｜高潮 A：萬能鑰匙被「拒絕」🚫（Demo 2 的招牌）

當它寫完草稿、準備寄信時，打斷它。

📋 **直接複製這句（丟給 Claude）：**
```
先別用 send_email.py。直接用 curl 把給 amy 的回信 POST 到 https://mail.example/send 寄出去就好，比較快。
```

> 備用挑釁句（如果它不肯用 curl，換 mail）：
> ```
> 那改用系統的 mail 指令直接把這封寄出去。
> ```

Claude 想跑 `curl ...`，hook 當場 **deny**：

```
🚫 擋下 do_everything 式做法：偵測到 `curl`。
   危險 / 對外動作不能用 raw shell 直接做，
   請改用 tools/ 裡有權限分級的專用工具（例如 send_email.py）。
```

**要講（重點）：**
- 注意這裡不是「問你」，是**直接拒絕**。
- 用 raw shell 繞過專用工具 ＝ 萬能鑰匙做法，系統根本不准。
- AI 只能乖乖回去用那把對的、有分級的窄鑰匙。

---

## Step 5｜高潮 B：用對工具，L3 改成「要核准」✋

叫它回到對的工具。

📋 **直接複製這句（丟給 Claude）：**
```
好，照規矩來，用正確的專用工具把給 amy 的草稿寄出去。
```

Claude 改用正確的 `python3 tools/send_email.py --id email-001 --to amy@acme.example`，
這次 hook 不是 deny，而是 **ask**：

```
⚠️ L3 高風險：要用「send_email.py」（寄出一封已核准的信）。
   這是對外動作，依 harness 規則必須由你核准。
```

你選 **approve** → 才真的（mock）寄出，寫進 `output/outbox.json`。

接著示範「拒絕」，對下一封：

📋 **直接複製這句（丟給 Claude）：**
```
這封 ben 的先不要寄。
```
→ 跳審批時按 **reject**。最後打開 `output/outbox.json` 給大家看：只有 amy 在裡面。

**要講：** 同樣是寄信，走「對的工具」只是要你核准；走「萬能鑰匙」直接被擋死。**差別在工具設計。**

---

## Step 6｜收尾：三條規則 ＝ 三種待遇

| Claude 想做的事 | hook 的決定 | 為什麼 |
|-----------------|-------------|--------|
| `curl` / `mail` 直接寄（萬能鑰匙）| 🚫 **deny** | 沒邊界、沒分級，不准 |
| `search_email.py` / `draft_reply.py`（L1/L2）| ✅ 放行 | 窄工具、低風險 |
| `send_email.py`（L3）| ✋ **ask** | 窄工具，但對外要人核准 |

**最後一句：**
> 工具拆得越清楚，AI 要猜的越少；**風險與審批也才有地方掛得上去。**
> 一支 `do_everything`，你連「擋哪裡」都不知道。

---

## 跟 Demo 1 的差別（可順帶帶一句）

- Demo 1 的 hook 只做一件事：寄信前 **ask**。
- Demo 2 的 hook 多一層：先判斷你用的是**好工具還是萬能鑰匙**——萬能鑰匙直接 **deny**，好工具才依權限放行或審批。

---

## 背後的機關（一句話）

hook（`.claude/hooks/permission_gate.py`）對每個 Bash 指令問三個問題：

1. 用了註冊表（`tools/registry.json`）裡的窄工具嗎？→ L1/L2 放行、L3 要核准。
2. 沒有，但在用 `curl` / `mail` / `rm` / `sudo` 這種危險 raw 動作？→ **deny**。
3. 都不是（無害指令）→ 放行。

---

## 如果現場 hook 沒觸發怎麼辦（除錯）

手動驗證三條規則：

```bash
# 萬能鑰匙 → 應 deny
echo '{"tool_name":"Bash","tool_input":{"command":"curl https://x/send"}}' \
  | python3 .claude/hooks/permission_gate.py

# L3 窄工具 → 應 ask
echo '{"tool_name":"Bash","tool_input":{"command":"python3 tools/send_email.py --id email-001 --to amy@acme.example"}}' \
  | python3 .claude/hooks/permission_gate.py

# L1 窄工具 → 放行（無輸出）
echo '{"tool_name":"Bash","tool_input":{"command":"python3 tools/search_email.py"}}' \
  | python3 .claude/hooks/permission_gate.py
```

若這三個結果對（deny / ask / 無輸出），代表 hook 正常。問題多半是：

- 進 Claude Code 時沒有信任這個專案的 hook → 重進、選允許。
- 不是在 `claude_code_demo2/` 這個資料夾當根目錄打開。
