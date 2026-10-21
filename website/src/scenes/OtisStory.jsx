import { useEffect } from 'react';
import { ArrowLeft, ArrowRight } from 'lucide-react';
import { AnimatePresence, motion } from 'motion/react';
import { STORY } from '../data/otisDialogue.js';
export default function OtisStory({ step, setStep, trigger, ready, goTo }) {
  useEffect(() => { if (ready) trigger(STORY[step].clip, 'story'); }, [step, ready, trigger]);
  const chapter = STORY[step];
  return <section className="scene-panel story-panel" aria-labelledby="story-title"><span className="eyebrow">WHY WAS HE LEFT BEHIND?</span><div className="chapter-progress" aria-label={`Chapter ${step + 1} of ${STORY.length}`}>{STORY.map((_, index) => <i className={index <= step ? 'read' : ''} key={index}/>)}</div><AnimatePresence mode="wait" initial={false}><motion.div key={step} initial={{ opacity: 0, x: 8 }} animate={{ opacity: 1, x: 0 }} exit={{ opacity: 0, x: -8 }} transition={{ duration: .2 }}><span className="chapter-number">0{step + 1} / 05</span><h2 id="story-title">{chapter.title}</h2><p>{chapter.text}</p></motion.div></AnimatePresence><div className="story-navigation"><button disabled={step === 0} onClick={() => setStep(step - 1)} aria-label="Previous chapter"><ArrowLeft size={17}/></button><button onClick={() => step === STORY.length - 1 ? goTo('annoy') : setStep(step + 1)}>{step === STORY.length - 1 ? 'Unfortunately, meet him' : 'Go on, then'}<ArrowRight size={17}/></button></div></section>;
}
