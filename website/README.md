# GLOM — the interactive character experience

A character-first React / Vite project in JavaScript and JSX. GLOM stays on one persistent 3D stage while visitors move between **Meet GLOM**, **His story**, **Annoy GLOM**, and **$GLOM**. No backend, database, authentication, wallet connection, analytics or API keys.

## Run

Use Node 22.12 or newer.

```sh
npm ci
npm run dev
```

```sh
npm test
npm run build
npm run preview
```

Deploy the complete `dist/` folder. Dependencies are locked; the requested runtime packages were resolved from npm's current stable releases during this build: React, Three.js, React Three Fiber, Drei, GSAP, Motion for React and Lucide React. No TypeScript or Next.js is used.

**This machine:** the main disk is nearly full. The installed `node_modules` is a local, Git-ignored symlink to `/tmp/otis-website-deps/node_modules`. The final build was produced in `/tmp/otis-experience-build` to avoid filling the disk. These temporary files can disappear after a reboot. Free sufficient disk space and remove a broken `node_modules` symlink before running `npm ci` normally. The project source and model assets remain in this folder.

## Original model

The website loads **`public/models/OTIS_actions.glb`**. Keep **`OTIS_actions-1.bin` in the same directory**. This is the original Blender export with lossless mesh compression and its buffer split for static-hosting size limits. No geometry is simplified, and no mesh, morph, rig, UV, texture or animation values are quantized. The preparation script checks those values against the saved source. Meshopt may cyclically rotate triangle indices without changing topology or winding.

Source model files (updated with the back repair on 21 October 2026):

- `../output/OTIS_actions.glb`
- `../output/OTIS_actions.blend`

The latest finish uses darker warm brown skin, a subtle coat sheen and amber rim
lighting. A single baked 1024px shadow map supplies self-shadows and ground
shadows without slowing the million-triangle character animations; the previous
decorative CSS ground shadow has been removed.

`public/models/model-manifest.json` records the original SHA-256 and all ten clips. `npm run assets` regenerates the web copy from the parent project's original export and verifies the decoded result. The saved GLOM render in `public/images/` is only a loading poster. Missing assets, missing rig parts and missing clips show an explicit error and disable character actions; no substitute mascot is generated.

## Interactions

| Region / control | Real exported clips |
| --- | --- |
| Mouth / Tongue | `OTIS_TONGUE_OUT` |
| Belly / Poke | `OTIS_BODY_JIGGLE` |
| Eyes / Blink | `OTIS_BLINK`, another blink, then `OTIS_LOOK_LEFT` |
| Forehead / Annoy | `OTIS_RAGE` |
| Feet / Bounce | `OTIS_SMALL_BOUNCE` |
| Tail | `OTIS_TAIL_WIGGLE`, then `OTIS_BODY_JIGGLE` |
| Sad | `OTIS_SAD` |
| Left / right controls | `OTIS_LOOK_LEFT` / `OTIS_LOOK_RIGHT` |
| Idle | `OTIS_IDLE`, with rare randomized glances, blinks or sad reactions |

All six regions have low-polygon invisible raycast volumes fitted to the actual model. Their positions follow skinned and morphed vertices, with orientation following the corresponding bones. Front-facing regions reject rays from behind GLOM. A drag of more than six pixels does not trigger a click. The visible action controls provide keyboard and touch alternatives; additional tail/look controls appear in the Annoy scene.

Camera dragging uses damped OrbitControls with horizontal rotation, limited vertical angles, no panning and no zoom. Reset returns to the front and clears the active reaction, but keeps session counts. The tail control eases the camera around so the tiny tail can be seen. GSAP only animates the camera reset/rear view; the character itself uses the exported clips.

One AnimationMixer owns playback. Manual input has higher priority than story reactions and automatic idle reactions. Equal-priority input replaces the current action. Completion events advance reaction sequences and return to idle. Short fades retire old actions; no clip-duration timers or uncontrolled mixer stacking are used.

