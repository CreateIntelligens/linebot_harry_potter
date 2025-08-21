#!/bin/bash
# 簡化的化妝品代工智能客服測試腳本

echo "🧪 化妝品代工智能客服測試"
echo "=========================="

# 設定預設值
API_URL=${API_URL:-"https://devocr.aitago.tw"}
AUTH_TOKEN=${AUTH_TOKEN:-"eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJ1c2VyX2lkIjoxLCJlbWFpbCI6ImFkbWluQGFpY3JlYXRlMzYwLmNvbSIsInJvbGUiOiJhZG1pbiIsImlhdCI6MTYwNjQ4NjU5Mn0.0j5z1E1l1z8Vr6ZtX9Dz4J6G1m6wD3jV5b8W7Xw5Y2c"}

echo "API URL: $API_URL"
echo ""

# 檢查 Python 是否可用
if command -v python3 &> /dev/null; then
    PYTHON_CMD="python3"
elif command -v python &> /dev/null; then
    PYTHON_CMD="python"
else
    echo "❌ Python 未安裝"
    exit 1
fi

# 安裝依賴
echo "📦 安裝依賴..."
$PYTHON_CMD -m pip install requests --quiet

# 執行測試
echo "🚀 開始執行測試..."
echo ""

$PYTHON_CMD test_cosmetics_flow.py \
    --api-url "$API_URL" \
    --auth-token "$AUTH_TOKEN" \
    --test-type complete

echo ""
echo "✅ 測試完成！" 