;; CORRECCIONES-1 #2 · BP_ObraV6_SC · fuente final (agente B). Spec §2. Sale de corr1/audio/audio_director.dsl.
;; 🔴 Este BP lo toca el agente de los items 1 y 6: esto va DESPUES de que el termine (jobs 28*).
;; Cama de fondo PORTADA de BP_Obra_SC (src/harvest/obra_amb*.dsl): una sola cama a la vez, crossfade consigo misma (los
;; Ambient_Clip_* no hacen bucle), AmbFadeIn / AmbFadeOut s. Cambio respecto del borrador: sin FadeIn / FadeOut (duplicados en el
;; catalogo: gotchas 40, 102, 233, 647): cada cama nace con SpawnSound2D a volumen casi 0 y el director lleva el volumen de la
;; actual y de la saliente cada cuadro con Class|AudioComponent|SetVolumeMultiplier (la forma que corrigio el agente de Unreal en B3).
;; Las celdas con la mezcla de Beltran (BP_DemoAmb_SC, tag v6_amb: Entering, Recognizing, Surrounding) siguen como estan; ahi el
;; director calla (cama 0).
;; Comet: SpawnSoundAttached no esta en ninguna fuente que compilo -> SpawnSoundatLocation en el alma y el componente sigue al alma
;; cada cuadro (V6SfxFollow). Nunca a la cabeza.
;; Cirugia (jobs/28e): en V6Run, despues de CallFunction|V6TitleTick: V6AmbPick -> V6AmbTick -> V6SfxTick.

;;@ V6AmbHall
;; La cama del Hall de entrada, como AmbPick de la Obra: 1 Intro mientras esta el titulo, 2 Start despues, 3 Hall desde que abre la
;; puerta Oeste (DoorW > 0,3; se queda en 3) y -1 (seguir con la que esta) cuando abre la Este (DoorE > 0,05).
(fn V6AmbHall ()
  (S AmbHallK (select (>= (G T) (G TituloFin)) 2 1))
  (Utilities|IsValid (G Hall)
    (:"Is Valid"
      (if (or (> (Class|BPHallDirectorSC|GetDoorW (G Hall)) 0.3) (== (G AmbNow) 3))
        (S AmbHallK 3))
      (if (> (Class|BPHallDirectorSC|GetDoorE (G Hall)) 0.05)
        (S AmbHallK -1)))))

;;@ V6AmbPick
;; Fases 0-1: el Hall (V6AmbHall). 2-9: la de la etapa K (2 Loving -> 6 Mind; 3 Attracting -> 8 Salida; 0, 1 y 4 -> 0: suena el
;; BP_DemoAmb_SC de la celda). 10 (carga final): sigue la que haya. 11-17: 9 Credits. 18: 0 (fundido final).
(fn V6AmbPick ()
  (CallFunction|V6AmbHall)
  (bind f (G Fase))
  (bind k (G K))
  (bind stg (select (== k 2) 6 (select (== k 3) 8 0)))
  (bind late (select (>= f 18) 0 (select (>= f 11) 9 -1)))
  (bind want (select (<= f 1) (G AmbHallK) (select (<= f 9) stg late)))
  (if (and (>= want 0) (!= want (G AmbNow)))
    (S AmbNow want)
    (CallFunction|V6AmbTo :K (G AmbNow))))

;;@ V6AmbTo
;; = AmbTo de la Obra: la actual pasa a saliente (se funde en AmbFadeOut) y arranca la K (1..9); K 0 = solo fundir.
(fn V6AmbTo (K)
  (CallFunction|V6AmbHandOver)
  (Development|PrintString (Utilities|String|Append "V6: ambiente " (Utilities|String|ToString(Integer) K)) :bPrintToScreen false)
  (if (and (>= K 1) (<= K (Utilities|Array|Length (G AmbClips))))
    (CallFunction|V6AmbStart :K K)))

;;@ V6AmbHandOver
(fn V6AmbHandOver ()
  (CallFunction|V6AmbKillOld)
  (S AmbOldVol (* (G AmbCurVol) (Math|Float|Clamp(Float) (/ (G AmbAge) (Math|Float|Max(Float) (G AmbFadeIn) 0.1)))))
  (S AmbOldAge 0.0)
  (S AmbOld (G AmbCur))
  (S AmbCurOn false))

;;@ V6AmbKillOld
;; la saliente anterior (si todavia sonaba) a 0: el clip termina solo y se destruye (bAutoDestroy)
(fn V6AmbKillOld ()
  (Utilities|IsValid (G AmbOld)
    (:"Is Valid"
      (Class|AudioComponent|SetVolumeMultiplier :self (G AmbOld) :VolumeMultiplier 0.0))))

;;@ V6AmbStart
(fn V6AmbStart (K)
  (S AmbCurVol (Utilities|Array|Get(acopy) (G AmbVol) (- K 1)))
  (S AmbAge 0.0)
  (S AmbLen (Class|SoundBase|GetDuration (Utilities|Array|Get(acopy) (G AmbClips) (- K 1))))
  (S AmbCurOn true)
  (S AmbCur (Audio|SpawnSound2D :Sound (Utilities|Array|Get(acopy) (G AmbClips) (- K 1)) :VolumeMultiplier 0.001 :PitchMultiplier 1.0 :bAutoDestroy true)))

