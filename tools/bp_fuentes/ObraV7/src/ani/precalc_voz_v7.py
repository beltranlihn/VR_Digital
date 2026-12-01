# -*- coding: utf-8 -*-
"""precalc_voz_v7.py (ANI, V7-012) - rasgos de voz de TODAS las voces que Alma dice en la Obra, para BP_AlmaV7_SC.

No reimplementa nada: importa leer / analizar / asset_de de tools/alma_lab/unreal/precalc_voz.py (el mismo analisis de
audio.js) y solo cambia QUE clips entran y DONDE se escribe:
  - entran los VO_*.wav de Obra/Audio, Hall/Audio y Mechanics/Breath/Audio (VO_12c/f1/f2 los dice Alma por StageSay),
    mas los 4 SFX de Alma Lab (entrada, salida, viaje, entrada al reves), que la piel usa para el empuje sfxDrive;
  - NO entran V6_01..03 (son voces de la V6: no deben cocinarse en el APK de la V7) ni los FX_* placeholder (no son voz);
  - la salida va a VR_Test/Saved/ClaudeScripts/ObraV7/out/ani/voz_rasgos_v7.json (no pisa la del laboratorio).
Los wav no se tocan (memoria voces-elevenlabs-sin-proceso).
Uso: python VR_Test/Saved/ClaudeScripts/ObraV7/src/ani/precalc_voz_v7.py
"""
import importlib.util
import json
import os

AQUI = os.path.dirname(os.path.abspath(__file__))
RAIZ = os.path.abspath(os.path.join(AQUI, "..", "..", "..", "..", "..", ".."))
SRC = os.path.join(RAIZ, "tools", "alma_lab", "unreal", "precalc_voz.py")
spec = importlib.util.spec_from_file_location("precalc_voz", SRC)
pv = importlib.util.module_from_spec(spec)
spec.loader.exec_module(pv)

CONT = os.path.join(RAIZ, "VR_Test", "Content", "SoulCharger")
CARPETAS = [os.path.join(CONT, "Hall", "Audio"),
            os.path.join(CONT, "Obra", "Audio"),
            os.path.join(CONT, "Mechanics", "Breath", "Audio")]
SFX = [os.path.join(pv.SFX, n + ".wav") for n in
       ("Alma_In_Bloom_t1", "Alma_Out_Exhale_t1", "Alma_Move_Glide_t1", "Alma_In_ExhaleRev_t1")]
SALIDA = os.path.join(RAIZ, "VR_Test", "Saved", "ClaudeScripts", "ObraV7", "out", "ani", "voz_rasgos_v7.json")


def main():
    rutas = []
    for c in CARPETAS:
        rutas += sorted(os.path.join(c, f) for f in os.listdir(c)
                        if f.lower().endswith(".wav") and f.upper().startswith("VO_"))
    rutas += SFX
    clips, data, resumen = [], [], []
    for ruta in rutas:
        cid = os.path.splitext(os.path.basename(ruta))[0]
        x, dur = pv.leer(ruta)
        frames, d = pv.analizar(x, dur)
        clips.append({"id": cid, "asset": pv.asset_de(ruta), "start": len(data) // 4, "frames": frames,
                      "dur": round(dur, 3)})
        data += d
        rms = max(d[0::4]) if d else 0.0
        resumen.append("%-22s %6.2f s  %4d cuadros  rms max %.3f" % (cid, dur, frames, rms))
    json.dump({"rate": pv.RATE, "clips": clips, "data": data}, open(SALIDA, "w"))
    txt = SALIDA.replace(".json", "_resumen.txt")
    with open(txt, "w", encoding="utf-8") as f:
        f.write("\n".join(resumen) + "\n")
        f.write("TOTAL %d clips, %d cuadros, %d floats\n" % (len(clips), len(data) // 4, len(data)))
    print("escrito", SALIDA, len(clips), "clips", len(data), "floats")


if __name__ == "__main__":
    main()
