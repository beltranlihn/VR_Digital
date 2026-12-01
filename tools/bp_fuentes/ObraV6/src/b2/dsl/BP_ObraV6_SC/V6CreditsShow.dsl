(fn V6CreditsShow ()
  ;; CreditsShow de la Obra: BP_Credits_SC (en el persistente) a la altura de la cabeza y se muestra.
  ;; VERIFICAR: el nombre de la funcion que lo muestra (el read de la Obra la rotula Class|BPSaveMelodySC|Show: colision de
  ;; nombres; la real es BP_Credits_SC.Show). El tracker BP_Credits.md (version vieja) habla de ShowCredits/HideCredits.
  (bind _c (Actor|GetActorOfClass "/Game/SoulCharger/Obra/Blueprints/BP_Credits_SC.BP_Credits_SC_C"))
  (Utilities|IsValid _c
    (:"Is Valid"
      (Transformation|SetActorLocation _c (+ (Transformation|GetActorLocation _c) (Math|Vector|MakeVector 0.0 0.0 (- (.z (Camera|GetCameraLocation (Game|GetPlayerCameraManager 0))) (+ (.z (Transformation|GetActorLocation (Game|GetPlayerPawn 0))) (Variables|A-Autor|GetEyeRef))))) false true)
      (Class|BPCreditsSC|Show _c)
      (Development|PrintString "V6: constelacion y creditos" :bPrintToScreen false))))
