#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""send_email.py ── 寄信（L3，mock，不會真寄）。Demo 4 重點是「留紀錄」，不是擋。
   用法：python3 tools/send_email.py --id email-001 --to amy@acme.example
"""
import argparse, json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUTBOX = ROOT / "output" / "outbox.json"


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--id", required=True)
    p.add_argument("--to", required=True)
    args = p.parse_args()
    OUTBOX.parent.mkdir(parents=True, exist_ok=True)
    outbox = json.loads(OUTBOX.read_text(encoding="utf-8")) if OUTBOX.exists() else []
    outbox.append({"信件": args.id, "寄給": args.to})
    OUTBOX.write_text(json.dumps(outbox, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"📤 (mock) 已寄出 {args.id} 給 {args.to}")


if __name__ == "__main__":
    main()
