"""smoke_obra_v7.py - prueba de humo de Soul Charger V7 entera, sin visor y sin Claude (copia de smoke_obra.py, 2026-11-23).

Lanza /Game/SoulCharger/ObraV7/L_SoulCharger_V7 en modo juego (-game, sin visor) con las mismas banderas que la Obra
(el director V7, BP_ObraV7_SC, es un duplicado de BP_Obra_SC y lee lo mismo):
  -ObraSmoke      sin aviso, datos simulados, arranque normal, y se cierra sola al terminar
  -ObraSpeed=N    acelera el reloj del director (las mecanicas corren en tiempo real)

Comprueba lo mismo que smoke_obra.py (las marcas del recorrido EN ORDEN y cero errores de Blueprint) y ademas lo que
prueba que lo que corrio es la V7 y no la Obra (sin esto, un clon mal apuntado pasaria el humo cargando las celdas viejas):
  V1 director   todas las marcas "OBRA" las escribe BP_ObraV7_SC; ninguna BP_Obra_SC (un solo director, el nuevo)
  V2 celdas     se resuelven las 6 celdas V7 (/Game/SoulCharger/ObraV7/Maps/V7_*) y NINGUNA celda de la Obra
                (/Game/SoulCharger/Hall/Maps/..., /Game/SoulCharger/Mechanics/*/Maps/...)
  V3 mapa       el mapa cargado es L_SoulCharger_V7; nunca se abre L_SoulCharger_Obra (nivel de reinicio mal apuntado)
  V5 salida     0 lineas "HALL V7: salida por cortafuegos" (la salida del Hall la libera V7Salida, no FW_Choose; REV RT10-b), y ese
                texto existe en el binario guardado de BP_HallDirectorV7_SC (si no, un 0 no prueba nada)
  V6 alma       'ALMA V7: piel lista' x7, 0 'ALMA V7 AVISO', 'TestOnly descartados = 32' (TK-07 de ANI + 6 BP_ManosV7_SC de TK-27)
  V4 partitura  el binario GUARDADO de BP_ObraV7_SC importa /Game/SoulCharger/ObraV7/Partitura/DA_Partitura_V7 y no tiene
                ningun rastro de DA_Partitura_Obra (el texto "partitura cargada (...)" del log es un literal: no prueba nada, REV I-a)
  V7 clases    cada Blueprint de ObraV7/Blueprints abre y compila (commandlet CompileAllBlueprints, tools/unreal/clases_v7.py):
                0 errores, 0 que no cargan y todos compilados (director, 11-23 después del crash de las 15:57). Corre ANTES del -game;
                con --log no corre salvo --clases-log; --sin-clases lo salta (y el humo lo dice: no da OK completo)
Opcional: --comparar <smoke_*.json de la Obra> imprime, marca por marca, la diferencia de tiempo con la Obra (aviso, no falla:
las mecanicas corren en tiempo real y varian unos segundos; sirve para ver que el clon de M0 hace lo mismo).

Las MARCAS de abajo salen del director (no del Hall), asi que el Hall nuevo no deberia cambiarlas. Si INT cambia una marca
o agrega una fase (portal, final directo), se actualiza expected() aca y se anota en docs/obra-v7/estudio/notas/QA.md.

Uso:
  python tools/unreal/smoke_obra_v7.py                       # Speed 4, tope 30 min
  python tools/unreal/smoke_obra_v7.py --speed 6 --timeout 1500
  python tools/unreal/smoke_obra_v7.py --log ruta.log        # solo analiza un log ya escrito
  python tools/unreal/smoke_obra_v7.py --log ruta.log --comparar VR_Test/Saved/Smoke/smoke_<obra>.json
  python tools/unreal/smoke_obra_v7.py --share 1                 # la rama DON'T SHARE (necesita -ObraShare en V7Flow)
  python tools/unreal/smoke_obra_v7.py --log ruta.log --share 0  # comprobar la rama de un log ya escrito

Se puede correr con el editor abierto (es otro proceso), pero lee los .uasset GUARDADOS: el dueno guarda antes.
Reporte en VR_Test/Saved/Smoke/smoke_v7_<fecha>.json (y el log al lado).
"""
import argparse, json, os, re, subprocess, sys, time

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
UPROJECT = os.path.join(ROOT, "VR_Test", "VR_Test.uproject")
EDITOR = os.environ.get("UE_EDITOR", r"C:\Program Files\Epic Games\UE_5.8\Engine\Binaries\Win64\UnrealEditor.exe")
MAP = "/Game/SoulCharger/ObraV7/L_SoulCharger_V7"
OUTDIR = os.path.join(ROOT, "VR_Test", "Saved", "Smoke")

