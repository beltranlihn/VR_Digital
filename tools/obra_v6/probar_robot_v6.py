"""probar_robot_v6.py - prueba el robot de la V6 SIN visor: dos procesos -game de L_SoulCharger_V6.

  python tools/obra_v6/probar_robot_v6.py                 # emisor a Speed 3 con bAuto, receptor -MirrorRole=2
  python tools/obra_v6/probar_robot_v6.py --minutos 12 --speed 3 --capturas

  - EMISOR (hace de Quest): -nohmd -MirrorRole=1 -MirrorIP=127.0.0.1 -V6Auto -V6Speed=N (ventana a la izquierda)
  - RECEPTOR (el robot):    -nohmd -MirrorRole=2 -MirrorMyIP=127.0.0.1 (ventana a la derecha)
Compara la secuencia de marcas "V6 FASE n K=k" de los dos logs, cuenta los errores de Blueprint del robot y, con --capturas,
saca una foto de la ventana del robot 8 s despues de cada "V6 FASE 6 K=k" (y de la fase 13) del robot.
Sale con 1 si el robot no llego a V6 END o tuvo errores. Se puede correr con el editor abierto (son otros procesos).
Ojo: si la app del sensor (Muse Integration) esta abierta, escucha en 127.0.0.1:9000 y se come los mensajes.
"""
import argparse, os, re, subprocess, sys, time

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
UPROJECT = os.path.join(ROOT, "VR_Test", "VR_Test.uproject")
EDITOR = os.environ.get("UE_EDITOR", r"C:\Program Files\Epic Games\UE_5.8\Engine\Binaries\Win64\UnrealEditor.exe")
MAP = "/Game/SoulCharger/ObraV6/L_SoulCharger_V6"
OUT = os.path.join(ROOT, "VR_Test", "Saved", "ClaudeScripts", "ObraV6", "out")
CAPS = os.path.join(ROOT, "VR_Test", "Saved", "ClaudeScripts", "ObraV6", "caps")
ERR = re.compile(r"Accessed None|Blueprint Runtime Error|Infinite loop|LogScript: Error|Script Msg:|Attempted to access", re.I)
FASE = re.compile(r"V6 FASE (\d+) K=(-?\d+)")


def leer(p):
    try:
        return open(p, encoding="utf-8", errors="ignore").read().splitlines()
    except OSError:
        return []


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--minutos", type=float, default=13)
    ap.add_argument("--speed", type=float, default=3)
    ap.add_argument("--capturas", action="store_true")
    a = ap.parse_args()
    tag = time.strftime("%H%M%S")
    le, lr = os.path.join(OUT, "robot_emisor_%s.log" % tag), os.path.join(OUT, "robot_receptor_%s.log" % tag)
    base = [EDITOR, UPROJECT, MAP, "-game", "-nohmd", "-windowed", "-ResX=960", "-ResY=540", "-log", "-nosplash", "-unattended"]
    em = subprocess.Popen(base + ["-abslog=" + le, "-WinX=0", "-WinY=40", "-MirrorRole=1", "-MirrorIP=127.0.0.1", "-V6Auto", "-V6Speed=%g" % a.speed])
    time.sleep(4)
    rx = subprocess.Popen(base + ["-abslog=" + lr, "-WinX=980", "-WinY=40", "-MirrorRole=2", "-MirrorMyIP=127.0.0.1"])
    t0, hechas, fin = time.time(), set(), None
    try:
        while time.time() - t0 < a.minutos * 60:
            time.sleep(2)
            r = leer(lr)
            if any("V6 END" in l for l in r):
                fin = time.time() - t0
                time.sleep(3)
                break
            if a.capturas:
                for l in r:
                    m = FASE.search(l)
                    if m and (m.group(1) == "6" or m.group(1) == "13"):
                        key = m.group(1) + "_" + m.group(2)
                        if key not in hechas:
                            hechas.add(key)
                            time.sleep(8)
                            try:
                                from PIL import ImageGrab
                                ImageGrab.grab(bbox=(980, 40, 980 + 960, 40 + 580), all_screens=True).save(
                                    os.path.join(CAPS, "ROBOT_f%s.png" % key))
                            except Exception as e:
                                print("captura fallo:", e)
    finally:
        for p in (em, rx):
            try:
                subprocess.call(["taskkill", "/PID", str(p.pid), "/T", "/F"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            except Exception:
                pass
    se = [FASE.search(l).groups() for l in leer(le) if FASE.search(l)]
    sr = [FASE.search(l).groups() for l in leer(lr) if FASE.search(l)]
    errs = [l for l in leer(lr) if ERR.search(l)]
    print("emisor  : %d marcas, END=%s" % (len(se), any("V6 END" in l for l in leer(le))))
    print("receptor: %d marcas, END=%s (%s s)" % (len(sr), fin is not None, int(fin) if fin else "-"))
    print("receptor:", " ".join("%s/%s" % x for x in sr))
    ded = lambda s: [x for i, x in enumerate(s) if i == 0 or s[i - 1] != x]
    falta = [x for x in ded(se) if x not in sr]
    print("marcas del emisor que el robot no tuvo:", falta[:20])
    print("errores de Blueprint del robot:", len(errs))
    for l in errs[:8]:
        print("  ", l[-170:])
    print("logs:", le, lr)
    sys.exit(0 if fin is not None and not errs else 1)


if __name__ == "__main__":
    main()
