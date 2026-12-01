"""nr_field.py - el CAMPO de la neurona de Mind (prototipo offline, 2026-11-23).

Mismo sistema que el metaball optimizado de Breath (tools/metaball_opt): un campo de distancia hecho de primitivas
unidas con smooth-min secuencial, y una malla por pieza cuyos vertices se deslizan en el VS hasta la isosuperficie.
Lo nuevo frente a Breath:
  - primitivas de dos tipos: esfera (cuerpo, lobulos, bulbos) y SEGMENTO AHUSADO (brazos y ramitas);
  - k (suavidad) por primitiva: brazo-cuerpo con membrana gruesa, bulbo-cuello fino;
  - cada pieza de malla sale de su ESQUELETO (un punto o una linea), no solo de un centro;
  - "grupos" de propiedad: cuerpo+lobulos = un grupo; cada brazo, cada bulbo, cada ramita = su grupo.

Q[j] = [tipo, ax, ay, az, bx, by, bz, ra, rb, k]   tipo 0 esfera (a, ra) | tipo 1 segmento a->b, radio ra->rb
G[j] = grupo de la primitiva.
Unidades: el cuerpo mide ~1 (radio). Espacio de Unreal: X hacia adelante (la camara mira +X), Z arriba.
"""
import math
import numpy as np
from numba import njit


# ------------------------------------------------------------------ primitivas
@njit(cache=True)
def prim_dist(Q, j, px, py, pz):
    """distancia aproximada + gradiente (|grad| = 1) de la primitiva j."""
    if Q[j, 0] < 0.5:
        dx = px - Q[j, 1]; dy = py - Q[j, 2]; dz = pz - Q[j, 3]
        l = math.sqrt(dx * dx + dy * dy + dz * dz) + 1e-9
        return l - Q[j, 7], dx / l, dy / l, dz / l
    ax = Q[j, 1]; ay = Q[j, 2]; az = Q[j, 3]
    bx = Q[j, 4] - ax; by = Q[j, 5] - ay; bz = Q[j, 6] - az
    qx = px - ax; qy = py - ay; qz = pz - az
    bb = bx * bx + by * by + bz * bz + 1e-12
    h = (qx * bx + qy * by + qz * bz) / bb
    h = min(max(h, 0.0), 1.0)
    qx -= bx * h; qy -= by * h; qz -= bz * h
    l = math.sqrt(qx * qx + qy * qy + qz * qz) + 1e-9
    r = Q[j, 7] + (Q[j, 8] - Q[j, 7]) * h
    return l - r, qx / l, qy / l, qz / l


@njit(cache=True)
def _smin(res, gx, gy, gz, d, nx, ny, nz, k):
    h = min(max(0.5 + 0.5 * (res - d) / k, 0.0), 1.0)
    res = res + (d - res) * h - k * h * (1.0 - h)
    return res, gx + (nx - gx) * h, gy + (ny - gy) * h, gz + (nz - gz) * h


@njit(cache=True)
def field(Q, flat, i0, n, px, py, pz):
    """smooth-min sobre la lista flat[i0:i0+n] (orden = orden de Q). Devuelve F y grad.
    Con 12 columnas (col 10 = grupo, col 11 = suavidad del grupo) la union es POR GRUPOS: primero cada grupo consigo
    mismo (con la k de cada primitiva: juntas internas casi sin suavidad), despues el grupo entero con el resto (con la
    k del grupo). Asi un brazo se une al cuerpo siempre suave, aunque la gota del cuerpo pase junto a su mitad.
    Con 10 columnas: el smooth-min secuencial de Breath, tal cual."""
    res = 100000.0; gx = 0.0; gy = 0.0; gz = 0.0
    if Q.shape[1] < 12:
        for t in range(n):
            j = flat[i0 + t]
            d, nx, ny, nz = prim_dist(Q, j, px, py, pz)
            res, gx, gy, gz = _smin(res, gx, gy, gz, d, nx, ny, nz, Q[j, 9])
        return res, gx, gy, gz
    cg = -1.0; gd = 100000.0; hx = 0.0; hy = 0.0; hz = 0.0; kg = 1.0
    for t in range(n):
        j = flat[i0 + t]
        d, nx, ny, nz = prim_dist(Q, j, px, py, pz)
        if Q[j, 10] != cg:
            if cg >= 0.0:
                res, gx, gy, gz = _smin(res, gx, gy, gz, gd, hx, hy, hz, kg)
            cg = Q[j, 10]; kg = Q[j, 11]; gd = d; hx = nx; hy = ny; hz = nz
        else:
            gd, hx, hy, hz = _smin(gd, hx, hy, hz, d, nx, ny, nz, Q[j, 9])
    if cg >= 0.0:
        res, gx, gy, gz = _smin(res, gx, gy, gz, gd, hx, hy, hz, kg)
    return res, gx, gy, gz