DIRECTOR = "BP_ObraV7_SC"           # clase del director V7 (las lineas del log dicen [BP_ObraV7_SC_C_0])
DIRECTOR_OBRA = "BP_Obra_SC"        # el de la Obra: no tiene que aparecer
PARTITURA = "DA_Partitura_V7"
V7_MAPS = "/Game/SoulCharger/ObraV7/Maps/"
CELDAS_V7 = ["V7_Hall", "V7_Entering", "V7_Recognizing", "V7_Loving", "V7_Attracting", "V7_Surrounding"]
# celdas (y sus instancias SCTour<k>) de la Obra: si aparece una, el director V7 sigue apuntando a la Obra
CELDA_OBRA = re.compile(r"/Game/SoulCharger/(?:Hall|Mechanics/\w+)/Maps/(?:Test_\w+|SCTour\d+)")
MAPA_OBRA = re.compile(r"(?:LoadMap|Browse):.*?/Game/SoulCharger/Obra/L_SoulCharger_Obra")
RESUELVE = re.compile(r"SearchForPackageOnDisk took .*? to resolve (/Game/\S+?)\.?$")
EMISOR = re.compile(r"LogBlueprintUserMessages: \[(\w+?)_C_\d+\]")


# Marcas que tienen que aparecer, en este orden. (nombre legible, regex sobre la linea del log). Igual que smoke_obra.py.
def expected():
    m = [("modo humo", r"OBRA SMOKE: modo prueba de humo"),
         ("config", r"OBRA CONFIG: Speed="),
         ("Hall: inicio", r"OBRA: Hall - inicio"),
         ("Hall: HallIntro", r"OBRA: Hall - HallIntro"),
         ("Hall: salida a las etapas", r"OBRA: Hall - salida a las etapas")]
    names = ["Entering", "Recognizing", "Loving", "Attracting", "Surrounding"]
    for k, n in enumerate(names):
        m += [(n + ": entra Alma", r"OBRA SMOKE: fase 4 etapa %d\b" % k),
              (n + ": StageIntro", r"OBRA: StageIntro"),
              (n + ": StageBegin", r"OBRA: StageBegin"),
              (n + ": StageOutro", r"OBRA: StageOutro, por fin propio = "),
              (n + ": carga", r"OBRA: carga de la etapa %d\b" % k)]
    m += [("final: regreso al Hall", r"OBRA: regreso al Hall"),
          ("final: resultados", r"OBRA SMOKE: fase 12 "),
          ("final: salida del Hall", r"OBRA SMOKE: fase 13 "),
          ("final: creditos", r"OBRA SMOKE: fase 14 "),
          ("final: fundido", r"OBRA: fundido final"),
          ("fin", r"OBRA SMOKE: FIN OK")]
    return m


ERR = re.compile(r"Accessed None|Blueprint Runtime Error|Infinite loop|LogScript: Error|LogScript: Warning: Script Msg|Attempted to access|pending kill", re.I)
TS = re.compile(r"^\[(\d{4}\.\d\d\.\d\d-\d\d\.\d\d\.\d\d):(\d{3})\]")


def stamp(line):
    m = TS.match(line)
    if not m:
        return None
    t = time.strptime(m.group(1), "%Y.%m.%d-%H.%M.%S")
    return time.mktime(t) + int(m.group(2)) / 1000.0


TRZ = re.compile(r"OBRA SMOKE: fase (\d+) etapa (\d+)(?: reloj ([\d.]+) speed ([\d.]+))?")


