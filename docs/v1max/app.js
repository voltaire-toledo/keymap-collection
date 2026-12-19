import { V1MAX } from "./data.js";

const U = 56;          // px per key unit
const PAD = 3;         // gap inside each unit
const NS = "http://www.w3.org/2000/svg";
const $ = (id) => document.getElementById(id);
const hex4 = (n) => "0x" + n.toString(16).toUpperCase().padStart(4, "0");
const esc = (s) => String(s).replace(/[&<>"]/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]));

function setTheme(dark) {
  document.documentElement.classList.toggle("dark", dark);
  document.documentElement.classList.toggle("light", !dark);
  document.body.classList.toggle("dark", dark);
  document.body.classList.toggle("light", !dark);
  const label = dark ? "Switch to light mode" : "Switch to dark mode";
  $("theme").title = label;
  $("theme").setAttribute("aria-label", label);
}
try { setTheme(localStorage.getItem("voltol-themes") === "1"); }
catch { setTheme(false); }
$("theme").onclick = () => {
  const dark = !document.body.classList.contains("dark");
  setTheme(dark);
  try { localStorage.setItem("voltol-themes", dark ? "1" : "0"); } catch {}
};
window.addEventListener("storage", (event) => {
  if (event.key === "voltol-themes") setTheme(event.newValue === "1");
});

const geo = V1MAX.geometry;
const layers = V1MAX.layers;
const byNum = Object.fromEntries(layers.map((l) => [l.num, l]));
let current = Number(location.hash.slice(1)) || 0;
if (!byNum[current]) current = 0;
let selected = null;   // key index
let live = null;       // { keymap, encoder } read from the keyboard

/* ---------- tabs ---------- */
function renderTabs() {
  const nav = $("tabs");
  nav.replaceChildren(...layers.map((l) => {
    const b = document.createElement("button");
    b.type = "button";
    b.style.setProperty("--lc", l.color);
    b.innerHTML = `<span class="n">${l.num}</span><span class="dot" style="background:${l.color}"></span>${esc(l.name)}`;
    b.classList.toggle("active", l.num === current);
    if (live && layerMismatches(l).length) b.classList.add("bad");
    b.onclick = () => { current = l.num; selected = null; history.replaceState(null, "", "#" + l.num); render(); };
    return b;
  }));
}

/* ---------- board ---------- */
function liveHex(layer, i) {
  if (!live) return null;
  const [r, c] = geo[i].m;
  return live.keymap[layer.num][r][c];
}
function layerMismatches(layer) {
  return layer.keys.map((k, i) => ({ k, i, got: liveHex(layer, i) })).filter((x) => x.got !== null && x.got !== x.k.hex);
}

function renderBoard() {
  const layer = byNum[current];
  const base = byNum[0];
  const svg = $("board");
  const maxX = Math.max(...geo.map((g) => g.x + g.w));
  const maxY = Math.max(...geo.map((g) => g.y + g.h));
  svg.setAttribute("viewBox", `0 0 ${maxX * U} ${maxY * U}`);
  svg.style.setProperty("--lc", layer.color);
  const showHex = $("show-hex").checked, showSrc = $("show-src").checked, ghost = $("show-trans").checked;

  const frag = document.createDocumentFragment();
  geo.forEach((g, i) => {
    const k = layer.keys[i];
    const trans = k.src === "_______";
    const x = g.x * U + PAD, y = g.y * U + PAD, w = g.w * U - 2 * PAD, h = g.h * U - 2 * PAD;
    const el = document.createElementNS(NS, "g");
    el.classList.add("k");
    if (trans) el.classList.add("trans");
    else if (current !== 0) el.classList.add("lit");
    if (i === selected) el.classList.add("sel");
    const got = liveHex(layer, i);
    if (got !== null) el.classList.add(got === k.hex ? "ok" : "mismatch");

    const rect = document.createElementNS(NS, "rect");
    Object.entries({ x, y, width: w, height: h, rx: 6 }).forEach(([a, v]) => rect.setAttribute(a, v));
    el.append(rect);

    const tapText = trans ? (ghost && current !== 0 ? base.keys[i].t : "▽") : k.t;
    const t = (cls, s, ty) => {
      const e = document.createElementNS(NS, "text");
      e.setAttribute("class", cls); e.setAttribute("x", x + w / 2); e.setAttribute("y", ty);
      e.textContent = s; el.append(e); return e;
    };
    const tap = t("tap", tapText, y + h * (k.h ? 0.42 : 0.52));
    if (!trans && k.icon === "lock") {
      /* Monochrome padlock drawn to the left of the label (uses the text colour). */
      tap.setAttribute("x", x + w / 2 + 7);
      const ly = y + h * 0.52 - 7, lx = x + w / 2 - [...tapText].length * 3.4 - 6;
      const lock = document.createElementNS(NS, "path");
      lock.setAttribute("class", "glyph");
      lock.setAttribute("d", `M${lx + 2},${ly + 5} v-2 a3,3 0 0 1 6,0 v2 M${lx},${ly + 5} h10 v7 h-10 z`);
      lock.setAttribute("fill", "none"); lock.setAttribute("stroke-width", "1.4");
      el.append(lock);
    }
    if ([...tapText].length > 5) tap.style.fontSize = Math.max(9, Math.min(15, (w / [...tapText].length) * 1.5)) + "px";
    if (k.h) t("hold", k.h, y + h * 0.8);
    if (showHex) t("hex", hex4(k.hex ?? 0), y + 8);
    else if (showSrc && !trans) {
      const s = t("src", k.src, y + 8);
      if (k.src.length > 9) s.style.fontSize = Math.max(5, (w / k.src.length) * 1.6) + "px";
    }

    const title = document.createElementNS(NS, "title");
    title.textContent = `${k.src}${k.n ? " — " + k.n : ""}`;
    el.append(title);
    el.addEventListener("click", () => { selected = i; render(); });
    frag.append(el);
  });
  svg.replaceChildren(frag);

  const e = layer.encoder;
  const encLive = live ? live.encoder[layer.num] : null;
  const encMark = (side, idx) => {
    if (!encLive) return "";
    return encLive[idx] === e[side].hex ? " ✅" : ` <span class="mm">board ${hex4(encLive[idx])}</span>`;
  };
  $("knob").innerHTML = `Knob: ↺ <b>${esc(e.ccw.t || "▽")}</b> <code>${esc(e.ccw.src)}</code>${encMark("ccw", 0)}
    · ↻ <b>${esc(e.cw.t || "▽")}</b> <code>${esc(e.cw.src)}</code>${encMark("cw", 1)}
    · press = <b>${esc(layer.keys[geo.findIndex((g) => g.m[0] === 0 && g.m[1] === 15)].t || "▽")}</b>`;
}

/* ---------- inspector ---------- */
function renderInspector() {
  const box = $("inspector");
  if (selected === null) { box.innerHTML = `<h3>Key</h3><p class="muted">Click a key.</p>`; return; }
  const layer = byNum[current];
  const k = layer.keys[selected];
  const [r, c] = geo[selected].m;
  const got = liveHex(layer, selected);
  const stack = layers.filter((l) => l.keys[selected].src !== "_______")
    .map((l) => `<span class="swatch" style="background:${l.color}"></span>${l.num} ${esc(l.keys[selected].t)}`).join("");
  box.innerHTML = `<h3>Key · layer ${layer.num} ${esc(layer.name)}</h3>
    <dl>
      <dt>Does</dt><dd>${esc(k.n || k.t || "—")}</dd>
      <dt>QMK</dt><dd><code>${esc(k.src)}</code></dd>
      <dt>Vial shows</dt><dd><code>${hex4(k.hex ?? 0)}</code></dd>
      ${got !== null ? `<dt>Board</dt><dd><code>${hex4(got)}</code> ${got === k.hex ? "✅ match" : '<span class="mm">MISMATCH</span>'}</dd>` : ""}
      <dt>Matrix</dt><dd>row ${r}, col ${c} <span class="muted">(Vial key ${r},${c})</span></dd>
      <dt>All layers</dt><dd>${stack || "—"}</dd>
    </dl>`;
}

function render() {
  const layer = byNum[current];
  $("layer-title").textContent = `${layer.num} · ${layer.name}`;
  $("layer-desc").textContent = layer.desc;
  renderTabs(); renderBoard(); renderInspector();
}

$("led-legend").innerHTML = layers.filter((l) => l.num !== 0)
  .map((l) => `<span class="swatch" style="background:${l.color}"></span>${esc(l.name)}`).join("") +
  " · keys bound on the active layer light in its color (Gaming: Esc only).";
["show-hex", "show-src", "show-trans"].forEach((id) => $(id).addEventListener("change", render));

/* ---------- WebHID verify ---------- */
async function readKeyboard() {
  const status = $("verify-status");
  if (!("hid" in navigator)) { status.textContent = "WebHID is not available in this browser. Use Chrome or Edge."; return; }
  const btn = $("connect");
  btn.disabled = true;
  try {
    const [dev] = await navigator.hid.requestDevice({ filters: [{ vendorId: 0x3434, productId: 0x0913, usagePage: 0xff60, usage: 0x61 }] });
    if (!dev) { status.textContent = "No device chosen."; return; }
    if (!dev.opened) await dev.open();
    const q = (bytes) => new Promise((resolve, reject) => {
      const t = setTimeout(() => { dev.removeEventListener("inputreport", on); reject(new Error("timeout")); }, 1000);
      const on = (e) => { clearTimeout(t); dev.removeEventListener("inputreport", on); resolve(new Uint8Array(e.data.buffer)); };
      dev.addEventListener("inputreport", on);
      const buf = new Uint8Array(32); buf.set(bytes);
      dev.sendReport(0, buf).catch(reject);
    });
    const layerCount = (await q([0x11]))[1];
    const km = [];
    for (let l = 0; l < 8; l++) {
      status.textContent = `Reading layer ${l + 1} of 8…`;
      const rows = [];
      for (let r = 0; r < 6; r++) {
        const cols = [];
        for (let c = 0; c < 16; c++) { const x = await q([0x04, l, r, c]); cols.push((x[4] << 8) | x[5]); }
        rows.push(cols);
      }
      km.push(rows);
    }
    const enc = [];
    for (let l = 0; l < 8; l++) { const x = await q([0xfe, 0x03, l, 0]); enc.push([(x[0] << 8) | x[1], (x[2] << 8) | x[3]]); }
    await dev.close();
    live = { keymap: km, encoder: enc };

    const bad = layers.flatMap((l) => layerMismatches(l).map((m) => ({ l, ...m })));
    const encBad = layers.filter((l) => enc[l.num][0] !== l.encoder.ccw.hex || enc[l.num][1] !== l.encoder.cw.hex);
    status.innerHTML = (bad.length || encBad.length || layerCount !== 8)
      ? `<span class="mm">${bad.length} key(s) and ${encBad.length} knob layer(s) differ${layerCount !== 8 ? `, layer count ${layerCount}` : ""}.</span><br>` +
        bad.slice(0, 20).map((b) => `L${b.l.num} ${esc(b.l.name)} r${geo[b.i].m[0]}c${geo[b.i].m[1]}: page <code>${hex4(b.k.hex)}</code> (${esc(b.k.src)}) · board <code>${hex4(b.got)}</code>`).join("<br>") +
        (bad.length > 20 ? "<br>…" : "") + "<br>Red marks a difference from this reference. Check for Vial edits or a different firmware build."
      : `✅ All ${layers.length * geo.length} keys and ${layers.length} knob layers match this page. Layer count ${layerCount}.`;
    render();
  } catch (err) {
    status.textContent = `Failed: ${err.message}. Is Vial (or another app) still open?`;
  } finally {
    btn.disabled = false;
  }
}
$("connect").addEventListener("click", readKeyboard);

render();
