// schema.js — Hall Lab knobs (meters). Colors: hex (sRGB). `geo: 1` rebuilds the room.
// Each VERSION keeps its own values (defaults below + VERSION_DEFAULTS).
import { hexToLin } from '../alma-lab/schema.js';

export const GROUPS = [
  { key: 'show', name: 'The moment', open: true, items: [
    { k: 'baseTime', l: 'Base appears / leaves in (s)', t: 'range', min: 0.4, max: 4, step: 0.05, d: 1.4 },
    { k: 'portalTime', l: 'Portal assembles in (s)', t: 'range', min: 0.6, max: 6, step: 0.05, d: 2.2 },
    { k: 'enterTime', l: 'Walk into the portal (s)', t: 'range', min: 1, max: 12, step: 0.1, d: 5 },
    { k: 'fadeStart', l: 'Fade to white starts at (0..1 of the walk)', t: 'range', min: 0.2, max: 0.98, step: 0.01, d: 0.66 },
    { k: 'fov', l: 'Field of view (deg)', t: 'range', min: 40, max: 110, step: 1, d: 80 },
  ] },
  { key: 'room', name: 'The room', open: true, items: [
    { k: 'roomR', l: 'Radius (m)', t: 'range', min: 4, max: 12, step: 0.05, d: 8, geo: 1 },
    { k: 'wallTop', l: 'Wall height (m)', t: 'range', min: 2.4, max: 7, step: 0.05, d: 3.8, geo: 1 },
    { k: 'apex', l: 'Vault up to the oculus (m)', t: 'range', min: 3.5, max: 10, step: 0.05, d: 6.5, geo: 1 },
    { k: 'oculusR', l: 'Oculus radius (m)', t: 'range', min: 0.8, max: 4, step: 0.05, d: 2.5, geo: 1 },
    { k: 'rimH', l: 'Oculus rim height (m)', t: 'range', min: 0.2, max: 2, step: 0.05, d: 1, geo: 1 },
    { k: 'cove', l: 'Floor → wall cove radius (m)', t: 'range', min: 0.05, max: 2.5, step: 0.01, d: 0.25, geo: 1 },
    { k: 'doorR', l: 'Door radius (m)', t: 'range', min: 0.8, max: 2.2, step: 0.01, d: 1.6, geo: 1 },
    { k: 'doorY', l: 'Door center height (m)', t: 'range', min: 1, max: 3, step: 0.01, d: 1.95, geo: 1 },
    { k: 'frameW', l: 'Door frame width (m, 0 = none)', t: 'range', min: 0, max: 0.2, step: 0.005, d: 0.07, geo: 1 },
    { k: 'frameH', l: 'Door frame, proud of the wall (m)', t: 'range', min: 0.004, max: 0.06, step: 0.001, d: 0.022, geo: 1 },
    { k: 'cols', l: 'Columns around (lab)', t: 'range', min: 96, max: 384, step: 8, d: 256, geo: 1 },
  ] },
  { key: 'floor', name: 'The floor', items: [
    { k: 'floorStart', l: 'Inner floor / first ring radius (m)', t: 'range', min: 0.8, max: 5, step: 0.05, d: 1.9, geo: 1 },
    { k: 'floorRings', l: 'Rings on the floor', t: 'range', min: 0, max: 8, step: 1, d: 3, geo: 1 },
    { k: 'channelR', l: 'Set-in channel around the base: radius (0 = none)', t: 'range', min: 0, max: 5, step: 0.05, d: 0, geo: 1 },
    { k: 'channelW', l: 'Channel width (m)', t: 'range', min: 0.04, max: 0.8, step: 0.01, d: 0.24, geo: 1 },
    { k: 'channelD', l: 'Channel depth (m)', t: 'range', min: 0.01, max: 0.3, step: 0.005, d: 0.05, geo: 1 },
  ] },
  { key: 'bench', name: 'Bench all around', items: [
    { k: 'benchH', l: 'Bench height (m, 0 = none)', t: 'range', min: 0, max: 0.8, step: 0.01, d: 0.45, geo: 1 },
    { k: 'benchD', l: 'Bench depth (m)', t: 'range', min: 0.2, max: 1.2, step: 0.01, d: 0.55, geo: 1 },
    { k: 'benchBevel', l: 'Its edge: bevel (m)', t: 'range', min: 0, max: 0.12, step: 0.005, d: 0.035, geo: 1 },
    { k: 'benchLineOn', l: 'Its edge: a fine line marks the canto', t: 'bool', d: true, geo: 1 },
    { k: 'benchLinePos', l: 'The line, where', t: 'select', d: 'top', opts: [['top', 'Where the seat starts (top of the bevel)'], ['mid', 'On the round'], ['front', 'Where the front starts']], geo: 1 },
  ] },
  { key: 'scene', name: 'You and what is in the room', open: true, items: [
    { k: 'eyeH', l: 'Your eyes: height (m; seated ≈ 1.2, standing ≈ 1.65)', t: 'range', min: 0.6, max: 2.1, step: 0.01, d: 1.2 },
    { k: 'seatZ', l: 'Where you appear: from the center toward the door (m)', t: 'range', min: -6, max: 6, step: 0.01, d: 2.6 },
    { k: 'showHead', l: 'Show where your head is (never in VR; drag it with the gizmo)', t: 'bool', d: true },
    { k: 'showAlma', l: 'Alma, over the base', t: 'bool', d: true },
    { k: 'almaX', l: 'Alma: to the side (m)', t: 'range', min: -6, max: 6, step: 0.01, d: 0 },
    { k: 'almaY', l: 'Alma: height of her center (m)', t: 'range', min: 0.3, max: 5, step: 0.01, d: 1.45 },
    { k: 'almaZ', l: 'Alma: toward the front (m; 0 = over the base)', t: 'range', min: -6, max: 6, step: 0.01, d: 0 },
    { k: 'almaSize', l: 'Alma: diameter (m)', t: 'range', min: 0.2, max: 4, step: 0.01, d: 0.8 },
    { k: 'showScan', l: 'The hand-scan platform, in front of the seat', t: 'bool', d: true },
    { k: 'scanY', l: 'Platform: height (m)', t: 'range', min: 0.2, max: 2.5, step: 0.01, d: 0.78 },
    { k: 'scanD', l: 'Platform: from the seat, forward (m)', t: 'range', min: -3, max: 9, step: 0.01, d: 0.45 },
    { k: 'scanX', l: 'Platform: to the side (m)', t: 'range', min: -6, max: 6, step: 0.01, d: 0 },
    { k: 'scanYaw', l: 'Platform: it turns (deg; 0 faces the seat)', t: 'range', min: -180, max: 180, step: 1, d: 0 },
    { k: 'scanTilt', l: 'Platform: tilt toward you (deg)', t: 'range', min: 0, max: 60, step: 0.5, d: 18.5 },
    { k: 'xrScale', l: 'Headset (WebXR): resolution (x the headset)', t: 'range', min: 0.4, max: 1.2, step: 0.05, d: 0.8 },
    { k: 'showPortal', l: 'The portal, assembled', t: 'bool', d: true },
  ] },
  { key: 'base', name: 'The base', items: [
    { k: 'baseDesign', l: 'Design', t: 'select', d: 'layers', opts: [['layers', 'Layers: ring, nest and plate (new)'], ['classic', 'Classic (as it was)']] },
    { k: 'baseMove', l: 'It turns and breathes (a baked loop)', t: 'bool', d: true },
    { k: 'baseLoop', l: 'One loop (s)', t: 'range', min: 12, max: 120, step: 1, d: 48 },
    { k: 'baseTilt', l: 'Plate tilt (deg)', t: 'range', min: 0, max: 12, step: 0.1, d: 5 },
    { k: 'basePieces', l: 'Ring pieces', t: 'range', min: 3, max: 16, step: 1, d: 8 },
    { k: 'baseTwist', l: 'Its joints turn by (deg)', t: 'range', min: 0, max: 60, step: 1, d: 24 },
    { k: 'baseBreath', l: 'The plate breathes (mm)', t: 'range', min: 0, max: 15, step: 0.5, d: 5 },
    { k: 'baseJoint', l: 'Joint width (mm)', t: 'range', min: 1, max: 8, step: 0.5, d: 3 },
  ] },
  { key: 'plates2', name: 'Plates (like the first Hall)', open: true, items: [
    { k: 'plateMode', l: 'Rounded plates (instead of plain lines)', t: 'bool', d: false },
    { k: 'plateM0', l: 'Plates around the center (then ×2, ×4…)', t: 'range', min: 1, max: 12, step: 1, d: 5, geo: 1 },
    { k: 'plateW', l: 'Plate width, about (m)', t: 'range', min: 0.8, max: 5, step: 0.05, d: 2, geo: 1 },
    { k: 'plateGap', l: 'Gap between plates (cm)', t: 'range', min: 0, max: 30, step: 0.5, d: 8 },
    { k: 'plateRad', l: 'Plate corner radius (m)', t: 'range', min: 0, max: 1.2, step: 0.01, d: 0.3 },
    { k: 'gapFill', l: 'The gap shows the set-in color', t: 'range', min: 0, max: 1, step: 0.01, d: 0.55 },
  ] },
  { key: 'plates', name: 'Joints (like the objects)', open: true, items: [
    { k: 'mFloor', l: 'Meridians on the floor (0 = none)', t: 'range', min: 0, max: 64, step: 1, d: 28 },
    { k: 'mWall', l: 'Meridians on the wall', t: 'range', min: 0, max: 64, step: 1, d: 28 },
    { k: 'mVault', l: 'Meridians on the vault', t: 'range', min: 0, max: 64, step: 1, d: 14 },
    { k: 'stagger', l: 'Stagger the joints row by row (like stone)', t: 'bool', d: false },
    { k: 'vaultRings', l: 'Rings on the vault', t: 'range', min: 0, max: 8, step: 1, d: 3, geo: 1 },
    { k: 'doorMargin', l: 'Free band around the door (m)', t: 'range', min: 0.1, max: 1.2, step: 0.01, d: 0.45 },
    { k: 'jointW', l: 'Joint width (mm)', t: 'range', min: 1, max: 30, step: 0.5, d: 9 },
    { k: 'jointStr', l: 'Joint strength', t: 'range', min: 0, max: 1, step: 0.01, d: 0.32 },
    { k: 'cJoint', l: 'Joint color', t: 'color', hex: '#7b8292' },
    { k: 'plateVar', l: 'Plates: each a hair different', t: 'range', min: 0, max: 0.08, step: 0.001, d: 0.012 },
  ] },
  { key: 'light', name: 'Light (white and cool, no lamps)', items: [
    { k: 'amb', l: 'The room bathed in light', t: 'range', min: 0, max: 1, step: 0.01, d: 0.55 },
    { k: 'skyGain', l: 'Light from the oculus', t: 'range', min: 0, max: 4, step: 0.01, d: 2.2 },
    { k: 'pool', l: 'Pool of light on the floor', t: 'range', min: 0, max: 1, step: 0.01, d: 0.45 },
    { k: 'beamA', l: 'The beam (density)', t: 'range', min: 0, max: 0.6, step: 0.005, d: 0.22 },
    { k: 'beamSpread', l: 'Beam wider than the oculus', t: 'range', min: -0.3, max: 0.6, step: 0.01, d: 0.05, geo: 1 },
    { k: 'aoStr', l: 'Coves and corners darker', t: 'range', min: 0, max: 1, step: 0.01, d: 0.8 },
    { k: 'hemiStr', l: 'Top lighter than bottom', t: 'range', min: 0, max: 0.6, step: 0.01, d: 0.12 },
    { k: 'baseShadow', l: 'The base sits (contact shade)', t: 'range', min: 0, max: 0.5, step: 0.01, d: 0.12 },
    { k: 'shadeTint', l: 'Shade tint (cool)', t: 'color', hex: '#97a1b8' },
  ] },
  { key: 'ambience', name: 'Ambience (dust, haze)', open: true, items: [
    { k: 'motes', l: 'Dust motes in the room', t: 'range', min: 0, max: 6000, step: 50, d: 2200 },
    { k: 'beamMotes', l: 'Dust motes in the beam', t: 'range', min: 0, max: 3000, step: 50, d: 900 },
    { k: 'moteSize', l: 'Mote size (cm)', t: 'range', min: 0.2, max: 3, step: 0.05, d: 1.0 },
    { k: 'bokeh', l: 'Close motes out of focus (depth)', t: 'range', min: 0, max: 1, step: 0.01, d: 0.6 },
    { k: 'moteAlpha', l: 'Mote opacity', t: 'range', min: 0, max: 1, step: 0.01, d: 0.75 },
    { k: 'moteSpeed', l: 'Drift speed', t: 'range', min: 0, max: 3, step: 0.01, d: 1 },
    { k: 'moteRise', l: 'Rise (m/s, negative sinks)', t: 'range', min: -0.06, max: 0.06, step: 0.001, d: 0.012 },
    { k: 'beamGlow', l: 'Motes in the beam catch the light (x)', t: 'range', min: 1, max: 6, step: 0.05, d: 3 },
    { k: 'cMote', l: 'Mote color', t: 'color', hex: '#f8fbff' },
    { k: 'haze', l: 'Haze with distance (depth)', t: 'range', min: 0, max: 0.6, step: 0.01, d: 0.14 },
    { k: 'hazeDist', l: 'Haze distance (m)', t: 'range', min: 2, max: 40, step: 0.5, d: 12 },
    { k: 'cHaze', l: 'Haze color', t: 'color', hex: '#eef2f8' },
  ] },
  { key: 'entrance', name: 'The entrance outside (the switch)', items: [
    { k: 'entOn', l: 'Show the entrance', t: 'bool', d: true },
    { k: 'entFrame', l: 'Frame around the door (m)', t: 'range', min: 0.15, max: 1, step: 0.01, d: 0.36, geo: 1 },
    { k: 'entLen', l: 'Length to the right (m)', t: 'range', min: 3, max: 12, step: 0.05, d: 7.2, geo: 1 },
    { k: 'entDepth', l: 'Stands out of the building (m)', t: 'range', min: 0.3, max: 2, step: 0.01, d: 0.9, geo: 1 },
    { k: 'entRecess', l: 'Door set back from the face (m)', t: 'range', min: 0.1, max: 0.8, step: 0.01, d: 0.3, geo: 1 },
    { k: 'entPieces', l: 'Pieces around the door', t: 'range', min: 1, max: 12, step: 1, d: 6 },
    { k: 'entPlates', l: 'Plates along the body', t: 'range', min: 1, max: 6, step: 1, d: 1 },
    { k: 'doorTime', l: 'Door slides open in (s)', t: 'range', min: 0.5, max: 6, step: 0.05, d: 2.4 },
    { k: 'titleSize', l: 'Title: letter height (m)', t: 'range', min: 0.15, max: 0.8, step: 0.01, d: 0.34, title: 1 },
    { k: 'titleTrack', l: 'Title: letter spacing', t: 'range', min: 0, max: 0.6, step: 0.01, d: 0.14, title: 1 },
    { k: 'titleGap', l: 'Title: distance from the door ring (m)', t: 'range', min: 0, max: 3, step: 0.01, d: 0.75 },
    { k: 'cTitle', l: 'Title: color', t: 'color', hex: '#4b505c' },
    { k: 'titleStr', l: 'Title: strength', t: 'range', min: 0, max: 1, step: 0.01, d: 0.85 },
    { k: 'extKey', l: 'Soft key on the object (outside)', t: 'range', min: 0, max: 0.8, step: 0.01, d: 0.3 },
    { k: 'cGround', l: 'Ground outside (= the void: no horizon)', t: 'color', hex: '#06070a' },
    { k: 'poolI', l: 'Pool of light from the door', t: 'range', min: 0, max: 1, step: 0.01, d: 0.11 },
    { k: 'poolSpread', l: 'Pool spread (m)', t: 'range', min: 0.5, max: 8, step: 0.05, d: 2.4 },
  ] },
  { key: 'colors', name: 'Colors', items: [
    { k: 'cFloor', l: 'Floor', t: 'color', hex: '#e3e7ee' },
    { k: 'cWall', l: 'Wall', t: 'color', hex: '#eef1f6' },
    { k: 'cVault', l: 'Vault', t: 'color', hex: '#f2f4f8' },
    { k: 'cRim', l: 'Oculus rim', t: 'color', hex: '#fbfcfe' },
    { k: 'cSetIn', l: 'Set-in parts (the line of shadow)', t: 'color', hex: '#cbd6e8' },
    { k: 'cReveal', l: 'Door reveal', t: 'color', hex: '#dde3ec' },
    { k: 'cGlass', l: 'Door (frosted)', t: 'color', hex: '#f6f9fd' },
    { k: 'cSky', l: 'Sky in the oculus', t: 'color', hex: '#f4f8ff' },
    { k: 'cBeam', l: 'Beam', t: 'color', hex: '#f2f6ff' },
    { k: 'cBase', l: 'The base', t: 'color', hex: '#f2f1ee' },
    { k: 'bgCol', l: 'Outside (through the door)', t: 'color', hex: '#f3f6fa' },
  ] },
  { key: 'portal', name: 'The portal in the hall', items: [
    { k: 'pDist', l: 'Where: away from the center, toward the front (m)', t: 'range', min: -6, max: 7, step: 0.05, d: 4.4 },
    { k: 'pX', l: 'Where: to the side (m)', t: 'range', min: -6, max: 6, step: 0.05, d: 0 },
    { k: 'pY', l: 'Center height (m)', t: 'range', min: 1.25, max: 4, step: 0.01, d: 1.45 },
    { k: 'pYaw', l: 'It turns (deg; 0 faces the seat)', t: 'range', min: -180, max: 180, step: 1, d: 0 },
    { k: 'pFrameW', l: 'Its frame: width (m)', t: 'range', min: 0.06, max: 0.6, step: 0.005, d: 0.22, geo: 1 },
    { k: 'pFrameT', l: 'Its frame: thickness, front to back (m)', t: 'range', min: 0.06, max: 0.8, step: 0.005, d: 0.26, geo: 1 },
  ] },
];

