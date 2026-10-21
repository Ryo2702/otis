import { useEffect, useMemo, useRef } from 'react';
import { useFrame } from '@react-three/fiber';
import { AnimationMixer } from 'three';
import { createAnimationPlayer, CLIP_NAMES } from '../three/animationPlayer.js';

export default function useOtisAnimations(scene, animations, automaticMotion, onPlayer, onAction) {
  const mixer = useMemo(() => new AnimationMixer(scene), [scene]);
  const player = useRef(null);
  const missing = CLIP_NAMES.filter(name => !animations.some(clip => clip.name === name));
  if (missing.length) throw new Error(`Missing exported animation clips: ${missing.join(', ')}. Re-export the model from Blender.`);
  useEffect(() => {
    player.current = createAnimationPlayer(mixer, animations, onAction, automaticMotion);
    onPlayer(player.current);
    return () => { player.current?.dispose(); player.current = null; onPlayer(null); };
  }, [mixer, animations, onPlayer, onAction]);
  useEffect(() => { player.current?.setMotion(automaticMotion); }, [automaticMotion]);
  useFrame((_, delta) => player.current?.update(delta), -2);
}
