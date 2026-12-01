;; CORRECCIONES-1 #7 · BP_StageAttracting_V6_SC · BORRADOR del analista (sin Unreal). Spec: docs/obra-v6/SPEC-CORRECCIONES-1.md §7.
;; Funciones NUEVAS (write_graph_dsl en grafo vacio). BP_AttractWorld_SC y BP_Harp_SC NO se tocan (compartidos con Test_Attract_*).
;; Cirugias (2), las dos en SAtMech: el nodo (CallFunction|SAtCoda :Dt Dt) se reemplaza por (CallFunction|SAtCodaC1 :Dt Dt) y el
;; nodo (CallFunction|SAtRise :Dt Dt) por (CallFunction|SAtRiseC1 :Dt Dt).
;; Variables nuevas:
;;   Z-Estado  HomeFrom (Vector) · bRiseSnd (bool) · LeaveAC (AudioComponent)
;;   A-Autor   HomeTag (name, "sc3_melody") · HomeBlend 1.5 · HangLeaveLead 0.6 · HangLeaveSpan 5.4 · SfxHangRise · SfxHangLeave
;;             (SoundBase, CDO = ObraV6/Audio/SFX/SFX_V6_HangRise / SFX_V6_HangLeave) · SfxVol 0.6
;; Partitura (DA_Partitura_V6): Attr_HangSeVa 6 -> 1.5 (pasa a ser la DURACION de la salida) y fila nueva Attr_HangSaleA 0.5
;; (a los cuantos segundos de coda se va el hang). El guion ya trae AttrHangSeVa en C-Partitura; Attr_HangSaleA se lee directo
;; del DA (sin tocar SAtLoadP).

;;@ SAtCodaC1
;; = SAtCoda con tres cambios:
;;   1. el hang se va al EMPEZAR la coda (Attr_HangSaleA), no en los ultimos 6 s: asi los cometas de la melodia ya no tienen
;;      que volver bajo el hang;
;;   2. la salida es la MISMA animacion de rieles de la V4 (AwCodaHang + AwDismantle), con su reloj acelerado: el desarme nativo
;;      dura HangLeaveSpan s despues de HangLeaveLead (0,6 fijo en AwPadFly); Tc = Lead + t x Span / Attr_HangSeVa -> ~1,5 s;
;;   3. cada cuadro, despues de AwDismantle, SAtHome lleva la casa de los cometas del hang al punto frente al usuario.
;; El guion ya tickea despues del hang; aca se agrega el prerequisito con el mundo (AW) para que SAtHome escriba DESPUES de
;; AwWellPush en el mismo cuadro.
(fn SAtCodaC1 (Dt)
  (if (== (Class|BPAttractWorldSC|GetPhase (Variables|Z-Estado|GetAW)) 2)
    (Variables|Z-Estado|SetCodaT (+ (Variables|Z-Estado|GetCodaT) Dt))
    (if (and (not (Variables|Z-Estado|GetSaid45)) (>= (Variables|Z-Estado|GetCodaT) (Variables|C-Partitura|GetAttrVoz45A)))
      (Variables|Z-Estado|SetSaid45 true)
      (CallFunction|SAtSay :Clip (Variables|A-Autor|GetVo45)))
    (if (and (not (Variables|Z-Estado|GetDisOn)) (>= (Variables|Z-Estado|GetCodaT) (Class|BPPartituraV6SC|GetAttrHangSaleA (Variables|A-Autor|GetPartitura))))
      (Variables|Z-Estado|SetDisOn true)
      (Variables|Z-Estado|SetDisT 0.0)
      (Variables|Z-Estado|SetHomeFrom (- (- (Transformation|GetWorldLocation (Class|BPHarpSC|GetHangBody (Variables|Z-Estado|GetHang))) (Class|BPAttractWorldSC|GetEyePos (Variables|Z-Estado|GetAW))) (Math|Vector|MakeVector 0.0 0.0 (Class|BPAttractWorldSC|GetHangDrop (Variables|Z-Estado|GetAW)))))
      (Actor|Tick|AddTickPrerequisiteActor :self self :PrerequisiteActor (Variables|Z-Estado|GetHang))
      (Actor|Tick|AddTickPrerequisiteActor :self self :PrerequisiteActor (Variables|Z-Estado|GetAW))
      (Class|BPAttractWorldSC|AwCodaHang (Variables|Z-Estado|GetAW))
      (CallFunction|SAtLeaveSnd)
      (Development|PrintString "V6 StageAttracting: el hang se va (salida rapida por sus rieles)" :bPrintToScreen false))
    (if (Variables|Z-Estado|GetDisOn)
      (Variables|Z-Estado|SetDisT (+ (Variables|Z-Estado|GetDisT) Dt))
      (Class|BPAttractWorldSC|AwDismantle :self (Variables|Z-Estado|GetAW) :Tc (+ (Variables|A-Autor|GetHangLeaveLead) (* (Variables|Z-Estado|GetDisT) (/ (Variables|A-Autor|GetHangLeaveSpan) (Math|Float|Max(Float) (Variables|C-Partitura|GetAttrHangSeVa) 0.1)))))
      (CallFunction|SAtHome))))

