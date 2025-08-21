#!/bin/bash

# 顯示錯誤並退出
set -e

# 定義顏色
GREEN='\033[0;32m'
RED='\033[0;31m'
NC='\033[0m' # No Color

# 檢查必要的目錄
DIRS=(
    "es/data"
    "es/certs"
    "kibana/certs"
    "kibana/data"
)

echo -e "${GREEN}開始設置環境...${NC}"

# 創建目錄
for dir in "${DIRS[@]}"; do
    if [ ! -d "$dir" ]; then
        echo "創建目錄: $dir"
        mkdir -p "$dir"
	#chown -R 1000:1000 "$dir"
    else
        echo "目錄已存在: $dir"
    fi
done

# 設定權限
#echo "設定目錄權限..."
#chmod 777 es/data es/certs kibana/certs kibana/data

# 檢查 .env 文件
if [ ! -f ".env" ]; then
    echo -e "${RED}錯誤: 找不到 .env 文件${NC}"
    exit 1
fi

echo -e "${GREEN}環境設置完成${NC}"

# 啟動 docker compose
echo "啟動 Docker Compose..."
docker-compose -f docker-compose_es.yml up -d

echo -e "${GREEN}所有服務已啟動${NC}"
