# Firmware versions

## Rules

- `v0.N_bM` is test build M towards release v0.N. `v0.N` is a public release.
- The number goes up only when a firmware is built. Edit the source as often as needed under the same label.
- After `_bM` has a build file, the next change is `_b(M+1)`. Never overwrite a build file.
- A release drops the suffix and needs unanimous approval. The next test build is `v0.(N+1)_b1`.
- Automatic releases skip any version containing `_b`.

## Where things are

| Board | Version number | Keymap | Builds |
|---|---|---|---|
| Keychron B1 Pro | `firmware/zmk/b1_pro/VERSION` | `firmware/zmk/b1_pro/B1PRO/QC-IN_PROGRESS/v<version>-candidate.keymap` | same folder, `.uf2` and `.sha256` |
| Keychron V1 Max | `VIAL8_VERSION` in `firmware/qmk/v1_max_ansi_encoder/vial8/keymap.c` | that `keymap.c` | same folder, `.bin` |

## Builds since the restart

| Board | Version | Built | SHA-256 | Tested |
|---|---|---|---|---|
| V1 Max | v0.14 | 2026-12-28 | `293eae0ed4aa680ab116696a693de255cd25f700e277a9be1ab45db7a11a9db6` | yes, quote double-tap, 2026-12-29 (flashed the CI release build, `07a0e669…`) |
| B1 Pro | v0.28 | 2026-12-28 | `a42fc1d183bcab04cec2e7b03426df5e5f53fc7c692589c4a9555adee5cbc068` | yes, quote double-tap, 2026-12-29 (flashed the release build, same hash) |
| V1 Max | v0.1_b8 | 2026-12-28 | `b044b45a7fe4f9a18a3dba1eec340e41e3c7e509eee20d84aab70567fd552126` | no |
| B1 Pro | v0.1_b5 | 2026-12-28 | `02d62b27aeaa6c959f3d98348fcaf276fc8b3c9436158b721d69970e1183a3d9` | no |
| V1 Max | v0.1_b7 | 2026-12-26 | `439cecd2436c94baf71e70991e30ffe73b90785dfedab30ea1c8efbc7d6bc5f6` | no |
| V1 Max | v0.1_b6 | 2026-12-26 | `818a6bf6c43c0342c2136f65dd0ffeae4cc4cfca91d52d81018bd4005d0e0f36` | no |
| V1 Max | v0.1_b5 | 2026-12-24 | `eac78832314f92c80ed1d914d24373f0715e0fb75b73aa709b69cfbf0ffce407` | no |
| V1 Max | v0.1_b4 | 2026-12-24 | `d19d5cca3b338c551a43b4bca1ca787c8f5742b052b9582a88aae5b082802b4d` | no |
| B1 Pro | v0.1_b4 | 2026-12-24 | `a73221c3635c8a11374b9581f6c6fa66194eaaeca24f0770c28b0f8b54b691ad` | no |
| V1 Max | v0.1_b3 | 2026-12-24 | `935249d0606782f2223b38bda9c0cfdb7ca54520139e3a4738f17b94a5ac57e3` | no |
| B1 Pro | v0.1_b3 | 2026-12-24 | `531e08144ac41b200e57fc4d1d5664736c698468b42762ac7106ed1e0f68b029` | no |
| V1 Max | v0.1_b2 | 2026-12-24 | `7f28b4e2571991210a923534bacd2bb9b0887798b2fa0573f06c94dc4e65f034` | no |
| B1 Pro | v0.1_b2 | 2026-12-24 | `584a1b00cdf1f82963dc58622423f7a6218ad12c7e76e1d720c73c60f8d20903` | no |
| B1 Pro | v0.1_b1 | 2026-12-24 | `679bdb400a9caef66b39e4d2a37b4d9b1e9bca79bd2879f4f36129f13fd5a9c1` | partly: flash, Fn+V (USB), Fn layer, Symbols passed; changes requested |
| V1 Max | v0.1_b1 | 2026-12-24 | `53fc2bc882f1cc5d60b1a493770f002988e85c81e357703a0d5671051f5b3ce5` | no |

## Old numbering

**v0.1 series (2026-12-24 to 2026-12-28):** versioning briefly restarted at v0.1. The test builds `v0.1_b1` to `v0.1_b8` (V1 Max) and `v0.1_b1` to `v0.1_b5` (B1 Pro) are in the table above. The builds before the current versions are in `archive/` (see `archive/README.md`). On 2026-12-28 numbering continued from the published releases, V1 Max v0.13 and B1 Pro v0.27, as **V1 Max v0.14** and **B1 Pro v0.28**. Each contains everything from the v0.1 builds. Those files keep their names.

**Before 2026-12-24:** no release was formally announced. These files keep their old names.

- **B1 Pro:** last build `v0.27-candidate`; the site still downloads `v0.24`. The `v0.25.1`, `v0.25.6` and `v0.25.7` `.uf2` files are the same binary.
- **B1 Pro, never built:** drafts `v0.28` to `v0.30`. They are older work; the number v0.28 now belongs to the build in the table above.
- **V1 Max:** last build before the restart was `v0.13`. The earlier drafts `v0.14` and `v0.15` were never built; v0.14 is now the build in the table above.
