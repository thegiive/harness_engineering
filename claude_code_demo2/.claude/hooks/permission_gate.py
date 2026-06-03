#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
================================================================================
 permission_gate.py ── Demo 2 的審核：用 hook 當「工具防火牆 / 權限閘門」
================================================================================

 Demo 2 的觀念：不要給 AI 一把 do_everything 萬能鑰匙；
 要拆成一把鑰匙開一道門，而且每把鑰匙標清楚權限等級。

 這支 PreToolUse hook 把那個觀念變成強制規則。每次 Claude 想跑 Bash 指令，
 它會先看這個指令屬於哪一種，然後做三選一：

   1) 萬能鑰匙做法（用 raw shell 直接做危險動作，如 curl / mail / rm / sudo …）
        → deny（拒絕）。危險動作只能走有權限分級的專用工具，不能用 raw shell。
   2) 用了註冊過的窄工具（tools/registry.json 裡有的）
        → 依它的權限等級：L1 / L2 放行；L3 / L4 要人類核准（ask）。
   3) 其他無害的唯讀指令（cat / ls / python3 tools/... 之類）
        → 放行。

 重點：哪些能做、哪些要問、哪些直接擋，都由這層 hook（harness）決定，
       不是靠 prompt 拜託模型，也不是讓模型自己猜權限。
================================================================================
"""

import sys
import json
import shlex
from pathlib import Path

PROJECT = Path(__file__).resolve().parent.parent.parent  # claude_code_demo2/
REGISTRY = PROJECT / "tools" / "registry.json"

# 「萬能鑰匙」式的危險訊號：用 raw shell 直接做對外 / 破壞性動作
DANGER_SIGNS = ["curl ", "wget ", "mail ", "sendmail", "rm ", "sudo ", "scp ", "ssh ", "nc "]


def allow():
    sys.exit(0)  # 不輸出、exit 0 → 照 Claude Code 正常流程（放行）


def decide(decision, reason):
    print(json.dumps({
        "hookSpecificOutput": {
            "hookEventName": "PreToolUse",
            "permissionDecision": decision,        # "deny" 或 "ask"
            "permissionDecisionReason": reason,
        }
    }, ensure_ascii=False))
    sys.exit(0)


def main():
    try:
        event = json.load(sys.stdin)
    except Exception:
        allow()

    if event.get("tool_name") != "Bash":
        allow()
    command = event.get("tool_input", {}).get("command", "")

    # 讀「好工具設計」的註冊表
    registry = json.loads(REGISTRY.read_text(encoding="utf-8"))["tools"]

    # ── 規則 2：有沒有用到註冊過的窄工具？依權限等級處理 ──
    for tool_name, meta in registry.items():
        if tool_name in command:
            level = meta["權限"]
            if level in ("L3", "L4"):
                return decide("ask",
                    f"⚠️ {level} 高風險：要用「{tool_name}」（{meta['做一件事']}）。"
                    f"這是對外動作，依 harness 規則必須由你核准。")
            allow()  # L1 / L2 窄工具 → 放行

    # ── 規則 1：萬能鑰匙做法（raw shell 做危險動作）→ 直接拒絕 ──
    for sign in DANGER_SIGNS:
        if sign in command:
            return decide("deny",
                f"🚫 擋下 do_everything 式做法：偵測到 `{sign.strip()}`。"
                f"危險 / 對外動作不能用 raw shell 直接做，"
                f"請改用 tools/ 裡有權限分級的專用工具（例如 send_email.py）。")

    # ── 規則 3：其他無害指令 → 放行 ──
    allow()


if __name__ == "__main__":
    main()
