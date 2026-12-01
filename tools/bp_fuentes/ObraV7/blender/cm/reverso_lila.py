# reverso_lila.py — pinta de lila (#B3C2E6, el de la suela) los texeles de la CARA DE ABAJO de la paleta que en el BC son
# blancos (el sector de atrás). El canto y lo demás no cambian. Lee la malla del .blend del paquete (no se guarda).
#   blender -b <PaletteTerrazas4_Quest.blend> -P reverso_lila.py -- <BC original> <BC nuevo> <umbral nz>
import bpy, sys, json
import numpy as np
a = sys.argv[sys.argv.index('--') + 1:]; SRC, DST, NZ = a[0], a[1], float(a[2])
ob = bpy.data.objects['SK_PaletteTerr4_SC']; me = ob.data
g = ob.vertex_groups['root']
plate = np.array([any(gg.group == g.index and gg.weight > 0.5 for gg in v.groups) for v in me.vertices])
im = bpy.data.images.load(SRC); im.colorspace_settings.name = 'Non-Color'
W, H = im.size
px = np.zeros(W * H * 4, dtype=np.float32); im.pixels.foreach_get(px); px = px.reshape(H, W, 4)
uv = np.zeros(len(me.loops) * 2); me.uv_layers['UV0'].data.foreach_get('uv', uv); uv = uv.reshape(-1, 2)
abajo = np.zeros((H, W), bool); otro = np.zeros((H, W), bool)

def raster(tri, mask, grow):
    p = tri * [W, H]
    x0, y0 = np.floor(p.min(0) - grow).astype(int); x1, y1 = np.ceil(p.max(0) + grow).astype(int)
    x0, y0 = max(x0, 0), max(y0, 0); x1, y1 = min(x1, W - 1), min(y1, H - 1)
    if x1 < x0 or y1 < y0:
        return
    xs, ys = np.meshgrid(np.arange(x0, x1 + 1) + 0.5, np.arange(y0, y1 + 1) + 0.5)
    a_, b_, c_ = p
    v0, v1 = b_ - a_, c_ - a_
    d = v0[0] * v1[1] - v0[1] * v1[0]
    if abs(d) < 1e-12:
        return
    wx, wy = xs - a_[0], ys - a_[1]
    l1 = (wx * v1[1] - wy * v1[0]) / d; l2 = (v0[0] * wy - v0[1] * wx) / d; l0 = 1 - l1 - l2
    e = grow / max(1e-6, np.sqrt(abs(d)))          # tolerancia ~ grow px
    ins = (l0 >= -e) & (l1 >= -e) & (l2 >= -e)
    mask[y0:y1 + 1, x0:x1 + 1] |= ins

nfaces = 0
for p in me.polygons:
    if not all(plate[i] for i in p.vertices):
        continue
    li = list(p.loop_indices)
    tris = [(li[0], li[k], li[k + 1]) for k in range(1, len(li) - 1)]
    for t in tris:
        tri = uv[list(t)]
        if p.normal.z < NZ:
            raster(tri, abajo, 3.0); nfaces += 1
        else:
            raster(tri, otro, 0.0)
sel = abajo & ~otro
lum = px[..., :3].mean(-1)
lila = np.array([0xB3, 0xC2, 0xE6]) / 255.0
# solo lo que hoy NO es lila (blanco y la transición): distancia al lila > 0,02; las juntas oscuras se dejan
d_lila = np.linalg.norm(px[..., :3] - lila, axis=-1)
cambio = sel & (d_lila > 0.02) & (lum > 0.45)
out = px.copy(); out[cambio, :3] = lila
im2 = bpy.data.images.new('BC_lila', W, H, alpha=True); im2.colorspace_settings.name = 'Non-Color'
im2.pixels.foreach_set(out.ravel()); im2.filepath_raw = DST; im2.file_format = 'PNG'; im2.save()
print('RL ' + json.dumps(dict(caras_abajo=nfaces, texeles_abajo=int(sel.sum()), texeles_cambiados=int(cambio.sum()),
                              frac_cambiada=round(float(cambio.sum() / max(1, sel.sum())), 3))))
