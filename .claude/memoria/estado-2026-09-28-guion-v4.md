---
name: estado-2026-09-28-guion-v4
description: "2026-09-28: borrador del GUION V4 (narrativa + development) en docs/historia/GUION-V4-2026-09-28.md — Hall con 2 puertas + un solo Centro; sin level streaming; anclas únicas; contrato BP_StageBase_SC; 13 decisiones abiertas para Beltrán"
metadata:
  node_type: memory
  type: project
  originSessionId: 4e6c96c4-8fb5-4b5e-a4f1-3786731604db
  modified: 2026-09-28T09:58:27.202Z
---

Pedido de Beltrán (2026-09-28): la obra pasa a **dos lugares** — el **Hall** (arquitectura con puerta de entrada y de salida) y **un solo Centro** donde el pawn se detiene para siempre y cambian entorno + mecánica por etapa; **un solo juego de TargetPoints** (V3 tenía 12 de Alma y 7 de la ameba apilados en el mismo sitio). Pidió además que el guion incluya sonidos, VO, cuándo entran y **quién llama a quién**.

Borrador escrito: **`docs/historia/GUION-V4-2026-09-28.md`** (no aprobado todavía). Lo central:
- **Sin level streaming en runtime** (recomendación dada): todo cargado desde el arranque, estaciones por tag en 3 canales; `BP_Director_Rooms` queda solo como perilla `MPC_Room.RoomLight` del Hall. Matiz opcional: sublevels *Always Loaded* como capas de editor/trabajo paralelo.
- 🆕 `BP_StageBase_SC` (StagePrepare/Practice/Begin/ForceEnd/Release + `OnStageDone` declarado una vez en el padre) + un adaptador por etapa sobre los paquetes portables.
- 🆕 Transición = **velo de color** (Ganzfeld translúcido `M_GanzVeil_SC`) en vez de negro; en Loving el velo puede ser el entorno.
- 🆕 `BP_Director_Music` lo llama el guion (hoy escucha la caminata y en V3 se queda en Ambient 4 las 5 etapas).
- Nivel nuevo desde cero `MapsV4/L_SoulCharger_V4` recomendado; `BP_Director_Story` duplicado y limpiado (recomendado) para congelar V2/V3.

**Why:** es la base del próximo nivel; sin esta nota la próxima sesión rehace el análisis de contratos y audio.
**How to apply:** al retomar, leer el §10 del doc (13 decisiones abiertas) y preguntarle a Beltrán cuáles cerró antes de construir nada. No hay texto escrito de los 33 VO en el repo (solo archivos) — pedírselos. Ver [[estado-2026-09-21-nivel-definitivo-v3]], [[mecanicas-exportables-mandato]], [[arquitectura-manager-control]].
