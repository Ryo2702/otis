# GLOM reconstruction — 21 October 2026

Status: **work in progress; likeness gates have not passed**.

## Dark skin and lighting — 21 October 2026

The animated Blender source and GLB now use deeper warm brown skin with a subtle
coat highlight. Both eyelids share the same material. The Blender studio has
less fill light and a warm rim light; the website uses matching warm lighting,
reduced ambient light, baked self-shadowing and a shadow-receiving ground plane.
`scripts/darken_skin.py` reproduces the material and studio changes. Neutral
coordinate hashes remain unchanged, and all ten exported clips pass validation.
The website model and loading poster were regenerated. All 13 website tests and
the production build pass. Desktop and mobile Chromium previews loaded without
page errors and were visually checked; see `renders/dark-skin-website-desktop.png`,
`renders/dark-skin-website-mobile.png` and `renders/dark-skin-front.png`.

## Back repair — 21 October 2026

`OTIS_actions.blend` restores the recessed upper-right back from the intact left
surface, blends the join, and retains all 486,608 skin vertices and 578,079 faces.
The defect was a displaced patch, not an open mesh boundary. The same correction
was applied to every facial shape key, retaining the existing expression deltas,
weights, UVs and ten animation clips. The neutral baseline now records this repair.

`scripts/repair_back.py` reproduces the repair on the previous animated source and
checks the local surface, finite coordinates and watertight topology. Historical
milestones remain unchanged. Previews: `renders/repaired-back-back.png`,
`renders/repaired-back-side.png`, and `renders/repaired-back-top.png`.

The saved model passed `verify_scene.py`, `verify_actions.py` and
`verify_actions_glb.py`, including all ten neutral endpoints and blink occlusion.
The animated GLB and website GLB/buffer were regenerated; `npm run assets`
verified exact preservation of all eight meshes, morphs, rig data and ten clips.
All 13 website tests and the production build passed; browser UI checks were not rerun.
Blender's live connection did not respond;
reopen `OTIS_actions.blend` to see the saved change in an existing Blender window.

## Latest face revision — milestone 12

`milestones/OTIS_12_lower_brows.blend` lowers the brows by up to 14 reference
pixels and the wrinkles beneath the eyes by up to 16, with smooth falloff into
the surrounding skin. It starts from milestone 11 and preserves the eyeballs,
polygon counts and irregular topology. It is open in the live Blender session.

`renders/lower-brows-front.png` is the reviewed 900 × 900 front render. No new
side or three-quarter render was made for this small positional adjustment.
The saved file reopened in a separate Blender process and passed the same
finite-coordinate, manifold, boundary, loose-vertex and preserved-scene checks.
`lower_brows_and_eye_folds()` in `scripts/sculpt_face.py` reproduces this change
on a copy of milestone 11; it checks the expected stage and local deformation.

## Previous face revision — milestone 11

The live session was using milestone 03 with unsaved changes and jagged front
geometry. Its complete state was preserved in
`milestones/OTIS_08_before_organic_face.blend` before editing.

**`milestones/OTIS_11_organic_face.blend`** is the source for the latest adjustment,
with the front camera restored to 90 mm.
Milestones 09 and 10 are intermediate steps, not the current result.

Changes made for the request to match the front face and use uneven polygons:

- Relaxed the damaged front surface and aligned facial landmarks to the original.
- Added integrated, asymmetric brows and under-eye flesh; recessed the eye openings.
- Reshaped the closed, downturned mouth, softened the chin, and cut small nostrils.
- Built four continuous forehead rolls with varying thickness and shallow skin
  creases sampled from local contrast in the original front reference.
- Applied adaptive topology: the skin has 486,608 vertices and 578,079 polygons,
  including 182,942 triangles and 395,137 quads. Polygon areas vary with the surface;
  the 90th-percentile area is about 7.8 times the 10th-percentile area.

The original five reference files still pass their SHA-256 checks. A separate
background Blender process reopened milestone 11 and ran `scripts/verify_scene.py`:
all four model meshes contain finite coordinates, materials, zero boundary edges,
zero non-manifold edges and zero loose vertices. The original scene and all five
reference objects remain present. These checks do not prove absence of every
possible surface self-intersection.

Reviewed renders:

- `renders/organic-face-front.png` — 900 × 900, 64 Cycles samples.
- `renders/organic-face-three-quarter.png` — 900 × 900, 32 Cycles samples.

