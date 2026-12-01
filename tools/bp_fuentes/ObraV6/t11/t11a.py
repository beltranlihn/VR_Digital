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
VARS=[["Titulo_RevelaIni", "f", "1 Inicio y Hall"], ["Titulo_RevelaFin", "f", "1 Inicio y Hall"], ["Bajada_RevelaIni", "f", "1 Inicio y Hall"], ["Bajada_RevelaFin", "f", "1 Inicio y Hall"], ["Logos_RevelaIni", "f", "1 Inicio y Hall"], ["Logos_RevelaFin", "f", "1 Inicio y Hall"], ["Titulo_SaleIni", "f", "1 Inicio y Hall"], ["Titulo_SaleFin", "f", "1 Inicio y Hall"], ["Titulo_Fin", "f", "1 Inicio y Hall"], ["Hall_VeloAbreIni", "f", "1 Inicio y Hall"], ["Hall_VeloAbreFin", "f", "1 Inicio y Hall"], ["Hall_IntroA", "f", "1 Inicio y Hall"], ["Hall_AnilloForma", "f", "1 Inicio y Hall"], ["Hall_Parpadeo", "f", "1 Inicio y Hall"], ["Hud_Vuelo", "f", "1 Inicio y Hall"], ["Hall_AyudaA", "f", "1 Inicio y Hall"], ["Trans_VeloCierra", "f", "2 Transicion"], ["Trans_TituloRevelaA", "f", "2 Transicion"], ["Trans_TituloDur", "f", "2 Transicion"], ["Trans_VeloMinimo", "f", "2 Transicion"], ["Trans_VeloAbre", "f", "2 Transicion"], ["Trans_CargaTope", "f", "2 Transicion"], ["Alma_EntraTrasVelo", "f", "3 Alma"], ["Alma_VozRetardo", "f", "3 Alma"], ["Instr_SolapeVoz", "f", "3 Alma"], ["Cierre_AlmaA", "f", "3 Alma"], ["Cierre_VozRetardo", "f", "3 Alma"], ["Invita_Retardo", "f", "3 Alma"], ["Invita_VeloAntesFinVoz", "f", "3 Alma"], ["Instr_AyudaA", "a", "4 Cada etapa"], ["Instr_Tope", "a", "4 Cada etapa"], ["Etapa_Tope", "a", "4 Cada etapa"], ["Corte_Espera", "f", "4 Cada etapa"], ["Carga_SaleAntesFinVoz", "f", "5 Carga"], ["Carga_Aviso", "f", "5 Carga"], ["Carga_Vuelo", "f", "5 Carga"], ["Carga_Dur", "a", "5 Carga"], ["Carga_Asienta", "f", "5 Carga"], ["Carga_Vuelta", "f", "5 Carga"], ["Carga_Nido", "f", "5 Carga"], ["Entering_Explora", "f", "6 Entering"], ["Entering_Ciclos", "f", "6 Entering"], ["Entering_CuentaAntes", "f", "6 Entering"], ["Recog_Poema1A", "f", "7 Recognizing"], ["Recog_Poema2Min", "f", "7 Recognizing"], ["Loving_Tut", "a", "8 Loving"], ["Loving_InicioTope", "f", "8 Loving"], ["Loving_Gracia", "f", "8 Loving"], ["Loving_Voz36A", "f", "8 Loving"], ["Loving_Voz37A", "f", "8 Loving"], ["Loving_CierreQuieto", "f", "8 Loving"], ["Loving_DistraeA", "f", "8 Loving"], ["Loving_DistraeEntre", "f", "8 Loving"], ["Attr_HangSube", "f", "9 Attracting"], ["Attr_PoemaA", "f", "9 Attracting"], ["Attr_PoemaTope", "f", "9 Attracting"], ["Attr_AyudaInactivo", "f", "9 Attracting"], ["Attr_FraseSola", "f", "9 Attracting"], ["Attr_Voz45A", "f", "9 Attracting"], ["Attr_HangSeVa", "f", "9 Attracting"], ["Surr_Tut", "a", "10 Surrounding"], ["Surr_AyudaA", "f", "10 Surrounding"], ["Surr_Poema1A", "f", "10 Surrounding"], ["Surr_Poema2A", "f", "10 Surrounding"], ["Surr_AvisoAntes", "f", "10 Surrounding"], ["Surr_Presenta", "f", "10 Surrounding"], ["Final_Giro", "f", "11 Final"], ["Final_NegroRampa", "f", "11 Final"], ["Final_AnilloSuelta", "f", "11 Final"], ["Final_Pausa", "f", "11 Final"], ["Final_Anticipo", "f", "11 Final"], ["Final_Viaje", "f", "11 Final"], ["Res_PanelA", "f", "12 Resultados"], ["Res_AlmaA", "f", "12 Resultados"], ["Res_AlmaPosa", "f", "12 Resultados"], ["Res_Voz63_Cues", "a", "12 Resultados"], ["Res_Explorar", "f", "12 Resultados"], ["Res_AyudaA", "f", "12 Resultados"], ["Res_Cortafuegos", "f", "12 Resultados"], ["Res_Tope", "f", "12 Resultados"], ["Comp_Nado", "f", "13 Compartir"], ["Comp_Guarda", "f", "13 Compartir"], ["Salida_HallA", "f", "13 Compartir"], ["Const_AlmaLlega", "f", "14 Cierre"], ["Const_Voz", "f", "14 Cierre"], ["Const_TrasVoz", "f", "14 Cierre"], ["Creditos_Dur", "f", "14 Cierre"], ["Fin_Espera", "f", "14 Cierre"], ["Fundido_Dur", "f", "14 Cierre"]]
def run():
  try:
    out={}
    ok,cur=T(SC+'get_current_level',{})
    out['nivel']=cur
    if str(cur)!='/Game/SoulCharger/Shared/QuestController/Test_QuestCtrl':
        return {'err':'nivel no neutro: '+str(cur)}
    ok, ex = T(AS+'exists', {'path': FOLDER+'/BP_PartituraV6_SC'})
    if not ex:
        out['create']=T(BT+'create', {'folder_path':FOLDER,'asset_name':'BP_PartituraV6_SC','asset_type':{'refPath':'/Script/Engine.PrimaryDataAsset'}})[0]
    ok, vs = T(BT+'list_variables', {'blueprint':{'refPath':BP}})
    have=json.dumps(vs)
    added=0
    for (n,t,c) in VARS:
        if ('"'+n+'"') not in have:
            if t=='a':
                T(BT+'add_variable', {'blueprint':{'refPath':BP},'name':n,'type_name':'float','container_type':'Array'})
            else:
                T(BT+'add_variable', {'blueprint':{'refPath':BP},'name':n,'type_name':'float'})
            added+=1
        T(BT+'set_variable_category', {'blueprint':{'refPath':BP},'variable_name':n,'category':c})
        T(BT+'set_variable_instance_editable', {'blueprint':{'refPath':BP},'variable_name':n,'instance_editable':True})
    out['added']=added
    n0=len(LOG)
    T(BT+'compile_blueprint', {'blueprint':{'refPath':BP}})
    out['compiled']=len(LOG)==n0
    out['saved']=T(AS+'save_assets', {'asset_paths':[FOLDER+'/BP_PartituraV6_SC']})[0]
    ok, vs2 = T(BT+'list_variables', {'blueprint':{'refPath':BP}})
    out['nvars']=len(vs2) if isinstance(vs2,list) else str(vs2)[:200]
    out['log']=LOG[:10]
    return out
  except BaseException as e:
    return {'fatal':str(e)[:300],'log':LOG[:5]}
