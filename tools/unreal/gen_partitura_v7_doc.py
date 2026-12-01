"""gen_partitura_v7_doc.py - escribe docs/obra-v7/PARTITURA-V7.md desde partitura_v7_def.py (copia adaptada de
gen_partitura_v6_doc.py). INT, V7-208, 2026-11-23.

  python tools/unreal/gen_partitura_v7_doc.py

La V7 tiene DOS Data Assets:
  - DA_Partitura_V7 (clase BP_Partitura_SC, la de la Obra): las 60 perillas de la Obra, SIN CAMBIOS (P_OBRA).
  - DA_PartituraV7  (clase BP_PartituraV7_SC): las perillas nuevas de la V7 (P_V7). DECISIONES I2.
Los valores que muestra son los de CREACION. El vigente es el del DA en el editor.
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from partitura_v7_def import P_OBRA, P_V7

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
NOTAS = {
    "Regreso_VozA": "🔴 **Sin efecto propio:** la voz entra cuando la Obra llama `HallReturn` (a `Regreso_PezA`, 1,6). Adelantarla pediría una cirugía en `ReturnCheck` (fuera de la lista cerrada). Ver `DISENO-FLUJO-V7.md` §4.2 (REV G-3).",
}


def fmt(v):
    return ("[" + ", ".join(("%g" % x).replace(".", ",") for x in v) + "]") if isinstance(v, list) else ("%g" % v).replace(".", ",")


def tabla(P, out):
    cat = None
    for i, (n, t, v, c, d) in enumerate(P):
        if c != cat:
            cat = c
            out.append("### %s" % c)
            out.append("")
            out.append("| Perilla | Valor inicial | Qué hace |")
            out.append("|---|---|---|")
        dd = d + ((" " + NOTAS[n]) if n in NOTAS else "")
        out.append("| `%s` | %s | %s |" % (n, fmt(v), dd))
        if i + 1 >= len(P) or P[i + 1][3] != c:
            out.append("")


out = []
out.append("# Partitura de Soul Charger V7")
out.append("")
out.append("> Generado por `tools/unreal/gen_partitura_v7_doc.py` desde `tools/unreal/partitura_v7_def.py`. No editar a mano.")
out.append("")
out.append("**Qué es:** el lugar donde viven los tiempos narrativos de la V7. Son **dos** Data Assets en `/Game/SoulCharger/ObraV7/Partitura/`:")
out.append("")
out.append("| Data Asset | Clase | Qué tiene | Quién lo lee |")
out.append("|---|---|---|---|")
out.append("| `DA_Partitura_V7` | `BP_Partitura_SC` (la de la Obra) | las %d perillas de la Obra, **sin cambios** | `BP_ObraV7_SC.LoadPartitura` y los ensayos de las celdas `V7_*` |" % len(P_OBRA))
out.append("| `DA_PartituraV7` | `BP_PartituraV7_SC` | las %d perillas **nuevas** de la V7 (Hall2, portal y blanco, armados, panel, final, salida final) | `BP_ObraV7_SC` (`V7Veil`, `V7Salida`) y `BP_HallDirectorV7_SC`, directo del DA (variable `PartituraV7`) |" % len(P_V7))
out.append("")
out.append("Por qué dos: el primero ya existía con la clase de la Obra y no se le puede cambiar la clase sin recrearlo. Recrearlo pondría en riesgo lo que el humo M0 ya probó (`estudio/DECISIONES.md` I2).")
out.append("")
out.append("**Cómo se ajusta:** en el editor, abrir el DA (doble clic), cambiar el número y **guardar**. No hace falta tocar ningún Blueprint. Después: `python tools/unreal/smoke_obra_v7.py`.")
out.append("")
out.append("**Unidades:** segundos. `PT` = tiempo dentro de la fase del director. Los pasos del Hall son los de `HallEnterIntro`. Las perillas *por etapa* son 5 números: Entering, Recognizing, Loving, Attracting, Surrounding.")
out.append("")
out.append("**En el DSL** los guiones bajos desaparecen: `Blanco_Ini` se lee `Class|BPPartituraV7SC|GetBlancoIni` sobre el DA.")
out.append("")
out.append("## 1. Las perillas nuevas de la V7 · `DA_PartituraV7`")
out.append("")
tabla(P_V7, out)
out.append("**Quitada:** `Hall2_LuzDur` (REV F-2). Hall2 se ilumina con el `FadeSeconds` de la instancia de `BP_HallLights_SC` en `V7_Hall` (3 s, valor de Beltrán), que escribe `MPC_Hall_SC.HallLight`.")
out.append("")
out.append("## 2. Las perillas de la Obra · `DA_Partitura_V7` (sin cambios)")
out.append("")
out.append("Descripción completa: [`docs/PARTITURA.md`](../PARTITURA.md). En la V7 cambia el **momento** en que se notan algunas, no su valor:")
out.append("")
out.append("- `Regreso_HallA`, `Regreso_VeloIni`, `Regreso_VeloFin`, `Regreso_PezA`: ahora son el final directo. Bajo el negro, el pawn salta a `StopCard` (`V7Final`), el negro se abre y ya estamos frente a los resultados.")
out.append("- `Salida_HallA`: el comienzo de la caminata al portal del final.")
out.append("- `Comp_Nado`, `Comp_Lejos`: en SHARE, el alma nada hasta el portal del final.")
out.append("")
tabla(P_OBRA, out)
out.append("## 3. Lo que NO está en la Partitura (y dónde vive)")
out.append("")
out.append("- **Los ritmos internos del Hall** (`IntroHold`, `JourneyTime`, `EnterTime`, `OutTime`, `Pace*`, `VOAir`, `AccelTime`, `BrakeTime`, cortafuegos `FW_*`): valores de instancia de `BP_HallDirectorV7_SC` en `V7_Hall`. Los copié de la instancia de Beltrán en TK-10.")
out.append("- **Dónde pasa cada cosa:** los TargetPoints de cada celda (`sc<K>_*`); en `V7_Hall`, `hall_portal`, `hall_portal_walk`, `hall_portal_final`, `hall_portal_final_walk` (y `hall2_umbral` desde TK-13). Se mueven en el viewport.")
out.append("- **El color del blanco:** `BlancoV7` de `BP_ObraV7_SC` (#FFF6EA, lineal 1,0 / 0,92 / 0,82). Es un color, no un tiempo.")
out.append("")
p = os.path.join(ROOT, "docs", "obra-v7", "PARTITURA-V7.md")
open(p, "w", encoding="utf-8").write("\n".join(out) + "\n")
print("escrito", p, len(P_OBRA), "+", len(P_V7), "perillas")
