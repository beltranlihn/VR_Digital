import json
BP='/Game/SoulCharger/ObraV7/Blueprints/BP_GaleriaHall4_SC.BP_GaleriaHall4_SC'
G='/Game/SoulCharger/ObraV7/Blueprints/BP_GaleriaHall4_SC.BP_GaleriaHall4_SC_C:'
CODE="(fn H4Llegada (Dt)\n  (if (Variables|Llegada|GetLlegadaAlPlay)\n    (if (== (Variables|Default|GetLlFase) 0)\n      (Variables|Default|SetVeloA 1.0)\n      (Utilities|IsValid (Game|GetPlayerPawn 0)\n        (:\"Is Valid\"\n          (Utilities|IsValid (Variables|Llegada|GetPuntoInicio)\n            (:\"Is Valid\"\n              (Utilities|IsValid (Variables|Llegada|GetPuntoParada)\n                (:\"Is Valid\"\n                  (Utilities|IsValid (Variables|Llegada|GetPuntoAsiento)\n                    (:\"Is Valid\"\n                      (Variables|Default|SetLlPawn (Game|GetPlayerPawn 0))\n                      (bind _p (Transformation|GetActorLocation :self (Variables|Default|GetLlPawn)))\n                      (Variables|Default|SetLlC (Math|Vector|MakeVector (.x (Transformation|GetActorLocation :self (Variables|Llegada|GetPuntoAsiento))) (.y (Transformation|GetActorLocation :self (Variables|Llegada|GetPuntoAsiento))) (.z _p)))\n                      (Variables|Default|SetLlA (Math|Vector|MakeVector (.x (Transformation|GetActorLocation :self (Variables|Llegada|GetPuntoInicio))) (.y (Transformation|GetActorLocation :self (Variables|Llegada|GetPuntoInicio))) (.z _p)))\n                      (Variables|Default|SetLlB (Math|Vector|MakeVector (.x (Transformation|GetActorLocation :self (Variables|Llegada|GetPuntoParada))) (.y (Transformation|GetActorLocation :self (Variables|Llegada|GetPuntoParada))) (.z _p)))\n                      (Transformation|SetActorLocation :self (Variables|Default|GetLlPawn) :NewLocation (Variables|Default|GetLlA) :bSweep false :bTeleport true)\n                      (Variables|Default|SetLlT 0.0)\n                      (Variables|Default|SetPuertaMeta 0.0)\n                      (Variables|Default|SetLlFase 1)\n                    )\n                    (:\"Is Not Valid\"))\n                )\n                (:\"Is Not Valid\"))\n            )\n            (:\"Is Not Valid\"))\n        )\n        (:\"Is Not Valid\")))\n    (if (== (Variables|Default|GetLlFase) 1)\n      (Variables|Default|SetLlT (+ (Variables|Default|GetLlT) Dt))\n      (bind _d1 (Math|Float|Max(Float) (Variables|Llegada|GetLlegadaViaje) 0.1))\n      (bind _u1 (Math|Float|Clamp(Float) (/ (Variables|Default|GetLlT) _d1) :Min 0.0 :Max 1.0))\n      (bind _a1 (Math|Float|Clamp(Float) (/ (Variables|Llegada|GetLlegadaAcel) _d1) :Min 0.01 :Max 0.45))\n      (bind _b1 (Math|Float|Clamp(Float) (/ (Variables|Llegada|GetLlegadaFreno) _d1) :Min 0.01 :Max 0.45))\n      (bind _v1 (/ 1.0 (- 1.0 (* 0.5 (+ _a1 _b1)))))\n      (bind _q1 (- 1.0 _u1))\n      (bind _s1 (select (< _u1 _a1) (/ (* _v1 (* _u1 _u1)) (* 2.0 _a1)) (select (> _u1 (- 1.0 _b1)) (- 1.0 (/ (* _v1 (* _q1 _q1)) (* 2.0 _b1))) (* _v1 (- _u1 (* 0.5 _a1))))))\n      (bind _A1 (Variables|Default|GetLlA))\n      (bind _B1 (Variables|Default|GetLlB))\n      (Transformation|SetActorLocation :self (Variables|Default|GetLlPawn) :NewLocation (Math|Vector|MakeVector (+ (.x _A1) (* (- (.x _B1) (.x _A1)) _s1)) (+ (.y _A1) (* (- (.y _B1) (.y _A1)) _s1)) (+ (.z _A1) (* (- (.z _B1) (.z _A1)) _s1))) :bSweep false :bTeleport true)\n      (Variables|Default|SetVeloA (- 1.0 (Math|Float|Clamp(Float) (/ (- (Variables|Default|GetLlT) (Variables|Llegada|GetLlegadaNegro)) (Math|Float|Max(Float) (Variables|Llegada|GetLlegadaFundido) 0.1)) :Min 0.0 :Max 1.0)))\n      (if (>= (Variables|Default|GetLlT) (Variables|Llegada|GetLlegadaViaje)) (Variables|Default|SetLlT 0.0) (Variables|Default|SetLlFase 2) (Variables|Default|SetVeloA 0.0) (CameraFades|StopCameraFade :self (Game|GetPlayerCameraManager 0))))\n    (if (== (Variables|Default|GetLlFase) 2)\n      (Variables|Default|SetLlT (+ (Variables|Default|GetLlT) Dt))\n      (if (>= (Variables|Default|GetLlT) (Variables|Llegada|GetLlegadaPuerta)) (Variables|Default|SetPuertaMeta 1.0))\n      (if (>= (Variables|Default|GetLlT) (+ (Variables|Llegada|GetLlegadaPuerta) (Variables|Llegada|GetLlegadaPausa))) (Variables|Default|SetLlT 0.0) (Variables|Default|SetLlFase 3)))\n    (if (== (Variables|Default|GetLlFase) 3)\n      (Variables|Default|SetLlT (+ (Variables|Default|GetLlT) Dt))\n      (bind _d3 (Math|Float|Max(Float) (Variables|Llegada|GetLlegadaEntrar) 0.1))\n      (bind _u3 (Math|Float|Clamp(Float) (/ (Variables|Default|GetLlT) _d3) :Min 0.0 :Max 1.0))\n      (bind _a3 (Math|Float|Clamp(Float) (/ (Variables|Llegada|GetLlegadaAcel) _d3) :Min 0.01 :Max 0.45))\n      (bind _b3 (Math|Float|Clamp(Float) (/ (Variables|Llegada|GetLlegadaFreno) _d3) :Min 0.01 :Max 0.45))\n      (bind _v3 (/ 1.0 (- 1.0 (* 0.5 (+ _a3 _b3)))))\n      (bind _q3 (- 1.0 _u3))\n      (bind _s3 (select (< _u3 _a3) (/ (* _v3 (* _u3 _u3)) (* 2.0 _a3)) (select (> _u3 (- 1.0 _b3)) (- 1.0 (/ (* _v3 (* _q3 _q3)) (* 2.0 _b3))) (* _v3 (- _u3 (* 0.5 _a3))))))\n      (bind _A3 (Variables|Default|GetLlB))\n      (bind _B3 (Variables|Default|GetLlC))\n      (Transformation|SetActorLocation :self (Variables|Default|GetLlPawn) :NewLocation (Math|Vector|MakeVector (+ (.x _A3) (* (- (.x _B3) (.x _A3)) _s3)) (+ (.y _A3) (* (- (.y _B3) (.y _A3)) _s3)) (+ (.z _A3) (* (- (.z _B3) (.z _A3)) _s3))) :bSweep false :bTeleport true)\n      (if (>= (Variables|Default|GetLlT) (Variables|Llegada|GetLlegadaEntrar)) (Variables|Default|SetLlFase 4) (Variables|Default|SetPuertaMeta 0.0)))\n    (bind _e (Math|Float|FInterpEaseInOut 0.0 1.0 (Variables|Default|GetVeloA) 2.0))\n    (if (< (Variables|Default|GetLlFase) 2) (CameraFades|SetManualCameraFade :self (Game|GetPlayerCameraManager 0) :InFadeAmount _e :Color (Utilities|Struct|MakeLinearColor 0.0 0.0 0.0 1.0) :bInFadeAudio false))))"
def T(n,a):
    return execute_tool(n, json.dumps(a))
