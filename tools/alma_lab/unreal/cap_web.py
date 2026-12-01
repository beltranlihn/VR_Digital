# cap_web.py - capturas del Alma Lab web con el estado exportado por Beltran (+ matte.js de TestAlma.json), para el lado a lado.
# Uso: python -m http.server no sirve (hace falta no-cache): python .claude/serve_nocache.py 8771 .  y despues
#      python tools/alma_lab/unreal/cap_web.py  -> VR_Test/Saved/ClaudeScripts/AlmaLab/cap/web_<estado>.png
import json, os, time
from playwright.sync_api import sync_playwright
R = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
OUT = os.path.join(R, "VR_Test", "Saved", "ClaudeScripts", "AlmaLab", "cap")
st = json.load(open(os.path.join(R, "web", "alma-lab", "presets", "alma-lab-settings_Beltran_2026-11-21.json"), encoding="utf-8"))
ta = json.load(open(os.path.join(R, "web", "alma-lab", "presets", "TestAlma.json"), encoding="utf-8"))["preset"]
for k in ("rough", "normalSoft", "shadowLift", "velvet", "grain", "grainScale"):
    st["P"][1][k] = ta[k]
with sync_playwright() as p:
    b = p.chromium.launch(channel="chrome", headless=False, args=["--enable-unsafe-webgpu", "--autoplay-policy=no-user-gesture-required", "--window-position=-2400,0"])
    pg = b.new_page(viewport={"width": 1280, "height": 800})
    pg.goto("http://localhost:8771/web/alma-lab/")
    pg.evaluate("s => localStorage.setItem('almaLab.v2', JSON.stringify(s))", st)
    pg.reload()
    time.sleep(4)
    print(pg.evaluate("() => ({gpu: !!navigator.gpu, sel: window.almaLab && window.almaLab.state.sel})"))
    pg.mouse.click(640, 400)
    def shot(n): pg.screenshot(path=os.path.join(OUT, "web_%s.png" % n)); print(n)
    time.sleep(1.5); shot("idle")
    pg.keyboard.press("Space"); time.sleep(2.0); shot("speak2"); time.sleep(1.6); shot("speak36")
    time.sleep(5); pg.keyboard.press("d"); time.sleep(0.9); shot("disappear")
    time.sleep(2.5); pg.keyboard.press("a"); time.sleep(0.9); shot("appear")
    time.sleep(3); pg.keyboard.press("m"); time.sleep(1.2); shot("move")
    b.close()
