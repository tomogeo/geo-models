# 地理模型教室：給 Claude Code 的專案說明

## 專案是什麼
呂世友老師（Tomo，胡志明市臺灣學校地理老師）的互動地理教學模型網站。
首頁依主題（水文、氣候、地形、人文）列出模型，點開即可投影上課。模型會持續增加。
溝通一律用繁體中文、臺灣用字。老師不是工程師：說明時少用術語，需要他操作時一步一步講。

## 工具分工
- Claude Chat（claude.ai 專案「地理課程模型」）：從零做新模型、預覽、反覆修改。
- Claude Code（這裡）：這個資料夾是網站的**唯一正本**。負責加入模型、組裝、測試、發布。
- 模型改版時，老師會把新的 HTML 放進 models/，一律以資料夾裡的檔案為準。

## 資料夾結構（目前）
- models/<id>.html：每個模型一個獨立、可單獨開啟的 HTML（目前 12 個）
- tools/population_data.py：人口金字塔模型的資料整理程式（只在更新聯合國資料時執行，說明寫在檔案開頭）
- registry.json：主題與模型清單，含每個模型的說明卡（格式見下）
- template.html：首頁與播放畫面外框（含「說明卡」面板）
- build.py：執行後產生兩個檔：
  - index.html：線上版首頁（GitHub Pages），模型用 iframe src="models/<id>.html" 載入
  - geo-models.html：離線單檔版，所有模型與 three.js 內嵌，隨身碟／沒網路的教室用
- vendor/three.r128.min.js：3D 元件（three.js r128，MIT 授權見 three.LICENSE）；模型以 ../vendor/three.r128.min.js 引用
- fonts.py、vendor/fonts/：網站自帶的思源黑體／宋體（只含用到的字）；build.py 提醒有新字時執行 `python3 fonts.py`
- .nojekyll：讓 GitHub Pages 原樣發布檔案
- SECURITY.md：對外的資安通報方式（規格三）
- Claude 上的舊版網址（需登入）：https://claude.ai/artifact/5MoM7QfdsYexHY2Ynz2WKH
  過渡期與 GitHub 版同步更新（內容用 geo-models.html），等老師確認 GitHub 版沒問題再決定是否停用。
- 課本圖照原樣放在公開網站，是老師的決定。

## 網站現況
- 公開網址：https://tomogeo.github.io/geo-models/（GitHub Pages，main 分支根目錄）
- 需要老師本人操作的步驟（登入、授權）請清楚說明並等他完成，不要代他輸入密碼。

## 規格一：模型共同規格（新模型與改版都要符合）
- 單一 HTML 檔、可獨立開啟；CSS、JS 寫在檔內。外部腳本只准用 vendor/ 內的檔案。
- 必須能在 iframe 內正常運作：不得呼叫 history.pushState / replaceState 或改網址；
  若用 localStorage 一律 try/catch，讀不到也要正常顯示。
- 快捷鍵統一：
  - F：全螢幕
  - R：重來／重播
  - ← →（或空白鍵）：步驟型模型的上一步、下一步
  - 1、2、3…：切換情境或分頁
  - Esc：保留給網站「回首頁」，模型本身不要使用
- 模式名稱統一用「講解／練習／挑戰／分組對戰」（模型沒有的就不放）：講解＝老師逐步說明；練習＝學生自由操作（原「上機」「熱區地圖」）；挑戰＝個人關卡；分組對戰＝全班分組。
- 步驟型模型的「上一步／下一步」固定在畫面底部一列：左邊上一步、中間目前步驟（步驟點或「第 n／N 步」）、右邊下一步（主要顏色）；第一步、最後一步把按鈕變灰，不要藏起來。
- 深淺色：用 prefers-color-scheme，並支援 :root[data-theme="light"|"dark"]。
- 投影可讀：以 1366×768 為準，主要內容不需捲動，內文字級至少 16px；手機寬度也要能操作。
- 3D 或任何元件載入失敗時，顯示簡短提示，其餘功能照常可用。
- 模型內註明資料來源與簡化說明（例：「理想化模型，僅供教學示意」）。
- 臺灣用字、繁體中文；地名與專有名詞依課本用法。

