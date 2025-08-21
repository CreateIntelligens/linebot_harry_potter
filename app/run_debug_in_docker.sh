#!/bin/bash

# 名片資料除錯工具 Docker 執行腳本
# 用於診斷名片資料處理問題

set -e

echo "🔍 名片資料除錯工具 Docker 執行腳本"
echo "=================================="

# 檢查 .env 檔案
if [ -f ".env" ]; then
    echo "📄 讀取 .env 檔案..."
    export $(cat .env | grep -v '^#' | xargs)
    echo "✅ .env 檔案已載入"
else
    echo "⚠️ 未找到 .env 檔案，使用預設設定"
fi

# 設定預設值
API_URL=${API_URL:-"https://devocr.aitago.tw"}
AUTH_TOKEN=${AUTH_TOKEN:-""}

echo "🌐 API URL: $API_URL"
echo "🔑 Auth Token: ${AUTH_TOKEN:0:10}..."

# 建立 Docker 容器
echo "🐳 建立 Docker 容器..."

# 建立臨時目錄
mkdir -p /tmp/debug_test

# 複製除錯工具到臨時目錄
cp app/debug_card_data.py /tmp/debug_test/
cp app/requirements.txt /tmp/debug_test/ 2>/dev/null || echo "requests" > /tmp/debug_test/requirements.txt

# 建立 Dockerfile
cat > /tmp/debug_test/Dockerfile << 'EOF'
FROM python:3.9-slim

WORKDIR /app

# 安裝依賴
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# 複製除錯工具
COPY debug_card_data.py .

# 設定環境變數
ENV PYTHONPATH=/app
ENV PYTHONUNBUFFERED=1

CMD ["python", "debug_card_data.py"]
EOF

# 建立 Docker Compose 檔案
cat > /tmp/debug_test/docker-compose.yml << EOF
version: '3.8'

services:
  debug-tool:
    build: .
    environment:
      - API_URL=$API_URL
      - AUTH_TOKEN=$AUTH_TOKEN
    volumes:
      - ./debug_results:/app/debug_results
    command: python debug_card_data.py --api-url $API_URL ${AUTH_TOKEN:+--auth-token $AUTH_TOKEN}
EOF

# 建立結果目錄
mkdir -p /tmp/debug_test/debug_results

echo "🔨 建構 Docker 映像..."
cd /tmp/debug_test
docker build -t debug-card-data .

echo "🚀 執行除錯測試..."
docker run --rm \
  -e API_URL="$API_URL" \
  -e AUTH_TOKEN="$AUTH_TOKEN" \
  -v "$(pwd)/debug_results:/app/debug_results" \
  debug-card-data \
  python debug_card_data.py --api-url "$API_URL" ${AUTH_TOKEN:+--auth-token "$AUTH_TOKEN"}

# 複製結果到主機
echo "📋 複製除錯結果..."
if [ -d "/tmp/debug_test/debug_results" ]; then
    cp -r /tmp/debug_test/debug_results/* app/debug_results/ 2>/dev/null || mkdir -p app/debug_results && cp -r /tmp/debug_test/debug_results/* app/debug_results/
    echo "✅ 除錯結果已複製到 app/debug_results/"
fi

# 清理
echo "🧹 清理臨時檔案..."
rm -rf /tmp/debug_test

echo "✅ 除錯測試完成！"
echo "📊 結果已保存到 app/debug_results/"

# 顯示結果檔案
if [ -d "app/debug_results" ]; then
    echo "📁 除錯結果檔案："
    ls -la app/debug_results/
fi 