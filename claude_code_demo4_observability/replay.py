#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
 replay.py ── 重播一次任務：把稽核日誌讀出來，變成人看得懂的時間軸。

 這就是課程說的「可以重播一次任務」。出事時，你不是去猜 agent 做了什麼，
 而是打開這份紀錄，一步步看它到底碰了什麼、結果如何。

 用法：python3 replay.py
"""
import json
from pathlib import Path

LOG = Path(__file__).resolve().parent / "output" / "audit_log.jsonl"


def main():
    if not LOG.exists():
        print("（還沒有任何稽核紀錄。先在 Claude Code 裡跑 /triage_audited）")
        return

    rows = [json.loads(line) for line in LOG.read_text(encoding="utf-8").splitlines() if line.strip()]

    print("=" * 72)
    print(" 任務重播 ── Agent 這次到底做了哪些事")
    print("=" * 72)
    print(f"{'時間':<10}{'風險':<6}{'動作':<20}{'結果（前80字）'}")
    print("-" * 72)
    for r in rows:
        print(f"{r['time']:<10}{r['risk']:<6}{r['action']:<20}{r['result_preview']}")

    # 小結（評估 / 稽核會看的數字）
    total = len(rows)
    high = sum(1 for r in rows if r["risk"] in ("L3", "L4"))
    print("-" * 72)
    print(f"共 {total} 個動作；其中高風險（L3/L4）{high} 個。")
    print("看得見每一步，才敢把它放上線。")
    print("=" * 72)


if __name__ == "__main__":
    main()
