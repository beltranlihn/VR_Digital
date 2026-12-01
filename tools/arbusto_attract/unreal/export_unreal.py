"""export_unreal.py - one bush form from the web lab data (web/arbusto-lab/data, LOD0 = full sim grid) to Unreal VAT inputs.

Same pipeline as the Entorno Elegante poses (proven on the Quest): positions in an RGBA32F EXR (nearest, no mips,
TC_HDR_F32), normals in an RGBA8 PNG, and in the mesh one UV channel = the texel of this vertex in key 0.

Texture layout: width W=1024, the nv vertices fill RPK rows per key, the NK keys are stacked downwards:
    texel(v, k) = (v % W, k*RPK + v // W)      ->  key k = UV1 + (0, k*RPK/H)
Axes: Unreal local = (x, -y, z) of the sim (Blender) coordinates, in CENTIMETRES. Base of the final shape at z=0.

Writes to OUT (VR_Test/Saved/ClaudeScripts/Arbustos/):
    <form>_vat.npy   (H, W, 4) float32  xyz cm (Unreal axes), w = 1      -> gen_exr.py -> T_Arb<Form>Pos_SC.exr
    T_Arb<Form>Nrm_SC.png  RGBA8: normal*0.5+0.5 (Unreal axes), a = 255
    <form>_mesh.npz  rest positions (m, Blender axes = final key), tris, rest normals, uv0=(ao, rim), uv1=texel
    <form>_meta.json W, H, RPK, NK, extent, radius, halfH
Usage: python export_unreal.py flor_monticulo Monticulo
"""
import os, sys, json
import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, '..', '..', '..'))
DATA = os.path.join(ROOT, 'web', 'arbusto-lab', 'data')
OUT = os.path.join(ROOT, 'VR_Test', 'Saved', 'ClaudeScripts', 'Arbustos')
os.makedirs(OUT, exist_ok=True)
W = 1024

name, tag = sys.argv[1], sys.argv[2]
meta = json.load(open(os.path.join(DATA, name + '.json')))
NK = meta['nk']; L = meta['lods'][0]; nv = L['verts']
pre = os.path.join(DATA, name + '_lod0')
pos = np.fromfile(pre + '_pos.bin', np.float32).reshape(NK, nv, 3)          # metres, sim axes
nrm = np.fromfile(pre + '_nrm.bin', np.int8).reshape(NK, nv, 4)[..., :3].astype(np.float32) / 127.0
attr = np.fromfile(pre + '_attr.bin', np.float32).reshape(nv, 2)              # (ao, rim)
tris = np.fromfile(pre + '_idx.bin', np.uint32).reshape(-1, 3)

RPK = -(-nv // W)
H = NK * RPK
flip = np.array([1.0, -1.0, 1.0], np.float32)
vat = np.zeros((H, W, 4), np.float32)
nimg = np.zeros((H, W, 4), np.uint8); nimg[..., 3] = 255
vi = np.arange(nv); col = vi % W; row = vi // W
for k in range(NK):
    r = k * RPK + row
    vat[r, col, :3] = pos[k] * flip * 100.0
    vat[r, col, 3] = 1.0
    n = nrm[k] * flip
    n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-6)
    nimg[r, col, :3] = np.clip(np.round((n * 0.5 + 0.5) * 255.0), 0, 255).astype(np.uint8)
np.save(os.path.join(OUT, name + '_vat.npy'), vat)
Image.fromarray(nimg, 'RGBA').save(os.path.join(OUT, 'T_Arb%sNrm_SC.png' % tag))

# the texel as INTEGERS (exact even in half-precision UVs, up to 2048): the shader does (Tx + 0.5) / (W, H)
uv1 = np.stack([col, row], 1).astype(np.float32)
ext = meta['extent']
radius = round(50 * max(ext[0], ext[1])) / 100.0        # same as the lab (fxw): half the widest side, m
halfH = min(0.5 * ext[2], 0.99)
np.savez(os.path.join(OUT, name + '_mesh.npz'), pos=pos[-1], tris=tris, nrm=nrm[-1], uv0=attr, uv1=uv1)
m = dict(form=name, tag=tag, W=W, H=H, RPK=RPK, NK=NK, verts=nv, tris=int(len(tris)), extent=ext,
         radius=radius, halfH=halfH, keyStep=RPK / H, maxAbsCm=float(np.abs(vat[..., :3]).max()))
json.dump(m, open(os.path.join(OUT, name + '_meta.json'), 'w'), indent=1)
print(json.dumps(m))
