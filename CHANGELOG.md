# Changelog

> Newest entries on top.

## Current Firmware Versions

| Board | Stack | Working Source | Checked-in Builds (newest first) | Published Site Download |
|---|---|---|---|---|
| **Keychron V1 Max** (ANSI Encoder) | QMK + Vial (`vial8`) | `v0.1_b7` (`VIAL8_VERSION` in `keymap.c`) | `v0.1_b7`, not yet tested | `v0.7`, old numbering |
| **Keychron B1 Pro** | ZMK | `v0.1_b4` (`keymaps/zmk/b1pro/VERSION`) | `v0.1_b4-candidate`, not yet tested | `v0.24`, old numbering |

## Unreleased

- Site accuracy pass: corrects V1 Max Mac-mode modifiers, shortcuts and rounded-corner keys; bracket descriptions; the B1 Pro Num Lock requirement and Fn+V; adds missing feature cards, download-versus-preview caveats and older-firmware notes on the classic and inspector pages.
- V1 Max v0.1_b7: the green Caps light also works with the backlight off.
- V1 Max v0.1_b6: the Caps key LED is green while Caps Lock or Caps Word is on. It reloads the default keymap on first boot.
- V1 Max v0.1_b5: hold Fn+Esc for 3 seconds to swap media and function keys on the F-row, with LED signals. The choice survives new builds; a factory reset clears it.
- Both boards v0.1_b4: F/W Info (Fn+V) puts a blank line after the serial number and after the settings line.
- V1 Max v0.1_b3: on Symbols, J K L ; now match A S D F (tap opens, Shift+tap closes, double-tap types the pair, hold is the modifier). The Symbols double-tap window is 275 ms. The site marks Other keys that type nothing in Mac mode.
- B1 Pro v0.1_b3 and V1 Max v0.1_b2: the Other layer drops the Unicode characters (⊞ ⌘ ✦ ≤ ≥ ≠) and types common characters without extra software: Q W E “ ” €, R T ® ™, Caps ’, G £, X C V B N ° © ± ÷ ×. Mac mode uses U.S. layout Option shortcuts (× is Windows only). The V1 Max reloads its default keymap on first boot.
- B1 Pro v0.1_b2: on Symbols, J K L ; now match A S D F (tap opens, Shift+tap closes, double-tap types the pair, hold is the modifier). The Symbols double-tap window is 275 ms.
- B1 Pro v0.1_b1: Fn+V now types the same details as the V1 Max (USB ID, serial number, settings, switch, connection, battery and uptime). Not yet tested on hardware.
- Versioning restarted at v0.1 for both boards. Test builds are `v0.1_b1`, `_b2`, …; see `VERSIONS.md`.
- B1 Pro v0.1_b1 aligns the shared Function bindings with the V1 Max. Fn+Del sends Insert and Fn+X sends Win or Command + Shift + X. The candidate keeps the B1 Pro’s Fn tap toggle, screenshot, media, and lock controls. The viewer shows a single Function/Numpad layer for this candidate.
- B1 Pro v0.1_b1 aligns Symbols with the V1 Max using a 200 ms double-tap window. Quote and M use Base; comma types angle brackets on a single tap; period and the home-row bracket keys insert pairs. Esc still exits the B1 Pro’s toggled Symbols layer.

- V1 Max v0.1_b1: Fn+Del sends Insert; the key right of Space is `KC_RALT` (AltGr) instead of MEH; Fn+PrtSc sends Pause (`KC_PAUS`) and Fn+Ins sends Scroll Lock (`KC_SCRL`); Fn layer `\` key is `KC_NUBS`; the Fn+GUI+Alt Alt/GUI swap is removed (use the rear Win/Mac switch).
- Site inspector: physical arrow keys use the same directional icons as the keyboard. The Symbols-layer Space key says Caps Word and lists keys that end capitalization.
- V1 Max Symbols: quote and M inherit Base, and comma types `<` on tap or `>` with Shift. The viewer marks bracket double-taps with a 2× badge and shows hold icons on both Z and slash in Other.
- The Symbols viewer insets the double-tap badges and shows `>` on the period key. The inspector lists the period key’s tap, Shift-tap, and double-tap outputs.
- The V1 Max Other inspector explains each character and its shifted variant, with usage examples, Unicode and legacy encoding values, and the firmware’s Windows Alt-numpad sequence where applicable.
- Site: key descriptions cite QMK keycodes (`KC_LEFT`, `KC_LCTL`, `MS_UP`, and so on); modifier keys read "Hold to use the Left Control (`KC_LCTL`) modifier"; new icons for the F17 microphone, mouse buttons, mouse move and scroll; Num Layer label is keypress + padlock icons; F/W Flash, Prev Tab/Next Tab and End labels fixed; Mac ⌘⇧X label matches Windows.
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
