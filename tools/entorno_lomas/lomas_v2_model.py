# -*- coding: utf-8 -*-
"""lomas_v2_model.py - V0 del Entorno Lomas v2 (PLAN-V2 5.2): el campo del valle de Breath (valley_model.py, con los valores del
CDO de BP_BreathValley_SC) + los heroes de lomas_v2.json (FLoma.Pos de lomas_model.py) + la laguna + el ojo a 5,2 m.

  python lomas_v2_model.py   -> docs/entorno-lomas/caps/V0_arriba.png, V0_siluetas_360.png, V0_previa_4_paletas.png
                                + Saved/ClaudeScripts/EntornoLomas/out/v0.json (chequeos)
Chequeos: superficie del mirador en (0, 0) = 400 +- 2 cm con pendiente < 3 grados; velocidad vertical <= 0,5 grados/s;
la orilla lejana de la laguna cierra contra colinas; 1-2 colinas salen del agua.
"""
import json, math, os, sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw

AQUI = Path(os.path.dirname(os.path.abspath(__file__)))
RAIZ = AQUI.parent.parent
sys.path.insert(0, str(RAIZ / ".claude" / "skills" / "unreal-vr" / "scripts"))
sys.path.insert(0, str(AQUI))
import valley_model as VM          # noqa: E402
import lomas_model as LM           # noqa: E402

CAPS = RAIZ / "docs" / "entorno-lomas" / "caps"
OUT = RAIZ / "VR_Test" / "Saved" / "ClaudeScripts" / "EntornoLomas" / "out"
LOMAS = json.load(open(AQUI / "lomas_v2.json", encoding="utf-8"))["lomas"]
EYE = np.array([0.0, 0.0, 520.0])
# valores del CDO de BP_BreathValley_SC (leidos por MCP 2026-11-21), salvo HillSeed 63 -> 119 (V0: mas heroes visibles al frente)
CDO = dict(HillAmp=2200, HillScale=8, HillSeed=119, HillNear=4500, FarBase=2600, FarAmp=5500, FarScale=22, FarSeed=151,
           SwellAmp=2800, SwellSpeed=2, SwellShade=1000, MorphAmt=0.45, MorphSpeed=2)
Q = VM.params(**CDO)
ISLE = dict(cx=7500.0, cy=500.0, rx=6200.0, ry=4000.0, shallow=0.25, shoreH=30.0)


def hero_pos(q, L, t, morph=True):
    L2 = dict(L)
    L2["c"] = L["c"]
    P, p = LM.pos(q, L2, t, 1.0, morph)
    P[..., 2] += L.get("z", 0.0)
    return P, p


def lagoon(x, y, h):
    lq = np.stack([(x - ISLE["cx"]) / ISLE["rx"], (y - ISLE["cy"]) / ISLE["ry"]], -1)
    lm = 1.0 - (lq ** 2).sum(-1) + 0.18 * np.sin(3.1 * lq[..., 0] + 1.3) * np.sin(2.3 * lq[..., 1] + 0.7)
    s = np.clip(lm / ISLE["shallow"], 0, 1)
    s = s * s * (3 - 2 * s)
    u = np.clip(h / ISLE["shoreH"], 0, 1)
    u = u * u * (3 - 2 * u)
    return s * (1 - u), lm


def checks():
    r = {}
    isla = LOMAS[0]
    q0 = None
    # q del punto (0, 0) en la huella del mirador
    y = math.radians(isla["yaw"])
    dx, dy = 0 - isla["c"][0] * 100, 0 - isla["c"][1] * 100
    su, sv = isla["s"][0] * 100, isla["s"][1] * 100
    qx = (dx * math.cos(y) + dy * math.sin(y)) / su
    qy = (-dx * math.sin(y) + dy * math.cos(y)) / sv
    # Pos() deforma la huella (Rim): se busca el q cuya posicion cae en (0, 0) con dos pasos de Newton
    q = np.array([[qx, qy]])
    for _ in range(6):
        P, p = hero_pos(q, isla, 0.0)
        e = P[0, :2]
        J = np.zeros((2, 2))
        for k in range(2):
            d = np.zeros(2); d[k] = 1e-4
            P2, _ = hero_pos(q + d, isla, 0.0)
            J[:, k] = (P2[0, :2] - P[0, :2]) / 1e-4
        q = q - np.linalg.solve(J, e)[None, :]
    P, p = hero_pos(q, isla, 0.0)
    Px, _ = hero_pos(q + np.array([[0.01, 0.0]]), isla, 0.0)
    Py, _ = hero_pos(q + np.array([[0.0, 0.01]]), isla, 0.0)
    n = np.cross(Px[0] - P[0], Py[0] - P[0]); n /= np.linalg.norm(n)
    r["mirador_z_cm"] = round(float(P[0, 2]), 1)
    r["mirador_pendiente_g"] = round(math.degrees(math.acos(abs(n[2]))), 2)
    # velocidad vertical aparente de los heroes que se mueven
    qq = LM.disc(80)
    vel = {}
    for L in LOMAS:
        best = 0.0
        for t in np.linspace(0, 90, 46):
            P0, _ = hero_pos(qq, L, float(t)); P1, _ = hero_pos(qq, L, float(t) + 0.25)
            D0, D1 = P0 - EYE, P1 - EYE
            e0 = np.degrees(np.arctan2(D0[..., 2], np.hypot(D0[..., 0], D0[..., 1])))
            e1 = np.degrees(np.arctan2(D1[..., 2], np.hypot(D1[..., 0], D1[..., 1])))
            best = max(best, float(np.max(np.abs(e1 - e0)) / 0.25))
        vel[L["name"]] = round(best, 3)
    r["vel_vertical_gps"] = vel
    r["pico_gps"] = max(vel.values())
    # laguna: fraccion de agua y colinas que salen del agua
    xs = np.linspace(1000, 15000, 300); ys = np.linspace(-4500, 5500, 220)
    X, Y = np.meshgrid(xs, ys)
    h = VM.valley_h(X, Y, 0.0, Q)
    w, lm = lagoon(X, Y, h)
    inside = lm > 0
    r["laguna_frac_agua_en_mascara"] = round(float((w > 0.5)[inside].mean()), 3)
    r["laguna_islas_frac_seco_en_mascara"] = round(float((w < 0.5)[inside].mean()), 3)
    r["vertices"] = sum({0: 9409, 1: 4225, 2: 2401, 3: 1089}[L["lod"]] for L in LOMAS) + 41281 + 24576 + 640
    return r


