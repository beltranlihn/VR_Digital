# TK-22 · INT · el portal con su armado (P1) (V7-302, parte del portal)

## Plan
- **Objetivo:** que el portal se arme en 1,5 s (desde el centro, con la membrana que se abre por `ArmadoT`) cuando la hija lo pide, con `BPC_ArmadoV7_SC` de ANI. La API del portal (`Armar()`, `Ocultar()`, `bArmado`) no cambia, así que la hija del Hall y el director no se tocan.
- **Riesgo:** A (BP con instancia colocada en `V7_Hall`). **Revisión previa de REV:** APROBADO CON NOTAS (notas/REV.md, "Revisión TK-22"). **R22-a:** va **después de TK-05b** (la prueba propia de `BPC_ArmadoV7_SC`); si se adelanta, el acta lo dice: "primera prueba del componente". **R22-b:** el tag `ArmadoSK` va con un `set_properties` aparte (`ComponentTags` = [`ArmadoSK`]) sobre la plantilla del componente `SK` en el CDO, y se relee en el CDO **y** en `V7_Hall.BP_PortalV7_SC_C_0.SK` (si la instancia no lo tiene, se escribe en la instancia o se repone el actor). **R22-d:** en el log del humo, 2 `ARMADO BP_PortalV7_SC_C_0: armado en 1,5 s` (inicio y final) y por lo menos 1 `desarmado` (el `Ocultar` del inicio). Si no aparece el desarmado, el portal del final arranca desde el estado equivocado: no se da por bueno.
- **Assets que se MODIFICAN:** `/Game/SoulCharger/ObraV7/Blueprints/BP_PortalV7_SC` (con `Test_QuestCtrl` abierto, gotcha 402) y, si hace falta, la instancia `BP_PortalV7_SC_C_0` de `V7_Hall` (se repone solo si no hereda bien los componentes nuevos; ver abajo).
- **Cambios en `BP_PortalV7_SC`:**
  1. Componente nativo **`SK`** (`SkeletalMeshComponent`) con `SK_Portal_SC`, slot 0 `M_Portal_SC` y slot 1 `M_PortalMembrana_SC`, yaw −90 y z +120 (igual que `Aro`), sin colisión ni sombras, **tag de componente `ArmadoSK`**.
  2. Componente **`Armado`** (`BPC_ArmadoV7_SC`): `AnimArmar` = `A_Portal_Armado_SC`, `AnimDesarmar` = `A_Portal_Desarmado_SC`, **`bStartArmado` false** (el portal nace desarmado y oculto).
  3. `Aro` y `Membrana` (P0) quedan con `bVisible` false y **sin** tag `ArmadoUso` (indicación de ANI: el SK queda visible una vez armado). No se borran: vuelta atrás.
  4. Variable `PartituraV7` (CDO = `DA_PartituraV7`).
  5. `Armar()` (grafo vaciado y reescrito): visible → `Armado.SetDuraciones(Armado_Dur, Desarmado_Dur)` → `Armado.Armar()` → sonido `VR_shep_scale_up_01` (como en P0) → `bArmado` true → log `PORTAL V7: armado (P1)`.
  6. `Ocultar()`: `Armado.Desarmar()` (así queda desarmado para la próxima vez, bajo el blanco) → oculto → `bArmado` false.
- **Instancia colocada (gotchas 111/212):** después de compilar, en `V7_Hall` se lee si `BP_PortalV7_SC_C_0` tiene `SK` con malla y `Armado` con sus tomas. Si no, se repone: misma pose (350, 0, 76,97, yaw 180), label y tags. Esa instancia no tiene valores de Beltrán (la puse yo en TK-13). Censo antes y después.
- **Fuentes:** `VR_Test/Saved/ClaudeScripts/ObraV7/src/tk22/`: la spec para `ObraV6/src/build_v6.py` (componentes y variable) y los cuerpos de `Armar`/`Ocultar`. Se escriben después de la aprobación de REV.
- **Cómo se verifica:** compila; en el log del humo V7, `ARMADO BP_PortalV7_SC_C_0: armado en 1,5 s` (del componente), dos veces (inicio y final); capturas desde `StopInside` en 3 momentos (antes, durante y después del armado) en PIE con `DebugStart` del paso 25, o recorte del elemento (QA); 0 errores y V5 = 0.
- **Duración:** 30 min + el humo. **Corte seguro:** el BP compilado y guardado, con `Aro`/`Membrana` todavía visibles (P0) si la instancia no hereda: la V7 sigue como después de TK-13.
- **Fuera de este ticket (REV N3, antes de cocinar):** `L_SoulCharger_V7` arrastra los 6 subniveles de la Obra (Test_*), y en el editor carga el `Test_Hall` original. Hay que quitarlos a mano en el panel Levels antes de la variante v7 del empaquetado (el MCP no puede). Anotado para la entrega (V7-4xx).

- **Scripts finales (12:00), probados en seco con `src/seco.py` (OK en 4 modos):** `VR_Test/Saved/ClaudeScripts/ObraV7/src/tk22/tk22_portal_p1.py` (BP, `Test_QuestCtrl`) y `tk22_nivel.py` (instancia en `V7_Hall`: tag `ArmadoSK`, malla, tomas, `bStartArmado`; se repone solo si el componente no llegó).

## Acta
(al devolver)
