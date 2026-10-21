import { TOKEN, HAS_CONTRACT } from '../data/tokenConfig.js';
import { CopyContract, TokenLink } from '../components/TokenLinks.jsx';
export default function TokenScene() {
  return <section className="scene-panel token-panel" aria-labelledby="token-title"><span className="eyebrow">HE DOESN’T UNDERSTAND CRYPTO.</span><h2 id="token-title">$OTIS</h2><p>He’s a meme. He’s a little irritated.<br/>He’s still here.</p><dl className="token-details"><div><dt>Name</dt><dd>OTIS</dd></div><div><dt>Ticker</dt><dd>$OTIS</dd></div></dl><div className="token-links"><TokenLink kind="buy"/><TokenLink kind="chart"/><TokenLink kind="x"/></div><div className="contract"><span className="eyebrow">CONTRACT</span>{HAS_CONTRACT ? <><code tabIndex={0}>{TOKEN.contract}</code><CopyContract/></> : <p>Not announced yet.</p>}</div><small className="session-note">Only verified launch details will appear here.</small></section>;
}
