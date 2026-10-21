import { useGLTF } from '@react-three/drei';
import useOtisAnimations from '../hooks/useOtisAnimations.js';
import InteractionHotspots from './InteractionHotspots.jsx';
import { MODEL_URL } from '../data/otisActions.js';

export default function OtisModel({ automaticMotion, onPlayer, onAction, trigger, setHover }) {
  const { scene, animations } = useGLTF(MODEL_URL, false, true);
  useOtisAnimations(scene, animations, automaticMotion, onPlayer, onAction);
  return <><primitive object={scene}/><InteractionHotspots scene={scene} trigger={trigger} setHover={setHover}/></>;
}
