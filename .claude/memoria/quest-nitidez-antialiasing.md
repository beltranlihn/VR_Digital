---
name: quest-nitidez-antialiasing
description: palancas para bordes finos / menos aliasing en Quest 3 standalone (OpenXR) — corregido 2026-07-25 tras verificar CVars en vivo
metadata: 
  node_type: memory
  type: project
  originSessionId: 34772209-5bc5-45e2-8698-3b27cf79f3fc
  modified: 2026-08-21T13:33:55.828Z
---

Bordes pixelados en Quest 3 standalone = aliasing. Proyecto usa **OpenXR nativo** (no Meta XR plugin), UE 5.8, mobile forward.

## 🔴 ACTUALIZACIÓN 2026-08-21 — lo canónico ahora vive en el REPO
El triaje completo está en `references/gotchas.md` ("Triaje del aliasing: MSAA arregla UNA sola de las tres clases"). Resumen de lo nuevo:
- **`r.MobileMSAA` NO EXISTE** (línea heredada del VRTemplate, muerta). El real es `r.MSAACount` (default 4, por eso nunca se notó). **El log del device delata cualquier CVar muerto**: `dummy variable created` = no existe; `Set CVar` = sí existe. Un grep sobre el log audita toda la config.
- **`xr.OpenXRFBFoveationDynamic=1` causa aliasing INTERMITENTE** → pasado a **0**. Sube solo el nivel de foveación cuando la GPU se aprieta, así que la periferia pierde resolución justo en las salas cargadas. Síntoma confuso: aliasing que aparece en unas salas y no en otras sin que cambie el contenido.
- Resolución **125 → 135**.
- **El aliasing del piso NO era de bordes sino de TEXTURA** (`T_Grid` del XRFramework). La textura estaba bien; el problema era el grupo `TEXTUREGROUP_World`, que viene `MinMagFilter=aniso, MipFilter=point` = aniso **sin trilineal** → costura de mip dura que "nada" al mover la cabeza. Fix: sobrescribir **solo ese grupo** con `MipFilter=linear` en el perfil hoja (`Config/Android/AndroidDeviceProfiles.ini`, sección `[Meta_Quest_3 DeviceProfile]`). ⚠ No se arregla en el asset: `Filter=TF_Trilinear` **pierde la anisotropía**.
- 🔴 **Regla de medición**: buscar strings dentro del `.pak` staged sirve para `Config/Android/*.ini` (van sin comprimir) pero **NO para `DefaultEngine.ini`** (va coalescido). Control positivo obligatorio: si `r.MobileHDR=False` tampoco aparece, la búsqueda no prueba nada.

## 🔴 CORRECCIÓN 2026-07-25 — lo que decía antes este archivo era FALSO en UE 5.5+
Verificado en vivo con `EditorAppToolset.SearchCVars` (hacerlo SIEMPRE antes de confiar en un `.ini`; un CVar inexistente no da error, simplemente se ignora):

| CVar del ini viejo | Resultado real |
|---|---|
| `vr.PixelDensity=1.2` | **NO EXISTE** (`{}`) → 2 años de config muerta; se renderizaba al 100%, no 120% |
| `xr.OpenXRFB.FoveationLevel` (con punto) | **NO EXISTE** → el FFR nunca se activó |

**Los nombres correctos (UE 5.5+):**
1. **`xr.SecondaryScreenPercentage.HMDRenderTarget`** = la palanca #1 real. Reemplaza a `vr.PixelDensity` y la escala pasó de 1.0 a **100 = porcentaje**. 100 = resolución recomendada del runtime; **125 ≈ panel nativo del Quest 3** (2064x2208/ojo vs 1680x1760 que da el default). Aplicado: **125**. Ventaja extra: escala dentro del compositor OpenXR → funciona con `r.MobileHDR=False`.
2. **FFR**: `xr.OpenXRFBFoveationLevel` / `xr.OpenXRFBFoveationDynamic` (**sin punto** tras OpenXRFB) + `bIsFBFoveationEnabled=True` en `[/Script/OpenXRHMD.OpenXRHMDSettings]` + `r.VRS.Enable=1` (Support ya venía en 1). Aplicado **nivel 1 (Low)**, no 2: Meta advierte que niveles altos degradan visiblemente texto/UI del centro.
3. **MSAA** ya en 4x (`r.MSAACount=4` confirmado en vivo) = máximo útil, **no subir** (Meta: mejor gastar GPU en resolución que en más MSAA).

## 🔴 MSAA NO arregla el aliasing de la UI (clave)
Meta lo dice explícito: **MSAA no funciona en objetos transparentes**. Los iconos/texto del WidgetComponent son alpha-blend dentro de un render target → el aliasing vive **dentro de la textura**, no en un borde de polígono. Ninguna cantidad de MSAA lo toca. Tampoco hay TAA/TSR/FXAA en mobile forward (no existen), ni `r.Tonemapper.Sharpen` (no es de móvil, y sin MobileHDR no hay tonemapper).

**Lo que sí sirve para la UI**, en orden: (a) resolución de render (#1 arriba); (b) ajustes de textura (abajo); (c) **Stereo Layer / compositor layer** = la solución de fondo (el panel no pasa por el eye buffer → no sufre resampleo; también saca el video del render target del widget). Limitación: no se ocluye con geometría (irrelevante en obra oscura sin geometría) y **no se ve en VR Preview, hay que probar en visor**. Máx 16 layers en Quest.

## Texturas de UI — "se ve borroso al entrar y después mejora" = mip pop-in por streaming
Causa: estaban en `TEXTUREGROUP_World` + streaming + `TC_Default`. Config correcta aplicada a los iconos:
`NeverStream=true` (mata el pop-in) · `LODGroup=TEXTUREGROUP_UI` · `CompressionSettings=TC_EditorIcon` (=UserInterface2D, sin artefactos de bloque en gradientes) · **`MipGenSettings=TMGS_SimpleAverage` + `Filter=TF_Trilinear`** · `MaxTextureSize=1024`.
- ⚠️ **Ojo con NoMipmaps:** si la textura es más grande que su tamaño en pantalla (era 2048 mostrada a ~970px = minificación 2:1), quitar mips **empeora** el aliasing. Mips + trilinear + NeverStream = lo mejor de ambos (sin pop-in y sin shimmer).
- ⚠️ `UserInterface2D` es **sin comprimir** → 2048² = ~16 MB/textura. Limitar `MaxTextureSize` al tamaño real de display (1024) baja memoria 4x y además deja casi 1:1 (menos aliasing).

## Video en Quest
Ver [[video-packaging-quest]]. Lag ≠ VFR necesariamente: acá el formato estaba bien (H.264 yuv420p 30fps CFR sin B-frames) y el problema era **2048x2048 @ 13-22 Mbps** (4.2 MP/frame). Re-encodeados a **1024x1024 @ 4 Mbps** (44 MB → 8 MB total). H.264/H.265 tienen decode por hardware en todos los Quest; VP8 no.

Cambios de `[SystemSettings]` requieren **reiniciar el proyecto** y re-empaquetar. Ver [[soul-charger-target-quest]], [[instructions-widget]].
