---
name: alma-lab-unreal
description: "Alma Lab en Unreal (21-11): Alma del laboratorio WebGPU llevada a Test_AlmaLab; APK com.almadigital.almalab instalado y aprobado por Beltrán; cuesta ~0 ms en reposo y ~0,5 ms hablando en Quest"
metadata:
  type: project
---
**Origen**: el laboratorio WebGPU `web/alma-lab/`, de la sesión "Mesh 3D".
- La fuente de verdad son los valores que guardó Beltrán: `web/alma-lab/presets/alma-lab-settings_Beltran_2026-11-21.json` (`P[1]` = A · Membrane, más `G` y `S`), más `matte.js`.
- Su referencia visual es `docs/alma-lab/referencia_Beltran.png`.

**Qué hay en Unreal**:
- **Nivel**: `/Game/SoulCharger/AlmaLab/Maps/Test_AlmaLab`, de fondo negro. Alma tiene que verse igual en cualquier nivel: sin fondo propio y sin leer la escena.
- **Alma**:
  - `BP_AlmaLab_SC`, una copia de `BP_Alma_SC` (el original no se tocó);
  - `M_AlmaLab_SC`, opaco, unlit y mate, con 3 Custom: WPO, normal con 2 vecinos y PS;
  - `M_AlmaLabMote_SC`: las motas siguen el contorno deformado y estirado;
  - malla icoesfera de nivel 5.
- **Botones**: SPEAK, STOP, APPEAR, DISAPPEAR, MOVE.
  - Reusan `BP_ShareButton_SC`, el láser `BP_SeqRig_SC` y el clic del menú de BDW.
  - `BP_AlmaLabPanel_SC` solo los une con Alma.
  - `PressSound` está en None en las instancias del nivel.
- **Voz**: rasgos precalculados por clip.
  - Se generan con `tools/alma_lab/unreal/precalc_voz.py <wav|carpeta>` y se cargan con `cargar_rasgos_mcp.py`.
  - attack/release/gain/onset se aplican en vivo como perillas.
- **Animaciones**: `inStyle` "exhale_rev" (la salida en reversa, pedida por Beltrán) o "bloom"; `outStyle` exhale de 1,8 s; `moveStyle` glide de 2,4 s.
- **Doc**: `docs/alma-lab/PASO-A-UNREAL.md`. Tracker: `blueprints/BP_AlmaLab_SC.md`.

**Ajustes de Beltrán después de verla en el visor**: "me gusta cómo se ve". Las motas quedaron a la mitad de tamaño y más transparentes (`moteSize` 0,00425, `moteAlpha` 0,3), y la entrada es el Exhale en reversa. `sheen` sigue en 0,1: falta su decisión (Mesh 3D sugiere 0).

**Empaquetar**: `python tools/unreal/empaquetar_obra.py --variante almalab` y después `instalar_quest.ps1 -Variante almalab`.

**Medir**: banderas `-AlmaHidden`, `-AlmaSpeakLoop` y `-AlmaMoveLoop` en `UECommandLine.txt`; en Git Bash, con `MSYS_NO_PATHCONV=1`.
- Resultado: sin Alma 3,72 ms; reposo 3,71; moviéndose 3,67; hablando 4,18 ms.
- No hacen falta los recortes grandes (LOD, normal analítica).

**Pendiente**:
- decidir si reemplaza a la Alma de la obra;
- el `sheen`;
- sin commit.

Relacionado: [[soul-charger-v6-reconstruccion]], [[alma-arquitectura]].
