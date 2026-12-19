"""Check a Keychron V1 Max running the vial8 firmware over raw HID.

Usage (Windows, from the repo root):
    python -m venv .venv-hid
    .venv-hid\\Scripts\\python -m pip install hidapi
    .venv-hid\\Scripts\\python scripts\\v1max-hid-check.py [dump.json]

Prints PASS/FAIL per check. Exit code 0 only when every check passes.
With a file name it also writes all 7 layers + knob to that JSON file.
Read-only: it never writes to the keyboard.
"""
import json
import sys

import hid

VID, PID, USAGE_PAGE, USAGE = 0x3434, 0x0913, 0xFF60, 0x61
ROWS, COLS, LAYERS = 6, 16, 7


def open_kbd():
    for d in hid.enumerate(VID, PID):
        if d["usage_page"] == USAGE_PAGE and d["usage"] == USAGE:
            h = hid.device()
            h.open_path(d["path"])
            return h
    sys.exit("FAIL  keyboard not found (3434:0913 raw HID). Is it plugged in by cable and running vial8?")


def xfer(h, *data):
    h.write([0x00] + list(data) + [0] * (32 - len(data)))
    return h.read(32, 1000)


def key(h, layer, row, col):
    r = xfer(h, 0x04, layer, row, col)
    return (r[4] << 8) | r[5]


def main():
    h = open_kbd()
    checks = []
    r = xfer(h, 0x01)
    checks.append(("VIA protocol is 9", (r[1] << 8 | r[2]) == 9, r[1] << 8 | r[2]))
    r = xfer(h, 0xFE, 0x00)
    vial = r[0] | r[1] << 8 | r[2] << 16 | r[3] << 24
    uid = bytes(r[4:12]).hex()
    checks.append(("Vial protocol is 6", vial == 6, vial))
    checks.append(("Vial UID is 554cd39dee0bc407", uid == "554cd39dee0bc407", uid))
    r = xfer(h, 0x11)
    checks.append(("Layer count is 7 (v0.10+)", r[1] == 7, r[1]))
    expect = [
        ((0, 0, 0), 0x7E6B, "Base Esc = ESC_CAP (tap Esc, hold Caps Lock; v0.9+)"),
        ((0, 3, 0), 0x4129, "Base Caps = LT(1,KC_ESC) (Fn + numpad, v0.10+)"),
        ((0, 3, 1), 0x2104, "Base A = LCTL_T(KC_A)"),
        ((0, 4, 11), 0x4438, "Base / = LT(4,KC_SLSH) (Other, v0.10+)"),
        ((0, 5, 6), 0x422C, "Base Space = LT(2,KC_SPC) (Nav, v0.10+)"),
        ((1, 0, 0), 0x5265, "Fn Esc = TG(5) (NoMods, v0.10+)"),
        ((1, 3, 7), 0x005C, "Fn J = KC_P4 (merged numpad, v0.10+)"),
        ((2, 1, 10), 0x00D1, "Nav 0 = MS_BTN1 (mouse keys, v0.10+)"),
        ((3, 2, 9), 0x002D, "Symbols O = KC_MINS"),
        ((3, 3, 1), 0x2136, "Symbols A = LCTL_T(KC_COMM) (< tap, v0.10+)"),
        ((6, 0, 0), 0x0001, "Spare layer Esc = KC_TRNS"),
    ]
    for (l, row, col), want, name in expect:
        got = key(h, l, row, col)
        checks.append((name, got == want, f"0x{got:04X}"))

    ok = True
    for name, passed, got in checks:
        ok &= passed
        print(f"{'PASS' if passed else 'FAIL'}  {name}  (read {got})")

    if len(sys.argv) > 1:
        km = [[[key(h, l, r_, c) for c in range(COLS)] for r_ in range(ROWS)] for l in range(LAYERS)]
        enc = []
        for l in range(LAYERS):
            r = xfer(h, 0xFE, 0x03, l, 0)
            enc.append([hex(r[0] << 8 | r[1]), hex(r[2] << 8 | r[3])])
        with open(sys.argv[1], "w") as f:
            json.dump({"keymap": km, "encoder": enc}, f)
        print(f"wrote {sys.argv[1]}")

    print("ALL CHECKS PASSED" if ok else "SOME CHECKS FAILED")
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
