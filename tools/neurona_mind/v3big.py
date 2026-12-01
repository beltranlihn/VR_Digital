import math, numpy as np
from PIL import Image
from nr_neuron3 import neuron3
from nr_mesh import assemble, project_all, make_cam, render_mesh
cam = make_cam((-14 * math.cos(0.21) * math.cos(0.35), -14 * math.cos(0.21) * math.sin(0.35), 14 * math.sin(0.21)), (0, 0, 0))
row = []
for a, T in ((0.3, 23), (0.8, 29)):
    Q, G, P, Rc = neuron3(a, T); A = assemble(Q, G, P); th = []
    V, N, _ = project_all(Q, G, A, thickD=0.9 * Rc, th_out=th)
    img, m, ib = render_mesh(V, N, A, cam, 0.22, 600, 600, TH=th[0]); row.append(img)
Image.fromarray((np.concatenate(row, 1) * 255).astype(np.uint8)).save('out/v3big.png')
