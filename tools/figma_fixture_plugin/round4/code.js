// Round 4 of the figma2lvgl fixture plugin (design doc 13 rev 2, section 6):
// the v0.8.0 styling fixtures. Builds, on the current (empty) page, one
// small frame per case, then reports where Figma places every node.
// Run once on an empty page. Export:
//   1. every frame as one XML (styling.xml) with the FigML exporter;
//   2. every frame as PNG at 1x from Figma's Export panel (right panel,
//      Export, +, 1x, PNG, Export), saved as it is: not copied or pasted
//      through another program, which would lose transparency.

const FONT = { family: "Montserrat", style: "Regular" };

function solid(hex, opacity) {
  const n = parseInt(hex.slice(1), 16);
  const p = { type: "SOLID", color: { r: (n >> 16 & 255) / 255, g: (n >> 8 & 255) / 255, b: (n & 255) / 255 } };
  if (opacity !== undefined) p.opacity = opacity;
  return p;
}
function place(node, parent, x, y) { parent.appendChild(node); node.x = x; node.y = y; return node; }
function rect(name, parent, x, y, w, h, color, radius) {
  const r = figma.createRectangle();
  r.name = name; r.resize(w, h); r.fills = color ? [solid(color)] : [];
  if (radius) r.cornerRadius = radius;
  return place(r, parent, x, y);
}
function ellipse(name, parent, x, y, d, color) {
  const e = figma.createEllipse();
  e.name = name; e.resize(d, d); e.fills = [solid(color)];
  return place(e, parent, x, y);
}
function frame(name, parent, x, y, w, h, fill) {
  const f = figma.createFrame();
  f.name = name; f.resize(w, h); f.fills = fill ? [solid(fill)] : [];
  f.clipsContent = false;
  return place(f, parent, x, y);
}
function text(name, parent, x, y, chars, size, color) {
  const t = figma.createText();
  t.fontName = FONT; t.fontSize = size || 12;
  t.characters = chars; t.name = name; t.fills = [solid(color || "#212121")];
  return place(t, parent, x, y);
}
function button(name, parent, x, y, w, h, label, color, stroke, align) {
  const b = frame(name, parent, x, y, w, h, color);
  if (stroke) { b.strokes = [solid(stroke)]; b.strokeWeight = 4; b.strokeAlign = align; }
  const t = text("label", b, 0, 0, label, 14, "#ffffff");
  t.x = Math.round((w - t.width) / 2); t.y = Math.round((h - t.height) / 2);
  return b;
}
// Form B: a track frame with an indicator child (fraction f of the track
// along the main axis, from the start edge) and an optional knob.
function formB(name, parent, x, y, w, h, track, ind, f, opts) {
  opts = opts || {};
  const t = frame(name, parent, x, y, w, h, track);
  if (opts.radius) t.cornerRadius = opts.radius;
  const vertical = h > w;
  const len = Math.max(0.01, (vertical ? h : w) * f);
  const i = vertical ? rect("indicator", t, 0, h - len, w, len, ind, opts.radius)
                     : rect("indicator", t, 0, 0, len, h, ind, opts.radius);
  if (opts.knob) {
    const k = opts.knob;
    const kx = vertical ? (w - k.d) / 2 : Math.min(w - k.d, Math.max(0, len - k.d / 2));
    const ky = vertical ? Math.min(h - k.d, Math.max(0, h - len - k.d / 2)) : (h - k.d) / 2;
    if (k.round) ellipse("knob", t, kx, ky, k.d, k.color);
    else rect("knob", t, kx, ky, k.d, k.d, k.color, 2);
  }
  return t;
}

