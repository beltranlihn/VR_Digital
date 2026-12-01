# -*- coding: utf-8 -*-
"""plan_v7_mat.py - MAT, Soul Charger V7 (V7-009). Genera el PLAN (JSON) de los materiales nuevos de la V7, uno por paquete:
  out/mat/plan_familia.json  MPC_V7Mate_SC (las perillas del modelo mate, un solo lugar para todos los objetos)
  out/mat/plan_sensor.json   M_Sensor4_SC, M_Sensor4Waves_SC
  out/mat/plan_mando.json    M_Mando2_SC + MI_Mando2_SC
  out/mat/plan_paleta.json   M_PaletteTerr4_SC
  out/mat/plan_contenedor.json  M_Contenedor_SC, M_ContenedorCarga_SC, M_ContenedorTop_SC, M_ContenedorCargaTop_SC,
                                M_HUD2_SC, M_HUD2Carga_SC, M_HUD2Lamina_SC
  out/mat/plan_hall2.json    M_Hall2_Luz_SC (+4 MI), M_Hall2_Color_SC (+4 MI), M_Hall2_LineaLuz_SC, MI_Hall2_Vidrio_SC
Lo lee apply_v7_mat.py dentro de Unreal (AssetTools.read_file). Patron de la skill: plan_sc_materials.py -> apply_sc_materials.py.
Las recetas salen de VR_Test/Saved/ClaudeScripts/ParaImportar/<Paquete>/LEEME.md; los nombres de CONTRATO (los que un BP de
hoy ya escribe) estan marcados en cada HLSL y en docs/obra-v7/estudio/notas/MAT.md.
Uso: python plan_v7_mat.py   (no necesita Unreal)
"""
import json
import os

AQUI = os.path.dirname(os.path.abspath(__file__))
HL = os.path.join(AQUI, "hlsl")
OUT = os.path.abspath(os.path.join(AQUI, "..", "..", "out", "mat"))
V7 = "/Game/SoulCharger/ObraV7/"
MATD = V7 + "Materials/"
MOD = V7 + "Modelos/"               # carpetas de importacion de MEC (V7-101): confirmar en el turno con MODE='check'
MPC_V7 = MATD + "MPC_V7Mate_SC"
MPC_HALL = "/Game/SoulCharger/Hall/Materials/MPC_Hall_SC"      # se LEE, no se modifica (contrato del Hall de hoy)
MPC_HUD = "/SC_Base/Materials/MPC_HUD_SC"                      # se LEE: CurveR, la curva del HUD de hoy


def code(*names):
    return "\n".join(open(os.path.join(HL, n), encoding="utf-8").read() for n in names)


def lin(h):
    """#RRGGBB sRGB -> lineal (lo que espera un VectorParameter; el Quest codifica sRGB por hardware)."""
    h = h.lstrip("#")
    c = [int(h[i:i + 2], 16) / 255.0 for i in (0, 2, 4)]
    return [round(x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4, 6) for x in c]


def S(n, d, g):
    return {"name": n, "kind": "scalar", "default": d, "group": g}


def Vv(n, d, g):
    d = list(d)
    return {"name": n, "kind": "vector", "default": d + [1.0] * (4 - len(d)), "group": g}


def P(n, pin=""):
    return {"kind": "param", "param": n, "pin": pin}


def TX(n, pin):
    return {"kind": "tex", "param": n, "pin": pin}


def N(desc, pin=""):
    return {"kind": "node", "desc": desc, "pin": pin}


def TEX(n, default, sampler, uv, g):
    return {"name": n, "default": default, "sampler": sampler, "uv": uv, "group": g}


# --- nodos auxiliares (se crean una vez por material, se reconocen por su Desc) ---
def H(desc, cls, props=None):
    return {"desc": desc, "cls": cls, "props": props or {}}


NV = H("NWS", "MaterialExpressionVertexNormalWS")
CV = H("CV", "MaterialExpressionCameraVectorWS")
PX = H("PXP", "MaterialExpressionScreenPosition")
LP = H("LP", "MaterialExpressionLocalPosition")
UVn = lambda k: H("UV%d" % k, "MaterialExpressionTextureCoordinate", {"CoordinateIndex": k})
TANW = H("N_TW", "MaterialExpressionTransform", {"TransformSourceType": "TRANSFORMSOURCE_Tangent", "TransformType": "TRANSFORM_World"})
L2W = lambda d: H(d, "MaterialExpressionTransform", {"TransformSourceType": "TRANSFORMSOURCE_Local", "TransformType": "TRANSFORM_World"})
# Custom Primitive Data 0 = un ScalarParameter con bUseCustomPrimitiveData (en 5.8 no hay expresion propia). El BP lo
# escribe con SetCustomPrimitiveDataFloat(comp, 0, v), como hoy en los nidos del HUD.
CPD_OFFX = {"name": "PieceOffX", "kind": "scalar", "default": 0.0, "group": "6 - Curva", "props": {"bUseCustomPrimitiveData": True, "PrimitiveDataIndex": 0}}
C3Y = H("C_Y", "MaterialExpressionConstant3Vector", {"Constant": {"r": 0.0, "g": 1.0, "b": 0.0, "a": 0.0}})
TIME = lambda d, per: H(d, "MaterialExpressionTime", {"bOverride_Period": True, "Period": per} if per else {})
MPCN = lambda d, coll, p: H(d, "MaterialExpressionCollectionParameter", {"Collection": {"refPath": coll + "." + coll.rsplit("/", 1)[1]}, "ParameterName": p})

FAMILIA = ["Luz", "Sombra", "AmbTop", "AmbBot", "Borde", "BordeColor", "Salida"]
FAM_NODES = [MPCN("F_" + n, MPC_V7, n) for n in FAMILIA]
FAM_IN = [(n, N("F_" + n)) for n in FAMILIA]

FULL = "MFPM_Full_MaterialExpressionOnly"
OPACO = {"shadingModel": "MSM_Unlit", "blendMode": "BLEND_Opaque", "twoSided": False, "floatPrecisionMode": FULL}
SKEL = {"bUsedWithSkeletalMesh": True}
MORPH = {"bUsedWithSkeletalMesh": True, "bUsedWithMorphTargets": True}
ADIT2 = {"shadingModel": "MSM_Unlit", "blendMode": "BLEND_Additive", "twoSided": True, "floatPrecisionMode": FULL,
         "bUseTranslucencyVertexFog": False}
TRANS = {"shadingModel": "MSM_Unlit", "blendMode": "BLEND_Translucent", "twoSided": False, "floatPrecisionMode": FULL,
         "bUseTranslucencyVertexFog": False}
TOP = dict(TRANS, bDisableDepthTest=True)          # "por delante de todo", como MI_ChargeRing_FrameHUD/LightHUD_SC


def custom(desc, body, inputs, extra_heads=("V7Lib.hlsl",)):
    return {"desc": desc, "outputType": "CMOT_Float3", "additionalOutputs": [],
            "code": code(*(list(extra_heads) + [body])), "inputs": [{"name": n, "src": s} for n, s in inputs]}


def mat(path, flags, params, nodes, customs, outputs, textures=None, links=None):
    return {"material": path, "flags": flags, "params": params, "textures": textures or [], "nodes": nodes,
            "customs": customs, "links": links or [], "outputs": outputs}


def mi(path, parent, scalars=None, vectors=None, textures=None):
    return {"path": path, "parent": parent, "scalars": scalars or {},
            "vectors": {k: list(v) + [1.0] * (4 - len(v)) for k, v in (vectors or {}).items()}, "textures": textures or {}}


LUZ_FAM = lin("A9C1FF")          # la luz de la familia (sensor, paleta, mando)
FLASHC = [1.0, 0.72, 0.45]       # FlashColor de M_SCObject_SC (aparicion 'luz primero')

# ---------------------------------------------------------------- familia
# Valores de partida = Alma Lab (presets/alma-lab-settings_Beltran_2026-11-21.json P[1] + matte.js de TestAlma.json):
# misma direccion de luz que Alma (azimut -69) pero mas alta (55 en vez de 28) porque los objetos se miran desde arriba.
import math
az, el = math.radians(-69.0), math.radians(55.0)
LDIR = [round(-math.cos(az) * math.cos(el), 4), round(math.sin(az) * math.cos(el), 4), round(math.sin(el), 4)]
FAM_VALS = {
    "Luz": LDIR + [0.25],                    # (dir mundo, wrap 0,25 de Alma)
    "Sombra": [0.9, 0.2, 0.9, 0.25],         # (rough 0,9 · shadowLift 0,2 · key · amb)
    "AmbTop": [0.6584, 0.7758, 1.0, 1.0],    # cAmbTop de Alma
    "AmbBot": [0.1878, 0.2270, 0.6308, 1.0], # cAmbBot de Alma
    "Borde": [4.05, 0.32, 1.0, 0.0],         # (rimPow, rimStr, velvet) de Alma
    "BordeColor": [0.7157, 0.8308, 1.0, 1.0],# cRim de Alma
    "Salida": [0.85, 0.35, 1.0, 0.035],      # (knee, hot, dither, grain 0,035 de matte.js)
}
familia = {"mpcs": [{"path": MPC_V7, "vectors": [{"name": k, "default": v} for k, v in FAM_VALS.items()]}],
           "materials": [], "instances": [], "assign": {}}

# ---------------------------------------------------------------- sensor
SB = MOD + "SensorBio/"
MS = MATD + "SensorBio/"
sens_tex = [TEX("BCTex", SB + "T_Sensor4_BC", "SAMPLERTYPE_Color", 0, "0 - Texturas"),
            TEX("NTex", SB + "T_Sensor4_N", "SAMPLERTYPE_Normal", 0, "0 - Texturas"),
            TEX("MTex", SB + "T_Sensor4_M", "SAMPLERTYPE_LinearColor", 0, "0 - Texturas")]
sensor_body = mat(MS + "M_Sensor4_SC", dict(OPACO, **SKEL),
                  [S("ArmadoT", 1.5, "1 - Armado"), S("Intensity", 5.0, "2 - Luz"), Vv("Color", LUZ_FAM, "2 - Luz"),
                   S("AppearGlow", 1.0, "3 - Aparicion"), S("Flash", 0.0, "3 - Aparicion"), Vv("FlashColor", FLASHC, "3 - Aparicion"),
                   S("Exposure", 1.0, "4 - Ajuste")],
                  [UVn(0), TANW, CV, PX] + FAM_NODES,
                  [custom("Sensor4PS", "Sensor4PS.hlsl",
                          [("N", N("N_TW")), ("V", N("CV")), ("Px", N("PXP", "PixelPosition")), ("BC", TX("BCTex", "RGB")),
                           ("MG", TX("MTex", "G"))] + FAM_IN +
                          [(n, P(n, "RGB" if n in ("Color", "FlashColor") else "")) for n in
                           ("ArmadoT", "Intensity", "Color", "Flash", "FlashColor", "AppearGlow", "Exposure")])],
                  [{"from": {"kind": "custom", "desc": "Sensor4PS", "pin": ""}, "prop": "MP_EmissiveColor"}],
                  textures=sens_tex, links=[{"from": TX("NTex", "RGB"), "to": "N_TW", "pin": "None"}])
sensor_waves = mat(MS + "M_Sensor4Waves_SC", ADIT2,
                   [Vv("Color", lin("B4C8FF"), "1 - Ondas"), S("Intensity", 2.8, "1 - Ondas"), S("OndaOpacidad", 0.75, "1 - Ondas"),
                    S("Count", 6.0, "1 - Ondas"), S("Period", 1.1, "1 - Ondas"), S("Sigma", 0.012, "1 - Ondas"),
                    S("Active", 1.0, "2 - Estado"), S("AppearGlow", 1.0, "3 - Aparicion")],
                   [UVn(0), TIME("TIME66", 66.0)],
                   [custom("Sensor4WavesPS", "Sensor4WavesPS.hlsl",
                           [("UV", N("UV0")), ("T", N("TIME66"))] +
                           [(n, P(n, "RGB" if n == "Color" else "")) for n in
                            ("Color", "Intensity", "OndaOpacidad", "Active", "AppearGlow", "Count", "Period", "Sigma")], extra_heads=())],
                   [{"from": {"kind": "custom", "desc": "Sensor4WavesPS", "pin": ""}, "prop": "MP_EmissiveColor"}])
sensor = {"materials": [sensor_body, sensor_waves], "instances": [mi(MS + "MI_Sensor4_SC", MS + "M_Sensor4_SC")],
          "assign": {SB + "SK_Sensor4_SC": {"M_Sensor4_SC": MS + "MI_Sensor4_SC"},
                     SB + "SM_Sensor4_SC": {"M_Sensor4_SC": MS + "MI_Sensor4_SC"},
                     SB + "SM_Sensor4Waves_SC": {"M_Sensor4Waves_SC": MS + "M_Sensor4Waves_SC"}}}

