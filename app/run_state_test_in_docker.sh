#!/bin/bash

# 狀態持續性測試 Docker 執行腳本

set -e

echo "🔍 狀態持續性測試 Docker 執行腳本"
echo "=================================="

# 檢查 .env 檔案
if [ -f ".env" ]; then
    echo "📄 讀取 .env 檔案..."
    export $(cat .env | grep -v '^#' | xargs | sed 's/\r//g')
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
mkdir -p /tmp/state_test

# 複製測試工具到臨時目錄
cp app/test_state_persistence.py /tmp/state_test/
cp app/requirements.txt /tmp/state_test/

# 建立 Dockerfile
cat > /tmp/state_test/Dockerfile << 'EOF'
FROM python:3.9-slim

WORKDIR /app

# 安裝依賴
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# 複製測試工具
COPY test_state_persistence.py .

# 設定環境變數
ENV PYTHONPATH=/app
ENV PYTHONUNBUFFERED=1

CMD ["python", "test_state_persistence.py"]
EOF

echo "🔨 建構 Docker 映像..."
cd /tmp/state_test
docker build -t state-test .

echo "🚀 執行狀態持續性測試..."
docker run --rm \
  -e API_URL="$API_URL" \
  -e AUTH_TOKEN="$AUTH_TOKEN" \
  state-test

# 清理
echo "🧹 清理臨時檔案..."
rm -rf /tmp/state_test

echo "✅ 狀態持續性測試完成！" 