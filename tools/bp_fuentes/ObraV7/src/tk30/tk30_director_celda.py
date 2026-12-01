# tk30_director_celda.py (INT, TK-30 P4): el director V7 carga la celda nueva en K=3. L_SoulCharger_V7 abierto, sin PIE, < 60 s.
# Reemplaza V7_Attracting -> V7_AttractingHang SOLO donde aparece (instancia y/o CDO; TK-01), y StartLoc[3]/StartYaw[3] solo si
# P0 dio otra pose de arranque (NUEVO_LOC/NUEVO_YAW != None). Relee y guarda con rutas explicitas. Vuelta atras: out/tk30_director.json.
import json
OT='editor_toolset.toolsets.object.ObjectTools.'
AS='editor_toolset.toolsets.asset.AssetTools.'
BT='editor_toolset.toolsets.blueprint.BlueprintTools.'
SC='editor_toolset.toolsets.scene.SceneTools.'
EA='EditorToolset.EditorAppToolset.'
INST='/Game/SoulCharger/ObraV7/L_SoulCharger_V7.L_SoulCharger_V7:PersistentLevel.BP_ObraV7_SC_C_0'
CDO='/Game/SoulCharger/ObraV7/Blueprints/BP_ObraV7_SC.Default__BP_ObraV7_SC_C'
VIEJA='V7_Attracting'
NUEVA='V7_AttractingHang'
NUEVO_LOC=None
SOLO='inst'   # Regla 4: un asset por script. 'inst' = L_SoulCharger_V7 (instancia); 'cdo' = BP_ObraV7_SC (otra llamada)
NUEVO_YAW=None
def leer(ref,p):
    r=execute_tool(OT+'get_properties',json.dumps({'instance':{'refPath':ref},'properties':[p]}))['returnValue']
    r=json.loads(r) if isinstance(r,str) else r
    return r[p] if isinstance(r,dict) and p in r else None
def cambiar(v):
    s=json.dumps(v)
    if VIEJA not in s: return None
    s=s.replace(VIEJA+'.'+VIEJA,NUEVA+'.'+NUEVA).replace('/'+VIEJA+'"','/'+NUEVA+'"').replace('"'+VIEJA+'"','"'+NUEVA+'"')
    s=s.replace('/'+VIEJA+'.','/'+NUEVA+'.')
    return json.loads(s)
def _run():
    out={'cambios':[]}
    try:
        cur=execute_tool(SC+'get_current_level','{}')['returnValue']
        if 'L_SoulCharger_V7' not in str(cur) or execute_tool(EA+'IsPIERunning','{}')['returnValue'] is not False:
            return {'err':'no esta L_SoulCharger_V7 o hay PIE'}
        if not execute_tool(AS+'exists',json.dumps({'path':'/Game/SoulCharger/ObraV7/Maps/'+NUEVA}))['returnValue']:
            return {'err':'falta la celda nueva (P1)'}
        guardar=[]
        for nom,ref in [x for x in [('inst',INST),('cdo',CDO)] if x[0]==SOLO]:
            for p in ['LevelPaths','LevelNames']:
                v=leer(ref,p)
                n=cambiar(v) if v is not None else None
                if n is not None and n!=v:
                    execute_tool(OT+'set_properties',json.dumps({'instance':{'refPath':ref},'values':json.dumps({p:n})}))
                    out['cambios'].append([nom,p,json.dumps(leer(ref,p))[:300]])
                    guardar.append(nom)
            if nom=='inst' and NUEVO_LOC is not None:
                loc=leer(ref,'StartLoc'); yaw=leer(ref,'StartYaw')
                if isinstance(loc,list) and len(loc)>3: loc[3]=NUEVO_LOC
                if isinstance(yaw,list) and len(yaw)>3 and NUEVO_YAW is not None: yaw[3]=NUEVO_YAW
                execute_tool(OT+'set_properties',json.dumps({'instance':{'refPath':ref},'values':json.dumps({'StartLoc':loc,'StartYaw':yaw})}))
                out['cambios'].append([nom,'StartLoc/Yaw[3]',json.dumps([leer(ref,'StartLoc'),leer(ref,'StartYaw')])[:300]])
                guardar.append(nom)
        paths=[]
        if 'inst' in guardar: paths.append('/Game/SoulCharger/ObraV7/L_SoulCharger_V7')
        if 'cdo' in guardar:
            execute_tool(BT+'compile_blueprint',json.dumps({'blueprint':{'refPath':'/Game/SoulCharger/ObraV7/Blueprints/BP_ObraV7_SC.BP_ObraV7_SC'}}))
            paths.append('/Game/SoulCharger/ObraV7/Blueprints/BP_ObraV7_SC')
        if paths: out['saved']=execute_tool(AS+'save_assets',json.dumps({'asset_paths':paths}))['returnValue']
        out['guardados']=paths
    except BaseException as e:
        out['err']=str(e)[:300]
    return out

def run():
    # Regla 4 (crash 15:57): el return lleva solo claves de texto y valores simples (lo anidado va como texto JSON).
    try:
        r=_run()
    except BaseException as e:
        r={'fatal':str(e)[:300]}
    if not isinstance(r,dict): r={'r':str(r)}
    o={}
    for k,v in r.items():
        o[str(k)]=v if isinstance(v,(str,int,float,bool)) else ('' if v is None else json.dumps(v,default=str)[:3000])
    return o
