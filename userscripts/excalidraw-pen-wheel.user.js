// ==UserScript==
// @name         Excalidraw pen wheel
// @namespace    dotfiles
// @version      1.0
// @description  Krita-style pop-up wheel of tools and colours, opened by clicking the pen's side button; holding it erases.
// @match        https://excalidraw.com/*
// @match        https://app.excalidraw.com/*
// @grant        none
// @run-at       document-idle
// ==/UserScript==

// The Excalidraw counterpart of ~/local/bin/rnote-palette (see
// ~/.org/computer/tablet.org). With a tablet pen over Excalidraw:
//
//   - Click the pen's side button (the one the browser sees as the right
//     button) without touching down: a wheel opens around the pen, with
//     colours as the inner ring and tools around the outside. Tap one to pick
//     it; tap the middle, move away, press Escape or click the button again to
//     close it.
//   - Hold the side button while drawing: Excalidraw's eraser, switching back
//     to the previous tool when the button is let go.
//
// Excalidraw has no API on excalidraw.com, so this drives the page like a
// user would: tools by their keyboard shortcuts, colours by clicking through
// the stroke colour picker. Excalidraw's right-click menu is suppressed for
// the pen only. Set localStorage.penWheelDebug = "1" to log pen events.

(() => {
  "use strict";

  const TIP = 1; // PointerEvent.buttons bits
  const BARREL = 2;

  // Tools: Excalidraw's name (as in data-testid="toolbar-<name>"), its
  // keyboard shortcut, and a fallback glyph if its toolbar icon isn't shown.
  const TOOLS = [
    { name: "selection", key: "v", label: "Select", glyph: "➚" },
    { name: "freedraw", key: "p", label: "Draw", glyph: "✎" },
    { name: "text", key: "t", label: "Text", glyph: "T" },
    { name: "rectangle", key: "r", label: "Rectangle", glyph: "▭" },
    { name: "ellipse", key: "o", label: "Ellipse", glyph: "◯" },
    { name: "arrow", key: "a", label: "Arrow", glyph: "→" },
    { name: "line", key: "l", label: "Line", glyph: "—" },
    { name: "hand", key: "h", label: "Hand", glyph: "✋" },
    { name: "laser", key: "k", label: "Laser", glyph: "✦" },
    { name: "eraser", key: "e", label: "Eraser", glyph: "⌫" },
  ];
  const TOOL_KEYS = Object.fromEntries(
    [...TOOLS, { name: "diamond", key: "d" }, { name: "frame", key: "f" }].map(
      (t) => [t.name, t.key],
    ),
  );

  // Colours: a name in Excalidraw's palette (data-testid="color-<name>"), the
  // shade to pick (0-4, null for colours without shades), and its value.
  const COLOURS = [
    { name: "black", shade: null, hex: "#1e1e1e" },
    { name: "gray", shade: 4, hex: "#343a40" },
    { name: "red", shade: 4, hex: "#e03131" },
    { name: "pink", shade: 4, hex: "#c2255c" },
    { name: "violet", shade: 4, hex: "#6741d9" },
    { name: "blue", shade: 4, hex: "#1971c2" },
    { name: "cyan", shade: 4, hex: "#0c8599" },
    { name: "green", shade: 4, hex: "#2f9e44" },
    { name: "yellow", shade: 3, hex: "#fab005" },
    { name: "orange", shade: 4, hex: "#e8590c" },
  ];

  // The wheel's layout, in pixels from its centre.
  const COLOUR_INNER = 46;
  const COLOUR_OUTER = 106;
  const WEDGE_GAP = 0.025; // radians
  const TOOL_RING = 154;
  const TOOL_RADIUS = 33;
  const TOOL_SLOP = 6;
  const HOVER_GROW = 5;
  const WHEEL_RADIUS = TOOL_RING + TOOL_RADIUS + HOVER_GROW + 6;
  const CLOSE_MARGIN = 40;
  const AUTO_CLOSE_MS = 10000;

  const BACKGROUND = "rgba(43, 43, 43, 0.92)";
  const TILE = "#454545";
  const OUTLINE = "#808080";
  const HIGHLIGHT = "#ff8c00";
  const TEXT = "#f0f0f0";
  const SVG_NS = "http://www.w3.org/2000/svg";

  const debug = () => {
    try {
      return localStorage.getItem("penWheelDebug") === "1";
    } catch {
      return false;
    }
  };

  // --- Driving Excalidraw ----------------------------------------------------

  const sleep = (ms) => new Promise((resolve) => setTimeout(resolve, ms));

  async function waitFor(selector, timeoutMs = 600) {
    const deadline = performance.now() + timeoutMs;
    for (;;) {
      const found = document.querySelector(selector);
      if (found || performance.now() > deadline) return found;
      await sleep(20);
    }
  }

  function pressKey(key) {
    document.dispatchEvent(
      new KeyboardEvent("keydown", { key, bubbles: true, cancelable: true }),
    );
    document.dispatchEvent(
      new KeyboardEvent("keyup", { key, bubbles: true, cancelable: true }),
    );
  }

  function currentTool() {
    const pressed = document.querySelector(
      'button[data-testid^="toolbar-"][aria-pressed="true"]',
    );
    return pressed ? pressed.dataset.testid.slice("toolbar-".length) : null;
  }

  function chooseTool(name) {
    const key = TOOL_KEYS[name];
    if (key) pressKey(key);
  }

  const strokeButton = () =>
    document.querySelector('.color-picker__button.active-color[aria-label="Stroke"]');

  function currentColour() {
    const shown = strokeButton()?.style.getPropertyValue("--swatch-color").trim();
    if (shown) return shown.toLowerCase();
    // Not on screen (e.g. with the selection tool), so use what Excalidraw
    // last saved, which can lag a moment behind.
    try {
      const saved = JSON.parse(localStorage.getItem("excalidraw-state") ?? "null");
      return saved?.currentItemStrokeColor?.toLowerCase() ?? null;
    } catch {
      return null;
    }
  }

  async function chooseColour(colour) {
    let button = strokeButton();
    if (!button) {
      // The stroke colour only shows for drawing tools or a selection.
      chooseTool("freedraw");
      button = await waitFor('.color-picker__button.active-color[aria-label="Stroke"]');
    }
    if (!button) {
      console.warn("pen wheel: can't find Excalidraw's stroke colour button");
      return;
    }
    button.click();
    const swatch = await waitFor(`[data-testid="color-${colour.name}"]`);
    if (!swatch) {
      console.warn(`pen wheel: can't find the ${colour.name} swatch`);
      return;
    }
    swatch.click();
    if (colour.shade !== null) {
      const shade = await waitFor(`button[title="${colour.name} - ${colour.shade + 1}"]`);
      shade?.click();
    }
    await sleep(20);
    if (document.querySelector(`[data-testid="color-${colour.name}"]`)) {
      strokeButton()?.click(); // close the picker
    }
  }

  // --- The wheel ---------------------------------------------------------------

  const onRing = (radius, angle) => ({
    x: radius * Math.sin(angle),
    y: -radius * Math.cos(angle),
  });
  const slotAngle = (index, count) => (2 * Math.PI * index) / count;
  const toolCentre = (index) => onRing(TOOL_RING, slotAngle(index, TOOLS.length));

  function targetAt(dx, dy) {
    const distance = Math.hypot(dx, dy);
    if (distance >= COLOUR_INNER && distance <= COLOUR_OUTER) {
      const angle = (Math.atan2(dx, -dy) + 2 * Math.PI) % (2 * Math.PI);
      const step = (2 * Math.PI) / COLOURS.length;
      return { colour: COLOURS[Math.round(angle / step) % COLOURS.length] };
    }
    for (let i = 0; i < TOOLS.length; i++) {
      const c = toolCentre(i);
      if (Math.hypot(dx - c.x, dy - c.y) <= TOOL_RADIUS + TOOL_SLOP) return { tool: TOOLS[i] };
    }
    return null;
  }

  const sameTarget = (a, b) =>
    (a?.colour ?? a?.tool ?? null) === (b?.colour ?? b?.tool ?? null);

  function svg(tag, attributes, parent) {
    const element = document.createElementNS(SVG_NS, tag);
    for (const [name, value] of Object.entries(attributes)) element.setAttribute(name, value);
    parent?.appendChild(element);
    return element;
  }

  function wedgePath(inner, outer, start, end) {
    const p = (r, a) => {
      const { x, y } = onRing(r, a);
      return `${x.toFixed(2)} ${y.toFixed(2)}`;
    };
    const large = end - start > Math.PI ? 1 : 0;
    return (
      `M ${p(outer, start)} A ${outer} ${outer} 0 ${large} 1 ${p(outer, end)} ` +
      `L ${p(inner, end)} A ${inner} ${inner} 0 ${large} 0 ${p(inner, start)} Z`
    );
  }

  function toolIcon(tool, parent) {
    const original = document.querySelector(`button[data-testid="toolbar-${tool.name}"] svg`);
    if (original) {
      const icon = original.cloneNode(true);
      for (const [name, value] of Object.entries({
        x: -13, y: -22, width: 26, height: 26, color: TEXT,
      })) icon.setAttribute(name, value);
      icon.style.color = TEXT;
      parent.appendChild(icon);
    } else {
      const glyph = svg("text", {
        x: 0, y: -2, "text-anchor": "middle", "font-size": 20, fill: TEXT,
        "font-family": "sans-serif",
      }, parent);
      glyph.textContent = tool.glyph;
    }
    const label = svg("text", {
      x: 0, y: 19, "text-anchor": "middle", "font-size": 9, fill: TEXT,
      "font-family": "sans-serif",
    }, parent);
    label.textContent = tool.label;
  }

  class Wheel {
    constructor() {
      this.root = null;
      this.centre = { x: 0, y: 0 };
      this.hover = null;
      this.pressed = false;
      this.timer = null;
    }

    get isOpen() {
      return this.root !== null;
    }

    // tool: the current tool, which Excalidraw may not be showing yet.
    open(x, y, tool) {
      const size = 2 * WHEEL_RADIUS + 2;
      const half = size / 2;
      const cx = Math.min(Math.max(x, half), window.innerWidth - half);
      const cy = Math.min(Math.max(y, half), window.innerHeight - half);
      this.centre = { x: cx, y: cy };
      this.tool = tool;
      this.colour = currentColour();
      this.hover = null;
      this.pressed = false;

      this.root = svg("svg", {
        width: size, height: size,
        viewBox: `${-half} ${-half} ${size} ${size}`,
      });
      Object.assign(this.root.style, {
        position: "fixed", left: `${cx - half}px`, top: `${cy - half}px`,
        zIndex: 2147483647, pointerEvents: "none", userSelect: "none",
      });
      this.render();
      document.body.appendChild(this.root);
      this.timer = setTimeout(() => this.close(), AUTO_CLOSE_MS);
    }

    close() {
      clearTimeout(this.timer);
      this.root?.remove();
      this.root = null;
    }

    render() {
      const root = this.root;
      root.replaceChildren();
      svg("circle", { r: WHEEL_RADIUS, fill: BACKGROUND }, root);

      const half = Math.PI / COLOURS.length;
      COLOURS.forEach((colour, i) => {
        const angle = slotAngle(i, COLOURS.length);
        const hovered = this.hover?.colour === colour;
        const current = this.colour === colour.hex;
        svg("path", {
          d: wedgePath(
            COLOUR_INNER, COLOUR_OUTER + (hovered ? HOVER_GROW : 0),
            angle - half + WEDGE_GAP, angle + half - WEDGE_GAP,
          ),
          fill: colour.hex,
          stroke: hovered || current ? HIGHLIGHT : OUTLINE,
          "stroke-width": hovered ? 3 : current ? 2 : 1,
        }, root);
      });

      TOOLS.forEach((tool, i) => {
        const { x, y } = toolCentre(i);
        const hovered = this.hover?.tool === tool;
        const current = this.tool === tool.name;
        const group = svg("g", { transform: `translate(${x} ${y})` }, root);
        svg("circle", {
          r: TOOL_RADIUS + (hovered ? HOVER_GROW : 0),
          fill: hovered ? HIGHLIGHT : TILE,
          stroke: current ? HIGHLIGHT : OUTLINE,
          "stroke-width": current ? 3 : 1,
        }, group);
        toolIcon(tool, group);
      });

      // The middle is where the pen starts; tapping it just closes the wheel.
      svg("circle", { r: COLOUR_INNER - 8, fill: TILE }, root);
      const cross = svg("text", {
        x: 0, y: 6, "text-anchor": "middle", "font-size": 18, fill: TEXT,
        "font-family": "sans-serif",
      }, root);
      cross.textContent = "✕";
    }

    // Every pointer event while the wheel is open comes here.
    handle(event) {
      const dx = event.clientX - this.centre.x;
      const dy = event.clientY - this.centre.y;
      const target = targetAt(dx, dy);
      if (!sameTarget(target, this.hover)) {
        this.hover = target;
        this.render();
      }
      const tip = (event.buttons & TIP) !== 0;
      if (event.buttons & BARREL) {
        this.close(); // clicking the side button again
        return;
      }
      if (event.type === "pointerdown" && tip) {
        this.pressed = true;
      } else if (this.pressed && !tip && event.type !== "pointermove") {
        this.close();
        if (target?.tool) chooseTool(target.tool.name);
        if (target?.colour) chooseColour(target.colour);
      } else if (!tip && Math.hypot(dx, dy) > WHEEL_RADIUS + CLOSE_MARGIN) {
        this.close();
      }
    }
  }

  // --- Watching the pen --------------------------------------------------------

  const wheel = new Wheel();
  const synthetic = new WeakSet();

  // While the side button is held, the pen's events are swallowed and
  // replayed with only the tip's state, so Excalidraw sees ordinary strokes
  // (with the eraser selected) rather than right-button drags.
  let barrelHeld = false;
  let replayedTipDown = false;
  let touched = false;
  let toolBeforeEraser = null;
  let suppressMenuUntil = 0;
  // Set when a side-button press closed the wheel, until it's released.
  let ignoreBarrel = false;

  function swallow(event) {
    event.preventDefault();
    event.stopImmediatePropagation();
  }

  function replay(type, event, button, buttons) {
    const target = document.elementFromPoint(event.clientX, event.clientY) ?? document.body;
    const copy = new PointerEvent(type, {
      bubbles: true, cancelable: true, composed: true,
      clientX: event.clientX, clientY: event.clientY,
      screenX: event.screenX, screenY: event.screenY,
      pointerId: event.pointerId, pointerType: event.pointerType,
      isPrimary: event.isPrimary, pressure: buttons & TIP ? event.pressure || 0.5 : 0,
      tiltX: event.tiltX, tiltY: event.tiltY, width: event.width, height: event.height,
      button, buttons,
    });
    synthetic.add(copy);
    target.dispatchEvent(copy);
  }

  function onPointer(event) {
    if (synthetic.has(event)) return;
    if (wheel.isOpen) {
      swallow(event);
      wheel.handle(event);
      if (event.buttons & BARREL) ignoreBarrel = true;
      return;
    }
    if (event.pointerType !== "pen") return;
    if (ignoreBarrel) {
      swallow(event);
      suppressMenuUntil = performance.now() + 1000;
      ignoreBarrel = (event.buttons & BARREL) !== 0;
      return;
    }
    if (debug()) console.debug("pen wheel:", event.type, "button", event.button, "buttons", event.buttons);

    const barrel = (event.buttons & BARREL) !== 0;
    const tip = (event.buttons & TIP) !== 0;
    if (barrel && !barrelHeld) {
      barrelHeld = true;
      touched = false;
      toolBeforeEraser = currentTool();
      chooseTool("eraser");
    }
    if (!barrelHeld) return;

    swallow(event);
    suppressMenuUntil = performance.now() + 1000;
    if (tip && !replayedTipDown) {
      touched = replayedTipDown = true;
      replay("pointerdown", event, 0, TIP);
    } else if (!tip && replayedTipDown) {
      replayedTipDown = false;
      replay("pointerup", event, 0, 0);
    } else if (event.type === "pointermove") {
      replay("pointermove", event, -1, tip ? TIP : 0);
    }

    if (!barrel && !replayedTipDown) {
      barrelHeld = false;
      if (toolBeforeEraser && toolBeforeEraser !== "eraser") chooseTool(toolBeforeEraser);
      if (!touched && event.type !== "pointercancel") {
        wheel.open(event.clientX, event.clientY, toolBeforeEraser);
      }
    }
  }

  function onContextMenu(event) {
    if (event.pointerType === "pen" || barrelHeld || performance.now() < suppressMenuUntil) {
      swallow(event);
    }
  }

  for (const type of ["pointerdown", "pointermove", "pointerup", "pointercancel"]) {
    window.addEventListener(type, onPointer, { capture: true });
  }
  window.addEventListener("contextmenu", onContextMenu, { capture: true });
  window.addEventListener(
    "keydown",
    (event) => {
      if (wheel.isOpen && event.key === "Escape") {
        swallow(event);
        wheel.close();
      }
    },
    { capture: true },
  );
})();