def run():
    out={'err':[]}
    try:
        gr={'refPath':BP+':H4Llegada'}
        allv=T('editor_toolset.toolsets.blueprint.BlueprintTools.find_nodes',{'graph':gr,'title':''})['returnValue']
        ent=T('editor_toolset.toolsets.blueprint.BlueprintTools.find_nodes',{'graph':gr,'title':'','entry_points_only':True})['returnValue']
        keep=set(e['refPath'] for e in ent)
        for x in allv:
            if x['refPath'] not in keep:
                T('editor_toolset.toolsets.blueprint.BlueprintTools.delete_node',{'node':x})
        T('editor_toolset.toolsets.blueprint.BlueprintTools.write_graph_dsl',{'graph':gr,'code':CODE})
        out['nodos']=len(T('editor_toolset.toolsets.blueprint.BlueprintTools.find_nodes',{'graph':gr,'title':''})['returnValue'])
        T('editor_toolset.toolsets.blueprint.BlueprintTools.compile_blueprint',{'blueprint':BP})
    except BaseException as e:
        out['err'].append('dsl: '+str(e)[:400])
        return out
    comps=json.dumps(T('editor_toolset.toolsets.actor.ActorTools.get_components',{'actor':{'refPath':'/Game/SoulCharger/ObraV7/Blueprints/BP_GaleriaHall4_SC.Default__BP_GaleriaHall4_SC_C'}}))
    for c in ['Velo','Llegada_Inicio','Llegada_Parada','Llegada_Asiento']:
        if c+'_GEN' in comps:
            try:
                T('editor_toolset.toolsets.actor.ActorTools.remove_component',{'component':{'refPath':G+c+'_GEN_VARIABLE'}})
                out[c]='quitado'
            except BaseException as e:
                out['err'].append(c+': '+str(e)[:200])
    have=json.dumps(T('editor_toolset.toolsets.blueprint.BlueprintTools.list_variables',{'blueprint':BP}))
    for v in ['LlegadaDesde','LlegadaUmbral']:
        if ('"'+v+'"') in have:
            try:
                T('editor_toolset.toolsets.blueprint.BlueprintTools.remove_variable',{'blueprint':BP,'name':v})
                out[v]='quitada'
            except BaseException as e:
                out['err'].append(v+': '+str(e)[:200])
    try:
        T('editor_toolset.toolsets.blueprint.BlueprintTools.compile_blueprint',{'blueprint':BP})
        out['comps']=[c['refPath'].split(':')[-1] for c in T('editor_toolset.toolsets.actor.ActorTools.get_components',{'actor':{'refPath':'/Game/SoulCharger/ObraV7/Blueprints/BP_GaleriaHall4_SC.Default__BP_GaleriaHall4_SC_C'}})['returnValue']]
        out['n']=len(T('editor_toolset.toolsets.scene.SceneTools.find_actors',{'name':'','tag':'','collision_channels':[]})['returnValue'])
    except BaseException as e:
        out['err'].append('fin: '+str(e)[:300])
    return out
