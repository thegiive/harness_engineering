#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
================================================================================
 approve_send.py  ──  Agent Harness 的「煞車」，用 Claude Code hook 實作
================================================================================

 這支腳本是一個 Claude Code 的 PreToolUse hook：
 每當 Claude 想執行一個 Bash 指令，這支腳本會在「指令真的跑起來之前」先被呼叫。

 它做的事很單純，就是 Demo 1 的核心觀念：

     看這個動作是不是「寄信」（L3 高風險）？
       - 是 → 回傳 "ask"，強制跳出人類審批（approve / reject）
       - 不是 → 放行，照 Claude Code 正常流程走

 重點：寄不寄信，不是靠 prompt 拜託模型乖乖聽話，
       而是由這層 hook 強制攔截。模型繞不過去。這就是 harness。

 Claude Code 會用 stdin 餵一段 JSON 進來，大概長這樣：
   { "tool_name": "Bash", "tool_input": { "command": "python3 tools/send_email.py --to amy@..." } }
================================================================================
"""

import sys
import json
import shlex


def main():
    # 1) 讀 Claude Code 從 stdin 餵進來的工具呼叫資訊
    try:
        event = json.load(sys.stdin)
    except Exception:
        sys.exit(0)  # 讀不到就放行，不要擋住正常流程

    tool_name = event.get("tool_name", "")
    command = event.get("tool_input", {}).get("command", "")

    # 2) 只攔截「寄信」這個高風險動作；其他一律不干涉
    is_send = tool_name == "Bash" and "send_email.py" in command
    if not is_send:
        sys.exit(0)  # 讀信、寫草稿等低風險動作 → 放行

    # 3) 解析收件人，給人類一個看得懂的審批訊息
    to = "(未知收件人)"
    try:
        parts = shlex.split(command)
        if "--to" in parts:
            to = parts[parts.index("--to") + 1]
    except Exception:
        pass

    reason = (
        f"⚠️ L3 高風險：Claude 想寄一封信給 {to}。\n"
        f"   寄信是對外動作，依 harness 規則必須由你核准。\n"
        f"   你可以 approve（寄出）、或 reject（不寄）。"
    )

    # 4) 回傳「ask」決策 → Claude Code 會停下來、跳出審批，等你決定
    decision = {
        "hookSpecificOutput": {
            "hookEventName": "PreToolUse",
            "permissionDecision": "ask",
            "permissionDecisionReason": reason,
        }
    }
    print(json.dumps(decision, ensure_ascii=False))
    sys.exit(0)


if __name__ == "__main__":
    main()
