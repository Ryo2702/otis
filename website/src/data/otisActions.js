export const ACTIONS = [
  { name: 'OTIS_BODY_JIGGLE', label: 'Poke', icon: 'hand' },
  { name: 'OTIS_RAGE', label: 'Annoy', icon: 'angry' },
  { name: 'OTIS_BLINK', label: 'Blink', icon: 'eye', sequence: ['OTIS_BLINK', 'OTIS_LOOK_LEFT'] },
  { name: 'OTIS_SMALL_BOUNCE', label: 'Bounce', icon: 'bounce' },
  { name: 'OTIS_SAD', label: 'Sad', icon: 'sad' },
  { name: 'OTIS_TONGUE_OUT', label: 'Tongue', icon: 'tongue' },
  { name: 'OTIS_TAIL_WIGGLE', label: 'Tail', icon: 'tail', sequence: ['OTIS_BODY_JIGGLE'] },
  { name: 'OTIS_LOOK_LEFT', label: 'Look left', icon: 'left' },
  { name: 'OTIS_LOOK_RIGHT', label: 'Look right', icon: 'right' },
];
export const CLIP_NAMES = ['OTIS_IDLE', ...ACTIONS.map(action => action.name)];
export const PRIORITY = { automatic: 0, story: 1, user: 2, reset: 3 };
export const MODEL_URL = '/models/OTIS_actions.glb';
