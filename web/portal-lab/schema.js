// schema.js — Portal Lab knobs. Colors: hex (sRGB). `geo: 1` rebuilds the mesh.
import { hexToLin } from '../alma-lab/schema.js';

export const GROUPS = [
  { key: 'form', name: 'The frame', open: true, items: [
    { k: 'diam', l: 'Outer diameter (m)', t: 'range', min: 2, max: 3.2, step: 0.01, d: 2.5, geo: 1 },
    { k: 'width', l: 'Frame width (m)', t: 'range', min: 0.08, max: 0.6, step: 0.005, d: 0.22, geo: 1 },
    { k: 'depthFront', l: 'Frame depth, white part (m)', t: 'range', min: 0.04, max: 0.4, step: 0.005, d: 0.12, geo: 1 },
    { k: 'jointZ', l: 'Joint on the side, from the face (m)', t: 'range', min: 0.02, max: 0.3, step: 0.005, d: 0.07, geo: 1 },
    { k: 'depthBack', l: 'Back (pale) down to (m)', t: 'range', min: 0.06, max: 0.8, step: 0.005, d: 0.26, geo: 1 },
    { k: 'inset', l: 'Back set in (m)', t: 'range', min: 0.005, max: 0.15, step: 0.001, d: 0.035, geo: 1 },
    { k: 'edgeR', l: 'Outer edge radius (m)', t: 'range', min: 0.005, max: 0.15, step: 0.001, d: 0.05, geo: 1 },
    { k: 'lipR', l: 'Inner lip radius (m)', t: 'range', min: 0.005, max: 0.15, step: 0.001, d: 0.04, geo: 1 },
    { k: 'dome', l: 'Face crown (m)', t: 'range', min: 0, max: 0.05, step: 0.001, d: 0.008, geo: 1 },
    { k: 'pieces', l: 'Pieces (radial cuts)', t: 'range', min: 1, max: 12, step: 1, d: 6, geo: 1 },
    { k: 'cutW', l: 'Cut line width (mm)', t: 'range', min: 0, max: 8, step: 0.1, d: 2.5, geo: 1 },
  ] },
  { key: 'bowl', name: 'The concave surface', open: true, items: [
    { k: 'bowlShape', l: 'Shape', t: 'select', opts: [['hollow', 'Hollow: curves inward, you go in'], ['dish', 'Dish (shallow)']], d: 'hollow', geo: 1 },
    { k: 'throat', l: 'Throat depth (m)', t: 'range', min: 0.02, max: 0.6, step: 0.005, d: 0.12, geo: 1 },
    { k: 'fillet', l: 'Throat → bowl fillet (m)', t: 'range', min: 0.01, max: 0.3, step: 0.005, d: 0.08, geo: 1 },
    { k: 'bowlDepth', l: 'Bowl depth (m)', t: 'range', min: 0.05, max: 2.4, step: 0.01, d: 1.35, geo: 1 },
    { k: 'terraces', l: 'Terraces (0 = smooth)', t: 'range', min: 0, max: 12, step: 1, d: 0, geo: 1 },
    { k: 'shell', l: 'Shell behind the bowl (m)', t: 'range', min: 0.01, max: 0.3, step: 0.005, d: 0.05, geo: 1 },
    { k: 'cCuencoRim', l: 'The bowl at its rim', t: 'color', hex: '#a9b6cf' },
    { k: 'bowlPow', l: 'Rim → center gradient (higher = darker longer)', t: 'range', min: 0.2, max: 4, step: 0.01, d: 1.1 },
    { k: 'bowlGraze', l: 'Grazing angles darker', t: 'range', min: 0, max: 0.8, step: 0.01, d: 0.35 },
    { k: 'glowRest', l: 'Light of the bowl at rest', t: 'range', min: 0, max: 1, step: 0.01, d: 0.12 },
    { k: 'glowCenter', l: 'Brighter toward its center', t: 'range', min: 0, max: 1, step: 0.01, d: 0.55 },
  ] },
  { key: 'enter', name: 'Entering (fade to white)', open: true, items: [
    { k: 'enterTime', l: 'Walk in (s)', t: 'range', min: 1, max: 12, step: 0.1, d: 5 },
    { k: 'startDist', l: 'Start distance (m)', t: 'range', min: 1, max: 8, step: 0.1, d: 3.6 },
    { k: 'glowMax', l: 'Light of the bowl when you are in', t: 'range', min: 0, max: 1.5, step: 0.01, d: 1 },
    { k: 'fadeStart', l: 'Fade to white starts at (0..1 of the walk)', t: 'range', min: 0.2, max: 0.98, step: 0.01, d: 0.68 },
    { k: 'fov', l: 'Field of view (deg)', t: 'range', min: 30, max: 100, step: 1, d: 70 },
  ] },
  { key: 'pieces', name: 'Colors', items: [
    { k: 'cCara', l: 'Face (white)', t: 'color', hex: '#ededed' },
    { k: 'cCanto', l: 'Side below the joint', t: 'color', hex: '#e3dfd9' },
    { k: 'cEspalda', l: 'Back (set in)', t: 'color', hex: '#b9cbe6' },
    { k: 'cGarganta', l: 'Throat', t: 'color', hex: '#e8ecf3' },
    { k: 'cCuenco', l: 'The bowl (milky)', t: 'color', hex: '#e7ecf6' },
    { k: 'cGlow', l: 'The bowl\'s light', t: 'color', hex: '#ffffff' },
    { k: 'cJunta', l: 'Joints', t: 'color', hex: '#4a4744' },
    { k: 'jointW', l: 'Joint width (mm)', t: 'range', min: 0, max: 10, step: 0.1, d: 3 },
    { k: 'jointStr', l: 'Joint strength', t: 'range', min: 0, max: 1, step: 0.01, d: 0.6 },
  ] },
  { key: 'volume', name: 'Volume without lights (baked)', items: [
    { k: 'aoStr', l: 'Occlusion (throat, bowl)', t: 'range', min: 0, max: 1, step: 0.01, d: 0.7 },
    { k: 'aoPow', l: 'Occlusion contrast', t: 'range', min: 0.3, max: 3, step: 0.01, d: 1.2 },
    { k: 'hemiStr', l: 'Top lighter than bottom', t: 'range', min: 0, max: 0.8, step: 0.01, d: 0.25 },
    { k: 'faceStr', l: 'Sides darker than the face', t: 'range', min: 0, max: 0.8, step: 0.01, d: 0.3 },
    { k: 'keyStr', l: 'Soft key fixed to the portal (above-left)', t: 'range', min: 0, max: 0.8, step: 0.01, d: 0.25 },
    { k: 'shadeTint', l: 'Shade tint', t: 'color', hex: '#8a90a8' },
    { k: 'bgTop', l: 'Background top', t: 'color', hex: '#1d212b' },
    { k: 'bgBot', l: 'Background bottom', t: 'color', hex: '#0f1117' },
  ] },
  { key: 'mesh', name: 'Mesh', items: [
    { k: 'cols', l: 'Columns around (lab)', t: 'range', min: 64, max: 512, step: 8, d: 256, geo: 1 },
  ] },
];

export function defaults() {
  const o = {};
  for (const g of GROUPS) for (const it of g.items) o[it.k] = it.t === 'color' ? hexToLin(it.hex) : it.d;
  return o;
}
export const GEO_KEYS = new Set(GROUPS.flatMap(g => g.items.filter(it => it.geo).map(it => it.k)));
