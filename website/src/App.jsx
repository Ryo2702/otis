import { lazy, Suspense, useCallback, useEffect, useState } from 'react';
import { AnimatePresence, motion, MotionConfig, useReducedMotion } from 'motion/react';
import { MousePointer2, Pause, Play, RotateCcw } from 'lucide-react';
import { Navigation, SceneNavigation, SCENES } from './components/Navigation.jsx';
import ActionControls from './components/ActionControls.jsx';
import CharacterDialogue from './components/CharacterDialogue.jsx';
import MeetOtis from './scenes/MeetOtis.jsx';
import OtisStory from './scenes/OtisStory.jsx';
import AnnoyOtis from './scenes/AnnoyOtis.jsx';
import TokenScene from './scenes/TokenScene.jsx';
import useOtisInteractions from './hooks/useOtisInteractions.js';
import useOtisSound from './hooks/useOtisSound.js';
const OtisCanvas = lazy(() => import('./components/OtisCanvas.jsx'));
const fromHash = () => SCENES.some(item => item.id === window.location.hash.slice(1)) ? window.location.hash.slice(1) : 'meet';

export default function App() {
  const reduced = useReducedMotion();
  const sound = useOtisSound();
  const interactions = useOtisInteractions(sound.play);
  const [scene, setScene] = useState(fromHash);
  const [step, setStep] = useState(0);
  const [hover, setHover] = useState('');
  const [error, setError] = useState('');
  const [motionOverride, setMotionOverride] = useState(null);
  const automaticMotion = motionOverride ?? !reduced;
  const onError = useCallback(message => { setError(message); }, []);
  const goTo = useCallback(id => { if (SCENES.some(item => item.id === id)) window.location.hash = id; }, []);
  useEffect(() => {
    const sync = () => { if (SCENES.some(item => item.id === window.location.hash.slice(1))) setScene(fromHash()); };
    window.addEventListener('hashchange', sync);
    return () => window.removeEventListener('hashchange', sync);
  }, []);
  const ready = interactions.ready && !error;
  const panels = {
    meet: <MeetOtis goTo={goTo}/>,
    story: <OtisStory step={step} setStep={setStep} trigger={interactions.trigger} ready={ready} goTo={goTo}/>,
    annoy: <AnnoyOtis counts={interactions.counts}/>,
    token: <TokenScene/>,
  };
  return <MotionConfig reducedMotion="user"><a className="skip-link" href="#actions">Skip to character controls</a><div className={`experience ${hover ? 'over-hotspot' : ''}`}>
    <Navigation sound={sound} goTo={goTo}/>
    <main className={`scene-main scene-${scene}`} id="main">
      <div className="scene-ground" aria-hidden="true"/>
      <Suspense fallback={<div className="scene-loading" role="status">Loading the real OTIS…</div>}><OtisCanvas
        ready={ready} error={error} onError={onError} cameraCommand={interactions.cameraCommand}
        reduced={Boolean(reduced)} noteActivity={interactions.noteActivity} automaticMotion={automaticMotion}
        onPlayer={interactions.onPlayer} onAction={interactions.onAction} trigger={interactions.trigger} setHover={setHover}
      /></Suspense>
      <AnimatePresence mode="wait" initial={false}><motion.div className="scene-content" key={scene} initial={{ opacity: 0 }} animate={{ opacity: 1 }} exit={{ opacity: 0 }} transition={{ duration: reduced ? 0 : .22 }}>{panels[scene]}</motion.div></AnimatePresence>
      <div className="view-tools"><span className="drag-hint"><MousePointer2 size={13}/>{hover ? `Tap ${hover.replace(/-(left|right)/, '')}. He’ll notice.` : 'Drag to inspect. Tap to bother.'}</span><button className="icon-button" onClick={interactions.reset} disabled={!ready} title="Reset camera" aria-label="Return to original camera angle"><RotateCcw size={15}/></button><button className="icon-button" onClick={() => setMotionOverride(!automaticMotion)} aria-label={automaticMotion ? 'Pause automatic motion' : 'Resume automatic motion'} aria-pressed={!automaticMotion}>{automaticMotion ? <Pause size={14}/> : <Play size={14}/>}</button></div>
      <div className="interaction-dock" id="actions" tabIndex={-1}><CharacterDialogue text={interactions.dialogue} current={interactions.current}/><ActionControls ready={ready} current={interactions.current} trigger={interactions.trigger} reset={interactions.reset} expanded={scene === 'annoy'}/></div>
    </main>
    <SceneNavigation scene={scene} goTo={goTo}/>
  </div></MotionConfig>;
}
