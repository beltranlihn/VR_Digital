(fn V6RenderPct ()
  ;; resolucion del visor por tramo (RenderPctStep de la demo), siempre con el velo pleno. Indice: 0 Hall, 1-5 etapas, 6 final.
  (bind _pct (Utilities|Array|Get(acopy) (Variables|A-Autor|GetRenderPct) (Variables|Z-Estado|GetPctIdx)))
  (if (> _pct 0.0)
    (Development|ExecuteConsoleCommand (Utilities|String|Append "xr.SecondaryScreenPercentage.HMDRenderTarget " (Utilities|String|ToString(Float) _pct)))
    (Development|PrintString (Utilities|String|Append "V6: resolucion del visor al " (Utilities|String|ToString(Float) _pct)) :bPrintToScreen false)))
