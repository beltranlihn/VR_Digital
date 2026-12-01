---
name: quest-link-driver-nvidia
description: "Meta Quest Link se rompe con drivers NVIDIA nuevos; la maquina de Beltran tenia 610.62 y hay un instalador 566.14 cacheado en disco"
metadata:
  type: reference
---

**2026-09-27.** Meta Horizon Link mostro un cartel: *"Your NVIDIA graphics driver has a known bug
which causes Meta Horizon Link to freeze-up during gameplay. Please roll back to version 591.86
or earlier."* La maquina tenia **610.62**.

**La maquina**: GeForce RTX **4060 Laptop** + Intel UHD (hibrida), Windows 11 Home 26200.

🔑 **No habia rollback disponible**: el DriverStore solo tenia `oem131.inf` (el driver actual), asi
que el boton "Revertir al controlador anterior" estaba gris.

✅ **Pero habia un instalador cacheado**, completo y con firma valida de NVIDIA:
`C:\ProgramData\NVIDIA Corporation\Downloader\<hash>\566.14-notebook-win10-win11-64bit-international-nsd-dch-whql-g.exe`
(568 MB). **Antes de mandar a descargar 800 MB de la web, mirar ahi** — y en
`C:\NVIDIA\DisplayDriver\`, que es donde quedan los instalados a mano.

⚠ **Windows Update repone el driver nuevo** despues de bajar de version. Si Link vuelve a fallar
en unos dias, es eso.

⚠ El cartel habla de **congelamientos durante el juego**, no de fallo de conexion — si despues del
rollback sigue sin conectar, el problema es otro (cable/Air Link, runtime OpenXR activo).

🔴 **Instalar un driver de video no lo hago yo**: es modificacion de sistema, corre en modo kernel
y un fallo deja la maquina sin imagen. Se prepara todo y lo ejecuta Beltran.

**2026-09-30.** Crash al iniciar VR Preview en `Test_Hall`: `EXCEPTION_ACCESS_VIOLATION` dentro de `LibOVRRTImpl64_1` (runtime de Link) llamado por `OpenXRHMD` en el hilo RHI (`EndDrawingViewport`), ~2 s despues del Play. No es contenido nuestro: el doble "Resizing VR buffer" (4368x2400 -> 3488x1920) es el patron normal del primer VR Preview de cada sesion (visto en logs de agosto y septiembre). Diagnostico: `Saved/Crashes/UECC-*/CrashContext.runtime-xml` (`ErrorMessage` + `CallStack`).
Al reabrir, Unreal ofrece "Restore Packages" con los autosaves de los paquetes que estaban sucios al caer (esta vez `BP_HUDArt_SC` y `BP_SoulHUD_SC`, solo recompilados): el restore escribe el `.uasset` en disco. Revisar esa lista en el log nuevo (`Restore Packages`) antes de decir "no se perdio nada".
