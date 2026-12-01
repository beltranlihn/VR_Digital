;; BP_EntornoLomas_SC - el director del Entorno Lomas (2026-11-21). Fuente con macros: (G X) getter, (S X v) setter, (AR X i) elemento,
;; (MLC r g b a) MakeLinearColor, (BLC c) BreakLinearColor. build_director.py lo expande con los ids reales (categorias del spec).
;; Responsabilidades: paleta -> MPC (con fundido y ciclo) . tiempo del morphing (TimeOfs) . banco de medicion (DbgCut, banderas, log).

;;@ EventGraph
(event EventBeginPlay
  (CallFunction|ElBoot))
(event EventTick (DeltaSeconds)
  (CallFunction|ElTick :Dt (Math|Float|Min(Float) DeltaSeconds 0.1)))
(event EventEndPlay (EndPlayReason)
  (CallFunction|ElEnd))

;;@ UserConstructionScript
;; En el editor: la paleta elegida (perilla Palette) se escribe en la MPC al mover o tocar el director.
(fn ConstructionScript ()
  (S PalFrom (G Palette))
  (S PalTo (G Palette))
  (S FadeT 1.0)
  (CallFunction|BuildVals :A (G PalFrom) :B (G PalTo) :Alpha (G FadeT))
  (CallFunction|PushAll))

;;@ ElBoot
(fn ElBoot ()
  (CallFunction|ElCmdLine)
  (bind la (Actor|GetAllActorsOfClass "/Game/SoulCharger/EntornoLomas/Blueprints/BP_Loma_SC.BP_Loma_SC_C"))
  (S Lomas la)
  (S PalFrom (G Palette))
  (S PalTo (G Palette))
  (S FadeT 1.0)
  (S TimeOfs 0.0)
  (S AppliedCut -1)
  (S RefreshT 1.0)
  (Development|PrintString (Utilities|String|Append (Utilities|String|Append (Utilities|String|Append (Utilities|String|Append (Utilities|String|Append (Utilities|String|Append (Utilities|String|Append (Utilities|String|Append (Utilities|String|Append (Utilities|String|Append "LOMAS PERF config: lomas=" (Utilities|String|ToString(Integer) (Utilities|Array|Length (G Lomas)))) " cut=") (Utilities|String|ToString(Integer) (G DbgCut))) " pal=") (Utilities|String|ToString(Integer) (G Palette))) " msaa=") (Utilities|String|ToString(Integer) (G MsaaStage))) " morph=") (Utilities|String|ToString(Boolean) (G bMorph))) (select (G bNoMirror) " nomirror" "")) :bPrintToScreen false)
  (if (== (G MsaaStage) 2)
    (Development|ExecuteConsoleCommand :Command "r.MSAACount 2")))

;;@ ElCmdLine
;; Banderas de UECommandLine.txt (o de -game): -LomasNoMorph -LomasNoMirror -LomasNoTufts -LomasMsaa2 -LomasCycle -LomasCut=N -LomasPal=N
(fn ElCmdLine ()
  (bind cmd (Utilities|GetCommandLine))
  (if (Utilities|ParseParam cmd "LomasNoMorph")
    (S bMorph false))
  (if (Utilities|ParseParam cmd "LomasNoMirror")
    (S bNoMirror true))
  (if (Utilities|ParseParam cmd "LomasNoTufts")
    (S bNoTufts true))
  (if (Utilities|ParseParam cmd "LomasMsaa2")
    (S MsaaStage 2))
  (if (Utilities|ParseParam cmd "LomasCycle")
    (S bCycle true))
  (bind (cv cok) (Utilities|ParseParamValue cmd "LomasCut="))
  (if cok
    (S DbgCut (Utilities|String|StringToInteger cv)))
  (bind (pv pok) (Utilities|ParseParamValue cmd "LomasPal="))
  (if pok
    (S Palette (Math|Integer|Clamp(Integer) (Utilities|String|StringToInteger pv) 0 3))))

