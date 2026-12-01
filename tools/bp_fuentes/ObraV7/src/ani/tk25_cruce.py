# -*- coding: utf-8 -*-
"""tk25_cruce.py (ANI, TK-25) - fuera del editor. Junta out/ani/tk25_m_*.json (muestras de PIE) con tk25_poses.json y
calcula, desde el ojo del asiento, la separacion angular Alma-blob contra la suma de sus radios angulares.
Superpone = separacion < rAlma + rBlob. Escribe out/ani/tk25_cruce.csv y un resumen.

Radios: Alma = 50 cm (malla) x escala de mundo de su Body (RelativeScale3D, la pone LabPlace) ; blob = radio de su caja
(tk25_poses.json, bounds) x (escala actual / escala final). Ojo = PlayerStart + (0, 0, OJO_CM).
"""
import glob
import json
import math
import os

OUT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "out", "ani"))
OJO_CM = 120.0


def v(d):
    return (d["x"], d["y"], d["z"]) if isinstance(d, dict) else tuple(d)


def ang(a, b):
    na, nb = math.sqrt(sum(x * x for x in a)), math.sqrt(sum(x * x for x in b))
    c = sum(x * y for x, y in zip(a, b)) / max(na * nb, 1e-9)
    return math.degrees(math.acos(max(-1.0, min(1.0, c))))


def main():
    po = json.load(open(os.path.join(OUT, "tk25_poses.json"), encoding="utf-8"))
    ac = po["actores"]
    ps = v(ac["PlayerStart"]["xf"]["location"]) if "PlayerStart" in ac else (0.0, 0.0, 0.0)
    ojo = (ps[0], ps[1], ps[2] + OJO_CM)
    bl = ac["Entering_Blob"]
    bc = v(bl["xf"]["location"])
    bnd = bl["bounds"] or {}
    ext = v(bnd.get("extent", bnd.get("boxExtent", {"x": 110, "y": 110, "z": 110})))
    # radio del blob armado: SizeCM/2 si se pudo leer (el CS escribe la escala del actor, en el editor puede estar en 0,001);
    # la escala final es la mayor que se vio en las muestras (el blob crece de 0,001 a su tamano en 4 s)
    try:
        r_final = float(json.loads(po["blob_props"])["SizeCM"]) / 2.0
    except Exception:
        r_final = max(ext)
    muestras = [json.load(open(f, encoding="utf-8")) for f in sorted(glob.glob(os.path.join(OUT, "tk25_m_*.json")))]
    s_final = max([v(m["blob_xf"]["scale"])[0] for m in muestras if "blob_xf" in m and "scale" in m["blob_xf"]] or [1.0])
    filas = ["n,t,sep_deg,r_alma_deg,r_blob_deg,superpone,alma_presencia,blob_escala,alma_escala_body"]
    sup = []
    for f in sorted(glob.glob(os.path.join(OUT, "tk25_m_*.json"))):
        m = json.load(open(f, encoding="utf-8"))
        if "fatal" in m:
            continue
        pl = v(ac["AlmaV7_Piel"]["xf"]["location"])   # la piel no se mueve (sin LabAnchor): mundo = actor + relativa del Body
        pa = tuple(a + b for a, b in zip(pl, v(m["piel_body"]["RelativeLocation"])))
        sa = v(m["piel_body"]["RelativeScale3D"])[0]
        da = tuple(p - o for p, o in zip(pa, ojo))
        db = tuple(p - o for p, o in zip(bc, ojo))
        sb = v(m["blob_xf"]["scale"])[0]
        ra = math.degrees(math.asin(min(1.0, 50.0 * sa / max(1.0, math.sqrt(sum(x * x for x in da))))))
        rb = math.degrees(math.asin(min(1.0, r_final * sb / max(s_final, 1e-6) / max(1.0, math.sqrt(sum(x * x for x in db))))))
        s = ang(da, db)
        pres = m["piel"].get("Presence", 0)
        hit = s < ra + rb and pres > 0.05 and sb > 0.002
        sup.append(hit)
        filas.append("%d,%s,%.1f,%.1f,%.1f,%s,%.2f,%.3f,%.3f" % (m["n"], m.get("t", "")[12:23], s, ra, rb, hit, pres, sb, sa))
    open(os.path.join(OUT, "tk25_cruce.csv"), "w", encoding="utf-8").write("\n".join(filas) + "\n")
    print("\n".join(filas))
    print("muestras con superposicion:", sum(sup), "de", len(sup))


if __name__ == "__main__":
    main()
