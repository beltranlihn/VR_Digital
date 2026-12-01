# TK-02b · MEC · importar las mallas en cm

## Plan
- **Objetivo:** terminar V7-101. Importar las mallas que TK-02 no pudo importar (venían en metros), desde la copia en cm de ART; renombrar las tomas; medir contra cada LEEME.
- **Tareas del tablero:** V7-101 (y el import del portal y del panel de V7-109).
- **Riesgo:** B. No toca BPs ni niveles.
- **Cuándo:** después de TK-06 (ANI, tope 04:45).
- **Fuente:** `VR_Test/Saved/ClaudeScripts/ObraV7/import_cm/<Paquete>/` (ART; `fbx_unidad.py` = "todos en cm"; 21 de 21 iguales a los originales, `verificacion_cm.json`).
- **Assets que se CREAN** en `/Game/SoulCharger/ObraV7/Modelos/`:
  - `SensorBio/`: `SK_Sensor4_SC` (+ Skeleton), `A_Sensor4_{Armado,Desarmado}_SC`, `SM_Sensor4_SC`, `SM_Sensor4Waves_SC`.
  - `MandoV2/`: `SK_Mando2_R_SC`, `SK_Mando2_L_SC` (+ Skeletons), `A_Mando2_{Armado,Desarmado,Gatillo}_SC`, `A_Mando2_L_{Armado,Desarmado,Gatillo}_SC`, `SM_Mando2_Cuerpo_R/L_SC`, `SM_Mando2_Gatillo_R/L_SC`, `SM_Mando2Perla_SC`.
  - `PaletaDibujo/`: `SK_PaletteTerr4_SC` (+ Skeleton), `A_PaletteTerr4_{Armado,Desarmado}_SC`, las 11 `SM_PaletteTerr4_*_SC`.
  - `ContenedorHUD/`: `SK_Contenedor_SC`, `SK_HUD2_SC` (+ Skeletons), `A_Contenedor_{Armado,Desarmado}_SC`, `A_HUD2_{Armado,Desarmado}_SC`, las 5 `SM_Contenedor_*_Est`, las 6 `SM_HUD2_*_Est`.
  - `Portal/`: `SK_Portal_SC` (+ Skeleton), `A_Portal_{Armado,Desarmado}_SC`, `SM_Portal_SC`, `SM_PortalMembrana_SC`.
  - `PanelInstr/`: `SK_PanelInstr_SC` (+ Skeleton), `A_PanelInstr_{Armado,Desarmado}_SC`, `SM_PanelInstr_SC`.
  - Las texturas ya entraron en TK-02 (el script las salta).
- **Assets que se MODIFICAN:** ninguno.
- **Nivel abierto que necesito:** `Test_QuestCtrl` (neutro). No se carga otro.
- **Scripts:**
  1. `ObraV7/src/mec/importar_v7101.py` (ya apunta a `import_cm`; `import_SOLO` sin Hall2). Se corre **por paquete** (una corrida por paquete, cambiando `import_SOLO`): un import que falla corta el script (trampa de TK-02) y así el corte queda acotado.
  2. `ObraV7/src/mec/renombrar_medir_v7101.py`: renombra las tomas (regla probada fuera del editor: `…_Rig_A_Mando2_Armado_SC` de la L → `A_Mando2_L_Armado_SC`) y mide. Solo consulta assets listados y existentes. Resultado completo a `ObraV7/out/v7101_medidas_cm.json`.
- **Duración estimada:** 20 min.
- **Cómo se verifica dentro del turno** (contra el LEEME, ±1 %):
  - Cajas (cm): sensor 11,6 × 9,3 × 4,4 · mando 6,7 × 10,7 × 8,2 sin perla · paleta 35,1 × 31,2 × 5,5 · contenedor Ø 6,83 × 3,08 · HUD 25,6 × 6,83 × 3,16 · portal 224,9 × 26,8 × 224,2 · panel 132,6 × 16,6 × 75,0.
  - Triángulos: sensor 4.500, ondas 1.408 · cuerpo 10.850, gatillo 898, perla 498 · paleta 19.798 · contenedor 16.400 · HUD 32.632 · portal 7.288 + membrana 720 · panel 10.496.
  - Morphs: paleta 14 (`plano_*`) · contenedor y HUD 45 · panel 22 · portal y sensor 0.
  - Tomas: 2 por malla (3 por mando). `SK_HUD2_SC` sin `A_Contenedor_*` (ART). Ninguna repetida.
  - Slots con el nombre del LEEME (los que MAT espera).
  - Log: sin `FBXImport: Error` nuevo, sin `Undo Execute tool script`.
- **Ajustes que no da el import:** *Use Full Precision UVs* en contenedor y HUD2. Si no se puede poner por `set_properties`, queda anotado para MAT (las juntas salen escalonadas en media precisión) y no se insiste.
- **Guardado:** rutas explícitas de lo creado.
- **Punto seguro de corte:** después de cada paquete guardado. Orden: contenedor/HUD2 → sensor → mando → paleta → portal → panel.

