/* Copyright 2024 ~ 2025 @ Keychron (https://www.keychron.com)
 *
 * This program is free software: you can redistribute it and/or modify
 * it under the terms of the GNU General Public License as published by
 * the Free Software Foundation, either version 2 of the License, or
 * (at your option) any later version.
 *
 * This program is distributed in the hope that it will be useful,
 * but WITHOUT ANY WARRANTY; without even the implied warranty of
 * MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE. See the
 * GNU General Public License for more details.
 *
 * You should have received a copy of the GNU General Public License
 * along with this program. If not, see <http://www.gnu.org/licenses/>.
 */

/* vial8 v0.8: see LAYOUT.md for the diagrams. */

#include QMK_KEYBOARD_H

/* vial8 firmware version: v0.N_bM for test builds, v0.N for releases. See VERSIONS.md. */
#define VIAL8_VERSION "0.1_b8"
#include "keychron_common.h"
#include "qmk_settings.h"
#include "dynamic_keymap.h"
#include "factory_test.h"
#include "version.h"
#include "lib/lib8tion/lib8tion.h"
#include "transport.h"
#if defined(LK_WIRELESS_ENABLE)
#    include "battery.h"
#endif

/* Same index and names on the B1 Pro. Fn holds the numpad too (v0.10 merged Fn and Num).
 * Fn+J+Z factory reset is checked by key position (J is keypad 4 on Fn), see reset_task().
 * NoMods sits above Fn, so layer_state_set_user pauses it while Fn is held (Fn+Esc can always leave it). */
enum layers { BASE, FN, NAV, SYM, OTHER, NOMODS, SPARE };

/* ---------- custom keycodes (QK_USER range, clear of Keychron's QK_KB range) ---------- */
enum custom_keycodes {
    /* layer 4: Alt-code characters (order must match altcodes[] below) */
    AC_FIRST = QK_USER,
    AC_ENDASH = AC_FIRST, AC_EMDASH, AC_ELLIP, AC_BULLET, AC_PILCRW, AC_SECT,
    AC_SHADE1, AC_SHADE2, AC_SHADE3, AC_FULL, AC_LOWBLK, AC_UPBLK,
    AC_COPYR, AC_REG, AC_DEG, AC_PLMN, AC_TIMES, AC_LBLK,
    AC_ARR_L, AC_ARR_D, AC_ARR_U, AC_ARR_R, AC_DIV, AC_RBLK,
    AC_BX_TL, AC_BX_TT, AC_BX_TR, AC_BX_H,
    AC_BX_LT, AC_BX_X, AC_BX_RT, AC_BX_V,
    AC_BX_BL, AC_BX_BT, AC_BX_BR,
    AC_LDQ, AC_RDQ, AC_EURO, AC_TM, AC_RSQ, AC_GBP,
    AC_LAST = AC_GBP,
    /* layer 1: tap-dances (1 / 2 / 3 taps) and text macros */
    /* brackets: tap = open, Shift+tap = close, double-tap = pair with cursor inside */
    TD_PAREN, TD_BRACK, TD_BRACE, TD_ANGLE, TD_TAG,
    TD_COPY, TD_PASTE,
    M_ARROW,
    ESC_CAP, /* tap = Esc, hold ESC_CAP_MS = toggle Caps Lock */
    M_VER,   /* Fn+V: type the firmware version */
    /* Symbols: closing-side brackets (J K L ;): tap = close, double-tap = pair. Same order as TD_PAREN.. */
    TDC_PAREN, TDC_BRACK, TDC_BRACE, TDC_ANGLE,
    FN_LOCK, /* Fn+Caps: lock the Fn/numpad layer on; Caps again unlocks */
    BOOT_H,  /* Fn+-: hold 3 s for the bootloader */
    M_ANGLE, /* Symbols comma: < on tap, > with Shift */
    TD_QUOT, /* Base quote: tap = ' (or " with Shift), double-tap = pair with the cursor inside */
};

/* Alt + numpad code; a second code is the Shift (double-line) version. */
static const char *const altcodes[][2] = {
    {"0150", 0}, {"0151", 0}, {"0133", 0}, {"0149", 0}, {"0182", 0}, {"0167", 0},
    {"176", 0},  {"177", 0},  {"178", 0},  {"219", 0},  {"220", 0},  {"223", 0},
    {"0169", 0}, {"0174", 0}, {"0176", 0}, {"0177", 0}, {"0215", 0}, {"221", 0},
    {"27", 0},   {"25", 0},   {"24", 0},   {"26", 0},   {"0247", 0}, {"222", 0},
    {"218", "201"}, {"194", "203"}, {"191", "187"}, {"196", "205"},
    {"195", "204"}, {"197", "206"}, {"180", "185"}, {"179", "186"},
    {"192", "200"}, {"193", "202"}, {"217", "188"},
    {"0147", 0}, {"0148", 0}, {"0128", 0}, {"0153", 0}, {"0146", 0}, {"0163", 0},
};
_Static_assert(sizeof(altcodes) / sizeof(altcodes[0]) == AC_LAST - AC_FIRST + 1, "altcodes table out of sync");

/* macOS, U.S. input source. Characters without an Option shortcut type nothing. */
#define MC(ac) [ac - AC_FIRST]
static const uint16_t maccodes[AC_LAST - AC_FIRST + 1] = {
    MC(AC_ENDASH) = A(KC_MINS), MC(AC_EMDASH) = A(S(KC_MINS)), MC(AC_ELLIP) = A(KC_SCLN),
    MC(AC_BULLET) = A(KC_8),    MC(AC_PILCRW) = A(KC_7),       MC(AC_SECT) = A(KC_6),
    MC(AC_COPYR) = A(KC_G),     MC(AC_REG) = A(KC_R),          MC(AC_DEG) = A(S(KC_8)),
    MC(AC_PLMN) = A(S(KC_EQL)), MC(AC_DIV) = A(KC_SLSH),
    MC(AC_LDQ) = A(KC_LBRC),    MC(AC_RDQ) = A(S(KC_LBRC)),    MC(AC_RSQ) = A(S(KC_RBRC)),
    MC(AC_EURO) = A(S(KC_2)),   MC(AC_TM) = A(KC_2),           MC(AC_GBP) = A(KC_3),
};

#define TAB_HYP HYPR_T(KC_TAB)
#define CAPS_NM LT(FN, KC_ESC)
#define SL_OTH  LT(OTHER, KC_SLSH)
/* Symbols home row: hold = CGAS, tap = opening bracket dance (see the sym_open table) */
#define S_A     LCTL_T(KC_COMM)
#define S_S     LGUI_T(KC_LBRC)
#define S_D     LALT_T(KC_LBRC)
#define S_F     LSFT_T(KC_9)
/* Right hand: same pairs, mirrored, with the right-hand modifiers. */
#define S_J     RSFT_T(KC_9)
#define S_K     RALT_T(KC_LBRC)
#define S_L     RGUI_T(KC_LBRC)
#define S_SCLN  RCTL_T(KC_COMM)
#define SPC_NAV LT(NAV, KC_SPC)
#define Z_OTH   LT(OTHER, KC_Z)
#define G_SYM   LT(SYM, KC_G)
#define H_SYM   LT(SYM, KC_H)
#define HM_A    LCTL_T(KC_A)
#define HM_S    LGUI_T(KC_S)
#define HM_D    LALT_T(KC_D)
#define HM_F    LSFT_T(KC_F)
#define HM_J    RSFT_T(KC_J)
#define HM_K    RALT_T(KC_K)
#define HM_L    RGUI_T(KC_L)
#define HM_SCLN RCTL_T(KC_SCLN)
#define FN_KEY  MO(FN)

