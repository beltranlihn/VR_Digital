;; CORRECCIONES-1 #5 · BORRADOR del analista (sin Unreal). Spec: docs/obra-v6/SPEC-CORRECCIONES-1.md §5.
;; UN solo tutorial, el de Inner Canvas tal como anda en IC (ic_tutor2_dsl.py): el guion enciende las etiquetas con cada frase
;; (TutShow), la demostracion corre UNA vez (TutDemo -> DemoStep) y al irse el panel el trazo se des-dibuja (OutStep -> StrokeOut).
;; Funciones NUEVAS (write_graph_dsl en grafo vacio). DemoTick, DemoStep, Demo7, SSuTut, SSuPanelUp no se reescriben.

;; =========================================================================== BP_InstrPanel_V6_SC (categoria Default)
;; Variable nueva: bDemo7Done (bool, Default).
;; Cirugia (1): en DemoTick, el Branch de (== id 7): su salida True pasa a un nodo nuevo (CallFunction|Demo7Tick); la cadena
;; vieja (ciclo de 9 s que relanzaba DemoStep) queda huerfana -> clean_orphans.py.

;;@ Demo7Tick
;; Sin ciclo propio: DemoStep solo si Demo7Play puso DemoT >= 0 (termina solo: a los 7,8 s DemoStep deja DemoT en -1).
;; El gatillo late mientras esta encendida la etiqueta 5 (como TutTick de IC). Al cerrar (bClosing), paleta, mando y trazo se
;; achican con K (1 -> 0 en OutT), como OutStep de IC; DemoClear (ya existe, al final del cierre) destruye los tres.
(fn Demo7Tick ()
  (bind tt (Variables|Default|GetT))
  (if (>= (Variables|Default|GetDemoT) 0.0)
    (CallFunction|DemoStep))
  (if (and (< (Variables|Default|GetDemoT) 0.0) (Utilities|Array|Get(acopy) (Variables|Default|GetOn) 5))
    (Class|BPQuestCtrlSC|SetTrigger :self (Variables|Default|GetPed) :Amount (+ 0.5 (* 0.5 (Math|Trig|Sin(Radians) (* tt 5.0))))))
  (if (Variables|Default|GetClosing)
    (bind s (Math|Float|Max(Float) (Variables|Default|GetK) 0.001))
    (Transformation|SetActorRelativeScale3D (Variables|Default|GetPal) (Math|Vector|MakeVector (* (Variables|Default|GetPalScale) s) (* (Variables|Default|GetPalScale) s) (* (Variables|Default|GetPalScale) s)))
    (Transformation|SetActorScale3D (Variables|Default|GetPed) (Math|Vector|MakeVector (* (Variables|Default|GetPedScale) s) (* (Variables|Default|GetPedScale) s) (* (Variables|Default|GetPedScale) s)))
    (CallFunction|StrokeOut :R s)))

;;@ Demo7Play
;; = TutDemo de IC: las etiquetas se van y arranca el reloj de DemoStep. UNA vez por panel (bDemo7Done); si quedara un trazo
;; de antes, se destruye (Kill ya existe y trae su IsValid).
(fn Demo7Play ()
  (if (and (== (Variables|Default|GetDemoId) 7) (not (Variables|Default|GetDemo7Done)))
    (Variables|Default|SetDemo7Done true)
    (CallFunction|Kill :A (Variables|Default|GetStroke))
    (for i (range 6)
      (Utilities|Array|SetArrayElem (Variables|Default|GetOn) i false))
    (Variables|Default|SetDemoT (Variables|Default|GetT))
    (Variables|Default|SetDemoPrev -0.001)
    (Development|PrintString "PANEL6 demo7: demostracion (una vez)" :bPrintToScreen false)))

;;@ SetSlots
;; Los colores de la paleta de muestra = los de la paleta REAL del nivel (SlotColorA / SlotColorB de la instancia de
;; BP_TBDirector_NC), no los del CDO. Llamar ANTES de PanelDemo(7): Demo7 lee SlotA al crear la paleta.
;; Parametros: A y B, arreglos de LinearColor (mismo tipo que SlotA / SlotB).
(fn SetSlots (A B)
  (Variables|Default|SetSlotA A)
  (Variables|Default|SetSlotB B))

;; =========================================================================== BP_StageSurrounding_V6_SC
;; Variables nuevas: Z-Estado LabN (int) · A-Autor bYes (bool true, para cablear un true a PanelLabel), LabGap 0.8 (float).
;; Cirugias (2): en StageIntro, el nodo CallFunction|SSuPanelUp se reemplaza por CallFunction|SSuPanelUpC1;
;;               en SSuMech, el nodo CallFunction|SSuTut se reemplaza por CallFunction|SSuTutC1.

;;@ SSuPanelUpC1
;; = SSuPanelUp + SetSlots antes de la maqueta.
(fn SSuPanelUpC1 ()
  (Variables|Z-Estado|SetLabN 0)
  (Variables|Z-Estado|SetPanel (Game|SpawnActorfromClass "/Game/SoulCharger/ObraV6/Blueprints/BP_InstrPanel_V6_SC.BP_InstrPanel_V6_SC_C" (Math|Transform|MakeTransform :Location (Camera|GetCameraLocation (Game|GetPlayerCameraManager 0))) "AlwaysSpawn"))
  (Utilities|IsValid (Variables|Z-Estado|GetPanel)
    (:"Is Valid"
      (Class|BPInstrPanelV6SC|PanelOpen :self (Variables|Z-Estado|GetPanel) :TitleKey (Variables|A-Autor|GetTitleS) :Steps (Variables|A-Autor|GetSteps))
      (Class|BPInstrPanelV6SC|PanelLine :self (Variables|Z-Estado|GetPanel) :LineKey (Variables|A-Autor|GetLineS))
      (Class|BPInstrPanelV6SC|SetSlots :self (Variables|Z-Estado|GetPanel) :A (Class|BPTBDirectorNC|GetSlotColorA (Variables|Z-Estado|GetTB)) :B (Class|BPTBDirectorNC|GetSlotColorB (Variables|Z-Estado|GetTB)))
      (Class|BPInstrPanelV6SC|PanelDemo :self (Variables|Z-Estado|GetPanel) :Demo (Variables|A-Autor|GetDemoId)))))

