# gen_sfx_alma.py - efectos de sonido de Alma para el laboratorio web (web/alma-lab) con ElevenLabs sound-generation.
# Dos tomas de cada efecto (t1, t2). SIN proceso de audio: el PCM que devuelve la API se guarda tal cual en wav estéreo.
# La clave se lee de ~/.secrets/elevenlabs.txt y no se imprime.
#
# Uso: python tools/alma_lab/gen_sfx_alma.py [ids,coma]     (sin argumentos: los que falten)
# Salida: Recursos/Audio/Alma/SFX/<id>_t1.wav, <id>_t2.wav  +  web/alma-lab/audio-manifest.json (lo regenera build_manifest.py)
import json, os, sys, time, wave, urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
DEST = os.path.join(ROOT, 'Recursos', 'Audio', 'Alma', 'SFX')
FMT = 'pcm_44100'
INFL = 0.45

SFX = [
    # entrada
    ('Alma_In_Bloom', 2.5, 'a soft living presence blooming into existence, gentle airy inhale swelling into a warm glassy shimmer, intimate, meditative, no percussion'),
    ('Alma_In_Drop', 2.2, 'a soft liquid bubble forming slowly underwater, gentle round low swell ending in a delicate glassy chime, organic, meditative, calm'),
    ('Alma_In_Gather', 3.0, 'tiny soft particles of light gathering together, delicate granular sparkle converging into a warm soft hum, subtle, ambient, elegant'),
    # salida
    ('Alma_Out_Exhale', 2.2, 'a gentle exhale dissolving into silence, soft airy shimmer fading away, warm, intimate, meditative, no percussion'),
    ('Alma_Out_Implode', 1.6, 'a soft reverse swell gently sucked inward ending in a muted round pop, organic, calm, no harsh transient'),
    ('Alma_Out_Scatter', 2.8, 'a soft glowing presence scattering into tiny drifting particles, delicate granular sparkle rising and fading into silence'),
    # viaje
    ('Alma_Move_Glide', 2.5, 'slow soft airy whoosh gliding smoothly past, warm and round, subtle, meditative, no harsh wind noise'),
    ('Alma_Move_Arc', 2.5, 'a soft swooping glide with a gentle rising then falling glassy tone, smooth, airy, elegant'),
    ('Alma_Move_Fold', 2.0, 'a soft quick swish of air folding into a tiny point, then reopening with a gentle glassy bloom'),
    # presencia (bucle opcional mientras esta en escena)
    ('Alma_Presence', 8.0, 'very quiet warm drone of a living presence, soft breathing texture with faint glassy overtones, ambient, meditative, seamless loop'),
]


def key():
    return open(os.path.expanduser('~/.secrets/elevenlabs.txt')).read().strip()


def request(prompt, dur, loop=False):
    body = dict(text=prompt, duration_seconds=dur, prompt_influence=INFL)
    if loop:
        body['loop'] = True
    r = urllib.request.Request('https://api.elevenlabs.io/v1/sound-generation?output_format=' + FMT,
                               data=json.dumps(body).encode(),
                               headers={'xi-api-key': key(), 'Content-Type': 'application/json'})
    with urllib.request.urlopen(r, timeout=180) as resp:
        return resp.read()


def save(b, path):
    # 🔴 sound-generation devuelve ESTÉREO intercalado (verificado 2026-11-21: el mp3 trae channels=2 y el pcm pesa
    # 4 bytes por muestra). Guardarlo como mono lo hace durar el doble y sonar una octava abajo.
    with wave.open(path, 'wb') as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(44100); w.writeframes(b)


def main():
    os.makedirs(DEST, exist_ok=True)
    only = set(sys.argv[1].split(',')) if len(sys.argv) > 1 else None
    log = []
    for sid, dur, prompt in SFX:
        if only and sid not in only:
            continue
        for t in (1, 2):
            path = os.path.join(DEST, '%s_t%d.wav' % (sid, t))
            if os.path.exists(path) and not only:
                continue
            loop = sid == 'Alma_Presence'
            err = ''
            for intento in range(3):
                try:
                    try:
                        b = request(prompt, dur, loop)
                    except urllib.error.HTTPError as e:
                        if loop and e.code in (400, 422):  # la cuenta/modelo no acepta loop: sin loop
                            b = request(prompt, dur, False)
                        else:
                            raise
                    save(b, path)
                    err = ''
                    break
                except Exception as e:
                    err = '%s %s' % (getattr(e, 'code', ''), (getattr(e, 'read', lambda: str(e).encode())() or b'')[:200])
                    if 'missing_permissions' in err:
                        print('SIN PERMISO sound_generation:', err); return
                    time.sleep(4 * (intento + 1))
            log.append((sid, t, 'ok' if not err else err))
            print(sid, t, 'ok' if not err else err, flush=True)
    print('listo:', len(log))


if __name__ == '__main__':
    main()
