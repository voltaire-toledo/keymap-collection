# Build and flash the `vial8` firmware for the Keychron V1 Max (step by step)

**Audience:** a new engineer doing this by hand for the first time.
**Result:** you build the `vial8` firmware from source, flash it to a Keychron V1 Max (ANSI, with knob), and prove it works.
**Time:** about 60–90 minutes the first time (most of it downloads and copying), about 5 minutes after that.

Do every step in order. Copy commands exactly. Each step says what you should see. If you see something else, stop and go to [Troubleshooting](#troubleshooting).

> **Validated 2026-12-13 on a clean setup:** a fresh clone of the source (path 3B), a fresh Python environment and a fresh QMK config, following sections 3B to 5 word for word. Result: build with no errors or warnings, size `122232` (v0.6), 14 bytes different from the reference (version stamp only). The check script in 7.2 was tested on the keyboard from a fresh Python environment (all checks passed). Sections 6 and 7 are the same procedure used for every flash of this keyboard so far.

---

## 0. Before you start

### 0.1 What you need

| Item | Notes |
|---|---|
| Windows 11 PC | You need local admin only for step 1.2 (installing WSL), if WSL isn't installed yet. |
| Keychron V1 Max, ANSI, with knob | The USB ID must be `3434:0913` (checked in step 7.1). Other Keychron boards need different firmware. **Never flash this file to a different keyboard.** |
| USB-C data cable | It must carry data, not just charge. Plug **straight into the PC**, not a hub, dock or monitor. |
| This repository | Checked out on Windows. Below it is called `<REPO>`, e.g. `D:\QODE\keymap-collection.vth-mix`. |
| About 5 GB free disk | Source tree on Windows plus its copy in Ubuntu. |

### 0.2 Conventions in this guide

- **`PS>`** means type it into **Windows PowerShell** (Start → "PowerShell").
- **`$`** means type it into the **Ubuntu (WSL) terminal** (Start → "Ubuntu 24.04").
- Don't type the `PS>` or `$` itself.
- `<REPO>` is your checkout path. In Ubuntu the same folder is under `/mnt/<drive letter>/`. For example, `D:\QODE\keymap-collection.vth-mix` becomes `/mnt/d/QODE/keymap-collection.vth-mix`.
- The firmware source folder in this repo is `<REPO>\firmware\qmk\v1_max_ansi_encoder\vial8\`. Below it is called **the vial8 folder**.

### 0.3 Files in the vial8 folder that you will use

| File | What it is | Where it goes (inside the QMK tree, `~/src/vial-qmk/`) |
|---|---|---|
| `keymap.c` | Layers, knob, tap dances, lighting code, default lighting | `keyboards/keychron/v1_max/ansi_encoder/keymaps/vial8/keymap.c` |
| `config.h` | 8 layers, Vial IDs, extra reactive effects, default lighting values | `keyboards/keychron/v1_max/ansi_encoder/keymaps/vial8/config.h` |
| `rules.mk` | Turns on Vial, VIA, knob map, VialRGB, Caps Word | `keyboards/keychron/v1_max/ansi_encoder/keymaps/vial8/rules.mk` |
| `vial.json` | Layout description for the Vial app | `keyboards/keychron/v1_max/ansi_encoder/keymaps/vial8/vial.json` |
| `userspace/post_config.h` | Removes unused lighting effects | `users/vial8/post_config.h` |
| `keychron_v1_max_ansi_encoder_vial8.bin` | Reference build to compare against | (not copied; used in step 5.2) |

**You don't edit any of these files in this procedure.** You only copy them. Section 9 explains how to make a change later.

---

## 1. One-time setup: WSL (Ubuntu)

The firmware is built in Linux. On Windows that means WSL.

### 1.1 Check whether WSL Ubuntu 24.04 is installed

```
PS> wsl -l -v
```

- If you see a line with `Ubuntu-24.04` and `VERSION` `2`, go to 1.3.
- Otherwise, do 1.2.

### 1.2 Install WSL Ubuntu 24.04 (only if 1.1 didn't show it)

```
PS> wsl --install -d Ubuntu-24.04
```

Restart Windows if asked. When Ubuntu opens the first time, it asks for a **new Linux user name and password**. Choose them and keep them somewhere safe. This password is only for `sudo` inside Ubuntu. It isn't your Windows password, and you must never paste it into any AI tool or chat.

### 1.3 Open Ubuntu and update it

Open **Ubuntu 24.04** from the Start menu, then:

```
$ sudo apt-get update
$ sudo apt-get upgrade -y
```

Expect: it ends without lines starting with `E:`.

> If `apt-get update` fails with certificate or connection errors, ask your lead. Some networks need a proxy or certificate set up in Ubuntu first.

### 1.4 Install the build tools

```
$ sudo apt-get install -y git make python3-pip python3-venv \
    gcc-arm-none-eabi binutils-arm-none-eabi libnewlib-arm-none-eabi
```

Check:

```
$ arm-none-eabi-gcc --version | head -1
$ python3 --version
```

Expect `arm-none-eabi-gcc (15:13.2.rel1-2) 13.2.1 20231009` and `Python 3.12.x`. With a different compiler version, step 5.3 will probably show a different size. Ask your lead in that case.

---

## 2. One-time setup: Windows tools

### 2.1 Install Scoop (if you don't have it)

```
PS> scoop --version
```

If that says "not recognized", install Scoop (per user, no admin needed):

```
PS> Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
PS> irm get.scoop.sh | iex
```

### 2.2 Install dfu-util (the flashing tool), Python and Git

```
PS> scoop install dfu-util python git
PS> dfu-util --version
```

Expect the first line: `dfu-util 0.11`.

> We flash from **Windows**, not Ubuntu. WSL can't see USB devices without extra setup.

---

## 3. One-time setup: get the QMK (Vial) source

The source is a community fork of Vial that supports the V1 Max's wireless parts:

| Item | Value |
|---|---|
| Repository | `https://github.com/Tymon3310/vial-qmk.git` |
| Branch | `vial-updated-keychron` |
| Exact commit to use | `ab64ffa3b40b7eaf75b6b5eb756f200b5e42ea68` |

**Choose path A or B.** First test whether Ubuntu can reach GitHub and PyPI:

```
$ curl -sS -o /dev/null -w "%{http_code}\n" https://github.com
$ curl -sS -o /dev/null -w "%{http_code}\n" https://pypi.org/simple/qmk/
```

- Both print `200`: use **path A**.
- Either prints `000` or a certificate error: use **path B**. On the Storied network this is expected. **Don't** turn off certificate checking (no `git config http.sslVerify false`, no `pip --trusted-host`). Path B downloads on Windows instead, where certificates work.

### 3A. Path A: download directly in Ubuntu

```
$ mkdir -p ~/src && cd ~/src
$ git clone -b vial-updated-keychron https://github.com/Tymon3310/vial-qmk.git
$ cd ~/src/vial-qmk
$ git checkout ab64ffa3b40b7eaf75b6b5eb756f200b5e42ea68
$ git submodule update --init --recursive --depth 1
$ python3 -m venv ~/.venv-qmk
$ ~/.venv-qmk/bin/pip install qmk -r requirements.txt
```

Expect: `Successfully installed ...` at the end. Then go to 3.3.

### 3B. Path B: download on Windows, copy into Ubuntu

**3B.1** In PowerShell, clone into a fresh folder. This takes 5–15 minutes and about 1.5 GB.

```
PS> New-Item -ItemType Directory -Force C:\work | Out-Null
PS> Set-Location C:\work
PS> git -c core.autocrlf=false clone -b vial-updated-keychron --single-branch https://github.com/Tymon3310/vial-qmk.git vial-qmk
PS> Set-Location C:\work\vial-qmk
PS> git -c core.autocrlf=false checkout ab64ffa3b40b7eaf75b6b5eb756f200b5e42ea68
PS> git -c core.autocrlf=false submodule update --init --recursive --depth 1
PS> git submodule status
```

`core.autocrlf=false` matters. Without it, Git on Windows changes line endings and the Linux build fails.

`git submodule status` must show these commits (the text in brackets at the end may differ):

```
 41e112ce20d85dd8be9362777fbf107586d1cbd2 lib/chibios
 58047eb6b31eedc320b20720fea4b8273a7dd71e lib/chibios-contrib
 e2239ee6043f73722e7aa812a459f54a28552929 lib/googletest
 549b97320d515bfca2f95c145a67bd13be968faa lib/lufa
 e19410f8f8a256609da72cff549598e0df6fa4cf lib/lvgl
 d0c5cac430cc955b65efa0e899748853d9a80928 lib/pico-sdk
 c2e3b4e10d281e7f0f694d3ecbd9f320977288cc lib/printf
 819dbc1e5d5926b17e27e00ca6d3d2988adae04e lib/vusb
```

A line starting with `-` means that submodule didn't download. Run the `submodule update` line again.

**3B.2** Still in PowerShell, download the Python packages Ubuntu needs (Linux builds, for Python 3.12):

```
PS> Set-Location C:\work
PS> python -m pip download -d wheels -r vial-qmk\requirements.txt qmk --only-binary=:all: --platform manylinux2014_x86_64 --platform manylinux_2_28_x86_64 --platform any --python-version 3.12
PS> (Get-ChildItem C:\work\wheels).Count
```

Expect: `Successfully downloaded ...`, and the count is about 20–40 (validation run: 24).

**3B.3** In Ubuntu, copy both folders into the Linux file system. Don't build from `/mnt/c`, which is very slow. **This copy takes 10–20 minutes. Let it finish.**

```
$ mkdir -p ~/src
$ cp -r /mnt/c/work/vial-qmk ~/src/vial-qmk
$ cp -r /mnt/c/work/wheels ~/src/wheels
$ python3 -m venv ~/.venv-qmk
$ ~/.venv-qmk/bin/pip install --no-index --find-links ~/src/wheels qmk -r ~/src/vial-qmk/requirements.txt
```

Expect: `Successfully installed ...` and no `ERROR:` lines.

**3B.4** Give the copied scripts back their "executable" permission (Windows doesn't keep it):

```
$ cd ~/src/vial-qmk
$ git config core.fileMode false
$ find . -name "*.sh" -exec chmod +x {} +
$ chmod +x util/* 2>/dev/null || true
```

Expect: no output.

### 3.3 Check the source

```
$ cd ~/src/vial-qmk
$ git rev-parse HEAD
```

Expect exactly: `ab64ffa3b40b7eaf75b6b5eb756f200b5e42ea68`

```
$ ls keyboards/keychron/v1_max/ansi_encoder/keymaps/
```

Expect: `default  keychron  vial` (a `vial8` folder also appears after step 4). If `vial` is missing, you're on the wrong branch or commit.

### 3.4 Tell QMK where the source is

```
$ source ~/.venv-qmk/bin/activate
$ qmk config user.qmk_home=$HOME/src/vial-qmk
```

Expect:

```
user.qmk_home: None -> /home/<you>/src/vial-qmk
Ψ Wrote configuration to /home/<you>/.config/qmk/qmk.ini
```

> **Every new Ubuntu terminal:** run `source ~/.venv-qmk/bin/activate` before building. The prompt then starts with `(.venv-qmk)`.

---

## 4. Put the vial8 files into the QMK tree

Do this **every time** you build, so the tree has the latest files from the repo.

In Ubuntu, set a variable for the vial8 folder. **Change the path to match your `<REPO>`**:

```
$ V8=/mnt/d/QODE/keymap-collection.vth-mix/firmware/qmk/v1_max_ansi_encoder/vial8
$ ls $V8
```

Expect these names, among others: `config.h  keychron_v1_max_ansi_encoder_vial8.bin  keymap.c  rules.mk  userspace  vial.json`

Now copy them:

```
$ cd ~/src/vial-qmk
$ mkdir -p keyboards/keychron/v1_max/ansi_encoder/keymaps/vial8 users/vial8
$ cp $V8/keymap.c $V8/config.h $V8/rules.mk $V8/vial.json keyboards/keychron/v1_max/ansi_encoder/keymaps/vial8/
$ cp $V8/userspace/post_config.h users/vial8/
$ sed -i 's/\r$//' keyboards/keychron/v1_max/ansi_encoder/keymaps/vial8/* users/vial8/post_config.h
```

The `sed` line strips Windows line endings, if there are any.

Check:

```
$ ls keyboards/keychron/v1_max/ansi_encoder/keymaps/vial8 users/vial8
```

Expect:

```
keyboards/keychron/v1_max/ansi_encoder/keymaps/vial8:
config.h  keymap.c  rules.mk  vial.json

users/vial8:
post_config.h
```

**Why `users/vial8`?** QMK reads the board's own settings *after* the keymap's `config.h`, so an `#undef` in `config.h` has no effect. QMK reads `users/<keymap name>/post_config.h` last, which makes it the only place where removing the board's lighting effects works. If you skip this file, the build still works, but the binary is about 7,800 bytes bigger and step 5.3 tells you to stop.

---

## 5. Build

### 5.1 Build the firmware

```
$ cd ~/src/vial-qmk
$ source ~/.venv-qmk/bin/activate
$ make -j8 keychron/v1_max/ansi_encoder:vial8
```

It takes 1–3 minutes. The **last line** must be:

```
Copying keychron_v1_max_ansi_encoder_vial8.bin to qmk_firmware folder                [OK]
```

- If any line says `[ERRORS]` or `error:`, **stop**. Don't flash. See Troubleshooting.
- This build normally has no `[WARNINGS]`. If you see any, report them before flashing.
- **Don't** pipe `make` into `head` or `less`. Cutting its output short kills the build halfway, and you're left with the old `.bin`.

### 5.2 Compare your build with the reference

Every build gets a **new timestamp and a random build ID** stamped into it, so your SHA-256 will never match the reference. Compare the size and the number of differing bytes instead:

```
$ stat -c %s keychron_v1_max_ansi_encoder_vial8.bin
$ stat -c %s $V8/keychron_v1_max_ansi_encoder_vial8.bin
$ cmp -l keychron_v1_max_ansi_encoder_vial8.bin $V8/keychron_v1_max_ansi_encoder_vial8.bin | wc -l
```

### 5.3 Decide

| What you see | Meaning | What to do |
|---|---|---|
| Both sizes are `122496` **and** the `cmp` count is **20 or less** | Same firmware; only the version stamp differs (validation run: 14) | Continue. |
| Sizes equal, but the count is in the hundreds or more | Different code: a wrong file was copied, or the vial8 folder has uncommitted edits | Run `git status` in `<REPO>`, redo step 4, then ask your lead. |
| Your size is about 7,800 bytes bigger (about `130000`) | You skipped `users/vial8/post_config.h` (step 4) | Redo step 4, then build again. |
| Any other size | Different compiler or source commit | Check 1.4 and 3.3, then ask your lead before flashing. |

Reference for the current version, **v0.7**: size `122496` bytes, SHA-256 `186fae2727b5b3c1a24f43e5514711ebbf29c005bd22c8654a8e6bbcec56ab02`. Check that the reference file in the repo is the right one:

```
$ sha256sum $V8/keychron_v1_max_ansi_encoder_vial8.bin
```

Expect exactly the SHA-256 above. If it differs, someone changed the reference without updating this guide, so ask your lead.

### 5.4 Copy the binary to Windows

```
$ mkdir -p /mnt/c/work/flash
$ cp keychron_v1_max_ansi_encoder_vial8.bin /mnt/c/work/flash/
$ ls -l /mnt/c/work/flash
```

Expect: `keychron_v1_max_ansi_encoder_vial8.bin` with size `122496`.

---

## 6. Flash (Windows)

> Flashing replaces the keyboard's firmware. It's safe: the STM32 bootloader lives in ROM and can't be erased, so a bad flash can always be fixed by flashing again. Still, only flash a `.bin` that passed step 5.3.

### 6.1 One time only: back up the stock firmware

If this keyboard has **never** been flashed by us, save its original firmware first. Do steps 6.2 and 6.3, then:

```
PS> Set-Location C:\work\flash
PS> dfu-util -d 0483:df11 -a 0 -s 0x08000000:262144 -U stock-backup.bin
```

Expect: `Upload done.` and a `stock-backup.bin` of exactly `262144` bytes. Keep it safe. The repo already has the backup for our board at `firmware\qmk\v1_max_ansi_encoder\stock-backup.bin`.

### 6.2 Put the keyboard into bootloader (DFU) mode

1. On the back of the keyboard, set the mode switch to **Cable** (not 2.4G, not BT).
2. Hold **Esc** at the top left and unplug the USB cable.
3. Keep **Esc** held as you reconnect the cable directly to the PC.
4. Wait a few seconds, then release **Esc**. Leave all the keycaps in place.

![Hold Esc while reconnecting USB](../../../../docs/flash/img/v1max-2-esc.svg)

The keyboard stays **dark** and doesn't type. That's correct.

### 6.3 Check that Windows sees the bootloader

```
PS> dfu-util -l
```

Expect four lines starting with `Found DFU: [0483:df11]`. One of them must contain `@Internal Flash  /0x08000000`.

- `No DFU capable USB device available`: redo 6.2. Common causes are the switch not on Cable, a charge-only cable, a hub, or not holding Esc while plugging in.
- `Cannot open DFU device` or `LIBUSB_ERROR_NOT_SUPPORTED`: see Troubleshooting → "DFU driver".

### 6.4 Flash

```
PS> Set-Location C:\work\flash
PS> dfu-util -d 0483:df11 -a 0 -s 0x08000000:leave -D keychron_v1_max_ansi_encoder_vial8.bin
```

Expect, at the end:

```
Erase           [=========================] 100%
Download        [=========================] 100%
File downloaded successfully
Submitting leave request...
Transitioning to dfuMANIFEST state
```

- `status(10) = Device's firmware is corrupt` near the **start** is normal for a board in the bootloader. Ignore it.
- `leave` restarts the keyboard. Its lights come back within about 3 seconds.
- Don't unplug during `Download`. If that happens, go back to 6.2 and flash again.


---

## 7. Verify

### 7.1 Windows sees the keyboard

```
PS> Get-PnpDevice -PresentOnly | Where-Object InstanceId -match 'VID_3434&PID_0913' | Select-Object Status,FriendlyName
```

Expect several rows with Status `OK`. If there are none, unplug it and plug it back in (still in Cable mode).

### 7.2 Run the automatic check script

One-time setup, from the repo root:

```
PS> Set-Location <REPO>
PS> python -m venv .venv-hid
PS> .venv-hid\Scripts\python -m pip install hidapi
```

Run:

```
PS> .venv-hid\Scripts\python scripts\v1max-hid-check.py
```

Expect 12 lines starting with `PASS` (11 on v0.7 and older), and this last line:

```
ALL CHECKS PASSED
```

The script only reads from the keyboard and never changes it. It checks the Vial protocol, the 8-layer count, and eight known keys across the layers.

> If anyone changed keys in Vial **after** an earlier flash, those keys can show `FAIL` even though the flash worked, because Vial's saved keymap survives flashing. See Troubleshooting → "Vial keeps the old layout".

### 7.3 Check in the Vial app

1. Open https://vial.rocks in **Chrome or Edge**, or use the Vial desktop app. Don't use VIA, which can't edit this firmware.
2. Click **Start Vial** and choose the Keychron V1 Max.
3. Expect: **8 layer tabs (0–7)** above the keyboard picture.
4. To edit keys, click **Unlock**, then hold **Esc + Enter** together until the bar fills.
5. Open the **Lighting** tab. The effect list should include the 12 reactive effects (Solid Reactive Simple, Solid Reactive, Wide, MultiWide, Cross, MultiCross, Nexus, MultiNexus, Splash, MultiSplash, Solid Splash, Solid MultiSplash). It should **not** include any "Cycle …", "Digital Rain" or "Jellybean Raindrops" effect.
6. Default lighting applies on the first boot of v0.6 or later or after a factory reset: effect **Solid Reactive Cross**, colour **teal** (hue 128), brightness **60%** (153 of 255), speed **75%** (191 of 255). The Lighting tab shows these values.

### 7.4 Hands-on checks

Set the back **Mac/Win switch to Win** for these, except the last two rows.

| Do this | Expect |
|---|---|
| Type `asdf` normally | `asdf` appears (home-row keys tap normally), and each key flashes a teal cross along its row and column |
| Hold **Fn** | Esc, Caps, B and the arrows white; 1 2 3 blue; Q W E R purple; J and Z red; nothing else lit (v0.8) |
| Hold **Fn** and tap ↑ ← ↓ → | PgUp, Home, PgDn, End |
| Hold **G** or **H** (Symbols layer) | J K L , . white; other symbol keys magenta |
| In a text editor, hold G and tap J; then hold G and tap J twice quickly | `(`; then `()` with the cursor between them |
| Hold **Space** (Nav layer) | I J K L green; U O H ; blue; N M yellow; , . red |
| Tap **Fn+Esc** | NoMods on: Esc glows red and home-row mods stop. Tap Fn+Esc again to turn it off. |
| Tap **Fn+Caps**, then tap **Esc** | Numpad locks on (keys light green), then Esc returns to Base (v0.8) |
| Hold **Fn + Win + Alt** for 3 s | The key that now sends Win glows amber and **Del blinks twice**. Do it again to swap back. |
| Turn the knob | Volume changes |
| Flip the switch to **Mac**, then use the Nav shortcuts: hold Space and tap X / C / V | Cmd+X / Cmd+C / Cmd+V (test in a Mac, or watch the key-test page at https://www.keyboardtester.com: it shows Meta/Win instead of Ctrl). The bottom-left mods become Ctrl, Opt, Cmd, and the GUI-sending key glows amber for 5 s. |
| Flip back to **Win** | Same shortcuts send Ctrl again; mods return to Ctrl, Win, Alt. |

If everything passes, you're done. Tell your lead which version you flashed (v0.7) and paste the output of 7.2.

---

## 8. Roll back

Flash an earlier binary the same way (steps 6.2–6.4), with a different file after `-D`.

- **An earlier vial8 version:** in `<REPO>`, run `git log --oneline -- firmware/qmk/v1_max_ansi_encoder/vial8/keychron_v1_max_ansi_encoder_vial8.bin` to find the commit, then `git show <commit>:firmware/qmk/v1_max_ansi_encoder/vial8/keychron_v1_max_ansi_encoder_vial8.bin > C:\work\flash\old.bin`, and flash `old.bin`.
- **Keychron's stock firmware:** flash `<REPO>\firmware\qmk\v1_max_ansi_encoder\stock-backup.bin` (SHA-256 `b5368f69cdabee0a5d0688033a573bd4a06824e249a8224d6119140497f91b61`).

---

## 9. Making a change later (for reference)

1. Edit the file in the **vial8 folder of the repo**, not in `~/src/vial-qmk`. The repo is the source of truth, and step 4 overwrites the tree.
2. Do steps 4 and 5.1. Step 5.3 will now show a large `cmp` count and maybe a different size. That's expected for a change.
3. Copy your new `.bin` into the vial8 folder, replacing the reference.
4. Flash and verify (steps 6 and 7).
5. Update the size and SHA-256 in section 5.3 of this file and in `REPRODUCE.md`.
6. To make moved keys load over Vial's saved copy, raise `V3_DEFAULTS_MAGIC` in `keymap.c` by one. On the next boot this resets the stored keymap once, and also re-applies the default lighting.

Never put passwords, tokens or keys in these files.

---

## Troubleshooting

| Symptom | Cause | Fix |
|---|---|---|
| `curl` in Ubuntu prints `000` | The network's TLS inspection isn't trusted inside WSL | Use path 3B. Don't disable certificate checks. |
| `make: *** No rule to make target` or keymap `vial8` not found | Step 4 skipped, or files copied to the wrong folder | Redo step 4 and compare with its `ls` output. |
| `/bin/sh^M: bad interpreter` or `$'\r': command not found` | Windows line endings in the source | Path B without `-c core.autocrlf=false`. Delete `~/src/vial-qmk` and redo 3B.1 and 3B.3. |
| `Permission denied` running a script during `make` | Executable permission lost when copying from Windows | Redo 3B.4. |
| `qmk: command not found` | Python environment not active | `source ~/.venv-qmk/bin/activate` |
| `arm-none-eabi-gcc: not found` | Step 1.4 skipped | Redo 1.4. |
| `error: 'RGB_MATRIX_TYPING_HEATMAP' undeclared` | Someone added `#undef ENABLE_RGB_MATRIX_TYPING_HEATMAP` to `post_config.h` | Remove that line. Keychron's `mixed_rgb.c` needs Typing Heatmap. |
| `No DFU capable USB device available` | Keyboard isn't in bootloader mode | Redo 6.2 carefully: Cable mode, data cable, no hub, hold Esc while plugging in. |
| DFU driver: `Cannot open DFU device` / `LIBUSB_ERROR_NOT_SUPPORTED` | Windows has no WinUSB driver for the bootloader | **Ask your lead first**, because this changes a system driver. Then `scoop install zadig`, put the keyboard in DFU, run Zadig, pick **STM32 BOOTLOADER**, set the driver to **WinUSB**, and click Install. |
| Keyboard stays dark after flashing | Wrong `.bin` or a broken build | Put it in DFU again and flash the reference `.bin` from the vial8 folder. |
| Vial keeps the old layout | Vial saves the keymap in the keyboard's memory, and flashing doesn't clear it | Hold **Fn+J+Z** for 3 seconds (factory reset; also resets lighting and pairing), or ask your lead to raise `V3_DEFAULTS_MAGIC`. |
| Check script says `keyboard not found` | Keyboard is on 2.4G or BT, or still in DFU | Switch to Cable and plug it back in. |
| `pip download` says `No matching distribution` | The Windows Python can't fetch Linux builds of a package | Paste the error to your lead. Don't try `--no-binary` workarounds. |
