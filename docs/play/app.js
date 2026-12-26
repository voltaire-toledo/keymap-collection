function setTheme(dark) {
  document.documentElement.classList.toggle("dark", dark);
  document.documentElement.classList.toggle("light", !dark);
  document.body.classList.toggle("dark", dark);
  document.body.classList.toggle("light", !dark);
  const label = dark ? "Switch to light mode" : "Switch to dark mode";
  const button = document.getElementById("theme");
  button.title = label;
  button.setAttribute("aria-label", label);
}

let savedDark = false;
try { savedDark = localStorage.getItem("voltol-themes") === "1"; } catch {}
setTheme(savedDark);
document.getElementById("theme").onclick = () => {
  const dark = !document.body.classList.contains("dark");
  setTheme(dark);
  try { localStorage.setItem("voltol-themes", dark ? "1" : "0"); } catch {}
};

async function loadPayload() {
  const inline = document.getElementById("keymaps-data");
  if (inline) return JSON.parse(inline.textContent);
  const response = await fetch(document.body.dataset.endpoint);
  if (!response.ok) throw new Error("HTTP " + response.status);
  return response.json();
}

function mount({ schemaVersion, boards, defaultBoard, short, definitions, finishes }) {
  if (schemaVersion !== 1 || !boards?.length)
    throw new Error("Unsupported keymap format");
  for (const device of boards) {
    if (
      !device.profiles?.length ||
      !device.positions?.length ||
      !/^https:\/\//.test(device.source)
    )
      throw new Error("Invalid keyboard");
    for (const profile of device.profiles) {
      if (
        !profile.demos?.length ||
        !profile.layers?.[profile.navigationLayer] ||
        profile.layers.some((l) => l.keys.length !== device.positions.length) ||
        [...profile.combos, ...profile.demos].some(
          (d) => !profile.layers[d.layer],
        )
      )
        throw new Error("Invalid layer data for " + device.name);
    }
  }
  for (const pair of Object.values(finishes))
    if (!pair.every((c) => /^#[0-9a-f]{6}$/i.test(c)))
      throw new Error("Invalid color");
  let profile;
  const $ = (id) => document.getElementById(id);
  const board = $("board");
  let model = Math.max(
      0,
      boards.findIndex((b) => b.id === defaultBoard),
    ),
    layer = 0,
    selected = null,
    holding = false;
  let layers, nav, keys;
  function mark(id, index) {
    Array.from($(id).children).forEach((button, i) =>
      button.setAttribute("aria-pressed", i === index),
    );
  }
  // Accept both the B1's symbolic legends and the V1's key names.
  const macModifiers = {
    Cmd: "command", Command: "command", "\u2318": "command",
    Opt: "option", Option: "option", "\u2325": "option",
    Ctrl: "control", Control: "control", "\u2303": "control", "\u2227": "control",
  };
  function modifierLabel(node, text) {
    const mac = profile.name === "macOS";
    const parts = mac
      ? text.match(/^(?:[\u2318\u2325\u2303\u2227]+|(?:Cmd|Command|Opt|Option|Ctrl|Control)(?=\+|$))/)
      : text.match(/^(?:Windows|Win)(?=\+|$)/);
    if (!parts) return;
    const prefix = parts[0];
    const icons = mac
      ? (macModifiers[prefix] ? [prefix] : [...prefix]).map((key) => "mod-" + macModifiers[key])
      : ["os-win"];
    const tail = text.slice(prefix.length).replace(/^\+/, "")
      .replace(/^Shift\+/, "\u21e7").replace(/Space$/, "\u2423").replace(/Tab$/, "\u21e5");
    node.replaceChildren();
    for (const id of icons) {
      const svg = document.createElementNS("http://www.w3.org/2000/svg", "svg");
      const use = document.createElementNS(svg.namespaceURI, "use");
      use.setAttribute("href", "#" + id);
      svg.classList.add("modifier");
      svg.setAttribute("aria-hidden", "true");
      svg.append(use);
      node.append(svg);
    }
    if (tail) {
      node.classList.add("shortcut");
      node.append(tail);
    }
  }
  const directions = { "\u2190": "Left", "\u2191": "Up", "\u2192": "Right", "\u2193": "Down" };
  function directionLabel(face, legend) {
    const [prefix, arrow] = legend.split(" ");
    const direction = directions[arrow || prefix];
    if (!direction || (arrow && !["Mouse", "Wheel"].includes(prefix))) return;
    const icon = document.createElementNS("http://www.w3.org/2000/svg", "svg");
    const use = document.createElementNS(icon.namespaceURI, "use");
    use.setAttribute("href", "#glyph-direction");
    icon.setAttribute("aria-hidden", "true");
    icon.classList.add("direction", direction);
    icon.append(use);
    face.replaceChildren(icon);
    if (arrow) face.prepend(prefix);
  }
  function spokenLabel(text) {
    return text?.replace(/[\u2190-\u2193]$/, (arrow) => directions[arrow] + " arrow")
      .replace("Shift \u21e7", "Shift").replaceAll("\u2318", "Command ").replaceAll("\u2325", "Option ")
      .replace(/[\u2303\u2227]/g, "Control ").replaceAll("\u21e7", "Shift ").trim();
  }

  function createDoubleTapBadge() {
    const badge = document.createElement("sup");
    badge.className = "double-tap-badge";
    badge.setAttribute("aria-hidden", "true");
    const icon = document.createElementNS("http://www.w3.org/2000/svg", "svg");
    const use = document.createElementNS(icon.namespaceURI, "use");
    use.setAttribute("href", "#glyph-press");
    icon.append(use);
    badge.append(icon, "2×");
    return badge;
  }

  function renderKeys(detail, value) {
    // Backticks mark key names in the plain-text JSON. Keep each chord together.
    detail.replaceChildren();
    const parts = value.split(/(`[^`]+`(?:\s*\+\s*`[^`]+`)*)/);
    for (const part of parts) {
      if (!part.startsWith("`")) {
        const modifier = /\b(?:Num Lock|AltGr|Control|Command|Option|Shift|Ctrl|Caps(?! Word\b)|Alt|Cmd|GUI|Win|Fn)\b/g;
        let start = 0;
        for (const match of part.matchAll(modifier)) {
          detail.append(part.slice(start, match.index));
          const key = document.createElement("kbd");
          key.textContent = match[0];
          detail.append(key);
          start = match.index + match[0].length;
        }
        detail.append(part.slice(start));
        continue;
      }
      const chord = document.createElement("span");
      for (const name of part.slice(1, -1).split(/`\s*\+\s*`/)) {
        if (chord.childElementCount) chord.append(" + ");
        const key = document.createElement("kbd");
        key.textContent = name;
        chord.append(key);
      }
      detail.append(chord);
    }
  }

  function selectTopic(name) {
    const topic = definitions.topics[name];
    for (const button of $("topics").children) {
      button.setAttribute("aria-pressed", button.textContent === name);
    }
    $("topicTitle").textContent = name;
    renderKeys($("meaning"), topic.intro);
    renderKeys($("example"), topic[profile.name] || topic.example);
  }

  function renderTopics(id) {
    const names = definitions[id];
    $("platform").hidden = !names.includes("Mac/Win switch");
    if (!$("platform").hidden) {
      const topic = definitions.topics["Mac/Win switch"];
      $("switchPurpose").textContent = topic.summary;
      $("switchPurpose").href = topic.guide;
      $("switchPurpose").title = "Compare Mac and Windows shortcuts in a new tab";
      $("switchLayers").textContent = topic.layers;
      const windows = profile.name === "Windows";
      $("platform").dataset.os = profile.name;
      $("platformToggle").setAttribute("aria-checked", windows);
      $("platformToggle").title = windows ? "Switch to macOS" : "Switch to Windows";
      $("platformToggle").style.setProperty("--position", Number(windows));
    }
    $("topics").replaceChildren(...names.map((name) => {
      const button = document.createElement("button");
      button.textContent = name;
      button.setAttribute("aria-controls", "definition");
      button.onclick = () => selectTopic(name);
      return button;
    }));
    const current = $("topicTitle").textContent;
    selectTopic(names.includes(current) ? current : names[0]);
  }

  $("historyLink").onclick = () => {
    const device = boards[model];
    $("historyTitle").textContent = device.name + " release history";
    $("releaseList").replaceChildren(...device.releases.map((release) => {
      const entry = document.createElement("details");
      const summary = document.createElement("summary");
      const title = document.createElement("strong");
      const status = document.createElement("span");
      const note = document.createElement("p");
      title.textContent = release.version;
      status.textContent = release.badge;
      note.textContent = release.notes;
      entry.open = device.firmware.endsWith(" " + release.version);
      summary.append(title, status);
      const list = document.createElement("ul");
      for (const change of release.changelog) {
        const line = document.createElement("li");
        line.textContent = change.replaceAll("**", "");
        list.append(line);
      }
      entry.append(summary, note, list);
      return entry;
    }));
    $("historyDialog").showModal();
    $("historyDialog").scrollTop = 0;
  };

  function renderRearSwitches(device) {
    const group = $("rearSwitches");
    const switches = device.rearSwitches || [];
    group.hidden = !switches.length;
    if (group.dataset.device !== device.id) {
      group.dataset.device = device.id;
      group.replaceChildren();
      for (const [index, spec] of switches.entries()) {
        const block = document.createElement("div");
        block.className = "rear-switch";
        const diagram = document.createElement("div");
        diagram.className = "switch-diagram";
        diagram.style.setProperty("--stops", spec.options.length);
        diagram.setAttribute("role", "radiogroup");
        diagram.setAttribute("aria-label", spec.title + " preview");
        const track = document.createElement("span");
        track.className = "switch-track";
        const text = document.createElement("div");
        const title = document.createElement("strong");
        title.textContent = spec.title;
        const note = document.createElement("div");
        note.setAttribute("aria-live", "polite");
        text.append(title, note);
        for (const [pos, [label, description, system]] of spec.options.entries()) {
          const option = document.createElement("label");
          const input = document.createElement("input");
          input.type = "radio";
          input.name = "rear-switch-" + index;
          input.value = system || label;
          input.checked = spec.default === label;
          option.append(input, label);
          option.title = description;
          input.onchange = () => {
            if (spec.profile) {
              const radio = Array.from($("os").querySelectorAll("input")).find((r) => r.value === system);
              radio.click();
            } else {
              diagram.style.setProperty("--position", pos);
              note.textContent = description;
            }
          };
          diagram.append(option);
          if (input.checked) input.onchange();
        }
        diagram.append(track);
        block.append(diagram, text);
        group.append(block);
      }
    }
    for (const [index, spec] of switches.entries()) {
      if (!spec.profile) continue;
      const pos = spec.options.findIndex(([, , system]) => system === profile.name);
      const block = group.children[index];
      block.querySelectorAll("input")[pos].checked = true;
      block.querySelector(".switch-diagram").style.setProperty("--position", pos);
      block.querySelector("[aria-live]").textContent = spec.options[pos][1];
    }
  }

  function setup(keepLayer = false, requestedProfile) {
    clearTimeout(hoverTimer);
    const device = boards[model];
    const [width, height] = device.size;
    document.body.dataset.board = device.id;
    const fixed = device.positions.some((p) => p.capTone);
    $("colors").hidden = $("finish").hidden = fixed;
    document.body.dataset.finish = fixed ? "" : $("finish").textContent;
    if ($("os").dataset.device !== device.id) {
      const choices = [...device.profiles].sort((a, b) =>
        a.name.localeCompare(b.name),
      );
      $("os").replaceChildren(
        ...choices.map((option) => {
          const label = document.createElement("label");
          const input = document.createElement("input");
          input.type = "radio";
          input.name = "platform-preview";
          input.value = option.name;
          input.checked = option === device.profiles[0];
          input.setAttribute("aria-label", option.name);
          label.title = "Preview " + option.name;
          label.append(input);
          const glyph = { macOS: "os-mac", Windows: "os-win" }[option.name];
          if (glyph) {
            const icon = document.createElementNS("http://www.w3.org/2000/svg", "svg");
            const use = document.createElementNS(icon.namespaceURI, "use");
            use.setAttribute("href", "#" + glyph);
            icon.setAttribute("aria-hidden", "true");
            icon.append(use);
            label.append(icon);
          } else {
            label.append(option.name);
          }
          return label;
        }),
      );
      $("os").dataset.device = device.id;
    }
    if (requestedProfile) {
      for (const radio of $("os").querySelectorAll("input")) {
        radio.checked = radio.value === requestedProfile;
      }
    }
    const system = $("os").querySelector(":checked").value;
    profile = device.profiles.find((option) => option.name === system);
    layers = profile.layers;
    nav = profile.navigationLayer;
    if (!keepLayer || !layers[layer]) layer = 0;
    renderTopics(device.id);
    renderRearSwitches(device);
    $("lights").hidden = !device.lighting;
    selected = null;
    holding = false;
    chord = null;
    sticky = false;
    features();
    mark("models", model);
    $("os").hidden = device.profiles.length === 1;
    const { download } = device;
    $("flashGuide").hidden = !device.flashGuide;
    if (device.flashGuide) $("flashGuide").href = device.flashGuide;
    $("firmware").href = new URL(download.url, new URL(document.body.dataset.endpoint, document.baseURI)).href;
    $("firmware").download = download.filename;
    $("downloadLabel").textContent = "Download firmware " + download.version;
    $("firmware").title = download.filename;
    $("firmware").setAttribute("aria-describedby", "mapVersion");
    const sameVersion = device.firmware.endsWith(" " + download.version);
    $("mapVersion").textContent = sameVersion
      ? device.firmware
      : device.firmware + " preview, awaiting hardware checks. The download is the older " + download.version + " (numbering restarted at v0.1) and differs from this preview.";
    $("historyLink").hidden = !device.releases?.length;
    $("source").href = device.source;
    $("layers").replaceChildren();
    const order = profile.displayOrder ?? layers.map((_, i) => i);
    order.forEach((i) => {
      const l = layers[i];
      const button = document.createElement("button");
      button.dataset.layer = i;
      const face = document.createElement("span");
      face.textContent = l.name;
      button.append(face);
      button.onclick = () => {
        layer = i;
        chord = null;
        sticky = false;
        selected = null;
        holding = false;
        render();
      };
      $("layers").append(button);
    });
    board.replaceChildren();
    board.style.aspectRatio = width + "/" + height;
    board.classList.toggle("slim", !!device.slim);
    keys = [];
    device.positions.forEach((position, index) => {
      const [x, y, right, bottom] = position.bounds;
      const button = document.createElement("button");
      if (position.capTone) button.dataset.tone = position.capTone;
      button.tabIndex = index === 0 ? 0 : -1;
      const face = document.createElement("span");
      button.append(face);
      board.append(button);
      Object.assign(button.style, {
        left: (x / width) * 100 + "%",
        top: (y / height) * 100 + "%",
        width: ((right - x) / width) * 100 + "%",
        height: ((bottom - y) / height) * 100 + "%",
      });
      const cells = layers.map((l) => l.keys[index]);
      let doubleTapBadge;
      if (cells.some((cell) => cell.doubleTap)) {
        doubleTapBadge = createDoubleTapBadge();
        button.append(doubleTapBadge);
      }
      const key = {
        ...position,
        cells,
        button,
        face,
        doubleTapBadge,
      };
      keys.push(key);
      button.onpointerenter = (event) => {
        if (event.pointerType !== "mouse" || selected || holding || chord) return;
        clearTimeout(hoverTimer);
        hoverTimer = setTimeout(() => {
          if (!selected && !holding && !chord) inspect(key);
        }, 90);
      };
      button.onclick = () => {
        if (hasVariants(layer) && key.cells[0].t === "Shift") {
          $("shift").click();
          return;
        }
        selected = selected === key ? null : key;
        chord = null;
        render();
      };
    });
    render();
  }
  let hoverTimer;
  board.onpointerleave = () => {
    clearTimeout(hoverTimer);
    if (!selected && !holding && !chord) inspect(null);
  };
  board.addEventListener("focusin", (event) => {
    if (!event.target.matches("button")) return;
    for (const key of keys) key.button.tabIndex = key.button === event.target ? 0 : -1;
  });
  board.addEventListener("keydown", (event) => {
    const step = { ArrowLeft: -1, ArrowRight: 1 }[event.key];
    if (!step || event.altKey || event.metaKey || event.ctrlKey) return;
    const i = keys.findIndex((key) => key.button === event.target);
    if (i < 0) return;
    event.preventDefault();
    keys[(i + step + keys.length) % keys.length].button.focus();
  });

  function render() {
    const {
      trigger,
      layer: previewLayer,
    } = demos[previewIndex];
    const current = holding ? previewLayer : layer;
    const anchor = layers[layer].anchor;
    if (anchor && location.hash !== "#" + anchor && /^https?:$/.test(location.protocol)) {
      history.replaceState(null, "", "#" + anchor);
    }
    $("legacy").hash = anchor?.replace(/^v1_mac_/, "v1_") || "";
    const box = hasVariants(current);
    const shifted = box && (physical || sticky);
    $("shift").hidden = !box;
    $("shift").setAttribute("aria-pressed", !!shifted);
    const encoder = layers[current].encoder;
    $("encoder").hidden = !encoder;
    if (encoder) {
      $("knobTurn").textContent = encoder.turn;
      $("knobPress").textContent = pressText(encoder);
      $("encoder").title = "Show knob details";
    }

    const indicator = layers[current].indicator;
    board.style.setProperty("--beacon", indicator?.color || "transparent");
    board.toggleAttribute("data-beacon", !!indicator);
    board.setAttribute("aria-label", indicator
      ? "Interactive keyboard. " + layers[current].name + " indicator blinks " + indicator.name + " every three seconds."
      : "Interactive keyboard");
    $("lights").hidden = !boards[model].lighting;
    $("lights").textContent =
      "Layer LEDs · " +
      ($("lights").getAttribute("aria-pressed") === "true"
        ? layers[current].keys.filter((k) => k.led).length + " lit"
        : "off");
    for (const button of $("layers").children)
      button.setAttribute(
        "aria-pressed",
        Number(button.dataset.layer) === current,
      );
    const v1Function = boards[model].id === "v1max" && layers[current].id === "FN";
    for (const [i, key] of keys.entries()) {
      const { button, face, cells, esc, mod, knob, doubleTapBadge } = key;
      const raw = cells[current];
      const heldKey = raw.heldKey;
      const cell = heldKey ? { t: heldKey, glyph: "press" } : raw.trans ? cells[0] : raw;
      const led =
        $("lights").getAttribute("aria-pressed") === "true" &&
        raw.led;
      button.style.setProperty("--led", led || "transparent");
      const title = (shifted && raw.variant) || cell.t || "—";
      const legend = cell.src === "G(S(KC_X))"
        ? (profile.name === "Windows" ? "⊞⇧X" : "⌘⇧X")
        : cell.capLegend || short[title] || title;
      const hideLegend = v1Function && raw.src === "KC_NO" && ["KC_LGUI", "KC_LALT"].includes(cells[0].src);
      const matchVolumeSize = v1Function && ["KC_INS", "KC_BRID", "KC_BRIU"].includes(raw.src);
      const useLongSize = matchVolumeSize || ["Alt", "MEH", "Fn", "End"].includes(legend);
      const baseKey = key.physical;
      const highlight = chord && !holding && chord.keys.includes(baseKey);
      const hot =
        esc ||
        (holding && baseKey === trigger) ||
        (current === nav && ["←", "↑", "↓", "→"].includes(raw.t)) ||
        (shifted && raw.variant);
      button.className = [
        "cap",
        cell.src === "M_VER" && "firmware-info-key",
        mod && "mod",
        key.enter && "enter",
        knob && "knob",
        hot && !led && "hot",
        led && "lit",
        raw.trans && !heldKey && !led && "ghost",
        cell.doubleTap && "double-tap",
        selected === key && "chosen",
        highlight && "chord",
        (heldKey || (holding && baseKey === trigger)) && "down",
        !useLongSize && (legend.length === 3 || /^F[1-9]$/.test(legend)) && "medium",
        (useLongSize || legend.length > 3) && "long",
        legend.length > 7 && "tiny",
        legend.length >= 6 && !legend.includes(" ") && "compact",
      ]
        .filter(Boolean)
        .join(" ");
      let accessibleName = heldKey
        ? heldKey + " held for " + layers[current].name
        : [cells[0].t, hideLegend ? "Unassigned" : title, cell.h].filter(Boolean).map(spokenLabel).join(" · ");
      if (doubleTapBadge) doubleTapBadge.hidden = !cell.doubleTap;
      if (cell.doubleTap) accessibleName += " · Double-tap available";
      button.setAttribute("aria-label", accessibleName || "Unassigned");
      if (knob) {
        accessibleName = knobText(current);
        button.setAttribute("aria-label", accessibleName);
      }
      if (led) {
        accessibleName += " · LED " + led;
        button.setAttribute("aria-label", accessibleName);
      }
      face.classList.remove("shortcut");
      face.textContent = knob || hideLegend ? "" : legend;
      face.classList.toggle("keycombo", /^[⌘⊞]⇧X$/.test(legend));
      if (face.classList.contains("keycombo")) {
        // Draw every character as an icon of the same size so their heights match exactly.
        const ns = "http://www.w3.org/2000/svg";
        face.replaceChildren(...[legend[0] === "⌘" ? "mod-command" : "os-win", "glyph-shift", "glyph-x"].map((id) => {
          const icon = document.createElementNS(ns, "svg");
          const use = document.createElementNS(ns, "use");
          use.setAttribute("href", "#" + id);
          icon.setAttribute("aria-hidden", "true");
          icon.append(use);
          return icon;
        }));
      }
      if (!knob && !face.classList.contains("keycombo")) {
        modifierLabel(face, legend);
        directionLabel(face, legend);
      }
      if (/^(battery|padlock|press|mic|mouse-\w+|scroll-\w+)$/.test(cell.glyph || "")) {
        const ns = "http://www.w3.org/2000/svg";
        // The Num Layer label is two icons: the Fn keypress, then the padlock.
        const icons = (cell.glyph === "padlock" ? ["press", "padlock"] : [cell.glyph]).map((id) => {
          const icon = document.createElementNS(ns, "svg");
          icon.setAttribute("aria-hidden", "true");
          icon.classList.add("glyph-" + id);
          const use = document.createElementNS(ns, "use");
          use.setAttribute("href", "#glyph-" + id);
          icon.append(use);
          return icon;
        });
        face.replaceChildren(...icons);
      }
      if (/^(Prev|Next) Tab$/.test(legend)) {
        const [first, second] = legend.split(" ");
        face.replaceChildren(first, document.createElement("br"), second);
        face.classList.add("two-line");
      } else {
        face.classList.remove("two-line");
      }
      if (board.classList.contains("slim")) {
        const fn = cell.functionLegend;
        if (
          cell.icon &&
          /^F\d+$/.test(fn) &&
          document.getElementById("icon-" + cell.icon)
        ) {
          const ns = "http://www.w3.org/2000/svg";
          const icon = document.createElementNS(ns, "svg");
          const symbol = document.createElementNS(ns, "use");
          symbol.setAttribute("href", "#icon-" + cell.icon);
          icon.setAttribute("aria-hidden", "true");
          icon.append(symbol);
          face.replaceChildren(icon, fn);
          button.setAttribute(
            "aria-label",
            title === fn ? title : title + " · " + fn,
          );
        } else if (!cell.h && cell.sh?.length === 1 && title.length <= 2) {
          const shiftedLegend = document.createElement("b");
          shiftedLegend.textContent = cell.sh;
          face.prepend(shiftedLegend);
        }
      }
      if (cell.h && !knob) {
        const hold = document.createElement("small");
        hold.textContent = cell.h
          .replace(/^→ |^▸/, "")
          .replace("Navigation", "Nav")
          .replace("Symbols", "Sym")
          .replace("Function", "Fn")
          .replace("Numpad", "Num")
          .replace("Caps Lock", "Caps")
          .replace("Shift ⇧", "Shift");
        modifierLabel(hold, cell.h);
        if (hold.textContent !== legend) face.append(hold);
      }
    }
    clearTimeout(hoverTimer);
    inspect(selected);
  }
  function inspect(key) {
    const current = holding ? demos[previewIndex].layer : layer;
    const activeLayer = layers[current];
    const detail = $("detail");
    const heading = document.createElement("strong");
    const content = document.createElement("div");
    content.className = "inspector-content";
    detail.replaceChildren(heading, content);

    function line(text) {
      if (!text) return;
      const row = document.createElement("p");
      renderKeys(row, text);
      content.append(row);
      return row;
    }

    if (chord && !key && !holding) {
      heading.textContent = chord.title;
      content.append(featureDescription(chord));
      return;
    }
    if (!key || holding || key.cells[current].heldKey) {
      heading.textContent = activeLayer.name;
      const activation = {
        Base: "Active by default.",
        Function: boards[model].id === "b1pro"
          ? "Hold `Fn` or `Caps` for this layer, or tap `Fn` once to toggle it."
          : "Hold `Fn` or `Caps` for this layer. Press `Fn` + `Caps` to lock it; press `Caps` to unlock.",
        Numpad: "Hold `Caps`, or press `Fn` + `Caps` to lock or unlock it. Press `Esc` to return to Base.",
        Navigation: boards[model].id === "b1pro"
          ? "Hold `Space` or `Backslash`, or tap `Fn` three times."
          : "Hold `Space` to activate this layer; release it to return.",
        Symbols: boards[model].id === "b1pro"
          ? "Hold `G` or `H`, or tap `Fn` twice."
          : "Hold `G` or `H` to activate this layer; release the key to return.",
        Other: "Hold `Z` or `/` to activate this layer; release it to return.",
        NoMods: "Press `Fn` + `Esc` to toggle this layer.",
        Spare: boards[model].id === "b1pro"
          ? "No key opens this layer in this build."
          : "No key opens this layer until you assign one in Vial.",
      }[activeLayer.name] || "";
      const activationLine = document.createElement("p");
      renderKeys(activationLine, activation);
      content.append(activationLine);
      const purpose = {
        Base: "The everyday typing layout also gives access to the other layers.",
        Function: "Access keyboard controls and secondary functions without leaving the typing position.",
        Numpad: "Enter numbers and arithmetic using a compact keypad under your hands.",
        Navigation: "Move the cursor and navigate text without reaching for a separate navigation cluster.",
        Symbols: "Enter brackets, symbols and related shortcuts from the letter keys.",
        Other: "Access additional characters and commands that do not fit on the main layers.",
        NoMods: "Use plain typing without the home-row tap-hold modifiers.",
        Spare: "A spare layer for future customization.",
      }[activeLayer.name];
      if (purpose) {
        const summary = document.createElement("p");
        summary.textContent = purpose;
        content.append(summary);
      }
      if (activeLayer.desc) {
        const description = document.createElement("p");
        renderKeys(description, activeLayer.desc);
        content.append(description);
      }
      return;
    }
    if (key.knob) {
      heading.textContent = "Control knob";
      line("Turn the knob: " + rotation(activeLayer.encoder) + ".");
      line(pressText(activeLayer.encoder) + ".");
      return;
    }
    const base = key.cells[0];
    const raw = key.cells[current];
    const cell = raw.trans ? base : raw;
    const keycap = document.createElement("kbd");
    const physical = key.physical || base.t;
    keycap.textContent = spokenLabel(physical) || "Key";
    if (directions[physical]) {
      directionLabel(keycap, physical);
      keycap.setAttribute("role", "img");
      keycap.setAttribute("aria-label", spokenLabel(physical));
    }
    heading.append(keycap);
    const action = spokenLabel(cell.t) || "Unassigned";
    const rgbActions = {
      UG_HUEU: "Tap to change the color. Hold Shift and tap to move through the colors in reverse. The colors loop around.",
      UG_SATU: "Tap to make the color stronger. Hold Shift and tap to make it paler. It stops at each end.",
      UG_SPDU: "Tap to make the light effect faster. Hold Shift and tap to make it slower. It stops at each end.",
      UG_NEXT: "Tap to choose the next light effect. Hold Shift and tap to go back to the previous effect.",
    };
    if (rgbActions[cell.src]) {
      line(rgbActions[cell.src]);
    } else if (raw.variant) {
      line("Tap to draw " + raw.t + ". Hold Shift and tap to draw " + raw.variant + " with a double line.");
      line(boards[model].id === "v1max"
        ? "Use these characters to draw boxes and borders. If Num Lock is off, the keyboard turns it on."
        : "Use these characters to draw boxes and borders. Turn Num Lock on first (Fn + 7); the B1 Pro does not turn it on for you.");
      if (raw.src === "AC_BX_H") line("With the rear switch in Windows mode, hold this key to keep drawing. Hold Shift first for a double line.");
    } else if (cell.glyph === "battery") {
      line(boards[model].id === "v1max"
        ? "Tap to show battery charge on the number row: 1 means about 10%, and 0 means 100%. The indicator is available in wireless mode, not while connected by USB or charging."
        : "Hold to show battery charge on the battery light: green means 70% or more, blue means 30–69%, and red means below 30%. It goes off when you release.");
    } else {
      const note = cell.n?.trim();
      if (note && !/^(Alt code|Mac shortcut)$/i.test(note)) {
        line(note);
        if (cell.h && !/\bhold\b/i.test(note)) line("Hold to use " + spokenLabel(cell.h).replace(/^[→▸]\s*/, "") + ".");
      } else {
        line(action === "Unassigned" ? "This key has no action on this layer." : "Tap to use " + action + ".");
        if (cell.h) line("Hold to use " + spokenLabel(cell.h).replace(/^[→▸]\s*/, "") + ".");
        if (cell.sh) line("Hold Shift and tap to type " + cell.sh + ".");
      }
      if (cell.doubleTap) line(cell.doubleTap).prepend(createDoubleTapBadge(), " ");
      if (raw.trans) line("This key uses its action from the Base layer.");
    }
    for (const character of cell.characters || []) {
      line("`" + character.glyph + "` " + character.name + ". " + character.use);
      line(character.codes.join(" · "));
    }
  }
  for (const device of boards) {
    const b = document.createElement("button");
    b.textContent = device.name;
    $("models").append(b);
  }
  Array.from($("models").children).forEach(
    (b, i) =>
      (b.onclick = () => {
        model = i;
        setup(false, profile?.name);
      }),
  );
  $("platformToggle").onclick = () => $("os").querySelector("input:not(:checked)").click();
  $("os").onchange = () => setup(true);
  $("lights").onclick = () => {
    const b = $("lights");
    b.setAttribute("aria-pressed", b.getAttribute("aria-pressed") !== "true");
    render();
  };
  $("zoom").onclick = () => {
    const large = $("viewport").classList.toggle("large");
    const label = large ? "Zoom out" : "Zoom in";
    $("zoom").setAttribute("aria-pressed", String(large));
    $("zoom").setAttribute("aria-label", label);
    $("zoom").title = label;
    if (large)
      (selected || keys.find((k) => k.space)).button.scrollIntoView({
        block: "nearest",
        inline: "center",
      });
  };
  function preview(on) {
    if (holding === on) return;
    holding = on;
    render();
  }
  // Pointer clicks should leave Space available for the demo. Preserve tab focus.
  document.addEventListener("click", (event) => {
    if (event.detail && event.target.closest("button"))
      event.target.closest("button").blur();
  });
  let activeCode = null;
  window.addEventListener("keydown", (e) => {
    if ($("historyDialog").open) return;
    if (e.key === "Escape" && (selected || chord)) {
      selected = null;
      chord = null;
      render();
      return;
    }
    if (e.altKey || e.metaKey || e.ctrlKey || e.repeat || holding)
      return;
    if (e.target.matches("select,input,a,button,summary")) return;
    const index = demos.findIndex((d) => d.code === e.code && e.code === "Space");
    if (index < 0) return;
    previewIndex = index;
    e.preventDefault();
    activeCode = e.code;
    preview(true);
  });
  window.addEventListener("keyup", (e) => {
    if (e.code === activeCode) {
      activeCode = null;
      preview(false);
    }
  });
  window.addEventListener("blur", () => {
    activeCode = null;
    preview(false);
  });
  function hasVariants(i) {
    return layers[i].keys.some((k) => k.variant);
  }
  function rotation(e) {
    return e.ccw.label + " / " + e.cw.label;
  }
  function pressText(e) {
    return e.press === "Enter" ? "Press for Enter" : "Press to " + e.press[0].toLowerCase() + e.press.slice(1);
  }
  function knobText(i) {
    const e = layers[i].encoder;
    return "Knob: " + e.turn + ". " + pressText(e) + ".";
  }
  let sticky = false,
    physical = false,
    chord = null,
    demos,
    previewIndex = 0;
  function featureDescription(item) {
    const description = document.createElement("span");
    renderKeys(description, item.description);
    if (item.vialWeb) {
      const link = document.createElement("a");
      link.href = "https://vial.rocks/";
      link.target = "_blank";
      link.rel = "noopener noreferrer";
      link.className = "vial-link";
      link.textContent = "Open Vial Web \u2197";
      link.setAttribute("aria-label", "Open Vial Web in a new tab or window");
      description.append(" ", link);
    }
    return description;
  }

  function features() {
    demos = profile.demos;
    previewIndex = 0;
    const list = profile.combos;
    $("guide").replaceChildren(
      ...list.map((item) => {
        const b = document.createElement("button");
        const title = document.createElement("b");
        const icon = document.createElementNS("http://www.w3.org/2000/svg", "svg");
        const path = document.createElementNS(icon.namespaceURI, "path");
        icon.setAttribute("viewBox", "0 0 24 24");
        icon.setAttribute("aria-hidden", "true");
        path.setAttribute("d", item.icon);
        icon.append(path);
        title.append(icon, item.title);
        const label = document.createElement("span");
        label.className = "feature-keys";
        for (const token of item.label.split(" ")) {
          if (label.childNodes.length) label.append(" ");
          if (["+", "/", "or"].includes(token)) {
            label.append(token);
          } else {
            const key = document.createElement("kbd");
            key.textContent = token;
            label.append(key);
          }
        }
        const card = document.createElement("article");
        b.append(title, label);
        card.append(b, featureDescription(item));
        b.onclick = () => {
          chord = item;
          layer = item.layer;
          sticky = item.shift;
          selected = null;
          holding = false;
          $("combos").open = false;
          $("combos").querySelector("summary").focus({ preventScroll: true });
          render();
        };
        return card;
      }),
    );
  }
  $("encoder").onclick = () => {
    selected = selected?.knob ? null : keys.find((k) => k.knob);
    chord = null;
    render();
  };
  $("shift").onclick = () => {
    sticky = !sticky;
    chord = null;
    render();
  };
  function shiftState(on) {
    if (physical === on) return;
    physical = on;
    if (hasVariants(holding ? demos[previewIndex].layer : layer))
      render();
  }
  window.addEventListener("keydown", (e) => {
    if (e.key === "Shift") shiftState(true);
  });
  window.addEventListener("keyup", (e) => {
    if (e.key === "Shift") shiftState(false);
  });
  window.addEventListener("blur", () => shiftState(false));
  function savedAppearance(id) {
    try {
      return Number(localStorage.getItem("voltol-" + id));
    } catch {
      return 0;
    }
  }
  function appearance(id, index) {
    mark(id, index);
    document.body.dataset.finish = $("finish").textContent =
      Object.keys(finishes)[index];
    try {
      localStorage.setItem("voltol-" + id, index);
    } catch {}
  }
  for (const [name, [a, b]] of Object.entries(finishes)) {
    const button = document.createElement("button");
    button.title = name;
    button.setAttribute("aria-label", name);
    button.innerHTML =
      '<svg viewBox="0 0 24 24" aria-hidden="true"><path fill="' +
      a +
      '" d="M0 0H24L0 24Z"/><path fill="' +
      b +
      '" d="M24 0V24H0Z"/></svg>';
    $("colors").append(button);
  }
  Array.from($("colors").children).forEach(
    (button, i) => (button.onclick = () => appearance("colors", i)),
  );
  const savedColor = savedAppearance("colors");
  appearance("colors", $("colors").children[savedColor] ? savedColor : 0);

  function openBookmark() {
    const oldHash = location.hash.slice(1);
    const hash = oldHash.replace(/^([mw])_mcro$/, "$1_other").replace(/^([mw])_uat$/, "$1_spare");
    for (const [index, device] of boards.entries()) {
      for (const option of device.profiles) {
        const i = option.layers.findIndex((item) => item.anchor === hash);
        if (device.id !== hash && i < 0) continue;
        model = index;
        layer = Math.max(0, i);
        setup(true, option.name);
        return true;
      }
    }
    return false;
  }
  window.addEventListener("hashchange", openBookmark);
  if (!openBookmark()) setup();
}
loadPayload()
  .then(mount)
  .catch((error) => {
    const notice = document.createElement("p");
    notice.setAttribute("role", "alert");
    notice.textContent = "Unable to load keymaps. " + error.message;
    document.querySelector("main").replaceChildren(notice);
  });