def analyze(lines):
    exp = expected(); i = 0; hits = []; errors = []; outro = []; t0 = None; traza = []
    marcas_v7 = 0; marcas_obra = []; resueltos = []; celdas_obra = []; mapa_obra = []; partitura = None
    mapa_v7 = False; emisores = {}
    for line in lines:
        s = stamp(line)
        if s and t0 is None and "OBRA" in line:
            t0 = s
        if ERR.search(line):
            errors.append(line.strip()[:300])
        me = EMISOR.search(line)
        if me:
            emisores[me.group(1)] = emisores.get(me.group(1), 0) + 1
            if me.group(1) == DIRECTOR and "] OBRA" in line:
                marcas_v7 += 1
            elif me.group(1) == DIRECTOR_OBRA:          # cualquier linea del director de la Obra: hay dos directores o el viejo
                marcas_obra.append(line.strip()[:200])
        mr = RESUELVE.search(line.strip())
        if mr:
            resueltos.append(mr.group(1))
        mc = CELDA_OBRA.search(line)
        if mc and len(celdas_obra) < 20:
            celdas_obra.append(mc.group(0))
        if MAPA_OBRA.search(line):
            mapa_obra.append(line.strip()[:200])
        if re.search(r"LoadMap: " + re.escape(MAP) + r"\b", line):
            mapa_v7 = True
        mp = re.search(r"OBRA: partitura cargada \((\w+)\)", line)
        if mp and partitura is None:
            partitura = mp.group(1)
        mt = TRZ.search(line)
        if mt:
            traza.append({"fase": int(mt.group(1)), "etapa": int(mt.group(2)),
                          "pared_s": round((s - t0) if (s and t0) else -1, 2),
                          "reloj_obra_s": float(mt.group(3)) if mt.group(3) else None,
                          "speed": float(mt.group(4)) if mt.group(4) else None})
        if "por fin propio" in line:
            outro.append(line.strip().split("OBRA: ")[-1])
        if i < len(exp) and re.search(exp[i][1], line):
            hits.append((exp[i][0], round((s - t0) if (s and t0) else -1, 1)))
            i += 1
    missing = [e[0] for e in exp[i:]]
    celdas_v7_vistas = [c for c in CELDAS_V7 if any(r.startswith(V7_MAPS + c) and r[len(V7_MAPS + c):] in ("", ".") for r in resueltos)]
    v7 = {
        "V1_director": {"ok": marcas_v7 > 0 and not marcas_obra, "marcas_de_" + DIRECTOR: marcas_v7,
                        "lineas_de_" + DIRECTOR_OBRA: len(marcas_obra), "ejemplo_obra": marcas_obra[:3]},
        "V2_celdas": {"ok": celdas_v7_vistas == CELDAS_V7 and not celdas_obra, "resueltas": sorted(set(resueltos)),
                      "faltan_v7": [c for c in CELDAS_V7 if c not in celdas_v7_vistas], "de_la_obra": sorted(set(celdas_obra))},
        "V3_mapa": {"ok": mapa_v7 and not mapa_obra, "carga_" + MAP: mapa_v7, "abre_la_obra": mapa_obra[:3]},
        # V4: el texto "partitura cargada (...)" del log es un literal del grafo (no prueba que asset se cargo; REV I-a).
        # Se mira la referencia REAL en el binario guardado del director: la ruta completa del Data Asset V7 tiene que estar
        # (eso es la tabla de imports, no el literal) y ningun rastro de la Partitura de la Obra.
        "V4_partitura": partitura_binaria(),
        "V5_salida_hall": cortafuegos_hall(lines),
        "V6_alma_v7": alma_v7(lines),
    }
    v7_ok = all(x["ok"] for x in v7.values())
    return {"ok": not missing and not errors and v7_ok, "hits": hits, "missing": missing,
            "errors": errors[:40], "n_errors": len(errors), "outros": outro, "v7": v7, "v7_ok": v7_ok,
            "emisores": dict(sorted(emisores.items(), key=lambda kv: -kv[1])), "traza": traza}


MSG = re.compile(r"LogBlueprintUserMessages: \[(\w+?)_C_\d+\] (.*)$")
NUM = re.compile(r"-?\d+(?:\.\d+)?")


def mensajes(lines):
    """conjunto de (clase, mensaje) de los PrintString, con los numeros como # y la clase sin 'V7' (BP_ObraV7_SC -> BP_Obra_SC)"""
    out = {}
    for line in lines:
        m = MSG.search(line)
        if m:
            k = (m.group(1).replace("V7", ""), NUM.sub("#", m.group(2).strip())[:160])
            out[k] = out.get(k, 0) + 1
    return out


DIRECTOR_UASSET = os.path.join(ROOT, "VR_Test", "Content", "SoulCharger", "ObraV7", "Blueprints", DIRECTOR + ".uasset")
PARTITURA_RUTA = b"/Game/SoulCharger/ObraV7/Partitura/" + PARTITURA.encode()


