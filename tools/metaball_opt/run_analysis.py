"""run_analysis.py - raymarch (referencia) contra malla deformada, en reposo / inhalar / exhalar y en las
uniones y desprendimientos. Escribe las hojas y metrics.json en docs/metaball-optimizado/.
Uso:  python tools/metaball_opt/run_analysis.py
"""
import json, math, os, sys, time
import numpy as np
from numba import njit
from PIL import Image, ImageDraw, ImageFont
from scipy import ndimage

sys.path.insert(0, os.path.dirname(__file__))
from mb_field import PAR, BlobCenters, BlobField
from mb_raymarch import make_cam, render_raymarch, shade
from mb_mesh import render_mesh, ico, build_vertices, exact_root, MB_ProjectVertex

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
OUT = os.path.join(ROOT, 'docs', 'metaball-optimizado')
os.makedirs(OUT, exist_ok=True)
REFCAP = os.path.join(ROOT, 'VR_Test', 'Saved', 'ClaudeScripts', 'metaball_opt', 'cap_0.png')

EYE = (-380.0 / 2.2, 0.0, 0.0)      # el usuario a 3,8 m del metaball, en unidades del SDF (2,2 cm)
CAM = make_cam(EYE, (0, 0, 0))
TANH = 0.42                          # 900 px -> 0,00093 rad/px ~ 0,9 px del visor (eye buffer 1680x1760)
W = H = 900
RAD0 = PAR['BlobRadius']


def state(T, S, On):
    P, R, k, br = BlobCenters(T, S, On)
    _, _, rad, _ = __import__('mb_field').BreathMap(T % 600, S, On)
    return P, R, k, br, max(rad, 0.5)


def ramp(t, dur=4.0):
    x = min(max(t / dur, 0.0), 1.0)
    return x * x * (3 - 2 * x)


# ----------------------------------------------------------------- topologia 3D (para hallar uniones/desprendimientos)
@njit(cache=True)
def pair_necks(P, R, k, iso, ns):
    """m[i,j] = max de F-iso sobre el segmento P_i-P_j: < 0 = unidas por un cuello (profundidad del cuello)."""
    N = P.shape[0]
    m = np.full((N, N), -1e9)
    for i in range(N):
        for j in range(i + 1, N):
            mx = -1e9
            for s in range(ns + 1):
                a = s / ns
                f = BlobField(P[i, 0] + (P[j, 0] - P[i, 0]) * a, P[i, 1] + (P[j, 1] - P[i, 1]) * a,
                              P[i, 2] + (P[j, 2] - P[i, 2]) * a, P, R, k) - iso
                if f > mx:
                    mx = f
            m[i, j] = mx; m[j, i] = mx
    return m


def components(m):
    N = m.shape[0]
    par = list(range(N))

    def fd(a):
        while par[a] != a:
            a = par[a]
        return a
    for i in range(N):
        for j in range(i + 1, N):
            if m[i, j] < 0:
                par[fd(i)] = fd(j)
    return len(set(fd(i) for i in range(N)))


def find_events(times, Sfun, Onfun):
    ev = []
    prev = None
    for T in times:
        P, R, k, br, rad = state(T, Sfun(T), Onfun(T))
        m = pair_necks(P, R, k, rad * 0.02, 48)
        c = components(m)
        if prev is not None and c != prev[1]:
            d = m - prev[2]
            ij = np.unravel_index(np.argmax(np.abs(np.sign(m) - np.sign(prev[2]))), m.shape)
            ev.append(dict(T=float(T), before=prev[1], after=c, kind='desprende' if c > prev[1] else 'une',
                           pair=[int(ij[0]), int(ij[1])]))
        prev = (T, c, m)
    return ev


