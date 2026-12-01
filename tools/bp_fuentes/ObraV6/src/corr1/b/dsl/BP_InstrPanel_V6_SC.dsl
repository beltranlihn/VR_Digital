;; CORRECCIONES-1 #5 · BP_InstrPanel_V6_SC (categoria Default) · fuente final (agente B). Spec §5. Sale de corr1/dibujo/dibujo_tutorial.dsl.
;; UN solo tutorial, el de Inner Canvas (ic_tutor2_dsl.py): el guion enciende las etiquetas con cada frase (PanelLabel), la
;; demostracion corre UNA vez (Demo7Play = TutDemo -> DemoStep) y al irse el panel paleta, mando y trazo se achican y el trazo se
;; des-dibuja (OutStep -> StrokeOut); DemoClear (ya existe, al final del cierre en PanelTick) destruye los tres.
;; Cambio respecto del borrador: SetSlots(A, B) NO se crea (parametros arreglo de struct = riesgo del builder). El guion escribe
;; SlotA/SlotB directo con el setter de variable de otra clase, el mismo patron que SetGiveTarget (ya compilo).
;; Variable nueva: bDemo7Done (bool, Default). Cirugia (jobs/25b): en DemoTick, la salida True del Branch de (== id 7) pasa a
;; CallFunction|Demo7Tick; la cadena vieja (ciclo de 9 s que relanzaba DemoStep) queda huerfana -> clean_orphans.py.

;;@ Demo7Tick
;; Sin ciclo propio: DemoStep solo si Demo7Play puso DemoT >= 0 (a los 7,8 s DemoStep deja DemoT en -1).
;; El gatillo late mientras esta encendida la etiqueta 5 (como TutTick de IC).
(fn Demo7Tick ()
  (bind tt (G T))
  (if (>= (G DemoT) 0.0)
    (CallFunction|DemoStep))
  (if (and (< (G DemoT) 0.0) (Utilities|Array|Get(acopy) (G On) 5))
    (Class|BPQuestCtrlSC|SetTrigger :self (G Ped) :Amount (+ 0.5 (* 0.5 (Math|Trig|Sin(Radians) (* tt 5.0))))))
  (if (G Closing)
    (CallFunction|Demo7Out)))

;;@ Demo7Out
;; El OutStep de IC: con K (1 -> 0 en OutT) se achican paleta y mando, y el trazo se des-dibuja.
(fn Demo7Out ()
  (bind s (Math|Float|Max(Float) (G K) 0.001))
  (CallFunction|StrokeOut :R s)
  (Utilities|IsValid (G Pal)
    (:"Is Valid"
      (Transformation|SetActorRelativeScale3D (G Pal) (Math|Vector|MakeVector (* (G PalScale) s) (* (G PalScale) s) (* (G PalScale) s)))
      (CallFunction|Demo7OutPed))))

;;@ Demo7OutPed
(fn Demo7OutPed ()
  (bind s (Math|Float|Max(Float) (G K) 0.001))
  (Utilities|IsValid (G Ped)
    (:"Is Valid"
      (Transformation|SetActorScale3D (G Ped) (Math|Vector|MakeVector (* (G PedScale) s) (* (G PedScale) s) (* (G PedScale) s))))))

;;@ Demo7Play
;; = TutDemo de IC: las etiquetas se van y arranca el reloj de DemoStep. UNA vez por panel (bDemo7Done); si quedara un trazo de
;; antes, se destruye (Kill trae su IsValid).
(fn Demo7Play ()
  (if (and (== (G DemoId) 7) (not (G Demo7Done)))
    (S Demo7Done true)
    (CallFunction|Kill :A (G Stroke))
    (for i (range 6)
      (Utilities|Array|SetArrayElem (G On) i false))
    (S DemoT (G T))
    (S DemoPrev -0.001)
    (Development|PrintString "PANEL6 demo7: demostracion (una vez)" :bPrintToScreen false)))
