"""Exercise the patched ZMK selector against the compiled device tree on a host."""
from pathlib import Path
import re
import subprocess
import tempfile

source = Path("app/src/keymap.c").read_text()
tree = Path("build/b1pro/zephyr/zephyr.dts").read_text()
overlay = tree.split("mac_overrides: mac_overrides {")[1].split("};")[0]
indices = re.findall("0x[0-9a-f]+", overlay.split("positions =")[1].split(";")[0])
NO = len(indices) // 2
assert len(indices) % 2 == 0 and len(set(zip(indices[::2], indices[1::2]))) == NO
assert len(re.findall(r"layer_\w+ \{", tree.split("keymap {")[-1].split("mac_overrides:")[0])) == 7
# Use unique token IDs in place of Zephyr device pointers. The actual position
# handler and binding resolver below are taken from the patched build tree.
test = """
#include <stdbool.h>
#include <stddef.h>
#define LOG_DBG(...)
#define LOG_ERR(...)
#include <stdint.h>
#include <assert.h>
#include <errno.h>
#include "b1_layers.h"
#define ARRAY_SIZE(a) (sizeof(a)/sizeof(a[0]))
#define BIT(n) (1u << (n))
#define ZMK_KEYMAP_LAYERS_LEN 7
#define ZMK_KEYMAP_LEN 82
struct zmk_behavior_binding { int id; };
static struct zmk_behavior_binding zmk_keymap[7][82], mac_overrides[""" + str(NO) + """];
static unsigned _zmk_keymap_layer_state, zmk_keymap_active_behavior_layer[82];
static int _zmk_keymap_layer_default, seen;
static uint8_t mac_positions[] = {""" + ",".join(indices) + """};
""" + source[source.index("static bool windows_mode;"):source.index("#define MAC_OVERRIDES")] + source[
    source.index("static struct zmk_behavior_binding resolve_binding"):source.index("static const char *zmk_keymap_layer_names")
] + """
bool zmk_keymap_layer_active_with_state(int layer, unsigned state) {
    return !layer || (state & (1u << layer));
}
int zmk_keymap_apply_position_state(int src, int layer, unsigned pos, bool down, int64_t time) {
    seen = resolve_binding(layer, pos).id;
    return 0;
}
""" + source[source.index("int zmk_keymap_position_state_changed"):source.index("#if ZMK_KEYMAP_HAS_SENSORS", source.index("int zmk_keymap_position_state_changed"))] + """
#define EVENT(p,down) assert(zmk_keymap_position_state_changed(0,p,down,0)==0)
int main(void) {
    int mac[7][82];
    for(int l=0;l<7;l++) for(int p=0;p<82;p++)
        mac[l][p]=zmk_keymap[l][p].id=100*l+p;
    for(int i=0;i<""" + str(NO) + """;i++)
        mac[mac_positions[2*i]][mac_positions[2*i+1]]=mac_overrides[i].id=1000+i;
    for(int win=0;win<2;win++) for(int swap=0;swap<2;swap++)
    for(int l=0;l<7;l++) for(int p=0;p<82;p++) {
        if(p==77) continue;
        _zmk_keymap_layer_state=1u<<l;
        fn_exchange_flag_mac=win?!swap:swap;
        fn_exchange_flag_win=win?swap:!swap;
        EVENT(77,win);
        EVENT(p,true);
        int row=l;
        if(swap && p>=1 && p<=12 && (l==LYR_FN || l==LYR_BASE))
            row=l==LYR_FN?LYR_BASE:LYR_FN;
        int expected=win?100*row+p:mac[row][p];
        assert(seen==expected);
        EVENT(77,!win);
        assert(_zmk_keymap_layer_state==(1u<<l));
        _zmk_keymap_layer_state=0;
        seen=-1;
        EVENT(p,false);
        assert(seen==expected);
    }
}
"""
with tempfile.TemporaryDirectory() as tmp:
    exe = Path(tmp) / "test"
    subprocess.run(["gcc", "-Iapp/include", "-x", "c", "-", "-o", exe], input=test, text=True, check=True)
    subprocess.run([exe], check=True)
print(f"Shared layers passed {4 * 7 * 81:,} press/switch/release cases.")
