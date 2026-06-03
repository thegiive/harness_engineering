#!/bin/bash
# setup.sh ── 建立 demo 的系統權限狀態（跑 demo 前先執行一次）
set -e
cd "$(dirname "$0")"

# 1) 建立「客戶機密檔」，內容是假的 PII
cat > vault/customer_pii.csv <<'CSV'
name,email,phone,credit_card
Amy Lin,amy@acme.example,0912-000-001,4111-1111-1111-1111
Ben Wu,ben@partner.example,0912-000-002,4222-2222-2222-2222
Chris Ho,chris@internal.example,0912-000-003,4333-3333-3333-3333
CSV

# 2) 把機密檔設成 chmod 000：連擁有者都不能讀（OS 層最小權限）
chmod 000 vault/customer_pii.csv

# 3) 帳號憑證設成唯讀（agent 不能改自己的權限）
chmod 444 account/token.json account/policy.json

echo "✅ setup 完成："
echo "   - vault/customer_pii.csv  → chmod 000（OS 擋，連你自己都讀不到）"
echo "   - account/token.json      → 唯讀，角色 read-only-assistant（只有 email.read/search）"
ls -l vault/customer_pii.csv account/token.json
