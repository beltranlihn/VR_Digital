// shaders.js — the neuron's material. The VERTEX shader is what goes into the Unreal material (World Position Offset
// Custom node) almost line by line; the FRAGMENT shader is the unlit matte shading (Emissive).
//
// Per vertex (VS):
//   1. origin + ray: sphere pieces start at the droplet centre along the vertex direction; tube pieces start on the arm's
//      Bezier at u, perpendicular to it (ring framed against the arm's own reference vector).
//   2. PREFILTER: keep only the primitives whose bounds (+ smoothness + ownership slack) touch the ray. One cheap test
//      per primitive, then every evaluation below loops over ~5-15 instead of 89.
//   3. PROJECT (= MB_ProjectVertex of Breath's metaball): trace from inside (s += -F), 2 bounded Newton steps, then
//      clamp to the border of the piece's ownership cell by bisection (so pieces meet without z-fighting).
//   4. NORMAL = analytic gradient of the field; THICKNESS = the field at a point sunk thickD inside (for the colour).
// The field is a GROUP-WISE smooth-min: each arm joins itself with tiny smoothness, then the whole arm joins the rest
// with its own big smoothness (sequential smooth-min left hard creases that travelled and flickered).

export const WGSL = /* wgsl */`
struct Prim { a: vec4f, b: vec4f, c: vec4f, d: vec4f };   // (type,a.xyz) (b.xyz,ra) (rb,k,group,kgroup) (centre,R)
struct Piece { a: vec4f, b: vec4f };                        // (kind, group, arm, reach) (centre.xyz, 0)
struct Arm { c0: vec4f, c1: vec4f, c2: vec4f, c3: vec4f, rf: vec4f };
struct U {
  viewProj: mat4x4f,
  eye: vec4f,            // xyz camera
  p0: vec4f,             // nPrims, thickD, delta, tol
  p1: vec4f,             // oslack, debugPieces, nTrace, nBis
  light: vec4f,          // xyz dir, wrap
  thin: vec4f,           // rgb, lightLo
  thick: vec4f,          // rgb, lightAmt
  rim: vec4f,            // rgb, rimAmt
  p2: vec4f,             // rimPow, thickLo, thickHi, thickMax
  camR: vec4f,           // camera right, time
  camU: vec4f,           // camera up, particle size
  part: vec4f,           // particle amount, distance, twinkle, seam-fix reach
  shade: vec4f,          // mode (0 thickness, 1 two colours = Breath metaball), brightness, smooth arm normals, seam fix
  cLight: vec4f,         // two colours: light colour (linear)
  cShadow: vec4f,        // two colours: shadow colour (linear)
  L2: vec4f,             // two colours: light direction
  p3: vec4f,             // normal smoothing radius, 0, 0, 0
  model: vec4f,          // world offset xyz, scale (the neuron floating in the tunnel)
};
@group(0) @binding(0) var<uniform> u: U;
@group(0) @binding(1) var<storage, read> prims: array<Prim>;
@group(0) @binding(2) var<storage, read> owns: array<Prim>;
@group(0) @binding(3) var<storage, read> pieces: array<Piece>;
@group(0) @binding(4) var<storage, read> arms: array<Arm>;

const MAXSEL: u32 = 48u;
var<private> sel: array<u32, 48>;
var<private> ns: u32;

fn primDist(a: vec4f, b: vec4f, c: vec4f, p: vec3f) -> vec4f {
  if (a.x < 0.5) {
    let v = p - a.yzw; let l = length(v) + 1e-9;
    return vec4f(l - b.w, v / l);
  }
  let A = a.yzw; let ba = b.xyz - A; let pa = p - A;
  let h = clamp(dot(pa, ba) / (dot(ba, ba) + 1e-12), 0.0, 1.0);
  let q = pa - ba * h; let l = length(q) + 1e-9;
  return vec4f(l - mix(b.w, c.x, h), q / l);
}

fn smin(r: vec4f, d: vec4f, k: f32) -> vec4f {
  let h = clamp(0.5 + 0.5 * (r.x - d.x) / k, 0.0, 1.0);
  return vec4f(mix(r.x, d.x, h) - k * h * (1.0 - h), mix(r.yzw, d.yzw, h));
}

// group-wise smooth-min over the selected list -> (F, grad)
fn field(p: vec3f) -> vec4f {
  var res = vec4f(1e5, 0.0, 0.0, 0.0);
  var gd = vec4f(1e5, 0.0, 0.0, 0.0);
  var cg = -1.0; var kg = 1.0;
  for (var t = 0u; t < ns; t++) {
    let P = prims[sel[t]];
    let d = primDist(P.a, P.b, P.c, p);
    if (P.c.z != cg) {
      if (cg >= 0.0) { res = smin(res, gd, kg); }
      cg = P.c.z; kg = P.c.w; gd = d;
    } else {
      gd = smin(gd, d, P.c.y);
    }
  }
  if (cg >= 0.0) { res = smin(res, gd, kg); }
  return res;
}

// the whole field (no prefilter), for the diagnostic view only
fn fieldAll(p: vec3f) -> vec4f {
  var res = vec4f(1e5, 0.0, 0.0, 0.0); var gd = vec4f(1e5, 0.0, 0.0, 0.0); var cg = -1.0; var kg = 1.0;
  for (var j = 0u; j < u32(u.p0.x); j++) {
    let P = prims[j];
    let d = primDist(P.a, P.b, P.c, p);
    if (P.c.z != cg) { if (cg >= 0.0) { res = smin(res, gd, kg); } cg = P.c.z; kg = P.c.w; gd = d; }
    else { gd = smin(gd, d, P.c.y); }
  }
  if (cg >= 0.0) { res = smin(res, gd, kg); }
  return res;
}

// ownership: d(own group) - min d(other groups), with the thin-shaft primitives
fn gap(p: vec3f, g: f32) -> f32 {
  var dg = 1e9; var dO = 1e9;
  for (var t = 0u; t < ns; t++) {
    let O = owns[sel[t]];
    let d = primDist(O.a, O.b, O.c, p).x;
    if (O.c.z == g) { dg = min(dg, d); } else { dO = min(dO, d); }
  }
  return dg - dO;
}

fn bez(A: Arm, t: f32) -> vec3f {
  let v = 1.0 - t;
  return A.c0.xyz * (v * v * v) + A.c1.xyz * (3.0 * v * v * t) + A.c2.xyz * (3.0 * v * t * t) + A.c3.xyz * (t * t * t);
}
fn bezD(A: Arm, t: f32) -> vec3f {
  let v = 1.0 - t;
  return (A.c1.xyz - A.c0.xyz) * (3.0 * v * v) + (A.c2.xyz - A.c1.xyz) * (6.0 * v * t) + (A.c3.xyz - A.c2.xyz) * (3.0 * t * t);
}

struct VOut {
  @builtin(position) pos: vec4f,
  @location(0) wp: vec3f,
  @location(1) nrm: vec3f,
  @location(2) thick: f32,
  @location(3) @interpolate(flat) piece: u32,
};

struct Surf { p: vec3f, n: vec3f, th: f32, f: f32 };

// the whole per-vertex job: from (direction or u/angle, piece) to a point on the amoeba's skin
fn surface(attr: vec4f, withThick: bool) -> Surf {
  let pi = u32(attr.w);
  let PC = pieces[pi];
  let g = PC.a.y;
  var o: vec3f; var dir: vec3f;
  if (PC.a.x < 0.5) {
    o = PC.b.xyz; dir = normalize(attr.xyz);
  } else {
    let A = arms[u32(PC.a.z)];
    o = bez(A, attr.x);
    let T = normalize(bezD(A, attr.x) + vec3f(1e-6, 0.0, 0.0));
    let n = normalize(cross(T, A.rf.xyz));
    let b = cross(T, n);
    dir = n * attr.y + b * attr.z;
  }
  let thickD = u.p0.y; let delta = u.p0.z; let tol = u.p0.w; let oslack = u.p1.x;
  let sm = PC.a.w;
  // ---- 2. prefilter
  ns = 0u;
  let nP = u32(u.p0.x);
  for (var j = 0u; j < nP; j++) {
    let P = prims[j];
    let c = P.d.xyz - o;
    let tt = clamp(dot(c, dir), -thickD, sm);
    let e = c - dir * tt;
    if ((P.c.z == g || length(e) < P.d.w + P.c.y + oslack) && ns < MAXSEL) { sel[ns] = j; ns++; }
  }
  // ---- 3. project
  var s = 0.0;
  for (var i = 0; i < i32(u.p1.z); i++) {
    let f = field(o + dir * s).x;
    if (f > -tol) { break; }
    s += -f * 0.9;
  }
  for (var i = 0; i < 2; i++) {
    let fg = field(o + dir * s);
    let st = clamp(-fg.x / max(dot(fg.yzw, dir), 0.1), -4.0 * tol, 4.0 * tol);
    s = max(s + st, 0.0);
  }
  var clamped = false;
  if (gap(o + dir * s, g) > delta) {
    clamped = true;
    var lo = 0.0; var hi = s;
    for (var i = 0; i < i32(u.p1.w); i++) {
      let m = 0.5 * (lo + hi);
      if (gap(o + dir * m, g) > delta) { hi = m; } else { lo = m; }
    }
    s = lo;
  }
  var p = o + dir * s;
  // SEAM FIX: a vertex clamped to its cell border lies a little INSIDE the body. In the concave membrane the triangle that
  // joins it to a vertex on the skin passes OUTSIDE the skin (a light sliver). If it is near the skin, push it back onto
  // the skin along the field gradient (2 Newton steps). Deep ones (far from any seam) stay inside, hidden.
  if (clamped && u.shade.w > 0.5) {
    for (var k = 0; k < 3; k++) {
      let fg = field(p);
      let w = 1.0 - smoothstep(u.part.w, u.part.w * 2.5, -fg.x);
      p = p - normalize(fg.yzw + vec3f(1e-9, 0.0, 0.0)) * fg.x * w;
    }
  }
  // ---- 4. normal + thickness
  var nr = normalize(field(p).yzw + vec3f(1e-9, 0.0, 0.0));
  // SMOOTH NORMALS, the same on every piece: average the gradient with 4 samples around p in the skin's tangent plane.
  // On smooth shapes (spheres, tubes) the samples are symmetric and the normal does not move; it only erases creases:
  // the joints between arm segments (seen as rings) and the arm roots. Same function on both sides of a seam: no step.
  if (u.shade.z > 0.5) {
    let hb = u.p3.x;
    let a0 = select(vec3f(0.0, 0.0, 1.0), vec3f(1.0, 0.0, 0.0), abs(nr.z) > 0.9);
    let t1 = normalize(cross(nr, a0)); let t2 = cross(nr, t1);
    var acc = 2.0 * nr;
    acc += normalize(field(p + t1 * hb).yzw + vec3f(1e-9, 0.0, 0.0));
    acc += normalize(field(p - t1 * hb).yzw + vec3f(1e-9, 0.0, 0.0));
    acc += normalize(field(p + t2 * hb).yzw + vec3f(1e-9, 0.0, 0.0));
    acc += normalize(field(p - t2 * hb).yzw + vec3f(1e-9, 0.0, 0.0));
    nr = normalize(acc);
  }
  var sf: Surf;
  sf.p = p; sf.n = nr; sf.th = 0.0; sf.f = 0.0;
  if (withThick) { sf.th = field(p - nr * thickD).x; } else { sf.f = field(p).x; }
  return sf;
}

@vertex fn vs(@location(0) attr: vec4f) -> VOut {
  let sf = surface(attr, true);
  var out: VOut;
  let wpos = u.model.xyz + sf.p * u.model.w;
  out.pos = u.viewProj * vec4f(wpos, 1.0);
  out.wp = wpos; out.nrm = sf.n; out.thick = sf.th; out.piece = u32(attr.w);
  return out;
}

// ---- CONTOUR PARTICLES: tiny quads; each runs the same projection from a mesh vertex (drifting slowly over the skin),
// floats a little outside along the normal and only shows where the skin is edge-on: they draw the outline.
struct POut {
  @builtin(position) pos: vec4f,
  @location(0) uv: vec2f,
  @location(1) a: f32,
};
@vertex fn vs_p(@location(0) attr: vec4f, @location(1) cs: vec4f) -> POut {
  let t = u.camR.w; let seed = cs.z;
  var at = attr;
  let pc = pieces[u32(attr.w)];
  if (pc.a.x < 0.5) {
    let w = vec3f(sin(t * 0.23 + seed * 37.0), sin(t * 0.19 + seed * 53.0), sin(t * 0.29 + seed * 71.0));
    at = vec4f(normalize(attr.xyz + 0.30 * w), attr.w);
  } else {
    let an = t * (0.25 * (seed - 0.5)) ;
    let c = cos(an); let s = sin(an);
    at = vec4f(clamp(attr.x + 0.06 * sin(t * 0.21 + seed * 29.0), 0.0, 1.0), attr.y * c - attr.z * s, attr.y * s + attr.z * c, attr.w);
  }
  let sf = surface(at, false);
  let V = normalize(u.eye.xyz - (u.model.xyz + sf.p * u.model.w));
  let edge = 1.0 - abs(dot(sf.n, V));
  let breathe = 0.6 + 0.4 * sin(t * 0.7 + seed * 41.0);
  let p = sf.p + sf.n * (u.part.y * breathe);
  let tw = mix(1.0, 0.5 + 0.5 * sin(t * (0.8 + seed) + seed * 97.0), u.part.z);
  var a = u.part.x * edge * edge * tw;
  if (sf.f < -0.015) { a = 0.0; }                       // buried (a collapsed vertex inside the body): hide
  var out: POut;
  let sz = u.camU.w * (0.7 + 0.6 * fract(seed * 13.7)) * u.model.w;
  out.pos = u.viewProj * vec4f(u.model.xyz + p * u.model.w + (u.camR.xyz * cs.x + u.camU.xyz * cs.y) * sz, 1.0);
  out.uv = cs.xy; out.a = a;
  return out;
}
@fragment fn fs_p(v: POut) -> @location(0) vec4f {
  // translucent mote (premultiplied alpha): soft gaussian edge, a pale lilac close to the skin's thin colour
  let r2 = dot(v.uv, v.uv);
  let a = clamp(v.a, 0.0, 1.0) * exp(-3.2 * r2) * (1.0 - smoothstep(0.8, 1.0, sqrt(r2)));
  let pc = select(vec3f(0.80, 0.72, 0.92), min(u.cLight.rgb * u.shade.y, vec3f(1.0)), u.shade.x > 0.5);
  return vec4f(toSrgb(pc) * a, a);
}



fn toSrgb(c: vec3f) -> vec3f {
  let x = clamp(c, vec3f(0.0), vec3f(1.0));
  return select(1.055 * pow(x, vec3f(1.0 / 2.4)) - 0.055, x * 12.92, x <= vec3f(0.0031308));
}
fn hash3(n: u32) -> vec3f {
  let x = f32((n * 2654435761u) % 1000u) / 1000.0;
  return vec3f(0.25 + 0.75 * fract(x * 7.13), 0.25 + 0.75 * fract(x * 3.71 + 0.3), 0.25 + 0.75 * fract(x * 5.19 + 0.6));
}

// unlit matte: colour follows THICKNESS (thick = deep violet, thin = pale lilac-pink), soft key light, velvet rim
@fragment fn fs(v: VOut) -> @location(0) vec4f {
  if (u.p1.y > 1.5) {                     // DIAGNOSTIC
    // red = the shading normal is more than 25 deg off the true skin normal (wrong-normal triangles at seams)
    let F = fieldAll(v.wp);
    if (dot(normalize(v.nrm), normalize(F.yzw + vec3f(1e-9, 0.0, 0.0))) < 0.906) { return vec4f(1.0, 0.0, 0.0, 1.0); }
    return vec4f(toSrgb(vec3f(0.12, 0.12, 0.16)), 1.0);
  }
  if (u.p1.y > 0.5) { return vec4f(toSrgb(hash3(v.piece + 1u)), 1.0); }
  let n = normalize(v.nrm);
  if (u.shade.x > 0.5) {
    // Breath metaball shading, literal: lerp(ColorShadow, ColorLight, saturate(dot(n, L) * 0.5 + 0.5)) * Brightness
    let tt = clamp(dot(n, normalize(u.L2.xyz)) * 0.5 + 0.5, 0.0, 1.0);
    return vec4f(toSrgb(mix(u.cShadow.rgb, u.cLight.rgb, tt) * u.shade.y), 1.0);
  }
  let V = normalize(u.eye.xyz - v.wp);
  let L = normalize(u.light.xyz);
  let w = clamp((dot(n, L) + u.light.w) / (1.0 + u.light.w), 0.0, 1.0);
  var t = clamp((v.thick - u.p2.y) / (u.p2.z - u.p2.y), 0.0, 1.0);
  t = t * t * (3.0 - 2.0 * t) * u.p2.w;
  var base = mix(u.thin.rgb, u.thick.rgb, t) * (u.thin.w + u.thick.w * w);
  let rim = pow(1.0 - abs(dot(n, V)), u.p2.x) * u.rim.w;
  let col = mix(base, u.rim.rgb, rim);
  return vec4f(toSrgb(col), 1.0);
}
`;
