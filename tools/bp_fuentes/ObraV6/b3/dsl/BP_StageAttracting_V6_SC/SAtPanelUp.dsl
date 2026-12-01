;; el panel con la maqueta 6 (golpear el hang). VERIFICAR: API del panel (T13) y PanelDemo
(fn SAtPanelUp ()
  (Variables|Z-Estado|SetPanel (Game|SpawnActorfromClass "/Game/SoulCharger/ObraV6/Blueprints/BP_InstrPanel_V6_SC.BP_InstrPanel_V6_SC_C" (Math|Transform|MakeTransform :Location (Camera|GetCameraLocation (Game|GetPlayerCameraManager 0))) "AlwaysSpawn"))
  (Utilities|IsValid (Variables|Z-Estado|GetPanel)
    (:"Is Valid"
      (Class|BPInstrPanelV6SC|PanelOpen :self (Variables|Z-Estado|GetPanel) :TitleKey (Variables|A-Autor|GetTitleS) :Steps (Variables|A-Autor|GetSteps))
      (Class|BPInstrPanelV6SC|PanelLine :self (Variables|Z-Estado|GetPanel) :LineKey (Variables|A-Autor|GetLineS))
      (Class|BPInstrPanelV6SC|PanelDemo :self (Variables|Z-Estado|GetPanel) :Demo (Variables|A-Autor|GetDemoId)))))