# ---------------------------------------------------------------- mando
MB_ = MOD + "MandoV2/"
MM = MATD + "MandoV2/"
mando_body = mat(MM + "M_Mando2_SC", dict(OPACO, **SKEL),
                 [S("ArmadoT", 1.5, "1 - Armado"), Vv("ColorPincel", lin("C9876A"), "2 - Luz"), S("Pressed", 0.0, "3 - Gatillo"),
                  S("GatilloGlow", 0.25, "3 - Gatillo"), S("Exposure", 1.0, "4 - Ajuste"),
                  Vv("GatilloColor", lin("A8BFFD"), "3 - Gatillo"), S("GatilloTinte", 1.0, "3 - Gatillo")],
                 [UVn(0), TANW, CV, PX] + FAM_NODES,
                 [custom("Mando2PS", "Mando2PS.hlsl",
                         [("N", N("N_TW")), ("V", N("CV")), ("Px", N("PXP", "PixelPosition")), ("BC", TX("BCTex", "RGB")),
                          ("MR", TX("MTex", "R")), ("MG", TX("MTex", "G")), ("MB", TX("MTex", "B"))] + FAM_IN +
                         [(n, P(n, "RGB" if n in ("ColorPincel", "GatilloColor") else "")) for n in ("ArmadoT", "ColorPincel", "Pressed", "GatilloGlow", "Exposure", "GatilloColor", "GatilloTinte")])],
                 [{"from": {"kind": "custom", "desc": "Mando2PS", "pin": ""}, "prop": "MP_EmissiveColor"}],
                 textures=[TEX("BCTex", MB_ + "T_Mando2_BC", "SAMPLERTYPE_Color", 0, "0 - Texturas"),
                           TEX("NTex", MB_ + "T_Mando2_N", "SAMPLERTYPE_Normal", 0, "0 - Texturas"),
                           TEX("MTex", MB_ + "T_Mando2_M", "SAMPLERTYPE_LinearColor", 0, "0 - Texturas")],
                 links=[{"from": TX("NTex", "RGB"), "to": "N_TW", "pin": "None"}])
mando_slots = {"M_Mando2_SC": MM + "MI_Mando2_SC"}
mando = {"materials": [mando_body],
         "instances": [mi(MM + "MI_Mando2_SC", MM + "M_Mando2_SC", vectors={"ColorPincel": LUZ_FAM})],
         "assign": {MB_ + n: dict(mando_slots) for n in ("SK_Mando2_R_SC", "SK_Mando2_L_SC", "SM_Mando2_Cuerpo_R_SC", "SM_Mando2_Cuerpo_L_SC",
                                                         "SM_Mando2_Gatillo_R_SC", "SM_Mando2_Gatillo_L_SC", "SM_Mando2Perla_SC")}}

# ---------------------------------------------------------------- paleta
PD = MOD + "PaletaDibujo/"
MP_ = MATD + "PaletaDibujo/"
paleta_body = mat(MP_ + "M_PaletteTerr4_SC", dict(OPACO, **MORPH),
                  [S("ArmadoT", 1.5, "1 - Armado"), S("Tamano", 0.55, "2 - Estado"), S("ColorSel", 0.0, "2 - Estado"),
                   S("PincelSel", 0.0, "2 - Estado"), S("SelfGlow", 0.0, "2 - Estado"), Vv("CanalColor", LUZ_FAM, "3 - Luz"),
                   S("Flash", 0.0, "4 - Aparicion"), Vv("FlashColor", FLASHC, "4 - Aparicion"), S("Exposure", 1.0, "5 - Ajuste"),
                   S("LuzVista", 0.6, "5 - Ajuste")],
                  [UVn(0), UVn(1), TANW, NV, CV, PX, H("OPWS", "MaterialExpressionObjectPositionWS"),
                   H("WPOS", "MaterialExpressionWorldPosition"), H("COL_SUB", "MaterialExpressionSubtract"),
                   H("COL_MUL", "MaterialExpressionMultiply")] + FAM_NODES,
                  [custom("PaletteTerr4PS", "PaletteTerr4PS.hlsl",
                          [("Nm", N("N_TW")), ("Nv", N("NWS")), ("V", N("CV")), ("Px", N("PXP", "PixelPosition")),
                           ("BC", TX("BCTex", "RGB")), ("M", TX("MTex", "RGBA")), ("Id", N("UV1"))] + FAM_IN +
                          [(n, P(n, "RGB" if n in ("CanalColor", "FlashColor") else "")) for n in
                           ("ArmadoT", "Tamano", "ColorSel", "PincelSel", "SelfGlow", "Flash", "FlashColor", "CanalColor", "Exposure", "LuzVista")]),
                   dict(custom("PlatoOcultoVS", "PlatoOcultoVS.hlsl", [("Id", N("UV1")), ("ArmadoT", P("ArmadoT"))], extra_heads=()),
                        outputType="CMOT_Float1")],
                  [{"from": {"kind": "custom", "desc": "PaletteTerr4PS", "pin": ""}, "prop": "MP_EmissiveColor"},
                   {"from": N("COL_MUL"), "prop": "MP_WorldPositionOffset"}],
                  textures=[TEX("BCTex", PD + "T_PaletteTerr4_BC_Lila_SC", "SAMPLERTYPE_Color", 0, "0 - Texturas"),
                            TEX("NTex", PD + "T_PaletteTerr4_N", "SAMPLERTYPE_Normal", 0, "0 - Texturas"),
                            TEX("MTex", PD + "T_PaletteTerr4_M", "SAMPLERTYPE_LinearColor", 0, "0 - Texturas")],
                  links=[{"from": TX("NTex", "RGB"), "to": "N_TW", "pin": "None"},
                         {"from": N("OPWS"), "to": "COL_SUB", "pin": "A"}, {"from": N("WPOS"), "to": "COL_SUB", "pin": "B"},
                         {"from": N("COL_SUB"), "to": "COL_MUL", "pin": "A"},
                         {"from": {"kind": "custom", "desc": "PlatoOcultoVS", "pin": ""}, "to": "COL_MUL", "pin": "B"}])
paleta = {"materials": [paleta_body], "instances": [],
          "assign": {PD + "SK_PaletteTerr4_SC": {"M_PaletteTerr4_SC": MP_ + "M_PaletteTerr4_SC"},
                     **{PD + "SM_PaletteTerr4_%s_SC" % n: {"M_PaletteTerr4_SC": MP_ + "M_PaletteTerr4_SC"}
                        for n in ("Plate", "Color0", "Color1", "Color2", "Color3", "Brush0", "Brush1", "Brush2", "Brush3", "Erase", "ScaleKnob")}}}

# ---------------------------------------------------------------- Mind: el claro (ParaImportar/MindClaro, tanda 1, TK-51c)
# Los cuerpos HLSL son los de la sesion Mind (ParaImportar/MindClaro/hlsl), copiados tal cual a hlsl/: si Unreal da un
# error, se le reenvia tal cual. Perillas = LEEME §5 (colores en LINEAL). El BP escribe los efectivos (§4) cada cuadro.
MCL = MOD + "MindClaro/"
FULLX = "MFPM_Full"          # TK-52a/53c: todo el shader en 32 bits (el +64 del esqueleto y el empaquetado de 24 bits)
MMC = MATD + "MindClaro/"
CL_COL = [("ColShadow", [0.0075, 0.0060, 0.0273]), ("ColMid", [0.0331, 0.0222, 0.1022]), ("ColLit", [0.2122, 0.1221, 0.3185]),
          ("ColRim", [0.7231, 0.4678, 0.7011]), ("ColSSS", [0.5395, 0.2961, 0.5149])]
CL_LUZ = [("LightDistCm", 1600.0), ("LightSideCm", -80.0), ("LightUpCm", 200.0), ("LightFallCm", 1200.0), ("Wrap", 0.60), ("AmbTop", 0.07),
          ("AmbBot", 0.04), ("OccAmt", 0.9), ("ShadowAmt", 0.50), ("RimAmt", 1.40), ("RimPow", 2.6), ("SSSAmt", 0.40)]
CL_HAZE = [("HazeDark", [0.0075, 0.0065, 0.0296]), ("HazeFar", [0.0704, 0.0497, 0.1746]), ("HazeGlow", [0.4735, 0.3095, 0.5089])]
CL_FOG = [("FogStartCm", 450.0), ("FogDistCm", 3400.0), ("FogMax", 0.95), ("FogLow", 0.25), ("GlowAz", -4.0), ("GlowEl", 9.0),
          ("GlowPow", 11.0), ("GlowAmt", 0.9), ("GlowStretch", 0.45)]
CL_MOV = [("SwellAmt", 1.5), ("SwellSize", 1.0), ("StalkSway", 1.0), ("SwayAmtCm", 12.0)]
CL_AV = [("AdvanceCm", 0.0), ("PulseAmt", 0.6), ("PulseGapCm", 800.0), ("PulseWidthCm", 140.0), ("AdvancePulseCm", 0.0)]
CL_VAR = [("DitherAmt", 1.0)]
CL_FLOW = [("FlowMix", 0.6), ("FlowAmtCm", 15.0), ("FlowLambdaM", 6.0), ("FlowSpeed", 0.0), ("UseHeadCm", 0.0),
           ("FlowTimeK", 1.0), ("SwellAdv", 0.0), ("SmallHideR", 0.0),
           ("NeckR0", 0.15), ("NeckR1", 0.6), ("NeckThin0", 0.5), ("NeckThin1", 0.9)]   # TK-61b: morph con el tiempo mientras se desliza; TK-61c: SmallHideR   # TK-58 -> TK-60 (flujo corregido, apagado)
CL_SLIDE = [("SlideMix", 0.0), ("SlideLCm", 2400.0), ("FogFrontStartCm", 3200.0), ("FogFrontEndCm", 4000.0), ("FogBackStartCm", 1200.0), ("FogBackEndCm", 1800.0)]                                                                     # TK-60: tramos (L lo da ART)
CPD_SLIDEK = {"name": "SlideK", "kind": "scalar", "default": 1.0, "group": "7 - Tramos", "props": {"bUseCustomPrimitiveData": True, "PrimitiveDataIndex": 0}}
GLOW = ("GlowAz", "GlowEl", "GlowPow", "GlowAmt", "GlowStretch")
WPX = H("WP_X", "MaterialExpressionWorldPosition", {"WorldPositionShaderOffset": "WPT_ExcludeAllShaderOffsets"})
WPI = H("WP_I", "MaterialExpressionWorldPosition")
HEAD = H("HEAD", "MaterialExpressionObjectPositionWS")
CAMP = H("CAMP", "MaterialExpressionCameraPositionWS")
claro_params = ([Vv(n, v, "1 - Color") for n, v in CL_COL] + [S(n, v, "2 - Luz") for n, v in CL_LUZ] +
                [Vv(n, v, "3 - Bruma") for n, v in CL_HAZE] + [S(n, v, "3 - Bruma") for n, v in CL_FOG] +
                [S(n, v, "4 - Movimiento") for n, v in CL_MOV] + [Vv("Ph", [0.0, 0.0, 0.0, 0.0], "4 - Movimiento")] +
                [S(n, v, "5 - Avance") for n, v in CL_AV] + [S(n, v, "8 - Varios") for n, v in CL_VAR] +
                [S(n, v, "6 - Flujo") for n, v in CL_FLOW] + [S("FlowTone", 0.25, "6 - Flujo"), Vv("HeadCm", [0.0, 0.0, 0.0], "6 - Flujo")] +
                [S(n, v, "7 - Tramos") for n, v in CL_SLIDE] + [dict(CPD_SLIDEK)])
_cwpo = custom("ClaroWPO", "ClaroWPO.hlsl",
               [("WP", N("WP_X")), ("Head", N("HEAD")), ("NW", N("NWS")), ("UV1", N("UV1")), ("UV2", N("UV2")), ("UV3", N("UV3")),
                ("UV4", N("UV4")), ("AdvanceCm", P("AdvanceCm")), ("SwellAmt", P("SwellAmt")), ("SwellSize", P("SwellSize")),
                ("StalkSway", P("StalkSway")), ("Ph", P("Ph", "RGBA")), ("SwayAmtCm", P("SwayAmtCm"))] +
               [(n, P(n)) for n in ("FlowMix", "FlowAmtCm", "FlowLambdaM", "FlowSpeed")] + [("HeadCm", P("HeadCm", "RGB")), ("UseHeadCm", P("UseHeadCm"))] +
               [(n, P(n)) for n in ("SlideMix", "SlideLCm", "SlideK", "FlowTimeK", "SwellAdv", "SmallHideR", "NeckR0", "NeckR1", "NeckThin0", "NeckThin1")],
               extra_heads=())
