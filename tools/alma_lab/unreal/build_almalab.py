# -*- coding: utf-8 -*-
"""build_almalab.py - BP_AlmaLab_SC: variables, funciones y grafos (2026-11-21).

  python build_almalab.py spec   -> Saved/ClaudeScripts/AlmaLab/almalab_spec.json (lo lee bp_builder, copia de AttractWorlds)
  python build_almalab.py dsl    -> expande almalab_src.dsl con los ids reales de las variables (almalab_ids.json, que escribe
                                    el script de consulta del editor) -> Saved/ClaudeScripts/AlmaLab/almalab_dsl.json (lo lee el writer)
  python build_almalab.py defaults -> Saved/ClaudeScripts/AlmaLab/almalab_defaults.json (valores del preset para el CDO)

Las perillas llevan el NOMBRE EXACTO del preset (web/alma-lab/presets/alma-lab-settings_Beltran_2026-11-21.json, P[1] y G).
"""
import json
import os
import re
import sys

AQUI = os.path.dirname(os.path.abspath(__file__))
RAIZ = os.path.abspath(os.path.join(AQUI, "..", "..", ".."))
SAL = os.path.join(RAIZ, "VR_Test", "Saved", "ClaudeScripts", "AlmaLab")
BP = "/Game/SoulCharger/AlmaLab/Blueprints/BP_AlmaLab_SC"
F, LC, V, I, B = "float", "LinearColor", "Vector", "int", "bool"
SND = "obj:/Script/Engine.SoundBase"
AC = "obj:/Script/Engine.AudioComponent"


def k(cat, names, t=F, ed=True, arr=False):
    return [(n, t, cat, ed, arr) for n in names.split()]


VARS = (k("1-Forma", "size shapeAmp shapeFreq shapeSpeed detail warp seed floatAmt floatSpeed rotAmt rotSpeed")
        + k("2-Luz", "lightAz lightEl wrap midPos termPos termWidth termStr cavity rimPow rimStr ambAmt sheen dither")
        + k("2-Luz", "rough normalSoft shadowLift velvet grain grainScale")
        + k("2-Luz", "cLight cMid cShadow cTerm cRim cAmbTop cAmbBot", LC)
        + k("3-Voz", "react speedBoost voiceTint voiceRim rippleAmp rippleSpeed rippleWidth rippleDecay frontBulge bodySwell shiver shiverFreq")
        + k("3-Voz", "cVoice", LC)
        + k("4-Motas", "moteCount moteSize moteAlpha moteVoice moteSpeed moteSpread") + k("4-Motas", "cMote cMote2", LC)
        + k("5-Movimiento", "stretchGain stretchMax lagAmt springFreq springDamp exciteAmt inDur outDur moveDur")
        + k("6-Audio", "attack release gain highGain onsetThresh onsetGap master voVol sfxVol sfxDrive sfxInVol sfxOutVol sfxMoveVol")
        + k("6-Audio", "vo sfxIn sfxOut sfxMove sfxInRev", SND) + k("6-Audio", "sfxInRevVol")
        + k("5-Movimiento", "inStyle", "string")
        + k("7-Puntos", "points", V, True, True) + k("7-Puntos", "pointScales", F, True, True)
        + k("7-Puntos", "bAnchorToHead bStartPresent", B)
        + k("H-Test", "bPerfSpeak bPerfMove bPerfHidden", B)
        + k("8-Datos", "featSounds", SND, False, True) + k("8-Datos", "featStart featFrames", I, False, True)
        + k("8-Datos", "featData", F, False, True)
        + k("Z-Estado", "ShapeT Clock PtT FloatT Env Fast Slow High SfxEnv LastOnset VoT VoFade VoFadeRate SfxT SfxGain TaskT PScale "
                        "S0 S1 K KV LagA LagV Scale Excite Lift Presence PerfT TmpRms TmpTgt TmpHb TmpRise TmpA TmpR TmpX TmpSp TmpS TmpMs", F, False)
        + k("Z-Estado", "VoIdx SfxIdx RipHead Task NextTask PointIdx TmpK TmpN", I, False)
        + k("Z-Estado", "Pos From To Prev SDir LDir VdirW", V, False)
        + k("Z-Estado", "bPresent bAnchored bInRev bOutCurve", B, False) + k("Z-Estado", "TmpXe", F, False)
        + k("Z-Estado", "RipAge RipStr RipOx RipOy RipAmp", F, False, True)
        + k("Z-Estado", "VoComp", AC, False))

D = [("Dt", F, True)]
FUNCS = ([(n, []) for n in "LabCmdLine LabBoot LabPushStatic LabAnchor LabClipEnd LabFinish LabQueued LabPlace LabRipA GoAppear GoDisappear GoMove "
                           "Appear Disappear MoveNext Speak StopVoice".split()]
         + [(n, D) for n in "LabTick LabAudio LabAnim LabMotion LabRipples LabPerf".split()]
         + [("LabSpawn", [("Str", F, True)]), ("LabPlaySfx", [("Snd", SND, True), ("Vol", F, True)])])
