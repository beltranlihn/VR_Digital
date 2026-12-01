# gen_attract_valley_mesh.py (2026-11-17) - SM_AttractValley_SC: la malla del valle de Breath MAS DENSA, solo para Attracting
# (Beltran: "la punta de las montanias se sigue viendo un poco geometrica"). Usa gen_breath_valley.py de la skill tal cual
# (no se toca) cambiando solo: 240 sectores (1,5 grados en vez de 2,5) y aspecto 0,45 en la zona de las colinas (anillos mas
# juntos). Triangulos lejanos ~1,5 x 0,7 grados = ~37 x 17 px en el Quest: siguen grandes (no cargan el pixel shader).
#   "C:\Program Files\Blender Foundation\Blender 5.2\blender.exe" --background --factory-startup --python gen_attract_valley_mesh.py
# Salida: VR_Test/Saved/ClaudeScripts/SM_AttractValley_SC.fbx
import os
import sys

SKILL = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "..",
                                     ".claude", "skills", "unreal-vr", "scripts"))
sys.path.insert(0, SKILL)
import gen_breath_valley as g  # noqa: E402

import os as _os
MEDIA = _os.environ.get("VALLE_MEDIA") == "1"
g.SECTORES = 192 if MEDIA else 240
g.ASPECTO_C = 0.5 if MEDIA else 0.45
g.NOMBRE = "SM_AttractValleyM_SC" if MEDIA else "SM_AttractValley_SC"
rs, n_a = g.radios()
g.ESPERADO_ANILLOS = len(rs)
g.ESPERADO_VERTS = 1 + len(rs) * g.SECTORES
g.ESPERADO_TRIS = g.SECTORES + 2 * g.SECTORES * (len(rs) - 1)
print("ATTRACT anillos=%d verts=%d tris=%d" % (g.ESPERADO_ANILLOS, g.ESPERADO_VERTS, g.ESPERADO_TRIS))
g.main()