# ----------------------------------------------------------------- metricas de silueta
def sil_metrics(rm, me):
    rm = rm.astype(bool); me = me.astype(bool)
    brm = rm ^ ndimage.binary_erosion(rm); bme = me ^ ndimage.binary_erosion(me)
    out = {}
    if brm.any() and bme.any():
        d1 = ndimage.distance_transform_edt(~brm)[bme]
        d2 = ndimage.distance_transform_edt(~bme)[brm]
        d = np.concatenate([d1, d2])
        out['p50'] = float(np.percentile(d, 50)); out['p99'] = float(np.percentile(d, 99)); out['max'] = float(d.max())
    inner = ndimage.binary_erosion(rm, iterations=2)
    holes = inner & ~me
    out['holes_px'] = int(holes.sum())
    lab, nh = ndimage.label(holes)
    out['hole_max_blob_px'] = int(np.bincount(lab.ravel())[1:].max()) if nh else 0
    extra = me & ~ndimage.binary_dilation(rm, iterations=2)
    out['extra_px'] = int(extra.sum())
    out['cc_rm'] = int(ndimage.label(rm, structure=np.ones((3, 3)))[1])
    out['cc_mesh'] = int(ndimage.label(me, structure=np.ones((3, 3)))[1])
    return out


def render_pair(T, S, On, level=5, variant='cell', w=W, h=H, cam=CAM, tanh=TANH, nTrace=24):
    P, R, k, br, rad = state(T, S, On)
    hit, cov, n, tt = render_raymarch(P, R, rad, k, cam, tanh, w, h)
    m, nb, ib, fb, zb = render_mesh(P, R, k, cam, tanh, w, h, level, variant, nTrace=nTrace, iso=rad * 0.02)
    return dict(P=P, R=R, k=k, br=br, rad=rad, hit=hit > 0.5, cov=cov, n=n, mesh=m, nm=nb, ib=ib)


def img_rm(fr):
    return shade(fr['n'], fr['cov'], fr['br'], PAR)


def img_mesh(fr):
    return shade(fr['nm'], fr['mesh'].astype(float), fr['br'], PAR)


def img_diff(fr):
    a = fr['hit']; b = fr['mesh']
    im = np.ones(a.shape + (3,)) * 0.12
    im[a & b] = (0.75, 0.75, 0.8)
    im[a & ~b] = (1.0, 0.15, 0.15)   # rojo: el raymarch tiene superficie y la malla no (grieta / cuello perdido)
    im[~a & b] = (0.2, 0.55, 1.0)    # azul: la malla pinta donde no hay superficie (membrana)
    return im


def project(p, cam=CAM, tanh=TANH, w=W, h=H):
    q = np.asarray(p) - cam[0:3]
    z = q @ cam[3:6]; x = q @ cam[6:9]; y = q @ cam[9:12]
    return ((x / z / (tanh * w / h) + 1) * 0.5 * w, (1 - y / z / tanh) * 0.5 * h)


def to8(a):
    return Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8))


def font(sz):
    for f in ['arial.ttf', 'C:/Windows/Fonts/arial.ttf', 'DejaVuSans.ttf']:
        try:
            return ImageFont.truetype(f, sz)
        except Exception:
            pass
    return ImageFont.load_default()


