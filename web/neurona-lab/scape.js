// scape.js — the Mind environment v2, "Clearing": separate metaball masses in depth layers around a clear corridor
// (architecture A of docs/neurona-mind/ESTUDIO-ENTORNO-V2.md). The meshes come from Blender, headless
// (tools/tunel_mind_v2/gen_scape.py -> data/claro_<layer>.bin): adaptive density, positions and normals from the exact
// metaball field, and per vertex: shadow between masses, contact occlusion, thinness, swell radius, layer wavelength, phase.
//
// Same split as the Unreal material will have:
//   vertex   = WPO: a low-frequency swell along the normal whose phase TRAVELS toward the viewer (x + advance), a slow
//              coherent sway, and the stalks of the drops bending. The mesh never translates. The normal follows the
//              swell analytically (its gradient), like HeartGradVS / ValleyGradVS.
//   pixel    = unlit, one formula: positional wrap light from behind the neuron + 3-tone ramp (the hue turns from blue to
//              pink) + wide soft rim on the light side + fake translucency of thin parts + fog toward the haze colour of
//              the view direction (the same function paints the sky: no seam). Static dither.
// The activity only changes speeds, the brightness of the clearing and the fog thickness. Never an amplitude.

const hex = (h) => [1, 3, 5].map(i => { const s = parseInt(h.slice(i, i + 2), 16) / 255; return s <= 0.04045 ? s / 12.92 : Math.pow((s + 0.055) / 1.055, 2.4); });

// Defaults (colours linear). Keys are prefixed with "c" inside the lab settings object.
export const SCAPE_DEFAULTS = {
  // 1 - Colour
  cShadowC: hex('#15122E'), cMidC: hex('#33295A'), cLitC: hex('#7F6299'), cRimC: hex('#DDB6DA'), cSSSC: hex('#C294BE'),
  // 2 - Light
  cLightDist: 16, cLightSide: -0.8, cLightUp: 2.0, cLightFall: 12, cWrap: 0.60, cAmbTop: 0.07, cAmbBot: 0.04, cOcc: 0.9, cShadowAmt: 0.50,
  cRimAmt: 1.40, cRimPow: 2.6, cSSSAmt: 0.40,
  // 3 - Haze
  cHazeDarkC: hex('#151330'), cHazeFarC: hex('#4B3F74'), cHazeGlowC: hex('#B797BD'),
  cFogStart: 4.5, cFogDist: 34, cFogMax: 0.95, cFogLow: 0.25, cGlowAz: -4, cGlowEl: 9, cGlowPow: 11, cGlowAmt: 0.9, cGlowStretch: 0.45,
  // 4 - Motion
  cSwellAmt: 1.5, cSwellSize: 1.0, cSwellSpeed: 1.0, cSwayAmt: 0.12, cSwaySpeed: 1.0, cStalkSway: 1.0,
  // 5 - Advance
  cAdvance: 0.7, cFlowParallax: 1.0, cKeepOut: 3.2, cPulseAmt: 0.6, cPulseGap: 8.0, cPulseWidth: 1.4,
  // 6 - Activity (speeds, glow and fog only)
  cActAdvance: 0.5, cActGlow: 0.35, cActFog: 0.3, cActSwell: 0.5, cActPulse: 0.7, cActMotes: 0.5,
  // 7 - Motes (stand-in for the approved Mind motes: always light and translucent)
  cMotesOn: true, cMoteCount: 2600, cMoteSize: 0.032, cMoteAmt: 0.75,
};

