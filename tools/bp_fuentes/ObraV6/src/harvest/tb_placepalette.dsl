(fn PlacePalette ()
  (bind _palette (Variables|Default|GetPalette))
  (Utilities|IsValid _palette
    (:"Is Valid"
      (Transformation|SetRelativeLocationAndRotation (Class|Character|GetMesh _palette) (Variables|07PALETA|GetPaletteOffset) (Variables|07PALETA|GetPaletteRot))
      (Variables|07PALETA|SetSelectLift (Math|Float|MapRangeUnclamped (Variables|07PALETA|GetSelectLift) 0.0 1.0 0.0 -1.0) _palette)
      (Variables|07PALETA|SetNoDrawRadius (Variables|07PALETA|GetNoDrawRadius) _palette)
      (CallFunction|PlaceArt))))
