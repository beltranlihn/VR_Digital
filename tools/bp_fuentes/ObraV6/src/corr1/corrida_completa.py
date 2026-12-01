# corrida completa de L_SoulCharger_V6 en -game: -V6Auto -V6Speed=3 -V6Smoke (corta en V6 END); cuenta errores de Blueprint
import os, re, subprocess, time
R = r"C:\Users\beltr\Desktop\Alma Digital Studio\Projects\VR Unreal"
log = os.path.join(R, r"VR_Test\Saved\ClaudeScripts\ObraV6\out\corr1_completa.log")
if os.path.exists(log): os.remove(log)
p = subprocess.Popen([r"C:\Program Files\Epic Games\UE_5.8\Engine\Binaries\Win64\UnrealEditor.exe", os.path.join(R, r"VR_Test\VR_Test.uproject"),
                      "/Game/SoulCharger/ObraV6/L_SoulCharger_V6", "-game", "-nohmd", "-windowed", "-ResX=960", "-ResY=540", "-log", "-nosplash",
                      "-unattended", "-V6Auto", "-V6Speed=3", "-V6Smoke", "-abslog=" + log])
t0 = time.time(); fin = False
while time.time() - t0 < 1200:
    time.sleep(5)
    try: txt = open(log, encoding="utf-8", errors="ignore").read()
    except OSError: continue
    if "V6 END" in txt: fin = True; time.sleep(3); break
    if p.poll() is not None: break
subprocess.call(["taskkill", "/PID", str(p.pid), "/T", "/F"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
txt = open(log, encoding="utf-8", errors="ignore").read()
ERR = re.compile(r"Accessed None|Blueprint Runtime Error|Infinite loop|LogScript: Error|Script Msg:|Attempted to access", re.I)
errs = [l for l in txt.splitlines() if ERR.search(l)]
f = re.findall(r"V6 FASE (\d+) K=(-?\d+)", txt)
print("END", fin, "min", round((time.time() - t0) / 60, 1), "marcas", len(f), "errores", len(errs))
print(" ".join("%s/%s" % x for x in f))
for l in errs[:5]: print(l[-200:])
for l in txt.splitlines():
    if "V6 VIAJE fin" in l: print(l[-160:])
