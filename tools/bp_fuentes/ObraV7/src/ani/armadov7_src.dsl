;; BPC_ArmadoV7_SC (ANI, V7-011 / V7-104) - el armado y desarmado comun a todos los modelos nuevos de la V7.
;; Componente (ActorComponent). Macros como en almalab_src.dsl: (G x) lee · (S x v) escribe. Variables en categoria Default
;; (gotcha de BPC_AppearLuz_SC: con categoria, el write del DSL falla con "does not exist").
;;
;; CONTRATO (lo que ve el dueno)
;;   Armar() · Desarmar() · bArmado (el estado pedido) · Fase (0 desarmado · 1 armando · 2 armado · 3 desarmando)
;;   ArmadoT (s, en la linea de tiempo del armado: 0 -> largo del armado; quieto armado = ese largo; desarmado = 0)
;;   OnArmado / OnDesarmado (al terminar cada uno)
;; TAGS en los componentes del dueno:
;;   ArmadoSK   el SkeletalMesh con las AnimSequence. Solo se ve MIENTRAS se arma o se desarma (o siempre, si no hay ArmadoUso).
;;   ArmadoUso  las mallas estaticas armadas (las de P0, las que maneja la mecanica). Se ven solo con el objeto armado y quieto.
;;   ArmadoOnda mallas con el parametro OndaOpacidad (las ondas del sensor): suben despues del armado, bajan al desarmar.
;;   ArmadoDomo (B2, solo la paleta, 11-23) la malla estatica del comienzo, que deforma su material con ArmadoT. Se ve de 0 a
;;              DomoHasta (s de la toma de armado) y el SK queda oculto; despues, el SK como siempre. El componente la cuelga
;;              del hueso DomoSocket del SK (la escala de la raiz la pone la toma) y le escribe ArmadoT. DomoHasta = 0: sin domo.
;;              bDomoEnDesarme: tambien al final del desarmado (solo si la toma de desarmado es la de armado al reves).
;;              bSKConDomo (planB v2, 11-23): el SK NO se oculta con el domo (las teclas salen del SK; el plato del SK lo
;;              colapsa su material mientras ArmadoT < 1,1). false = el SK se oculta mientras se ve el domo (B2 v1).
;; UN ESCRITOR: este componente es el unico que escribe ArmadoT (en el SK y en el domo), OndaOpacidad (en las ondas), la animacion del SK y
;; el bHiddenInGame de los componentes con esos tags. El dueno, si quiere ocultar algo, usa SetVisibility (otra bandera: las dos
;; se combinan, no se pisan) o el bHiddenInGame del ACTOR.
;; RELOJ PROPIO: la pose se pone con SetPosition (animacion detenida) y ArmadoT sale del mismo numero en el mismo cuadro: la
;; luz nunca se adelanta al relieve. El SK tickea despues de este componente (AddTickPrerequisiteComponent) y en PrePhysics.
;; Ningun tiempo de la obra vive en el grafo: ArmarDur / DesarmarDur y los de las ondas son perillas de la instancia; quien
;; quiera tomarlos de la Partitura llama SetDuraciones.

;;@ EventGraph
(event EventBeginPlay
  (CallFunction|ArmBoot))
(event EventTick (DeltaSeconds)
  (CallFunction|ArmTick :Dt (Math|Float|Min(Float) DeltaSeconds 0.0333)))

;;@ ArmBoot
(fn ArmBoot ()
  (bind o (Components|GetOwner))
  (Utilities|Array|Clear (G Usos))
  (Utilities|Array|Clear (G Ondas))
  (for c (Actor|GetComponentsbyTag o "/Script/Engine.MeshComponent" "ArmadoUso")
    (Utilities|Array|Add (G Usos) (Utilities|Casting|CastToMeshComponent c)))
  (for c (Actor|GetComponentsbyTag o "/Script/Engine.MeshComponent" "ArmadoOnda")
    (Utilities|Array|Add (G Ondas) (Utilities|Casting|CastToMeshComponent c)))
  (Utilities|Array|Clear (G Domos))
  (for c (Actor|GetComponentsbyTag o "/Script/Engine.MeshComponent" "ArmadoDomo")
    (Utilities|Array|Add (G Domos) (Utilities|Casting|CastToMeshComponent c)))
  (for c (Actor|GetComponentsbyTag o "/Script/Engine.SkeletalMeshComponent" "ArmadoSK")
    (S SK (Utilities|Casting|CastToSkeletalMeshComponent c)))
  (S Armado (G StartArmado))
  (S Fase (select (G StartArmado) 2 0))
  (S U 1000.0)
  (S Ini (G SeguirAparicion))
  (S Esp (G DemoPausa))
  (CallFunction|ArmLen)
  (CallFunction|ArmLuz)
  (CallFunction|ArmSK))

