<p align="center"><img src="docs/branding/banner.svg" alt="HomeAI-Body — Neris-A 具身 AI 專案" width="100%"></p>

<p align="center"><strong>讓本地智慧擁有聲音、視覺與形體。</strong></p>

<p align="center"><a href="README.md">English</a> · <a href="docs/INSTALL.md">安裝指南</a> · <a href="docs/PRIVACY.md">隱私與安全</a> · <a href="docs/branding/logo.svg">專案 Logo</a></p>

<p align="center"><img alt="Development: experimental" src="https://img.shields.io/badge/status-experimental-c69c61"> <img alt="Platform: Linux" src="https://img.shields.io/badge/platform-Linux-163951"> <img alt="License: GPLv3 only" src="https://img.shields.io/badge/license-GPL--3.0--only-477f83"></p>

---

HomeAI-Body 是具身 AI 助理的實驗性基礎，未來將以**實驗室助理、生產助理與調酒助理**為主要發展方向。目前使用的角色是 **Neris-A**，多角色設定仍在規劃中。

專案把 Linux 桌面角色與語音助理整合在一起，包含 PySide6 動畫狀態、本機音樂、同步歌詞、共用攝影機預覽、手勢控制，以及選用的華語、英語和台語服務。

**目前狀態**為持續開發中的單機原型。完整的實驗室、生產及調酒流程仍是未來目標。目前的安全安裝程式可初始化**桌面元件**。語音、攝影機、語音辨識與合成，以及素材生成仍需額外環境或外部服務。[安裝說明](docs/INSTALL.md)

## 專案目標與發展方向

- **實驗室助理**協助實驗室工作，並與實驗室系統互動。
- **生產助理**協助生產流程，並與生產系統互動。
- **調酒助理**協助調酒流程與相關互動。

此儲存庫 是上述工作的起點。目前專注於共用基礎，包括桌面角色、語音互動、攝影機、手勢和模型選擇。各領域的工作流程、工具與硬體整合將在後續階段開發。

## 畫面截圖

以下是目前原型中的 Neris-A。點選圖片可查看原尺寸。

| 待機 | 跳舞 | 瓦肯敬禮 |
|---|---|---|
| [![Neris-A 待機時的對話面板與模型控制](docs/screenshots/idle.png)](docs/screenshots/idle.png) | [![Neris-A 跳舞時的音樂播放與歌詞控制](docs/screenshots/dancing.png)](docs/screenshots/dancing.png) | [![Neris-A 比出瓦肯敬禮](docs/screenshots/vulcan-salute.png)](docs/screenshots/vulcan-salute.png) |

截圖中的角色素材和隨附的機器人示範是兩套素材。完整執行用角色素材存放於 Git 之外。

## 快速開始

```bash
# 檢查現有環境，不修改設定，也不啟動硬體或服務。
bash scripts/install.sh --check

# 在首次下載的工作目錄建立 body/.venv，並安裝桌面依賴。
bash scripts/install.sh --body

# 安裝隨附的可分享機器人示範素材。已有素材時會停止。
python3 -B scripts/demo_assets.py

# 驗證示範素材或自行還原的私有素材。
python3 -B scripts/assets_manifest.py

# 素材與系統依賴就緒後，啟動桌面元件。
bash body/start.sh
```

首次安裝請先以 `body/start.sh` 驗證桌面，因為 `system.py start` 也會嘗試啟動語音和攝影機觀察服務。預設安裝流程會保留 `~/aion-voice` 和現有服務，也不會註冊人臉、下載大型模型或啟用線上歌詞。升級既有環境需明確指定 `--body --upgrade`，並會保留現有設定。

桌面啟動程式可選擇啟動本機 LM Studio 服務並載入已設定的模型。已運作的共用伺服器會保留，LM Studio 需自行安裝。[LLM 服務生命週期](docs/LLM_SERVICE.md)

模型切換、用量面板、歌單、重播與手勢的細節可查閱各功能文件。[模型選擇](docs/MODEL_SELECTION.md) · [LLM 面板](docs/LLM_DASHBOARD.md) · [音樂指令](docs/MUSIC_COMMANDS.md)

## Neris-A LLM Wiki

語音服務啟動後，Neris-A 會保存麥克風轉錄，以及攝影機辨物結果和物件出現或消失的觀察。Wiki 預設位於 `memory/llm-wiki/`，可用 `HOMEAI_WIKI_DIR` 指定其他資料夾。預設路徑已由 Git 忽略。

```text
memory/llm-wiki/
├── README.md
├── heard/YYYY-MM-DD/  語音轉錄
├── seen/YYYY-MM-DD/   攝影機觀察
└── pages/             主題 Markdown 頁
```

每筆紀錄各有一份 Markdown，包含來源、時間和原文。Wiki 保存文字，可從 `README.md` 找到各分類。

| 語音或文字指令 | 行為 |
|---|---|
| 回顧記憶 | 依時間說出最近五筆紀錄 |
| 回顧聽到的話 | 只回顧麥克風轉錄 |
| 回顧看到的事 杯子 | 回顧含「杯子」的攝影機觀察 |
| 整理記憶 杯子 | 用在地模型把最近符合的紀錄整理成口述摘要 |

