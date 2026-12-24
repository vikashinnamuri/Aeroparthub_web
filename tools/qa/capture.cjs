/**
 * Drives the built site to each storyboard state and takes a screenshot.
 *
 *   node tools/qa/capture.cjs <url> <out-dir> <desktop|phone|phone-small|tablet|landscape> [name,name]
 */
const { chromium } = require("playwright");
const fs = require("fs");

const STATES = [
  ["01-hero", 0], ["02-about", 0.14], ["03-battery-tech", 0.25], ["04-ecosystem-propulsion", 0.335],
  ["05-exploded", 0.425], ["06-frame-assembly", 0.535], ["07-partial-assembly", 0.63], ["08-electronics", 0.69],
  ["09-battery-integration", 0.77], ["10-battery-mounted", 0.822], ["11-propellers", 0.866], ["12-complete", 0.905],
  ["13-takeoff", 0.975],
];
const AFTER = ["14-industry-1", "15-industry-3", "16-industry-6", "17-products", "18-partners", "19-footer"];

const url = process.argv[2] || "http://localhost:4173/Aeroparthub_web/";
const out = process.argv[3] || "docs/screenshots/after";
const device = process.argv[4] || "desktop";
const only = process.argv[5] ? process.argv[5].split(",") : null;
const touch = (width, height) => ({ viewport: { width, height }, isMobile: true, hasTouch: true });
const options = {
  desktop: { viewport: { width: 1440, height: 810 } },
  phone: touch(390, 780),
  "phone-small": touch(375, 620),
  tablet: touch(820, 1100),
  landscape: touch(844, 390),
}[device];

(async () => {
  fs.mkdirSync(out, { recursive: true });
  const browser = await chromium.launch({ args: ["--use-angle=swiftshader", "--enable-unsafe-swiftshader"] });
  const page = await (await browser.newContext(options)).newPage();
  const problems = [];
  page.on("console", (m) => ["error", "warning"].includes(m.type()) && !/GPU stall|swiftshader|Clock: This module/i.test(m.text()) && problems.push(`${m.type()}: ${m.text().slice(0, 240)}`));
  page.on("pageerror", (e) => problems.push(`pageerror: ${e.message}`));
  page.on("response", (r) => r.status() >= 400 && problems.push(`${r.status()} ${r.url()}`));

  await page.goto(url, { waitUntil: "load" });
  await page.waitForFunction(() => window.__scene && window.__scene.rig.parts.size > 10, null, { timeout: 90000 });

  const settle = () => page.evaluate(() => new Promise((done) => {
    const { story, rig } = window.__scene;
    rig.intro = 1;
    let frames = 0;
    const step = () => {
      story.p = story.target; // skip the damping: software rendering is slow
      if (++frames < 14) requestAnimationFrame(step); else done();
    };
    requestAnimationFrame(step);
  }));
  const shot = async (name) => {
    await page.waitForTimeout(650); // let CSS fades finish
    await page.screenshot({ path: `${out}/${device}-${name}.jpg`, type: "jpeg", quality: 82 });
  };

  for (const [name, p] of STATES) {
    if (only && !only.includes(name)) continue;
    await page.evaluate((p) => {
      // invert the scroll mapping in useStoryScroll
      const root = document.getElementById("story");
      const view = innerHeight;
      const ranges = { top: [0, 0.035], about: [0.1, 0.17], "power-systems": [0.2, 0.265], ecosystem: [0.3, 0.44], technology: [0.465, 0.915], flight: [0.945, 1] };
      const points = Object.entries(ranges).flatMap(([id, [a, b]]) => {
        const el = root.querySelector(`[data-stage="${id}"]`);
        const top = el.offsetTop;
        return [[top, a], [top + Math.max(el.offsetHeight - view, 1), b]];
      });
      let y = points.at(-1)[0];
      for (let i = 1; i < points.length; i++) {
        const [y0, p0] = points[i - 1];
        const [y1, p1] = points[i];
        if (p <= p1) { y = y0 + ((y1 - y0) * Math.max(0, p - p0)) / (p1 - p0); break; }
      }
      scrollTo({ top: y, behavior: "instant" });
    }, p);
    await page.waitForTimeout(120);
    await settle();
    await shot(name);
  }

  for (const name of AFTER) {
    if (only && !only.includes(name)) continue;
    await page.evaluate((name) => {
      const abs = (el) => el.getBoundingClientRect().top + scrollY;
      let y;
      if (name.startsWith("14") || name.startsWith("15") || name.startsWith("16")) {
        const s = document.getElementById("industries");
        const i = name.startsWith("14") ? 0 : name.startsWith("15") ? 2 : 5;
        y = abs(s) + ((s.offsetHeight - innerHeight) * i) / 5;
      } else if (name.startsWith("17")) y = abs(document.getElementById("products"));
      else if (name.startsWith("18")) y = abs(document.getElementById("partners"));
      else y = document.body.scrollHeight;
      scrollTo({ top: y, behavior: "instant" });
    }, name);
    await page.evaluate(() => Promise.all([...document.images].filter((i) => i.getBoundingClientRect().top < innerHeight * 2 && i.offsetParent).map((i) => i.decode().catch(() => {}))));
    await shot(name);
  }

  const info = await page.evaluate(() => ({
    overflow: document.documentElement.scrollWidth - innerWidth,
    calls: window.__scene.gl.info.render.calls,
    triangles: window.__scene.gl.info.render.triangles,
  }));
  console.log(device, JSON.stringify(info));
  console.log(problems.length ? [...new Set(problems)].join("\n") : `${device}: no console errors, warnings or failed requests`);
  await browser.close();
})();
