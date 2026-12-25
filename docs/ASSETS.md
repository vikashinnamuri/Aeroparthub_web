# Asset manifest

Manufacturer sites (DJI, Tattu, T-MOTOR, Holybro and others) and the CAD libraries tried were blocked in the build
environment, so **no file here comes from a manufacturer, and none is an authorised manufacturer asset**. The 3D
meshes come from open-source simulation models, which are published under licences that allow commercial reuse.

## Third-party assets

| Used for | Source | Licence | What was changed |
|---|---|---|---|
| Frame, landing gear, flight controller (NXP FMUK66) | `x500_base` in [PX4-gazebo-models](https://github.com/PX4/px4-gazebo-models) `e5997f4`: the NXP HoverGames / Holybro X500 | BSD-3-Clause | Split into the site's part names, scaled up 1.6×, new PBR materials, simplified; screw heads added |
| Motors, 13 in propellers | Same model | BSD-3-Clause | As above; stator winding, shaft, leads and accent ring added; blade tips painted |
| Depth camera (Luxonis OAK-D Lite) | `OakD-Lite`, same repository | BSD-3-Clause | True size; lens details and bracket added |
| Laser rangefinder (LightWare LW20) | `LW20`, same repository | Repository licence, BSD-3-Clause (the folder has none of its own) | True size; strut added |
| Six industry photographs | [Poly Haven](https://polyhaven.com) `citrus_orchard_road`, `peppermint_powerplant`, `machine_shop_02`, `sunset_in_the_chalk_quarry`, `aerodynamics_workshop`, `industrial_pipe_and_valve_01` | CC0 1.0 | Perspective crop of the 360° photograph, light grade (`tools/industry-photos.py`) |
| Studio lighting (`public/env/studio.exr`) | Poly Haven studio HDRI, from npm `@pmndrs/assets` 1.7.0 | CC0 1.0 | None |
| Photographs in `docs/comparison/` (not on the site) | [PX4 user guide](https://github.com/PX4/px4-user_guide), X500 build pages | CC BY 4.0 | Resized, placed beside renders |
| Inter, Space Grotesk | `@fontsource-variable` npm packages | SIL Open Font License | Self-hosted |

The BSD licence requires its notice to travel with the product: it is served at `/third-party-notices.txt` and linked
from the footer. **Keep that file and link.** Source names must not be used to suggest endorsement.

**Before launch, confirm one thing that a licence does not settle:** the frame is recognisably a Holybro X500, and the
incidental truck in the logistics photograph carries a small third-party logo. If AeroPartHub does not sell or want to
show these, replace them.

## Stand-ins (not production-ready)

No licensed mesh was found for these. They are modelled in `tools/blender/` at typical sizes.

| Part | File |
|---|---|
| Battery (the flagship product), its lead and strap | `parts.py` |
| Charger (product card only) | `parts.py` |
| Speed controllers, power board, GNSS module and mast, telemetry radio, receiver | `hardware.py` |
| Brackets, wires, screw heads | `hardware.py` |

## Brand assets

| Asset | Source | Status |
|---|---|---|
| `public/brand/logo*.webp` | Cropped from the supplied reference (`tools/make_logo.py`) | Replace with the official vector logo |
| Battery label | `tools/make-textures.cjs`, drawn to match the reference | Confirm packaging artwork and the 33,000 mAh / solid-state claims |

## Accuracy

- The aircraft is shown about 800 mm between opposite motors; the real X500 is a 500 mm kit. It was scaled so that a
  pack this size (real 6S 33 Ah packs are roughly 200 × 90 × 70 mm and 2 kg or more) does not look impossible on it.
  **It is not an engineered or flight-tested configuration**, and the page says so.
- The battery model is squatter than real packs of that capacity; it follows the supplied picture.
- The motors are the flat "5010" type from the simulation model. The X500 kit is sold with taller 2216 motors.

## Rebuilding

```
python -m venv .venv && .venv/bin/pip install bpy pillow numpy pycollada
sh tools/fetch-sources.sh                        # the licensed meshes, pinned commit
node tools/make-textures.cjs                     # needs Playwright
.venv/bin/python tools/blender/build_assets.py
sh tools/optimize-models.sh
.venv/bin/python tools/blender/render_products.py
.venv/bin/python tools/blender/bake_shadow.py
.venv/bin/python tools/convert-renders.py
.venv/bin/python tools/industry-photos.py
.venv/bin/python tools/blender/compare_views.py  # renders used in docs/COMPARISON.md
```
