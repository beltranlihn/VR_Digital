---
name: packagings-carpeta-de-versiones
description: "Las versiones entregadas van en VR Unreal/Packagings/<Nombre vX.Y>/ (Beltrán la movió ahí el 11-20; ignorada por git), no en el escritorio"
metadata:
  node_type: memory
  type: feedback
  originSessionId: 61db169f-40e4-4a2e-a3e4-d8082d24d44d
  modified: 2026-11-20T10:47:45.365Z
---

Las versiones que se entregan o se usan en un evento se guardan en
`C:\Users\beltr\Desktop\Alma Digital Studio\Projects\VR Unreal\Packagings\<Nombre vX.Y>\`.
**2026-11-20: Beltrán la movió DENTRO de `VR Unreal`** ("quiero que estén ahí"); antes estaba en `Projects\Packagings`.
`Packagings/` está en `.gitignore` (son GB: nunca al repo). CLAUDE.md, README, MAPA-DEL-PROYECTO y Recursos/LEEME actualizados.
Antes de un commit, confirmar que `git status` no muestre `Packagings/`. Cada una lleva sus APK (con su OBB), su build de Windows y un `LEEME.txt`. Nada de builds sueltos en el
escritorio. Pedido de Beltrán (2026-11-14): "Así empezamos a mantener limpio".

Estado al 11-14:
- `Digital Sanctuary V1.0` = la demo bilingüe de la BCN Design Week. Contiene `APK Quest/` (Demo_BDW_Bilingual 10-24),
  `Windows/` (el robot, que estaba en el escritorio como `SoulChargerDemo/Soul Charger Demo - Windows Bilingual`) y
  `Sensor Muse/` (Muse Integration 0.3.3 portable).
- `Inner Canvas v1.0` = el evento del 11-13. Contiene `APK PICO/`, `APK Quest/` y `Windows Pantalla/` (estaba en el escritorio).
  Beltrán escribió "Inner Canva": se usó el nombre real, con s.

**Why:** el escritorio se llenaba de versiones sin nombre, y no quedaba claro cuál se usó en cada evento.
**How to apply:**
- Al cerrar un evento o una entrega: armar ahí su carpeta con nombre y versión.
- Los APK se COPIAN desde `Recursos/.../APK`: los instaladores del repo siguen leyendo `VR_Test/Saved/Packaged`.
- Los builds de Windows se mueven.
- Sin las carpetas `VR_Test_Symbols_v1`: pesan ~430 MB y quedan en Recursos.
- Los scripts del repo archivan en `Recursos`, no en el escritorio. No hace falta cambiarlos.

Relacionado: [[ic-recorrido-v2-marco]], [[demo-bdw-2026-10-16]], [[quest2-inner-canvas-y-demo]].
