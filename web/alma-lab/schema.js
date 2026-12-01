// schema.js — every knob of the Alma lab: proposals, parameter groups, defaults, presets.
// Colors are written here as sRGB hex (what the color picker shows) and stored LINEAR at runtime
// (what an Unreal material Vector Parameter takes). "ue" = the matching Unreal name when there is one.

export const PROPOSALS = [
  { id: 0, key: 'current', name: 'Current', sub: 'M_Alma today',
    blurb: 'The material as it is in Unreal: unlit, translucent, fresnel rim + edge, three sines in World Position Offset. The normals never follow the deformation, so the shape only shows on the outline; the low core opacity lets the background and the aura show through.' },
  { id: 1, key: 'membrane', name: 'A · Membrane', sub: 'she speaks through her skin',
    blurb: 'Matte body. Every syllable sends a ripple across the skin from the point that faces you, the face toward you swells while she talks, and sibilants make a fine shiver. The voice lightens her from inside.' },
  { id: 2, key: 'chorus', name: 'B · Chorus', sub: 'the voice has colors',
    blurb: 'Matte body shaped by the spectrum: lows swell the volume, mids push big slow lobes that turn, highs raise a fine grain. The shadows take the color of the voice (deep blue, lilac, aqua).' },
  { id: 3, key: 'contour', name: 'C · Contour', sub: 'the voice ring, in 3D',
    blurb: 'The face toward you stays calm and smooth; the outline carries the voice. The last two seconds of the waveform run around her silhouette, like the voice rings of AI agents, with a soft ring of colored air behind her.' },
];

// Points where she can appear / travel to (web axes: x right, y up, -z forward; viewer seated at 0,1.2,0).
// "Front" and "Side" are the Obra offsets of sc<K>_alma_in (220,0,125) and sc<K>_alma_side (140,-300,140).
export const POINTS = [
  { key: 'front', name: 'Front', pos: [0, 1.25, -2.2], scale: 1.0 },
  { key: 'left', name: 'Left', pos: [-1.15, 1.35, -2.05], scale: 0.85 },
  { key: 'right', name: 'Right', pos: [1.15, 1.35, -2.05], scale: 0.85 },
  { key: 'high', name: 'High', pos: [0, 2.05, -2.6], scale: 0.9 },
  { key: 'close', name: 'Close', pos: [0, 1.17, -1.3], scale: 0.6 },
  { key: 'side', name: 'Side (Obra)', pos: [-3.0, 1.4, -1.4], scale: 0.6 },
];

export const IN_STYLES = [
  { key: 'bloom', name: 'Bloom', sfx: 'Alma_In_Bloom_t1', tip: 'grows from a seed with an elastic overshoot; the skin is excited and settles' },
  { key: 'drop', name: 'Drop', sfx: 'Alma_In_Drop_t1', tip: 'condenses above like a drop, falls into place, squashes and wobbles' },
  { key: 'gather', name: 'Gather', sfx: 'Alma_In_Gather_t1', tip: 'motes converge from the air and become her body' },
  { key: 'unfold', name: 'Unfold', sfx: 'Alma_In_Bloom_t2', tip: 'opens from a flat lens into a sphere' },
  { key: 'linear', name: 'Current (linear scale)', sfx: 'Alma_In_Bloom_t2', tip: 'what BP_Alma_SC does now: scale 0 → Size, constant speed' },
];
export const OUT_STYLES = [
  { key: 'exhale', name: 'Exhale', sfx: 'Alma_Out_Exhale_t1', tip: 'a small inhale (anticipation), then she folds into a point' },
  { key: 'implode', name: 'Implode', sfx: 'Alma_Out_Implode_t1', tip: 'quick suction inward with a twist' },
  { key: 'scatter', name: 'Scatter', sfx: 'Alma_Out_Scatter_t1', tip: 'she dissolves into motes that drift away' },
  { key: 'rise', name: 'Rise', sfx: 'Alma_Out_Exhale_t2', tip: 'stretches upward like a drop falling up, and fades' },
  { key: 'linear', name: 'Current (linear scale)', sfx: 'Alma_Out_Exhale_t2', tip: 'what BP_Alma_SC does now: Size → 0, constant speed' },
];
export const MOVE_STYLES = [
  { key: 'glide', name: 'Glide', sfx: 'Alma_Move_Glide_t1', tip: 'eased travel; she stretches with her speed and jiggles when she stops' },
  { key: 'arc', name: 'Arc', sfx: 'Alma_Move_Arc_t1', tip: 'a soft arc up and over, with the same stretch' },
  { key: 'fold', name: 'Fold', sfx: 'Alma_Move_Fold_t1', tip: 'folds into a seed, flies, blooms again at the point' },
  { key: 'linear', name: 'Current (ease in-out)', sfx: 'Alma_Move_Glide_t2', tip: 'what BP_Alma_SC does now: EaseInOut, no body reaction' },
];