// clang-format off
const uint16_t PROGMEM keymaps[][MATRIX_ROWS][MATRIX_COLS] = {
    [BASE] = LAYOUT_ansi_82(
        ESC_CAP,  KC_F1,    KC_F2,    KC_F3,    KC_F4,    KC_F5,    KC_F6,    KC_F7,    KC_F8,    KC_F9,    KC_F10,   KC_F11,   KC_F12,   KC_DEL,             KC_MUTE,
        KC_GRV,   KC_1,     KC_2,     KC_3,     KC_4,     KC_5,     KC_6,     KC_7,     KC_8,     KC_9,     KC_0,     KC_MINS,  KC_EQL,   KC_BSPC,            KC_PSCR,
        TAB_HYP,  KC_Q,     KC_W,     KC_E,     KC_R,     KC_T,     KC_Y,     KC_U,     KC_I,     KC_O,     KC_P,     KC_LBRC,  KC_RBRC,  KC_BSLS,            KC_INS,
        CAPS_NM,  HM_A,     HM_S,     HM_D,     HM_F,     G_SYM,    H_SYM,    HM_J,     HM_K,     HM_L,     HM_SCLN,  TD_QUOT,            KC_ENT,             KC_F17,
        KC_LSFT,            Z_OTH,    KC_X,     KC_C,     KC_V,     KC_B,     KC_N,     KC_M,     KC_COMM,  KC_DOT,   SL_OTH,             KC_RSFT,  KC_UP,
        KC_LCTL,  KC_LGUI,  KC_LALT,                                SPC_NAV,                                KC_RALT,  FN_KEY,   KC_RCTL,  KC_LEFT,  KC_DOWN,  KC_RGHT),

    /* Fn + numpad (hold Fn or Caps; Fn+Caps locks, Caps unlocks). Fn+J+Z held 3 s = factory reset. */
    [FN] = LAYOUT_ansi_82(
        TG(NOMODS), KC_BRID,  KC_BRIU,  G(KC_TAB),G(KC_E),  UG_VALD,  UG_VALU,  KC_MPRV,  KC_MPLY,  KC_MNXT,  KC_MUTE,  KC_VOLD,  KC_VOLU,  KC_INS,             UG_TOGG,
        _______,  BT_HST1,  BT_HST2,  BT_HST3,  P2P4G,    _______,  _______,  KC_NUM,   KC_PSLS,  KC_PAST,  KC_PMNS,  BOOT_H,   _______,  _______,            KC_PAUS,
        _______,  UG_NEXT,  UG_HUEU,  UG_SATU,  UG_SPDU,  _______,  _______,  KC_P7,    KC_P8,    KC_P9,    KC_PPLS,  _______,  _______,  KC_NUBS,            KC_SCRL,
        FN_LOCK,  KC_LCTL,  KC_LGUI,  KC_LALT,  KC_LSFT,  _______,  KC_TAB,   KC_P4,    KC_P5,    KC_P6,    KC_COMM,  KC_EQL,             KC_PENT,            _______,
        _______,            KC_Z,     G(S(KC_X)),_______, M_VER,    BAT_LVL,  _______,  KC_P1,    KC_P2,    KC_P3,    KC_PDOT,            _______,  KC_PGUP,
        _______,  KC_NO,    KC_NO,                                  KC_P0,                                  _______,  _______,  _______,  KC_HOME,  KC_PGDN,  KC_END),

    [NAV] = LAYOUT_ansi_82(
        _______,  _______,  _______,  _______,  _______,  _______,  _______,  _______,  _______,  _______,  _______,  _______,  _______,  _______,            _______,
        _______,  _______,  _______,  _______,  _______,  MS_WHLD,  _______,  _______,  _______,  _______,  MS_BTN1,  MS_UP,    MS_BTN2,  _______,            _______,
        _______,  A(KC_F4), C(KC_W),  MS_WHLL,  MS_WHLU,  MS_WHLR,  _______,  KC_DEL,   KC_UP,    KC_BSPC,  MS_LEFT,  MS_DOWN,  MS_RGHT,  _______,            _______,
        _______,  KC_LCTL,  KC_LGUI,  KC_LALT,  KC_LSFT,  KC_SPC,   KC_HOME,  KC_LEFT,  KC_DOWN,  KC_RGHT,  KC_END,   _______,            _______,            _______,
        _______,            C(KC_Z),  C(KC_X),  C(KC_C),  C(KC_V),  C(KC_Y),  KC_PGUP,  KC_PGDN,  C(S(KC_TAB)), C(KC_TAB),_______,        _______,  _______,
        MS_ACL0,  MS_ACL1,  MS_ACL2,                                _______,                                _______,  _______,  _______,  _______,  _______,  _______),

    /* Symbols: open brackets on A S D F, close on J K L ; (double-tap = pair). */
    [SYM] = LAYOUT_ansi_82(
        _______,  _______,  _______,  _______,  _______,  _______,  _______,  _______,  _______,  _______,  _______,  _______,  _______,  _______,            _______,
        _______,  _______,  _______,  _______,  _______,  _______,  _______,  _______,  _______,  _______,  _______,  _______,  _______,  _______,            _______,
        KC_GRV,   KC_EXLM,  KC_AT,    KC_HASH,  KC_DLR,   KC_PERC,  KC_CIRC,  KC_AMPR,  KC_ASTR,  KC_MINS,  KC_EQL,   KC_LCBR,  KC_RCBR,  KC_PIPE,            _______,
        KC_TILD,  S_A,      S_S,      S_D,      S_F,      _______,  _______,  S_J,      S_K,      S_L,      S_SCLN,   _______,             _______,            _______,
        _______,            _______,  _______,  _______,  _______,  _______,  _______,  _______,  M_ANGLE,  TD_TAG,   KC_BSLS,            _______,  _______,
        _______,  _______,  _______,                                CW_TOGG,                                _______,  _______,  _______,  _______,  _______,  _______),

    /* Other (hold Z or /): F13-F24 on the F-row, characters below. */
    [OTHER] = LAYOUT_ansi_82(
        _______,  KC_F13,   KC_F14,   KC_F15,   KC_F16,   KC_F17,   KC_F18,   KC_F19,   KC_F20,   KC_F21,   KC_F22,   KC_F23,   KC_F24,   _______,            _______,
        _______,  AC_ENDASH,AC_EMDASH,AC_ELLIP, AC_BULLET,AC_PILCRW,AC_SECT,  AC_SHADE1,AC_SHADE2,AC_SHADE3,AC_FULL,  AC_LOWBLK,AC_UPBLK, _______,            _______,
        _______, AC_LDQ, AC_RDQ, AC_EURO, AC_REG, AC_TM, AC_LBLK, AC_BX_TL, AC_BX_TT, AC_BX_TR, AC_BX_H, S(KC_F21), S(KC_F22), _______,  _______,
        AC_RSQ, AC_ARR_L, AC_ARR_D, AC_ARR_U, AC_ARR_R, AC_GBP,  AC_RBLK, AC_BX_LT, AC_BX_X, AC_BX_RT, AC_BX_V, S(KC_F23),             S(KC_F24),          _______,
        _______,            _______,  AC_DEG,   AC_COPYR, AC_PLMN,  AC_DIV,   AC_TIMES, AC_BX_BL, AC_BX_BT, AC_BX_BR, _______,            _______,  _______,
        _______,  _______,  _______,                                _______,                                _______,  _______,  _______,  _______,  _______,  _______),


    [NOMODS] = LAYOUT_ansi_82(
        KC_ESC,   KC_F1,    KC_F2,    KC_F3,    KC_F4,    KC_F5,    KC_F6,    KC_F7,    KC_F8,    KC_F9,    KC_F10,   KC_F11,   KC_F12,   KC_DEL,             KC_MUTE,
        KC_GRV,   KC_1,     KC_2,     KC_3,     KC_4,     KC_5,     KC_6,     KC_7,     KC_8,     KC_9,     KC_0,     KC_MINS,  KC_EQL,   KC_BSPC,            KC_PSCR,
        KC_TAB,   KC_Q,     KC_W,     KC_E,     KC_R,     KC_T,     KC_Y,     KC_U,     KC_I,     KC_O,     KC_P,     KC_LBRC,  KC_RBRC,  KC_BSLS,            KC_INS,
        KC_CAPS,  KC_A,     KC_S,     KC_D,     KC_F,     KC_G,     KC_H,     KC_J,     KC_K,     KC_L,     KC_SCLN,  KC_QUOT,            KC_ENT,             KC_F17,
        KC_LSFT,            KC_Z,     KC_X,     KC_C,     KC_V,     KC_B,     KC_N,     KC_M,     KC_COMM,  KC_DOT,   KC_SLSH,            KC_RSFT,  KC_UP,
        KC_LCTL,  KC_LGUI,  KC_LALT,                                KC_SPC,                                 KC_RALT,  FN_KEY,   KC_RCTL,  KC_LEFT,  KC_DOWN,  KC_RGHT),

    [SPARE] = LAYOUT_ansi_82(
        _______,  _______,  _______,  _______,  _______,  _______,  _______,  _______,  _______,  _______,  _______,  _______,  _______,  _______,            _______,
        _______,  _______,  _______,  _______,  _______,  _______,  _______,  _______,  _______,  _______,  _______,  _______,  _______,  _______,            _______,
        _______,  _______,  _______,  _______,  _______,  _______,  _______,  _______,  _______,  _______,  _______,  _______,  _______,  _______,            _______,
        _______,  _______,  _______,  _______,  _______,  _______,  _______,  _______,  _______,  _______,  _______,  _______,            _______,            _______,
        _______,            _______,  _______,  _______,  _______,  _______,  _______,  _______,  _______,  _______,  _______,            _______,  _______,
        _______,  _______,  _______,                                _______,                                _______,  _______,  _______,  _______,  _______,  _______),

};
// clang-format on

