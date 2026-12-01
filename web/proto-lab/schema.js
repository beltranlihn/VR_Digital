// schema.js — Proto Lab: the five protoamoebas as Alma's daughters.
// Family rule: they share Alma's matte body, her light, her indigo shadow and her lilac terminator;
// each daughter has her own pastel hue, seed, form, float and note. Colors are sRGB hex here, LINEAR at runtime.
import { hexToLin } from '../alma-lab/schema.js';

// ---------------------------------------------------------------- the five daughters
export const DAUGHTERS = [
  { name: 'Dawn', cLight: '#ffe6f0', cMid: '#e8a3c2', cCharge: '#ffd0e2', pitch: 0,
    shapeAmp: 0.1, shapeFreq: 2.0, shapeSpeed: 0.45, detail: 0.55, warp: 0.12, seed: 1.3,
    lobes: 0, lobeAmt: 0.0, twist: 0, lobeSpin: 0.1, elong: 1.0, floatAmp: 2.2, floatPeriod: 4.2, sway: 5 },
  { name: 'Dusk', cLight: '#ece5ff', cMid: '#ae9bf0', cCharge: '#ddd0ff', pitch: 2,
    shapeAmp: 0.08, shapeFreq: 2.6, shapeSpeed: 0.6, detail: 0.7, warp: 0.05, seed: 4.1,
    lobes: 3, lobeAmt: 0.055, twist: 1.4, lobeSpin: 0.25, elong: 0.93, floatAmp: 1.8, floatPeriod: 3.6, sway: 7 },
  { name: 'Sky', cLight: '#e0f3ff', cMid: '#8ccbeb', cCharge: '#c6ecff', pitch: 4,
    shapeAmp: 0.09, shapeFreq: 1.6, shapeSpeed: 0.35, detail: 0.35, warp: 0.3, seed: 7.7,
    lobes: 0, lobeAmt: 0.0, twist: 0, lobeSpin: 0.1, elong: 1.16, floatAmp: 2.6, floatPeriod: 4.8, sway: 4 },
  { name: 'Mist', cLight: '#ddf7f0', cMid: '#86d1c1', cCharge: '#c4f2e6', pitch: 7,
    shapeAmp: 0.07, shapeFreq: 1.3, shapeSpeed: 0.28, detail: 0.2, warp: 0.18, seed: 2.9,
    lobes: 5, lobeAmt: 0.045, twist: 0.0, lobeSpin: 0.08, elong: 1.0, floatAmp: 3.0, floatPeriod: 5.4, sway: 3 },
  { name: 'Ember', cLight: '#fff0e3', cMid: '#efb592', cCharge: '#ffdcc4', pitch: 9,
    shapeAmp: 0.085, shapeFreq: 2.9, shapeSpeed: 0.7, detail: 0.8, warp: 0.08, seed: 5.5,
    lobes: 6, lobeAmt: 0.016, twist: 1.1, lobeSpin: 0.3, elong: 1.05, floatAmp: 1.6, floatPeriod: 3.2, sway: 8 },
];

// Alma (the mother), from web/alma-lab/presets/TestAlma.json
export const ALMA = {
  name: 'Alma', size: 0.8, cLight: [0.6654, 0.7758, 1], cMid: [0.2747, 0.4342, 0.855], cCharge: [0.6308, 0.6795, 0.7991],
  shapeAmp: 0.12, shapeFreq: 2.2, shapeSpeed: 0.55, detail: 0.73, warp: 0.05, seed: 0,
  lobes: 0, lobeAmt: 0, twist: 0, lobeSpin: 0, elong: 1, floatAmp: 3.2, floatPeriod: 7.5, sway: 4.5, pitch: 0,
};

