// tunnel2.js — the Mind tunnel built in BLENDER (tools/tunel_mind/gen_tunel.py), the Breath way: a clean offline mesh with
// 4 baked poses (same topology) blended in the vertex shader. Per vertex, data/tunel.bin carries 4 x position and
// 4 x (normal, cavity). A WAVE of pose blending travels down the tunnel toward the viewer: the mesh never moves, the
// deformation comes at you. Unlit: dark two-colour shading from the glowing core, crevices sink into shade, dark fog.

export const TUNNEL2_WGSL = /* wgsl */`
struct TB {
  viewProj: mat4x4f,
  eye: vec4f,      // camera, time
  wave: vec4f,     // phase (m travelled), wavelength (m), global morph clock, deformation gain (1 = the baked poses)
  lit: vec4f,      // lit colour (linear), brightness
  shd: vec4f,      // shade colour (linear), shadow contrast (gamma)
  fog: vec4f,      // fog colour (linear), fog density
  L: vec4f,        // shade direction bias, weight of "toward the axis"
  p: vec4f,        // fog start, cavity strength, end fade start, 0
};
@group(0) @binding(0) var<uniform> t: TB;

struct V2 { @builtin(position) pos: vec4f, @location(0) wp: vec3f, @location(1) nrm: vec3f, @location(2) cav: f32 };

@vertex fn vs_b(@location(0) p0: vec3f, @location(1) p1: vec3f, @location(2) p2: vec3f, @location(3) p3: vec3f,
                @location(4) n0: vec4f, @location(5) n1: vec4f, @location(6) n2: vec4f, @location(7) n3: vec4f) -> V2 {
  // the blend position along the 4-pose cycle depends on x + phase: the pattern slides toward the viewer
  let u = (p0.x + t.wave.x) / t.wave.y + t.wave.z;
  var w = vec4f(0.0);
  for (var i = 0; i < 4; i++) { w[i] = pow(max(cos(6.2831853 * (u - f32(i)) / 4.0), 0.0), 2.0); }
  w = w / max(w.x + w.y + w.z + w.w, 1e-4);
  // GAIN: the blend is pushed away from the mean of the 4 poses (1 = as baked, 2 = twice the motion). In Unreal the same
  // line goes in the WPO: offset = mean + (blend - mean) * gain.
  let pm = (p0 + p1 + p2 + p3) * 0.25;
  let nm = (n0 + n1 + n2 + n3) * 0.25;
  let p = pm + (p0 * w.x + p1 * w.y + p2 * w.z + p3 * w.w - pm) * t.wave.w;
  let nc = nm + (n0 * w.x + n1 * w.y + n2 * w.z + n3 * w.w - nm) * t.wave.w;
  var o: V2;
  o.pos = t.viewProj * vec4f(p, 1.0);
  o.wp = p; o.nrm = nc.xyz; o.cav = nc.w;
  return o;
}

fn toSrgbB(c: vec3f) -> vec3f {
  let x = clamp(c, vec3f(0.0), vec3f(1.0));
  return select(1.055 * pow(x, vec3f(1.0 / 2.4)) - 0.055, x * 12.92, x <= vec3f(0.0031308));
}

@fragment fn fs_b(v: V2) -> @location(0) vec4f {
  let n = normalize(v.nrm + vec3f(1e-6, 0.0, 0.0));
  let toAxis = -normalize(vec3f(0.0, v.wp.y, v.wp.z) + vec3f(0.0, 1e-5, 0.0));
  let L = normalize(toAxis * t.L.w + t.L.xyz);
  // matte Lambert, no wrap, contrast gamma: the shade side really goes dark
  let dif = pow(clamp(dot(n, L), 0.0, 1.0), t.shd.w);
  var col = mix(t.shd.rgb, t.lit.rgb, dif) * t.lit.w;
  // crevices sink into shade (baked cavity: + concave, - convex)
  col *= 1.0 - t.p.y * smoothstep(0.0, 0.6, v.cav);
  // dark fog by distance; it also closes both ends of the mesh (x from -6 to 26 m)
  let d = length(v.wp - t.eye.xyz);
  var f = 1.0 - exp(-max(d - t.p.x, 0.0) * t.fog.w);
  f = max(f, max(smoothstep(t.p.z, t.p.z + 7.0, v.wp.x), smoothstep(2.5, 5.5, -v.wp.x)));
  col = mix(col, t.fog.rgb, f);
  return vec4f(toSrgbB(col), 1.0);
}
`;

export async function loadTunnel2(device, url = './data/tunel.bin') {
  const r = await fetch(url);
  if (!r.ok) throw new Error('tunnel data not found: ' + url + ' (run gen_tunel.py step=export)');
  const buf = await r.arrayBuffer();
  const dv = new DataView(buf);
  if (String.fromCharCode(...new Uint8Array(buf, 0, 4)) !== 'TUNL') throw new Error('bad tunnel file');
  const hl = dv.getUint32(4, true);
  const head = JSON.parse(new TextDecoder().decode(new Uint8Array(buf, 8, hl)));
  const vOff = 8 + hl, vBytes = head.n * head.stride, iOff = vOff + vBytes;
  const vb = device.createBuffer({ size: vBytes, usage: GPUBufferUsage.VERTEX | GPUBufferUsage.COPY_DST });
  device.queue.writeBuffer(vb, 0, buf, vOff, vBytes);
  const iBytes = head.ntri * 12;
  const ib = device.createBuffer({ size: iBytes, usage: GPUBufferUsage.INDEX | GPUBufferUsage.COPY_DST });
  device.queue.writeBuffer(ib, 0, buf, iOff, iBytes);
  const attrs = [];
  for (let k = 0; k < 4; k++) attrs.push({ shaderLocation: k, offset: k * 12, format: 'float32x3' });
  for (let k = 0; k < 4; k++) attrs.push({ shaderLocation: 4 + k, offset: 48 + k * 4, format: 'snorm8x4' });
  return { head, vb, ib, count: head.ntri * 3, layout: { arrayStride: head.stride, attributes: attrs } };
}