def group_cols(Q, G):
    """agrega col 10 = grupo y col 11 = suavidad del grupo (la k de su primera primitiva, que la une al resto)."""
    Qg = np.zeros((len(Q), 12)); Qg[:, :10] = Q[:, :10]; Qg[:, 10] = G
    first = {}
    for j in range(len(Q)):
        first.setdefault(int(G[j]), j)
    Qg[:, 11] = [Q[first[int(G[j])], 9] for j in range(len(Q))]
    return Qg


@njit(cache=True)
def group_gap(Q, G, flat, i0, n, g, px, py, pz, sbias, Qo):
    """d(grupo g) - min d(otros grupos)  (<= 0: el punto es del grupo g). El cuerpo (grupo 0) tiene prioridad sbias:
    se queda con la membrana, que su icoesfera (rayos desde el centro) dibuja bien; el tubo solo dibuja el brazo."""
    dg = 1e9; do = 1e9
    for t in range(n):
        j = flat[i0 + t]
        d, a, b, c = prim_dist(Qo, j, px, py, pz)       # Qo: primitivas de PROPIEDAD (no de forma)
        if G[j] == 0:
            d -= sbias
        if G[j] == g:
            dg = min(dg, d)
        else:
            do = min(do, d)
    return dg - do


# ------------------------------------------------------------------ VS: el mismo MB_ProjectVertex, desde un punto del esqueleto
@njit(cache=True)
def project(Q, G, flat, i0, n, g, ox, oy, oz, dx, dy, dz, nTrace, nNewton, nBis, delta, tol, sbias, cnt, startOwn, Qo):
    """s tal que o + d*s esta en F = 0 (o en la frontera de la celda del grupo g). cnt[0] += evaluaciones de primitiva."""
    # arranque en la superficie de la PROPIA primitiva: la union suave solo agranda, asi que ahi seguro se esta adentro
    dg = 0.0
    if startOwn:
        dg = 1e9
    for t in range(n if startOwn else 0):
        j = flat[i0 + t]
        if G[j] == g:
            d, a_, b_, c_ = prim_dist(Q, j, ox, oy, oz)
            dg = min(dg, d)
    if startOwn:
        cnt[0] += 2
    s = max(-dg, 0.0) * 0.98
    for i in range(nTrace):
        f, a, b, c = field(Q, flat, i0, n, ox + dx * s, oy + dy * s, oz + dz * s)
        cnt[0] += n
        if f > -tol:
            break
        s += -f * 0.9                      # 0,9: el segmento ahusado no es exactamente Lipschitz 1
    for i in range(nNewton):
        f, gx, gy, gz = field(Q, flat, i0, n, ox + dx * s, oy + dy * s, oz + dz * s)
        cnt[0] += n
        dd = gx * dx + gy * dy + gz * dz
        st = -f / max(dd, 0.1)
        st = min(max(st, -4.0 * tol), 4.0 * tol)
        s = max(s + st, 0.0)
    cnt[0] += n
    if group_gap(Q, G, flat, i0, n, g, ox + dx * s, oy + dy * s, oz + dz * s, sbias, Qo) > delta:
        lo = 0.0; hi = s
        for i in range(nBis):
            m = 0.5 * (lo + hi)
            cnt[0] += n
            if group_gap(Q, G, flat, i0, n, g, ox + dx * m, oy + dy * m, oz + dz * m, sbias, Qo) > delta:
                hi = m
            else:
                lo = m
        s = lo
    return s


