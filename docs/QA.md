# Test results

Production build, served locally, Chromium with **software** 3D rendering.

## Behaviour (`node tools/qa/checks.cjs <url>`)

All checks pass: reverse scroll returns every part to the same position, in-page and internal links, navigation
landing positions, phone menu, tap target height, alt text and labels, still-image fallback for reduced motion, no
WebGL, lost WebGL context and failed model downloads, readable page without JavaScript, and a disabled form when no
form service is set. With a mock form service (`--form`), success and server error are each reported correctly.

An axe-core scan (WCAG 2.1 A and AA plus best practice) of the desktop and phone home page, `/privacy` and `/shop`
reported no violations after one fix.

## Weight

| Item | Budget | Measured |
|---|---|---|
| Battery model | ≤ 400 KB | 249 KB |
| All other models | ≤ 1.5 MB | 1.44 MB (was 610 KB with the procedural models) |
| Studio lighting map | none set | 111 KB |
| Triangles on screen | ≤ 300k | about 105k |
| JavaScript downloaded, gzip | ≤ 500 KB | 489 KB |
| Largest industry image | ≤ 220 KB | 190 KB |
| Draw calls, full aircraft | none set | about 135 |

Load times were not measured again. The models are larger than before, so expect the aircraft to appear later on a
slow connection.

## Screenshots

`docs/screenshots/before/` is the site with the procedural models and scenes; `docs/screenshots/after/` is the current
one. They cover the storyboard states on desktop and phone, samples at tablet and landscape sizes and the
reduced-motion page. Pairs side by side are in [COMPARISON.md](COMPARISON.md).

## Not tested

- Frame rate and battery use on real graphics hardware.
- Any physical phone or tablet.
- Safari and Firefox.
- Lighthouse scores on the deployed site.
- A real form service or store (none is configured).

If a low-end phone stutters, the first thing to try is merging parts to cut the draw calls.