各指令都可加關鍵字。英文指令為 `recall memory`、`recall speech`、`recall observations` 和 `summarize memory`。摘要使用 Neris-A 的 Local 模型設定，模型無法使用時會直接朗讀原始紀錄。Wiki 回顧和摘要會把回答顯示在對話中，並依語音輸出設定朗讀。

| 主題頁指令 | 行為 |
|---|---|
| 建立主題頁 杯子 | 取最近五筆符合「杯子」的來源，由本機模型整理成 `pages/杯子.md` |
| 讀取主題頁 杯子 | 讀取並朗讀主題頁，也可讀手動放入 `pages/` 的 Markdown |
| 更新主題頁 杯子 | 用符合的來源重整 Neris-A 建立的頁面 |

主題頁包含內文和原始紀錄連結。模型離線時，Neris-A 會把來源摘錄寫成主題頁。英文指令是 `create wiki page`、`read wiki page` 和 `update wiki page`。


### Pi 知識庫

Neris-A 使用 Pi Coding Agent 的擴充套件 `@zosmaai/pi-llm-wiki`。啟用語音服務後，背景工作會把新增的語音與攝影機 Markdown 匯入專用的 `private/pi-wiki-vault/.llm-wiki/`，並保留原始檔案。

| 語音或文字指令 | 行為 |
|---|---|
| 同步知識庫 | 立即匯入新的 Markdown。 |
| 整理知識庫 | 用在地模型處理一筆待整理來源，建立可搜尋的頁面。 |
| 查詢知識庫 杯子 | 找出相關頁面，並朗讀摘錄。 |

#### 直接提問與查看來源

選擇在地模型後，直接用語音或文字問「達文西在《最後的晚餐》裡怎麼用透視？」即可自動搜尋 Pi Wiki。Neris-A 會讀取相關主題及其來源頁，用本機模型整理回答。

- 在 **Conversation** 點選回答下方的來源標題，即可開啟對應的本機 Markdown。
- 朗讀會念答案。來源連結留在對話中，重新開啟程式仍可看到。
- Wiki 資料不足以回答時，會沿用一般問答流程。Wiki 內文只交給在地模型。

#### 手動加入資料

手動加入資料時，把 UTF-8 Markdown 放在 Neris-A 主機的 `~/Neris-A/private/pi-wiki-vault/inbox/`，再說「同步知識庫」，或等下一次背景匯入。每個檔名只匯入一次。修訂後要保留為新來源時，請使用新檔名，例如 `咖啡筆記-v2.md`。匯入完成後可說「整理知識庫」建立或更新可查詢的頁面。

在 Neris-A 主機可從專用 Pi 設定開啟套件，使用 `/wiki-ingest` 和 `/wiki-query`：

```bash
cd ~/Neris-A/private/pi-wiki-vault
PI_CODING_AGENT_DIR="$PWD/console-agent" ~/.local/npm/bin/pi --approve --provider neris-a --model qwen/qwen3.5-9b
```

原始紀錄、套件安裝及知識庫資料都位於 Git 忽略的目錄。

## 原始碼目錄

| 目錄 | 用途 |
|---|---|
| `body/` | Qt 介面、播放切換、音樂 IPC、歌詞同步與下載 |
| `voice/` | 助理指令路由、語音辨識與合成介面、攝影機與手勢整合 |
| `asr/` | 選用的常駐語音辨識程序 |
| `tts-taigi/` | 選用的實驗性台語語音整合 |
| `generation/` | 可重複使用的 ComfyUI 任務提交、收集和影片處理程式 |
| `scripts/` | 安裝、就緒檢查及素材清冊 |
| `config/` | 通用設定範例和執行用素材的校驗碼 |
| `docs/` | 安裝、架構、儲存庫與隱私相關說明 |

可透過共用設定調整執行時的路徑。儲存庫建立時保留既有執行目錄，避免影響匯入和路徑。選用的語音依賴仍需另行準備。[設定說明](docs/CONFIGURATION.md) · [公開發布說明](docs/PUBLISHING.md)

## Git 未包含的內容

模型權重、私有角色素材、虛擬環境、第三方執行元件、下載的程式碼、人臉範本、API 金鑰、本機設定、地點資料、對話歷史、日誌、socket 和依電腦保存的個人筆記均留在 Git 之外。`.gitignore` 採用明確的允許清單。完整備份還需要保留私有執行資料。

隨附的機器人示範另有分享授權。請將私有素材和模型另行備份，並使用 `config/assets-manifest.json` 驗證。[隱私與發布檢查清單](docs/PRIVACY.md) · [機器人示範](demo/README.md)

## 測試

```bash
body/.venv/bin/python -B body/test_lyrics.py
body/.venv/bin/python -B body/test_lyrics_download.py
body/.venv/bin/python -B body/test_transition_flow.py
body/.venv/bin/python -B body/test_idle_sleep.py
body/.venv/bin/python -B body/test_layout.py
```

介面配置測試會模擬攝影機和歌詞程序。`test_lyrics_mpv.py` 使用暫存 socket 與靜音輸出。需要模型的語音和生成測試則需另外準備依賴與素材。

## 授權與發布

本專案的原創程式碼採用 [GNU GPL 第 3 版](LICENSE)（僅第 3 版，`GPL-3.0-only`）。第三方元件、私有圖片、生成素材、下載的歌詞及模型權重各自適用其原有授權或限制。安裝程式不會設定 Git 遠端或上傳檔案。[隨附機器人示範的分享授權](demo/README.md)
