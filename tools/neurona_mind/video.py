"""video.py - animacion offline de la neurona v2 (tiempo real: 1 s de video = 1 s de la obra).
Uso: python tools/neurona_mind/video.py <carpeta_cuadros> <salida.mp4> [segundos] [fps] [px]"""
import math, os, sys, subprocess, time
import numpy as np
from PIL import Image, ImageDraw
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from run_neurona import cam_for
from nr_neuron3 import neuron3
from nr_mesh import assemble, project_all, render_mesh


def mesh_img(a, T, cam, W, H):
    Q, G, P, Rc = neuron3(a, T)
    A = assemble(Q, G, P); th = []
    V, N, _ = project_all(Q, G, A, thickD=0.9 * Rc, th_out=th, delta=0.08)
    img, m, ib = render_mesh(V, N, A, cam, 0.40, W, H, TH=th[0])
    return img, m, ib

frames_dir, out = sys.argv[1], sys.argv[2]
secs = float(sys.argv[3]) if len(sys.argv) > 3 else 10.0
fps = int(sys.argv[4]) if len(sys.argv) > 4 else 30
px = int(sys.argv[5]) if len(sys.argv) > 5 else 720
os.makedirs(frames_dir, exist_ok=True)
cam = cam_for(20, 12)
n = int(secs * fps); t0 = time.time()


def activity(t):
    # como llegara la senal: aleatoria entre 0 y 1, ya suavizada (suma de senos lentos de periodos que no coinciden)
    v = 0.5 + 0.33 * math.sin(t * 0.42 - 1.9) + 0.14 * math.sin(t * 0.71 + 0.5)   # suave: sin temblor; parte baja y sube
    return min(max(v, 0.0), 1.0)


for i in range(n):
    t = i / fps
    a = activity(t)
    img, *_ = mesh_img(a, 40.0 + t, cam, px, px)
    fr = Image.fromarray((np.clip(img, 0, 1) * 255).astype(np.uint8)); d = ImageDraw.Draw(fr)
    d.rectangle((24, px - 22, 24 + int((px - 48) * a), px - 20), fill=(120, 105, 175))
    fr.save(os.path.join(frames_dir, f'f{i:04d}.png'))
    if i % 30 == 0:
        print(i, round(time.time() - t0, 1), flush=True)
ff = 'ffmpeg'
subprocess.run([ff, '-y', '-loglevel', 'error', '-framerate', str(fps), '-i', os.path.join(frames_dir, 'f%04d.png'),
                '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-crf', '16', '-preset', 'slow', out], check=True)
print('listo', out, round(time.time() - t0, 1), 's')
