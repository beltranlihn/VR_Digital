# gen_sfx_proto.py - efectos de las protoamebas para el laboratorio web (web/proto-lab) con ElevenLabs sound-generation.
# Dos tomas de cada uno (t1, t2). SIN proceso: el PCM de la API (ESTEREO, 44,1 kHz) se guarda tal cual.
# La clave se lee de ~/.secrets/elevenlabs.txt y no se imprime.
# Uso: python tools/proto_lab/gen_sfx_proto.py [ids,coma]    (sin argumentos: los que falten)
import json, os, sys, time, wave, urllib.request, urllib.error

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
DEST = os.path.join(ROOT, 'Recursos', 'Audio', 'ProtoAmeba', 'SFX')
FMT = 'pcm_44100'
INFL = 0.45

SFX = [
    ('Proto_Appear', 1.2, 'a tiny soft bubble blooming into existence, gentle glassy pluck with an airy tail, delicate, meditative'),
    ('Proto_HoverOn', 0.8, 'a very soft short glassy chime rising gently, like a small bubble lighting up, delicate, intimate'),
    ('Proto_HoverOff', 0.7, 'a very soft short glassy tone gently falling and fading away, delicate, intimate'),
    ('Proto_Select', 2.0, 'a warm resonant soft bell bloom with a gentle airy swell, choosing something precious, magical but subtle'),
    ('Proto_Dismiss', 1.4, 'a small soft bubble dissolving into fine airy particles, gentle fade, delicate'),
    ('Proto_Move', 2.2, 'a soft underwater glide, gentle airy swish with a faint glassy shimmer, smooth and calm'),
    ('Proto_ChargeRise', 5.0, 'soft energy gathering and rising, warm resonant hum swelling with shimmering particles, building gently, meditative'),
    ('Proto_ChargePeak', 2.5, 'a soft luminous release, warm bloom of glassy shimmer and air, a gentle burst fading slowly'),
]


def key():
    return open(os.path.expanduser('~/.secrets/elevenlabs.txt')).read().strip()


def request(prompt, dur):
    body = dict(text=prompt, duration_seconds=dur, prompt_influence=INFL)
    r = urllib.request.Request('https://api.elevenlabs.io/v1/sound-generation?output_format=' + FMT,
                               data=json.dumps(body).encode(),
                               headers={'xi-api-key': key(), 'Content-Type': 'application/json'})
    with urllib.request.urlopen(r, timeout=180) as resp:
        return resp.read()


def save(b, path):
    # la API devuelve ESTEREO intercalado: guardarlo como mono lo hace durar el doble y sonar una octava abajo
    with wave.open(path, 'wb') as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(44100); w.writeframes(b)


def main():
    os.makedirs(DEST, exist_ok=True)
    only = set(sys.argv[1].split(',')) if len(sys.argv) > 1 else None
    for sid, dur, prompt in SFX:
        if only and sid not in only:
            continue
        for t in (1, 2):
            path = os.path.join(DEST, '%s_t%d.wav' % (sid, t))
            if os.path.exists(path) and not only:
                continue
            err = ''
            for intento in range(3):
                try:
                    save(request(prompt, dur), path); err = ''; break
                except Exception as e:
                    err = '%s %s' % (getattr(e, 'code', ''), (getattr(e, 'read', lambda: str(e).encode())() or b'')[:200])
                    if 'missing_permissions' in err:
                        print('SIN PERMISO sound_generation:', err); return
                    time.sleep(4 * (intento + 1))
            print(sid, t, 'ok' if not err else err, flush=True)
    print('listo')


if __name__ == '__main__':
    main()
