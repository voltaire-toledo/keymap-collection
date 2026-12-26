# Flash the Keychron V1 Max (QMK + Vial, vial8)

For the **ANSI V1 Max with the knob**. Other boards (ISO, JIS, no knob, plain V1) need different firmware: don't use this file.

Allow about ten minutes. Use a USB-C data cable connected directly to your computer. All keycaps stay in place.

## 1. Download and check the firmware

Choose **Download firmware** on the [V1 Max keymap](../index.html#v1max). The example below uses the [v0.7 ANSI knob build](../play/downloads/keychron_v1_max_ansi_encoder_vial8-v0.7.bin). For another release, substitute its filename and verify the checksum against that release.

In PowerShell, open the download folder and run

~~~powershell
Get-FileHash .\keychron_v1_max_ansi_encoder_vial8-v0.7.bin -Algorithm SHA256
~~~

On macOS use `shasum -a 256` or on Linux use `sha256sum` followed by the filename. The site's v0.7 file should match `186fae2727b5b3c1a24f43e5514711ebbf29c005bd22c8654a8e6bbcec56ab02`. Stop if it differs.

## 2. Install dfu-util (once)

| System | Command |
|---|---|
| Windows | `scoop install dfu-util` (or `winget install --scope user dfu-util`) |
| macOS | `brew install dfu-util` |
| Linux | `sudo apt install dfu-util` |

## 3. Back up your Vial layout

The first boot of a new version can reset the stored keymap. In Vial, use **File → Save current layout** to keep a `.vil` copy. Don't load an older `.vil` into a newer version if the release notes say the layers moved. Test builds numbered v0.1 and later reload the default keymap when first installed, and have seven layers instead of v0.7's eight.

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

On v0.1 test builds you can instead hold **Fn** and **minus** for 3 seconds. The v0.7 download may not have this.

See [Keychron’s Esc procedure](https://www.keychron.com/pages/how-to-factory-reset-or-use-the-launcher-web-app-to-flash-firmware-for-your-keyboard) for the USB reconnect sequence.

## 5. Flash

```powershell
dfu-util -d 0483:df11 -a 0 -s 0x08000000:leave -D keychron_v1_max_ansi_encoder_vial8-v0.7.bin
```

Expect `File downloaded successfully`.

> [!WARNING]
> A `Device's firmware is corrupt` message near the start is normal. **Don't unplug during `Download`**; if it happens, go back to step 4 and flash again. The bootloader is in ROM, so the keyboard can always be recovered this way.

The keyboard restarts and lights up within about 3 seconds.

## 6. Check it works

1. Open <https://vial.rocks> in Chrome or Edge (or the Vial app) and pick the Keychron V1 Max. On v0.7 you should see **8 layer tabs** (v0.1 test builds show 7).
2. Type a few words, turn the knob for volume, then hold **Fn** and turn it for RGB brightness.
3. Check your OS selection on the [V1 Max keymap](../index.html#v1max). The preview can show a newer version than the download.

## Go back to stock firmware

Download Keychron's V1 Max firmware from keychron.com and flash it the same way (steps 4–5), or use a stock backup made with:
`dfu-util -d 0483:df11 -a 0 -s 0x08000000:262144 -U stock-backup.bin`
