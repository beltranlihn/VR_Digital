"""arb_refine.py - adaptive refinement of the bud mesh by its FINAL (bloomed) edge lengths.

The flow stretches some regions a lot (that is where the folds are made). We split, in REST space, every edge whose
length after the flow exceeds h; the new vertex is the rest midpoint and is then carried by the same flow, so the
surface is the same one, just sampled more densely where it needs it. Edge split = conforming (both triangles that
share the edge are split at the same new vertex). Repeated until no edge is longer than h (or a vertex cap).
"""
import numpy as np


def _edges(tris):
    e = np.concatenate([tris[:, [0, 1]], tris[:, [1, 2]], tris[:, [2, 0]]])
    t = np.concatenate([np.arange(len(tris))] * 3)
    k = np.concatenate([np.zeros(len(tris), int), np.ones(len(tris), int), np.full(len(tris), 2)])
    return e, t, k


def refine(P0, tris, attrs, final_fn, h=0.03, max_verts=120000, max_pass=12, verbose=True):
    """P0 (n,3) rest points, tris (m,3), attrs dict of per-vertex arrays (interpolated at midpoints),
    final_fn(P0, attrs) -> final points. Returns P0, tris, attrs."""
    P0 = P0.copy(); tris = tris.copy(); attrs = {k: v.copy() for k, v in attrs.items()}
    for it in range(max_pass):
        Pf = final_fn(P0, attrs)
        e, t, k = _edges(tris)
        a = np.minimum(e[:, 0], e[:, 1]); b = np.maximum(e[:, 0], e[:, 1])
        L = np.linalg.norm(Pf[a] - Pf[b], axis=1)
        restL = np.linalg.norm(P0[a] - P0[b], axis=1)
        long_ = (L > h) & (restL > 1e-7)
        if not long_.any() or len(P0) >= max_verts:
            break
        # unique long edges, longest first; each triangle may take at most one split per pass
        key = a.astype(np.int64) * (len(P0) + 1) + b
        order = np.argsort(-L)
        used_tri = np.zeros(len(tris), bool)
        done_key = {}
        new_P = []; new_attr = {kk: [] for kk in attrs}
        nv = len(P0)
        # map edge key -> list of (tri, local edge index)
        from collections import defaultdict
        emap = defaultdict(list)
        for i in np.nonzero(long_)[0]:
            emap[key[i]].append(i)
        splits = []   # (edge key, midpoint index)
        for i in order:
            if not long_[i]:
                break
            kk = key[i]
            if kk in done_key:
                continue
            occ = emap[kk]
            tri_ids = [t[j] for j in occ]
            if any(used_tri[x] for x in tri_ids):
                continue
            m = nv + len(new_P)
            new_P.append(0.5 * (P0[a[i]] + P0[b[i]]))
            for kn in attrs:
                new_attr[kn].append(0.5 * (attrs[kn][a[i]] + attrs[kn][b[i]]))
            done_key[kk] = m
            for x in tri_ids:
                used_tri[x] = True
            splits.append((occ, m))
            if nv + len(new_P) >= max_verts:
                break
        if not splits:
            break
        P0 = np.concatenate([P0, np.array(new_P)])
        for kn in attrs:
            attrs[kn] = np.concatenate([attrs[kn], np.array(new_attr[kn])])
        keep = np.ones(len(tris), bool); add = []
        for occ, m in splits:
            for j in occ:
                ti = t[j]; le = k[j]
                v = tris[ti]
                p, q, r = v[le], v[(le + 1) % 3], v[(le + 2) % 3]   # edge p-q, opposite r (winding kept)
                keep[ti] = False
                add.append((p, m, r)); add.append((m, q, r))
        tris = np.concatenate([tris[keep], np.array(add, np.int64)])
        if verbose:
            print(f'  pass {it}: split {len(splits)} edges -> {len(P0)} verts, {len(tris)} tris, longest {L.max()*100:.1f} cm')
    return P0, tris, attrs
