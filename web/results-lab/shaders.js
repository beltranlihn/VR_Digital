// shaders.js — Results Lab WGSL: what is new here (the HUD, the container and the soul use the Charge Lab's shader as
// they are). Everything unlit, as on the Quest: fixed light written in the material, no scene lights.
//  · the DOME on the left cradle: a glass cap (rim + one soft baked highlight, very little body) and, for the "night"
//    design, a dark interior that makes the drawing's light read inside the white HUD;
//  · the DRAWING inside it, three designs from the same strokes:
//      A "As drawn"     the flat ribbons of the brush (Tilt Brush-like), in their ink, unlit;
//      B "Light"        the strokes as threads of light (camera-facing, a bright core), in a night globe;
//      C "Sculpture"    the strokes as round matte tubes, stone tinted by their ink, with the HUD's fixed light;
//    the drawing draws itself again (the order it was drawn) with a bright pen tip;
//  · the black that opens at the start.
export const R_UNIFORMS = [
  ['viewProj', 'm4'],
  ['domeM', 'm4'],    // dome space (unit radius; z toward you) → world
  ['drawM', 'm4'],    // drawing space (m, as drawn) → world: the fit into the dome and the slow turn
  ['cam', 'v4'],      // eye (world), time
  ['dome', 'v4'],     // shown 0..1, rim strength, body opacity, design (0 A, 1 B, 2 C)
  ['domeC', 'v4'],    // rim colour (linear), highlight strength
  ['night', 'v4'],    // night interior: colour (linear), strength
  ['draw', 'v4'],     // reveal (0..1 of the drawing time), width scale, brightness, shown 0..1
  ['draw2', 'v4'],    // thread width (m), thread glow, sculpture tint 0..1, tip glow
  ['fade', 'v4'],     // black over everything 0..1
  ['you', 'v4'],      // where you were (drawing space: the head), its size (m)
  ['you2', 'v4'],     // strength, design (0 A, 1 B, 2 C), -, -
];
export function rLayout() {
  const off = {}; let o = 0; let wgsl = 'struct RU {\n';
  for (const [n, t] of R_UNIFORMS) { off[n] = o; if (t === 'm4') { wgsl += `  ${n}: mat4x4f,\n`; o += 16; } else { wgsl += `  ${n}: vec4f,\n`; o += 4; } }
  return { off, floats: o, wgsl: wgsl + '};\n' };
}
export function rShader(structWgsl) {
  return /* wgsl */`
${structWgsl}
@group(0) @binding(0) var<uniform> r: RU;
fn lin2srgb(c: vec3f) -> vec3f {
  let x = clamp(c, vec3f(0.0), vec3f(1.0));
  return select(1.055 * pow(x, vec3f(1.0 / 2.4)) - 0.055, x * 12.92, x <= vec3f(0.0031308));
}
fn hash12(p: vec2f) -> f32 { var p3 = fract(vec3f(p.x, p.y, p.x) * 0.1031); p3 += dot(p3, p3.yzx + 33.33); return fract((p3.x + p3.y) * p3.z); }

// ------------------------------------------------------------------ the dome (glass cap) and its night interior
struct DOut { @builtin(position) pos: vec4f, @location(0) w: vec3f, @location(1) n: vec3f, @location(2) l: vec3f };
@vertex fn vs_dome(@location(0) p: vec3f, @location(1) n: vec3f) -> DOut {
  var o: DOut;
  let w = (r.domeM * vec4f(p, 1.0)).xyz;
  o.pos = r.viewProj * vec4f(w, 1.0); o.w = w; o.n = normalize((r.domeM * vec4f(n, 0.0)).xyz); o.l = p;
  return o;
}
@fragment fn fs_dome(i: DOut) -> @location(0) vec4f {
  let V = normalize(r.cam.xyz - i.w);
  let n = normalize(i.n);
  if (dot(n, V) < 0.0) { discard; }                       // only the outside of the glass
  let nv = clamp(dot(n, V), 0.0, 1.0);
  let fr = pow(1.0 - nv, 2.5);
  let edge = pow(1.0 - nv, 9.0);                         // the very edge of the glass: a fine, deeper line
  // one soft highlight and a long thin streak, baked in the dome's own space (upper left, like a window far away)
  let q = normalize(i.l);
  let L = normalize(vec3f(-0.55, 0.62, 0.56));
  let sp = max(dot(q, L), 0.0);
  let sx = (dot(q, normalize(vec3f(0.62, 0.55, 0.0))) - 0.05) / 0.035;      // (pow of a negative base is NaN in WGSL)
  let streak = exp(-sx * sx) * smoothstep(0.2, 0.75, q.z) * smoothstep(-0.2, 0.6, -q.x + q.y);
  let h = (pow(sp, 60.0) * 1.2 + 0.18 * pow(sp, 8.0) + 0.35 * streak) * r.domeC.w;
  let foot = (1.0 - smoothstep(0.0, 0.08, i.l.z)) * 0.5;         // where the glass meets the cradle
  var c = mix(r.domeC.rgb, r.domeC.rgb * 0.62, edge);
  c = mix(c, vec3f(1.0), clamp(h * 1.6, 0.0, 1.0));
  let a = clamp(r.dome.z + fr * r.dome.y * 0.6 + edge * 0.5 + h + foot * 0.4, 0.0, 1.0) * r.dome.x;
  return vec4f(lin2srgb(c) * a, a);
}
@fragment fn fs_night(i: DOut) -> @location(0) vec4f {
  // the inside of the globe seen through the glass (its far side): dark, a little lighter at the bottom like a well
  if (dot(normalize(i.n), normalize(r.cam.xyz - i.w)) > 0.0) { discard; }
  let q = normalize(i.l);
  let g = 0.75 + 0.25 * smoothstep(-1.0, 0.6, -q.y);
  let c = r.night.rgb * g;
  let a = r.night.w * r.dome.x;
  return vec4f(lin2srgb(c) * a, a);
}

// ------------------------------------------------------------------ the drawing
// vertex: p (m, drawing space), tangent, side (ribbon side / tube ring direction), ink, width (m), drawn at (0..1), u (m), flag (±1 ribbon side, 0 tube)
struct SOut { @builtin(position) pos: vec4f, @location(0) col: vec3f, @location(1) td: f32, @location(2) x: f32, @location(3) n: vec3f, @location(4) w: vec3f, @location(5) lp: vec3f };
fn drawW(p: vec3f) -> vec3f { return (r.drawM * vec4f(p, 1.0)).xyz; }
@vertex fn vs_stroke(@location(0) p: vec3f, @location(1) t: vec3f, @location(2) s: vec3f, @location(3) col: vec3f, @location(4) e: vec4f) -> SOut {
  var o: SOut;
  let design = u32(r.dome.w + 0.5);
  let wid = e.x * r.draw.y;
  var wp: vec3f;
  var nn = vec3f(0.0, 0.0, 1.0);
  let c0 = drawW(p);
  if (design == 1u) {
    // a thread of light: a strip that always faces you, of a fixed width in the world
    let T = normalize((r.drawM * vec4f(t, 0.0)).xyz);
    let V = normalize(r.cam.xyz - c0);
    let side = normalize(cross(T, V) + vec3f(1e-6, 0.0, 0.0));
    wp = c0 + side * e.w * r.draw2.x * 0.5;
  } else if (design == 2u) {
    wp = drawW(p + s * wid * 0.5 * 0.85);                  // a round tube (a little thinner than the ribbon)
    nn = normalize((r.drawM * vec4f(s, 0.0)).xyz);
  } else {
    wp = drawW(p + s * wid * 0.5 * e.w);                   // the flat ribbon
    nn = normalize((r.drawM * vec4f(cross(t, s), 0.0)).xyz);
  }
  o.pos = r.viewProj * vec4f(wp, 1.0); o.col = col; o.td = e.y; o.x = e.w; o.n = nn; o.w = wp; o.lp = p;
  return o;
}
fn tip(td: f32) -> f32 {
  let rv = r.draw.x;
  if (rv >= 0.999) { return 0.0; }
  let x = (rv - td) / 0.004;
  return exp(-x * x);
}
@fragment fn fs_ribbon(i: SOut, @builtin(front_facing) ff: bool) -> @location(0) vec4f {
  if (i.td > r.draw.x) { discard; }
  let V = normalize(r.cam.xyz - i.w);
  let face = abs(dot(normalize(i.n), V));
  var c = i.col * mix(0.78, 1.0, face) * select(0.86, 1.0, ff) * r.draw.z;
  c = mix(c, vec3f(1.0), tip(i.td) * r.draw2.w);
  return vec4f(lin2srgb(c) + (hash12(i.pos.xy) - 0.5) / 255.0, 1.0);
}
@fragment fn fs_thread(i: SOut) -> @location(0) vec4f {
  if (i.td > r.draw.x) { discard; }
  let x = abs(i.x);
  let core = exp(-x * x * 18.0);
  let halo = exp(-x * x * 3.0) * r.draw2.y;
  let lum = (core + halo * 0.55) * r.draw.z;
  var c = mix(i.col * 1.4, vec3f(1.0), core * 0.55);
  c = mix(c, vec3f(1.0), tip(i.td) * r.draw2.w);
  let a = clamp(lum, 0.0, 1.0);
  return vec4f(lin2srgb(c) * a, a * 0.85);
}
@fragment fn fs_tube(i: SOut) -> @location(0) vec4f {
  if (i.td > r.draw.x) { discard; }
  // the HUD's fixed light: hemisphere (lighter above), a key from the upper left, the face toward you
  let n = normalize(i.n);
  let stone = vec3f(0.85, 0.83, 0.80);
  let base = mix(stone, i.col, r.draw2.z);
  let hemi = mix(0.62, 1.0, 0.5 + 0.5 * n.y);
  let key = mix(0.7, 1.0, clamp(0.5 + 0.5 * dot(n, normalize(vec3f(-0.45, 0.6, 0.65))), 0.0, 1.0));
  // a little darker toward the inside of the drawing (where it is closed in)
  let occ = mix(0.72, 1.0, smoothstep(0.2, 1.1, length(i.lp - vec3f(0.0, 1.2, 0.0))));
  let shade = vec3f(0.40, 0.44, 0.56);
  var c = base * mix(shade, vec3f(1.0), hemi * key * occ) * r.draw.z;
  c = mix(c, vec3f(1.0), tip(i.td) * r.draw2.w);
  return vec4f(lin2srgb(c) + (hash12(i.pos.xy) - 0.5) / 255.0, 1.0);
}

// ------------------------------------------------------------------ where you were: a small pearl at the centre of the drawing
struct YOut { @builtin(position) pos: vec4f, @location(0) uv: vec2f };
@vertex fn vs_you(@builtin(vertex_index) vi: u32) -> YOut {
  var Cn = array<vec2f, 6>(vec2f(-1.0, -1.0), vec2f(1.0, -1.0), vec2f(1.0, 1.0), vec2f(-1.0, -1.0), vec2f(1.0, 1.0), vec2f(-1.0, 1.0));
  let c = (r.drawM * vec4f(r.you.xyz, 1.0)).xyz;
  let V = normalize(r.cam.xyz - c); let R = normalize(cross(vec3f(0.0, 1.0, 0.0), V)); let U = cross(V, R);
  let q = Cn[vi];
  var o: YOut; o.pos = r.viewProj * vec4f(c + (R * q.x + U * q.y) * r.you.w * 2.2 + V * r.you.w, 1.0); o.uv = q * 2.2;
  return o;
}
@fragment fn fs_you(i: YOut) -> @location(0) vec4f {
  let d = length(i.uv);
  let night = r.you2.y > 0.5 && r.you2.y < 1.5;
  let aa = fwidth(d);
  let body = 1.0 - smoothstep(1.0 - aa, 1.0 + aa, d);
  // on the light designs a small matte pearl (pale blue, lit from the upper left, a fine darker edge); in the night a light
  let lit = mix(vec3f(0.36, 0.45, 0.66), vec3f(0.93, 0.95, 1.0), 1.0 - smoothstep(-0.5, 0.9, i.uv.y * -0.6 + i.uv.x * 0.45 + d * 0.55));
  let rx = (d - 0.95) / 0.1;
  let ring = exp(-rx * rx);
  var c = mix(lit, vec3f(0.22, 0.26, 0.36), ring * 0.6 * body);
  var a = body;
  if (night) { let g = exp(-d * d * 0.9) * 0.55; c = vec3f(1.0); a = clamp(body + g, 0.0, 1.0); }
  a *= r.you2.x * r.draw.w;
  return vec4f(lin2srgb(c) * a, a);
}

// ------------------------------------------------------------------ the black that opens
struct FOut { @builtin(position) pos: vec4f };
@vertex fn vs_full(@builtin(vertex_index) vi: u32) -> FOut {
  var o: FOut; let p = vec2f(f32((vi << 1u) & 2u), f32(vi & 2u)) * 2.0 - 1.0; o.pos = vec4f(p, 0.0, 1.0); return o;
}
@fragment fn fs_black(i: FOut) -> @location(0) vec4f { let a = clamp(r.fade.x, 0.0, 1.0); return vec4f(0.0, 0.0, 0.0, a); }
`;
}

