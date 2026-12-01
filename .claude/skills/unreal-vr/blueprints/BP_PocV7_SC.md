# BP_PocPadreV7_SC / BP_PocHijaV7_SC — prueba de concepto de override (V7, TK-01)

- Rutas: `/Game/SoulCharger/ObraV7/Blueprints/_poc/BP_PocPadreV7_SC` (Actor) y `BP_PocHijaV7_SC` (hija). Nivel: `/Game/SoulCharger/ObraV7/Maps/_poc/Test_PocV7` (copia de `Test_QuestCtrl` con una `BP_PocHijaV7_SC_C_0` a z −3000).
- Padre: función `PocHola()` (sin retorno) imprime "POC V7: PocHola del PADRE". `EventBeginPlay`: `GetActorOfClass(BP_PocPadreV7_SC)` → `PocHola` sobre esa referencia (tipo padre).
- Hija: override como EVENTO (`add_event "PocHola"` → nodo `EventPocHola`, receta gotchas "Herencia de Blueprints") → imprime "POC V7: PocHola de la HIJA…". Conserva `Parent:BeginPlay`.
- ✅ Probado 2026-11-23 03:04 (Simulate): el log dice solo `[BP_PocHijaV7_SC_C_0] POC V7: PocHola de la HIJA (override llamado por el tipo del padre)`; la del padre no aparece. Es el patrón de `BP_HallDirectorV7_SC` (V7-106): la Obra llama `HallIntro` sobre una referencia `BP_HallDirector_SC` y corre la de la hija.
- Trampa: en el padre, `(Class|BPPocPadreV7SC|PocHola :self x)` dio "does not exist" aun compilado; funcionó `(CallFunction|PocHola :self x)`.
