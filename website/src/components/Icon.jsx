const paths = {
  x: <path d="m5 4 14 16M19 4 5 20M5 4h4l10 16h-4Z" />,
  arrow: <path d="M5 19 19 5M6 5h13v13" />,
  down: <path d="M12 4v16m-6-6 6 6 6-6" />,
  left: <path d="M20 12H4m6-6-6 6 6 6" />,
  right: <path d="M4 12h16m-6-6 6 6-6 6" />,
  eye: <><path d="M2 12s4-6 10-6 10 6 10 6-4 6-10 6S2 12 2 12Z"/><circle cx="12" cy="12" r="2.5"/></>,
  sad: <><circle cx="12" cy="12" r="9"/><path d="M8 16q4-5 8 0M8 9h.01M16 9h.01"/></>,
  rage: <><circle cx="12" cy="12" r="9"/><path d="m7 8 3 2m7-2-3 2m-5 6h6"/></>,
  tongue: <><path d="M5 5v4a7 7 0 0 0 14 0V5M8 13v5a4 4 0 0 0 8 0v-5M12 14v4"/></>,
  jiggle: <><path d="M8 5c-4 5-4 9 0 14m8-14c4 5 4 9 0 14M3 8v8m18-8v8"/><ellipse cx="12" cy="12" rx="3" ry="6"/></>,
  bounce: <><path d="M5 20h14M12 14V3m-4 4 4-4 4 4"/><path d="M7 15q5 4 10 0"/></>,
  tail: <path d="M4 18c0-8 16-15 16-5 0 8-12 7-12 0 0-5 7-6 7-2 0 2-2 3-3 1" />,
  pause: <><path d="M8 5v14M16 5v14"/></>,
  play: <path d="m8 4 12 8-12 8Z" />,
  copy: <><rect x="8" y="8" width="12" height="13" rx="2"/><path d="M15 8V3H3v13h5"/></>,
  heart: <path d="M12 20 3 11C-2 4 7 0 12 7c5-7 14-3 9 4Z" />,
};
export default function Icon({ name, size = 20, ...props }) {
  return <svg width={size} height={size} viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.6" strokeLinecap="round" strokeLinejoin="round" aria-hidden="true" {...props}>{paths[name] || paths.arrow}</svg>;
}
