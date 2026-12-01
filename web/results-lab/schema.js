// schema.js — Results Lab knobs. The Hall, the HUD, the container and the soul are the approved ones (hall-lab B,
// hud-lab, charge-lab); what is designed here is the RESULTS: the big HUD, the panel with the data in its window, the
// dome with the drawing of Surrounding on the left, the charged soul on the right, and how it all appears.
import { hexToLin } from '../alma-lab/schema.js';

export const GROUPS = [
  { key: 'panel', name: 'The results (the HUD\'s window)', open: true, items: [
    { k: 'layout', l: 'Design of the data', t: 'select', d: 'R', opts: [['R', 'Five rows (time runs left to right)'], ['B', 'One line (the journey as a score)'], ['A', 'Five chapters (a column each)']] },
    { k: 'sheetA', l: 'The light sheet behind the data', t: 'range', min: 0, max: 1, step: 0.01, d: 0.9 },
    { k: 'guides', l: 'Show the window\'s edges (to design inside them)', t: 'bool', d: false },
    { k: 'syncWords', l: 'Each part lights up with its word (VO_34b)', t: 'bool', d: true },
    { k: 'revealT', l: 'Each part draws itself in (s)', t: 'range', min: 0.4, max: 4, step: 0.05, d: 1.6 },
  ] },
  { key: 'dome', name: 'The dome: the drawing of Surrounding (left)', open: true, items: [
    { k: 'domeDesign', l: 'The drawing inside', t: 'select', d: 'A', opts: [['A', 'A · As drawn (the same ribbons)'], ['B', 'B · Light (threads in a night globe)'], ['C', 'C · Sculpture (matte tubes, stone)']] },
    { k: 'domeSize', l: 'Dome size (× the cradle)', t: 'range', min: 0.7, max: 1.8, step: 0.01, d: 1.0 },
    { k: 'domeH', l: 'Dome height (× its radius)', t: 'range', min: 0.3, max: 1.3, step: 0.01, d: 0.85 },
    { k: 'drawFit', l: 'The drawing fills the dome', t: 'range', min: 0.4, max: 1.1, step: 0.01, d: 0.86 },
    { k: 'drawUp', l: 'The drawing: up / down (× radius)', t: 'range', min: -0.6, max: 0.6, step: 0.01, d: -0.05 },
    { k: 'turn', l: 'It turns slowly (deg/s)', t: 'range', min: 0, max: 30, step: 0.5, d: 7 },
    { k: 'replayT', l: 'The drawing draws itself again in (s)', t: 'range', min: 1, max: 12, step: 0.1, d: 4.5 },
    { k: 'strokeW', l: 'Ribbons and tubes: width (×)', t: 'range', min: 0.3, max: 3, step: 0.05, d: 1.0 },
    { k: 'threadW', l: 'Light: thread width (mm)', t: 'range', min: 0.5, max: 8, step: 0.1, d: 2.4 },
    { k: 'threadGlow', l: 'Light: glow around the thread', t: 'range', min: 0, max: 1.5, step: 0.01, d: 0.6 },
    { k: 'nightCol', l: 'Light: the night inside the globe', t: 'color', hex: '#121826' },
    { k: 'nightA', l: 'Light: how dark the globe is', t: 'range', min: 0, max: 1, step: 0.01, d: 0.94 },
    { k: 'tubeTint', l: 'Sculpture: how much of its ink the stone takes', t: 'range', min: 0, max: 1, step: 0.01, d: 0.7 },
    { k: 'drawBright', l: 'The drawing: brightness', t: 'range', min: 0.4, max: 1.6, step: 0.01, d: 1.0 },
    { k: 'youDot', l: 'A pearl where you were (the centre of your drawing)', t: 'bool', d: true },
    { k: 'youSize', l: 'The pearl: size (× dome radius)', t: 'range', min: 0.01, max: 0.12, step: 0.002, d: 0.055 },
    { k: 'tipGlow', l: 'The pen tip while it redraws', t: 'range', min: 0, max: 1, step: 0.01, d: 0.7 },
    { k: 'domeRim', l: 'Glass: rim', t: 'range', min: 0, max: 1.5, step: 0.01, d: 0.8 },
    { k: 'domeBody', l: 'Glass: body', t: 'range', min: 0, max: 0.3, step: 0.005, d: 0.035 },
    { k: 'domeHi', l: 'Glass: highlight', t: 'range', min: 0, max: 1.5, step: 0.01, d: 0.6 },
    { k: 'domeCol', l: 'Glass: colour', t: 'color', hex: '#b9c8e8' },
  ] },
  { key: 'soul', name: 'The soul, charged (right)', items: [
    { k: 'soulCols', l: 'Its colours', t: 'select', d: 'all', opts: [['all', 'The five, each from its segment'], ['last', 'Surrounding\'s (as it ended)']] },
    { k: 'soulReact', l: 'It lives (gentle reaction)', t: 'range', min: 0, max: 1.5, step: 0.01, d: 0.3 },
    { k: 'insideGlow', l: '"…what you carry inside": the soul and the dome light up', t: 'bool', d: true },
  ] },
  { key: 'place', name: 'Where things are', items: [
    { k: 'hudDist', l: 'The HUD: distance from your eyes (m)', t: 'range', min: 1, max: 4, step: 0.01, d: 1.9 },
    { k: 'hudWidth', l: 'The HUD: width (m)', t: 'range', min: 0.8, max: 4, step: 0.01, d: 2.6 },
    { k: 'hudUp', l: 'The HUD: centre above / below your eyes (m)', t: 'range', min: -0.8, max: 0.6, step: 0.01, d: -0.06 },
    { k: 'hudBend', l: 'The HUD: curve radius (m; 0 = flat)', t: 'range', min: 0, max: 10, step: 0.1, d: 3.2 },
    { k: 'eyeH', l: 'Your eyes: height (m; seated ≈ 1.2)', t: 'range', min: 0.8, max: 1.9, step: 0.01, d: 1.2 },
    { k: 'showBase', l: 'The base in the centre of the Hall', t: 'bool', d: true },
    { k: 'fov', l: 'Field of view (deg)', t: 'range', min: 40, max: 110, step: 1, d: 80 },
  ] },
  { key: 'time', name: 'The moment (times)', items: [
    { k: 'openAt', l: 'The black starts to open (s)', t: 'range', min: 0, max: 4, step: 0.05, d: 0.9 },
    { k: 'openT', l: 'The black opens in (s)', t: 'range', min: 0.5, max: 6, step: 0.05, d: 2.6 },
    { k: 'hudAt', l: 'The HUD assembles at (s)', t: 'range', min: 0, max: 6, step: 0.05, d: 1.6 },
    { k: 'hudAsmT', l: 'The HUD assembles in (s; approved 1.2)', t: 'range', min: 0.6, max: 4, step: 0.05, d: 1.6 },
    { k: 'domeAfter', l: 'The dome comes after the HUD (s)', t: 'range', min: 0, max: 4, step: 0.05, d: 1.0 },
    { k: 'voAAt', l: 'VO_34a "As you gently return…" at (s)', t: 'range', min: 0, max: 4, step: 0.05, d: 0.4 },
    { k: 'voBGap', l: 'VO_34b after VO_34a (s)', t: 'range', min: 0, max: 3, step: 0.05, d: 0.5 },
    { k: 'volVoice', l: 'Volume: Alma', t: 'range', min: 0, max: 1.5, step: 0.01, d: 1.0 },
    { k: 'volFx', l: 'Volume: objects', t: 'range', min: 0, max: 1.5, step: 0.01, d: 0.45 },
    { k: 'volHang', l: 'Volume: the melody (hang)', t: 'range', min: 0, max: 1.5, step: 0.01, d: 0.55 },
  ] },
];
const ITEMS = GROUPS.flatMap(g => g.items);
export function defaults() {
  const o = {};
  for (const it of ITEMS) o[it.k] = it.t === 'color' ? hexToLin(it.hex) : it.d;
  return o;
}
export const ITEM = Object.fromEntries(ITEMS.map(it => [it.k, it]));
