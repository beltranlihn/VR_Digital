# -*- coding: utf-8 -*-
"""lumps_v3.py - V3 del Entorno Lomas v2 con la regla de Beltran (11-21): "los entornos se funden; no un shader encima de otro con
cortes duros". Los 10 heroes dejan de ser mallas clavadas en el valle: son BULTOS del mismo campo de alturas (ValleyHeightVS /
ValleyGradVS), una sola superficie. Este script es el modelo de referencia de la funcion HLSL `LumpH` (hlsl/v2/lumps.hlsl) y
escribe los 30 vectores de la MPC (Lump0A..Lump9C, indices 32..61).

  python lumps_v3.py  -> out/lumps_v3.json (vectores + chequeos) + docs/entorno-lomas/caps/V3_modelo_arriba.png

Por bulto i (cm, grados):  A = (cx, cy, sx, sy) . B = (yaw, H, apexU, apexV) . C = (rim2, rim3, ondulacion, familia + semilla)
Perfil (1 - e^2)^2: pendiente 0 en el borde -> se funde con el llano sin linea. Apex corrido por un warp suave (C1).
"""
import json, math, os
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw

AQUI = Path(os.path.dirname(os.path.abspath(__file__)))
RAIZ = AQUI.parent.parent
OUT = RAIZ / "VR_Test" / "Saved" / "ClaudeScripts" / "EntornoLomas" / "out"
CAPS = RAIZ / "docs" / "entorno-lomas" / "caps"
SRC = json.load(open(AQUI / "lomas_v2.json", encoding="utf-8"))["lomas"]

# (nombre, fam, centro m, semiejes m, yaw, alto m, apex (u, v), rim2, rim3, ondulacion, semilla)
# Los heroes de lomas_v2.json; el mirador se rehace para el bulto (la cima en el asiento, borde delantero ~13 m).
OVR = {
    "Isla": dict(c=[-8.5, -1.0], s=[24.0, 17.0], yaw=12, apex=[0.42, -0.04], rim2=0.10, rim3=0.05, und=0.0),
    "L9_LenguaArena": dict(und=0.0),
    "L2_PastoCalido": dict(und=0.06),
    "L3_PastoFrio": dict(und=0.06),
}


def lumps():
    L = []
    for e in SRC:
        o = OVR.get(e["name"], {})
        d = dict(name=e["name"], fam=e["fam"], c=e["c"], s=e["s"], yaw=e["yaw"], H=e["H"],
                 apex=[0.9 * e["Apex0"][0], 0.9 * e["Apex0"][1]], rim2=e["Rim"][0], rim3=e["Rim"][2],
                 und=0.12 if e["lod"] == 2 else 0.08, seed=e["Seed"])
        d.update(o)
        L.append(d)
    return L


def lump_h(x, y, d, t=0.0):
    """x, y en cm (arrays). Igual a LumpH de lumps.hlsl."""
    cx, cy = d["c"][0] * 100, d["c"][1] * 100
    sx, sy = d["s"][0] * 100, d["s"][1] * 100
    dx, dy = x - cx, y - cy
    s, c = math.sin(math.radians(d["yaw"])), math.cos(math.radians(d["yaw"]))
    px = (c * dx + s * dy) / sx
    py = (-s * dx + c * dy) / sy
    r2 = px * px + py * py
    ang = np.arctan2(py, px)
    sd = d["seed"]
    rr = 1.0 + d["rim2"] * np.cos(2 * ang + 6.2831853 * sd) + d["rim3"] * np.cos(3 * ang + 2.1 + 10.68 * sd)
    t0 = np.clip(1.0 - r2 / 2.0, 0, 1) ** 2
    wx = px - d["apex"][0] * t0
    wy = py - d["apex"][1] * t0
    e2 = (wx * wx + wy * wy) / (rr * rr)
    tt = np.clip(1.0 - e2, 0, 1)
    bb = tt * tt
    und = 1.0 + d["und"] * tt * np.sin(6.2831853 * (1.3 * wx + 0.7 * wy) + 6.2831853 * sd + 6.2831853 * t / (27.0 + 20.0 * sd))
    return d["H"] * 100 * bb * und, bb


