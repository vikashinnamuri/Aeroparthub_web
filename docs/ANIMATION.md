# Animation and responsive implementation

## One number drives everything

`animation/useStoryScroll.ts` holds the only ScrollTrigger. It turns the scroll position into a progress value `p`
(0 to 1) and writes it to `animation/store.ts`. The render loop damps `p` towards that value, then every transform
is computed as a pure function of it. Scrolling back therefore retraces the story exactly, and jumping to an anchor
lands in the correct state. React never re-renders while scrolling.

Each section holds its own span of `p` (`stageRanges`), so section heights can differ per device without retiming.

## Who moves what

| Thing | File | Rule |
|---|---|---|
| Camera | `components/scene/Director.tsx`, keys in `animation/camera.ts` | Nothing else moves the camera |
| Battery and parts | `components/scene/Aircraft.tsx`, data in `animation/parts.ts` | Nothing else moves them |
| Trail and shadows | `components/scene/Effects.tsx` | Strength derived from `p` |
| Labels and leader lines | `components/scene/Callouts.tsx`, text in `content/callouts.ts` | HTML positioned from the projected 3D point |

Only the idle float, the opening reveal, pointer response and rotor spin use the clock, and `p` sets their strength.

## Storyboard

| `p` | State | What happens |
|---|---|---|
| 0.00–0.10 | Hero | Battery enters, turns into place, camera closes in; headline rises |
| 0.10–0.20 | Who we are | Battery crosses to the other side |
| 0.20–0.27 | Battery technology | Close-up with callouts |
| 0.27–0.44 | Ecosystem | Parts arrive; the five groups are highlighted in turn and the rest fade back |
| 0.47–0.55 | Airframe | Plates, arms and landing gear close up |
| 0.55–0.63 | Propulsion | Motors line up over the arms and seat |
| 0.65–0.73 | Electronics | Speed controllers, boards, sensors, radios and camera take their places |
| 0.74–0.82 | Power | Battery turns flat, comes down in front, strap folds, slides into its mount under the frame, lead connects |
| 0.83–0.89 | Propellers | Line up above the shafts and drop on |
| 0.89–0.945 | Complete | Orbit around the finished aircraft |
| 0.945–1.00 | Flight | Rotors spin up, lift-off, shadow spreads and fades, camera follows |

Industries then run as a second pinned sequence: one full-width photograph per industry, crossfading with a small parallax.

## Framing on any screen

A camera key says what to frame (target, half width, half height) and from where (azimuth, elevation). The section
says which part of the screen the subject belongs in. Camera distance and lens shift are computed from those and the
viewport size.

## Responsive behaviour

| Screen | Layout |
|---|---|
| Wide | Text beside the subject |
| Phone, upright | Subject in the space above the text, measured from the page; shorter sections; fewer labels; compact lists |
| Phone, on its side | Side by side with reduced copy |
| Reduced motion, no WebGL, model or context failure | Still renders in normal page flow; no scroll animation |
| No JavaScript | All text and the form are readable |
