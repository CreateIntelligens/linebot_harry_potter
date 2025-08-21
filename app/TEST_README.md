# 化妝品代工智能客服測試指南

本目錄包含完整的化妝品代工智能客服測試工具，可以測試從 Step 0 到 Step 7 的完整對話流程。

## 📁 檔案結構

```
app/
├── test_cosmetics_flow.py      # 主要測試程式
├── run_test_in_docker.sh       # Docker 執行腳本
├── docker-compose.test.yml     # Docker Compose 配置
├── simple_test.sh              # 簡化測試腳本
├── env.example                 # 環境變數範例檔案
└── TEST_README.md              # 本說明文件
```

## 🚀 快速開始

### 方法一：使用環境變數檔案（推薦）

1. **設定環境變數檔案**
   ```bash
   # 複製範例檔案
   cp env.example .env
   
   # 編輯 .env 檔案，填入實際值
   nano .env
   ```

2. **執行測試**
   ```bash
   # 使用 .env 檔案中的設定
   ./run_test_in_docker.sh
   
   # 或使用指定的環境變數檔案
   ./run_test_in_docker.sh --env-file .env.prod
   ```

### 方法二：使用 Docker 執行腳本

```bash
# 基本測試（本地 API）
./run_test_in_docker.sh

# 測試生產環境 API（使用 .env 檔案）
./run_test_in_docker.sh

# 測試生產環境 API（命令行指定）
./run_test_in_docker.sh --api-url https://devocr.aitago.tw --auth-token YOUR_TOKEN

# 只測試完整流程
./run_test_in_docker.sh --test-type complete

# 使用指定的環境變數檔案
./run_test_in_docker.sh --env-file .env.prod

# 查看幫助
./run_test_in_docker.sh --help
```

### 方法三：使用 Docker Compose

```bash
# 設定環境變數
export API_URL="https://devocr.aitago.tw"
export AUTH_TOKEN="your_token_here"
export TEST_TYPE="all"

# 執行測試
docker-compose -f docker-compose.test.yml up --abort-on-container-exit
```

### 方法四：直接執行 Python 腳本

```bash
# 安裝依賴
pip install requests

# 執行測試
python test_cosmetics_flow.py --api-url https://devocr.aitago.tw --auth-token YOUR_TOKEN
```

## 📄 環境變數檔案設定

### .env 檔案格式

```bash
# API 基礎 URL
API_URL=https://devocr.aitago.tw

# 認證 Token
AUTH_TOKEN=eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJ1c2VyX2lkIjoxLCJlbWFpbCI6ImFkbWluQGFpY3JlYXRlMzYwLmNvbSIsInJvbGUiOiJhZG1pbiIsImlhdCI6MTYwNjQ4NjU5Mn0.0j5z1E1l1z8Vr6ZtX9Dz4J6G1m6wD3jV5b8W7Xw5Y2c

# 測試類型 (complete, alternative, error, all)
TEST_TYPE=complete

# 其他可選設定
# DEBUG=1
# TIMEOUT=30
```

### 環境變數優先順序

1. **命令行參數** (最高優先級)
2. **環境變數檔案** (.env)
3. **預設值** (最低優先級)

### 多環境設定

您可以為不同環境創建不同的環境變數檔案：

```bash
# 開發環境
.env.dev

# 測試環境
.env.test

# 生產環境
.env.prod

# 使用指定環境
./run_test_in_docker.sh --env-file .env.prod
```

## 📋 測試流程說明

### Step 0: 初始問候和名片掃描
- **用戶輸入**: "你好"
- **預期回應**: 問候語 + 名片掃描請求
- **狀態**: current_step = 0

### Step 1: 名片掃描
- **用戶輸入**: 包含 `card_data` 的訊息
- **預期回應**: 個人化問候 + 服務介紹
- **狀態**: current_step = 1

### Step 2: 產品類型確認
- **用戶輸入**: "我想製造面膜"
- **預期回應**: 產品詳細詢問
- **狀態**: current_step = 2

### Step 3: 產品規格和數量詢問
- **用戶輸入**: "片狀面膜，5000片，出口美國"
- **預期回應**: 法規說明
- **狀態**: current_step = 3

### Step 4: 法規說明和協助詢問
- **用戶輸入**: "是的，需要協助"
- **預期回應**: 預約設置
- **狀態**: current_step = 4