;;@ V6AmbTick
;; = AmbTick de la Obra: los volumenes de las dos camas y el bucle (crossfade consigo misma AmbFadeOut s antes de que el clip
;; termine). Reloj REAL (el audio no se acelera con Speed).
(fn V6AmbTick ()
  (bind d (Math|Float|Min(Float) (Utilities|Time|GetWorldDeltaSeconds) 0.05))
  (S AmbAge (+ (G AmbAge) d))
  (S AmbOldAge (+ (G AmbOldAge) d))
  (CallFunction|V6AmbVolCur)
  (CallFunction|V6AmbVolOld)
  (if (and (G AmbCurOn) (and (>= (G AmbNow) 1) (and (> (G AmbLen) (+ (G AmbFadeOut) 2.0)) (>= (G AmbAge) (- (G AmbLen) (G AmbFadeOut))))))
    (Development|PrintString "V6: ambiente en bucle (crossfade consigo mismo)" :bPrintToScreen false)
    (CallFunction|V6AmbTo :K (G AmbNow))))

;;@ V6AmbVolCur
(fn V6AmbVolCur ()
  (bind v (* (G AmbCurVol) (Math|Float|Clamp(Float) (/ (G AmbAge) (Math|Float|Max(Float) (G AmbFadeIn) 0.1)) 0.001 1.0)))
  (if (G AmbCurOn)
    (CallFunction|V6AcVol :AC (G AmbCur) :V v)))

;;@ V6AmbVolOld
(fn V6AmbVolOld ()
  (bind v (* (G AmbOldVol) (- 1.0 (Math|Float|Clamp(Float) (/ (G AmbOldAge) (Math|Float|Max(Float) (G AmbFadeOut) 0.1))))))
  (if (<= (G AmbOldAge) (+ (G AmbFadeOut) 0.5))
    (CallFunction|V6AcVol :AC (G AmbOld) :V v)))

;;@ V6AcVol
;; el unico escritor de volumen de un AudioComponent del director (IsValid incluido)
(fn V6AcVol (AC V)
  (Utilities|IsValid AC
    (:"Is Valid"
      (Class|AudioComponent|SetVolumeMultiplier :self AC :VolumeMultiplier V))))

;;@ V6SfxTick
;; Los efectos sueltos del director, por flancos (no toca V6VeilTick, V6TitleTick ni el viaje):
;;   VeilClose al entrar a la fase 2 · Title cuando el titulo empieza a revelarse (fase 3, PT >= Trans_TituloRevelaA) ·
;;   VeilOpen al entrar a la fase 4 · Comet cuando arranca el viaje (bTravOn), EN EL ALMA · Arrive al terminar (bTravDone).
(fn V6SfxTick ()
  (bind f (G Fase))
  (if (!= f (G SfxFaseP))
    (S SfxFaseP f)
    (CallFunction|V6SfxEdge))
  (if (and (== f 3) (and (not (G SfxTitle)) (>= (G PT) (G TransTituloRevelaA))))
    (S SfxTitle true)
    (Audio|PlaySound2D :Sound (G SfxTitleS) :VolumeMultiplier (G SfxVol)))
  (if (and (G TravOn) (not (G SfxTrav)))
    (S SfxTrav true)
    (S CometAge 0.0)
    (CallFunction|V6SfxComet))
  (if (and (G TravDone) (not (G SfxArr)))
    (S SfxArr true)
    (S CometAge 0.0)
    (Audio|PlaySound2D :Sound (G SfxArrive) :VolumeMultiplier (G SfxVol)))
  (CallFunction|V6SfxFollow))

;;@ V6SfxEdge
(fn V6SfxEdge ()
  (if (== (G Fase) 2)
    (Audio|PlaySound2D :Sound (G SfxVeilClose) :VolumeMultiplier (G SfxVol)))
  (if (== (G Fase) 3)
    (S SfxTitle false))
  (if (== (G Fase) 4)
    (Audio|PlaySound2D :Sound (G SfxVeilOpen) :VolumeMultiplier (G SfxVol))))

;;@ V6SfxComet
(fn V6SfxComet ()
  (Utilities|IsValid (G Soul)
    (:"Is Valid"
      (S CometAC (Audio|SpawnSoundatLocation :Sound (G SfxComet) :Location (Transformation|GetActorLocation (G Soul)) :VolumeMultiplier (G SfxCometVol))))))

;;@ V6SfxFollow
;; el sonido del cometa va con el alma mientras viaja; al llegar se funde en SfxCometOut s
(fn V6SfxFollow ()
  (S CometAge (+ (G CometAge) (Math|Float|Min(Float) (Utilities|Time|GetWorldDeltaSeconds) 0.05)))
  (if (and (G SfxTrav) (or (not (G SfxArr)) (<= (G CometAge) (+ (G SfxCometOut) 0.5))))
    (CallFunction|V6SfxCometAt)
    (CallFunction|V6AcVol :AC (G CometAC) :V (* (G SfxCometVol) (select (G SfxArr) (- 1.0 (Math|Float|Clamp(Float) (/ (G CometAge) (Math|Float|Max(Float) (G SfxCometOut) 0.1)))) 1.0)))))

;;@ V6SfxCometAt
(fn V6SfxCometAt ()
  (Utilities|IsValid (G Soul)
    (:"Is Valid"
      (CallFunction|V6SfxCometAt2))))

;;@ V6SfxCometAt2
(fn V6SfxCometAt2 ()
  (Utilities|IsValid (G CometAC)
    (:"Is Valid"
      (Transformation|SetWorldLocation (G CometAC) (Transformation|GetActorLocation (G Soul))))))
