;; CORRECCIONES-1 #2 · BP_ObraV6_SC · BORRADOR del analista (sin Unreal). Spec: docs/obra-v6/SPEC-CORRECCIONES-1.md §2.
;; 🔴 BP_ObraV6_SC lo esta tocando el agente de los items 1 y 6: esto se escribe DESPUES de que el termine y este verificado.
;; Funciones NUEVAS (write_graph_dsl en grafo vacio). Llamada: UNA cirugia en V6Run: despues del nodo (CallFunction|V6TitleTick),
;; tres nodos en cadena: (CallFunction|V6AmbPick) (CallFunction|V6AmbTick) (CallFunction|V6SfxTick).
;; La cama de fondo se PORTA de BP_Obra_SC (src/harvest/obra_ambto.dsl, obra_ambtick.dsl, obra_ambstart.dsl, obra_ambfade.dsl,
;; obra_ambpick.dsl): una sola cama a la vez, crossfade consigo misma (los Ambient_Clip_* no hacen loop), 3 s de entrada y salida.
;; El director lleva las camas que las celdas no traen (Hall 1 -> 2 -> 3, Loving 6, Attracting 8, final 9). En Entering,
;; Recognizing y Surrounding la cama es la mezcla de Beltran que ya suena en el BP_DemoAmb_SC de la celda: ahi el director calla (0).
;; Variables nuevas:
;;   A-Autor   AmbClips[9] (SoundBase; CDO = /Game/SoulCharger/Core/Audio/AmbientClips/Ambient_Clip_1..9, mismo orden que AmbClips
;;             de BP_Obra_SC) · AmbVol[9] (float; 0.8 todas, [7] = 0.6 para no tapar los bordones del hang) · AmbFadeIn 3 ·
;;             AmbFadeOut 3 · SfxVeilClose · SfxVeilOpen · SfxTitle · SfxComet · SfxArrive (SoundBase, CDO = ObraV6/Audio/SFX/SFX_V6_*)
;;   Z-Estado  AmbCur (AudioComponent) · AmbAge · AmbLen (float) · AmbNow (int, CDO -1) · AmbHallK (int) · SfxFaseP (int, CDO -1) ·
;;             bSfxTitle · bSfxTrav · bSfxArr (bool) · CometAC (AudioComponent)
;; Ya existen (no crear): Fase, PT, T, K, Hall, Soul, SfxVol, C-Partitura TituloFin / TransTituloRevelaA (VERIFICAR que V6LoadPartitura
;; las copie; si no, leerlas del DA con Class|BPPartituraV6SC|Get...), bTravOn / bTravDone (del agente de los items 1 y 6).
;; 🔴 FadeIn / FadeOut estan duplicados en el catalogo (tracker BP_DemoAmb_SC): crearlos con create_node + declaring_class
;; /Script/Engine.AudioComponent. 🔴 La duracion: Class|SoundBase|GetDuration (la lectura de la Obra la rotula GeometryCache).

;;@ V6AmbHall
;; La cama del Hall de entrada, como AmbPick de la Obra: 1 Intro mientras esta el titulo, 2 Start despues, 3 Hall desde que abre
;; la puerta Oeste (DoorW > 0,3; se queda en 3), y -1 (seguir con la que esta) cuando abre la Este (DoorE > 0,05).
(fn V6AmbHall ()
  (Variables|Z-Estado|SetAmbHallK (select (>= (Variables|Z-Estado|GetT) (Variables|C-Partitura|GetTituloFin)) 2 1))
  (Utilities|IsValid (Variables|Z-Estado|GetHall)
    (:"Is Valid"
      (if (or (> (Class|BPHallDirectorSC|GetDoorW (Variables|Z-Estado|GetHall)) 0.3) (== (Variables|Z-Estado|GetAmbNow) 3))
        (Variables|Z-Estado|SetAmbHallK 3))
      (if (> (Class|BPHallDirectorSC|GetDoorE (Variables|Z-Estado|GetHall)) 0.05)
        (Variables|Z-Estado|SetAmbHallK -1)))))

