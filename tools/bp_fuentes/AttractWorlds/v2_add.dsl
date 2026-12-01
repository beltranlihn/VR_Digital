
;;@ AwV2
;; Contraluz V2 (Mode 8, 11-17; plan tools/bp_fuentes/AttractWorlds/PLAN-CONTRALUZ-V2.md): por cuadro, los pulsos del eco
;; (lanzados RailBack s antes de que suene), el revelado de la trama, el cierre y lo que se empuja a los materiales.
(fn AwV2 (Dt)
  (CallFunction|AwRailScan)
  (CallFunction|AwReveal :Dt Dt)
  (if (>= (G Phase) 2)
    (CallFunction|AwCodaStep :Dt Dt))
  (CallFunction|AwTramaPush))

;;@ AwRailScan
;; La misma prueba de cruce de AwEcho, adelantada RailBack s: cuando el bucle va a cruzar la fase de una nota guardada que
;; todavia va a sonar, sale el pulso de vuelta por su riel (AwRailLaunch) y llega justo cuando suena.
(fn AwRailScan ()
  (bind p (Math|Float|Fraction (/ (+ (G Clock) (G RailBack)) (G LoopLen))))
  (bind pp (G LoopP2))
  (for e (range (G EvCount))
    (bind ph (AR EvPh e))
    (if (and (and (> (AR EvBorn e) -1.0) (> (- (+ (G Clock) (G RailBack)) (AR EvBorn e)) (* 0.5 (G LoopLen)))) (or (> (AR EvLives e) 0) (>= (G Phase) 2)))
      (if (select (<= pp p) (and (> ph pp) (<= ph p)) (or (> ph pp) (<= ph p)))
        (CallFunction|AwRailLaunch :V (AR EvV e)))))
  (S LoopP2 p))

;;@ AwRailLaunch
;; Dos ranuras por voz (PulA, PulB = momento de llegada). Si las dos estan ocupadas, ese eco viaja sin verse.
(fn AwRailLaunch (V)
  (bind tt (+ (+ (G Clock) (G RailBack)) (G EchoLead)))
  (if (< (AR PulA V) (G Clock))
    (WR PulA V tt)
    (elif (< (AR PulB V) (G Clock))
      (WR PulB V tt))))

;;@ AwReveal
;; Rv: el revelado de la trama sigue a Shown con un paso bajo (RevTau), asi aparece despues del pulso; en la coda va a 1.
(fn AwReveal (Dt)
  (for i (range (G Voices))
    (bind tg (select (>= (G Phase) 2) 1.0 (AR Shown i)))
    (WR Rv i (+ (AR Rv i) (* (- tg (AR Rv i)) (Math|Float|Clamp(Float) (/ Dt (G RevTau))))))))

;;@ AwEta
;; Segundos que faltan para que llegue el pulso de vuelta de la voz V en la ranura Slot (99 = ninguno).
(fn AwEta (V Slot)
  (bind n (G Voices))
  (bind j (Math|Integer|Min(Integer) V (- n 1)))
  (bind t (- (select (== Slot 0) (AR PulA j) (AR PulB j)) (G Clock)))
  (return (select (and (< V n) (> t 0.0)) t 99.0)))

;;@ AwAgeU
;; Segundos desde el ultimo toque DEL USUARIO en la voz I (tope 8): el pulso de ida.
(fn AwAgeU (I)
  (bind n (G Voices))
  (return (select (< I n) (Math|Float|Min(Float) (- (G Clock) (AR LastU (Math|Integer|Min(Integer) I (- n 1)))) 8.0) 8.0)))

;;@ AwRvI
(fn AwRvI (I)
  (bind n (G Voices))
  (return (select (< I n) (AR Rv (Math|Integer|Min(Integer) I (- n 1))) 0.0)))

;;@ AwCodaBegin
;; Una vez, al empezar la coda: el hang tickea despues del director (asi AwCodaStep le apaga el Tick cada cuadro: no se puede
;; tocar mas; gotcha 635); se guarda el reposo de los pads y del cuerpo; se esconden los anillos.
(fn AwCodaBegin ()
  (Actor|Tick|AddTickPrerequisiteActor :self (G Harp) :PrerequisiteActor self)
  (for j (range (Utilities|Array|Length (Class|BPHarpSC|GetHangPads (G Harp))))
    (Utilities|Array|Add (G PadRest) (Transformation|GetWorldLocation (Utilities|Array|Get(acopy) (Class|BPHarpSC|GetHangPads (G Harp)) j)))
    (Utilities|Array|Add (G PadGo) 0.0))
  (S BodyRest (Transformation|GetWorldLocation (Class|BPHarpSC|GetHangBody (G Harp))))
  (for j (range (Utilities|Array|Length (Class|BPHarpSC|GetHangRings (G Harp))))
    (Rendering|SetVisibility (Utilities|Array|Get(acopy) (Class|BPHarpSC|GetHangRings (G Harp)) j) false false)))

