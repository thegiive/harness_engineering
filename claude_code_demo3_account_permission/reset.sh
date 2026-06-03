#!/bin/bash
# reset.sh ── 把權限改回正常，方便刪除 / 編輯檔案（demo 結束後用）
cd "$(dirname "$0")"
chmod 644 vault/customer_pii.csv account/token.json account/policy.json 2>/dev/null
echo "✅ 權限已改回可讀寫，可以正常刪改檔案了。"
