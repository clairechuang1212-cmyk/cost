這是一份根據您的 PRD 內容，專為初作者與 AI 輔助開發優化的**「菜價小幫手」系統設計文件 (SDD) 精簡版**。

---

# 「菜價小幫手」系統設計文件 (SDD) - v1.0 快速開發版

## 1. 簡介

### 1.1 專案概述
「菜價小幫手」是一個基於群眾外包 (Crowdsourcing) 的零售菜價共享平台。目標是解決批發價與零售價之間的資訊不對稱，讓消費者能透過 Web 介面回報當地的蔬菜價格，並透過系統自動分析，提供即時的低價提醒與區域比價功能。

### 1.2 系統目標
*   **數據結構化**：建立標準化的蔬菜品項與價格回報流程。
*   **視覺化分析**：提供直觀的價格趨勢圖表與區域最低價地圖。
*   **即時性通知**：實現低價訂閱機制，當回報價格低於目標價時發出警示。
*   **數據品質維護**：透過自動過濾算法剔除異常值（過高或過低）。
*   **低門檻操作**：提供無需複雜註冊、直覺且響應式的 Web 操作介面。

### 1.3 技術選型
*   **程式語言**：Python 3.9+
*   **Web UI 框架**：**Streamlit** (用於快速構建數據看板與輸入介面)
*   **資料處理**：Pandas (負責價格趨勢分析與過濾邏輯)
*   **資料庫**：**SQLite** (單一檔案資料庫，易於攜帶與備份)
*   **資料庫 ORM**：**SQLAlchemy** (簡化資料庫操作，方便未來擴展)
*   **地圖顯示**：Streamlit內建 Pydeck 或 Folium

---

## 2. 系統架構與運作流程

### 2.1 整體架構
本系統採單機一體化架構，適合快速原型驗證與本地執行：

```
[使用者瀏覽器] <---> [Streamlit Web UI] <---> [Python 業務邏輯] <---> [SQLAlchemy ORM] <---> [SQLite 資料庫 (.db)]
```

### 2.2 運作流程詳解
1.  **數據回報流程**：使用者開啟 Web UI -> 選擇蔬菜品項（高麗菜、蛋等）-> 輸入單價與購買地點 -> 提交。系統即時寫入 SQLite。
2.  **數據查詢與可視化**：使用者進入「今日行情」-> 系統從資料庫撈取最近 24 小時數據 -> Pandas 進行分組平均與排序 -> Streamlit 渲染地圖與折線圖。
3.  **低價通知觸發**：回報寫入時，後端自動掃描 `Subscriptions` 表 -> 比對當前回報價格是否低於使用者設定值 -> 若符合則在 UI 顯示警報（或紀錄於通知清單）。
4.  **異常過濾**：系統在分析數據前，會先計算標準差，自動排除偏離平均值 3 倍以上的數據點。

---

## 3. 核心模組設計

| 模組名稱 | 檔案名稱 | 職責 | 核心功能函數 |
| :--- | :--- | :--- | :--- |
| **資料模型模組** | `models.py` | 定義資料庫結構 | `User`, `Vegetable`, `PriceReport`, `Subscription` 類別定義 |
| **資料庫操作模組** | `database.py` | 處理資料增刪查改 | `init_db()`, `add_report()`, `get_latest_prices()`, `check_subscriptions()` |
| **業務邏輯模組** | `logic.py` | 數據處理與過濾 | `calculate_trends()`, `filter_outliers()`, `get_cheapest_by_region()` |
| **使用者介面** | `app.py` | Streamlit 介面與排版 | `main_page()`, `render_dashboard()`, `render_report_form()` |

---

## 4. 資料庫設計

### 4.1 資料庫選型
選用 **SQLite**。原因：
1.  **零配置**：不需安裝伺服器，啟動 Python 即可使用。
2.  **單一檔案**：所有數據儲存在一個 `.db` 檔，方便開發者交流與 AI 讀取。

### 4.2 資料表設計

#### Table: `vegetables` (蔬菜品項)
| 欄位名稱 | 資料型態 | 說明 | 備註 |
| :--- | :--- | :--- | :--- |
| id | INTEGER | 唯一識別碼 | 主鍵 |
| name | VARCHAR | 蔬菜名稱 | 如：高麗菜、青江菜 |
| unit | VARCHAR | 計價單位 | 台斤 / 顆 / 盒 |

#### Table: `price_reports` (價格回報紀錄)
| 欄位名稱 | 資料型態 | 說明 | 備註 |
| :--- | :--- | :--- | :--- |
| id | INTEGER | 唯一識別碼 | 主鍵 |
| veg_id | INTEGER | 蔬菜 ID | 外鍵關聯 vegetables |
| price | FLOAT | 回報金額 | |
| location | VARCHAR | 購買地點 | 如：全聯大安店、南門市場 |
| lat | FLOAT | 緯度 | 地圖定位用 |
| lon | FLOAT | 經度 | 地圖定位用 |
| reporter_id| INTEGER | 回報者 ID | 關聯 users |
| created_at | DATETIME | 回報時間 | 預設為現在 |

