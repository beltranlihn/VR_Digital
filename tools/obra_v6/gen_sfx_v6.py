# gen_sfx_v6.py - efectos de sonido de Soul Charger V6 (GUION-V6.md §13) con ElevenLabs sound-generation.
# Dos tomas de cada uno (t1, t2), prompt_influence 0.4, la duracion de §13. Se usan SIN proceso: solo cambio de formato a
# wav mono (pcm crudo si el plan lo deja; si no, mp3 decodificado con ffmpeg, mono). Se elige la toma sin golpes ni
# corte al final (medido) y se copia como SFX_V6_<Nombre>.wav; las dos tomas quedan guardadas.
#
# Uso: python gen_sfx_v6.py [nombres,coma]    (sin argumentos: todos)
#      python gen_sfx_v6.py --elegir          solo vuelve a medir y elegir
# Resultado: sfx_v6.json (al lado de este script). La clave se lee de ~/.secrets/elevenlabs.txt y no se imprime.
import json, os, re, sys, wave, time, shutil, subprocess, urllib.request
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
GUION = os.path.join(ROOT, 'docs', 'obra-v6', 'GUION-V6.md')
JSON = os.path.join(HERE, 'sfx_v6.json')
DEST = os.path.join(ROOT, 'Recursos', 'Audio', 'V6', 'SFX')
INFL = 0.4
FORMATS = ['pcm_44100', 'mp3_44100_128']  # el primero que acepte la cuenta
# Efectos que piden un ataque por prompt (click, tick, impacto): ahi un transitorio no es un "golpe" indeseado
ATAQUE_PEDIDO = {'SFX_V6_HandChosen', 'SFX_V6_FinalBurst', 'SFX_V6_ResultTick', 'SFX_V6_StepOk', 'SFX_V6_Title', 'SFX_V6_ChargeSet'}


def parse_guion():
    sec = open(GUION, encoding='utf-8').read().split('## 13.')[1].split('\n## 14.')[0]
    out = []
    for ln in sec.splitlines():
        m = re.match(r'^\| `(SFX_V6_\w+)` \| (.+?) \| ([\d,]+) s \| (.+?) \|$', ln)
        if m:
            n, donde, d, p = m.groups()
            out.append(dict(id=n, donde=donde, duracion_pedida=float(d.replace(',', '.')), prompt=p.strip()))
    return out


def key():
    return open(os.path.expanduser('~/.secrets/elevenlabs.txt')).read().strip()


def request(prompt, dur, fmt):
    body = dict(text=prompt, duration_seconds=dur, prompt_influence=INFL)
    r = urllib.request.Request('https://api.elevenlabs.io/v1/sound-generation?output_format=' + fmt, data=json.dumps(body).encode(),
                               headers={'xi-api-key': key(), 'Content-Type': 'application/json'})
    with urllib.request.urlopen(r, timeout=180) as resp:
        return resp.read()


def gen_take(prompt, dur, path, state):
    msg = ''
    for intento in range(3):  # 3 intentos espaciados, sin bucle
        fmts = [state['fmt']] if state.get('fmt') else FORMATS
        for fmt in fmts:
            try:
                b = request(prompt, dur, fmt)
            except Exception as e:
                code = getattr(e, 'code', '')
                msg = '%s %s' % (code, getattr(e, 'read', lambda: str(e).encode())()[:300])
                if 'missing_permissions' in msg: raise RuntimeError(msg)  # la clave no tiene el permiso: reintentar no sirve
                if code in (401, 403, 422) and not state.get('fmt') and fmt != FORMATS[-1]:
                    continue  # formato no permitido por el plan: probar el siguiente
                break
            state['fmt'] = fmt
            if fmt.startswith('pcm_'):
                sr = int(fmt.split('_')[1])
                with wave.open(path, 'wb') as w:
                    w.setnchannels(2); w.setsampwidth(2); w.setframerate(sr); w.writeframes(b)
            else:
                tmp = path[:-4] + '.mp3'
                open(tmp, 'wb').write(b)
                # solo decodificar: mp3 -> wav PCM 16 bit, misma frecuencia, mono (sin filtros ni normalizacion)
                subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', tmp, '-ac', '1', '-c:a', 'pcm_s16le', path], check=True)
                os.remove(tmp)
            return fmt
        time.sleep(5 * (intento + 1))
    raise RuntimeError(msg)


