# BP_SoulHUD3DV7_SC — HUD2 (V7)

- **Ruta:** `/Game/SoulCharger/ObraV7/Blueprints/BP_SoulHUD3DV7_SC` · **hija de** `BP_SoulHUD3D_SC` (DECISIONES #9) · TK-17a (MEC, 2026-11-23).
- **Estado:** 🟢 compila (0 errores) · R-CS efectivo verificado (suelto) · ⬜ sin colocar (TK-17b) · ⬜ PIE (forma, nacimiento, cargas).

## Qué agrega (sin tocar la lógica del padre)
- Componentes nativos `Hud2Membrana`, `Hud2Marco`, `Hud2Canto`, `Hud2Espalda` (`SM_HUD2_*_Est` + `M_HUD2_SC`) y `Hud2Lamina` (`M_HUD2Lamina_SC`), colgados de `Art` por `V7HudApply` (mismo marco que las cunas: X a lo ancho, Y vertical, Z hacia el usuario). Los dobla el shader (`HUDBendVS`, `MPC_HUD_SC.CurveR`, CPD 0 = 0).
- **`V7HudApply`** (después de `Parent: ConstructionScript` y de `Parent: BeginPlay`): la fórmula de `ApplyHudCurve` con **9,39** en vez de 10,11. `Ring` = `SM_Contenedor_Gotas_Est` + `M_HUD2Carga_SC`, escala 1, en la cuna curvada con pitch θ. `RingSoul` en el mismo lugar que `Ring`. `Sister` en −x con +0,14 (la misma diferencia que hoy).
- **`Hud2Tick`** (después de `Parent: Tick`): si `Art` tiene actor → `Hud2Pildora` (cuando cambia el actor hijo de `Art`, deja sin malla Rim/Bezel/Nest/Seat/Glass/Trace; lo recuerda en `V7ArtVisto`; DECISIONES #14) y `Hud2Ver` (`AppearT` ≥ 0,62 → `Hud2Vis(true)`, < 0,3 → `Hud2Vis(false)`; único escritor de la visibilidad de las 5 piezas).

## Por qué así (DECISIONES #21)
- `EndCharge` del ChargeFx repone `RingSoul` en la posición de reposo del `Ring`, así que los dos comparten lugar, como hoy. Las gotas no pueden ir planas con CPD 9,39.
- No hay overrides de evento de `ApplyHudCurve`/`ApplyHudMats`: lo de la hija corre siempre después de lo del padre, en el CS y en BeginPlay, que son los únicos dos lugares donde el padre los llama.

## Pendiente
- PIE (17b): píldora vieja sin malla a ≥ 3 s y tras la recreación; ventana alrededor del EEG; amebas en las cunas (la del HUD queda ~1,5 mm más honda: visor); `Charge_<K>` en las gotas.
- V7-206: `RingSoul`/`Sister` con material V7 (hijas de la ameba todavía no creadas).
- `OverrideMaterials[1]` del `Ring` queda con el material viejo (la malla nueva no tiene ese slot).
