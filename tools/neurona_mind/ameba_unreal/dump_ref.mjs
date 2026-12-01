// dump_ref.mjs — reference data from the approved lab (web/neurona-lab/neuron.js) for the Unreal port test:
// the mesh attributes and the skeleton (prims, own, pieces, arms) for a few (activity, clock) cases.
import * as N from '../../../web/neurona-lab/neuron.js';
import { writeFileSync } from 'fs';
export const CASES = [[0.0, 40.0], [0.35, 57.3], [0.7, 123.9], [1.0, 311.2], [0.5, 1000.0]];
const m = N.buildMesh();
writeFileSync('mesh_attr.f32', Buffer.from(m.verts.buffer));
writeFileSync('mesh_idx.u32', Buffer.from(m.idx.buffer));
const out = [];
for (const [a, T] of CASES) {
  const Rc = N.skeleton(a, T);
  out.push({ a, T, Rc, prims: Array.from(N.prims), own: Array.from(N.own), pieces: Array.from(N.pieces), arms: Array.from(N.arms) });
}
writeFileSync('ref_skeleton.json', JSON.stringify(out));
console.log('verts', m.verts.length / 4, 'tris', m.idx.length / 3, 'cases', out.length);