// ---- per-proposal parameters ------------------------------------------------------------------
// t: range | color | bool | select ; m: proposals where it shows (default: 1,2,3)
const NEW = [1, 2, 3];
export const GROUPS = [
  { key: 'body', name: 'Body and shape', m: NEW, open: true, items: [
    { k: 'size', l: 'Size (diameter, m)', t: 'range', min: 0.2, max: 1.6, step: 0.01, d: 0.8, ue: 'Size' },
    { k: 'mesh', l: 'Mesh (icosphere level)', t: 'select', opts: [[4, '4 · 2.6k verts (SM_AlmaSphere)'], [5, '5 · 10k verts'], [6, '6 · 41k verts']], d: 5 },
    { k: 'shapeAmp', l: 'Deformation', t: 'range', min: 0, max: 0.4, step: 0.005, d: 0.11, ue: 'ShapeAmp' },
    { k: 'shapeFreq', l: 'Lobe size (freq)', t: 'range', min: 0.3, max: 6, step: 0.05, d: 1.7, ue: 'ShapeFreq' },
    { k: 'shapeSpeed', l: 'Speed', t: 'range', min: 0, max: 2, step: 0.01, d: 0.3, ue: 'ShapeSpeed' },
    { k: 'detail', l: 'Detail octave', t: 'range', min: 0, max: 1, step: 0.01, d: 0.3, ue: 'ShapeDetail' },
    { k: 'warp', l: 'Organic warp', t: 'range', min: 0, max: 1, step: 0.01, d: 0.25, ue: 'ShapeWarp' },
    { k: 'seed', l: 'Seed', t: 'range', min: 0, max: 10, step: 0.01, d: 0, ue: 'PhaseSeed' },
    { k: 'floatAmt', l: 'Float (cm)', t: 'range', min: 0, max: 12, step: 0.1, d: 2.5, ue: 'FloatAmount' },
    { k: 'floatSpeed', l: 'Float speed', t: 'range', min: 0, max: 1.5, step: 0.01, d: 0.3, ue: 'FloatSpeed' },
    { k: 'rotAmt', l: 'Sway (deg)', t: 'range', min: 0, max: 25, step: 0.5, d: 7, ue: 'RotAmount' },
    { k: 'rotSpeed', l: 'Sway speed', t: 'range', min: 0, max: 1.5, step: 0.01, d: 0.2, ue: 'RotSpeed' },
  ] },
  { key: 'surface', name: 'Surface (matte light)', m: NEW, open: true, items: [
    { k: 'cLight', l: 'Lit color', t: 'color', d: '#d5e4ff', ue: 'ColLight' },
    { k: 'cMid', l: 'Mid color', t: 'color', d: '#8fb0ee', ue: 'ColMid' },
    { k: 'cShadow', l: 'Shadow color', t: 'color', d: '#4e5ac9', ue: 'ColShadow' },
    { k: 'cTerm', l: 'Terminator band', t: 'color', d: '#8b7cf0', ue: 'ColTerminator' },
    { k: 'cRim', l: 'Rim color', t: 'color', d: '#dcebff', ue: 'ColRim' },
    { k: 'cAmbTop', l: 'Sky fill', t: 'color', d: '#d4e4ff', ue: 'ColAmbTop' },
    { k: 'cAmbBot', l: 'Ground fill', t: 'color', d: '#7883d0', ue: 'ColAmbBottom' },
    { k: 'lightAz', l: 'Light azimuth', t: 'range', min: -180, max: 180, step: 1, d: -68, ue: 'LightDir' },
    { k: 'lightEl', l: 'Light elevation', t: 'range', min: -40, max: 89, step: 1, d: 36, ue: 'LightDir' },
    { k: 'wrap', l: 'Light wrap (softness)', t: 'range', min: 0, max: 1, step: 0.01, d: 0.38, ue: 'LightWrap' },
    { k: 'midPos', l: 'Mid tone position', t: 'range', min: 0.05, max: 0.95, step: 0.01, d: 0.55, ue: 'RampMid' },
    { k: 'termPos', l: 'Terminator position', t: 'range', min: 0, max: 1, step: 0.01, d: 0.3, ue: 'TermPos' },
    { k: 'termWidth', l: 'Terminator width', t: 'range', min: 0.02, max: 0.5, step: 0.01, d: 0.15, ue: 'TermWidth' },
    { k: 'termStr', l: 'Terminator strength', t: 'range', min: 0, max: 1, step: 0.01, d: 0.45, ue: 'TermStrength' },
    { k: 'cavity', l: 'Cavity shading', t: 'range', min: 0, max: 2, step: 0.01, d: 0.9, ue: 'Cavity' },
    { k: 'rimPow', l: 'Rim width (power)', t: 'range', min: 0.5, max: 8, step: 0.05, d: 2.4, ue: 'RimPower' },
    { k: 'rimStr', l: 'Rim strength', t: 'range', min: 0, max: 1, step: 0.01, d: 0.18, ue: 'RimStrength' },
    { k: 'ambAmt', l: 'Fill amount', t: 'range', min: 0, max: 1, step: 0.01, d: 0.12, ue: 'AmbAmount' },
    { k: 'sheen', l: 'Satin sheen (gloss: keep 0 for matte)', t: 'range', min: 0, max: 0.6, step: 0.01, d: 0, ue: 'Sheen' },
    { k: 'dither', l: 'Dither (anti banding)', t: 'range', min: 0, max: 2, step: 0.1, d: 1, ue: 'DitherAmt' },
    { k: 'rough', l: 'Matte: roughness (clay, chalk)', t: 'range', min: 0, max: 1.5, step: 0.01, d: 0.9, ue: 'Roughness' },
    { k: 'normalSoft', l: 'Matte: softer light on the bumps', t: 'range', min: 0, max: 1, step: 0.01, d: 0.3, ue: 'NormalSoft' },
    { k: 'shadowLift', l: 'Matte: lift the shadows', t: 'range', min: 0, max: 1, step: 0.01, d: 0.2, ue: 'ShadowLift' },
    { k: 'velvet', l: 'Matte: velvet rim (0 = rim color)', t: 'range', min: 0, max: 1, step: 0.01, d: 1, ue: 'Velvet' },
    { k: 'grain', l: 'Matte: grain', t: 'range', min: 0, max: 0.2, step: 0.002, d: 0.035, ue: 'Grain' },
    { k: 'grainScale', l: 'Matte: grain scale', t: 'range', min: 20, max: 400, step: 1, d: 170, ue: 'GrainScale' },
  ] },
  { key: 'voice', name: 'Voice reaction', m: NEW, open: true, items: [
    { k: 'react', l: 'Overall reaction', t: 'range', min: 0, max: 2.5, step: 0.01, d: 1, ue: 'VOReact' },
    { k: 'speedBoost', l: 'Shape speeds up', t: 'range', min: 0, max: 4, step: 0.05, d: 1.4, ue: 'VOSpeedBoost' },
    { k: 'voiceTint', l: 'Inner light', t: 'range', min: 0, max: 1, step: 0.01, d: 0.26, ue: 'VOTint' },
    { k: 'cVoice', l: 'Inner light color', t: 'color', d: '#f3f7ff', ue: 'ColVoice' },
    { k: 'voiceRim', l: 'Rim grows', t: 'range', min: 0, max: 3, step: 0.05, d: 0.8, ue: 'VORim' },
    // A
    { k: 'rippleAmp', l: 'Ripple height', t: 'range', min: 0, max: 0.2, step: 0.002, d: 0.055, m: [1], ue: 'RippleAmp' },
    { k: 'rippleSpeed', l: 'Ripple speed', t: 'range', min: 0.2, max: 5, step: 0.05, d: 1.5, m: [1], ue: 'RippleSpeed' },
    { k: 'rippleWidth', l: 'Ripple width', t: 'range', min: 0.05, max: 0.8, step: 0.01, d: 0.26, m: [1], ue: 'RippleWidth' },
    { k: 'rippleDecay', l: 'Ripple fade', t: 'range', min: 0.1, max: 4, step: 0.05, d: 1.0, m: [1], ue: 'RippleDecay' },
    { k: 'frontBulge', l: 'Leans toward you', t: 'range', min: 0, max: 0.25, step: 0.002, d: 0.07, m: [1], ue: 'FrontBulge' },
    { k: 'bodySwell', l: 'Whole body swell', t: 'range', min: 0, max: 0.15, step: 0.002, d: 0.02, m: [1], ue: 'BodySwell' },
    { k: 'shiver', l: 'Sibilant shiver', t: 'range', min: 0, max: 0.05, step: 0.001, d: 0.01, m: [1], ue: 'Shiver' },
    { k: 'shiverFreq', l: 'Shiver frequency', t: 'range', min: 4, max: 50, step: 1, d: 22, m: [1], ue: 'ShiverFreq' },
    // B
    { k: 'lowSwell', l: 'Lows swell', t: 'range', min: 0, max: 0.2, step: 0.002, d: 0.05, m: [2], ue: 'LowSwell' },
    { k: 'midLobes', l: 'Mids push lobes', t: 'range', min: 0, max: 0.35, step: 0.005, d: 0.17, m: [2], ue: 'MidLobes' },
    { k: 'lobeFreq', l: 'Lobe size (freq)', t: 'range', min: 0.5, max: 6, step: 0.05, d: 2.1, m: [2], ue: 'LobeFreq' },
    { k: 'lobeSpin', l: 'Lobes turn', t: 'range', min: 0, max: 3, step: 0.05, d: 0.9, m: [2], ue: 'LobeSpin' },
    { k: 'highGrain', l: 'Highs grain', t: 'range', min: 0, max: 0.1, step: 0.001, d: 0.025, m: [2], ue: 'HighGrain' },
    { k: 'grainFreq', l: 'Grain size (freq)', t: 'range', min: 3, max: 20, step: 0.5, d: 8, m: [2], ue: 'GrainFreq' },
    { k: 'bandColor', l: 'Shadows take the voice color', t: 'range', min: 0, max: 1, step: 0.01, d: 0.85, m: [2], ue: 'BandColor' },
    { k: 'cLow', l: 'Lows color', t: 'color', d: '#3c5ce0', m: [2], ue: 'ColLow' },
    { k: 'cMidB', l: 'Mids color', t: 'color', d: '#906cec', m: [2], ue: 'ColMid2' },
    { k: 'cHigh', l: 'Highs color', t: 'color', d: '#58c0e6', m: [2], ue: 'ColHigh' },
    // C
    { k: 'rimDisp', l: 'Outline carries the voice', t: 'range', min: 0, max: 0.4, step: 0.005, d: 0.15, m: [3], ue: 'RimDisp' },
    { k: 'silPow', l: 'Outline band (power)', t: 'range', min: 0.3, max: 6, step: 0.05, d: 1.6, m: [3], ue: 'SilPower' },
    { k: 'histSpread', l: 'Waveform length', t: 'range', min: 0.2, max: 2, step: 0.01, d: 1, m: [3], ue: 'HistSpread' },
    { k: 'rimVoice', l: 'Outline swell', t: 'range', min: 0, max: 0.2, step: 0.002, d: 0.04, m: [3], ue: 'RimVoice' },
    { k: 'frontCalm', l: 'Calm face toward you', t: 'range', min: 0, max: 1, step: 0.01, d: 0.65, m: [3], ue: 'FrontCalm' },
    { k: 'contourSpin', l: 'Waveform turns', t: 'range', min: -1, max: 1, step: 0.01, d: 0.12, m: [3], ue: 'ContourSpin' },
  ] },
  { key: 'effects', name: 'Effects', m: NEW, items: [
    { k: 'haloOn', l: 'Halo of colored air', t: 'bool', d: false },
    { k: 'haloSize', l: 'Halo size (× radius)', t: 'range', min: 1, max: 5, step: 0.05, d: 2.4, ue: 'HaloSize' },
    { k: 'haloAlpha', l: 'Halo opacity', t: 'range', min: 0, max: 0.6, step: 0.005, d: 0.14, ue: 'HaloAlpha' },
    { k: 'haloVoice', l: 'Halo reacts', t: 'range', min: 0, max: 3, step: 0.05, d: 1.0, ue: 'HaloVoice' },
    { k: 'haloSoft', l: 'Halo softness', t: 'range', min: 0.1, max: 1, step: 0.01, d: 0.45, ue: 'HaloSoft' },
    { k: 'haloRing', l: 'Halo as ring', t: 'range', min: 0, max: 1, step: 0.01, d: 0, ue: 'HaloRing' },
    { k: 'haloRingR', l: 'Ring radius', t: 'range', min: 0.3, max: 0.95, step: 0.01, d: 0.6, ue: 'HaloRingR' },
    { k: 'haloRingW', l: 'Ring width', t: 'range', min: 0.02, max: 0.4, step: 0.005, d: 0.09, ue: 'HaloRingW' },
    { k: 'cHalo', l: 'Halo color', t: 'color', d: '#8aa2ee', ue: 'ColHalo' },
    { k: 'glowAmt', l: 'Air glow behind her', t: 'range', min: 0, max: 1, step: 0.01, d: 0.3 },
    { k: 'glowSize', l: 'Air glow size', t: 'range', min: 0.5, max: 12, step: 0.1, d: 4 },
    { k: 'glowVoice', l: 'Air glow reacts', t: 'range', min: 0, max: 3, step: 0.05, d: 0.6 },
    { k: 'cGlow', l: 'Air glow color', t: 'color', d: '#26306a' },
  ] },
  { key: 'particles', name: 'Particles', m: NEW, open: true, items: [
    { k: 'ptMode', l: 'Particles', t: 'select', opts: [[0, 'Off'], [1, 'Breath (motes)'], [2, 'Voice shells (one per syllable)'], [3, 'Orbit swarm'], [4, 'Flow around her']], d: 2, ue: 'PartMode' },
    { k: 'ptLook', l: 'Look', t: 'select', opts: [[0, 'Soft dots'], [1, 'Matte beads (3D)'], [2, 'Streaks (threads)']], d: 1, ue: 'PartLook' },
    { k: 'moteCount', l: 'Count', t: 'range', min: 0, max: 3000, step: 10, d: 700 },
    { k: 'moteSize', l: 'Size (m)', t: 'range', min: 0.001, max: 0.03, step: 0.0005, d: 0.006, ue: 'PartSize' },
    { k: 'moteAlpha', l: 'Opacity (dots, streaks)', t: 'range', min: 0, max: 1, step: 0.01, d: 0.55, ue: 'PartAlpha' },
    { k: 'moteVoice', l: 'React to the voice', t: 'range', min: 0, max: 4, step: 0.05, d: 1.6, ue: 'PartVoice' },
    { k: 'moteSpeed', l: 'Speed', t: 'range', min: 0, max: 2, step: 0.01, d: 0.3, ue: 'PartSpeed' },
    { k: 'moteSpread', l: 'Travel (breath, flow)', t: 'range', min: 0, max: 2, step: 0.01, d: 0.6, ue: 'PartSpread' },
    { k: 'shellSpeed', l: 'Shell speed (voice shells)', t: 'range', min: 0.1, max: 3, step: 0.01, d: 0.9, ue: 'ShellSpeed' },
    { k: 'shellDecay', l: 'Shell fade', t: 'range', min: 0.1, max: 4, step: 0.05, d: 1.1, ue: 'ShellDecay' },
    { k: 'shellFront', l: 'Shells lean toward you', t: 'range', min: 0, max: 1, step: 0.01, d: 0.55, ue: 'ShellFront' },
    { k: 'swarmR', l: 'Swarm radius (x radius)', t: 'range', min: 1.05, max: 3, step: 0.01, d: 1.45, ue: 'SwarmRadius' },
    { k: 'swarmThick', l: 'Swarm thickness', t: 'range', min: 0, max: 1, step: 0.01, d: 0.25, ue: 'SwarmThick' },
    { k: 'ptTrail', l: 'Streak length', t: 'range', min: 0.02, max: 0.8, step: 0.01, d: 0.18, ue: 'StreakLen' },
    { k: 'cMote', l: 'Color (lit)', t: 'color', d: '#e3ecff', ue: 'ColPartA' },
    { k: 'cMote2', l: 'Color (shadow)', t: 'color', d: '#7b86d8', ue: 'ColPartB' },
  ] },
  { key: 'sign', name: 'Speaking sign (her face)', m: NEW, open: true, items: [
    { k: 'glyStyle', l: 'Sign', t: 'select', opts: [[0, 'None'], [1, 'Three dots'], [2, 'Lines'], [3, 'Bars'], [4, 'Ring'], [5, 'Moons (3D)'], [6, 'Orbits (3D)']], d: 5, ue: 'GlyphStyle' },
    { k: 'glyPlace', l: 'Where (dots, lines, bars, ring)', t: 'select', opts: [[0, 'Painted on her skin'], [3, 'Raised in her skin (3D relief)'], [1, 'Inside her (under the skin)'], [2, 'Floating in front']], d: 0, ue: 'GlyphPlace' },
    { k: 'glyRelief', l: 'Relief height (x radius)', t: 'range', min: 0, max: 0.15, step: 0.002, d: 0.045, ue: 'GlyphRelief' },
    { k: 'glyReliefSoft', l: 'Relief softness', t: 'range', min: 0.02, max: 0.25, step: 0.005, d: 0.08, ue: 'GlyphReliefSoft' },
    { k: 'glySize', l: 'Size (× radius)', t: 'range', min: 0.1, max: 0.9, step: 0.01, d: 0.42, ue: 'GlyphSize' },
    { k: 'glyWeight', l: 'Weight', t: 'range', min: 0.01, max: 0.16, step: 0.002, d: 0.06, ue: 'GlyphWeight' },
    { k: 'glyReact', l: 'Moves with the voice', t: 'range', min: 0, max: 3, step: 0.01, d: 1, ue: 'GlyphReact' },
    { k: 'glySpeed', l: 'Speed', t: 'range', min: 0, max: 3, step: 0.01, d: 1, ue: 'GlyphSpeed' },
    { k: 'glyOpacity', l: 'Opacity', t: 'range', min: 0, max: 1, step: 0.01, d: 0.85, ue: 'GlyphOpacity' },
    { k: 'glyIdle', l: 'Opacity when silent', t: 'range', min: 0, max: 1, step: 0.01, d: 0.35, ue: 'GlyphIdle' },
    { k: 'glyDepth', l: 'Depth when inside (× radius)', t: 'range', min: 0, max: 1, step: 0.01, d: 0.35, ue: 'GlyphDepth' },
    { k: 'glySoft', l: 'Softness when inside', t: 'range', min: 0, max: 0.25, step: 0.005, d: 0.025, ue: 'GlyphSoft' },
    { k: 'glyGap', l: 'Distance in front (× radius)', t: 'range', min: 0, max: 1, step: 0.01, d: 0.25, ue: 'GlyphGap' },
    { k: 'cGly', l: 'Color', t: 'color', d: '#3a45b4', ue: 'ColGlyph' },
  ] },
  { key: 'motion', name: 'Motion feel (travel, entrance)', m: [0, 1, 2, 3], items: [
    { k: 'stretchGain', l: 'Stretch with speed', t: 'range', min: 0, max: 1.5, step: 0.01, d: 0.26 },
    { k: 'stretchMax', l: 'Max stretch', t: 'range', min: 0, max: 1.2, step: 0.01, d: 0.3 },
    { k: 'lagAmt', l: 'Teardrop lag', t: 'range', min: 0, max: 0.6, step: 0.01, d: 0.12 },
    { k: 'springFreq', l: 'Jiggle frequency', t: 'range', min: 0.5, max: 8, step: 0.05, d: 3.2 },
    { k: 'springDamp', l: 'Jiggle damping', t: 'range', min: 0.05, max: 1, step: 0.01, d: 0.32 },
    { k: 'arcHeight', l: 'Arc height (m)', t: 'range', min: 0, max: 1.5, step: 0.01, d: 0.35 },
    { k: 'exciteAmt', l: 'Entrance/exit excitement', t: 'range', min: 0, max: 3, step: 0.05, d: 1 },
  ] },
  { key: 'states', name: 'Agent states (listening, thinking)', m: NEW, items: [
    { k: 'listenLean', l: 'Listening: leans toward you', t: 'range', min: 0, max: 0.2, step: 0.002, d: 0.05 },
    { k: 'listenCalm', l: 'Listening: calmer shape', t: 'range', min: 0, max: 1, step: 0.01, d: 0.45 },
    { k: 'thinkSpeed', l: 'Thinking: speed ×', t: 'range', min: 1, max: 6, step: 0.05, d: 2.4 },
    { k: 'thinkPulse', l: 'Thinking: inner pulse', t: 'range', min: 0, max: 0.1, step: 0.001, d: 0.025 },
  ] },
  // ---- Current (M_Alma + BP_Alma_SC), names are the real Unreal names ----
  { key: 'lbody', name: 'M_Alma · deformation and float', m: [0], open: true, items: [
    { k: 'Size', l: 'Size', t: 'range', min: 0.2, max: 1.6, step: 0.01, d: 1, ue: 'Size' },
    { k: 'WobbleAmount', l: 'WobbleAmount', t: 'range', min: 0, max: 0.5, step: 0.001, d: 0.096, ue: 'WobbleAmount' },
    { k: 'WobbleFreq', l: 'WobbleFreq (per cm)', t: 'range', min: 0, max: 0.2, step: 0.001, d: 0.02, ue: 'WobbleFreq' },
    { k: 'WobbleSpeed', l: 'WobbleSpeed', t: 'range', min: 0, max: 3, step: 0.01, d: 0.4, ue: 'WobbleSpeed' },
    { k: 'FloatAmount', l: 'FloatAmount (cm, avg)', t: 'range', min: 0, max: 12, step: 0.1, d: 4, ue: 'FloatAmount' },
    { k: 'FloatSpeed', l: 'FloatSpeed', t: 'range', min: 0, max: 1.5, step: 0.01, d: 0.1, ue: 'FloatSpeed' },
    { k: 'RotAmount', l: 'RotAmount (deg, avg)', t: 'range', min: 0, max: 25, step: 0.5, d: 6, ue: 'RotAmount' },
    { k: 'RotSpeed', l: 'RotSpeed', t: 'range', min: 0, max: 1.5, step: 0.01, d: 0.1, ue: 'RotSpeed' },
    { k: 'PhaseSeed', l: 'PhaseSeed', t: 'range', min: 0, max: 10, step: 0.01, d: 0.344, ue: 'PhaseSeed' },
  ] },
  { key: 'lsurf', name: 'M_Alma · surface', m: [0], open: true, items: [
    { k: 'CoreColor', l: 'CoreColor', t: 'color', lin: [1, 0.5852, 0.4259], ue: 'CoreColor' },
    { k: 'RimColor', l: 'RimColor', t: 'color', lin: [1, 0.5863, 0.3817], ue: 'RimColor' },
    { k: 'FresnelPower', l: 'FresnelPower', t: 'range', min: 0.05, max: 10, step: 0.01, d: 0.2, ue: 'FresnelPower' },
    { k: 'Brightness', l: 'Brightness', t: 'range', min: 0, max: 3, step: 0.01, d: 1.5, ue: 'Brightness' },
    { k: 'OpacityCore', l: 'OpacityCore', t: 'range', min: 0, max: 1, step: 0.01, d: 0.2, ue: 'OpacityCore' },
    { k: 'OpacityRim', l: 'OpacityRim', t: 'range', min: 0, max: 1, step: 0.01, d: 0.25, ue: 'OpacityRim' },
    { k: 'GradColorA', l: 'GradColorA', t: 'color', lin: [1, 0.5714, 0.1722], ue: 'GradColorA' },
    { k: 'GradColorB', l: 'GradColorB', t: 'color', lin: [0.2851, 0.3296, 1], ue: 'GradColorB' },
    { k: 'GradAmount', l: 'GradAmount', t: 'range', min: 0, max: 1, step: 0.01, d: 0.4686, ue: 'GradAmount' },
    { k: 'GradFreq', l: 'GradFreq (per cm)', t: 'range', min: 0, max: 0.2, step: 0.001, d: 0.01, ue: 'GradFreq' },
    { k: 'GradSpeed', l: 'GradSpeed', t: 'range', min: 0, max: 2, step: 0.01, d: 0.25, ue: 'GradSpeed' },
    { k: 'EdgeColor', l: 'EdgeColor', t: 'color', lin: [1, 0.389, 0.2633], ue: 'EdgeColor' },
    { k: 'EdgePower', l: 'EdgePower', t: 'range', min: 0.1, max: 16, step: 0.01, d: 1.87, ue: 'EdgePower' },
    { k: 'EdgeIntensity', l: 'EdgeIntensity', t: 'range', min: 0, max: 3, step: 0.01, d: 1.4, ue: 'EdgeIntensity' },
    { k: 'DitherAmt', l: 'DitherAmt', t: 'range', min: 0, max: 0.3, step: 0.005, d: 0.06, ue: 'DitherAmt' },
  ] },
  { key: 'lvoice', name: 'BP_Alma_SC · voice reaction', m: [0], items: [
    { k: 'VOReact', l: 'VOReact', t: 'range', min: 0, max: 3, step: 0.01, d: 1, ue: 'VOReact' },
    { k: 'VOReactWobble', l: 'VOReactWobble', t: 'range', min: 0, max: 3, step: 0.01, d: 0.8, ue: 'VOReactWobble' },
    { k: 'VOReactBright', l: 'VOReactBright', t: 'range', min: 0, max: 2, step: 0.01, d: 0.35, ue: 'VOReactBright' },
    { k: 'VOReactSize', l: 'VOReactSize', t: 'range', min: 0, max: 0.5, step: 0.005, d: 0.05, ue: 'VOReactSize' },
    { k: 'VOReactWarm', l: 'VOReactWarm', t: 'range', min: 0, max: 1, step: 0.01, d: 0.35, ue: 'VOReactWarm' },
    { k: 'VOWarmColor', l: 'VOWarmColor', t: 'color', lin: [1, 0.72, 0.5], ue: 'VOWarmColor' },
  ] },
  { key: 'laura', name: 'BP_AlmaAura_SC · aura of motes', m: [0], items: [
    { k: 'auraOn', l: 'Aura', t: 'bool', d: true },
    { k: 'AuraAlpha', l: 'AuraAlpha', t: 'range', min: 0, max: 1, step: 0.01, d: 0.35, ue: 'AuraAlpha' },
    { k: 'auraSize', l: 'Mote size (m)', t: 'range', min: 0.001, max: 0.02, step: 0.0005, d: 0.005 },
    { k: 'auraColA', l: 'ColA', t: 'color', lin: [1, 0.94, 0.86], ue: 'ColA' },
    { k: 'auraColB', l: 'ColB', t: 'color', lin: [1, 0.8, 0.62], ue: 'ColB' },
  ] },
];

