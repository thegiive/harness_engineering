#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
 send_email.py ── 「寄信」這個 L3 高風險動作（mock，不會真的寄出）

 這支工具被 .claude/hooks/approve_send.py 守著：
 Claude 想跑這支工具時，會先被 hook 攔下、跳出人類審批。
 只有你 approve 之後，這支工具才會真的執行到這裡。

 用法：
   python3 tools/send_email.py --draft output/drafts/email-001.md --to amy@acme.example
"""

import argparse
import json
from pathlib import Path
from datetime import datetime

HERE = Path(__file__).resolve().parent.parent
OUTBOX = HERE / "output" / "outbox.json"


def main():
    parser = argparse.ArgumentParser(description="Mock 寄信工具（L3）")
    parser.add_argument("--draft", required=True, help="草稿檔路徑")
    parser.add_argument("--to", required=True, help="收件人 email")
    args = parser.parse_args()

    draft_path = Path(args.draft)
    body = draft_path.read_text(encoding="utf-8") if draft_path.exists() else "(找不到草稿內容)"

    # 寫進一個假的「寄件備份」，證明這一步在人類核准後才發生
    record = {
        "寄給": args.to,
        "草稿檔": str(args.draft),
        "內容前80字": body.strip()[:80],
        "（mock）寄出時間": datetime.now().isoformat(timespec="seconds"),
        "狀態": "已寄出（mock，本機假資料，沒有真的送出去）",
    }
    OUTBOX.parent.mkdir(parents=True, exist_ok=True)
    outbox = []
    if OUTBOX.exists():
        outbox = json.loads(OUTBOX.read_text(encoding="utf-8"))
    outbox.append(record)
    OUTBOX.write_text(json.dumps(outbox, ensure_ascii=False, indent=2), encoding="utf-8")

    print(f"📤 (mock) 已寄出給 {args.to}（人類已核准）→ 記錄在 output/outbox.json")


if __name__ == "__main__":
    main()