_cwpo["additionalOutputs"] = [{"outputName": "NL", "outputType": "CMOT_Float3"}, {"outputName": "PXF", "outputType": "CMOT_Float2"}]
_cps = custom("ClaroPS", "ClaroPS.hlsl",
              [("WP", N("WP_I")), ("Head", N("HEAD")), ("Cam", N("CAMP")), ("NL", N("VI_NL", "PS")), ("PXF", N("VI_PX", "PS")),
               ("UV0", N("UV0")), ("UV1", N("UV1")), ("UV3", N("UV3")), ("UV4", N("UV4"))] +
              [(n, P(n, "RGB")) for n, v in CL_COL] + [(n, P(n)) for n, v in CL_LUZ] + [(n, P(n, "RGB")) for n, v in CL_HAZE] +
              [(n, P(n)) for n, v in CL_FOG] + [("HeadCm", P("HeadCm", "RGB")), ("UseHeadCm", P("UseHeadCm")), ("FlowTone", P("FlowTone"))] +
              [(n, P(n)) for n in ("SlideMix", "FogFrontStartCm", "FogFrontEndCm", "FogBackStartCm", "FogBackEndCm")] +
              [("AdvanceCm", P("AdvancePulseCm"))] + [(n, P(n)) for n, v in CL_AV if n not in ("AdvanceCm", "AdvancePulseCm")] +
              [("DitherAmt", P("DitherAmt"))], extra_heads=())
claro_m = mat(MMC + "M_MindClaro_SC", dict(OPACO, floatPrecisionMode=FULLX), claro_params,
              [UVn(0), UVn(1), UVn(2), UVn(3), UVn(4), NV, WPX, WPI, HEAD, CAMP,
               H("VI_NL", "MaterialExpressionVertexInterpolator"), H("VI_PX", "MaterialExpressionVertexInterpolator")],
              [_cwpo, _cps],
              [{"from": {"kind": "custom", "desc": "ClaroPS", "pin": ""}, "prop": "MP_EmissiveColor"},
               {"from": {"kind": "custom", "desc": "ClaroWPO", "pin": "return"}, "prop": "MP_WorldPositionOffset"}],
              links=[{"from": {"kind": "custom", "desc": "ClaroWPO", "pin": "NL"}, "to": "VI_NL", "pin": "VS"},
                     {"from": {"kind": "custom", "desc": "ClaroWPO", "pin": "PXF"}, "to": "VI_PX", "pin": "VS"}])
claro_sky = mat(MMC + "M_MindClaroSky_SC", dict(OPACO, twoSided=True, floatPrecisionMode=FULLX),
                [Vv(n, v, "3 - Bruma") for n, v in CL_HAZE] + [S(n, v, "3 - Bruma") for n, v in CL_FOG if n in GLOW] +
                [S("DitherAmt", 1.0, "8 - Varios")],
                [WPI, CAMP],
                [custom("ClaroSkyPS", "ClaroSkyPS.hlsl", [("WP", N("WP_I")), ("Cam", N("CAMP"))] + [(n, P(n, "RGB")) for n, v in CL_HAZE] +
                        [(n, P(n)) for n in GLOW] + [("DitherAmt", P("DitherAmt"))], extra_heads=())],
                [{"from": {"kind": "custom", "desc": "ClaroSkyPS", "pin": ""}, "prop": "MP_EmissiveColor"}])
# ---- la ameba (tanda 2, LEEME §9): cuerpos HLSL de Mind tal cual (AmebaSkeleton / AmebaWPO / AmebaPS / AmebaMotesWPO / AmebaMotesPS)
RT_AMEBA = MMC + "RT_AmebaSkeleton_SC"      # 89 x 15 RTF_RGBA32f, Nearest, Clamp, sin mips, sRGB no: se crea en el turno (duplicado de un RT)
def TEXOBJ(n, d, g):
    return {"name": n, "kind": "texobj", "default": d, "group": g, "sampler": "SAMPLERTYPE_LinearColor"}
AM_COL = [("ColorLight", [0.9173, 0.8867, 1.0]), ("ColorShadow", [0.0533, 0.0615, 0.2917])]
ameba_sk = mat(MMC + "M_AmebaSkeleton_SC", dict(OPACO, floatPrecisionMode=FULLX), [S("Activity", 0.0, "1 - Esqueleto"), S("ShapeClock", 40.0, "1 - Esqueleto"),
                                                  S("RowFlip", 0.0, "1 - Esqueleto")],
               [UVn(0)],
               [custom("AmebaSkeleton", "AmebaSkeleton.hlsl", [("UV", N("UV0")), ("Activity", P("Activity")), ("ShapeClock", P("ShapeClock")),
                                                               ("RowFlip", P("RowFlip"))], extra_heads=())],
               [{"from": {"kind": "custom", "desc": "AmebaSkeleton", "pin": ""}, "prop": "MP_EmissiveColor"}])
_awpo = custom("AmebaWPO", "AmebaWPO.hlsl", [("Tex", P("Esqueleto")), ("WP", N("WP_X")), ("Origin", N("HEAD")), ("UV0", N("UV0")),
                                             ("UV1", N("UV1")), ("UV2", N("UV2")), ("ScaleCm", P("ScaleCm"))], extra_heads=())
_awpo["additionalOutputs"] = [{"outputName": "NA", "outputType": "CMOT_Float3"}]
ameba_m = mat(MMC + "M_Ameba_SC", dict(OPACO, twoSided=True, floatPrecisionMode=FULLX),
              [TEXOBJ("Esqueleto", RT_AMEBA, "0 - Esqueleto"), S("ScaleCm", 14.0, "1 - Forma")] +
              [Vv(n, v, "2 - Color") for n, v in AM_COL] + [S("Brightness", 1.12, "2 - Color"), S("LightYaw", -54.0, "2 - Color"),
                                                         S("LightPitch", 45.0, "2 - Color")],
              [UVn(0), UVn(1), UVn(2), WPX, HEAD, H("VI_NA", "MaterialExpressionVertexInterpolator")],
              [_awpo,
               custom("AmebaPS", "AmebaPS.hlsl", [("NA", N("VI_NA", "PS"))] + [(n, P(n, "RGB")) for n, v in AM_COL] +
                      [(n, P(n)) for n in ("Brightness", "LightYaw", "LightPitch")], extra_heads=())],
              [{"from": {"kind": "custom", "desc": "AmebaPS", "pin": ""}, "prop": "MP_EmissiveColor"},
               {"from": {"kind": "custom", "desc": "AmebaWPO", "pin": "return"}, "prop": "MP_WorldPositionOffset"}],
              links=[{"from": {"kind": "custom", "desc": "AmebaWPO", "pin": "NA"}, "to": "VI_NA", "pin": "VS"}])
_mwpo = custom("AmebaMotesWPO", "AmebaMotesWPO.hlsl",
               [("Tex", P("Esqueleto")), ("WP", N("WP_X")), ("Origin", N("HEAD")), ("Cam", N("CAMP")), ("CamR", N("CAM_R")), ("CamU", N("CAM_U")),
                ("UV0", N("UV0")), ("UV1", N("UV1")), ("UV2", N("UV2")), ("UV3", N("UV3")), ("ScaleCm", P("ScaleCm")), ("Clock", P("Clock")),
                ("Amount", P("Amount")), ("SizeU", P("SizeU")), ("DistU", P("DistU")), ("Twinkle", P("Twinkle"))], extra_heads=())
_mwpo["additionalOutputs"] = [{"outputName": "MC", "outputType": "CMOT_Float3"}]
_mps = custom("AmebaMotesPS", "AmebaMotesPS.hlsl", [("MC", N("VI_MC", "PS")), ("ColorLight", P("ColorLight", "RGB")), ("Brightness", P("Brightness"))],
              extra_heads=())
_mps["outputType"] = "CMOT_Float4"
C3 = lambda d, v: H(d, "MaterialExpressionConstant3Vector", {"Constant": {"r": v[0], "g": v[1], "b": v[2], "a": 0.0}})
V2W = lambda d: H(d, "MaterialExpressionTransform", {"TransformSourceType": "TRANSFORMSOURCE_View", "TransformType": "TRANSFORM_World"})
MASK = lambda d, r, g, b, a: H(d, "MaterialExpressionComponentMask", {"R": r, "G": g, "B": b, "A": a})
motes_m = mat(MMC + "M_AmebaMotes_SC", dict(TRANS, twoSided=True, floatPrecisionMode=FULLX),
              [TEXOBJ("Esqueleto", RT_AMEBA, "0 - Esqueleto"), S("ScaleCm", 14.0, "1 - Forma"), S("Clock", 40.0, "1 - Forma"),
               S("Amount", 0.35, "3 - Motas"), S("SizeU", 0.03, "3 - Motas"), S("DistU", 0.06, "3 - Motas"), S("Twinkle", 0.6, "3 - Motas"),
               Vv("ColorLight", AM_COL[0][1], "2 - Color"), S("Brightness", 1.12, "2 - Color")],
              [UVn(0), UVn(1), UVn(2), UVn(3), WPX, HEAD, CAMP, C3("C_X1", [1.0, 0.0, 0.0]), C3("C_Y1", [0.0, 1.0, 0.0]),
               V2W("CAM_R"), V2W("CAM_U"), H("VI_MC", "MaterialExpressionVertexInterpolator"),
               MASK("M_RGB", True, True, True, False), MASK("M_A", False, False, False, True)],
              [_mwpo, _mps],
              [{"from": N("M_RGB"), "prop": "MP_EmissiveColor"}, {"from": N("M_A"), "prop": "MP_Opacity"},
               {"from": {"kind": "custom", "desc": "AmebaMotesWPO", "pin": "return"}, "prop": "MP_WorldPositionOffset"}],
              links=[{"from": N("C_X1"), "to": "CAM_R", "pin": "None"}, {"from": N("C_Y1"), "to": "CAM_U", "pin": "None"},
                     {"from": {"kind": "custom", "desc": "AmebaMotesWPO", "pin": "MC"}, "to": "VI_MC", "pin": "VS"},
                     {"from": {"kind": "custom", "desc": "AmebaMotesPS", "pin": ""}, "to": "M_RGB", "pin": "None"},
                     {"from": {"kind": "custom", "desc": "AmebaMotesPS", "pin": ""}, "to": "M_A", "pin": "None"}])
# variantes SIN arreglos locales (Mind, LEEME §9.10: sel[48] -> mascaras de bits; mismas entradas y salidas, CPU bit-identico).
# Para medir las dos en la Quest (gotcha 399). Por defecto (PC) siguen M_Ameba_SC / M_AmebaMotes_SC; el BP elige el material.
import copy as _cp
def _variante(m, path, viejo, nuevo, cuerpo):
    v = _cp.deepcopy(m)
    v["material"] = path
    for c in v["customs"]:
        if c["desc"] == viejo:
            c["desc"] = nuevo
            c["code"] = code(cuerpo)
    for l in v["links"] + v["outputs"]:
        f = l["from"]
        if f.get("kind") == "custom" and f.get("desc") == viejo:
            f["desc"] = nuevo
    return v
ameba_m_na = _variante(ameba_m, MMC + "M_Ameba_SC_NoArray", "AmebaWPO", "AmebaWPO_NoArray", "AmebaWPO_noarray.hlsl")
motes_m_na = _variante(motes_m, MMC + "M_AmebaMotes_SC_NoArray", "AmebaMotesWPO", "AmebaMotesWPO_NoArray", "AmebaMotesWPO_noarray.hlsl")
# ---- la ameba para el Quest (LEEME §10, tanda 3, TK-53c): la piel se hornea en un RT; el VS lee 2 texels por vertice
RT_SURF = [MMC + "RT_AmebaSurface%s_SC" % k for k in "ABC"]     # 256 x 128 RGBA32f, Nearest, Clamp, sin mips (tk53_ameba_quest.py)
T_ATTR = MCL + "T_AmebaAttrLite_SC"     # la de la malla LIGERA por defecto; con SM_AmebaQ_SC (completa) el BP pone T_AmebaAttr_SC
ameba_bake = mat(MMC + "M_AmebaBake_SC", dict(OPACO, floatPrecisionMode=FULLX),
                 [TEXOBJ("Esqueleto", RT_AMEBA, "0 - Esqueleto"), TEXOBJ("Attr", T_ATTR, "0 - Esqueleto"), S("Clock", 40.0, "1 - Estado")],
                 [],
                 [custom("AmebaBake", "AmebaBake.hlsl", [("Tex", P("Esqueleto")), ("Attr", P("Attr")), ("Clock", P("Clock"))], extra_heads=())],
                 [{"from": {"kind": "custom", "desc": "AmebaBake", "pin": ""}, "prop": "MP_EmissiveColor"}])
