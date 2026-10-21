import { LoopOnce, LoopRepeat } from 'three';
import { REACTIONS } from '../config.js';

export const CLIP_NAMES = ['OTIS_IDLE', ...REACTIONS.map(({ name }) => name)];
const FADE = 0.12;

export function createAnimationPlayer(mixer, clips, onChange = () => {}, motion = true) {
  const clipsByName = new Map(clips.map(clip => [clip.name, clip]));
  const missing = CLIP_NAMES.filter(name => !clipsByName.has(name));
  if (missing.length) throw new Error(`Missing OTIS clips: ${missing.join(', ')}`);
  const actions = new Map(CLIP_NAMES.map(name => [name, mixer.clipAction(clipsByName.get(name))]));
  const retiring = new Map();
  let current;
  let automaticMotion = motion;

  function play(name) {
    const next = actions.get(name);
    if (!next) return false;
    for (const [otherName, action] of actions) {
      if (otherName !== name && action.isScheduled() && !retiring.has(action)) {
        action.stopFading().fadeOut(FADE);
        retiring.set(action, mixer.time + FADE);
      }
    }
    retiring.delete(next);
    next.reset().setEffectiveTimeScale(1).setEffectiveWeight(1);
    next.setLoop(name === 'OTIS_IDLE' ? LoopRepeat : LoopOnce, name === 'OTIS_IDLE' ? Infinity : 1);
    next.clampWhenFinished = name !== 'OTIS_IDLE';
    next.paused = name === 'OTIS_IDLE' && !automaticMotion;
    next.fadeIn(current ? FADE : 0).play();
    current = name;
    onChange(name);
    return true;
  }

  function finished(event) {
    if (event.action === actions.get(current) && current !== 'OTIS_IDLE') {
      // A clamped action is paused, so retire it explicitly before returning to idle.
      event.action.fadeOut(FADE);
      retiring.set(event.action, mixer.time + FADE);
      play('OTIS_IDLE');
    }
  }
  mixer.addEventListener('finished', finished);
  play('OTIS_IDLE');

  return {
    play,
    get current() { return current; },
    setMotion(enabled) {
      automaticMotion = enabled;
      actions.get('OTIS_IDLE').paused = !enabled;
    },
    update(delta) {
      mixer.update(Math.min(delta, 0.1));
      for (const [action, deadline] of retiring) {
        if (mixer.time >= deadline) { action.stop(); retiring.delete(action); }
      }
    },
    dispose() {
      mixer.removeEventListener('finished', finished);
      mixer.stopAllAction();
      retiring.clear();
      for (const clip of clips) mixer.uncacheAction(clip);
    },
  };
}
