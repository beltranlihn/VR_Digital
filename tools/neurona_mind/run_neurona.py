"""run_neurona.py - hojas del prototipo offline de la neurona de Mind (2026-11-23).
Escribe en docs/neurona-mind/: hoja_actividad.png, hoja_validacion.png, transicion.gif, metrics.json.
Uso: python tools/neurona_mind/run_neurona.py [--sin-gif]"""
import json, math, os, sys, time
import numpy as np
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from nr_neuron2 import neuron2, NPAR2 as NPAR


def neuron(a, T):
    Q, G, P, Rc = neuron2(a, T)
    return Q, G, P, Rc


THICK = 0.9   # el punto hundido para el grosor (x radio del nucleo)
from nr_mesh import assemble, project_all, make_cam, render_mesh, render_ref

ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
OUT = os.path.join(ROOT, 'docs', 'neurona-mind')
os.makedirs(OUT, exist_ok=True)
FONT = ImageFont.truetype('C:/Windows/Fonts/segoeui.ttf', 15)
FONT_S = ImageFont.truetype('C:/Windows/Fonts/segoeui.ttf', 12)
TANH = 0.32
DIST = 14.0
VIEWS = [('frente', 0, 8), ('oblicua', 40, 25), ('rasante', 75, -8)]
ACTS = [0.0, 0.2, 0.4, 0.6, 0.8, 1.0]
LABELS = ['muy baja', 'baja', 'media-baja', 'media', 'alta', 'pico']


def cam_for(yaw, pitch):
    y, p = math.radians(yaw), math.radians(pitch)
    eye = (-DIST * math.cos(p) * math.cos(y), -DIST * math.cos(p) * math.sin(y), DIST * math.sin(p))
    return make_cam(eye, (0, 0, 0))


def mesh_img(a, T, cam, W, H):
    Q, G, P, Rc = neuron(a, T)
    A = assemble(Q, G, P); th = []
    V, N, cnt = project_all(Q, G, A, thickD=THICK * Rc, th_out=th)
    img, m, ib = render_mesh(V, N, A, cam, TANH, W, H, TH=th[0])
    return img, m, ib, (Q, G, P, A, V, cnt, Rc)


def u8(img):
    return Image.fromarray((np.clip(img, 0, 1) * 255).astype(np.uint8))