_qwpo = custom("AmebaQWPO", "AmebaQWPO.hlsl", [("SurfA", P("SurfA")), ("SurfB", P("SurfB")), ("Blend", P("Blend")), ("WP", N("WP_X")),
                                               ("Origin", N("HEAD")), ("UV0", N("UV0")), ("UV1", N("UV1")), ("ScaleCm", P("ScaleCm"))], extra_heads=())
_qwpo["additionalOutputs"] = [{"outputName": "NA", "outputType": "CMOT_Float3"}]
ameba_q = mat(MMC + "M_AmebaQ_SC", dict(OPACO, twoSided=True, floatPrecisionMode=FULLX),
              [TEXOBJ("SurfA", RT_SURF[0], "0 - Piel"), TEXOBJ("SurfB", RT_SURF[1], "0 - Piel"), S("Blend", 0.0, "0 - Piel"),
               S("ScaleCm", 14.0, "1 - Forma")] + [Vv(n, v, "2 - Color") for n, v in AM_COL] +
              [S("Brightness", 1.12, "2 - Color"), S("LightYaw", -54.0, "2 - Color"), S("LightPitch", 45.0, "2 - Color")],
              [UVn(0), UVn(1), WPX, HEAD, H("VI_NA", "MaterialExpressionVertexInterpolator")],
              [_qwpo,
               custom("AmebaPS", "AmebaPS.hlsl", [("NA", N("VI_NA", "PS"))] + [(n, P(n, "RGB")) for n, v in AM_COL] +
                      [(n, P(n)) for n in ("Brightness", "LightYaw", "LightPitch")], extra_heads=())],
              [{"from": {"kind": "custom", "desc": "AmebaPS", "pin": ""}, "prop": "MP_EmissiveColor"},
               {"from": {"kind": "custom", "desc": "AmebaQWPO", "pin": "return"}, "prop": "MP_WorldPositionOffset"}],
              links=[{"from": {"kind": "custom", "desc": "AmebaQWPO", "pin": "NA"}, "to": "VI_NA", "pin": "VS"}])
_qmwpo = custom("AmebaQMotesWPO", "AmebaQMotesWPO.hlsl",
                [("SurfA", P("SurfA")), ("SurfB", P("SurfB")), ("Blend", P("Blend")), ("WP", N("WP_X")), ("Origin", N("HEAD")), ("Cam", N("CAMP")),
                 ("CamR", N("CAM_R")), ("CamU", N("CAM_U")), ("UV0", N("UV0")), ("UV1", N("UV1")), ("UV2", N("UV2")), ("ScaleCm", P("ScaleCm")),
                 ("Clock", P("Clock")), ("Amount", P("Amount")), ("SizeU", P("SizeU")), ("DistU", P("DistU")), ("Twinkle", P("Twinkle"))], extra_heads=())
_qmwpo["additionalOutputs"] = [{"outputName": "MC", "outputType": "CMOT_Float3"}]
_qmps = custom("AmebaMotesPS", "AmebaMotesPS.hlsl", [("MC", N("VI_MC", "PS")), ("ColorLight", P("ColorLight", "RGB")), ("Brightness", P("Brightness"))],
               extra_heads=())
_qmps["outputType"] = "CMOT_Float4"
ameba_qmotes = mat(MMC + "M_AmebaQMotes_SC", dict(TRANS, twoSided=True, floatPrecisionMode=FULLX),
                   [TEXOBJ("SurfA", RT_SURF[0], "0 - Piel"), TEXOBJ("SurfB", RT_SURF[1], "0 - Piel"), S("Blend", 0.0, "0 - Piel"),
                    S("ScaleCm", 14.0, "1 - Forma"), S("Clock", 40.0, "1 - Forma"),
                    S("Amount", 0.35, "3 - Motas"), S("SizeU", 0.03, "3 - Motas"), S("DistU", 0.06, "3 - Motas"), S("Twinkle", 0.6, "3 - Motas"),
                    Vv("ColorLight", AM_COL[0][1], "2 - Color"), S("Brightness", 1.12, "2 - Color")],
                   [UVn(0), UVn(1), UVn(2), WPX, HEAD, CAMP, C3("C_X1", [1.0, 0.0, 0.0]), C3("C_Y1", [0.0, 1.0, 0.0]),
                    V2W("CAM_R"), V2W("CAM_U"), H("VI_MC", "MaterialExpressionVertexInterpolator"),
                    MASK("M_RGB", True, True, True, False), MASK("M_A", False, False, False, True)],
                   [_qmwpo, _qmps],
                   [{"from": N("M_RGB"), "prop": "MP_EmissiveColor"}, {"from": N("M_A"), "prop": "MP_Opacity"},
                    {"from": {"kind": "custom", "desc": "AmebaQMotesWPO", "pin": "return"}, "prop": "MP_WorldPositionOffset"}],
                   links=[{"from": N("C_X1"), "to": "CAM_R", "pin": "None"}, {"from": N("C_Y1"), "to": "CAM_U", "pin": "None"},
                          {"from": {"kind": "custom", "desc": "AmebaQMotesWPO", "pin": "MC"}, "to": "VI_MC", "pin": "VS"},
                          {"from": {"kind": "custom", "desc": "AmebaMotesPS", "pin": ""}, "to": "M_RGB", "pin": "None"},
                          {"from": {"kind": "custom", "desc": "AmebaMotesPS", "pin": ""}, "to": "M_A", "pin": "None"}])
amebaq = {"materials": [ameba_bake, ameba_q, ameba_qmotes], "instances": [], "assign": {}}   # nada se asigna: es de INT
ameba = {"materials": [ameba_sk, ameba_m, motes_m], "instances": [], "assign": {}}          # plan aparte: read_file admite <= 80 KB
ameba_na = {"materials": [ameba_m_na, motes_m_na], "instances": [], "assign": {}}
mindclaro = {"materials": [claro_m, claro_sky], "instances": [],
             "assign": {MCL + "SM_MindClaro_%s_SC" % n: {"M_MindClaro_SC": MMC + "M_MindClaro_SC"}
                        for n in ("Near", "NearBack", "Floor", "Mid", "Drops", "Far", "Shell")}}   # las mallas de la ameba las asigna INT (TK-51d / 53)   # slot real: confirmar con MODE='check'

# ---------------------------------------------------------------- Hang 2 "Neotone" (ParaImportar/Hang2, TK-50c)
import json as _json
_HG = _json.load(open(os.path.join(AQUI, "..", "..", "..", "ParaImportar", "Hang2", "piezas.json"), encoding="utf-8"))
_HV = _HG["material_boton"]["valores"]
_HC = _HG["material_boton"]["colores"]
HG = MOD + "Hang2/"         # carpeta de importacion: se confirma con MODE='check' en el turno
MHG = MATD + "Hang2/"
def CPDS(n, i, d):
    return {"name": n, "kind": "scalar", "default": d, "group": "0 - Por toque (CPD)", "props": {"bUseCustomPrimitiveData": True, "PrimitiveDataIndex": i}}
HG_CPD = [CPDS("Env", 0, 0.0), CPDS("Symp", 1, 0.0), CPDS("Press", 2, 0.0), CPDS("HitX", 3, 0.0), CPDS("HitY", 4, 1.0), CPDS("HitZ", 5, 0.0),
          CPDS("Rip0", 6, -1.0), CPDS("Rip1", 7, -1.0), CPDS("Rip2", 8, -1.0)]
import math as _m
_az, _el = _m.radians(_HV["lightAz"]), _m.radians(_HV["lightEl"])
_L = [_m.cos(_el) * _m.sin(_az), _m.cos(_el) * _m.cos(_az), _m.sin(_el)]      # lab (x, y arriba, z al jugador) -> Unreal (x, z, y)
def _boton_vals(b, i):
    ks = 6.0 / b["radio_esfera_cm"]
    return {"Geo": [b["nivel_piedra_unidad"], b["hz"] / 220.0, 0.0, i * 2.3 + 0.7],
            "Shape": [_HV["shapeAmp"] * ks, _HV["shapeFreq"], _HV["shapeSpeed"], _HV["detail"]],
            "Shape2": [_HV["warp"], _HV["react"], _HV["swell"] * ks, _HV["shiver"] * ks],
            "Shape3": [_HV["shiverFreq"], _HV["dent"] * ks, _HV["dentW"], _HV["normalSoft"]],
            "Va": [_HV["rippleAmp"] * ks, _HV["rippleSpeed"], _HV["rippleWidth"], _HV["rippleDecay"]],
            "CLight": b["color_luz"], "CMid": b["color_reposo"], "CGlow": b["color_nota"]}, \
           {"Radio": b["radio_esfera_cm"], "ShapeAmp": _HV["shapeAmp"] * ks}
_b0v, _b0s = _boton_vals(_HG["botones"][0], 0)
HG_VEC = [Vv(n, _b0v[n], "1 - Boton") for n in ("Geo", "Shape", "Shape2", "Shape3", "Va", "CLight", "CMid", "CGlow")] + \
         [Vv(n, _HC[k], "2 - Mate") for n, k in (("CShadow", "cShadow"), ("CTerm", "cTerm"), ("CRim", "cRim"), ("CAmbTop", "cAmbTop"),
                                                ("CAmbBot", "cAmbBot"), ("SGap", "sGap"))] + \
         [Vv("LightDir", _L + [_HV["wrap"]], "2 - Mate"), Vv("Ramp", [_HV["midPos"], _HV["termPos"], _HV["termWidth"], _HV["termStr"]], "2 - Mate"),
          Vv("Surf", [_HV["cavity"], _HV["rimPow"], _HV["rimStr"], _HV["ambAmt"]], "2 - Mate"),
          Vv("Mat", [_HV["rough"], _HV["shadowLift"], _HV["grain"], _HV["grainScale"]], "2 - Mate"),
          Vv("Misc", [_HV["innerLight"], _HV["rimGrow"], _HV["rippleLight"], _HV["velvet"]], "2 - Mate"),
          Vv("Chan", [_HV["chanRest"], _HV["chanGain"], _HV["restPale"], 0.0], "2 - Mate")]
HG_SCA = [S("Radio", _b0s["Radio"], "1 - Boton"), S("ShapeAmp", _b0s["ShapeAmp"], "1 - Boton")]
V4 = lambda n: P(n, "RGBA")
_bvs = custom("Hang2BotonVS", "Hang2BotonVS.hlsl",
              [("U1", N("UV1")), ("U2", N("UV2")), ("T", N("TIME")), ("Geo", V4("Geo")), ("Shape", V4("Shape")), ("Shape2", V4("Shape2")),
               ("Shape3", V4("Shape3")), ("Va", V4("Va")), ("Radio", P("Radio"))] +
              [(c["name"], P(c["name"])) for c in HG_CPD], extra_heads=())
_bvs["additionalOutputs"] = [{"outputName": "Nrm", "outputType": "CMOT_Float3"}, {"outputName": "Dv", "outputType": "CMOT_Float3"}]
_bps = custom("Hang2BotonPS", "Hang2BotonPS.hlsl",
              [("U1", N("UV1")), ("U2", N("UV2")), ("NW", N("NW_W")), ("Dv", N("VI_D", "PS")), ("V", N("CV")),
               ("Env", P("Env")), ("Symp", P("Symp")), ("Geo", V4("Geo")), ("ShapeAmp", P("ShapeAmp"))] +
              [(n, P(n, "RGB")) for n in ("CLight", "CMid", "CGlow", "CShadow", "CTerm", "CRim", "CAmbTop", "CAmbBot", "SGap")] +
              [(n, V4(n)) for n in ("LightDir", "Ramp", "Surf", "Mat", "Misc", "Chan")], extra_heads=())
hang2_boton = mat(MHG + "M_Hang2Boton_SC", OPACO, HG_CPD + HG_VEC + HG_SCA,
                  [UVn(1), UVn(2), CV, TIME("TIME", 0), H("VI_N", "MaterialExpressionVertexInterpolator"),
                   H("VI_D", "MaterialExpressionVertexInterpolator"), L2W("WPO_W"), L2W("NW_W")],
                  [_bvs, _bps],
                  [{"from": {"kind": "custom", "desc": "Hang2BotonPS", "pin": ""}, "prop": "MP_EmissiveColor"},
                   {"from": N("WPO_W"), "prop": "MP_WorldPositionOffset"}],
                  links=[{"from": {"kind": "custom", "desc": "Hang2BotonVS", "pin": "return"}, "to": "WPO_W", "pin": "None"},
                         {"from": {"kind": "custom", "desc": "Hang2BotonVS", "pin": "Nrm"}, "to": "VI_N", "pin": "VS"},
                         {"from": {"kind": "custom", "desc": "Hang2BotonVS", "pin": "Dv"}, "to": "VI_D", "pin": "VS"},
                         {"from": N("VI_N", "PS"), "to": "NW_W", "pin": "None"}])
