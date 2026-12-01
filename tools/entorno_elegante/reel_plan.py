# reel_plan.py - el recorrido de camara del reel E4: 38 s a 30 fps desde el asiento (ojo 0,0,120).
# 0-4 s quieto al frente · 4-16 s giro 0->180 (q5) · 16-21 s quieto atras · 21-33 s giro 180->360 · 33-38 s quieto al frente.
# El tiempo de la respiracion es REAL: cuadro f -> FrozenT = T0 + f/30 (el BP congela View.GameTime y empuja el tiempo).
import json, sys
FPS, DUR, T0 = 30, 38.0, 100.0
def q5(t):
    t = min(max(t, 0.0), 1.0); return t * t * t * (t * (6 * t - 15) + 10)
def yaw(t):
    if t < 4: return 0.0
    if t < 16: return 180.0 * q5((t - 4) / 12.0)
    if t < 21: return 180.0
    if t < 33: return 180.0 + 180.0 * q5((t - 21) / 12.0)
    return 360.0
fr = [[f, round(yaw(f / FPS), 4), round(T0 + f / FPS, 5)] for f in range(int(DUR * FPS))]
out = sys.argv[1] if len(sys.argv) > 1 else "reel_frames.json"
json.dump(fr, open(out, "w"))
print(len(fr), "cuadros ->", out)