#if defined(ENCODER_MAP_ENABLE)
const uint16_t PROGMEM encoder_map[][NUM_ENCODERS][2] = {
    [BASE]   = {ENCODER_CCW_CW(KC_VOLD, KC_VOLU)},
    [FN]     = {ENCODER_CCW_CW(UG_VALD, UG_VALU)},
    [NAV]    = {ENCODER_CCW_CW(S(KC_LEFT), S(KC_RGHT))},
    [SYM]    = {ENCODER_CCW_CW(C(KC_MINS), C(KC_EQL))},
    [OTHER]  = {ENCODER_CCW_CW(_______, _______)},
    [NOMODS] = {ENCODER_CCW_CW(KC_VOLD, KC_VOLU)},
    [SPARE]  = {ENCODER_CCW_CW(_______, _______)},
};
#endif

/* ---------- Chordal Hold handedness (rows 0 and 5 exempt) ---------- */
char chordal_hold_handedness(keypos_t key) {
    if (key.row == 0 || key.row == 5) return '*';
    if (key.row == 4) return key.col <= 6 ? 'L' : 'R'; /* row 4 has no column 1 */
    return key.col <= 5 ? 'L' : 'R';
}

/* ---------- Alt codes ---------- */
static void send_altcode(const char *digits) {
    uint8_t mods = get_mods();
    clear_mods();
    clear_oneshot_mods();
    send_keyboard_report();
    if (!host_keyboard_led_state().num_lock) {
        tap_code(KC_NUM);
        wait_ms(20);
    }
    register_code(KC_LALT);
    for (const char *p = digits; *p; p++) {
        tap_code_delay(*p == '0' ? KC_P0 : KC_P1 + (*p - '1'), 10);
    }
    unregister_code(KC_LALT);
    set_mods(mods);
    send_keyboard_report();
}

/* ---------- dances ----------
 * Brackets (TD_PAREN..TD_TAG): tap = open, Shift+tap = close (immediate),
 *   double-tap = open+close with the cursor between them.
 * Copy/Paste: 1 / 2 / 3 taps. All resolve after DANCE_TERM or on another key. */
#define DANCE_TERM 200     /* Copy/Paste */
#define SYM_DANCE_TERM 275 /* Symbols brackets and tag */
static uint16_t dance_term(uint16_t kc) { return (kc == TD_COPY || kc == TD_PASTE || kc == TD_QUOT) ? DANCE_TERM : SYM_DANCE_TERM; }
static uint16_t dance_kc;
static uint8_t  dance_n;
static uint16_t dance_timer;
static bool     quot_shift; /* Shift was held on the latest TD_QUOT tap */

static void bracket(uint16_t kc, uint8_t what) { /* 0 open, 1 close, 2 pair */
    static const char *const s[][3] = {
        [TD_PAREN - TD_PAREN] = {"(", ")", "()"}, [TD_BRACK - TD_PAREN] = {"[", "]", "[]"},
        [TD_BRACE - TD_PAREN] = {"{", "}", "{}"}, [TD_ANGLE - TD_PAREN] = {"<", ">", "<>"},
        [TD_TAG - TD_PAREN]   = {"</", ">", "</>"},
    };
    uint8_t mods = get_mods();
    clear_mods();
    clear_oneshot_mods();
    send_string(s[kc - TD_PAREN][what]);
    if (what == 2) tap_code(KC_LEFT);
    set_mods(mods);
}

