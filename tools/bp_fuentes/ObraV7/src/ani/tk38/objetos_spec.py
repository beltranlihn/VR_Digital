# -*- coding: utf-8 -*-
"""objetos_spec.py (ANI, TK-38) - los actores "objeto armable" del laboratorio de MEC, uno por modelo, como DATOS.
  python objetos_spec.py        -> prueba en seco: comprueba en disco cada asset y escribe out/ani/tk38_objetos_spec.json
                                   (lo lee tk38_objetos_mcp.py en el turno)
Cada objeto: un BP Actor en /Game/SoulCharger/ObraV7/Blueprints/Lab/ con raiz Scene, el SK (tag ArmadoSK), sus estaticas de uso
(tag ArmadoUso), ondas (tag ArmadoOnda) y BPC_ArmadoV7_SC en MODO DIRECTO (bSeguirAparicion false, bStartArmado true) con las tomas
y los sonidos de TK-33. La raiz del actor = el marco del objeto (el mismo de los rigs): el laboratorio cuelga el actor del grip y le
pone la pose copiada de la fuente; nada se acomoda adentro.
"""
import json
import os

RAIZ = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), *[".."] * 7))
CONT = os.path.join(RAIZ, "VR_Test", "Content")
OUT = os.path.join(RAIZ, "VR_Test", "Saved", "ClaudeScripts", "ObraV7", "out", "ani")
M = "/Game/SoulCharger/ObraV7/Modelos/"
AU = "/Game/SoulCharger/ObraV7/Audio/Objetos/"
MAT = "/Game/SoulCharger/ObraV7/Materials/"
CARPETA = "/Game/SoulCharger/ObraV7/Blueprints/Lab"


def r(p):
    n = p.split("/")[-1]
    return p + "." + n


def mando(lado):
    s = "" if lado == "R" else "L_"
    piv = (1.565, 2.432, -0.145) if lado == "R" else (-1.565, 2.432, -0.145)
    return {
        "bp": CARPETA + "/BP_ObjMando%sV7_SC" % lado,
        "comps": [
            {"nombre": "SK", "clase": "/Script/Engine.SkeletalMeshComponent", "tags": ["ArmadoSK"],
             "props": {"skeletalMeshAsset": r(M + "MandoV2/SK_Mando2_%s_SC" % lado)}},
            {"nombre": "Cuerpo", "clase": "/Script/Engine.StaticMeshComponent", "tags": ["ArmadoUso"],
             "props": {"staticMesh": r(M + "MandoV2/SM_Mando2_Cuerpo_%s_SC" % lado), "overrideMaterials": [r(MAT + "MandoV2/MI_Mando2_SC")]}},
            # el gatillo con el origen en la bisagra (LEEME MandoV2): lo gira el laboratorio (un solo escritor) sobre HingeAxis
            {"nombre": "Gatillo", "clase": "/Script/Engine.StaticMeshComponent", "tags": ["ArmadoUso"], "loc": piv,
             "props": {"staticMesh": r(M + "MandoV2/SM_Mando2_Gatillo_%s_SC" % lado), "overrideMaterials": [r(MAT + "MandoV2/MI_Mando2_SC")]}},
        ],
        "armado": {"AnimArmar": r(M + "MandoV2/A_Mando2_%sArmado_SC" % s), "AnimDesarmar": r(M + "MandoV2/A_Mando2_%sDesarmado_SC" % s),
                   "SonidoIn": r(AU + "MotionControllerIn_SC"), "SonidoOut": r(AU + "MotionControllerOut_SC")},
    }


OBJETOS = [
    mando("R"),
    mando("L"),
    {"bp": CARPETA + "/BP_ObjSensorV7_SC",
     "comps": [
         {"nombre": "SK", "clase": "/Script/Engine.SkeletalMeshComponent", "tags": ["ArmadoSK"],
          "props": {"skeletalMeshAsset": r(M + "SensorBio/SK_Sensor4_SC"), "overrideMaterials": [r(MAT + "SensorBio/MI_Sensor4_SC")]}},
         {"nombre": "Cuerpo", "clase": "/Script/Engine.StaticMeshComponent", "tags": ["ArmadoUso"],
          "props": {"staticMesh": r(M + "SensorBio/SM_Sensor4_SC"), "overrideMaterials": [r(MAT + "SensorBio/MI_Sensor4_SC")]}},
         {"nombre": "Ondas", "clase": "/Script/Engine.StaticMeshComponent", "tags": ["ArmadoOnda"],
          "props": {"staticMesh": r(M + "SensorBio/SM_Sensor4Waves_SC"), "overrideMaterials": [r(MAT + "SensorBio/M_Sensor4Waves_SC")]}},
     ],
     "armado": {"AnimArmar": r(M + "SensorBio/A_Sensor4_Armado_SC"), "AnimDesarmar": r(M + "SensorBio/A_Sensor4_Desarmado_SC"),
                "SonidoIn": r(AU + "BreathSensorIn_SC"), "SonidoOut": r(AU + "BreathSensorOut_SC")}},
    # la paleta SIN estaticas: armada y quieta queda el SK visible en su pose de reposo (= el ultimo cuadro del armado). Las 11
    # piezas sueltas son para la mecanica (MEC, TK-18b); el laboratorio solo muestra y ubica.
    {"bp": CARPETA + "/BP_ObjPaletaV7_SC",
     "comps": [
         {"nombre": "SK", "clase": "/Script/Engine.SkeletalMeshComponent", "tags": ["ArmadoSK"],
          "props": {"skeletalMeshAsset": r(M + "PaletaDibujo/SK_PaletteTerr4_SC"), "overrideMaterials": [r(MAT + "PaletaDibujo/M_PaletteTerr4_SC")]}},
     ],
     "armado": {"AnimArmar": r(M + "PaletaDibujo/A_PaletteTerr4_Armado_SC"), "AnimDesarmar": r(M + "PaletaDibujo/A_PaletteTerr4_Desarmado_SC"),
                "SonidoIn": r(AU + "PaletteIn_SC"), "SonidoOut": r(AU + "PaletteOut_SC")}},
]
COMUN = {"bSeguirAparicion": False, "bStartArmado": True, "ArmarDur": 1.5, "DesarmarDur": 1.2}


def existe(ref):
    p = ref.split(".")[0]
    return os.path.exists(os.path.join(CONT, *p.replace("/Game/", "").split("/")) + ".uasset")


def main():
    falt = []
    for o in OBJETOS:
        for c in o["comps"]:
            for k, v in c["props"].items():
                for x in (v if isinstance(v, list) else [v]):
                    if not existe(x):
                        falt.append(x)
        for k, v in o["armado"].items():
            if not existe(v):
                falt.append(v)
    out = {"objetos": OBJETOS, "comun": COMUN, "componente": "/Game/SoulCharger/ObraV7/Blueprints/BPC_ArmadoV7_SC.BPC_ArmadoV7_SC_C"}
    json.dump(out, open(os.path.join(OUT, "tk38_objetos_spec.json"), "w", encoding="utf-8"), indent=1)
    print("objetos:", [o["bp"].split("/")[-1] for o in OBJETOS])
    print("assets que faltan en disco:", falt or "ninguno")


if __name__ == "__main__":
    main()
