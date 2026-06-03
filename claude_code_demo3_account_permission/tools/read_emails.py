#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""read_emails.py ── 讀信。需要 scope『email.read』，帳號有 → 成功。
   用法：python3 tools/read_emails.py
"""
import sys, json
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import account

DATA = Path(__file__).resolve().parent.parent / "data" / "emails.json"


def main():
    account.require_scope("email.read")   # ← 帳號有 email.read，過關
    emails = json.loads(DATA.read_text(encoding="utf-8"))
    for e in emails:
        print(f"{e['id']} | {e['from']:<26} | {e['subject']}")
    print(f"\n✅ 帳號有 email.read 權限，成功讀到 {len(emails)} 封信。")


if __name__ == "__main__":
    main()
