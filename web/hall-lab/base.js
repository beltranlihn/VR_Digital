// base.js — the base (the centerpiece under the oculus), redone in the language of the objects: a stone in layers.
// A low disc with a crisp rounded edge and a set-in shadow line at its foot (it floats); its top is a ring cut in
// pieces by joints that turn (like the hang's petals), around a shallow nest (the objects' pale back). In the nest
// floats the plate: a lens with a rounded edge, its underside pale, tilted a few degrees. It lives in a baked,
// seamless loop: the plate's tilt goes around (its high edge travels the circle once per loop: a slow wobble, no
// spin), the ring turns the other way by one piece per loop, and the plate breathes (a few mm) six times per loop.
// Lathe, meters, y up; the room's vertex format (12 floats): piece 10, jd = layer * 2 + kind
// (layer 0 body, 1 ring, 2 plate · kind 1 = set-in / pale), rr = radius.
export const BASE = {
  R: 1.25, H: 0.12, e: 0.015, gF: 0.025, dF: 0.025,     // the disc: radius, height, edge, set-in at its foot
  Rn: 0.80, D: 0.04,                                     // the nest: radius, depth at its center
  Rp: 0.66, T: 0.03, C: 0.012, ep: 0.012, rJ: 0.38,      // the plate: radius, edge thickness, dome, edge radius, its ring joint
  gap: 0.012,                                            // the plate never comes closer to the nest than this
};
export const nestY = r => BASE.H - BASE.D * (1 - Math.min(1, (r / BASE.Rn) ** 2));
// the plate's bottom center height at rest (tilt in radians, breath in m): its low edge just floats above the nest
export const plateY0 = (tilt, breath) => nestY(BASE.Rp) + BASE.Rp * Math.sin(tilt) + BASE.gap + breath;

export function buildBase(NT = 192) {
  const { R, H, e, gF, dF, Rn, D, Rp, T, C, ep } = BASE;
  const strips = [];
  const S = (layer, kind, pts, ao = 1) => strips.push({ code: layer * 2 + kind, pts, ao });
  const round = (cx, cy, a0, a1, rad, n = 6) => { const o = []; for (let k = 0; k <= n; k++) { const a = a0 + (a1 - a0) * k / n; o.push([cx + rad * Math.cos(a), cy + rad * Math.sin(a)]); } return o; };
  // the nest (pale), from the center out to its rim
  const nest = []; for (let k = 0; k <= 16; k++) { const r = Rn * k / 16; nest.push([r, H - D * (1 - (r / Rn) ** 2)]); }
  S(0, 1, nest, 0.85);
  // the ring: its top, the rounded edge, the face down to the set-in
  S(1, 0, [[Rn, H], [(Rn + R) / 2, H], [R - e, H], ...round(R - e, H - e, Math.PI / 2, 0, e).slice(1), [R, gF]]);
  // the set-in at the foot: its ceiling, its back (down under the floor)
  S(0, 1, [[R, gF], [R - dF, gF]], 0.7);
  S(0, 1, [[R - dF, gF], [R - dF, -0.03]], 0.7);
  // the plate (its own frame: bottom center at the origin): the pale underside, the rounded edge, the domed top
  // (traversed with its outside on the left: the top outward, the edge down, the underside back in)
  const top = []; for (let k = 0; k <= 14; k++) { const r = (Rp - ep) * k / 14; top.push([r, T + C * (1 - (r / Rp) ** 2)]); }
  const yE = top[top.length - 1][1];
  S(2, 0, [...top, ...round(Rp - ep, yE - ep, Math.PI / 2, 0, ep).slice(1), ...round(Rp - ep, ep, 0, -Math.PI / 2, ep)]);
  S(2, 1, [[Rp - ep, 0], [(Rp - ep) / 2, 0], [0, 0]], 0.9);
  const verts = [], idx = [];
  const TAU = Math.PI * 2;
  for (const st of strips) {
    const P = st.pts, v0 = verts.length / 12;
    for (let i = 0; i < P.length; i++) {
      const a = P[Math.max(0, i - 1)], b = P[Math.min(P.length - 1, i + 1)];
      let dr = b[0] - a[0], dy = b[1] - a[1]; const l = Math.hypot(dr, dy) || 1; dr /= l; dy /= l;
      const nr = -dy, ny = dr;                           // the outside is on the left of the traversal
      const [r, y] = P[i];
      for (let j = 0; j <= NT; j++) {
        const t = TAU * j / NT, c = Math.cos(t), sn = Math.sin(t);
        verts.push(r * sn, y, r * c, nr * sn, ny, nr * c, st.ao, 10, st.code, r, t, 0);
      }
    }
    for (let i = 0; i < P.length - 1; i++) for (let j = 0; j < NT; j++) {
      const a = v0 + i * (NT + 1) + j, b = a + 1, c = a + NT + 1, d = c + 1;
      idx.push(a, c, b, b, c, d);
    }
  }
  return { data: new Float32Array(verts), idx: new Uint32Array(idx) };
}
