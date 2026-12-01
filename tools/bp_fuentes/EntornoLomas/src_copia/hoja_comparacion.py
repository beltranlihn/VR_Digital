# -*- coding: utf-8 -*-
"""hoja_comparacion.py - Entorno Lomas: hojas de comparacion contra las referencias de SixNFive (2026-11-21).

  python hoja_comparacion.py -> docs/entorno-lomas/caps/H4_comparacion.png  (por paleta: referencia a la izquierda, recorte central
                                de la captura desde el asiento a la derecha (campo ~40 grados), y debajo los colores medidos de las
                                mismas zonas: cielo alto, horizonte, agua)
                                docs/entorno-lomas/caps/H3.png              (por familia: recorte del ELEMENTO x2 junto al de la referencia)
Las capturas salen de Saved/ClaudeScripts/EntornoLomas/cap/H4_P<p>_0.png y H3_P1_<k>.png (ver el tracker).
"""
import os
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

AQUI = Path(os.path.dirname(os.path.abspath(__file__)))
RAIZ = AQUI.parent.parent
REF = RAIZ / "docs" / "entorno-lomas" / "ref"
CAP = RAIZ / "VR_Test" / "Saved" / "ClaudeScripts" / "EntornoLomas" / "cap"
OUT = RAIZ / "docs" / "entorno-lomas" / "caps"
PN = ["P1 Laguna pizarra (ref. 2)", "P2 Amanecer durazno (ref. 3)", "P3 Carbon y oro (ref. 4)", "P4 Hielo azul (ref. 5)"]
W = 760


def med(im, box):
    a = np.asarray(im.convert("RGB"))
    h, w, _ = a.shape
    x0, y0, x1, y1 = [int(v) for v in (box[0] * w, box[1] * h, box[2] * w, box[3] * h)]
    return tuple(int(v) for v in np.median(a[y0:y1, x0:x1].reshape(-1, 3), axis=0))


def sw(d, x, y, c, lab):
    d.rectangle([x, y, x + 60, y + 28], fill=c)
    d.text((x + 66, y + 2), "%s #%02X%02X%02X" % (lab, *c), fill=(0, 0, 0))


def comparacion():
    rows = []
    # zonas (fracciones x0,y0,x1,y1): referencia y recorte de la captura
    zref = {"cielo alto": (0.4, 0.03, 0.6, 0.12), "horizonte": (0.40, 0.50, 0.60, 0.54), "agua": (0.4, 0.86, 0.6, 0.95)}
    zcap = {"cielo alto": (0.4, 0.03, 0.6, 0.12), "horizonte": (0.40, 0.44, 0.60, 0.47), "agua": (0.4, 0.62, 0.6, 0.70)}
    for i in range(4):
        r = Image.open(REF / ("sixnfive_%d.webp" % (i + 2))).convert("RGB")
        r = r.resize((W, int(W * r.size[1] / r.size[0])))
        c = Image.open(CAP / ("H4_P%d_0.png" % (i + 1))).convert("RGB")
        cw, ch = c.size
        f = 0.48                                            # ~40 grados del campo de 90 de la captura
        box = (int(cw * (0.5 - f / 2)), int(ch * (0.5 - f * 0.34)), int(cw * (0.5 + f / 2)), int(ch * (0.5 + f * 0.34)))
        c = c.crop(box).resize((W, r.size[1]), Image.LANCZOS)
        row = Image.new("RGB", (2 * W + 20, r.size[1] + 120), (255, 255, 255))
        row.paste(r, (0, 0))
        row.paste(c, (W + 20, 0))
        d = ImageDraw.Draw(row)
        d.text((8, 8), "REFERENCIA " + PN[i], fill=(0, 0, 0))
        d.text((W + 28, 8), "UNREAL (recorte ~40 grados desde el asiento)", fill=(0, 0, 0))
        y = r.size[1] + 10
        for j, k in enumerate(zref):
            sw(d, 10, y + j * 34, med(r, zref[k]), k)
            sw(d, W + 30, y + j * 34, med(c, zcap[k]), k)
        rows.append(row)
    s = Image.new("RGB", (rows[0].size[0], sum(x.size[1] for x in rows)), (255, 255, 255))
    y = 0
    for x in rows:
        s.paste(x, (0, y))
        y += x.size[1]
    s.thumbnail((1600, 4000))
    s.save(OUT / "H4_comparacion.png")
    return s.size


def familias():
    # (nombre, referencia, recorte de la ref (fracciones), captura, recorte de la captura)
    F = [("saten", 2, (0.0, 0.40, 0.55, 0.66), "H3_P1_6", (0.0, 0.33, 0.85, 0.62)),
         ("pasto calido", 4, (0.0, 0.76, 0.55, 1.0), "H3_P1_1", (0.05, 0.40, 0.75, 0.62)),
         ("pasto frio", 2, (0.55, 0.52, 1.0, 0.70), "H3_P1_2", (0.0, 0.35, 0.95, 0.55)),
         ("veteado", 4, (0.62, 0.36, 1.0, 0.62), "H3_P1_3", (0.15, 0.32, 0.85, 0.53)),
         ("arena / duna", 5, (0.0, 0.55, 0.6, 0.75), "H3_P1_4", (0.0, 0.40, 0.75, 0.55))]
    rows = []
    for nom, ri, rb, cn, cb in F:
        r = Image.open(REF / ("sixnfive_%d.webp" % ri)).convert("RGB")
        c = Image.open(CAP / (cn + ".png")).convert("RGB")
        def cr(im, b):
            w, h = im.size
            return im.crop((int(b[0] * w), int(b[1] * h), int(b[2] * w), int(b[3] * h)))
        a, b = cr(r, rb), cr(c, cb)
        hh = 300
        a = a.resize((int(a.size[0] * hh / a.size[1]), hh), Image.LANCZOS)
        b = b.resize((int(b.size[0] * hh / b.size[1]), hh), Image.NEAREST)   # x2 sin filtro
        row = Image.new("RGB", (a.size[0] + b.size[0] + 20, hh + 24), (255, 255, 255))
        row.paste(a, (0, 24))
        row.paste(b, (a.size[0] + 20, 24))
        ImageDraw.Draw(row).text((6, 4), "%s: referencia %d (izq.) . Unreal (der., ampliado sin filtro)" % (nom, ri), fill=(0, 0, 0))
        rows.append(row)
    wmax = max(x.size[0] for x in rows)
    s = Image.new("RGB", (wmax, sum(x.size[1] for x in rows)), (255, 255, 255))
    y = 0
    for x in rows:
        s.paste(x, (0, y))
        y += x.size[1]
    s.thumbnail((1600, 4000))
    s.save(OUT / "H3.png")
    return s.size


if __name__ == "__main__":
    print("H4_comparacion", comparacion())
    print("H3", familias())
