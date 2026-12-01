---
name: estado-2026-09-28-oceano-dibujo
description: "Oceano del dibujo CONSTRUIDO en Unreal (2026-09-29): BP_DrawSea_SC en L_TBTest_SC, verificado; + contrato TOUR del director + sonidos fuera de VREditor; falta APK/72 fps y visor"
metadata:
  type: project
---

Pedido de Beltran (2026-09-28): como los otros entornos (oceano del latido, liquido del EEG, desierto del secuenciador,
lomas de la respiracion), un entorno para el DIBUJO, mas oscuro para que el dibujo resalte: oceano suave con oleaje
organico, morphing medio aleatorio, y una sensacion sutil de avanzar. Primero prototipo web para validar la estetica.

- Prototipo: `docs/historia/prototipos/oceano-dibujo.html` → https://claude.ai/artifact/RnA3HA811ReMdLXW8NH7KP
- Tecnica = la de la membrana del latido: disco polar geometrico bajo el usuario, campo en el VS (7 oleajes con tope
  CONSTANTE, amplitud que respira en manchas, warp del dominio con gradiente exacto por regla de la cadena, avance =
  el campo se desliza hacia el usuario), PS mate + camino de luna + reflejo rasante + niebla hacia el cielo + dither.
  LOD por ola (se apaga a 25-60 largos) contra el titileo en Quest.
- La escena trae mesa, dibujo de muestra con los 4 colores del nivel y la copia girando en el target (posiciones de
  `L_TBTest_SC`). Nombres de perillas = futuros parametros del material.
- ⚠ El avance mueve todo el suelo: riesgo de vección, se juzga en el visor.
- ⬜ juicio de Beltran → plan + port a Unreal (malla Blender headless, material `Part` 0/1, actor).
Relacionado: [[estado-2026-09-27-membrana-del-latido]], [[estado-2026-09-27-director-tb]].

## v2 (misma fecha): devolucion de Beltran
*"Mas oscuro el mar y mas lento el avance. Mate, sin reflexiones. Optimizado para Quest: con heart rate logramos 72 fps,
ese es el goal. Todo va avanzando en bloque, no se siente el oleaje."*
- 🔑 El "bloque" NO era el avance: los 7 oleajes venian casi de la misma direccion y el largo (~2,5 m/s) dominaba → la
  superficie se trasladaba entera. Arreglo: **mar cruzado** (abanico ±95°), **grupos de olas** que viajan a la velocidad
  de grupo (= mitad de la de fase: las crestas nacen detras del grupo y mueren delante), menos peso a la ola larga
  (exponente 0,6), avance 18 → 5 cm/s.
- Mate: fuera el reflejo del cielo y el camino de luna; solo wrap difuso + tinte de cresta + niebla + dither.
- Quest: 6 oleajes, constantes por ola calculadas en CPU (en UE: ApplyLook → W/V/E 0..5 con nombre), malla 176
  sectores a 400 m = 42,9k vert (el latido 79k a 72 fps). VS: 14 sin/cos por vertice.
- v3: niebla que borra el horizonte (FogStart 500, densidad 1,7e-4) + **polvo**: 1.200 motas en UNA malla animada en el VS
  (caja que se repite alrededor de los ojos, deriva con el avance, sube, ondula; se funde con la niebla, se apaga cerca
  de la cara y bajo 1,5 px baja brillo en vez de titilar). Aditivo sin luz. En UE: malla de quads + semilla en UV, sin
  Niagara. ⚠ el navegador tiene ~9 px/grado vs ~25 de la Quest 3: las motas se juzgan en el visor.
- ✅ Estetica APROBADA ("Perfecto"). Plan de construccion: `docs/historia/PLAN-OCEANO-DIBUJO-2026-09-28.md` — `/Game/SoulCharger/
  Mechanics/Drawing/Scape/`, `BP_DrawSea_SC` sin Tick (todo sale de View.GameTime), constantes por ola en ApplyLook →
  W/V/E0..5, Height y Grad en Customs separados + corte por oleaje (lecciones del latido), malla 160 sect 20 cm-250 m =
  29.921 vert, polvo en material aditivo aparte. 4 decisiones abiertas (§8). ⬜ construir.

## 2026-09-29: fases 1-4 offline, todo verificado sin tocar el editor (turnos de Narrativa tras el crash de 00:22)
- HLSL: `scripts/hlsl/DrawSea_check.py` TODO OK (dxc/fxc/SPIR-V, modelo al bit, 5 controles negativos). El verificador
  se comia 14 GB: `ndarray (op) objeto` arma arreglos de objetos -> `__array_ufunc__ = None` en la clase vector. Se corre
  con tope de memoria (Job Object de 2 GB). Posible contribucion al crash de la noche: correr pesado sin tope.
- Malla hibrida 18.721 vert (30 cm uniforme hasta 7,64 m, geometrica hasta 250 m) + LOD de Nyquist 4/6,5 largos.
- Polvo suma en sRGB codificado contra `DustBG` (gotcha 485); semillas en UV1/UV2.
- Armado: `plan_draw_sea_material.py` -> `apply_draw_sea_material.py` (ensayado con `dryrun_draw_sea.py`),
  `draw_sea.dsl` + `draw_sea_sim.py` (W/V/E error 0), `apply_draw_sea_bp_A/B.py`. Receta paso a paso: PLAN §7.1.
- 🔴 El `Fraction` de Unreal es x - trunc(x) (conserva el signo): el hash frac(sin*43758) del prototipo necesita +1 si es
  negativo. Sin eso cambian 6 de 12 fases (el campo se ve igual, pero la verificacion numerica no cierra).
- ⬜ Turno 4 de Narrativa -> construir (§7.1), avisar "Drawing libera el editor" + label. Beltran delego en Narrativa.

## 2026-09-29 (turno 4 de Narrativa): CONSTRUIDO
- `BP_DrawSea_SC` + 2 materiales + 2 MI + 2 mallas en `Mechanics/Drawing/Scape/`; actor `DrawSea` en `L_TBTest_SC` (-315,0,-120).
  W/V/E del MID = modelo a 5e-8. PIE limpio. Tracker `blueprints/BP_DrawSea_SC.md`.
- Contrato TOUR en `BP_TBDirector_NC` (TourWake/TourSleep, tag TOUR, `bForceTour` false) y sonidos copiados a
  `/Game/NeuralCanvas/Sound/` (grep VREditor = 0). Informe mandado a Narrativa.
- 🔴 Hallazgo: gotcha 489 (script corre 2 veces) la causa el `result = run()` final -> gotcha 493. Tambien 494/495.
- ⬜ APK + banco PerfDS0..4 (72 fps) · visor · decisiones §8 (sky sphere vieja, fin de etapa, color).