;;@ AwCodaStep
;; La coda (reloj tc = PhaseT): el hang no responde; los pads se van volando por sus rieles (AwPadFly); el cuerpo se hunde en
;; el espejo y el instrumento se oculta; el polvo forma el toro (TorAmt 0 -> 1, giro con rampa de entrada y de salida).
(fn AwCodaStep (Dt)
  (Actor|Tick|SetActorTickEnabled :self (G Harp) :bEnabled false)
  (bind tc (G PhaseT))
  (bind ub (Math|Float|Clamp(Float) (/ (- tc (G BodyFrom)) (G BodySinkTime))))
  (Transformation|SetWorldLocation (Class|BPHarpSC|GetHangBody (G Harp)) (- (G BodyRest) (Math|Vector|MakeVector :X 0.0 :Y 0.0 :Z (* 90.0 (CallFunction|AwSS :A 0.0 :B 1.0 :X ub)))))
  (for j (range (Utilities|Array|Length (G PadRest)))
    (CallFunction|AwPadFly :J j :Tc tc))
  (if (>= ub 1.0)
    (Rendering|SetActorHiddenInGame :self (G Harp) :bNewHidden true))
  (S TorAmt (CallFunction|AwSS :A (G TorFrom) :B (G TorTo) :X tc))
  (bind sv (* (CallFunction|AwSS :A (G TorFrom) :B (+ (G TorFrom) 6.0) :X tc) (- 1.0 (CallFunction|AwSS :A (- (G EndHold) 8.0) :B (- (G EndHold) 4.0) :X tc))))
  (S TorA (+ (G TorA) (* (* Dt (G TorSpeedA)) sv)))
  (S TorB (+ (G TorB) (* (* Dt (G TorSpeedB)) sv))))

;;@ AwPadFly
;; El pad J se va por el riel de su voz hacia su montania: de agudos a graves, uno cada PadStagger s, el ding al final. Al
;; partir manda su pulso de ida (LastU) y su destello; vuela PadFlyTime s acelerando, baja a ras del espejo y se oculta.
(fn AwPadFly (J Tc)
  (bind pad (Utilities|Array|Get(acopy) (Class|BPHarpSC|GetHangPads (G Harp)) J))
  (bind v (Utilities|Array|Get(acopy) (Class|BPHarpSC|GetPadNote (G Harp)) J))
  (bind fv (Math|Conversions|ToFloat(Integer) v))
  (bind t0 (+ 0.6 (* (G PadStagger) (select (== v 0) 9.0 (- 8.0 fv)))))
  (bind u (Math|Float|Clamp(Float) (/ (- Tc t0) (G PadFlyTime))))
  (if (and (> u 0.0) (< (AR PadGo J) 0.5))
    (WR PadGo J 1.0)
    (WR LastU v (G Clock))
    (WR Flash v 1.0))
  (if (> u 0.0)
    (bind rest (AR PadRest J))
    (bind dx (- (.x rest) (.x (G EyePos))))
    (bind dy (- (.y rest) (.y (G EyePos))))
    (bind r0 (Math|Float|Max(Float) (Math|Float|Sqrt (+ (* dx dx) (* dy dy))) 10.0))
    (bind a0 (Math|Trig|Atan2(Degrees) dy dx))
    (bind a (* 0.0174533 (Math|Float|Lerp a0 (AR VoiceAz v) (CallFunction|AwSS :A 0.0 :B 0.4 :X u))))
    (bind r (Math|Float|Lerp r0 (* (G RailFarCm) (Math|Float|Lerp 1.0 0.45 (/ fv 8.0))) (* u (* u u))))
    (bind z (Math|Float|Lerp (.z rest) (- (.z (G EyePos)) 95.0) (CallFunction|AwSS :A 0.0 :B 0.33 :X u)))
    (Transformation|SetWorldLocation pad (Math|Vector|MakeVector :X (+ (.x (G EyePos)) (* r (Math|Trig|Cos(Radians) a))) :Y (+ (.y (G EyePos)) (* r (Math|Trig|Sin(Radians) a))) :Z z))
    (Rendering|SetVisibility pad (< u 1.0) false)))
