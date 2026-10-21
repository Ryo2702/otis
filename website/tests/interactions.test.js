import test from 'node:test';
import assert from 'node:assert/strict';
import { AnimationMixer, Raycaster, Vector3, PerspectiveCamera } from 'three';
import { loadModel } from './loadModel.js';
import { createInteractionRegions } from '../src/three/interactionRegions.js';
import { createAnimationPlayer } from '../src/three/animationPlayer.js';
import { recordInteraction } from '../src/hooks/useOtisInteractions.js';
import { safeLink, validContract } from '../src/data/tokenConfig.js';
import { frontCamera, ORBIT_LIMITS } from '../src/three/cameraFraming.js';

test('all six regions raycast precisely, follow real skin deformation, and reject reverse-side hits', async () => {
  const { scene, animations } = await loadModel();
  const regions = createInteractionRegions(scene);
  const mixer = new AnimationMixer(scene);
  const player = createAnimationPlayer(mixer, animations);
  const point = new Vector3();
  for (const anchor of regions.anchors) {
    assert.ok(anchor.offset.length() < .09, `${anchor.region.id} is too far from the skin`);
    const direction = anchor.normal.clone().negate();
    const origin = anchor.proxy.position.clone().addScaledVector(anchor.normal, 8);
    const hits = new Raycaster(origin, direction).intersectObject(regions.group, true);
    assert.equal(hits[0]?.object.name, anchor.region.id, `Wrong front ray hit: ${anchor.region.id}`);
    const reverse = new Raycaster(anchor.proxy.position.clone().addScaledVector(anchor.normal, -8), anchor.normal.clone());
    assert.equal(reverse.intersectObject(anchor.proxy).length, 0, `Reverse-side click: ${anchor.region.id}`);
  }
  for (const clip of animations) {
    player.play(clip.name);
    for (let i = 0; i < 18; i++) player.update(.04);
    regions.update();
    for (const anchor of regions.anchors) {
      anchor.source.getVertexPosition(anchor.index, point); anchor.source.localToWorld(point);
      point.add(anchor.offset.clone().applyQuaternion(anchor.proxy.quaternion));
      assert.ok(point.distanceTo(anchor.proxy.position) < 1e-6, `${anchor.region.id} detached during ${clip.name}`);
      const origin = point.clone().addScaledVector(anchor.normal, 5);
      assert.ok(new Raycaster(origin, anchor.normal.clone().negate()).intersectObject(anchor.proxy).length, `${anchor.region.id} stopped receiving rays`);
    }
  }
  player.dispose(); regions.dispose();
});

test('session counters only accumulate the explicitly recorded reactions', () => {
  const start = { total: 0, pokes: 0, annoyed: 0, tongue: 0 };
  let counts = recordInteraction(start, 'OTIS_BODY_JIGGLE');
  counts = recordInteraction(counts, 'OTIS_RAGE');
  counts = recordInteraction(counts, 'OTIS_TONGUE_OUT');
  counts = recordInteraction(counts, 'OTIS_BLINK');
  assert.deepEqual(counts, { total: 4, pokes: 1, annoyed: 1, tongue: 1 });
  assert.equal(start.total, 0);
});

test('unconfigured or unsafe links and invalid contract formats cannot become active controls', () => {
  for (const value of ['', 'javascript:alert(1)', 'http://example.com', 'https://user:pass@example.com']) assert.equal(safeLink(value), '');
  assert.equal(safeLink('https://example.com/chart'), 'https://example.com/chart');
  assert.equal(validContract('', ''), false);
  assert.equal(validContract('not-announced', 'solana'), false);
  assert.equal(validContract('0x' + 'a'.repeat(40), 'evm'), true);
  assert.equal(validContract('0x' + 'a'.repeat(39), 'evm'), false);
  assert.equal(validContract('1'.repeat(32), 'solana'), true);
  assert.equal(validContract('1'.repeat(33), 'solana'), false);
});

test('camera framing expands for narrow viewports and vertical orbit remains limited', () => {
  assert.ok(frontCamera(350, 600)[2] > frontCamera(1100, 600)[2]);
  assert.ok(ORBIT_LIMITS.minPolarAngle > 0 && ORBIT_LIMITS.maxPolarAngle < Math.PI);
});


test('the actual sculpt fits desktop and mobile cameras across the full permitted orbit', async () => {
  const { scene } = await loadModel(); scene.updateMatrixWorld(true);
  const points = [], point = new Vector3();
  scene.traverse(mesh => {
    if (!mesh.isSkinnedMesh) return;
    for (let i = 0; i < mesh.geometry.attributes.position.count; i += 96) {
      mesh.getVertexPosition(i, point); mesh.localToWorld(point); points.push(point.clone());
    }
  });
  const projected = new Vector3();
  for (const [width, height] of [[1440, 580], [1000, 600], [390, 430], [350, 600]]) {
    const radius = frontCamera(width, height)[2];
    const camera = new PerspectiveCamera(32, width / height, .1, 80);
    for (let angle = 0; angle < Math.PI * 2; angle += Math.PI / 8) {
      for (const polar of [ORBIT_LIMITS.minPolarAngle, Math.PI / 2, ORBIT_LIMITS.maxPolarAngle]) {
        camera.position.set(radius * Math.sin(polar) * Math.sin(angle), 1.95 + radius * Math.cos(polar), radius * Math.sin(polar) * Math.cos(angle));
        camera.lookAt(0, 1.95, 0); camera.updateMatrixWorld(true);
        for (const position of points) {
          projected.copy(position).project(camera);
          assert.ok(Math.abs(projected.x) < .99 && Math.abs(projected.y) < .99, `Clipped at ${width}×${height}, orbit ${angle}, ${polar}`);
        }
      }
    }
  }
});
