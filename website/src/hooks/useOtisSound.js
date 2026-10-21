import { useCallback, useEffect, useRef, useState } from 'react';

export default function useOtisSound() {
  const audio = useRef(null);
  const enabledRef = useRef(false);
  const voices = useRef(new Set());
  const [enabled, setEnabled] = useState(false);
  const [error, setError] = useState('');
  const toggle = useCallback(async () => {
    if (enabledRef.current) {
      enabledRef.current = false; setEnabled(false);
      for (const voice of voices.current) voice.stop();
      return;
    }
    try {
      const Audio = window.AudioContext || window.webkitAudioContext;
      if (!Audio) throw new Error('Sound is unavailable in this browser.');
      audio.current ||= new Audio();
      await audio.current.resume();
      enabledRef.current = true; setEnabled(true); setError('');
    } catch { setError('Sound is unavailable. GLOM will remain silently irritated.'); }
  }, []);
  const play = useCallback(name => {
    const context = audio.current;
    if (!enabledRef.current || !context || context.state !== 'running') return;
    for (const voice of voices.current) voice.stop();
    const oscillator = context.createOscillator(), gain = context.createGain();
    const now = context.currentTime;
    const tongue = name === 'OTIS_TONGUE_OUT';
    oscillator.type = tongue ? 'triangle' : 'sine';
    oscillator.frequency.setValueAtTime(tongue ? 210 : name === 'OTIS_RAGE' ? 100 : 150, now);
    oscillator.frequency.exponentialRampToValueAtTime(tongue ? 62 : 65, now + .18);
    gain.gain.setValueAtTime(0, now);
    gain.gain.linearRampToValueAtTime(.065, now + .015);
    gain.gain.exponentialRampToValueAtTime(.001, now + .23);
    oscillator.connect(gain); gain.connect(context.destination);
    voices.current.add(oscillator);
    oscillator.onended = () => { voices.current.delete(oscillator); oscillator.disconnect(); gain.disconnect(); };
    oscillator.start(now); oscillator.stop(now + .25);
  }, []);
  useEffect(() => () => {
    for (const voice of voices.current) voice.stop();
    audio.current?.close().catch(() => {});
  }, []);
  return { enabled, error, toggle, play };
}
