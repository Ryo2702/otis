import { Component, Suspense, useEffect, useRef } from 'react';
import { Canvas, useThree } from '@react-three/fiber';
import { BakeShadows, OrbitControls } from '@react-three/drei';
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
    const lost = event => { event.preventDefault(); onError('WebGL context was lost. Reload to reconnect GLOM.'); };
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
  return <div className="character-stage" data-ready={ready} aria-label="Interactive GLOM. Drag to rotate; tap his face, belly, feet or tail.">
    {!ready && !error && <div className="loading-character"><img src="/images/otis-poster.png" alt="Saved render of GLOM while the original 3D model loads"/><span role="status">Getting absolutely nowhere… <small>Loading GLOM</small></span></div>}
    {!error && <ModelBoundary onError={onError}><Canvas shadows="percentage" camera={{ position: [0, 2.5, 12.4], fov: 32, near: .1, far: 80 }} dpr={[1, typeof navigator !== 'undefined' && (navigator.hardwareConcurrency <= 4 || navigator.maxTouchPoints > 0) ? 1 : 1.5]} gl={{ antialias: true, alpha: true, powerPreference: 'high-performance' }} fallback={<p>WebGL is unavailable. GLOM requires a browser with 3D support.</p>}>
      <ambientLight intensity={.35}/><hemisphereLight args={['#fff0dc', '#675244', .7]}/>
      <directionalLight position={[-4, 7, 7]} intensity={3.5} color="#fff0dd" castShadow shadow-mapSize={[1024, 1024]} shadow-camera-left={-4.5} shadow-camera-right={4.5} shadow-camera-top={5} shadow-camera-bottom={-4} shadow-camera-near={1} shadow-camera-far={20} shadow-bias={-.0001} shadow-normalBias={.035} shadow-radius={3}/>
      <directionalLight position={[5, 3, 2]} intensity={.5} color="#e2e7ed"/>
      <directionalLight position={[1, 5, -4]} intensity={2.8} color="#ffc789"/>
      <mesh rotation={[-Math.PI / 2, 0, 0]} position={[0, -.045, 0]} receiveShadow>
        <planeGeometry args={[16, 16]}/><shadowMaterial transparent opacity={.24} depthWrite={false}/>
      </mesh>
      <CameraRig command={cameraCommand} reduced={reduced} noteActivity={noteActivity} onError={onError}/>
      <Suspense fallback={null}><OtisModel {...modelProps}/><BakeShadows/></Suspense>
    </Canvas></ModelBoundary>}
    {error && <div className="development-warning" role="alert"><strong>GLOM could not load.</strong><p>{error}</p><code>/models/OTIS_actions.glb</code><p>Check that the GLB and its companion buffer are deployed together, with all ten exported clips.</p><button onClick={() => window.location.reload()}>Retry GLOM</button></div>}
  </div>;
}
