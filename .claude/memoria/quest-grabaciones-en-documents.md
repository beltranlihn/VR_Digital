---
name: quest-grabaciones-en-documents
description: "Grabaciones del Quest 3 de Beltrán: el casting de MQDH graba EN EL VISOR a /sdcard/Documents/Casting_Video_<epoch ms>.mp4 (2560x1440@60 con audio, sin mic); receta para grabar la obra entera"
metadata:
  node_type: memory
  type: reference
  originSessionId: 4e6c96c4-8fb5-4b5e-a4f1-3786731604db
  modified: 2026-10-01T19:29:27.684Z
---

Las grabaciones de video del Quest 3 de Beltrán quedan en **`/sdcard/Documents`** (`Casting_Video_<epoch ms UTC de inicio>.mp4`), no en `/sdcard/Oculus/VideoShots` (lo último ahí es de julio).

**Receta para grabar la obra de principio a fin (probada 2026-10-01; detalle de equipo en `docs/WORKFLOW-EQUIPO.md` § Grabar la experiencia):**
- MQDH → Device manager → *Cast Device* abre la ventana "Meta Casting" (`casting.exe`, pedir acceso aparte en computer-use).
- Hay que grabar con el botón de video de su barra inferior (aparece al pasar el mouse cerca de y≈769 en el marco 1456×819).
- Ajustes guardados: Recording 60 Mbps / MÁX / 60 FPS; "Pause when recording" ON.
- Medido: 2560×1440 a 60 fps. Audio = mezcla del sistema; el micrófono no entra (Beltrán lo exige). El Hall da 72 fps grabando y sin grabar.
- Fotos: `scratchpad/rec/fotos.py <video> <carpeta> nombre=HH:MM:SS --rafaga N --antes S` saca cuadros cruzando la hora del logcat o la del dictado con la del nombre del archivo. No cuesta fps.
- 🔴 Hay que recodificar el audio SIEMPRE antes de entregar: si no, Premiere lo importa sin sonido. El grabador mete la configuración AAC como primer paquete y rellena los demás a 1536 bytes. Con `-c:v copy -c:a aac -b:a 384k`; el comando está en WORKFLOW-EQUIPO. El video viene todo en cuadros clave, así que el corte es exacto.
- `metavr capture video` NO sirve: no graba y se trae un video viejo.
- ⚠ El Administrador de tareas "siempre visible" tapa MQDH y no se puede minimizar (es elevado). Mover la ventana de MQDH con `SetWindowPos` a la franja libre.

**Why:** el 2026-09-21 Beltrán pidió el último video y yo busqué solo en `VideoShots`, con un `find` que falló en silencio. El 10-01 pidió grabar la obra entera con buena calidad, con audio y sin micrófono, desde el casting y no desde Unreal.

**How to apply:**
- Ante "sacá el video del Quest": `adb shell ls -lt /sdcard/Documents /sdcard/Oculus/VideoShots /sdcard/Movies` y traer el más nuevo. Usar `adb` por PowerShell (Git Bash rompe las rutas `/sdcard`).
- Si una búsqueda da vacío, comprobarla con algo que se sabe que existe ([[debugging-instrumento-sin-validar]]).
- Ante "arranca": logcat a archivo, grabar, lanzar la app, y detener al final de los créditos.
