---
name: manos-nuevas-hand-low
description: El re-skin de la mano propia falló y se revirtió (2026-09-03); quedaron las manos de Manny con el material translúcido MI_Hand_SC
metadata:
  type: project
---

El 2026-09-02/03 se intentó reemplazar las manos del VR Pawn por una malla propia de
Beltrán (`hand_final.fbx`). **Se revirtió.** Hoy el pawn tiene otra vez
`SKM_MannyXR_left/right` con `ABP_MannequinsXR`, y lo único cambiado es el material:
**`MI_Hand_SC`**, blanco emisivo translúcido. Eso sí quedó y a Beltrán le gustó.

Detalle canónico en el repo: `.claude/skills/unreal-vr/blueprints/BP_VRPawn_SC.md`
(incluye las 4 lecciones del intento fallido) y `scripts/reskin_to_skeleton.py`.

Lo que conviene recordar y no está en el código:

- **Nada commiteado.** Rama `core/esqueleto`.
- **Quedó basura en la raíz de `/Game`** (`Hand_Low*`, esqueletos, physics assets,
  `hand_finalTake_*`, `aiStandardSurface1`, `blinn1`, `lambert1_*`) y los assets sin uso
  `Core/Pawn/Hands/SKM_Hand_L|R`. Borrarlos es decisión suya.
- El material **falta probarlo en visor** (opacidad y coste de fill rate).

🔴 **La lección de la jornada, y es mía:** iteré demasiado a ciegas. Me equivoqué tres
veces seguidas —la normal de la palma, la lateralidad entera, y después la torsión del
hueso— y **las tres las cazó Beltrán mirando, en segundos**, mientras mis mediciones y
mis pruebas en el editor decían que estaba todo bien. Cuando el usuario contradice a mi
verificación, **la verificación está midiendo lo que no es**: ahí hay que cambiar el test,
no insistir. Y cuando algo no converge en 2-3 vueltas, ofrecer la reversión ANTES de que
la pida él. Ver [[verificar-estado-estable-no-spawn]], [[debugging-instrumento-sin-validar]]
y [[iterar-en-vivo-con-beltran-en-visor]].
