import { MapPin, BookOpen, Hand, Coins } from 'lucide-react';
import SoundToggle from './SoundToggle.jsx';
import { CopyContract, TokenLink } from './TokenLinks.jsx';
export const SCENES = [
  { id: 'meet', label: 'Meet OTIS', icon: MapPin },
  { id: 'story', label: 'His story', icon: BookOpen },
  { id: 'annoy', label: 'Annoy OTIS', icon: Hand },
  { id: 'token', label: '$OTIS', icon: Coins },
];
export function Navigation({ sound, goTo }) {
  return <header className="navigation"><button className="brand" onClick={() => goTo('meet')} aria-label="Meet OTIS">OTIS <span>/ $OTIS</span></button><span className="header-note"><i/> STILL HERE. AGAIN.</span><div className="nav-tools"><TokenLink kind="x" compact/><CopyContract compact/><span className="nav-divider"/><SoundToggle {...sound}/></div></header>;
}
export function SceneNavigation({ scene, goTo }) {
  return <footer className="scene-footer"><span className="footer-caption">THE ONE WHO WAS LEFT BEHIND.</span><nav aria-label="OTIS scenes">{SCENES.map(({ id, label, icon: Icon }, index) => <button key={id} aria-current={scene === id ? 'page' : undefined} onClick={() => goTo(id)}><span className="scene-number" aria-hidden="true">0{index + 1}</span><Icon size={17}/><span>{label}</span></button>)}</nav><span className="footer-caption">NO PLANS. JUST OTIS.</span></footer>;
}
