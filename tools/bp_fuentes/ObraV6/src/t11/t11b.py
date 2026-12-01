import json
BT='editor_toolset.toolsets.blueprint.BlueprintTools.'
AS='editor_toolset.toolsets.asset.AssetTools.'
OT='editor_toolset.toolsets.object.ObjectTools.'
DT='editor_toolset.toolsets.data_asset.DataAssetTools.'
SC='editor_toolset.toolsets.scene.SceneTools.'
FOLDER='/Game/SoulCharger/ObraV6/Partitura'
BP=FOLDER+'/BP_PartituraV6_SC.BP_PartituraV6_SC'
CDO=FOLDER+'/BP_PartituraV6_SC.Default__BP_PartituraV6_SC_C'
DA=FOLDER+'/DA_Partitura_V6.DA_Partitura_V6'
LOG=[]
def T(name, payload):
    try:
        return True, execute_tool(name, json.dumps(payload))['returnValue']
    except BaseException as e:
        LOG.append(name.split('.')[-1] + ' :: ' + str(e)[:300])
        return False, None
VALS={"Titulo_RevelaIni": 3.0, "Titulo_RevelaFin": 6.5, "Bajada_RevelaIni": 5.0, "Bajada_RevelaFin": 7.5, "Logos_RevelaIni": 6.0, "Logos_RevelaFin": 8.0, "Titulo_SaleIni": 10.0, "Titulo_SaleFin": 12.5, "Titulo_Fin": 13.0, "Hall_VeloAbreIni": 3.5, "Hall_VeloAbreFin": 5.5, "Hall_IntroA": 3.0, "Hall_AnilloForma": 1.2, "Hall_Parpadeo": 0.5, "Hud_Vuelo": 1.6, "Hall_AyudaA": 10.0, "Trans_VeloCierra": 2.5, "Trans_TituloRevelaA": 0.6, "Trans_TituloDur": 1.2, "Trans_VeloMinimo": 3.0, "Trans_VeloAbre": 2.5, "Trans_CargaTope": 8.0, "Alma_EntraTrasVelo": 1.0, "Alma_VozRetardo": 1.0, "Instr_SolapeVoz": 1.5, "Cierre_AlmaA": 0.2, "Cierre_VozRetardo": 0.8, "Invita_Retardo": 0.3, "Invita_VeloAntesFinVoz": 1.2, "Instr_AyudaA": [12.0, 12.0, 0.0, 10.0, 12.0], "Instr_Tope": [45.0, 40.0, 30.0, 22.0, 45.0], "Etapa_Tope": [110.0, 105.0, 90.0, 95.0, 135.0], "Corte_Espera": 45.0, "Carga_SaleAntesFinVoz": 1.0, "Carga_Aviso": 0.35, "Carga_Vuelo": 1.2, "Carga_Dur": [3.5, 3.5, 3.5, 3.5, 4.0], "Carga_Asienta": 0.6, "Carga_Vuelta": 1.2, "Carga_Nido": 0.3, "Entering_Explora": 20.0, "Entering_Ciclos": 5.0, "Entering_CuentaAntes": 0.2, "Recog_Poema1A": 40.0, "Recog_Poema2Min": 10.0, "Loving_Tut": [0.5, 6.5], "Loving_InicioTope": 10.0, "Loving_Gracia": 35.0, "Loving_Voz36A": 40.0, "Loving_Voz37A": 62.0, "Loving_CierreQuieto": 4.0, "Loving_DistraeA": 3.0, "Loving_DistraeEntre": 20.0, "Attr_HangSube": 2.4, "Attr_PoemaA": 35.0, "Attr_PoemaTope": 50.0, "Attr_AyudaInactivo": 15.0, "Attr_FraseSola": 35.0, "Attr_Voz45A": 6.0, "Attr_HangSeVa": 6.0, "Surr_Tut": [0.8, 4.6, 9.4, 13.6, 21.8], "Surr_AyudaA": 12.0, "Surr_Poema1A": 35.0, "Surr_Poema2A": 80.0, "Surr_AvisoAntes": 20.0, "Surr_Presenta": 9.0, "Final_Giro": 3.0, "Final_NegroRampa": 3.0, "Final_AnilloSuelta": 1.2, "Final_Pausa": 0.8, "Final_Anticipo": 0.3, "Final_Viaje": 9.0, "Res_PanelA": 0.6, "Res_AlmaA": 1.2, "Res_AlmaPosa": 1.5, "Res_Voz63_Cues": [4.191, 5.283, 6.56, 7.906, 9.137], "Res_Explorar": 18.0, "Res_AyudaA": 8.0, "Res_Cortafuegos": 25.0, "Res_Tope": 120.0, "Comp_Nado": 4.0, "Comp_Guarda": 0.9, "Salida_HallA": 0.5, "Const_AlmaLlega": 5.0, "Const_Voz": 6.0, "Const_TrasVoz": 0.6, "Creditos_Dur": 45.0, "Fin_Espera": 20.0, "Fundido_Dur": 3.5}
def run():
  try:
    out={}
    ok,cur=T(SC+'get_current_level',{})
    if str(cur)!='/Game/SoulCharger/Shared/QuestController/Test_QuestCtrl':
        return {'err':'nivel no neutro: '+str(cur)}
    out['cdo']=T(OT+'set_properties', {'instance':{'refPath':CDO},'values':json.dumps(VALS)})[0]
    n0=len(LOG)
    T(BT+'compile_blueprint', {'blueprint':{'refPath':BP}})
    out['compiled']=len(LOG)==n0
    ok, ex2 = T(AS+'exists', {'path': FOLDER+'/DA_Partitura_V6'})
    if not ex2:
        out['da']=T(DT+'create', {'folder_path':FOLDER,'asset_name':'DA_Partitura_V6','asset_type':{'refPath':BP+'_C'}})[0]
    out['da_set']=T(OT+'set_properties', {'instance':{'refPath':DA},'values':json.dumps(VALS)})[0]
    out['saved']=T(AS+'save_assets', {'asset_paths':[FOLDER+'/BP_PartituraV6_SC', FOLDER+'/DA_Partitura_V6']})[0]
    names=list(VALS.keys())
    rb={}
    for i in range(0,len(names),30):
        ok,v=T(OT+'get_properties', {'instance':{'refPath':DA},'properties':names[i:i+30]})
        if ok: rb.update(json.loads(v))
    bad=[n for n in names if (n not in rb) or json.dumps(rb[n])!=json.dumps(VALS[n]) and not (isinstance(VALS[n],float) and abs(float(rb[n])-VALS[n])<1e-4)]
    out['leidas']=len(rb); out['distintas']=bad[:20]
    T(AS+'write_file',{'file_path':'C:/Users/beltr/Desktop/Alma Digital Studio/Projects/VR Unreal/VR_Test/Saved/ClaudeScripts/ObraV6/out/t11_readback.json','content':json.dumps(rb,indent=0)})
    out['log']=LOG[:10]
    return out
  except BaseException as e:
    return {'fatal':str(e)[:300],'log':LOG[:5]}
