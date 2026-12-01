# -*- coding: utf-8 -*-
"""lomas_model.py - H0 del Entorno Lomas (2026-11-21): el modelo numpy de las lomas, sin Unreal.

  python lomas_model.py            -> docs/entorno-lomas/caps/H0_*.png + Saved/ClaudeScripts/EntornoLomas/out/h0.json

Que hace (y que verifica):
  1. La funcion de altura FLoma.Pos (la MISMA que hlsl/loma_struct.hlsl + loma_vs_head.hlsl, traducida linea por linea).
  2. Borde en z = 0 exacto para todo t (|q| = 1) en todas las lomas.
  3. Velocidad angular de las siluetas desde el asiento (meta: pico <= 0,6 grados/s) y que la isla no se mueva.
  4. Vista de arriba de la composicion, panorama de siluetas de 360 grados y un render de previsualizacion desde el asiento
     (sombreado de la familia con los colores de la paleta, niebla, espejo y cielo de M_LomaSky_SC, sin texturas).
  5. Hoja de muestras de las 4 paletas.
"""
import json
import math
import os
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

AQUI = Path(os.path.dirname(os.path.abspath(__file__)))
RAIZ = AQUI.parent.parent
CAPS = RAIZ / "docs" / "entorno-lomas" / "caps"
OUT = RAIZ / "VR_Test" / "Saved" / "ClaudeScripts" / "EntornoLomas" / "out"
LOMAS = json.load(open(AQUI / "lomas.json", encoding="utf-8"))["lomas"]
PAL = json.load(open(RAIZ / "docs" / "entorno-lomas" / "paletas.json", encoding="utf-8"))
EYE = np.array([0.0, 0.0, 300.0])  # cm
TAU = 6.2831853


def frac(x):
    return x - np.floor(x)


def loma_frame(L):
    y = math.radians(L["yaw"])
    su, sv = L["s"][0] * 100.0, L["s"][1] * 100.0
    C = np.array([L["c"][0] * 100.0, L["c"][1] * 100.0, 0.0])
    AxU = np.array([math.cos(y), math.sin(y), 0.0]) * su
    AxV = np.array([-math.sin(y), math.cos(y), 0.0]) * sv
    return C, AxU, AxV


def pos(q, L, t, mirror=1.0, morph=True):
    """q: (...,2). Devuelve P (...,3) en mundo (cm) y p. Traduccion de loma_vs_head + FLoma.Pos."""
    C, AxU, AxV = loma_frame(L)
    Hcm = L["H"] * 100.0 * mirror
    UndT, Seed = L["UndT"], L["Seed"]
    k = (1.0 if morph else 0.0) * UndT[3]
    phA = frac(t / max(UndT[0], 1.0) + Seed)
    phB = math.cos(TAU * frac(t / max(UndT[1], 1.0) + Seed * 1.7))
    A0 = L["Apex0"]
    Apex = np.array([A0[0] + k * A0[2] * math.sin(TAU * frac(t / 37.0 + Seed)),
                     A0[1] + k * A0[3] * math.sin(TAU * frac(t / 53.0 + Seed * 2.3))])
    rr = TAU * frac(t / max(UndT[2], 1.0) + Seed * 0.7)
    Rim = np.array(L["Rim"], dtype=float) + k * 0.05 * np.array([math.sin(rr), math.cos(rr), 0.0, 0.0])
    UA = np.array(L["UndA"], dtype=float); UA[3] *= k
    UB = np.array(L["UndB"], dtype=float); UB[3] *= k
    Sh = L["Shape"]
    qx, qy = q[..., 0], q[..., 1]
    b = 1.0 - (qx * qx + qy * qy)
    qax, qay = qx - Apex[0] * b, qy - Apex[1] * b
    e = 1.0 - (qax * qax + qay * qay)
    p = e * ((1.0 - Sh[0]) + Sh[0] * np.maximum(e, 0.0))
    s = qay - Sh[1] * np.sin(3.14159265 * qax)
    tent = np.clip(1.0 - Sh[2] * np.sqrt(s * s + 0.02), 0.0, 1.0)
    p = p * ((1.0 - Sh[3]) + Sh[3] * tent)
    wA = np.sin(TAU * frac(qx * UA[0] + qy * UA[1] - phA))
    wB = np.sin(TAU * frac(qx * UB[0] + qy * UB[1])) * phB
    p = p * (1.0 + UA[3] * wA + UB[3] * wB)
    h2 = Rim[0] * (qx * qx - qy * qy) + Rim[1] * (2.0 * qx * qy)
    h3 = Rim[2] * (qx ** 3 - 3.0 * qx * qy * qy) + Rim[3] * (3.0 * qx * qx * qy - qy ** 3)
    f = 1.0 + h2 + h3
    P = C + AxU * (qx * f)[..., None] + AxV * (qy * f)[..., None]
    P[..., 2] += Hcm * p
    return P, p


