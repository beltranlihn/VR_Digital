(fn LightSet (I L Seen)
  (Utilities|Array|SetArrayElem (Variables|Z-Estado|GetLight) I L)
  (Utilities|Array|SetArrayElem (Variables|Z-Estado|GetLightSeen) I Seen)
  (Rendering|Material|SetScalarParameterValueOnMaterials (Utilities|Array|Get(acopy) (Variables|Z-Estado|GetStrings) I) "Light" L))
