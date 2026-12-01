# -*- coding: utf-8 -*-
"""build_panel.py - BP_AlmaLabPanel_SC (2026-11-21). Mismo flujo que build_almalab.py:
  python build_panel.py spec  -> Saved/ClaudeScripts/AlmaLab/panel_spec.json (bp_builder)
  python build_panel.py dsl   -> Saved/ClaudeScripts/AlmaLab/panel_dsl.json (writer_mcp), con panel_ids_raw.json del editor
"""
import json, os, re, sys
AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)
import build_almalab as B
BP = "/Game/SoulCharger/AlmaLab/Blueprints/BP_AlmaLabPanel_SC"
F, I, BO = "float", "int", "bool"
ALMA = "obj:/Game/SoulCharger/AlmaLab/Blueprints/BP_AlmaLab_SC.BP_AlmaLab_SC_C"
RIG = "obj:/SC_Sequencer/Blueprints/BP_SeqRig_SC.BP_SeqRig_SC_C"
BTN = "obj:/Game/SoulCharger/Shared/Results/Blueprints/BP_ShareButton_SC.BP_ShareButton_SC_C"
VARS = [("Alma", ALMA, "1-Panel", True, False), ("Rig", RIG, "1-Panel", True, False), ("Btns", BTN, "1-Panel", True, True),
        ("StartDelay", F, "1-Panel", True, False), ("BtnFwd", F, "1-Panel", True, False), ("BtnDown", F, "1-Panel", True, False), ("BtnStep", F, "1-Panel", True, False),
        ("bDemo", BO, "H-Test", True, False), ("DemoTimes", F, "H-Test", True, True), ("DemoActs", I, "H-Test", True, True), ("DemoShots", F, "H-Test", True, True),
        ("bStarted", BO, "Z-Estado", False, False), ("LastPressN", I, "Z-Estado", False, False), ("HoverIdx", I, "Z-Estado", False, False),
        ("ActIdx", I, "Z-Estado", False, False), ("DemoStep", I, "Z-Estado", False, False), ("DemoT", F, "Z-Estado", False, False),
        ("bTmpHov", BO, "Z-Estado", False, False), ("ShotStep", I, "Z-Estado", False, False)]
FUNCS = [("PanelTick", [("Dt", F, True)])] + [(n, []) for n in "PanelStart PanelHover PanelClick PanelDo PanelDemo PanelShots".split()]
if __name__ == "__main__":
    what = sys.argv[1] if len(sys.argv) > 1 else "spec"
    if what == "spec":
        json.dump({"bp": BP, "vars": VARS, "funcs": FUNCS}, open(os.path.join(B.SAL, "panel_spec.json"), "w", encoding="utf-8"))
        print(len(VARS), "vars", len(FUNCS), "funcs")
    else:
        raw = json.load(open(os.path.join(B.SAL, "panel_ids_raw.json"), encoding="utf-8"))
        low = {x.lower(): x for x in raw}
        get, set_ = {}, {}
        for n, t, cat, ed, arr in VARS:
            key = n[1:] if (n.startswith("b") and n[1:2].isupper()) else n
            for pre, d in (("Get", get), ("Set", set_)):
                hit = [low[c.lower()] for c in ("Variables|%s|%s%s" % (cat, pre, key), "Variables|%s|%s%s" % (cat, pre, n)) if c.lower() in low]
                if not hit:
                    sys.exit("falta " + pre + n)
                d[key] = "(" + hit[0] + ")" if pre == "Get" else hit[0]
        ids = {"get": get, "set": set_}
        src = open(os.path.join(AQUI, "panel_src.dsl"), encoding="utf-8").read()
        blocks, cur = {}, None
        for line in src.splitlines():
            m = re.match(r";;@\s*(\S+)", line)
            if m:
                cur = m.group(1); blocks[cur] = []; continue
            if cur is not None:
                blocks[cur].append(line)
        codes = {n: "\n".join(B.ser(B.expand(f, ids)) for f in B.parse(B.tok("\n".join(l)))) for n, l in blocks.items()}
        evg = codes.pop("EventGraph")
        json.dump({"bp": BP + ".BP_AlmaLabPanel_SC", "order": list(codes), "codes": codes, "evg": evg},
                  open(os.path.join(B.SAL, "panel_dsl.json"), "w", encoding="utf-8"), indent=1)
        print(", ".join("%s %d" % (n, len(c)) for n, c in codes.items()))
