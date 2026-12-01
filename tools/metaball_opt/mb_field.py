"""mb_field.py - el CAMPO del metaball de Breath, portado 1:1 de M_BreathBlob_SC (Custom_0 + Custom_1..4).

Nombres = los del HLSL / material, para que la traduccion a Unreal sea directa:
  BreathMap()      = Custom_2 (BreathAttractSpread) + Custom_3 (BreathCurl) + Custom_1 (BreathRadius) + Custom_4 (BreathBright)
  BlobCenters()    = el primer bucle del Custom_0 (P[j], R[j]); en Unreal lo puede calcular el BP y pasar 6 float4
  BlobField()      = el smooth-min secuencial del march (identico, mismo orden de gotas)
  BlobFieldGrad()  = el mismo bucle llevando el gradiente analitico: grad = lerp(grad, n_j, h)
                     (prueba: d/dx[lerp(a,b,h) - k h(1-h)] = (1-h)grad a + h grad b; los terminos de h se cancelan)
                     -> |grad| <= 1 (Lipschitz 1): un rayo desde ADENTRO puede avanzar -F sin cruzar la superficie.

Valores = los LEIDOS el 2026-11-22 de la instancia Entering_Blob (Test_Breath) y su MID.
"""
import math
import numpy as np
from numba import njit

# ---- valores reales (instancia BP_BreathBlob_SC_C_0 en Test_Breath + MID_M_BreathBlob_SC_0) ----
PAR = dict(
    SizeCM=220.0,            # 1 unidad del SDF = 2,2 cm en el mundo
    BlobRadius=13.58, Smoothness=9.0, Spread=19.46,
    AttractSpeed=0.18, AttractMin=0.05, AttractMax=0.92,   # Sine_0 con Period 2pi -> sin(T*AttractSpeed)
    CurlAmount=19.37, CurlSpeed=0.42, Steps=64,
    Brightness=1.12344, SizeVariation=0.45, BlobCount=6,
    BreathAttract=1.0,
    BreathSpreadIn=-0.85, BreathSpreadOut=0.6,
    BreathCurlIn=-0.7, BreathCurlOut=0.5,
    BreathRadiusIn=0.0, BreathRadiusOut=-0.15,
    BreathBrightIn=0.0, BreathBrightOut=0.0,
    EdgeAA=1.5, FlowAmt=0.0, FlowScale=0.088,
    ColorLight=(0.9173, 0.8867, 1.0), ColorShadow=(0.0533, 0.0615, 0.2917),
    L=(0.42, -0.57, 0.71),   # Constant3Vector_0
    TimePeriod=600.0,        # Time_0: bOverride_Period, 600 s
)

C_TAB = np.array([
    [0.348, 0.000, 0.938], [0.863, 0.314, -0.058], [-0.841, -0.149, 0.416], [-0.716, -0.414, -0.563],
    [0.056, -0.636, 0.605], [0.337, -0.734, -0.266], [-0.202, 0.759, 0.150], [-0.265, 0.370, -0.634],
    [-0.310, 0.284, 0.585], [-0.545, 0.224, -0.113], [0.529, -0.337, 0.206], [0.370, -0.076, -0.358],
    [0.277, 0.361, 0.309], [0.186, 0.601, -0.306], [-0.220, -0.426, 0.030], [-0.027, -0.214, -0.581]])
SF_TAB = np.array([0.90, -0.60, 0.35, -0.90, 0.60, -0.25, 1.00, -0.75,
                   0.45, -0.40, 0.80, -0.85, 0.25, -0.50, 0.70, -0.30])


def _smooth(t):
    return t * t * (3.0 - 2.0 * t)


def _sat(x):
    return min(max(x, 0.0), 1.0)


def BreathMap(T, S, On, p=PAR):
    """Custom_2/3/1/4 tal cual. Devuelve (Attract, CurlAmt, Rad, Bright)."""
    t = _sat((S + 1.0) * 0.5)
    g = _sat(On * p['BreathAttract'])
    mSp = 1.0 + S * (-p['BreathSpreadOut'] + (p['BreathSpreadIn'] + p['BreathSpreadOut']) * _smooth(t))
    aClock = p['AttractMin'] + (p['AttractMax'] - p['AttractMin']) * math.sin(T * p['AttractSpeed'])
    attract = aClock + ((1.0 - mSp) - aClock) * g

    def m(cin, cout):
        mm = 1.0 + S * (-cout + (cin + cout) * _smooth(t))
        return 1.0 + (mm - 1.0) * g
    curl = p['CurlAmount'] * m(p['BreathCurlIn'], p['BreathCurlOut'])
    rad = p['BlobRadius'] * m(p['BreathRadiusIn'], p['BreathRadiusOut'])
    bright = p['Brightness'] * m(p['BreathBrightIn'], p['BreathBrightOut'])
    return attract, curl, rad, bright


