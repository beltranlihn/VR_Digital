# tk51_bp.py (INT, TK-51d P3). BP_MindClaro_SC (Actor) en /Game/SoulCharger/ObraV7/Blueprints. UNA fase por llamada, siempre
# el MISMO asset (regla 4), idempotente (corre dos veces), sin PIE, < 60 s, Test_QuestCtrl abierto (estructura de BP: gotcha 402).
#  'crear'  : el BP vacio (si no existe) y guardarlo. NADA mas en esta llamada (crash 15:57: crear y tocar en el mismo script).
#  'comps'  : en el CDO: Near/NearBack/Floor/Mid/Drops/Far/Shell (StaticMesh MindClaro, material M_MindClaro_SC, BoundsScale 1,2,
#             sin colision, sin sombra), Sky (/Engine/BasicShapes/Sphere x300, M_MindClaroSky_SC) y AmebaSlot (Scene, (230,0,-12),
#             escala 0,14, para la tanda 2). Compila y guarda.
#  'vars'   : perillas por categoria con los defaults del LEEME §5 (solo las que el BP usa: MAT escribe el resto en su material)
#             + el estado Z-Estado. Compila, escribe los defaults en el CDO, relee, guarda.
#  'grafos' : MCBoot, MCRand, MCTick, MCWrite, MCWriteMasas, MCWriteSky, MCMotes (src/tk51/dsl/). Vacia y escribe cada uno. Compila, guarda.
#  'eventos': BeginPlay -> MCBoot ; Tick -> MCTick(Dt). Compila, relee el EventGraph, guarda.
#  'sonda'  : (antes de 'grafos') find_node_types de CreateDynamicMaterialInstance (la de la libreria, con Parent) y de Draw
#             Material to Render Target: confirma los ids de SUBS. No escribe nada que quede (grafo temporal borrado).
# AMEBA (tanda 2, director 00:4x, LEEME §9.5): componentes Ameba (SM_Ameba_SC + M_Ameba_SC) y AmebaMotes (SM_AmebaMotes_SC +
# M_AmebaMotes_SC) en cabeza + (230, 0, -12), rotacion 0, ESCALA 1 (el tamano es ScaleCm 14 en los materiales), Bounds Scale 3.
# La misma Act del entorno; ShapeClock += dt*Tempo (1,7) desde 40; cada cuadro: MID de M_AmebaSkeleton_SC (Activity, ShapeClock,
# RowFlip) -> Draw Material to Render Target (RT_AmebaSkeleton_SC 89x15); motas: Clock = ShapeClock. Nombres exactos: MAT (SUBS).
# Contrato con MAT (director 00:3x): el BP escribe en los DOS MID cada cuadro AdvanceCm, Ph (f1,f2,f3,sway), y SwellAmt, PulseAmt,
# GlowAmt, HazeGlow, FogDistCm ya con la actividad; en el cielo solo GlowAmt y HazeGlow. Un solo escritor por parametro.
import json
FASE='crear'
MOTES_SET=None      # del P0 de las motas: p.ej. 'Class|BPFluidMediumSC|SetMoteOpacity' ; None = MCMotes queda vacio
MOTES_PIN=None      # p.ej. ':MoteOpacity'
SUBS={'__CDMI_LIB__':'Rendering|Material|CreateDynamicMaterialInstance','__DRAW_RT__':'Rendering|DrawMaterialtoRenderTarget',
      '__P_ACT__':'Activity','__P_CLOCK__':'ShapeClock','__P_FLIP__':'RowFlip','__P_MOTES_CLOCK__':'Clock'}   # MAT confirma los nombres
