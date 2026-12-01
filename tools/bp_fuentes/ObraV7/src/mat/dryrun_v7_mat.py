# -*- coding: utf-8 -*-
"""dryrun_v7_mat.py - MAT V7: verifica SIN Unreal lo que se va a construir en el turno V7-102/103.
  1. HLSL: cada Custom de cada plan se envuelve como lo hace Unreal (una funcion con sus entradas tipadas) y se compila
     con el dxc del Windows SDK (ps_6_0). Atrapa errores de sintaxis, nombres sin declarar, tipos.
  2. Script: corre apply_v7_mat.py (modos mpc, masters, instances, assign; DOS vueltas: idempotencia) contra el editor
     SIMULADO de la skill (unreal-vr/scripts/dryrun_material_script.py: pines por clase, conectar a un pin inexistente
     FALLA, resetear Inputs suelta conexiones), extendido con las clases que usan estos materiales.
Uso: python dryrun_v7_mat.py            -> TODO OK o la lista de fallas (codigo de salida 1)
"""
import glob
import json
import os
import subprocess
import sys
import tempfile

AQUI = os.path.dirname(os.path.abspath(__file__))
RAIZ = os.path.abspath(os.path.join(AQUI, "..", "..", "..", "..", "..", ".."))
OUT = os.path.abspath(os.path.join(AQUI, "..", "..", "out", "mat"))
sys.path.insert(0, os.path.join(RAIZ, ".claude", "skills", "unreal-vr", "scripts"))
import dryrun_material_script as D  # noqa: E402

PKGS = ["hall4titulo", "familia", "sensor", "mando", "paleta", "paleta_domo", "orb", "scanplat", "hud3", "hall3", "hang2", "mindclaro", "ameba", "ameba_na", "amebaq", "contenedor", "hud2", "hall2", "panel", "portal", "results"]
fallas = []


def chk(lbl, ok, info=""):
    print(("OK    " if ok else "FALLA ") + lbl + ("  " + info if info else ""))
    if not ok:
        fallas.append(lbl)


# ---------------------------------------------------------------- 1. HLSL
DXC = sorted(glob.glob(r"C:\Program Files (x86)\Windows Kits\10\bin\*\x64\dxc.exe"))
F4 = {"F_" + n for n in ("Luz", "Sombra", "AmbTop", "AmbBot", "Borde", "BordeColor", "Salida")}


def tipo(src, plan_mat):
    k = src["kind"]
    if k == "param":
        p = next(x for x in plan_mat["params"] if x["name"] == src["param"])
        if p["kind"] == "vector":
            return "float4" if src.get("pin") == "RGBA" else "float3"
        if p["kind"] == "texobj":
            return "Texture2D"
        return "float"
    if k == "tex":
        return {"RGB": "float3", "RGBA": "float4"}.get(src["pin"], "float")
    if k == "node":
        d = src["desc"]
        if d in F4:
            return "float4"
        if d.startswith("UV") or d == "VI_PX":
            return "float2"
        if d == "PXP":
            return "float2"
        if d in ("TIME66", "TIME_W", "CPD0", "HALL_L", "FRAME_L", "CURVE_R", "SGN", "TIME"):
            return "float"
        return "float3"
    if k in ("custom", "viejo"):
        return "float3"
    raise ValueError(k)