def disc(M):
    a = np.linspace(-1, 1, M)
    A, B = np.meshgrid(a, a, indexing="ij")
    r = np.where(np.abs(A) > np.abs(B), A, B)
    with np.errstate(divide="ignore", invalid="ignore"):
        phi = np.where(np.abs(A) > np.abs(B), (math.pi / 4) * (B / np.where(A == 0, 1, A)),
                       math.pi / 2 - (math.pi / 4) * (A / np.where(B == 0, 1, B)))
    phi = np.where((A == 0) & (B == 0), 0.0, phi)
    return np.stack([r * np.cos(phi), r * np.sin(phi)], -1)


def normal(q, L, t, mirror=1.0):
    P, p = pos(q, L, t, mirror)
    P1, _ = pos(q + np.array([0.01, 0.0]), L, t, mirror)
    P2, _ = pos(q + np.array([0.0, 0.01]), L, t, mirror)
    n = np.cross(P1 - P, P2 - P)
    n /= np.linalg.norm(n, axis=-1, keepdims=True) + 1e-12
    return P, p, n * mirror


def pal_cols(i):
    k = list(PAL["paletas"].keys())[i]
    d = PAL["paletas"][k]
    c = {n: np.array(v["lin"]) for n, v in d["colores"].items()}
    return k, c, d["escalares"]


DEF = dict(MidEl=0.30, GlowH=0.35, FogStart=8000.0, FogMax=0.8, HFogFall=9000.0, Wrap=0.45, ReflKeep=0.85, ShallowW=0.8,
           ShallowAmt=0.6)


def sun_dir(sc):
    az, el = math.radians(sc["SunAz"]), math.radians(sc["SunEl"])
    return np.array([math.cos(el) * math.cos(az), math.cos(el) * math.sin(az), math.sin(el)])


def sky_col(d, c, sc, sun):
    z = np.clip(d[..., 2], 0, 1)
    t1 = np.clip(z / DEF["MidEl"], 0, 1)
    t2 = np.clip((z - DEF["MidEl"]) / (1 - DEF["MidEl"]), 0, 1)
    s1 = t1 * t1 * (3 - 2 * t1)
    col = c["SkyHorizon"] + (c["SkyMid"] - c["SkyHorizon"]) * s1[..., None]
    col = col + (c["SkyZenith"] - col) * np.sqrt(t2)[..., None]
    hz = d[..., :2] / (np.linalg.norm(d[..., :2], axis=-1, keepdims=True) + 1e-8)
    sh = sun[:2] / np.linalg.norm(sun[:2])
    g = np.clip(hz @ sh, 0, 1) ** 4
    ge = np.clip(1 - z / DEF["GlowH"], 0, 1)
    col = col + (c["SunGlow"] - col) * np.clip(sc["GlowAmt"] * g * ge * ge, 0, 1)[..., None]
    haze = DEF["FogMax"] * (1 - np.clip(z / 0.06, 0, 1) ** 2 * (3 - 2 * np.clip(z / 0.06, 0, 1)))
    return col + (c["FogCol"] - col) * haze[..., None]


