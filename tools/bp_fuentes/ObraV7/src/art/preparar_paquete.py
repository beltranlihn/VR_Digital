# preparar_paquete.py (ART, 2026-11-23) — prepara la importación de un paquete de ParaImportar/<Nombre>/ a
# /Game/SoulCharger/ObraV7/Modelos/<Nombre>/, SIN abrir Unreal:
#   1. Unidades: si algún FBX viene en metros (UnitScaleFactor != 1), reexporta TODO el paquete en cm desde una COPIA de su
#      .blend (ObraV7/blender/cm/reexport_cm.py, un esqueleto por corrida) a ObraV7/import_cm/<Nombre>/ y lo compara con el
#      original en un Blender limpio (caja, UV, normales, formas, tomas). Si ya está en cm, se importa desde ParaImportar.
#   2. Inventario de cada FBX (mallas, huesos, formas, tomas) leído en un Blender limpio.
#   3. Genera los scripts de Unreal (execute_tool_script), UNO POR ASSET (regla del estudio) + uno final, idempotentes:
#      ObraV7/src/art/imp_<Nombre>/NN_*.py y ORDEN.txt. Nada se importa acá.
# Uso:  python preparar_paquete.py <Nombre> [--sub <carpeta dentro del paquete>] [--forzar-cm] [--origen <carpeta>] [--bounds <cm>]
#   Sin .blend y solo mallas estáticas: pasa cada FBX a cm con fbx_a_cm.py (import/export en un Blender limpio).
#   Si el LEEME pide Bounds Scale, las SM llevan Positive/NegativeBoundsExtension (BOUNDS_EXT cm).
import sys, os, re, json, glob, shutil, struct, subprocess

CS = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..'))   # ClaudeScripts
BLENDER = r'C:\Program Files\Blender Foundation\Blender 5.2\blender.exe'
CMD = os.path.join(CS, 'ObraV7', 'blender', 'cm')
DST_UE = '/Game/SoulCharger/ObraV7/Modelos/'


def unit_factor(path):
    b = open(path, 'rb').read()
    i = b.find(b'UnitScaleFactor')
    j = b.find(b'D', i + 15, i + 75) if i >= 0 else -1
    return struct.unpack('<d', b[j + 1:j + 9])[0] if j >= 0 else None


def blender(args, timeout=900):
    r = subprocess.run([BLENDER, '-b'] + args, capture_output=True, text=True, timeout=timeout, encoding='utf-8', errors='replace')
    return r.stdout + r.stderr


INVENTARIO = r'''
import bpy, sys, json
p = sys.argv[sys.argv.index('--') + 1]
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.fbx(filepath=p)
ms = [o for o in bpy.data.objects if o.type == 'MESH']
arm = [o for o in bpy.data.objects if o.type == 'ARMATURE']
r = dict(mallas=[o.name for o in ms], huesos=sum(len(a.data.bones) for a in arm),
         formas=max([len(o.data.shape_keys.key_blocks) - 1 for o in ms if o.data.shape_keys] + [0]),
         tomas=sorted({a.name.split('|')[-1] for a in bpy.data.actions}),
         slots=sorted({m.name.split('.')[0] for o in ms for m in o.data.materials if m}),
         uv=[u.name for u in ms[0].data.uv_layers] if ms else [])
print('INV ' + json.dumps(r))
'''


def leeme_hints(pkg_dir):
    t = ''
    for f in glob.glob(os.path.join(pkg_dir, '*.md')):
        t += open(f, encoding='utf-8', errors='replace').read() + '\n'
    h = {'tangentes': 'Normals and Tangents' in t or 'Normales y tangentes' in t,
         'srgb_off': set(re.findall(r'`?(T_\w+)`?[^\n]{0,80}sRGB ✗', t)) | set(re.findall(r'`?_(\w)`?: sRGB ✗', t)),
         'combine_no': 'Combine Meshes ✗' in t}
    return h


