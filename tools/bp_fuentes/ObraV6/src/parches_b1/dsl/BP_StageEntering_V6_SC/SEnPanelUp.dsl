(fn SEnPanelUp ()
  ;; el panel se SPAWNEA al abrir (PLAN §1.6: evita los componentes vacios de una instancia colocada) y se orienta solo con el
  ;; yaw de v6_start. VERIFICAR: API de BP_InstrPanel_V6_SC (T13, todavia sin construir): PanelOpen(TitleKey, Steps) y
  ;; PanelLine(LineKey), claves STRING (parche_b1). Las claves llegan CABLEADAS desde variables
  ;; de instancia (un literal a una funcion de BP se pierde, dsl.md §4).
  (Variables|Z-Estado|SetPanel (Game|SpawnActorfromClass "/Game/SoulCharger/ObraV6/Blueprints/BP_InstrPanel_V6_SC.BP_InstrPanel_V6_SC_C" (Math|Transform|MakeTransform :Location (Camera|GetCameraLocation (Game|GetPlayerCameraManager 0))) "AlwaysSpawn"))
  (Utilities|IsValid (Variables|Z-Estado|GetPanel)
    (:"Is Valid"
      (Class|BPInstrPanelV6SC|PanelOpen :self (Variables|Z-Estado|GetPanel) :TitleKey (Variables|A-Autor|GetTitleS) :Steps (Variables|A-Autor|GetSteps))
      (Class|BPInstrPanelV6SC|PanelLine :self (Variables|Z-Estado|GetPanel) :LineKey (Variables|A-Autor|GetLineS)))))
