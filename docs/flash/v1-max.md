# Flash the Keychron V1 Max (QMK + Vial, vial8)

For the **ANSI V1 Max with the knob**. Other boards (ISO, JIS, no knob, plain V1) need different firmware: don't use this file.

Allow about ten minutes. Use a USB-C data cable connected directly to your computer. All keycaps stay in place.

> **Which firmware?** The site's download button gives the v0.14 release. Its quote double-tap has been checked on hardware, and the earlier v0.7 release was checked in full. A build you make yourself (see [BUILD.adoc](https://github.com/voltaire-toledo/keymap-collection/blob/main/BUILD.adoc)) is newer than any release. Use it only if you are comfortable going back to Keychron's firmware (see the end of this guide).

## 1. Download and check the firmware

Choose **Download firmware** on the [V1 Max keymap](../index.html#v1max). The example below uses the [v0.14 ANSI knob build](../play/downloads/keychron_v1_max_ansi_encoder_vial8-v0.14.bin). For another file, such as one you built yourself or a GitHub release, substitute its filename everywhere below and check it against the `.sha256` or `SHA256SUMS` file that came with it.

In PowerShell, open the download folder and run

~~~powershell
Get-FileHash .\keychron_v1_max_ansi_encoder_vial8-v0.14.bin -Algorithm SHA256
~~~

On macOS use `shasum -a 256` or on Linux use `sha256sum` followed by the filename. The site's v0.14 file should match `07a0e669bf87a6c74da2aff7536356294efaa01d3e34113f86fc06e4cf19dfd0`. Stop if it differs.

## 2. Install dfu-util (once)

| System | Command |
|---|---|
| Windows | `winget install --scope user dfu-util`. [winget](https://learn.microsoft.com/windows/package-manager/winget/) is built into Windows 11. If you prefer [Scoop](https://scoop.sh/), run `scoop install dfu-util` |
| macOS | `brew install dfu-util`. This needs [Homebrew](https://brew.sh/); its home page has the one-line installer |
| Linux | `sudo apt install dfu-util` |

Close and reopen your terminal, then run `dfu-util --version` to confirm it installed.

**Windows only, if `dfu-util -l` later shows nothing or says `Cannot open DFU device`:** the keyboard's bootloader needs the WinUSB driver. Download [Zadig](https://zadig.akeo.ie/), put the keyboard in bootloader mode (step 4), open Zadig, choose **Options > List All Devices**, select **STM32 BOOTLOADER**, set the driver to **WinUSB**, and click **Install Driver**. This changes the driver for that one device only.

## 3. Back up your Vial layout

The first boot of a new version can reset the stored keymap. If your keyboard already runs Vial firmware, open Vial and use **File → Save current layout** to keep a `.vil` copy. A keyboard still on Keychron's stock firmware has no Vial layout to save, so skip this step. Don't load an older `.vil` into a newer version if the release notes say the layers moved. Test builds numbered v0.1 and later reload the default keymap when first installed, and have seven layers instead of v0.7's eight.

## 4. Put the keyboard into bootloader mode

> **Warning:** Fn+J+Z is a factory reset, not a way into bootloader mode. Holding it for 3 seconds erases your Vial key changes and macros, resets lighting and wireless pairing, and turns permissive hold and chordal hold off until you unplug and replug the keyboard. To flash firmware, hold Esc while plugging in the cable.

![Back of the keyboard: mode switch on Cable and USB-C port highlighted](img/v1max-1-switch.svg)

1. Set the rear connection switch to **Cable**. Close Vial and Keychron Launcher.
2. Hold **Esc**, the top-left key, and disconnect the USB cable from the keyboard.
3. Keep **Esc** held down as you reconnect the cable directly to the computer. Wait a few seconds, then release **Esc**.

![Hold the top-left Esc key while reconnecting USB to enter DFU mode](img/v1max-2-esc.svg)

The keyboard may stay dark. Verify that the computer sees the bootloader before continuing.

```powershell
dfu-util -l
```

You should see lines starting `Found DFU: [0483:df11]`. If the device is missing, verify Cable mode, try a different data cable or USB port, then repeat the Esc sequence. Disconnect any other DFU devices before flashing.

On v0.14 and later you can instead hold **Fn** and **minus** for 3 seconds. Older releases, such as v0.7, may not have this.

See [Keychron’s Esc procedure](https://www.keychron.com/pages/how-to-factory-reset-or-use-the-launcher-web-app-to-flash-firmware-for-your-keyboard) for the USB reconnect sequence.

## 5. Flash

Open a terminal in the folder that holds the file. If you built it yourself, that is the `build_output` folder inside the project folder.

```powershell
# Windows PowerShell (adjust the path to where you cloned the project)
cd $HOME\keymap-collection\build_output
dfu-util -d 0483:df11 -a 0 -s 0x08000000:leave -D keychron_v1_max_ansi_encoder_vial8-v0.14.bin
```

```bash
# macOS or Linux
cd ~/keymap-collection/build_output
dfu-util -d 0483:df11 -a 0 -s 0x08000000:leave -D keychron_v1_max_ansi_encoder_vial8-v0.14.bin
```

For the site's download, run the same command from your Downloads folder with `keychron_v1_max_ansi_encoder_vial8-v0.14.bin`.

Expect `File downloaded successfully`.

> [!WARNING]
> A `Device's firmware is corrupt` message near the start is normal. **Don't unplug during `Download`**; if it happens, go back to step 4 and flash again. The bootloader sits in protected memory that this process does not write, so a failed flash can normally be fixed by repeating step 4 and flashing again. If the keyboard never enters bootloader mode, contact Keychron support.

The keyboard restarts and lights up within about 3 seconds.

## 6. Check it works

1. Open <https://vial.rocks> in Chrome or Edge (or install the [Vial desktop app](https://get.vial.today/)) and pick the Keychron V1 Max. Safari cannot talk to keyboards this way, so on a Mac use the desktop app or Chrome. On v0.7 you should see **8 layer tabs** (v0.14 shows 7).
2. Type a few words, turn the knob for volume, then hold **Fn** and turn it for RGB brightness.
3. Check your OS selection on the [V1 Max keymap](../index.html#v1max). The preview can show a newer version than the download.

## Go back to stock firmware

Keychron publishes the original firmware on its [V1 and V Max firmware page](https://www.keychron.com/pages/firmware-and-json-files-of-the-keychron-qmk-v-and-v-max-series-keyboards). For the ANSI V1 Max with knob, use *Download V1 Max Knob Version ANSI Firmware*, or this direct link: [`v1_max_ansi_encoder_v1.1.1_2504301037.bin`](https://cdn.shopify.com/s/files/1/0059/0630/1017/files/v1_max_ansi_encoder_v1.1.1_2504301037.bin?v=1746612974).

1. Download the file and check it. On the day this guide was checked (2026-12-29), its SHA-256 was `0727fdce9af4dfeaaa099e6a8a0c44d30da113ce770ac4bcc15c9e502c444498` (104,172 bytes). Keychron may publish a newer file later, so a different hash on a newer version is not a problem. Always take the file for the ANSI layout with knob.
2. Put the keyboard in bootloader mode (step 4) and flash the file the same way as step 5, with the Keychron file after `-D`.

Keychron also describes its own methods (Launcher web app, QMK Toolbox) in [this guide](https://www.keychron.com/pages/how-to-factory-reset-or-use-the-launcher-web-app-to-flash-firmware-for-your-keyboard).

To keep a copy of the firmware that is on your keyboard *before* you replace it, put it in bootloader mode and run
`dfu-util -d 0483:df11 -a 0 -s 0x08000000:262144 -U stock-backup.bin`. The file should be exactly 262,144 bytes.
