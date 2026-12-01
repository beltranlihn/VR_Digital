// matte.js — shared WGSL for a truly matte body (Alma lab and Proto lab).
// What reads as metal: a bright rim, a specular sheen, sharp light/dark bands that follow every bump.
// What reads as matte (clay, chalk, unglazed porcelain, felt):
//   - rough diffuse (Oren-Nayar): the light flattens across the body, no hot spot, a little back-scatter
//   - shading normal softened toward the round body: the bumps show in the silhouette and gently in the light
//   - shadows lifted toward the body color: low contrast, no inky bands
//   - a velvet rim: grazing angles get softer and paler, never bright
//   - a fine grain fixed on the surface (fades with distance so it never shimmers in VR)
// Unreal: the same formulas in a Material Function (all ALU, no textures).
export const MATTE_WGSL = /* wgsl */`
fn matteDiffuse(N: vec3f, L: vec3f, V: vec3f, rough: f32, wrap: f32) -> f32 {
  let s2 = rough * rough;
  let A = 1.0 - 0.5 * s2 / (s2 + 0.33);
  let B = 0.45 * s2 / (s2 + 0.09);
  let nl = dot(N, L);
  let nv = clamp(dot(N, V), 0.0, 1.0);
  let ti = acos(clamp(nl, 0.0, 1.0));
  let tr = acos(nv);
  let lp = L - N * nl;
  let vp = V - N * nv;
  let cphi = max(0.0, dot(normalize(lp + vec3f(1e-5, 0.0, 0.0)), normalize(vp + vec3f(1e-5, 0.0, 0.0))));
  let on = A + B * cphi * sin(max(ti, tr)) * min(tan(min(ti, tr)), 4.0);
  let w = clamp((nl + wrap) / (1.0 + wrap), 0.0, 1.0);
  return clamp(w * on / (A + 0.25 * B), 0.0, 1.0);
}
fn grain3(p: vec3f) -> f32 {
  return sin(p.x + 1.7 * sin(p.y * 0.83)) * sin(p.y * 1.31 + 1.3 * sin(p.z * 0.71)) * sin(p.z * 1.13 + 1.1 * sin(p.x * 0.97));
}
fn luma(c: vec3f) -> f32 { return dot(c, vec3f(0.2126, 0.7152, 0.0722)); }
`;
