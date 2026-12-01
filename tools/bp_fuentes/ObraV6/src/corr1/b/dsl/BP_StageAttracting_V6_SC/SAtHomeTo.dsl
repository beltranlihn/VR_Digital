(fn SAtHomeTo (To K)
  (bind ho (Math|Vector|Lerp(Vector) (Variables|Z-Estado|GetHomeFrom) To K))
  (for comp (Class|BPAttractWorldSC|GetAirComps (Variables|Z-Estado|GetAW))
    (Rendering|Material|SetColorParameterValueonMaterials comp "HangOff" (Math|Color|MakeColor (.x ho) (.y ho) (.z ho) 0.0))))