# ----------------------------------------------------------------- 1) estados
def sheet_states(metrics):
    states = [('REPOSO  (On 0, reloj de atraccion)', [(60.0, 0, 0), (75.0, 0, 0), (88.0, 0, 0)]),
              ('INHALAR  (On 1, Signed +1)', [(60.0, 1, 1), (75.0, 1, 1), (88.0, 1, 1)]),
              ('EXHALAR  (On 1, Signed -1)', [(60.0, -1, 1), (75.0, -1, 1), (88.0, -1, 1)])]
    tile = 300
    f1 = font(22); f2 = font(16)
    rows = []
    mstates = {}
    for title, frames in states:
        tiles = []
        ms = []
        for (T, S, On) in frames:
            fr = render_pair(T, S, On)
            ms.append(sil_metrics(fr['hit'], fr['mesh']))
            a = to8(img_rm(fr)).resize((tile, tile), Image.LANCZOS)
            b = to8(img_mesh(fr)).resize((tile, tile), Image.LANCZOS)
            tiles.append((a, b, T))
        mstates[title.split()[0]] = ms
        rows.append((title, tiles))
    ref = Image.open(REFCAP).convert('RGB') if os.path.exists(REFCAP) else None
    Wt = 3 * (2 * tile + 26) + 20 + (420 if ref else 0)
    Ht = 60 + len(rows) * (tile + 70)
    sh = Image.new('RGB', (Wt, Ht), (24, 24, 30))
    d = ImageDraw.Draw(sh)
    d.text((20, 15), 'Metaball de Breath - raymarch reproducido (izq. de cada par) y malla deformada (der.)  -  T = 60 / 75 / 88 s', fill=(230, 230, 240), font=f1)
    y = 60
    for title, tiles in rows:
        d.text((20, y), title, fill=(255, 220, 160), font=f1)
        x = 20
        for a, b, T in tiles:
            sh.paste(a, (x, y + 30)); sh.paste(b, (x + tile + 6, y + 30))
            d.text((x + 4, y + 34), 'raymarch T=%g' % T, fill=(20, 20, 40), font=f2)
            d.text((x + tile + 10, y + 34), 'malla', fill=(20, 20, 40), font=f2)
            x += 2 * tile + 26
        y += tile + 70
    if ref:
        r = ref.crop((235, 180, 835, 780)).resize((400, 400), Image.LANCZOS)
        sh.paste(r, (Wt - 410, 90))
        d.text((Wt - 410, 60), 'Captura real del editor (Test_Breath, reposo)', fill=(255, 220, 160), font=f2)
        d.multiline_text((Wt - 410, 500), 'Mismo nivel, mismas perillas leidas.\nDelante: Alma (melocoton) e iconos del editor.\nEl tono final lleva niebla + tonemapper.', fill=(200, 200, 210), font=f2)
    sh.save(os.path.join(OUT, 'hoja_estados.png'))
    metrics['estados'] = mstates


# ----------------------------------------------------------------- 2) uniones y desprendimientos
def neck_point(P, R, k, i, j, iso):
    best = -1e9; bp = None
    for a in np.linspace(0, 1, 97):
        p = P[i] + (P[j] - P[i]) * a
        f = BlobField(p[0], p[1], p[2], P, R, k) - iso
        if f > best:
            best = f; bp = p
    return bp


def event_score(e, fun):
    """Prefiere eventos que se VEN: el par se separa de costado (no hacia la camara) y el cuello no esta tapado."""
    T, S, On = fun(0.0)
    P, R, k, br, rad = state(T, S, On)
    i, j = e['pair']
    d = P[i] - P[j]
    f = CAM[3:6]
    lat = np.linalg.norm(d - (d @ f) * f) / (np.linalg.norm(d) + 1e-9)
    nk = neck_point(P, R, k, i, j, rad * 0.02)
    x, y = project(nk)
    hit, cov, n, tt = render_raymarch(P, R, rad, k, CAM, TANH, 300, 300)
    xi = int(min(max(x / 3, 0), 299)); yi = int(min(max(y / 3, 0), 299))
    dist = np.linalg.norm(nk - CAM[0:3])
    vis = 1.0 if (tt[yi, xi] > dist - rad * 1.2) else 0.0   # nada delante del cuello
    inside = 1.0 if (60 < x < W - 60 and 60 < y < H - 60) else 0.0
    return lat * vis * inside


def best_event(cands):
    sc = [(event_score(e, fun), n) for n, (e, fun) in enumerate(cands)]
    sc.sort(reverse=True)
    return cands[sc[0][1]] if sc and sc[0][0] > 0 else (cands[0] if cands else None)