const BUILDERS = {
  // Screen fills (doc 13, 3.1): one fill, two fills (the green one is on
  // top in Figma), a gradient only, and none.
  f_screen_fill(f) { f.fills = [solid("#1e88e5")]; text("note", f, 10, 10, "one fill", 12, "#ffffff"); },
  f_screen_two_fills(f) { f.fills = [solid("#e53935"), solid("#43a047")]; text("note", f, 10, 10, "red below, green on top", 12, "#ffffff"); },
  f_screen_gradient(f) {
    f.fills = [{ type: "GRADIENT_LINEAR", gradientTransform: [[1, 0, 0], [0, 1, 0]],
      gradientStops: [{ position: 0, color: { r: 1, g: 0.6, b: 0, a: 1 } }, { position: 1, color: { r: 0.4, g: 0, b: 0.6, a: 1 } }] }];
    text("note", f, 10, 10, "gradient only", 12, "#ffffff");
  },
  f_screen_no_fill(f) { f.fills = []; text("note", f, 10, 10, "no fill", 12); },

  // Form A (one layer) on a light and a dark panel, a saturated and a dull
  // colour, the four kinds of range; and Form A sliders (knob inside).
  f_bars_a(f) {
    const panels = [["panel_light", "#ffffff", 0], ["panel_dark", "#212121", 160]];
    for (const [pname, bg, px] of panels) {
      const p = frame(pname, f, px, 0, 160, 240, bg);
      rect("level_bar", p, 10, 10, 140, 14, "#e53935");
      rect("dull_bar", p, 10, 34, 140, 14, "#8d8d8d");
      rect("offset_bar_20_80", p, 10, 58, 140, 14, "#1e88e5");
      rect("neg_bar_n50_50", p, 10, 82, 140, 14, "#43a047");
      rect("rev_bar_100_0", p, 10, 106, 140, 14, "#fb8c00", 7);
      rect("slider_a", p, 10, 134, 140, 16, "#8e24aa");
      rect("slider_av", p, 130, 160, 16, 70, "#00897b", 8);
    }
  },

  // Form B bars: horizontal and vertical, 0 %, 30 %, 100 %, with and
  // without radius.
  f_bars_b(f) {
    formB("empty_bar", f, 10, 10, 200, 16, "#e0e0e0", "#43a047", 0);
    formB("third_bar", f, 10, 36, 200, 16, "#e0e0e0", "#43a047", 0.3);
    formB("full_bar", f, 10, 62, 200, 16, "#e0e0e0", "#43a047", 1);
    formB("round_bar", f, 10, 88, 200, 16, "#ffe0b2", "#fb8c00", 0.3, { radius: 8 });
    formB("rev_bar_100_0", f, 10, 114, 200, 16, "#e3f2fd", "#1e88e5", 0.3);
    formB("tall_bar", f, 240, 10, 20, 160, "#e0e0e0", "#8e24aa", 0.3);
    formB("tall_round_bar", f, 280, 10, 20, 160, "#e0e0e0", "#8e24aa", 1, { radius: 10 });
  },

  // Form B sliders: an ellipse knob and a square knob, horizontal and
  // vertical.
  f_sliders_b(f) {
    formB("round_slider", f, 20, 20, 200, 12, "#e0e0e0", "#1e88e5", 0.3, { radius: 6, knob: { d: 24, round: true, color: "#0d47a1" } });
    formB("square_slider", f, 20, 70, 200, 12, "#e0e0e0", "#e53935", 0.7, { knob: { d: 20, round: false, color: "#b71c1c" } });
    formB("empty_slider", f, 20, 120, 200, 12, "#e0e0e0", "#43a047", 0, { radius: 6, knob: { d: 24, round: true, color: "#1b5e20" } });
    formB("tall_slider", f, 270, 20, 12, 180, "#e0e0e0", "#8e24aa", 0.3, { radius: 6, knob: { d: 24, round: true, color: "#4a148c" } });
  },

  // Lists and a grid: auto-layout padding and spacing, and none.
  f_list_layout(f) {
    const a = frame("list_padded", f, 10, 10, 140, 200, "#eceff1");
    a.layoutMode = "VERTICAL"; a.primaryAxisSizingMode = "FIXED"; a.counterAxisSizingMode = "FIXED";
    a.paddingLeft = 8; a.paddingRight = 8; a.paddingTop = 12; a.paddingBottom = 12; a.itemSpacing = 6;
    a.cornerRadius = 6; a.strokes = [solid("#90a4ae")]; a.strokeWeight = 1; a.strokeAlign = "INSIDE";
    const b = frame("list_plain", f, 160, 10, 70, 200, "#fff3e0");
    const g = frame("grid_cells", f, 240, 10, 70, 200, "#e8eaf6");
    g.layoutMode = "HORIZONTAL"; g.layoutWrap = "WRAP"; g.primaryAxisSizingMode = "FIXED"; g.counterAxisSizingMode = "FIXED";
    g.paddingLeft = g.paddingRight = g.paddingTop = g.paddingBottom = 4; g.itemSpacing = 4; g.counterAxisSpacing = 4;
  },

  // Strokes inside, centred on and outside the edge (doc 13, 3.5).
  f_strokes(f) {
    button("btn_inside", f, 20, 30, 120, 40, "Inside", "#1e88e5", "#0d47a1", "INSIDE");
    button("btn_center", f, 20, 100, 120, 40, "Center", "#1e88e5", "#0d47a1", "CENTER");
    button("btn_outside", f, 20, 170, 120, 40, "Outside", "#1e88e5", "#0d47a1", "OUTSIDE");
    const p = frame("panel_outside", f, 180, 30, 120, 60, "#ffe0b2");
    p.strokes = [solid("#e65100")]; p.strokeWeight = 4; p.strokeAlign = "OUTSIDE";
  },
};

