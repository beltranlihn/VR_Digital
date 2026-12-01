# mv_anim.py — armado / desarmado del mando v2 (1,5 s / 1,2 s), el mismo lenguaje "transformer" del sensor v4:
# cada pieza nace (escala 0 → 1 con rebote), llega desde afuera girando y encaja. Lo usan la vista previa
# (gen_mando_v2.py con MV_ASSEMBLY=1) y la exportación (export_mando2.py), así lo que se ve es lo que se importa.
#
# Cada pieza da una TRANSFORMACIÓN DELTA en el marco del mando: M(t) = D(t) @ M_reposo.
import math
from mathutils import Matrix, Vector

D_ARMADO, D_DESARMADO = 1.5, 1.2
LUZ = (1.10, 1.45)          # la luz (emisor + banda de la perla) se enciende con smoothstep en este tramo


def back(p, k):
    q = p - 1.0
    return 1.0 + (k + 1.0) * q ** 3 + k * q ** 2


def prog(t, t0, t1):
    return min(1.0, max(0.0, (t - t0) / (t1 - t0)))


def smooth(p):
    p = min(1.0, max(0.0, p))
    return p * p * (3 - 2 * p)


def luz(t):
    return smooth(prog(t, *LUZ))


def specs(F, cents, hinge_piv, hinge_ax, nose, pc):
    """F: marcos del generador (a, n_fb, PL['cap'], fwd, side). cents: centro de cada pieza (Vector, m)."""
    a = Vector(F['a']); n_fb = Vector(F['n_fb']); n_cap = Vector(F['PL']['cap'][0])
    fwd = Vector(F['fwd']); side = Vector(F['side'])
    S = [
        # nombre            hueso                 t0    t1    centro              desde (m)                          eje giro       grados
        ('MV2_Pie',             'pieza_pie',              0.00, 0.50, cents['MV2_Pie'],             a * 0.040,                          a,             70),
        ('MV2_CascaraAtras',    'pieza_cascara_atras',    0.08, 0.62, cents['MV2_CascaraAtras'],    -n_fb * 0.030 + a * 0.010,          side,         -40),
        ('MV2_CascaraAdelante', 'pieza_cascara_adelante', 0.14, 0.68, cents['MV2_CascaraAdelante'], n_fb * 0.030 + a * 0.010,           side,          40),
        ('MV2_Cuello',          'pieza_cuello',           0.28, 0.82, cents['MV2_Cuello'],          fwd * 0.030 - n_cap * 0.010,        n_cap,         45),
        ('MV2_Tapa',            'pieza_tapa',             0.42, 0.98, cents['MV2_Tapa'],            n_cap * 0.045,                      n_cap,        -70),
        ('MV2_Gatillo',         'gatillo',                0.66, 1.14, Vector(hinge_piv),            fwd * 0.025 - n_cap * 0.020,        Vector(hinge_ax), 60),
        ('MV2_Emisor',          'emisor',                 1.00, 1.18, Vector(nose),                 Vector((0, 0, 0)),                  n_cap,          0),
    ]
    out = [dict(name=s[0], bone=s[1], t0=s[2], t1=s[3], c=Vector(s[4]), off=Vector(s[5]), axis=Vector(s[6]).normalized(),
                deg=s[7]) for s in S]
    # la perla nace en el emisor y viaja hasta su lugar, adelante
    out.append(dict(name='MV2_Perla', bone='perla', t0=1.08, t1=1.50, c=Vector(pc), off=Vector(nose) - Vector(pc),
                    axis=fwd.normalized(), deg=0))
    return out


def delta(sp, t):
    """Transformación delta (marco del mando) de una pieza en el tiempo t del ARMADO."""
    p = prog(t, sp['t0'], sp['t1'])
    c = sp['c']
    if p <= 0.0:
        return Matrix.Translation(c) @ Matrix.Diagonal((1e-4, 1e-4, 1e-4, 1.0)) @ Matrix.Translation(-c)
    s = max(1e-4, back(p, 1.25)); q = back(p, 0.55); r = back(p, 0.9)
    R = Matrix.Rotation(math.radians(sp['deg']) * (1.0 - r), 4, sp['axis'])
    return Matrix.Translation(c + sp['off'] * (1.0 - q)) @ R @ Matrix.Diagonal((s, s, s, 1.0)) @ Matrix.Translation(-c)


def t_desarmado(u):
    """Tiempo de armado equivalente durante el desarmado (u = 0..D_DESARMADO s): el armado al revés, más rápido."""
    return D_ARMADO * (1.0 - u / D_DESARMADO)


def gatillo(hinge_piv, hinge_ax, deg):
    """Delta del gatillo apretado `deg` grados (apretar = +; a fondo 14)."""
    c = Vector(hinge_piv)
    return Matrix.Translation(c) @ Matrix.Rotation(math.radians(deg), 4, Vector(hinge_ax)) @ Matrix.Translation(-c)
