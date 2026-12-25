# Technical plan

## 1. Positioning
AeroPartHub supplies hardware for UAVs, robotics and autonomous systems, with batteries as the flagship. The site
builds recognition, explains the ecosystem, collects enquiries and hands shoppers to the existing store. It does
not present AeroPartHub as a drone manufacturer: the aircraft is an illustration of how components relate.

## 2. Visual concept
"From power to flight". One battery, one studio, one continuous camera.

## 3. Information architecture
Hero, Who we are, Battery technology, Hardware ecosystem, Engineering assembly, From power to flight,
Industries, Product discovery, Enterprise and partnerships, Contact and footer. Extra routes: `/privacy`, `/shop`
(placeholder until the store address is set).

## 4. Storyboard and 6. timeline
Progress `p` (0 to 1) covers the six 3D sections. Each section owns a fixed span of `p`, so section heights can
change per device without retiming the animation.

| State | p | Picture |
|---|---|---|
| HERO_BATTERY | 0.00–0.10 | Battery alone, right of the headline, orbit trail |
| ABOUT_BRAND | 0.10–0.20 | Battery crosses to the left and turns |
| BATTERY_TECHNOLOGY | 0.20–0.30 | Close-up; callouts on label, connector and strap |
| EXPLODED_ECOSYSTEM | 0.30–0.45 | Five groups arrive in turn: airframe, propulsion, power, control, imaging |
| FRAME_ASSEMBLY | 0.45–0.55 | Plates, arms and landing gear close up |
| PROPULSION_ASSEMBLY | 0.55–0.65 | Motors seat on the arms |
| ELECTRONICS_ASSEMBLY | 0.65–0.73 | ESCs, power board, flight controller, sensors, radio, camera |
| BATTERY_INTEGRATION | 0.73–0.83 | Battery turns flat, strap folds, settles, lead connects |
| PROPELLER_ASSEMBLY | 0.83–0.90 | Propellers align above the shafts and drop on |
| COMPLETE_DRONE | 0.90–0.945 | Orbit around the finished aircraft |
| TAKEOFF / INDUSTRY_TRANSITION | 0.945–1.00 | Spin-up, lift, exit |

Industries then run as their own pinned sequence.

## 5. 3D architecture
One `<Canvas>` behind the page.

```
Scene
├── Studio (photographed studio HDRI, softboxes, key lights)
├── CameraDirector (framing keyframes)
├── Aircraft
│   ├── Battery
│   ├── Airframe · Propulsion · Electronics · Sensors · Communications
│   └── Propellers
├── EnergyTrail, GroundShadow
└── CalloutProjector (writes to HTML, outside the canvas)
```

Each part's **assembled** transform is its node transform in the GLB. Its **exploded** offset, arrival time and
assembly window are data in `animation/parts.ts`.

## 7. Component hierarchy
```
app/page
├── Navbar, ProgressBar, Loader
├── SceneLayer → Scene → CameraDirector, Aircraft, Effects
├── Story → Hero, About, BatteryTech, Ecosystem, Assembly, Flight
├── Industries, Products, Partners → EnquiryForm
└── Footer
```

## 8. Models
Assembled by script in Blender (`tools/blender/`), exported as GLB and compressed. The airframe, motors, propellers,
flight controller, depth camera and rangefinder are licensed third-party meshes; the battery, charger and remaining
electronics are stand-ins until the client supplies references. See `ASSETS.md` and `CLIENT-ASSETS.md`.

## 9. Camera choreography
Each keyframe says *what* to frame (a target and radius), *from where* (azimuth, elevation) and *into which part
of the screen*. Distance and lens shift are computed from the viewport, so the subject stays in its box on any
aspect ratio. Angles move from product three-quarter, to close-up, to high three-quarter for the exploded view,
to a slow orbit and a low following shot at take-off.

## 10. Scroll synchronisation
One GSAP ScrollTrigger maps scroll to `p`. The render loop damps `p` and evaluates every transform as a pure
function of it. Nothing else writes object transforms, so reverse scrolling and anchor jumps are exact. Time-based
motion is limited to float and rotor spin, whose strength is itself a function of `p`.

## 11. Responsive
Desktop: subject beside the copy. Phone: subject in the space above the copy, measured from the DOM; shorter
sections; lower pixel ratio. Reduced motion or no WebGL: still renders in normal page flow.

## 12. Performance budgets
| Item | Budget |
|---|---|
| Battery model (loads first) | ≤ 400 KB |
| All other 3D models | ≤ 1.5 MB |
| Triangles on screen | ≤ 300k |
| JavaScript, gzip | ≤ 500 KB |
| Each industry image | ≤ 220 KB, lazy |
| Pixel ratio | ≤ 2 desktop, ≤ 1.5 phone, lowered on slow frames |

## 13. Asset optimisation
Meshopt geometry compression, WebP textures, parts merged by material.

## 14. Testing
Type check, static build, scripted browser run: screenshots at each state (desktop and phone), console errors,
reverse-scroll equality, links, form status, WebGL-off and reduced-motion, accessibility scan.

## 15. Deployment
Unchanged: static export to GitHub Pages by `.github/workflows/deploy.yml` on push to `main`.

## Open items (needed from AeroPartHub)
Store address and category links · enquiry inbox or form service · official vector logo · battery measurements,
voltage, connector and approved packaging · component models or photos · contact details and social links ·
privacy policy text · industry photography, if real images are preferred over renders.
