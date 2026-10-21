import { ArrowRight } from 'lucide-react';
export default function MeetOtis({ goTo }) {
  return <section className="meet-content" aria-labelledby="meet-title"><span className="eyebrow">AN UNCLAIMED INTERNET CREATURE</span><h1 id="meet-title">OTIS</h1><div className="meet-caption"><h2>The One Who Was Left Behind.</h2><p>Nobody picked him. So he stayed.</p><button onClick={() => goTo('story')}>Why’s he like this? <ArrowRight size={15}/></button></div><span className="specimen-note">SPECIMEN 001<br/>MOOD: UNCOOPERATIVE</span></section>;
}
