(fn SHaPanel2 ()
  ;; GUION §4 H8: CHOOSE YOUR SOUL, maqueta 2 (apuntar y gatillar, con sus etiquetas Point / Pull the trigger)
  (Variables|Z-Estado|SetPanel (Game|SpawnActorfromClass "/Game/SoulCharger/ObraV6/Blueprints/BP_InstrPanel_V6_SC.BP_InstrPanel_V6_SC_C" (Math|Transform|MakeTransform :Location (Camera|GetCameraLocation (Game|GetPlayerCameraManager 0))) "AlwaysSpawn"))
  (Utilities|IsValid (Variables|Z-Estado|GetPanel)
    (:"Is Valid"
      (Class|BPInstrPanelV6SC|PanelOpen :self (Variables|Z-Estado|GetPanel) :TitleKey (Variables|A-Autor|GetTitleSoul) :Steps 1)
      (Class|BPInstrPanelV6SC|PanelLine :self (Variables|Z-Estado|GetPanel) :LineKey (Variables|A-Autor|GetLineSoul))
      (Class|BPInstrPanelV6SC|PanelDemo :self (Variables|Z-Estado|GetPanel) :Demo (Variables|A-Autor|GetDemo2)))))
