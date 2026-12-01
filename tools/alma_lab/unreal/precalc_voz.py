# -*- coding: utf-8 -*-
"""precalc_voz.py - rasgos de audio por clip para BP_AlmaLab_SC, con el MISMO analisis de web/alma-lab/audio.js.

Por cuadro de 60 Hz guarda 4 valores CRUDOS (antes de seguidores, ganancias y techo), para que el BP aplique en vivo las
perillas del preset (gain, attack, release, lowGain..., onsetThresh, onsetGap):
  rms   = RMS de las ultimas 2048 muestras a 48 kHz (AnalyserNode.getFloatTimeDomainData, fftSize 2048)
  low   = band(80, 300)    mid = band(300, 2000)    high = band(2000, 8000)
  band  = potencia media de los bins (FFT 2048, ventana Blackman, |X|/N, dB = 20 log10) -> clamp((dB + 78) / 46, 0, 1)
Estereo -> mono = (L + R) / 2 (el down-mix del AnalyserNode). Los wav NO se tocan.

Salida: VR_Test/Saved/ClaudeScripts/AlmaLab/voz_rasgos.json = {rate, clips: [{id, asset, start, frames, dur}], data: [4*N floats]}
Uso:
  python tools/alma_lab/unreal/precalc_voz.py                    los 6 clips del laboratorio (V6_01..03 + Bloom/Exhale/Glide)
  python tools/alma_lab/unreal/precalc_voz.py X.wav [Y.wav ...]  + esos clips (los del laboratorio siempre van, los usan los SFX)
  python tools/alma_lab/unreal/precalc_voz.py <carpeta>          + todos los .wav de la carpeta (p. ej. las 86 voces V6)
El asset de cada clip: un wav dentro de VR_Test/Content/... es su propio asset (/Game/...); un wav de afuera se busca con el
mismo nombre en /Game/SoulCharger/AlmaLab/Audio/. Despues: cargar_rasgos_mcp.py (lo corre Claude por el MCP) mete el resultado
en los arreglos feat* de BP_AlmaLab_SC.
"""
import json
import os
import wave

import numpy as np

RAIZ = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", ".."))
VO = os.path.join(RAIZ, "VR_Test", "Content", "SoulCharger", "ObraV6", "Audio", "VO")
SFX = os.path.join(RAIZ, "Recursos", "Audio", "Alma", "SFX")
CLIPS = [("V6_01", VO), ("V6_02", VO), ("V6_03", VO),
         ("Alma_In_Bloom_t1", SFX), ("Alma_Out_Exhale_t1", SFX), ("Alma_Move_Glide_t1", SFX),
         ("Alma_In_ExhaleRev_t1", SFX)]   # 11-21: la entrada = Exhale al reves (muestra por muestra, sin proceso)
SR, N, RATE = 48000, 2048, 60


def leer(ruta):
    w = wave.open(ruta)
    nc, sw, sr, n = w.getnchannels(), w.getsampwidth(), w.getframerate(), w.getnframes()
    raw = w.readframes(n)
    if sw == 2:
        x = np.frombuffer(raw, np.int16).astype(np.float64) / 32768.0
    elif sw == 3:
        b = np.frombuffer(raw, np.uint8).reshape(-1, 3)
        v = (b[:, 0].astype(np.int32) | (b[:, 1].astype(np.int32) << 8) | (b[:, 2].astype(np.int32) << 16))
        v = np.where(v & 0x800000, v - 0x1000000, v)
        x = v.astype(np.float64) / 8388608.0
    else:
        x = np.frombuffer(raw, np.int32).astype(np.float64) / 2147483648.0
    x = x.reshape(-1, nc).mean(axis=1)
    t = np.arange(int(len(x) * SR / sr)) / SR
    return np.interp(t, np.arange(len(x)) / sr, x), len(x) / sr


def analizar(x, dur):
    win = np.blackman(N + 1)[:N]  # Blackman de WebAudio: a0 0,42, a1 0,5, a2 0,08 sobre N muestras
    n = np.arange(N)
    win = 0.42 - 0.5 * np.cos(2 * np.pi * n / N) + 0.08 * np.cos(4 * np.pi * n / N)
    bin_hz = SR / N
    def banda(db, lo, hi):
        a = max(1, int(np.floor(lo / bin_hz)))
        b = min(len(db) - 1, int(np.ceil(hi / bin_hz)))
        p = np.mean(10 ** (db[a:b + 1] / 10))
        return float(np.clip((10 * np.log10(p + 1e-12) + 78) / 46, 0, 1))
    frames = int(np.ceil(dur * RATE)) + 1
    xp = np.concatenate([np.zeros(N), x, np.zeros(N)])
    out = []
    for f in range(frames):
        fin = N + int(round(f / RATE * SR))
        seg = xp[fin - N:fin]
        rms = float(np.sqrt(np.mean(seg * seg)))
        X = np.fft.rfft(seg * win)[:N // 2]
        db = 20 * np.log10(np.abs(X) / N + 1e-20)
        out += [round(rms, 5), round(banda(db, 80, 300), 4), round(banda(db, 300, 2000), 4), round(banda(db, 2000, 8000), 4)]
    return frames, out


def asset_de(ruta):
    cont = os.path.join(RAIZ, "VR_Test", "Content")
    rel = os.path.relpath(os.path.abspath(ruta), cont)
    cid = os.path.splitext(os.path.basename(ruta))[0]
    if not rel.startswith(".."):
        base = "/Game/" + os.path.splitext(rel)[0].replace(os.sep, "/")
        return base + "." + cid
    return "/Game/SoulCharger/AlmaLab/Audio/%s.%s" % (cid, cid)


if __name__ == "__main__":
    import sys
    rutas = [os.path.join(c, i + ".wav") for i, c in CLIPS]
    for a in sys.argv[1:]:
        if os.path.isdir(a):
            rutas += sorted(os.path.join(a, f) for f in os.listdir(a) if f.lower().endswith(".wav"))
        else:
            rutas.append(a)
    vistos, clips, data = set(), [], []
    for ruta in rutas:
        cid = os.path.splitext(os.path.basename(ruta))[0]
        if cid in vistos:
            continue
        vistos.add(cid)
        x, dur = leer(ruta)
        frames, d = analizar(x, dur)
        clips.append({"id": cid, "asset": asset_de(ruta), "start": len(data) // 4, "frames": frames, "dur": round(dur, 3)})
        data += d
        r = np.array(d).reshape(-1, 4)
        print(cid, "dur", round(dur, 2), "frames", frames, "rms max", r[:, 0].max().round(3), "bandas medias", r[:, 1:].mean(0).round(2))
    salida = os.path.join(RAIZ, "VR_Test", "Saved", "ClaudeScripts", "AlmaLab", "voz_rasgos.json")
    json.dump({"rate": RATE, "clips": clips, "data": data}, open(salida, "w"))
    print("escrito", salida, len(data), "floats")