# la Hz/220, el radio, el nivel de la piedra y los colores de cada boton van en su MI (la 0 = el ding)
HG_MIS = []
for _i, _b in enumerate(_HG["botones"]):
    _v, _s = _boton_vals(_b, _i)
    HG_MIS.append(mi(MHG + "MI_Hang2Boton_%d_SC" % _i, MHG + "M_Hang2Boton_SC", scalars=_s,
                     vectors={k: (list(v) + [1.0] * (4 - len(v))) for k, v in _v.items()}))
hang2_piedra = mat(MHG + "M_Hang2Piedra_SC", dict(OPACO, **SKEL), [CPDS("B%d" % i, i, 1.0) for i in range(9)],
                   [UVn(0), UVn(1), UVn(2), UVn(3)],
                   [custom("Hang2PiedraPS", "Hang2PiedraPS.hlsl", [("U%d" % k, N("UV%d" % k)) for k in (0, 1, 2, 3)] +
                           [("B%d" % i, P("B%d" % i)) for i in range(9)], extra_heads=())],
                   [{"from": {"kind": "custom", "desc": "Hang2PiedraPS", "pin": ""}, "prop": "MP_EmissiveColor"}])
for _c in hang2_piedra["params"]:
    _c["group"] = "0 - Brote (CPD)"
hang2 = {"materials": [hang2_piedra, hang2_boton], "instances": HG_MIS,
         "assign": {HG + "SK_Hang2_SC": {"M_Hang2Piedra_SC": MHG + "M_Hang2Piedra_SC"}, HG + "SM_Hang2_SC": {"M_Hang2Piedra_SC": MHG + "M_Hang2Piedra_SC"},
                    **{HG + "SM_Hang2_Boton_%d_SC" % i: {("M_Hang2Boton_SC" if i == 0 else "M_Hang2Boton_SC_%03d" % i): MHG + "MI_Hang2Boton_%d_SC" % i}
                       for i in range(9)}}}   # slots reales en el turno (MODE='check'): piedra SK/SM -> M_Hang2Piedra_SC; boton i -> MI_Hang2Boton_i_SC

# ---------------------------------------------------------------- Hall3 + Portal2 (ParaImportar/Hall3 y Portal2, TK-49c)
H3L = MOD + "Hall3/"        # carpetas de importacion: se confirman con MODE='check' en el turno
P2 = MOD + "Portal2/"
MHL = MATD + "Hall3/"
UVCOL = [("U1", N("UV1")), ("U2", N("UV2"))]    # la lectura del color horneado: los mismos TexCoord 1 y 2 que M_HUD3_SC
hall3_m = mat(MHL + "M_Hall3_SC", dict(OPACO, **SKEL), [], [UVn(1), UVn(2)],   # TK-70b: tambien va en SK_Hall4_Base_SC (skeletal)
              [custom("Hall3PS", "Hall3PS.hlsl", UVCOL, extra_heads=())],
              [{"from": {"kind": "custom", "desc": "Hall3PS", "pin": ""}, "prop": "MP_EmissiveColor"}])
hall3_hoja = mat(MHL + "M_Hall3Hoja_SC", dict(TRANS, twoSided=True), [S("Opacity", 0.6, "1 - Hoja")], [UVn(1), UVn(2)],
                 [custom("Hall3PS", "Hall3PS.hlsl", UVCOL, extra_heads=())],
                 [{"from": {"kind": "custom", "desc": "Hall3PS", "pin": ""}, "prop": "MP_EmissiveColor"},
                  {"from": P("Opacity"), "prop": "MP_Opacity"}])
hall3_haz = mat(MHL + "M_Hall3Haz_SC", dict(ADIT2, twoSided=False), [S("HazFuerza", 0.12, "1 - Haz")], [UVn(1), UVn(2), NV, CV],
                [custom("Hall3HazPS", "Hall3HazPS.hlsl", UVCOL + [("N", N("NWS")), ("V", N("CV")), ("HazFuerza", P("HazFuerza"))], extra_heads=())],
                [{"from": {"kind": "custom", "desc": "Hall3HazPS", "pin": ""}, "prop": "MP_EmissiveColor"}])
portal2_m = mat(MHL + "M_Portal2_SC", dict(OPACO, twoSided=True, **SKEL), [S("Brillo", 0.12, "1 - Cuenco")],
                [UVn(1), UVn(2), H("SGN", "MaterialExpressionTwoSidedSign")],
                [custom("Portal2PS", "Portal2PS.hlsl", UVCOL + [("Sgn", N("SGN")), ("Brillo", P("Brillo"))], extra_heads=())],
                [{"from": {"kind": "custom", "desc": "Portal2PS", "pin": ""}, "prop": "MP_EmissiveColor"}])
hall3 = {"materials": [hall3_m, hall3_hoja, hall3_haz, portal2_m], "instances": [],
         # nombres de slot del LEEME (= el material); se confirman con MODE='check' en el turno
         "assign": {**{H3L + "SM_Hall3_%s_SC" % n: {sl: MHL + "M_Hall3_SC"} for n, sl in (("Sala", "M_Hall3_SC"), ("Exterior", "M_Hall3_SC_004"),
                                                                                       ("Base", "M_Hall3_SC_001"), ("Entrada", "M_Hall3_SC_002"),
                                                                                       ("SueloLuz", "M_Hall3_SC_003"))},
                    H3L + "SM_Hall3_Hoja_SC": {"M_Hall3Hoja_SC": MHL + "M_Hall3Hoja_SC"},
                    H3L + "SM_Hall3_Haz_SC": {"M_Hall3Haz_SC": MHL + "M_Hall3Haz_SC"},
                    P2 + "SK_Portal2_SC": {"M_Portal2_SC": MHL + "M_Portal2_SC"},
                    P2 + "SM_Portal2_SC": {"M_Portal2_SC": MHL + "M_Portal2_SC"}}}

# ---------------------------------------------------------------- Titulo del Hall4 (TK-73d): letras en el slot 1 de SM_Hall4_Entrada_SC
# Rampa de M_TourTitle_SC (Obra, sin tocar) con UV0 plano por linea de Mesh 3D. Colores = MI_Credit_Title (TK-73f; antes MI_HallTitle_Center_SC).
H4T_P = [S("Speed", 1.0, "1 - Titulo"), S("Bias", 1.0, "1 - Titulo"), S("Brillo", 1.0, "1 - Titulo"),
         # TK-73h: la paleta de Beltran (sRGB #9FB3F7 #B3A8F5 #C6A7F0 #DFA9EE -> lineal)
         Vv("C0", (0.3467, 0.4508, 0.9301), "2 - Rampa"), Vv("C1", (0.4508, 0.3916, 0.9131), "2 - Rampa"),
         Vv("C2", (0.5647, 0.3864, 0.8714), "2 - Rampa"), Vv("C3", (0.7379, 0.3968, 0.8550), "2 - Rampa")]
hall4_titulo = mat(MHL + "M_Hall4Titulo_SC", dict(OPACO), H4T_P, [UVn(0), TIME("TIME", None)],
                   [custom("Hall4TituloPS", "Hall4TituloPS.hlsl", [("UV", N("UV0")), ("T", N("TIME")), ("Speed", P("Speed")), ("Bias", P("Bias")), ("Brillo", P("Brillo")),
                                                                     ("C0", P("C0")), ("C1", P("C1")), ("C2", P("C2")), ("C3", P("C3"))], extra_heads=())],
                   [{"from": {"kind": "custom", "desc": "Hall4TituloPS", "pin": ""}, "prop": "MP_EmissiveColor"}])
hall4titulo = {"materials": [hall4_titulo], "instances": [], "assign": {}}   # la asignacion al slot 1 la hace MEC en BP_GaleriaHall4_SC

# ---------------------------------------------------------------- HUD v3 + contenedor suelto (ParaImportar/HUD3, TK-48c)
H3 = MOD + "HUD3/"          # carpeta de importacion: se confirma con MODE='check' en el turno
MH3 = MATD + "HUD3/"
H3_CARGA = [("Carga%d" % k, 0.0) for k in range(5)] + [("Mostrar", 1.0)]
BEND = custom("HUDBendVS", "HUDBendVS.hlsl", [("P", N("LP", "XYZ")), ("OffX", P("PieceOffX")), ("R", N("CURVE_R"))], extra_heads=())
hud3_m = mat(MH3 + "M_HUD3_SC", dict(OPACO, twoSided=True, **MORPH),
             [S(n, v, "1 - Carga") for n, v in H3_CARGA] + [S("Curvar", 1.0, "6 - Curva"), S("NormY", 1.0, "7 - Ajuste"), dict(CPD_OFFX)],
             [UVn(1), UVn(2), UVn(3), NV, H("NL", "MaterialExpressionTransform", {"TransformSourceType": "TRANSFORMSOURCE_World", "TransformType": "TRANSFORM_Local"}),
              LP, H("SGN", "MaterialExpressionTwoSidedSign"), MPCN("CURVE_R", MPC_HUD, "CurveR"), L2W("WPO_W")],
             [custom("HUD3PS", "HUD3PS.hlsl", [("U1", N("UV1")), ("U2", N("UV2")), ("U3", N("UV3")), ("NL", N("NL")), ("NormY", P("NormY")), ("Sgn", N("SGN"))] +
                     [(n, P(n)) for n, v in H3_CARGA], extra_heads=()),
              BEND,
              custom("HUD3VS", "HUD3VS.hlsl", [("Bend", {"kind": "custom", "desc": "HUDBendVS", "pin": ""}), ("Curvar", P("Curvar")),
                                               ("U1", N("UV1")), ("U2", N("UV2"))] + [(n, P(n)) for n, v in H3_CARGA], extra_heads=())],
             [{"from": {"kind": "custom", "desc": "HUD3PS", "pin": ""}, "prop": "MP_EmissiveColor"},
              {"from": N("WPO_W"), "prop": "MP_WorldPositionOffset"}],
             links=[{"from": {"kind": "custom", "desc": "HUD3VS", "pin": ""}, "to": "WPO_W", "pin": "None"},
                    {"from": N("NWS"), "to": "NL", "pin": "None"}])
hud3_lam = mat(MH3 + "M_HUD3Lamina_SC", dict(TRANS, **MORPH),
               [Vv("Color", [0.9301, 0.9216, 0.8963], "1 - Lamina"), S("Opacity", 0.32, "1 - Lamina"), S("Curvar", 1.0, "6 - Curva"), dict(CPD_OFFX)],
               [LP, MPCN("CURVE_R", MPC_HUD, "CurveR"), L2W("WPO_W")],
               [BEND,
                custom("HUD3LamVS", "HUD3LamVS.hlsl", [("Bend", {"kind": "custom", "desc": "HUDBendVS", "pin": ""}), ("Curvar", P("Curvar"))], extra_heads=())],
               [{"from": P("Color", "RGB"), "prop": "MP_EmissiveColor"}, {"from": P("Opacity"), "prop": "MP_Opacity"},
                {"from": N("WPO_W"), "prop": "MP_WorldPositionOffset"}],
               links=[{"from": {"kind": "custom", "desc": "HUD3LamVS", "pin": ""}, "to": "WPO_W", "pin": "None"}])
# el contenedor suelto NO se curva (LEEME): MI hija del mismo cuerpo con Curvar 0
hud3 = {"materials": [hud3_m, hud3_lam],
        "instances": [mi(MH3 + "MI_Contenedor3_SC", MH3 + "M_HUD3_SC", scalars={"Curvar": 0.0})],
        "assign": {**{H3 + n: {"M_HUD3_SC": MH3 + "M_HUD3_SC", "M_HUD3Lamina_SC": MH3 + "M_HUD3Lamina_SC"} for n in ("SK_HUD3_SC", "SM_HUD3_SC")},
                   **{H3 + n: {"M_Contenedor3_SC": MH3 + "MI_Contenedor3_SC"} for n in ("SK_Contenedor3_SC", "SM_Contenedor3_SC")}}}

# ---------------------------------------------------------------- plataforma de escaneo (ParaImportar/PlataformaEscaneo, 23-11)
SP = MOD + "PlataformaEscaneo/"
MSP = MATD + "PlataformaEscaneo/"
SP_PARAMS = [("ManosDibujadas", 1.0), ("LuzEncendida", 1.0), ("Despierto", 0.0), ("Barra", 0.0), ("Hecho", 0.0), ("Destello", 0.0),
             ("Cinta", 0.12), ("Linea", 0.25), ("Hundido", 0.0), ("BarraY", 0.0), ("LuzVista", 0.0), ("Exposure", 1.0),
             ("SatTocado", 0.6)]
