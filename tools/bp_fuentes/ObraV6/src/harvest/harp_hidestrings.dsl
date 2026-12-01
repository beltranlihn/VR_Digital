(fn HideStrings ()
  (for _index (range (Utilities|Array|Length (Variables|Z-Estado|GetStrings)))
    (Rendering|SetVisibility (Utilities|Array|Get(acopy) (Variables|Z-Estado|GetStrings) _index))))
