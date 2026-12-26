"""Build the README layer-stack image from screenshots of the live keymap site.

Usage: python scripts/build-readme-art.py [site-url]
Needs Playwright (uses the installed Chrome) and Pillow.
"""
import base64
import io
import random
import sys
from pathlib import Path

from PIL import Image
from playwright.sync_api import sync_playwright

SITE = sys.argv[1] if len(sys.argv) > 1 else "https://keymaps.voltol.com/"
OUT_DIR = Path(__file__).resolve().parent.parent / "assets" / "readme"
# Per board: output file, site button, badge, and layers as
# (site layer index, name, how to reach it), top of the stack first
BOARDS = [
    ("layers.webp", "V1 Max", ("Vial ready", "QMK + Vial firmware"), [
        (0, "Base", "always on"),
        (1, "Function", "hold Fn or Caps"),
        (2, "Navigation", "hold Space"),
        (3, "Symbols", "hold G or H"),
        (4, "Other", "hold Z or /"),
    ]),
    ("layers-b1pro.webp", "B1 Pro", ("ZMK powered", "Flashes over UF2"), [
        (0, "Base", "always on"),
        (6, "Function", "hold or tap Fn"),
        (5, "Numpad", "hold Caps"),
        (3, "Navigation", "hold Space or \\"),
        (4, "Symbols", "hold G or H"),
        (2, "Other", "hold Z"),
    ]),
]
# Site colorways, shuffled over the layers of boards that offer them (B1 Pro).
# Change the seed for a different mix.
FINISHES = ["Porcelain", "Graphite", "Marine", "Sage", "Retro Red", "Retro Blue"]
SEED = 7
# board width, vertical distance between layers, and stage width, in CSS px
W, STEP, STAGE_W = 900, 176, 1200


def data_url(png):
    return "data:image/png;base64," + base64.b64encode(png).decode()


def build(browser, filename, board_name, badge, layers):
    page = browser.new_page(viewport={"width": 1440, "height": 1000}, device_scale_factor=2)
    page.goto(SITE, wait_until="networkidle")
    page.get_by_role("button", name=board_name, exact=True).click()
    page.wait_for_timeout(700)
    board = page.locator("button.cap").first.locator("..")
    # Clear the page behind the board so its rounded corners stay transparent
    board.evaluate("""e => { for (let n = e.parentElement; n; n = n.parentElement)
        n.style.setProperty('background', 'transparent', 'important'); }""")
    size = board.bounding_box()
    height = round(W * size["height"] / size["width"])
    stage_height = STEP * (len(layers) - 1) + height + 120
    shots = []
    colorways = random.Random(SEED).sample(FINISHES, len(FINISHES))
    swatches = page.locator("#colors button")
    has_colorways = swatches.first.is_visible()
    for position, (index, name, how) in enumerate(layers):
        if has_colorways:
            finish = colorways[position % len(colorways)]
            page.locator(f'#colors button[title="{finish}"]').click()
            print(f"  {name}: {finish}")
        page.click(f'button[data-layer="{index}"]')
        page.mouse.move(0, 0)
        page.evaluate("document.activeElement.blur()")
        page.wait_for_timeout(700)
        shots.append((name, how, data_url(board.screenshot(animations="disabled", omit_background=True))))
    radius = board.evaluate("e => getComputedStyle(e).borderRadius")

    plates, labels = [], []
    for i, (name, how, url) in enumerate(shots):
        top = 40 + i * STEP
        plates.append(f'<img src="{url}" style="top:{top}px;z-index:{len(shots) - i}">')
        labels.append(f'<div class="label" style="top:{top + height / 2 - 52}px"><b>{name}</b><span>{how}</span></div>')

    stage = browser.new_page(viewport={"width": STAGE_W, "height": stage_height}, device_scale_factor=1.6)
    stage.set_content(f"""<!doctype html><style>
      html,body{{margin:0;background:transparent}}
      img{{position:absolute;left:30px;width:{W}px;height:{height}px;border-radius:{radius};
          transform:perspective(2600px) rotateX(52deg) rotateZ(-17deg);
          filter:drop-shadow(-2px 3px 0 #8d8b84) drop-shadow(-3px 5px 0 #55544f)
                 drop-shadow(-3px 5px 0 #2b2b29) drop-shadow(-10px 18px 18px rgba(0,0,0,.3))}}
      .label{{position:absolute;right:8px;width:190px;padding:11px 16px;border-radius:12px;
          background:#1f1e1c;
          font:16px 'Segoe UI',sans-serif;color:#cfccc4;z-index:20}}
      .label b{{display:block;font-size:22px;color:#fff}}
      .vial{{top:34px;background:#c2410c;color:#fff}}
      .vial b{{font-size:28px;line-height:1.15;margin-bottom:4px}}
    </style>{''.join(plates)}{''.join(labels)}<div class="label vial"><b>{badge[0]}</b><span>{badge[1]}</span></div>""", wait_until="load")
    png = stage.screenshot(omit_background=True)
    stage.close()
    page.close()

    image = Image.open(io.BytesIO(png))
    image = image.crop(image.getbbox())
    out = OUT_DIR / filename
    image.save(out, "WEBP", quality=90, method=6)
    print(out, image.size, out.stat().st_size // 1024, "KB")


with sync_playwright() as p:
    browser = p.chromium.launch(channel="chrome")
    for config in BOARDS:
        build(browser, *config)
    browser.close()
