---
name: comunicar-solo-con-sesiones-del-proyecto
description: Mensajes a otros agentes solo a sesiones de ESTE proyecto (cwd VR Unreal); verificar el cwd antes de mandar
metadata:
  node_type: memory
  type: feedback
  originSessionId: 4e6c96c4-8fb5-4b5e-a4f1-3786731604db
  modified: 2026-10-02T16:08:46.899Z
---

Todo lo que se comunique a otros agentes va **solo a sesiones de este proyecto** (cwd `...\Projects\VR Unreal`). Nada a las de ServerEEG (`Code\ServerEEG_SoulCharger`), Immersive Studio Pro, WebApp Alma ni otras, aunque el título suene a Soul Charger.

**Why:** pedido de Beltrán 2026-10-02 "para no enredar las comunicaciones". Los títulos de sesión cambian (la del editor web pasó a llamarse "Veation VR Studio" con cwd VR Unreal) y no sirven para saber a qué proyecto pertenece.

**How to apply:** antes de un SendMessage, `ccd_session_mgmt.list_sessions` y mirar el `cwd` del destino. Si no es VR Unreal, no se manda: se le dice a Beltrán. Lo que deba durar (acuerdos, formatos) va además a un archivo del repo, no solo al mensaje. Relacionado: [[narrativa-orquestador-manda]], [[editor-compartido-avisar-y-tomar-prioridad]].
