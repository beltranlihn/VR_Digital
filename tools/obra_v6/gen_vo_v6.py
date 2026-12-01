# gen_vo_v6.py - voces de Soul Charger V6 (GUION-V6.md §12) con ElevenLabs, crudas.
# Basado en tools/bp_fuentes/vo_final/gen_vo.py. Misma voz y receta: Soul Charger Woman, eleven_multilingual_v2,
# stability .75, similarity .80, style 0, speed .925, speaker boost. Salida pcm_24000 -> wav 24 kHz 16 bit mono.
# NINGUN proceso de audio (ni normalizar, ni filtrar, ni recortar silencios). Unica excepcion: V6_07 se pide en una
# toma con marcas de tiempo y se corta en a..e en el punto medio de cada pausa (separa frases, no recorta silencios).
#
# Uso:
#   python gen_vo_v6.py --lista          reconstruye vo_v6.json desde la tabla de GUION-V6.md §12 (conserva duraciones)
#   python gen_vo_v6.py [ids,coma]       genera (todas, o solo esas) y escribe la duracion real de cada clip en vo_v6.json
#   python gen_vo_v6.py --medir          solo vuelve a medir los wav existentes (duracion, pico) y actualiza el json
# La clave se lee de ~/.secrets/elevenlabs.txt y no se imprime nunca.
import json, os, re, sys, wave, time, base64, urllib.request
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
GUION = os.path.join(ROOT, 'docs', 'obra-v6', 'GUION-V6.md')
JSON = os.path.join(HERE, 'vo_v6.json')
DEST = os.path.join(ROOT, 'Recursos', 'Audio', 'V6', 'VO')
VID = 'vJQtyq8I9JyhL0Xpkd5I'  # Soul Charger Woman
MODEL = 'eleven_multilingual_v2'
SET = dict(stability=0.75, similarity_boost=0.80, style=0.0, speed=0.925, use_speaker_boost=True)
SR = 24000
TS_IDS = {'V6_07', 'V6_63'}
V07_SPLIT = ['breath', 'heart', 'mind', 'sound']        # se corta en la pausa que sigue a cada una de estas palabras
V63_CUES = [('breath', 'breath'), ('heartbeat', 'heartbeat'), ('focus', 'focus'), ('melody', 'melody'),
            ('what_you_carry', 'what')]                  # inicio de la palabra


def parse_guion():
    txt = open(GUION, encoding='utf-8').read()
    sec = txt.split('## 12.')[1].split('\n## 13.')[0]
    out = []
    for ln in sec.splitlines():
        m = re.match(r'^\| (V6_\w+(?:–e)?) \| (.+?) \| (.+?) \| (.+?) \|$', ln)
        if not m: continue
        cid, text, orig, donde = m.groups()
        text = re.sub(r'\s*\*\(.*?\)\*', '', text).strip()
        o = '=' if orig.startswith('=') else ('≈' if orig.startswith('≈') else 'nueva')
        assets = re.findall(r'`([^`]+)`', orig)
        e = dict(id=cid.replace('–e', ''), text=text, origen=o, origen_asset=assets, origen_nota=orig, donde=donde)
        if e['id'] == 'V6_07a':   # una toma, cortada en 5
            e['id'] = 'V6_07'; e['text'] = text.replace(' / ', ' '); e['partes'] = ['V6_07' + c for c in 'abcde']
        out.append(e)
    return out


def load():
    return json.load(open(JSON, encoding='utf-8'))


