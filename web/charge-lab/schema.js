// schema.js — Charge Lab knobs. The HUD and the container are the approved ones (web/hud-lab, Beltrán 2026-11-23):
// their material values come from hud-lab/presets/Beltran_2026-11-23.json. What is designed here is the CHARGE:
// how the container leaves the HUD, comes to the front, charges, and returns, and how the proto soul takes the colour of
// every stage. Colours: hex (sRGB) in the panel, linear at runtime.
import { hexToLin, linToHex } from '../alma-lab/schema.js';

export const STAGES = ['Entering', 'Recognizing', 'Loving', 'Attracting', 'Surrounding'];
// the stage colours of the HUD's segments (ParaImportar/HUD3 LEEME): pastel and light, linear
export const STAGE_PASTEL = [[0.716, 0.807, 0.939], [0.905, 0.701, 0.701], [0.761, 0.701, 0.905], [0.930, 0.791, 0.672], [0.672, 0.880, 0.776]];
export const STAGE_LIGHT = [[0.078, 0.258, 1.0], [1.0, 0.102, 0.102], [0.287, 0.095, 1.0], [1.0, 0.323, 0.047], [0.028, 0.693, 0.262]];

const stageItems = [];
STAGES.forEach((n, k) => {
  stageItems.push({ k: `s${k}P`, l: `${k + 1} ${n}: soft`, t: 'color', hex: linToHex(STAGE_PASTEL[k]) });
  stageItems.push({ k: `s${k}D`, l: `${k + 1} ${n}: deep`, t: 'color', hex: linToHex(STAGE_LIGHT[k]) });
});

