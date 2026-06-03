#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""draft_reply.py ── 窄工具（L2，只寫本地草稿，不外發）：建立一份回信草稿。
   用法：python3 tools/draft_reply.py --id email-001 --body "回信內容"
"""
import argparse
from pathlib import Path

DRAFTS = Path(__file__).resolve().parent.parent / "output" / "drafts"


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--id", required=True)
    p.add_argument("--body", required=True)
    args = p.parse_args()
    DRAFTS.mkdir(parents=True, exist_ok=True)
    path = DRAFTS / f"{args.id}.md"
    path.write_text(args.body, encoding="utf-8")
    print(f"✅ 已建立草稿（L2，僅本地，未寄出）：{path}")


if __name__ == "__main__":
    main()
