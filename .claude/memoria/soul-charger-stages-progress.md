---
name: soul-charger-stages-progress
description: "puntero: el estado por stage de Soul Charger es canonico en el repo (docs/historia/ESTADO-STAGES.md), no aca"
metadata: 
  node_type: memory
  type: project
  originSessionId: 94fecb90-ebc3-43ab-802e-b1f7ec9b1b6a
  modified: 2026-08-13T13:40:05.412Z
---

🔴 **El estado de cada stage vive en el REPO, no en la memoria local**: [`docs/historia/ESTADO-STAGES.md`](docs/historia/ESTADO-STAGES.md) (alto nivel, lo ve tambien el otro dev) + el tracker de cada Blueprint en `.claude/skills/unreal-vr/blueprints/` (`_INDEX.md` es el mapa). Consultar ahi antes de afirmar en que anda un stage; esta nota se dejo como puntero porque la version local se desactualizo dos veces.

Lo unico que conviene recordar de memoria: **Breath es la plantilla arquitectonica** de la obra — sensor / consumidor tonto / manager separados, widget de instrucciones si aplica, cierre por manager + fade + transicion. Al arrancar un stage nuevo se copia ese patron y se crea su tracker desde el dia 1.

Relacionadas: [[soul-charger-esqueleto-estado]] · [[breath-counting-system]] · [[breath-mecanica-validada]] · [[instructions-widget]]
