# HomeAI-Body

An experimental foundation for embodied AI assistants, with future development focused on **laboratory assistants, production assistants, and bartenders**. The current working character is **Neris-A**; multi-character configuration is planned, not yet implemented.

Linux desktop avatar and voice-assistant integration: PySide6 animation states, local music, timed lyrics, shared-camera preview, gesture controls and optional Mandarin/English/Taigi services.

**Status:** basic single-machine prototype under active development. Complete laboratory, production, and bartending workflows are future goals; a portable one-command full voice distribution is not yet available. The safe installer currently bootstraps the **desktop component only**. Voice, camera, ASR/TTS and generation still need optional environments and external services; see [installation](docs/INSTALL.md).

## Project goals and development direction

The long-term goal is to develop assistants for three application areas:

- **Laboratory assistant:** support laboratory work and interactions with laboratory systems.
- **Production assistant:** support production workflows and interactions with production systems.
- **Bartender:** support bartending interactions and workflows.

This repository is the starting point for that work. Its current focus is the shared foundation: a desktop character, voice interaction, camera and gesture integration, and model selection. Application-specific workflows, tools, and hardware integrations will be developed in later stages. The project will continue to evolve through experimentation and implementation.

## Screenshots

Neris-A in the current desktop prototype. Click a screenshot to view it at full size.

| Idle | Dancing | Vulcan Salute |
|---|---|---|
| [![Neris-A idle with the conversation panel and model controls](docs/screenshots/idle.png)](docs/screenshots/idle.png) | [![Neris-A dancing with music playback and lyrics controls](docs/screenshots/dancing.png)](docs/screenshots/dancing.png) | [![Neris-A performing the Vulcan salute](docs/screenshots/vulcan-salute.png)](docs/screenshots/vulcan-salute.png) |

The character media shown here is separate from the bundled robot demo; full runtime avatar media is not included in Git.

## Quick start

```bash
# Inspect only: does not change environments or start hardware/services.
bash scripts/install.sh --check

# On a fresh checkout: create body/.venv and install desktop dependencies.
bash scripts/install.sh --body

# Install the bundled shareable robot placeholder (refuses existing media).
python3 -B scripts/demo_assets.py

# Verify demo or privately restored assets.
python3 -B scripts/assets_manifest.py

# Desktop only, once assets and system dependencies are ready.
bash body/start.sh
```

Do not use `system.py start` as the first fresh-install test: it also attempts voice/perception startup. The installer never installs packages into `~/aion-voice`, restarts services, enrolls faces, fetches large models or enables network lyrics by default. Existing environments require explicit `--body --upgrade`; existing settings are preserved.

Desktop launchers can optionally start a local LM Studio server and load the configured model; pre-existing shared servers are preserved. See [LLM service lifecycle](docs/LLM_SERVICE.md). This integration is opt-in and does not install LM Studio.

Model selection and dashboard behavior are documented in [model selection](docs/MODEL_SELECTION.md) and [LLM dashboard](docs/LLM_DASHBOARD.md). Saved playlists, replay and gesture commands are documented in [music commands](docs/MUSIC_COMMANDS.md).

## Neris-A LLM-Wiki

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

Neris-A 使用 Pi Coding Agent 的擴充套件 `@zosmaai/pi-llm-wiki`。啟用語音服務後，背景工作會把新增的語音與攝影機 Markdown 匯入專用的 `private/pi-wiki-vault/.llm-wiki/`，保留原始檔案。可用「同步知識庫」立即匯入、「整理知識庫」用本機模型處理一筆待整理來源，或「查詢知識庫 杯子」朗讀符合的頁面摘錄。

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


## Source layout

| Directory | Purpose |
|---|---|
| `body/` | Qt UI, playback transitions, music IPC, lyric synchronization/download |
| `voice/` | Assistant routing, ASR/TTS adapters, camera/gesture integration |
| `asr/` | Optional persistent recognition worker |
| `tts-taigi/` | Optional experimental Taigi speech integration |
| `generation/` | Reusable ComfyUI submission, collection and video processing scripts |
| `scripts/` | Safe bootstrap, readiness checks and asset inventory |
| `config/` | Non-personal examples and runtime asset checksums |
| `docs/` | Installation, architecture and repository/privacy boundaries |

Runtime path overrides are documented in [configuration](docs/CONFIGURATION.md). Publication decisions and checks are listed in [publishing](docs/PUBLISHING.md).

No running directory was moved during repository setup. This avoids breaking current imports and paths. A shared path configuration is available; optional voice dependencies still need an independently prepared environment.

## What Git does not include

Model weights, private avatar media, virtualenvs, third-party runtime checkouts, downloaded code, face templates, API keys, local settings, location, conversation history, logs, sockets and machine-specific personal notes. `.gitignore` is an explicit allowlist, not just a list of known secret filenames. A Git clone alone is **not** a backup of the entire working assistant.

See [privacy/release checklist](docs/PRIVACY.md). The [robot demo](demo/README.md) is included with separate sharing permission. Keep the private media/model backup separate and verify it against `config/assets-manifest.json`.

## Testing

```bash
body/.venv/bin/python -B body/test_lyrics.py
body/.venv/bin/python -B body/test_lyrics_download.py
body/.venv/bin/python -B body/test_transition_flow.py
body/.venv/bin/python -B body/test_idle_sleep.py
body/.venv/bin/python -B body/test_layout.py
```

The geometry tests mock camera and lyric-worker startup; they do not capture real camera frames. `test_lyrics_mpv.py` uses a temporary socket and null audio, not production playback. Model-backed voice and generation tests need their separate dependencies and assets.

## Rights and publication

First-party source code is licensed under [GNU GPL version 3 only](LICENSE) (`GPL-3.0-only`). The [bundled robot demo](demo/README.md) has separate sharing permission. Third-party components, private artwork, generated assets, downloaded lyrics and model weights retain their own licenses and restrictions; they are not relicensed by this repository. The installer does not configure a Git remote or upload files.
