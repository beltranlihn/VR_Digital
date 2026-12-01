"""lado_a_lado.py (agente Unreal, CORRECCIONES-1): capturas -game de la Obra original y de la V6 en el mismo momento.
Uso: python lado_a_lado.py  -> caps/CORR1_obra_*.png, caps/CORR1_v6_*.png y caps/CORR1_lado_a_lado.jpg
No guarda nada en el proyecto: son procesos -game aparte (el editor puede seguir abierto)."""
import os, subprocess, time
from PIL import Image, ImageGrab, ImageDraw
ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), *(['..'] * 6)))
UP = os.path.join(ROOT, 'VR_Test', 'VR_Test.uproject')
ED = r"C:\Program Files\Epic Games\UE_5.8\Engine\Binaries\Win64\UnrealEditor.exe"
OUT = os.path.join(ROOT, 'VR_Test', 'Saved', 'ClaudeScripts', 'ObraV6', 'out')
CAPS = os.path.join(ROOT, 'VR_Test', 'Saved', 'ClaudeScripts', 'ObraV6', 'caps')
X, Y, W, H = 0, 40, 960, 540

def corrida(nombre, mapa, args, marca, offs, tope=150):
    log = os.path.join(OUT, 'lal_%s.log' % nombre)
    if os.path.exists(log): os.remove(log)
    p = subprocess.Popen([ED, UP, mapa, '-game', '-nohmd', '-windowed', '-ResX=%d' % W, '-ResY=%d' % H, '-WinX=%d' % X, '-WinY=%d' % Y,
                          '-log', '-nosplash', '-unattended', '-abslog=' + log] + args)
    t0 = time.time(); tm = None; hechas = []
    try:
        while time.time() - t0 < tope:
            time.sleep(0.25)
            try: txt = open(log, encoding='utf-8', errors='ignore').read()
            except OSError: continue
            if tm is None and marca in txt: tm = time.time()
            if tm is not None:
                for i, o in enumerate(offs):
                    if i not in hechas and time.time() - tm >= o:
                        f = os.path.join(CAPS, 'CORR1_%s_%d.png' % (nombre, i))
                        ImageGrab.grab(bbox=(X + 8, Y + 31, X + 8 + W, Y + 31 + H), all_screens=True).save(f); hechas.append(i)
                if len(hechas) == len(offs): break
    finally:
        subprocess.call(['taskkill', '/PID', str(p.pid), '/T', '/F'], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    print(nombre, 'marca' if tm else 'SIN MARCA', hechas)
    time.sleep(3)

if __name__ == '__main__':
    import sys
    quien = sys.argv[1:] or ['obra_velo', 'v6_velo', 'obra_viaje', 'v6_viaje']
    O = '/Game/SoulCharger/Obra/L_SoulCharger_Obra'; V = '/Game/SoulCharger/ObraV6/L_SoulCharger_V6'
    if 'obra_velo' in quien: corrida('obra_velo', O, ['-ObraSmoke', '-ObraStart=20'], 'OBRA CONFIG', [5.5, 7.0, 8.5, 10.0])
    if 'v6_velo' in quien: corrida('v6_velo', V, ['-V6Start=1', '-V6Auto'], 'V6 TITULO fijo', [1.0, 2.0, 3.5, 5.0])
    if 'obra_viaje' in quien: corrida('obra_viaje', O, ['-ObraSmoke', '-ObraStart=61'], 'OBRA: regreso - el anillo se va', [2.0, 5.0, 8.0])
    if 'v6_viaje' in quien: corrida('v6_viaje', V, ['-V6Start=5', '-V6Auto', '-ExecCmds=t.MaxFPS 72'], 'V6 VIAJE inicio', [3.0, 5.5, 8.0, 12.0])
