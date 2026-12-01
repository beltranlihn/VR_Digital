---
name: instalar-pico-lecciones
description: "Dos trampas al instalar el APK en las PICO 4 Ultra (2026-11-13, 8 gafas de Inner Canvas): logcat inservible por el eye tracking y la carpeta de la app creada por adb antes que por la app"
metadata:
  node_type: memory
  type: reference
  originSessionId: f9aec743-c26f-4d4e-b51a-0e96cb51e57c
  modified: 2026-11-13T14:05:41.153Z
---

`tools/innercanvas/instalar_pico_ic.ps1 -Serial <s> -Slot N -Wall 192.168.0.190 -Lanzar` (una gafa por vez; registrar la serie en
`tools/innercanvas/visores_ic.json`).
1. **logcat no sirve para saber si arrancó:** el runtime PICO escribe ~70 líneas/s de `XR_ERROR_EYEGAZY_PERMISION_NOT_ENABLE_BD` y
   las líneas `UE` se pierden. Leer el log de la app EN el visor:
   `/sdcard/Android/data/<pkg>/files/UnrealGame/VR_Test/VR_Test/Saved/Logs/VR_Test.log` (el instalador ya lo hace).
2. **Si `adb mkdir` crea `files/UnrealGame/...` antes que la app, Unreal no puede escribir `Saved/` (corre a 72 FPS, sin log y quizá sin
   leer la línea de comandos).** Pasó en la gafa 7 (primera apertura lenta). Arreglo: borrar `files/UnrealGame` y
   `/sdcard/UnrealGame/VR_Test`, abrir la app (crea la suya en ~5 s), cerrarla y recién escribir `UECommandLine.txt`. El instalador
   ahora espera a que exista la carpeta de la app.
- Una gafa que se desconecta a mitad de `-Lanzar`: revisar paquete, tamaño del OBB y la línea; relanzar con `-SoloLinea -Lanzar`
  (antes `am force-stop`, si no el lanzamiento solo trae al frente el proceso viejo).
- La IP de la pantalla la decide Beltrán (`-Wall`); no usar la red en la que esté el PC en ese momento.
Relacionado: [[ic-recorrido-v2-marco]].
