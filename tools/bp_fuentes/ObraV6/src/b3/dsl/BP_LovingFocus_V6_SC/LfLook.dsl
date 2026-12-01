;; Pinta la ameba con luz L (0 apagada, 1 cargada, > 1 latido) sobre sus colores originales (LfMix) y la empuja (PushLook);
;; la envoltura y el polvo van directo al material.
(fn LfLook (L)
  (bind c (Variables|C-Mundo|GetMain))
  (Class|BPLovingCellSC|SetAmoebaColor1 :self c :AmoebaColor1 (CallFunction|LfMix :C (Utilities|Array|Get(acopy) (Variables|Z-Estado|GetOrigCol) 0) :L L))
  (Class|BPLovingCellSC|SetAmoebaColor2 :self c :AmoebaColor2 (CallFunction|LfMix :C (Utilities|Array|Get(acopy) (Variables|Z-Estado|GetOrigCol) 1) :L L))
  (Class|BPLovingCellSC|SetMembraneColor :self c :MembraneColor (CallFunction|LfMix :C (Utilities|Array|Get(acopy) (Variables|Z-Estado|GetOrigCol) 2) :L L))
  (Class|BPLovingCellSC|SetMembraneRim :self c :MembraneRim (CallFunction|LfMix :C (Utilities|Array|Get(acopy) (Variables|Z-Estado|GetOrigCol) 3) :L L))
  (Class|BPLovingCellSC|SetOuterColor :self c :OuterColor (CallFunction|LfMix :C (Utilities|Array|Get(acopy) (Variables|Z-Estado|GetOrigCol) 4) :L L))
  (Class|BPLovingCellSC|SetDustColor :self c :DustColor (CallFunction|LfMix :C (Utilities|Array|Get(acopy) (Variables|Z-Estado|GetOrigCol) 5) :L L))
  (Class|BPLovingCellSC|PushLook :self c)
  (Rendering|Material|SetColorParameterValueonMaterials (Class|BPLovingCellSC|GetOuterShell c) "OuterCol" (Math|Color|NewOpacity(LinearColor) (Class|BPLovingCellSC|GetOuterColor c) (Class|BPLovingCellSC|GetOuterOpacity c)))
  (Rendering|Material|SetColorParameterValueonMaterials (Class|BPLovingCellSC|GetDust c) "DustCol" (Class|BPLovingCellSC|GetDustColor c)))