#### Table: `subscriptions` (低價通知設定)
| 欄位名稱 | 資料型態 | 說明 | 備註 |
| :--- | :--- | :--- | :--- |
| id | INTEGER | 唯一識別碼 | 主鍵 |
| user_id | INTEGER | 使用者 ID | |
| veg_id | INTEGER | 蔬菜 ID | |
| target_price| FLOAT | 目標價格 | 低於此價則通知 |

---

## 5. 使用者介面與互動規劃

### 5.1 頁面結構 (Sidebar 導航)
1.  **📊 今日菜價看板**：顯示全台最低價 Top 5、區域地圖、30天趨勢圖。
2.  **✍️ 我要回報**：簡單的下拉選單與金額輸入框。
3.  **🔔 低價訂閱設定**：設定我想關注的蔬菜與理想價格。
4.  **🏆 貢獻排行榜**：顯示回報次數最多的用戶（激勵機制）。

### 5.2 核心互動流程
1.  **報價流程**：進入「我要回報」-> 點擊地圖標記位置或輸入文字 -> 選擇蔬菜 -> 輸入價格 -> 點擊「提交回報」-> 彈出「回報成功！感謝您的貢獻」通知。
2.  **查詢流程**：進入「今日看板」-> 在側邊欄篩選「高麗菜」-> 頁面自動刷新顯示該品項的歷史曲線與各地區目前的報價點位。

---

## 6. 功能函數設計 (API 邏輯)

### 6.1 `add_report(veg_id, price, location, reporter_id)`
*   **輸入**：蔬菜 ID、價格、地點字串、用戶 ID。
*   **輸出**：布林值（成功/失敗）。
*   **邏輯**：將數據寫入 `price_reports` 表，並立即觸發 `check_alerts()`。

### 6.2 `check_alerts(veg_id, current_price)`
*   **職責**：檢查是否有用戶的訂閱價高於當前報價。
*   **內部調用**：若匹配成功，在 Session State 中標記警示。

### 6.3 `filter_outliers(df)`
*   **輸入**：Pandas DataFrame。
*   **邏輯**：使用四分位距 (IQR) 算法，排除極端異常的回報值，確保平均價不被誤導。

---

## 7. 錯誤處理策略

| 錯誤情境 | 處理策略 | UI 呈現 |
| :--- | :--- | :--- |
| **輸入價格為負或 0** | 後端攔截，不寫入資料庫 | Streamlit `st.error` 提示「價格必須大於 0」 |
| **資料庫鎖定** | 增加 `connect_timeout` 與重試機制 | 顯示「系統忙碌中，請稍後再試」 |
| **查無數據** | 當篩選特定蔬菜無回報時 | 顯示「目前尚無回報數據，歡迎您成為首位貢獻者！」 |
| **地理位置獲取失敗**| 預設提供常用市場下拉選單 | 提供「手動輸入地點」備案 |

---

## 8. 實作路徑 (Implementation Roadmap)

### 8.1 環境建置與依賴安裝
```bash
mkdir vegetable_helper
cd vegetable_helper
python -m venv venv
# Windows: .\venv\Scripts\activate
# macOS/Linux: source venv/bin/activate
```

**requirements.txt:**
```text
streamlit==1.28.0
pandas==2.1.0
sqlalchemy==2.0.0
plotly==5.17.0
```

```bash
pip install -r requirements.txt
```

**.gitignore:**
```text
venv/
*.db
__pycache__/
.streamlit/
```

### 8.2 資料庫模組開發 (`models.py`)
1.  使用 SQLAlchemy 定義 `Base`。
2.  建立 `Vegetable` 類別，預置 10 種 MVP 蔬菜資料。
3.  建立 `PriceReport` 類別。

### 8.3 資料庫連接開發 (`database.py`)
1.  實作 `get_engine()` 連接 `sqlite:///prices.db`。
2.  編寫 `insert_report` 與 `query_recent_reports` 函數。

### 8.4 核心業務邏輯開發 (`logic.py`)
1.  寫一個 `get_summary_stats()` 函數，用 Pandas 計算平均價、最高、最低價。
2.  實作 `get_trend_data()` 格式化為 Plotly 圖表所需的資料。

### 8.5 使用者介面開發 (`app.py`)
1.  使用 `st.sidebar.selectbox` 製作導航選單。
2.  使用 `st.form` 製作報價功能。
3.  使用 `st.plotly_chart` 顯示價格走勢。
4.  使用 `st.map` 顯示回報位置。

### 8.6 測試與驗證
1.  **冒煙測試**：手動輸入一筆高麗菜 50 元，確認看板是否出現該數據。
2.  **邊界測試**：輸入高麗菜 9999 元，確認過濾器是否能將其排除在平均價之外。
3.  **流程測試**：設定訂閱價 30 元，回報 25 元，確認系統是否觸發通知。

### 8.7 部署與運行說明
在本機環境下執行：
```bash
streamlit run app.py
```
執行後，瀏覽器會自動開啟 `http://localhost:8501`。

---

**結語**：此 SDD 移除了複雜的 LINE Webhook 配置，將所有核心邏輯整合在單一個 Streamlit 應用中，非常適合初學者在 1-2 天內完成 MVP 開發。