### Step 5: 預約設置
- **用戶輸入**: "下週一下午2:00"
- **預期回應**: 預約確認
- **狀態**: current_step = 5

### Step 6: 預約確認
- **用戶輸入**: "沒問題，確認預約"
- **預期回應**: 預約成功 + 告別語
- **狀態**: current_step = 6

### Step 7: 完成狀態
- **用戶輸入**: "謝謝"
- **預期回應**: 最終告別語
- **狀態**: current_step = 7, is_completed = true

## 🧪 測試類型

### 1. 完整流程測試 (complete)
測試從 Step 0 到 Step 7 的完整對話流程，包含名片掃描。

### 2. 替代流程測試 (alternative)
測試跳過名片掃描的流程，模擬名片掃描超時的情況。

### 3. 錯誤處理測試 (error)
測試各種錯誤情況的處理，如無效用戶ID等。

### 4. 全部測試 (all)
執行所有類型的測試。

## 📊 測試輸出範例

```
🚀 化妝品代工智能客服測試 Docker 執行腳本
==================================================
📄 載入環境變數檔案: .env
✅ 環境變數載入完成
📋 測試配置:
  API URL: https://devocr.aitago.tw
  Auth Token: eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...
  Test Type: complete
  Environment File: .env

🔍 檢查 API 連接性...
✅ API 連接正常

🐳 創建測試容器...
✅ 測試容器已創建

📦 安裝 Python 依賴...
📁 複製測試腳本...
🧪 開始執行測試...

============================================================
📋 Step 0: 初始問候和名片掃描
============================================================
👤 用戶訊息: 你好
🤖 AI 回應: Hello! I'm Amy, a cosmetics manufacturing consultant...

📊 狀態資訊:
   - 當前步驟: 0
   - 步驟描述: 初始問候和名片掃描
   - 客戶姓名: Not set
   - 客戶公司: Not set
   - 名片已掃描: False
   - 對話完成: False
```

## 🔧 配置選項

### 環境變數

| 變數名 | 預設值 | 說明 |
|--------|--------|------|
| `API_URL` | `http://localhost:4999` | API 基礎 URL |
| `AUTH_TOKEN` | 無 | 認證 Token |
| `TEST_TYPE` | `all` | 測試類型 |

### 命令行參數

| 參數 | 說明 | 範例 |
|------|------|------|
| `--api-url` | API 基礎 URL | `--api-url https://devocr.aitago.tw` |
| `--auth-token` | 認證 Token | `--auth-token eyJhbGciOiJIUzI1NiIs...` |
| `--test-type` | 測試類型 | `--test-type complete` |
| `--env-file` | 環境變數檔案 | `--env-file .env.prod` |

## 🐛 故障排除

### 常見問題

1. **API 連接失敗**
   ```
   ❌ 無法連接到 API: http://localhost:4999
   ```
   - 確認 API 服務是否正在運行
   - 檢查 API URL 是否正確
   - 確認防火牆設定

2. **認證失敗**
   ```
   ❌ 錯誤回應: {"status": "error", "message": "Unauthorized"}
   ```
   - 檢查 AUTH_TOKEN 是否正確
   - 確認 Token 是否過期
   - 檢查 .env 檔案格式是否正確

3. **環境變數檔案錯誤**
   ```
   ❌ 指定的環境變數檔案不存在: .env.prod
   ```
   - 確認檔案路徑是否正確
   - 檢查檔案權限
   - 確認檔案格式是否正確

4. **Docker 錯誤**
   ```
   ❌ Docker 未安裝或不可用
   ```
   - 安裝 Docker
   - 確認 Docker 服務正在運行
   - 檢查用戶權限

### 調試模式

啟用詳細日誌輸出：

```bash
# 在 .env 檔案中設定
DEBUG=1

# 執行測試
./run_test_in_docker.sh
```

## 📈 性能測試

測試 API 響應時間：

```bash
# 執行性能測試
python test_cosmetics_flow.py --test-type complete --performance
```

## 🔄 持續整合

### GitHub Actions 範例

```yaml
name: Cosmetics Agent Test
on: [push, pull_request]

jobs:
  test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v2
      - name: Setup Environment
        run: |
          cp env.example .env
          echo "API_URL=${{ secrets.API_URL }}" >> .env
          echo "AUTH_TOKEN=${{ secrets.AUTH_TOKEN }}" >> .env
      - name: Run Tests
        run: |
          chmod +x run_test_in_docker.sh
          ./run_test_in_docker.sh
```

