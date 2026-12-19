# Changelog

> Newest entries on top.

## Current Firmware Versions

| Board | Stack | Working Source | Checked-in Builds (newest first) | Published Site Download |
|---|---|---|---|---|
| **Keychron V1 Max** (ANSI Encoder) | QMK + Vial (`vial8`) | `v0.13` (`VIAL8_VERSION` in `keymap.c`) | `v0.13`, `v0.12`, `v0.11`, `v0.10`, `v0.9`, `v0.8`, `vial8.bin` | `v0.7` (pinned in `scripts/build-play.py`) |
| **Keychron B1 Pro** | ZMK | `v0.27` (`keymaps/zmk/b1pro/VERSION`) | `v0.27-candidate`, `v0.26.0`, `v0.25.8-candidate` | `v0.24` (`v0.24-sync-layers.uf2`) |

## Unreleased

- Remove 18 unreferenced files from `assets/` (retaining `assets/v1_max_ansi_encoder.json`).
- Remove unused source/backup files in `docs/assets/b1pro/` (`B1Pro.af`, `Keychron_B1_Pro_ANSI-org.svg`, `mission-control-85507.svg`, `position_ref.txt`) and unused font folders (`docs/play/archivo/`, `docs/play/source-sans/`).

## 2026-12-18 — V1 Max v0.13 & B1 Pro v0.27 Candidates (`3d7fe73`)

- **Keychron V1 Max (`vial8`):** Progressed working firmware through `v0.10`–`v0.13` (`VIAL8_VERSION "0.13"` in `firmware/qmk/v1_max_ansi_encoder/vial8/keymap.c`) with compiled `.bin` builds checked in.
- **Keychron B1 Pro (`ZMK`):** Bumped `keymaps/zmk/b1pro/VERSION` to `0.27` and added `v0.27-candidate.keymap`, `.uf2`, and `.sha256`.
- **B1 Pro build tooling:** Added `gen-keymap.py`, `keymap-template.dtsi`, and `docker-build.sh`; updated `0003-shared-layers.patch`, `b1_layers.h`, `test-shared.py`, and `scripts/ci/build-b1pro.sh`.
- **Site & preview:** Refined interactive site explanations (`docs/play/app.js`, `keymaps.json`, `style.css`, `scripts/keymap-guide.json`) and regenerated the offline `design/preview.html` snapshot.

## 2026-12-17 — Keymap Previews & Firmware Docs (`8a4d10b`)

- Refresh the interactive V1 Max preview from the v0.11 working firmware, including the combined Function/Numpad layer (v0.10 merged Fn and Num), navigation mouse controls, and Fn/Caps+V firmware information. Published downloads remain pinned to previously checked builds.
- Document the B1 Pro v0.26.0 candidate accurately: Function includes keypad bindings, while a separate Numpad layer remains in the checked-in source.
- Update the site inspector with layer activation, key actions and battery explanations; remove its redundant demo controls and the experimental hardware inspector link. Add a Vial Web link.
- Apply explicit light and dark themes and scale the V1 Max illustration to the B1 Pro height.
- Expand the README with layer, feature, version, preview and release information; update `scripts/v1max-hid-check.py`.

## 2026-12-16 — B1 Pro macOS Support & Flash Guide Generator (`84f0b57`)

- Added macOS-specific key overrides (`keychron,mac-overrides.yaml`) and `test-shared.py` to validate shared layer functionality against the compiled device tree.
- Added `scripts/build-flash-guides.py` to generate HTML firmware flashing guides (`docs/flash/*.html`) from Markdown via Pandoc.
- Enhanced `scripts/build-play.py` and `scripts/keymap-guide.json` for macOS/Windows shared bindings and Bluetooth profile descriptions.

## 2026-12-15 — V1 Max v0.8, B1 Pro v0.25.8 & CI Release Pipeline (`de85d43`, `063bcfd`)

- **Keychron V1 Max:** Added `vial8` v0.8 firmware with improved Alt-code and repeat handling; added stock-QMK overlay (`qmk-overlay/`), `scripts/build-firmware.ps1`, `scripts/gen-v1max-site.py`, and `scripts/kbdraw-v1max.py`.
- **Keychron B1 Pro:** Added `keymaps/zmk/b1pro/VERSION` (`0.25.8`).
- **CI / Release automation:** Added `scripts/ci/` (`version.sh`, `build-v1max.sh`, `build-b1pro.sh`, `package.sh`, `release-forgejo.sh`) for automated firmware builds, SHA-256 checksums, release notes, and Forgejo/GitHub Releases.

## 2026-12-12 – 2026-12-14 — Initial QMK/Vial V1 Max & Interactive Site (`dee262d`, `4b354f2`)

