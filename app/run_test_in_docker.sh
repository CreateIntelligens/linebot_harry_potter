#!/bin/bash
# 化妝品代工智能客服測試 Docker 執行腳本

set -e

# 顏色定義
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# 預設值
API_URL="https://devocr.aitago.tw"
AUTH_TOKEN=""
TEST_TYPE="all"
CONTAINER_NAME="cosmetics-test"

# 載入 .env 檔案（如果存在）
ENV_FILE=".env"
if [ -f "$ENV_FILE" ]; then
    echo -e "${BLUE}📄 載入環境變數檔案: $ENV_FILE${NC}"
    # 使用 tr 移除 Windows 換行符，然後載入環境變數
    export $(grep -v '^#' "$ENV_FILE" | tr -d '\r' | xargs)
    echo -e "${GREEN}✅ 環境變數載入完成${NC}"
else
    echo -e "${YELLOW}⚠️  未找到 .env 檔案，使用預設值${NC}"
fi

echo -e "${BLUE}🚀 化妝品代工智能客服測試 Docker 執行腳本${NC}"
echo "=================================================="

# 檢查參數
while [[ $# -gt 0 ]]; do
    case $1 in
        --api-url)
            API_URL="$2"
            shift 2
            ;;
        --auth-token)
            AUTH_TOKEN="$2"
            shift 2
            ;;
        --test-type)
            TEST_TYPE="$2"
            shift 2
            ;;
        --env-file)
            ENV_FILE="$2"
            if [ -f "$ENV_FILE" ]; then
                echo -e "${BLUE}📄 載入指定的環境變數檔案: $ENV_FILE${NC}"
                export $(grep -v '^#' "$ENV_FILE" | xargs)
                echo -e "${GREEN}✅ 環境變數載入完成${NC}"
            else
                echo -e "${RED}❌ 指定的環境變數檔案不存在: $ENV_FILE${NC}"
                exit 1
            fi
            shift 2
            ;;
        --help)
            echo "使用方法: $0 [選項]"
            echo ""
            echo "選項:"
            echo "  --api-url URL       API 基礎 URL (預設: https://devocr.aitago.tw)"
            echo "  --auth-token TOKEN  認證 Token"
            echo "  --test-type TYPE    測試類型: complete, alternative, error, all (預設: all)"
            echo "  --env-file FILE     指定環境變數檔案 (預設: .env)"
            echo "  --help              顯示此幫助訊息"
            echo ""
            echo "環境變數檔案 (.env) 格式:"
            echo "  API_URL=https://devocr.aitago.tw"
            echo "  AUTH_TOKEN=your_token_here"
            echo "  TEST_TYPE=complete"
            echo ""
            echo "範例:"
            echo "  $0                                    # 使用 .env 檔案"
            echo "  $0 --env-file .env.prod              # 使用指定的環境變數檔案"
            echo "  $0 --api-url https://devocr.aitago.tw --auth-token YOUR_TOKEN"
            echo "  $0 --test-type complete"
            exit 0
            ;;
        *)
            echo -e "${RED}❌ 未知選項: $1${NC}"
            echo "使用 --help 查看幫助"
            exit 1
            ;;
    esac
done

# 從環境變數中讀取配置（如果沒有通過命令行指定）
if [ -z "$AUTH_TOKEN" ] && [ -n "$AUTH_TOKEN" ]; then
    AUTH_TOKEN="$AUTH_TOKEN"
fi

if [ -z "$API_URL" ] && [ -n "$API_URL" ]; then
    API_URL="$API_URL"
fi

if [ -z "$TEST_TYPE" ] && [ -n "$TEST_TYPE" ]; then
    TEST_TYPE="$TEST_TYPE"
fi

echo -e "${YELLOW}📋 測試配置:${NC}"
echo "  API URL: $API_URL"
echo "  Auth Token: ${AUTH_TOKEN:-未設定}"
echo "  Test Type: $TEST_TYPE"
echo "  Environment File: $ENV_FILE"
echo ""

# 檢查 Docker 是否可用
if ! command -v docker &> /dev/null; then
    echo -e "${RED}❌ Docker 未安裝或不可用${NC}"
    exit 1
fi

# 檢查 API 是否可達
echo -e "${YELLOW}🔍 檢查 API 連接性...${NC}"
if curl -s --connect-timeout 10 "$API_URL/check-status" > /dev/null 2>&1; then
    echo -e "${GREEN}✅ API 連接正常${NC}"
