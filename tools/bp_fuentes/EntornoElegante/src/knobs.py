import json
SC='editor_toolset.toolsets.scene.SceneTools.'
AC='editor_toolset.toolsets.actor.ActorTools.'
OT='editor_toolset.toolsets.object.ObjectTools.'
AT='editor_toolset.toolsets.asset.AssetTools.'
ERRS=[]
K=['HillAmp','HillScale','HillSeed','HillNear','FarBase','FarAmp','FarScale','FarSeed','SwellAmp','SwellSpeed','SwellShade','MorphAmt','MorphSpeed','LightAz','LightEl','ColLit','ColShadow','ColSheen','Sheen','SlopeDark','SkyZenith','SkyHorizon','SkyGlow','GlowAz','GlowEl','GlowAmt','MoonAz','MoonEl','MoonRadius','MoonOpacity','MoonColor','FogStart','FogDist','FogMax','HFogDist','HFogFall','bShadow','ExhaleSwell','bLive']
def T(n,p):
    try:
        return True, execute_tool(n, json.dumps(p))['returnValue']
    except BaseException as e:
        ERRS.append(n.split('.')[-1]+' :: '+str(e)[:200]); return False, None
def run():
    try:
        ok,lv=T(SC+'get_current_level',{})
        ok,acts=T(SC+'find_actors',{'name':'','tag':'','collision_channels':[]})
        res={'level':lv}
        for a in (acts or []):
            rp=a['refPath'] if isinstance(a,dict) else str(a)
            n=rp.split('PersistentLevel.')[-1]
            if n.startswith('BP_BreathValley_SC_C') or n.startswith('BP_ValleyLife_SC_C'):
                vals={}
                for k in K:
                    ok,v=T(OT+'get_properties',{'instance':{'refPath':rp},'properties':[k]})
                    if ok: vals[k]=v
                ok,comps=T(AC+'get_components',{'actor':{'refPath':rp}})
                cs={}
                for c in (comps or []):
                    crp=c['refPath'] if isinstance(c,dict) else str(c)
                    cn=crp.split('.')[-1]
                    ok,pv=T(OT+'get_properties',{'instance':{'refPath':crp},'properties':['staticMesh','overrideMaterials','relativeScale3D','relativeLocation','bTreatAsBackgroundForOcclusion','translucencySortPriority']})
                    cs[cn]=pv
                ok,tr=T(AC+'get_actor_transform',{'actor':{'refPath':rp}})
                res[n]={'vals':vals,'comps':cs,'xf':tr}
        res['errores']=ERRS[:8]
        T(AT+'write_file',{'file_path':'C:/Users/beltr/Desktop/Alma Digital Studio/Projects/VR Unreal/VR_Test/Saved/ClaudeScripts/EntornoElegante/out/knobs_'+str(lv).split('/')[-1]+'.json','content':json.dumps(res,indent=1)})
        return {'errores':ERRS[:8],'ok':lv}
    except BaseException as e:
        return {'errores':ERRS[:8]+['run :: '+str(e)[:300]]}
