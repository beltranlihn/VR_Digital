(fn V6Mark ()
  ;; la marca que leen tools/unreal/smoke_obra_v6.py y tools/obra_v6/medir_v6.sh: "V6 FASE <n> K=<K>" (no cambiar el formato)
  (Development|PrintString (Utilities|String|Append (Utilities|String|Append (Utilities|String|Append "V6 FASE " (Utilities|String|ToString(Integer) (Variables|Z-Estado|GetFase))) " K=") (Utilities|String|ToString(Integer) (Variables|Z-Estado|GetK))) :bPrintToScreen false))