## Acta (04:18)
- **Al empezar:** `Test_QuestCtrl` · PIE detenido · sucios ajenos: los 3 de INT (no tocados ni guardados).
- **Hecho:** importadas desde `ObraV7/import_cm/` las mallas de los 6 paquetes, en 3 corridas sin errores. 40 renombres: tomas `A_<Objeto>_<Toma>_SC` (mando L: `A_Mando2_L_*`) y piezas sueltas sin el prefijo `<Archivo>_Piezas_SC_`. **66 assets guardados** con rutas explícitas y verificados en disco. Sin redirectores.
- **Medidas** (cm, contra cada LEEME; detalle en `ObraV7/out/v7101_medidas_cm.json`):
  | Malla | Caja | Triángulos / vértices | Slots |
  |---|---|---|---|
  | `SM_Sensor4_SC` / `SK_Sensor4_SC` | 11,6 × 9,3 × 4,4 ✓ | 4.500 ✓ / 3.975 v, 7 huesos | `M_Sensor4_SC` |
  | `SM_Sensor4Waves_SC` | 8,1 × 6,5 × 6,0 | 1.408 ✓ | `M_Sensor4Waves_SC` |
  | `SM_Mando2_Cuerpo_R/L_SC` | 6,7 × 10,7 × 8,2 ✓ | 10.696 (LEEME 10.850, −1,4 %) | `M_Mando2_SC` |
  | `SM_Mando2_Gatillo_R/L_SC` · `SM_Mando2Perla_SC` | — | 898 ✓ · 498 ✓ | `M_Mando2_SC` |
  | `SK_Mando2_R/L_SC` | 6,7 × 13,7 × 8,9 ✓ (con perla) | 10 huesos | `M_Mando2_SC` |
  | `SM_PaletteTerr4_*_SC` (11) / `SK_PaletteTerr4_SC` | plato 35,1 × 31,2 ✓ | plato 13.981, teclas 600, borrador 498, perilla 500 / 12 huesos | `M_PaletteTerr4_SC` |
  | `SM_Contenedor_*_Est` (5) / `SK_Contenedor_SC` | 6,8 × 6,8 × 3,2 ✓ | 15.991 en total (LEEME 16.400, −2,5 %) / 4 huesos | `M_Contenedor_SC`, gotas `M_ContenedorCarga_SC` |
  | `SM_HUD2_*_Est` (6) / `SK_HUD2_SC` | 25,6 × 6,8 × 3,3 ✓ | 32.273 en total (−1,1 %) / 5 huesos | `M_HUD2_SC`, `M_HUD2Carga_SC`, `M_HUD2Lamina_SC` |
  | `SM_Portal_SC` · `SM_PortalMembrana_SC` / `SK_Portal_SC` | 224,9 × 26,8 × 224,2 ✓ | 7.288 ✓ · 720 ✓ / 8 huesos | `M_Portal_SC`, `M_PortalMembrana_SC` |
  | `SM_PanelInstr_SC` / `SK_PanelInstr_SC` | 132,6 × 16,6 × 75,0 ✓ | 10.240 (LEEME 10.496, −2,4 %) / 2 huesos | `M_PanelInstr_SC`, `M_PanelInstrLamina_SC` |
  Las diferencias de triángulos son caras de área 0 que el import descarta (el LEEME las describe como "lo que no nació"); las cajas coinciden.
- 🔴 **No hecho: los morph targets.** `get_morph_target_names` = 0 en **todos** los SK. Faltan: paleta 14, contenedor 45, HUD2 45, panel 22. El import por MCP usa el FBX con *Import Morph Targets* apagado y no deja cambiarlo: probé un parámetro `import_morph_targets` en una carpeta temporal y se ignoró sin aviso (0 morphs; la prueba se borró). **Bloquea P1 (armado) de paleta, contenedor, HUD2 y panel**; no bloquea P0 (estáticos) ni el armado por huesos de sensor, mando y portal. Salidas: (a) un humano reimporta esos 4 SK en el editor con *Import Morph Targets* ✓ (~2 min; las tomas ya tienen sus curvas); (b) probar si el import por MCP toma los últimos ajustes guardados del diálogo FBX después de un import a mano con morphs (sin verificar).
- **Tampoco:** *Use Full Precision UVs* (contenedor y HUD2): sin herramienta para la configuración de build; queda para MAT mirar las juntas en captura.
- **Avisos del log:** `SM_Portal_SC has degenerate tangent bases` (sin efecto si el material no usa normal map). Ningún `FBXImport: Error`. **Ningún `Undo Execute tool script`.**
- **Conteo de actores:** sin cambios (no se cargó ni se tocó ningún nivel).
- **Guardado:** 66 assets de `ObraV7/Modelos/{SensorBio,MandoV2,PaletaDibujo,ContenedorHUD,Portal,PanelInstr}/`. Paquetes sucios míos: ninguno.
- **Nivel abierto al devolver:** `Test_QuestCtrl`. PIE detenido.
