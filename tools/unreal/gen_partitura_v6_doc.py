"""gen_partitura_v6_doc.py - escribe docs/obra-v6/PARTITURA-V6.md desde partitura_v6_def.py (copia adaptada de
gen_partitura_doc.py, la de la Obra).

  python tools/unreal/gen_partitura_v6_doc.py

Los valores que muestra son los de CREACION del asset. El valor vigente es el de DA_Partitura_V6 en el
editor: si alguien lo cambio alli, este documento muestra el original (la columna dice "valor inicial").
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from partitura_v6_def import P

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
out = []
out.append("# Partitura de Soul Charger V6 · `DA_Partitura_V6`")
out.append("")
out.append("> Generado por `tools/unreal/gen_partitura_v6_doc.py` desde `tools/unreal/partitura_v6_def.py`. No editar a mano.")
out.append("")
out.append("**Qué es:** el único lugar donde viven los tiempos narrativos de la V6 (transiciones, Alma, instrucciones, el pedido de")
out.append("cierre de cada etapa, la carga, el final, los resultados, los créditos). La leen el director `BP_ObraV6_SC` y los guiones")
out.append("de etapa (`BP_Stage<Etapa>_V6_SC`) al arrancar. Es una clase propia (`BP_PartituraV6_SC`): no comparte filas con la")
out.append("Partitura de la Obra (`DA_Partitura_Obra`).")
out.append("")
out.append("**Cómo se ajusta:** en el editor, abrir `/Game/SoulCharger/ObraV6/Partitura/DA_Partitura_V6` (doble clic), cambiar el")
out.append("número, **guardar**. No hace falta tocar ningún Blueprint. Después: `python tools/unreal/smoke_obra_v6.py` y probar en el visor.")
out.append("")
out.append("**Unidades:** segundos del reloj del director (`PT` = tiempo dentro de la fase actual), salvo `Entering_Ciclos` (un conteo).")
out.append("Las perillas *por etapa* son 5 números en orden: Entering, Recognizing, Loving, Attracting, Surrounding. `Loving_Tut`,")
out.append("`Surr_Tut` y `Res_Voz63_Cues` son arreglos de su propio largo (pasos de un tutorial o marcas de un clip).")
out.append("")
out.append("**En el DSL** los guiones bajos desaparecen: `Carga_Dur` se lee `Class|BPPartituraV6SC|GetCargaDur` sobre el DA.")
out.append("")
cat = None
for (n, t, v, c, d) in P:
    if c != cat:
        cat = c
        out.append("## %s" % c)
        out.append("")
        out.append("| Perilla | Valor inicial | Qué hace |")
        out.append("|---|---|---|")
    vs = ("[" + ", ".join(("%g" % x).replace(".", ",") for x in v) + "]") if isinstance(v, list) else ("%g" % v).replace(".", ",")
    out.append("| `%s` | %s | %s |" % (n, vs, d))
    nxt = P[P.index((n, t, v, c, d)) + 1][3] if P.index((n, t, v, c, d)) + 1 < len(P) else None
    if nxt != c:
        out.append("")
out.append("## Lo que NO está en la Partitura (y dónde vive)")
out.append("")
out.append("- **Dónde pasa cada cosa** (asiento, Alma, la carga, el título): los TargetPoints `v6_start`, `sc<K>_alma_in`, `sc<K>_alma_side`,")
out.append("  `sc<K>_charge`, `sc<K>_title` de cada celda `V6_*`; en el persistente `V6LeadTP`, `V6SketchTP`, `V6SoulRestTP`; en")
out.append("  `V6_Surrounding`, `v6_sketch_home`. Se mueven en el viewport.")
out.append("- **El color del velo de cada etapa**: `VeilTop`/`VeilHor` de la instancia de `BP_ObraV6_SC`.")
out.append("- **Los tiempos internos de cada mecánica** (fases del pacer, `ApproachTime`, coda del hang, `HoldTime` de la presentación):")
out.append("  perillas de su instancia en la celda, como en la Obra.")
out.append("- **La duración de cada voz**: la marca su clip (`GetDuration`); ninguna animación dura lo que dura un sonido.")
out.append("")
open(os.path.join(ROOT, "docs", "obra-v6", "PARTITURA-V6.md"), "w", encoding="utf-8").write("\n".join(out) + "\n")
print("docs/obra-v6/PARTITURA-V6.md: %d perillas" % len(P))
