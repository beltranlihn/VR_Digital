"""analizar_caminata.py (2026-11-23, QA) - lee el json de medir_caminata.py (PIE) y da el veredicto de V7-107 sobre la caminata
al portal y el velo de la ventana A. Sin editor.

  python tools/obra_v7/analizar_caminata.py VR_Test/Saved/ClaudeScripts/ObraV7/out/caminata_v7_portal.json [--step-a 28]

Criterios (GUION-V7 paso 28, NAR N16, REV T10-c y T11-a):
  1. Tope de velocidad <= 1,2 m/s y aceleracion <= 0,5 m/s2 mientras el velo NO esta pleno (Amount < 0,99).
  2. La frenada (aceleracion < -0,2 m/s2) cae ENTERA con el velo pleno (Amount >= 0,95: la ventana de suavizado de 0,8 s
     adelanta el inicio). Se informa su pico (~1 m/s2 aceptado, N16).
  3. Ventana A (fase 9, Mode 1, Step >= STEP_A, o bHallDone): con el velo cubriendo (Amount > 0,5) el color no es negro
     (luminancia de CTop y de CHor >= 0,5). Ademas BlancoV7 de la instancia no puede ser 0.
Sale con 0 si pasa, 1 si falla, 2 si faltan datos (por ejemplo, el material del velo no se pudo leer).
"""
import json, sys


def params(velo):
    """{nombre: valor} desde VectorParameterValues / ScalarParameterValues (tolerante al formato)."""
    out = {}
    for k in ("ScalarParameterValues", "VectorParameterValues"):
        for p in (velo or {}).get(k, []) or []:
            info = p.get("ParameterInfo") or p.get("parameterInfo") or {}
            n = info.get("Name") or info.get("name") or p.get("Name")
            v = p.get("ParameterValue", p.get("parameterValue"))
            if n is not None:
                out[str(n)] = v
    return out


def lum(c):
    if isinstance(c, dict):
        r, g, b = [float(c.get(k, c.get(k.lower(), 0))) for k in ("R", "G", "B")]
        return 0.2126 * r + 0.7152 * g + 0.0722 * b
    return None


