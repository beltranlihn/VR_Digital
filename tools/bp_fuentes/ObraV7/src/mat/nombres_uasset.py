# -*- coding: utf-8 -*-
"""nombres_uasset.py - MAT V7: lista los FName (texto ASCII) de un .uasset sin abrir Unreal, y cruza los de un material
con los de los Blueprints que lo usan: los nombres comunes son los candidatos a parametros que el BP empuja.
Es una lectura del binario (como deps.py): un nombre comun NO prueba que el BP lo escriba; lo confirma el grafo.
Uso: python nombres_uasset.py <material.uasset> <bp1.uasset> [bp2.uasset ...]  -> json por stdout
"""
import json, re, sys

def nombres(path):
    data = open(path, 'rb').read()
    # tabla de nombres: int32 largo + ascii + \0 ; basta con buscar runs ascii de identificadores
    return set(m.decode() for m in re.findall(rb'[A-Za-z_][A-Za-z0-9_]{2,40}(?=\x00)', data))

if __name__ == '__main__':
    mat = nombres(sys.argv[1])
    out = {'material': sys.argv[1], 'n_material': len(mat), 'cruce': {}}
    for bp in sys.argv[2:]:
        out['cruce'][bp] = sorted(mat & nombres(bp))
    print(json.dumps(out, indent=1, ensure_ascii=False))
