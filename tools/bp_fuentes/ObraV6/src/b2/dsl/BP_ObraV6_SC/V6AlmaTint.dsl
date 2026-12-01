(fn V6AlmaTint ()
  (if (!= (Variables|Z-Estado|GetK) (Variables|Z-Estado|GetTintK))
    (Variables|Z-Estado|SetTintK (Variables|Z-Estado|GetK))
    (bind _m (select (and (>= (Variables|Z-Estado|GetK) 0) (<= (Variables|Z-Estado|GetK) 4)) (Variables|A-Autor|GetAlmaTint) 0.0))
    (bind _h (Utilities|Array|Get(acopy) (Variables|A-Autor|GetVeilHor) (Math|Integer|Clamp(Integer) (Variables|Z-Estado|GetK) 0 4)))
    (Utilities|IsValid (Variables|Z-Estado|GetAlma)
      (:"Is Valid"
        (Rendering|Material|SetColorParameterValueonMaterials (Class|BPAlmaSC|GetBody (Variables|Z-Estado|GetAlma)) "CoreColor" (Math|Color|Lerp(LinearColor) (Class|BPAlmaSC|GetCoreColor (Variables|Z-Estado|GetAlma)) _h _m))
        (Rendering|Material|SetColorParameterValueonMaterials (Class|BPAlmaSC|GetBody (Variables|Z-Estado|GetAlma)) "RimColor" (Math|Color|Lerp(LinearColor) (Class|BPAlmaSC|GetRimColor (Variables|Z-Estado|GetAlma)) _h _m))))))