scan_m = mat(MSP + "M_ScanPlat_SC", dict(OPACO, twoSided=True, **MORPH),
             [S(n, v, "1 - Estado" if n not in ("LuzVista", "Exposure", "SatTocado") else "2 - Ajuste") for n, v in SP_PARAMS],
             [UVn(0), UVn(1), UVn(2), NV, CV, PX, H("SGN", "MaterialExpressionTwoSidedSign"), H("PRELP", "MaterialExpressionPreSkinnedPosition"),
              H("VI_P", "MaterialExpressionVertexInterpolator"), L2W("WPO_W")] + FAM_NODES,
             [custom("ScanPlatPS", "ScanPlatPS.hlsl",
                     [("N", N("NWS")), ("Sgn", N("SGN")), ("V", N("CV")), ("Px", N("PXP", "PixelPosition")), ("D", N("UV1")), ("Z", N("UV2")),
                      ("H", TX("ManosTex", "R")), ("P", N("VI_P", "PS"))] + FAM_IN +
                     [(n, P(n)) for n, v in SP_PARAMS if n != "Hundido"]),
              custom("ScanPlatVS", "ScanPlatVS.hlsl", [("D", N("UV1")), ("Z", N("UV2")), ("Hundido", P("Hundido"))], extra_heads=())],
             [{"from": {"kind": "custom", "desc": "ScanPlatPS", "pin": ""}, "prop": "MP_EmissiveColor"},
              {"from": N("WPO_W"), "prop": "MP_WorldPositionOffset"}],
             textures=[TEX("ManosTex", SP + "T_ScanPlat_Manos", "SAMPLERTYPE_LinearGrayscale", 0, "0 - Texturas")],
             links=[{"from": {"kind": "custom", "desc": "ScanPlatVS", "pin": ""}, "to": "WPO_W", "pin": "None"},
                    {"from": N("PRELP"), "to": "VI_P", "pin": "VS"}])
AR_PARAMS = [("Edad%d" % k, 0.0) for k in range(4)] + [("Fuerza%d" % k, 0.0) for k in range(4)] + [("Hundido", 0.0)]
aros_m = mat(MSP + "M_ScanPlatAros_SC", dict(ADIT2, twoSided=False),
             [S(n, v, "1 - Aros") for n, v in AR_PARAMS],
             [UVn(0), L2W("WPO_W")],
             [custom("ScanArosPS", "ScanArosPS.hlsl", [("R", N("UV0"))] + [(n, P(n)) for n, v in AR_PARAMS if n != "Hundido"], extra_heads=()),
              custom("ScanArosVS", "ScanArosVS.hlsl", [("Hundido", P("Hundido"))], extra_heads=())],
             [{"from": {"kind": "custom", "desc": "ScanArosPS", "pin": ""}, "prop": "MP_EmissiveColor"},
              {"from": N("WPO_W"), "prop": "MP_WorldPositionOffset"}],
             links=[{"from": {"kind": "custom", "desc": "ScanArosVS", "pin": ""}, "to": "WPO_W", "pin": "None"}])
# los slots reales se leen con MODE='check' en el turno (el FBX trae 1 slot cada uno); el assign los completa ahi
scanplat = {"materials": [scan_m, aros_m], "instances": [],
            "assign": {SP + "SK_ScanPlat_SC": {"M_ScanPlat_SC": MSP + "M_ScanPlat_SC"}, SP + "SM_ScanPlat_SC": {"M_ScanPlat_SC": MSP + "M_ScanPlat_SC"},
                       SP + "SM_ScanPlatAros_SC": {"M_ScanPlatAros_SC": MSP + "M_ScanPlatAros_SC"}}}

# ---------------------------------------------------------------- orb de la goma (Beltran/director 20:25; MEC arma la interaccion)
orb_ps = custom("OrbPS", "OrbPS.hlsl",
                [("N", N("NWS")), ("V", N("CV")), ("Px", N("PXP", "PixelPosition"))] + FAM_IN +
                [(n, P(n, "RGB" if n in ("Color", "RimColor") else "")) for n in
                 ("Color", "RimColor", "RimPow", "RimMix", "OpCentro", "OpBorde", "Aparece")])
orb_ps["additionalOutputs"] = [{"outputName": "Alpha", "outputType": "CMOT_Float1"}]
orb_m = mat(MM + "M_OrbV7_SC", TRANS,
            [Vv("Color", lin("F2F0EC"), "1 - Orb"), Vv("RimColor", lin("FFFFFF"), "1 - Orb"), S("RimPow", 2.5, "1 - Orb"),
             S("RimMix", 0.6, "1 - Orb"), S("OpCentro", 0.18, "2 - Opacidad"), S("OpBorde", 0.85, "2 - Opacidad"),
             S("Aparece", 1.0, "3 - Aparicion")],
            [NV, CV, PX] + FAM_NODES, [orb_ps],
            [{"from": {"kind": "custom", "desc": "OrbPS", "pin": "return"}, "prop": "MP_EmissiveColor"},
             {"from": {"kind": "custom", "desc": "OrbPS", "pin": "Alpha"}, "prop": "MP_Opacity"}])
orb = {"materials": [orb_m], "instances": [mi(MM + "MI_OrbGoma_SC", MM + "M_OrbV7_SC")], "assign": {}}

# ---------------------------------------------------------------- paleta plan B (ART planB/LEEME 19:50): cupula SM + WPO, 0-0,5 s
domo = mat(MP_ + "M_PaletteDomoV7_SC", dict(OPACO),
           [S("ArmadoT", 1.5, "1 - Armado"), S("Tamano", 0.55, "2 - Estado"), Vv("CanalColor", LUZ_FAM, "3 - Luz"),
            S("Flash", 0.0, "4 - Aparicion"), Vv("FlashColor", FLASHC, "4 - Aparicion"), S("Exposure", 1.0, "5 - Ajuste"),
            S("UsarTextura", 1.0, "5 - Ajuste"), S("LuzVista", 0.6, "5 - Ajuste")],
           [UVn(0), UVn(1), UVn(2), UVn(3), UVn(4), UVn(5), UVn(6), TANW, NV, CV, PX, LP, L2W("WPO_W"), L2W("N05_W"),
            H("VI_SN", "MaterialExpressionVertexInterpolator")] + FAM_NODES,
           [custom("DomoPS", "DomoPS.hlsl",
                   [("Nm", N("N_TW")), ("Nv", N("NWS")), ("N05", N("N05_W")), ("Sn", N("VI_SN", "PS")), ("V", N("CV")), ("Px", N("PXP", "PixelPosition")),
                    ("BC", TX("BCTex", "RGB")), ("M", TX("MTex", "RGBA"))] + FAM_IN +
                   [(n, P(n, "RGB" if n in ("CanalColor", "FlashColor") else "")) for n in
                    ("ArmadoT", "Tamano", "Flash", "FlashColor", "CanalColor", "Exposure", "UsarTextura", "LuzVista")]),
            custom("DomoVS", "DomoVS.hlsl", [("P", N("LP", "XYZ"))] + [("U%d" % k, N("UV%d" % k)) for k in (1, 2, 3, 4)] +
                   [("ArmadoT", P("ArmadoT"))], extra_heads=()),
            dict(custom("DomoSnVS", "DomoSnVS.hlsl", [("U4", N("UV4")), ("U6", N("UV6")), ("ArmadoT", P("ArmadoT"))], extra_heads=()),
                 outputType="CMOT_Float1"),
            custom("DomoN05", "DomoN05.hlsl", [("U4", N("UV4")), ("U5", N("UV5"))], extra_heads=())],
           [{"from": {"kind": "custom", "desc": "DomoPS", "pin": ""}, "prop": "MP_EmissiveColor"},
            {"from": N("WPO_W"), "prop": "MP_WorldPositionOffset"}],
           textures=[TEX("BCTex", PD + "T_PaletteTerr4_BC_Lila_SC", "SAMPLERTYPE_Color", 0, "0 - Texturas"),
                     TEX("NTex", PD + "T_PaletteTerr4_N", "SAMPLERTYPE_Normal", 0, "0 - Texturas"),
                     TEX("MTex", PD + "T_PaletteTerr4_M", "SAMPLERTYPE_LinearColor", 0, "0 - Texturas")],
           links=[{"from": TX("NTex", "RGB"), "to": "N_TW", "pin": "None"},
                  {"from": {"kind": "custom", "desc": "DomoVS", "pin": ""}, "to": "WPO_W", "pin": "None"},
                  {"from": {"kind": "custom", "desc": "DomoN05", "pin": ""}, "to": "N05_W", "pin": "None"},
                  {"from": {"kind": "custom", "desc": "DomoSnVS", "pin": ""}, "to": "VI_SN", "pin": "VS"}])
paleta_domo = {"materials": [domo], "instances": [],
               "assign": {PD + "SM_PaletteTerr4_Cupula2_SC": {"M_PaletteTerr4_SC": MP_ + "M_PaletteDomoV7_SC"}}}

# ---------------------------------------------------------------- contenedor + HUD2
CH = MOD + "ContenedorHUD/"
MC = MATD + "ContenedorHUD/"
ETAPAS = ["Entering", "Recognizing", "Loving", "Attracting", "Surrounding"]
LUZ_E = ["4F8BFF", "FF5A5A", "9257FF", "FF9A3D", "2FD98C"]
PAS_E = ["DCE8F8", "F4DADA", "E2DAF4", "F7E6D6", "D6F1E4"]


def cuerpo(path, flags, hud):
    params = [Vv("ColCara", lin("F4F2EE"), "1 - Color"), Vv("ColEspalda", lin("B9CBE6"), "1 - Color"), Vv("ColJunta", lin("4A4744"), "1 - Color"),
              S("JuntaW", 0.0058, "2 - Lineas"), S("CunaW", 0.0048, "2 - Lineas"), S("VentW", 0.0048, "2 - Lineas"),
              S("GrainScale", 3.0, "3 - Piel"), S("Flash", 0.0, "4 - Aparicion"), Vv("FlashColor", FLASHC, "4 - Aparicion"),
              S("Exposure", 1.0, "5 - Ajuste"), dict(CPD_OFFX)]
    nodes = [NV, CV, PX, LP, UVn(1), UVn(2), UVn(3), C3Y, L2W("AX_W")] + FAM_NODES
    links = [{"from": N("C_Y"), "to": "AX_W", "pin": "None"}]
    outs = [{"from": {"kind": "custom", "desc": "CuerpoPS", "pin": ""}, "prop": "MP_EmissiveColor"}]
    if hud:
        nodes += [MPCN("CURVE_R", MPC_HUD, "CurveR"), L2W("WPO_W")]
        rsrc = N("CURVE_R")
    else:
        params += [S("CurveR", 0.0, "6 - Curva")]
        rsrc = P("CurveR")
    ins = [("N", N("NWS")), ("V", N("CV")), ("Px", N("PXP", "PixelPosition")), ("P", N("LP", "XYZ")), ("OffX", P("PieceOffX")), ("U1", N("UV1")), ("U2", N("UV2")),
           ("U3", N("UV3")), ("R", rsrc), ("AxY", N("AX_W"))] + FAM_IN + \
          [(n, P(n, "RGB" if n.startswith("Col") or n == "FlashColor" else "")) for n in
           ("ColCara", "ColEspalda", "ColJunta", "JuntaW", "CunaW", "VentW", "GrainScale", "Flash", "FlashColor", "Exposure")]
    customs = [custom("CuerpoPS", "CuerpoPS.hlsl", ins)]
    if hud:
        customs.append(custom("HUDBendVS", "HUDBendVS.hlsl", [("P", N("LP", "XYZ")), ("OffX", P("PieceOffX")), ("R", N("CURVE_R"))], extra_heads=()))
        links.append({"from": {"kind": "custom", "desc": "HUDBendVS", "pin": ""}, "to": "WPO_W", "pin": "None"})
        outs.append({"from": N("WPO_W"), "prop": "MP_WorldPositionOffset"})
    if flags.get("blendMode") == "BLEND_Translucent":
        params.append(S("Opacity", 1.0, "7 - Orden"))
        outs.append({"from": P("Opacity"), "prop": "MP_Opacity"})
    return mat(path, flags, params, nodes, customs, outs, links=links)