// The two looks of the current Alma (values read from Unreal / look_maqueta_V3.json, 2026-11-21)
export const CURRENT_PRESETS = {
  'Obra instance (warm)': {},
  'BP default (lilac)': {
    Size: 0.6, CoreColor: [0.6, 0.54, 1], RimColor: [0.159, 0.146, 1], Brightness: 1,
    GradColorA: [1, 0.097, 0.456], GradColorB: [0.478, 0.339, 1], EdgeColor: [0.056, 0.089, 1],
  },
  'M_Alma defaults (blue)': {
    Size: 0.6, WobbleAmount: 0.12, WobbleFreq: 0.06, WobbleSpeed: 0.8, CoreColor: [1, 1, 1], RimColor: [0.35, 0.45, 1],
    FresnelPower: 3, Brightness: 1.5, OpacityCore: 0.12, OpacityRim: 0.85, GradColorA: [0.55, 0.75, 1], GradColorB: [0.75, 0.45, 1],
    GradAmount: 0.5, GradFreq: 0.04, GradSpeed: 0.25, EdgeColor: [0.6, 0.85, 1], EdgePower: 8, EdgeIntensity: 1,
    FloatSpeed: 0.35, RotSpeed: 0.25, PhaseSeed: 0,
  },
};

// Proposal-specific overrides on top of the item defaults
export const OVERRIDES = {
  1: {},
  2: { glyStyle: 2, glyPlace: 3, ptMode: 3, swarmR: 1.55, moteCount: 900, cShadow: '#5d68d0', shapeAmp: 0.07, speedBoost: 1.0, voiceTint: 0.2, termStr: 0.35 },
  3: { glyStyle: 6, glyWeight: 0.08, ptMode: 4, ptLook: 2, moteCount: 500, moteSize: 0.004, moteAlpha: 0.5, cLight: '#f2f6ff', cMid: '#c2d4f6', cShadow: '#7a84dc', shapeAmp: 0.07, voiceTint: 0.18, haloOn: true, haloRing: 0.7,
       haloAlpha: 0.13, haloSize: 2.0, haloRingR: 0.62, glowAmt: 0.35, rimStr: 0.4, speedBoost: 0.8 },
};

