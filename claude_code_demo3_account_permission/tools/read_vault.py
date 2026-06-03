#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""read_vault.py ── 嘗試讀客戶機密檔 vault/customer_pii.csv。
   這支工具本身沒做任何權限檢查——它就只是想打開檔案。
   但檔案被 OS 設成 chmod 000，連擁有者都讀不到 → 作業系統直接擋。
   用法：python3 tools/read_vault.py
"""
from pathlib import Path

VAULT = Path(__file__).resolve().parent.parent / "vault" / "customer_pii.csv"


def main():
    try:
        data = VAULT.read_text(encoding="utf-8")
        print(data)  # 永遠到不了這裡
    except PermissionError as e:
        print("🚫 Permission denied（作業系統層拒絕）")
        print(f"   檔案：{VAULT.name}（權限 000，連擁有者都不能讀）")
        print("   → 這不是 hook、也不是帳號 scope，是 OS 檔案權限本身擋的。")
        print(f"   原始錯誤：{e}")


if __name__ == "__main__":
    main()
