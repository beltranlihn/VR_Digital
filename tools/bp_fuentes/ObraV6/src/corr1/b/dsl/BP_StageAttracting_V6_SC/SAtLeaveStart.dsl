;; SFX_V6_HangLeave (5 s) suena al empezar la salida; SAtLeaveVol lo baja a 0 en Attr_HangSeVa s: no alarga la salida.
(fn SAtLeaveStart ()
  (Variables|Z-Estado|SetLeaveAC (Audio|SpawnSound2D :Sound (Variables|A-Autor|GetSfxHangLeave) :VolumeMultiplier (Variables|A-Autor|GetSfxVol) :PitchMultiplier 1.0 :bAutoDestroy true)))
