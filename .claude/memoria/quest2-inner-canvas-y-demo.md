---
name: quest2-inner-canvas-y-demo
description: "2026-11-13: Inner Canvas y la demo bilingüe BDW en Quest 2. El APK PICO abre en 2D en Quest (cuadrado negro con audio); variante innercanvasquest creada; fps medidos"
metadata:
  node_type: memory
  type: project
  originSessionId: 61db169f-40e4-4a2e-a3e4-d8082d24d44d
  modified: 2026-11-13T15:37:04.674Z
---

**2026-11-13 (tarde, después del evento).** Beltrán conectó Quest 2 (serie `1WMHHA61PY2147`, Horizon OS 209, solo 60/72 Hz).
Le costó el modo desarrollador: "unexpected error" en Horizon y visor pegado en el emparejado de mandos tras un factory reset;
lo resolvió él con otro reset.

- **El APK PICO de Inner Canvas NO sirve en Quest:** la variante `innercanvas` apaga `bPackageForMetaQuest` y saca
  `com.oculus.supportedDevices` → Quest lo abre como ventana 2D (cuadrado negro, se oye el audio). Desinstalado del Quest 2.
- **Variante nueva `innercanvasquest`** en `tools/unreal/empaquetar_obra.py` (`ini_quest`: exige empaquetado Meta + quest2 y pone
  `DisableRHIThread=False`, porque el plugin PICO apaga el hilo RHI en Android). Paquete `com.almadigital.innercanvasquest`,
  carpeta `Android_InnerCanvasQuest`, copia en `Recursos/Inner Canvas/APK Quest/`. Instalar:
  `instalar_pico_ic.ps1 -Variante quest -Serial … -Slot N -Wall IP -Lanzar`. Instalado en el Quest 2 como visor 1, Wall 192.168.0.190.
- **Demo bilingüe (`demobi`, APK 24-10) va tal cual** (es de antes del plugin PICO, manifiesto de Quest): `instalar_quest.ps1 -Variante demobi`.
- **FPS en Quest 2 (sin el visor puesto, `prox_close`):**
  - Inner Canvas Quest, título: 66-73 de 72, GPU 75 %, App 9,5 ms. Falta medir dibujando.
  - Demo bilingüe, menú: 52-57 al 120 % (su valor); 64-70 al 100 %; 66 al 80 % (casi igual) → GPU 80-85 %, no saturada: no es solo
    resolución. Quedó `-DemoRenderPct=100` en el UECommandLine.txt de ese visor.
- Medir la GPU: `adb shell cat /sys/class/kgsl/kgsl-3d0/gpubusy` (ocupado/total). FPS de la app: `logcat --pid=<pid de la app>`,
  los `FPS=` de otro pid son del menú de Meta.

Relacionado: [[estado-2026-11-11-pico-enterprise]], [[demo-bdw-2026-10-16]], [[ic-recorrido-v2-marco]].