;;@ ArmLen
;; Largo de cada toma (segundos de la animacion). Sin toma, el largo es la duracion pedida.
(fn ArmLen ()
  (S LenA (G ArmarDur))
  (S LenD (G DesarmarDur))
  (Utilities|IsValid (G AnimArmar)
    (:"Is Valid" (S LenA (Math|Float|Max(Float) (Animation|GetPlayLength (G AnimArmar)) 0.01)))
    (:"Is Not Valid"))
  )

;;@ ArmLenD
(fn ArmLenD ()
  (Utilities|IsValid (G AnimDesarmar)
    (:"Is Valid" (S LenD (Math|Float|Max(Float) (Animation|GetPlayLength (G AnimDesarmar)) 0.01)))
    (:"Is Not Valid")))

;;@ ArmLuz
;; Modo puente: si el dueno ya tiene BPC_AppearLuz_SC (sensor, paleta, HUD), el componente sigue su estado y no hace falta
;; tocar ninguna llamada del dueno. El AppearLuz no anima nada nuevo: las mallas nuevas no llevan sus tags.
(fn ArmLuz ()
  (if (G SeguirAparicion)
    (S Luz (Utilities|Casting|CastToBPC_AppearLuz_SC (Actor|GetComponentbyClass (Components|GetOwner) "/SC_Base/Blueprints/BPC_AppearLuz_SC.BPC_AppearLuz_SC_C")))))

;;@ ArmSK
(fn ArmSK ()
  (CallFunction|ArmLenD)
  (Utilities|IsValid (G SK)
    (:"Is Valid"
      (Components|Animation|SetAnimationMode (G SK) "AnimationSingleNode")
      (Class|SkinnedMeshComponent|SetVisibilityBasedAnimTickOption :self (G SK) :VisibilityBasedAnimTickOption "AlwaysTickPoseAndRefreshBones")
      (Components|Tick|SetTickGroup "TG_PrePhysics")
      (Components|Tick|AddTickPrerequisiteComponent (G SK) self)
;; REV TK-41 (1): sin el hueso DomoSocket el domo quedaria en el origen sin aviso -> no hay domo (DomoHasta 0) y se avisa.
      (if (Transformation|DoesSocketExist (G SK) (G DomoSocket))
        (for c (G Domos)
          (Transformation|AttachComponentToComponent c (G SK) (G DomoSocket) "SnapToTarget" "SnapToTarget" "SnapToTarget" false))
        (else
          (if (> (Utilities|Array|Length (G Domos)) 0)
            (S DomoHasta 0.0)
            (Development|PrintString (Utilities|String|Append "ARMADO: sin el hueso del domo en " (Utilities|GetDisplayName (Components|GetOwner))) :bPrintToScreen false))))
      (CallFunction|ArmAnim)
      (CallFunction|ArmApply))
    (:"Is Not Valid"
      (Development|PrintString (Utilities|String|Append "ARMADO: sin SkeletalMesh con tag ArmadoSK en " (Utilities|GetDisplayName (Components|GetOwner))) :bPrintToScreen false)
      (CallFunction|ArmApply))))

;;@ SetDuraciones
;; Para quien tome las duraciones de la Partitura (V7Objetos o el dueno). La pose sigue en la linea de tiempo de cada toma.
(fn SetDuraciones (DurA DurD)
  (S ArmarDur (Math|Float|Max(Float) DurA 0.05))
  (S DesarmarDur (Math|Float|Max(Float) DurD 0.05)))

;;@ Armar
;; Desde desarmando: retoma del punto equivalente (el desarmado es el armado al reves), sin salto de pose ni de ArmadoT.
(fn Armar ()
  (S Armado true)
  (S T0 (Utilities|Time|GetGameTimeinSeconds))
  (CallFunction|ArmSonido)
  (if (== (G Fase) 3)
    (S U (* (G ArmarDur) (Math|Float|Clamp(Float) (- 1.0 (/ (G U) (G DesarmarDur))))))
    (S Fase 1)
    (CallFunction|ArmAnim)
    (elif (== (G Fase) 0)
      (S U 0.0)
      (S Fase 1)
      (S Prep true)
      (CallFunction|ArmAnim))))

;;@ Desarmar
(fn Desarmar ()
  (S Armado false)
  (S T0 (Utilities|Time|GetGameTimeinSeconds))
  (CallFunction|ArmSonido)
  (if (== (G Fase) 1)
    (S U (* (G DesarmarDur) (Math|Float|Clamp(Float) (- 1.0 (/ (G U) (G ArmarDur))))))
    (S Onda0 0.0)
    (S Fase 3)
    (CallFunction|ArmAnim)
    (elif (== (G Fase) 2)
      (S U 0.0)
      (S Onda0 (G Onda))
      (S Fase 3)
      (CallFunction|ArmAnim))))