// ---------------------------------------------------------------- per-daughter knobs
export const DAUGHTER_GROUPS = [
  { key: 'color', name: 'Her colors', open: true, items: [
    { k: 'cLight', l: 'Lit color', t: 'color', ue: 'ColLight' },
    { k: 'cMid', l: 'Body color (her hue)', t: 'color', ue: 'ColMid' },
    { k: 'cCharge', l: 'Charge color', t: 'color', ue: 'ColCharge' },
  ] },
  { key: 'form', name: 'Her shape', open: true, items: [
    { k: 'shapeAmp', l: 'Deformation', t: 'range', min: 0, max: 0.3, step: 0.005, ue: 'ShapeAmp' },
    { k: 'shapeFreq', l: 'Lobe size (freq)', t: 'range', min: 0.3, max: 6, step: 0.05, ue: 'ShapeFreq' },
    { k: 'shapeSpeed', l: 'Speed', t: 'range', min: 0, max: 2, step: 0.01, ue: 'ShapeSpeed' },
    { k: 'detail', l: 'Detail octave', t: 'range', min: 0, max: 1, step: 0.01, ue: 'ShapeDetail' },
    { k: 'warp', l: 'Organic warp', t: 'range', min: 0, max: 1, step: 0.01, ue: 'ShapeWarp' },
    { k: 'seed', l: 'Seed', t: 'range', min: 0, max: 10, step: 0.01, ue: 'PhaseSeed' },
    { k: 'lobes', l: 'Petals (0 = none)', t: 'range', min: 0, max: 9, step: 1, ue: 'Lobes' },
    { k: 'lobeAmt', l: 'Petal depth', t: 'range', min: 0, max: 0.15, step: 0.002, ue: 'LobeAmt' },
    { k: 'twist', l: 'Petal twist', t: 'range', min: -4, max: 4, step: 0.05, ue: 'LobeTwist' },
    { k: 'lobeSpin', l: 'Petals turn', t: 'range', min: -1, max: 1, step: 0.01, ue: 'LobeSpin' },
    { k: 'elong', l: 'Tall ↔ squat', t: 'range', min: 0.7, max: 1.4, step: 0.01, ue: 'Elong' },
  ] },
  { key: 'float', name: 'Her float and her note', items: [
    { k: 'floatAmp', l: 'Bob (cm)', t: 'range', min: 0, max: 8, step: 0.1, ue: 'FloatAmount' },
    { k: 'floatPeriod', l: 'Bob period (s)', t: 'range', min: 1.5, max: 10, step: 0.1, ue: 'FloatPeriod' },
    { k: 'sway', l: 'Sway (deg)', t: 'range', min: 0, max: 20, step: 0.5, ue: 'RotAmount' },
    { k: 'pitch', l: 'Her note (semitones)', t: 'range', min: -12, max: 12, step: 1, ue: 'SoundPitch' },
  ] },
];

