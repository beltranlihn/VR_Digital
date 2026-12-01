# -*- coding: utf-8 -*-
"""gen_labels.py - placas de texto de los botones del panel (H7). Usa render()/fit() de tools/bp_fuentes/Demo/gen_text.py tal cual
(mismo layout que T_Share_Text, Avenir Book, mayusculas espaciadas). Si un texto no entra, se achica el cuerpo.
Salida: Saved/ClaudeScripts/EntornoLomas/labels/T_Lomas_<Nombre>_Text.png"""
import os, sys
DEMO = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "bp_fuentes", "Demo"))
CWD = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "VR_Test", "Saved", "ClaudeScripts", "Demo"))   # gen_text lee ../ShareButton/T_Share_Text.png
OUT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "VR_Test", "Saved", "ClaudeScripts", "EntornoLomas", "labels"))
sys.path.insert(0, DEMO)
os.makedirs(CWD, exist_ok=True)
os.chdir(CWD)
import gen_text as G
LABELS = [("PALETTE 1", "Pal1"), ("PALETTE 2", "Pal2"), ("PALETTE 3", "Pal3"), ("PALETTE 4", "Pal4"), ("MORPH", "Morph"), ("ATMOS", "Atmos")]
if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    err, size, track, g = G.fit()
    for txt, nm in LABELS:
        s, t = size, track
        while True:
            im = G.render(txt, s, t)
            bb = im.getbbox()
            if bb[2] - bb[0] <= 1700 or s < 60:
                break
            s, t = s - 6, max(0, t - 3)
        im.save(os.path.join(OUT, "T_Lomas_%s_Text.png" % nm))
        print(nm, s, t, bb)
