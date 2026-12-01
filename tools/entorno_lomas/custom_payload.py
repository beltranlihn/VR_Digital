# -*- coding: utf-8 -*-
"""custom_payload.py <custom> <material_ref> <map.json> -> imprime el JSON (string) de ObjectTools.set_properties de un Custom:
code + outputType + description + inputs CONECTADOS (cada input con su expression/outputIndex) + additionalOutputs.
map.json: {nombre_de_entrada: [sufijo_de_la_expresion, outputIndex]}"""
import json, sys, os
SAL = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "VR_Test", "Saved", "ClaudeScripts", "EntornoLomas")
cs = json.load(open(os.path.join(SAL, "codes.json"), encoding="utf-8"))
name, mat, mp = sys.argv[1], sys.argv[2], json.loads(open(sys.argv[3], encoding="utf-8").read())
c = cs[name]
ins = []
for n, t in c["inputs"]:
    suf, oi = mp[n]
    ins.append({"inputName": n, "input": {"expression": {"refPath": mat + ":" + suf}, "outputIndex": oi}})
NL = chr(10)
code = NL.join(l for l in c["code"].split(NL) if not l.strip().startswith("//"))
v = {"code": code, "outputType": c["otype"], "description": name.split("_")[0] if name.startswith("LomaPS") else name, "inputs": ins,
     "additionalOutputs": [{"outputName": o, "outputType": t} for o, t in c["extra"]]}
print(json.dumps(v, separators=(",", ":")))