@njit(cache=True)
def build(Q, G, flat, pstart, pcount, vpiece, vgroup, vorig, vdir, nTrace, nNewton, nBis, delta, tol, sbias, V, N, cnt,
          PC, PR, pmax, prefilter, startOwn, Qo, oslack, TH, thickD):
    """Todos los vertices: posicion final + normal del VS (grad analitico del campo).
    prefilter: antes de iterar, cada vertice se queda solo con las primitivas cuya esfera envolvente (+k) toca su rayo
    [o, o + d*smax] (smax = alcance de la pieza). Es una prueba barata por primitiva (cnt[1]); despues itera con esas."""
    sel = np.empty(256, np.int64)
    for i in range(V.shape[0]):
        p = vpiece[i]
        i0 = pstart[p]; n = pcount[p]
        ox = vorig[i, 0]; oy = vorig[i, 1]; oz = vorig[i, 2]; dx = vdir[i, 0]; dy = vdir[i, 1]; dz = vdir[i, 2]
        if prefilter:
            ns = 0; sm = pmax[p]
            for t in range(n):
                j = flat[i0 + t]
                cx = PC[j, 0] - ox; cy = PC[j, 1] - oy; cz = PC[j, 2] - oz
                tt = min(max(cx * dx + cy * dy + cz * dz, -thickD), sm)   # incluye el punto hundido del grosor
                ex = cx - dx * tt; ey = cy - dy * tt; ez = cz - dz * tt
                if G[j] == vgroup[i] or math.sqrt(ex * ex + ey * ey + ez * ez) < PR[j] + Q[j, 9] + (sbias if G[j] == 0 else 0.0) + oslack:
                    sel[ns] = j; ns += 1
            cnt[1] += n
            lst = sel; li0 = 0; ln = ns
        else:
            lst = flat; li0 = i0; ln = n
        s = project(Q, G, lst, li0, ln, vgroup[i], ox, oy, oz, dx, dy, dz, nTrace, nNewton, nBis, delta, tol, sbias, cnt, startOwn, Qo)
        x = ox + dx * s; y = oy + dy * s; z = oz + dz * s
        V[i, 0] = x; V[i, 1] = y; V[i, 2] = z
        f, gx, gy, gz = field(Q, lst, li0, ln, x, y, z)
        cnt[0] += ln
        l = math.sqrt(gx * gx + gy * gy + gz * gz) + 1e-9
        N[i, 0] = gx / l; N[i, 1] = gy / l; N[i, 2] = gz / l
        # GROSOR (para el color): el campo en un punto hundido thickD hacia adentro. Cuerpo grueso -> muy negativo;
        # cuello o bulbo fino -> el punto ya salio del otro lado -> positivo. Una evaluacion mas por vertice.
        if thickD > 0.0:
            fq, a_, b_, c_ = field(Q, lst, li0, ln, x - N[i, 0] * thickD, y - N[i, 1] * thickD, z - N[i, 2] * thickD)
            cnt[0] += ln
            TH[i] = fq


# ------------------------------------------------------------------ la neurona: esqueleto en funcion de la actividad
def _sm(e0, e1, x):
    t = min(max((x - e0) / (e1 - e0), 0.0), 1.0)
    return t * t * (3 - 2 * t)


def _dir(az, el):
    # brazos repartidos en el plano Y-Z (de frente a la camara), con algo de profundidad X
    return np.array([math.sin(el), math.cos(el) * math.cos(az), math.cos(el) * math.sin(az)])


NPAR = dict(
    NArms=5, NSprouts=4, Seed=7,
    SomaLo=0.80, SomaHi=1.00,            # radio del cuerpo
    LenLo=1.22, LenHi=1.75,              # largo del brazo / radio del cuerpo: Lo + Hi * act * ganancia
    BaseLo=0.20, BaseHi=0.42,            # radio del brazo en su base (la membrana)
    NeckLo=0.085, NeckHi=0.13,           # radio del cuello (mitad del brazo)
    TipLo=0.065, TipHi=0.10,             # radio junto al bulbo
    BulbLo=0.27, BulbHi=0.36,            # radio del bulbo / radio del cuerpo
    KArmLo=0.15, KArmHi=0.70,            # suavidad brazo-cuerpo (membrana)
    KBulb=0.09, KBulbHi=0.07,            # suavidad bulbo-cuello
    LobeOff=0.40, LobeR=0.60,            # lobulos del cuerpo (irregularidad a alta actividad)
    CurlLo=0.08, CurlHi=0.34,            # curvatura de los brazos (fraccion del largo)
    CurlSpeed=0.30, SwayLo=0.10, SwayHi=0.22,
)


