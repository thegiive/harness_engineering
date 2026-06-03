#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
================================================================================
 audit_log.py ── Demo 4 的核心：用 PostToolUse hook 記下每一個動作
================================================================================

 前三個 demo 的 hook 都在「擋」（PreToolUse，動作執行前）。
 這支 hook 不擋任何東西——它在每個動作「執行之後」（PostToolUse）被呼叫，
 把這次做了什麼、風險多高、結果如何，附加寫進一份稽核日誌。

 為什麼重要（課程 M5）：
   Agent 的錯誤會變成真實世界的動作。看不見，就不該自動化。
   所以 harness 必須記錄每一次工具呼叫、輸入、輸出，而且能事後重播。

 Claude Code 餵進來的 JSON（PostToolUse）大致長這樣：
   { "tool_name": "Bash",
     "tool_input": { "command": "python3 tools/send_email.py ..." },
     "tool_response": { "stdout": "...", "stderr": "..." } }
================================================================================
"""

import sys
import json
import datetime
from pathlib import Path

LOG = Path(__file__).resolve().parent.parent.parent / "output" / "audit_log.jsonl"

# 把動作對應到風險等級（呼應 demo 1–3）
RISK = {
    "search_email.py": "L1",
    "read_thread.py":  "L1",
    "draft_reply.py":  "L2",
    "send_email.py":   "L3",
}


def main():
    try:
        event = json.load(sys.stdin)
    except Exception:
        sys.exit(0)

    if event.get("tool_name") != "Bash":
        sys.exit(0)

    command = event.get("tool_input", {}).get("command", "")

    # 這次用了哪個工具、風險多高
    action = next((name for name in RISK if name in command), (command.split() or ["?"])[0])
    risk = next((lv for name, lv in RISK.items() if name in command), "-")

    # 抓工具輸出的前一小段（證明「結果」也被記下來了）
    resp = event.get("tool_response", {})
    if isinstance(resp, dict):
        out = resp.get("stdout") or resp.get("output") or ""
    else:
        out = str(resp)
    preview = " ".join(out.split())[:80]

    record = {
        "time": datetime.datetime.now().strftime("%H:%M:%S"),
        "risk": risk,
        "action": action,
        "command": command,
        "result_preview": preview,
    }

    LOG.parent.mkdir(parents=True, exist_ok=True)
    with LOG.open("a", encoding="utf-8") as f:
        f.write(json.dumps(record, ensure_ascii=False) + "\n")

    sys.exit(0)   # 只記錄，不干涉動作


if __name__ == "__main__":
    main()
