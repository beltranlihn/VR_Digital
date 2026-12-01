(fn V6BtnShow ()
  ;; SHARE (share_yes) a la izquierda y KEEP (share_no) a la derecha: BtnDist frente al usuario, BtnDown bajo los ojos,
  ;; +-BtnSide, inclinados BtnTilt (como FinShow de la demo). KEEP lleva su placa (KeepMI, slot 1 de la Plate).
  ;; VERIFICAR: que share_yes / share_no sigan en L_SoulCharger_V6 (los de la Obra) y que exista MI_V6Btn_Keep_SC
  ;; (textura KEEP con tools/bp_fuentes/Demo/gen_text.py).
  (bind _ys (Actor|GetAllActorsOfClasswithTag "/Game/SoulCharger/Shared/Results/Blueprints/BP_ShareButton_SC.BP_ShareButton_SC_C" (Variables|A-Autor|GetShareYesTag)))
  (bind _ns (Actor|GetAllActorsOfClasswithTag "/Game/SoulCharger/Shared/Results/Blueprints/BP_ShareButton_SC.BP_ShareButton_SC_C" (Variables|A-Autor|GetShareNoTag)))
  (if (> (Utilities|Array|Length _ys) 0)
    (Variables|Z-Estado|SetBtnYes (Utilities|Array|Get(acopy) _ys 0)))
  (if (> (Utilities|Array|Length _ns) 0)
    (Variables|Z-Estado|SetBtnNo (Utilities|Array|Get(acopy) _ns 0)))
  (CallFunction|V6BtnYes)
  (CallFunction|V6BtnNo)
  (CallFunction|V6BtnArm))