The face remains an approximation: eye openings are more rounded, cheeks and chin
are simpler, and the fine folds differ from the photo. Side/body proportions and
the remaining views need further likeness review. No final GLB or final-model
claim was made. The procedural pore material has not been export-validated.

`scripts/sculpt_face.py` records the stages. On a copy of the milestone-08 backup,
load that script and run `repair()`, `prepare()`, `folds()`, `anatomy()`,
`sculpt_details()`, `finish()`, `forehead_rolls()`, then `presentation()` in order.
Each stage checks the expected state; do not run it over milestone 11.

## Earlier reconstruction history

The Blender MCP connection succeeded with Blender 5.2.2 and add-on protocol 13.
Telemetry and external asset/generation integrations were off. In a separate test
scene, MCP created and independently inspected `OTIS_MCP_TEST`, confirmed its mesh,
origin and material, then removed it and restored the original scene. The original
Cube, Camera and Light remain intact in `Scene`.

All five original images were visually inspected earlier, remain checksum-valid,
and were checked from Blender. Packed reference image empties are stored separately
in `OTIS_REFERENCES`. Geometry is in `OTIS_MODEL`, and cameras/lights/ground are in
`OTIS_STUDIO`, within the new `OTIS_RECONSTRUCTION` scene.

## Saved work

- `milestones/OTIS_01_blockout.blend`: body, head, limbs, eyes and studio.
- `milestones/OTIS_02_primary_details.blend`: first fold/face pass; superseded.
- `milestones/OTIS_03_refined.blend`: latest confirmed saved geometry; continuous
  skin folds, eyelids, muzzle, nose cavities, chin, toes and curled tail.
- `renders/review-03-front.png`: first rendered front comparison.
- `renders/review-04-front.png`: lower front camera and revised skin/lighting;
  these settings are reproduced at the start of `scripts/refine_otis.py`.

The third milestone was reopened in a separate background Blender process with
auto-execution disabled. `scripts/verify_scene.py` confirmed four nonempty mesh
objects with materials, finite coordinates, and zero boundary/non-manifold edges
or loose vertices. The skin has 225,385 vertices and 225,278 faces. The original
scene, empty connection-test scene and five reference objects were also verified.
This proves saved geometry integrity, not likeness.

## Visual comparison and remaining corrections

1. **Forehead/face:** the forehead needs clearer stacked folds and the inner brows
   need more weight. The front camera was too high; lowering it improved facial
   landmark alignment. The current facial sculpt remains too simplified.
2. **Eye spacing/sockets:** spacing is broadly comparable in the corrected camera,
   but eyelids and lower-eye folds need closer matching to the original.
3. **Profile/head-to-body ratio:** the body remains too smooth and the crown needs
   more height. Side and three-quarter viewport checks exist; final comparable
   renders and review are still required.
4. **Back wrinkles/tail:** rear folds are too shallow. The tail has actual curled
   geometry, but its thickness and position still need a rendered comparison.
5. **Legs/feet:** all four legs and sixteen rounded toes are present. Limb folds
   are too regular, and chest/belly fullness should be closer to the references.

## Interrupted refinement and recovery

The next refinement call returned `Communication error with Blender: No data
received`; a subsequent scene inspection did not immediately return. Do not
blindly retry the write: the script may still be executing or may have partially
modified the live scene.

The slow loop read a mesh vertex normal after moving the preceding vertex, which
can force repeated normal recalculation. `scripts/refine_otis.py` now caches all
normals before the loop. The corrected script is intended to run from milestone
03, not on a potentially half-modified live mesh.

First inspect Blender and the milestone directory. If a new milestone 04 exists,
inspect it before deciding whether to keep it. If Blender remains unresponsive,
restart it and reopen `milestones/OTIS_03_refined.blend`, then restart the add-on
server. Resume through MCP, inspect the scene, and execute the corrected refinement
script once. It has a stage assertion and refuses to overwrite its milestone.

Afterward, render and compare all five views, fix substantial mismatches, and
verify the final Blender and GLB files. The procedural pore shader introduced by
the refinement must be baked or replaced with glTF-compatible material data before
export; it has not yet been export-validated.

`OTIS.blend` and `OTIS.glb` have **not** been produced. The five final renders are
also pending. No likeness approval or finished-model claim is made.