elif curl -s --connect-timeout 10 "$API_URL/status" > /dev/null 2>&1; then
    echo -e "${GREEN}✅ API 連接正常 (使用 /status 端點)${NC}"
else
    echo -e "${YELLOW}⚠️  無法連接到 API: $API_URL${NC}"
    echo -e "${YELLOW}   這可能是正常的，如果 API 服務在 Docker 容器中運行${NC}"
    echo -e "${YELLOW}   繼續執行測試...${NC}"
fi

# 創建測試容器
echo -e "${YELLOW}🐳 創建測試容器...${NC}"

# 停止並移除舊容器（如果存在）
docker stop $CONTAINER_NAME 2>/dev/null || true
docker rm $CONTAINER_NAME 2>/dev/null || true

# 創建並運行測試容器
docker run -d \
    --name $CONTAINER_NAME \
    --network host \
    -e API_URL="$API_URL" \
    -e AUTH_TOKEN="$AUTH_TOKEN" \
    -e TEST_TYPE="$TEST_TYPE" \
    python:3.9-slim \
    tail -f /dev/null

echo -e "${GREEN}✅ 測試容器已創建${NC}"

# 安裝依賴
echo -e "${YELLOW}📦 安裝 Python 依賴...${NC}"
docker exec $CONTAINER_NAME pip install requests python-dotenv

# 複製測試腳本到容器
echo -e "${YELLOW}📁 複製測試腳本...${NC}"
docker exec $CONTAINER_NAME mkdir -p /app
docker cp app/test_cosmetics_flow.py $CONTAINER_NAME:/app/test_cosmetics_flow.py
docker cp app/debug_test_results.py $CONTAINER_NAME:/app/debug_test_results.py
docker cp app/view_test_results.py $CONTAINER_NAME:/app/view_test_results.py
docker cp app/debug_step_progression.py $CONTAINER_NAME:/app/debug_step_progression.py

# 執行測試
echo -e "${YELLOW}🧪 開始執行測試...${NC}"
echo ""

# 構建測試命令
if [ "$TEST_TYPE" = "debug" ]; then
    TEST_CMD="cd /app && python debug_step_progression.py"
else
    TEST_CMD="cd /app && python test_cosmetics_flow.py --api-url '$API_URL' --test-type $TEST_TYPE"
    if [ -n "$AUTH_TOKEN" ]; then
        TEST_CMD="$TEST_CMD --auth-token '$AUTH_TOKEN'"
    fi
fi

# 執行測試並捕獲輸出
docker exec -it $CONTAINER_NAME bash -c "$TEST_CMD"

# 檢查測試結果
TEST_EXIT_CODE=$?

# 複製測試結果到主機
echo -e "${YELLOW}📁 複製測試結果到主機...${NC}"
docker exec $CONTAINER_NAME ls -la /app/test_results/ 2>/dev/null || echo "容器中沒有 test_results 目錄"
docker cp $CONTAINER_NAME:/app/test_results/ ./test_results/ 2>/dev/null || echo "無法複製測試結果"

# 顯示測試結果檔案
if [ -d "./test_results" ]; then
    echo -e "${GREEN}✅ 測試結果已複製到主機${NC}"
    echo -e "${BLUE}📊 測試結果檔案:${NC}"
    ls -la ./test_results/
else
    echo -e "${YELLOW}⚠️  沒有找到測試結果檔案${NC}"
fi

echo ""
echo "=================================================="

if [ $TEST_EXIT_CODE -eq 0 ]; then
    echo -e "${GREEN}🎉 測試執行完成！${NC}"
else
    echo -e "${RED}❌ 測試執行失敗 (退出碼: $TEST_EXIT_CODE)${NC}"
fi

# 清理容器
echo -e "${YELLOW}🧹 清理測試容器...${NC}"
docker stop $CONTAINER_NAME
docker rm $CONTAINER_NAME

echo -e "${GREEN}✅ 清理完成${NC}"
echo ""
echo -e "${BLUE}📊 測試摘要:${NC}"
echo "  - API 端點: $API_URL"
echo "  - 測試類型: $TEST_TYPE"
echo "  - 環境變數檔案: $ENV_FILE"
echo "  - 執行時間: $(date)"
echo "  - 退出碼: $TEST_EXIT_CODE"

exit $TEST_EXIT_CODE 