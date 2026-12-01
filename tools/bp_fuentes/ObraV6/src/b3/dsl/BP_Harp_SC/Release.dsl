;; (T24b) Release(): deshace lo que hacen CtrlTick / MountQCtrl / ConcealHands / EnsureInput (cosecha src/harvest/harp_*.dsl):
;; deja de tickear (CtrlTick no vuelve a montar), quita IMC_Weapon R/L, muestra las manos y destruye los dos BP_QuestCtrl_SC.
;; FUNCION NUEVA: no toca ninguna de las existentes. Nadie mas la llama: el Hang de la Obra y de Test_Attract_* sigue igual.
;; VERIFICAR: la categoria de bHandsHidden (la lectura la muestra sin categoria: (|SetbHandsHidden ...)); confirmar con
;; find_node_types "SetHandsHidden". VERIFICAR NODO: Input|RemoveMappingContext (AddMappingContext si aparece en EnsureInput).
(fn Release ()
  (Actor|Tick|SetActorTickEnabled :self self :bEnabled false)
  (bind pc (Game|GetPlayerController 0))
  (bind sub (PlayerController|LocalPlayerSubsystems|GetEnhancedInputLocalPlayerSubsystem pc))
  (Input|RemoveMappingContext sub (Variables|3-Toque|GetIMCRight))
  (Input|RemoveMappingContext sub (Variables|3-Toque|GetIMCLeft))
  (Variables|Z-Estado|SetHandsHidden false)
  (for c (Components|GetChildrenComponents (Variables|Z-Estado|GetHandR) true)
    (Rendering|SetVisibility (Utilities|Casting|CastToSkeletalMeshComponent c) true true)
    (Development|SetHiddeninGame (Utilities|Casting|CastToSkeletalMeshComponent c) false true))
  (for c2 (Components|GetChildrenComponents (Variables|Z-Estado|GetHandL) true)
    (Rendering|SetVisibility (Utilities|Casting|CastToSkeletalMeshComponent c2) true true)
    (Development|SetHiddeninGame (Utilities|Casting|CastToSkeletalMeshComponent c2) false true))
  (Development|PrintString "HARP: Release (mandos fuera, manos de vuelta, input quitado)" :bPrintToScreen false)
  (Utilities|IsValid (Variables|Z-Estado|GetQCtrlR)
    (:"Is Valid"
      (Actor|DestroyActor (Variables|Z-Estado|GetQCtrlR))
      (Utilities|IsValid (Variables|Z-Estado|GetQCtrlL)
        (:"Is Valid"
          (Actor|DestroyActor (Variables|Z-Estado|GetQCtrlL)))))
    (:"Is Not Valid"
      (Utilities|IsValid (Variables|Z-Estado|GetQCtrlL)
        (:"Is Valid"
          (Actor|DestroyActor (Variables|Z-Estado|GetQCtrlL)))))))