;;@ SAtHome
;; La casa de los cometas (parametro "HangOff" del polvo, relativo a EyePos: lo empuja AwWellPush cada cuadro desde el cuerpo
;; del hang) pasa en HomeBlend s del hang (HomeFrom, guardado al empezar la salida: el cuerpo se hunde 90 cm y arrastraria la
;; casa) al TargetPoint HomeTag: frente al usuario, a la altura de los ojos. Los cometas de vuelta de cada nota de la melodia
;; (AwEcho en fase 2 las toca todas) llegan ahi en el momento en que la nota suena.
;; VERIFICAR con el MCP (lectura): que AirComps incluya el componente del cometa (MI_AttractDustComet_SC) y que el parametro se
;; llame "HangOff" en M_AttractDust_SC (tools/bp_fuentes/AttractWorlds/aw_src.dsl, AwWellPush).
(fn SAtHome ()
  (Utilities|IsValid (Variables|Z-Estado|GetAW)
    (:"Is Valid"
      (bind tps (Actor|GetAllActorswithTag (Variables|A-Autor|GetHomeTag)))
      (bind k0 (Math|Float|Clamp(Float) (/ (Variables|Z-Estado|GetDisT) (Math|Float|Max(Float) (Variables|A-Autor|GetHomeBlend) 0.1)) 0.0 1.0))
      (bind k (* (* k0 k0) (- 3.0 (* 2.0 k0))))
      (if (> (Utilities|Array|Length tps) 0)
        (bind to (- (Transformation|GetActorLocation (Utilities|Array|Get(acopy) tps 0)) (Class|BPAttractWorldSC|GetEyePos (Variables|Z-Estado|GetAW))))
        (bind ho (Math|Vector|Lerp(Vector) (Variables|Z-Estado|GetHomeFrom) to k))
        (for comp (Class|BPAttractWorldSC|GetAirComps (Variables|Z-Estado|GetAW))
          (Rendering|Material|SetColorParameterValueonMaterials comp "HangOff" (Math|Color|MakeColor (.x ho) (.y ho) (.z ho) 0.0)))))))

;;@ SAtLeaveSnd
;; SFX_V6_HangLeave dura 5 s y la salida 1,5: suena al empezar y se FUNDE en Attr_HangSeVa (no alarga nada).
;; 🔴 FadeOut esta duplicado en el catalogo (tracker BP_DemoAmb_SC): crear el nodo con create_node + declaring_class
;; /Script/Engine.AudioComponent, no por el DSL. Aca queda escrito para leer la intencion.
(fn SAtLeaveSnd ()
  (Variables|Z-Estado|SetLeaveAC (Audio|SpawnSound2D :Sound (Variables|A-Autor|GetSfxHangLeave) :VolumeMultiplier (Variables|A-Autor|GetSfxVol) :PitchMultiplier 1.0 :bAutoDestroy true))
  (Utilities|IsValid (Variables|Z-Estado|GetLeaveAC)
    (:"Is Valid"
      (Audio|Components|Audio|FadeOut (Variables|Z-Estado|GetLeaveAC) (Variables|C-Partitura|GetAttrHangSeVa) 0.0))))

;;@ SAtRiseC1
;; = SAtRise + SFX_V6_HangRise una vez, al empezar a subir (2,5 s; Attr_HangSube 2,4).
(fn SAtRiseC1 (Dt)
  (if (and (Variables|Z-Estado|GetRising) (not (Variables|Z-Estado|GetRiseSnd)))
    (Variables|Z-Estado|SetRiseSnd true)
    (Audio|PlaySound2D :Sound (Variables|A-Autor|GetSfxHangRise) :VolumeMultiplier (Variables|A-Autor|GetSfxVol)))
  (CallFunction|SAtRise :Dt Dt))