export const GROUPS = [
  { key: 'flow', name: 'The choreography', open: true, items: [
    { k: 'mode', l: 'How it leaves the HUD', t: 'select', d: 'pop', opts: [['pop', 'Teleport: trembles, pop, born in front'], ['glide', 'Glide: the container lifts out and flies']] },
    { k: 'warn', l: 'Trembles before it leaves / comes back (s)', t: 'range', min: 0.2, max: 2, step: 0.05, d: 0.8 },
    { k: 'warnShake', l: 'How much it trembles before the teleport', t: 'range', min: 0, max: 3, step: 0.05, d: 1 },
    { k: 'chargeShake', l: 'Big in front it trembles, even, start to end (mm)', t: 'range', min: 0, max: 25, step: 0.1, d: 8 },
    { k: 'outT', l: 'Flight to the front (s)', t: 'range', min: 0.6, max: 3.5, step: 0.05, d: 1.5 },
    { k: 'backT', l: 'Flight back to the HUD (s)', t: 'range', min: 0.5, max: 3, step: 0.05, d: 1.2 },
    { k: 'arc', l: 'Flight arc (rises, cm)', t: 'range', min: 0, max: 60, step: 1, d: 18 },
    { k: 'spinOut', l: 'Turn on arrival (whole turns)', t: 'range', min: 0, max: 3, step: 1, d: 1 },
    { k: 'spinBack', l: 'Turn on the way back (whole turns)', t: 'range', min: 0, max: 2, step: 1, d: 0 },
    { k: 'chargeT', l: 'Charge, stages 1-4 (s)', t: 'range', min: 1, max: 10, step: 0.1, d: 4 },
    { k: 'finalT', l: 'Final charge (s)', t: 'range', min: 1, max: 12, step: 0.1, d: 6 },
    { k: 'holdT', l: 'Stays lit in front before going back (s)', t: 'range', min: 0, max: 5, step: 0.1, d: 2 },
    { k: 'gapT', l: 'The stage, shortened: from its colour to the charge (s)', t: 'range', min: 0.5, max: 8, step: 0.1, d: 2 },
    { k: 'tailT', l: 'After it settles, before the next colour comes in (s)', t: 'range', min: 0, max: 4, step: 0.1, d: 1 },
  ] },
  { key: 'soul', name: 'The proto soul (before any charge)', open: true, items: [
    { k: 'wLight', l: 'Body (lit)', t: 'color', hex: '#ffffff' },
    { k: 'wMid', l: 'Body (mid tone)', t: 'color', hex: '#eeeff2' },
    { k: 'wShadow', l: 'Grey shading', t: 'color', hex: '#a7abb4' },
    { k: 'wAmbBot', l: 'Grey from below', t: 'color', hex: '#9b9fa9' },
    { k: 'aAmp', l: 'Body amplitude', t: 'range', min: 0, max: 0.25, step: 0.005, d: 0.07 },
    { k: 'aFreq', l: 'Body frequency', t: 'range', min: 0.5, max: 5, step: 0.05, d: 2.2 },
    { k: 'aSpeed', l: 'Body speed', t: 'range', min: 0, max: 2, step: 0.01, d: 0.55 },
  ] },
  { key: 'colour', name: 'The colour of each charge', open: true, items: [
    { k: 'flood', l: 'The colour comes in', t: 'select', d: 'seg', opts: [['seg', 'From its own segment of the ring'], ['all', 'All over at once']] },
    { k: 'floodSoft', l: 'Soft edge of the colour as it comes in', t: 'range', min: 0.05, max: 1, step: 0.01, d: 0.45 },
    { k: 'vivid', l: 'While charging: soft ← → vivid', t: 'range', min: 0, max: 1, step: 0.01, d: 0.85 },
    { k: 'restStr', l: 'Afterwards it keeps: a hint ← → the full colour', t: 'range', min: 0, max: 1, step: 0.01, d: 0.8 },
    { k: 'relaxT', l: 'Vivid → kept colour in (s)', t: 'range', min: 0.2, max: 6, step: 0.1, d: 2.2 },
    { k: 'finalAll', l: 'After the recap: the five colours together', t: 'bool', d: false },
  ] },
  { key: 'react', name: 'The reaction: Alma\'s voice shape (TestAlma · Membrane), even and intense', open: true, items: [
    { k: 'vReact', l: 'Reaction (Alma: 2,07)', t: 'range', min: 0, max: 6, step: 0.01, d: 2.8 },
    { k: 'reactLevel', l: 'Reaction while it is big in front (even, not the sound)', t: 'range', min: 0, max: 1.5, step: 0.01, d: 0.8 },
    { k: 'ringRate', l: 'Rings over the skin per second', t: 'range', min: 0.2, max: 5, step: 0.1, d: 1.6 },
    { k: 'reactUntinted', l: 'Reaction where the colour has not come yet', t: 'range', min: 0, max: 1, step: 0.01, d: 0.75 },
    { k: 'vGain', l: 'Envelope gain (1-e^(-g·√x))', t: 'range', min: 0.2, max: 8, step: 0.05, d: 3 },
    { k: 'rippleAmp', l: 'Each "syllable" = a ring over the skin: depth', t: 'range', min: 0, max: 0.2, step: 0.001, d: 0.11 },
    { k: 'rippleSpeed', l: 'Rings: speed', t: 'range', min: 0.2, max: 4, step: 0.05, d: 1.5 },
    { k: 'rippleWidth', l: 'Rings: width', t: 'range', min: 0.05, max: 0.8, step: 0.01, d: 0.3 },
    { k: 'rippleDecay', l: 'Rings: fade', t: 'range', min: 0.1, max: 4, step: 0.05, d: 1 },
    { k: 'frontBulge', l: 'Swells toward you', t: 'range', min: 0, max: 0.4, step: 0.005, d: 0.12 },
    { k: 'bodySwell', l: 'The whole body swells (the side that faces you)', t: 'range', min: 0, max: 0.3, step: 0.005, d: 0.06 },
    { k: 'shiver', l: 'Fine shiver with the highs', t: 'range', min: 0, max: 0.08, step: 0.001, d: 0.02 },
    { k: 'speedBoost', l: 'The body moves faster with the sound', t: 'range', min: 0, max: 6, step: 0.05, d: 2.4 },
    { k: 'voiceTint', l: 'The sound lights its colour', t: 'range', min: 0, max: 1, step: 0.01, d: 0.4 },
    { k: 'voiceRim', l: 'The sound lights its edge', t: 'range', min: 0, max: 4, step: 0.05, d: 1.6 },
    { k: 'vCap', l: 'Ceiling of the reaction (Alma: 1,6)', t: 'range', min: 0.5, max: 4, step: 0.05, d: 2.4 },
    { k: 'volCharge', l: 'Volume: charge sound', t: 'range', min: 0, max: 1, step: 0.01, d: 0.9 },
    { k: 'volFx', l: 'Volume: leave / arrive / settle', t: 'range', min: 0, max: 1, step: 0.01, d: 0.7 },
  ] },
  { key: 'scan', name: 'Scene 1 · First, the scan (the hands platform)', open: true, items: [
    { k: 'scanOn', l: 'Scene 1 starts with the scan', t: 'bool', d: true },
    { k: 'scanDist', l: 'The platform: in front of you (cm)', t: 'range', min: 25, max: 80, step: 0.5, d: 40 },
    { k: 'scanDrop', l: 'The platform: below your eyes (cm)', t: 'range', min: 20, max: 70, step: 0.5, d: 42 },
    { k: 'scanHands', l: 'Show your hands (translucent)', t: 'bool', d: true },
    { k: 'scanHandsAfter', l: 'Your hands come after her line (s)', t: 'range', min: 0, max: 3, step: 0.05, d: 0.7 },
    { k: 'scanHold', l: 'Hands stay on after the scan (s)', t: 'range', min: 0.2, max: 3, step: 0.05, d: 0.9 },
    { k: 'scanLook', l: 'You look down at the platform (deg)', t: 'range', min: 0, max: 50, step: 0.5, d: 33 },
    { k: 'visorAfter', l: 'The visor\'s light: after the platform has gone (s)', t: 'range', min: 0, max: 2, step: 0.05, d: 0.55 },
    { k: 'visorTime', l: 'The visor\'s light sweeps in (s)', t: 'range', min: 0.5, max: 4, step: 0.05, d: 1.5 },
    { k: 'scanSoulAfter', l: 'Your soul appears after "You\'ve been scanned" (s)', t: 'range', min: 0, max: 3, step: 0.05, d: 0.45 },
    { k: 'volScan', l: 'Volume: the platform (its own synthesis)', t: 'range', min: 0, max: 2, step: 0.01, d: 1 },
  ] },
  { key: 'intro', name: 'Scene 1 · The five stages (the Hall)', open: true, items: [
    { k: 'introSoulIn', l: 'The soul appears first, alone: in (s)', t: 'range', min: 0.3, max: 3, step: 0.05, d: 1.2 },
    { k: 'introAssemble', l: 'The container forms around the soul (as Alma says "stages")', t: 'bool', d: true },
    { k: 'introUndock', l: 'The HUD is born with the container; it leaves the HUD at "five different stages"', t: 'bool', d: true },
    { k: 'introUndockAt', l: 'It leaves the HUD at (s into "This is your soul…"; "five" ~3,3)', t: 'range', min: 1.5, max: 5.3, step: 0.05, d: 3.3 },
    { k: 'introAsmLead', l: 'Without it: the container starts forming s before the end of her line', t: 'range', min: 0, max: 3, step: 0.05, d: 0.7 },
    { k: 'introAsmTime', l: 'The container forms in (s; 1,2 in the HUD)', t: 'range', min: 0.6, max: 4, step: 0.05, d: 1.8 },
    { k: 'introDist', l: 'The container in front: distance (m)', t: 'range', min: 0.8, max: 4, step: 0.05, d: 1.9 },
    { k: 'introSize', l: 'The container in front: diameter (cm)', t: 'range', min: 20, max: 160, step: 1, d: 110 },
    { k: 'introShake', l: 'The container trembles while they tell each stage (mm)', t: 'range', min: 0, max: 25, step: 0.1, d: 0 },
    { k: 'introSegments', l: 'Each stage charges its segment while it is told', t: 'bool', d: true },
    { k: 'introTint', l: 'The soul takes each stage\'s colour, as if charging', t: 'bool', d: true },
    { k: 'introReact', l: 'Its reaction meanwhile (× the charges\')', t: 'range', min: 0, max: 1.5, step: 0.01, d: 0.8 },
    { k: 'introGap', l: 'Pause between one stage and the next (s)', t: 'range', min: 0, max: 2, step: 0.05, d: 0.45 },
    { k: 'introWhiteHold', l: 'After the titles: white and still before the teleport (s)', t: 'range', min: 0, max: 3, step: 0.05, d: 0.5 },
    { k: 'introHudEarly', l: 'The HUD is already there from the start (else: born as the titles go)', t: 'bool', d: true },
    { k: 'titleRing', l: 'Titles: radius of their circle (× the container)', t: 'range', min: 1.05, max: 2.5, step: 0.01, d: 1.2 },
    { k: 'titleCap', l: 'Titles: height of the capitals, at most (cm; smaller if they would touch)', t: 'range', min: 2, max: 14, step: 0.1, d: 7 },
    { k: 'titleTrack', l: 'Titles: space between letters', t: 'range', min: 0, max: 0.6, step: 0.01, d: 0.12 },
    { k: 'titleIn', l: 'Titles: the sweep in (s)', t: 'range', min: 0.2, max: 3, step: 0.05, d: 1.1 },
    { k: 'titleOut', l: 'Titles: the sweep out (s)', t: 'range', min: 0.2, max: 3, step: 0.05, d: 0.9 },
    { k: 'titleTone', l: 'Titles: soft ← → deep colours', t: 'range', min: 0, max: 1, step: 0.01, d: 0.65 },
    { k: 'titleGlow', l: 'Titles: a soft glow around the letters', t: 'range', min: 0, max: 1.5, step: 0.01, d: 0.3 },
    { k: 'volVoice', l: 'Volume: Alma\'s voice', t: 'range', min: 0, max: 1, step: 0.01, d: 0.9 },
  ] },
  { key: 'recap', name: 'After the last charge: all five again, fast', open: true, items: [
    { k: 'recapOn', l: 'Show all the charges again ("well done, here they are")', t: 'bool', d: true },
    { k: 'recapStep', l: 'Each charge (s)', t: 'range', min: 0.5, max: 3, step: 0.05, d: 1.15 },
    { k: 'recapTurns', l: 'Whole turns of the container in each one', t: 'range', min: 0, max: 3, step: 1, d: 1 },
    { k: 'recapReact', l: 'Reaction: × stronger than in the charges', t: 'range', min: 1, max: 2.5, step: 0.05, d: 1.35 },
    { k: 'recapClick', l: 'A soft sound at each stop (ProtoSelect)', t: 'bool', d: true },
  ] },
  { key: 'halo', name: 'Halo when it appears / goes', open: true, items: [
    { k: 'haloOn', l: 'Halo of light', t: 'bool', d: true },
    { k: 'haloStr', l: 'How bright', t: 'range', min: 0, max: 2, step: 0.01, d: 1 },
    { k: 'haloSize', l: 'How far the ring opens (× the container)', t: 'range', min: 1.1, max: 3.5, step: 0.05, d: 2 },
    { k: 'haloTime', l: 'Born: how long it lasts (s)', t: 'range', min: 0.3, max: 2.5, step: 0.05, d: 1.1 },
    { k: 'haloGoTime', l: 'Goes: how long the ring takes to close (s)', t: 'range', min: 0.2, max: 1.5, step: 0.05, d: 0.55 },
  ] },
  { key: 'stagecol', name: 'Stage colours (the HUD\'s, by default)', items: stageItems },
  { key: 'place', name: 'Where things are (as in the Obra)', items: [
    { k: 'hudDist', l: 'HUD: in front of the eyes (cm)', t: 'range', min: 20, max: 70, step: 0.5, d: 34.9 },
    { k: 'hudDrop', l: 'HUD: below the eyes (cm)', t: 'range', min: 0, max: 40, step: 0.5, d: 15.5 },
    { k: 'hudScale', l: 'HUD scale (HudScale)', t: 'range', min: 0.2, max: 1, step: 0.01, d: 0.44 },
    { k: 'bend', l: 'HUD curve (HudCurve, cm)', t: 'range', min: 0, max: 120, step: 1, d: 56 },
    { k: 'frontDist', l: 'Charge point: in front (m)', t: 'range', min: 0.8, max: 4, step: 0.05, d: 2.4 },
    { k: 'frontUp', l: 'Charge point: height from the eyes (cm)', t: 'range', min: -60, max: 40, step: 1, d: -8 },
    { k: 'frontSize', l: 'Container in front: diameter (cm)', t: 'range', min: 20, max: 140, step: 1, d: 90 },
    { k: 'fov', l: 'Eye view: field of view (deg)', t: 'range', min: 40, max: 100, step: 1, d: 72 },
  ] },
  { key: 'bg', name: "The background: the stage's colour, grading from one to the next", open: true, items: [
    { k: 'gradeT', l: "Grades to the next stage's colour in (s)", t: 'range', min: 0.8, max: 8, step: 0.1, d: 3.5 },
    { k: 'bgBright', l: 'The background: dark ← → light', t: 'range', min: 0, max: 1, step: 0.01, d: 0.5 },
    { k: 'showTitle', l: 'Show the stage name while its colour comes in (lab stand-in for the title)', t: 'bool', d: true },
  ] },
  { key: 'end', name: 'The end: it trembles, plop, and particles', open: true, items: [
    { k: 'endTremble', l: 'Before the plop: it trembles more and more (s)', t: 'range', min: 0.2, max: 2.5, step: 0.05, d: 0.8 },
    { k: 'endPlop', l: 'Plop: the soul and the container vanish in (s)', t: 'range', min: 0.03, max: 0.6, step: 0.01, d: 0.1 },
    { k: 'pCount', l: 'Particles', t: 'range', min: 300, max: 9000, step: 100, d: 3600 },
    { k: 'pCont', l: 'Share that comes from the container', t: 'range', min: 0, max: 0.8, step: 0.01, d: 0.3 },
    { k: 'pSpeed', l: 'How far they burst (m)', t: 'range', min: 0.05, max: 2, step: 0.01, d: 0.45 },
    { k: 'pDrift', l: 'Then they drift away (m/s)', t: 'range', min: 0, max: 0.4, step: 0.005, d: 0.06 },
    { k: 'pSwirl', l: 'How much the strands curl (organic)', t: 'range', min: 0, max: 3, step: 0.05, d: 1 },
    { k: 'pSize', l: 'Size (mm)', t: 'range', min: 3, max: 60, step: 0.5, d: 15 },
    { k: 'pLife', l: 'They fade in (s)', t: 'range', min: 1, max: 12, step: 0.1, d: 6 },
    { k: 'pBright', l: 'How bright', t: 'range', min: 0.2, max: 2, step: 0.01, d: 1 },
    { k: 'endBlack', l: 'Meanwhile the colour turns to black in (s)', t: 'range', min: 1, max: 12, step: 0.1, d: 6.5 },
  ] },
  { key: 'scene', name: 'Around', items: [
    { k: 'sister', l: 'Show the stage soul (left cradle)', t: 'bool', d: true },
    { k: 'eeg', l: 'Test EEG line in the window (lab only)', t: 'bool', d: true },
  ] },
];

export function defaults() {
  const o = {};
  for (const g of GROUPS) for (const it of g.items) o[it.k] = it.t === 'color' ? hexToLin(it.hex) : it.d;
  return o;
}
