import { ArrowUpRight, Copy, Check } from 'lucide-react';
import { useState } from 'react';
import { TOKEN, HAS_CONTRACT, LINKS } from '../data/tokenConfig.js';
export function XIcon() { return <svg aria-hidden="true" viewBox="0 0 24 24" width="17" height="17" fill="currentColor"><path d="M18.9 2H22l-6.8 7.8L23.2 22h-6.3l-4.9-7.4L5.5 22H2.3l7.8-9L1 2h6.5l4.5 6.8L18.9 2ZM17.9 20h1.8L6.5 4H4.6L17.9 20Z"/></svg>; }
export function TokenLink({ kind, compact = false }) {
  const label = { buy: 'Buy $GLOM', chart: 'Chart', x: 'X' }[kind];
  const content = <>{kind === 'x' && <XIcon/>}{!compact && <span>{label}</span>}{!compact && kind !== 'x' && <ArrowUpRight size={15}/>}</>;
  return LINKS[kind] ? <a className={compact ? 'icon-button' : `token-link ${kind}`} href={LINKS[kind]} target="_blank" rel="noopener noreferrer" aria-label={label}>{content}</a> : <button className={compact ? 'icon-button' : `token-link ${kind}`} disabled title={`${label} is not announced`} aria-label={`${label} — not announced`}>{content}</button>;
}
export function CopyContract({ compact = false }) {
  const [message, setMessage] = useState('');
  if (!HAS_CONTRACT) return null;
  async function copy() {
    try { await navigator.clipboard.writeText(TOKEN.contract); setMessage('Contract copied.'); }
    catch { setMessage('Copy unavailable. Select the address in the token scene.'); }
  }
  return <div className="copy-control"><button className={compact ? 'icon-button' : 'contract-copy'} onClick={copy} aria-label="Copy contract address">{message === 'Contract copied.' ? <Check size={17}/> : <Copy size={17}/>} {!compact && 'Copy contract'}</button>{message && <span role="status">{message}</span>}</div>;
}