def hlsl():
    if not DXC:
        chk("hlsl: dxc del Windows SDK", False, "no se encontro dxc.exe")
        return
    dxc = DXC[-1]
    n = 0
    for pkg in PKGS:
        plan = json.load(open(os.path.join(OUT, "plan_%s.json" % pkg), encoding="utf-8"))
        mats = list(plan["materials"])
        if pkg == "familia":
            pp = json.load(open(os.path.join(OUT, "plan_proto.json"), encoding="utf-8"))["proto"]
            mats.append({"material": "/proto/M_ProtoSoulV7_SC", "params": pp["params"], "customs": [pp["custom"]]})
        for M in mats:
            for c in M["customs"]:
                RT = {"CMOT_Float1": "float", "CMOT_Float2": "float2", "CMOT_Float3": "float3", "CMOT_Float4": "float4"}.get(c["outputType"], "float3")
                RET = {"float": "float4(r, 0.0, 0.0, 1.0)", "float2": "float4(r, 0.0, 1.0)", "float3": "float4(r, 1.0)", "float4": "r"}[RT]
                TEXG = "".join("Texture2D G_%s;\n" % e["name"] for e in c["inputs"] if tipo(e["src"], M) == "Texture2D")
                args = ", ".join(["%s %s" % (tipo(e["src"], M), e["name"]) for e in c["inputs"]] +
                                 ["out %s %s" % ({"CMOT_Float2": "float2", "CMOT_Float3": "float3", "CMOT_Float4": "float4"}.get(a["outputType"], "float"), a["outputName"]) for a in c.get("additionalOutputs", [])])
                src = (TEXG + "struct FMaterialPixelParameters { float4 SvPosition; };\n"
                       + RT + " CustomExpression0(FMaterialPixelParameters Parameters, %s)\n{\n%s\n}\n"
                       "float4 main(float4 pos : SV_Position) : SV_Target {\n  FMaterialPixelParameters P; P.SvPosition = pos;\n"
                       "  %s" + RT + " r = CustomExpression0(P, %s);\n  return " + RET + ";\n}\n") % (
                    args, c["code"], "".join("%s %s; " % ({"CMOT_Float2": "float2", "CMOT_Float3": "float3", "CMOT_Float4": "float4"}.get(a["outputType"], "float"), a["outputName"]) for a in c.get("additionalOutputs", [])),
                    ", ".join([("G_" + e["name"]) if tipo(e["src"], M) == "Texture2D" else "(%s)0.5" % tipo(e["src"], M) for e in c["inputs"]] +
                              [a["outputName"] for a in c.get("additionalOutputs", [])]))
                fd, path = tempfile.mkstemp(suffix=".hlsl")
                os.write(fd, src.encode("utf-8"))
                os.close(fd)
                r = subprocess.run([dxc, "-T", "ps_6_0", "-E", "main", "-HV", "2018", path], capture_output=True, text=True)
                os.remove(path)
                err = [l for l in (r.stderr or "").splitlines() if "error" in l or "warning" in l]
                chk("hlsl %s / %s (%d entradas)" % (M["material"].rsplit("/", 1)[1], c["desc"], len(c["inputs"])),
                    r.returncode == 0 and not any("error" in l for l in err), " | ".join(err)[:400])
                n += 1
    print("      (%d Custom compilados con %s)" % (n, os.path.basename(os.path.dirname(os.path.dirname(dxc)))))


# ---------------------------------------------------------------- 2. script contra el editor simulado
D.OUTS.update({"TextureSampleParameter2D": ["RGB", "R", "G", "B", "A", "RGBA"], "VertexNormalWS": [""],
               "ScreenPosition": ["ViewportUV", "PixelPosition"], "CollectionParameter": [""], "Time": [""],
               "Constant3Vector": [""], "CustomPrimitiveData": [""],
               "TwoSidedSign": [""], "PreSkinnedPosition": [""], "ObjectPositionWS": [""], "CameraPositionWS": [""],
               "TextureObjectParameter": [""], "ComponentMask": [""]})
D.INS.update({"TextureSampleParameter2D": ["UVs"], "ComponentMask": ["None"]})
D.MP_OK |= {"MP_WorldPositionOffset", "MP_Opacity"}


class Ed(D.Editor):
    def __init__(self):
        super().__init__()
        self.slots = {}

    def t_create_parameter_collection(self, folder_path, asset_name):
        p = folder_path + "/" + asset_name
        if p in self.assets:
            raise RuntimeError("ya existe")
        self.assets[p] = "mpc"
        return {"refPath": p + "." + asset_name}

    def t_get_material_slots(self, mesh):
        return list(self.slots.get(mesh["refPath"].split(".")[0], []))

    def t_set_material(self, mesh, slot_name, material):
        m = mesh["refPath"].split(".")[0]
        if slot_name not in self.slots.get(m, []):
            raise RuntimeError("slot %s no existe en %s" % (slot_name, m))
        if material["refPath"].split(".")[0] not in self.assets:
            raise RuntimeError("material inexistente " + material["refPath"])
        return True

    def t_set_scalar_parameter(self, instance, name, value):
        return True

    def t_set_vector_parameter(self, instance, name, value):
        return True

    def t_set_texture_parameter(self, instance, name, value):
        if value["refPath"].split(".")[0] not in self.assets:
            raise RuntimeError("textura inexistente")
        return True


def run_apply(ed, pkg, mode):
    code = open(os.path.join(AQUI, "apply_v7_mat.py"), encoding="utf-8").read()
    code = code.replace("PKG = 'sensor'", "PKG = %r" % pkg).replace("MODE = 'check'", "MODE = %r" % mode)
    ns = {"execute_tool": ed.call}
    exec(compile(code, "apply_v7_mat.py", "exec"), ns)
    chk("script %s/%s: define run() y NO llama a run() al final (gotcha 493)" % (pkg, mode), "run" in ns and "result" not in ns)
    return ns["run"]()