// ---- global parameters (scene, analysis, levels, animation) -----------------------------------
export const GLOBAL_GROUPS = [
  { key: 'anim', name: 'Animation', items: [
    { k: 'inStyle', l: 'Entrance', t: 'select', opts: IN_STYLES.map(s => [s.key, s.name]), d: 'bloom' },
    { k: 'inDur', l: 'Entrance time (s)', t: 'range', min: 0.3, max: 6, step: 0.05, d: 2.2 },
    { k: 'outStyle', l: 'Exit', t: 'select', opts: OUT_STYLES.map(s => [s.key, s.name]), d: 'exhale' },
    { k: 'outDur', l: 'Exit time (s)', t: 'range', min: 0.3, max: 6, step: 0.05, d: 1.8 },
    { k: 'moveStyle', l: 'Travel', t: 'select', opts: MOVE_STYLES.map(s => [s.key, s.name]), d: 'glide' },
    { k: 'moveDur', l: 'Travel time (s)', t: 'range', min: 0.4, max: 8, step: 0.05, d: 2.4 },
  ] },
  { key: 'scene', name: 'Scene and camera', items: [
    { k: 'camMode', l: 'Camera', t: 'select', opts: [['seated', 'Seated viewer (VR)'], ['orbit', 'Orbit around her']], d: 'seated' },
    { k: 'fov', l: 'Field of view', t: 'range', min: 25, max: 100, step: 1, d: 55 },
    { k: 'viewFx', l: 'Voice faces', t: 'select', opts: [['camera', 'the camera'], ['seat', 'the seated viewer']], d: 'camera' },
    { k: 'cBgTop', l: 'Void top', t: 'color', d: '#0b0e1d' },
    { k: 'cBgBot', l: 'Void bottom', t: 'color', d: '#040509' },
    { k: 'subs', l: 'Show the line she says', t: 'bool', d: true },
  ] },
  { key: 'levels', name: 'Levels', items: [
    { k: 'master', l: 'Master', t: 'range', min: 0, max: 1.5, step: 0.01, d: 0.9 },
    { k: 'voVol', l: 'Voice', t: 'range', min: 0, max: 2, step: 0.01, d: 1 },
    { k: 'sfxVol', l: 'Effects', t: 'range', min: 0, max: 2, step: 0.01, d: 0.8 },
    { k: 'presenceOn', l: 'Presence hum while she is here', t: 'bool', d: false },
    { k: 'presenceVol', l: 'Presence hum level', t: 'range', min: 0, max: 1, step: 0.01, d: 0.25 },
    { k: 'sfxDrive', l: 'Her shape reacts to her own effects', t: 'range', min: 0, max: 2, step: 0.01, d: 0.6 },
  ] },
  { key: 'analysis', name: 'Voice analysis (what drives her)', items: [
    { k: 'attack', l: 'Attack (s)', t: 'range', min: 0.005, max: 0.5, step: 0.005, d: 0.05 },
    { k: 'release', l: 'Release (s)', t: 'range', min: 0.02, max: 1.5, step: 0.01, d: 0.28 },
    { k: 'gain', l: 'Gain (1-e^(-g·√x))', t: 'range', min: 0.2, max: 8, step: 0.05, d: 3 },
    { k: 'lowGain', l: 'Lows gain (80-300 Hz)', t: 'range', min: 0, max: 3, step: 0.01, d: 1 },
    { k: 'midGain', l: 'Mids gain (300-2k Hz)', t: 'range', min: 0, max: 3, step: 0.01, d: 1 },
    { k: 'highGain', l: 'Highs gain (2k-8k Hz)', t: 'range', min: 0, max: 3, step: 0.01, d: 1.2 },
    { k: 'onsetThresh', l: 'Syllable threshold', t: 'range', min: 0.01, max: 0.4, step: 0.005, d: 0.06 },
    { k: 'onsetGap', l: 'Min gap between syllables (s)', t: 'range', min: 0.05, max: 0.6, step: 0.01, d: 0.14 },
  ] },
];

