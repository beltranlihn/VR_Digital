import math, numpy as np
from PIL import Image
from nr_neuron3 import neuron3
from nr_mesh import assemble, project_all, make_cam, render_mesh
cam = make_cam((-14 * math.cos(0.21) * math.cos(0.35), -14 * math.cos(0.21) * math.sin(0.35), 14 * math.sin(0.21)), (0, 0, 0))
row = []
for k, T in enumerate([0, 3, 6, 9, 12, 15]):
    a = 0.6
    Q, G, P, Rc = neuron3(a, 20 + T); A = assemble(Q, G, P); th = []
    V, N, _ = project_all(Q, G, A, thickD=0.9 * Rc, th_out=th)
    img, m, ib = render_mesh(V, N, A, cam, 0.34, 340, 340, TH=th[0]); row.append(img)
print(len(Q), len(V))
Image.fromarray((np.concatenate(row, 1) * 255).astype(np.uint8)).save('out/v3_tiempo.png')