// ---------------------------------------------------------------- family knobs (shared by all, and Alma)
export const FAMILY_GROUPS = [
  { key: 'fam', name: 'Family look', open: true, items: [
    { k: 'size', l: 'Daughter size (diameter, m)', t: 'range', min: 0.1, max: 0.6, step: 0.005, d: 0.3, ue: 'Size' },
    { k: 'cShadow', l: 'Family shadow (from Alma)', t: 'color', lin: [0.0762, 0.1022, 0.5841], ue: 'ColShadow' },
    { k: 'cTerm', l: 'Terminator band', t: 'color', lin: [0.2582, 0.2016, 0.8714], ue: 'ColTerminator' },
    { k: 'cRim', l: 'Rim color', t: 'color', lin: [0.7157, 0.8308, 1], ue: 'ColRim' },
    { k: 'cAmbTop', l: 'Sky fill', t: 'color', lin: [0.6584, 0.7758, 1], ue: 'ColAmbTop' },
    { k: 'cAmbBot', l: 'Ground fill', t: 'color', lin: [0.1878, 0.227, 0.6308], ue: 'ColAmbBottom' },
    { k: 'shadowHue', l: 'Her hue in her shadow', t: 'range', min: 0, max: 1, step: 0.01, d: 0.55 },
    { k: 'lightAz', l: 'Light azimuth', t: 'range', min: -180, max: 180, step: 1, d: -69, ue: 'LightDir' },
    { k: 'lightEl', l: 'Light elevation', t: 'range', min: -40, max: 89, step: 1, d: 28, ue: 'LightDir' },
    { k: 'wrap', l: 'Light wrap', t: 'range', min: 0, max: 1, step: 0.01, d: 0.25, ue: 'LightWrap' },
    { k: 'midPos', l: 'Mid tone position', t: 'range', min: 0.05, max: 0.95, step: 0.01, d: 0.55, ue: 'RampMid' },
    { k: 'termPos', l: 'Terminator position', t: 'range', min: 0, max: 1, step: 0.01, d: 0.3, ue: 'TermPos' },
    { k: 'termWidth', l: 'Terminator width', t: 'range', min: 0.02, max: 0.5, step: 0.01, d: 0.15, ue: 'TermWidth' },
    { k: 'termStr', l: 'Terminator strength', t: 'range', min: 0, max: 1, step: 0.01, d: 0.22, ue: 'TermStrength' },
    { k: 'cavity', l: 'Cavity shading', t: 'range', min: 0, max: 2, step: 0.01, d: 0.55, ue: 'Cavity' },
    { k: 'rimPow', l: 'Rim width (power)', t: 'range', min: 0.5, max: 8, step: 0.05, d: 2.2, ue: 'RimPower' },
    { k: 'rimStr', l: 'Rim strength', t: 'range', min: 0, max: 1, step: 0.01, d: 0.18, ue: 'RimStrength' },
    { k: 'ambAmt', l: 'Fill amount', t: 'range', min: 0, max: 1, step: 0.01, d: 0.12, ue: 'AmbAmount' },
    { k: 'sheen', l: 'Satin sheen (gloss: keep 0 for matte)', t: 'range', min: 0, max: 0.6, step: 0.01, d: 0, ue: 'Sheen' },
    { k: 'dither', l: 'Dither', t: 'range', min: 0, max: 2, step: 0.1, d: 1, ue: 'DitherAmt' },
  ] },
  { key: 'matte', name: 'Matte (not metal)', open: true, items: [
    { k: 'rough', l: 'Roughness (clay, chalk)', t: 'range', min: 0, max: 1.5, step: 0.01, d: 0.9, ue: 'Roughness' },
    { k: 'normalSoft', l: 'Softer light on the bumps', t: 'range', min: 0, max: 1, step: 0.01, d: 0.35, ue: 'NormalSoft' },
    { k: 'shadowLift', l: 'Lift the shadows', t: 'range', min: 0, max: 1, step: 0.01, d: 0.22, ue: 'ShadowLift' },
    { k: 'velvet', l: 'Velvet rim (0 = rim color)', t: 'range', min: 0, max: 1, step: 0.01, d: 1, ue: 'Velvet' },
    { k: 'grain', l: 'Grain', t: 'range', min: 0, max: 0.2, step: 0.002, d: 0.04, ue: 'Grain' },
    { k: 'grainScale', l: 'Grain scale', t: 'range', min: 20, max: 400, step: 1, d: 150, ue: 'GrainScale' },
  ] },
  { key: 'parts', name: 'Particles around them', items: [
    { k: 'ptOn', l: 'Particles', t: 'bool', d: true },
    { k: 'ptLook', l: 'Look', t: 'select', opts: [[0, 'Soft dots'], [1, 'Matte beads (3D)']], d: 0 },
    { k: 'ptCount', l: 'Count per daughter', t: 'range', min: 0, max: 600, step: 10, d: 140 },
    { k: 'ptSize', l: 'Size (m)', t: 'range', min: 0.001, max: 0.02, step: 0.0005, d: 0.004 },
    { k: 'ptAlpha', l: 'Opacity', t: 'range', min: 0, max: 1, step: 0.01, d: 0.45 },
    { k: 'ptSpeed', l: 'Speed', t: 'range', min: 0, max: 1, step: 0.01, d: 0.12 },
    { k: 'ptSpread', l: 'Travel', t: 'range', min: 0, max: 2, step: 0.01, d: 0.6 },
  ] },
];