// Panel spec: [group title, [[kind, id (= settings key), label, min, max, step, unit]]]. main.js builds it with bindSlider.
export const SCAPE_PANEL = [
  ['1 · Colour', [['col', 'cShadowC', 'Shadow'], ['col', 'cMidC', 'Mid'], ['col', 'cLitC', 'Lit'], ['col', 'cRimC', 'Rim'], ['col', 'cSSSC', 'Thin parts']]],
  ['2 · Light', [
    ['s', 'cLightDist', 'Light distance (behind the neuron)', 6, 40, 0.5, ' m'], ['s', 'cLightSide', 'Light side (− left)', -8, 8, 0.1, ' m'],
    ['s', 'cLightUp', 'Light height', -6, 10, 0.1, ' m'], ['s', 'cLightFall', 'Light falloff radius (0 = none)', 0, 40, 0.5, ' m'],
    ['s', 'cWrap', 'Wrap (soft terminator)', 0, 1.5, 0.01, ''],
    ['s', 'cAmbTop', 'Ambient from above', 0, 0.5, 0.01, ''], ['s', 'cAmbBot', 'Bounce from below', 0, 0.5, 0.01, ''],
    ['s', 'cOcc', 'Contact occlusion', 0, 1, 0.01, ''], ['s', 'cShadowAmt', 'Shadow between masses', 0, 1, 0.01, ''],
    ['s', 'cRimAmt', 'Rim amount', 0, 2, 0.01, ''], ['s', 'cRimPow', 'Rim width (higher = thinner)', 1, 6, 0.05, ''],
    ['s', 'cSSSAmt', 'Thin parts glow', 0, 1.5, 0.01, '']]],
  ['3 · Haze', [
    ['col', 'cHazeDarkC', 'Periphery'], ['col', 'cHazeFarC', 'Far'], ['col', 'cHazeGlowC', 'Clearing'],
    ['s', 'cFogStart', 'Fog starts at', 0, 12, 0.1, ' m'], ['s', 'cFogDist', 'Fog distance', 6, 80, 0.5, ' m'],
    ['s', 'cFogMax', 'Fog maximum', 0.5, 1, 0.01, ''], ['s', 'cFogLow', 'Low haze in the valleys', 0, 1, 0.01, ''],
    ['s', 'cGlowAz', 'Clearing side', -40, 40, 0.5, '°'], ['s', 'cGlowEl', 'Clearing height', -20, 40, 0.5, '°'],
    ['s', 'cGlowPow', 'Clearing size (higher = smaller)', 2, 30, 0.5, ''], ['s', 'cGlowAmt', 'Clearing brightness', 0, 1.5, 0.01, ''],
    ['s', 'cGlowStretch', 'Clearing stretch (vertical)', 0.2, 1, 0.01, '']]],
  ['4 · Motion', [
    ['s', 'cSwellAmt', 'Swell amount', 0, 2.5, 0.01, '×'], ['s', 'cSwellSize', 'Swell size', 0.6, 2.5, 0.01, '×'],
    ['s', 'cSwellSpeed', 'Swell drift in place', 0, 3, 0.01, '×'], ['s', 'cSwayAmt', 'Sway of the masses', 0, 0.5, 0.01, ' m'],
    ['s', 'cSwaySpeed', 'Sway speed', 0, 3, 0.01, '×'], ['s', 'cStalkSway', 'Drops nod on their stalks', 0, 3, 0.01, '×']]],
  ['5 · Advance', [
    ['s', 'cAdvance', 'Advance toward you', 0, 1.5, 0.01, ' m/s'], ['s', 'cFlowParallax', 'Motes flow (parallax)', 0, 3, 0.01, '×'],
    ['s', 'cKeepOut', 'Nothing flows closer than', 1.5, 6, 0.1, ' m'],
    ['s', 'cPulseAmt', 'Light pulses toward you', 0, 1.5, 0.01, ''], ['s', 'cPulseGap', 'Pulse spacing', 3, 20, 0.1, ' m'],
    ['s', 'cPulseWidth', 'Pulse width', 0.4, 4, 0.05, ' m']]],
  ['6 · Activity', [
    ['s', 'cActAdvance', 'Speeds the advance', 0, 1, 0.01, ''], ['s', 'cActGlow', 'Brightens the clearing', 0, 1, 0.01, ''],
    ['s', 'cActFog', 'Thins the fog', 0, 1, 0.01, ''], ['s', 'cActSwell', 'Grows the swell', 0, 1, 0.01, ''],
    ['s', 'cActPulse', 'Brightens the pulses', 0, 1.5, 0.01, ''], ['s', 'cActMotes', 'More motes', 0, 1, 0.01, '']]],
  ['7 · Motes', [
    ['s', 'cMoteCount', 'Count', 0, 4000, 10, ''], ['s', 'cMoteSize', 'Size', 0.005, 0.06, 0.001, ' m'], ['s', 'cMoteAmt', 'Opacity', 0, 1, 0.01, '']]],
];