- Added initial QMK/Vial (`vial8`) support for the Keychron V1 Max ANSI Encoder.
- Launched the unified interactive keymap site in `docs/` (`index.html`, `play/`) alongside the offline `design/preview.html` snapshot.

## 0.91 (from 0.9)

- AGENTS.md rebuilt: Backlog.md block directly under the title, one ordered Session start list, no duplicate headings or numbering gaps. Reason: v0.9 had a duplicated heading, a gap (6 to 9) and leaked project rules (Go engine, schema, test IDs, locked decisions).
- Removed dead references: `task onboard` now exists; `.ai/PRD.md`, `.ai/SPECS.md`, `.ai/LEARNINGS.md`, `.github/copilot-instructions.md`, `.claude/CLAUDE.md`, `.ai/shared/...`, `.ai/docs/protocol.md`, `tools/`. Reason: named files did not exist.
- One spelling per path: backlog dir `.ai/backlog`, instructions `.ai/docs/instructions/`. Reason: v0.9 mixed `.ai/.backlog`, `.backlog`, `.ai/backlog` and `.ai/shared/...`.
- Four `.ps1` scripts replaced by dependency-free Node `.mjs` (`lib`, `onboard`, `verify`, `proof`, `bootstrap`, `seed-backlog`). Reason: cross-platform, structured key=value or JSON output, non-zero exit on failure. Old files parked in `_to_delete/`.
- `verify.mjs`: collects all errors; checks required files, AGENTS.md backtick paths, task names named in docs, version stamps, backlog dir and safe config, retired paths, skills. Template mode warns on placeholders; `--require-bootstrap` errors. Reason: v0.9 stopped at the first missing path and required files that never existed (`sync-skills.ps1`, `.github/`, `.claude/`, `.gitignore` exceptions).
- `onboard.mjs`: tool list at the top (need = always | optional | area); only generic tools; `rtk gain` sandbox rule kept. Reason: replaces `precheck-tools.ps1`, which required pwsh and web tools.
- `proof.mjs` and `task proof`: save command, exit code and output to `proof/<Mx>/<utc>-<slug>.txt`. Reason: AGENTS.md demanded proof with no tool; `.txt` because `*.log` is ignored.
- Taskfile split: `Taskfile.yml` includes `Taskfile.project.yml` (flatten); template-only `bootstrap` and `verify:template` live in `Taskfile.template.yml`, which bootstrap does not copy, and its optional include is stripped from the project. Reason: template tasks leaked into projects.
- Dropped tasks: `status`, `rtk:init`, `backlog:init`, `backlog:seed`, `preflight`, `skills:sync`, `skills:check`, `verify-bootstrap`, `verify-template`. Reason: bootstrap calls init and seed itself; skills sync script does not exist (YAGNI, added with the first skill); `status` duplicated `backlog task list`.
- `next` lists In Progress, then To Do. Reason: v0.9 `next` was a plain list.
- Seed tasks: PRD/SPECS wording removed; values are validated for safe shell quoting (no quotes, backticks, `$`, `%`, newlines, leading dash); DoD baseline kept plus two example items; commit gate uses `task verify`.
- `.gitignore`: duplicate lines removed; `proof/.gitkeep` added next to `.ai/docs/specs/.gitkeep`; dropped the exception requirement that the file never contained.
- `backlog.config.yml` and bootstrap: `auto_open_browser: false`, `remote_operations: false`, `auto_commit: false`; verify enforces them.
- INTENTS.md: non-goal examples from an unrelated project replaced by neutral `{{placeholders}}`.
- New AGENTS.md rules: finished tasks Done and archived, never deleted; `task proof`; helper scripts are Node and registered in `Taskfile.project.yml`; `task verify` after instruction changes; no sub-agents unless told; `pwsh.exe`, not `powershell.exe`.
- Skill `SKILL.md` budget is 100 lines everywhere (was 100, 400 and 500). Duplicate Example section removed from skill-authoring.md.
- `protocol.md`, `architecture.md` removed (TODO stubs, nothing referenced them); `agent-role-binding.md` removed (pointed at `.agents/roles/` outside this repo and used drive letters); `README-template.md` removed (byte copy of README.md; the marker line is the only check). All parked in `_to_delete/`.
- `Scaffold Version: 0.91` stamped in AGENTS.md (source), project-context.md and skill-authoring.md; verify compares every stamp to AGENTS.md.
- Bootstrap now replaces `{{Project Name}}` in AGENTS.md and removes `scripts/bootstrap.mjs` and `scripts/seed-backlog.mjs` from the new project.
- `.gitattributes`: `*.mjs` LF.
