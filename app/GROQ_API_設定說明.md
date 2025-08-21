# Groq API 設定說明

## 概述

RAG系統已更新為使用Groq API來生成答案，避免受到舊的OpenAI system prompt影響。Groq提供快速且免費的LLM API服務。

## 設定步驟

### 1. 申請Groq API Key

1. 前往 [Groq Console](https://console.groq.com/)
2. 註冊或登入帳號
3. 在API Keys頁面建立新的API Key
4. 複製API Key（格式類似：`gsk_...`）

### 2. 設定環境變數

#### 方法一：建立.env檔案（推薦）

在專案根目錄建立 `.env` 檔案：

```bash
# .env
GROQ_API_KEY=gsk_your_actual_api_key_here
```

#### 方法二：直接設定環境變數

```bash
export GROQ_API_KEY="gsk_your_actual_api_key_here"
```

#### 方法三：修改docker-compose.yml

直接在docker-compose.yml中設定：

```yaml
environment:
  - TZ=Asia/Taipei
  - workdir=/opt/app
  - GROQ_API_KEY=gsk_your_actual_api_key_here
```

### 3. 重啟服務

```bash
docker-compose restart ocr-ai-srv
```

### 4. 測試設定

```bash
# 測試Groq API連接
docker exec -u root ocr-ai-srv python /opt/app/test_groq.py

# 測試完整RAG系統
docker exec -u root ocr-ai-srv python /opt/app/test_rag.py
```

## 使用的模型

- **模型**: `llama-3.3-70b-versatile`
- **特色**: 
  - 支援繁體中文
  - 快速回應（通常<2秒）
  - 免費額度充足
  - 無需舊的system prompt

## 配置參數

```python
completion = client.chat.completions.create(
    model="llama-3.3-70b-versatile",
    messages=[{"role": "user", "content": prompt}],
    temperature=0.7,        # 創造性平衡
    max_completion_tokens=1024,  # 最大回應長度
    top_p=0.9,             # 核心採樣
    stream=False,          # 非串流模式
    stop=None,
)
```

## 故障排除

### 常見錯誤

1. **未設定API Key**
   ```
   ❌ 錯誤: 未設定 GROQ_API_KEY 環境變數
   ```
   **解決**: 按照上述步驟設定GROQ_API_KEY

2. **API Key無效**
   ```
   ❌ Groq API 測試失敗: Invalid API Key
   ```
   **解決**: 檢查API Key是否正確，重新從Groq Console複製

3. **網路連接問題**
   ```
   ❌ Groq API 測試失敗: Connection timeout
   ```
   **解決**: 檢查網路連接，確認可以訪問api.groq.com

4. **配額超限**
   ```
   ❌ Rate limit exceeded
   ```
   **解決**: 等待配額重置或升級到付費方案

### 檢查清單

- [ ] 已申請Groq API Key
- [ ] 已設定GROQ_API_KEY環境變數
- [ ] 已重啟Docker服務
- [ ] 測試腳本執行成功
- [ ] RAG系統可以正常回答《願望》相關問題

## 優勢

### 相比OpenAI的優勢

1. **無舊prompt干擾**: 全新的對話上下文
2. **更快回應**: Groq的推理速度更快
3. **免費使用**: 充足的免費配額
4. **簡潔API**: 更直接的API調用方式

### 技術特點

- 使用Meta的Llama 3.3模型
- 專門優化的推理引擎
- 支援多語言，包括繁體中文
- 適合RAG應用場景

## 監控和日誌

### 查看RAG系統日誌

```bash
# 查看容器日誌
docker logs ocr-ai-srv -f

# 查看RAG相關日誌
docker logs ocr-ai-srv 2>&1 | grep -i "rag\|groq"
```

### 系統狀態檢查

```bash
# 檢查RAG系統狀態
curl -X GET "http://localhost:4998/rag/wish_tv/status" \
     -H "Authorization: Bearer YOUR_TOKEN"
```

---

## 完成確認

設定完成後，您應該能夠：

1. ✅ 成功執行 `test_groq.py` 測試
2. ✅ RAG系統能回答《願望》相關問題
3. ✅ 聊天機器人自動使用RAG回答
4. ✅ API端點正常運作

如有任何問題，請檢查上述故障排除部分或查看系統日誌。 