def save(L):
    meta = dict(voz='Soul Charger Woman (%s)' % VID, modelo=MODEL, ajustes=SET, formato='wav PCM 24 kHz 16 bit mono, sin proceso',
                fuente='docs/obra-v6/GUION-V6.md §12', salida='Recursos/Audio/V6/VO/')
    json.dump(dict(meta=meta, clips=L), open(JSON, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)


def key():
    return open(os.path.expanduser('~/.secrets/elevenlabs.txt')).read().strip()


def tts(text, ts):
    url = 'https://api.elevenlabs.io/v1/text-to-speech/%s%s?output_format=pcm_24000' % (VID, '/with-timestamps' if ts else '')
    body = {'text': text, 'model_id': MODEL, 'voice_settings': SET}
    r = urllib.request.Request(url, data=json.dumps(body).encode(), headers={'xi-api-key': key(), 'Content-Type': 'application/json'})
    msg = ''
    for intento in range(3):  # 3 intentos espaciados, sin bucle
        try:
            with urllib.request.urlopen(r, timeout=180) as resp: b = resp.read()
            if not ts: return b, None
            d = json.loads(b)
            return base64.b64decode(d['audio_base64']), d.get('alignment')
        except Exception as e:
            msg = '%s %s' % (getattr(e, 'code', ''), getattr(e, 'read', lambda: str(e).encode())()[:300])
            time.sleep(5 * (intento + 1))
    raise RuntimeError(msg)


def write_wav(path, pcm):
    with wave.open(path, 'wb') as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes(pcm)


def measure(path):
    with wave.open(path) as w:
        n, sr, ch, sw = w.getnframes(), w.getframerate(), w.getnchannels(), w.getsampwidth()
        a = np.frombuffer(w.readframes(n), dtype=np.int16).astype(np.float64)
    pk = np.max(np.abs(a)) if len(a) else 0
    dbfs = 20 * np.log10(pk / 32768.0) if pk > 0 else -999.0
    rms = 20 * np.log10(np.sqrt(np.mean(a ** 2)) / 32768.0) if len(a) and pk > 0 else -999.0
    return dict(dur=round(n / sr, 3), pico_dbfs=round(float(dbfs), 2), rms_dbfs=round(float(rms), 2), sr=sr, canales=ch, bits=sw * 8)


def words(al):
    """[(palabra, ini, fin)] desde la alineacion por caracter."""
    ch, st, en = al['characters'], al['character_start_times_seconds'], al['character_end_times_seconds']
    out, cur, s0, e0 = [], '', None, None
    for c, s, e in zip(ch, st, en):
        if c.isalpha() or c == "'":
            if not cur: s0 = s
            cur += c; e0 = e
        elif cur:
            out.append((cur.lower(), s0, e0)); cur = ''
    if cur: out.append((cur.lower(), s0, e0))
    return out


def pause_mid(a, t0, t1):
    """Punto medio de la pausa entre t0 (fin de palabra) y t1 (inicio de la siguiente), medida en el audio:
    tramo mas largo bajo umbral dentro de la ventana; si no hay, el punto medio de la alineacion."""
    i0, i1 = int(max(0, t0 - 0.05) * SR), int(min(len(a) / SR, t1 + 0.05) * SR)
    seg = a[i0:i1]
    hop = int(0.01 * SR)
    if len(seg) < 3 * hop: return (t0 + t1) / 2, 'alineacion'
    env = np.array([np.sqrt(np.mean(seg[k:k + hop] ** 2)) for k in range(0, len(seg) - hop, hop)])
    thr = max(np.max(np.abs(a)) * 10 ** (-45 / 20), np.percentile(env, 20) * 1.5)
    q = env < thr
    best, run, bs = (0, 0), 0, 0
    for k, v in enumerate(q):
        if v:
            if run == 0: bs = k
            run += 1
            if run > best[1]: best = (bs, run)
        else: run = 0
    if best[1] < 5: return (t0 + t1) / 2, 'alineacion'
    mid = i0 + (best[0] + best[1] / 2) * hop
    return mid / SR, 'audio (%.2f s de silencio)' % (best[1] * hop / SR)


def gen_one(c):
    os.makedirs(DEST, exist_ok=True)
    ts = c['id'] in TS_IDS
    pcm, al = tts(c['text'], ts)
    if c['id'] == 'V6_07':
        full = os.path.join(DEST, '_V6_07_toma_completa.wav'); write_wav(full, pcm)
        a = np.frombuffer(pcm, dtype=np.int16).astype(np.float64)
        W = words(al); cuts = []
        for k, wd in enumerate(W[:-1]):
            if wd[0] in V07_SPLIT and len(cuts) < 4:
                t, how = pause_mid(a, wd[2], W[k + 1][1]); cuts.append((round(t, 3), how, wd[0], W[k + 1][0]))
        assert len(cuts) == 4, 'V6_07: esperaba 4 pausas, hay %d' % len(cuts)
        edges = [0] + [int(round(t * SR)) for t, *_ in cuts] + [len(a)]
        c['cortes'] = [dict(t=t, metodo=h, entre='%s / %s' % (x, y)) for t, h, x, y in cuts]
        c['archivo'] = 'VO/_V6_07_toma_completa.wav'
        c['alineacion_palabras'] = [(w, round(s, 3), round(e, 3)) for w, s, e in W]
        c['subclips'] = []
        for k, sfx in enumerate('abcde'):
            p = os.path.join(DEST, 'V6_07%s.wav' % sfx)
            write_wav(p, pcm[edges[k] * 2:edges[k + 1] * 2])
            c['subclips'].append(dict(id='V6_07' + sfx, archivo='VO/V6_07%s.wav' % sfx, inicio_en_toma=round(edges[k] / SR, 3)))
    else:
        p = os.path.join(DEST, c['id'] + '.wav'); write_wav(p, pcm)
        c['archivo'] = 'VO/%s.wav' % c['id']
        if c['id'] == 'V6_63':
            W = words(al); cues = {}; cues_frase = {}
            seq = [w for w, s, e in W]
            for name, w0 in V63_CUES:
                if name == 'what_you_carry':   # el "what" de "what you carry", no el de "this is what I could"
                    hit = [k for k in range(len(seq) - 2) if seq[k:k + 3] == ['what', 'you', 'carry']]
                else:
                    hit = [k for k, w in enumerate(seq) if w == w0]
                k = hit[-1] if hit else None
                cues[name] = round(W[k][1], 3) if k is not None else None
                # inicio de la frase hablada ("your breath", "and what you carry"), por si el director prefiere adelantar
                cues_frase[name] = round(W[k - 1][1], 3) if k else None
            c['cues'] = cues
            c['cues_inicio_frase'] = cues_frase
            c['cues_orden'] = [n for n, _ in V63_CUES]
            c['alineacion_palabras'] = [(w, round(s, 3), round(e, 3)) for w, s, e in W]
    c['origen_generacion'] = 'elevenlabs'
    c.pop('error', None)


def remeasure(L):
    for c in L:
        if 'archivo' in c and os.path.exists(os.path.join(DEST, '..', c['archivo'])):
            c.update(measure(os.path.join(DEST, '..', c['archivo'])))
        for s in c.get('subclips', []):
            s.update(measure(os.path.join(DEST, '..', s['archivo'])))


def main():
    if '--lista' in sys.argv:
        L = parse_guion()
        if os.path.exists(JSON):  # conservar lo generado
            old = {c['id']: c for c in load()['clips']}
            for c in L:
                o = old.get(c['id'], {})
                for k, v in o.items():
                    if k not in c: c[k] = v
        save(L); n = sum(len(c.get('partes', [c])) for c in L)
        print('lineas', len(L), 'archivos', n); return
    D = load(); L = D['clips']
    if '--medir' in sys.argv:
        remeasure(L); save(L); print('medido'); return
    only = set(sys.argv[1].split(',')) if len(sys.argv) > 1 else None
    ok, bad = 0, []
    for c in L:
        if only and c['id'] not in only: continue
        try:
            gen_one(c); ok += 1; print('ok', c['id'])
        except Exception as e:
            c['error'] = str(e)[:300]; bad.append(c['id']); print('FALLO', c['id'], str(e)[:200])
            if len(bad) >= 3 and ok == 0: print('3 fallos seguidos sin ningun ok: corto (plan B)'); break
        save(L)
    remeasure(L); save(L)
    print('generados', ok, 'fallos', bad)


if __name__ == '__main__':
    main()
