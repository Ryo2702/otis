import { useCallback, useRef, useState } from 'react';
import { ACTIONS, PRIORITY } from '../data/otisActions.js';
import { DIALOGUE, UNLOCKS } from '../data/otisDialogue.js';

export function recordInteraction(counts, name) {
  return { total: counts.total + 1, pokes: counts.pokes + Number(name === 'OTIS_BODY_JIGGLE'), annoyed: counts.annoyed + Number(name === 'OTIS_RAGE'), tongue: counts.tongue + Number(name === 'OTIS_TONGUE_OUT') };
}
export default function useOtisInteractions(playSound) {
  const player = useRef(null);
  const countsRef = useRef({ total: 0, pokes: 0, annoyed: 0, tongue: 0 });
  const [counts, setCounts] = useState(countsRef.current);
  const [ready, setReady] = useState(false);
  const [current, setCurrent] = useState('OTIS_IDLE');
  const [dialogue, setDialogue] = useState('He’s still here.');
  const [cameraCommand, setCameraCommand] = useState({ type: 'front', id: 0 });
  const onPlayer = useCallback(value => { player.current = value; setReady(Boolean(value)); }, []);
  const onAction = useCallback(name => setCurrent(name), []);
  const trigger = useCallback((name, source = 'user') => {
    const definition = ACTIONS.find(action => action.name === name);
    if (!definition || !player.current?.play(name, { priority: PRIORITY[source], sequence: definition.sequence })) return false;
    if (source === 'user') {
      const next = recordInteraction(countsRef.current, name);
      countsRef.current = next; setCounts(next);
      const lines = DIALOGUE[name];
      setDialogue(UNLOCKS.find(unlock => unlock.at === next.total)?.message || lines[Math.floor(Math.random() * lines.length)]);
      playSound(name);
      if (name === 'OTIS_TAIL_WIGGLE') setCameraCommand(value => ({ type: 'tail', id: value.id + 1 }));
    }
    return true;
  }, [playSound]);
  const reset = useCallback(() => {
    player.current?.reset();
    setCameraCommand(value => ({ type: 'front', id: value.id + 1 }));
    setDialogue('Back to doing absolutely nothing.');
  }, []);
  const noteActivity = useCallback(() => player.current?.noteActivity(), []);
  return { ready, current, dialogue, counts, cameraCommand, onPlayer, onAction, trigger, reset, noteActivity };
}
