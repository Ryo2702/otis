import { AnimatePresence, motion } from 'motion/react';
export default function CharacterDialogue({ text, current }) {
  return <div className="character-dialogue" role="status" aria-live="polite" data-current={current}><AnimatePresence mode="wait" initial={false}><motion.span key={text} initial={{ opacity: 0, y: 4 }} animate={{ opacity: 1, y: 0 }} exit={{ opacity: 0 }} transition={{ duration: .2 }}>“{text}”</motion.span></AnimatePresence></div>;
}
