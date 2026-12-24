/**
 * Behaviour checks against a served production build.
 *
 *   node tools/qa/checks.cjs <url> [screenshot-dir]
 *   node tools/qa/checks.cjs <url> --form        (build with NEXT_PUBLIC_ENQUIRY_ENDPOINT=https://enquiry.test/send)
 */
const { chromium } = require("playwright");

const url = process.argv[2] || "http://localhost:4173/Aeroparthub_web/";
const arg = process.argv[3];
let failed = 0;
const check = (ok, name, detail = "") => {
  if (!ok) failed++;
  console.log(`${ok ? "PASS" : "FAIL"}  ${name}${detail ? `  (${detail})` : ""}`);
};

(async () => {
  const browser = await chromium.launch({ args: ["--use-angle=swiftshader", "--enable-unsafe-swiftshader"] });
  const open = async (options = {}, prepare) => {
    const context = await browser.newContext({ viewport: { width: 1280, height: 720 }, ...options });
    const page = await context.newPage();
    if (prepare) await prepare(page);
    await page.goto(url, { waitUntil: "load" });
    return page;
  };
  const ready = (page) => page.waitForFunction(() => window.__scene && window.__scene.rig.parts.size > 10, null, { timeout: 90000 });
  const isStill = (page) => page.evaluate(() => document.documentElement.classList.contains("still"));

  if (arg === "--form") {
    for (const [status, expected] of [[200, "Enquiry sent"], [500, "could not be sent"]]) {
      let body = null;
      const page = await open({ reducedMotion: "reduce" }, (p) =>
        p.route("https://enquiry.test/**", (route) => {
          if (route.request().method() === "POST") body = route.request().postDataJSON();
          route.fulfill({ status, headers: { "access-control-allow-origin": "*", "access-control-allow-headers": "*" }, body: "{}" });
        }),
      );
      await page.fill("#name", "Test Person");
      await page.fill("#email", "test@example.com");
      await page.selectOption("#requirement", { index: 1 });
      await page.fill("#message", "Test message");
      await page.click("#contact button");
      await page.waitForFunction((t) => document.querySelector('#contact [role="status"]').textContent.includes(t), expected, { timeout: 10000 }).catch(() => {});
      const text = await page.textContent('#contact [role="status"]');
      check(text.includes(expected) && body?.email === "test@example.com", `form reports the real result for HTTP ${status}`, text);
    }
  } else {
    // ---- scroll story: the same position must give the same picture in either direction
    const page = await open();
    await ready(page);
    const sweep = (order) => page.evaluate(async (order) => {
      const { story, rig } = window.__scene;
      const frame = () => new Promise((r) => requestAnimationFrame(r));
      const out = {};
      rig.intro = 1; // the opening reveal is time-based, not scroll-based
      for (const p of order) {
        for (let i = 0; i < 4; i++) { story.target = story.p = p; await frame(); }
        out[p] = [...rig.parts].map(([name, o]) => [name, o.visible, ...(o.visible && !(name === "battery" && p < 0.3) ? [ // in its showcase the battery floats gently
        o.position.x, o.position.y, o.position.z, o.scale.x].map((v) => v.toFixed(3)) : [])].join()).sort().join("|");
      }
      return out;
    }, order);
    const points = [0.25, 0.33, 0.42, 0.5, 0.6, 0.69, 0.76, 0.85, 0.91];
    const forward = await sweep(points);
    const back = await sweep([...points].reverse());
    const differing = points.filter((p) => forward[p] !== back[p]);
    check(!differing.length, "scrolling back retraces the assembly exactly", differing.length ? `differs at ${differing}` : `${points.length} positions, ${forward[0.91].split("|").length} parts`);

    const work = [];
    for (const p of [0.03, 0.42, 0.91]) {
      work.push(await page.evaluate(async (p) => {
        const { story, gl } = window.__scene;
        for (let i = 0; i < 3; i++) { story.target = story.p = p; await new Promise((r) => requestAnimationFrame(r)); }
        return `p=${p}: ${gl.info.render.calls} calls, ${gl.info.render.triangles} triangles`;
      }, p));
    }
    console.log(`INFO  render work: ${work.join("; ")}`);

    // ---- links and navigation
    const links = await page.$$eval("a[href]", (as) => as.map((a) => a.getAttribute("href")));
    const broken = await page.evaluate((links) => links.filter((h) => h.startsWith("#") && !document.querySelector(h)), links);
    check(!broken.length, "every in-page link has a target", broken.join(" "));
    const pages = [...new Set(links.filter((h) => h.startsWith("/")).map((h) => h.split(/[?#]/)[0]))];
    const bad = [];
    for (const path of pages) if ((await page.request.get(new URL(path, url).href)).status() !== 200) bad.push(path);
    check(!bad.length, "internal pages load", pages.join(" "));
    for (const id of ["about", "power-systems", "technology", "industries", "contact"]) {
      await page.evaluate(() => scrollTo({ top: 0, behavior: "instant" }));
      await page.waitForTimeout(150);
      await page.click(`header nav a[href="#${id}"]`);
      const landed = await page.waitForFunction((id) => Math.abs(document.getElementById(id).getBoundingClientRect().top) < 100, id, { timeout: 15000 }).then(() => true, () => false);
      check(landed, `navigation link reaches #${id}`);
    }

    // ---- loading weight
    const sizes = await page.evaluate(() => performance.getEntriesByType("resource").map((r) => [r.name, r.encodedBodySize]));
    const total = (re) => Math.round(sizes.filter(([n]) => re.test(n)).reduce((a, [, s]) => a + s, 0) / 1024);
    console.log(`INFO  transferred (uncompressed server): js ${total(/\.js$/)} KB, models ${total(/\.glb$/)} KB, images ${total(/\.(webp|jpg|png)$/)} KB, fonts ${total(/\.woff2$/)} KB`);

    // ---- WebGL context lost while running
    await page.evaluate(() => window.__scene.gl.forceContextLoss());
    await page.waitForTimeout(800);
    check((await isStill(page)) && !(await page.$("canvas")), "lost WebGL context falls back to still images");

    // ---- ways the 3D view can be unavailable
    const fallbacks = [
      ["reduced motion", { reducedMotion: "reduce" }, null],
      ["no WebGL", {}, (p) => p.addInitScript(() => { const get = HTMLCanvasElement.prototype.getContext; HTMLCanvasElement.prototype.getContext = function (type, ...a) { return /webgl/.test(type) ? null : get.call(this, type, ...a); }; })],
      ["battery model fails to load", {}, (p) => p.route("**/battery.glb", (r) => r.abort())],
      ["drone model fails to load", {}, (p) => p.route("**/drone.glb", (r) => r.abort())],
    ];
    for (const [name, options, prepare] of fallbacks) {
      const p = await open(options, prepare);
      const ok = await p.waitForFunction(() => document.documentElement.classList.contains("still"), null, { timeout: 30000 }).then(() => true, () => false);
      await p.waitForTimeout(900);
      const seen = await p.evaluate(() => ({
        stills: [...document.querySelectorAll(".still-only")].filter((i) => i.offsetParent).length,
        title: document.querySelector("h1").getBoundingClientRect().height > 0,
        loader: getComputedStyle(document.querySelector(".loader")).visibility === "visible" && getComputedStyle(document.querySelector(".loader")).display !== "none",
      }));
      check(ok && seen.stills === 3 && seen.title && !seen.loader, `${name}: still images and full content`, JSON.stringify(seen));
      if (arg && name === "reduced motion") await p.screenshot({ path: `${arg}/desktop-20-reduced-motion.jpg`, type: "jpeg", quality: 82 });
    }
    const noJs = await open({ javaScriptEnabled: false });
    const visible = await noJs.locator("h1, #about-title, #technology-title, #contact").evaluateAll((els) => els.filter((e) => e.getBoundingClientRect().height > 0 && getComputedStyle(e).opacity !== "0").length);
    check(visible === 4 && !(await noJs.locator(".loader").isVisible()), "without JavaScript the content is readable", `${visible}/4`);

    // ---- phone menu
    const phone = await open({ viewport: { width: 390, height: 780 }, isMobile: true, hasTouch: true, reducedMotion: "reduce" });
    await phone.tap('button[aria-controls="mobile-menu"]');
    const opened = await phone.isVisible("#mobile-menu");
    await phone.tap('#mobile-menu a[href="#industries"]');
    await phone.waitForTimeout(700);
    check(opened && !(await phone.isVisible("#mobile-menu")), "phone menu opens and closes after a choice");
    const small = await phone.evaluate(() => [...document.querySelectorAll("button, .btn, nav a")].filter((e) => e.offsetParent && e.getBoundingClientRect().height < 43).map((e) => e.textContent.trim() || e.getAttribute("aria-label")));
    check(!small.length, "phone tap targets are at least 44px tall", small.slice(0, 5).join(", "));
    const unlabeled = await phone.evaluate(() => ({
      alt: [...document.images].filter((i) => !i.hasAttribute("alt")).length,
      fields: [...document.querySelectorAll("input,select,textarea")].filter((f) => !f.labels.length).length,
      h1: document.querySelectorAll("h1").length,
    }));
    check(!unlabeled.alt && !unlabeled.fields && unlabeled.h1 === 1, "images have alt text, fields have labels, one h1", JSON.stringify(unlabeled));
    check(await phone.isDisabled("#contact button"), "unconfigured form cannot pretend to send");
  }
  await browser.close();
  console.log(failed ? `${failed} check(s) failed` : "all checks passed");
  process.exitCode = failed ? 1 : 0;
})();