def main():
    name = sys.argv[1]
    forzar = '--forzar-cm' in sys.argv
    pkg_raiz = os.path.join(CS, 'ParaImportar', name)
    if '--origen' in sys.argv:                       # paquete que ya nace en cm fuera de ParaImportar (p. ej. import_cm/MindClaroRep)
        pkg_raiz = os.path.abspath(sys.argv[sys.argv.index('--origen') + 1])
    sub = sys.argv[sys.argv.index('--sub') + 1] if '--sub' in sys.argv else ''
    pkg = os.path.join(pkg_raiz, sub) if sub else pkg_raiz
    if not os.path.isdir(pkg):
        sys.exit('no existe ' + pkg)
    rep = {'paquete': name}
    fbx = sorted(glob.glob(os.path.join(pkg, '*.fbx')))
    rep['unidades_origen'] = {os.path.basename(f): unit_factor(f) for f in fbx}
    en_m = forzar or any(v is None or abs(v - 1.0) > 1e-6 for v in rep['unidades_origen'].values())
    src = pkg
    if en_m:
        blends = [b for b in glob.glob(os.path.join(pkg, '*.blend')) + glob.glob(os.path.join(pkg_raiz, '*.blend')) if not b.endswith('.blend1')]
        sks = [os.path.splitext(os.path.basename(f))[0] for f in fbx if os.path.basename(f).startswith('SK_')]
        out = os.path.join(CS, 'ObraV7', 'import_cm', name, sub) if sub else os.path.join(CS, 'ObraV7', 'import_cm', name)
        os.makedirs(out, exist_ok=True)
        rep['reexport'] = []
        if blends:
            blend = sorted(blends, key=lambda b: ('_Quest' not in b, b))[0]
            copia = os.path.join(CMD, '_copia_' + name + '.blend')
            shutil.copyfile(blend, copia)
            for only in ['estaticos'] + sks:
                log = blender([copia, '-P', os.path.join(CMD, 'reexport_cm.py'), '--', pkg, out, only])
                m = re.search(r'CM_REPORT (.*)', log)
                rep['reexport'].append(json.loads(m.group(1)) if m else {'error': log[-800:]})
        elif not sks:
            for f in fbx:
                log = blender(['--factory-startup', '-P', os.path.join(CMD, 'fbx_a_cm.py'), '--', f, os.path.join(out, os.path.basename(f))])
                m = re.search(r'FC (.*)', log)
                rep['reexport'].append(json.loads(m.group(1)) if m else {'error': log[-800:]})
        else:
            sys.exit('viene en metros, trae esqueletos y no trae .blend: pedir el .blend o el FBX en cm')
        for f in glob.glob(os.path.join(pkg, '*.png')) + glob.glob(os.path.join(pkg, '*.json')):
            shutil.copy2(f, out)
        src = out
        rep['unidades_cm'] = {os.path.basename(f): unit_factor(f) for f in sorted(glob.glob(os.path.join(out, '*.fbx')))}
        rep['comparacion'] = {}
        for f in fbx:
            b = os.path.basename(f)
            log = blender(['--factory-startup', '-P', os.path.join(CMD, 'compare_uv_normales.py'), '--', f, os.path.join(out, b)])
            m = re.search(r'CUN (.*)', log)
            rep['comparacion'][b] = json.loads(m.group(1)) if m else {'error': log[-600:]}
    # inventario de lo que se va a importar
    tmp = os.path.join(CMD, '_inventario.py')
    open(tmp, 'w', encoding='utf-8').write(INVENTARIO)
    inv = {}
    for f in sorted(glob.glob(os.path.join(src, '*.fbx'))):
        log = blender(['--factory-startup', '-P', tmp, '--', f])
        m = re.search(r'INV (.*)', log)
        inv[os.path.basename(f)] = json.loads(m.group(1)) if m else {'error': log[-400:]}
    rep['inventario'] = inv
    hints = leeme_hints(pkg_raiz)
    lt = ''.join(open(f, encoding='utf-8', errors='replace').read() for f in glob.glob(os.path.join(pkg_raiz, '*.md')))
    bounds_ext = 30.0 if 'Bounds Scale' in lt else 0.0
    if '--bounds' in sys.argv:
        bounds_ext = float(sys.argv[sys.argv.index('--bounds') + 1])
    rep['leeme'] = {'tangentes': hints['tangentes'], 'combine_no': hints['combine_no'], 'srgb_off': sorted(hints['srgb_off']), 'bounds_ext_cm': bounds_ext}
    # ---- scripts de Unreal
    sdir = os.path.join(CS, 'ObraV7', 'src', 'art', 'imp_' + name + ('_' + sub if sub else ''))
    os.makedirs(sdir, exist_ok=True)
    for old in glob.glob(os.path.join(sdir, '*.py')):
        os.remove(old)
    tpl = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'imp_plantilla.py'), encoding='utf-8').read()
    orden = []
    k = 0
    src_ue = src.replace('\\', '/')
    for f in sorted(glob.glob(os.path.join(src, '*.fbx'))):
        b = os.path.splitext(os.path.basename(f))[0]
        info = inv.get(os.path.basename(f), {})
        if b.startswith('SK_'):
            kind, comb = 'sk', False
        else:
            kind, comb = 'sm', len(info.get('mallas', [])) <= 1   # una malla: combine (nombre exacto); varias: una SM por pieza
        k += 1
        cfg = dict(PKG=name, KIND=kind, ASSET=b, FILE=src_ue + '/' + b + '.fbx', COMBINE=comb,
                   TANGENTES=bool(hints['tangentes'] or kind == 'sk'), SRGB=True, NORMALMAP=False,
                   BOUNDS_EXT=bounds_ext if kind == 'sm' else 0.0)
        path = os.path.join(sdir, f'{k:02d}_{b}.py')
        open(path, 'w', encoding='utf-8').write('CFG = ' + repr(cfg) + '\n' + tpl)
        orden.append(os.path.basename(path))
    for f in sorted(glob.glob(os.path.join(src, '*.png'))):
        b = os.path.splitext(os.path.basename(f))[0]
        suf = b.split('_')[-1]
        normal = suf in ('N', 'Normal')
        srgb = not (normal or suf in ('M', 'Mask', 'Manos', 'AO', 'R') or b in hints['srgb_off'] or suf in hints['srgb_off'])
        k += 1
        cfg = dict(PKG=name, KIND='tx', ASSET=b, FILE=src_ue + '/' + b + '.png', COMBINE=False, TANGENTES=False,
                   SRGB=srgb, NORMALMAP=normal)
        path = os.path.join(sdir, f'{k:02d}_{b}.py')
        open(path, 'w', encoding='utf-8').write('CFG = ' + repr(cfg) + '\n' + tpl)
        orden.append(os.path.basename(path))
    k += 1
    cfg = dict(PKG=name, KIND='final', ASSET='', FILE='', COMBINE=False, TANGENTES=False, SRGB=True, NORMALMAP=False)
    path = os.path.join(sdir, f'{k:02d}_final.py')
    open(path, 'w', encoding='utf-8').write('CFG = ' + repr(cfg) + '\n' + tpl)
    orden.append(os.path.basename(path))
    open(os.path.join(sdir, 'ORDEN.txt'), 'w', encoding='utf-8').write(
        f'# {name}: correr en este orden, un execute_tool_script por archivo (cada uno es idempotente).\n'
        f'# Origen de los FBX: {src_ue}  ({"copia en cm de ART" if en_m else "ParaImportar, ya en cm"})\n' + '\n'.join(orden) + '\n')
    rep['scripts'] = sdir
    rep['orden'] = orden
    os.makedirs(os.path.join(CS, 'ObraV7', 'out'), exist_ok=True)
    rp = os.path.join(CS, 'ObraV7', 'out', f'preparar_{name}' + ('_' + sub if sub else '') + '.json')
    json.dump(rep, open(rp, 'w', encoding='utf-8'), ensure_ascii=False, indent=1, default=str)
    resumen = dict(paquete=name, en_metros=en_m, origen=src_ue, fbx=len(fbx), scripts=len(orden), informe=rp)
    if en_m:
        resumen['cm_ok'] = all(abs((v or 0) - 1) < 1e-6 for v in rep['unidades_cm'].values())
    print(json.dumps(resumen, ensure_ascii=False))


if __name__ == '__main__':
    main()