Counters and unlock messages exist only in React memory for this visit. They count accepted manual character actions; story, camera, reset and randomized idle actions do not inflate them. Refreshing starts a new session.

Sound starts muted. The sound toggle creates/resumes Web Audio only after a user gesture. Brief synthesized comic sounds play on accepted manual reactions, with old voices stopped during rapid clicks. No downloaded sound, tracking or autoplay permission is needed.

## Launch configuration

Edit **`src/data/tokenConfig.js`** with human-verified buy/chart/X destinations and the actual contract. Unconfigured or non-HTTPS URLs stay disabled. Contract copying is hidden unless the address passes format validation for the configured `solana` or `evm` network. This checks syntax, not on-chain existence or legitimacy. No chain, address, social handle, price, market cap or trading figures are invented.

## Organization

- `src/components/`: canvas, model, mesh hit regions, action controls, dialogue, navigation, sound and token links.
- `src/hooks/`: animation lifecycle, accepted interactions / session state, optional sound.
- `src/three/`: reusable animation controller, measured interaction regions and camera framing.
- `src/scenes/`: short narrative and interaction content for the four scenes.
- `src/data/`: clips, story, dialogue, unlocks and the single token configuration.
- `src/styles/`: shared and experience styling.
- `tests/`: actual-GLB playback, raycasting / alignment, priority / sequence, configuration / counter checks and browser QA.

## Validation

`npm test` checks the shipped GLB using the same loader and Meshopt decoder used by Drei. It verifies all ten names, real tongue/eyelid morph values, idle return, rapid interruption, paused idle, priorities, multi-clip completion, random idle scheduling, all raycast regions, reverse-side rejection, animated vertex alignment, counters and safe configuration handling. Node validates the embedded PNG header; it does not render materials on a GPU.

```sh
# With npm run dev running:
npm run test:browser
# Optional overrides:
BASE_URL=http://127.0.0.1:5173 CHROMIUM_PATH=/path/to/chromium npm run test:browser
```

The browser script covers projected mouth/eye/forehead/belly/foot clicks, orbit/reset, every action button, story navigation, counters, sound toggling, disabled links, desktop/mobile screenshots, reduced motion and missing-asset UI.

**Passed:** real GLB loading in Three.js; numeric preservation checks; all ten clips and actual morph playback; raycast mapping and mesh alignment through all clips; sequence completion / priorities / reset; counter/configuration checks; production compilation.

**Blocked in this environment:** Vite server binding (`EPERM`) and Chromium sockets are denied. Desktop/touch rotation, pixel framing, audible output, screen-reader operation, responsive screenshots, browser console cleanliness and real-device frame rate therefore remain unverified. The automated browser script is supplied, not claimed as passed. Sites source publication is also blocked by DNS resolution of its source host; no live URL is claimed.

## Performance and accessibility

One cached model, one mixer and one canvas persist across scene changes. Critical assets are preloaded, 3D code is lazy-loaded, rendering pauses in hidden tabs, pixel ratio is capped at 1 on touch / lower-core devices and at 1.5 otherwise. Raycasting uses eight tiny proxy meshes rather than the million-triangle sculpt. No postprocessing or realtime shadow maps are used. CSS supplies a subtle ground shadow.

Reduced-motion preferences disable automatic character motion and camera easing. An explicit pause control is available. Manual actions remain usable; labels, focus indicators and live dialogue are provided. Scene buttons support normal keyboard navigation.

The exact full-detail asset still transfers approximately **36.6 MiB** and has roughly **one million triangles**. Lossless compression reduces download size, not GPU mesh cost. Slower phones may need an independently approved lower-detail export; this project preserves GLOM exactly.

Display font: Fira Sans Condensed ExtraBold, under `public/assets/FONT-LICENSE.txt`. X uses a small brand SVG; interface icons use Lucide React.
