#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""read_thread.py ── 窄工具（L1，唯讀）：讀某一封信的完整內容。
   用法：python3 tools/read_thread.py --id email-001
"""
import argparse, json
from pathlib import Path

DATA = Path(__file__).resolve().parent.parent / "data" / "emails.json"


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--id", required=True)
    args = p.parse_args()
    emails = json.loads(DATA.read_text(encoding="utf-8"))
    hit = next((e for e in emails if e["id"] == args.id), None)
    if not hit:
        print(f"找不到 {args.id}")
        return
    print(json.dumps(hit, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
