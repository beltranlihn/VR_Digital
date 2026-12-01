# -*- coding: utf-8 -*-
"""importar_fx.py (ANI, TK-33) - copia los 6 wav de Beltran, BYTE A BYTE (sin procesar), a Content/SoulCharger/ObraV7/Audio/Objetos/
con nombre SC; el auto-import del editor crea los SoundWave (gotcha 434). Correr SOLO con turno (el editor importa al ver los archivos).
  python importar_fx.py --dry   -> lista origen, destino, formato y hash; no copia
  python importar_fx.py         -> copia y verifica el hash
"""
import hashlib, json, os, shutil, sys, wave
SRC = os.path.join(os.path.expanduser("~"), "Desktop", "Soul Charger - Modelos nuevos", "FX")
DST = os.path.join(os.path.expanduser("~"), "Desktop", "Alma Digital Studio", "Projects", "VR Unreal", "VR_Test", "Content",
                   "SoulCharger", "ObraV7", "Audio", "Objetos")
MAPA = [("BreathSensorIn.wav", "BreathSensorIn_SC"), ("BreathSensorOut.wav", "BreathSensorOut_SC"),
        ("MotionControllerIn.wav", "MotionControllerIn_SC"), ("MotionControlerOut.wav", "MotionControllerOut_SC"),
        ("PaletteIn.wav", "PaletteIn_SC"), ("PaletteOut.wav", "PaletteOut_SC")]
def h(p):
    return hashlib.sha1(open(p, "rb").read()).hexdigest()[:12]
def main():
    dry = "--dry" in sys.argv
    out = []
    for s, n in MAPA:
        sp, dp = os.path.join(SRC, s), os.path.join(DST, n + ".wav")
        w = wave.open(sp)
        info = {"origen": s, "asset": "/Game/SoulCharger/ObraV7/Audio/Objetos/%s.%s" % (n, n), "canales": w.getnchannels(),
                "bits": w.getsampwidth() * 8, "hz": w.getframerate(), "dur_s": round(w.getnframes() / w.getframerate(), 3),
                "sha1": h(sp), "existe_destino": os.path.exists(dp)}
        if not dry:
            os.makedirs(DST, exist_ok=True)
            shutil.copyfile(sp, dp)
            info["copiado_igual"] = h(dp) == info["sha1"]
        out.append(info)
    print(json.dumps(out, indent=1))
if __name__ == "__main__":
    main()