def analyze(path):
    with wave.open(path) as w:
        sr, n = w.getframerate(), w.getnframes()
        a = np.frombuffer(w.readframes(n), dtype=np.int16).astype(np.float64) / 32768.0
    pk = float(np.max(np.abs(a))) if n else 0.0
    hop = int(0.01 * sr)
    env = np.array([np.sqrt(np.mean(a[k:k + hop] ** 2)) + 1e-9 for k in range(0, max(0, n - hop), hop)])
    edb = 20 * np.log10(env)
    top = float(np.max(edb)) if len(edb) else -999
    fin = float(20 * np.log10(np.sqrt(np.mean(a[-int(0.05 * sr):] ** 2)) + 1e-9)) - top  # nivel de los ultimos 50 ms vs el maximo
    # golpe: subida brusca del envolvente (10 ms) respecto de los 50 ms anteriores; se ignoran los primeros 30 ms
    jumps = [edb[k] - np.mean(edb[k - 5:k]) for k in range(8, len(edb))]
    golpe = float(max(jumps)) if jumps else 0.0
    t_golpe = (int(np.argmax(jumps)) + 8) * 0.01 if jumps else 0.0
    clip = int(np.sum(np.abs(a) >= 0.999))
    return dict(dur=round(n / sr, 3), sr=sr, pico_dbfs=round(20 * np.log10(pk), 2) if pk > 0 else -999.0,
                fin_rel_db=round(fin, 1), golpe_db=round(golpe, 1), t_golpe=round(t_golpe, 2), muestras_saturadas=clip)


def score(m, sid):
    s = max(0.0, m['fin_rel_db'] + 40) * 1.0          # corte al final: penaliza si los ultimos 50 ms siguen sonando
    if sid not in ATAQUE_PEDIDO: s += max(0.0, m['golpe_db'] - 12) * 0.7   # golpe no pedido
    s += 50 * (m['muestras_saturadas'] > 0) + 100 * (m['pico_dbfs'] >= 0) + 100 * (m['dur'] < 0.3)
    return round(s, 1)


def choose(L):
    for c in L:
        ts = [t for t in c.get('tomas', []) if os.path.exists(os.path.join(DEST, t['archivo']))]
        for t in ts:
            t.update(analyze(os.path.join(DEST, t['archivo']))); t['puntaje'] = score(t, c['id'])
        if not ts: continue
        best = min(ts, key=lambda t: t['puntaje'])
        c['elegida'] = best['archivo']
        c['archivo'] = c['id'] + '.wav'
        shutil.copyfile(os.path.join(DEST, best['archivo']), os.path.join(DEST, c['archivo']))
        o = [t for t in ts if t is not best]
        c['motivo'] = ('%s: fin %+.1f dB, golpe %.1f dB' % (best['archivo'], best['fin_rel_db'], best['golpe_db']) +
                       (' | otra %s: fin %+.1f dB, golpe %.1f dB' % (o[0]['archivo'], o[0]['fin_rel_db'], o[0]['golpe_db']) if o else ''))


def save(L, state):
    meta = dict(endpoint='POST /v1/sound-generation', prompt_influence=INFL, formato_api=state.get('fmt'),
                salida='Recursos/Audio/V6/SFX/', criterio='puntaje = corte al final (nivel de los ultimos 50 ms vs maximo, > -40 dB penaliza) '
                '+ golpe no pedido (subida > 12 dB en 10 ms) + saturacion; menor = mejor')
    json.dump(dict(meta=meta, efectos=L), open(JSON, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)


def main():
    os.makedirs(DEST, exist_ok=True)
    if os.path.exists(JSON):
        D = json.load(open(JSON, encoding='utf-8')); L = D['efectos']; state = {'fmt': D['meta'].get('formato_api')}
    else:
        L = parse_guion(); state = {}
    if '--elegir' not in sys.argv:
        only = set(sys.argv[1].split(',')) if len(sys.argv) > 1 else None
        bad = []; ok = 0
        for c in L:
            if only and c['id'] not in only: continue
            c['tomas'] = []
            for k in (1, 2):
                f = '%s_t%d.wav' % (c['id'], k)
                try:
                    gen_take(c['prompt'], c['duracion_pedida'], os.path.join(DEST, f), state)
                    c['tomas'].append(dict(archivo=f)); ok += 1; print('ok', f)
                except Exception as e:
                    bad.append(f); c.setdefault('errores', []).append(str(e)[:300]); print('FALLO', f, str(e)[:200])
            save(L, state)
            if len(bad) >= 3 and ok == 0: print('3 fallos sin ningun ok: corto (plan B)'); break
        print('tomas', ok, 'fallos', bad)
    choose(L); save(L, state)
    for c in L: print(c['id'], c.get('motivo'))


if __name__ == '__main__':
    main()