/* ---------- Mac/Win switch: Mac = Cmd shortcuts + Alt/GUI swap ---------- */
static bool is_mac(void) { return !gpio_read_pin(A3); } /* Win = pin A3 high */

/* Shortcut keycode for the current platform. Sent with tap/register_code16,
 * which bypass the Alt/GUI swap, so G() really is Cmd. */
static uint16_t plat_kc(uint16_t kc) {
    if (!is_mac()) return kc;
    if (kc == A(KC_F4)) return G(KC_Q);                      /* close app */
    if (!IS_QK_MODS(kc)) return kc;
    uint8_t  m = QK_MODS_GET_MODS(kc);
    uint16_t b = QK_MODS_GET_BASIC_KEYCODE(kc);
    if (m == MOD_LCTL) {
        if (b == KC_TAB) return kc;                          /* Ctrl+Tab works on Mac too */
        if (b == KC_LEFT || b == KC_RGHT) return A(b);       /* word jump = Option */
        if (b == KC_Y) return G(S(KC_Z));                    /* redo */
        return G(b);                                         /* Ctrl+x -> Cmd+x */
    }
    if (m == (MOD_LCTL | MOD_LSFT) && b != KC_TAB) return G(S(b)); /* Ctrl+Shift+x -> Cmd+Shift+x */
    return kc;
}

static void dance_flush(void);
static void dance_press(uint16_t keycode) {
    if (dance_kc == keycode && timer_elapsed(dance_timer) < dance_term(keycode)) {
        dance_n++;
    } else {
        dance_flush();
        dance_kc = keycode;
        dance_n  = 1;
    }
    dance_timer = timer_read();
    if (dance_n >= ((keycode == TD_COPY || keycode == TD_PASTE) ? 3 : 2)) dance_flush();
}
static void dance_flush(void) {
    if (!dance_kc) return;
    uint16_t kc = dance_kc;
    uint8_t  n  = dance_n;
    dance_kc = 0;
    dance_n  = 0;
    if (kc <= TD_TAG) { bracket(kc, n >= 2 ? 2 : 0); return; }
    if (kc >= TDC_PAREN && kc <= TDC_ANGLE) { bracket(kc - TDC_PAREN + TD_PAREN, n >= 2 ? 2 : 1); return; }
    switch (kc) {
        case TD_QUOT: {
            uint8_t mods = get_mods();
            clear_mods();
            clear_oneshot_mods();
            if (n >= 2) { send_string(quot_shift ? "\"\"" : "''"); tap_code(KC_LEFT); }
            else tap_code16(quot_shift ? S(KC_QUOT) : KC_QUOT);
            set_mods(mods);
            break;
        }
        case TD_COPY:  tap_code16(plat_kc(n == 1 ? C(KC_C) : C(S(KC_C)))); break;
        case TD_PASTE: tap_code16(plat_kc(n == 1 ? C(KC_V) : n == 2 ? C(S(KC_V)) : G(KC_V))); break;
    }
}

/* ---------- Alt/GUI swap: hold Fn + GUI + Alt (row 5, cols 1 and 2) for 3 s ---------- */
#define SWAP_HOLD_MS  3000
#define SWAP_GLOW_MS  5000
#define SWAP_BLINK_MS 500 /* Del: on/off/on/off, 500 ms each (south-facing LEDs hide the mod keys) */
static bool     swap_k1, swap_k2, swap_armed, swap_fired;
static uint16_t swap_timer;
static bool     swap_glow;
static bool     swap_inv; /* Fn+GUI+Alt override: invert the bottom-row swap until the next OS flip */
static uint16_t swap_glow_timer;

/* NoMods (6) sits above Fn (1), so while Fn is held NoMods is paused; otherwise Fn+Esc could never
   reach TG(NOMODS) to leave it. Releasing Fn resumes NoMods unless Fn+Esc turned it off. */
static bool nomods_paused = false;
static bool fn_locked; /* Fn+Caps lock: keeps the Fn/numpad layer on until Caps is pressed again */
layer_state_t layer_state_set_user(layer_state_t state) {
    if (fn_locked) state |= (layer_state_t)1 << FN;
    if (layer_state_cmp(state, FN) && layer_state_cmp(state, NOMODS)) {
        nomods_paused = true;
        state &= ~((layer_state_t)1 << NOMODS);
    } else if (!layer_state_cmp(state, FN) && nomods_paused) {
        nomods_paused = false;
        state |= (layer_state_t)1 << NOMODS;
    }
    return state;
}

/* Alt codes are complete tap sequences, so the OS cannot auto-repeat them.
 * Other + P (horizontal line) repeats in firmware while held: first repeat after
 * REPEAT_DELAY, then every REPEAT_RATE. Stops on P release, any other key press,
 * or leaving the Other layer (releasing Z). */
#define REPEAT_DELAY 400
#define REPEAT_RATE  60 /* plus ~70 ms to type each Alt code */
static uint16_t    rep_kc;     /* 0 = not repeating */
static keypos_t    rep_key;
static const char *rep_digits;
static uint16_t    rep_timer, rep_wait;

static void repeat_task(void) {
    if (!rep_kc) return;
    if (!IS_LAYER_ON(OTHER)) { rep_kc = 0; return; }
    if (timer_elapsed(rep_timer) >= rep_wait) {
        send_altcode(rep_digits);
        rep_timer = timer_read();
        rep_wait  = REPEAT_RATE;
    }
}

/* Esc key: tap = Esc, hold ESC_CAP_MS = toggle Caps Lock (as on the B1 Pro). Fires while still held. */
#define ESC_CAP_MS 600
static bool     esc_held, esc_fired;
static uint16_t esc_timer;
static void esc_cap_task(void) {
    if (esc_held && !esc_fired && timer_elapsed(esc_timer) >= ESC_CAP_MS) { tap_code(KC_CAPS); esc_fired = true; }
}
/* Fn+- held BOOT_MS: jump to the bootloader (no need to open the board). */
#define BOOT_MS 3000
static bool     boot_held;
static uint16_t boot_timer;
/* Just before the bootloader jump: everything off, - solid red (dark in DFU unless the LED driver keeps the frame). */
bool shutdown_user(bool jump_to_bootloader) {
    if (jump_to_bootloader) {
        rgb_matrix_set_color_all(0, 0, 0);
        rgb_matrix_set_color(g_led_config.matrix_co[1][11], 255, 0, 0);
        rgb_matrix_update_pwm_buffers();
    }
    return true;
}
/* ---------- F-row swap: hold Fn+Esc FROW_MS (a tap still toggles NoMods) ----------
 * Exchanges F1-F12 on Base with the Fn row in the stored keymap, so Vial edits move with it.
 * NoMods follows Base. FROW_BIT in the user EEPROM word carries the choice across new builds.
 * LEDs: the F-row blinks 3x on a change (green = media first, blue = F-keys first) and
 * Esc stays green while media keys come first. */