def pick_sequences(metrics):
    seqs = []
    ev_rest = find_events(np.arange(20.0, 140.0, 0.05), lambda T: 0.0, lambda T: 0.0)
    metrics['eventos_reposo_120s'] = len(ev_rest)
    for kind, lab in [('une', 'REPOSO - se UNEN'), ('desprende', 'REPOSO - se DESPRENDEN')]:
        c = [(e, (lambda t, e=e: (e['T'] + t, 0.0, 0.0))) for e in ev_rest if e['kind'] == kind]
        b = best_event(c[:40])
        if b:
            seqs.append((lab, b[0], b[1], 1.2))
    for kind, s0, s1, want, lab in [('INHALAR', -1.0, 1.0, 'une', 'INHALAR (rampa de 4 s) - se UNEN'),
                                    ('EXHALAR', 1.0, -1.0, 'desprende', 'EXHALAR (rampa de 4 s) - se DESPRENDEN')]:
        c = []
        for T0 in np.arange(30.0, 200.0, 7.3):
            ev = find_events(np.arange(0.0, 4.5, 0.02) + T0, lambda T, T0=T0, s0=s0, s1=s1: s0 + (s1 - s0) * ramp(T - T0), lambda T: 1.0)
            for e in ev:
                if e['kind'] == want and 1.0 < e['T'] - T0 < 3.2:
                    c.append((e, (lambda t, e=e, T0=T0, s0=s0, s1=s1: (e['T'] + t, s0 + (s1 - s0) * ramp(e['T'] + t - T0), 1.0))))
        b = best_event(c[:30])
        if b:
            seqs.append((lab, b[0], b[1], 0.9))
    ev_ex = find_events(np.arange(20.0, 140.0, 0.05), lambda T: -1.0, lambda T: 1.0)
    metrics['eventos_exhalar_sostenido_120s'] = len(ev_ex)
    c = [(e, (lambda t, e=e: (e['T'] + t, -1.0, 1.0))) for e in ev_ex if e['kind'] == 'desprende']
    b = best_event(c[:30])
    if b:
        seqs.append(('EXHALAR sostenido - se DESPRENDEN', b[0], b[1], 0.8))
    return seqs


