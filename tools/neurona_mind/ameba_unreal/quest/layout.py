# layout.py â€” where each vertex and each mote lives in the bake's textures (T_AmebaAttr*_SC, RT_AmebaSurface*_SC).
# SLOTS: 0..NV-1 vertices; MB..MB+NM-1 the motes (MB = 28672 FIXED, so ONE motes mesh serves every amoeba mesh), in the lab's
# order; MB+NM..MB+2NM-1 their seeds; the last texel = the sentinel (7, NV / 256, NV % 256, NM).
# slot -> texel: 8 x 8 tiles of 64 consecutive slots (a GPU wave shades a block like that). Tile t goes to tile-row t % 16,
# tile-column t / 16 (round robin over the 16 bands of 8 rows): any band of rows gets the same share of the work, so the bake
# can be spread over N = 1, 2, 4, 8 or 16 frames by drawing 128 / N rows per frame with an even cost.
# Vertices are SORTED so that a tile holds neighbours (same piece, close on the piece's own 2D parametrisation, Morton order):
# the lanes of one wave then do similar work (same primitives, clamped or not) instead of waiting for the slowest.
#   python layout.py <mesh dir>      -> <mesh dir>/layout_attr.f32 (AW*AH*4, the data texture, top row first),
#                                       layout_vslot.u32 (slot of each vertex), layout_motes.f32 (per mote: slot, seed, src vertex)
import sys, os
import numpy as np
AW, AH, NM, NB, MB = 256, 128, 2000, 5, 28672


def h16(x):
    return np.asarray(x, np.float32).astype(np.float16).astype(np.float32)


def slot_to_texel(s):
    s = np.asarray(s, np.int64)
    t, w = s // 64, s % 64
    return (t // (AH // 8)) * 8 + w % 8, (t % (AH // 8)) * 8 + w // 8


def morton(a, b, bits=7):
    a = np.clip((a * (1 << bits)).astype(np.int64), 0, (1 << bits) - 1)
    b = np.clip((b * (1 << bits)).astype(np.int64), 0, (1 << bits) - 1)
    m = np.zeros_like(a)
    for i in range(bits):
        m |= ((a >> i) & 1) << (2 * i) | ((b >> i) & 1) << (2 * i + 1)
    return m


def build(attr):
    NV = len(attr)
    piece = np.round(attr[:, 3]).astype(int)
    tube = (piece >= NB) & (((piece - NB) % 2) == 0)
    # 2D parametrisation per piece: spheres = octahedral map of the direction; tubes = (u along, angle around)
    d = attr[:, :3] / np.maximum(np.linalg.norm(attr[:, :3], axis=1), 1e-9)[:, None]
    s1 = np.abs(d).sum(1)
    ox, oy = d[:, 0] / s1, d[:, 1] / s1
    neg = d[:, 2] < 0
    fx = np.where(neg, (1 - np.abs(oy)) * np.sign(ox + 1e-12), ox)
    fy = np.where(neg, (1 - np.abs(ox)) * np.sign(oy + 1e-12), oy)
    a, b = fx * 0.5 + 0.5, fy * 0.5 + 0.5
    ang = (np.arctan2(attr[:, 2], attr[:, 1]) / (2 * np.pi)) % 1.0
    a = np.where(tube, attr[:, 0], a); b = np.where(tube, ang, b)
    key = piece.astype(np.int64) * (1 << 20) + morton(a, b)
    order = np.argsort(key, kind='stable')                 # slot -> vertex
    vslot = np.empty(NV, np.int64); vslot[order] = np.arange(NV)
    # the motes: the lab's LCG picks (seed 12345), the first NM, in that order from slot MB
    seedR, src, sd = 12345, [], []
    for i in range(4000):
        seedR = (seedR * 1664525 + 1013904223) % 4294967296; v = int(seedR / 4294967296 * NV)
        seedR = (seedR * 1664525 + 1013904223) % 4294967296; src.append(v); sd.append(seedR / 4294967296)
    src = np.array(src[:NM]); sd = h16(np.array(sd[:NM]))     # float16 everywhere: texture and mesh agree whatever the import
    mslot = MB + np.arange(NM)
    assert NV <= MB and MB + 2 * NM < AW * AH
    tex = np.zeros((AH, AW, 4), np.float32)
    x, y = slot_to_texel(vslot); tex[y, x] = attr
    x, y = slot_to_texel(mslot); tex[y, x] = attr[src]
    x, y = slot_to_texel(mslot + NM); tex[y, x, 0] = sd
    tex[AH - 1, AW - 1] = [7.0, NV // 256, NV % 256, NM]
    return tex, vslot, mslot, sd, src


if __name__ == '__main__':
    D = sys.argv[1]
    attr = np.fromfile(os.path.join(D, 'mesh_attr.f32'), np.float32).reshape(-1, 4)
    tex, vslot, mslot, sd, src = build(attr)
    tex.tofile(os.path.join(D, 'layout_attr.f32'))
    vslot.astype(np.uint32).tofile(os.path.join(D, 'layout_vslot.u32'))
    np.column_stack([mslot, sd, src]).astype(np.float32).tofile(os.path.join(D, 'layout_motes.f32'))
    print('layout', D, 'NV', len(attr), 'slots used', len(attr) + 2 * NM, 'of', AW * AH)
