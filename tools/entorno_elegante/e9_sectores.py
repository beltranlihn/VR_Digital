# -*- coding: utf-8 -*-
"""e9_sectores.py - E9: la malla del terreno E5f partida en 8 SECTORES por azimut, con densidad por azimut.

Beltran: "los vertices puedes bajar en todo lo que no veo directamente, ya que siempre estoy mirando al frente".
  - Columnas (azimut): se ELIGE un subconjunto de las 640 columnas de la malla E5f, IGUAL para todas las filas:
    la malla sigue siendo una grilla (filas x columnas elegidas) -> sin T-junctions ni grietas.
    paso 1 (todas) hasta |az| 65 grados (el frente queda IDENTICO), paso 2 hasta 115, paso 3 hasta 130, paso 4 atras.
  - Filas: todas (las crestas y su silueta dependen de ellas).
  - 8 sectores de 45 grados centrados en el frente (0, +-45, +-90, +-135, 180): cada uno un componente -> el frustum
    culling de Unreal no manda a la GPU los de atras. La columna del borde se repite en los dos sectores vecinos
    (misma posicion, mismos datos): no hay grieta.
  - UV6 (texel de las texturas de poses) se conserva por vertice ORIGINAL: las texturas de poses no cambian.
  - Bounds: por sector, la envolvente de lo que hace el VS (poses B y C, relieve con k en [0, 2,6], viaje) -> la
    extension de bounds que hay que ponerle a cada malla (cm, ejes de Unreal: Y = -Y del modelo).
  - CENTRO (la planicie del asiento, filas con R < 11 m) va en su propio componente, todo el circulo: si las filas de
    adentro quedaran en los sectores, la caja de cada sector tocaria la camara y ninguno se descartaria.
  python e9_sectores.py  -> out/e9/sector_<k>.npz (para gen_eleg_sectores.py en Blender) + out/e9/sectores.json
"""
import json
from pathlib import Path

import numpy as np

AQUI = Path(__file__).resolve().parent
E5 = AQUI / "out" / "e5"
OUT = AQUI / "out" / "e9"
OUT.mkdir(parents=True, exist_ok=True)
TW = 512
NSEC = 8
FRONT, SIDE, MID3 = 65.0, 115.0, 130.0


def paso(azdeg):
    a = abs(azdeg)
    return 1 if a <= FRONT else 2 if a <= SIDE else 3 if a <= MID3 else 4


def columnas(az):
    """Subconjunto de columnas: desde la mas cercana a 0 hacia + y hacia -, con el paso de su azimut."""
    S = len(az)
    j0 = int(np.argmin(np.abs(az)))
    sel = {j0}
    for sgn in (1, -1):
        j = j0
        while True:
            st = paso(np.degrees(az[j]))
            nj = j + sgn * st
            # no cruzar la costura de atras dos veces: cada lado llega hasta 180
            if sgn > 0 and nj >= S:
                break
            if sgn < 0 and nj < 0:
                break
            sel.add(nj)
            j = nj
    cols = sorted(sel)
    return np.array(cols)


