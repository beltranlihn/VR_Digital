// shaders.js — Portal Lab WGSL. UNLIT, as in the Obra (no directional light): the volume is the piece colors, the fine
// joints and a shading fixed to the portal (occlusion of the throat and the bowl, top lighter, sides darker, a soft key).
// The bowl is milky and luminous; walking in, it lights up and everything fades to white.
export const UNIFORMS = [
  ['viewProj', 'm4'],
  ['cam', 'v4'],      // eye (m), time
  ['col', 'a4:9'],    // cara, canto, espalda, garganta, cuenco (center), glow, junta, shade tint, cuenco (rim)
  ['vol', 'v4'],      // aoStr, aoPow, hemiStr, faceStr
  ['key', 'v4'],      // keyStr, -, -, -
  ['jnt', 'v4'],      // joint half width (m), strength, joint z (m, negative), outer radius (m)
  ['glow', 'v4'],     // bowl light now, toward its center, -, fade to white
  ['bowl', 'v4'],     // rim → center gradient power, grazing darkening, opening radius (m), -
  ['bgTop', 'v4'], ['bgBot', 'v4'],
];
export function uniformLayout() {
  const off = {}; let o = 0; let wgsl = 'struct U {\n';
  for (const [n, t] of UNIFORMS) {
    off[n] = o;
    if (t === 'm4') { wgsl += `  ${n}: mat4x4f,\n`; o += 16; }
    else if (t === 'v4') { wgsl += `  ${n}: vec4f,\n`; o += 4; }
    else { const c = +t.split(':')[1]; wgsl += `  ${n}: array<vec4f, ${c}>,\n`; o += 4 * c; }
  }
  return { off, floats: o, wgsl: wgsl + '};\n' };
}
export function shaderCode(structWgsl) {
  return /* wgsl */`
${structWgsl}
@group(0) @binding(0) var<uniform> u: U;
fn lin2srgb(c: vec3f) -> vec3f {
  let x = clamp(c, vec3f(0.0), vec3f(1.0));
  return select(1.055 * pow(x, vec3f(1.0 / 2.4)) - 0.055, x * 12.92, x <= vec3f(0.0031308));
}
fn hash12(p: vec2f) -> f32 { var p3 = fract(vec3f(p.x, p.y, p.x) * 0.1031); p3 += dot(p3, p3.yzx + 33.33); return fract((p3.x + p3.y) * p3.z); }
struct VOut {
  @builtin(position) pos: vec4f,
  @location(0) lp: vec3f,
  @location(1) n: vec3f,
  @location(2) ao: f32,
  @location(3) @interpolate(flat) piece: u32,
  @location(4) jd: f32,
  @location(5) rr: f32,
};
@vertex fn vs_body(@location(0) p: vec3f, @location(1) n: vec3f, @location(2) a: vec4f, @location(3) b: vec2f) -> VOut {
  var o: VOut;
  o.pos = u.viewProj * vec4f(p, 1.0);
  o.lp = p; o.n = n; o.ao = a.x; o.piece = u32(a.y + 0.5); o.jd = a.z; o.rr = a.w;
  return o;
}
fn shade(ao: f32, n: vec3f) -> vec3f {
  let o = mix(1.0, pow(clamp(ao, 0.0, 1.0), u.vol.y), u.vol.x);
  let hemi = mix(1.0 - u.vol.z, 1.0, 0.5 + 0.5 * n.y);
  let face = mix(1.0 - u.vol.w, 1.0, clamp(n.z, 0.0, 1.0));
  let key = mix(1.0 - u.key.x, 1.0, clamp(0.5 + 0.5 * dot(n, normalize(vec3f(-0.45, 0.6, 0.65))), 0.0, 1.0));
  return mix(u.col[7].rgb, vec3f(1.0), o * hemi * face * key);
}
@fragment fn fs_body(i: VOut, @builtin(front_facing) ff: bool) -> @location(0) vec4f {
  let n = normalize(i.n);
  let aa = max(fwidth(i.jd), 1e-4);
  let az = max(fwidth(i.lp.z), 1e-4);
  let base = u.col[min(i.piece, 4u)].rgb;
  var c = base * shade(i.ao, n);
  // the radial cuts between the pieces of the frame
  let cut = (1.0 - smoothstep(-aa, aa, i.jd)) * step(u.bowl.z, length(i.lp.xy));      // only on the ring of the frame
  // the joint on the side (where the white face meets the canto)
  let side = step(u.jnt.w - 0.004, length(i.lp.xy)) * step(f32(i.piece), 1.5);
  let jl = side * (1.0 - smoothstep(u.jnt.x - az, u.jnt.x + az, abs(i.lp.z - u.jnt.z)));
  c = mix(c, u.col[6].rgb, max(cut * step(f32(i.piece), 3.5), jl) * u.jnt.y);
  // the bowl: milky, luminous; brighter toward its center; it lights up as you walk in
  if (i.piece == 4u) {
    // a luminous concave space: cooler and a little darker at its rim, lighter toward its center (light at the end)
    let center = pow(1.0 - clamp(i.rr, 0.0, 1.0), u.bowl.x);
    var cb = mix(u.col[8].rgb, u.col[4].rgb, center);
    // grazing angles darker: as you move, the concavity reads by itself (a camera term, fine in an unlit material)
    let V = normalize(u.cam.xyz - i.lp);
    let graze = pow(1.0 - clamp(abs(dot(n, V)), 0.0, 1.0), 2.0);
    cb *= 1.0 - u.bowl.y * graze;
    c = cb * mix(u.col[7].rgb, vec3f(1.0), mix(1.0, pow(clamp(i.ao, 0.0, 1.0), u.vol.y), u.vol.x * 0.35));
    let g = clamp(u.glow.x * (1.0 - u.glow.y + u.glow.y * (0.3 + 0.7 * center)), 0.0, 1.5);
    c = mix(c, u.col[5].rgb, clamp(g, 0.0, 1.0));
  }
  // the inside of a piece (seen from behind): decided by the normal (the lathe's winding changes with the rows' direction)
  if (dot(n, normalize(u.cam.xyz - i.lp)) < -0.05) { c = base * mix(u.col[7].rgb, vec3f(1.0), 0.72); }
  return vec4f(lin2srgb(c) + (hash12(i.pos.xy + u.cam.w) - 0.5) / 255.0, 1.0);
}
// the fade to white (full screen, on top)
struct BOut { @builtin(position) pos: vec4f, @location(0) ndc: vec2f };
@vertex fn vs_bg(@builtin(vertex_index) vi: u32) -> BOut {
  var c = array<vec2f, 3>(vec2f(-1.0, -1.0), vec2f(3.0, -1.0), vec2f(-1.0, 3.0));
  var o: BOut; o.pos = vec4f(c[vi], 0.0, 1.0); o.ndc = c[vi]; return o;
}
@fragment fn fs_bg(i: BOut) -> @location(0) vec4f {
  let t = clamp(i.ndc.y * 0.5 + 0.5, 0.0, 1.0);
  return vec4f(lin2srgb(mix(u.bgBot.rgb, u.bgTop.rgb, t)), 1.0);
}
@fragment fn fs_fade(i: BOut) -> @location(0) vec4f {
  let a = clamp(u.glow.w, 0.0, 1.0);
  return vec4f(vec3f(a), a);                   // premultiplied white
}
`;
}