;;@ V6AmbPick
;; Que cama toca ahora. Fases 0-1: el Hall (V6AmbHall). Fases 2-9: la de la etapa K (2 Loving -> 6 Mind; 3 Attracting -> 8 Salida;
;; 0, 1 y 4 -> 0: suena el BP_DemoAmb_SC de la celda). Fase 10 (carga final): sigue lo que haya. Fases 11-17 (viaje, regreso,
;; resultados, constelacion, creditos): 9 Credits, como las fases 11-14 de la Obra. Fase 18: 0 (fundido final).
;; VERIFICAR: que K ya sea la etapa SIGUIENTE cuando entra la fase 2 (el velo cierra al color de la etapa siguiente); si K cambia
;; en la fase 3, la cama cambia ahi (0,5-3 s mas tarde): aceptable.
(fn V6AmbPick ()
  (CallFunction|V6AmbHall)
  (bind f (Variables|Z-Estado|GetFase))
  (bind k (Variables|Z-Estado|GetK))
  (bind stg (select (== k 2) 6 (select (== k 3) 8 0)))
  (bind late (select (>= f 18) 0 (select (>= f 11) 9 -1)))
  (bind want (select (<= f 1) (Variables|Z-Estado|GetAmbHallK) (select (<= f 9) stg late)))
  (if (and (>= want 0) (!= want (Variables|Z-Estado|GetAmbNow)))
    (Variables|Z-Estado|SetAmbNow want)
    (CallFunction|V6AmbTo :K (Variables|Z-Estado|GetAmbNow))))

;;@ V6AmbTo
;; = AmbTo de la Obra: funde la actual y arranca la K (1..9); K 0 = solo fundir.
(fn V6AmbTo (K)
  (CallFunction|V6AmbFade)
  (Development|PrintString (Utilities|String|Append "V6: ambiente " (Utilities|String|ToString(Integer) K)) :bPrintToScreen false)
  (if (and (>= K 1) (<= K (Utilities|Array|Length (Variables|A-Autor|GetAmbClips))))
    (Variables|Z-Estado|SetAmbCur (Audio|CreateSound2D (Utilities|Array|Get(acopy) (Variables|A-Autor|GetAmbClips) (- K 1)) (Utilities|Array|Get(acopy) (Variables|A-Autor|GetAmbVol) (- K 1))))
    (Variables|Z-Estado|SetAmbAge 0.0)
    (Variables|Z-Estado|SetAmbLen (Class|SoundBase|GetDuration (Utilities|Array|Get(acopy) (Variables|A-Autor|GetAmbClips) (- K 1))))
    (CallFunction|V6AmbStart)))

;;@ V6AmbTick
;; = AmbTick de la Obra: el bucle (crossfade consigo misma AmbFadeOut s antes de que el clip termine).
(fn V6AmbTick ()
  (Variables|Z-Estado|SetAmbAge (+ (Variables|Z-Estado|GetAmbAge) (Variables|Z-Estado|GetDtS)))
  (if (and (>= (Variables|Z-Estado|GetAmbNow) 1) (and (> (Variables|Z-Estado|GetAmbLen) (+ (Variables|A-Autor|GetAmbFadeOut) 2.0)) (>= (Variables|Z-Estado|GetAmbAge) (- (Variables|Z-Estado|GetAmbLen) (Variables|A-Autor|GetAmbFadeOut)))))
    (Development|PrintString "V6: ambiente en bucle (crossfade consigo mismo)" :bPrintToScreen false)
    (CallFunction|V6AmbTo :K (Variables|Z-Estado|GetAmbNow))))

;;@ V6AmbStart
(fn V6AmbStart ()
  (Utilities|IsValid (Variables|Z-Estado|GetAmbCur)
    (:"Is Valid"
      (Audio|Components|Audio|FadeIn (Variables|Z-Estado|GetAmbCur) (Variables|A-Autor|GetAmbFadeIn)))))