// the results on the HUD's window: appended to the Charge Lab's shader (same vertex: vs_body), its texture in group 1.
// The window's rectangle (HUD cm) maps the canvas; the sheet keeps its colour, the drawn content goes over it.
export const PANEL_WGSL = /* wgsl */`
struct PanelU { rect: vec4f, look: vec4f };   // x0, y0, x1, y1 (cm) · sheet opacity, content shown, -, -
@group(1) @binding(0) var panelTex: texture_2d<f32>;
@group(1) @binding(1) var panelSmp: sampler;
@group(1) @binding(2) var<uniform> pu: PanelU;
@fragment fn fs_panel(i: VOut) -> @location(0) vec4f {
  let uv = vec2f((i.lp.x - pu.rect.x) / (pu.rect.z - pu.rect.x), (pu.rect.w - i.lp.y) / (pu.rect.w - pu.rect.y));
  let t = textureSample(panelTex, panelSmp, clamp(uv, vec2f(0.0), vec2f(1.0))) * pu.look.y;   // premultiplied (sRGB)
  let sheetA = pu.look.x;
  let sheet = lin2srgb(u.col[5].rgb);
  let rgb = sheet * sheetA * (1.0 - t.a) + t.rgb;
  let a = sheetA * (1.0 - t.a) + t.a;
  return vec4f(rgb, a);
}
`;
