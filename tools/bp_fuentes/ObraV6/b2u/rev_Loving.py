import json
OT='editor_toolset.toolsets.object.ObjectTools.'
AS='editor_toolset.toolsets.asset.AssetTools.'
EA='EditorToolset.EditorAppToolset.'
R0='C:/Users/beltr/Desktop/Alma Digital Studio/Projects/VR Unreal/VR_Test/Saved/ClaudeScripts/ObraV6/'
I='/Game/SoulCharger/ObraV6/L_SoulCharger_V6.L_SoulCharger_V6:PersistentLevel.BP_ObraV6_SC_C_0'
A='/Game/SoulCharger/ObraV6/UEDPIE_0_L_SoulCharger_V6.L_SoulCharger_V6:PersistentLevel.BP_ObraV6_SC_C_0'
DS=2
CAPS=[[6,10.0,'T30a_01'],[6,25.0,'REV_Loving']]
STOP=[8,10]
NM='Loving'
def cap(nm):
    img=execute_tool(EA+'CaptureEditorImage','{}')['returnValue']
    execute_tool(AS+'write_file',json.dumps({'file_path':R0+'caps/raw/'+nm+'.txt','content':img['data']}))
def run():
    out={'tr':[],'caps':[]}
    try:
        execute_tool(OT+'set_properties',json.dumps({'instance':{'refPath':I},'values':json.dumps({'DebugStage':DS,'bAuto':True,'Speed':1.0})}))
        execute_tool(EA+'StartPIE',json.dumps({'options':{'bSimulate':False,'playMode':'PlayMode_InViewPort','warmupSeconds':0}}))
        ok=False
        for i in range(3000):
            r=execute_tool('editor_toolset.toolsets.scene.SceneTools.find_actors',json.dumps({'name':'','tag':'','collision_channels':[]}))['returnValue']
            if any(x['refPath']==A for x in r): ok=True;break
        if not ok: return {'err':'sin PIE'}
        last=None;prev=None;j=0;fbT=None;c5=False
        for i in range(900000):
            v=json.loads(execute_tool(OT+'get_properties',json.dumps({'instance':{'refPath':A},'properties':['Fase','PT','T','K','bReady','bFB','bReq','bDone']}))['returnValue'])
            key=(v['Fase'],v['K'])
            if key!=last:
                e=[v['Fase'],v['K'],round(v['T'],1)]
                if prev and prev['Fase'] in (5,6): e.append([round(prev['PT'],1),prev['bReady'],prev['bReq'],prev['bDone']])
                out['tr'].append(e);last=key;fbT=None
            if v['Fase']==5 and v['bFB'] and fbT is None: fbT=v['T']
            if (not c5) and v['Fase']==5 and fbT is not None and v['T']>=fbT+2.0:
                cap(NM+'_f5');out['caps'].append([NM+'_f5',round(v['PT'],1)]);c5=True
            if j<len(CAPS):
                f,pt,nm=CAPS[j]
                if v['Fase']==f and v['PT']>=pt:
                    cap(nm);out['caps'].append([nm,v['Fase'],round(v['PT'],1)]);j+=1
            prev=v
            if v['Fase'] in STOP: break
    except BaseException as e:
        out['err']=str(e)[:300]
    try: execute_tool(EA+'StopPIE','{}')
    except BaseException: pass
    execute_tool(AS+'write_file',json.dumps({'file_path':R0+'out/rev_'+NM+'.json','content':json.dumps(out)}))
    return out