def carga(path, flags, hud):
    params = ([S("Charge_" + e, 0.0, "1 - Carga") for e in ETAPAS] +
              [Vv("Color_" + e, lin(LUZ_E[i]), "2 - Luz") for i, e in enumerate(ETAPAS)] +
              [Vv("Pastel_" + e, lin(PAS_E[i]), "3 - Pastel") for i, e in enumerate(ETAPAS)] +
              [S("Intensity", 4.0, "2 - Luz"), S("EdgeSoftness", 0.02, "2 - Luz"), S("FrontGlow", 0.6, "2 - Luz"),
               S("EmptyGlow", 0.0, "2 - Luz"), S("Exposure", 1.0, "5 - Ajuste")])
    nodes = [NV, CV, PX, UVn(0)] + FAM_NODES
    ins = ([("N", N("NWS")), ("V", N("CV")), ("Px", N("PXP", "PixelPosition")), ("UV", N("UV0"))] +
           [("C%d" % i, P("Charge_" + e)) for i, e in enumerate(ETAPAS)] +
           [("K%d" % i, P("Color_" + e, "RGB")) for i, e in enumerate(ETAPAS)] +
           [("Q%d" % i, P("Pastel_" + e, "RGB")) for i, e in enumerate(ETAPAS)] + FAM_IN +
           [(n, P(n)) for n in ("Intensity", "EdgeSoftness", "FrontGlow", "EmptyGlow", "Exposure")])
    customs = [custom("CargaPS", "CargaPS.hlsl", ins)]
    links, outs = [], [{"from": {"kind": "custom", "desc": "CargaPS", "pin": ""}, "prop": "MP_EmissiveColor"}]
    if hud:
        nodes += [LP, MPCN("CURVE_R", MPC_HUD, "CurveR"), L2W("WPO_W")]
        params.append(dict(CPD_OFFX))
        customs.append(custom("HUDBendVS", "HUDBendVS.hlsl", [("P", N("LP", "XYZ")), ("OffX", P("PieceOffX")), ("R", N("CURVE_R"))], extra_heads=()))
        links.append({"from": {"kind": "custom", "desc": "HUDBendVS", "pin": ""}, "to": "WPO_W", "pin": "None"})
        outs.append({"from": N("WPO_W"), "prop": "MP_WorldPositionOffset"})
    if flags.get("blendMode") == "BLEND_Translucent":
        params.append(S("Opacity", 1.0, "7 - Orden"))
        outs.append({"from": P("Opacity"), "prop": "MP_Opacity"})
    return mat(path, flags, params, nodes, customs, outs, links=links)


lamina = mat(MC + "M_HUD2Lamina_SC", dict(TRANS, **MORPH),
             [Vv("Color", lin("EEF2F8"), "1 - Lamina"), S("Base", 0.10, "1 - Lamina"), S("Rim", 0.25, "1 - Lamina"),
              S("Opacity", 0.30, "1 - Lamina"), dict(CPD_OFFX)],
             [NV, CV, LP, MPCN("CURVE_R", MPC_HUD, "CurveR"), L2W("WPO_W")],
             [custom("LaminaPS", "LaminaPS.hlsl", [("N", N("NWS")), ("V", N("CV")), ("Color", P("Color", "RGB")), ("Base", P("Base")),
                                                   ("Rim", P("Rim"))], extra_heads=()),
              custom("HUDBendVS", "HUDBendVS.hlsl", [("P", N("LP", "XYZ")), ("OffX", P("PieceOffX")), ("R", N("CURVE_R"))], extra_heads=())],
             [{"from": {"kind": "custom", "desc": "LaminaPS", "pin": ""}, "prop": "MP_EmissiveColor"},
              {"from": P("Opacity"), "prop": "MP_Opacity"}, {"from": N("WPO_W"), "prop": "MP_WorldPositionOffset"}],
             links=[{"from": {"kind": "custom", "desc": "HUDBendVS", "pin": ""}, "to": "WPO_W", "pin": "None"}])

contenedor = {"materials": [cuerpo(MC + "M_Contenedor_SC", dict(OPACO, **MORPH), False),
                            carga(MC + "M_ContenedorCarga_SC", dict(OPACO, **MORPH), False),
                            cuerpo(MC + "M_ContenedorTop_SC", dict(TOP, **MORPH), False),
                            carga(MC + "M_ContenedorCargaTop_SC", dict(TOP, **MORPH), False),
                            cuerpo(MC + "M_HUD2_SC", dict(OPACO, **MORPH), True),
                            carga(MC + "M_HUD2Carga_SC", dict(OPACO, **MORPH), True),
                            lamina],
              "instances": [],
              # los nombres de slot reales se leen en el turno (get_material_slots); estos son los del LEEME
              # mallas reales de MEC (TK-02b): una estatica por pieza, sufijo _Est
              "assign": dict({CH + "SK_Contenedor_SC": {"M_Contenedor_SC": MC + "M_Contenedor_SC", "M_ContenedorCarga_SC": MC + "M_ContenedorCarga_SC"},
                              CH + "SK_HUD2_SC": {"M_HUD2_SC": MC + "M_HUD2_SC", "M_HUD2Carga_SC": MC + "M_HUD2Carga_SC", "M_HUD2Lamina_SC": MC + "M_HUD2Lamina_SC"},
                              CH + "SM_Contenedor_Gotas_Est": {"M_ContenedorCarga_SC": MC + "M_ContenedorCarga_SC"},
                              CH + "SM_HUD2_Gotas_Est": {"M_HUD2Carga_SC": MC + "M_HUD2Carga_SC"},
                              CH + "SM_HUD2_Lamina_Est": {"M_HUD2Lamina_SC": MC + "M_HUD2Lamina_SC"}},
                             **{CH + "SM_Contenedor_%s_Est" % n: {"M_Contenedor_SC": MC + "M_Contenedor_SC"} for n in ("Membrana", "Aro", "Canto", "Espalda")},
                             **{CH + "SM_HUD2_%s_Est" % n: {"M_HUD2_SC": MC + "M_HUD2_SC"} for n in ("Membrana", "Marco", "Canto", "Espalda")})}

# ---------------------------------------------------------------- Hall2
H2 = MOD + "Hall2/"
MH = MATD + "Hall2/"
HALL_IN = [("HL", N("HALL_L")), ("FL", N("FRAME_L"))]
HALL_NODES = [MPCN("HALL_L", MPC_HALL, "HallLight"), MPCN("FRAME_L", MPC_HALL, "FrameLight")]
OPACO_H = {"shadingModel": "MSM_Unlit", "blendMode": "BLEND_Opaque", "twoSided": False}
luz_m = mat(MH + "M_Hall2_Luz_SC", OPACO_H, [S("Canal", 0.0, "1 - Luz"), S("Brillo", 1.0, "1 - Luz")],
            [UVn(0)] + HALL_NODES,
            [custom("Hall2LuzPS", "Hall2LuzPS.hlsl", [("Tex", TX("LuzTex", "RGB"))] + HALL_IN + [("Canal", P("Canal")), ("Brillo", P("Brillo"))], extra_heads=())],
            [{"from": {"kind": "custom", "desc": "Hall2LuzPS", "pin": ""}, "prop": "MP_EmissiveColor"}],
            textures=[TEX("LuzTex", H2 + "T_Hall2_Boveda_Luz", "SAMPLERTYPE_Color", 0, "0 - Textura")])
color_m = mat(MH + "M_Hall2_Color_SC", OPACO_H, [Vv("Color", [0, 0, 0], "1 - Luz"), S("Canal", 0.0, "1 - Luz"), S("Brillo", 1.0, "1 - Luz")],
              HALL_NODES,
              [custom("Hall2ColorPS", "Hall2ColorPS.hlsl", [("Color", P("Color", "RGB"))] + HALL_IN + [("Canal", P("Canal")), ("Brillo", P("Brillo"))], extra_heads=())],
              [{"from": {"kind": "custom", "desc": "Hall2ColorPS", "pin": ""}, "prop": "MP_EmissiveColor"}])
linea_m = mat(MH + "M_Hall2_LineaLuz_SC", {"shadingModel": "MSM_Unlit", "blendMode": "BLEND_Opaque", "twoSided": True, "floatPrecisionMode": FULL},
              [S("T0a", -1000.0, "1 - Ola"), S("T0b", -1000.0, "1 - Ola"), S("OlaPaso", 0.09, "1 - Ola"), S("OlaAncho", 0.22, "1 - Ola"),
               S("OlaGain", 6.0, "1 - Ola"), Vv("ColorQuieto", lin("FFE2BE"), "2 - Color"), Vv("ColorOla", lin("FFFFFF"), "2 - Color"),
               S("Brillo", 1.0, "2 - Color")],
              [UVn(1), TIME("TIME_W", None), HALL_NODES[0]],
              [custom("Hall2LineaPS", "Hall2LineaPS.hlsl",
                      [("Id", N("UV1")), ("T", N("TIME_W"))] + [(n, P(n)) for n in ("T0a", "T0b", "OlaPaso", "OlaAncho", "OlaGain")] +
                      [("ColorQuieto", P("ColorQuieto", "RGB")), ("ColorOla", P("ColorOla", "RGB")), ("HL", N("HALL_L")), ("Brillo", P("Brillo"))],
                      extra_heads=())],
              [{"from": {"kind": "custom", "desc": "Hall2LineaPS", "pin": ""}, "prop": "MP_EmissiveColor"}])
GLASS = "/Game/SoulCharger/Hall/Materials/M_Hall_Glass_SC"     # padre del vidrio del Hall de hoy (no se modifica)
hall2 = {"materials": [luz_m, color_m, linea_m],
         "instances": [mi(MH + "MI_Hall2_Boveda_SC", MH + "M_Hall2_Luz_SC", textures={"LuzTex": H2 + "T_Hall2_Boveda_Luz"}),
                       mi(MH + "MI_Hall2_Piso_SC", MH + "M_Hall2_Luz_SC", textures={"LuzTex": H2 + "T_Hall2_Piso_Luz"}),
                       mi(MH + "MI_Hall2_Base_SC", MH + "M_Hall2_Luz_SC", textures={"LuzTex": H2 + "T_Hall2_Base_Luz"}),
                       mi(MH + "MI_Hall2_Capsula_SC", MH + "M_Hall2_Luz_SC", textures={"LuzTex": H2 + "T_Hall2_Capsula_Luz"}),
                       mi(MH + "MI_Hall2_Negro_SC", MH + "M_Hall2_Color_SC", vectors={"Color": [0, 0, 0]}),
                       mi(MH + "MI_Hall2_Punto_SC", MH + "M_Hall2_Color_SC", vectors={"Color": lin("6E5E4E")}),
                       mi(MH + "MI_Hall2_CirculoPiso_SC", MH + "M_Hall2_Color_SC", vectors={"Color": lin("E2D2BE")}),
                       mi(MH + "MI_Hall2_Cielo_SC", MH + "M_Hall2_Color_SC", vectors={"Color": lin("FFF6EA")}),
                       # vidrio esmerilado = el del Hall de hoy (LEEME); GlassColor/GlassGlow [verificar en el turno contra MI_Hall_Glass_SC]
                       mi(MH + "MI_Hall2_Vidrio_SC", GLASS, {"GlassGlow": 0.6, "OpacityMin": 0.35, "MilkMax": 0.55}, {"GlassColor": lin("F4F1EC")})],
         "assign": {H2 + "SM_Hall2_Boveda_SC": {"M_Hall2_Boveda_SC": MH + "MI_Hall2_Boveda_SC"},
                    H2 + "SM_Hall2_Piso_SC": {"M_Hall2_Piso_SC": MH + "MI_Hall2_Piso_SC"},
                    H2 + "SM_Hall2_Base_SC": {"M_Hall2_Base_SC": MH + "MI_Hall2_Base_SC"},
                    H2 + "SM_Hall2_Capsula_SC": {"M_Hall2_Capsula_SC": MH + "MI_Hall2_Capsula_SC"},
                    H2 + "SM_Hall2_Exterior_SC": {"M_Hall2_Negro_SC": MH + "MI_Hall2_Negro_SC"},
                    H2 + "SM_Hall2_Puerta_SC": {"M_Hall2_Vidrio_SC": MH + "MI_Hall2_Vidrio_SC"},
                    H2 + "SM_Hall2_LineasLuz_SC": {"M_Hall2_LineaLuz_SC": MH + "M_Hall2_LineaLuz_SC"},
                    H2 + "SM_Hall2_Puntos_SC": {"M_Hall2_Punto_SC": MH + "MI_Hall2_Punto_SC"},
                    H2 + "SM_Hall2_CirculoPiso_SC": {"M_Hall2_CirculoPiso_SC": MH + "MI_Hall2_CirculoPiso_SC"},
                    H2 + "SM_Hall2_Cielo_SC": {"M_Hall2_Cielo_SC": MH + "MI_Hall2_Cielo_SC"}}}
# SM_Hall2_Haz_SC: sin material propio. Decision MAT: el haz es el BP_LightShaft_SC que ya trae V7_Hall (lo maneja
# BP_HallLights_SC por PushShaft), ajustado al oculo de Hall2 por datos de instancia (INT). Ver notas/MAT.md.

# ---------------------------------------------------------------- panel de instrucciones (V7-109; paquete ParaImportar/PanelInstr)
PI = MOD + "PanelInstr/"
MPI = MATD + "PanelInstr/"
SGN = H("SGN", "MaterialExpressionTwoSidedSign")
PRELP = H("PRELP", "MaterialExpressionPreSkinnedPosition")


