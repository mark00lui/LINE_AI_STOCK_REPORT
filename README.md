# LINE 股票報告機器人

一個自動化的 LINE 機器人，每日收集股票資訊、使用 Google Gemini API 分析差異，並將結果發送到指定的 LINE 群組。

## 功能特色

- 📊 **自動股票數據收集**：每日從 Yahoo Finance 獲取預配置股票的數據
- 📝 **歷史報告存儲**：將每日報告保存為 JSON 文件，供後續分析使用
- 🤖 **AI 差異分析**：使用 Google Gemini API 比較當日與前一日報告，找出關鍵差異
- 💬 **LINE 群組推送**：自動將分析結果發送到指定的 LINE 群組
- ⏰ **GitHub Actions 自動化**：每日定時執行，無需手動操作

## 專案結構

```
LINE_AI_STOCK_REPORT/
├── .github/
│   └── workflows/
│       └── daily_report.yml          # GitHub Actions 工作流程
├── config/
│   └── stocks.json                   # 預配置的股票清單
├── data/
│   └── reports/                      # 歷史報告存儲目錄
│       └── YYYY-MM-DD.json          # 每日報告文件
├── src/
│   ├── __init__.py
│   ├── stock_fetcher.py              # 股票數據獲取模組
│   ├── report_generator.py           # 報告生成模組
│   ├── gemini_analyzer.py            # Gemini API 差異分析模組
│   └── line_sender.py                # LINE API 發送模組
├── main.py                           # 主程式入口
├── requirements.txt                  # Python 依賴
├── env.example                       # 環境變數範例
├── .gitignore
└── README.md                         # 專案說明文件
```

## 設定步驟

### 1. 準備環境變數

複製 `env.example` 並建立 `.env` 文件（本地測試用），或在 GitHub Secrets 中設定以下變數：

- `LINE_CHANNEL_ACCESS_TOKEN`：LINE Bot Channel Access Token
- `LINE_GROUP_ID`：LINE 群組 ID
- `GEMINI_API_KEY`：Google Gemini API Key
- `STOCK_MARKET`（可選）：股票市場類型，預設為 'TW'

### 2. 配置股票清單

編輯 `config/stocks.json`，設定要監控的股票：

```json
{
  "stocks": [
    {
      "symbol": "2330.TW",
      "name": "台積電"
    },
    {
      "symbol": "2317.TW",
      "name": "鴻海"
    }
  ]
}
```

**股票代碼格式**：
- 台灣股市：`股票代碼.TW`（例如：`2330.TW`）
- 美國股市：`股票代碼`（例如：`AAPL`）

### 3. 設定 GitHub Secrets

在 GitHub 倉庫中設定以下 Secrets（Settings → Secrets and variables → Actions）：

1. `LINE_CHANNEL_ACCESS_TOKEN`：LINE Bot 的 Channel Access Token
2. `LINE_GROUP_ID`：要接收訊息的 LINE 群組 ID
3. `GEMINI_API_KEY`：Google Gemini API 的 API Key

### 4. 取得 LINE Bot Token 和群組 ID

#### 建立 LINE Bot

1. 前往 [LINE Developers Console](https://developers.line.biz/console/)
2. 建立新的 Provider 和 Channel
3. 取得 Channel Access Token

#### 取得群組 ID

1. 將 LINE Bot 加入目標群組
2. 在群組中發送任意訊息
3. 使用 LINE Webhook 或 API 查看事件日誌，從中取得群組 ID
4. 或使用 [LINE Official Account Manager](https://manager.line.biz/) 查看

### 5. 取得 Gemini API Key

1. 前往 [Google AI Studio](https://makersuite.google.com/app/apikey)
2. 建立新的 API Key
3. 將 API Key 設定到環境變數或 GitHub Secrets

## 本地測試

### 安裝依賴

```bash
pip install -r requirements.txt
```

### 執行主程式

```bash
python main.py
```

## GitHub Actions 設定

工作流程已設定為每日 18:00 (UTC+8) 自動執行。如需修改執行時間，編輯 `.github/workflows/daily_report.yml` 中的 cron 設定。

### 手動觸發

在 GitHub Actions 頁面可以手動觸發工作流程進行測試。

## 報告格式

每日報告以 JSON 格式保存，範例如下：

```json
{
  "date": "2024-01-15",
  "stocks": [
    {
      "symbol": "2330.TW",
      "name": "台積電",
      "close": 580.0,
      "open": 578.0,
      "high": 585.0,
      "low": 577.0,
      "volume": 25000000,
      "change_percent": 0.35,
      "market_cap": 1500000000000,
      "currency": "TWD"
    }
  ],
  "generated_at": "2024-01-15T18:00:00"
}
```

## 注意事項

1. **首次執行**：首次執行時沒有前一日報告，Gemini 將只分析當日報告
2. **交易日**：程式會自動跳過週末，但不會處理特殊假日，可能需要手動調整
3. **API 限制**：注意 Yahoo Finance、Gemini API 和 LINE API 的使用限制
4. **訊息長度**：LINE 訊息長度限制為 5000 字元，超過會自動截斷

## 故障排除

### 無法獲取股票數據

- 檢查股票代碼格式是否正確
- 確認網路連線正常
- 檢查 Yahoo Finance API 是否可正常存取

### Gemini API 錯誤

- 確認 API Key 是否正確設定
- 檢查 API 配額是否用盡
- 查看日誌中的詳細錯誤訊息

### LINE 訊息發送失敗

- 確認 Channel Access Token 是否有效
- 檢查群組 ID 是否正確
- 確認 Bot 是否已加入目標群組
- 檢查 Bot 是否有發送訊息的權限

## 授權

本專案採用 MIT 授權。

## 貢獻

歡迎提交 Issue 和 Pull Request！

