---
name: video-packaging-quest
description: cómo empaquetar videos (FileMediaSource) para que salgan en el APK de Quest standalone
metadata: 
  node_type: memory
  type: project
  originSessionId: 34772209-5bc5-45e2-8698-3b27cf79f3fc
---

Los `FileMediaSource` en UE guardan por defecto una **ruta absoluta** al `.mp4` (ej. `C:/Users/.../Recursos/Marca e interfaz/Asset/Icon 4.mp4`). Eso funciona en PIE en la PC pero **NO en el APK de Quest**: la ruta no existe en el dispositivo y, si el `.mp4` está fuera de `Content/`, nunca entra al empaquetado. Síntoma: toda la experiencia corre pero las MediaTextures quedan vacías (fondo negro/nada).

**Fix (validado 2026-07-19):**
1. Copiar los `.mp4` dentro de `Content/` (usé `Content/Media/`), con **nombres sin espacios** (los espacios rompen el player en Android).
2. En cada `FileMediaSource`, poner `FilePath` **relativo** con prefijo `./` (ej. `./Media/Icon4.mp4`). Se resuelve contra `Content/` en PIE y en el APK. Vía MCP: `ObjectTools.set_properties` sobre el asset `.../Icon_4.Icon_4` con `values="{\"FilePath\":\"./Media/Icon4.mp4\"}"`, luego `AssetTools.save_assets`.
3. En `DefaultGame.ini` sección `[/Script/UnrealEd.ProjectPackagingSettings]` agregar `+DirectoriesToAlwaysStageAsUFS=(Path="Media")` para que los `.mp4` crudos entren al APK. Requiere reiniciar el proyecto antes de empaquetar.

Assets afectados en Soul Charger: `Icon_4`/`Icon5` (FileMediaSource) → `Icon4_MediaPlayer`/`Icon5_MediaPlayer` → `Icon4_Texture`/`Icon5_Texture` (MediaTexture), en `/Game/SoulCharger/Stages/Breath/Widget/`. El material del icono ([[instructions-widget]] `M_UIIcon`) sí muestrea bien la MediaTexture — el problema era solo el archivo, no el material. Ver [[soul-charger-target-quest]].
