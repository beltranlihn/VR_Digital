# tk51_importar.py (INT, TK-51d P2). UNA malla por llamada (regla 4: un asset por script), idempotente, sin PIE, < 60 s.
# Importa ParaImportar/MindClaro/Claro/<MALLA>.fbx a /Game/SoulCharger/ObraV7/Modelos/MindClaro/ con lo que pide el LEEME §2:
# Uniform Scale 1, Combine Meshes no, Generate Lightmap UVs NO (pisaria un canal de datos), Import Normals, sin colision.
# Los defaults del importador FBX se ponen ANTES y se DEVUELVEN despues (releidos). Si la malla ya existe, no se toca.
# "Use Full Precision UVs" NO es escribible por propiedad: va con la herramienta de QA (src/qa/corto/fullprec_uno.py, TK-48b),
# una malla por llamada. Bounds Scale 1,2 y el material van en el COMPONENTE del BP (tk51_bp.py), no en la malla.
import json
MALLA='SM_MindClaro_Near_SC'
SRC='C:/Users/beltr/Desktop/Alma Digital Studio/Projects/VR Unreal/VR_Test/Saved/ClaudeScripts/ParaImportar/MindClaro/'+('Ameba/' if MALLA.startswith('SM_Ameba') else 'Claro/')   # 9 mallas: 7 del claro + SM_Ameba_SC + SM_AmebaMotes_SC (Bounds Scale 3 va en el componente)
DST='/Game/SoulCharger/ObraV7/Modelos/MindClaro'
OT='editor_toolset.toolsets.object.ObjectTools.'
AS='editor_toolset.toolsets.asset.AssetTools.'
SM='editor_toolset.toolsets.static_mesh.StaticMeshTools.'
EA='EditorToolset.EditorAppToolset.'
DEFS=['/Script/UnrealEd.Default__FbxImportUI:StaticMeshImportData','/Script/UnrealEd.Default__FbxStaticMeshImportData']
PIDO={'bGenerateLightmapUVs':False,'normalImportMethod':'FBXNIM_ImportNormals','bAutoGenerateCollision':False,'bCombineMeshes':False,'importUniformScale':1.0}
LOG=[]
def T(n,p):
    try:
        return True, execute_tool(n, json.dumps(p))['returnValue']
    except BaseException as e:
        LOG.append(n.split('.')[-1]+' :: '+str(e)[:200]); return False, None
def js(v):
    if isinstance(v,str):
        try: return json.loads(v)
        except BaseException: return {}
    return v if isinstance(v,dict) else {}
def _run():
    out={'malla':MALLA}
    ok,pie=T(EA+'IsPIERunning',{})
    if pie is not False: return {'err':'hay PIE'}
    ok,ex=T(AS+'exists',{'path':DST+'/'+MALLA})
    if ex: return {'ya':'existe (idempotente)','malla':MALLA}
    antes={}
    for d in DEFS:
        ok,v=T(OT+'get_properties',{'instance':{'refPath':d},'properties':list(PIDO.keys())}); antes[d]=js(v)
    out['antes']=antes
    for d in DEFS:
        for k,v in PIDO.items():
            T(OT+'set_properties',{'instance':{'refPath':d},'values':json.dumps({k:v})})
    ok,refs=T(SM+'import_file',{'folder_path':DST,'asset_name':MALLA,'source_file':SRC+MALLA+'.fbx','import_materials':False,'import_textures':False,'combine_meshes':False})
    out['import']=ok
    for d in DEFS:
        for k,v in (antes.get(d) or {}).items():
            T(OT+'set_properties',{'instance':{'refPath':d},'values':json.dumps({k:v})})
    vuelta={}
    for d in DEFS:
        ok,v=T(OT+'get_properties',{'instance':{'refPath':d},'properties':list(PIDO.keys())}); vuelta[d]=js(v)
    out['defaults_devueltos']=(vuelta==antes)
    ok,ex=T(AS+'exists',{'path':DST+'/'+MALLA})
    if ex:
        p=DST+'/'+MALLA+'.'+MALLA
        out['verts']=T(SM+'get_vertex_count',{'mesh':{'refPath':p}})[1]
        out['tris']=T(SM+'get_triangle_count',{'mesh':{'refPath':p}})[1]
        out['bounds']=T(SM+'get_bounds',{'mesh':{'refPath':p}})[1]
        out['saved']=T(AS+'save_assets',{'asset_paths':[DST+'/'+MALLA]})[0]
    out['log']=LOG[:5]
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
