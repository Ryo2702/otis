# OTIS website

A React / JavaScript landing page built around the approved animated OTIS sculpt. Vite, React Three Fiber, Drei, Three.js and Framer Motion. No backend.

## Run

```sh
npm ci
npm run dev
```

Build with `npm run build`; deploy the complete `dist/` directory. `npm run preview` serves that production build locally.

## Launch details

Edit `src/config.js` to set the verified contract, buy URL, chart URL and X URL. Unconfigured buttons explain that their destination is unannounced; no address or destination is invented. Contract copying handles clipboard failures.

## Model and actions

The model loader is `src/three/OtisScene.jsx`. The original source remains at `../output/OTIS_actions.glb`, with its editable Blender file at `../output/OTIS_actions.blend`. It is never overwritten by this website.

`public/assets/OTIS_actions.glb` is a losslessly compressed derivative of that saved export. Keep **OTIS_actions-1.bin beside it**: the GLB references this companion buffer to keep each asset under common static-hosting limits. All numeric mesh, normal, UV, morph, rig and animation values are verified against the source; triangle indices may be cyclically rotated without changing faces or winding. The embedded PNG is unchanged. No decimation or quantization is used. `public/assets/model-manifest.json` records the source hash and verification.

All ten clips are preserved. Idle loops on load; the nine manual actions blend out and return to idle. Mouth/body hotspots and labeled buttons trigger them. Hover can trigger a blink, and idle includes blinking. Tail wiggle temporarily rotates the model view so the tail is visible. Rapid clicks interrupt cleanly. A pause control and the OS reduced-motion preference stop automatic idle motion while keeping deliberate actions available. Rendering pauses when the stage is offscreen or the tab is hidden.

`src/three/animationPlayer.js` owns playback. `src/components/` contains the UI controls. Lore, token and community sections are in `src/App.jsx`; visual styling is in `src/styles.css`.

A saved render of the approved model appears during loading or a WebGL failure. The 3D scene is lazy-loaded, uses local assets and decoder code, caps pixel ratio at 1.5, and avoids expensive realtime shadows and mesh-wide pointer raycasting.

## Checks

```sh
npm test
npm run build
# Start npm run dev first, then:
npm run test:browser
```

The Node checks use a real Three.js AnimationMixer and load the shipped GLB plus its external buffer. They verify all ten clips, real tongue and eyelid morph playback, idle return, interruption/repeated clicks, paused idle and missing-clip errors. Node checks validate the texture's PNG header but do not render it on a GPU.

The Playwright browser check covers desktop/mobile, buttons, hotspots, reduced motion, missing launch links, screenshots and console errors. Set `CHROMIUM_PATH` or `BASE_URL` when needed. Browser QA could not run in the build environment because server binding and Chromium sockets were denied; visual framing and real-device framerate still need browser review.

To regenerate the deployable model after an intentional Blender re-export, run `npm run assets` from this repository's original project location, then rerun checks and build. The preparation script needs the original model in the parent project's `output/` folder.

## Performance / local environment

The approved full-detail sculpt is approximately one million triangles. Web assets total about 36.6 MiB. Lossless compression reduces transfer size but not GPU mesh cost; low-end phones and slow networks may need more time. Reducing geometry would require a separately approved optimized model.

During this build the main disk was nearly full, so `node_modules` points to temporary storage under `/tmp/otis-website-deps`. This is local setup only and is ignored by Git. If temporary storage is cleared, remove the broken symlink, free sufficient disk space, then run `npm ci` normally.

Display font: Fira Sans Condensed ExtraBold, bundled under the SIL Open Font License in `public/assets/FONT-LICENSE.txt`.
