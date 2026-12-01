---
name: robot-espejo-windows
description: "El \"robot\" (la demo en Windows que sigue al Quest por OSC) — v1 16-10, adaptado al director nuevo (BP_DemoFlow_SC) el 19-10; probado con Quest falso, falta visor real"
metadata:
  node_type: memory
  type: project
  originSessionId: 457250e6-d1bc-42f5-a939-00165c7f256b
  modified: 2026-10-19T14:52:17.803Z
---

El **robot** = la misma demo (L_Demo_*) empaquetada Win64 (`tools/unreal/empaquetar_robot.py`, renderer móvil ES3.1, `Robot.bat`) con `BP_MirrorLink_SC` en cada nivel: con visor emite, sin visor recibe. Recibe pose (cabeza + 4 mandos), input (inyección Enhanced Input), estado (`/sc/st`) y nivel. Guía: `docs/demo/ROBOT.md`; tracker `BP_MirrorLink_SC.md`.

- 16-10: menú/panel viejo/ensayo, probado con Quest falso (`tools/demo/mirror_test_send.py`) + arnés `tools/demo/probar_robot.py`.
- 19-10 (guion v2): `/sc/st` slot 2 = fase de `BP_DemoFlow_SC`, slot 3 = mano. El director LEE el enlace (`RemoteSync` sobre `RStF`) porque el catálogo no ve variables nuevas de otro BP hasta reiniciar el editor. Guiones nuevos `flujo_breath` / `flujo_draw`; receptor probado como proceso del juego (`probar_nivel.py --extra="-MirrorRole=2"`).

- Noche 19-10: `/sc/st` 9 floats (Muse del Quest → BioHub del robot por `Ingest`); gatillos del emisor por eventos `IA_Shoot_*` (las teclas XR no llegan a `IsInputKeyDown` en el visor: sin esto el robot no dibujaba); el robot no abre niveles solo (menú fase 10 y fin de experiencia) y su director espera la primera pose (`RobotHold`). Falta: vigía de enlace, prueba con Quest real.

**Why:** Beltrán quiere mostrar en pantalla lo que vive la persona sin streaming (cuesta rendimiento y depende de cables).
**How to apply:** lo próximo necesita visor: APK, `tools/demo/quest_ip_espejo.ps1 -IP <PC>` (sin verificar), `Robot.bat`, medir costo en el Quest. Sin visor: Quest falso + receptor (`-game` o el robot empaquetado vía arnés; el .exe es un lanzador con proceso hijo: `taskkill /T`). Ver [[demo-bdw-2026-10-16]].
- **20-10 noche**: estado de conexión en pantalla (`WBP_MirrorStatus_SC`, solo con `-MirrorRole=2` explícito), vigía de enlace (3 s, suelta gatillos/grips), IP del PC por `Robot.bat` (`-MirrorMyIP`, `mi_ip.ps1`), el robot no simula Muse (`RelayBioOne`). Probado con Quest falso (`--pausa`): 0 errores. Falta: Quest real en una red donde PC y Quest se vean (la de invitados del lab los aísla).
- **20-10, 23 h: PROBADO con el Quest real** por el **hotspot del laptop** (idea de Beltrán; la wifi de invitados del lab aísla clientes): laptop 192.168.137.1, Quest 192.168.137.165; robot LINK OK ~110-125 msg/s, sensor falso laptop → Quest → robot OK. El Quest quedó con `-MirrorIP=192.168.137.1`. `mi_ip.ps1` prefiere 192.168.137.x. Paso a paso en `docs/demo/ROBOT.md`.
- **11-20: otra vez por el hotspot del laptop** (red "Neurocosm"): PC 192.168.137.1, Quest 192.168.137.219. Receta que anduvo: `Packagings/Digital Sanctuary V1.0/Windows/Robot.bat` (su `mi_ip.ps1` toma sola la 192.168.137.x) + Quest por USB → `tools/demo/quest_ip_espejo.ps1 -IP 192.168.137.1 -Paquete com.almadigital.soulchargerdemobi -Lanzar` (el visor tenía guardada 192.168.0.190). Verificado: visor "MIRROR: emisor -> 192.168.137.1", robot ~180 msg/s. El visor no tiene depuración inalámbrica: cambiar la IP exige USB. Para volver al router de Alma: el mismo script con `-IP 192.168.0.190`.
