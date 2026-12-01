# KEEP con el mismo layout que T_Share_Text (generador de la demo: tools/bp_fuentes/Demo/gen_text.py, importado tal cual)
import sys, os
sys.path.insert(0, r"C:/Users/beltr/Desktop/Alma Digital Studio/Projects/VR Unreal/tools/bp_fuentes/Demo")
os.chdir(r"C:/Users/beltr/Desktop/Alma Digital Studio/Projects/VR Unreal/VR_Test/Saved/ClaudeScripts/ShareButton")
import gen_text as G
err, size, track, g = G.fit(); print("ajuste SHARE", err, size, track, g)
im = G.render("KEEP", size, track)
out = r"C:/Users/beltr/Desktop/Alma Digital Studio/Projects/VR Unreal/VR_Test/Saved/ClaudeScripts/ObraV6/src/b2u/keep/T_V6Keep_Text.png"
im.save(out); print(out, im.getbbox(), im.size)
