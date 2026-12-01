// schema.js — HUD Lab knobs. Every body knob is a parameter of the Unreal material (unlit, NO lights): what you see
// here is what the headset shows. Colors: hex (sRGB).
import { hexToLin } from '../alma-lab/schema.js';

export const GROUPS = [
  { key: 'appear', name: 'Appear', open: true, items: [
    { k: 'asmTime', l: 'Assembles in (s) (disassembles in 80 %)', t: 'range', min: 0.3, max: 4, step: 0.05, d: 1.2 },
    { k: 'inside', l: 'Inside of the pieces while they arrive (dark ← → own color)', t: 'range', min: 0, max: 1, step: 0.01, d: 1 },
  ] },
  { key: 'charge', name: 'The charge (5 stages)', open: true, items: [
    { k: 'c0', l: 'Entering', t: 'range', min: 0, max: 1, step: 0.01, d: 1 },
    { k: 'c1', l: 'Recognizing', t: 'range', min: 0, max: 1, step: 0.01, d: 1 },
    { k: 'c2', l: 'Loving', t: 'range', min: 0, max: 1, step: 0.01, d: 0.82 },
    { k: 'c3', l: 'Attracting', t: 'range', min: 0, max: 1, step: 0.01, d: 0 },
    { k: 'c4', l: 'Surrounding', t: 'range', min: 0, max: 1, step: 0.01, d: 0.02 },
    { k: 'glow', l: 'Light of the charge', t: 'range', min: 0, max: 3, step: 0.01, d: 1.07 },
    { k: 'sat', l: 'Light: pastel ← → saturated', t: 'range', min: 0, max: 1, step: 0.01, d: 0.49 },
    { k: 'restStr', l: 'Uncharged: dark line strength', t: 'range', min: 0, max: 1, step: 0.01, d: 0.38 },
    { k: 'segColor', l: 'B: color of the charged segments', t: 'range', min: 0, max: 1, step: 0.01, d: 1 },
    { k: 'segFoot', l: 'B: ribbon of light at their foot', t: 'range', min: 0, max: 1, step: 0.01, d: 0.6 },
    { k: 'segSink', l: 'B: the whole ring deeper (floor + segments, mm)', t: 'range', min: -1, max: 3, step: 0.05, d: -0.65 },
    { k: 'hEmpty', l: 'B: uncharged segments (mm; − = back, + = forward)', t: 'range', min: -2.5, max: 2.5, step: 0.05, d: -1.15 },
    { k: 'hFull', l: 'B: charged segments (mm; − = back, + = forward)', t: 'range', min: -2.5, max: 2.5, step: 0.05, d: -0.45 },
  ] },
  { key: 'pieces', name: 'The pieces (colors)', open: true, items: [
    { k: 'cCara', l: 'Face', t: 'color', hex: '#ededed' },
    { k: 'cMarco', l: 'Window frame', t: 'color', hex: '#d6d6d6' },
    { k: 'cMembrana', l: 'Cradles (cups)', t: 'color', hex: '#e8ecf3' },
    { k: 'cAro', l: 'Ring around the cradle', t: 'color', hex: '#f1f0ed' },
    { k: 'cSeg', l: 'B: segments', t: 'color', hex: '#f6f4f0' },
    { k: 'cPiso', l: 'B: floor under the segments', t: 'color', hex: '#a1bde8' },
    { k: 'cCanto', l: 'Side (below the joint)', t: 'color', hex: '#e3dfd9' },
    { k: 'cEspalda', l: 'Back (set in)', t: 'color', hex: '#b9cbe6' },
    { k: 'cJunta', l: 'Joints', t: 'color', hex: '#4a4744' },
    { k: 'jointW', l: 'Joint width (mm)', t: 'range', min: 0, max: 1.5, step: 0.01, d: 0.32 },
    { k: 'jointStr', l: 'Joint strength', t: 'range', min: 0, max: 1, step: 0.01, d: 0.63 },
  ] },
  { key: 'volume', name: 'Volume without lights (baked)', items: [
    { k: 'aoStr', l: 'Occlusion (cradles, window, steps)', t: 'range', min: 0, max: 1, step: 0.01, d: 0.9 },
    { k: 'aoPow', l: 'Occlusion contrast', t: 'range', min: 0.3, max: 3, step: 0.01, d: 1.6 },
    { k: 'hemiStr', l: 'Top lighter than bottom', t: 'range', min: 0, max: 0.8, step: 0.01, d: 0.3 },
    { k: 'faceStr', l: 'Sides darker than the face', t: 'range', min: 0, max: 0.8, step: 0.01, d: 0.3 },
    { k: 'keyStr', l: 'Soft key fixed to the HUD (above-left)', t: 'range', min: 0, max: 0.8, step: 0.01, d: 0.25 },
    { k: 'shadeTint', l: 'Shade tint', t: 'color', hex: '#8a90a8' },
  ] },
  { key: 'souls', name: 'The souls (Alma\'s shader)', items: [
    { k: 'spheres', l: 'Show the souls (they come from Unreal)', t: 'bool', d: false },
    { k: 'sisterWarm', l: 'Stage data soul in warm tones', t: 'bool', d: true },
    { k: 'aSpeed', l: 'Body speed', t: 'range', min: 0, max: 2, step: 0.01, d: 0.55 },
    { k: 'aAmp', l: 'Body amplitude', t: 'range', min: 0, max: 0.3, step: 0.005, d: 0.07 },
    { k: 'aFreq', l: 'Body frequency', t: 'range', min: 0.5, max: 5, step: 0.05, d: 2.2 },
  ] },
  { key: 'sheet', name: 'The EEG window', items: [
    { k: 'cLamina', l: 'Sheet color', t: 'color', hex: '#f7f6f3' },
    { k: 'laminaA', l: 'Sheet opacity', t: 'range', min: 0, max: 1, step: 0.01, d: 0.32 },
    { k: 'eeg', l: 'Show a test EEG line (lab only)', t: 'bool', d: true },
    { k: 'cEEG', l: 'EEG line (lab only)', t: 'color', hex: '#bfd2ff' },
  ] },
  { key: 'scene', name: 'In the headset', items: [
    { k: 'bend', l: 'HUD curve toward you (HudCurve, cm)', t: 'range', min: 0, max: 120, step: 1, d: 56 },
    { k: 'bgTop', l: 'Background top', t: 'color', hex: '#1d212b' },
    { k: 'bgBot', l: 'Background bottom', t: 'color', hex: '#0f1117' },
  ] },
];

