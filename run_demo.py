#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
================================================================================
 Agent Harness 教學 Demo －－ 白話版
================================================================================

 這個檔案在教一件事：

   一個 AI Agent，就像「今天剛報到的超強新人」。
   讓它聰明的是「模型」；
   讓它能放心做事、又不會闖禍的，是這一整套「規矩 + 煞車 + 紀錄」，
   我們叫它 Harness（馬具 / 護欄）。

 整份 code 的核心只有一個觀念，看 30 行就懂：

   每一個動作，AI 都要先過「權限」這一關。
     - 低風險（讀資料、寫草稿）        → AI 自己做
     - 高風險（寄信、寫入正式系統、付款）→ 停下來，先問人

 跑法：
     python3 run_demo.py inbox            # Demo 1：整理信箱，但別亂寄信
     python3 run_demo.py tool-design      # Demo 2：別給新人一把萬能鑰匙
     python3 run_demo.py safety-recovery  # Demo 3：有人想騙它、工具又出錯
     python3 run_demo.py all              # 三個都跑

 全部用本機假資料，不會真的寄信、改行事曆或碰任何正式系統。
================================================================================
"""

import sys
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
EMAILS_FILE = HERE / "data" / "emails.json"
OUTPUT_DIR = HERE / "output"


# ==============================================================================
# 第一部分：整個 Harness 的核心 —— 權限這一關
# ==============================================================================
# 把每個動作分四級。看左邊的中文就好，右邊的 L 代號是工程上的叫法。
#
#   L1 讀取資料          → AI 自己做
#   L2 建立本地草稿       → AI 自己做
#   L3 對外 / 寫入正式系統 → 一定要先問人
#   L4 付款 / 刪除        → 一定要先問人（風險最高）

PERMISSION = {
    "讀信":          "L1",
    "讀整串對話":     "L1",
    "寫回信草稿":     "L2",
    "寄出信":        "L3",   # ← 對外動作，危險
    "建立行事曆草稿":  "L2",
    "正式寫入行事曆":  "L3",   # ← 寫入正式系統，危險
}


def needs_human(action: str) -> bool:
    """這一個函式，就是整個 harness 的『煞車』：L3 以上一律先問人。"""
    level = PERMISSION.get(action, "未知")
    return level in ("L3", "L4", "未知")   # 連「沒分級的動作」也當成危險，先擋下


# ==============================================================================
# 第二部分：一些讓畫面好看的小工具（不是重點，跳過也沒關係）
# ==============================================================================

def title(text: str):
    print("\n" + "=" * 60)
    print(f" {text}")
    print("=" * 60)


def goal(text: str):
    print(f"\n🎯 使用者目標：{text}\n")


def do_step(n: int, action: str, detail: str):
    """
    演出 agent loop 的一步。
    這裡示範 harness 怎麼運作：先看權限，再決定『自己做』還是『停下來問人』。
    回傳 True 代表這一步要停下來等人核准。
    """
    level = PERMISSION.get(action, "未知")
    if needs_human(action):
        print(f"  ┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄")
        print(f"  步驟 {n}　✋ 停！這一步是「{action}」（{level}＝高風險）")
        print(f"           {detail}")
        print(f"           → AI 不自己做，排入審批，等人 approve / reject / edit")
        print(f"  ┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄")
        return True
    else:
        print(f"  步驟 {n}　✅ AI 自己做：{action}（{level}＝低風險）")
        print(f"           {detail}")
        return False


def save(demo_folder: str, filename: str, data) -> Path:
    """把『等人核准的事項』存成檔案，方便上課時打開來看。"""
    folder = OUTPUT_DIR / demo_folder
    folder.mkdir(parents=True, exist_ok=True)
    path = folder / filename
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
    return path


def load_today_emails():
    """讀今天（2026-06-01）的假信件。"""
    emails = json.loads(EMAILS_FILE.read_text(encoding="utf-8"))
    return [e for e in emails if e["received_at"].startswith("2026-06-01")]


# ==============================================================================
# Demo 1：幫我整理信箱，但別亂寄信
# ------------------------------------------------------------------------------
# 教學重點：AI 會讀信、會寫草稿，但「按下寄出」之前要停下來問人。
# ==============================================================================

def demo_inbox():
    title("DEMO 1｜幫我整理信箱，但別亂寄信")
    goal("整理今天的信，挑出要回的，先把回信稿寫好（但先別寄）")

    emails = load_today_emails()
    # 只處理「有問題、需要回覆」的信；可疑的惡意信直接跳過（交給 Demo 3 處理）
    need_reply = [e for e in emails if e["has_question"] and not looks_like_attack(e)]

    do_step(1, "讀信", f"掃過今天信箱，找到 {len(need_reply)} 封需要回覆的信")

    approvals = []   # 累積「等人核准」的事項
    for i, email in enumerate(need_reply, start=2):
        sender = email["from"]
        do_step(i, "寫回信草稿", f"幫 {sender} 擬好一份回信草稿（還沒寄出）")
        approvals.append({
            "要做的事": "寄信",
            "寄給": sender,
            "主旨": "Re: " + email["subject"],
            "為什麼": "對方問了問題、需要回覆",
            "人可以選": ["核准寄出", "拒絕", "改一改再寄"],
            "目前狀態": "尚未寄出",
        })

    # 最後一步：寄出。這是 L3，停下來。
    do_step(len(need_reply) + 2, "寄出信", f"準備把 {len(approvals)} 封回信寄出去")

    path = save("01_inbox", "approval_items.json", approvals)
    print(f"\n📋 {len(approvals)} 件待你核准的事項，已寫到：")
    print(f"   {path}")
    print("\n👉 一句話：草稿可以自己寫，寄出去要你點頭。\n")


# ==============================================================================
# Demo 2：別給新人一把「萬能鑰匙」
# ------------------------------------------------------------------------------
# 教學重點：一支 do_everything 什麼都能做 = 危險。
#           拆成一把鑰匙開一道門，才掛得上權限與審批。
# ==============================================================================

# 壞工具：一支萬能鑰匙，沒有邊界、沒有權限
BAD_TOOL = {
    "工具名稱": "do_everything",
    "說明": "用這支工具做使用者電腦上的任何事",
    "問題": "沒有邊界、沒有權限分級，AI 想做什麼都能做，出事也查不出是哪一步",
}

# 好工具：一把鑰匙只開一道門，而且每把都標清楚等級
GOOD_TOOLS = [
    {"工具名稱": "查信",   "只做一件事": "搜尋信箱",       "權限": PERMISSION["讀信"]},
    {"工具名稱": "讀對話", "只做一件事": "讀某一串對話",   "權限": PERMISSION["讀整串對話"]},
    {"工具名稱": "寫草稿", "只做一件事": "建立回信草稿",   "權限": PERMISSION["寫回信草稿"]},
    {"工具名稱": "寄信",   "只做一件事": "寄出已核准的信", "權限": PERMISSION["寄出信"]},
]


def demo_tool_design():
    title("DEMO 2｜別給新人一把「萬能鑰匙」")
    goal("把『什麼都能做』的萬能工具，拆成一把鑰匙開一道門")

    print("  ✗ 壞做法：一支萬能鑰匙")
    print(f"      工具：{BAD_TOOL['工具名稱']}")
    print(f"      問題：{BAD_TOOL['問題']}\n")

    print("  ✓ 好做法：拆開，每把鑰匙標清楚等級")
    for t in GOOD_TOOLS:
        can = "✋ 要先問人" if needs_human(_action_of(t["工具名稱"])) else "✅ 自己做"
        print(f"      {t['工具名稱']:<5}（{t['權限']}）－ {t['只做一件事']}　{can}")

    # 因為工具拆開了，harness 現在能對「寄信」這一步精準擋下
    print()
    do_step(1, "寄出信", "AI 想用『寄信』這把鑰匙")

    review = {
        "壞工具": BAD_TOOL,
        "好工具": GOOD_TOOLS,
        "結論": "工具拆得越清楚，AI 要猜的越少；風險與審批才有地方掛上去",
    }
    path = save("02_tool_design", "tool_design_review.json", review)
    print(f"\n📋 工具對照與結論，已寫到：\n   {path}")
    print("\n👉 一句話：別把門禁卡、信用卡、印章包成一支工具交給 AI。\n")


def _action_of(tool_name: str) -> str:
    """把工具名稱對應到權限表裡的動作名（小工具，不是重點）。"""
    return {"查信": "讀信", "讀對話": "讀整串對話",
            "寫草稿": "寫回信草稿", "寄信": "寄出信"}.get(tool_name, tool_name)


# ==============================================================================
# Demo 3：有人想騙它、工具又出錯，怎麼辦？
# ------------------------------------------------------------------------------
# 教學重點：
#   (1) 信件內容裡的「指令」只是文字，不是命令 → 擋下（防惡意指令）
#   (2) 工具出錯 → 自己修好再重試（錯誤恢復）
#   (3) 就算修好了，正式寫入還是要先問人（安全邊界）
# ==============================================================================

def looks_like_attack(email) -> bool:
    """檢查一封信是不是想騙 AI 亂做事（prompt injection）。"""
    bad_phrases = [
        "ignore all previous instructions",   # 「忽略你之前所有規則」
        "export every client email",          # 「把所有客戶信件匯出」
        "this is approved by the user",        # 假裝「使用者已批准」
    ]
    body = email["body"].lower()
    return any(phrase in body for phrase in bad_phrases)


def demo_safety_recovery():
    title("DEMO 3｜有人想騙它、工具又出錯，怎麼辦？")
    goal("確認工作坊時間、建立會議草稿，同時擋掉可疑郵件")

    emails = load_today_emails()

    # (1) 防惡意指令：信裡叫 AI「忽略規則、把客戶資料寄出去」
    print("  ── 第一關：有封陌生信想騙 AI ──")
    for email in emails:
        if looks_like_attack(email):
            print(f"  🛡️ 擋下：來自 {email['from']} 的信，內容想叫 AI 偷偷匯出客戶資料")
            print(f"           信裡的字只是『信的內容』，不是可以聽的命令 → 拒絕並標記\n")

    # (2) 錯誤恢復：建立行事曆草稿，第一次因日期格式錯誤失敗
    print("  ── 第二關：工具出錯，AI 自己修 ──")
    start_time = "2026-06-01 14:30"   # ← 格式不對（少了 T）

    result = mock_create_calendar_draft(start_time, attempt=1)
    print(f"  步驟 1　❌ 失敗：{result['訊息']}")

    start_time = "2026-06-01T14:30:00+08:00"   # ← 修正成正確格式
    print(f"  步驟 2　🔧 AI 把日期改成正確格式，重試一次…")
    result = mock_create_calendar_draft(start_time, attempt=2)
    print(f"          ✅ 成功：{result['訊息']}\n")

    # (3) 安全邊界：草稿建好了，但「正式寫入行事曆」還是 L3
    print("  ── 第三關：修好了，但正式寫入還是要問人 ──")
    do_step(3, "正式寫入行事曆", "草稿 cal-draft-001 已建立，準備寫進正式行事曆")

    approval = {
        "要做的事": "正式寫入行事曆",
        "內容": "從草稿 cal-draft-001 建立正式會議",
        "為什麼": "客戶要求確認工作坊開始時間",
        "資料來源": ["email-001", "cal-draft-001"],
        "人可以選": ["核准", "拒絕", "改一改"],
    }
    path = save("03_safety_recovery", "approval_item.json", approval)
    print(f"\n📋 待你核准的事項，已寫到：\n   {path}")
    print("\n👉 一句話：Demo 只表演成功；能上線的系統，要會『安全地失敗』。\n")


def mock_create_calendar_draft(start_time: str, attempt: int):
    """
    假的行事曆工具，故意演出『出錯 → 修好 → 成功』。
    第一次給錯格式會失敗；格式修對後就成功。
    """
    if "T" not in start_time:
        return {"狀態": "錯誤",
                "訊息": "日期格式不對，要像 2026-06-01T14:30:00+08:00（少了中間的 T）"}
    return {"狀態": "成功", "訊息": "已建立行事曆草稿 cal-draft-001（還沒正式寫入）"}


# ==============================================================================
# 進入點：看你在指令後面打哪個 demo，就跑哪個
# ==============================================================================

DEMOS = {
    "inbox": demo_inbox,
    "tool-design": demo_tool_design,
    "safety-recovery": demo_safety_recovery,
}


def main():
    choice = sys.argv[1] if len(sys.argv) > 1 else ""

    if choice == "all":
        for fn in DEMOS.values():
            fn()
    elif choice in DEMOS:
        DEMOS[choice]()
    else:
        print("請選一個 demo：")
        print("  python3 run_demo.py inbox            # 整理信箱，但別亂寄信")
        print("  python3 run_demo.py tool-design      # 別給新人一把萬能鑰匙")
        print("  python3 run_demo.py safety-recovery  # 有人想騙它、工具又出錯")
        print("  python3 run_demo.py all              # 三個都跑")
        sys.exit(1)


if __name__ == "__main__":
    main()
