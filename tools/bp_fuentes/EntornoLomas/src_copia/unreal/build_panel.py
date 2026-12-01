# -*- coding: utf-8 -*-
"""build_panel.py - BP_LomasPanel_SC (H7). Copia de tools/alma_lab/unreal/build_panel.py.
  python build_panel.py spec -> Saved/ClaudeScripts/EntornoLomas/spec_panel.json (bp_builder)
  python build_panel.py dsl  -> Saved/ClaudeScripts/EntornoLomas/panel_dsl.json + g_panel_<grafo>.dsl"""
import json, os, re, sys
AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)
import build_bps
import build_director as BD
BP = "/Game/SoulCharger/EntornoLomas/Blueprints/BP_LomasPanel_SC"
F, I, BO = "float", "int", "bool"
DIR = "obj:/Game/SoulCharger/EntornoLomas/Blueprints/BP_EntornoLomas_SC.BP_EntornoLomas_SC_C"
RIG = "obj:/SC_Sequencer/Blueprints/BP_SeqRig_SC.BP_SeqRig_SC_C"
BTN = "obj:/Game/SoulCharger/Shared/Results/Blueprints/BP_ShareButton_SC.BP_ShareButton_SC_C"
VARS = [("Director", DIR, "1-Panel", True, False), ("Rig", RIG, "1-Panel", True, False), ("Btns", BTN, "1-Panel", True, True),
        ("StartDelay", F, "1-Panel", True, False), ("BtnFwd", F, "1-Panel", True, False), ("BtnDown", F, "1-Panel", True, False),
        ("BtnStep", F, "1-Panel", True, False),
        ("bStarted", BO, "Z-Estado", False, False), ("LastPressN", I, "Z-Estado", False, False), ("HoverIdx", I, "Z-Estado", False, False),
        ("ActIdx", I, "Z-Estado", False, False), ("MorphMode", I, "Z-Estado", False, False), ("bTmpHov", BO, "Z-Estado", False, False)]
FUNCS = [("PanelTick", [("Dt", F, True)])] + [(n, []) for n in "PanelStart PanelHover PanelClick PanelDo".split()]
if __name__ == "__main__":
    what = sys.argv[1] if len(sys.argv) > 1 else "spec"
    if what == "spec":
        json.dump({"bp": BP, "vars": VARS, "funcs": FUNCS}, open(os.path.join(build_bps.SAL, "spec_panel.json"), "w", encoding="utf-8"))
        print(len(VARS), "vars", len(FUNCS), "funcs")
    else:
        BD.CAT.clear()
        BD.CAT.update({n: c for n, t, c, ed, arr in VARS})
        src = open(os.path.join(AQUI, "panel_src.dsl"), encoding="utf-8").read()
        blocks, cur = {}, None
        for line in src.splitlines():
            m = re.match(r";;@\s*(\S+)", line)
            if m:
                cur = m.group(1); blocks[cur] = []; continue
            if cur is not None:
                blocks[cur].append(line)
        out = {n: "\n".join(BD.ser(BD.expand(f)) for f in BD.parse(BD.tok("\n".join(l)))) for n, l in blocks.items()}
        json.dump(out, open(os.path.join(build_bps.SAL, "panel_dsl.json"), "w", encoding="utf-8"), indent=1)
        print({k: len(v) for k, v in out.items()})
