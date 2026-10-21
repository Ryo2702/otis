import test from 'node:test';
import assert from 'node:assert/strict';
import { loadModel } from './loadModel.js';
import { AnimationMixer, Box3, Vector3 } from 'three';
import { CLIP_NAMES, createAnimationPlayer } from '../src/three/animationPlayer.js';

test('the deployed GLB and external buffer load in Three.js, bind all clips, and animate real morphs', async () => {
  const gltf = await loadModel();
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
