const board = document.querySelector(".board-wrap, #board");
const viewport = document.createElement("div");
viewport.className = "viewport";
const tools = document.createElement("div");
tools.className = "tools";
tools.textContent = "Select a key to inspect its bindings.";
const lens = document.createElement("button");
lens.className = "lens";
lens.textContent = "Enlarge keys";
lens.type = "button";
tools.append(lens);
board.before(tools, viewport);
viewport.append(board);
lens.addEventListener("click", () => {
  const zoom = viewport.classList.toggle("zoom");
  lens.textContent = zoom ? "Fit keyboard" : "Enlarge keys";
  viewport.scrollLeft = 0;
  if (zoom) {
    viewport.querySelector(".selected, .sel")?.scrollIntoView({block:"nearest", inline:"center"});
  }
});

// Keep one tab stop per board. Both renderers replace SVG nodes on layer changes.
const surface = document.querySelector("#overlay, #board");
const keys = () => [...surface.querySelectorAll(".key, .k")];
let cursor = 0;
function prepareKeys() {
  const list = keys();
  if (cursor >= list.length) cursor = 0;
  list.forEach((key, i) => {
    key.tabIndex = i === cursor ? 0 : -1;
    key.setAttribute("role", "button");
    key.setAttribute("aria-label", key.textContent.trim() || "Key " + (i + 1));
  });
}
new MutationObserver(prepareKeys).observe(surface, {childList:true, subtree:true});
prepareKeys();
surface.addEventListener("keydown", event => {
  const key = event.target.closest(".key, .k");
  if (!key) return;
  const list = keys();
  cursor = list.indexOf(key);
  if (event.key === "Enter" || event.key === " ") {
    event.preventDefault();
    key.dispatchEvent(new MouseEvent("click", {bubbles:true}));
    keys()[cursor]?.focus({preventScroll:true});
    return;
  }
  const step = {ArrowLeft:-1, ArrowRight:1}[event.key];
  if (!step) return;
  event.preventDefault();
  key.tabIndex = -1;
  cursor = (cursor + step + list.length) % list.length;
  list[cursor].tabIndex = 0;
  list[cursor].focus();
});

surface.addEventListener("focusin", event => {
  if (event.target.matches(":focus-visible")) {
    tools.firstChild.textContent = "← → to move · Enter to inspect";
  }
});
surface.addEventListener("focusout", () => {
  tools.firstChild.textContent = "Select a key to inspect its bindings.";
});

// Briefly illuminate newly mapped keys when changing layers.
function revealLayer() {
  if (matchMedia("(prefers-reduced-motion: reduce)").matches) return;
  requestAnimationFrame(() => {
    const mapped = surface.querySelectorAll(".k.lit rect, .key:not(.inert) .key-cover");
    mapped.forEach((cap, i) => cap.animate(
      [{filter:"brightness(1.45)"}, {filter:"brightness(1)"}],
      {duration:260, delay:Math.min(i * 3, 150), easing:"ease-out"}
    ));
  });
}
document.addEventListener("click", event => {
  if (event.target.closest(".layer-btn, .tabs button")) revealLayer();
});
document.querySelector("#mobile-layer-select")?.addEventListener("change", revealLayer);
