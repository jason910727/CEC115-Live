# CEC115-Live V7.2｜臺灣選舉與公投查詢

非官方工具。2026 地方選舉與公投為暫存資料，尚未核對中選會正式公告；歷年資料截至 2025 年，另有年份待確認的來源。

## 啟動與部署

本包已包含全部歷史 JSON，不需要 SQLite 或另行匯出。解壓後在根目錄執行 `python -m http.server 8000`，開啟 `http://localhost:8000/`。GitHub Pages 應使用完整新版本替換舊版專案（不要只覆蓋，否則舊索引及 data/2026 會殘留）。保留原有 Worker 設定及 Git 設定。即時工具為公開頁面，並非權限隔離。

## 結構

- `index.html`：2026 地方選舉暫存查詢。
- `referendum.html`：2026 公投暫存查詢。
- `history.html`：歷年選舉、公投及補充資料。
- `quality.html`：離線品質清單，按年份、分類、類型及關鍵字篩選，直接定位 JSON。
- `tools.html`：管理工具入口；`admin_index.html`、`index_real.html`、`progress.html`、`error_filter.html`、`cec-test.html` 保留原用途。
- `style.css`：共用樣式；`assets/css/`：個別頁面功能樣式；`assets/js/`：程式及共享清冊／地圖宣告。
- `current/2026/`：2026 獨立暫存結果、原始 ZIP、匹配紀錄、設定及狀態。
- `data/catalog.json`：歷年年度索引；`data/{year}/index.json`、`data/{year}/{id}/`：年度索引及選舉資料。
- `data/unknown/`：年份待查證來源，不強制歸年。
- `maps/`：原始地圖。
- `quality/issues.json`：唯一疑義清單，CSV 及統計即時計算；`quality/browser-test.json`：離線瀏覽器檢查結果。
- `tools/audit_data.py`：Python 標準函式庫離線資料掃描工具，執行 `python tools/audit_data.py` 產生候選疑義（不覆寫清單）。

## 2026 正式歸檔流程

2026-12-06 為建議複查日，並非中選會公告日期的保證。不按照時間自動歸檔。待確認中選會正式結果後：

1. 保存正式資料來源網址、公告日期、下載日期、原始檔與 SHA-256。保留 `current/2026/all.zip` 原有快照。
2. 核對正式選區、候選人號次、姓名、得票、當選狀態、公投結果、五筆未匹配資料及統計層級；未核實者不得用排名推定。
3. 按歷史資料結構建立 `data/2026/index.json` 和各選舉 ID 資料夾（不得直接移動暫存格式的 results.json 當歷史格式）。
4. 確認 `files`、`geos`、`votes`、`profiles`、`referendum`、`extra.json` 及補充資料符合歷史格式，再加入 `data/catalog.json` 的 2026 項目。更新歷史頁年份文字、首頁狀態及 `current/2026/status.json`。
5. 執行品質掃描、瀏覽器測試、比對正式來源；完成後部署。

## 查核範圍與限制

原始歷史得票、投票概況、公投資料檔、2026 結果及 ZIP 未修改；索引與補充檔已移除冗餘疑義欄位。已移除經比對完全相同的根目錄 catalog.json 和 2024 重複 index.json。品質標記包含來源既有疑義及新增算術、索引、重複鍵、負值等檢查；可能存在重複紀錄，不代表獨立錯誤或官方錯誤。record 為零起算的陣列索引，既有疑義指遷移前 extra.json 的 issues（原始內容保存在 legacy）；算術或計數檢查指 detail 中的資料類型。未取得正式來源及原始歷史 SQLite，無法核實每筆票數或重建歷史匯出器。管理頁保留原有即時查詢行為；連線測試改為手動。所有十頁已透過 Chromium 離線注入本地資源測試載入，歷史、品質、公投各做一項選單操作；環境禁止 localhost 瀏覽，實際 HTTP 部署及外部 Worker 查詢未測試。

## V7.2 資料更正與結案

所有疑義只在 `quality/issues.json` 維護。以品質頁搜尋 ID，找到 JSON 中的紀錄，修改 `status`、`resolution`、`resolved_at`，保留原始紀錄。`pending`、`reviewing`、`unknown` 顯示警告；`corrected`、`verified`、`duplicate` 結案。若票數錯誤，先改目標資料；可選用 `tools/correct_data.py` 留存原值及新值。既有疑義的 record 為舊 issues 陣列索引，原內容保存在 legacy，不是票數索引。來源未核實不得結案。重新開啟頁面即可取得新版統計。日常不用 Actions 或 Python。主動掃描產生 `quality/audit-candidates.json`，人工核對後才新增到正式清單；掃描不會自動結案或重開已結案項目。

一次性遷移：備份目前 V7.0/7.1，覆蓋遷移工具及新版前端，再執行 `python tools/migrate_quality.py`。程式先掃描現有資料，保留既有疑義，再移除冗餘欄位及舊 CSV/摘要。若使用已遷移的更新包，不必再執行。不要覆蓋已自行修改的 extra/index 資料，應使用遷移工具處理自己的版本。
