---
name: calibracion-analisis-hallazgos
description: "análisis de calibración: el informe canónico vive en docs/historia/ANALISIS-CALIBRACION-2026-08-24.md (14 usuarios); zona segura ya APLICADA al sensor (23/33-63, delay 1.5)"
metadata: 
  node_type: memory
  type: project
  originSessionId: ff94f101-a0c7-4591-ade4-5bbd47323964
  modified: 2026-08-24T14:59:04.337Z
---

🔴 **Canónico en el repo: `docs/historia/ANALISIS-CALIBRACION-2026-08-24.md`** — análisis de las 14 sesiones de la Quest (labels por prompt-timing, 72 Hz). Este archivo es solo el puntero + lo operativo.

## Lo esencial (2026-08-24, reemplaza el análisis de julio de 2 usuarios)
1. **11/14 sesiones válidas; 3 anómalas (21%)** = el margen de error de protocolo. Criterio objetivo: gap `horiz` estómago/pierna > 3 cm + movimiento real en MOV. Las anómalas quedan RECHAZADAS por la zona (fail-safe).
2. **`horiz` separa perfecto con gap limpio 20→26 cm** entre estómago y pierna en los 11 válidos. `dist` redundante; `vdrop` solo acota altura.
3. **Zona aplicada a `BP_Sensor_Soul` (CDO + instancia)**: `SafeHorizMax` 23 · `SafeVDropMin` 33 · `SafeVDropMax` 63 · `ActivateDelay` 1.5 s. Cobertura ≥99.7%, rechazo pierna 100%. LOSO peor caso 66% (U12, el que define la envolvente) = el margen entre usuarios; más datos lo encogen.
4. `StillLin` 8 / `StillAng` 25 / `MinAmplitude` 0.003 **confirmados por los datos**. Inhala/exhala sigue sin generalizar con umbral global (amp reposo ≈ amp respirando).
5. ⚠ "Mano en el aire" NO está en el dataset — si sigue entrando en visor, el próximo levantamiento necesita un segmento "mano suspendida".

## Operativo
- Extracción: `adb pull /sdcard/Android/data/com.YourCompany.VR_Test/files/UnrealGame/VR_Test/VR_Test/Saved/SaveGames/` (adb por PowerShell, git-bash mangea rutas). Parseo: bloque ASCII mayor del `.sav`, filas por `\n` literal, header `CCOLS`.
- Ver [[level-calibration-plan]], [[soul-charger-esqueleto-estado]].
