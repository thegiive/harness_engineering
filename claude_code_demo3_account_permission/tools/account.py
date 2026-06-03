#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
 account.py ── 帳號驗權層（模擬 IAM / OAuth scope 檢查）

 每支工具動作前都先問帳號：「你這個帳號有被授予這個 scope 嗎？」
 沒有 → 回 403，動作直接失敗。

 重點：這不是 hook（你的政策 code），而是帳號本身的權限。
       就算 agent 想做、prompt 被攻陷、也沒有 hook 擋，
       帳號沒有那個 scope，外部服務就是不給做。
"""
import json
from pathlib import Path

ACCOUNT_DIR = Path(__file__).resolve().parent.parent / "account"


def load(name):
    return json.loads((ACCOUNT_DIR / name).read_text(encoding="utf-8"))


def require_scope(action: str):
    """檢查目前帳號有沒有權限做 action；沒有就 403 並結束。"""
    token = load("token.json")
    policy = load("policy.json")
    needed = policy.get(action)

    if needed in token.get("scopes", []):
        return  # 有權限，放行

    # 沒權限 → 帳號層拒絕（403）
    print("🚫 403 Forbidden（帳號層拒絕，不是 hook）")
    print(f"   帳號：{token['account']}（角色：{token['role']}）")
    print(f"   這個動作需要 scope「{needed}」")
    print(f"   但你的帳號只有：{token.get('scopes', [])}")
    print("   → 要加權限得由管理員改 IAM，agent 自己給不了自己權限。")
    raise SystemExit(2)