// ---- sound slots: one per animation style ----
export function defaultSounds() {
  const s = {};
  for (const st of IN_STYLES) s['in:' + st.key] = { id: st.sfx, vol: 1, delay: 0 };
  for (const st of OUT_STYLES) s['out:' + st.key] = { id: st.sfx, vol: 1, delay: 0 };
  for (const st of MOVE_STYLES) s['move:' + st.key] = { id: st.sfx, vol: 0.9, delay: 0 };
  s['presence'] = { id: 'Alma_Presence_t1', vol: 1, delay: 0 };
  return s;
}

// ---- color helpers ----
export function hexToLin(h) {
  const n = parseInt(h.slice(1), 16);
  return [(n >> 16) & 255, (n >> 8) & 255, n & 255].map(c => { c /= 255; return c <= 0.04045 ? c / 12.92 : Math.pow((c + 0.055) / 1.055, 2.4); });
}
export function linToHex(l) {
  return '#' + l.slice(0, 3).map(c => {
    c = Math.min(1, Math.max(0, c));
    const s = c <= 0.0031308 ? c * 12.92 : 1.055 * Math.pow(c, 1 / 2.4) - 0.055;
    return Math.round(s * 255).toString(16).padStart(2, '0');
  }).join('');
}

export function defaultsFor(mode) {
  const out = {};
  for (const g of GROUPS) {
    const ms = g.m || NEW;
    for (const it of g.items) {
      const im = it.m || ms;
      if (!im.includes(mode)) continue;
      const v =it.t === 'color' ? (it.lin ? it.lin.slice() : hexToLin(it.d)) : it.d;
      out[it.k] = v;
    }
  }
  const ov = OVERRIDES[mode] || {};
  for (const k in ov) out[k] = typeof ov[k] === 'string' && ov[k][0] === '#' ? hexToLin(ov[k]) : ov[k];
  return out;
}

export function globalDefaults() {
  const out = {};
  for (const g of GLOBAL_GROUPS) for (const it of g.items) out[it.k] = it.t === 'color' ? hexToLin(it.d) : it.d;
  return out;
}
