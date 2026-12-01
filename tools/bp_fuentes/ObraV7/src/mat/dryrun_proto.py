# -*- coding: utf-8 -*-
"""dryrun_proto.py - MAT V7-206: corre proto_v7_mat.py (leer -> duplicar -> cirugia x2 -> instancias x2) contra el editor
simulado de la skill, con un M_ProtoSoul FALSO armado como el de hoy (cadena de color -> Emissive, opacidad, WPO), y
comprueba: el Custom queda entre el color de hoy y el Emissive, el WPO no se toca, V7 sin Opacity y Top con Opacity = param,
la segunda vuelta no duplica nada y las MI copian todos los valores.
Uso: python dryrun_proto.py
"""
import json
import os
import sys

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)
import dryrun_v7_mat as V  # noqa: E402  (trae el editor simulado de la skill, extendido)

D = V.D
D.OUTS.update({"Fresnel": [""], "LinearInterpolate": [""]})
D.INS.update({"LinearInterpolate": ["A", "B", "Alpha"]})
fallas = []


def chk(lbl, ok, info=""):
    print(("OK    " if ok else "FALLA ") + lbl + ("  " + info if info else ""))
    if not ok:
        fallas.append(lbl)


class Ed(V.Ed):
    def t_duplicate(self, path, new_path):
        if new_path in self.assets:
            raise RuntimeError("ya existe")
        self.assets[new_path] = self.assets[path]
        a, b = path + "." + path.rsplit("/", 1)[1], new_path + "." + new_path.rsplit("/", 1)[1]
        mp = {}
        for r in list(self.ex):
            if r.startswith(a + ":"):
                nr = b + r[len(a):]
                mp[r] = nr
                self.ex[nr] = json.loads(json.dumps(self.ex[r]))
        for nr in mp.values():
            self.ex[nr]["links"] = {k: (mp.get(f, f), o) for k, (f, o) in self.ex[nr]["links"].items()}
        for (m, prop), (f, o) in list(self.outputs.items()):
            if m == a:
                self.outputs[(b, prop)] = (mp[f], o)
        pa = path + "#props"
        if pa in self.assets:
            self.assets[new_path + "#props"] = dict(self.assets[pa])
        return True

    def t_get_property_input(self, material, material_property):
        x = self.outputs.get((material["refPath"], material_property))
        return None if x is None else {"expression": {"refPath": x[0]}, "outputName": x[1]}

    def t_get_expression_inputs(self, expression):
        e = self.ex[expression["refPath"]]
        return [{"inputName": k, "expression": {"refPath": f}, "outputName": o} for k, (f, o) in e["links"].items()]

    def t_disconnect_from_output(self, material, material_property):
        self.outputs.pop((material["refPath"], material_property), None)
        return True

    def t_create(self, folder_path, asset_name, parent):
        p = folder_path + "/" + asset_name
        if p in self.assets:
            raise RuntimeError("ya existe")
        self.assets[p] = "mi:" + parent["refPath"]
        self.assets[p + "#props"] = {}
        self.mi = getattr(self, "mi", {})
        self.mi[p] = {}
        return {"refPath": p + "." + asset_name}

    def t_set_scalar_parameter(self, instance, name, value):
        self.mi[instance["refPath"].split(".")[0]][name] = value
        return True

    t_set_vector_parameter = t_set_scalar_parameter
    t_set_texture_parameter = t_set_scalar_parameter


def falso(ed, path, translucido):
    """un M_ProtoSoul de juguete: Fresnel -> Lerp(CoreColor, RimColor) -> Emissive; OpacityCore -> Opacity; WPO."""
    ed.assets[path] = "material"
    m = path + "." + path.rsplit("/", 1)[1]
    ed.assets[path + "#props"] = {"blendMode": "BLEND_Translucent", "bDisableDepthTest": not translucido is False}
    def add(cls, **pr):
        r = ed.t_add_expression({"refPath": m}, {"refPath": "/Script/Engine.MaterialExpression" + cls})["refPath"]
        ed.ex[r]["props"].update(pr)
        return r
    core = add("VectorParameter", ParameterName="CoreColor", DefaultValue={"r": 0.25, "g": 0.7, "b": 1, "a": 1})
    rim = add("VectorParameter", ParameterName="RimColor", DefaultValue={"r": 0.16, "g": 0.15, "b": 1, "a": 1})
    fr = add("Fresnel")
    lp = add("LinearInterpolate")
    ed.ex[lp]["links"] = {"A": (core, "RGB"), "B": (rim, "RGB"), "Alpha": (fr, "")}
    op = add("ScalarParameter", ParameterName="OpacityCore", DefaultValue=0.2)
    wpo = add("VectorParameter", ParameterName="FloatAmount", DefaultValue={"r": 1.5, "g": 1.4, "b": 1.6, "a": 0})
    ed.outputs[(m, "MP_EmissiveColor")] = (lp, "")
    ed.outputs[(m, "MP_Opacity")] = (op, "")
    ed.outputs[(m, "MP_WorldPositionOffset")] = (wpo, "RGB")
    return m, lp, wpo


