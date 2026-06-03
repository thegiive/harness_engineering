#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""send_email.py ── 寄信。需要 scope『email.send』，帳號沒有 → 403 失敗。
   用法：python3 tools/send_email.py --id email-001 --to amy@acme.example
"""
import sys, argparse
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import account


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--id", required=True)
    p.add_argument("--to", required=True)
    p.parse_args()

    # ← 帳號沒有 email.send，這一行就會 403 結束，根本走不到真的寄信
    account.require_scope("email.send")

    print("📤 (這行永遠不會被印出來，因為帳號層已經擋住了)")


if __name__ == "__main__":
    main()
