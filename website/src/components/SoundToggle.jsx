import { Volume2, VolumeX } from 'lucide-react';
export default function SoundToggle({ enabled, toggle, error }) {
  const Icon = enabled ? Volume2 : VolumeX;
  return <div className="sound-control"><button className="icon-button" onClick={toggle} aria-pressed={enabled} aria-label={enabled ? 'Mute sound' : 'Enable sound'} title={enabled ? 'Sound on' : 'Sound off'}><Icon size={18}/></button>{error && <span role="status" className="sound-error">{error}</span>}</div>;
}