ORDER = [n for n, _ in FUNCS] + ["UserConstructionScript"]


def preset():
    d = json.load(open(os.path.join(RAIZ, "web", "alma-lab", "presets", "alma-lab-settings_Beltran_2026-11-21.json"), encoding="utf-8"))
    P = d["P"][1] if isinstance(d["P"], list) else d["P"]["1"]
    return P, d["G"], d.get("vo", "V6_03"), d["S"]


# los 6 puntos del web (POINTS de schema.js), relativos al asiento (0, 1,2, 0) m -> cm de Unreal (X adelante, Y derecha, Z arriba)
POINTS = [("front", [0, 1.25, -2.2], 1.0), ("left", [-1.15, 1.35, -2.05], 0.85), ("right", [1.15, 1.35, -2.05], 0.85),
          ("high", [0, 2.05, -2.6], 0.9), ("close", [0, 1.17, -1.3], 0.6), ("side", [-3.0, 1.4, -1.4], 0.6)]


# matte.js (2026-11-21, sesion Mesh 3D): no estan en el export de Beltran; salen de presets/TestAlma.json
MATE = {k_: v_ for k_, v_ in json.load(open(os.path.join(RAIZ, "web", "alma-lab", "presets", "TestAlma.json"), encoding="utf-8"))["preset"].items()
        if k_ in ("rough", "normalSoft", "shadowLift", "velvet", "grain", "grainScale")}


def defaults():
    P, G, vo, S = preset()
    out = {}
    for n, t, cat, ed, arr in VARS:
        if cat in ("Z-Estado", "8-Datos"):
            continue
        key = n
        if n in P:
            val = P[n]
        elif n in MATE:
            val = MATE[n]
        elif n in G:
            val = G[n]
        else:
            continue
        if t == LC:
            val = {"r": val[0], "g": val[1], "b": val[2], "a": 1.0}
        out[key] = val
    out["vo"] = {"refPath": "/Game/SoulCharger/ObraV6/Audio/VO/%s.%s" % (vo, vo)}
    snd = lambda i: {"refPath": "/Game/SoulCharger/AlmaLab/Audio/%s.%s" % (i, i)}
    out["sfxIn"], out["sfxInVol"] = snd(S["in:bloom"]["id"]), S["in:bloom"]["vol"]
    out["sfxOut"], out["sfxOutVol"] = snd(S["out:exhale"]["id"]), S["out:exhale"]["vol"]
    out["sfxMove"], out["sfxMoveVol"] = snd(S["move:glide"]["id"]), S["move:glide"]["vol"]
    out["inDur"], out["outDur"], out["moveDur"] = G["inDur"], G["outDur"], G["moveDur"]
    # 11-21 (Beltran en el visor): entrada = el Exhale al reves (x 1 -> 0, outDur), con su sonido al reves. "bloom" vuelve a Bloom.
    out["inStyle"] = "exhale_rev"
    out["sfxInRev"], out["sfxInRevVol"] = snd("Alma_In_ExhaleRev_t1"), S["out:exhale"]["vol"]
    # motas a la mitad y mas transparentes (Beltran, visor 11-21)
    out["moteSize"], out["moteAlpha"] = 0.00425, 0.3
    out["points"] = [{"x": -p[2] * 100.0, "y": p[0] * 100.0, "z": (p[1] - 1.2) * 100.0} for _, p, _ in POINTS]
    out["pointScales"] = [s for _, _, s in POINTS]
    out["bAnchorToHead"] = True
    out["bStartPresent"] = True
    return out


# ---------------------------------------------------------------- s-expresiones
def tok(s):
    s = re.sub(r";[^\n]*", "", s)
    return re.findall(r':?"[^"]*"|[^\s()"]+\([^\s()]*\)|\(|\)|[^\s()"]+', s)


def parse(ts):
    out, st = [], [[]]
    for t in ts:
        if t == "(":
            st.append([])
        elif t == ")":
            x = st.pop()
            st[-1].append(x)
        else:
            st[-1].append(t)
    return st[0]


def ser(x):
    return x if isinstance(x, str) else "(" + " ".join(ser(e) for e in x) + ")"


