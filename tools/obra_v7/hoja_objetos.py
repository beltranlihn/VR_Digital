"""hoja_objetos.py (2026-11-23, QA) - hoja lado a lado (nuestro | video) del armado de un objeto del lab, con dos medidas automáticas.

  python tools/obra_v7/hoja_objetos.py <obj> <x0> <y0> <x1> <y1> <t>=<captura.png> [<t>=<captura.png> ...] [--ref paleta|mando]

  <obj>        paleta | mando (nombre de la hoja)
  x0..y1       el recorte del OBJETO en la captura de la ventana (el mismo para todas: el grip está quieto)
  t=png        cada instante con su captura (caps/win/*.png de grab_ventana.py)
  --ref        prefijo de los cuadros del video en caps/ref (ref_<ref>_t0_3.png ...). Por defecto, <obj>

Medidas (se imprimen y van escritas en la hoja):
  amarillo  fracción de píxeles amarillos saturados en nuestro recorte (R>150, G>110, B<90 y R-B>90). El video no tiene ninguno:
            más de 0,2 % es un anillo o un punto amarillo -> FALLA
  silueta   píxeles del objeto (distintos del fondo, que se estima con el borde del recorte) relativos al último instante,
            en el nuestro y en el video. Sirve para ver que el armado avanza igual; el veredicto final es mirando la hoja
Salida: VR_Test/Saved/ClaudeScripts/ObraV7/caps/hoja_<obj>_lado_a_lado.png + .json
"""
import json, os, sys
from PIL import Image, ImageDraw

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
CAPS = os.path.join(ROOT, "VR_Test", "Saved", "ClaudeScripts", "ObraV7", "caps")
ALTO = 360


def fondo(im):
    w, h = im.size
    px = [im.getpixel((x, 0)) for x in range(w)] + [im.getpixel((x, h - 1)) for x in range(w)] + \
         [im.getpixel((0, y)) for y in range(h)] + [im.getpixel((w - 1, y)) for y in range(h)]
    return tuple(sorted(p[i] for p in px)[len(px) // 2] for i in range(3))


def medir(im):
    im = im.convert("RGB").resize((240, int(240 * im.size[1] / im.size[0])))
    bg = fondo(im)
    n = am = sil = 0
    for p in im.getdata():
        n += 1
        if p[0] > 150 and p[1] > 110 and p[2] < 90 and p[0] - p[2] > 90:
            am += 1
        if sum(abs(p[i] - bg[i]) for i in range(3)) > 45:
            sil += 1
    return am / float(n), sil / float(n), bg


def alto(im, h=ALTO):
    return im.resize((int(im.size[0] * h / im.size[1]), h), Image.LANCZOS)


def main():
    a = sys.argv[1:]
    ref = a[a.index("--ref") + 1] if "--ref" in a else a[0]
    a = [x for i, x in enumerate(a) if x != "--ref" and (i == 0 or a[i - 1] != "--ref")]
    obj, box, pares = a[0], tuple(int(v) for v in a[1:5]), [x.split("=", 1) for x in a[5:]]
    filas, res = [], []
    for t, png in pares:
        nu = Image.open(png).convert("RGB").crop(box)
        rp = os.path.join(CAPS, "ref", "ref_%s_t%s.png" % (ref, t.replace(".", "_")))
        rv = Image.open(rp).convert("RGB")
        am_n, sil_n, _ = medir(nu)
        am_r, sil_r, _ = medir(rv)
        res.append({"t": float(t), "nuestro": png, "video": rp, "amarillo_nuestro": round(am_n, 5), "amarillo_video": round(am_r, 5),
                    "silueta_nuestro": sil_n, "silueta_video": sil_r})
        filas.append((t, alto(nu), alto(rv)))
    ultn, ultr = res[-1]["silueta_nuestro"] or 1e-6, res[-1]["silueta_video"] or 1e-6
    for r in res:
        r["silueta_rel_nuestro"] = round(r["silueta_nuestro"] / ultn, 2)
        r["silueta_rel_video"] = round(r["silueta_video"] / ultr, 2)
        r["amarillo_ok"] = r["amarillo_nuestro"] <= 0.002
    W = max(f[1].size[0] for f in filas) + max(f[2].size[0] for f in filas) + 30
    H = Image.new("RGB", (W, len(filas) * (ALTO + 26) + 30), (245, 245, 245))
    d = ImageDraw.Draw(H)
    d.text((10, 8), "%s: nuestro (PIE, Test_V7Objetos) | video (paquete de ART)" % obj, fill=(0, 0, 0))
    x2 = max(f[1].size[0] for f in filas) + 20
    for i, (t, nu, rv) in enumerate(filas):
        y = 30 + i * (ALTO + 26)
        r = res[i]
        d.text((10, y), "t = %s s   amarillo %.2f %% (%s)   silueta rel. %.2f | video %.2f" % (
            t, 100 * r["amarillo_nuestro"], "ok" if r["amarillo_ok"] else "FALLA", r["silueta_rel_nuestro"], r["silueta_rel_video"]),
            fill=(0, 0, 0) if r["amarillo_ok"] else (200, 0, 0))
        H.paste(nu, (10, y + 16))
        H.paste(rv, (x2, y + 16))
    sal = os.path.join(CAPS, "hoja_%s_lado_a_lado.png" % obj)
    H.save(sal)
    with open(sal[:-4] + ".json", "w", encoding="utf-8") as f:
        json.dump({"obj": obj, "recorte": box, "filas": res}, f, indent=1)
    print(sal)
    for r in res:
        print("t %-5s amarillo %.3f %% %-5s silueta rel nuestro %.2f video %.2f" % (
            r["t"], 100 * r["amarillo_nuestro"], "ok" if r["amarillo_ok"] else "FALLA", r["silueta_rel_nuestro"], r["silueta_rel_video"]))


if __name__ == "__main__":
    main()
