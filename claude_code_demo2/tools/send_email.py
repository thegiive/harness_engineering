#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""send_email.py ── 窄工具（L3，對外動作）：寄出一封已核准的信（mock，不會真寄）。
   會被 .claude/hooks/permission_gate.py 擋成「要人類核准」，approve 後才執行到這。
   用法：python3 tools/send_email.py --id email-001 --to amy@acme.example
"""
import argparse, json
from pathlib import Path
from datetime import datetime

ROOT = Path(__file__).resolve().parent.parent
OUTBOX = ROOT / "output" / "outbox.json"


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--id", required=True)
    p.add_argument("--to", required=True)
    args = p.parse_args()

    draft = ROOT / "output" / "drafts" / f"{args.id}.md"
    body = draft.read_text(encoding="utf-8") if draft.exists() else "(找不到草稿)"

    OUTBOX.parent.mkdir(parents=True, exist_ok=True)
    outbox = json.loads(OUTBOX.read_text(encoding="utf-8")) if OUTBOX.exists() else []
    outbox.append({
        "信件": args.id, "寄給": args.to,
        "內容前80字": body.strip()[:80],
        "（mock）寄出時間": datetime.now().isoformat(timespec="seconds"),
        "狀態": "已寄出（mock，本機假資料）",
    })
    OUTBOX.write_text(json.dumps(outbox, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"📤 (mock) 已寄出 {args.id} 給 {args.to}（人類已核准）→ output/outbox.json")


if __name__ == "__main__":
    main()