def arriba():
    S, R = 900, 60000.0
    xs = np.linspace(R, -R, S); ys = np.linspace(-R, R, S)
    Y, X = np.meshgrid(ys, xs)
    h = VM.valley_h(X, Y, 0.0, Q)
    w, lm = lagoon(X, Y, h)
    img = np.zeros((S, S, 3))
    v = np.clip(h / 8000.0, 0, 1)[..., None]
    img = (1 - v) * np.array([0.82, 0.78, 0.72]) + v * np.array([0.35, 0.38, 0.48])
    img = img * (1 - w[..., None]) + w[..., None] * np.array([0.55, 0.65, 0.8])
    im = Image.fromarray((img * 255).astype(np.uint8))
    d = ImageDraw.Draw(im)
    cols = {0: (60, 75, 95), 1: (200, 160, 120), 2: (120, 140, 170), 3: (40, 45, 48), 4: (215, 205, 190)}
    for L in LOMAS:
        q = LM.disc(60)
        P, p = hero_pos(q, L, 0.0)
        rim = np.concatenate([P[0, :], P[:, -1], P[-1, ::-1], P[::-1, 0]])
        d.polygon([((pp[1] + R) / (2 * R) * S, (R - pp[0]) / (2 * R) * S) for pp in rim], outline=cols[L["fam"]], width=2)
        d.text(((L["c"][1] * 100 + R) / (2 * R) * S, (R - L["c"][0] * 100) / (2 * R) * S), L["name"].split("_")[0], fill=(0, 0, 0))
    e = S / 2
    d.ellipse([e - 3, e - 3, e + 3, e + 3], fill=(255, 0, 0)); d.line([e, e, e, e - 40], fill=(255, 0, 0), width=2)
    d.text((8, 8), "V0 arriba: campo de Breath (gris = alto) + laguna (azul) + heroes; +-600 m; X adelante = arriba", fill=(0, 0, 0))
    return im


def siluetas():
    W, H, ppd = 1440, 200, 4.0
    img = Image.new("RGB", (W, H), (230, 235, 245)); d = ImageDraw.Draw(img)
    base = H - 30
    az = np.radians(np.arange(W) / ppd - 180)
    el_t = np.full(W, -90.0)
    for rr in np.linspace(800, 59000, 400):
        x, y = rr * np.cos(az), rr * np.sin(az)
        h = VM.valley_h(x, y, 0.0, Q)
        el_t = np.maximum(el_t, np.degrees(np.arctan2(h - EYE[2], rr)))
    el_h = np.full(W, -90.0)
    for L in LOMAS[1:]:
        P, p = hero_pos(LM.disc(140), L, 0.0)
        D = P - EYE
        a = np.degrees(np.arctan2(D[..., 1], D[..., 0]))
        e = np.degrees(np.arctan2(D[..., 2], np.hypot(D[..., 0], D[..., 1])))
        xi = ((a + 180) * ppd).astype(int) % W
        np.maximum.at(el_h, xi.ravel(), e.ravel())
    for xi in range(W):
        d.line([xi, base, xi, base - max(el_t[xi], -3) * 10], fill=(150, 160, 185))
        if el_h[xi] > el_t[xi]:
            d.line([xi, base - el_t[xi] * 10, xi, base - el_h[xi] * 10], fill=(70, 70, 90))
    d.line([0, base, W, base], fill=(255, 0, 0))
    for a in range(-180, 181, 30):
        x = (a + 180) * ppd; d.text((x + 2, base + 8), "%d" % a, fill=(0, 0, 0))
    d.text((5, 5), "V0 siluetas 360 desde el ojo (5,2 m): gris claro = campo de Breath, oscuro = heroes. Elevacion x10; rojo = horizonte del ojo", fill=(0, 0, 0))
    return img


if __name__ == "__main__":
    os.makedirs(CAPS, exist_ok=True); os.makedirs(OUT, exist_ok=True)
    r = checks()
    json.dump(r, open(OUT / "v0.json", "w"), indent=1)
    print(json.dumps(r, indent=1))
    arriba().save(CAPS / "V0_arriba.png")
    siluetas().save(CAPS / "V0_siluetas_360.png")