## 規格二：模型說明卡（寫在 registry.json 的每個模型裡）
| 欄位 | 內容 |
|---|---|
| id | 英文代號，等於 models/ 裡的檔名 |
| topic | 主題代號：hydro 水文、climate 氣候、landform 地形、human 人文（可新增） |
| icon | 一個 emoji |
| title | 模型名稱；模型 HTML 的 <title> 要等於它，或等於「：」前面那段 |
| desc | 一兩句說明，顯示在首頁，60 字內 |
| keys | 只寫按鍵與作用，50 字內（可含 <kbd>）；順序：←→、數字鍵、其他字母、R；F、Esc 全站通用不必寫；步驟名稱寫在 steps |
| level | 國中／高中／國中、高中 |
| unit | 對應課本冊別與單元（例：高一上 第3章 河流） |
| goals | 學習重點，2 到 4 點 |
| steps | 上課操作建議，3 到 5 步 |
| source | 資料來源與簡化說明，100 字內；完整來源與授權寫在模型裡 |

現有模型的說明卡是 Claude 依模型內容寫的草稿，unit 已填入對應的龍騰版課本單元。

build.py 組裝時會做「一致性檢查」，列出不符合規格一、二的地方（字數、條數、標題、模式名稱、缺 R、小字），只提醒、不擋組裝。新增或改版模型時，盡量讓提醒清空。

## 規格三：資安（網站是公開的，所有檔案任何人都看得到）
- 不放任何金鑰、密碼、權杖、私人連結（含通知用的 webhook）；需要的話放在 repo 以外的地方。
- 不放學生個資（姓名、照片、成績）；老師的真實 email 不出現在檔案與提交紀錄（用 GitHub 的 noreply 信箱）。
- 每頁都要有 robots noindex、Content-Security-Policy、no-referrer 標記；不得從外部網站載入程式或字型。
- build.py 組裝前會自動檢查：Content-Security-Policy 與 robots noindex 標記、外部程式與 Google 字型、像金鑰或密碼的字串；檢查不過就不組裝。不要為了通過而關掉檢查，先找出原因。
  no-referrer、學生個資、老師 email 這幾項 build.py 不會檢查，提交前要自己看過。
- 發現疑似外洩：先告訴老師，不要自己改歷史紀錄；金鑰一律先到發行網站「作廢重發」，再清理檔案。
- 每月有一次自動資安健檢（雲端排程「每月資安健檢」），有問題才通知老師。
- 對外的資安通報方式寫在 SECURITY.md。

## 新增模型的標準流程
1. 老師把新模型 HTML 放進 models/（或提供 claude.ai 連結，請他下載後放入）。
2. 檢查是否符合規格一；不符合的地方先列出來問老師，再修改。
3. 在 registry.json 加一筆，說明卡欄位不清楚的地方問老師，不要自己編 unit。
4. 組裝、在瀏覽器測試（開啟、快捷鍵、Esc 回首頁、手機寬度），提交並推上線。
5. 回報：加了什麼、網址、有沒有需要老師注意的地方。

## 小 Claude 通知站（老師桌面上的提醒）
有兩個小 Claude，通知時兩個都要更新，欄位相同：
`{"state": "working" | "done" | "ask" | "idle", "message": "一句話摘要（30 字內）", "updatedAt": 現在的毫秒時間戳}`
（取時間可用 `date +%s%3N`）
1. 網頁版：https://claude.ai/artifact/GJyBbCrdMbLotJkQdzgWam
   用 ArtifactData 工具寫入 collection `pet`、doc_id `status`（先 get 讀出 version，寫入時帶 if_version）。
2. 桌面版（Windows 透明桌面寵物，專案 tomogeo/xiao-claude-pet）：
   更新該專案 `pet-status` 分支的 `status.json`。這個專案不在本對話時，先用 add_repo 加入
   （access: push），再用 GitHub 工具 get_file_contents 取 sha、create_or_update_file 寫入。
   桌面版每 90 秒讀一次，最慢約 2～3 分鐘才出現。
- 什麼時候寫：
  - 開始一項較長的任務 → `working`
  - 任務完成、等老師看結果 → `done`
  - 需要老師回答問題或親自操作 → `ask`，message 寫問題摘要