#define FROW_MS 3000
#define FROW_BIT 0x80000000UL
#define FROW_BLINK_MS 250
static bool     frow_held, frow_media, frow_glow;
static uint16_t frow_timer, frow_glow_timer;
static void frow_exchange(void) {
    for (uint8_t c = 1; c <= 12; c++) {
        uint16_t base = dynamic_keymap_get_keycode(BASE, 0, c), fn = dynamic_keymap_get_keycode(FN, 0, c);
        dynamic_keymap_set_keycode(BASE, 0, c, fn);
        dynamic_keymap_set_keycode(NOMODS, 0, c, fn);
        dynamic_keymap_set_keycode(FN, 0, c, base);
    }
}
static void frow_toggle(void) {
    frow_exchange();
    frow_media = !frow_media;
    eeconfig_update_user((eeconfig_read_user() & ~FROW_BIT) | (frow_media ? FROW_BIT : 0));
    frow_glow = true;
    frow_glow_timer = timer_read();
}

/* Fn+J+Z held RESET_MS: Keychron factory reset, by position (J is keypad 4 on the Fn layer). */
#define RESET_MS 3000
static bool     rst_j, rst_z;
static uint16_t rst_timer;
static void hold_tasks(void) {
    if (frow_held && timer_elapsed(frow_timer) >= FROW_MS) { frow_held = false; frow_toggle(); }
    if (frow_glow && timer_elapsed(frow_glow_timer) >= 6 * FROW_BLINK_MS) frow_glow = false;
    if (boot_held && timer_elapsed(boot_timer) >= BOOT_MS) { boot_held = false; reset_keyboard(); }
    if (rst_j && rst_z && IS_LAYER_ON(FN) && timer_elapsed(rst_timer) >= RESET_MS) {
        rst_j = rst_z = false;
        fn_locked = false;
        frow_media = false;
        factory_reset();
    }
}
/* Symbols home row taps: A < , S [ , D { , F ( (hold = CGAS). */
static uint16_t sym_open(uint16_t keycode) {
    switch (keycode) {
        case S_A: return TD_ANGLE;
        case S_S: return TD_BRACK;
        case S_D: return TD_BRACE;
        case S_F: return TD_PAREN;
        case S_J: return TD_PAREN;
        case S_K: return TD_BRACE;
        case S_L: return TD_BRACK;
        case S_SCLN: return TD_ANGLE;
    }
    return 0;
}
/* Fn+V: build the text once, then type it one character per INFO_MS from housekeeping
 * (a single burst made hosts drop keys and Shift). '\n' = Shift+Enter. */
