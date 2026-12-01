# -*- coding: utf-8 -*-
"""gen_pollen.py - SM_LomaPollen_SC (PLAN-V2 3.4): el POLEN del Entorno Lomas = la misma codificacion que el polvo de Breath
(vida_model.encode, la lee DustVS sin cambios) pero 160 motas de base entre 2 y 14 m y ninguna de rafaga. El actor va en el ojo
(0, 0, 520); el piso del mirador queda 120 cm debajo (floor_rel -120).
  "C:\\Program Files\\Blender Foundation\\Blender 5.2\\blender.exe" --background --factory-startup --python gen_pollen.py
Salida: VR_Test/Saved/ClaudeScripts/EntornoLomas/SM_LomaPollen_SC.fbx (+ VERIF de gen_valley_dust)."""
import os
import sys

AQUI = os.path.dirname(os.path.abspath(__file__))
SK = os.path.abspath(os.path.join(AQUI, "..", "..", ".claude", "skills", "unreal-vr", "scripts"))
sys.path.insert(0, SK)
import numpy as np  # noqa: E402
import vida_model as vm  # noqa: E402
import gen_valley_dust as g  # noqa: E402

vm.R_BASE_MIN, vm.R_BASE_MAX = 200.0, 1400.0
sd = vm.seeds(n_base=160, n_gust=1, seed=20261121, floor_rel=-120.0)
# sin rafaga: se descarta la unica mota de rafaga (seeds no acepta 0)
for k in ("n", "f", "b", "ph1", "ph2", "ph3"):
    sd[k] = sd[k][:160]
sd["P0"] = sd["P0"][:160]
sd["n_gust"] = 0
enc = vm.encode(sd)
out = os.path.abspath(os.path.join(AQUI, "..", "..", "VR_Test", "Saved", "ClaudeScripts", "EntornoLomas"))
g.limpiar()
ob = g.nube("SM_LomaPollen_SC", enc)
ruta = g.exportar(ob, out)
r = np.linalg.norm(sd["P0"], axis=1)
print("LISTO %s verts=%d r=%.0f-%.0f cm zmin=%.0f -> %s" % (ob.name, len(ob.data.vertices), r.min(), r.max(), sd["P0"][:, 2].min(), ruta))
g.verificar(ruta, enc, sd)