def shade(fam, n, V, c, sun, mirror, p):
    Ls = sun * np.array([1, 1, mirror])
    ndl = np.clip((n @ Ls + DEF["Wrap"]) / (1 + DEF["Wrap"]), 0, 1)[..., None]
    ndv = np.clip(np.sum(n * V, -1), 0, 1)[..., None]
    hb = (0.86 + 0.17 * np.clip(p * 3, 0, 1))[..., None]
    r4 = (1 - ndv) ** 4
    if fam == 0:
        col = (c["SatinShadow"] + (c["SatinBase"] - c["SatinShadow"]) * ndl) * hb
        col = col + (c["SatinHi"] - col) * np.clip(0.45 * r4 * ndl * 2, 0, 1)
    elif fam in (1, 2):
        k = "A" if fam == 1 else "B"
        alb = 0.5 * (c["Grass%sRoot" % k] + c["Grass%sTip" % k])
        col = alb * (np.array([0.62, 0.66, 0.76]) + (1 - np.array([0.62, 0.66, 0.76])) * ndl) * hb
        col = col + (c["Grass%sRim" % k] - col) * np.clip(0.9 * r4 * 0.7, 0, 1)
    elif fam == 3:
        col = (c["VeinBase"] * 0.7 + c["VeinLine"] * 0.3) * (0.55 + 0.45 * ndl) * hb
        col = col + (c["SkyMid"] - col) * np.clip(0.25 * r4 * ndl, 0, 1)
    else:
        col = (c["SandShadow"] + (c["SandLit"] - c["SandShadow"]) * ndl) * hb
    return col


def to_srgb(x):
    x = np.clip(x, 0, 1)
    return np.where(x <= 0.0031308, 12.92 * x, 1.055 * np.power(x, 1 / 2.4) - 0.055)


def render(pi, t=0.0, az0=-75.0, az1=75.0, el0=-30.0, el1=24.0, ppd=7.0, yaw_c=0.0):
    name, c, sc = pal_cols(pi)
    sun = sun_dir(sc)
    W, Hh = int((az1 - az0) * ppd), int((el1 - el0) * ppd)
    az = np.radians(np.linspace(az0, az1, W) + yaw_c)
    el = np.radians(np.linspace(el1, el0, Hh))
    AZ, EL = np.meshgrid(az, el)
    d = np.stack([np.cos(EL) * np.cos(AZ), np.cos(EL) * np.sin(AZ), np.sin(EL)], -1)
    up = d[..., 2] >= 0
    dr = d.copy(); dr[..., 2] = np.abs(dr[..., 2])
    sky = sky_col(dr, c, sc, sun)
    tW = EYE[2] / np.maximum(np.abs(d[..., 2]), 1e-4)
    f1 = 1 - np.clip(-d[..., 2], 0, 1)
    refl = sc["MinRefl"] + (1 - sc["MinRefl"]) * f1 ** 5
    w = c["WaterBody"] + (sky - c["WaterBody"]) * refl[..., None]
    fw = DEF["FogMax"] * (1 - np.exp(-np.maximum(tW - DEF["FogStart"], 0) / sc["FogDist"]))
    w = w + (c["FogCol"] - w) * fw[..., None]
    img = np.where(up[..., None], sky, w)
    zbuf = np.full((Hh, W), np.inf)
    for L in LOMAS:
        M = 420 if L["name"] == "Isla" else 260
        q = disc(M)
        for mirror in (1.0, -1.0):
            P, p, n = normal(q, L, t, mirror)
            D = P - EYE
            dist = np.linalg.norm(D, axis=-1)
            V = -D / dist[..., None]
            a = np.degrees(np.arctan2(D[..., 1], D[..., 0])) - yaw_c
            a = (a + 180) % 360 - 180
            e = np.degrees(np.arcsin(D[..., 2] / dist))
            x = ((a - az0) * ppd).astype(int)
            y = ((el1 - e) * ppd).astype(int)
            ok = (x >= 0) & (x < W) & (y >= 0) & (y < Hh) & (np.sum(n * V, -1) > -0.05)
            col = shade(L["fam"], n, V, c, sun, mirror, p)
            fog = DEF["FogMax"] * (1 - np.exp(-np.maximum(dist - DEF["FogStart"], 0) / sc["FogDist"])) * np.exp(-np.abs(P[..., 2]) / DEF["HFogFall"])
            col = col + (c["FogCol"] - col) * fog[..., None]
            if mirror < 0:
                f1m = 1 - np.clip(V[..., 2], 0, 1)
                rf = sc["MinRefl"] + (1 - sc["MinRefl"]) * f1m ** 5
                col = c["WaterBody"] + (col - c["WaterBody"]) * (rf * DEF["ReflKeep"])[..., None]
            xs, ys, ds, cs = x[ok], y[ok], dist[ok], col[ok]
            o = np.argsort(-ds)
            xs, ys, ds, cs = xs[o], ys[o], ds[o], cs[o]
            for dx in (0, 1):
                for dy in (0, 1):
                    xx, yy = np.clip(xs + dx, 0, W - 1), np.clip(ys + dy, 0, Hh - 1)
                    closer = ds < zbuf[yy, xx]
                    zbuf[yy[closer], xx[closer]] = ds[closer]
                    img[yy[closer], xx[closer]] = cs[closer]
    return Image.fromarray((to_srgb(img) * 255 + 0.5).astype(np.uint8)), name


