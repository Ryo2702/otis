export const DIALOGUE = {
  OTIS_IDLE: ['He’s still here.', 'He doesn’t understand crypto.', 'He’s looking at you.'],
  OTIS_TONGUE_OUT: ['That was unnecessary.', 'This is his official statement.', 'Stop touching his face.'],
  OTIS_BODY_JIGGLE: ['He was having a perfectly normal day.', 'Please respect the folds.', 'No thoughts. Several wrinkles.'],
  OTIS_BLINK: ['He’s looking at you.', 'Did that help?', 'He has several questions. None good.'],
  OTIS_RAGE: ['GLOM has had enough.', 'Stop touching his face.', 'A formal complaint has been imagined.'],
  OTIS_SAD: ['Nobody picked him. So he stayed.', 'He thought you might come back.', 'Still waiting. Not very patiently.'],
  OTIS_LOOK_LEFT: ['Nobody over there either.', 'He heard absolutely nothing.'],
  OTIS_LOOK_RIGHT: ['Still no idea what’s happening.', 'He’s looking at you.'],
  OTIS_SMALL_BOUNCE: ['That was all his athletic ability.', 'He would like to sit down now.'],
  OTIS_TAIL_WIGGLE: ['Yes. That’s a tail.', 'A very minor development.'],
};
export const UNLOCKS = [
  { at: 5, label: 'Mild inconvenience', message: 'Five interactions. He remembers all of them.' },
  { at: 15, label: 'Personal grievance', message: 'You are now part of his backstory.' },
  { at: 30, label: 'Reluctant company', message: 'He’s annoyed. But you’re still here.' },
  { at: 50, label: 'Unfortunately, friends', message: 'GLOM has accepted that you live here now.' },
];
export const STORY = [
  { title: 'GLOM was not chosen.', text: 'Nobody knew exactly what he was. Not fast enough. Not cool enough. Not even strange enough to be famous.', clip: 'OTIS_SAD' },
  { title: 'He just sat there.', text: 'Waiting. Everyone else left. GLOM didn’t.', clip: 'OTIS_LOOK_LEFT' },
  { title: 'Absolutely no idea.', text: 'No special powers. No incredible achievements. No idea what is happening.', clip: 'OTIS_BLINK' },
  { title: 'One talent.', text: 'Existing when nobody expected him to.', clip: 'OTIS_SMALL_BOUNCE' },
  { title: 'Now he’s on the internet.', text: 'Unfortunately for everyone, he doesn’t plan on leaving.', clip: 'OTIS_RAGE' },
];
