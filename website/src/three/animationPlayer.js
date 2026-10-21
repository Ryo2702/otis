import { LoopOnce, LoopRepeat } from 'three';
import { CLIP_NAMES, PRIORITY } from '../data/otisActions.js';
export { CLIP_NAMES } from '../data/otisActions.js';
const FADE = .12;

export function createAnimationPlayer(mixer, clips, onChange = () => {}, motion = true, random = Math.random) {
  const byName = new Map(clips.map(clip => [clip.name, clip]));
  const missing = CLIP_NAMES.filter(name => !byName.has(name));
  if (missing.length) throw new Error(`Missing exported animation clips: ${missing.join(', ')}. Re-export OTIS_actions.glb from Blender.`);
  const actions = new Map(CLIP_NAMES.map(name => [name, mixer.clipAction(byName.get(name))]));
  const retiring = new Map();
  let current, priority = 0, sequence = [], automaticMotion = motion, quiet = 0;
  let nextIdle = 10 + random() * 18;
  function noteActivity() { quiet = 0; nextIdle = 10 + random() * 18; }

  function start(name) {
    const next = actions.get(name);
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
  }
  function play(name, options = {}) {
    const requestedPriority = options.priority ?? PRIORITY.user;
    const nextSequence = options.sequence || [];
    if (!actions.has(name) || nextSequence.some(clip => !actions.has(clip))) return false;
    if (current !== 'OTIS_IDLE' && requestedPriority < priority) return false;
    priority = requestedPriority;
    sequence = [...nextSequence];
    noteActivity();
    start(name);
    return true;
  }
  function finished(event) {
    if (event.action !== actions.get(current) || current === 'OTIS_IDLE') return;
    const next = sequence.shift();
    if (next === current) { start(next); return; }
    event.action.fadeOut(FADE);
    retiring.set(event.action, mixer.time + FADE);
    if (next) start(next);
    else { priority = 0; noteActivity(); start('OTIS_IDLE'); }
  }
  mixer.addEventListener('finished', finished);
  start('OTIS_IDLE');
  return {
    play, noteActivity,
    get current() { return current; },
    setMotion(enabled) { automaticMotion = enabled; actions.get('OTIS_IDLE').paused = !enabled; noteActivity(); },
    reset() { sequence = []; priority = 0; noteActivity(); start('OTIS_IDLE'); },
    update(delta) {
      const step = Math.min(delta, .1);
      mixer.update(step);
      for (const [action, deadline] of retiring) if (mixer.time >= deadline) { action.stop(); retiring.delete(action); }
      if (automaticMotion && current === 'OTIS_IDLE') {
        quiet += step;
        if (quiet >= nextIdle) {
          const choices = ['OTIS_BLINK', 'OTIS_LOOK_LEFT', 'OTIS_LOOK_RIGHT', 'OTIS_SAD'];
          play(choices[Math.floor(random() * choices.length)], { priority: PRIORITY.automatic });
        }
      }
    },
    dispose() {
      mixer.removeEventListener('finished', finished);
      mixer.stopAllAction(); retiring.clear(); sequence = [];
      for (const clip of clips) mixer.uncacheAction(clip);
    },
  };
}