def top_view():
    S, R = 900, 70000.0
    img = Image.new("RGB", (S, S), (190, 200, 210))
    dr = ImageDraw.Draw(img)
    cols = {0: (60, 75, 95), 1: (200, 170, 140), 2: (110, 130, 155), 3: (45, 50, 52), 4: (205, 198, 190)}
    for L in LOMAS:
        q = disc(80)
        P, p = pos(q, L, 0.0)
        for i in range(0, 80, 1):
            ring = P[i]
            pts = [((pp[1] + R) / (2 * R) * S, (R - pp[0]) / (2 * R) * S) for pp in ring]
        rim = np.concatenate([P[0, :], P[:, -1], P[-1, ::-1], P[::-1, 0]])
        dr.polygon([((pp[1] + R) / (2 * R) * S, (R - pp[0]) / (2 * R) * S) for pp in rim], fill=cols[L["fam"]], outline=(0, 0, 0))
        cx, cy = L["c"][1] * 100, L["c"][0] * 100
        dr.text(((cx + R) / (2 * R) * S - 20, (R - cy) / (2 * R) * S), L["name"], fill=(255, 0, 0))
    e = S / 2
    dr.ellipse([e - 4, e - 4, e + 4, e + 4], fill=(255, 0, 0))
    dr.line([e, e, e, e - 60], fill=(255, 0, 0), width=2)
    dr.text((10, 10), "Vista de arriba (X adelante = arriba, Y derecha = derecha), +-700 m", fill=(0, 0, 0))
    return img


def silhouettes():
    W, Hh, ppd = 1440, 160, 4.0
    img = Image.new("RGB", (W, Hh), (230, 235, 245))
    dr = ImageDraw.Draw(img)
    el_max = np.full(W, -90.0)
    colmap = {}
    for L in LOMAS:
        if L["name"] == "Isla":
            continue
        P, p = pos(disc(200), L, 0.0)
        D = P - EYE
        a = np.degrees(np.arctan2(D[..., 1], D[..., 0]))
        e = np.degrees(np.arctan2(D[..., 2], np.hypot(D[..., 0], D[..., 1])))
        x = ((a + 180) * ppd).astype(int) % W
        for xi, ei in zip(x.ravel(), e.ravel()):
            if ei > el_max[xi]:
                el_max[xi] = ei
                colmap[xi] = L["fam"]
    base = Hh - 30
    cols = {0: (60, 75, 95), 1: (200, 170, 140), 2: (110, 130, 155), 3: (45, 50, 52), 4: (205, 198, 190)}
    for xi in range(W):
        if el_max[xi] > -1:
            dr.line([xi, base, xi, base - el_max[xi] * 8], fill=cols[colmap[xi]])
    dr.line([0, base, W, base], fill=(90, 110, 140))
    for a in range(-180, 181, 30):
        x = (a + 180) * ppd
        dr.line([x, base, x, base + 6], fill=(0, 0, 0))
        dr.text((x + 2, base + 8), "%d" % a, fill=(0, 0, 0))
    dr.text((5, 5), "Siluetas desde el asiento, 360 grados (0 = adelante, + = derecha). Elevacion x8.", fill=(0, 0, 0))
    return img