;;@ ElTick
(fn ElTick (Dt)
  (S TimeOfs (+ (G TimeOfs) (* Dt (- (select (G bMorph) (G MorphSpeed) 0.0) 1.0))))
  (CallFunction|ElPerf :Dt Dt)
  (CallFunction|ApplyCut)
  (S RefreshT (+ (G RefreshT) Dt))
  (if (G bCycle)
    (S CycleT (+ (G CycleT) Dt)))
  (if (>= (G CycleT) (G CycleEvery))
    (S CycleT 0.0)
    (S Palette (select (>= (G Palette) 3) 0 (+ (G Palette) 1))))
  (if (!= (G Palette) (G PalTo))
    (S PalFrom (G PalTo))
    (S PalTo (Math|Integer|Clamp(Integer) (G Palette) 0 3))
    (S FadeT 0.0))
  (if (< (G FadeT) 1.0)
    (S FadeT (Math|Float|Min(Float) 1.0 (+ (G FadeT) (/ Dt (Math|Float|Max(Float) (G PaletteFade) 0.01)))))
    (S RefreshT 1.0))
  (if (>= (G RefreshT) 0.5)
    (S RefreshT 0.0)
    (CallFunction|BuildVals :A (G PalFrom) :B (G PalTo) :Alpha (* (* (G FadeT) (G FadeT)) (- 3.0 (* 2.0 (G FadeT)))))
    (CallFunction|PushAll)
    (else
      (Utilities|Array|SetArrayElem (G Vals) 29 (MLC (G TimeOfs) (G DbgCut) 0.0 0.0))
      (CallFunction|PushOne :Idx 29))))

;;@ BuildVals
;; Vals = 32 vectores de la MPC: 22 colores (fundido A -> B) + SunDir, SkyP, SkyP2, FogP, WaterP, WaterP2, Isle, TimeP (29), AtmP, LandP.
;; (Lump0A..9C, LumpG, LumpF = 32..63 NO los escribe el director: son los defaults de la MPC, se editan mirando)
;; PalData: 24 LinearColor por paleta = 22 colores + (SunAz, SunEl, GlowAmt, FogDist) + (CloudAmt, MinRefl, BankAmt, -).
(fn BuildVals (A B Alpha)
  (bind a0 (* (Math|Integer|Clamp(Integer) A 0 3) 24))
  (bind b0 (* (Math|Integer|Clamp(Integer) B 0 3) 24))
  (Utilities|Array|Clear (G Vals))
  (for i (range 22)
    (Utilities|Array|Add (G Vals) (Math|Color|Lerp(LinearColor) (AR PalData (+ a0 i)) (AR PalData (+ b0 i)) Alpha)))
  (bind (az el glow fogd) (Utilities|Struct|BreakLinearColor (Math|Color|Lerp(LinearColor) (AR PalData (+ a0 22)) (AR PalData (+ b0 22)) Alpha)))
  (bind (cloud minr bank z0) (Utilities|Struct|BreakLinearColor (Math|Color|Lerp(LinearColor) (AR PalData (+ a0 23)) (AR PalData (+ b0 23)) Alpha)))
  (bind saz (select (G bSunFromPalette) az (G SunAz)))
  (bind sel (select (G bSunFromPalette) el (G SunEl)))
  (bind ce (Math|Trig|Cos(Degrees) sel))
  (Utilities|Array|Add (G Vals) (MLC (* (Math|Trig|Cos(Degrees) saz) ce) (* (Math|Trig|Sin(Degrees) saz) ce) (Math|Trig|Sin(Degrees) sel) (G Wrap)))
  (Utilities|Array|Add (G Vals) (MLC (G MidEl) glow (G GlowHeight) cloud))
  (Utilities|Array|Add (G Vals) (MLC (G CloudScale) (G WindSpeed) (G DitherAmt) bank))
  (Utilities|Array|Add (G Vals) (MLC (G FogStart) fogd (G FogMax) (G HFogFall)))
  (Utilities|Array|Add (G Vals) (MLC minr (G ReflKeep) (G RippleAmt) (G RippleSize)))
  (Utilities|Array|Add (G Vals) (MLC (G RippleFade) (G ShallowW) (G ShallowAmt) (G Wobble)))
  (bind (ix iy irx iry) (Utilities|Struct|BreakLinearColor (G Isle)))
  (Utilities|Array|Add (G Vals) (MLC ix iy (/ 1.0 (Math|Float|Max(Float) irx 1.0)) (/ 1.0 (Math|Float|Max(Float) iry 1.0))))
  (Utilities|Array|Add (G Vals) (MLC (G TimeOfs) (G DbgCut) 0.0 0.0))
  ;; v2 (V9): 30 AtmP (HFogRatio, BankAmt, RayAmt, SilAmt) . 31 LandP (FamK, FamR, FamLen, ShoreH) -> perillas del director
  (Utilities|Array|Add (G Vals) (G AtmP))
  (Utilities|Array|Add (G Vals) (G LandP)))

