# Plataforma de escaneo de manos (`SK_ScanPlat_SC`)

## Propósito
Una plataforma que flota frente a la persona. Pone las dos manos sobre las siluetas, el plano se hunde y se ilumina, una barra de luz la escanea y salen aros de luz. Es de la familia "piedra en capas", como el sensor v4, la paleta y el mando.

## Estado
- 2026-11-23: diseñada en el Scan Lab (`web/scan-lab`, WebGPU) y aprobada por Beltrán:
  - el armado por mitades, *"Perfe"*;
  - antes, la velocidad (0,9 s).
- 📦 Paquete en `VR_Test/Saved/ClaudeScripts/ParaImportar/PlataformaEscaneo/`, con LEEME, prueba reimportada y video.
- Fotos y video en `D:\Studio\02_Proyectos\06_VR Development\Soul Charger - Modelos nuevos/7 Plataforma de escaneo/`.
- ⬜ Unreal: al Director, **solo cuando Beltrán lo diga**.

## Fuente y parámetros
- **La fuente es la web**:
  - `body.js`: contorno superelipse + curvatura + parte de atrás más llena; filas que son offsets del contorno.
  - `main.js`: el armado (HALVES, PLANE_T) y el ciclo de escaneo.
  - `shaders.js`: el material.
- **Parámetros:** `web/scan-lab/presets/Beltran_2026-11-23c.json`, iguales a los de su Chrome (`localStorage scanLab.v3`).
- `export_scanplat.py` **porta** esa geometría a Python, con menos muestreo:
  - 128 columnas por longitud de arco por cuadrante;
  - unas 60 filas: el escalón con 7; la línea fina y la cinta las dibuja el material.

## Decisiones del paquete
- **Las mitades son mallas con costura duplicada.** Así no hay triángulos que unan dos piezas: en la web, con una sola malla, esos triángulos se estiraban en un rombo gigante.
  - Cortes por columnas: x = 0 y x = ±a, que siempre son columnas.
  - Normales calculadas en la superficie entera.
- **El plano se hunde con WPO**, no con un morph: un morph que aparece en las curvas de las animaciones pisaría a `SetMorphTarget`.
- **Los morphs del plano** se eligen solos: se divide el peor intervalo hasta que la mezcla lineal da menos de 2,5 mm. Hoy son 37.
- **Las manos** son una textura SDF en UV0, de 2048 × 1024 en gris de 8 bits y rango ±1,2 cm. Se escribe con un PNG propio: `Image.save` de Blender la dejaba negra.
- **La prueba** reimporta el FBX en un Blender limpio con un material de nodos que imita la fórmula del LEEME. Renderiza las tomas importadas.

## Regenerar
```
blender -b --factory-startup -P VR_Test/Saved/ClaudeScripts/ScanPlat/scripts/export_scanplat.py -- VR_Test/Saved/ClaudeScripts/ParaImportar/PlataformaEscaneo web/scan-lab/presets/Beltran_2026-11-23c.json web/scan-lab
blender -b --factory-startup -P VR_Test/Saved/ClaudeScripts/ScanPlat/scripts/verify_scanplat.py -- VR_Test/Saved/ClaudeScripts/ParaImportar/PlataformaEscaneo <salida>   (QUICK=1: 5 cuadros)
```

## Log
- 2026-11-23: lab → armado v1 (capas infladas, "horrible") → v2 por mitades (rombo en Chrome por triángulos mixtos; arreglado) → 0,9 s → paquete Quest + video.