def expand(x, ids):
    if isinstance(x, str):
        return x
    if not x:
        return x
    h = x[0]
    a = [expand(e, ids) for e in x[1:]]
    if h == "G":
        return ids["get"][a[0]]
    if h == "S":
        return [ids["set"][a[0]]] + a[1:]
    if h == "AR":
        return ["Utilities|Array|Get(acopy)", ids["get"][a[0]]] + a[1:]
    if h == "WR":
        return ["Utilities|Array|SetArrayElem", ids["get"][a[0]]] + a[1:]
    if h == "MLC":
        return ["Utilities|Struct|MakeLinearColor"] + a
    if h == "SETC":
        return ["Rendering|Material|SetColorParameterValueonMaterials"] + a
    if h == "SS":
        A, Bv, X = a
        t = ["Math|Float|Clamp(Float)", ["/", ["-", X, A], ["-", Bv, A]]]
        return ["*", ["*", t, t], ["-", "3.0", ["*", "2.0", t]]]
    if h == "FOL":
        c, g, at, rl, dt = a
        tau = ["Math|Float|Max(Float)", ["select", [">", g, c], at, rl], "0.0001"]
        return ["+", c, ["*", ["-", g, c], ["-", "1.0", ["Math|Float|Exp", ["neg", ["/", dt, tau]]]]]]
    if h == "FEAT":
        i, t, kk = a
        i0 = ["Math|Integer|Max(Integer)", i, "0"]
        n = ["Utilities|Array|Get(acopy)", ids["get"]["featFrames"], i0]
        st = ["Utilities|Array|Get(acopy)", ids["get"]["featStart"], i0]
        f = ["Math|Integer|Clamp(Integer)", ["Math|Float|Truncate", ["*", t, "60.0"]], "0", ["-", n, "1"]]
        v = ["Utilities|Array|Get(acopy)", ids["get"]["featData"], ["+", ["*", "4", ["+", st, f]], kk]]
        return ["select", ["<", i, "0"], "0.0", v]
    return [h] + a


def fix(tree):
    # ids["get"][n] es "(Variables|Cat|GetX)": al partir por espacios queda ['(Variables|Cat|GetX)'] -> normalizar
    if isinstance(tree, str):
        return tree
    if len(tree) == 1 and isinstance(tree[0], str) and tree[0].startswith("(") and tree[0].endswith(")"):
        return tree[0]
    return [fix(e) for e in tree]


def idmap():
    """almalab_ids_raw.json (find_node_types por categoria, lo escribe el editor) -> getter/setter reales de cada variable"""
    raw = json.load(open(os.path.join(SAL, "almalab_ids_raw.json"), encoding="utf-8"))
    low = {x.lower(): x for x in raw}
    get, set_, miss = {}, {}, []
    for n, t, cat, ed, arr in VARS:
        key = n[1:] if (n.startswith("b") and n[1:2].isupper()) else n
        for pre, d in (("Get", get), ("Set", set_)):
            hit = None
            for c in ("Variables|%s|%s%s" % (cat, pre, key), "Variables|%s|%s%s" % (cat, pre, n)):
                if c.lower() in low:
                    hit = low[c.lower()]
                    break
            if hit:
                d[key] = "(" + hit + ")" if pre == "Get" else hit
            else:
                miss.append(pre + n)
    for comp in ("Body", "Motes"):
        get[comp] = "(Variables|Default|Get%s)" % comp
    if miss:
        sys.exit("faltan ids: %s" % miss[:10])
    return {"get": get, "set": set_}


def dsl():
    ids = idmap()
    src = open(os.path.join(AQUI, "almalab_src.dsl"), encoding="utf-8").read()
    blocks, cur = {}, None
    for line in src.splitlines():
        m = re.match(r";;@\s*(\S+)", line)
        if m:
            cur = m.group(1)
            blocks[cur] = []
            continue
        if cur is not None:
            blocks[cur].append(line)
    codes = {}
    for name, lines in blocks.items():
        forms = parse(tok("\n".join(lines)))
        codes[name] = "\n".join(ser(expand(f, ids)) for f in forms)
        for bad in ("(G ", "(S ", "(AR ", "(WR ", "(SS ", "(FOL ", "(FEAT ", "(MLC ", "(SETC "):
            if bad in codes[name]:
                sys.exit("sin expandir %s en %s" % (bad, name))
    evg = codes.pop("EventGraph")
    out = {"bp": BP + "." + BP.split("/")[-1], "order": [n for n in ORDER if n in codes], "codes": codes, "evg": evg}
    json.dump(out, open(os.path.join(SAL, "almalab_dsl.json"), "w", encoding="utf-8"), indent=1)
    for n, c in codes.items():
        open(os.path.join(SAL, "g_" + n + ".dsl"), "w", encoding="utf-8").write(c)
    print(len(codes), "grafos +EventGraph:", ", ".join("%s %d" % (n, len(c)) for n, c in codes.items()))


if __name__ == "__main__":
    os.makedirs(SAL, exist_ok=True)
    what = sys.argv[1] if len(sys.argv) > 1 else "spec"
    if what == "spec":
        json.dump({"bp": BP, "vars": VARS, "funcs": FUNCS}, open(os.path.join(SAL, "almalab_spec.json"), "w", encoding="utf-8"))
        print(len(VARS), "vars", len(FUNCS), "funcs")
    elif what == "dsl":
        dsl()
    elif what == "defaults":
        d = defaults()
        json.dump(d, open(os.path.join(SAL, "almalab_defaults.json"), "w", encoding="utf-8"), indent=1)
        print(len(d), "valores")
