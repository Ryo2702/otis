import { Hand, Angry, Eye, ArrowUp, Frown, Smile, RotateCcw, MoveLeft, MoveRight, Spline } from 'lucide-react';
import { motion } from 'motion/react';
import { ACTIONS } from '../data/otisActions.js';
const ICONS = { hand: Hand, angry: Angry, eye: Eye, bounce: ArrowUp, sad: Frown, tongue: Smile, tail: Spline, left: MoveLeft, right: MoveRight };
export default function ActionControls({ ready, current, trigger, reset, expanded }) {
  return <div className="action-controls" aria-label="Character actions">{ACTIONS.filter((_, index) => expanded || index < 6).map(action => {
    const Icon = ICONS[action.icon];
    return <motion.button key={action.name} disabled={!ready} className={current === action.name ? 'active' : ''} data-action={action.name} aria-pressed={current === action.name} onClick={() => trigger(action.name)} whileHover={{ y: -3 }} whileTap={{ scale: .95 }}><Icon size={19} strokeWidth={1.6}/><span>{action.label}</span></motion.button>;
  })}<motion.button className="reset-button" disabled={!ready} onClick={reset} whileTap={{ scale: .95 }} aria-label="Reset OTIS and camera"><RotateCcw size={18}/><span>Reset</span></motion.button></div>;
}