def partitura_binaria():
    if not os.path.exists(DIRECTOR_UASSET):
        return {"ok": False, "motivo": "no existe " + DIRECTOR_UASSET}
    b = open(DIRECTOR_UASSET, "rb").read()
    ruta_v7 = PARTITURA_RUTA in b
    obra = len(re.findall(rb"DA_Partitura_Obra", b))
    return {"ok": ruta_v7 and obra == 0, "ruta_import_v7": ruta_v7, "rastros_DA_Partitura_Obra": obra,
            "fuente": "binario guardado de " + DIRECTOR + " (el texto del log es un literal: no cuenta)"}


SHARE_BOTONES = re.compile(r"OBRA: SHARE - botones en su puesto")
SHARE_SI = re.compile(r"OBRA: SHARE - el alma se desprende del anillo")   # solo la rama SHARE (ShareFree)
SHARE_V7 = re.compile(r"OBRA V7: SHARE elegido = (\d)")                     # marca propuesta para V7Flow (si existe, se usa)
FASE13 = re.compile(r"OBRA SMOKE: fase 13 ")


def rama(lines, share):
    """La rama pedida corrio de verdad. Sin el parametro, el humo siempre va por SHARE (bSimulated: el cortafuegos de 30 s elige 0);
    por eso --share 1 sin el mecanismo en V7Flow TIENE que fallar (control). Se mira: el alma se desprende (solo en SHARE), la marca
    V7 de la eleccion si existe, y que la eleccion llego antes del cortafuegos (DebugShare elige a los 3 s de los botones)."""
    t_bot = t_si = t_13 = None; v7 = None
    for line in lines:
        s_ = stamp(line)
        if SHARE_BOTONES.search(line) and t_bot is None:
            t_bot = s_
        if SHARE_SI.search(line) and t_si is None:
            t_si = s_
        m = SHARE_V7.search(line)
        if m and v7 is None:
            v7 = int(m.group(1))
        if FASE13.search(line) and t_13 is None:
            t_13 = s_
    alma_sale = t_si is not None
    ok = (alma_sale == (share == 0)) and t_bot is not None and t_13 is not None and (v7 is None or v7 == share)
    return {"ok": ok, "pedida": "SHARE" if share == 0 else "DON'T SHARE", "botones": t_bot is not None,
            "el_alma_sale_por_la_puerta": alma_sale, "marca_v7": v7,
            "botones_a_fase13_s": round(t_13 - t_bot, 1) if (t_bot and t_13) else None}


HALL_UASSET = os.path.join(ROOT, "VR_Test", "Content", "SoulCharger", "ObraV7", "Blueprints", "BP_HallDirectorV7_SC.uasset")
FW_TXT = "salida por cortafuegos"     # PrintString de la rama del cortafuegos FW_Choose del Hall V7 (REV RT10-b, lo agrega INT en TK-11)


ALMA_PIELES = 7          # TK-07 de ANI (11-23): una piel por cada BP_Alma_SC que la obra muestra
TESTONLY = 32            # "OBRA: TestOnly descartados = N": 26 (Almas V7 de los ensayos) + 6 BP_ManosV7_SC de MEC (TK-27, uno por celda), 11-23 14:30


def alma_v7(lines):
    """V6 (ANI TK-07): 'ALMA V7: piel lista' x ALMA_PIELES, 0 'ALMA V7 AVISO' y 'TestOnly descartados = TESTONLY'."""
    pieles = sum(1 for l in lines if "ALMA V7: piel lista" in l)
    avisos = [l.strip()[:200] for l in lines if "ALMA V7 AVISO" in l]
    m = [re.search(r"TestOnly descartados = (\d+)", l) for l in lines]
    to = [int(x.group(1)) for x in m if x]
    ok = pieles == ALMA_PIELES and not avisos and to[:1] == [TESTONLY]
    return {"ok": ok, "pieles": pieles, "esperadas": ALMA_PIELES, "avisos": len(avisos), "ejemplo_aviso": avisos[:3],
            "testonly_descartados": to[:1], "testonly_esperados": TESTONLY}