export const BEHAVIOR_GROUPS = [
  { key: 'hover', name: 'Hover (pointing at her)', open: true, items: [
    { k: 'hoverLift', l: 'Rises (cm)', t: 'range', min: 0, max: 15, step: 0.1, d: 4 },
    { k: 'hoverScale', l: 'Grows', t: 'range', min: 1, max: 1.6, step: 0.01, d: 1.14 },
    { k: 'hoverSpeed', l: 'Wakes up (shape speed ×)', t: 'range', min: 1, max: 4, step: 0.05, d: 1.8 },
    { k: 'hoverExcite', l: 'Skin excitement', t: 'range', min: 0, max: 2, step: 0.01, d: 0.35 },
    { k: 'hoverSat', l: 'Color intensifies', t: 'range', min: 0, max: 1.5, step: 0.01, d: 0.35, ue: 'HoverSat' },
    { k: 'hoverRim', l: 'Rim intensifies', t: 'range', min: 0, max: 3, step: 0.01, d: 0.9, ue: 'HoverRim' },
    { k: 'hoverIn', l: 'In time (s)', t: 'range', min: 0.05, max: 1.5, step: 0.01, d: 0.25 },
    { k: 'hoverOut', l: 'Out time (s)', t: 'range', min: 0.05, max: 2, step: 0.01, d: 0.5 },
    { k: 'othersDim', l: 'The others step back', t: 'range', min: 0, max: 1, step: 0.01, d: 0.25 },
  ] },
  { key: 'appear', name: 'Appear and leave', items: [
    { k: 'inStyle', l: 'Appear', t: 'select', opts: [['bloom', 'Bloom'], ['rise', 'Rise from below'], ['gather', 'Gather from motes']], d: 'bloom' },
    { k: 'inDur', l: 'Appear time (s)', t: 'range', min: 0.3, max: 4, step: 0.05, d: 1.5 },
    { k: 'inStagger', l: 'One after the other (s)', t: 'range', min: 0, max: 0.8, step: 0.01, d: 0.16 },
    { k: 'outStyle', l: 'The others leave', t: 'select', opts: [['sink', 'Sink and dissolve'], ['drift', 'Drift up'], ['pop', 'Pop'], ['scatter', 'Scatter into motes']], d: 'sink' },
    { k: 'outDur', l: 'Leave time (s)', t: 'range', min: 0.3, max: 4, step: 0.05, d: 1.5 },
    { k: 'outStagger', l: 'Leave one after the other (s)', t: 'range', min: 0, max: 0.8, step: 0.01, d: 0.14 },
  ] },
  { key: 'select', name: 'Select and travel', items: [
    { k: 'selPulse', l: 'Select pulse', t: 'range', min: 0, max: 0.6, step: 0.01, d: 0.22 },
    { k: 'selFlash', l: 'Select flash', t: 'range', min: 0, max: 1, step: 0.01, d: 0.4 },
    { k: 'selRipple', l: 'Select ripples', t: 'range', min: 0, max: 0.15, step: 0.002, d: 0.05 },
    { k: 'selDelay', l: 'Waits before travelling (s)', t: 'range', min: 0, max: 2, step: 0.05, d: 0.7 },
    { k: 'dest', l: 'She goes to', t: 'select', opts: [['center', 'Center, big (to look at her)'], ['chest', 'Your chest (the HUD)'], ['stay', 'Stays where she was']], d: 'center' },
    { k: 'moveDur', l: 'Travel time (s)', t: 'range', min: 0.4, max: 5, step: 0.05, d: 2.2 },
  ] },
  { key: 'buoy', name: 'Buoyancy (how she floats)', items: [
    { k: 'buoyFreq', l: 'Water stiffness (Hz)', t: 'range', min: 0.2, max: 4, step: 0.05, d: 1.1 },
    { k: 'buoyDamp', l: 'Water damping', t: 'range', min: 0.05, max: 1.2, step: 0.01, d: 0.38 },
    { k: 'stretchGain', l: 'Stretch with speed', t: 'range', min: 0, max: 1.5, step: 0.01, d: 0.3 },
    { k: 'stretchMax', l: 'Max stretch', t: 'range', min: 0, max: 1, step: 0.01, d: 0.3 },
    { k: 'lagAmt', l: 'Teardrop lag', t: 'range', min: 0, max: 0.6, step: 0.01, d: 0.14 },
    { k: 'lean', l: 'Leans into motion', t: 'range', min: 0, max: 1, step: 0.01, d: 0.25 },
  ] },
  { key: 'charge', name: 'Charge', open: true, items: [
    { k: 'chDur', l: 'Charge time (s)', t: 'range', min: 0.8, max: 10, step: 0.1, d: 4.5 },
    { k: 'chSpeed', l: 'Noise speeds up ×', t: 'range', min: 1, max: 10, step: 0.1, d: 4.5 },
    { k: 'chAmp', l: 'Deformation grows', t: 'range', min: 0, max: 3, step: 0.01, d: 0.9 },
    { k: 'chColor', l: 'Charge color', t: 'range', min: 0, max: 1, step: 0.01, d: 0.6, ue: 'ChargeColor' },
    { k: 'chPulse', l: 'Heartbeat depth', t: 'range', min: 0, max: 0.15, step: 0.002, d: 0.035 },
    { k: 'chHz0', l: 'Heartbeat start (Hz)', t: 'range', min: 0.2, max: 4, step: 0.05, d: 1.0 },
    { k: 'chHz1', l: 'Heartbeat end (Hz)', t: 'range', min: 0.5, max: 8, step: 0.05, d: 3.2 },
    { k: 'chTremble', l: 'Tremble before', t: 'range', min: 0, max: 0.06, step: 0.001, d: 0.018 },
    { k: 'chInflow', l: 'Particles flow in', t: 'range', min: 0, max: 600, step: 10, d: 260 },
    { k: 'chPeakFlash', l: 'Release flash', t: 'range', min: 0, max: 1, step: 0.01, d: 0.55 },
    { k: 'chPeakRipple', l: 'Release ripples', t: 'range', min: 0, max: 0.15, step: 0.002, d: 0.06 },
    { k: 'levelBoost', l: 'Each charge leaves her richer', t: 'range', min: 0, max: 0.3, step: 0.005, d: 0.08 },
  ] },
];

