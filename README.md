# CEC115-Live｜115 年選舉結果查詢

非官方選舉查詢工具。預設使用中選會公布的歷史資料，保留地方選舉即時查詢程式供未來適配。

[網站](https://jason910727.github.io/CEC115-Live/) · [中選會](https://vote.cec.gov.tw/home/zh-TW/)

## 使用與部署

將專案根目錄部署至 GitHub Pages。使用 HTTP 伺服器測試（`python -m http.server 8000`），不要直接雙擊 HTML。

- `index.html`：地方選舉、地圖、地區及政黨篩選。
- `referendum.html`：公投歷史結果。
- `style.css`：共用樣式。
- `config.json`：`archive` 為預設；`live` 僅恢復地方選舉 Worker 查詢。
- `data/2026/all.zip`：官方原始資料，保留供追溯。
- `results.json`、`referendum.json`：原有靜態資料。
- `elected.json`：與封存票數逐筆相符的官方網頁當選註記；未核對不標示。
- `audit.json`：原有資料匹配紀錄。
- `maps/`：原有地圖資料。
- 其他 HTML：原有管理、測試及進度工具，保留不改動。

## 資料限制

原有封存結果匹配 8,901/8,906 選區；5 個未匹配選區見 audit.json。此比例不是開票回報率。當選須依官方註記，不以得票排名推定，尤其多席次、保障名額及同票情況。公投目前僅支援歷史模式。

## 未來選舉

保留 V4 原始版本；下一次選舉從新分支開發，重新核對官方網址、選區、資料格式及 Worker 相容性，不直接沿用 2026 資料。
