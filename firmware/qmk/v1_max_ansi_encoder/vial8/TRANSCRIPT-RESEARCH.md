# How the Sausage Was Made by Claude

I found it mostly by checking the source code directly, because ordinary web search didn't turn up an answer.

1. Identified the exact hardware
- I listed the USB devices on your PC and found Keychron's vendor ID 3434 with product ID 0913. In Keychron's firmware source, that product ID is the V1 Max ANSI with knob (v1_max/ansi_encoder). It's the identifier any firmware has to match.

2. Checked official Vial first
- I listed the Keychron folder in the official Vial firmware repo (vial-kb/vial-qmk) through the GitHub API. It has the wired V1 but no v1_max. That's expected: official Vial doesn't include Keychron's wireless code (Bluetooth/2.4G), and the Max boards depend on it.

3. Searched for a community fork
- A regular web search only returned Keychron's store pages, which point to VIA and Keychron Launcher.
- A more thorough, targeted search turned up Tymon3310/vial-qmk (https://github.com/Tymon3310/vial-qmk) and its landing page (https://github.com/Tymon3310/keychron-vial), which lists the V1 MAX as supported on the vial-updated-keychron branch.

4. Checked the fork before trusting it
- Still maintained: the last push was 2026-11-15.
- Has a matching keymap: keyboards/keychron/v1_max/ansi_encoder/keymaps/vial/.
- Targets your board: its vial.json uses 0x3434 / 0x0913.
- Includes the wireless code: wireless.mk and the Bluetooth/2.4G keycodes, so wireless shouldn't be lost.

5. Found how to get 8 layers
- The same search found PR #11 (https://github.com/Tymon3310/vial-qmk/pull/11), where someone did 8 layers on the similar Q1 Max. It showed the two changes needed: set DYNAMIC_KEYMAP_LAYER_COUNT 8, and enlarge the EEPROM storage.
- I checked the V1 Max's settings in the fork: its storage is already 3 KB, so only the layer-count setting was needed.

6. Built, backed up, flashed and checked
- Built in WSL. The packages were downloaded on Windows because WSL couldn't verify GitHub's or PyPI's certificates.
- Read the stock firmware off the board and saved it.
- Flashed with dfu-util.
- Queried the board directly over USB. It answered with the Vial protocol and reported 8 layers.

Caveat: this is a community fork, not Keychron or official Vial. Bluetooth/2.4G haven't been tested yet. The stock backup (stock-backup.bin) is how you get back to the original firmware.

I can turn this into a short page to share or keep with the repo if that's useful.

Brewed for 10s · done 12:58 PM

❯ did this require researching skills and reasoning, or mostly web search?

Mostly reasoning and checking things directly. Web search did one important job, and no skills were used.

What web search did (2 searches):
- The first search found nothing useful.
- The second, more thorough search found the community fork (Tymon3310) and the 8-layer pull request for the Q1 Max. That was the single most important find. Without it I'd have had to port the V1 Max to Vial myself.

What came from prior knowledge and reasoning:
- Board ID: knowing that USB product ID 0913 is Keychron's V1 Max ANSI knob version, and that the vendor-specific interface on the board is the raw HID channel that VIA and Vial use to talk to it.
- Where to look: knowing the official Vial repo usually lacks Keychron's wireless boards, so I checked that first through the GitHub API instead of trusting store pages.
- Memory budget: working out that 8 layers × 96 keys × 2 bytes = 1.5 KB fits the board's 3 KB of storage, so the PR's storage increase wasn't needed here.
- Network problem: recognizing the TLS failure in WSL as likely network inspection, and working around it with downloads on Windows instead of turning off certificate checks.
- Flashing: the DFU flash command, the start address 0x08000000, taking a backup before flashing, and reading the "firmware is corrupt" message as normal for a board sitting in the bootloader.
- Checking the result: writing a small script that sends Vial's own commands over USB to confirm protocol version, keyboard ID and layer count, instead of just assuming the flash worked.

What actually established the facts (reading source, not search results):
- Fetching the fork's real files (config.h, rules.mk, keymap.c, vial.json, info.json) to confirm it matches your board's ID and includes the wireless code. I read these directly rather than trusting the landing page's claim.

Skills: none were used. Nothing in the available skill list covers keyboard firmware.

Where luck played a part: someone had already ported the V1 Max to Vial. If no fork had existed, this would have been a much bigger job: porting Keychron's wireless code into Vial myself.