def BlobCenters(T, S, On, p=PAR):
    """Primer bucle del Custom_0. T = Time (envuelve a 600 s). Devuelve P (N,3), R (N,), Smth, Bright."""
    T = T % p['TimePeriod']
    attract, curl, rad, bright = BreathMap(T, S, On, p)
    rad = max(rad, 0.5)
    smth = max(p['Smoothness'], 0.01)
    sv = min(max(p['SizeVariation'], 0.0), 0.95)
    N = int(min(max(p['BlobCount'] + 0.5, 1), 16))
    cs = p['CurlSpeed']
    P = np.zeros((N, 3))
    R = np.zeros(N)
    for j in range(N):
        f = float(j)
        c = np.array([math.sin(T * cs + f * 1.7), math.cos(T * cs * 0.83 + f * 2.3), math.sin(T * cs * 1.31 + f * 0.9)])
        P[j] = C_TAB[j] * p['Spread'] * (1.0 - attract) + c * curl
        R[j] = max(rad * (1.0 + sv * SF_TAB[j]), 0.5)
    return P, R, smth, bright


@njit(cache=True, fastmath=False)
def BlobField(px, py, pz, P, R, k):
    """smooth-min secuencial = el bucle interno del march del Custom_0."""
    res = 100000.0
    for j in range(P.shape[0]):
        dx = px - P[j, 0]; dy = py - P[j, 1]; dz = pz - P[j, 2]
        ds = math.sqrt(dx * dx + dy * dy + dz * dz) - R[j]
        h = 0.5 + 0.5 * (res - ds) / k
        h = min(max(h, 0.0), 1.0)
        res = res + (ds - res) * h - k * h * (1.0 - h)
    return res


@njit(cache=True, fastmath=False)
def BlobFieldGrad(px, py, pz, P, R, k):
    """Mismo bucle + gradiente analitico (para la normal y para Newton en el VS)."""
    res = 100000.0
    gx = 0.0; gy = 0.0; gz = 0.0
    for j in range(P.shape[0]):
        dx = px - P[j, 0]; dy = py - P[j, 1]; dz = pz - P[j, 2]
        ln = math.sqrt(dx * dx + dy * dy + dz * dz) + 1e-9
        ds = ln - R[j]
        h = 0.5 + 0.5 * (res - ds) / k
        h = min(max(h, 0.0), 1.0)
        res = res + (ds - res) * h - k * h * (1.0 - h)
        gx = gx + (dx / ln - gx) * h
        gy = gy + (dy / ln - gy) * h
        gz = gz + (dz / ln - gz) * h
    return res, gx, gy, gz


@njit(cache=True)
def BlobOwner(px, py, pz, P, R):
    """La gota 'que mas aporta' = la de menor distancia propia ds_j. Devuelve (j, ds_j, min_otras)."""
    best = 1e9; second = 1e9; bj = -1
    for j in range(P.shape[0]):
        dx = px - P[j, 0]; dy = py - P[j, 1]; dz = pz - P[j, 2]
        ds = math.sqrt(dx * dx + dy * dy + dz * dz) - R[j]
        if ds < best:
            second = best; best = ds; bj = j
        elif ds < second:
            second = ds
    return bj, best, second


@njit(cache=True)
def CellGap(px, py, pz, P, R, j):
    """ds_j - min_{k!=j} ds_k  (<= 0: el punto es de la gota j). Monotono no decreciente en rayos que salen de P[j]."""
    dx = px - P[j, 0]; dy = py - P[j, 1]; dz = pz - P[j, 2]
    dj = math.sqrt(dx * dx + dy * dy + dz * dz) - R[j]
    mo = 1e9
    for i in range(P.shape[0]):
        if i == j:
            continue
        dx = px - P[i, 0]; dy = py - P[i, 1]; dz = pz - P[i, 2]
        d = math.sqrt(dx * dx + dy * dy + dz * dz) - R[i]
        if d < mo:
            mo = d
    return dj - mo