def main():
    a = sys.argv[1:]
    step_a = int(a[a.index("--step-a") + 1]) if "--step-a" in a else 28
    # la caminata que se juzga: los pasos de la hija del Hall en --pasos (por defecto el 28, la caminata al portal);
    # un salto de mas de 5 m/s es un teletransporte (DebugStart, final directo), no una caminata: se descarta
    pasos = [int(x) for x in a[a.index("--pasos") + 1].split(",")] if "--pasos" in a else [28]
    o = json.load(open(a[0], encoding="utf-8"))
    ms = o.get("muestras", [])
    if not ms:
        print("sin muestras"); sys.exit(2)
    amount = {}
    filas_a = []
    for m in ms:
        p = params(m.get("velo"))
        am = p.get("Amount")
        amount[m["t"]] = float(am) if isinstance(am, (int, float)) else None
        h = m.get("hall") or {}
        en_a = (m.get("fase") == 9 and ((h.get("Mode") == 1 and (h.get("Step") or 0) >= step_a) or h.get("bHallDone")))
        if en_a:
            filas_a.append((m["t"], amount[m["t"]], lum(p.get("CTop")), lum(p.get("CHor")), m.get("blanco_v7")))
    def amt(t):
        ks = sorted(amount)
        k = min(ks, key=lambda x: abs(x - t))
        return amount[k]
    if all(v is None for v in amount.values()):
        print("no se pudo leer Amount del material del velo (refs: %s)" % o.get("refs")); sys.exit(2)
    paso_t = sorted((m["t"], (m.get("hall") or {}).get("Step")) for m in ms)
    def paso(t):
        return min(paso_t, key=lambda x: abs(x[0] - t))[1]
    # velocidad por diferencias sobre una ventana de >= VENT s (el muestreo por MCP es irregular: derivar cuadro a cuadro
    # amplifica el ruido; medido 11-23: 0,1 s da picos falsos de 5 m/s2)
    VENT = float(a[a.index("--ventana") + 1]) if "--ventana" in a else 0.8
    cam = [(m["t"], m["pawn"]) for m in ms if (m.get("hall") or {}).get("Step") in pasos]
    vel = []
    j = 0
    for i in range(len(cam)):
        while j < len(cam) and cam[j][0] - cam[i][0] < VENT:
            j += 1
        if j >= len(cam):
            break
        dt = cam[j][0] - cam[i][0]
        d = sum((cam[j][1][k] - cam[i][1][k]) ** 2 for k in range(3)) ** 0.5 / 100.0
        if d / dt <= 5.0:
            vel.append(((cam[i][0] + cam[j][0]) / 2, d / dt))
    vv = []
    for i in range(len(vel)):
        k = i
        while k < len(vel) and vel[k][0] - vel[i][0] < VENT:
            k += 1
        if k < len(vel):
            vv.append(((vel[i][0] + vel[k][0]) / 2, (vel[k][1] - vel[i][1]) / (vel[k][0] - vel[i][0])))
    # aceleracion recalculada solo sobre la caminata (sin teletransportes)
    accl = vv
    if not vel:
        print("sin muestras de la caminata en los pasos %s" % pasos); sys.exit(2)
    o["v_max_ms"] = max(v for _, v in vel); o["a_max_ms2"] = max([x for _, x in accl] or [0]); o["frenada_max_ms2"] = -min([x for _, x in accl] or [0])
    vis = [(t, v) for t, v in vel if (amt(t) or 0) < 0.99]
    acc_vis = [(t, x) for t, x in accl if (amt(t) or 0) < 0.99]
    # frenada = aceleracion < -0,2 m/s2 (el ruido del muestreo, medido en la crucero, es de +-0,15). "Pleno" para la frenada:
    # Amount >= 0,95, porque la ventana de suavizado adelanta el inicio medio ancho de ventana (control sintetico 'bien')
    fren = [(t, x) for t, x in accl if x < -0.2]
    fren_fuera = [(t, x) for t, x in fren if (amt(t) or 0) < 0.95]
    v_vis = max([v for _, v in vis] or [0]); a_vis = max([x for _, x in acc_vis] or [0])
    c1 = v_vis <= 1.2 and a_vis <= 0.5
    c2 = not fren_fuera
    negros = [f for f in filas_a if (f[1] or 0) > 0.5 and ((f[2] is not None and f[2] < 0.5) or (f[3] is not None and f[3] < 0.5))]
    blanco0 = [f for f in filas_a if f[4] in (0, 0.0) or (isinstance(f[4], dict) and (lum(f[4]) or 0) < 0.2)]
    c3 = bool(filas_a) and not negros and not blanco0
    print("muestras %d · v_max %.2f m/s · a_max %.2f m/s2 · frenada max %.2f m/s2" % (len(ms), o.get("v_max_ms", 0), o.get("a_max_ms2", 0), o.get("frenada_max_ms2", 0)))
    print("1. con el velo no pleno: v_max %.2f m/s, a_max %.2f m/s2 -> %s (tope 1,2 y 0,5)" % (v_vis, a_vis, "OK" if c1 else "FALLA"))
    ini = min([t for t, _ in fren] or [0]); fin = max([t for t, _ in fren] or [0])
    print("   caminata pasos %s: %.1f s a %.1f s · frenada de %.2f s (Amount %s) a %.2f s (Amount %s)" % (pasos, vel[0][0], vel[-1][0], ini, amt(ini) if fren else "-", fin, amt(fin) if fren else "-"))
    print("2. frenada: %d muestras, %d con el velo no pleno -> %s%s" % (len(fren), len(fren_fuera), "OK" if c2 else "FALLA",
          ("  primera fuera: t=%.2f a=%.2f Amount=%s" % (fren_fuera[0][0], fren_fuera[0][1], amt(fren_fuera[0][0]))) if fren_fuera else ""))
    print("3. ventana A: %d muestras, %d negras, BlancoV7 en 0: %d -> %s" % (len(filas_a), len(negros), len(blanco0), "OK" if c3 else ("SIN DATOS" if not filas_a else "FALLA")))
    sys.exit(0 if (c1 and c2 and c3) else (2 if not filas_a else 1))


if __name__ == "__main__":
    main()
