# TK-58b · INT · Conectar el flujo de MAT (TK-58) y afinar las motas

- **Turno:** 10:42–10:45 (editor). Fuentes: `VR_Test/Saved/ClaudeScripts/ObraV7/src/tk58b/` (`tk58b_bp.py` por fases sonda/vars/grafos + `dsl/`).

## Hecho
1. **Cabeza común:** función nueva `MCHead` (llamada desde `MCBoot` justo después de `MCCapas`): en las 7 capas, `HeadCm` = posición del actor (la cabeza) y después `UseHeadCm` = 1. Verificado en el MID de `Floor` en PIE: `HeadCm` (0, 0, 122) y `UseHeadCm` 1.
2. **Perillas del flujo** (5-Avance, editables): `FlowMix` 1 · `FlowAmtCm` 30 · `FlowSize` 0,8 · `FlowSpeed` 1 · `FlowTone` 0,25. `MCWriteMasas` las escribe en las 7 capas cada cuadro (un solo escritor). **En caliente:** `FlowMix` 0 en PIE → el MID lo lee 0 al cuadro siguiente.
3. **Motas:** `MCMotes` escribe cada cuadro `LayerA` de `MotesNear` y `MotesMid` del fluido, con la misma fórmula que `ApplyLayers` del fluido. La diferencia es la opacidad: alfa × k, con k = `MotesBase` × max(0, 1 + `ActMotes`·ca), topada en 1.
   - El tamaño y el alfa base se leen del fluido (`NearSize`, `NearAlpha`, `MidSize`, `MidAlpha`), así que se siguen ajustando allí.
   - Verificado: con `Activity` 1 (ca 0,99) → cercanas 0,6 → **0,90**, medias 0,45 → **0,67**.
   - ⚠️ Desde ahora `LayerA` de esas dos capas lo escribe el claro (el `ApplyLayers` del fluido solo corre en BeginPlay; el claro gana desde el primer cuadro). El fluido no se tocó.
4. **Densidad cerca (barato):** perilla `MotasCercaCuboCm` (7-Motas) **300** (antes 360, fijo en el fluido). Mismas 600 motas en un cubo más chico alrededor de la cabeza → **×1,7 de densidad cerca**, sin vértices nuevos.
   - Las cercanas viven en ese cubo, que sigue a la cabeza, y viajan a −X con `TravelVel`: pasan a ≤ 1,5 m de los ojos.
   - Ojo: en las capturas de escritorio se ven como puntos muy chicos (`NearSize` 0,45). Si en el visor no se sienten pasar, la perilla es `NearSize` del fluido (más tamaño = más relleno: cuidado con el costo).
5. **Sin tocar** shaders, el fluido, `Mind/` ni el nivel (`Test_V7Mind`: 17 actores, no sucio; la instancia toma los defaults del CDO).

## PIE (Test_V7Mind)
- Capturas en `VR_Test/Saved/ClaudeScripts/ObraV7/out/caps/`:
  - `tk58b_flow_ab.png`: frente con flujo, dos cuadros a ~2,5 s; las llamadas no dan para 1 s exacto. Los bultos del suelo cambian de lugar hacia el espectador.
  - `tk58b_flow_on_off.png`: izquierda `FlowMix` 1, derecha 0.
- Entre capas no hay saltos ni costuras a la vista (el suelo y las masas, sin grietas).
- 0 `Accessed None`. StopPIE aparte. Valores de PIE (`FlowMix` 0, `Activity` 1) solo en PIE.

## Pendiente
- Visor (Beltrán): sensación de avance con el flujo, mareo, motas cercanas (tamaño) y 72 fps. El flujo no agrega costo por píxel en el claro. Las motas cercanas a 300 cm sí agregan algo de relleno al acercarse.