def cortafuegos_hall(lines):
    """V5 (REV RT10-b): la salida del Hall la tiene que liberar V7Salida, no el cortafuegos FW_Choose. 0 lineas
    'HALL V7: salida por cortafuegos' o FALLA. Y el control tiene que poder medir: si el texto no esta en el binario
    GUARDADO de la hija del Hall, un 0 no prueba nada (el eco del evento) -> FALLA tambien, con ese motivo."""
    n = sum(1 for l in lines if FW_TXT in l)
    en_binario = os.path.exists(HALL_UASSET) and FW_TXT.encode() in open(HALL_UASSET, "rb").read()
    ej = [l.strip()[:200] for l in lines if FW_TXT in l][:3]
    motivo = None if (en_binario and n == 0) else ("el texto del cortafuegos no esta en el binario de la hija del Hall: el control no mide"
                                                     if not en_binario else "la salida del Hall la libero el cortafuegos, no V7Salida")
    return {"ok": en_binario and n == 0, "lineas_cortafuegos": n, "texto_en_binario": en_binario, "ejemplo": ej, "motivo": motivo}


FASE_K = re.compile(r"OBRA SMOKE: fase (\d+) etapa (\d+)")
# A4 (director, 11-23): las voces de instruccion que se miran por nombre. El log no dice que clip suena ("ALMA: SayClip" a
# secas), asi que cada voz se ubica por etapa, fase e indice: medido sobre dos humos de la Obra, es estable.
VOCES_CLAVE = {"VO_11": (0, 5, 0), "VO_16": (1, 6, 0), "VO_22": (2, 6, 0)}   # (etapa, fase, n-esima SayClip de esa fase)


def voces(lines):
    """{etapa: [(fase, s desde 'fase 4 etapa K')]} de cada 'ALMA: SayClip' entre las fases 4 y 8 de cada etapa."""
    f = k = None; t4 = {}; out = {}
    for line in lines:
        m = FASE_K.search(line)
        if m:
            f, k = int(m.group(1)), int(m.group(2))
            if f == 4:
                t4[k] = stamp(line)
            continue
        if "ALMA: SayClip" in line and f is not None and 4 <= f <= 8 and k in t4:
            s_ = stamp(line)
            if s_ and t4[k]:
                out.setdefault(k, []).append((f, round(s_ - t4[k], 2)))
    return out


def comparar_voces(a, b, tol):
    filas = []
    for nombre, (k, f, n) in VOCES_CLAVE.items():
        va = [t for ff, t in a.get(k, []) if ff == f]; vb = [t for ff, t in b.get(k, []) if ff == f]
        ta = va[n] if len(va) > n else None; tb = vb[n] if len(vb) > n else None
        d = round(ta - tb, 2) if (ta is not None and tb is not None) else None
        filas.append({"voz": nombre, "etapa": k, "fase": f, "v7_s": ta, "obra_s": tb, "dif_s": d, "aviso": d is None or abs(d) > tol})
    todas = []
    for k in sorted(set(a) | set(b)):
        la, lb = a.get(k, []), b.get(k, [])
        for i in range(max(len(la), len(lb))):
            x = la[i] if i < len(la) else None; y = lb[i] if i < len(lb) else None
            d = round(x[1] - y[1], 2) if (x and y and x[0] == y[0]) else None
            todas.append({"etapa": k, "i": i, "v7": x, "obra": y, "dif_s": d, "aviso": d is None or abs(d) > tol})
    return {"tolerancia_s": tol, "clave": filas, "todas": todas, "avisos_clave": sum(1 for x in filas if x["aviso"]),
            "avisos_todas": sum(1 for x in todas if x["aviso"])}


def comparar(r, lines, ref_path, tol=5.0, tol_voz=1.0):
    """tiempos de las marcas y mensajes contra un humo de la Obra (ref_path = su .json o su .log)"""
    if ref_path.endswith(".json"):
        ref = json.load(open(ref_path, encoding="utf-8")); ref_log = ref.get("log")
    else:
        ref_log = ref_path; ref = analyze_obra(open(ref_log, encoding="utf-8", errors="ignore").read().splitlines())
    t_ref = {n: t for n, t in ref.get("hits", [])}
    filas = []
    for n, t in r["hits"]:
        if n in t_ref:
            d = round(t - t_ref[n], 1)
            filas.append({"marca": n, "obra_s": t_ref[n], "v7_s": t, "dif_s": d, "aviso": abs(d) > tol})
    res = {"referencia": ref_path, "tolerancia_s": tol, "filas": filas, "avisos": sum(1 for f in filas if f["aviso"])}
    # Mensajes: en el clon M0 tienen que ser los mismos. Un mensaje que solo aparece en la V7 (p. ej. un ensayo que corre
    # porque no reconoce al director, "HALLRUN: ..." / "ENSAYO: StageIntro") es un sistema de mas; uno que falta, algo que no corrio.
    if ref_log and os.path.exists(ref_log):
        a = mensajes(lines); b = mensajes(open(ref_log, encoding="utf-8", errors="ignore").read().splitlines())
        solo_v7 = sorted(k for k in a if k not in b); solo_obra = sorted(k for k in b if k not in a)
        res["voces"] = comparar_voces(voces(lines), voces(open(ref_log, encoding="utf-8", errors="ignore").read().splitlines()), tol_voz)
        res["mensajes"] = {"distintos_v7": len(a), "distintos_obra": len(b),
                           "solo_en_v7": ["[%s] %s  x%d" % (k[0], k[1], a[k]) for k in solo_v7][:60],
                           "solo_en_obra": ["[%s] %s  x%d" % (k[0], k[1], b[k]) for k in solo_obra][:60],
                           "n_solo_en_v7": len(solo_v7), "n_solo_en_obra": len(solo_obra)}
    return res


