; BP_ChargeSoulV7_SC (hija de solo datos de BP_ChargeSoul_SC, MAT V7-206 parte B). Unica responsabilidad: la malla de la ameba
; usa la MI V7. El nodo Parent: ConstructionScript ejecuta el CS del padre (vacio) antes del SetMaterial.
; Un solo escritor del material: esta clase, en su construccion (tambien cuando el ChildActor se recrea en runtime).
; Los colores del alma los sigue escribiendo BP_Obra_SC.ApplySoulLook con Set*ParameterValueOnMaterials (mismos nombres).
(fn ConstructionScript ()
  (Rendering|Material|SetMaterial (Variables|Default|GetBody) 0 "/Game/SoulCharger/ObraV7/Materials/ProtoSoul/MI_ChargeSoulV7_SC.MI_ChargeSoulV7_SC"))
