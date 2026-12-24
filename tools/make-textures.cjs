/** Draws the battery label and circuit-board textures used by tools/blender/build_assets.py. */
const { chromium } = require("playwright");
const fs = require("fs");
const path = require("path");
const root = path.join(__dirname, "..");
const out = path.join(__dirname, "blender/textures");
const font = fs.readFileSync(path.join(root, "node_modules/@fontsource-variable/inter/files/inter-latin-wght-normal.woff2")).toString("base64");

(async () => {
  const browser = await chromium.launch();
  const page = await browser.newPage();
  await page.setContent(`<style>@font-face{font-family:I;src:url(data:font/woff2;base64,${font});font-weight:100 900}</style><canvas></canvas>`);
  const data = await page.evaluate(async () => {
    await document.fonts.load('800 100px I');
    const NAVY = "#071b50", BLUE = "#075cea", ORANGE = "#f47721";
    const make = (w, h) => { const c = document.createElement("canvas"); c.width = w; c.height = h; return [c, c.getContext("2d")]; };
    const fit = (g, text, x, y, size, width, color, weight = 750) => {
      g.save(); g.font = `${weight} ${size}px I`; g.fillStyle = color; g.translate(x, y);
      g.scale(width / g.measureText(text).width, 1); g.fillText(text, 0, 0); g.restore();
    };
    const poly = (g, color, p) => { g.fillStyle = color; g.beginPath(); for (let i = 0; i < p.length; i += 2) g.lineTo(p[i], p[i + 1]); g.fill(); };

    const [label, g] = make(1100, 1574);
    g.fillStyle = "#f7f8fb"; g.fillRect(0, 0, 1100, 1574);
    g.save(); g.translate(50, 120); g.scale(0.772, 0.82);
    g.fillStyle = NAVY; g.fill(new Path2D("M72 190 155 22H200L274 188H230L177 66 116 190Z"));
    const sw = new Path2D("M25 182C75 140 130 118 184 112L180 99 241 106 199 143 196 128C140 132 80 150 25 182Z");
    g.strokeStyle = "#f7f8fb"; g.lineWidth = 12; g.stroke(sw); g.fillStyle = ORANGE; g.fill(sw);
    fit(g, "ero", 266, 182, 200, 292, NAVY); fit(g, "Part", 565, 182, 200, 358, BLUE); fit(g, "Hub", 938, 182, 200, 356, ORANGE);
    g.restore();
    fit(g, "SOLID STATE BATTERY", 74, 450, 92, 952, NAVY);
    poly(g, ORANGE, [140, 512, 550, 500, 960, 512, 550, 524]);
    fit(g, "33000", 68, 820, 285, 745, NAVY, 800); fit(g, "mAh", 838, 816, 104, 196, NAVY);
    poly(g, BLUE, [0, 1150, 1100, 830, 1100, 852, 0, 1345]);
    poly(g, ORANGE, [350, 1232, 1100, 874, 1100, 990]);
    fit(g, "POWERING EVERY FLIGHT FORWARD", 130, 1458, 52, 840, NAVY);
    g.fillStyle = NAVY; g.fillRect(52, 1437, 58, 5); g.fillRect(990, 1437, 58, 5);

    // circuit board
    const [pcb, p] = make(512, 512);
    p.fillStyle = "#0b1f3f"; p.fillRect(0, 0, 512, 512);
    let seed = 7; const rnd = () => (seed = (seed * 16807) % 2147483647) / 2147483647;
    p.lineWidth = 3;
    for (let i = 0; i < 150; i++) {
      let x = Math.floor(rnd() * 32) * 16, y = Math.floor(rnd() * 32) * 16;
      p.strokeStyle = rnd() < 0.85 ? "#1d4a86" : "#b08a3c";
      p.beginPath(); p.moveTo(x, y);
      for (let k = 0; k < 3; k++) { if (rnd() < 0.5) x += (rnd() - 0.5) * 160; else y += (rnd() - 0.5) * 160; p.lineTo(x, y); }
      p.stroke(); p.fillStyle = "#d8b35a"; p.beginPath(); p.arc(x, y, 3.5, 0, 7); p.fill();
    }
    for (let i = 0; i < 70; i++) {
      const x = rnd() * 470, y = rnd() * 470, w = 10 + rnd() * 26, h = 6 + rnd() * 14;
      p.fillStyle = "#c9ced8"; p.fillRect(x - 3, y + 1, w + 6, h - 2); p.fillStyle = "#10131a"; p.fillRect(x, y, w, h);
    }
    return { label: label.toDataURL(), pcb: pcb.toDataURL() };
  });
  for (const [name, url] of Object.entries(data)) fs.writeFileSync(path.join(out, `${name}.png`), Buffer.from(url.split(",")[1], "base64"));
  await browser.close();
})();