;;@ ArmAnim
;; La toma de la fase, detenida: el reloj es nuestro (SetPosition cada cuadro en ArmSKApply).
(fn ArmAnim ()
  (Utilities|IsValid (G SK)
    (:"Is Valid"
      (Components|Animation|SetAnimation (G SK) (select (== (G Fase) 3) (G AnimDesarmar) (G AnimArmar)))
      (Components|Animation|Stop (G SK)))
    (:"Is Not Valid")))

;;@ ArmTick
(fn ArmTick (Dt)
  (CallFunction|ArmPuente)
  (CallFunction|ArmDemo :Dt Dt)
  (if (and (!= (G Fase) 0) (not (G Prep)))
    (S U (Math|Float|Min(Float) (+ (G U) Dt) 1000.0)))
  (CallFunction|ArmFin)
  (CallFunction|ArmApply)
  (S Prep false))

;;@ ArmFin
(fn ArmFin ()
  (if (and (== (G Fase) 1) (>= (G U) (G ArmarDur)))
    (S Fase 2)
    (S U 0.0)
    (Development|PrintString (Utilities|String|Append (Utilities|String|Append "ARMADO " (Utilities|GetDisplayName (Components|GetOwner))) (Utilities|String|Append ": armado en " (Utilities|String|ToString(Float) (- (Utilities|Time|GetGameTimeinSeconds) (G T0))))) :bPrintToScreen false)
    (Default|CallOnArmado)
    (elif (and (== (G Fase) 3) (>= (G U) (G DesarmarDur)))
      (S Fase 0)
      (S U 0.0)
      (Development|PrintString (Utilities|String|Append (Utilities|String|Append "ARMADO " (Utilities|GetDisplayName (Components|GetOwner))) (Utilities|String|Append ": desarmado en " (Utilities|String|ToString(Float) (- (Utilities|Time|GetGameTimeinSeconds) (G T0))))) :bPrintToScreen false)
      (Default|CallOnDesarmado))))

;;@ ArmApply
;; El UNICO escritor de lo visible. Todo sale de (Fase, U) en este cuadro.
(fn ArmApply ()
  (bind f (G Fase))
  (S P (select (== f 3) (* (G LenD) (Math|Float|Clamp(Float) (/ (G U) (G DesarmarDur))))
         (select (== f 1) (* (G LenA) (Math|Float|Clamp(Float) (/ (G U) (G ArmarDur)))) (G LenA))))
  (S ArmadoT (select (== f 3) (* (G LenA) (- 1.0 (/ (G P) (G LenD))))
         (select (== f 0) 0.0 (select (== f 1) (G P) (G LenA)))))
  (S Onda (select (== f 2) (* (G OndaMax) (Math|Float|Clamp(Float) (/ (- (G U) (G OndaInA)) (Math|Float|Max(Float) (- (G OndaInB) (G OndaInA)) 0.01))))
            (select (== f 3) (* (G Onda0) (- 1.0 (Math|Float|Clamp(Float) (/ (G U) (Math|Float|Max(Float) (G OndaOut) 0.01))))) 0.0)))
  (for c (G Usos)
    (Development|SetHiddeninGame c (!= f 2)))
  (for c (G Ondas)
    (Development|SetHiddeninGame c (< (G Onda) 0.001))
    (Rendering|Material|SetScalarParameterValueonMaterials c "OndaOpacidad" (G Onda)))
  (CallFunction|ArmDomoApply)
  (CallFunction|ArmSKApply))

;;@ ArmDomoApply
;; B2 (paleta): el domo se ve mientras arma y P < DomoHasta (P y DomoHasta en segundos de la toma de armado), nunca en el
;; cuadro de preparacion (la raiz del SK todavia no tiene la pose). Sin domos colgados no hay domo: el SK no se oculta por esto.
(fn ArmDomoApply ()
  (bind f (G Fase))
  (S DomoVis (and (and (> (G DomoHasta) 0.0) (> (Utilities|Array|Length (G Domos)) 0))
               (and (not (G Prep))
                 (or (and (== f 1) (< (G P) (G DomoHasta)))
                     (and (G DomoEnDesarme) (and (== f 3) (< (G ArmadoT) (G DomoHasta))))))))
  (for c (G Domos)
    (Development|SetHiddeninGame c (not (G DomoVis)))
    (Rendering|Material|SetScalarParameterValueonMaterials c "ArmadoT" (G ArmadoT))))

