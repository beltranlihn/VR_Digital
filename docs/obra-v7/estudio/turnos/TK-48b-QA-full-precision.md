# TK-48b · QA · "Use Full Precision UVs" en 7 mallas, con el SlateInspector

## Plan (22:47, sin editor; solo se leyó `describe_toolset`)
- **Por qué así:** a mano no se pudo marcar, porque el editor de mallas no recibe los clics de computer-use. `StaticMeshTools` y `SkeletalMeshTools` no tienen los Build Settings. `SlateInspectorToolset` maneja Slate directo (Snapshot / Click / Type / Windows) y ya se usó en el proyecto (`BP_InstrPanel_V6`: Windows close y Click).
- **Mallas:**
  - `ObraV7/Modelos/PlataformaEscaneo/`: `SK_ScanPlat_SC`, `SM_ScanPlat_SC`, `SM_ScanPlatAros_SC` (están en disco);
  - `ObraV7/Modelos/HUD3/`: `SK_HUD3_SC`, `SM_HUD3_SC`, `SK_Contenedor3_SC`, `SM_Contenedor3_SC` (las importa ART; a las 22:47 la carpeta todavía no existe).
- **Script:** `VR_Test/Saved/ClaudeScripts/ObraV7/src/qa/corto/fullprec.py`, un paso por llamada y return plano. El Snapshot se filtra adentro del script: solo vuelven las líneas con "search", "full precision", "apply changes", "build settings", "LOD 0" y "close", con su ref.

### Secuencia por malla
1. **`leer` (control, antes):** con ObjectTools, en la SM `SourceModels[0].BuildSettings.bUseFullPrecisionUVs` y en la SK `LODInfo[0].BuildSettings.bUseFullPrecisionUVs`. Se espera false. Si la propiedad no se puede leer, lo digo y queda solo el control por la UI.
2. **`abrir`:** `EditorAppToolset.OpenEditorForAsset(ruta)` y después `Windows(list)`. Ahí se ve si el editor salió como ventana propia (título = nombre de la malla) o como pestaña de la principal.
3. **`buscar`:** `Observe` y `Snapshot` filtrado de esa ventana, para encontrar el buscador de Details.
4. **`filtrar`:** `Type(buscador, "full precision")` y otro Snapshot filtrado, para encontrar la fila **Use Full Precision UVs** de LOD 0 > Build Settings.
5. **`marcar`:** `Click(checkbox)` y Snapshot de la fila. **Control positivo en la UI:** el estado tiene que figurar como marcado.
6. **`aplicar` (solo SM, y en SK si aparece el botón):** `Click("Apply Changes")`, ~2 s de espera, y Snapshot.
7. **`guardar`:** `AssetTools.save_assets([ruta explícita])`. Nunca una lista vacía, y solo rutas de `ObraV7/Modelos/`.
8. **`leer` (control, después):** ObjectTools tiene que dar true.
9. **`cerrar`:** si es una ventana propia, `Windows(close, índice)` solo si el título contiene el nombre de la malla. Si es una pestaña de la principal, se cierra con el botón de esa pestaña (ref leído en `buscar`). **Nunca se cierra la ventana principal.** Después, `Unobserve`.
- **Si el SlateInspector no puede** (no encuentra el buscador o la fila, el Click no cambia el estado, o el control da false después de guardar), se para y se avisa en una línea, sin rodeos.
- **Antes de tocar nada:** `IsPIERunning` falso, y la lista de paquetes sucios para no guardar nada ajeno.

## Acta (22:58 a 23:03)
| Malla | Antes | Después | Cómo |
|---|---|---|---|
| SM_ScanPlat_SC | sin marcar | marcada | clic + Apply Changes (Build Settings); al reconstruirse, el panel leído de la malla sigue marcado |
| SM_ScanPlatAros_SC | sin marcar | marcada | ídem |
| SM_HUD3_SC | sin marcar | marcada | ídem |
| SM_Contenedor3_SC | sin marcar | marcada | ídem |
| SK_ScanPlat_SC | sin marcar | marcada | clic; al cerrar aparece el modal "We have to apply level of detail changes…" y el director da OK; se guarda de nuevo; reabierto: marcada |
| SK_HUD3_SC | sin marcar | marcada | clic; modal + OK del director; guardada de nuevo |
| SK_Contenedor3_SC | sin marcar | marcada | ídem |
- **Control:** ObjectTools **no** puede leer `SourceModels` (SM) ni `LODInfo` (SK): "could not be read". El control es el estado del checkbox en Slate:
  - en las SM, releído después de Apply Changes con widgets nuevos (refs nuevas), que leen la malla;
  - en `SK_ScanPlat_SC`, releído después de reabrir el editor;
  - las 7 terminan con `is_dirty` false.
- **Trampa:** en el editor de SK, Build Settings no tiene Apply Changes propio. Los cambios se aplican al cerrar, con un modal (OK/Cancel) que bloquea el MCP hasta que alguien lo acepte. La primera vez lo tomé por sorpresa y el MCP cortó a los 300 s; después lo avisé antes de cada cierre.
- **Script:** `src/qa/corto/fullprec_uno.py` hace una SM entera en una llamada (abrir → filtrar → marcar → Apply → releer → guardar → cerrar).
- **`Test_V7Objetos`** aparece con cambios sin guardar (*), pero no por este turno: no lo toqué ni lo guardé. Al devolver TK-43 a las 20:52 tenía `is_dirty` false.
