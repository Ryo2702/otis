import { lazy, Suspense, useCallback, useState } from 'react';
import { motion, MotionConfig, useReducedMotion } from 'framer-motion';
import Icon from './components/Icon.jsx';
import ActionPanel from './components/ActionPanel.jsx';
import { IDLE_MESSAGE, REACTIONS, TOKEN } from './config.js';

const OtisScene = lazy(() => import('./three/OtisScene.jsx'));
const reveal = { initial: { opacity: 0, y: 18 }, whileInView: { opacity: 1, y: 0 }, viewport: { once: true, amount: 0.1 }, transition: { duration: 0.55 } };

function LaunchLink({ href, children, className = '', notify, label }) {
  return href ? <a className={className} href={href} aria-label={label} target="_blank" rel="noopener noreferrer">{children}</a> : <button className={`${className} unannounced`} onClick={() => notify(`${label} is not announced yet. OTIS is still waiting, too.`)} aria-label={`${label} — coming soon`}>{children}</button>;
}

export default function App() {
  const reduced = useReducedMotion();
  const [motionOverride, setMotionOverride] = useState(null);
  const automaticMotion = motionOverride ?? !reduced;
  const [ready, setReady] = useState(false);
  const [current, setCurrent] = useState('OTIS_IDLE');
  const [request, setRequest] = useState(null);
  const [notice, setNotice] = useState('');
  const [copied, setCopied] = useState(false);
  const onReady = useCallback(value => setReady(value), []);
  const onAction = useCallback(name => setCurrent(name), []);
  const trigger = useCallback(name => setRequest(previous => ({ name, id: (previous?.id || 0) + 1 })), []);
  const feedback = REACTIONS.find(action => action.name === current)?.message || IDLE_MESSAGE;

  async function copyContract() {
    if (!TOKEN.contract) { setNotice('The contract is not announced yet. The verified address will appear here.'); return; }
    try { await navigator.clipboard.writeText(TOKEN.contract); setCopied(true); }
    catch { setNotice('Copy is unavailable in this browser. Select the address in the token section to copy it.'); }
  }

  const buy = <LaunchLink href={TOKEN.buyUrl} className="button button-dark" label="Buy $OTIS" notify={setNotice}>Buy $OTIS <Icon name="arrow" size={18}/></LaunchLink>;
  const chart = <LaunchLink href={TOKEN.chartUrl} className="button button-outline" label="Chart" notify={setNotice}>Chart <Icon name="arrow" size={17}/></LaunchLink>;
  const social = <LaunchLink href={TOKEN.xUrl} className="x-button" label="X community" notify={setNotice}><Icon name="x" size={18}/><span>Find his people</span><Icon name="arrow" size={15}/></LaunchLink>;

  return <MotionConfig reducedMotion="user">
    <a href="#play" className="skip-link">Skip to OTIS controls</a>
    <header className="site-header">
      <a className="wordmark" href="#home" aria-label="OTIS home">otis<span>✳</span></a>
      <div className="header-note"><i className="status-dot ready"/> STILL HERE. STILL OTIS.</div>
      <nav aria-label="Main navigation"><a href="#about">His story</a><a href="#token">The token</a>{social}</nav>
    </header>

    <main>
      <section className="hero" id="home" aria-labelledby="hero-title">
        <div className="hero-topline"><span>INTERNET LOST & FOUND DEPARTMENT</span><span>FILE NO. 001 / UNCLAIMED</span></div>
        <motion.div className="hero-heading" {...reveal}><div className="name-row"><h1 id="hero-title">OTIS</h1><span className="ticker-tag">$OTIS<br/><small>HANDLE WITH FEELINGS</small></span></div></motion.div>
        <div className="hero-copy"><h2>The One Who<br/>Was Left Behind.</h2><p>No big plans. No thoughts.<br/>Just a little guy hoping you stay.</p><div className="hero-ctas">{buy}{chart}</div><span className="launch-note">{TOKEN.buyUrl ? 'A LITTLE GUY. A PLACE TO BELONG.' : 'TOKEN & LINKS · COMING SOON'}</span></div>
        <div className="character-wrap">
          <div className="stage-shadow" aria-hidden="true"/>
          <Suspense fallback={<div className="otis-stage"><img className="otis-poster" src="/assets/otis-poster.png" alt="OTIS is waking up"/><div className="scene-message">Waking OTIS up…</div></div>}>
            <OtisScene request={request} motion={automaticMotion} ready={ready} onReady={onReady} onAction={onAction} trigger={trigger}/>
          </Suspense>
        </div>
        <div className="unclaimed-stamp" aria-hidden="true"><span>PLEASE DO NOT</span><strong>leave him</strong><span>HE’S BEEN THROUGH A LOT</span></div>
        <div className="specimen-note"><span>SUBJECT: OTIS</span><span>CONDITION: SQUISHY</span><span>THOUGHTS: PENDING</span></div>
        <div className="speech-bubble" role="status" aria-live="polite" data-current={current}>{feedback}</div>
        <div className="hero-bottom"><span><Icon name="heart" size={15}/> ADOPT A WEIRDO. STAY A WHILE.</span><a href="#play">HE’S INTERACTIVE <Icon name="down" size={15}/></a></div>
      </section>

      <ActionPanel ready={ready} current={current} trigger={trigger} motion={automaticMotion} toggleMotion={() => setMotionOverride(value => !(value ?? !reduced))}/>

      <section className="about section" id="about" aria-labelledby="about-title">
        <motion.div className="lore-label" {...reveal}><span className="eyebrow">01 / A VERY SHORT BACKSTORY</span><div className="paper-photo"><img src="/assets/otis-poster.png" alt="A portrait of the original OTIS character" loading="lazy"/><span>found him like this. ♡</span><i className="tape" aria-hidden="true"/></div></motion.div>
        <motion.div className="lore-copy" {...reveal}><span className="little-star" aria-hidden="true">✳</span><h2 id="about-title">Everyone left.<br/><em>He stayed.</em></h2><p>Somewhere between the dead group chats and the forgotten tabs, there was OTIS.</p><p>A little wrinkly. A little confused. Still waiting for someone to come back. He doesn’t need much. A poke. A blink. Maybe a place on your screen.</p><p className="lore-signoff">You found him. That’s the whole story.</p></motion.div>
      </section>

      <section className="token-section section" id="token" aria-labelledby="token-title">
        <motion.div className="token-copy" {...reveal}><span className="eyebrow">02 / SMALL GUY. SAME TICKER.</span><h2 id="token-title">Not much in<br/>his pockets.<br/><span>Just $OTIS.</span></h2><p>No complicated lore to memorize.<br/>You like the weird little guy. We get it.</p></motion.div>
        <motion.div className="token-ticket" {...reveal}><div className="ticket-top"><span>OTIS BELONGS SOMEWHERE</span><Icon name="heart" size={22}/></div><div className="ticket-name"><strong>$OTIS</strong><span>ONE VERY<br/>GOOD WEIRDO</span></div><dl><div><dt>NAME</dt><dd>OTIS</dd></div><div><dt>TICKER</dt><dd>$OTIS</dd></div><div><dt>STATUS</dt><dd><i className="status-dot"/> {TOKEN.contract ? 'Contract announced' : 'Awaiting launch'}</dd></div></dl><div className="contract-field"><span>CONTRACT ADDRESS</span><button onClick={copyContract} aria-label={TOKEN.contract ? 'Copy contract address' : 'Contract — not announced'}><code>{TOKEN.contract || 'Not announced yet'}</code><Icon name="copy" size={17}/></button><small>{copied ? 'Copied. Keep it somewhere safe.' : 'The verified address will live right here.'}</small></div><div className="ticket-actions">{buy}{chart}</div><div className="ticket-tear"/><div className="ticket-bottom"><div className="barcode" aria-hidden="true"/><span>KEEP THIS LITTLE GUY</span></div></motion.div>
      </section>

      <section className="community section" id="community" aria-labelledby="community-title"><motion.div {...reveal}><span className="eyebrow">03 / THE PEOPLE WHO CAME BACK</span><h2 id="community-title">Weird little guy.<br/>Hopefully, <em>your</em> little guy.</h2><p>A corner of the internet for the ones who stayed.</p>{social}<span className="community-note">OFFICIAL X · {TOKEN.xUrl ? 'COME SAY HELLO' : 'COMING SOON'}</span></motion.div><div className="doodle-heart" aria-hidden="true"><Icon name="heart" size={114}/><span>you + otis</span></div></section>
    </main>

    <footer><a className="wordmark" href="#home">otis<span>✳</span></a><p>The One Who Was Left Behind.<br/><small>For the meme. For the little guy.</small></p><button onClick={copyContract}>Contract <Icon name="copy" size={14}/></button><a href="#home">BACK TO OTIS ↑</a></footer>
    {notice && <div className="notice" role="status"><span>{notice}</span><button onClick={() => setNotice('')} aria-label="Dismiss notification">×</button></div>}
  </MotionConfig>;
}