;;@ SSuTutC1
;; GUION §9 S2-S6 con las etiquetas y la demostracion que el guion ya pedia y SSuTut no hacia:
;;   Surr_Tut[0] V6_51 · [1] V6_52 + linea "choose" + etiquetas 0,1,2 (Color, Brush, Size) en cascada cada LabGap s ·
;;   [2] V6_53 + etiquetas 3,4 (Undo, Redo) · [3] V6_54 + linea "draw" + Demo7Play (las etiquetas se van, UN trazo de 7,8 s) ·
;;   [4] bInstrReady (el director llama StageBegin -> SSuPanelDown -> PanelClose: el trazo se des-dibuja y se destruye).
;; Las etiquetas se encienden de a una por cuadro: LabN cuenta las ya encendidas (tope 3 en el paso 2, 5 en el paso 3).
(fn SSuTutC1 ()
  (bind pt (Variables|Z-Estado|GetPT))
  (if (and (== (Variables|Z-Estado|GetStep) 0) (>= pt (Utilities|Array|Get(acopy) (Variables|C-Partitura|GetSurrTut) 0)))
    (Variables|Z-Estado|SetStep 1)
    (CallFunction|SSuSay :Clip (Variables|A-Autor|GetVoInstr)))
  (if (and (== (Variables|Z-Estado|GetStep) 1) (>= pt (Utilities|Array|Get(acopy) (Variables|C-Partitura|GetSurrTut) 1)))
    (Variables|Z-Estado|SetStep 2)
    (CallFunction|SSuSay :Clip (Variables|A-Autor|GetVo52))
    (CallFunction|SSuLine :Key (Variables|A-Autor|GetLineChoose)))
  (if (and (== (Variables|Z-Estado|GetStep) 2) (and (< (Variables|Z-Estado|GetLabN) 3) (>= pt (+ (Utilities|Array|Get(acopy) (Variables|C-Partitura|GetSurrTut) 1) (* (Variables|A-Autor|GetLabGap) (Math|Conversions|ToFloat(Integer) (Variables|Z-Estado|GetLabN)))))))
    (CallFunction|SSuLab))
  (if (and (== (Variables|Z-Estado|GetStep) 2) (>= pt (Utilities|Array|Get(acopy) (Variables|C-Partitura|GetSurrTut) 2)))
    (Variables|Z-Estado|SetStep 3)
    (CallFunction|SSuSay :Clip (Variables|A-Autor|GetVo53)))
  (if (and (== (Variables|Z-Estado|GetStep) 3) (and (< (Variables|Z-Estado|GetLabN) 5) (>= pt (+ (Utilities|Array|Get(acopy) (Variables|C-Partitura|GetSurrTut) 2) (* (Variables|A-Autor|GetLabGap) (Math|Conversions|ToFloat(Integer) (- (Variables|Z-Estado|GetLabN) 3)))))))
    (CallFunction|SSuLab))
  (if (and (== (Variables|Z-Estado|GetStep) 3) (>= pt (Utilities|Array|Get(acopy) (Variables|C-Partitura|GetSurrTut) 3)))
    (Variables|Z-Estado|SetStep 4)
    (CallFunction|SSuSay :Clip (Variables|A-Autor|GetVo54))
    (CallFunction|SSuLine :Key (Variables|A-Autor|GetLineDraw))
    (CallFunction|SSuDemo))
  (if (and (== (Variables|Z-Estado|GetStep) 4) (>= pt (Utilities|Array|Get(acopy) (Variables|C-Partitura|GetSurrTut) 4)))
    (Variables|Z-Estado|SetStep 5)
    (Variables|0-Contrato|SetInstrReady true)
    (Development|PrintString "V6 StageSurrounding: fin del tutorial: bInstrReady" :bPrintToScreen false)))

;;@ SSuLab
;; enciende la etiqueta LabN del panel y avanza el contador (una funcion por IsValid)
(fn SSuLab ()
  (Variables|Z-Estado|SetLabN (+ (Variables|Z-Estado|GetLabN) 1))
  (Utilities|IsValid (Variables|Z-Estado|GetPanel)
    (:"Is Valid"
      (Class|BPInstrPanelV6SC|PanelLabel :self (Variables|Z-Estado|GetPanel) :Lab (- (Variables|Z-Estado|GetLabN) 1) :bOn (Variables|A-Autor|GetYes)))))

;;@ SSuLine
(fn SSuLine (Key)
  (Utilities|IsValid (Variables|Z-Estado|GetPanel)
    (:"Is Valid"
      (Class|BPInstrPanelV6SC|PanelLine :self (Variables|Z-Estado|GetPanel) :LineKey Key))))

;;@ SSuDemo
(fn SSuDemo ()
  (Utilities|IsValid (Variables|Z-Estado|GetPanel)
    (:"Is Valid"
      (Class|BPInstrPanelV6SC|Demo7Play (Variables|Z-Estado|GetPanel)))))
