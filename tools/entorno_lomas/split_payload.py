# split_payload.py <payload.txt> -> escribe <payload>.a.txt (todo menos inputs, con inputs vacio) y <payload>.b.txt (solo inputs),
# cada uno como string JSON listo para "values" (comillas escapadas)
import json, sys
p = sys.argv[1]
v = json.loads(open(p, encoding="utf-8").read())
a = dict(v); a["inputs"] = []
b = {"inputs": v["inputs"]}
open(p[:-4] + ".a.txt", "w", encoding="utf-8").write(json.dumps(json.dumps(a, separators=(",", ":"))))
open(p[:-4] + ".b.txt", "w", encoding="utf-8").write(json.dumps(json.dumps(b, separators=(",", ":"))))
