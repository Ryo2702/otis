import test from 'node:test';
import assert from 'node:assert/strict';
import { readFile } from 'node:fs/promises';
import { AnimationMixer, Box3, Vector3 } from 'three';
import { GLTFLoader, MeshoptDecoder } from 'three-stdlib';
import { CLIP_NAMES, createAnimationPlayer } from '../src/three/animationPlayer.js';

// Node has no canvas. Validate the real embedded PNG header here; GPU rendering is browser QA.
globalThis.self = globalThis;
globalThis.createImageBitmap = async blob => {
  const png = Buffer.from(await blob.arrayBuffer());
  assert.equal(png.toString('hex', 0, 8), '89504e470d0a1a0a');
  return { width: png.readUInt32BE(16), height: png.readUInt32BE(20), close() {} };
};
globalThis.ProgressEvent = class { constructor(type, values) { this.type = type; Object.assign(this, values); } };
const nativeFetch = globalThis.fetch;
globalThis.fetch = async (resource, options) => {
  const url = typeof resource === 'string' ? resource : resource.url;
  if (url.startsWith('file:')) return new Response(await readFile(new URL(url)));
  return nativeFetch(resource, options);
};

test('the deployed GLB and external buffer load in Three.js, bind all clips, and animate real morphs', async () => {
  const file = new URL('../public/assets/OTIS_actions.glb', import.meta.url);
  const data = await readFile(file);
  const loader = new GLTFLoader().setMeshoptDecoder(typeof MeshoptDecoder === 'function' ? MeshoptDecoder() : MeshoptDecoder);
  const gltf = await loader.parseAsync(data.buffer.slice(data.byteOffset, data.byteOffset + data.byteLength), new URL('./', file).href);
  assert.deepEqual(gltf.animations.map(clip => clip.name).sort(), [...CLIP_NAMES].sort());
  gltf.scene.updateMatrixWorld(true);
  const size = new Box3().setFromObject(gltf.scene).getSize(new Vector3());
  assert.ok(size.x > 4 && size.x < 5, `Unexpected width: ${size.x}`);
  assert.ok(size.y > 3.5 && size.y < 4.5, `Unexpected height: ${size.y}`);
  const meshes = [];
  gltf.scene.traverse(object => { if (object.isSkinnedMesh) meshes.push(object); });
  assert.ok(meshes.length >= 8);
  const mixer = new AnimationMixer(gltf.scene);
  const player = createAnimationPlayer(mixer, gltf.animations);
  const advance = seconds => { for (let i = 0; i < Math.ceil(seconds / .01); i++) player.update(.01); };
  const warnings = [];
  const warn = console.warn;
  console.warn = (...args) => { warnings.push(args.join(' ')); };
  try {
    for (const clip of gltf.animations) {
      player.play(clip.name);
      advance(clip.name === 'OTIS_BLINK' ? .14 : .8);
      if (clip.name === 'OTIS_TONGUE_OUT') {
        const tongue = meshes.find(mesh => mesh.morphTargetDictionary?.Tongue_Out !== undefined);
        assert.ok(tongue.morphTargetInfluences[tongue.morphTargetDictionary.Tongue_Out] > .9);
      }
      if (clip.name === 'OTIS_BLINK') {
        const lids = meshes.filter(mesh => mesh.morphTargetDictionary?.Blink !== undefined);
        assert.equal(lids.length, 2);
        assert.ok(lids.every(mesh => mesh.morphTargetInfluences[mesh.morphTargetDictionary.Blink] > .9));
      }
      advance(clip.duration + .3);
      assert.equal(player.current, 'OTIS_IDLE');
    }
    assert.equal(warnings.length, 0, warnings.join('\n'));
  } finally { console.warn = warn; player.dispose(); }
});