def sheet_sequences(seqs, metrics, level=5, variant='cell', name='hoja_union_desprendimiento.png'):
    NF = 10; tile = 190; crop = 420; gap = 6
    f1 = font(20); f2 = font(14)
    Wt = 170 + NF * (tile + gap) + 20
    Ht = 50 + len(seqs) * (3 * (tile + gap) + 60)
    sh = Image.new('RGB', (Wt, Ht), (24, 24, 30))
    d = ImageDraw.Draw(sh)
    d.text((20, 12), 'Uniones y desprendimientos: raymarch / malla (icoesfera nivel %d, variante %s) / diferencia (rojo = falta en la malla, azul = sobra)' % (level, variant), fill=(230, 230, 240), font=f1)
    y = 50
    allm = []
    for title, e, fun, span in seqs:
        ts = np.linspace(-span, span, NF)
        # centro del recorte: el punto medio del par que cambia
        T, S, On = fun(0.0)
        P, R, k, br, rad = state(T, S, On)
        i, j = e['pair']
        cx, cy = project(neck_point(P, R, k, i, j, rad * 0.02))
        cx = int(min(max(cx, crop // 2), W - crop // 2)); cy = int(min(max(cy, crop // 2), H - crop // 2))
        d.text((20, y), title + '   (gotas %d y %d, evento en T=%.2f s)' % (i, j, e['T']), fill=(255, 220, 160), font=f1)
        rowm = []
        for c, t in enumerate(ts):
            T, S, On = fun(t)
            fr = render_pair(T, S, On, level, variant)
            mm = sil_metrics(fr['hit'], fr['mesh']); mm['t'] = float(t); mm['S'] = float(S)
            rowm.append(mm)
            box = (cx - crop // 2, cy - crop // 2, cx + crop // 2, cy + crop // 2)
            for r, im in enumerate([img_rm(fr), img_mesh(fr), img_diff(fr)]):
                ti = to8(im).crop(box).resize((tile, tile), Image.LANCZOS)
                sh.paste(ti, (170 + c * (tile + gap), y + 28 + r * (tile + gap)))
            d.text((170 + c * (tile + gap) + 3, y + 30), '%+.2f s' % t, fill=(20, 20, 40), font=f2)
        for r, lab in enumerate(['raymarch', 'malla', 'diferencia']):
            d.text((20, y + 28 + r * (tile + gap) + tile // 2), lab, fill=(220, 220, 230), font=f1)
        y += 3 * (tile + gap) + 60
        allm.append(dict(titulo=title, evento=e, cuadros=rowm))
    sh.save(os.path.join(OUT, name))
    metrics.setdefault('secuencias', {})['%s_L%d' % (variant, level)] = allm


# ----------------------------------------------------------------- 3) barrido de resolucion y variantes sobre los cuadros de evento
def resolution_sweep(seqs, metrics):
    res = {}
    for variant, level in [('cell', 3), ('cell', 4), ('cell', 5), ('cell', 6), ('own', 4), ('own', 5)]:
        agg = []
        for title, e, fun, span in seqs:
            for t in np.linspace(-span, span, 10):
                T, S, On = fun(t)
                fr = render_pair(T, S, On, level, variant)
                mm = sil_metrics(fr['hit'], fr['mesh'])
                both = ndimage.binary_erosion(fr['hit'] & fr['mesh'], iterations=2)
                dc = np.abs(img_rm(fr) - img_mesh(fr)).max(axis=2)[both] * 255
                mm['col_p99'] = float(np.percentile(dc, 99)) if dc.size else 0.0
                mm['col_max'] = float(dc.max()) if dc.size else 0.0
                agg.append(mm)
        p99 = [a['p99'] for a in agg if 'p99' in a]
        res['%s_L%d' % (variant, level)] = dict(
            sil_p50_med=float(np.median([a['p50'] for a in agg if 'p50' in a])),
            sil_p99_med=float(np.median(p99)), sil_p99_peor=float(np.max(p99)),
            agujeros_px_total=int(sum(a['holes_px'] for a in agg)),
            agujero_mayor_px=int(max(a['hole_max_blob_px'] for a in agg)),
            sobra_px_total=int(sum(a['extra_px'] for a in agg)),
            cuadros_con_distinta_cantidad_de_piezas=int(sum(a['cc_rm'] != a['cc_mesh'] for a in agg)),
            color_dif_p99_8bit=float(np.median([a['col_p99'] for a in agg])), color_dif_max_8bit=float(max(a['col_max'] for a in agg)),
            cuadros=len(agg))
        print(variant, level, res['%s_L%d' % (variant, level)], flush=True)
    metrics['barrido_resolucion_en_eventos'] = res


# ----------------------------------------------------------------- 4) estrellado: un punto de la superficie, ¿lo alcanza el rayo desde el centro de SU gota?
@njit(cache=True)
def star_fail(pts, P, R, k, iso):
    nf = 0
    for q in range(pts.shape[0]):
        x = pts[q]
        best = 1e9; bj = 0
        for j in range(P.shape[0]):
            dd = math.sqrt((x[0] - P[j, 0]) ** 2 + (x[1] - P[j, 1]) ** 2 + (x[2] - P[j, 2]) ** 2) - R[j]
            if dd < best:
                best = dd; bj = j
        v = x - P[bj]
        L = math.sqrt(v[0] ** 2 + v[1] ** 2 + v[2] ** 2)
        s = exact_root(bj, v[0] / L, v[1] / L, v[2] / L, P, R, k, iso)
        if s < L - 0.3:
            nf += 1
    return nf


def star_test(metrics):
    rng = np.random.default_rng(1)
    out = {}
    w = h = 240
    for name, Sf, On in [('reposo', lambda: 0.0, 0.0), ('inhalar', lambda: 1.0, 1.0), ('exhalar', lambda: -1.0, 1.0),
                         ('transicion', lambda: float(rng.uniform(-1, 1)), 1.0)]:
        tot = 0; fail = 0; frames_fail = 0
        for it in range(80):
            T = float(rng.uniform(0, 600))
            P, R, k, br, rad = state(T, Sf(), On)
            hit, cov, n, tt = render_raymarch(P, R, rad, k, CAM, TANH, w, h)
            ys, xs = np.nonzero(hit > 0.5)
            if len(ys) == 0:
                continue
            # posiciones de impacto
            u = ((xs + 0.5) / w * 2 - 1) * TANH; v = (1 - (ys + 0.5) / h * 2) * TANH
            dirs = CAM[3:6][None] + u[:, None] * CAM[6:9][None] + v[:, None] * CAM[9:12][None]
            dirs /= np.linalg.norm(dirs, axis=1, keepdims=True)
            pts = CAM[0:3][None] + dirs * tt[ys, xs][:, None]
            nf = star_fail(pts, P, R, k, rad * 0.02)
            tot += len(pts); fail += nf; frames_fail += nf > 0
        out[name] = dict(pixeles=tot, fallan=fail, fraccion=fail / max(tot, 1), cuadros_con_falla=int(frames_fail), cuadros=80)
        print('star', name, out[name], flush=True)
    metrics['no_estrellado'] = out


# ----------------------------------------------------------------- 5) convergencia del VS
def vs_convergence(metrics):
    """Error del VS: distancia a la superficie |F - iso| del vertice (lo que se ve) y vertices que SALTAN a otra hoja
    (s mas alla de la primera salida: harian membranas si no los recorta la celda)."""
    rng = np.random.default_rng(2)
    dirs, F = ico(4)
    out = {}
    for nT in [6, 10, 16, 24]:
        ferr = []; jump = 0; n = 0
        for it in range(30):
            T = float(rng.uniform(0, 600)); S = float(rng.uniform(-1, 1)); On = float(rng.integers(0, 2))
            P, R, k, br, rad = state(T, S, On)
            iso = rad * 0.02
            for j in range(P.shape[0]):
                for i in range(0, dirs.shape[0], 3):
                    d = dirs[i]
                    s1 = MB_ProjectVertex(j, d[0], d[1], d[2], P, R, k, iso, nT, 2, False)
                    s0 = exact_root(j, d[0], d[1], d[2], P, R, k, iso)
                    x = P[j] + d * s1
                    ferr.append(abs(BlobField(x[0], x[1], x[2], P, R, k) - iso))
                    jump += s1 > s0 + 1.0; n += 1
        ferr = np.array(ferr)
        key = 'trazado_%d+newton_2' % nT
        out[key] = dict(dist_sup_p50=float(np.percentile(ferr, 50)), dist_sup_p99=float(np.percentile(ferr, 99)),
                        dist_sup_max=float(ferr.max()), frac_saltan_de_hoja=jump / n)
        print('vs', nT, out[key], flush=True)
    metrics['convergencia_vs_unidades'] = out


# ----------------------------------------------------------------- 6) cuello minimo resoluble
def neck_study(seqs, metrics):
    """Para cada cuadro de evento: profundidad del cuello (-max F en el eje del par, en unidades) contra si la malla
    lo dibuja conectado como el raymarch (cantidad de piezas 2D)."""
    out = []
    for title, e, fun, span in seqs:
        i, j = e['pair']
        for t in np.linspace(-span, span, 24):
            T, S, On = fun(t)
            P, R, k, br, rad = state(T, S, On)
            m = pair_necks(P, R, k, rad * 0.02, 96)[i, j]
            row = dict(sec=title, t=float(t), cuello_u=float(-m))
            for lv in [4, 5, 6]:
                fr = render_pair(T, S, On, lv, 'cell', 450, 450, CAM, TANH)
                mm = sil_metrics(fr['hit'], fr['mesh'])
                row['L%d_igual_piezas' % lv] = bool(mm['cc_rm'] == mm['cc_mesh'])
                row['L%d_agujeros' % lv] = mm['holes_px']
            out.append(row)
    metrics['cuello'] = out


# ----------------------------------------------------------------- 7) zoom al cuello mas fino de cada secuencia
def neck_zoom(seqs, metrics):
    """Para cada secuencia, el cuadro con el cuello unido MAS FINO (0 < cuello < 1 u), recortado 1:1 y ampliado x3:
    raymarch / malla L4 / L5 / L6 / diferencia L5."""
    f1 = font(18); f2 = font(14)
    tile = 260; gap = 6; crop = 90
    rows = []
    for title, e, fun, span in seqs:
        i, j = e['pair']
        best = None
        for t in np.linspace(-span, span, 61):
            T, S, On = fun(t)
            P, R, k, br, rad = state(T, S, On)
            c = -pair_necks(P, R, k, rad * 0.02, 96)[i, j]
            if 0.0 < c < 1.0 and (best is None or c < best[0]):
                best = (c, t)
        if best:
            rows.append((title, best[1], best[0], fun, i, j))
    sh = Image.new('RGB', (170 + 5 * (tile + gap) + 20, 50 + len(rows) * (tile + 50)), (24, 24, 30))
    d = ImageDraw.Draw(sh)
    d.text((20, 12), 'El cuello mas fino de cada secuencia (todavia unido), 1:1 ampliado x3  -  1 px = ~0,9 px del visor', fill=(230, 230, 240), font=f1)
    y = 50
    out = []
    for title, t, c, fun, i, j in rows:
        T, S, On = fun(t)
        P, R, k, br, rad = state(T, S, On)
        cx, cy = project(neck_point(P, R, k, i, j, rad * 0.02))
        cx = int(min(max(cx, crop), W - crop)); cy = int(min(max(cy, crop), H - crop))
        box = (cx - crop, cy - crop, cx + crop, cy + crop)
        ims = []
        fr5 = None
        for lv in [None, 4, 5, 6]:
            fr = render_pair(T, S, On, lv or 5, 'cell')
            if lv == 5:
                fr5 = fr
            ims.append(img_rm(fr) if lv is None else img_mesh(fr))
            if lv:
                out.append(dict(sec=title, nivel=lv, cuello_u=float(c), **sil_metrics(fr['hit'][box[1]:box[3], box[0]:box[2]], fr['mesh'][box[1]:box[3], box[0]:box[2]])))
        ims.append(img_diff(fr5))
        d.text((20, y), title + '  (profundidad del cuello en el eje entre centros: %.2f u, 1 u = 2,2 cm; 0 = se corta)' % c, fill=(255, 220, 160), font=f2)
        for n, (im, lab) in enumerate(zip(ims, ['raymarch', 'malla L4', 'malla L5', 'malla L6', 'diferencia L5'])):
            ti = to8(im).crop(box).resize((tile, tile), Image.NEAREST)
            sh.paste(ti, (170 + n * (tile + gap), y + 22))
            d.text((170 + n * (tile + gap) + 4, y + 24), lab, fill=(20, 20, 40), font=f2)
        y += tile + 50
    sh.save(os.path.join(OUT, 'hoja_cuello_zoom.png'))
    metrics['cuello_zoom'] = out


if __name__ == '__main__':
    t0 = time.time()
    metrics = dict(par=PAR, camara=dict(eye=EYE, tanHalf=TANH, W=W, H=H, rad_por_px=2 * TANH / H))
    sheet_states(metrics); print('estados', time.time() - t0, flush=True)
    seqs = pick_sequences(metrics); print('seqs', [s[0] for s in seqs], time.time() - t0, flush=True)
    sheet_sequences(seqs, metrics, 5, 'cell'); print('hoja seq', time.time() - t0, flush=True)
    sheet_sequences(seqs, metrics, 5, 'own', 'hoja_union_desprendimiento_propuesta_literal.png')
    resolution_sweep(seqs, metrics)
    star_test(metrics)
    vs_convergence(metrics)
    neck_study(seqs, metrics)
    neck_zoom(seqs, metrics)
    json.dump(metrics, open(os.path.join(OUT, 'metrics.json'), 'w'), indent=1, default=str)
    print('listo', time.time() - t0)