def sheet_activity(T=20.0, tile=300):
    W = tile * len(ACTS); H = tile * len(VIEWS) + 70
    sh = Image.new('RGB', (W, H), (0, 0, 0)); d = ImageDraw.Draw(sh)
    for c, (a, lab) in enumerate(zip(ACTS, LABELS)):
        t = f'actividad {a:.1f} \u00b7 {lab}'
        d.text((c * tile + tile // 2 - d.textlength(t, FONT) // 2, 14), t, fill=(190, 185, 210), font=FONT)
        for r, (vn, yaw, pitch) in enumerate(VIEWS):
            img, *_ = mesh_img(a, T, cam_for(yaw, pitch), tile, tile)
            sh.paste(u8(img), (c * tile, 50 + r * tile))
    for r, (vn, yaw, pitch) in enumerate(VIEWS):
        d.text((8, 56 + r * tile), vn, fill=(120, 115, 140), font=FONT_S)
    t = 'malla deformada en el VS (18.508 v\u00e9rtices, 1 malla) \u00b7 la actividad cambia de forma continua: brazos, bulbos, membrana y curl'
    d.text((W // 2 - d.textlength(t, FONT_S) // 2, H - 18), t, fill=(120, 115, 140), font=FONT_S)
    sh.save(os.path.join(OUT, 'hoja_actividad.png'))


def sheet_validation(tile=420):
    rows = []; met = {}
    cam = cam_for(*VIEWS[1][1:])
    pal = np.random.default_rng(3).uniform(0.25, 1, (64, 3)); pal[0] = (0.95, 0.95, 0.95)
    for a in (0.2, 0.6, 1.0):
        img, m, ib, (Q, G, P, A, V, cnt, Rc) = mesh_img(a, 20.0, cam, tile, tile)
        ref, mr = render_ref(Q, cam, TANH, tile, tile, thickD=THICK * Rc)
        ids = np.where(ib[..., None] >= 0, pal[np.maximum(ib, 0)], 0).reshape(tile, 2, tile, 2, 3).mean((1, 3))
        xor = (m ^ mr).reshape(tile, 2, tile, 2).mean((1, 3))
        diff = np.stack([xor, xor * 0.3, xor * 0.3], -1)
        sil = mr.reshape(tile, 2, tile, 2).mean((1, 3))
        met[f'act_{a}'] = dict(silueta_px=int(sil.sum()), silueta_distinta_px=round(float(xor.sum()), 1),
                               silueta_distinta_pct=round(float(xor.sum() / max(sil.sum(), 1) * 100), 3))
        rows.append(np.concatenate([img, ref, ids, diff + 0.0], 1))
    W = tile * 4; H = tile * 3 + 40
    sh = Image.new('RGB', (W, H)); d = ImageDraw.Draw(sh)
    for c, t in enumerate(['malla (VS) \u00b7 lo que ir\u00eda al Quest', 'raymarch del mismo campo \u00b7 referencia',
                           'piezas: cuerpo, 7 brazos, bulbos, ramitas, bultos', 'silueta distinta (rojo)']):
        d.text((c * tile + tile // 2 - d.textlength(t, FONT) // 2, 10), t, fill=(190, 185, 210), font=FONT)
    sh.paste(u8(np.concatenate(rows, 0)), (0, 40))
    sh.save(os.path.join(OUT, 'hoja_validacion.png'))
    return met


def cost():
    """Trabajo de VS por cuadro contra el metaball de Breath corrido con EL MISMO proyector y como se midio en el Quest
    (6 esferas, icoesferas L5, 10 trazos + 2 Newton + 10 biseccion, campo completo, sin descarte previo).
    Pesos: un segmento ahusado ~1,7 esferas; una prueba de descarte ~0,4 evaluaciones."""
    sys.path.insert(0, os.path.join(ROOT, 'tools', 'metaball_opt'))
    from mb_field import BlobCenters
    Pb, Rb, kb, _ = BlobCenters(100.0, 0.0, 1.0)
    Qb = np.array([[0, *Pb[j], 0, 0, 0, Rb[j], 0, kb] for j in range(len(Rb))], float)
    Gb = np.arange(len(Rb), dtype=np.int64)
    Ab = assemble(Qb, Gb, [dict(kind='ico', group=j, center=Pb[j], radius=Rb[j], level=5) for j in range(len(Rb))])
    c = [0, 0]
    Vb, _, _ = project_all(Qb, Gb, Ab, tol=0.01 * float(Rb.mean()), sbias=0.0, prefilter=False, own_shaft=False, cnt_out=c)
    B = c[0]
    out = dict(breath=dict(vertices=len(Vb), evals=B, evals_por_vertice=round(B / len(Vb), 1)))
    for a in ACTS:
        Q, G, P, Rc = neuron(a, 20.0); A = assemble(Q, G, P)
        c = [0, 0]; V, N, _ = project_all(Q, G, A, cnt_out=c, thickD=THICK * Rc, th_out=[])
        Vf, _, _ = project_all(Q, G, A, prefilter=False)
        w = (c[0] * (1 + 0.7 * float((Q[:, 0] > 0.5).mean())) + 0.4 * c[1]) / B
        out[f'act_{a}'] = dict(primitivas=len(Q), vertices=len(V), triangulos=len(A['F']),
                              evals_por_vertice=round(c[0] / len(V), 1), pruebas_por_vertice=round(c[1] / len(V), 1),
                              ratio_vs_breath=round(w, 3), error_descarte_max=round(float(np.abs(V - Vf).max()), 5))
    worst = max(v['ratio_vs_breath'] for k, v in out.items() if k.startswith('act_'))
    out['estimado_ms'] = dict(modelo='1,0 ms fijo (raster + PS) + 2,0 ms x ratio de VS; ajustado a lo medido en el Quest: '
                                     'Breath L5 = 2,85-3,21 ms, L4 = 1,48-1,58 ms',
                              peor_ratio=worst, ms=round(1.0 + 2.0 * worst, 2))
    return out


def gif(nf=200, tile=440):
    """16 s: la actividad sube y baja como una senal real (suma de senos lentos) y el curl noise deforma todo el tiempo."""
    cam = cam_for(20, 12)
    frames = []
    for i in range(nf):
        T = 8.0 + i * 0.08
        u = i / nf
        a = 0.5 - 0.45 * math.cos(2 * math.pi * u) + 0.08 * math.sin(2 * math.pi * u * 3.3) + 0.04 * math.sin(2 * math.pi * u * 7.1)
        a = min(max(a, 0.0), 1.0)
        img, *_ = mesh_img(a, T, cam, tile, tile)
        fr = u8(img); d = ImageDraw.Draw(fr)
        d.rectangle((20, tile - 24, 20 + int((tile - 40) * a), tile - 21), fill=(150, 130, 210))
        d.text((20, tile - 44), 'actividad', fill=(120, 115, 140), font=FONT_S)
        frames.append(fr.convert('P', palette=Image.ADAPTIVE, colors=160))
    frames[0].save(os.path.join(OUT, 'transicion.gif'), save_all=True, append_images=frames[1:], duration=80, loop=0)


if __name__ == '__main__':
    t0 = time.time()
    sheet_activity(); print('actividad', round(time.time() - t0, 1))
    met = dict(validacion=sheet_validation(), costo=cost(), parametros=NPAR)
    print(json.dumps(met['validacion'], indent=1)); print(json.dumps(met['costo'], indent=1))
    json.dump(met, open(os.path.join(OUT, 'metrics.json'), 'w'), indent=1, ensure_ascii=False)
    if '--sin-gif' not in sys.argv:
        gif()
    print('listo', round(time.time() - t0, 1), 's')