def field(x, y, L, t=0.0):
    h = np.zeros_like(x)
    for d in L:
        hh, _ = lump_h(x, y, d, t)
        h += hh
    return h


def solve_mirador(L):
    m = L[0]
    m["H"] = 4.0
    h0 = field(np.array([0.0]), np.array([0.0]), [m])[0]
    m["H"] = round(4.0 * 400.0 / h0, 3)
    return m


def checks(L):
    r = {}
    e = 5.0
    X = np.array([0.0, e, -e, 0.0, 0.0]); Y = np.array([0.0, 0.0, 0.0, e, -e])
    h = field(X, Y, L)
    r["mirador_z_cm"] = round(float(h[0]), 1)
    r["mirador_pendiente_g"] = round(math.degrees(math.atan(math.hypot((h[1] - h[2]) / (2 * e), (h[3] - h[4]) / (2 * e)))), 2)
    xs = np.linspace(0, 3000, 601)
    hx = field(xs, np.zeros_like(xs), L)
    sl = np.degrees(np.arctan(np.abs(np.gradient(hx, xs))))
    r["pendiente_max_delante_g"] = round(float(sl.max()), 1)
    r["borde_delantero_m"] = round(float(xs[np.argmax(hx < 5.0)] / 100.0), 1)
    # velocidad vertical aparente de los que ondulan
    vel = {}
    for d in L:
        if d["und"] == 0:
            continue
        ang = np.linspace(0, 2 * np.pi, 90)
        rr = np.linspace(0.05, 1.2, 40)
        A, R = np.meshgrid(ang, rr)
        cx, cy = d["c"][0] * 100, d["c"][1] * 100
        x = cx + R * d["s"][0] * 100 * np.cos(A); y = cy + R * d["s"][1] * 100 * np.sin(A)
        best = 0.0
        for t in np.linspace(0, 60, 31):
            h0, _ = lump_h(x, y, d, t); h1, _ = lump_h(x, y, d, t + 0.25)
            dist = np.hypot(x, y)
            best = max(best, float(np.max(np.degrees(np.abs(h1 - h0) / dist) / 0.25)))
        vel[d["name"]] = round(best, 3)
    r["vel_vertical_gps"] = vel
    return r


def vectors(L):
    V = []
    for i, d in enumerate(L):
        V.append(("Lump%dA" % i, [d["c"][0] * 100, d["c"][1] * 100, d["s"][0] * 100, d["s"][1] * 100]))
        V.append(("Lump%dB" % i, [float(d["yaw"]), d["H"] * 100, d["apex"][0], d["apex"][1]]))
        V.append(("Lump%dC" % i, [d["rim2"], d["rim3"], d["und"], d["fam"] + min(d["seed"], 0.99)]))
    return V


def arriba(L):
    S, R = 800, 30000.0
    xs = np.linspace(R, -R, S); ys = np.linspace(-R, R, S)
    Yg, Xg = np.meshgrid(ys, xs)
    h = field(Xg, Yg, L)
    v = np.clip(h / 3000.0, 0, 1)
    img = (np.stack([v, v, v], -1) * 200 + 40).astype(np.uint8)
    im = Image.fromarray(img); dr = ImageDraw.Draw(im)
    e = S / 2
    dr.ellipse([e - 3, e - 3, e + 3, e + 3], fill=(255, 0, 0)); dr.line([e, e, e, e - 30], fill=(255, 0, 0), width=2)
    dr.text((6, 6), "V3 modelo: bultos en el campo (gris = alto, 0-30 m); +-300 m; X adelante = arriba", fill=(255, 255, 0))
    return im


if __name__ == "__main__":
    L = lumps()
    solve_mirador(L)
    r = checks(L)
    vec = vectors(L)
    os.makedirs(OUT, exist_ok=True)
    json.dump({"lumps": L, "vectors": vec, "checks": r}, open(OUT / "lumps_v3.json", "w"), indent=1)
    print(json.dumps(r, indent=1))
    print("mirador H m", L[0]["H"])
    arriba(L).save(CAPS / "V3_modelo_arriba.png")