// ---- Report ---------------------------------------------------------------
const FRAMEY = new Set(["FRAME", "COMPONENT", "INSTANCE"]);
function absXY(n) { return [n.absoluteTransform[0][2], n.absoluteTransform[1][2]]; }
function r2(v) { return Math.round(v * 100) / 100; }
function report(screen) {
  const [sx, sy] = absXY(screen);
  const rows = [];
  function walk(node) {
    let anc = node.parent;
    while (anc && !FRAMEY.has(anc.type)) anc = anc.parent;
    const [ax, ay] = absXY(node), [px, py] = absXY(anc);
    rows.push({ name: node.name, type: node.type, parent: node.parent.name,
      xml_x: r2(ax - px), xml_y: r2(ay - py), screen_x: r2(ax - sx), screen_y: r2(ay - sy),
      w: r2(node.width), h: r2(node.height) });
    if ("children" in node && node.type !== "INSTANCE") for (const c of node.children) walk(c);
  }
  for (const c of screen.children) walk(c);
  return { screen: screen.name, size: [screen.width, screen.height],
           fills: (screen.fills || []).map(p => p.type), nodes: rows };
}

async function main() {
  await figma.loadFontAsync(FONT);
  const frames = [];
  let col = 0, row = 0;
  for (const name of Object.keys(BUILDERS)) {
    const f = frame(name, figma.currentPage, col * 360, row * 280, 320, 240, "#ffffff");
    f.clipsContent = true;
    BUILDERS[name](f);
    frames.push(f);
    if (++col === 4) { col = 0; row++; }
  }
  const out = JSON.stringify({ plugin: "figma2lvgl fixture round 4", frames: frames.map(report) }, null, 1);
  figma.viewport.scrollAndZoomIntoView(frames);
  figma.showUI(
    "<p style='font:12px sans-serif'>Copy this report and send it with the exports (save it as figma_positions.json):</p>" +
    "<textarea style='width:100%;height:85%;font:11px monospace'>" +
    out.replace(/&/g, "&amp;").replace(/</g, "&lt;") + "</textarea>",
    { width: 480, height: 600 });
}

main().catch(e => figma.closePlugin("round 4 failed: " + e.message));
