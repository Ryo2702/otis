import { Component, Suspense, useEffect, useRef } from 'react';
import { Canvas, useThree } from '@react-three/fiber';
import { OrbitControls } from '@react-three/drei';
import { gsap } from 'gsap';
import OtisModel from './OtisModel.jsx';
import { frontCamera, CAMERA_TARGET, ORBIT_LIMITS } from '../three/cameraFraming.js';

class ModelBoundary extends Component {
  state = { error: null };
  static getDerivedStateFromError(error) { return { error }; }
  componentDidCatch(error) { this.props.onError(error.message); }
  render() { return this.state.error ? null : this.props.children; }
}
function CameraRig({ command, reduced, noteActivity, onError }) {
  const controls = useRef();
  const camera = useThree(state => state.camera);
  const size = useThree(state => state.size);
  const gl = useThree(state => state.gl);
  const set = useThree(state => state.set);
  const tween = useRef();
  useEffect(() => {
    const sync = () => set({ frameloop: document.hidden ? 'never' : 'always' });
    const lost = event => { event.preventDefault(); onError('WebGL context was lost. Reload to reconnect OTIS.'); };
    document.addEventListener('visibilitychange', sync);
    gl.domElement.addEventListener('webglcontextlost', lost);
    sync();
    return () => { document.removeEventListener('visibilitychange', sync); gl.domElement.removeEventListener('webglcontextlost', lost); };
  }, [set, gl, onError]);
  useEffect(() => {
    tween.current?.kill();
    const control = controls.current;
    control.enabled = true; control.enableDamping = false; control.update();
    camera.position.set(...frontCamera(size.width, size.height));
    control.target.set(...CAMERA_TARGET); control.update(); control.enableDamping = true;
  }, [camera, size.width, size.height]);
  useEffect(() => {
    if (!command.id) return;
    const control = controls.current;
    tween.current?.kill();
    control.enabled = false; control.enableDamping = false; control.update();
    const front = frontCamera(size.width, size.height);
    const position = command.type === 'tail' ? [-front[2] * .66, 3.2, -front[2] * .75] : front;
    tween.current = gsap.to(camera.position, {
      x: position[0], y: position[1], z: position[2], duration: reduced ? 0 : .65, ease: 'power2.inOut',
      onUpdate: () => control.update(),
      onComplete: () => { control.enabled = true; control.enableDamping = true; },
    });
    return () => { tween.current?.kill(); control.enabled = true; control.enableDamping = true; };
  }, [command, reduced, camera]);
  return <OrbitControls ref={controls} makeDefault target={CAMERA_TARGET} enableDamping dampingFactor={.09} rotateSpeed={.65} enablePan={false} enableZoom={false} {...ORBIT_LIMITS} onStart={noteActivity}/>;
}
export default function OtisCanvas({ ready, error, onError, cameraCommand, reduced, noteActivity, ...modelProps }) {
  return <div className="character-stage" data-ready={ready} aria-label="Interactive OTIS. Drag to rotate; tap his face, belly, feet or tail.">
    {!ready && !error && <div className="loading-character"><img src="/images/otis-poster.png" alt="Saved render of OTIS while the original 3D model loads"/><span role="status">Getting absolutely nowhere… <small>Loading OTIS</small></span></div>}
    {!error && <ModelBoundary onError={onError}><Canvas camera={{ position: [0, 2.5, 12.4], fov: 32, near: .1, far: 80 }} dpr={[1, typeof navigator !== 'undefined' && (navigator.hardwareConcurrency <= 4 || navigator.maxTouchPoints > 0) ? 1 : 1.5]} gl={{ antialias: true, alpha: true, powerPreference: 'high-performance' }} fallback={<p>WebGL is unavailable. OTIS requires a browser with 3D support.</p>}>
      <ambientLight intensity={1.15}/><hemisphereLight args={['#fff6e7', '#987c65', 1.65]}/>
      <directionalLight position={[-4, 7, 7]} intensity={3.2} color="#fff4e8"/>
      <directionalLight position={[5, 3, 2]} intensity={1.2} color="#e2e7ed"/>
      <directionalLight position={[0, 5, -4]} intensity={1.8} color="#ffdcbb"/>
      <CameraRig command={cameraCommand} reduced={reduced} noteActivity={noteActivity} onError={onError}/>
      <Suspense fallback={null}><OtisModel {...modelProps}/></Suspense>
    </Canvas></ModelBoundary>}
    {error && <div className="development-warning" role="alert"><strong>OTIS could not load.</strong><p>{error}</p><code>/models/OTIS_actions.glb</code><p>Check that the GLB and its companion buffer are deployed together, with all ten exported clips.</p><button onClick={() => window.location.reload()}>Retry OTIS</button></div>}
  </div>;
}
