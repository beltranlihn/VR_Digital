;; TK-17a · BORRADORES de los cuerpos de BP_SoulHUD3DV7_SC (MEC, 2026-11-23 11:40). Se ajustan en el turno contra la lectura
;; viva de tk17_leer.py (out/tk17_BP_SoulHUD3D_SC.dsl.txt): nombres de getters/casts como los muestra el grafo del padre.
;; Patron de los getters y casts: el volcado de SyncEntrance (Demo2/dump_hud.txt).
;; Variables nuevas de la hija: V7ArtVisto (Actor, Z-Estado) · componentes nativos Hud2Membrana/Marco/Canto/Espalda/Lamina.

;; Hud2Tick: despues del Parent:Tick. (a) Si el actor hijo de Art cambio (se recrea a los >= 3 s), deja SIN MALLA las
;; StaticMesh de la pildora vieja (DECISIONES #14: un solo escritor, nadie mas escribe esas mallas). (b) Visibilidad de las
;; piezas nuevas con el reloj de la pildora (AppearT): >= 0,62 se ven (como Ring en SyncEntrance), < 0,30 no; entre medio no
;; cambia. Un solo escritor de esa visibilidad: este grafo.
(fn Hud2Tick ()
  (bind _art (Class|ChildActorComponent|GetChildActor (Variables|Default|GetArt)))
  (Utilities|IsValid _art
    (:"Is Valid"
      (if (not (== _art (Variables|Z-Estado|GetV7ArtVisto)))
        (for _c (Actor|GetComponentsByClass _art "/Script/Engine.StaticMeshComponent")
          (Components|StaticMesh|SetStaticMesh (Utilities|Casting|CastToStaticMeshComponent _c) "None"))
        (Variables|Z-Estado|SetV7ArtVisto _art))
      (bind _t (Class|BPCAppearLuzSC|GetAppearT (Class|BPHUDArtSC|GetAppear (Utilities|Casting|CastToBP_HUDArt_SC _art))))
      (if (>= _t 0.62)
        (CallFunction|Hud2Ver :On true)
        (elif (< _t 0.3)
          (CallFunction|Hud2Ver :On false))))))

;; Hud2Ver(On): las 5 piezas nuevas (sin propagar a hijos: el Ring y las amebas los maneja SyncEntrance del padre).
(fn Hud2Ver (On)
  (Rendering|SetVisibility (Variables|Default|GetHud2Membrana) On false)
  (Rendering|SetVisibility (Variables|Default|GetHud2Marco) On false)
  (Rendering|SetVisibility (Variables|Default|GetHud2Canto) On false)
  (Rendering|SetVisibility (Variables|Default|GetHud2Espalda) On false)
  (Rendering|SetVisibility (Variables|Default|GetHud2Lamina) On false))

;; V7HudApply: SE ESCRIBE EN EL TURNO con la formula leida de ApplyHudCurve (eje, signo, base z, giro del Ring), cambiando
;; 10,11 por 9,39, mas: Ring -> SM_Contenedor_Gotas_Est + M_HUD2Carga_SC (slot 0), CPD 0 = +9,39; RingSoul en la cuna
;; (0,34 cm sobre el centro, radio 2,46 x HudScale); Sister en la cuna izquierda (-9,39). Se llama despues de
;; Parent:ConstructionScript y despues de Parent:BeginPlay (el padre llama ApplyHudCurve en los dos), R-CS de REV.

;; ChargeFxV7 · FinalLook / NormalLook / TopSorts (overrides como evento, patron de INT p3.py): SE ESCRIBEN EN EL TURNO
;; copiando el grafo vivo del padre y cambiando SOLO los materiales (M_ContenedorTop_SC / M_ContenedorCargaTop_SC y las MI
;; de la ameba V7) y sumando los 4 Cuerpo* con el mismo material y sort (R17-c).