#define INFO_MS 10 /* key down 10 ms, then 10 ms gap */
static char     info_txt[512];
static uint16_t info_pos, info_len;
static uint16_t info_timer;
static uint16_t info_down; /* keycode currently held by info_task, 0 = none */
static void info_add(const char *str) {
    while (*str && info_len < sizeof(info_txt) - 1) info_txt[info_len++] = *str++;
    info_txt[info_len] = 0;
}
static void type_info(void) {
    char buf[128];
    info_len = 0; info_pos = 0;
    info_add("Keychron V1 Max ANSI (USB 3434:0913)\n");
    const uint32_t *uid = (const uint32_t *)UID_BASE; /* STM32F401 96-bit unique ID */
    snprintf(buf, sizeof(buf), "Serial No: %08lX%08lX%08lX\n\n", (unsigned long)uid[2], (unsigned long)uid[1], (unsigned long)uid[0]);
    info_add(buf);
    info_add("VTKeymaps Firmware v" VIAL8_VERSION " (vial8), built " QMK_BUILDDATE "\n");
    info_add("QMK: vial-qmk " QMK_VERSION ", built " QMK_BUILDDATE "\n");
    snprintf(buf, sizeof(buf), "Vial: tapping %u ms, quick tap %u ms, flow tap %u ms, permissive hold %s, chordal hold %s\n\n",
             QS.tapping_term, QS.quick_tap_term, QS.flow_tap_term, QS_tapping_permissive_hold ? "on" : "off", QS_tapping_chordal_hold ? "on" : "off");
    info_add(buf);
    snprintf(buf, sizeof(buf), "Mac/Win Switch: %s (Cmd/Opt swap: %s)\n", is_mac() ? "Mac" : "Win", is_mac() != swap_inv ? "on" : "off");
    info_add(buf);
    transport_t t = get_transport();
    info_add(t == TRANSPORT_BLUETOOTH ? "Connectivity: Bluetooth\n" : t == TRANSPORT_P2P4 ? "Connectivity: 2.4 GHz\n" : "Connectivity: USB\n");
#if defined(LK_WIRELESS_ENABLE)
    if (t & TRANSPORT_WIRELESS) {
        snprintf(buf, sizeof(buf), "Battery: %u%%\n", battery_get_percentage());
        info_add(buf);
    }
#endif
    uint32_t m = timer_read32() / 60000;
    snprintf(buf, sizeof(buf), "Uptime: %lu h %lu min", (unsigned long)(m / 60), (unsigned long)(m % 60));
    info_add(buf); /* last line: no trailing break */
    info_timer = timer_read() + 50; /* called on V release */
}
static void info_task(void) {
    if ((info_pos >= info_len && !info_down) || (int16_t)(timer_read() - info_timer) < 0) return;
    info_timer = timer_read() + INFO_MS;
    uint8_t mods = get_mods();
    clear_mods(); clear_oneshot_mods(); clear_weak_mods();
    if (info_down) { unregister_code16(info_down); info_down = 0; set_mods(mods); send_keyboard_report(); return; }
    char c = info_txt[info_pos++];
    uint16_t kc;
    if (c == '\n') kc = S(KC_ENT);
    else {
        kc = pgm_read_byte(&ascii_to_keycode_lut[(uint8_t)c]);
        if (pgm_read_byte(&ascii_to_shift_lut[(uint8_t)c / 8]) & (1 << ((uint8_t)c % 8))) kc = S(kc);
    }
    register_code16(kc);
    info_down = kc;
    set_mods(mods);
}
bool process_record_user(uint16_t keycode, keyrecord_t *record) {
    {
        keypos_t kp = record->event.key;
        if (kp.row == 3 && kp.col == 7) { rst_j = record->event.pressed; rst_timer = timer_read(); }
        if (kp.row == 4 && kp.col == 2) { rst_z = record->event.pressed; rst_timer = timer_read(); }
    }
    if (keycode == BOOT_H) {
        boot_held = record->event.pressed;
        boot_timer = timer_read();
        return false;
    }
    if (keycode == FN_LOCK) {
        if (record->event.pressed) {
            fn_locked = !fn_locked;
            if (fn_locked) layer_on(FN); else layer_off(FN);
        }
        return false;
    }
    if (sym_open(keycode) && record->tap.count) {
        if (record->event.pressed) {
            if ((get_mods() | get_oneshot_mods()) & MOD_MASK_SHIFT) { dance_flush(); bracket(sym_open(keycode), 1); }
            else dance_press(sym_open(keycode));
        }
        return false;
    }
    if (keycode == ESC_CAP) {
        if (record->event.pressed) { esc_held = true; esc_fired = false; esc_timer = timer_read(); }
        else { esc_held = false; if (!esc_fired) tap_code(KC_ESC); }
        return false;
    }
    if (esc_held && record->event.pressed && !esc_fired) { esc_held = false; tap_code(KC_ESC); } /* Esc pressed then another key: it was a tap */
    if (rep_kc && (record->event.pressed || KEYEQ(record->event.key, rep_key))) rep_kc = 0;
    if (keycode == TG(NOMODS)) { /* Fn+Esc: tap toggles NoMods (on release), hold swaps the F-row */
        if (record->event.pressed) { frow_held = true; frow_timer = timer_read(); }
        else if (frow_held) {
            frow_held = false;
            if (nomods_paused) nomods_paused = false; /* already in NoMods: leave it */
            else layer_invert(NOMODS);
        }
        return false;
    }
    keypos_t k = record->event.key;
    /* Mac: only the bottom-row GUI/Alt keys swap (Ctrl Opt Cmd); home-row mods keep CGAS on both OSes. */
    if (is_mac() != swap_inv && (keycode == KC_LGUI || keycode == KC_LALT || keycode == KC_RGUI || keycode == KC_RALT)) {
        static const uint16_t swapped[] = {[KC_LGUI - KC_LCTL] = KC_LALT, [KC_LALT - KC_LCTL] = KC_LGUI,
                                           [KC_RGUI - KC_LCTL] = KC_RALT, [KC_RALT - KC_LCTL] = KC_RGUI};
        uint16_t s = swapped[keycode - KC_LCTL];
        if (record->event.pressed) register_code(s); else unregister_code(s);
        if (k.row == 5 && (k.col == 1 || k.col == 2)) { /* still feed the Fn+GUI+Alt detector below */
            if (k.col == 1) swap_k1 = record->event.pressed; else swap_k2 = record->event.pressed;
            if (swap_k1 && swap_k2 && IS_LAYER_ON(FN)) { swap_armed = true; swap_timer = timer_read(); }
            else { swap_armed = false; if (!swap_k1 && !swap_k2) swap_fired = false; }
        }
        return false;
    }
    if (k.row == 5 && (k.col == 1 || k.col == 2)) {
        if (k.col == 1) swap_k1 = record->event.pressed;
        else swap_k2 = record->event.pressed;
        if (swap_k1 && swap_k2 && IS_LAYER_ON(FN)) {
            swap_armed = true;
            swap_timer = timer_read();
        } else {
            swap_armed = false;
            if (!swap_k1 && !swap_k2) swap_fired = false;
        }
    }

    { /* Mac: Ctrl shortcuts from the keymap or knob become Cmd shortcuts */
        static uint16_t sent[4][2]; /* {keycode, sent} for keys held right now */
        uint16_t p = plat_kc(keycode);
        /* GUI combos from the keymap (e.g. Fn+Enter = GUI+Shift+X) would be turned into Alt by the
           Mac Alt/GUI swap, so send them directly too: register_code16 bypasses the swap. */
        bool gui_combo = is_mac() && IS_QK_MODS(keycode) && (QK_MODS_GET_MODS(keycode) & MOD_LGUI);
        if (record->event.pressed && (p != keycode || gui_combo)) {
            for (uint8_t i = 0; i < 4; i++)
                if (!sent[i][0]) { sent[i][0] = keycode; sent[i][1] = p; break; }
            register_code16(p);
            return false;
        }
        if (!record->event.pressed) {
            for (uint8_t i = 0; i < 4; i++)
                if (sent[i][0] == keycode) { unregister_code16(sent[i][1]); sent[i][0] = 0; return false; }
        }
    }

    if (keycode == M_VER) { if (!record->event.pressed) type_info(); return false; } /* types on release */
    if (!record->event.pressed) return true;

    if (keycode >= TD_PAREN && keycode <= TD_TAG &&
        ((get_mods() | get_oneshot_mods()) & MOD_MASK_SHIFT)) {
        dance_flush();
        bracket(keycode, 1);
        return false;
    }
    if (keycode == TD_QUOT) {
        if ((get_mods() | get_oneshot_mods()) & ~MOD_MASK_SHIFT) { dance_flush(); tap_code(KC_QUOT); return false; } /* Ctrl/Alt/GUI + ' stays a plain key */
        quot_shift = (get_mods() | get_oneshot_mods()) & MOD_MASK_SHIFT;
        dance_press(TD_QUOT);
        return false;
    }
    if ((keycode >= TD_PAREN && keycode <= TD_PASTE) || (keycode >= TDC_PAREN && keycode <= TDC_ANGLE)) {
        dance_press(keycode);
        return false;
    }
    dance_flush(); /* any other key resolves a pending dance first */

    if (keycode >= AC_FIRST && keycode <= AC_LAST) {
        const char *const *e = altcodes[keycode - AC_FIRST];
        if (is_mac()) { /* Alt codes are Windows-only: send the U.S. layout Option shortcut instead */
            uint16_t mk = maccodes[keycode - AC_FIRST];
            if (mk) {
                uint8_t held = get_mods();
                clear_mods();
                clear_oneshot_mods();
                tap_code16(mk);
                set_mods(held);
                send_keyboard_report();
            }
            return false;
        }
        bool shifted = (get_mods() | get_oneshot_mods()) & MOD_MASK_SHIFT;
        const char *digits = shifted && e[1] ? e[1] : e[0];
        send_altcode(digits);
        if (keycode == AC_BX_H) {
            rep_kc = keycode; rep_key = k; rep_digits = digits;
            rep_timer = timer_read(); rep_wait = REPEAT_DELAY;
        }
        return false;
    }
    switch (keycode) {
        case M_ANGLE:
            bracket(TD_ANGLE, ((get_mods() | get_oneshot_mods()) & MOD_MASK_SHIFT) ? 1 : 0);
            return false;
        case M_ARROW: SEND_STRING("=>"); return false;
    }
    return true;
}

static void caps_light_task(void);

void housekeeping_task_user(void) {
    caps_light_task();
    repeat_task();
    esc_cap_task();
    hold_tasks();
    info_task();
    /* Base layer is always 0: undo Keychron's Mac/Win default-layer swap (0 vs 2). */
    if (default_layer_state != 1UL) default_layer_set(1UL);

    if (dance_kc && timer_elapsed(dance_timer) >= dance_term(dance_kc)) dance_flush();

    /* Mac/Win switch: Mac swaps Alt/GUI (Ctrl Opt Cmd), Win restores. Fn+GUI+Alt still overrides until the next flip. */
    static int8_t last_mac = -1;
    bool mac = is_mac();
    if (mac != last_mac) {
        /* The Mac swap is done per key in process_record_user (bottom row only, so HRMs stay CGAS).
           A flip clears any Fn+GUI+Alt override. */
        if (keymap_config.swap_lalt_lgui || keymap_config.swap_ralt_rgui) {
            keymap_config.swap_lalt_lgui = false;
            keymap_config.swap_ralt_rgui = false;
            eeconfig_update_keymap(&keymap_config);
        }
        swap_inv = false;
        if (last_mac != -1) { swap_glow = true; swap_glow_timer = timer_read(); }
        last_mac = mac;
    }

    /* Fn+GUI+Alt (3 s) Alt/GUI swap override removed in v0.1_b1: the physical Win/Mac switch replaces it. */
    if (swap_glow && timer_elapsed(swap_glow_timer) >= SWAP_GLOW_MS) swap_glow = false;
}