;;@ ArmSKApply
(fn ArmSKApply ()
  (Utilities|IsValid (G SK)
    (:"Is Valid"
      (Components|Animation|SetPosition (G SK) (G P) false)
      (Rendering|Material|SetScalarParameterValueonMaterials (G SK) "ArmadoT" (G ArmadoT))
      (Development|SetHiddeninGame (G SK) (or (and (G DomoVis) (not (G SKConDomo))) (or (G Prep) (or (== (G Fase) 0) (and (== (G Fase) 2) (> (Utilities|Array|Length (G Usos)) 0)))))))
    (:"Is Not Valid")))

;;@ ArmPuente
;; Estado, no flanco: cada cuadro se calcula que quiere el AppearLuz del dueno y se compara con lo pedido.
(fn ArmPuente ()
  (if (G SeguirAparicion)
    (Utilities|IsValid (G Luz)
      (:"Is Valid"
        (bind l (G Luz))
        (bind d (Class|BPCAppearLuzSC|GetDir l))
        (CallFunction|ArmQuiero :W (or (and (>= (Class|BPCAppearLuzSC|GetAppearT l) 0.999) (>= d 0.0)) (and (Class|BPCAppearLuzSC|GetPlaying l) (> d 0.0)))))
      (:"Is Not Valid"))))

;;@ ArmQuiero
;; El primer cuadro se acomoda sin animar (si el dueno ya lo dejo oculto con Prepare, no se ve un desarmado al arrancar).
(fn ArmQuiero (W)
  (if (G Ini)
    (S Ini false)
    (S Armado W)
    (S Fase (select W 2 0))
    (S U 1000.0)
    (elif (!= W (G Armado))
      (if W
        (CallFunction|Armar)
        (else (CallFunction|Desarmar))))))

;;@ ArmDemo
;; Solo para el nivel de prueba: alterna Armar / Desarmar con DemoPausa de reposo (como Demo de BPC_AppearLuz_SC).
(fn ArmDemo (Dt)
  (if (and (G Demo) (or (== (G Fase) 0) (== (G Fase) 2)))
    (S Esp (- (G Esp) Dt))
    (if (<= (G Esp) 0.0)
      (S Esp (G DemoPausa))
      (if (== (G Fase) 2)
        (CallFunction|Desarmar)
        (else (CallFunction|Armar))))))

;;@ ArmSonido
;; TK-33 (Beltran 14:15): el sonido del objeto suena con su armado o su desarmado, en el mismo cuadro. Un sonido por evento:
;; SonidoIn / SonidoOut son None por defecto; se asignan SOLO en el modo directo. Con el puente (bSeguirAparicion) suena el
;; AppearSound / VanishSound del BPC_AppearLuz_SC del dueno y estos quedan en None. Solo suena si el pedido cambia de estado
;; (Armar desde desarmado o desarmando; Desarmar desde armado o armando): Armar dos veces no suena dos veces.
;; REV T33-a: con el puente NO suena nunca (el sonido es del BPC_AppearLuz_SC del dueno), aunque alguien llene SonidoIn/Out.
(fn ArmSonido ()
  (if (and (not (G SeguirAparicion)) (not (G Mudo)))
    (if (and (G Armado) (or (== (G Fase) 0) (== (G Fase) 3)))
      (Audio|PlaySoundatLocation (G SonidoIn) (Transformation|GetActorLocation (Components|GetOwner))))
    (if (and (not (G Armado)) (or (== (G Fase) 1) (== (G Fase) 2)))
      (Audio|PlaySoundatLocation (G SonidoOut) (Transformation|GetActorLocation (Components|GetOwner))))))

;;@ ArmarDesdeCero
;; TK-38 (laboratorio de objetos): un objeto que ya esta armado (flotando) vuelve a armarse desde cero en la mano. Pasa a
;; desarmado sin animar y arma; ArmApply en el mismo cuadro oculta todo (sin un cuadro del objeto armado en la mano): el cuadro de preparacion, la toma de 1,5 s y SonidoIn (si el modo es directo).
(fn ArmarDesdeCero ()
  (S Fase 0)
  (S U 0.0)
  (S Armado false)
  (CallFunction|Armar)
  (CallFunction|ArmApply))

;;@ ArmarDesdeCeroMudo
;; TK-38 (decision del director): el objeto que vuelve a flotar se rearma EN SILENCIO. Mismo armado que ArmarDesdeCero, sin
;; SonidoIn. bMudo solo vive durante esta llamada (ArmSonido corre adentro de Armar, en el mismo cuadro).
(fn ArmarDesdeCeroMudo ()
  (S Mudo true)
  (CallFunction|ArmarDesdeCero)
  (S Mudo false))