export const SCAPE_LAYERS = ['near', 'nearback', 'mid', 'floor', 'drops', 'far', 'shell'];   // drawn near to far

export const SCAPE_WGSL = /* wgsl */`
struct SC {
  viewProj: mat4x4f,
  eye: vec4f,        // camera, time
  camR: vec4f,       // right, tan(half fov) * aspect
  camU: vec4f,       // up, tan(half fov)
  camF: vec4f,       // forward, dither amount
  colShadow: vec4f,  // rgb, Wrap
  colMid: vec4f,     // rgb, AmbTop
  colLit: vec4f,     // rgb, AmbBot
  colRim: vec4f,     // rgb, RimAmt
  colSSS: vec4f,     // rgb, SSSAmt
  hazeDark: vec4f,   // rgb, GlowPow
  hazeFar: vec4f,    // rgb, GlowAmt
  hazeGlow: vec4f,   // rgb, GlowStretch
  glowDir: vec4f,    // unit direction of the clearing, RimPow
  glowPos: vec4f,    // the light as a POINT behind the neuron (m), OccAmt
  fog: vec4f,        // FogStart, FogDist, FogMax, ShadowAmt
  swell: vec4f,      // advance (m, integrated), SwellAmt, SwellSize, StalkSway
  ph: vec4f,         // three slow integrated phases, sway phase
  misc: vec4f,       // SwayAmt (m), FogLow, light falloff radius (m, 0 = none), 0
  motes: vec4f,      // size (m), opacity, flow (m, integrated), keep-out (m)
  pulse: vec4f,      // amount, spacing (m), width (m), 0
};
@group(0) @binding(0) var<uniform> u: SC;

fn toSrgbS(c: vec3f) -> vec3f {
  let x = clamp(c, vec3f(0.0), vec3f(1.0));
  return select(1.055 * pow(x, vec3f(1.0 / 2.4)) - 0.055, x * 12.92, x <= vec3f(0.0031308));
}
// static dither against banding (the Quest has no TAA): the same hash as HeartScapePS / ValleyPS
fn dith(fc: vec2f) -> f32 {
  var p3 = fract(vec3f(fc.x, fc.y, fc.x) * 0.1031);
  p3 += dot(p3, p3.yzx + 33.33);
  return (fract((p3.x + p3.y) * p3.z) - 0.5) / 255.0;
}
// haze colour in a view direction: dark at the periphery, light and pink toward the clearing, the glow stretched
// vertically. It is the sky AND the colour the fog tends to.
fn haze(dv: vec3f) -> vec3f {
  let st = vec3f(1.0, 1.0, u.hazeGlow.w);
  let ds = normalize(dv * st);
  let gs = normalize(u.glowDir.xyz * st);
  let core = pow(max(dot(ds, gs), 0.0), u.hazeDark.w);
  var wide = clamp(0.5 + 0.5 * dot(dv, u.glowDir.xyz), 0.0, 1.0);
  wide = wide * wide;
  return mix(mix(u.hazeDark.rgb, u.hazeFar.rgb, wide), u.hazeGlow.rgb, clamp(u.hazeFar.w * core, 0.0, 1.0));
}

// ---------------- sky: one full-screen triangle
struct VS { @builtin(position) pos: vec4f, @location(0) ndc: vec2f };
@vertex fn vs_sky(@builtin(vertex_index) vi: u32) -> VS {
  let p = vec2f(f32((vi << 1u) & 2u) * 2.0 - 1.0, f32(vi & 2u) * 2.0 - 1.0);
  var o: VS; o.pos = vec4f(p, 1.0, 1.0); o.ndc = p; return o;
}
@fragment fn fs_sky(v: VS) -> @location(0) vec4f {
  let dv = normalize(u.camF.xyz + u.camR.xyz * (v.ndc.x * u.camR.w) + u.camU.xyz * (v.ndc.y * u.camU.w));
  return vec4f(toSrgbS(haze(dv)) + dith(v.pos.xy), 1.0);
}

// ---------------- masses
// swell: xyz = gradient, w = value (-1.3..1.3). Two octaves; the phase runs along x + advance: the bulges travel toward
// the viewer over a mesh that stays where it is.
fn swellf(p: vec3f, lam0: f32) -> vec4f {
  // the wavelength is CONSTANT per layer (baked): a wavelength that changed from vertex to vertex crumpled the joints.
  // Rule from the study: >= ~3 radii of the masses of the layer, or it wrinkles.
  let lam = clamp(lam0 * u.swell.z, 2.0, 40.0);
  let k = 6.2831853 / lam;
  let x = p.x + u.swell.x;
  let a1 = k * x + 1.3 * sin(0.6 * k * p.y + u.ph.x);
  let b1 = 0.7 * k * p.z + u.ph.y + 1.1 * sin(0.5 * k * x);
  let ga1 = vec3f(k, 0.78 * k * cos(0.6 * k * p.y + u.ph.x), 0.0);
  let gb1 = vec3f(0.55 * k * cos(0.5 * k * x), 0.0, 0.7 * k);
  let d1 = sin(a1) * cos(b1);
  let g1 = cos(a1) * cos(b1) * ga1 - sin(a1) * sin(b1) * gb1;
  let a2 = 1.9 * k * x + 1.3 * k * p.y + 2.0;
  let b2 = 1.6 * k * p.z - u.ph.z;
  let d2 = 0.3 * sin(a2) * sin(b2);
  let g2 = 0.3 * (cos(a2) * sin(b2) * vec3f(1.9 * k, 1.3 * k, 0.0) + sin(a2) * cos(b2) * vec3f(0.0, 0.0, 1.6 * k));
  return vec4f(g1 + g2, d1 + d2);
}

struct V2 { @builtin(position) pos: vec4f, @location(0) wp: vec3f, @location(1) nrm: vec3f, @location(2) col: vec4f, @location(3) aux: vec4f, @location(4) px: f32 };
@vertex fn vs_m(@location(0) p0: vec3f, @location(1) n0: vec4f, @location(2) col: vec4f, @location(3) ext: vec3f, @location(4) aux: vec4f) -> V2 {
  let n = normalize(n0.xyz);
  let sw = swellf(p0, ext.y);
  // amplitude <= ~10 % of the (smoothed) radius AND <= 3 % of the wavelength: the slope of the swell stays gentle, so a big
  // mass never shows ridges (a 0.5 m swell on the floor mounds read as wrinkles)
  let lam = clamp(ext.y * u.swell.z, 2.0, 40.0);
  let amp = u.swell.y * min(0.10 * clamp(ext.x, 0.02, 12.0), 0.03 * lam) * col.a;
  var p = p0 + n * (amp * sw.w);
  // the normal follows the swell: remove the tangential part of its gradient
  let gt = sw.xyz - n * dot(n, sw.xyz);
  let nn = normalize(n - amp * gt);
  // slow coherent sway of everything (a smooth vector field in space: small things ride with their host)
  let ks = 6.2831853 / 9.0;
  let xs = p0.x + u.swell.x;
  p += u.misc.x * vec3f(sin(ks * p0.z + u.ph.w * 0.7 + 0.6 * sin(ks * xs)),
                        sin(ks * xs + u.ph.w + 1.7),
                        sin(ks * p0.y * 0.9 + u.ph.w * 1.3 + 3.1 + 0.6 * sin(ks * xs * 0.7)));
  // drops: the stalk bends (grows with the square of the height along the stalk), each drop with its own phase
  let t = max(n0.w, 0.0);
  let a = u.ph.w * 1.9 + ext.z * 6.2831853;
  p += (t * t) * u.swell.w * 0.20 * vec3f(0.35 * sin(a * 0.7), cos(a), sin(a * 1.31));
  var o: V2;
  o.pos = u.viewProj * vec4f(p, 1.0);
  o.wp = p; o.nrm = nn; o.col = col; o.aux = aux; o.px = p0.x;
  return o;
}

@fragment fn fs_m(v: V2) -> @location(0) vec4f {
  let n = normalize(v.nrm);
  let toEye = u.eye.xyz - v.wp;
  let dist = length(toEye);
  let V = toEye / dist;
  let dv = -V;
  let hz = haze(dv);
  // positional wrap light (the light is BEHIND the neuron) + 3-tone ramp
  let L = normalize(u.glowPos.xyz - v.wp);
  let ndl = dot(n, L);
  var w = clamp((ndl + u.colShadow.w) / (1.0 + u.colShadow.w), 0.0, 1.0);
  w = w * w * (3.0 - 2.0 * w);
  w *= mix(1.0, v.col.r, u.fog.w);
  // the light falls off with the distance to it: bright around the clearing, dark around the seat (1 at 6 m from the light)
  let dl = distance(u.glowPos.xyz, v.wp) / max(u.misc.z, 0.01);
  let q6 = 6.0 / max(u.misc.z, 0.01);
  let att = select(1.0, min((1.0 + q6 * q6) / (1.0 + dl * dl), 1.3), u.misc.z > 0.0);
  w *= att;
  let up = 0.5 + 0.5 * n.z;
  let k = clamp((w + u.colMid.w * up + u.colLit.w * (1.0 - up)) * mix(1.0, v.col.g, u.glowPos.w), 0.0, 1.0);
  var col = mix(mix(u.colShadow.rgb, u.colMid.rgb, k), mix(u.colMid.rgb, u.colLit.rgb, k), k);
  // wide soft rim, only on the side of the light
  let ndv = clamp(dot(n, V), 0.0, 1.0);
  let tow = clamp(0.5 + 0.5 * ndl, 0.0, 1.0);
  // the rim does not enter creases (baked occlusion squared): there the interpolated normal turns fast and painted streaks
  // CONCAVE folds (baked): there the skin is edge-on like a silhouette and the rim lit up in streaks -> no rim
  let rimOk = 1.0 - v.aux.x;
  let rim = pow(1.0 - ndv, u.glowDir.w) * tow * tow * (0.45 + 0.55 * v.col.g) * rimOk * rimOk * mix(1.0, att, 0.6);
  col = mix(col, u.colRim.rgb, clamp(u.colRim.w * rim, 0.0, 1.0));
  // LIGHT PULSES: soft bands that travel along the clearing TOWARD the viewer (x + advance): the clearest sign that we
  // move forward, while the mesh stays where it is. They light the lit side and the rim a little more.
  let gap = max(u.pulse.y, 0.5);
  let ph = fract((v.px + u.swell.x) / gap) - 0.5;
  let band = exp(-(ph * gap) * (ph * gap) / max(u.pulse.z * u.pulse.z, 0.01));
  // multiplicative, on the lit side only: the darks stay dark (a mix toward the rim colour washed the whole image)
  col *= 1.0 + u.pulse.x * band * (0.15 + 0.85 * w) * v.col.g * rimOk;
  // fake translucency: thin parts light up when looking toward the light
  let back = clamp(dot(dv, L), 0.0, 1.0);
  col = mix(col, u.colSSS.rgb, clamp(u.colSSS.w * back * back * v.col.b * (0.25 + 0.75 * (1.0 - ndv)), 0.0, 0.8));
  // fog by distance + a low haze that pools in the valleys; both toward the haze of this view direction
  var fog = u.fog.z * (1.0 - exp(-max(dist - u.fog.x, 0.0) / u.fog.y));
  let low = u.misc.y * clamp(exp(-(v.wp.z + 1.6) / 1.1), 0.0, 1.0) * (1.0 - exp(-max(dist - u.fog.x, 0.0) / 9.0));
  fog = 1.0 - (1.0 - fog) * (1.0 - min(low, 0.9));
  col = mix(col, hz, fog);
  return vec4f(toSrgbS(col) + dith(v.pos.xy), 1.0);
}

// ---------------- motes: light, translucent, on a treadmill toward the viewer (stand-in for the approved Mind motes)
struct VP { @builtin(position) pos: vec4f, @location(0) uv: vec2f, @location(1) a: f32 };
fn h1(n: f32) -> f32 { return fract(sin(n * 12.9898) * 43758.5453); }
@vertex fn vs_p(@builtin(vertex_index) vi: u32, @builtin(instance_index) ii: u32) -> VP {
  var corners = array<vec2f, 6>(vec2f(-1.0, -1.0), vec2f(1.0, -1.0), vec2f(1.0, 1.0), vec2f(-1.0, -1.0), vec2f(1.0, 1.0), vec2f(-1.0, 1.0));
  let c = corners[vi];
  let s = f32(ii) + 1.0;
  let hx = h1(s); let hy = h1(s * 1.37 + 5.1); let hzz = h1(s * 2.11 + 9.7); let hs = h1(s * 3.3 + 2.2);
  let L = 44.0;
  var p = vec3f(0.0, (hy - 0.5) * 22.0, (hzz - 0.5) * 13.0);
  p.x = fract(hx - u.motes.z * mix(0.6, 1.5, hs) / L) * L - 9.0;          // flows toward -X: toward and past the viewer
  let t = u.eye.w;
  p.y += 0.4 * sin(t * 0.11 + hx * 40.0); p.z += 0.4 * sin(t * 0.09 + hy * 31.0);
  let d = distance(p, u.eye.xyz);
  var a = u.motes.y * smoothstep(u.motes.w, u.motes.w + 1.5, d) * smoothstep(0.0, 5.0, p.x + 9.0) * smoothstep(0.0, 8.0, 35.0 - p.x);
  a *= exp(-d / (u.fog.y * 1.2)) * (0.55 + 0.45 * sin(t * (0.5 + hs) + hx * 60.0));
  let size = u.motes.x * mix(0.6, 1.6, hs) * (1.0 + 0.04 * d);
  let wp = p + (u.camR.xyz * c.x + u.camU.xyz * c.y) * size;
  var o: VP;
  o.pos = u.viewProj * vec4f(wp, 1.0); o.uv = c; o.a = a;
  return o;
}
@fragment fn fs_p(v: VP) -> @location(0) vec4f {
  let r = length(v.uv);
  let m = pow(clamp(1.0 - r, 0.0, 1.0), 1.6) * v.a;
  let c = toSrgbS(mix(u.hazeGlow.rgb, vec3f(1.0), 0.55));
  return vec4f(c * m, m);                                                 // premultiplied: light, translucent
}
`;

