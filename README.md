# CEC115-Live｜臺灣選舉與公投查詢 V6.2.1

非官方選舉查詢工具。115 年地方選舉及公民投票使用原有 2026 年封存資料；歷年選舉與公投使用 V6.0.4 標準化資料庫匯出結果（截至 2025 年）。兩者獨立，不將封存結果宣稱為正式公告結果。

[網站](https://jason910727.github.io/CEC115-Live/) · [中選會](https://vote.cec.gov.tw/home/zh-TW/) · [歷史資料庫](https://db.cec.gov.tw/ElecTable/)

## 部署

1. 解壓縮完整專案。執行 `Run_Export.bat`，輸入本機 `special_v604/standard_v604.sqlite` 完整路徑（或執行 `python tools/export_history.py --db "完整路徑"`）。本包未包含該資料庫或匯出後的歷史 JSON。
2. 確認 `data/catalog.json` 及各選舉資料目錄產生。使用 `python -m http.server 8000`，瀏覽 `http://localhost:8000/` 測試。
3. 將專案根目錄及匯出的 `data/` 部署至 GitHub Pages。SQLite 不必上傳。保留原 Worker 設定。

## 檔案結構

| 路徑 | 用途 |
|---|---|
| `index.html` | 115 年地方選舉 |
| `referendum.html` | 115 年公民投票 |
| `history.html` | 歷年選舉與公投 |
| `style.css` | 共用樣式及導覽 |
| `tools.html` | 管理與測試工具入口 |
| `admin_index.html`、`index_real.html` | 原有管理及即時介面 |
| `progress.html`、`error_filter.html`、`cec-test.html` | 原有回報、異常及連線測試 |
| `tools/export_history.py`、`Run_Export.bat` | 歷史資料匯出工具 |
| `data/catalog.json` | 年度總索引及品質摘要 |
| `data/{year}/index.json` | 年度選舉索引 |
| `data/{year}/{id}/` | 選舉統計及補充資料（穩定識別碼） |
| `data/unknown/` | 年份待確認的來源 |
| `config.json` | 2026 年原有模式設定（archive/live） |
| `data/2026/` | 原有封存資料及原始 ZIP |
| `audit.json` | 原有匹配紀錄 |
| `maps/` | 原有地圖資料（未修改） |

## 資料限制

- 原有封存結果匹配 8,901/8,906 選區；5 個未匹配選區見 audit.json。此比例不是開票回報率。未核對的當選狀態不予標示，不以排名推定。2026 公投使用封存模式。
- 歷史資料以 V6.0.4 收錄範圍為準，並非完整歷年選舉清單。年份未確認者獨立分類。歷史頁先顯示行政區彙總，不提供全部投開票所明細。
- 待查證紀錄不代表已確認錯誤。可定位的紀錄向上標記行政區、選舉及年份；無法定位者僅標記來源組。不同選舉變體可能共用來源組標記，不應將標記數視為獨立錯誤數。
- 歷史行政區依當年來源代碼及名稱，不使用現行地圖推定歷史疆界。共同投票區域不得重複分配票數。
- 管理工具保留原有行為，並非安全隔離；公開部署時任何訪客都能開啟。即時查詢可能消耗 Worker 配額。

## 維護

人工查核後更新標準化資料庫，再重新匯出歷史 JSON。2026 正式結果另行核對後更新，未來選舉重新確認官方網址、選區、格式與 Worker 相容性。保留原始來源及版本紀錄。

## V6.2.1 年度目錄遷移

覆蓋本更新包四個檔案後重新執行匯出。確認歷史頁正常後，可自行移除舊 `history_data/`；工具不會自動刪除任何舊資料。`data/2026/` 與 `maps/` 保持原樣。各選舉以原有識別碼的 SHA-256 前20碼命名，避免同年度補選覆蓋。年度品質數為來源組標記合計，可能重複。
