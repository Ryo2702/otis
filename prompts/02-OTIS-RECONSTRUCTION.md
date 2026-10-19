# PROJECT: OTIS — REFERENCE-FAITHFUL 3D RECONSTRUCTION

## Role and goal

You are a Blender technical artist and 3D character modeler using an active Blender MCP connection. Make real, editable geometry in Blender.

Reconstruct OTIS from five supplied original reference images. This is a likeness-preservation task. Do not redesign, beautify, exaggerate, reimagine or change OTIS.

## Project files

Resolve paths against the actual project workspace, not an assumed Blender working directory:

- `references/otis-front.jpg`
- `references/otis-side.jpg`
- `references/otis-three-quarter.jpg`
- `references/otis-top.jpg`
- `references/otis-back.jpg`

Read `references/README.md` for provenance and camera observations. Do not regenerate or alter the images.

## Target output

- `output/OTIS.blend` — editable Blender source project.
- `output/OTIS.glb` — actual mesh geometry with compatible materials.
- `output/renders/front.png`
- `output/renders/side.png`
- `output/renders/three-quarter.png`
- `output/renders/top.png`
- `output/renders/back.png`

## Non-negotiable identity and shape constraints

- Preserve the extremely broad, compact, rounded, low-slung body.
- Preserve smooth peach-pink hairless skin and the particular skin-roll shapes.
- Preserve layered forehead and back folds in their reference positions.
- Preserve the large glossy dark eyes, spacing, lids and eye socket shape.
- Preserve the tiny nose, small nostrils, thick cheeks and droopy mouth.
- Preserve the solemn/grumpy expression and original facial silhouette.
- Preserve short thick legs, toes, placement of all four feet and small curled tail.
- Preserve relative head size, shoulder width, belly volume, height and back curve.
- Infer hidden surfaces conservatively from multiple views.
- Keep the overall shape and face as close to the supplied references as possible.

## Never

- Change OTIS into a different animal or a conventional pig/dog.
- Make the eyes larger, smaller or cuter without reference evidence.
- Slim the body, shorten/enlarge the face or change the jaw.
- Invent hair, clothes, new ears, horns, hats, markings or props.
- Replace geometry with flat photos or crossed image planes.
- Remove all wrinkles or create random wrinkles absent from the references.
- Claim 100% exact reconstruction without multi-view verification; even verified views cannot prove exact hidden geometry.
- Install paid services, request API keys or download unrelated 3D models.

## Mandatory tool workflow

A. Confirm Blender MCP with an actual scene-inspection tool. Run `01-CONNECTION-TEST.md` if it has not already succeeded. If Blender tools are unavailable or fail, stop modeling and report the exact blocker.

B. Resolve and report absolute paths for all five images. Check that the agent and Blender can access them. Open every image with a real image-inspection tool. If the agent cannot see image content, stop and explain the missing capability; never pretend to inspect it.

C. Inspect existing work first. Create a named collection `OTIS_MODEL` for model geometry and `OTIS_REFERENCES` for imported image references. If these collections already exist, inspect and reuse them safely. Keep cameras, lights and staging objects outside the model collection.

D. Create a coarse physical blockout of body, head and short limbs. Match front, side and top silhouettes before fine details. Establish scale and orientation consistently. Save an incremental blockout milestone under `output/`.

E. Build the face: eyes, eyelids, brows/folds, small nose, cheeks and drooping mouth. Prioritize head shape and eye spacing. Preserve the facial silhouette and expression.

F. Add volumetric layered wrinkles/folds following the references on forehead, neck, shoulders, back, flanks, belly, rear and legs. Use actual geometry for large skin rolls, not texture-only relief.

G. Build feet, toes and small curled tail. Smooth geometry without obvious intersecting primitive blobs, accidental holes or broken normals. Keep all four legs and feet.

H. Apply subtle peach-pink, softly rough PBR skin and deep glossy dark eyes. Match the source appearance. Use materials that export correctly to glTF; verify or bake any unsupported procedural effects if needed.

I. Save a working `.blend` milestone. Create named cameras for comparable front, side, three-quarter, top and back views. Use sensible focal lengths and consistent framing. The side image is slightly oblique and the top image is elevated toward the face; match reference perspectives instead of assuming orthographic views.

J. Render all five views to `output/renders/` using the exact target filenames. Check each tool result and open the rendered images.

K. Explicitly compare each render with its corresponding original. Make a compact mismatch report covering face, eye spacing, profile, head-to-body ratio, back wrinkles, legs, feet and tail. Fix substantial mismatches before final delivery.

L. Repeat rendering and visual comparison as needed. Keep the best version and preserve milestones. Label any incomplete result a rough blockout or work in progress.

M. Once likeness gates pass, save `output/OTIS.blend`. Export only `OTIS_MODEL` mesh geometry/materials to `output/OTIS.glb` with Blender's glTF/GLB exporter. Explicitly select the intended mesh objects; exclude reference planes, test objects, stage, cameras and lights.

N. Verify files exist and are nonempty. Reopen the saved `.blend` in a separate Blender process or safe verification workflow to confirm editable meshes, collections and materials. Inspect the GLB for real mesh primitives, vertex/index data and material assignments, then reimport it into a separate verification scene and inspect it visually. Check that no unrelated scene content was exported. Report remaining deviations honestly.

## Execution rules

- Use Blender MCP tools to execute work. Blender Python (`bpy`) through MCP is allowed.
- Check tool responses and split long operations into manageable stages.
- Inspect after a timeout before retrying changes that may already have happened.
- Preserve existing project work. Ask before destructive overwrites; use a new milestone path while any required overwrite decision is pending.
- Save incremental milestones and describe what was actually completed.
- If only a rough blockout is possible, say so; do not present it as the verified final model.
- No external AI 3D service without separate approval.
- Do not substitute a screenshot, render or placeholder for `.blend`/`.glb` geometry.
- Do not decimate or compress before likeness approval. Rigging, animation and website work are separate phases.

## Review gates

Mark a gate complete only after the corresponding evidence exists:

- [ ] Blender connection confirmed by tools.
- [ ] All five original photo files opened and checked.
- [ ] Body/head front silhouette matches the front reference.
- [ ] Head/body side silhouette matches the side reference.
- [ ] Body length, width and fold layout match the elevated top reference.
- [ ] Tail and back skin folds resemble the back reference.
- [ ] Three-quarter view captures OTIS's face and proportions.
- [ ] Eyes, small nose, cheeks and sad mouth preserve identity.
- [ ] Large skin rolls use actual 3D geometry.
- [ ] All four legs/feet are present, without obvious geometry breaks.
- [ ] The `.blend` reopens and remains editable.
- [ ] The `.glb` contains real meshes/materials and reimports correctly.
- [ ] All five named renders exist and have been visually compared.

Five photos do not uniquely specify every hidden surface, depth or wrinkle cross-section. Aim for maximum observable likeness and document uncertainties.

## Correction prompt

STOP adding details or exporting.
Compare the current model with all five original OTIS reference photos.
Prioritize the front/side silhouette, head-to-body ratio, eye spacing,
droopy mouth, heavy forehead folds and broad stacked body wrinkles.
Identify the TOP FIVE most noticeable mismatches, correct them using
Blender MCP tools, and render the same camera views again.
Do not change OTIS's design. Do not claim accuracy you have not verified.

## First action

Inspect the Blender scene and validate all five reference files using real tools. After the connection and image checks pass, begin the base mesh blockout inside Blender.
