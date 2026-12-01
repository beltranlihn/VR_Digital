---
name: riesgo-identificado-no-se-argumenta
description: "Cuando escribo un riesgo en mi propio razonamiento, tengo que mitigarlo o verificarlo — nunca convencerme de que no va a pasar"
metadata: 
  node_type: memory
  type: feedback
  originSessionId: 58b6deef-0646-4d89-9949-0501101fc94b
  modified: 2026-08-25T14:53:46.324Z
---

Dos veces en la misma jornada (2026-08-25, `BP_BreathRing_SC`) identifique un riesgo por escrito,
me argumente que no iba a ocurrir, y ocurrio:

1. Descarte la version polar del remapeo de UV **porque produciria copias fantasma al achicar**… y despues
   use la version cartesiana sin clamp, que tiene el mismo problema por la via del `TA_Wrap` de la textura.
   Beltran vio las palabras espejadas apenas ajusto el tamaño.
2. Escribi que `OrbRetire` **necesitaba un flag de "llego a mostrarse", si no destruye en el primer frame**…
   y despues me convenci de que `Mode` no valdria −1 al arrancar. Valia −1: el orbe se destruyo en el frame 1.
   Lo caso el log de PIE, no yo.

**Why:** el razonamiento que descarta un riesgo se siente igual de solido que el que lo detecta, pero no
tiene evidencia detras. En los dos casos la mitigacion costaba **un nodo** (un `Saturate`, un `bool`), muchisimo
menos que las rondas de depuracion que costo no ponerla.

**How to apply:** si en mi propio analisis aparece "ojo que esto podria…", eso es un compromiso, no una nota
al margen. Dos salidas validas: **poner la mitigacion barata** (casi siempre lo es) o **verificarlo con una
medicion** antes de dar el trabajo por hecho. Lo que no vale es una tercera oracion explicando por que no
va a pasar. Emparentado con [[verificar-estado-estable-no-spawn]] y [[debugging-instrumento-sin-validar]]:
la misma familia de confiar en el razonamiento por encima de la evidencia.