// what makes each version (applied over the defaults; colors as hex)
export const VERSION_DEFAULTS = {
  A: { amb: 0.5, beamA: 0.26 },
  B: {   // Beltrán's values in Chrome, 24-11 (his presets 'NewTest', 'TestNuevoooooo'; then his values in the Quest's browser)
    baseTime: 1.4, portalTime: 2.2, enterTime: 5, fadeStart: 0.66, fov: 80, roomR: 9.35, wallTop: 3.6, apex: 3.5,
    oculusR: 2.1, rimH: 0.35, cove: 0.65, doorR: 1.45, doorY: 1.8, frameW: 0.075, frameH: 0.041, cols: 144,
    floorStart: 1.1, floorRings: 2, channelR: 0, channelW: 0.04, channelD: 0.01, benchH: 0.19, benchD: 0.49,
    benchBevel: 0.025, benchLineOn: true, benchLinePos: 'top', eyeH: 1.57, showHead: true, showAlma: true, almaX: 0,
    almaY: 1.8, almaZ: 0, almaSize: 1.5, showScan: true, scanY: 1.13, scanD: 0.32, scanX: 0, scanYaw: 0,
    scanTilt: 18.5, xrScale: 1.2, showPortal: false, baseDesign: 'layers', baseMove: true, baseLoop: 24, baseTilt: 2.8,
    basePieces: 5, baseTwist: 0, baseBreath: 6, baseJoint: 3, plateMode: true, plateM0: 3, plateW: 4.55, plateGap: 2,
    plateRad: 0.1, gapFill: 0.71, mFloor: 0, mWall: 0, mVault: 0, stagger: false, vaultRings: 2, doorMargin: 0.25,
    jointW: 7.5, jointStr: 0.25, cJoint: '#7b8292', plateVar: 0, amb: 0.32, skyGain: 2.8, pool: 0.6, beamA: 0.3,
    beamSpread: 0.05, aoStr: 0.8, hemiStr: 0.2, baseShadow: 0.12, shadeTint: '#97a1b8', motes: 2200, beamMotes: 900,
    moteSize: 1, bokeh: 0.6, moteAlpha: 0.75, moteSpeed: 1, moteRise: 0.012, beamGlow: 3, cMote: '#f8fbff',
    haze: 0.14, hazeDist: 12, cHaze: '#eef2f8', entOn: true, entFrame: 0.17, entLen: 8, entDepth: 0.9, entRecess: 0.27,
    entPieces: 6, entPlates: 1, doorTime: 1.9, titleSize: 0.34, titleTrack: 0.14, titleGap: 0.75, cTitle: '#4b505c',
    titleStr: 0.85, extKey: 0.11, cGround: '#06070a', poolI: 0.04, poolSpread: 2.45, cFloor: '#e6eaf0',
    cWall: '#eef1f6', cVault: '#eef1f6', cRim: '#fbfcfe', cSetIn: '#cbd6e8', cReveal: '#dde3ec', cGlass: '#f6f9fd',
    cSky: '#f4f8ff', cBeam: '#f2f6ff', cBase: '#f2f1ee', bgCol: '#06070a', pDist: 2.1, pX: 0, pY: 1.8, pYaw: 0,
    seatZ: 5.39, pFrameW: 0.095, pFrameT: 0.22,
  },
  C: {
    roomR: 8, apex: 6.4, oculusR: 2.1, wallTop: 4.4, bands: 4, bandStep: 0.12, terraces: 4, floorSteps: 2, floorStepH: 0.12,
    floorStart: 3, mFloor: 0, mWall: 24, mVault: 0, stagger: true, jointStr: 0.26, plateVar: 0.01, pY: 1.6, aoStr: 0.7,
    amb: 0.45, beamA: 0.26,
    cVault: '#eef1f6',
  },
  D: {
    roomR: 8, wallTop: 3, apex: 4.6, oculusR: 1.5, cove: 0.3, doorR: 1.3, doorY: 1.55, slotY: 2.35, lightRings: 3,
    floorRings: 0, channelR: 2.5, channelW: 0.2, channelD: 0.04, mFloor: 0, mWall: 28, mVault: 0, vaultRings: 0,
    amb: 0.46, skyGain: 1.7, beamA: 0.26, jointStr: 0.26,
    cFloor: '#dde2ea', cWall: '#e6e9f0', cVault: '#e4e8ee', cSetIn: '#c9d4e6',
  },
};

const ITEMS = GROUPS.flatMap(g => g.items);
export function defaults(ver = 'A') {
  const o = {};
  for (const it of ITEMS) o[it.k] = it.t === 'color' ? hexToLin(it.hex) : it.d;
  const vd = VERSION_DEFAULTS[ver] || {};
  for (const [k, v] of Object.entries(vd)) {
    const it = ITEMS.find(x => x.k === k);
    o[k] = it && it.t === 'color' ? hexToLin(v) : v;
  }
  o.ver = ver;
  return o;
}
export const GEO_KEYS = new Set(ITEMS.filter(it => it.geo).map(it => it.k));
export const MOTE_KEYS = new Set(['motes', 'beamMotes']);
export const TITLE_KEYS = new Set(ITEMS.filter(it => it.title).map(it => it.k));
