import test from 'node:test';
import assert from 'node:assert/strict';
import { AnimationMixer, AnimationClip, NumberKeyframeTrack, Object3D } from 'three';
import { CLIP_NAMES, createAnimationPlayer } from '../src/three/animationPlayer.js';

function setup(motion = true) {
  const object = new Object3D();
  const clips = CLIP_NAMES.map(name => new AnimationClip(name, 1, [new NumberKeyframeTrack('.position[x]', [0, 0.5, 1], [0, name === 'OTIS_IDLE' ? 0.1 : 1, 0])]));
  const mixer = new AnimationMixer(object);
  const changes = [];
  const player = createAnimationPlayer(mixer, clips, name => changes.push(name), motion);
  const advance = seconds => { for (let i = 0; i < Math.round(seconds / .01); i++) player.update(.01); };
  return { object, clips, mixer, changes, player, advance };
}

test('every named one-shot plays, then returns to the looping idle', () => {
  const { player, advance, object } = setup();
  advance(2);
  assert.equal(player.current, 'OTIS_IDLE');
  for (const name of CLIP_NAMES.slice(1)) {
    assert.equal(player.play(name), true);
    advance(.5);
    assert.equal(player.current, name);
    assert.ok(object.position.x > .98);
    advance(.7);
    assert.equal(player.current, 'OTIS_IDLE');
    assert.ok(object.position.x < .1);
  }
  player.dispose();
});

test('rapid interruptions and repeated clicks never return early or leave stale actions', () => {
  const { player, advance, mixer, clips } = setup();
  player.play('OTIS_SAD'); advance(.3);
  player.play('OTIS_RAGE'); advance(.3);
  player.play('OTIS_RAGE'); advance(.5);
  assert.equal(player.current, 'OTIS_RAGE');
  advance(.7);
  assert.equal(player.current, 'OTIS_IDLE');
  assert.equal(clips.filter(clip => mixer.clipAction(clip).isScheduled()).length, 1);
  assert.equal(player.play('UNKNOWN'), false);
  assert.equal(player.current, 'OTIS_IDLE');
  player.dispose();
  assert.equal(mixer.stats.actions.inUse, 0);
});

test('paused idle stays still but manual actions retain their full strength', () => {
  const { player, object, advance } = setup(false);
  advance(.5); assert.equal(object.position.x, 0);
  player.play('OTIS_TONGUE_OUT'); advance(.5);
  assert.ok(object.position.x > .98);
  advance(.7); assert.equal(player.current, 'OTIS_IDLE');
  assert.equal(object.position.x, 0);
  player.setMotion(true); advance(.5);
  assert.ok(object.position.x > .08);
  player.dispose();
});

test('a missing exported clip fails explicitly instead of silently playing the wrong action', () => {
  assert.throws(() => createAnimationPlayer(new AnimationMixer(new Object3D()), []), /Missing OTIS clips/);
});