## 📊 測試結果記錄

### 自動記錄功能

測試程式會自動記錄所有測試結果，方便後續分析和修正：

#### 記錄內容
- **測試ID**: 唯一識別碼 (格式: `test_1234567890`)
- **執行時間**: 開始和結束時間戳記
- **API 端點**: 測試的 API URL
- **用戶ID**: 測試用戶識別碼
- **步驟詳情**: 每個步驟的執行結果和回應
- **錯誤資訊**: 失敗步驟的詳細錯誤訊息
- **統計摘要**: 成功率、執行時間、錯誤統計

#### 生成檔案
測試完成後會在 `test_results/` 目錄中生成以下檔案：

1. **JSON 結果檔案**: `cosmetics_flow_results_YYYYMMDD_HHMMSS.json`
   - 包含完整的測試資料和回應
   - 可用於程式化分析

2. **測試報告**: `cosmetics_flow_results_YYYYMMDD_HHMMSS_report.txt`
   - 人類可讀的測試摘要
   - 包含成功率和錯誤詳情

3. **日誌檔案**: `cosmetics_flow_test_YYYYMMDD_HHMMSS.log`
   - 詳細的執行日誌
   - 包含每個步驟的狀態變化

### 查看測試結果

#### 使用測試結果查看工具

```bash
# 查看所有測試結果摘要
python view_test_results.py

# 查看特定測試的詳細結果
python view_test_results.py --view test_1234567890

# 比較多個測試結果
python view_test_results.py --compare test_1234567890 test_1234567891

# 使用自定義結果目錄
python view_test_results.py --results-dir /path/to/results
```

#### 查看工具功能

1. **測試摘要**: 顯示整體統計和最近測試
2. **詳細結果**: 查看特定測試的完整步驟資訊
3. **結果比較**: 比較多個測試的執行結果
4. **錯誤分析**: 快速識別失敗的步驟和原因

### 測試結果範例

#### JSON 結果檔案結構
```json
{
  "test_id": "test_1234567890",
  "start_time": "2024-01-15T10:30:00",
  "end_time": "2024-01-15T10:32:15",
  "duration": 135.2,
  "api_base_url": "https://devocr.aitago.tw",
  "user_id": "test_user_flow_001",
  "steps": [
    {
      "step": 0,
      "description": "初始問候和名片掃描",
      "user_message": "你好",
      "timestamp": "2024-01-15T10:30:01",
      "success": true,
      "response": {...},
      "error_message": null
    }
  ],
  "summary": {
    "total_steps": 8,
    "successful_steps": 7,
    "failed_steps": 1,
    "errors": [
      {
        "step": 3,
        "description": "產品規格和數量詢問",
        "error": "API timeout"
      }
    ]
  }
}
```

#### 測試報告範例
```
================================================================================
化妝品代工智能客服流程測試報告
================================================================================

測試ID: test_1234567890
開始時間: 2024-01-15T10:30:00
結束時間: 2024-01-15T10:32:15
執行時間: 135.20 秒
API 端點: https://devocr.aitago.tw
用戶ID: test_user_flow_001

測試摘要:
  總步驟數: 8
  成功步驟: 7
  失敗步驟: 1
  成功率: 87.5%

錯誤詳情:
  Step 3: 產品規格和數量詢問 - API timeout

步驟詳情:
  ✅ Step 0: 初始問候和名片掃描 - 成功
  ✅ Step 1: 名片掃描 - 成功
  ✅ Step 2: 產品類型確認 - 成功
  ❌ Step 3: 產品規格和數量詢問 - 失敗
  ✅ Step 4: 法規說明和協助詢問 - 成功
  ✅ Step 5: 預約設置 - 成功
  ✅ Step 6: 預約確認 - 成功
  ✅ Step 7: 完成狀態 - 成功
```

### 後續修正建議

1. **定期檢查測試結果**: 每次修改後執行測試並查看結果
2. **追蹤錯誤趨勢**: 使用比較功能識別重複出現的問題
3. **性能監控**: 關注執行時間變化，識別性能退化
4. **回歸測試**: 修正問題後重新執行測試，確認修復效果

## 📞 支援

如有問題，請聯繫開發團隊或查看以下資源：

- [API 文檔](./README.md)
- [問題回報](https://github.com/your-repo/issues)
- [開發指南](./DEVELOPMENT.md) 