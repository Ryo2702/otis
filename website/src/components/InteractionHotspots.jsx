import { useEffect, useMemo } from 'react';
import { useFrame } from '@react-three/fiber';
import { createInteractionRegions } from '../three/interactionRegions.js';

export default function InteractionHotspots({ scene, trigger, setHover }) {
  const regions = useMemo(() => createInteractionRegions(scene), [scene]);
  useFrame(() => regions.update(), -1);
  useEffect(() => () => { regions.dispose(); setHover(''); }, [regions, setHover]);
  return <primitive object={regions.group}
    onClick={event => { if (event.delta > 6) return; event.stopPropagation(); trigger(event.object.userData.action); }}
    onPointerOver={event => { event.stopPropagation(); setHover(event.object.name); }}
    onPointerOut={() => setHover('')}
  />;
}