/* ---------- Vial defaults (applied once after an EEPROM reset) ---------- */
#define V3_DEFAULTS_MAGIC 0x5633000CUL /* bump every build: a new build wipes Vial settings */ /* internal reset value, NOT the version (see VIAL8_VERSION); bump to reload keymap + settings */
void keyboard_post_init_user(void) {
    uint32_t stored = eeconfig_read_user();
    frow_media = (stored & FROW_BIT) != 0;
    stored &= ~FROW_BIT;
    if (stored != V3_DEFAULTS_MAGIC && stored != 0x56330004UL && stored != 0x56330005UL && stored != 0x56330006UL && stored != 0x56330007UL && stored != 0x56330008UL) { /* v0.8+ boards keep their lighting */
#ifdef RGB_MATRIX_ENABLE
        /* v0.6 default lighting: Solid Reactive Cross, teal, 60% brightness, 75% speed. */
        rgb_matrix_mode(RGB_MATRIX_SOLID_REACTIVE_CROSS);
        rgb_matrix_sethsv(RGB_MATRIX_DEFAULT_HUE, RGB_MATRIX_DEFAULT_SAT, RGB_MATRIX_DEFAULT_VAL);
        rgb_matrix_set_speed(RGB_MATRIX_DEFAULT_SPD);
#endif
    }
    if (stored != V3_DEFAULTS_MAGIC && stored != 0x56330002UL) { /* v0.4/v0.5 boards keep their Vial keymap */
        dynamic_keymap_reset(); /* load this build's keymap over the stored Vial copy */
        uint16_t term = 200, flow = 150;
        uint8_t  on   = 1;
        qmk_settings_set(7, &term, sizeof(term));   /* tapping term */
        qmk_settings_set(25, &term, sizeof(term));  /* quick tap term */
        qmk_settings_set(27, &flow, sizeof(flow));  /* flow tap term */
        qmk_settings_set(22, &on, sizeof(on));      /* permissive hold */
        qmk_settings_set(26, &on, sizeof(on));      /* chordal hold */
        if (frow_media) frow_exchange(); /* the reset restored F-keys first: apply the saved choice */
    }
    if (stored != V3_DEFAULTS_MAGIC) eeconfig_update_user(V3_DEFAULTS_MAGIC | (frow_media ? FROW_BIT : 0));
}

/* ---------- lighting ---------- */
#ifdef RGB_MATRIX_ENABLE
static const uint8_t layer_rgb[7][3] = {
    [BASE] = {0, 0, 0},     [FN] = {255, 255, 255}, [NAV] = {0, 255, 255}, [SYM] = {255, 0, 255},
    [OTHER] = {255, 255, 0}, [NOMODS] = {255, 0, 0}, [SPARE] = {255, 128, 0},
};

/* Per-key colour overrides drawn on top of the layer colour: {layer, row, col, colour}.
 * Matrix rows run top-down (0 = F-row, 5 = Space row). */
enum { C_W, C_B, C_G, C_Y, C_R, C_P };
static const uint8_t key_rgb[][3] = {[C_W] = {255, 255, 255}, [C_B] = {0, 0, 255}, [C_G] = {0, 255, 0}, [C_Y] = {255, 255, 0}, [C_R] = {255, 0, 0}, [C_P] = {160, 0, 255}};
static const uint8_t key_hl[][4] = {
    /* Symbols: bracket keys J K L , . */
    {SYM, 3, 7, C_W}, {SYM, 3, 8, C_W}, {SYM, 3, 9, C_W}, {SYM, 4, 9, C_W}, {SYM, 4, 10, C_W},
    /* Fn (explicit only). Esc, B, 4 white; 1 2 3 blue; Q W E R purple; J Z red. */
    {FN, 0, 0, C_W}, {FN, 4, 6, C_W}, {FN, 1, 4, C_W},
    {FN, 1, 1, C_B}, {FN, 1, 2, C_B}, {FN, 1, 3, C_B},
    {FN, 2, 1, C_P}, {FN, 2, 2, C_P}, {FN, 2, 3, C_P}, {FN, 2, 4, C_P},
    {FN, 3, 7, C_R}, {FN, 4, 2, C_R},
    /* Fn numpad: operators 8 9 0, P, Enter, ; ', / blue; Space M , . H K L U I O green (7 = Num Lock, drawn live) */
    {FN, 1, 8, C_B}, {FN, 1, 9, C_B}, {FN, 1, 10, C_B}, {FN, 2, 10, C_B}, {FN, 3, 13, C_B},
    {FN, 3, 10, C_B}, {FN, 3, 11, C_B}, {FN, 4, 11, C_B},
    {FN, 5, 6, C_G}, {FN, 4, 8, C_G}, {FN, 4, 9, C_G}, {FN, 4, 10, C_G},
    {FN, 3, 6, C_G}, {FN, 3, 8, C_G}, {FN, 3, 9, C_G}, {FN, 2, 7, C_G}, {FN, 2, 8, C_G}, {FN, 2, 9, C_G},
    /* Nav: G I J K L white; O U ; H blue; N M yellow; , . red; mouse: P - [ ] and 5 E R T yellow, 0 = red */
    {NAV, 3, 5, C_W}, {NAV, 2, 8, C_W}, {NAV, 3, 7, C_W}, {NAV, 3, 8, C_W}, {NAV, 3, 9, C_W},
    {NAV, 2, 9, C_B}, {NAV, 2, 7, C_B}, {NAV, 3, 10, C_B}, {NAV, 3, 6, C_B},
    {NAV, 4, 7, C_Y}, {NAV, 4, 8, C_Y}, {NAV, 4, 9, C_R}, {NAV, 4, 10, C_R},
    {NAV, 2, 10, C_Y}, {NAV, 1, 11, C_Y}, {NAV, 2, 11, C_Y}, {NAV, 2, 12, C_Y},
    {NAV, 1, 5, C_Y}, {NAV, 2, 3, C_Y}, {NAV, 2, 4, C_Y}, {NAV, 2, 5, C_Y},
    {NAV, 1, 10, C_R}, {NAV, 1, 12, C_R},
};
/* Keys left dark even though they do something on that layer: {layer, row, col}. */
static const uint8_t key_off[][3] = {
    /* Nav: Q W A S D F Z X C V B */
    {NAV, 2, 1}, {NAV, 2, 2}, {NAV, 3, 1}, {NAV, 3, 2}, {NAV, 3, 3}, {NAV, 3, 4},
    {NAV, 4, 2}, {NAV, 4, 3}, {NAV, 4, 4}, {NAV, 4, 5}, {NAV, 4, 6},
    /* Symbols: Q W E R T Y U [ ] A S D F */
    {SYM, 2, 1}, {SYM, 2, 2}, {SYM, 2, 3}, {SYM, 2, 4}, {SYM, 2, 5}, {SYM, 2, 6}, {SYM, 2, 7},
    {SYM, 2, 11}, {SYM, 2, 12}, {SYM, 3, 1}, {SYM, 3, 2}, {SYM, 3, 3}, {SYM, 3, 4},
};
static bool is_off(uint8_t layer, uint8_t r, uint8_t c) {
    for (uint8_t i = 0; i < sizeof(key_off) / sizeof(key_off[0]); i++)
        if (key_off[i][0] == layer && key_off[i][1] == r && key_off[i][2] == c) return true;
    return false;
}