export function defaults() {
  const o = {};
  for (const g of GROUPS) for (const it of g.items) o[it.k] = it.t === 'color' ? hexToLin(it.hex) : it.d;
  return o;
}

// Alma (Beltrán's settings, alma-lab 2026-11-21): linear colors
export const ALMA_BLUE = [[0.665, 0.776, 1.0], [0.275, 0.434, 0.855], [0.076, 0.102, 0.584], [0.258, 0.202, 0.871],
  [0.716, 0.831, 1.0], [0.658, 0.776, 1.0], [0.188, 0.227, 0.631]];
export const ALMA_WARM = ['#f6eee4', '#dcc4ad', '#7d5f63', '#b98377', '#fbf3ea', '#f4ece2', '#7b6a72'].map(hexToLin);
export const ALMA = { amp: 0.12, freq: 2.2, detail: 0.73, warp: 0.05, lightAz: -69, lightEl: 28, wrap: 0.25,
  midPos: 0.55, termPos: 0.3, termWidth: 0.15, termStr: 0.45, cavity: 0.9, rimPow: 4.05, rimStr: 0.32, ambAmt: 0.12,
  sheen: 0.1, rough: 0.9, normalSoft: 0.3, shadowLift: 0.2, grain: 0.035, grainScale: 170, velvet: 1 };
