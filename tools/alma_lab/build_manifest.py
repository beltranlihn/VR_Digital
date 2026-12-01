# build_manifest.py - lista de audios para el laboratorio de Alma (web/alma-lab/audio-manifest.json).
# Las rutas son relativas a la raiz del repo, que es la raiz del servidor (launch.json -> "alma-lab").
# Uso: python tools/alma_lab/build_manifest.py
import json, os, wave

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
OUT = os.path.join(ROOT, 'web', 'alma-lab', 'audio-manifest.json')


def dur(path):
    try:
        with wave.open(path) as w:
            return round(w.getnframes() / float(w.getframerate()), 2)
    except Exception:
        return None


def rel(path):
    return '/' + os.path.relpath(path, ROOT).replace(os.sep, '/')


def main():
    texts = {}
    vj = os.path.join(ROOT, 'tools', 'obra_v6', 'vo_v6.json')
    if os.path.exists(vj):
        for c in json.load(open(vj, encoding='utf-8')).get('clips', []):
            texts[c['id']] = c.get('text', '')
    vo = []
    d = os.path.join(ROOT, 'Recursos', 'Audio', 'V6', 'VO')
    for f in sorted(os.listdir(d)) if os.path.isdir(d) else []:
        if f.lower().endswith('.wav') and not f.startswith('_'):
            i = f[:-4]
            vo.append(dict(id=i, name=i, url=rel(os.path.join(d, f)), text=texts.get(i, ''), dur=dur(os.path.join(d, f))))
    d = os.path.join(ROOT, 'Recursos', 'Audio', 'VoiceOvers')
    old = []
    for f in sorted(os.listdir(d), key=lambda s: (len(s), s)) if os.path.isdir(d) else []:
        if f.lower().endswith('.mp3'):
            old.append(dict(id='old:' + f[:-4], name=f[:-4] + ' (original)', url=rel(os.path.join(d, f)), text='', dur=None))
    sfx = []
    d = os.path.join(ROOT, 'Recursos', 'Audio', 'Alma', 'SFX')
    for f in sorted(os.listdir(d)) if os.path.isdir(d) else []:
        if f.lower().endswith('.wav'):
            sfx.append(dict(id=f[:-4], name=f[:-4].replace('Alma_', ''), url=rel(os.path.join(d, f)), dur=dur(os.path.join(d, f))))
    # SFX de las protoamebas (web/proto-lab, tools/proto_lab/gen_sfx_proto.py)
    d = os.path.join(ROOT, 'Recursos', 'Audio', 'ProtoAmeba', 'SFX')
    for f in sorted(os.listdir(d)) if os.path.isdir(d) else []:
        if f.lower().endswith('.wav'):
            sfx.append(dict(id=f[:-4], name=f[:-4], url=rel(os.path.join(d, f)), dur=dur(os.path.join(d, f))))
    # SFX de V6: corregidos a estereo por el Director el 2026-11-21 (antes estaban guardados como mono)
    d = os.path.join(ROOT, 'Recursos', 'Audio', 'V6', 'SFX')
    for f in sorted(os.listdir(d)) if os.path.isdir(d) else []:
        if f.lower().endswith('.wav') and '_t' not in f:
            sfx.append(dict(id='v6:' + f[:-4], name=f[:-4].replace('SFX_V6_', 'V6 '), url=rel(os.path.join(d, f)), dur=dur(os.path.join(d, f))))
    json.dump(dict(vo=vo, vo_original=old, sfx=sfx), open(OUT, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print('manifest:', len(vo), 'VO V6,', len(old), 'VO originales,', len(sfx), 'SFX (Alma + V6) ->', OUT)


if __name__ == '__main__':
    main()