export const SCENE_GROUPS = [
  { key: 'scene', name: 'Scene', open: true, items: [
    { k: 'showAlma', l: 'Alma behind them (the mother)', t: 'bool', d: true },
    { k: 'fov', l: 'Field of view', t: 'range', min: 25, max: 100, step: 1, d: 64 },
    { k: 'cBgTop', l: 'Void top', t: 'color', d: '#05060c' },
    { k: 'cBgBot', l: 'Void bottom', t: 'color', d: '#000000' },
    { k: 'glowAmt', l: 'Air glow', t: 'range', min: 0, max: 1, step: 0.01, d: 0.22 },
    { k: 'glowSize', l: 'Air glow size', t: 'range', min: 0.5, max: 12, step: 0.1, d: 5 },
    { k: 'cGlow', l: 'Air glow color', t: 'color', lin: [0.0194, 0.0296, 0.1441] },
  ] },
  { key: 'levels', name: 'Levels', items: [
    { k: 'master', l: 'Master', t: 'range', min: 0, max: 1.5, step: 0.01, d: 0.9 },
    { k: 'voVol', l: 'Alma voice', t: 'range', min: 0, max: 2, step: 0.01, d: 1 },
    { k: 'sfxVol', l: 'Effects', t: 'range', min: 0, max: 2, step: 0.01, d: 0.85 },
    { k: 'attack', l: 'Voice attack (s)', t: 'range', min: 0.005, max: 0.5, step: 0.005, d: 0.05 },
    { k: 'release', l: 'Voice release (s)', t: 'range', min: 0.02, max: 1.5, step: 0.01, d: 0.28 },
    { k: 'gain', l: 'Voice gain', t: 'range', min: 0.2, max: 8, step: 0.05, d: 3 },
    { k: 'onsetThresh', l: 'Syllable threshold', t: 'range', min: 0.01, max: 0.4, step: 0.005, d: 0.06 },
    { k: 'onsetGap', l: 'Min gap between syllables', t: 'range', min: 0.05, max: 0.6, step: 0.01, d: 0.14 },
  ] },
];

export const SOUND_SLOTS = [
  ['appear', 'Appear (each one, with her note)', 'Proto_Appear_t1', 0.8],
  ['hoverOn', 'Hover on', 'Proto_HoverOn_t1', 0.9],
  ['hoverOff', 'Hover off', 'Proto_HoverOff_t1', 0.7],
  ['select', 'Select', 'Proto_Select_t1', 1],
  ['dismiss', 'The others leave', 'Proto_Dismiss_t1', 0.8],
  ['move', 'Travel', 'Proto_Move_t1', 0.9],
  ['chargeRise', 'Charge (rising)', 'Proto_ChargeRise_t1', 1],
  ['chargePeak', 'Charge (release)', 'Proto_ChargePeak_t1', 1],
];

// ---------------------------------------------------------------- defaults
const groupDefaults = groups => {
  const o = {};
  for (const g of groups) for (const it of g.items) {
    if (it.d === undefined && it.lin === undefined) continue;
    o[it.k] = it.t === 'color' ? (it.lin ? it.lin.slice() : hexToLin(it.d)) : it.d;
  }
  return o;
};
export function daughterDefaults(i) {
  const d = { ...DAUGHTERS[i] };
  for (const k of ['cLight', 'cMid', 'cCharge']) d[k] = hexToLin(d[k]);
  return d;
}
export const familyDefaults = () => groupDefaults(FAMILY_GROUPS);
export const behaviorDefaults = () => groupDefaults(BEHAVIOR_GROUPS);
export const sceneDefaults = () => groupDefaults(SCENE_GROUPS);
export function soundDefaults() {
  const s = {};
  for (const [k, , id, vol] of SOUND_SLOTS) s[k] = { id, vol, delay: 0 };
  return s;
}