static void set_led_scaled(uint8_t led, const uint8_t c[3], uint8_t led_min, uint8_t led_max) {
    if (led == NO_LED || led < led_min || led >= led_max) return;
    uint8_t v = rgb_matrix_get_val();
    if (v < 96) v = 96; /* stay visible at low brightness */
    rgb_matrix_set_color(led, (uint16_t)c[0] * v / 255, (uint16_t)c[1] * v / 255, (uint16_t)c[2] * v / 255);
}

/* Caps Lock (from the computer) or Caps Word (Symbols + Space, inside the keyboard). */
static bool caps_active(void) {
    return host_keyboard_led_state().caps_lock || is_caps_word_on();
}

/* With the backlight off the indicator hook below doesn't run and the LEDs are flushed only once,
   so draw and flush the green Caps key from here, waking the LED driver if it is powered down. */
static void caps_light_task(void) {
#ifdef RGB_MATRIX_ENABLE
    static bool shown;
    if (rgb_matrix_is_enabled()) { shown = false; return; } /* the hook below draws it */
    if (rgb_matrix_get_suspend_state()) return;             /* computer asleep */
    uint8_t led = g_led_config.matrix_co[3][0];
    if (caps_active()) {
        if (rgb_matrix_is_driver_shutdown()) rgb_matrix_driver_exit_shutdown();
        set_led_scaled(led, key_rgb[C_G], 0, RGB_MATRIX_LED_COUNT);
        rgb_matrix_update_pwm_buffers(); /* sends only if something changed */
        shown = true;
    } else if (shown) {
        rgb_matrix_set_color(led, 0, 0, 0);
        rgb_matrix_update_pwm_buffers();
        if (rgb_matrix_driver_allow_shutdown()) rgb_matrix_driver_shutdown();
        shown = false;
    }
#endif
}

bool rgb_matrix_indicators_advanced_user(uint8_t led_min, uint8_t led_max) {
    /* Layer indicator: always on (the Mac/Win switch now picks the platform). */
    {
        uint8_t layer = get_highest_layer(layer_state);
        if (layer == NOMODS) {
            set_led_scaled(g_led_config.matrix_co[0][0], layer_rgb[NOMODS], led_min, led_max);
        } else if (layer != BASE) {
            for (uint8_t r = 0; r < MATRIX_ROWS; r++) {
                for (uint8_t c = 0; c < MATRIX_COLS; c++) {
                    uint16_t kc = keymap_key_to_keycode(layer, (keypos_t){.row = r, .col = c});
                    if (kc <= KC_TRNS) continue;
                    if (layer == FN || is_off(layer, r, c)) continue; /* Fn: explicit highlights only */
                    set_led_scaled(g_led_config.matrix_co[r][c], layer_rgb[layer], led_min, led_max);
                }
            }
            for (uint8_t i = 0; i < sizeof(key_hl) / sizeof(key_hl[0]); i++) {
                if (key_hl[i][0] == layer) set_led_scaled(g_led_config.matrix_co[key_hl[i][1]][key_hl[i][2]], key_rgb[key_hl[i][3]], led_min, led_max);
            }
            /* Fn: number-row 7 is Num Lock: yellow when on, red when off. */
            if (layer == FN) set_led_scaled(g_led_config.matrix_co[1][7], key_rgb[host_keyboard_led_state().num_lock ? C_Y : C_R], led_min, led_max);
        }
    }
    /* F-row swap: steady green Esc while media keys come first; 3 blinks across F1-F12 on a change. */
    {
        static const uint8_t green[3] = {0, 255, 0}, blue[3] = {0, 0, 255};
        if (frow_media && get_highest_layer(layer_state) != NOMODS) set_led_scaled(g_led_config.matrix_co[0][0], green, led_min, led_max);
        if (frow_glow && (timer_elapsed(frow_glow_timer) / FROW_BLINK_MS) % 2 == 0) {
            for (uint8_t c = 1; c <= 12; c++) set_led_scaled(g_led_config.matrix_co[0][c], frow_media ? green : blue, led_min, led_max);
        }
    }
    /* Caps Lock on: Esc (hold-to-toggle key) glows white until it is turned off. */
    if (host_keyboard_led_state().caps_lock) {
        set_led_scaled(g_led_config.matrix_co[0][0], key_rgb[C_W], led_min, led_max);
    }
    /* Caps Lock or Caps Word: the Caps key is green. Keychron draws its own white Caps Lock light
       just before the last LED batch, so draw in the last batch, outside its limits, to win. */
    if (led_max >= RGB_MATRIX_LED_COUNT && caps_active()) {
        set_led_scaled(g_led_config.matrix_co[3][0], key_rgb[C_G], 0, RGB_MATRIX_LED_COUNT);
    }
    /* Mac mode: the bottom-row key that sends Cmd stays white (persistent mode light). */
    if (is_mac() && !swap_glow) set_led_scaled(g_led_config.matrix_co[5][swap_inv ? 1 : 2], key_rgb[C_W], led_min, led_max);
    /* After an OS flip or Alt/GUI swap, for 5 s: the key now sending GUI glows amber, and Del blinks
       3x white (now Mac) or 2x blue (now Win). */
    if (swap_glow) {
        static const uint8_t amber[3] = {255, 160, 0};
        bool mac = is_mac();
        set_led_scaled(g_led_config.matrix_co[5][(mac != swap_inv) ? 2 : 1], amber, led_min, led_max);
        uint16_t t = timer_elapsed(swap_glow_timer);
        if (t < (mac ? 6 : 4) * SWAP_BLINK_MS && (t / SWAP_BLINK_MS) % 2 == 0) {
            set_led_scaled(g_led_config.matrix_co[0][13], key_rgb[mac ? C_W : C_B], led_min, led_max);
        }
    }
    /* Fn+- hold: the - key breathes red, faster as the 3 s hold runs out */
    if (boot_held) {
        uint16_t el = timer_elapsed(boot_timer);
        uint8_t  ph = (uint8_t)((uint32_t)el * (el < 1500 ? 256 : 512) / 1000);
        uint8_t  v  = 40 + scale8(sin8(ph - 64), 215);
        uint8_t  i  = g_led_config.matrix_co[1][11];
        if (i >= led_min && i < led_max) rgb_matrix_set_color(i, v, 0, 0);
    }
    return true;
}
#endif
