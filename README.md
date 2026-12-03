<p align="center"><img src="docs/branding/banner.svg" alt="HomeAI-Body — embodied AI foundation" width="100%"></p>

<p align="center"><strong>Giving local intelligence a voice, a vision, and a body.</strong></p>

<p align="center"><a href="README-ZH-TW.md">繁體中文</a> · <a href="docs/INSTALL.md">Installation</a> · <a href="docs/PRIVACY.md">Privacy &amp; safety</a> · <a href="docs/branding/logo.svg">Project logo</a></p>

<p align="center"><img alt="Development: experimental" src="https://img.shields.io/badge/status-experimental-c69c61"> <img alt="Platform: Linux" src="https://img.shields.io/badge/platform-Linux-163951"> <img alt="License: GPLv3 only" src="https://img.shields.io/badge/license-GPL--3.0--only-477f83"></p>

---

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

## Neris-A LLM Wiki

While the voice service is running, Neris-A saves microphone transcripts and camera observations as Markdown. Each record includes its source, timestamp, and original text. Set `HOMEAI_WIKI_DIR` to override the default location.

```text
memory/llm-wiki/
├── README.md          Index
├── heard/YYYY-MM-DD/  Speech transcripts
├── seen/YYYY-MM-DD/   Camera observations
└── pages/             Topic pages
```

| Voice or text command | What it does |
|---|---|
| `recall memory` | Read the five most recent matching records in chronological order. |
| `recall speech` | Read only microphone transcripts. |
| `recall observations cup` | Read camera observations that mention a cup. |
| `summarize memory cup` | Use the local model to summarize recent matching records. |
| `create wiki page cup` | Use up to five matching records to create `pages/cup.md` with source links. |
| `read wiki page cup` | Read a topic page, including Markdown files you placed in `pages/`. |
| `update wiki page cup` | Refresh a topic page previously created by Neris-A. |

Add a keyword to any recall or summary command. If the local model is unavailable, Neris-A can read matching records and build topic pages from source excerpts.

### Pi knowledge base

Neris-A uses the `@zosmaai/pi-llm-wiki` extension for Pi Coding Agent. A background worker imports new speech and camera Markdown into `private/pi-wiki-vault/.llm-wiki/` while preserving the original files.

| Voice or text command | What it does |
|---|---|
| `sync wiki` | Import new Markdown immediately. |
| `ingest wiki` | Use the local model to process one pending source into searchable wiki pages. |
| `search wiki cup` | Find matching pages and read excerpts. |

#### Ask a question and open its sources

With a local model selected, ask a question directly by voice or text, such as “How did Leonardo use perspective in The Last Supper?” Neris-A searches the Wiki, reads relevant topics and their source pages, and uses the local model to answer.

- Click a source title below the answer in **Conversation** to open its local Markdown file.
- Neris-A reads the answer aloud when voice output is enabled. Source links stay in the conversation history.
- When the Wiki lacks enough information, Neris-A follows the normal answer flow. Wiki text is passed only to the local model.

#### Add documents manually

Place UTF-8 Markdown files in `~/Neris-A/private/pi-wiki-vault/inbox/` on the Neris-A host. Say `sync wiki` or wait for the next background import. Each filename is imported once. To import a revision as a separate source, give it a new filename such as `coffee-notes-v2.md`. Then say `ingest wiki` to generate or update searchable pages.

You can also run `/wiki-ingest` and `/wiki-query` from the dedicated Pi profile configured on the Neris-A host.

```bash
cd ~/Neris-A/private/pi-wiki-vault
PI_CODING_AGENT_DIR="$PWD/console-agent" ~/.local/npm/bin/pi --approve --provider neris-a --model qwen/qwen3.5-9b
```

Git ignores the original records, the extension installation, and knowledge-base data.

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