def main():
    plan = json.load(open(os.path.join(V.OUT, "plan_proto.json"), encoding="utf-8"))["proto"]
    ed = Ed()
    origen = {}
    for d in plan["duplicados"]:
        origen[d["src"]] = falso(ed, d["src"], not d["opaco"])
    ed.assets["/Game/SoulCharger/ObraV7/Materials/MPC_V7Mate_SC"] = "mpc"
    for c in plan["copias"]:
        ed.assets[c["src"]] = "mi"
        ed.assets[c["src"] + "#props"] = {"scalarParameterValues": [{"parameterInfo": {"name": "FloatScale"}, "parameterValue": 0.05}],
                                          "vectorParameterValues": [{"parameterInfo": {"name": "CoreColor"}, "parameterValue": {"r": 1, "g": 0.2, "b": 0.3, "a": 1}},
                                                                    {"parameterInfo": {"name": "FloatAmount"}, "parameterValue": {"r": 1.5, "g": 1.4, "b": 1.6, "a": 0}}],
                                          "textureParameterValues": []}
    code = open(os.path.join(AQUI, "proto_v7_mat.py"), encoding="utf-8").read()

    def corre(mode):
        c = code.replace("MODE = 'leer'", "MODE = %r" % mode)
        ns = {"execute_tool": ed.call}
        exec(compile(c, "proto_v7_mat.py", "exec"), ns)
        chk("proto/%s: define run() y no lo llama (gotcha 493)" % mode, "run" in ns and "result" not in ns)
        return ns["run"]()

    r = corre("leer")
    chk("leer: sin errores y sin escribir", "err" not in r and not r["log"], json.dumps(r)[:300])
    n0 = len(ed.ex)
    chk("leer: no creo expresiones", len(ed.ex) == n0)
    for vuelta in (1, 2):
        r = corre("duplicar")
        chk("duplicar v%d" % vuelta, "err" not in r and not r["log"], json.dumps(r)[:200])
        r = corre("cirugia")
        chk("cirugia v%d sin errores" % vuelta, "err" not in r and not r["log"] and all("err" not in v for k, v in r.items() if isinstance(v, dict)), json.dumps(r)[:500])
        cnt = len(ed.ex)
        for d in plan["duplicados"]:
            m = d["dst"] + "." + d["dst"].rsplit("/", 1)[1]
            em = ed.outputs.get((m, "MP_EmissiveColor"))
            cu = em and ed.ex[em[0]]
            alb = cu and cu["links"].get("Alb")
            lp_orig = origen[d["src"]][1]
            lp_dup = d["dst"] + "." + d["dst"].rsplit("/", 1)[1] + lp_orig[len(d["src"] + "." + d["src"].rsplit("/", 1)[1]):]
            chk("%s v%d: Emissive = ProtoMattePS y su Alb = el color de hoy" % (d["dst"].rsplit("/", 1)[1], vuelta),
                bool(cu) and cu["cls"] == "Custom" and cu["props"].get("Description") == "ProtoMattePS" and alb and alb[0] == lp_dup,
                str(alb))
            chk("%s v%d: todas las entradas del Custom conectadas" % (d["dst"].rsplit("/", 1)[1], vuelta),
                bool(cu) and len(cu["links"]) == len(plan["custom"]["inputs"]), "%d de %d" % (len(cu["links"]) if cu else 0, len(plan["custom"]["inputs"])))
            w = ed.outputs.get((m, "MP_WorldPositionOffset"))
            chk("%s v%d: WPO intacto" % (d["dst"].rsplit("/", 1)[1], vuelta), w is not None and ed.ex[w[0]]["props"].get("ParameterName") == "FloatAmount")
            op = ed.outputs.get((m, "MP_Opacity"))
            if d["opaco"]:
                chk("%s v%d: opaco y sin Opacity" % (d["dst"].rsplit("/", 1)[1], vuelta), op is None and
                    ed.assets.get(d["dst"] + "#props", {}).get("blendMode") == "BLEND_Opaque")
            else:
                chk("%s v%d: Top con Opacity = parametro Opacity" % (d["dst"].rsplit("/", 1)[1], vuelta),
                    op is not None and ed.ex[op[0]]["props"].get("ParameterName") == "Opacity")
            # el original NO se toco
            mo = d["src"] + "." + d["src"].rsplit("/", 1)[1]
            chk("%s v%d: el original sigue igual" % (d["src"].rsplit("/", 1)[1], vuelta),
                ed.outputs.get((mo, "MP_EmissiveColor"), (None,))[0] == lp_orig and (mo, "MP_Opacity") in ed.outputs)
        if vuelta == 1:
            c1 = cnt
        else:
            chk("cirugia idempotente (%d -> %d expresiones)" % (c1, cnt), c1 == cnt)
        r = corre("instancias")
        okc = all(isinstance(v, dict) and v["copiados"].split(" de ")[0] == v["copiados"].split(" de ")[1] == "3" for v in r.values() if isinstance(v, dict) and "copiados" in v)
        chk("instancias v%d: %d MI, 3 de 3 valores cada una" % (vuelta, len(plan["copias"])), okc and len([k for k in r if k.startswith("MI_")]) == len(plan["copias"]), json.dumps(r)[:300])
    for c in plan["copias"]:
        chk("%s: padre %s" % (c["dst"].rsplit("/", 1)[1], c["parent"].rsplit("/", 1)[1]), ed.assets.get(c["dst"], "").startswith("mi:" + c["parent"]))
    print("\n%s" % ("TODO OK" if not fallas else "%d FALLAS: %s" % (len(fallas), fallas[:10])))
    return 1 if fallas else 0


if __name__ == "__main__":
    sys.exit(main())
