# 哈利波特 LINE 聊天機器人 (Harry Potter LINE Bot)

這是一個基於大型語言模型 (LLM) 的 LINE 聊天機器人專案，旨在模擬哈利波特的個性和語氣，與使用者進行有趣的互動。專案整合了 Groq API 以提供高速的語言模型推論、PostgreSQL 與 pgvector 進行向量資料儲存，並透過 FastAPI 建立後端服務，最後使用 Docker 進行容器化部署。

## ✨ 核心功能

*   **哈利波特角色扮演**：透過精心設計的 Prompt Engineering，讓 LLM 以哈利波特的口吻、性格和世界觀與使用者對話。
*   **動態對話生成**：整合 Groq LLM API，提供即時、流暢且符合人設的對話體驗。
*   **分類帽互動**：內建有趣的分類帽問答環節，可以為使用者分配霍格華茲學院。
*   **對話記憶**：支援多輪對話，機器人能夠記住上下文，讓對話更自然。
*   **RAG 知識庫 (基礎)**：具備從 `qa_bank` 資料庫中，透過向量搜尋回答特定問題的能力。
*   **容器化部署**：整個應用程式（包含 FastAPI 服務與 PostgreSQL 資料庫）都透過 Docker Compose 進行管理，簡化了開發與部署流程。

## 🛠️ 技術棧

*   **後端框架**: Python, FastAPI
*   **大型語言模型 (LLM)**: Groq API
*   **文字向量化 (Embedding)**: OpenAI API (`text-embedding-3-small`)
*   **資料庫**: PostgreSQL
*   **向量資料庫擴充**: pgvector
*   **LINE Bot**: line-bot-sdk-python
*   **容器化**: Docker, Docker Compose

## 🚀 安裝與啟動教學

請依照以下步驟在本機設定並執行專案。

### 1. 前置需求

請確保您的電腦已安裝 [Docker](https://www.docker.com/) 與 [Docker Compose](https://docs.docker.com/compose/install/)。

### 2. 複製專案

```bash
git clone https://github.com/CreateIntelligens/linebot_harry_potter.git
cd linebot_harry_potter
```

### 3. 設定環境變數

專案根目錄需要一個 `.env` 檔案來存放所有必要的金鑰與設定。

首先，請建立檔案：
```bash
touch .env
```

接著，請將以下內容複製到 `.env` 檔案中，並填入您自己的金鑰：

```env
# --- Groq API ---
GROQ_API_KEY="YOUR_GROQ_API_KEY_HERE"

# --- OpenAI API ---
OPENAI_API_KEY="YOUR_OPENAI_API_KEY_HERE"

# --- LINE Bot ---
CHANNEL_ACCESS_TOKEN="YOUR_CHANNEL_ACCESS_TOKEN_HERE"
CHANNEL_SECRET="YOUR_CHANNEL_SECRET_HERE"
CHANEL_ID="YOUR_CHANEL_ID_HERE"

# --- Database Settings (通常不需要修改) ---
DB_NAME=ai_cus_srv
DB_URL=psql-ocr-ai-srv
DB_USER=ocraiuser
DB_PWD="YOUR_DATABASE_PASSWORD_HERE" # 請在此處設定一個複雜的密碼
DB_PORT=5432
TENANT='harry_qa'

# --- Other APIs (若有使用) ---
JINA_EMBEDDING_API_KEY="YOUR_JINA_EMBEDDING_API_KEY_HERE"
AUTH_TOKEN="YOUR_AUTH_TOKEN_HERE"
```

### 4. 設定資料庫密碼

請確保您在 `.env` 中設定的 `DB_PWD` 與 `secrets/postgres-passwd` 檔案中的密碼**完全一致**。

首先，建立檔案：
```bash
mkdir secrets
touch secrets/postgres-passwd
```
然後，將您在 `.env` 中為 `DB_PWD` 設定的密碼，一字不差地貼到 `secrets/postgres-passwd` 檔案中。

### 5. 啟動專案

完成以上設定後，在專案根目錄執行以下指令：

```bash
docker-compose up --build
```

Docker Compose 將會自動建立資料庫與 FastAPI 應用程式的映像檔，並啟動所有服務。當您在終端機中看到 uvicorn 成功啟動的訊息時，代表服務已經在 `http://localhost:4998` 上運行。

### 6. 設定 LINE Webhook

最後，請前往您的 [LINE Developer Console](https://developers.line.biz/console/)，找到您的 LINE Bot，並在 "Webhook settings" 中，將 Webhook URL 設定為您的公開網址，並指向 `/webhook` 路徑 (例如：`https://your-public-domain.com/webhook`)。

現在，您可以開始跟您的哈利波特機器人聊天了！