def checks():
    res = {}
    th = np.linspace(0, TAU, 720, endpoint=False)
    rim = np.stack([np.cos(th), np.sin(th)], -1)
    worst = 0.0
    for L in LOMAS:
        for t in np.linspace(0, 300, 41):
            for m in (1.0, -1.0):
                P, p = pos(rim, L, float(t), m)
                worst = max(worst, float(np.max(np.abs(P[..., 2]))))
    res["borde_z_max_cm"] = worst
    # velocidad angular de la silueta y de los rasgos (pico, grados/s) por loma
    q = disc(120)
    vel = {}
    for L in LOMAS:
        best, lat = 0.0, 0.0
        for t in np.linspace(0, 120, 61):
            P0, _ = pos(q, L, float(t))
            P1, _ = pos(q, L, float(t) + 0.25)
            D0, D1 = P0 - EYE, P1 - EYE
            e0 = np.degrees(np.arctan2(D0[..., 2], np.hypot(D0[..., 0], D0[..., 1])))
            e1 = np.degrees(np.arctan2(D1[..., 2], np.hypot(D1[..., 0], D1[..., 1])))
            best = max(best, float(np.max(np.abs(e1 - e0)) / 0.25))
            a0 = np.degrees(np.arctan2(D0[..., 1], D0[..., 0]))
            a1 = np.degrees(np.arctan2(D1[..., 1], D1[..., 0]))
            lat = max(lat, float(np.max(np.abs((a1 - a0 + 180) % 360 - 180)) / 0.25))
        dist = math.hypot(L["c"][0], L["c"][1])
        P, _ = pos(np.zeros((1, 2)), L, 0.0)
        vel[L["name"]] = {"vert_gps": round(best, 3), "lat_gps": round(lat, 3), "dist_m": round(dist, 1),
                          "elev_cima_g": round(math.degrees(math.atan2(L["H"] - 3.0, dist)), 1)}
    res["velocidad"] = vel
    res["pico_vertical_gps"] = max(v["vert_gps"] for k, v in vel.items())
    res["isla_se_mueve"] = vel["Isla"]["vert_gps"] > 1e-6
    nv = {0: 97, 1: 65, 2: 49, 3: 33, 4: 25, 5: 17}
    res["vertices"] = sum(nv[L["lod"]] ** 2 + nv[min(L["lod"] + 2, 5)] ** 2 for L in LOMAS)
    return res


def palette_sheet():
    slots = PAL["slots"]
    cw, ch = 120, 26
    img = Image.new("RGB", (190 + 4 * cw, 40 + len(slots) * ch), (255, 255, 255))
    dr = ImageDraw.Draw(img)
    for j in range(4):
        k, c, sc = pal_cols(j)
        dr.text((190 + j * cw + 4, 10), k, fill=(0, 0, 0))
        for i, s in enumerate(slots):
            rgb = tuple(int(v) for v in (to_srgb(c[s]) * 255 + 0.5))
            dr.rectangle([190 + j * cw, 30 + i * ch, 190 + (j + 1) * cw - 4, 30 + (i + 1) * ch - 3], fill=rgb)
    for i, s in enumerate(slots):
        dr.text((6, 36 + i * ch), s, fill=(0, 0, 0))
    return img


if __name__ == "__main__":
    os.makedirs(CAPS, exist_ok=True)
    os.makedirs(OUT, exist_ok=True)
    r = checks()
    json.dump(r, open(OUT / "h0.json", "w", encoding="utf-8"), indent=1)
    print(json.dumps({k: v for k, v in r.items() if k != "velocidad"}, indent=1))
    for k, v in r["velocidad"].items():
        print("  %-18s %s" % (k, v))
    top_view().save(CAPS / "H0_composicion_arriba.png")
    silhouettes().save(CAPS / "H0_siluetas_360.png")
    palette_sheet().save(CAPS / "H0_paletas.png")
    tiles = []
    for i in range(4):
        im, nm = render(i)
        d = ImageDraw.Draw(im)
        d.text((8, 8), "H0 modelo (sin texturas) " + nm, fill=(0, 0, 0))
        tiles.append(im)
    W, Hh = tiles[0].size
    sheet = Image.new("RGB", (W, Hh * 4))
    for i, im in enumerate(tiles):
        sheet.paste(im, (0, i * Hh))
    sheet.save(CAPS / "H0_previsualizacion_4_paletas.png")
    back, _ = render(0, yaw_c=180.0)
    back.save(CAPS / "H0_previsualizacion_atras_P1.png")
    print("ok", CAPS)