RT='/Game/SoulCharger/ObraV7/Materials/MindClaro/RT_AmebaSkeleton_SC.RT_AmebaSkeleton_SC'   # MAT lo crea (89x15 RGBA32f)
MA='/Game/SoulCharger/ObraV7/Materials/MindClaro/'
BT='editor_toolset.toolsets.blueprint.BlueprintTools.'
AS='editor_toolset.toolsets.asset.AssetTools.'
OT='editor_toolset.toolsets.object.ObjectTools.'
AT='editor_toolset.toolsets.actor.ActorTools.'
SC='editor_toolset.toolsets.scene.SceneTools.'
EA='EditorToolset.EditorAppToolset.'
SRC='C:/Users/beltr/Desktop/Alma Digital Studio/Projects/VR Unreal/VR_Test/Saved/ClaudeScripts/ObraV7/src/tk51/dsl/'
F='/Game/SoulCharger/ObraV7/Blueprints'
N='BP_MindClaro_SC'
BPR=F+'/'+N+'.'+N
ML='/Game/SoulCharger/ObraV7/Modelos/MindClaro/'
MAT='/Game/SoulCharger/ObraV7/Materials/MindClaro/M_MindClaro_SC.M_MindClaro_SC'
MATS='/Game/SoulCharger/ObraV7/Materials/MindClaro/M_MindClaroSky_SC.M_MindClaroSky_SC'
CAPAS=['Near','NearBack','Floor','Mid','Drops','Far','Shell']
FLUID='/Game/SoulCharger/Mechanics/Mind/Blueprints/BP_FluidMedium_SC.BP_FluidMedium_SC_C'
def col(r,g,b): return {'r':r,'g':g,'b':b,'a':1.0}
# (nombre, tipo, categoria, default, instance editable)
VARS=[('SwellAmt','float','4-Movimiento',1.5,True),('SwellSpeed','float','4-Movimiento',1.0,True),('SwaySpeed','float','4-Movimiento',1.0,True),
      ('AdvanceSpeed','float','5-Avance',70.0,True),('PulseAmt','float','5-Avance',0.6,True),
      ('HazeGlow','LinearColor','3-Bruma',col(0.4735,0.3095,0.5089),True),('FogDistCm','float','3-Bruma',3400.0,True),('GlowAmt','float','3-Bruma',0.9,True),
      ('ActAdvance','float','6-Actividad',0.5,True),('ActGlow','float','6-Actividad',0.35,True),('ActFog','float','6-Actividad',0.3,True),
      ('ActSwell','float','6-Actividad',0.5,True),('ActPulse','float','6-Actividad',0.7,True),('ActMotes','float','6-Actividad',0.5,True),
      ('Activity','float','6-Actividad',0.5,True),('RandomSignal','bool','6-Actividad',False,True),('Smooth','float','6-Actividad',1.6,True),
      ('RandMin','float','6-Actividad',2.0,True),('RandMax','float','6-Actividad',6.5,True),
      ('MotesBase','float','7-Motas',1.0,True),
      ('Tempo','float','8-Ameba',1.7,True),('RowFlip','bool','8-Ameba',False,True),('ShapeClockStart','float','8-Ameba',40.0,True),
      ('ShapeClock','float','Z-Estado',40.0,False),
      ('AdvanceCm','float','Z-Estado',0.0,False),('PhA','float','Z-Estado',0.0,False),('PhB','float','Z-Estado',0.0,False),('PhC','float','Z-Estado',0.0,False),
      ('PhD','float','Z-Estado',0.0,False),('Act','float','Z-Estado',0.5,False),('ActV','float','Z-Estado',0.0,False),('Target','float','Z-Estado',0.5,False),
      ('Ca','float','Z-Estado',0.0,False),('Clock','float','Z-Estado',0.0,False),('NextRand','float','Z-Estado',0.0,False)]
OBJS=[('MIDMasas','/Script/Engine.MaterialInstanceDynamic','Z-Estado',False),('MIDSky','/Script/Engine.MaterialInstanceDynamic','Z-Estado',False),
      ('Motes',FLUID,'7-Motas',True),('MIDSkel','/Script/Engine.MaterialInstanceDynamic','Z-Estado',False),
      ('MIDAmebaMotes','/Script/Engine.MaterialInstanceDynamic','Z-Estado',False),('SkelRT','/Script/Engine.TextureRenderTarget2D','8-Ameba',True)]
FUNCS=[('MCBoot',[]),('MCRand',[]),('MCTick',[('Dt','float')]),('MCWrite',[]),('MCWriteMasas',[]),('MCWriteSky',[]),('MCMotes',[]),
       ('MCAmebaBoot',[]),('MCAmeba',[('Dt','float')]),('MCAmebaMotes',[]),('MCAmebaSkel',[])]
LOG=[]
def T(n,p):
    try:
        return True, execute_tool(n, json.dumps(p))['returnValue']
    except BaseException as e:
        LOG.append(n.split('.')[-1]+' :: '+str(e)[:200]); return False, None
def rp(x): return x['refPath'] if isinstance(x,dict) and 'refPath' in x else str(x)
def txt(t): return t if isinstance(t,str) else (t['content'] if isinstance(t,dict) and 'content' in t else None)
def compilar():
    n=len(LOG); T(BT+'compile_blueprint',{'blueprint':{'refPath':BPR}}); return len(LOG)==n
def guardar(): return T(AS+'save_assets',{'asset_paths':[F+'/'+N]})[0]
def vaciar(G):
    ok,ns=T(BT+'find_nodes',{'graph':G,'title':''}); k=0
    for n in (ns or []):
        if 'FunctionEntry' in rp(n): continue
        if T(BT+'delete_node',{'node':n})[0]: k+=1
    return k
def pins(n):
    ok,i=T(BT+'get_node_infos',{'nodes':[n]})
    return i[0] if ok and i else {'input_pins':[],'output_pins':[]}