async function loadLayer(device, name) {
  const r = await fetch('./data/claro_' + name + '.bin');
  if (!r.ok) throw new Error('layer not found: data/claro_' + name + '.bin (run tools/tunel_mind_v2/gen_scape.py)');
  const buf = await r.arrayBuffer();
  if (String.fromCharCode(...new Uint8Array(buf, 0, 4)) !== 'CLRO') throw new Error('bad scape layer: ' + name);
  const hl = new DataView(buf).getUint32(4, true);
  const head = JSON.parse(new TextDecoder().decode(new Uint8Array(buf, 8, hl)));
  const vOff = 8 + hl, vBytes = head.n * head.stride, iBytes = head.ntri * 12;
  const vb = device.createBuffer({ size: vBytes, usage: GPUBufferUsage.VERTEX | GPUBufferUsage.COPY_DST });
  device.queue.writeBuffer(vb, 0, buf, vOff, vBytes);
  const ib = device.createBuffer({ size: iBytes, usage: GPUBufferUsage.INDEX | GPUBufferUsage.COPY_DST });
  device.queue.writeBuffer(ib, 0, buf, vOff + vBytes, iBytes);
  return { head, vb, ib, count: head.ntri * 3 };
}

export async function createScape(device, format) {
  const layers = [];
  for (const name of SCAPE_LAYERS) layers.push(await loadLayer(device, name));
  const mod = device.createShaderModule({ code: SCAPE_WGSL });
  const ci = await mod.getCompilationInfo();
  const ce = ci.messages.filter(m => m.type === 'error');
  if (ce.length) throw new Error('Clearing shader: ' + ce.map(m => `${m.lineNum}:${m.linePos} ${m.message}`).join(' | '));
  const ms = { count: 4 };
  const skyPipe = device.createRenderPipeline({
    layout: 'auto', vertex: { module: mod, entryPoint: 'vs_sky' }, fragment: { module: mod, entryPoint: 'fs_sky', targets: [{ format }] },
    primitive: { topology: 'triangle-list' }, depthStencil: { format: 'depth24plus', depthWriteEnabled: false, depthCompare: 'always' }, multisample: ms,
  });
  const massPipe = device.createRenderPipeline({
    layout: 'auto',
    vertex: { module: mod, entryPoint: 'vs_m', buffers: [{ arrayStride: 40, attributes: [
      { shaderLocation: 0, offset: 0, format: 'float32x3' }, { shaderLocation: 1, offset: 12, format: 'snorm16x4' },
      { shaderLocation: 2, offset: 20, format: 'unorm8x4' }, { shaderLocation: 3, offset: 24, format: 'float32x3' },
      { shaderLocation: 4, offset: 36, format: 'unorm8x4' }] }] },
    fragment: { module: mod, entryPoint: 'fs_m', targets: [{ format }] },
    primitive: { topology: 'triangle-list', cullMode: 'none' },
    depthStencil: { format: 'depth24plus', depthWriteEnabled: true, depthCompare: 'less' }, multisample: ms,
  });
  const motePipe = device.createRenderPipeline({
    layout: 'auto', vertex: { module: mod, entryPoint: 'vs_p' },
    fragment: { module: mod, entryPoint: 'fs_p', targets: [{ format, blend: {
      color: { srcFactor: 'one', dstFactor: 'one-minus-src-alpha', operation: 'add' }, alpha: { srcFactor: 'zero', dstFactor: 'one', operation: 'add' } } }] },
    primitive: { topology: 'triangle-list', cullMode: 'none' },
    depthStencil: { format: 'depth24plus', depthWriteEnabled: false, depthCompare: 'less' }, multisample: ms,
  });
  const ubuf = device.createBuffer({ size: 100 * 4, usage: GPUBufferUsage.UNIFORM | GPUBufferUsage.COPY_DST });
  const bg = (p) => device.createBindGroup({ layout: p.getBindGroupLayout(0), entries: [{ binding: 0, resource: { buffer: ubuf } }] });
  const skyBind = bg(skyPipe), massBind = bg(massPipe), moteBind = bg(motePipe);
  const un = new Float32Array(100);
  // integrated clocks (test hook: window.__scapeState)
  const st = { adv: 0, f1: 0, f2: 0, f3: 0, sway: 0, flow: 0, t: 0 };
  if (typeof window !== 'undefined') window.__scapeState = st;
  const n3 = (a) => { const l = Math.hypot(a[0], a[1], a[2]) || 1; return [a[0] / l, a[1] / l, a[2] / l]; };

  return {
    layers, st,
    verts: layers.reduce((s, l) => s + l.head.n, 0), tris: layers.reduce((s, l) => s + l.head.ntri, 0),
    // viewProj: Float32Array(16) as the neuron pass uses it. act: smoothed activity 0..1.
    update(viewProj, eye, r, uu, f, tanh, asp, S, act, dt, paused) {
      const ca = Math.max(-1, Math.min(1, (act - 0.5) * 2));
      if (!paused) {
        const sp = S.cAdvance * (1 + S.cActAdvance * ca);             // the activity changes SPEED, integrated: never a jump
        st.adv += dt * sp; st.flow += dt * sp * S.cFlowParallax; st.t += dt;
        st.f1 += dt * 0.21 * S.cSwellSpeed; st.f2 += dt * 0.13 * S.cSwellSpeed; st.f3 += dt * 0.17 * S.cSwellSpeed;
        st.sway += dt * 0.16 * S.cSwaySpeed;
      }
      const az = S.cGlowAz * Math.PI / 180, el = S.cGlowEl * Math.PI / 180;
      const gd = [Math.cos(el) * Math.cos(az), Math.cos(el) * Math.sin(az), Math.sin(el)];
      const glowK = 1 + S.cActGlow * ca;
      un.set(viewProj, 0);
      un.set([...eye, st.t], 16);
      un.set([...r, tanh * asp], 20);
      un.set([...uu, tanh], 24);
      un.set([...f, 1], 28);
      un.set([...S.cShadowC, S.cWrap], 32);
      un.set([...S.cMidC, S.cAmbTop], 36);
      un.set([...S.cLitC, S.cAmbBot], 40);
      un.set([...S.cRimC, S.cRimAmt], 44);
      un.set([...S.cSSSC, S.cSSSAmt], 48);
      un.set([...S.cHazeDarkC, S.cGlowPow], 52);
      un.set([...S.cHazeFarC, S.cGlowAmt * glowK], 56);
      un.set([...S.cHazeGlowC.map(c => c * (1 + 0.3 * S.cActGlow * ca)), S.cGlowStretch], 60);
      un.set([...n3(gd), S.cRimPow], 64);
      un.set([S.cLightDist, S.cLightSide, S.cLightUp, S.cOcc], 68);
      un.set([S.cFogStart, S.cFogDist * (1 + S.cActFog * ca), S.cFogMax, S.cShadowAmt], 72);
      un.set([st.adv, S.cSwellAmt * (1 + S.cActSwell * ca), S.cSwellSize, S.cStalkSway], 76);
      un.set([st.f1, st.f2, st.f3, st.sway], 80);
      un.set([S.cSwayAmt, S.cFogLow, S.cLightFall, 0], 84);
      un.set([S.cMoteSize, Math.min(1, S.cMoteAmt * (1 + S.cActMotes * ca)), st.flow, S.cKeepOut], 88);
      un.set([S.cPulseAmt * Math.max(0, 1 + S.cActPulse * ca), S.cPulseGap, S.cPulseWidth, 0], 92);
      device.queue.writeBuffer(ubuf, 0, un);
    },
    draw(pass, S) {
      pass.setPipeline(skyPipe); pass.setBindGroup(0, skyBind); pass.draw(3);
      pass.setPipeline(massPipe); pass.setBindGroup(0, massBind);
      for (const l of layers) { pass.setVertexBuffer(0, l.vb); pass.setIndexBuffer(l.ib, 'uint32'); pass.drawIndexed(l.count); }
      const nm = S.cMotesOn ? Math.min(4000, Math.round(S.cMoteCount)) : 0;
      if (nm > 0) { pass.setPipeline(motePipe); pass.setBindGroup(0, moteBind); pass.draw(6, nm); }
    },
  };
}
