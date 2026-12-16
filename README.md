# 圓玄學院陳國超興德小學 • IT 部通告管理 2026/27

此版只由 IT 在 GitHub 管理。校網只有閱讀、搜尋、預覽及下載。無教師端、Apps Script、伺服器程式或前端密碼。使用新的專案，不要與舊的部署工作流程同時運行。

## 一次設定

1. 公開頁僅提供 PDF。請核對內容及文件屬性。若沿用舊專案，請移除原有 notices 中同編號的舊版檔案以免重複，更新 build.py 及校網 HTML，再重新部署。只替換前端不會移除先前已上載的檔案。過往版本仍在 Git 歷史中。
2. 建立校方管理的私人 GitHub 儲存庫，預設分支 main。確認方案支援私人儲存庫的 Pages，且家長能夠公開讀取發佈網站。若不支援，請勿為方便而把含未來通告的專案轉為公開。
3. 在儲存庫的協作者、團隊及組織基礎權限中限制寫入和管理權予 IT 部。按需要限制 main 合併和保護工作流程。若舊版曾實際部署，停用舊上載入口及其授權，並檢查既有的未移轉通告。新版本不會讀入舊版 inbox。
4. 解壓後將整個專案內容放在儲存庫根目錄，包含 .github/workflows/pages.yml。避免瀏覽器漏傳隱藏資料夾，如有需要可在 GitHub 以 Add file → Create new file 建立此完整路徑並貼上內容。不要只放 ZIP。
5. Settings → Pages → Source 選 GitHub Actions。Actions → School notices → Run workflow。確認成功後記下 Pages 網址，例如 https://OWNER.github.io/REPO/ 。確認登出後也能開啟該網址及 notices.json。只發佈 dist，沒有上載頁。不要將整個儲存庫作為網站根目錄。
6. 打開 web/School-Notices.html，搜尋 const PAGES_BASE = ""; ，將空字串改為實際 Pages 完整 HTTPS 網址，例如 const PAGES_BASE = "https://OWNER.github.io/REPO/"; 。末尾保留斜線。只需修改放到學校主機的副本。GitHub 版留空以讀取同一目錄。毋須填入 token 或密碼。
7. 把已設定的 HTML 放到校網可提供網頁的目錄。按 web/Drupal-Embed.txt 第一段在允許 iframe 的 Drupal 內頁引用該 HTML。如果只能編輯 Drupal 內頁，或跨站讀取受到 CORS 或內容安全政策限制，可用第二段直接嵌入 Pages 網頁。若無法嵌入，可改用普通連結。英文版用 ?embed=1&lang=en。不要把整份 HTML 貼入 Drupal 文字編輯器。
8. 用未登入的手機及電腦測試校網PDF 預覽及下載。未設定 PAGES_BASE 的 HTML 在本機直接雙擊並不會載入資料。另附 School-PDF-Preview.html 是獨立離線快照，不會跟隨更新。

## 日常操作

IT 在 GitHub 開啟 notices → Add file → Upload files，拖入檔案，再 Commit changes 或依校方流程合併至 main。建置成功後重新整理家長頁。首輪測試請在非公開環境進行。校網每次載入會重新請求 JSON，快取及排程可能令更新延後。

| 用途 | 可用檔名 |
| --- | --- |
| 中文 | 通告0198-2627號--有關【校園閱讀日】事宜.pdf |
| 英文 | 通告0198-2627號--有關【School Reading Day】事宜ENG.pdf |
| 附件 | 通告0198-2627號--有關【校園閱讀日】事宜_附件.pdf |
| 指定日期及類別 | 2027-01-20_通告0199-2627號〔活動〕【親子旅行】.pdf |

- 同一編號各保留一份中文、一份英文和一份附件。一次可提交多個編號。沒有英文版亦可。檔案必須放在 notices 第一層。新增編號須用四位數及【標題】，無需修改 CSV。以 ENG、English、-en 結尾為英文版。附件用「附件」後綴。
- 檔名前沒有日期時，新通告採用主要檔案首次新增到 Git 的香港日期。使用 YYYY-MM-DD_ 前綴可明確指定公開日，中英文日期須一致。類別可用〔校務〕〔活動〕〔健康〕〔升中〕〔學習〕，沒有指定時按關鍵字估算。排程每日約香港時間 00:15 執行，未到期的通告不會放入公開清單或公開資料夾。
- 建議直接上載 PDF。若 IT 部在私人儲存庫上載 DOC 或 DOCX，仍會自動轉換，但只有 PDF 會發佈到 Pages。請勿為同一編號及語言同時放入兩種版本。轉檔後請核對表格及簽署欄。
- 現有九份通告用簡短檔名，標題及落款見 reviewed/notices.csv。0163 落款為 2027-01-04。0173 另有 PDF 附件。
- 更正時以相同檔名取代內容。更改檔名時要同時移除舊檔，建議以同一個提交完成。撤下整份通告時移除 notices 中相同編號的所有檔案，再確認部署成功。Git 歷史及已下載副本不會隨之刪除。若有重複、格式錯誤或轉檔失敗，工作流程會中止，上一版仍會保留，請檢查 Actions 記錄。
- 本機選用測試方法為 Python 3.10+、LibreOffice、中文字型及 Git，執行 python build.py 再執行 python -m http.server 8080 --bind 127.0.0.1 --directory dist。開啟 http://127.0.0.1:8080/ 。dist 會被重新產生。無 Git 紀錄時使用檔案修改日期，建議明示日期。
