---
name: pieeg-repo-dev-propio
description: "Desde 2026-12-01 todo el PiEEG (app + hardware + docs + historia) vive en el repo PRIVADO github.com/beltranlihn/EEG_Software_Dev, local en Projects/Pieeg Dev; la app se publica a Alma_Pieeg_App (público) con git subtree"
metadata:
  node_type: memory
  type: project
  originSessionId: 8c537e4f-24db-40f3-80fc-e9d29b0be118
  modified: 2026-12-01T15:32:59.653Z
---

El 2026-12-01 Beltrán se pasó a una laptop nueva y pidió separar el PiEEG del repo de VR. Se armó el repo privado
`github.com/beltranlihn/EEG_Software_Dev` (local desde 12-01: `D:\Studio\02_Proyectos\05_EEG Software\EEG_Software_Dev`; antes `Desktop/Alma Digital Studio/Projects/Pieeg Dev` en el PC viejo):
- `app/` = subtree de Alma_Pieeg_App (público, para la comunidad PiEEG) con historial completo. Publicar: `git subtree push --prefix app public main` (solo con su orden).
- `hardware/`, `docs/sensor/`, `docs/historia/` (las notas de memoria del PiEEG copiadas), `tools/`, `CLAUDE.md` con el estado.
- `VR Unreal/EEG Alma Center` quedó intacta (hardware/ nunca commiteado ahí) hasta que la laptop nueva funcione.

**Why:** trabajo ordenado en otra máquina; la memoria de Claude no viaja, el repo sí.
**How to apply:** trabajo nuevo del PiEEG va en Pieeg Dev, no en VR Unreal/EEG Alma Center. STL: solo commitear los que se imprimen. Relacionado: [[eeg-alma-center-plan]], [[caja-pieeg-disco-cartucho]].
