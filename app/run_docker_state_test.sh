#!/bin/bash

# Docker 環境狀態持續性測試腳本

echo "🐳 開始 Docker 環境狀態持續性測試..."

# 檢查 .env 檔案是否存在
if [ ! -f ".env" ]; then
    echo "❌ 未找到 .env 檔案"
    echo "請先建立 .env 檔案並設定 API_URL 和 AUTH_TOKEN"
    exit 1
fi

# 讀取 .env 檔案並移除 Windows 換行符
export $(cat .env | sed 's/\r//g' | xargs)

# 檢查必要的環境變數
if [ -z "$API_URL" ] || [ -z "$AUTH_TOKEN" ]; then
    echo "❌ 環境變數未正確設定"
    echo "請檢查 .env 檔案中的 API_URL 和 AUTH_TOKEN"
    exit 1
fi

echo "✅ 環境變數已載入"
echo "API URL: $API_URL"
echo "Token 長度: ${#AUTH_TOKEN}"

# 建立測試結果目錄
mkdir -p test_results

# 執行 Docker 測試
echo "🚀 啟動 Docker 容器執行測試..."

docker run --rm \
    -e API_URL="$API_URL" \
    -e AUTH_TOKEN="$AUTH_TOKEN" \
    -v "$(pwd)/app:/app" \
    -v "$(pwd)/test_results:/test_results" \
    python:3.9-slim \
    bash -c "
        echo '📦 安裝必要套件...'
        pip install requests python-dotenv
        
        echo '🔍 執行狀態持續性測試...'
        cd /app
        python test_docker_state.py
        
        echo '📊 測試完成'
        echo '測試結果已顯示在上方'
    "

echo "✅ Docker 測試執行完成"
echo "📁 測試結果目錄: test_results/" 