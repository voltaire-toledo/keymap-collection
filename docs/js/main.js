/* ======================================================================
   VT Keymaps - Main Application Bootstrap & ES Module Entry Point
   ====================================================================== */
import { GRID_B1PRO } from "./config/grid_b1pro.js";
import { GRID_V1MAX, V1MAX_VIEWBOX } from "./config/grid_v1max.js";
import { B1PRO_MAC_LAYERS } from "./layers/b1pro_mac_layers.js";
import { B1PRO_WIN_LAYERS } from "./layers/b1pro_win_layers.js";
import { V1MAX_LAYERS } from "./layers/v1max_layers.js";
import { initUI } from "./engine/ui.js";

/**
 * Per-keyboard data. Keys are catalog ids (config/catalog.js).
 * Keyboards missing here show the "Coming Soon" card.
 */
const BOARDS = {
  b1pro: {
    layers: Object.freeze({ ...B1PRO_MAC_LAYERS, ...B1PRO_WIN_LAYERS }),
    grid: GRID_B1PRO,
    viewBox: "0 0 388 173",
    art: true,
  },
  v1max: {
    layers: Object.freeze(V1MAX_LAYERS),
    grid: GRID_V1MAX,
    viewBox: V1MAX_VIEWBOX,
    art: false,
    groups: [{ name: "vial8 v0.8", platform: "any" }],
    switchText: () => "Mac/Win switch: Mac = Alt/GUI swapped + Cmd shortcuts · Win = Ctrl shortcuts (layers do not change)",
  },
};

// Bootstrap application on DOM ready
document.addEventListener("DOMContentLoaded", () => {
  initUI(BOARDS);
});