def _run():
    out={'fase':FASE}
    ok,cur=T(SC+'get_current_level',{}); ok,pie=T(EA+'IsPIERunning',{})
    if 'Test_QuestCtrl' not in str(cur) or pie is not False: return {'err':'no neutro o PIE'}
    ok,ex=T(AS+'exists',{'path':F+'/'+N})
    B={'refPath':BPR}
    if FASE=='crear':
        if ex: return {'ya':'existe (idempotente)'}
        out['create']=T(BT+'create',{'folder_path':F,'asset_name':N,'asset_type':{'refPath':'/Script/Engine.Actor'}})[0]
        out['saved']=guardar()
        return out
    if not ex: return {'err':'falta crear el BP (fase crear)'}
    if FASE=='comps':
        ok,cdo=T(BT+'get_default_object',{'blueprint':B}); cdor=rp(cdo)
        ok,comps=T(AT+'get_components',{'actor':{'refPath':cdor}})
        have=set([rp(c).split(':')[-1].split('.')[-1].replace('_GEN_VARIABLE','') for c in (comps or [])])
        plan=[(c,'/Script/Engine.StaticMeshComponent',ML+'SM_MindClaro_'+c+'_SC.SM_MindClaro_'+c+'_SC',MAT,(0,0,0),(1,1,1)) for c in CAPAS]
        plan+=[('Sky','/Script/Engine.StaticMeshComponent','/Engine/BasicShapes/Sphere.Sphere',MATS,(0,0,0),(300,300,300)),
               ('Ameba','/Script/Engine.StaticMeshComponent',ML+'SM_Ameba_SC.SM_Ameba_SC',MA+'M_Ameba_SC.M_Ameba_SC',(230,0,-12),(1,1,1)),
               ('AmebaMotes','/Script/Engine.StaticMeshComponent',ML+'SM_AmebaMotes_SC.SM_AmebaMotes_SC',MA+'M_AmebaMotes_SC.M_AmebaMotes_SC',(230,0,-12),(1,1,1))]
        nuevos=[]
        for name,ty,mesh,mat,loc,sc in plan:
            if name in have: continue
            ok,r=T(AT+'add_component',{'owner':{'refPath':cdor},'component_type':{'refPath':ty},'name':name})
            if not ok: continue
            ref=rp(r); nuevos.append(name)
            vals={'relativeLocation':'(X=%f,Y=%f,Z=%f)'%loc,'relativeScale3D':'(X=%f,Y=%f,Z=%f)'%sc}
            if mesh:
                vals['StaticMesh']={'refPath':mesh}; vals['CastShadow']=False; vals['OverrideMaterials']=[{'refPath':mat}]
                vals['BoundsScale']=1.0 if name=='Sky' else (3.0 if name.startswith('Ameba') else 1.2)
            T(OT+'set_properties',{'instance':{'refPath':ref},'values':json.dumps(vals)})
            if mesh: T(OT+'set_properties',{'instance':{'refPath':ref},'values':json.dumps({'BodyInstance':{'collisionEnabled':'NoCollision','collisionProfileName':'NoCollision'}})})
        out['nuevos']=nuevos
        out['compile']=compilar()
        if out['compile']: out['saved']=guardar()
    elif FASE=='vars':
        ok,vs=T(BT+'list_variables',{'blueprint':B}); have=json.dumps(vs)
        for n,ty,cat,d,ie in VARS:
            if '"'+n+'"' not in have: T(BT+'add_variable',{'blueprint':B,'name':n,'type_name':ty})
        for n,cls,cat,ie in OBJS:
            if '"'+n+'"' not in have: T(BT+'add_object_variable',{'blueprint':B,'name':n,'object_class':cls})
        compilar()
        for n,ty,cat,d,ie in VARS:
            T(BT+'set_variable_category',{'blueprint':B,'variable_name':n,'category':cat})
            T(BT+'set_variable_instance_editable',{'blueprint':B,'variable_name':n,'instance_editable':ie})
        for n,cls,cat,ie in OBJS:
            T(BT+'set_variable_category',{'blueprint':B,'variable_name':n,'category':cat})
            T(BT+'set_variable_instance_editable',{'blueprint':B,'variable_name':n,'instance_editable':ie})
        compilar()
        ok,cdo=T(BT+'get_default_object',{'blueprint':B}); cdor=rp(cdo)
        fallas=[]
        for n,ty,cat,d,ie in VARS:
            if not T(OT+'set_properties',{'instance':{'refPath':cdor},'values':json.dumps({n:d})})[0]: fallas.append(n)
        if not T(OT+'set_properties',{'instance':{'refPath':cdor},'values':json.dumps({'SkelRT':{'refPath':RT}})})[0]: fallas.append('SkelRT (falta el RT de MAT?)')
        out['fallas_default']=fallas
        ok,rb=T(OT+'get_properties',{'instance':{'refPath':cdor},'properties':['AdvanceSpeed','HazeGlow','Smooth','ActPulse']}); out['rb']=rb
        out['compile']=compilar()
        if out['compile']: out['saved']=guardar()
    elif FASE=='grafos':
        ok,gl=T(BT+'list_graphs',{'blueprint':B}); have=json.dumps(gl)
        w={}
        for fn,params in FUNCS:
            if (':'+fn+'"') not in have:
                T(BT+'add_function_graph',{'blueprint':B,'graph_name':fn})
                for pn,pt in params: T(BT+'add_function_param',{'graph':{'refPath':BPR+':'+fn},'param_name':pn,'param_type':pt,'input_param':True})
        compilar()
        for fn,params in FUNCS:
            ok,t=T(AS+'read_file',{'file_path':SRC+fn+'.dsl.txt'}); code=txt(t) or ''
            if fn=='MCMotes':
                if not MOTES_SET: code='(fn MCMotes ())'
                else: code=code.replace('__MOTES_SET__',MOTES_SET).replace('__MOTES_PIN__',MOTES_PIN or '')
            for k,v in SUBS.items(): code=code.replace(k,v)
            G={'refPath':BPR+':'+fn}
            vaciar(G)
            n=len(LOG); ok,_=T(BT+'write_graph_dsl',{'graph':G,'code':code})
            w[fn]=True if ok else LOG[n:n+1]
            if not ok: break
        out['w']=w
        out['compile']=compilar()
        if out['compile'] and all(v is True for v in w.values()): out['saved']=guardar()
    elif FASE=='sonda':
        T(BT+'add_function_graph',{'blueprint':B,'graph_name':'MCSonda'})
        G={'refPath':BPR+':MCSonda'}
        r={}
        for f in ['CreateDynamicMaterialInstance','DrawMaterial']:
            ok,ft=T(BT+'find_node_types',{'graph':G,'type_id_filter':f,'context_pins':[]}); r[f]=ft
        T(BT+'remove_function_graph',{'blueprint':B,'graph_name':'MCSonda'})
        out['tipos']=json.dumps(r)[:2500]
        compilar()
    elif FASE=='eventos':
        EG={'refPath':BPR+':EventGraph'}
        ok,ns=T(BT+'find_nodes',{'graph':EG,'title':''}); ok,inf=T(BT+'get_node_infos',{'nodes':ns or []})
        r={}
        ya=json.dumps(inf)
        for ev,fn,par in [('BeginPlay','MCBoot',[]),('Tick','MCTick',[('DeltaSeconds','Dt')])]:
            if ('CallFunction|'+fn) in ya or ('"'+fn+'"') in ya: r[fn]='ya'; continue
            ev_n=[i for i in (inf or []) if ev in (str(i.get('type_id',''))+str(i.get('title',''))) and 'Event' in (str(i.get('type_id',''))+str(i.get('title','')))]
            if not ev_n: r[fn]='sin evento'; continue
            e=ev_n[0]['node']
            ok,c=T(BT+'create_node',{'graph':EG,'type_id':'CallFunction|'+fn,'pos':{'x':700,'y':300 if fn=='MCBoot' else 700}})
            ei=pins(e); ci=pins(c)
            eo=[p for p in ei['output_pins'] if p['type_id']=='Exec']; cin=[p for p in ci['input_pins'] if p['type_id']=='Exec']
            r[fn]=T(BT+'connect_pins',{'output_pin':eo[0]['pin_id'],'input_pin':cin[0]['pin_id']})[0] if eo and cin else 'sin exec'
            for pn,tn in par:
                so=[p for p in ei['output_pins'] if p['name']==pn]; ti=[p for p in ci['input_pins'] if p['name']==tn]
                if so and ti: T(BT+'connect_pins',{'output_pin':so[0]['pin_id'],'input_pin':ti[0]['pin_id']})
        out['r']=r
        out['compile']=compilar()
        ok,eg=T(BT+'read_graph_dsl',{'graph':EG}); out['eg']=str(eg)[:900]
        if out['compile']: out['saved']=guardar()
    out['log']=LOG[:6]
    return out

def run():
    # Regla 4: return plano.
    try:
        r=_run()
    except BaseException as e:
        r={'fatal':str(e)[:300]}
    if not isinstance(r,dict): r={'r':str(r)}
    o={}
    for k,v in r.items():
        o[str(k)]=v if isinstance(v,(str,int,float,bool)) else ('' if v is None else json.dumps(v,default=str)[:3000])
    return o
