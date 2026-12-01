import sys, os, numpy as np
sys.path.insert(0, os.path.join('..', 'metaball_opt'))
from PIL import Image, ImageDraw, ImageFont
from mb_field import BlobCenters
from nr_field import neuron
from nr_mesh import assemble, project_all, make_cam, render_mesh, render_ref
Pb, Rb, kb, _ = BlobCenters(100.0, 0.0, 1.0)
Qb = np.array([[0, *Pb[j], 0, 0, 0, Rb[j], 0, kb] for j in range(len(Rb))], float); Gb = np.arange(len(Rb), dtype=np.int64)
Ab = assemble(Qb, Gb, [dict(kind='ico', group=j, center=Pb[j], radius=Rb[j], level=5) for j in range(len(Rb))])
c = [0, 0]; project_all(Qb, Gb, Ab, tol=0.01 * float(Rb.mean()), sbias=0.0, prefilter=False, cnt_out=c); B = c[0]
CFG = {'A': dict(soma_level=5, bulb_level=4, tube_mk=(24, 48)), 'B': dict(soma_level=4, bulb_level=4, tube_mk=(16, 32)),
       'C': dict(soma_level=4, bulb_level=3, tube_mk=(16, 32))}
cam = make_cam((-9.5, -8, 6), (0, 0, 0)); F = ImageFont.truetype('C:/Windows/Fonts/segoeui.ttf', 14)
rows = []
for a in (0.0, 0.3, 1.0):
    row = []
    Q, G, P = neuron(a, 20.0); ref, mr = render_ref(Q, cam, 0.36, 600, 600); row.append(ref)
    for k, cfg in CFG.items():
        Q, G, P = neuron(a, 20.0, **cfg); A = assemble(Q, G, P)
        c = [0, 0]; V, N, _ = project_all(Q, G, A, cnt_out=c)
        w = (c[0] * (1 + 0.7 * (Q[:, 0] > 0.5).mean()) + 0.4 * c[1]) / B
        img, m, ib = render_mesh(V, N, A, cam, 0.36, 600, 600)
        print(k, a, len(V), round(w, 2), round(1.0 + 2.0 * w, 2), 'ms')
        row.append(img)
    rows.append(np.concatenate(row, 1))
im = Image.fromarray((np.concatenate(rows, 0) * 255).astype(np.uint8)); d = ImageDraw.Draw(im)
for i, t in enumerate(['raymarch', 'A: cuerpo L5, bulbos L4, tubos 24x48', 'B: cuerpo L4, bulbos L4, tubos 16x32', 'C: cuerpo L4, bulbos L3, tubos 16x32']):
    d.text((i * 600 + 10, 8), t, fill=(200, 200, 220), font=F)
im.save('out/lod.png')
im.crop((0, 1200, 2400, 1800)).save('out/lod_pico.png')
