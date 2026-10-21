import Icon from './Icon.jsx';
import { REACTIONS } from '../config.js';

export default function ActionPanel({ ready, current, trigger, motion, toggleMotion }) {
  return <section className="play-panel" id="play" aria-labelledby="play-title">
    <div className="panel-intro"><span className="eyebrow">A LITTLE ATTENTION GOES A LONG WAY</span><h2 id="play-title">Make his day. <span>Or mildly ruin it.</span></h2></div>
    <div className="action-buttons">
      {REACTIONS.map(action => <button key={action.name} className={`action-button ${current === action.name ? 'is-active' : ''}`} disabled={!ready} onClick={() => trigger(action.name)} aria-pressed={current === action.name} data-action={action.name}><Icon name={action.icon} size={24}/><span>{action.label}</span></button>)}
    </div>
    <div className="panel-foot"><span><i className={`status-dot ${ready ? 'ready' : ''}`} />{ready ? 'YOUR EMOTIONAL SUPPORT WEIRDO' : 'GETTING HIS WRINKLES READY…'}</span><button className="motion-toggle" onClick={toggleMotion} aria-pressed={!motion}><Icon name={motion ? 'pause' : 'play'} size={13}/>{motion ? 'Pause idle' : 'Resume idle'}</button></div>
  </section>;
}