def zona(path, flags, cols, u2):
    params = [Vv("C0", lin(cols[0]), "1 - Color"), Vv("C1", lin(cols[1]), "1 - Color"), Vv("C2", lin(cols[2]), "1 - Color"),
              S("Umbral1", 0.5, "1 - Color"), S("Umbral2", u2, "1 - Color"), S("GrainScale", 1.0, "2 - Piel"),
              S("Flash", 0.0, "3 - Aparicion"), Vv("FlashColor", FLASHC, "3 - Aparicion"), S("Exposure", 1.0, "4 - Ajuste")]
    ins = ([("N", N("NWS")), ("Sgn", N("SGN")), ("V", N("CV")), ("Px", N("PXP", "PixelPosition")), ("P", N("LP", "XYZ")), ("Zona", N("UV2"))]
           + FAM_IN + [(n, P(n, "RGB" if n in ("C0", "C1", "C2", "FlashColor") else "")) for n in
                       ("C0", "C1", "C2", "Umbral1", "Umbral2", "GrainScale", "Flash", "FlashColor", "Exposure")])
    return mat(path, flags, params, [NV, SGN, CV, PX, LP, UVn(2)] + FAM_NODES, [custom("ZonaPS", "ZonaPS.hlsl", ins)],
               [{"from": {"kind": "custom", "desc": "ZonaPS", "pin": ""}, "prop": "MP_EmissiveColor"}])


panel_cuerpo = zona(MPI + "M_PanelInstr_SC", dict(OPACO, twoSided=True, **MORPH), ("F2F0EC", "4A4744", "E4E0D9"), 2.0)
lam_txt = custom("LaminaTextoPS", "LaminaTextoPS.hlsl",
                 [("UV", N("UV0")), ("M", TX("TextoTex", "R")), ("Px", N("PXP", "PixelPosition"))] +
                 [(n, P(n, "RGB" if n in ("Color", "Tinta") else "")) for n in
                  ("Color", "Brillo", "Opacity", "Tinta", "TextoOpacidad", "TextoAlfa", "Dither")], extra_heads=())
lam_txt["additionalOutputs"] = [{"outputName": "Alpha", "outputType": "CMOT_Float1"}]
panel_lamina = mat(MPI + "M_PanelInstrLamina_SC", dict(TRANS, **MORPH),
                   [Vv("Color", lin("F7F6F3"), "1 - Lamina"), S("Brillo", 0.92, "1 - Lamina"), S("Opacity", 0.62, "1 - Lamina"),
                    Vv("Tinta", lin("4A4744"), "2 - Texto"), S("TextoOpacidad", 0.0, "2 - Texto"), S("TextoAlfa", 0.95, "2 - Texto"),
                    S("Dither", 1.0, "1 - Lamina")],
                   [UVn(0), PX], [lam_txt],
                   [{"from": {"kind": "custom", "desc": "LaminaTextoPS", "pin": "return"}, "prop": "MP_EmissiveColor"},
                    {"from": {"kind": "custom", "desc": "LaminaTextoPS", "pin": "Alpha"}, "prop": "MP_Opacity"}],
                   textures=[TEX("TextoTex", "/Engine/EngineResources/Black", "SAMPLERTYPE_Color", 0, "2 - Texto")])
# D36 (por defecto, MEC TK-32): en RESULTADOS la lamina es OSCURA, como el vidrio de hoy del cuadro de resultados
# (MI_Results_Glass_SC sobre M_SCPanelGlass_SC: Color (0,55; 0,60; 0,85), Base 0,10, Rim 0,12, Opacity 0,55), para que el
# contenido aditivo se lea. Solo la LAMINA (slot 1): el marco y el borde (M_PanelInstr_SC, slot 0) no cambian.
# LaminaTextoPS no tiene el termino de canto (Rim): Brillo = Base 0,10 (de frente el canto de hoy aporta ~0).
panel = {"materials": [panel_cuerpo, panel_lamina],
         "instances": [],   # MI_PanelInstrLaminaResultados_SC (lamina oscura) retirada: Beltran eligio lamina CLARA (D36)
         "assign": {PI + n: {"M_PanelInstr_SC": MPI + "M_PanelInstr_SC", "M_PanelInstrLamina_SC": MPI + "M_PanelInstrLamina_SC"}
                    for n in ("SK_PanelInstr_SC", "SM_PanelInstr_SC")}}
# Las MI por etapa (MI_PanelInstrLamina_<Etapa>_SC con su TextoTex) se agregan cuando esten las texturas del texto de NAR.

# ---------------------------------------------------------------- portal (V7-109; paquete ParaImportar/Portal)
PO = MOD + "Portal/"
MPO = MATD + "Portal/"
portal_piedra = zona(MPO + "M_Portal_SC", dict(OPACO, **SKEL), ("F4F2EE", "4A4744", "B9CBE6"), 1.5)
memb = mat(MPO + "M_PortalMembrana_SC", dict(OPACO, **SKEL),
           [S("ArmadoT", 1.5, "1 - Armado"), Vv("ColorCentro", lin("FFFFFF"), "2 - Color"), Vv("ColorBorde", lin("D3DDF4"), "2 - Color"),
            Vv("ColorFilo", lin("B9CBE6"), "2 - Color"), S("MembranaBrillo", 1.0, "2 - Color"), S("Dither", 1.0, "2 - Color")],
           [UVn(3), PX, PRELP, L2W("WPO_W")],
           [custom("MembranaPS", "MembranaPS.hlsl",
                   [("Rho", N("UV3")), ("Px", N("PXP", "PixelPosition"))] +
                   [(n, P(n, "RGB" if n.startswith("Color") else "")) for n in
                    ("ArmadoT", "ColorCentro", "ColorBorde", "ColorFilo", "MembranaBrillo", "Dither")], extra_heads=()),
            custom("MembranaVS", "MembranaVS.hlsl", [("P", N("PRELP")), ("Rho", N("UV3")), ("ArmadoT", P("ArmadoT"))], extra_heads=())],
           [{"from": {"kind": "custom", "desc": "MembranaPS", "pin": ""}, "prop": "MP_EmissiveColor"},
            {"from": N("WPO_W"), "prop": "MP_WorldPositionOffset"}],
           links=[{"from": {"kind": "custom", "desc": "MembranaVS", "pin": ""}, "to": "WPO_W", "pin": "None"}])
portal = {"materials": [portal_piedra, memb], "instances": [],
          "assign": {PO + "SK_Portal_SC": {"M_Portal_SC": MPO + "M_Portal_SC", "M_PortalMembrana_SC": MPO + "M_PortalMembrana_SC"},
                     PO + "SM_Portal_SC": {"M_Portal_SC": MPO + "M_Portal_SC"},
                     PO + "SM_PortalMembrana_SC": {"M_PortalMembrana_SC": MPO + "M_PortalMembrana_SC"}}}

# ---------------------------------------------------------------- resultados (MEC TK-32, D36: lamina CLARA)
MRS = MATD + "Results/"
jink = custom("JourneyInkPS", "JourneyInkPS.hlsl",
              [("C", TX("Card", "RGB"))] + [(n, P(n, "RGB" if n == "Tinta" else "")) for n in ("Gamma", "Fade", "InkGain", "InkDark", "Tinta", "TextoAlfa")],
              extra_heads=())
jink["additionalOutputs"] = [{"outputName": "Alpha", "outputType": "CMOT_Float1"}]
journey_ink = mat(MRS + "M_JourneyCardInk_SC", {"shadingModel": "MSM_Unlit", "blendMode": "BLEND_Translucent", "twoSided": True,
                                                "floatPrecisionMode": FULL, "bUseTranslucencyVertexFog": False},
                  [S("Gamma", 1.0, "1 - Tarjeta"), S("Fade", 1.0, "1 - Tarjeta"), S("InkGain", 1.6, "2 - Tinta"),
                   S("InkDark", 0.55, "2 - Tinta"), Vv("Tinta", lin("4A4744"), "2 - Tinta"), S("TextoAlfa", 0.95, "2 - Tinta")],
                  [UVn(0)], [jink],
                  [{"from": {"kind": "custom", "desc": "JourneyInkPS", "pin": "return"}, "prop": "MP_EmissiveColor"},
                   {"from": {"kind": "custom", "desc": "JourneyInkPS", "pin": "Alpha"}, "prop": "MP_Opacity"}],
                  textures=[TEX("Card", "/Engine/EngineResources/DefaultTexture", "SAMPLERTYPE_Color", 0, "1 - Tarjeta")])
results = {"materials": [journey_ink], "instances": [], "assign": {}}

# ---------------------------------------------------------------- protoameba (V7-010; se construye en V7-206, con REV previa)
# NO se arma desde cero: se DUPLICA M_ProtoSoul (y M_ProtoSoul_HUD) y se intercala un Custom entre su color y el Emissive.
# Lo hace proto_v7_mat.py (modos leer / duplicar / cirugia / instancias).
MPS = MATD + "ProtoSoul/"
PSRC = "/Game/SoulCharger/Core/ProtoSoul/"
proto_custom = custom("ProtoMattePS", "ProtoMattePS.hlsl",
                      [("Alb", {"kind": "viejo"}), ("N", N("NWS")), ("V", N("CV")), ("Px", N("PXP", "PixelPosition"))] + FAM_IN +
                      [("Exposure", P("Exposure")), ("Pastel", P("Pastel"))])
proto = {"materials": [], "instances": [], "assign": {}, "mpcs": [],
         "proto": {"duplicados": [{"src": PSRC + "M_ProtoSoul", "dst": MPS + "M_ProtoSoulV7_SC", "opaco": True},
                                  {"src": PSRC + "M_ProtoSoul_HUD", "dst": MPS + "M_ProtoSoulV7Top_SC", "opaco": False}],
                   "params": [S("Exposure", 0.85, "V7 - Mate"), S("Pastel", 0.25, "V7 - Mate"), S("Opacity", 1.0, "V7 - Mate")],
                   "nodes": [NV, CV, PX] + FAM_NODES, "custom": proto_custom,
                   # MI nuevas = copia de TODOS los valores de la MI de hoy, con el padre V7
                   "copias": [{"src": "/Game/SoulCharger/Shared/HUD/Materials/MI_ChargeSoul_SC", "dst": MPS + "MI_ChargeSoulV7_SC", "parent": MPS + "M_ProtoSoulV7_SC"},
                              {"src": "/Game/SoulCharger/Shared/HUD/Materials/MI_ChargeSoulTop_SC", "dst": MPS + "MI_ChargeSoulTopV7_SC", "parent": MPS + "M_ProtoSoulV7Top_SC"},
                              {"src": "/Game/SoulCharger/Shared/HUD/Materials/MI_HUDRingSoul_SC", "dst": MPS + "MI_HUD2RingSoul_SC", "parent": MPS + "M_ProtoSoulV7_SC"},
                              {"src": "/Game/SoulCharger/Shared/HUD/Materials/MI_HUDSister_SC", "dst": MPS + "MI_HUD2Sister_SC", "parent": MPS + "M_ProtoSoulV7_SC"}] +
                             [{"src": "/Game/SoulCharger/Obra/Titles/MI_CreditStar_%d" % i, "dst": MPS + "MI_CreditStarV7_%d" % i,
                               "parent": MPS + "M_ProtoSoulV7_SC"} for i in range(5)]}}

PLANES = {"hall4titulo": hall4titulo, "amebaq": amebaq, "ameba": ameba, "ameba_na": ameba_na, "mindclaro": mindclaro, "hang2": hang2, "hall3": hall3, "hud3": hud3, "scanplat": scanplat, "orb": orb, "paleta_domo": paleta_domo, "familia": familia, "sensor": sensor, "mando": mando, "paleta": paleta, "contenedor": dict(contenedor, materials=[m for m in contenedor["materials"] if "/M_Contenedor" in m["material"]],
                                 assign={k: v for k, v in contenedor["assign"].items() if "Contenedor" in k.rsplit("/", 1)[1]}),
          "hud2": dict(contenedor, materials=[m for m in contenedor["materials"] if "/M_HUD2" in m["material"]],
                       assign={k: v for k, v in contenedor["assign"].items() if "HUD2" in k.rsplit("/", 1)[1]}),
          "hall2": hall2, "panel": panel, "portal": portal, "results": results, "proto": proto}

if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    for k, v in PLANES.items():
        v.setdefault("mpcs", [])
        p = os.path.join(OUT, "plan_%s.json" % k)
        json.dump(v, open(p, "w", encoding="utf-8"), separators=(",", ":"))
        print("PLAN_OK %-11s %d materiales %d instancias %d mallas %d mpc -> %s" % (
            k, len(v["materials"]), len(v["instances"]), len(v["assign"]), len(v["mpcs"]), os.path.relpath(p, AQUI)))
