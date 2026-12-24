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
| Battery model | ≤ 400 KB | 167 KB |
| All other models | ≤ 1.5 MB | 610 KB |
| Triangles on screen | ≤ 300k | about 119k |
| JavaScript downloaded, gzip | ≤ 500 KB | 488 KB (233 KB referenced by the page itself, the rest with the 3D view) |
| Largest industry image | ≤ 220 KB | 200 KB |
| Draw calls, full aircraft | none set | 156 |

Battery visible 0.6 s and all parts 2.0 s after navigation, on a local server with no network delay. These are not
predictions of real load times.

## Screenshots

`docs/screenshots/before/` is the previous site. `docs/screenshots/after/` covers each storyboard state on desktop and
phone, plus samples at tablet and landscape sizes and the reduced-motion page.

## Not tested

- Frame rate and battery use on real graphics hardware.
- Any physical phone or tablet.
- Safari and Firefox.
- Lighthouse scores on the deployed site.
- A real form service or store (none is configured).

If a low-end phone stutters, the first thing to try is merging parts to cut the 156 draw calls.
