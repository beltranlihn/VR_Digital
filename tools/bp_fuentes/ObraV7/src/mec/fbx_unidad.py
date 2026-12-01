# fbx_unidad.py - chequea la unidad de cada FBX de ParaImportar sin abrir Unreal (MEC, V7-101, 2026-11-23).
# El import por MCP (StaticMeshTools / SkeletalMeshTools.import_file) NO convierte unidades ni deja elegir escala:
# un FBX con UnitScaleFactor=100 (geometria en metros) entra 100 veces mas chico y con vertices fundidos
# (SM_Sensor4_SC: 120 triangulos de 4.500; SM_Sensor4Waves_SC: "all of its polygons are degenerate").
# Hall2 (UnitScaleFactor=1, geometria en cm) entro bien. Criterio para un paquete listo: UnitScaleFactor = 1.
# Uso: python fbx_unidad.py [carpeta]   (por defecto ParaImportar)
import glob, os, struct, sys

base = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(__file__), '..', '..', '..', 'ParaImportar')
malos = 0
for f in sorted(glob.glob(os.path.join(base, '**', '*.fbx'), recursive=True)):
    b = open(f, 'rb').read()
    i = b.find(b'UnitScaleFactor')
    j = b.find(b'D', i + 15, i + 75) if i >= 0 else -1
    v = struct.unpack('<d', b[j + 1:j + 9])[0] if j >= 0 else None
    ok = v is not None and abs(v - 1.0) < 1e-6
    malos += 0 if ok else 1
    print(('OK   ' if ok else 'MAL  ') + os.path.relpath(f, base) + '  UnitScaleFactor=' + str(v))
print('\n' + ('todos en cm' if malos == 0 else str(malos) + ' FBX con otra unidad: reexportar como Hall2'))