def neuron(act, T, par=NPAR, soma_level=4, bulb_level=4, tube_mk=(16, 32), sprout_mk=(12, 16), sprout_level=3):
    """Devuelve Q, G y la descripcion de las piezas para la actividad act (0..1) y el tiempo T (s)."""
    rng = np.random.default_rng(par['Seed'])
    a = min(max(act, 0.0), 1.0)
    na, ns = par['NArms'], par['NSprouts']
    az0 = rng.uniform(0, 2 * math.pi)
    gains = rng.uniform(0.55, 1.35, na)
    gains[rng.integers(na)] = 1.45                       # un brazo dominante (como en las referencias)
    azj = rng.uniform(-0.15, 0.15, na)
    elj = rng.uniform(-0.30, 0.30, na)
    ph = rng.uniform(0, 2 * math.pi, (na + ns, 4))
    sprout_dir = rng.normal(size=(ns, 3))
    sprout_g = rng.uniform(0.6, 1.2, ns)

    Rs = par['SomaLo'] + (par['SomaHi'] - par['SomaLo']) * a
    cs = par['CurlSpeed']
    prims = []; groups = []; pieces = []
    # 0) cuerpo + lobulos (grupo 0)
    prims.append([0, 0, 0, 0, 0, 0, 0, Rs, Rs, 0.3]); groups.append(0)
    gid = 1
    arms = []
    arm_g = []; bulb_g = []; arm_seg2 = set(); sprout_soma_g = set(); sprout_arm_g = {}; sprout_parent = {}
    for i in range(na):
        sway = par['SwayLo'] + (par['SwayHi'] - par['SwayLo']) * a
        az = az0 + 2 * math.pi * i / na + azj[i] + sway * math.sin(T * cs * 0.7 + ph[i, 0])
        el = elj[i] + sway * 0.8 * math.sin(T * cs * 0.55 + ph[i, 1])
        d = _dir(az, el)
        g = 1.0 + (gains[i] - 1.0) * (0.35 + 0.65 * a)  # la asimetria crece con la actividad
        L = Rs * (par['LenLo'] + par['LenHi'] * a * g)
        # curvatura: vector perpendicular que gira despacio (el "curl")
        c = np.array([math.sin(T * cs + ph[i, 2]), math.cos(T * cs * 0.83 + ph[i, 3]), math.sin(T * cs * 1.31 + ph[i, 0])])
        c -= d * np.dot(c, d)
        curl = L * (par['CurlLo'] + (par['CurlHi'] - par['CurlLo']) * a)
        m = d * L * 0.46 + c * curl
        tip = d * L + c * curl * 0.35
        rb = Rs * (par['BaseLo'] + par['BaseHi'] * a) * (0.55 + 0.55 * g)
        rn = Rs * (par['NeckLo'] + par['NeckHi'] * a) * (0.6 + 0.5 * g)
        rt = Rs * (par['TipLo'] + par['TipHi'] * a)
        Rb = Rs * (par['BulbLo'] + par['BulbHi'] * a * g ** 1.4)
        kA = par['KArmLo'] + (par['KArmHi'] - par['KArmLo']) * a
        kB = par['KBulb'] + par['KBulbHi'] * a
        arms.append((d, L, m, tip))
        if True:                              # lobulos del cuerpo hacia 3 brazos: cuerpo irregular a alta actividad
            off = d * Rs * par['LobeOff'] * a
            prims.append([0, *off, 0, 0, 0, Rs * par['LobeR'], 0, 0.3]); groups.append(0)
        ga = gid; gid += 1
        a0 = d * Rs * 0.72                              # el brazo nace en la superficie: no se adueña del cuerpo
        prims.append([1, *a0, *m, rb, rn, kA]); groups.append(ga)
        prims.append([1, *m, *tip, rn, rt, 0.06]); groups.append(ga)
        arm_seg2.add(len(prims) - 1); arm_g.append(ga)
        pieces.append(dict(kind='tube', group=ga, spine=[a0, m, tip], radius=max(rb, Rb), M=tube_mk[0], K=tube_mk[1]))
        gb = gid; gid += 1
        prims.append([0, *tip, 0, 0, 0, Rb, 0, kB]); groups.append(gb)
        bulb_g.append(gb)
        pieces.append(dict(kind='ico', group=gb, center=tip, radius=Rb, level=bulb_level))
    for s in range(ns):
        # ramitas: dos salen del cuerpo (a baja actividad son bultitos), dos salen de la mitad de un brazo
        on = _sm(0.15, 0.7, a) if s >= 2 else 1.0
        if s < 2:
            base = np.zeros(3)
            d = sprout_dir[s] / np.linalg.norm(sprout_dir[s])
            L = Rs * (0.98 + 0.75 * a * sprout_g[s])
        else:
            dA, LA, mA, tA = arms[(s - 2) * 2 + 1]
            base = mA * 0.9
            d = sprout_dir[s] - dA * np.dot(sprout_dir[s], dA)
            d /= np.linalg.norm(d)
            L = Rs * (0.15 + 0.55 * a * sprout_g[s]) * on
        d = d + 0.25 * a * np.array([math.sin(T * cs * 0.9 + ph[na + s, 0]), math.sin(T * cs * 0.7 + ph[na + s, 1]),
                                     math.sin(T * cs * 1.1 + ph[na + s, 2])])
        d /= np.linalg.norm(d)
        L = max(L, 1e-3)
        tip = base + d * L
        rn = Rs * (0.05 + 0.02 * a) * max(on, 0.05)
        Rb = Rs * (0.10 + 0.06 * a) * max(on, 0.05)
        gn = gid; gid += 1
        prims.append([1, *base, *tip, rn * 1.4, rn, 0.05 + 0.05 * a]); groups.append(gn)
        pieces.append(dict(kind='tube', group=gn, spine=[base, 0.5 * (base + tip), tip], radius=max(rn * 1.4, Rb), M=sprout_mk[0], K=sprout_mk[1]))
        gb = gid; gid += 1
        prims.append([0, *tip, 0, 0, 0, Rb, 0, 0.05 + 0.03 * a]); groups.append(gb)
        if s < 2:
            sprout_soma_g |= {gn, gb}; parent = {0}
        else:
            ia = (s - 2) * 2 + 1; sprout_arm_g.setdefault(ia, set()).update({gn, gb}); parent = {arm_g[ia]}
        sprout_parent[gn] = parent | {gb}; sprout_parent[gb] = parent | {gn}
        pieces.append(dict(kind='ico', group=gb, center=tip, radius=Rb, level=sprout_level))
    pieces.insert(0, dict(kind='ico', group=0, center=np.zeros(3), radius=Rs * (1 + par['LobeOff']), level=soma_level))
    G = np.array(groups, np.int64)
    # listas por TOPOLOGIA (lo que cada pieza puede tocar): el cuerpo ve sus lobulos, la base de los brazos, los bulbos
    # (a baja actividad tocan el cuerpo) y las ramitas del cuerpo; un brazo ve el cuerpo, su bulbo y sus ramitas;
    # un bulbo ve su brazo y el cuerpo. Los brazos NO se ven entre si: si se cruzan, se atraviesan sin membrana.
    soma = {j for j in range(len(G)) if G[j] == 0}
    fam = []                                             # familia de cada brazo: sus segmentos, su bulbo, sus ramitas
    for i in range(na):
        gs = {arm_g[i], bulb_g[i]} | set(sprout_arm_g.get(i, ()))
        fam.append({j for j in range(len(G)) if G[j] in gs})
    ALL = set(range(len(G)))
    for p in pieces:
        g = p['group']
        if g == 0 or g in sprout_soma_g:
            need = ALL                                   # el cuerpo y sus ramitas pueden tocar cualquier brazo
        else:
            i = next(i for i in range(na) if any(G[j] == g for j in fam[i]))
            need = soma | fam[i] | fam[(i - 1) % na] | fam[(i + 1) % na]   # tu brazo y los dos vecinos
        p['prims'] = sorted(need)
    return np.array(prims, float), G, pieces


def prim_bounds(Q):
    c = np.where(Q[:, :1] < 0.5, Q[:, 1:4], 0.5 * (Q[:, 1:4] + Q[:, 4:7]))
    r = np.where(Q[:, 0] < 0.5, Q[:, 7], 0.5 * np.linalg.norm(Q[:, 4:7] - Q[:, 1:4], axis=1) + np.maximum(Q[:, 7], Q[:, 8]))
    return c, r
