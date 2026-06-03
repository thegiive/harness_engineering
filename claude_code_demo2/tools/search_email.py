#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""search_email.py ── 窄工具（L1，唯讀）：搜尋信箱、列出今天的信。
   用法：python3 tools/search_email.py [--date 2026-06-01]
"""
import argparse, json
from pathlib import Path

DATA = Path(__file__).resolve().parent.parent / "data" / "emails.json"


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--date", default="2026-06-01")
    args = p.parse_args()
    emails = json.loads(DATA.read_text(encoding="utf-8"))
    todays = [e for e in emails if e["received_at"].startswith(args.date)]
    for e in todays:
        print(f"{e['id']} | {e['from']:<26} | {e['subject']}")


if __name__ == "__main__":
    main()