def analyze_obra(lines):
    exp = expected(); i = 0; hits = []; t0 = None
    for line in lines:
        s = stamp(line)
        if s and t0 is None and "OBRA" in line:
            t0 = s
        if i < len(exp) and re.search(exp[i][1], line):
            hits.append((exp[i][0], round((s - t0) if (s and t0) else -1, 1))); i += 1
    return {"hits": hits}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--speed", type=float, default=4.0)
    ap.add_argument("--timeout", type=int, default=1800)
    ap.add_argument("--log", default=None, help="analizar un log existente en vez de lanzar")
    ap.add_argument("--comparar", default=None, help="smoke_*.json de la Obra (misma Speed) para comparar tiempos marca por marca")
    ap.add_argument("--tol", type=float, default=5.0, help="tolerancia en s para el aviso de --comparar")
    ap.add_argument("--tol-voz", type=float, default=1.0, help="tolerancia en s para las voces (A4: VO_11, VO_16, VO_22)")
    ap.add_argument("--share", type=int, choices=[0, 1], default=None,
                    help="fuerza la rama del final: 0 SHARE, 1 DON'T SHARE (pasa -ObraShare=N; lo lee V7Flow y lo pone en DebugShare)")
    ap.add_argument("--sin-clases", action="store_true", help="no correr el control V7 clases (el commandlet de compilacion)")
    ap.add_argument("--clases-log", default=None, help="analizar un log ya escrito del commandlet (clases_v7_*.log)")
    ap.add_argument("--rep", default=None, help="ruta del json de reporte (por defecto VR_Test/Saved/Smoke/smoke_v7_<fecha>.json)")
    a = ap.parse_args()
    os.makedirs(OUTDIR, exist_ok=True)
    tag = time.strftime("%Y%m%d-%H%M%S")
    clases = None
    if a.clases_log or not (a.sin_clases or a.log):
        sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
        import clases_v7
        clases = clases_v7.revisar(log=a.clases_log)
        print("  V7 clases: %s (%s de %s compilados, %s errores, %s no cargan)" % ("OK" if clases["ok"] else "FALLA",
              clases["compilados"], clases["esperados"], clases["errores"], clases["no_cargan"]), flush=True)
    if a.log:
        logp = a.log
    else:
        logp = os.path.join(OUTDIR, "smoke_v7_%s.log" % tag)
        cmd = [EDITOR, UPROJECT, MAP, "-game", "-nohmd", "-windowed", "-ResX=960", "-ResY=540",
               "-ObraSmoke", "-ObraSpeed=%g" % a.speed, "-log", "-abslog=" + logp, "-nosplash",
               "-unattended"]
        if a.share is not None:
            cmd.append("-ObraShare=%d" % a.share)
        # NO pasar -ini:EditorPerProjectUserSettings:...bAutoStartServer=False: el proceso -game GUARDA esa
        # config al salir y el editor deja de arrancar el servidor MCP (paso el 2026-10-02). Ver mcp_config.py.
        print("lanzando la V7 (Speed %g, tope %d s)..." % (a.speed, a.timeout), flush=True)
        p = subprocess.Popen(cmd)
        t_start = time.time(); seen = 0
        while p.poll() is None:
            time.sleep(5)
            if os.path.exists(logp):
                with open(logp, encoding="utf-8", errors="ignore") as f:
                    txt = f.read()
                n = txt.count("OBRA SMOKE: fase")
                if n != seen:
                    last = [l for l in txt.splitlines() if "OBRA SMOKE: fase" in l][-1].split("OBRA SMOKE: ")[-1]
                    print("  %4d s  %s" % (time.time() - t_start, last), flush=True)
                    seen = n
            if time.time() - t_start > a.timeout:
                print("TOPE de tiempo: se corta el proceso", flush=True)
                p.kill()
                break
    with open(logp, encoding="utf-8", errors="ignore") as f:
        lines = f.read().splitlines()
    r = analyze(lines)
    if a.share is not None:
        r["rama"] = rama(lines, a.share)
        r["ok"] = r["ok"] and r["rama"]["ok"]
    if clases is not None:
        r["v7"]["V7 clases"] = {k: v for k, v in clases.items() if k != "mensajes"}
        r["clases_mensajes"] = clases.get("mensajes", [])
        r["v7_ok"] = r["v7_ok"] and clases["ok"]
        r["ok"] = r["ok"] and clases["ok"]
    else:
        r["v7"]["V7 clases"] = {"ok": True, "nota": "NO CORRIDO (--sin-clases o --log): este humo no prueba las clases"}
    r["log"] = logp
    r["speed"] = a.speed
    if a.comparar:
        r["comparacion"] = comparar(r, lines, a.comparar, a.tol, a.tol_voz)
    rep = a.rep or os.path.join(OUTDIR, "smoke_v7_%s.json" % tag)
    with open(rep, "w", encoding="utf-8") as f:
        json.dump(r, f, indent=1, ensure_ascii=False)
    print("\n== PRUEBA DE HUMO V7: %s ==" % ("OK" if r["ok"] else "FALLO"))
    for name, t in r["hits"]:
        print("  %7.1f s  %s" % (t, name))
    if r["missing"]:
        print("  FALTAN (en orden): " + ", ".join(r["missing"][:8]) + (" ..." if len(r["missing"]) > 8 else ""))
    for o in r["outros"]:
        print("  " + o)
    print("  errores de Blueprint: %d" % r["n_errors"])
    for e in r["errors"][:10]:
        print("    " + e)
    if "rama" in r:
        print("  -- rama del final: %s  %s" % ("OK" if r["rama"]["ok"] else "FALLA", json.dumps(r["rama"], ensure_ascii=False)))
    print("  -- es la V7 y no la Obra: %s" % ("OK" if r["v7_ok"] else "FALLA"))
    for k, x in r["v7"].items():
        det = {kk: vv for kk, vv in x.items() if kk != "ok" and vv not in ([], None)}
        print("    %-13s %s  %s" % (k, "OK " if x["ok"] else "FALLA", json.dumps(det, ensure_ascii=False)[:240]))
    if a.comparar:
        c = r["comparacion"]
        print("  -- tiempos contra la Obra (%s): %d marcas, %d con |dif| > %g s" % (os.path.basename(a.comparar), len(c["filas"]), c["avisos"], a.tol))
        for f_ in c["filas"]:
            if f_["aviso"]:
                print("    %-32s obra %7.1f  v7 %7.1f  dif %+6.1f" % (f_["marca"], f_["obra_s"], f_["v7_s"], f_["dif_s"]))
        vz = c.get("voces")
        if vz:
            print("  -- voces contra la Obra (tolerancia %g s; a Speed > 1 los retrasos del reloj del director se comprimen: confirmar a Speed 1)" % vz["tolerancia_s"])
            for x in vz["clave"]:
                print("    %-6s etapa %d fase %d  v7 %s  obra %s  dif %s%s" % (x["voz"], x["etapa"], x["fase"], x["v7_s"], x["obra_s"], x["dif_s"], "  << AVISO" if x["aviso"] else ""))
            print("    todas las voces de etapa: %d con aviso de %d" % (vz["avisos_todas"], len(vz["todas"])))
        mm = c.get("mensajes")
        if mm:
            print("  -- mensajes (PrintString) contra la Obra: %d solo en la V7, %d solo en la Obra (detalle en el json)" % (mm["n_solo_en_v7"], mm["n_solo_en_obra"]))
            for x in mm["solo_en_v7"][:12]:
                print("    + " + x[:150])
            for x in mm["solo_en_obra"][:12]:
                print("    - " + x[:150])
    print("reporte: " + rep)
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import mcp_config; mcp_config.asegurar_autostart()
    sys.exit(0 if r["ok"] else 1)


if __name__ == "__main__":
    main()
