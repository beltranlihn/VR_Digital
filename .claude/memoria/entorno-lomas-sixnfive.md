---
name: entorno-lomas-sixnfive
description: "Prueba de entorno 21-11: lomas de Breath + paletas surreales de SixNFive, en Test_EntornoLomas; v1 aburrida en VR; v2 = desierto mate de lomas con fog y partículas, SIN laguna ni pasto"
metadata:
  type: project
---
Beltrán quiere probar una versión más rica del entorno de lomas de Breath, inspirada en los wallpapers Surface 2020 de SixNFive. Las referencias están en `docs/entorno-lomas/ref/`.
- Nivel: `/Game/SoulCharger/EntornoLomas/Maps/Test_EntornoLomas`.
- Planes de Fable: `docs/entorno-lomas/PLAN-ENTORNO-LOMAS.md` (v1) y `PLAN-V2.md`.
- Paletas: `paletas.json`.
- Tracker: `BP_EntornoLomas_SC.md`.

**Lo que dijo Beltrán:**
- **Sobre la v1:** "lograste la composición y la paleta, pero está súper aburrido en VR". Le faltaban profundidad, fog y partículas; el pasto y los flecos no sirven en VR.
- **Para la v2:** pidió mezclar con el shader de lomas, el fog y las partículas de Breath (`ValleyHeightVS`, `BP_ValleyLife_SC`), y que los entornos se mezclen bien, sin cortes duros de geometría ni "un shader sobre otro".
- **Después de la foto V2:** "no me interesa la laguna; más tipo desierto de lomajes, mate, con paleta surreal, fog, partículas, environment elegante; una mezcla de ambos".

**How to apply:** lo que construya va mate, en una sola superficie fundida, con paletas surreales por zona, y el peso lo llevan el fog y las partículas.
- Nada de agua ni pasto.
- Mandar foto antes de empaquetar.
- 🔴 **22-11, veredicto sobre la v2 en VR Preview: "No funciona nada".** Se abandona el camino SixNFive.
- **Nueva prueba**, en otro nivel: el entorno de Breath, elevado en elegancia. Se describe en [[entorno-breath-elegante]].