;;@ PushAll
(fn PushAll ()
  (for i (range (Utilities|Array|Length (G Vals)))
    (CallFunction|PushOne :Idx i)))

;;@ PushOne
;; El UNICO nodo que escribe la MPC (overload de KismetMaterialLibrary: Collection / ParameterName / ParameterValue).
(fn PushOne (Idx)
  (Rendering|Material|SetVectorParameterValue :Collection "/Game/SoulCharger/EntornoLomas/Materials/MPC_EntornoLomas.MPC_EntornoLomas" :ParameterName (AR MpcNames Idx) :ParameterValue (AR Vals Idx)))

;;@ ApplyCut
;; DbgCut (perilla, banderas o "set BP_EntornoLomas_SC_C DbgCut N" por consola): 0 todo . 1 sin lomas . 2 sin espejos . 3 pixel plano .
;; 4 vertice barato . 5 sin flecos . 6 cielo y agua planos . 7 todo oculto. 3, 4 y 6 los aplica el shader (TimeP.y).
(fn ApplyCut ()
  (if (!= (G DbgCut) (G AppliedCut))
    (S AppliedCut (G DbgCut))
    (for l (G Lomas)
      (Class|BPLomaSC|SetCut :self l :Cut (G DbgCut) :HideMirror (G bNoMirror) :HideTufts (G bNoTufts)))
    (Rendering|SetVisibility (Variables|Default|GetSky) (!= (G DbgCut) 7))
    (S RefreshT 1.0)))

;;@ ElPerf
;; Una linea por segundo en el log: LOMAS PERF fps=<cuadros/s> dtmax=<ms> cut=<DbgCut> pal=<Palette>
(fn ElPerf (Dt)
  (S LogT (+ (G LogT) Dt))
  (S LogN (+ (G LogN) 1))
  (S DtMax (Math|Float|Max(Float) (G DtMax) Dt))
  (if (>= (G LogT) 1.0)
    (Development|PrintString (Utilities|String|Append (Utilities|String|Append (Utilities|String|Append (Utilities|String|Append (Utilities|String|Append (Utilities|String|Append (Utilities|String|Append "LOMAS PERF fps=" (Utilities|String|ToString(Float) (/ (G LogN) (G LogT)))) " dtmax=") (Utilities|String|ToString(Float) (* (G DtMax) 1000.0))) " cut=") (Utilities|String|ToString(Integer) (G DbgCut))) " pal=") (Utilities|String|ToString(Integer) (G Palette))) :bPrintToScreen false :bPrintToLog (G bPerfLog))
    (S LogT 0.0)
    (S LogN 0)
    (S DtMax 0.0)))

;;@ ElEnd
(fn ElEnd ()
  (if (== (G MsaaStage) 2)
    (Development|ExecuteConsoleCommand :Command "r.MSAACount 4")))
