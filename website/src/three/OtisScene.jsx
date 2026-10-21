import { Component, Suspense, useEffect, useMemo, useRef, useState } from 'react';
import { Canvas, useFrame, useThree } from '@react-three/fiber';
import { Html, useGLTF } from '@react-three/drei';
import { AnimationMixer, MathUtils } from 'three';
import { createAnimationPlayer } from './animationPlayer.js';

const MODEL = '/assets/OTIS_actions.glb';

class SceneBoundary extends Component {
  state = { failed: false };
  static getDerivedStateFromError() { return { failed: true }; }
  componentDidCatch(error) { console.error('OTIS scene:', error); this.props.onError(); }
  render() { return this.state.failed ? null : this.props.children; }
}

function Character({ request, motion, onReady, onAction, trigger }) {
  const { scene, animations } = useGLTF(MODEL, false, true);
  const mixer = useMemo(() => new AnimationMixer(scene), [scene]);
  const player = useRef(null);
  const pivot = useRef();
  const blinkAt = useRef(0);
  const size = useThree(state => state.size);
  const camera = useThree(state => state.camera);

  useEffect(() => {
    // Fit the original sculpt by camera distance; never scale or reshape OTIS.
    const aspect = size.width / size.height;
    const distance = Math.max(10.5, 6.6 / aspect);
    camera.position.set(0, 2.5, distance);
    camera.lookAt(0, 1.95, 0);
    camera.updateProjectionMatrix();
  }, [camera, size]);

  useEffect(() => {
    player.current = createAnimationPlayer(mixer, animations, onAction, motion);
    onReady(true);
    return () => { player.current?.dispose(); player.current = null; onReady(false); };
  }, [mixer, animations, onReady, onAction]);

  useEffect(() => { player.current?.setMotion(motion); }, [motion]);
  useEffect(() => { if (request?.name) player.current?.play(request.name); }, [request]);

  useFrame((_, delta) => {
    player.current?.update(delta);
    // Turn the view during the tail clip so the small curled tail can actually be seen.
    const target = player.current?.current === 'OTIS_TAIL_WIGGLE' ? -2.55 : 0;
    pivot.current.rotation.y = MathUtils.damp(pivot.current.rotation.y, target, 7, Math.min(delta, 0.1));
  });

  function hoverBlink() {
    const now = performance.now();
    if (motion && player.current?.current === 'OTIS_IDLE' && now - blinkAt.current > 6000) {
      blinkAt.current = now;
      trigger('OTIS_BLINK');
    }
  }

  return <>
    <group ref={pivot}>
      <primitive object={scene} />
      <Html position={[0, 1.58, 2.95]} center zIndexRange={[12, 0]}>
        <button className="model-hotspot mouth-hotspot" aria-label="Poke OTIS’s mouth — tongue out" onClick={() => trigger('OTIS_TONGUE_OUT')} onPointerEnter={hoverBlink}><span>poke me</span><i/></button>
      </Html>
      <Html position={[-1.58, 1.08, 2.05]} center zIndexRange={[11, 0]}>
        <button className="model-hotspot body-hotspot" aria-label="Poke OTIS’s body — jiggle" onClick={() => trigger('OTIS_BODY_JIGGLE')}><i/><span>very squishable</span></button>
      </Html>
    </group>
  </>;
}

function Visibility({ active }) {
  const set = useThree(state => state.set);
  useEffect(() => { set({ frameloop: active ? 'always' : 'never' }); }, [active, set]);
  return null;
}

export default function OtisScene({ request, motion, ready, onReady, onAction, trigger }) {
  const container = useRef();
  const [failed, setFailed] = useState(false);
  const [active, setActive] = useState(true);
  useEffect(() => {
    let visible = true;
    const sync = () => setActive(visible && !document.hidden);
    const observer = new IntersectionObserver(([entry]) => { visible = entry.isIntersecting; sync(); }, { rootMargin: '100px' });
    observer.observe(container.current);
    document.addEventListener('visibilitychange', sync);
    return () => { observer.disconnect(); document.removeEventListener('visibilitychange', sync); };
  }, []);
  const fail = () => { setFailed(true); onReady(false); };

  return <div className="otis-stage" ref={container} role="group" aria-label="Interactive 3D OTIS" data-ready={ready} data-action={request?.name || 'OTIS_IDLE'}>
    {!ready && <img className="otis-poster" src="/assets/otis-poster.png" alt="OTIS, a peach-colored, wrinkly creature with big sad eyes" fetchPriority="high"/>}
    {!failed && <SceneBoundary onError={fail}><Canvas camera={{ position: [0, 2.5, 10.5], fov: 32, near: 0.1, far: 80 }} dpr={[1, 1.5]} gl={{ antialias: true, alpha: true, powerPreference: 'high-performance' }} onCreated={({ gl }) => { gl.domElement.addEventListener('webglcontextlost', fail, { once: true }); }} fallback={<span className="scene-message">3D needs WebGL. You can still meet OTIS below.</span>}>
      <Visibility active={active}/>
      <ambientLight intensity={1.15}/>
      <hemisphereLight args={['#fff6e7', '#987c65', 1.65]}/>
      <directionalLight position={[-4, 7, 7]} intensity={3.2} color="#fff4e8"/>
      <directionalLight position={[5, 3, 2]} intensity={1.2} color="#e2e7ed"/>
      <directionalLight position={[0, 5, -4]} intensity={1.8} color="#ffdcbb"/>
      <Suspense fallback={null}><Character request={request} motion={motion} onReady={onReady} onAction={onAction} trigger={trigger}/></Suspense>
    </Canvas></SceneBoundary>}
    {!ready && <div className="scene-message" role="status">{failed ? <>OTIS needs a little help. <button onClick={() => window.location.reload()}>Retry 3D</button></> : <><i className="loading-dot"/> Waking OTIS up…</>}</div>}
  </div>;
}
