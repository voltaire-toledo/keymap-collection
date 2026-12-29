# Keymaps site

Serve docs and open / for the main site. The former /play/ address redirects there. Open design/preview.html directly for the offline build. The entry template is docs/index.html. Keep docs/js/config and docs/js/layers for the exporter and classic site at /legacy.html.
Run `python scripts/play-build.py` from the repo root with Python 3.10+ and Node 22.13+ to refresh both outputs.

## Data

The browser fetches the JSON URL in body[data-endpoint]. A future API can return the same schemaVersion 1 object. The offline build embeds a snapshot and makes no API requests.

Each board has ordered positions and profiles. Each profile has ordered layers. Layer keys match positions by index. Base is first. A transparent key inherits Base. A binding can include src (firmware expression), t (tap), h (hold), sh (shifted legend), n (note), doubleTap (inspector text and double-tap badge), variant (alternate output), characters (names, uses, and encoding values for character outputs), and led (layer indicator color). Demo and combo layer indexes are zero-based.

The exporter reads the current vial8 source and the B1 Pro candidate selected by `firmware/zmk/b1_pro/VERSION`, including its macOS overrides. It compares B1 bindings against v0.24 before reusing classic legends. Downloads are pinned separately by checksum. The original geometry and B1 display labels come from the reference modules. Review scripts/keymap-guide.json and the Python platform and lighting rules when updating firmware. Combo descriptions include explicitly marked candidate features. The LED view simulates layer indicators only.

## Typography and hierarchy

Use the upright custom wordmark and upright sans-serif headings. No eyebrow labels above headings and no italic serif headings. Keep the keyboard visible and give legends priority over decorative text. Check F1, F11, I, l, 1, O, 0 and punctuation at desktop and mobile widths. Explain modifier names next to the board.

V1 Max layer lights follow the firmware rules in `keymap.c` (layer colour on every non-transparent key, plus the per-key overrides). `previewLights` in `scripts/keymap-guide.json` can override a layer for the site only; it is empty so the preview matches the keyboard. The V1 Max and B1 Pro candidate previews both combine Function and Numpad in one layer.

B1 Pro and V1 Max demos and combos use firmware layer names. The exporter resolves them to indexes when building the JSON.