def main():
    d = np.load(E5 / "eleg_E5A.npz")
    uv6 = np.load(E5 / "uv6.npz")
    pose = np.load(E5 / "T_ElegPosesPos.npy")          # (256, 1024, 4): B | C = (dr cm, dz cm, nx, ny)
    az = d["az"]
    NRg, S = d["R"].shape
    cols = columnas(az)
    nc = len(cols)
    azc = np.degrees(az[cols])
    # canales por vertice (como gen_eleg_mesh.py)
    ch = {"UV0": (d["Str"], d["StrMask"]), "UV1": (d["Dz"], d["Ph"]), "UV2": (d["Mv"], d["Tone"]),
          "UV3": (d["Sun"], d["Occ"]), "UV4": (d["Tuck"], d["Line"]), "UV5": (d["N"][..., 0], -d["N"][..., 1])}
    cen = {"UV0": (-0.5, 0.0), "UV1": (0.0, 0.0), "UV2": (0.0, float(d["Tone"][0].mean())),
           "UV3": (float(d["Sun"][0].mean()), float(d["Occ"][0].mean())), "UV4": (1.0, 0.5), "UV5": (0.0, 0.0)}
    U6u, U6v = uv6["u"], uv6["v"]
    # sector de cada tira (columna i -> i+1 en la lista circular)
    edges = np.radians(np.arange(-NSEC // 2, NSEC // 2 + 1) * (360.0 / NSEC) - 180.0 / NSEC)   # -202.5..157.5
    def sector_of(adeg):
        a = (adeg + 180.0 / NSEC) % 360.0          # 0 en -22.5
        return int(a // (360.0 / NSEC))           # 0 = frente (-22.5..22.5), 1 = +45, ... (sentido de az creciente)
    info = []
    tot_v = 0
    RC = 11.0
    rc = int(np.max(np.where(d["R"][:, 0] < RC)[0])) + 1        # fila borde (compartida por centro y sectores)
    for k in list(range(NSEC)) + ["c"]:
        if k == "c":
            strips = list(range(nc)); r0, r1 = 0, rc
        else:
            strips = [i for i in range(nc) if sector_of(azc[i]) == k]; r0, r1 = rc, NRg - 1
        rows = np.arange(r0, r1 + 1); NR = len(rows)
        if not strips:
            continue
        # columnas que usa este sector (cada tira i usa cols[i] y cols[i+1], circular)
        cl = []
        for i in strips:
            for c in (i, (i + 1) % nc):
                if c not in cl:
                    cl.append(c)
        # orden por posicion en la lista circular, empezando en la primera tira
        loc = {c: n for n, c in enumerate(cl)}
        ncl = len(cl)
        jcol = cols[cl]                            # columnas originales
        # vertices: centro + NRg x ncl
        nv = 1 + NR * ncl                          # el vertice 0 (centro) solo lo usa el componente del centro
        sub = np.ix_(rows, jcol)
        pos = np.zeros((nv, 3)); nrm = np.zeros((nv, 3)); nrm[0] = (0, 0, 1)
        pos[1:, 0] = d["X"][sub].reshape(-1); pos[1:, 1] = d["Y"][sub].reshape(-1); pos[1:, 2] = d["H"][sub].reshape(-1)
        nrm[1:] = d["N"][sub].reshape(-1, 3)
        uvs = {}
        for nm, (a, b) in ch.items():
            uvs[nm] = (np.concatenate([[cen[nm][0]], a[sub].reshape(-1)]), np.concatenate([[cen[nm][1]], b[sub].reshape(-1)]))
        orig = np.concatenate([[0], (1 + rows[:, None] * S + jcol[None, :]).reshape(-1)])
        uvs["UV6"] = (U6u[orig], U6v[orig])
        # caras: abanico + dos triangulos por celda (misma diagonal que gen_eleg_mesh: (a,b,c) (a,c,d))
        tris = []
        for i in strips:
            p, q = loc[i], loc[(i + 1) % nc]
            if k == "c":
                tris.append((0, 1 + p, 1 + q))
            for r in range(NR - 1):
                a = 1 + r * ncl + p; b = 1 + (r + 1) * ncl + p; c = 1 + (r + 1) * ncl + q; dd = 1 + r * ncl + q
                tris.append((a, b, c)); tris.append((a, c, dd))
        tris = np.array(tris, dtype=np.int64)
        # ---- envolvente de lo que hace el VS (cm, ejes de Unreal) ----
        if k != "c":                               # sin el centro (no lo usa ninguna cara)
            pos[0] = pos[1]; nrm[0] = nrm[1]
            for nm in uvs:
                uvs[nm][0][0] = uvs[nm][0][1]; uvs[nm][1][0] = uvs[nm][1][1]
            orig[0] = orig[1]
        P = pos * 100.0; P[:, 1] *= -1.0
        rr = np.maximum(np.hypot(P[:, 0], P[:, 1]), 1.0); cz, sz = P[:, 0] / rr, P[:, 1] / rr
        ys, xs = orig // TW, orig % TW
        drB, dzB = pose[ys, xs, 0], pose[ys, xs, 1]
        drC, dzC = pose[ys, xs + TW, 0], pose[ys, xs + TW, 1]
        Dz = uvs["UV1"][0]
        drlo = np.minimum(0, np.minimum(drB, drC)); drhi = np.maximum(0, np.maximum(drB, drC))
        dzlo = np.minimum(0, np.minimum(dzB, dzC)); dzhi = np.maximum(0, np.maximum(dzB, dzC))
        zb_lo = np.minimum(-Dz, 1.6 * Dz); zb_hi = np.maximum(-Dz, 1.6 * Dz)
        zt = 0.25 * np.abs(Dz)
        X = np.concatenate([P[:, 0] + cz * drlo, P[:, 0] + cz * drhi]); Y = np.concatenate([P[:, 1] + sz * drlo, P[:, 1] + sz * drhi])
        Zlo = P[:, 2] + dzlo + zb_lo - zt; Zhi = P[:, 2] + dzhi + zb_hi + zt
        env_min = np.array([X.min(), Y.min(), Zlo.min()]); env_max = np.array([X.max(), Y.max(), Zhi.max()])
        m_min, m_max = P.min(0), P.max(0)
        marg = np.array([200.0, 200.0, 500.0])
        ext_pos = np.maximum(env_max - m_max + marg, 0.0); ext_neg = np.maximum(m_min - env_min + marg, 0.0)
        np.savez_compressed(OUT / ("sector_%s.npz" % k), pos=pos, nrm=nrm, tris=tris, **{nm + "_u": uvs[nm][0] for nm in uvs},
                            **{nm + "_v": uvs[nm][1] for nm in uvs})
        info.append(dict(k=k, az_center=(0.0 if k == "c" else (k * 45.0 if k <= NSEC // 2 else (k - NSEC) * 45.0)), cols=ncl, strips=len(strips), verts=int(nv),
                         tris=int(len(tris)), mesh_min=m_min.round(1).tolist(), mesh_max=m_max.round(1).tolist(),
                         env_min=env_min.round(1).tolist(), env_max=env_max.round(1).tolist(),
                         ext_pos=ext_pos.round(1).tolist(), ext_neg=ext_neg.round(1).tolist()))
        tot_v += nv
    res = dict(columnas=int(nc), de=int(S), filas=int(NRg), verts_total=int(tot_v), verts_e5f=int(1 + NRg * S),
               paso=dict(frente=FRONT, costado=SIDE, medio=MID3), sectores=info)
    (OUT / "sectores.json").write_text(json.dumps(res, indent=1), encoding="utf-8")
    print("columnas %d de %d · vertices %d (E5f %d, %.0f %%)" % (nc, S, tot_v, 1 + NRg * S, 100.0 * tot_v / (1 + NRg * S)))
    for s in info:
        print("sector %s (az %+5.0f) cols %3d verts %6d tris %6d  ext+ %s ext- %s" % (s["k"], s["az_center"], s["cols"], s["verts"], s["tris"], s["ext_pos"], s["ext_neg"]))


if __name__ == "__main__":
    main()