def script():
    ed = Ed()
    # lo que ya existe en el proyecto (lo que el plan lee o usa de padre) + lo que importa MEC
    for pkg in PKGS:
        plan = json.load(open(os.path.join(OUT, "plan_%s.json" % pkg), encoding="utf-8"))
        for M in plan["materials"]:
            for t in M.get("textures", []):
                ed.assets[t["default"]] = "texture"
            for n in M.get("nodes", []):
                if n["cls"].endswith("CollectionParameter"):
                    ed.assets[n["props"]["Collection"]["refPath"].split(".")[0]] = "mpc"
        for I in plan["instances"]:
            if "/ObraV7/" not in I["parent"]:
                ed.assets[I["parent"]] = "material"
            for v in I["textures"].values():
                ed.assets[v] = "texture"
        for mesh, slots in plan["assign"].items():
            ed.assets[mesh] = "mesh"
            ed.slots[mesh] = list(slots.keys())
    for pkg in PKGS:
        plan = json.load(open(os.path.join(OUT, "plan_%s.json" % pkg), encoding="utf-8"))
        rc = run_apply(ed, pkg, "check")
        chk("%s/check: nada falta (con lo importado por MEC simulado)" % pkg, "err" not in rc and not rc["check"]["faltan"], json.dumps(rc)[:300])
        cuenta = []
        for vuelta in (1, 2):
            if plan.get("mpcs"):
                r = run_apply(ed, pkg, "mpc")
                chk("%s/mpc v%d sin errores" % (pkg, vuelta), "err" not in r and not r["log"], json.dumps(r)[:300])
            r = run_apply(ed, pkg, "masters")
            chk("%s/masters v%d sin errores" % (pkg, vuelta), "err" not in r and not r["log"], json.dumps(r.get("log") or r.get("err"))[:400])
            for M in plan["materials"]:
                nm = M["material"].rsplit("/", 1)[1]
                o = r.get(nm, {})
                cols = {n["props"]["Collection"]["refPath"] for n in M["nodes"] if n["cls"].endswith("CollectionParameter")}
                chk("%s: lee %d MPC (maximo 2, REV M-a)" % (nm, len(cols)), len(cols) <= 2, str(sorted(cols)))
                okc = all(v["conectadas"] == v["entradas"] and not v["fallos"] for v in o.get("customs", {}).values()) and \
                    len(o.get("customs", {})) == len(M["customs"])
                chk("%s v%d: todas las entradas de los %d Custom conectadas" % (nm, vuelta, len(M["customs"])), okc, json.dumps(o.get("customs"))[:300])
                chk("%s v%d: enlaces %s y salidas %s" % (nm, vuelta, o.get("enlaces"), o.get("salidas")),
                    o.get("enlaces", "").split(" de ")[0] == o.get("enlaces", "x de y").split(" de ")[1]
                    and o.get("salidas", "").split(" de ")[0] == o.get("salidas", "x de y").split(" de ")[1])
                chk("%s v%d: sin parametros sobrantes" % (nm, vuelta), not o.get("params_sobrantes"), str(o.get("params_sobrantes")))
                # salidas en el grafo simulado
                mref = M["material"] + "." + nm
                props = {o_["prop"] for o_ in M["outputs"]}
                chk("%s v%d: %s conectadas en el material" % (nm, vuelta, sorted(props)),
                    all((mref, p) in ed.outputs for p in props))
            r2 = run_apply(ed, pkg, "instances")
            chk("%s/instances v%d" % (pkg, vuelta), "err" not in r2 and not r2["log"] and
                all(v.split(" de ")[0] == v.split(" de ")[1] for v in r2["instancias"].values()), json.dumps(r2)[:300])
            r3 = run_apply(ed, pkg, "assign")
            chk("%s/assign v%d" % (pkg, vuelta), "err" not in r3 and not r3["log"] and
                all(v.split(" de ")[0] == v.split(" de ")[1] for v in r3["slots"].values()), json.dumps(r3)[:300])
            cuenta.append(len(ed.ex))
        chk("%s: idempotente (expresiones %s)" % (pkg, cuenta), cuenta[0] == cuenta[1])
    print("      (%d llamadas a tools simuladas, %d expresiones)" % (ed.calls, len(ed.ex)))


if __name__ == "__main__":
    hlsl()
    script()
    print("\n%s" % ("TODO OK" if not fallas else "%d FALLAS: %s" % (len(fallas), fallas[:12])))
    sys.exit(1 if fallas else 0)