;;@ V6AmbFade
(fn V6AmbFade ()
  (Utilities|IsValid (Variables|Z-Estado|GetAmbCur)
    (:"Is Valid"
      (Audio|Components|Audio|FadeOut (Variables|Z-Estado|GetAmbCur) (Variables|A-Autor|GetAmbFadeOut) 0.0))))

;;@ V6SfxTick
;; Los 5 efectos sueltos del director, por flancos (no toca V6VeilTick, V6TitleTick ni el viaje):
;;   VeilClose al entrar a la fase 2 · Title cuando el titulo empieza a revelarse (fase 3, PT >= Trans_TituloRevelaA) ·
;;   VeilOpen al entrar a la fase 4 · Comet cuando arranca el viaje (bTravOn), PEGADO AL ALMA (3D, no a la cabeza) ·
;;   Arrive cuando el viaje termina (bTravDone), y el del cometa se funde en 1 s.
(fn V6SfxTick ()
  (bind f (Variables|Z-Estado|GetFase))
  (if (!= f (Variables|Z-Estado|GetSfxFaseP))
    (Variables|Z-Estado|SetSfxFaseP f)
    (if (== f 2)
      (Audio|PlaySound2D :Sound (Variables|A-Autor|GetSfxVeilClose) :VolumeMultiplier (Variables|A-Autor|GetSfxVol)))
    (if (== f 3)
      (Variables|Z-Estado|SetSfxTitle false))
    (if (== f 4)
      (Audio|PlaySound2D :Sound (Variables|A-Autor|GetSfxVeilOpen) :VolumeMultiplier (Variables|A-Autor|GetSfxVol))))
  (if (and (== f 3) (and (not (Variables|Z-Estado|GetSfxTitle)) (>= (Variables|Z-Estado|GetPT) (Variables|C-Partitura|GetTransTituloRevelaA))))
    (Variables|Z-Estado|SetSfxTitle true)
    (Audio|PlaySound2D :Sound (Variables|A-Autor|GetSfxTitle) :VolumeMultiplier (Variables|A-Autor|GetSfxVol)))
  (if (and (Variables|Z-Estado|GetTravOn) (not (Variables|Z-Estado|GetSfxTrav)))
    (Variables|Z-Estado|SetSfxTrav true)
    (CallFunction|V6SfxComet))
  (if (and (Variables|Z-Estado|GetTravDone) (not (Variables|Z-Estado|GetSfxArr)))
    (Variables|Z-Estado|SetSfxArr true)
    (Audio|PlaySound2D :Sound (Variables|A-Autor|GetSfxArrive) :VolumeMultiplier (Variables|A-Autor|GetSfxVol))
    (CallFunction|V6SfxCometOut)))

;;@ V6SfxComet
;; VERIFICAR el id de SpawnSoundAttached y sus pines (Sound, AttachToComponent, ...); el del latido lo usa BP_HeartManager_SC
;; (BeatFeedback). Si el clip no trae atenuacion, queda 2D bajo: pasar una SoundAttenuation o bajar el volumen a 0,4.
(fn V6SfxComet ()
  (Utilities|IsValid (Variables|Z-Estado|GetSoul)
    (:"Is Valid"
      (Variables|Z-Estado|SetCometAC (Audio|SpawnSoundAttached :Sound (Variables|A-Autor|GetSfxComet) :AttachToComponent (Transformation|GetRootComponent (Variables|Z-Estado|GetSoul)) :VolumeMultiplier (Variables|A-Autor|GetSfxVol))))))

;;@ V6SfxCometOut
(fn V6SfxCometOut ()
  (Utilities|IsValid (Variables|Z-Estado|GetCometAC)
    (:"Is Valid"
      (Audio|Components|Audio|FadeOut (Variables|Z-Estado|GetCometAC) 1.0 0.0))))
