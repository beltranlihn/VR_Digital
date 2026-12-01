;; CORRECCIONES-1 #5 · BP_StageSurrounding_V6_SC · fuente final (agente B). Spec §5. Sale de corr1/dibujo/dibujo_tutorial.dsl.
;; Variables nuevas: Z-Estado LabN (int) · A-Autor bYes (bool true, para cablear un true a PanelLabel), LabGap 0.8 (float).
;; Cirugias (jobs/25b): en StageIntro, CallFunction|SSuPanelUp -> CallFunction|SSuPanelUpC1; en SSuMech, CallFunction|SSuTut ->
;; CallFunction|SSuTutC1.
;; Tiempos: Surr_Tut de la Partitura (sin cambios). LabGap es el escalonado visual de las etiquetas, no un tiempo narrativo.

;;@ SSuPanelUpC1
;; = SSuPanelUp (b3e) + los colores REALES de la paleta (instancia del director del dibujo) antes de la maqueta: Demo7 lee SlotA
;; al crear la paleta de muestra.
(fn SSuPanelUpC1 ()
  (S LabN 0)
  (S Panel (Game|SpawnActorfromClass "/Game/SoulCharger/ObraV6/Blueprints/BP_InstrPanel_V6_SC.BP_InstrPanel_V6_SC_C" (Math|Transform|MakeTransform :Location (Camera|GetCameraLocation (Game|GetPlayerCameraManager 0))) "AlwaysSpawn"))
  (Utilities|IsValid (G Panel)
    (:"Is Valid"
      (Class|BPInstrPanelV6SC|PanelOpen :self (G Panel) :TitleKey (G TitleS) :Steps (G Steps))
      (Class|BPInstrPanelV6SC|PanelLine :self (G Panel) :LineKey (G LineS))
      (CallFunction|SSuSlots)
      (Class|BPInstrPanelV6SC|PanelDemo :self (G Panel) :Demo (G DemoId)))))

;;@ SSuSlots
(fn SSuSlots ()
  (Utilities|IsValid (G TB)
    (:"Is Valid"
      (Class|BPInstrPanelV6SC|SetSlotA :self (G Panel) :SlotA (Class|BPTBDirectorNC|GetSlotColorA (G TB)))
      (Class|BPInstrPanelV6SC|SetSlotB :self (G Panel) :SlotB (Class|BPTBDirectorNC|GetSlotColorB (G TB))))))

;;@ SSuTutC1
;; GUION §9 S2-S6 con las etiquetas y la demostracion que el guion ya pedia y SSuTut no hacia:
;;   Surr_Tut[0] V6_51 · [1] V6_52 + linea "choose" + etiquetas 0,1,2 (Color, Brush, Size) cada LabGap s ·
;;   [2] V6_53 + etiquetas 3,4 (Undo, Redo) · [3] V6_54 + linea "draw" + Demo7Play (las etiquetas se van, UN trazo de 7,8 s) ·
;;   [4] bInstrReady (el director llama StageBegin -> SSuPanelDown -> PanelClose: el trazo se des-dibuja y se destruye).
;; LabN cuenta las etiquetas ya encendidas (tope 3 en el paso 2, 5 en el paso 3); una por cuadro como maximo.
(fn SSuTutC1 ()
  (bind pt (G PT))
  (bind t0 (Utilities|Array|Get(acopy) (G SurrTut) 0))
  (bind t1 (Utilities|Array|Get(acopy) (G SurrTut) 1))
  (bind t2 (Utilities|Array|Get(acopy) (G SurrTut) 2))
  (bind t3 (Utilities|Array|Get(acopy) (G SurrTut) 3))
  (bind t4 (Utilities|Array|Get(acopy) (G SurrTut) 4))
  (bind ln (Math|Conversions|ToFloat(Integer) (G LabN)))
  (if (and (== (G Step) 0) (>= pt t0))
    (S Step 1)
    (CallFunction|SSuSay :Clip (G VoInstr)))
  (if (and (== (G Step) 1) (>= pt t1))
    (S Step 2)
    (CallFunction|SSuSay :Clip (G Vo52))
    (CallFunction|SSuLine :Key (G LineChoose)))
  (if (and (== (G Step) 2) (and (< (G LabN) 3) (>= pt (+ t1 (* (G LabGap) ln)))))
    (CallFunction|SSuLab))
  (if (and (== (G Step) 2) (>= pt t2))
    (S Step 3)
    (CallFunction|SSuSay :Clip (G Vo53)))
  (if (and (== (G Step) 3) (and (< (G LabN) 5) (>= pt (+ t2 (* (G LabGap) (- ln 3.0))))))
    (CallFunction|SSuLab))
  (if (and (== (G Step) 3) (>= pt t3))
    (S Step 4)
    (CallFunction|SSuSay :Clip (G Vo54))
    (CallFunction|SSuLine :Key (G LineDraw))
    (CallFunction|SSuDemo))
  (if (and (== (G Step) 4) (>= pt t4))
    (S Step 5)
    (S InstrReady true)
    (Development|PrintString "V6 StageSurrounding: fin del tutorial: bInstrReady" :bPrintToScreen false)))

;;@ SSuLab
;; enciende la etiqueta LabN del panel y avanza el contador
(fn SSuLab ()
  (S LabN (+ (G LabN) 1))
  (Utilities|IsValid (G Panel)
    (:"Is Valid"
      (Class|BPInstrPanelV6SC|PanelLabel :self (G Panel) :Lab (- (G LabN) 1) :bOn (G Yes)))))

;;@ SSuLine
(fn SSuLine (Key)
  (Utilities|IsValid (G Panel)
    (:"Is Valid"
      (Class|BPInstrPanelV6SC|PanelLine :self (G Panel) :LineKey Key))))

;;@ SSuDemo
(fn SSuDemo ()
  (Utilities|IsValid (G Panel)
    (:"Is Valid"
      (Class|BPInstrPanelV6SC|Demo7Play (G Panel)))))
