# Update the Keychron B1 Pro firmware

This guide covers the **B1 Pro with a US ANSI layout** and the custom ZMK firmware on the keymaps site. Allow about five minutes. You need a USB-C cable that carries data, a free USB port and a file manager. The update works on Windows, macOS and Linux.

## 1. Get the right file

Check the model on the underside of your keyboard. The US ANSI layout has a wide, single-row Enter key. If you have a B1 Pro in another layout, a B6 Pro or a V1 Max, stop and get the file for that model.

1. Open [the B1 Pro keymap](../index.html#b1pro) and choose **Download firmware**. Save the file somewhere easy to find, such as Downloads.
2. The current release is [keychron_b1_pro_zmk-v0.28.uf2](../play/downloads/keychron_b1_pro_zmk-v0.28.uf2). Older releases are listed on the project's [GitHub releases page](https://github.com/voltaire-toledo/keymap-collection/releases). If you downloaded a release archive, extract it first. Only the **.uf2** file goes onto the keyboard.
3. Save any custom settings you want to recreate. Keep a copy of your previous working firmware if you have one.

**Optional integrity check.** In the folder containing the download, run the command for your computer. For a different release, use its filename and published checksum.

| System | Command |
|---|---|
| Windows PowerShell | `Get-FileHash .\keychron_b1_pro_zmk-v0.28.uf2 -Algorithm SHA256` |
| macOS | `shasum -a 256 keychron_b1_pro_zmk-v0.28.uf2` |
| Linux | `sha256sum keychron_b1_pro_zmk-v0.28.uf2` |

The SHA-256 for the site's v0.28 file is `a42fc1d183bcab04cec2e7b03426df5e5f53fc7c692589c4a9555adee5cbc068`. If any digit differs, stop and download a fresh copy.

## 2. Set both rear switches

![Rear view of the B1 Pro. The connection switch is centered on Cable and the system switch is set to Win.](img/b1pro-0-switches.svg)

1. Move the three-position switch to **Cable**, the middle position. The Off marking means the keyboard turns off in this position when unplugged. This is the known-good setting. Update mode has also been reached from the **BT** and **2.4G** positions, so if Cable is not possible, the timing in step 3 matters more than the switch.
2. Move the two-position switch to **Win**, even if you use a Mac. You can switch it back after the update. The Mac position also reaches update mode.
3. Connect the keyboard directly to your computer with the USB-C data cable. Close Keychron Launcher if it is open. Confirm that you can type over USB.

## 3. Open the keyboard's update drive

![B1 Pro keyboard with Fn and the minus key between 0 and equals highlighted. Hold both for three seconds.](img/b1pro-1-bootloader.svg)

**Timing matters.** Start this within a couple of seconds of plugging the USB cable in. If the keyboard has been plugged in for a while, holding the keys can still turn the indicator blue, but the keyboard returns to normal by itself after about two seconds and the drive never stays. If that happens, unplug the cable, plug it back in, and press the keys straight away.

1. Hold **Fn** next to the arrow keys.
2. While holding Fn, press and hold the **minus** key between **0** and **=** on the number row.
3. Hold both for **three seconds**, then release. The charging indicator may flash blue. The keyboard temporarily stops typing.

Look for a removable drive called **NRF52BOOT**. This is the keyboard in update mode. On Windows, look under **This PC** in File Explorer. On macOS, look under **Locations** in Finder. On Linux, open the drive in your file manager.

## 4. Copy the firmware

![Copy the single UF2 file from Downloads into the top level of NRF52BOOT. Leave the USB cable connected.](img/b1pro-2-drive.svg)

1. Open **NRF52BOOT**. Leave any existing files alone.
2. Copy the downloaded **.uf2** file directly into that drive. Keep the keyboard connected while the file transfers.
3. Wait for the drive to disappear and the keyboard to restart. Give it a few seconds before typing. A removal notification can appear as the keyboard restarts. If the copy reported an error or the keyboard stays unresponsive, use the checks below.

## 5. Verify the update

1. Leave the cable connected. Set the system switch back to **Mac** or **Win** to match your computer.
2. In a blank text document, type a short sentence. Tap **Space** to insert a space. Hold **Space** and tap **J** or **L** to move the cursor left or right.
3. Check the [interactive keymap](../index.html#b1pro) for your OS. Try a shortcut you use regularly.
4. For wireless use, move the connection switch back to **BT** or **2.4G** and test again. For 2.4G, leave the receiver plugged into the computer.

## If something goes wrong

| What happened | What to check |
|---|---|
| The keyboard charges but will not type over USB | Try another known data cable and a direct USB port. Check the Cable position. |
| NRF52BOOT never appears, or the blue light goes out after a moment | Unplug the cable, plug it in again, and hold Fn and the number-row minus right away (within about two seconds of plugging in). Holding the keys after the keyboard has been plugged in for a while makes it return to normal on its own. Check Win and Cable. Check your file manager even if no window opens. |
| The computer asks to format the drive | Cancel. Recheck the drive name and cable. Never format the keyboard. |
| The copy failed | Wait for transfer activity to stop. Reconnect, enter update mode again and retry with a verified file. |
| The keys behave differently | Check the rear OS switch and the downloaded version. A preview can show changes from a newer build. |
| Bluetooth will not reconnect | Check the selected Bluetooth profile and try reconnecting. If needed, forget the keyboard on that computer and pair again. |

**To return to stock**, use [Keychron's B Pro firmware page](https://www.keychron.com/blogs/archived/how-to-use-the-launcher-web-app-or-manually-flash-firmware-for-your-b-pro-series-keyboard). Choose the B1 Pro firmware matching your exact layout and repeat steps 2 through 5 with that UF2 file. If your installed firmware cannot enter update mode, contact Keychron support before trying other recovery procedures.
