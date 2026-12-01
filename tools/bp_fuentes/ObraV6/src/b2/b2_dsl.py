# b2_dsl.py (2026-11-21, pista paralela de la noche V6) - los grafos de la Fase B2:
#   T26 el final continuo (fases 10, 11, 12 del director) · T27 resultados, SHARE/KEEP, constelacion, creditos, fin (13-18)
#   + BP_ResultsV6_SC entero + la funcion <p>Res de cada guion y su StageOutro (que ahora la llama).
#   python ../t14/spec_obrav6.py && python ../b1/spec_b1.py && python spec_b2.py && python b2_dsl.py
#   -> dsl/<BP>/<Funcion>.dsl + b2_dsl.json (lo lee ../t14/build_obrav6.py en modo grafos: vacia cada grafo y lo escribe)
# Los grafos del director que estan aca REEMPLAZAN a los de T14 del mismo nombre (stubs de las fases 10-18 y las funciones
# que cambian: V6Say, V6FindRefs, V6Run, V6VeilTick, V6DebugJump, V6LoadPartitura, V6F07). El constructor los escribe en
# grafos vaciados (los BP de la V6 son nuevos: se borra la funcion y se vuelve a escribir, regla 10 del plan).
# APIs de BP_SoulV6_SC (PLAN §1.5) y de BP_InstrPanel_V6_SC (§1.6) con los nombres del plan: VERIFICAR (se estan construyendo).
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.dirname(HERE)
ROOT = os.path.abspath(os.path.join(SRC, '..', '..', '..', '..', '..'))
sys.path.insert(0, os.path.join(SRC, 't14'))
sys.path.insert(0, os.path.join(SRC, 'b1'))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(ROOT, 'tools', 'bp_fuentes', 'Demo2'))
import spec_obrav6 as T14
import spec_b1 as B1
import spec_b2 as SB
import obrav6_dsl as O6          # macros y codigo de T14 (para reusar el patron)
import results_dsl as RD         # Canvas de los resultados de la demo (fuente que compilo): TEXT, LINE, BEGIN, END, V2, COL, PT, SC

CAT = {}
for lst in (T14.BPS, B1.BPS, SB.BPS):
    for b in lst:
        for n, t, c, ed, arr in b['vars']:
            CAT[(b['name'], n[1:] if (n.startswith('b') and n[1:2].isupper()) else n)] = c
        for cn in b.get('comp_refs', []):
            CAT[(b['name'], cn)] = 'Default'
        for comp in b.get('comps', []):
            CAT[(b['name'], comp['name'])] = 'Default'


def mk(bp):
    def G(n):
        k = n[1:] if (n.startswith('b') and n[1:2].isupper()) else n
        c = CAT.get((bp, k))
        if c is None:
            raise SystemExit('variable desconocida: %s (%s)' % (n, bp))
        return '(Variables|%s|Get%s)' % (c, k)

    def S(n, val):
        k = n[1:] if (n.startswith('b') and n[1:2].isupper()) else n
        c = CAT.get((bp, k))
        if c is None:
            raise SystemExit('variable desconocida: %s (%s)' % (n, bp))
        return '(Variables|%s|Set%s %s)' % (c, k, val)
    return G, S


G, S = mk('BP_ObraV6_SC')
AR = lambda n, i: '(Utilities|Array|Get(acopy) %s %s)' % (G(n), i)
GO = lambda n: '%s\n    (CallFunction|V6GoFase)' % S('FaseNext', n)
P = O6.P
CAM, CAMROT, EASE, MAP, APP, ITS, LEN = O6.CAM, O6.CAMROT, O6.EASE, O6.MAP, O6.APP, O6.ITS, O6.LEN
VEIL, FWD, ZERO = O6.VEIL, O6.FWD, O6.ZERO
PAWN = '(Game|GetPlayerPawn 0)'
DZ = '(- (.z %s) (+ (.z (Transformation|GetActorLocation %s)) %s))' % (CAM, PAWN, G('EyeRef'))
C_TB, C_RIG, C_BTN, C_CRED = SB.C_TB, SB.C_RIG, SB.C_BTN, SB.C_CRED
SOUL = 'Class|BPSoulV6SC|'
RES = 'Class|BPResultsV6SC|'
HUDART = O6.HUDART


def valid(x, body, bad=None, ind='  '):
    b2 = body.replace('\n', '\n' + ind + '    ')
    s = '(Utilities|IsValid %s\n%s  (:"Is Valid"\n%s    %s)' % (x, ind, ind, b2)
    if bad:
        s += '\n%s  (:"Is Not Valid"\n%s    %s)' % (ind, ind, bad.replace('\n', '\n' + ind + '    '))
    return s + ')'


def tag0(tag):
    # primer actor con ese tag (el que llama comprueba el largo)
    return '(Utilities|Array|Get(acopy) (Actor|GetAllActorswithTag %s) 0)' % tag


D = {}   # BP_ObraV6_SC (reemplazos + nuevas)

# ================================================================================================= reemplazos de T14
_lp = '\n'.join('      %s' % S(T14.DN(r), '(Class|BPPartituraV6SC|Get%s _p)' % T14.DN(r)) for r in SB.ALL_PART_ROWS)
D['V6LoadPartitura'] = O6.CODES['V6LoadPartitura'].split('(bind _p')[0] + '''(bind _p %(part)s)
  (Utilities|IsValid _p
    (:"Is Valid"
%(lines)s
      %(ok)s)
    (:"Is Not Valid"
      %(bad)s)))
''' % dict(part=G('Partitura'), lines=_lp, ok=P('V6: partitura cargada (DA_Partitura_V6)'),
           bad=P('V6: ATENCION - sin DA_Partitura_V6: quedan los valores por defecto del Blueprint'))

D['V6Say'] = '''(fn V6Say (Clip)
  ;; (B2) ademas guarda VoStartT: las marcas de V6_63 (Res_Voz63_Cues) se cuentan desde el arranque de la voz.
  %(st)s
  %(e0)s
  %(s1)s
  (Utilities|IsValid Clip
    (:"Is Valid"
      %(e1)s
      (CallFunction|V6SayAlma :Clip Clip))
    (:"Is Not Valid"
      %(p)s)))
''' % dict(st=S('VoStartT', G('T')), e0=S('VoEndT', G('T')), s1=S('bSaid', 'true'),
           e1=S('VoEndT', '(+ %s (Class|SoundBase|GetDuration Clip))' % G('T')), p=P('V6: ATENCION - voz vacia'))

D['V6FindRefs'] = O6.CODES['V6FindRefs'].replace('  (if ', '''  %(res)s
  ;; (B2) el censo del persistente al arrancar (V6HideCell oculta, en el viaje, lo que NO estaba: la celda de Surrounding) y la
  ;; casa de V6LeadTP (el Hall lo mueve en el regreso y la salida; la constelacion vuelve a usarlo en su lugar)
  %(known)s
  (bind _lt (Actor|GetAllActorswithTag %(lt)s))
  (if (> %(nlt)s 0)
    %(lh)s)
  (if ''' % dict(res=S('Results', '(Actor|GetActorOfClass "%s")' % SB.C_RES), known=S('Known', '(Actor|GetAllActorsOfClass "/Script/Engine.Actor")'),
               lt=G('LeadTag'), nlt=LEN('_lt'), lh=S('LeadHome', '(Transformation|GetActorLocation (Utilities|Array|Get(acopy) _lt 0))')), 1)

D['V6Run'] = O6.CODES['V6Run'].replace('  (CallFunction|V6HandsTick', '  (CallFunction|V6DustTick :Dt %s)\n  (CallFunction|V6HandsTick' % G('DtS'), 1)

TFILL = '(+ (+ %s %s) %s)' % (G('CargaAviso'), G('CargaVuelo'), AR('CargaDur', '4'))
_amount = ('(select (== _ph 0) 1.0 (select (== _ph 1) (- 1.0 %(hall)s) (select (== _ph 2) %(close)s (select (== _ph 3) 1.0 '
           '(select (== _ph 4) (- 1.0 %(open)s) (select (== _ph 10) %(neg)s (select (== _ph 11) 1.0 (select (== _ph 12) (- 1.0 %(open)s) '
           '(select (== _ph 18) %(fun)s 0.0)))))))))') % dict(
    hall=EASE(MAP('_pt', G('HallVeloAbreIni'), G('HallVeloAbreFin'))), close=EASE(MAP('_pt', '0.0', G('TransVeloCierra'))),
    open=EASE(MAP('_pt', '0.0', G('TransVeloAbre'))), neg=EASE(MAP('_pt', TFILL, '(+ %s %s)' % (TFILL, G('FinalNegroRampa')))),
    fun=EASE(MAP('_pt', '0.0', G('FundidoDur'))))
D['V6VeilTick'] = O6.CODES['V6VeilTick'].split('(bind _a ')[0].replace(
    ';; final (provisorio hasta T26/T27: negro en Final_NegroRampa, pleno en el viaje, abre al regreso, fundido final).',
    ';; final (T26): 10 = el oscuro "solo entorno": negro desde que se llena la quinta cavidad, en Final_NegroRampa (el alma y su\n'
    '  ;; anillo se dibujan ENCIMA: VERIFICAR que BP_SoulV6_SC use su MID sin prueba de profundidad durante FinalCharge) ·\n'
    '  ;; 11 pleno (el viaje: polvo y cometa pegados a la mirada) · 12 abre al Hall en Trans_VeloAbre · 18 fundido final.') + \
    '(bind _a %s)\n' % _amount + '  (bind _ci' + O6.CODES['V6VeilTick'].split('(bind _ci')[1]

D['V6DebugJump'] = O6.CODES['V6DebugJump'].replace(';; cargada en el arranque) · 6: los resultados (V6_Hall ya cargado).',
                                                   ';; cargada en el arranque) · 6: el regreso y los resultados (V6_Hall ya cargado: la fase 12\n  ;; hace HallReturn, que deja al usuario en StopCard).') \
    .replace("%s\n    (CallFunction|V6GoFase))))" % S('FaseNext', '13'), "%s\n    (CallFunction|V6GoFase))))" % S('FaseNext', '12'))
assert S('FaseNext', '12') in D['V6DebugJump']
# (agente Unreal, B2) con DebugStage 6 el HUD seguia a la vista (la fase 10 no corrio): se apaga como en la carga final
_A = S('FaseNext', '12') + '''
    (CallFunction|V6GoFase))))'''
_B = S('FaseNext', '12') + '''
        (CallFunction|V6HudVanish)
        (CallFunction|V6SoulOverVeil)
        (Class|BPSoulV6SC|SetRingS :self (Variables|Z-Estado|GetSoul) :RingS 0.001)
    (CallFunction|V6GoFase))))'''
assert _A in D['V6DebugJump']
D['V6DebugJump'] = D['V6DebugJump'].replace(_A, _B)

D['V6F07'] = O6.CODES['V6F07'].replace('    (CallFunction|V6StageCall))\n  (if (and (not ', '    (CallFunction|V6StageCall)\n    (CallFunction|V6ResRead))\n  (if (and (not ', 1) \
    .replace('Leer los Res* del guion: T27.', 'Los Res* del guion: V6ResRead (B2).')
assert 'V6ResRead' in D['V6F07']

# ================================================================================================= T26 · fases 10, 11, 12
D['V6F10'] = '''(fn V6F10 ()
  ;; 10 Carga final (GUION-V6 §10, F = 3,0 -> 15,4). Viene de la fase 7 de K = 4 (Alma al costado, V6_60).
  ;; Soul.FinalCharge(sc4_charge): sale del HUD, vuela (Carga_Aviso + Carga_Vuelo), llena la quinta (Carga_Dur[4]), gira
  ;; (Final_Giro), estalla, suelta el anillo (Final_AnilloSuelta) y queda libre (Final_Pausa). El director acompana:
  ;;  · a Aviso+Vuelo: el dibujo se des-dibuja hacia el anillo (TB.SketchVanish);
  ;;  · al llenarse la quinta: se apaga el HUD, se funde la musica del oceano y el velo va a negro en Final_NegroRampa
  ;;    (V6VeilTick); Alma se disuelve con el oscuro (al AlmaVeloFrac de la rampa);
  ;;  · al terminar el giro: V6_61 "Your soul is fully charged." SOBRE el estallido.
  ;; Sale cuando el alma esta libre (Soul.Mode = SoulFreeMode) o, de respaldo, fin de V6_61 + Final_AnilloSuelta + Final_Pausa.
  (bind _t0 (+ %(av)s %(vu)s))
  (bind _tf %(tfill)s)
  (if (not %(fa)s)
    %(fa1)s
    %(pi)s
    (CallFunction|V6RenderPct)
    (CallFunction|V6FinalCharge)
    (CallFunction|V6SoulOverVeil)
    %(p)s)
  (if (and (not %(fb)s) (>= %(pt)s _t0))
    %(fb1)s
    (CallFunction|V6SketchVanish))
  (if (and (not %(fc)s) (>= %(pt)s _tf))
    %(fc1)s
    (CallFunction|V6HudVanish)
    (CallFunction|V6CellFadeAudio))
  (if (and (not %(fd)s) (>= %(pt)s (+ _tf (* %(nr)s %(fr)s))))
    %(fd1)s
    (CallFunction|V6AlmaOut))
  (if (and (not %(said)s) (>= %(pt)s (+ _tf %(fg)s)))
    (CallFunction|V6Say :Clip %(vo)s))
  (CallFunction|V6SoulFreeCalc)
  (if (and %(said)s (or %(free)s (>= %(t)s (+ %(ve)s (+ %(fs)s %(fp)s)))))
    %(g)s))
''' % dict(av=G('CargaAviso'), vu=G('CargaVuelo'), tfill=TFILL, fa=G('bFA'), fa1=S('bFA', 'true'), pi=S('PctIdx', '6'),
           p=P('V6: carga final'), fb=G('bFB'), fb1=S('bFB', 'true'), pt=G('PT'), fc=G('bFC'), fc1=S('bFC', 'true'), fd=G('bFD'),
           fd1=S('bFD', 'true'), nr=G('FinalNegroRampa'), fr=G('AlmaVeloFrac'), said=G('bSaid'), fg=G('FinalGiro'), vo=G('VoFinal61'),
           free=G('bFree'), t=G('T'), ve=G('VoEndT'), fs=G('FinalAnilloSuelta'), fp=G('FinalPausa'), g=GO('11'))

D['V6F11'] = '''(fn V6F11 ()
  ;; 11 Viaje (F = 15,4 -> 24,7): Soul.Depart (anticipo y cometa pegado a la camara); polvo de viaje (V6DustTick);
  ;; se OCULTA lo de V6_Surrounding salvo el dibujo (V6HideCell: no se descarga, el dibujo vuelve en resultados) y su musica;
  ;; carga V6_Hall bajo el oscuro; se empujan los datos y se arma el panel de resultados de a un paso por cuadro (Build).
  ;; Sale con el Hall visible, PT >= Final_Viaje y el panel armado (si el Hall tarda, el viaje se alarga; tope + Trans_CargaTope).
  (if (not %(fa)s)
    %(fa1)s
    (CallFunction|V6Depart)
    (CallFunction|V6HideCell)
    %(keep)s
    %(n0)s
    (CallFunction|V6CellLoad)
    %(bs0)s
    (CallFunction|V6ResPush)
    %(dt1)s
    %(p)s)
  (CallFunction|V6ResBuildTick)
  (if (or (and %(cv)s (and (>= %(pt)s %(fv)s) %(built)s)) (>= %(pt)s (+ %(fv)s %(tope)s)))
    %(g)s))
''' % dict(fa=G('bFA'), fa1=S('bFA', 'true'), keep=S('KeepLS', G('CurLS')), n0=S('NextIdx', '0'), bs0=S('BuildStep', '0'),
           dt1=S('DustTgt', '1.0'), p=P('V6: viaje (el cometa adelante, el polvo hacia nosotros)'), cv=G('bCellVis'), pt=G('PT'),
           fv=G('FinalViaje'), built=G('bResBuilt'), tope=G('TransCargaTope'), g=GO('12'))

D['V6F12'] = '''(fn V6F12 ()
  ;; 12 Regreso (F = 24,7 -> 33): HallReturn con LeadActor = V6LeadTP (el Hall lo lleva delante del usuario y lo deja frente
  ;; a StopCard); el alma pasa de "pegada a la camara" a Soul.Follow(V6LeadTP) (la interpolacion es del alma, VERIFICAR);
  ;; el velo abre (Trans_VeloAbre) y el polvo ralea. V6_62 la dice el director del Hall (su VO 34a, cambiada en la instancia
  ;; de V6_Hall en T20b). Sale con bReturnDone (cortafuegos Res_Tope).
  (if (not %(fa)s)
    %(fa1)s
    (CallFunction|V6HallReturn)
    (CallFunction|V6SoulFollow)
    %(dt0)s)
  (CallFunction|V6ResBuildTick)
  (CallFunction|V6HallFlags)
  (if (or (and %(fa)s %(done)s) (>= %(pt)s %(rt)s))
    %(g)s))
''' % dict(fa=G('bFA'), fa1=S('bFA', 'true'), dt0=S('DustTgt', '0.0'), done=G('bDone'), pt=G('PT'), rt=G('ResTope'), g=GO('13'))

# ================================================================================================= T27 · fases 13-18
D['V6F13'] = '''(fn V6F13 ()
  ;; 13 Resultados (GUION §11.2 X1-X2): los TP del alma y del dibujo a la altura de los ojos (una vez); el alma se posa
  ;; (RestAt V6SoulRestTP); el dibujo se ubica en V6SketchTP, oculto; el panel aparece a Res_PanelA (Show); Alma a la
  ;; izquierda a Res_AlmaA; V6_63 a Res_AlmaA + Alma_VozRetardo; con cada marca de Res_Voz63_Cues se enciende una ventana y
  ;; con la quinta ("what you carry inside") el dibujo se dibuja (V6ResCues). Sale al fin de V6_63.
  (if (not %(fa)s)
    %(fa1)s
    (CallFunction|V6TpEye)
    (CallFunction|V6SoulRest)
    (CallFunction|V6SketchPlace)
    %(ln0)s)
  (if (and (not %(fb)s) (>= %(pt)s %(pa)s))
    %(fb1)s
    (CallFunction|V6ResShow))
  (if (and (not %(fc)s) (>= %(pt)s %(aa)s))
    %(fc1)s
    (CallFunction|V6AlmaRes))
  (if (and (not %(said)s) (>= %(pt)s (+ %(aa)s %(vr)s)))
    (CallFunction|V6Say :Clip %(vo)s))
  (CallFunction|V6ResCues)
  (if (and %(said)s (and (>= %(t)s %(ve)s) (>= %(ln)s 5)))
    %(g)s))
''' % dict(fa=G('bFA'), fa1=S('bFA', 'true'), ln0=S('LightN', '0'), fb=G('bFB'), fb1=S('bFB', 'true'), pt=G('PT'), pa=G('ResPanelA'),
           fc=G('bFC'), fc1=S('bFC', 'true'), aa=G('ResAlmaA'), said=G('bSaid'), vr=G('AlmaVozRetardo'), vo=G('VoRes63'), t=G('T'),
           ve=G('VoEndT'), ln=G('LightN'), g=GO('14'))

D['V6F14'] = '''(fn V6F14 ()
  ;; 14 Explorar (X3-X4): el laser de la mano elegida; V6_64 a ResV64Retardo; apuntar = Results.HoverAt (la franja muestra la
  ;; frase del elemento). Sale a Res_Explorar, o ResTrasVerTodo despues de haber visto los seis.
  ;; (Sobre MELODY el gatillo vuelve a tocar la melodia: T33, P2.)
  (if (not %(fa)s)
    %(fa1)s
    (CallFunction|V6RigFind)
    %(sn0)s
    %(as0)s
    (Utilities|Array|Clear %(seen)s)
    (for _i (range 6)
      (Utilities|Array|Add %(seen)s false)))
  (if (and (not %(said)s) (>= %(pt)s %(r64)s))
    (CallFunction|V6Say :Clip %(vo)s))
  (CallFunction|V6ResHover)
  (if (or (>= %(pt)s %(re)s) (and (>= %(asa)s 0.0) (>= %(pt)s (+ %(asa)s %(tvt)s))))
    %(g)s))
''' % dict(fa=G('bFA'), fa1=S('bFA', 'true'), sn0=S('SeenN', '0'), as0=S('AllSeenAt', '-1.0'), seen=G('Seen'), said=G('bSaid'),
           pt=G('PT'), r64=G('ResV64Retardo'), vo=G('VoRes64'), re=G('ResExplorar'), asa=G('AllSeenAt'), tvt=G('ResTrasVerTodo'),
           g=GO('15'))

D['V6F15'] = '''(fn V6F15 ()
  ;; 15 Compartir (X5): aparecen SHARE y KEEP (V6BtnShow, los BP_ShareButton_SC share_yes / share_no del persistente);
  ;; V6_65; a fin de voz + Res_AyudaA, V6_66 una vez; apuntar + gatillo elige (V6BtnPick, patron FinPick de la demo);
  ;; cortafuegos Res_Cortafuegos -> KEEP (si nadie elige, no se comparte). DebugShare >= 0 elige solo al terminar V6_65.
  (if (not %(fa)s)
    %(fa1)s
    (CallFunction|V6BtnShow)
    %(pk0)s
    (CallFunction|V6Say :Clip %(vo65)s))
  (CallFunction|V6ResHover)
  (CallFunction|V6BtnPick)
  (if (and (not %(fb)s) (and (not %(pk)s) (>= %(t)s (+ %(ve)s %(ay)s))))
    %(fb1)s
    (CallFunction|V6Say :Clip %(vo66)s))
  (if (and (not %(pk)s) (and (>= %(ds)s 0) (>= %(t)s %(ve)s)))
    %(shd)s
    %(pk1)s)
  (if (and (not %(pk)s) (>= %(pt)s %(cf)s))
    %(sh0)s
    %(pk1)s
    %(pcf)s)
  (if %(pk)s
    (CallFunction|V6BtnChosen)
    %(g)s))
''' % dict(fa=G('bFA'), fa1=S('bFA', 'true'), pk0=S('bPicked', 'false'), vo65=G('VoRes65'), fb=G('bFB'), fb1=S('bFB', 'true'),
           pk=G('bPicked'), t=G('T'), ve=G('VoEndT'), ay=G('ResAyudaA'), vo66=G('VoRes66'), ds=G('DebugShare'),
           shd=S('bShare', '(== %s 0)' % G('DebugShare')), pk1=S('bPicked', 'true'), pt=G('PT'), cf=G('ResCortafuegos'),
           sh0=S('bShare', 'false'), pcf=P('V6: nadie eligio: KEEP por cortafuegos'), g=GO('16'))

D['V6F16'] = '''(fn V6F16 ()
  ;; 16 Salida (X6a / X6b): se van el panel, el laser y el dibujo; el Hall lleva V6LeadTP a la puerta Oeste (bExitDone en
  ;; false antes, B19).
  ;;  SHARE: Soul.Follow(V6LeadTP) + V6_67; Alma se despide.  KEEP: Soul.KeepTo(camara) + V6_68; Alma va a la puerta.
  ;; HallExit a Salida_HallA. Sale con bExitDone (cortafuegos Res_Tope).
  (if (not %(fa)s)
    %(fa1)s
    (CallFunction|V6ResOut)
    (if %(sh)s
      (CallFunction|V6SoulFollow)
      (CallFunction|V6Say :Clip %(v67)s)
      (CallFunction|V6AlmaOut)
      (else
        (CallFunction|V6SoulKeep)
        (CallFunction|V6Say :Clip %(v68)s)
        (CallFunction|V6AlmaExit))))
  (if (and (not %(fb)s) (>= %(pt)s %(sa)s))
    %(fb1)s
    (CallFunction|V6HallExit))
  (CallFunction|V6HallFlags)
  (if (or (and %(fb)s %(done)s) (>= %(pt)s %(rt)s))
    %(g)s))
''' % dict(fa=G('bFA'), fa1=S('bFA', 'true'), sh=G('bShare'), v67=G('VoShare67'), v68=G('VoKeep68'), fb=G('bFB'), fb1=S('bFB', 'true'),
           pt=G('PT'), sa=G('SalidaHallA'), done=G('bDone'), rt=G('ResTope'), g=GO('17'))

D['V6F17'] = '''(fn V6F17 ()
  ;; 17 Constelacion y creditos (X7-X8; FlowConst + CreditsShow de la Obra): se descarga V6_Surrounding; BP_Credits_SC frente
  ;; a la cabeza; V6LeadTP vuelve a su casa (el lugar de la constelacion). SHARE: el alma llega volando a Const_AlmaLlega
  ;; (Soul.ToConst). A Const_Voz: V6_69 (SHARE) o V6_69k (KEEP); a fin de voz + Const_TrasVoz: V6_70. Sale a Creditos_Dur.
  (if (not %(fa)s)
    %(fa1)s
    (CallFunction|V6UnloadKeep)
    (CallFunction|V6CreditsShow)
    (CallFunction|V6LeadHome))
  (if (and %(sh)s (and (not %(fb)s) (>= %(pt)s %(al)s)))
    %(fb1)s
    (CallFunction|V6SoulConst))
  (if (and (not %(fc)s) (>= %(pt)s %(cv)s))
    %(fc1)s
    (CallFunction|V6Say :Clip (select %(sh)s %(v69)s %(v69k)s)))
  (if (and %(fc)s (and (not %(fd)s) (>= %(t)s (+ %(ve)s %(tv)s))))
    %(fd1)s
    (CallFunction|V6Say :Clip %(v70)s))
  (if (>= %(pt)s %(cr)s)
    %(g)s))
''' % dict(fa=G('bFA'), fa1=S('bFA', 'true'), sh=G('bShare'), fb=G('bFB'), fb1=S('bFB', 'true'), pt=G('PT'), al=G('ConstAlmaLlega'),
           fc=G('bFC'), fc1=S('bFC', 'true'), cv=G('ConstVoz'), v69=G('VoConst69'), v69k=G('VoConst69k'), fd=G('bFD'), fd1=S('bFD', 'true'),
           t=G('T'), ve=G('VoEndT'), tv=G('ConstTrasVoz'), v70=G('VoConst70'), cr=G('CreditosDur'), g=GO('18'))

D['V6F18'] = '''(fn V6F18 ()
  ;; 18 Fin (X9): texto solo "You can take off your headset now." (EndText, sobre el velo) y V6_71; el velo funde a negro en
  ;; Fundido_Dur (V6VeilTick). A Fin_Espera: marca "V6 END" (la lee smoke_obra_v6.py) y reinicia (OpenLevel) o, con -V6Smoke,
  ;; sale del juego.
  (if (not %(fb)s)
    %(fb1)s
    (Rendering|SetVisibility (Variables|Default|GetEndText) true)
    (CallFunction|V6Say :Clip %(v71)s))
  (CallFunction|V6EndShow)
  (if (and (not %(fa)s) (>= %(pt)s %(fe)s))
    %(fa1)s
    (Development|PrintString "V6 END" :bPrintToScreen false)
    (if %(sm)s
      (Game|QuitGame)
      (else
        (Game|OpenLevel(byName) %(lv)s)))))
''' % dict(fb=G('bFB'), fb1=S('bFB', 'true'), v71=G('VoEnd71'), fa=G('bFA'), fa1=S('bFA', 'true'), pt=G('PT'), fe=G('FinEspera'),
           sm=G('bSmoke'), lv=G('LevelName'))

# ================================================================================================= funciones nuevas del director
D['V6DustTick'] = '''(fn V6DustTick (Dt)
  ;; el polvo de viaje: pegado a la camara y orientado con su yaw; Amount sigue a DustTgt (0 / 1) en Final_Anticipo + algo:
  ;; sube con la partida (fase 11) y ralea al llegar al Hall (fase 12) en Trans_VeloAbre. Parametros de M_V6TravelDust_SC:
  ;; Amount, Fwd (direccion de viaje), Speed (cm/s).
  %(da)s
  (bind _yaw (.yaw %(camrot)s))
  (bind _d (Variables|Default|GetDust))
  (Transformation|SetWorldLocation _d %(cam)s)
  (Rendering|Material|SetScalarParameterValueonMaterials _d "Amount" %(dag)s)
  (Rendering|Material|SetVectorParameterValueonMaterials _d "Fwd" %(fwd)s)
  (Rendering|Material|SetScalarParameterValueonMaterials _d "Speed" %(spd)s)
  (Rendering|SetVisibility _d (> %(dag)s 0.001)))
''' % dict(da=S('DustA', '(Math|Interpolation|FInterptoConstant %s %s Dt (/ 1.0 (Math|Float|Max(Float) %s 0.05)))' % (G('DustA'), G('DustTgt'), G('TransVeloAbre'))),
           camrot=CAMROT, cam=CAM, dag=G('DustA'), fwd=FWD, spd=G('DustSpeed'))

D['V6HideCell'] = '''(fn V6HideCell ()
  ;; el oceano "se esconde debajo de la oscuridad": oculta y apaga el tick de todo lo que NO estaba en el censo del arranque
  ;; (Known = el persistente), salvo el director del dibujo, sus trazos y su mesa (el dibujo vuelve en resultados) y el pawn.
  ;; VERIFICAR NODO: Utilities|Array|ContainsItem (no aparece en las fuentes que compilaron; si no existe: Array|Find >= 0).
  (bind _tb (Actor|GetActorOfClass "%(tb)s"))
  (for _a (Actor|GetAllActorsOfClass "/Script/Engine.Actor")
    (bind _nm (Utilities|GetObjectName _a))
    (if (and (not (Utilities|Array|ContainsItem %(known)s _a)) (and (!= _a _tb) (and (!= _a %(pawn)s) (and (not (Utilities|String|Contains _nm "TBStroke")) (and (not (Utilities|String|Contains _nm "DrawTable")) (not (Utilities|String|Contains _nm "SeqRig")))))))
      (Rendering|SetActorHiddenInGame _a true)
      (Actor|Tick|SetActorTickEnabled :self _a :bEnabled false)))
  %(p)s)
''' % dict(tb=C_TB, known=G('Known'), pawn=PAWN, p=P('V6: se oculta el entorno de V6_Surrounding (queda el dibujo)'))

D['V6HudVanish'] = '''(fn V6HudVanish ()
  ;; FinalStart de la Obra: el HUD se va con el oscuro (el alma ya salio de el)
  %s)
''' % valid(G('Hud'), '(Class|BPHUDArtSC|HUDVanish %s)' % HUDART)

TB_GET = '(bind _tb (Actor|GetActorOfClass "%s"))' % C_TB
D['V6SketchVanish'] = '''(fn V6SketchVanish ()
  ;; el dibujo se des-dibuja (SketchVanish de BP_TBDirector_NC, firma de out/t01.json)
  %s
  %s)
''' % (TB_GET, valid('_tb', '(Class|BPTBDirectorNC|SketchVanish _tb)\n' + P('V6: el dibujo se entrega al alma')))
D['V6SketchAppear'] = '''(fn V6SketchAppear ()
  ;; "and what you carry inside": el dibujo se dibuja en V6SketchTP (SketchAppear)
  %s
  %s)
''' % (TB_GET, valid('_tb', '(Class|BPTBDirectorNC|SketchAppear _tb)\n' + P('V6: el dibujo vuelve en resultados')))
D['V6SketchPlace'] = '''(fn V6SketchPlace ()
  ;; PlaceSketch(Xf, Size) en V6SketchTP (27 grados a la derecha, 1,5 m), oculto hasta la marca. Size = SketchSize (36 cm).
  ;; VERIFICAR: la unidad de Size (la Obra pasaba 55 x escala del TP) y como se fija el giro de 12 grados/s del dibujo.
  %(tb)s
  (bind _tps (Actor|GetAllActorswithTag %(tag)s))
  (if (> %(n)s 0)
    %(v)s))
''' % dict(tb=TB_GET, tag=G('SketchTag'), n=LEN('_tps'),
           v=valid('_tb', '(Class|BPTBDirectorNC|PlaceSketch :self _tb :Xf (Math|Transform|MakeTransform :Location (Transformation|GetActorLocation (Utilities|Array|Get(acopy) _tps 0)) :Rotation (Transformation|GetActorRotation (Utilities|Array|Get(acopy) _tps 0))) :Size %s)' % G('SketchSize'), ind='    '))

D['V6SoulFreeCalc'] = '''(fn V6SoulFreeCalc ()
  ;; bFree <- Soul.Mode == SoulFreeMode. Mode 7 = libre (tracker BP_SoulV6_SC: 0 oculto ... 7 libre ... 12 al pecho).
  %s
  %s)
''' % (S('bFree', 'false'), valid(G('Soul'), S('bFree', '(== (%sGetMode %s) %s)' % (SOUL, G('Soul'), G('SoulFreeMode')))))

LEAD = '(bind _l (Actor|GetAllActorswithTag %s))' % G('LeadTag')
D['V6SoulFollow'] = '''(fn V6SoulFollow ()
  ;; Soul.Follow(V6LeadTP): frenada fisica detras de lo que el Hall lleva delante. firma real (T12): Follow(Target).
  %s
  (if (> %s 0)
    %s))
''' % (LEAD, LEN('_l'), valid(G('Soul'), '(%sFollow :self %s :Target (Utilities|Array|Get(acopy) _l 0))' % (SOUL, G('Soul')), ind='  '))
D['V6SoulRest'] = '''(fn V6SoulRest ()
  ;; Soul.RestAt(V6SoulRestTP): se posa a la izquierda del panel y respira. firma real (T12): RestAt(Target).
  (bind _tps (Actor|GetAllActorswithTag %s))
  (if (> %s 0)
    %s))
''' % (G('SoulRestTag'), LEN('_tps'), valid(G('Soul'), '(%sRestAt :self %s :Target (Utilities|Array|Get(acopy) _tps 0))' % (SOUL, G('Soul')), ind='  '))
D['V6SoulKeep'] = '''(fn V6SoulKeep ()
  ;; KEEP: Soul.KeepTo(camara): va al pecho y se disuelve con pulso haptico (Comp_Guarda). VERIFICAR la firma y el tipo del
  ;; parametro (aca: el PlayerCameraManager, que es un actor).
  %s)
''' % valid(G('Soul'), '(%sKeepTo :self %s :Camera (Game|GetPlayerCameraManager 0))' % (SOUL, G('Soul')))
D['V6SoulConst'] = '''(fn V6SoulConst ()
  ;; SHARE: Soul.ToConst(V6LeadTP en su casa): llega volando a la constelacion (Const_AlmaLlega). firma real (T12): ToConst(Target).
  %s
  (if (> %s 0)
    %s))
''' % (LEAD, LEN('_l'), valid(G('Soul'), '(%sToConst :self %s :Target (Utilities|Array|Get(acopy) _l 0))' % (SOUL, G('Soul')), ind='  '))

GUIONES = ['BP_StageEntering_V6_SC', 'BP_StageRecognizing_V6_SC', 'BP_StageLoving_V6_SC', 'BP_StageAttracting_V6_SC', 'BP_StageSurrounding_V6_SC']
RES_READ = {
    0: [('ResScores', 'GetResScores')],
    1: [('ResBeats', 'GetResBeats')],
    2: [('ResFocusSec', 'GetResFocusSec'), ('ResFocusTotal', 'GetResFocusTotal'), ('ResMerged', 'GetResMerged')],
    3: [('ResNotesV', 'GetResNotesV'), ('ResNotesPh', 'GetResNotesPh'), ('ResNotesVel', 'GetResNotesVel')],
    4: [('ResInk', 'GetResInk'), ('ResStrokes', 'GetResStrokes')],
}
D['V6ResRead'] = '''(fn V6ResRead ()
  ;; fase 7 (despues de StageOutro): copia los Res* del guion de la etapa K al director. Con el stub no hay datos (quedan
  ;; los de defecto: -1 / vacio = la ventana muestra "--").
  (if (not %s)
    (switch Utilities|FlowControl|Switch|SwitchonInt %s
%s)))
''' % (G('bUseStub'), G('K'), '\n'.join('      (:%d\n        (CallFunction|V6Res%d))' % (k, k) for k in range(5)))
for k, bp in enumerate(GUIONES):
    body = '\n'.join(S(var, '(Class|%s|%s _s)' % (O6.DN(bp), getter)) for var, getter in RES_READ[k])
    D['V6Res%d' % k] = '''(fn V6Res%d ()
  (bind _s (Actor|GetActorOfClass "%s"))
  %s)
''' % (k, O6.CLS(bp), valid('_s', body + '\n' + P('V6: resultados de la etapa %d leidos' % k)))

RP = lambda var, src: '(Class|BPResultsV6SC|Set%s :self %s :%s %s)' % (var, G('Results'), var, G(src))
D['V6ResPush'] = '''(fn V6ResPush ()
  ;; los datos de las cinco etapas al panel (setters de BP_ResultsV6_SC con palabras clave, dsl.md)
  %s)
''' % valid(G('Results'), '\n'.join([RP('BreathScores', 'ResScores'), RP('Beats', 'ResBeats'), RP('FocusSec', 'ResFocusSec'),
                                     RP('FocusTotal', 'ResFocusTotal'), RP('Merged', 'ResMerged'), RP('NotesV', 'ResNotesV'),
                                     RP('NotesPh', 'ResNotesPh'), RP('NotesVel', 'ResNotesVel'), RP('Ink', 'ResInk'), RP('Strokes', 'ResStrokes')]))

D['V6ResBuildTick'] = '''(fn V6ResBuildTick ()
  ;; un paso de Build por cuadro, oculto, durante el viaje (y el regreso, por el arranque de debug 6). bResBuilt <- GetBuilt
  ;; (sin panel: true, para no trabar el viaje).
  %s)
''' % valid(G('Results'), '(if (not (Class|BPResultsV6SC|GetBuilt %(r)s))\n  (Class|BPResultsV6SC|Build :self %(r)s :Step %(bs)s)\n  %(bsp)s)\n%(rb)s'
            % dict(r=G('Results'), bs=G('BuildStep'), bsp=S('BuildStep', '(+ %s 1)' % G('BuildStep')), rb=S('bResBuilt', '(Class|BPResultsV6SC|GetBuilt %s)' % G('Results'))),
            S('bResBuilt', 'true'))

D['V6ResShow'] = '''(fn V6ResShow ()
  %s)
''' % valid(G('Results'), '(Class|BPResultsV6SC|Show %s)\n%s' % (G('Results'), P('V6: aparece el panel de resultados')))

D['V6ResCues'] = '''(fn V6ResCues ()
  ;; con V6_63 sonando: a VoStartT + Res_Voz63_Cues[n] -> n < 4: Results.Light(n) (breath, heartbeat, focus, melody);
  ;; n = 4 ("what you carry inside"): el dibujo se dibuja
  (if (and %(said)s (and (< %(ln)s 5) (>= %(t)s (+ %(vs)s %(cue)s))))
    (if (< %(ln)s 4)
      (CallFunction|V6ResLight)
      (else
        (CallFunction|V6SketchAppear)))
    %(lnp)s))
''' % dict(said=G('bSaid'), ln=G('LightN'), t=G('T'), vs=G('VoStartT'), cue=AR('ResVoz63Cues', '(Math|Integer|Min(Integer) %s 4)' % G('LightN')), lnp=S('LightN', '(+ %s 1)' % G('LightN')))
D['V6ResLight'] = '''(fn V6ResLight ()
  %s)
''' % valid(G('Results'), '(Class|BPResultsV6SC|Light :self %s :K %s)' % (G('Results'), G('LightN')))

D['V6RigFind'] = '''(fn V6RigFind ()
  ;; el BP_SeqRig_SC de la mano elegida (DemoRig / DemoRigL del persistente, T10) y su laser de resultados
  (for _r (Actor|GetAllActorsOfClass "%(rig)s")
    (if (== (Class|BPSeqRigSC|GetRightHanded _r) %(right)s)
      %(sr)s))
  %(v)s)
''' % dict(rig=C_RIG, right=G('bRight'), sr=S('Rig', '_r'), v=valid(G('Rig'), '(Class|BPSeqRigSC|ResultsBeam %s true)\n%s' % (G('Rig'), P('V6: laser de resultados')),
                                                                     P('V6: ATENCION - no hay BP_SeqRig_SC de esa mano')))

D['V6ResHover'] = '''(fn V6ResHover ()
  ;; el laser sobre el panel, el alma o el dibujo -> Results.HoverAt (elige el elemento mas cercano al punto del laser) ->
  ;; HoverId; se cuentan los seis vistos (Seen) para salir antes de la exploracion.
  (Utilities|IsValid %(rig)s
    (:"Is Valid"
      %(v)s)))
''' % dict(rig=G('Rig'), v=valid(G('Results'), '''(Class|BPResultsV6SC|HoverAt :self %(r)s :Loc (Class|BPSeqRigSC|GetBeamHitLoc %(rig)s) :bHit (and (Class|BPSeqRigSC|GetBeamHit %(rig)s) (== (Class|BPSeqRigSC|GetBeamHitActor %(rig)s) %(r)s)))
(bind _h (Class|BPResultsV6SC|GetHoverId %(r)s))
(if (and (>= _h 0) (not (Utilities|Array|Get(acopy) %(seen)s (Math|Integer|Max(Integer) _h 0))))
  (Utilities|Array|SetArrayElem %(seen)s _h true)
  %(snp)s
  (if (and (>= %(sn)s 6) (< %(asa)s 0.0))
    %(as1)s))''' % dict(r=G('Results'), rig=G('Rig'), seen=G('Seen'), snp=S('SeenN', '(+ %s 1)' % G('SeenN')), sn=G('SeenN'), asa=G('AllSeenAt'),
                       as1=S('AllSeenAt', G('PT'))), ind='    '))

D['V6ResOut'] = '''(fn V6ResOut ()
  ;; ShareResOut de la Obra: se van el panel, el laser y el dibujo; el boton elegido se funde (un IsValid por funcion)
  (CallFunction|V6SketchVanish)
  (CallFunction|V6ResHide)
  (CallFunction|V6RigOff)
  (CallFunction|V6BtnGone))
'''
D['V6ResHide'] = '''(fn V6ResHide ()
  %s)
''' % valid(G('Results'), '(Class|BPResultsV6SC|Hide %s)' % G('Results'))
D['V6RigOff'] = '''(fn V6RigOff ()
  %s)
''' % valid(G('Rig'), '(Class|BPSeqRigSC|ResultsBeam %s false)' % G('Rig'))
D['V6BtnGone'] = '''(fn V6BtnGone ()
  (bind _c (select %s %s %s))
  %s)
''' % (G('bShare'), G('BtnYes'), G('BtnNo'), valid('_c', '(Class|BPShareButtonSC|Vanish _c)'))

D['V6TpEye'] = '''(fn V6TpEye ()
  ;; V6SoulRestTP y V6SketchTP (persistente, a la altura de ojos de StopCard) se corrigen UNA vez con la altura real de la cabeza
  (if (not %(te)s)
    %(te1)s
    (bind _dz %(dz)s)
    (for _a (Actor|GetAllActorswithTag %(st)s)
      (Transformation|SetActorLocation _a (+ (Transformation|GetActorLocation _a) (Math|Vector|MakeVector 0.0 0.0 _dz)) false true))
    (for _b (Actor|GetAllActorswithTag %(kt)s)
      (Transformation|SetActorLocation _b (+ (Transformation|GetActorLocation _b) (Math|Vector|MakeVector 0.0 0.0 _dz)) false true))))
''' % dict(te=G('bTpEyed'), te1=S('bTpEyed', 'true'), dz=DZ, st=G('SoulRestTag'), kt=G('SketchTag'))

D['V6AlmaRes'] = '''(fn V6AlmaRes ()
  ;; Alma en resultados: AlmaResDeg (-45 = izquierda) desde el frente del usuario, a AlmaResDist, a la altura de los ojos,
  ;; escala AlmaResScl (V6AlmaTick la lleva). Usa el TP ObraAlmaA del persistente.
  (bind _yaw (+ (.yaw (Transformation|GetActorRotation %(pawn)s)) %(deg)s))
  (bind _ta (Actor|GetAllActorswithTag %(tag)s))
  (if (> %(n)s 0)
    (Transformation|SetActorLocation (Utilities|Array|Get(acopy) _ta 0) (+ %(cam)s (* %(fwd)s %(dist)s)) false true)
    %(scl)s
    %(v)s))
''' % dict(pawn=PAWN, deg=G('AlmaResDeg'), tag=G('AlmaTagA'), n=LEN('_ta'), cam=CAM, fwd=FWD, dist=G('AlmaResDist'),
           scl=S('AlmaScl', G('AlmaResScl')), v=valid(G('Alma'), '(Class|BPAlmaSC|AppearAt %s :PointTag %s)' % (G('Alma'), G('AlmaTagA')), ind='  '))
D['V6AlmaExit'] = '''(fn V6AlmaExit ()
  ;; KEEP: Alma va a la puerta (TP hall_alma_exit de V6_Hall) y la seguimos
  %s)
''' % valid(G('Alma'), '(Class|BPAlmaSC|MoveTo %s :PointTag %s)' % (G('Alma'), G('AlmaExitTag')))

BTN_PLACE = '''(Transformation|SetActorLocationAndRotation %(b)s (+ %(cam)s (+ (* %(fwd)s %(bd)s) (+ (* (Math|Vector|MakeVector (* -1.0 (Math|Trig|Sin(Degrees) _yaw)) (Math|Trig|Cos(Degrees) _yaw) 0.0) (* %(sg)s %(bs)s)) (Math|Vector|MakeVector 0.0 0.0 (* -1.0 %(dn)s))))) (Math|Rotator|MakeRotator 0.0 %(tl)s (+ _yaw 180.0)) false true)
(Collision|SetActorEnableCollision %(b)s true)
(Class|BPShareButtonSC|Appear %(b)s)'''
D['V6BtnShow'] = '''(fn V6BtnShow ()
  ;; SHARE (share_yes) a la izquierda y KEEP (share_no) a la derecha: BtnDist frente al usuario, BtnDown bajo los ojos,
  ;; +-BtnSide, inclinados BtnTilt (como FinShow de la demo). KEEP lleva su placa (KeepMI, slot 1 de la Plate).
  ;; VERIFICAR: que share_yes / share_no sigan en L_SoulCharger_V6 (los de la Obra) y que exista MI_V6Btn_Keep_SC
  ;; (textura KEEP con tools/bp_fuentes/Demo/gen_text.py).
  (bind _ys (Actor|GetAllActorsOfClasswithTag "%(btn)s" %(yt)s))
  (bind _ns (Actor|GetAllActorsOfClasswithTag "%(btn)s" %(nt)s))
  (if (> %(ny)s 0)
    %(sy)s)
  (if (> %(nn)s 0)
    %(sn)s)
  (CallFunction|V6BtnYes)
  (CallFunction|V6BtnNo)
  (CallFunction|V6BtnArm))
''' % dict(btn=C_BTN, yt=G('ShareYesTag'), nt=G('ShareNoTag'), ny=LEN('_ys'), nn=LEN('_ns'),
           sy=S('BtnYes', '(Utilities|Array|Get(acopy) _ys 0)'), sn=S('BtnNo', '(Utilities|Array|Get(acopy) _ns 0)'))
YAWB = '(bind _yaw (.yaw (Transformation|GetActorRotation %s)))' % PAWN
D['V6BtnYes'] = '''(fn V6BtnYes ()
  %s
  %s)
''' % (YAWB, valid(G('BtnYes'), BTN_PLACE % dict(b=G('BtnYes'), cam=CAM, fwd=FWD, bd=G('BtnDist'), sg='-1.0', bs=G('BtnSide'), dn=G('BtnDown'), tl=G('BtnTilt'))))
D['V6BtnNo'] = '''(fn V6BtnNo ()
  %s
  %s)
''' % (YAWB, valid(G('BtnNo'), BTN_PLACE % dict(b=G('BtnNo'), cam=CAM, fwd=FWD, bd=G('BtnDist'), sg='1.0', bs=G('BtnSide'), dn=G('BtnDown'), tl=G('BtnTilt'))
                                                           + '\n(Rendering|Material|SetMaterial (Class|BPShareButtonSC|GetPlate %s) 1 %s)\n%s' % (G('BtnNo'), G('KeepMI'), P('V6: aparecen SHARE y KEEP'))))
D['V6BtnArm'] = '''(fn V6BtnArm ()
  ;; el contador de gatillos del rig arranca donde esta: solo un gatillo NUEVO elige
  %s)
''' % valid(G('Rig'), S('LastPressN', '(Class|BPSeqRigSC|GetResPressN %s)' % G('Rig')))

D['V6BtnPick'] = '''(fn V6BtnPick ()
  ;; FinPick de la demo para los dos botones: hover = el laser sobre el boton y el boton ya aparecido; un gatillo nuevo
  ;; (ResPressN cambio) sobre uno de los dos elige.
  %s)
''' % valid(G('Rig'), '''(bind _hit (Class|BPSeqRigSC|GetBeamHitActor %(rig)s))
(bind _hy (and (== _hit %(y)s) (>= (Class|BPCAppearLuzSC|GetAppearT (Class|BPShareButtonSC|GetAppearLuz %(y)s)) 0.999)))
(bind _hn (and (== _hit %(n)s) (>= (Class|BPCAppearLuzSC|GetAppearT (Class|BPShareButtonSC|GetAppearLuz %(n)s)) 0.999)))
(bind _rp (Class|BPSeqRigSC|GetResPressN %(rig)s))
(Class|BPShareButtonSC|SetHover %(y)s _hy)
(Class|BPShareButtonSC|SetHover %(n)s _hn)
(if (!= _rp %(lp)s)
  %(lps)s
  (if (and (not %(pk)s) (or _hy _hn))
    %(sh)s
    %(pk1)s))''' % dict(rig=G('Rig'), y=G('BtnYes'), n=G('BtnNo'), lp=G('LastPressN'), lps=S('LastPressN', '_rp'), pk=G('bPicked'),
                       sh=S('bShare', '_hy'), pk1=S('bPicked', 'true')))
D['V6BtnChosen'] = '''(fn V6BtnChosen ()
  ;; el elegido se aprieta (Press) y vibra la mano (SeqRig.Pulse); el otro se funde
  (bind _c (select %(sh)s %(y)s %(n)s))
  (bind _o (select %(sh)s %(n)s %(y)s))
  (Development|PrintString (Utilities|String|Append "V6: compartir = " (Utilities|String|ToString(Boolean) %(sh)s)) :bPrintToScreen false)
  %(v)s)
''' % dict(sh=G('bShare'), y=G('BtnYes'), n=G('BtnNo'),
           v=valid('_c', '(Class|BPShareButtonSC|Press _c)\n' + valid('_o', '(Class|BPShareButtonSC|Vanish _o)\n' + valid(G('Rig'), '(Class|BPSeqRigSC|Pulse :self %s :bRight (Class|BPSeqRigSC|GetRightHanded %s))' % (G('Rig'), G('Rig'))))))

D['V6CreditsShow'] = '''(fn V6CreditsShow ()
  ;; CreditsShow de la Obra: BP_Credits_SC (en el persistente) a la altura de la cabeza y se muestra.
  ;; VERIFICAR: el nombre de la funcion que lo muestra (el read de la Obra la rotula Class|BPSaveMelodySC|Show: colision de
  ;; nombres; la real es BP_Credits_SC.Show). El tracker BP_Credits.md (version vieja) habla de ShowCredits/HideCredits.
  (bind _c (Actor|GetActorOfClass "%s"))
  %s)
''' % (C_CRED, valid('_c', '(Transformation|SetActorLocation _c (+ (Transformation|GetActorLocation _c) (Math|Vector|MakeVector 0.0 0.0 %s)) false true)\n(Class|BPCreditsSC|Show _c)\n%s' % (DZ, P('V6: constelacion y creditos'))))

D['V6LeadHome'] = '''(fn V6LeadHome ()
  ;; V6LeadTP vuelve a su lugar (la pose de Final_AlmaPez de la Obra = el lugar del alma en la constelacion), corregido por la
  ;; altura de la cabeza
  %s
  (if (> %s 0)
    (Transformation|SetActorLocation (Utilities|Array|Get(acopy) _l 0) (+ %s (Math|Vector|MakeVector 0.0 0.0 %s)) false true)))
''' % (LEAD, LEN('_l'), G('LeadHome'), DZ)

D['V6EndShow'] = '''(fn V6EndShow ()
  ;; el texto final frente a la camara (como el titulo, a EndTextDist). VERIFICAR: MI_V6Text_Headset_SC (rectangulo
  ;; f_headset del atlas T_V6Texts, material de texto de T13 con bDisableDepthTest para quedar sobre el velo).
  (bind _yaw (.yaw %(camrot)s))
  (Transformation|SetWorldLocationAndRotation (Variables|Default|GetEndText) (+ %(cam)s (* %(fwd)s %(dist)s)) (Math|Rotator|CombineRotators (Math|Rotator|MakeRotator 90.0 0.0 90.0) (Math|Rotator|MakeRotator 0.0 0.0 _yaw))))
''' % dict(camrot=CAMROT, cam=CAM, fwd=FWD, dist=G('EndTextDist'))

# ================================================================================================= BP_ResultsV6_SC
RB = 'BP_ResultsV6_SC'
RG, RS = mk(RB)
RAR = lambda n, i: '(Utilities|Array|Get(acopy) %s %s)' % (RG(n), i)
R = {}
TEXT, LINE, BEGIN, END, V2, COL, PTS, SC = RD.TEXT, RD.LINE, RD.BEGIN, RD.END, RD.V2, RD.COL, RD.PT, RD.SC
RTX = lambda e: '(Utilities|Array|Get(acopy) (Variables|Default|GetRTs) %s)' % e
CLEAR0 = RD.CLEAR0


def DOWNX(i_expr, k, w, h):
    # = DOWN de results_dsl.py con el indice final como expresion (las franjas)
    return ('(Rendering|ClearRenderTarget2D :TextureRenderTarget %s :ClearColor %s)\n'
            '  (bind (_cv2 _sz2 _ctx2) (Rendering|BeginDrawCanvastoRenderTarget :TextureRenderTarget %s))\n'
            '  (Canvas|DrawTexture _cv2 :RenderTexture %s :ScreenPosition %s :ScreenSize %s :CoordinatePosition %s :CoordinateSize %s '
            ':RenderColor %s :BlendMode "BLEND_Opaque" :Rotation 0.0 :PivotPoint %s)\n'
            '  (Rendering|EndDrawCanvastoRenderTarget :Context _ctx2)') % (
        RTX(i_expr), CLEAR0, RTX(i_expr), RTX(str(k)), V2('0.0', '0.0'), V2('%.1f' % w, '%.1f' % h), V2('0.0', '0.0'), V2('1.0', '1.0'),
        COL(1.0, 1.0, 1.0), V2('0.5', '0.5'))


def ring(cx, cy, r, nseg, th, col):
    step = 360.0 / nseg
    return '''(for _k (range %d)
      (bind _a0 (* %.3f (Math|Conversions|ToFloat(Integer) _k)))
      (bind _a1 (* %.3f (Math|Conversions|ToFloat(Integer) (+ _k 1))))
      %s)''' % (nseg, step, step, LINE(V2('(+ %s (* %s (Math|Trig|Cos(Degrees) _a0)))' % (cx, r), '(+ %s (* %s (Math|Trig|Sin(Degrees) _a0)))' % (cy, r)),
                                     V2('(+ %s (* %s (Math|Trig|Cos(Degrees) _a1)))' % (cx, r), '(+ %s (* %s (Math|Trig|Sin(Degrees) _a1)))' % (cy, r)), th, col))


def target(i, w, h, comp):
    # = target() de results_dsl.py: RT final de 1 px/mm + MID del vidrio (slot 1 = Pane) de la ventana
    return RD.target(i, w, h, comp)


LABEL = lambda s: TEXT(SC(20), SC(26), s, PTS(24), 'false')
NODATA = lambda cx, cy: TEXT(cx, cy, '"--"', PTS(40))
WIN = {0: 'WinBreath', 1: 'WinPulse', 2: 'WinEEG', 3: 'WinCalm'}
STRIP_W, STRIP_H = 800, 90

R['RVEnsure'] = '''(fn RVEnsure ()
  ;; los render targets: 0 BREATH (WinBreath) · 1 HEART (WinPulse) · 2 FOCUS (WinEEG) · 3 MELODY (WinCalm, la alta) · 4 y 5 de
  ;; trabajo (2 px/mm) · 6-11 las seis franjas (titulo + frase) · 12 la pista "Point to look closer" · 13 trabajo de la franja.
  ;; El MID de la franja (StripMID) usa el mismo vidrio M_DemoResPane_SC (parametro Card).
  (if (< (Utilities|Array|Length (Variables|Default|GetRTs)) 14)
    (Utilities|Array|Clear (Variables|Default|GetRTs))
    (Utilities|Array|Clear (Variables|Default|GetMIDs))
    %(t0)s
    %(t1)s
    %(t2)s
    %(t3)s
    %(w4)s
    %(w5)s
    (for _s (range 7)
      (Utilities|Array|Add (Variables|Default|GetRTs) (Rendering|CreateRenderTarget2D :Width %(sw)d :Height %(sh)d :Format "RTF_RGBA8" :ClearColor (Utilities|Struct|MakeLinearColor 0.0 0.0 0.0 0.0) :bAutoGenerateMipMaps false)))
    %(w13)s
    %(smid)s))
''' % dict(t0=target(0, 592, 142, '(Variables|Default|GetWinBreath)'), t1=target(1, 592, 142, '(Variables|Default|GetWinPulse)'),
           t2=target(2, 592, 142, '(Variables|Default|GetWinEEG)'), t3=target(3, 272, 482, '(Variables|Default|GetWinCalm)'),
           w4=RD.work(4, 592, 142), w5=RD.work(5, 272, 482), sw=STRIP_W, sh=STRIP_H, w13=RD.work(13, STRIP_W, STRIP_H),
           smid=RS('StripMID', '(Rendering|Material|CreateDynamicMaterialInstance (Variables|Default|GetStrip) :ElementIndex 0 :SourceMaterial "%s")' % SB.STRIP_MI))

R['RVLabelsOff'] = RD.CODES['ResLabelsOn'].replace('(fn ResLabelsOn', '(fn RVLabelsOff')

R['RVBoot'] = '''(fn RVBoot ()
  ;; nace oculto y sin colision (aparece en Show, fase 13); los textos de la demo (TextRender) siempre ocultos
  (Class|BPCAppearLuzSC|Prepare (Variables|Default|GetAppearLuz))
  (CallFunction|RVLabelsOff)
  (Collision|SetActorEnableCollision self false)
  %(b0)s
  %(h0)s
  (Utilities|Array|Clear %(lit)s)
  (Utilities|Array|Clear %(lt)s)
  (for _i (range 4)
    (Utilities|Array|Add %(lit)s 0.0)
    (Utilities|Array|Add %(lt)s 0.0)))
''' % dict(b0=RS('bBuilt', 'false'), h0=RS('HoverId', '-1'), lit=RG('Lit'), lt=RG('LitTgt'))

R['Build'] = '''(fn Build (Step)
  ;; PLAN T27: arma una ventana por cuadro, oculto, durante el viaje. 0 RTs · 1 BREATH · 2 HEART · 3 FOCUS · 4 MELODY ·
  ;; 5-11 las franjas (6 frases + la pista) · 12 listo (bBuilt). El director llama Build(BuildStep) y suma 1 hasta GetBuilt.
  (if (and (>= Step 5) (< Step 12))
    (CallFunction|RVDrawStrip :I (- Step 5)))
  (if (>= Step 12)
    %(b1)s
    (Development|PrintString "RESULTADOS V6: panel armado" :bPrintToScreen false))
  (switch Utilities|FlowControl|Switch|SwitchonInt Step
    (:0
      (CallFunction|RVEnsure))
    (:1
      (CallFunction|RVDrawBreath))
    (:2
      (CallFunction|RVDrawHeart))
    (:3
      (CallFunction|RVDrawFocus))
    (:4
      (CallFunction|RVDrawMelody))))
''' % dict(b1=RS('bBuilt', 'true'))

# BREATH: un circulo por ciclo guiado (radio con el puntaje), como DrawBreath de la demo (Exp 0)
R['RVDrawBreath'] = '''(fn RVDrawBreath ()
  %(begin)s
  (bind _n (Utilities|Array|Length %(sc)s))
  (bind _sp (/ %(w)s (Math|Float|Max(Float) (Math|Conversions|ToFloat(Integer) _n) 1.0)))
  (for _i (range _n)
    (bind _cx (+ %(x0)s (* _sp (+ (Math|Conversions|ToFloat(Integer) _i) 0.5))))
    (bind _r (Math|Float|Min(Float) (Math|Float|Min(Float) (+ %(r0)s (* %(rk)s (Math|Float|Clamp(Float) (Utilities|Array|Get(acopy) %(sc)s _i) 0.0 1.0))) (* 0.45 _sp)) %(rmax)s))
    %(ring)s)
  (if (== _n 0)
    %(nd)s)
  %(lbl)s
  %(end)s
  %(down)s)
''' % dict(begin=BEGIN(4), sc=RG('BreathScores'), w=SC(552), x0=SC(20), r0=SC(10), rk=SC(44), rmax=SC(46),
           ring=ring('_cx', SC(84), '_r', 40, SC(2.5), COL(0.4, 1.0, 0.85)), nd=NODATA(SC(296), SC(84)), lbl=LABEL(RG('LblBreathT')),
           end=END, down=RD.DOWN(0, 4, 592, 142))

# HEART: un punto por latido sentido (hasta 24) y el total en el rotulo
R['RVDrawHeart'] = '''(fn RVDrawHeart ()
  %(begin)s
  (bind _n (Math|Integer|Min(Integer) (Math|Integer|Max(Integer) %(b)s 0) 24))
  (bind _sp (/ %(w)s 24.0))
  (for _i (range _n)
    (bind _cx (+ %(x0)s (* _sp (+ (Math|Conversions|ToFloat(Integer) _i) 0.5))))
    %(ring)s)
  (if (< %(b)s 0)
    %(nd)s)
  %(lbl)s
  %(end)s
  %(down)s)
''' % dict(begin=BEGIN(4), b=RG('Beats'), w=SC(552), x0=SC(20), ring=ring('_cx', SC(84), SC(8), 20, SC(2.5), COL(1.0, 0.45, 0.4)),
           nd=NODATA(SC(296), SC(84)),
           lbl=LABEL('(select (>= %s 0) (Utilities|String|Append (Utilities|String|Append %s "  -  ") (Utilities|String|Append (Utilities|String|ToString(Integer) %s) " beats felt")) %s)'
                     % (RG('Beats'), RG('LblHeartT'), RG('Beats'), RG('LblHeartT'))), end=END, down=RD.DOWN(1, 4, 592, 142))

# FOCUS: una barra del tiempo en foco (FocusSec / FocusTotal) y las 6 luces reunidas (Merged)
R['RVDrawFocus'] = '''(fn RVDrawFocus ()
  %(begin)s
  (bind _f (Math|Float|Clamp(Float) (/ %(fs)s (Math|Float|Max(Float) %(ft)s 1.0)) 0.0 1.0))
  %(track)s
  (if (>= %(fs)s 0.0)
    %(bar)s)
  (for _i (range 6)
    (bind _cx (+ %(x1)s (* %(dx)s (Math|Conversions|ToFloat(Integer) _i))))
    %(ring)s)
  (if (and (< %(fs)s 0.0) (< %(m)s 0))
    %(nd)s)
  %(lbl)s
  %(end)s
  %(down)s)
''' % dict(begin=BEGIN(4), fs=RG('FocusSec'), ft=RG('FocusTotal'), m=RG('Merged'),
           track=LINE(V2(SC(20), SC(84)), V2(SC(330), SC(84)), SC(8), COL(0.18, 0.18, 0.2)),
           bar=LINE(V2(SC(20), SC(84)), V2('(+ %s (* %s _f))' % (SC(20), SC(310)), SC(84)), SC(8), COL(1.0, 0.75, 0.45)),
           x1=SC(380), dx=SC(32), ring=ring('_cx', SC(84), SC(10), 24, '(select (< _i %s) %s %s)' % (RG('Merged'), SC(5), SC(1.5)),
                                         COL(0.95, 0.85, 1.0)),
           nd=NODATA(SC(296), SC(84)), lbl=LABEL(RG('LblFocusT')), end=END, down=RD.DOWN(2, 4, 592, 142))

# MELODY (la ventana alta, 272 x 482 mm): las notas tocadas como puntos sobre una vuelta (fase del bucle = angulo, voz = radio)
R['RVDrawMelody'] = '''(fn RVDrawMelody ()
  %(begin)s
  (bind _n (Utilities|Array|Length %(nv)s))
  %(guide)s
  (for _e (range _n)
    (bind _ang (- (* 360.0 (Utilities|Array|Get(acopy) %(np)s _e)) 90.0))
    (bind _rr (+ %(r0)s (* %(rk)s (/ (Math|Conversions|ToFloat(Integer) (Utilities|Array|Get(acopy) %(nv)s _e)) (Math|Float|Max(Float) (Math|Conversions|ToFloat(Integer) %(voices)s) 1.0)))))
    (bind _cx (+ %(cx)s (* _rr (Math|Trig|Cos(Degrees) _ang))))
    (bind _cy (+ %(cy)s (* _rr (Math|Trig|Sin(Degrees) _ang))))
    (bind _dr (+ %(d0)s (* %(dk)s (Math|Float|Clamp(Float) (Utilities|Array|Get(acopy) %(nvel)s _e) 0.0 1.0))))
    %(dot)s)
  (if (== _n 0)
    %(nd)s)
  %(lbl)s
  %(end)s
  %(down)s)
''' % dict(begin=BEGIN(5), nv=RG('NotesV'), np=RG('NotesPh'), nvel=RG('NotesVel'), voices=RG('Voices'),
           guide=ring(SC(136), SC(260), SC(100), 48, SC(1.5), COL(0.22, 0.22, 0.26)),
           r0=SC(40), rk=SC(70), cx=SC(136), cy=SC(260), d0=SC(3), dk=SC(5),
           dot=ring('_cx', '_cy', '_dr', 10, SC(2.5), COL(0.95, 0.7, 0.4)), nd=NODATA(SC(136), SC(260)),
           lbl=TEXT(SC(136), SC(46), RG('LblMelodyT'), PTS(26)), end=END, down=RD.DOWN(3, 5, 272, 482))

R['RVDrawStrip'] = '''(fn RVDrawStrip (I)
  ;; franja I (0-5): titulo (em 20 mm) + frase (em 26 mm) de GUION §11.2; I = 6: la pista. Se hornea una vez (Build).
  %(begin)s
  (if (< I 6)
    %(t1)s
    %(t2)s
    (else
      %(t3)s))
  %(end)s
  %(down)s)
''' % dict(begin=BEGIN(13), t1=TEXT(SC(400), SC(26), '(Utilities|Array|Get(acopy) %s I)' % RG('Titles'), PTS(20)),
           t2=TEXT(SC(400), SC(62), '(Utilities|Array|Get(acopy) %s I)' % RG('Phrases'), PTS(26)),
           t3=TEXT(SC(400), SC(45), RG('HintText'), PTS(26)), end=END, down=DOWNX('(+ I 6)', 13, STRIP_W, STRIP_H))

R['RVPlace'] = RD.CODES['ResPlace'].replace('(fn ResPlace', '(fn RVPlace').replace(
    '(Actor|GetActorOfClass "/Script/Engine.PlayerStart")', '(Game|GetPlayerPawn 0)')
assert 'GetPlayerPawn' in R['RVPlace']

SPOT = lambda comp, tag: '''(bind _t%(c)s (Actor|GetAllActorswithTag %(tag)s))
  (if (> (Utilities|Array|Length _t%(c)s) 0)
    (Transformation|SetWorldLocation (Variables|Default|Get%(c)s) (Transformation|GetActorLocation (Utilities|Array|Get(acopy) _t%(c)s 0))))''' % dict(c=comp, tag=tag)
R['Show'] = '''(fn Show ()
  ;; PLAN T27 Show(): el panel a Dist frente al usuario (con el yaw del pawn, en StopCard) y Drop abajo; el marco y la cinta;
  ;; el tinte; luz primero (AppearLuz); colision para el laser; las esferas de apuntar en el alma y el dibujo; la franja con
  ;; la pista. Las ventanas quedan apagadas hasta Light(k).
  (CallFunction|RVPlace)
  (Rendering|Material|SetMaterial (Variables|Default|GetBase) 0 (Variables|Default|GetBodyMat))
  (Rendering|Material|SetMaterial (Variables|Default|GetBase) 1 (Variables|Default|GetRingMat))
  (Rendering|Material|SetVectorParameterValueonMaterials (Variables|Default|GetSheet) "Color" (Math|Conversions|ToVector(LinearColor) %(tint)s))
  (Rendering|Material|SetScalarParameterValueonMaterials (Variables|Default|GetSheet) "Base" 0.16)
  (Rendering|Material|SetScalarParameterValueonMaterials (Variables|Default|GetSheet) "Opacity" 0.45)
  %(spot1)s
  %(spot2)s
  (Rendering|Material|SetTextureParameterValue %(smid)s "Card" %(hint)s)
  (Collision|SetActorEnableCollision self true)
  (Class|BPCAppearLuzSC|Appear (Variables|Default|GetAppearLuz))
  %(sh)s
  (Development|PrintString "RESULTADOS V6: aparece el panel" :bPrintToScreen false))
''' % dict(tint=RG('Tint'), spot1=SPOT('SoulHit', RG('SoulTag')), spot2=SPOT('SketchHit', RG('SketchTag')), smid=RG('StripMID'),
           hint=RTX('12'), sh=RS('bShown', 'true'))
R['Hide'] = '''(fn Hide ()
  (Class|BPCAppearLuzSC|Vanish (Variables|Default|GetAppearLuz))
  (Collision|SetActorEnableCollision self false)
  %s
  (Development|PrintString "RESULTADOS V6: se va el panel" :bPrintToScreen false))
''' % RS('bShown', 'false')
R['Light'] = '''(fn Light (K)
  ;; PLAN T27 Light(k): se enciende la ventana K (0 breath, 1 heartbeat, 2 focus, 3 melody) con su tic de cristal
  (Utilities|Array|SetArrayElem %s K 1.0)
  (Audio|PlaySoundatLocation %s (Transformation|GetActorLocation)))
''' % (RG('LitTgt'), RG('LightSound'))
R['Hover'] = '''(fn Hover (Id)
  ;; PLAN T27 Hover(id): -1 nada (la franja muestra la pista) · 0-3 ventanas · 4 el alma · 5 el dibujo
  (CallFunction|RVHoverSet :Id Id))
'''
R['HoverAt'] = '''(fn HoverAt (Loc bHit)
  ;; el punto del laser -> el elemento mas cercano dentro de su radio (HoverR): ventanas por su centro LOCAL (HoverLoc,
  ;; VERIFICAR: medirlos) y el alma y el dibujo por sus esferas. Como ResultsHover de la Obra (punto del laser en el marco).
  ;; VERIFICAR NODO: Math|Transform|TransformLocation (la Obra usaba InverseTransformLocation).
  (bind _xf (Transformation|GetActorTransform))
  %(b0)s
  %(d0)s
  (for _i (range 4)
    (bind _d (Math|Vector|Distance(Vector) Loc (Math|Transform|TransformLocation _xf (Utilities|Array|Get(acopy) %(hl)s _i))))
    (if (and (< _d (Utilities|Array|Get(acopy) %(hr)s _i)) (< _d %(bd)s))
      %(bd1)s
      %(bi1)s))
  (bind _ds (Math|Vector|Distance(Vector) Loc (Transformation|GetWorldLocation (Variables|Default|GetSoulHit))))
  (if (and (< _ds (Utilities|Array|Get(acopy) %(hr)s 4)) (< _ds %(bd)s))
    %(bds)s
    %(bis)s)
  (bind _dk (Math|Vector|Distance(Vector) Loc (Transformation|GetWorldLocation (Variables|Default|GetSketchHit))))
  (if (and (< _dk (Utilities|Array|Get(acopy) %(hr)s 5)) (< _dk %(bd)s))
    %(bdk)s
    %(bik)s)
  (CallFunction|RVHoverSet :Id (select bHit %(bi)s -1)))
''' % dict(b0=RS('HBest', '-1'), d0=RS('HBestD', '100000.0'), hl=RG('HoverLoc'), hr=RG('HoverR'), bd=RG('HBestD'), bd1=RS('HBestD', '_d'),
           bi1=RS('HBest', '_i'), bds=RS('HBestD', '_ds'), bis=RS('HBest', '4'), bdk=RS('HBestD', '_dk'), bik=RS('HBest', '5'), bi=RG('HBest'))
# (agente Unreal, fase C) PLAN B de la franja: el texto sale del atlas T_V6TextsRes (rectangulo por elemento, como el panel
# de instrucciones), no del render target (que salia vacio). StripRect[j] = (x, y, w) del atlas; StripMeta[j] = (VS, ancho cm, alto cm).
R['RVHoverSet'] = '''(fn RVHoverSet (Id)
  (if (!= Id %(h)s)
    %(h1)s
    (bind _j (Math|Integer|Max(Integer) Id 0))
    (Rendering|Material|SetVectorParameterValueonMaterials (Variables|Default|GetStrip) "Rect" (Utilities|Array|Get(acopy) %(sr)s _j))
    (Rendering|Material|SetScalarParameterValueonMaterials (Variables|Default|GetStrip) "VS" (.x (Utilities|Array|Get(acopy) %(sm)s _j)))
    (Transformation|SetRelativeScale3D (Variables|Default|GetStrip) (Math|Vector|MakeVector (/ (.y (Utilities|Array|Get(acopy) %(sm)s _j)) 100.0) (/ (.z (Utilities|Array|Get(acopy) %(sm)s _j)) 100.0) 1.0))
    (if (>= Id 0)
      (Audio|PlaySoundatLocation %(snd)s (Transformation|GetActorLocation)))))
''' % dict(h=RG('HoverId'), h1=RS('HoverId', 'Id'), sr=RG('StripRect'), sm=RG('StripMeta'), snd=RG('HoverSound'))

_fade = '\n  '.join(('(Utilities|Array|SetArrayElem %(lit)s %(i)d (Math|Interpolation|FInterpTo %(li)s %(lt)s Dt %(rate)s))\n'
                     '  (Rendering|Material|SetScalarParameterValueonMaterials (Variables|Default|Get%(w)s) "Fade" (* _k (* %(li)s (+ 1.0 (select (== %(h)s %(i)d) %(hb)s 0.0)))))')
                    % dict(lit=RG('Lit'), i=i, li=RAR('Lit', i), lt=RAR('LitTgt', i), rate=RG('LitRate'), w=WIN[i], h=RG('HoverId'), hb=RG('HoverBoost'))
                    for i in range(4))
R['RVTick'] = '''(fn RVTick (Dt)
  ;; el contenido se funde con la aparicion (AppearT 0,6 -> 1, ResTick de la demo) por la luz de cada ventana (Light), y la
  ;; ventana apuntada se aclara (HoverBoost). La franja sigue a la aparicion. Lit se escribe ANTES de leerse (gotcha 409).
  (bind _at (Class|BPCAppearLuzSC|GetAppearT (Variables|Default|GetAppearLuz)))
  (bind _m (Math|Float|MapRangeClamped _at 0.6 1.0 0.0 1.0))
  (bind _k (* _m (* _m (- 3.0 (* 2.0 _m)))))
  %s
  (bind _ks (* _k (select (>= (Variables|Z-Estado|GetHoverId) 0) 1.0 0.0)))
  (Rendering|Material|SetScalarParameterValueonMaterials (Variables|Default|GetStrip) "Fade" _ks)
  (Rendering|SetVisibility (Variables|Default|GetStrip) (> _ks 0.001)))
''' % _fade
R_EVG = '''(event EventBeginPlay
  (CallFunction|RVBoot))
(event EventTick (DeltaSeconds)
  (CallFunction|RVTick :Dt (Math|Float|Min(Float) DeltaSeconds 0.05)))
'''


# ---- (agente Unreal, B2) arreglo de UX de la fase 5: Alma se corre al costado durante el final de la bienvenida y el
# panel abre cuando llego (Alma_AlLadoDur, fila nueva de la Partitura). Antes el panel se abria con Alma al frente y la tapaba.
D['V6F04'] = '''(fn V6F04 ()
  ;; 4 Abre y bienvenida: Alma al centro a Alma_EntraTrasVelo; VoWelcome[K] Alma_VozRetardo despues; Alma_AlLadoDur antes
  ;; del fin de la voz se corre al costado (sc<K>_alma_side); sale Instr_SolapeVoz antes del fin de la voz.
  (if (and (not %(fa)s) (>= %(pt)s %(entra)s))
    %(fa1)s
    %(as0)s
    (CallFunction|V6AlmaIn))
  (if (and (not %(fb)s) (>= %(pt)s (+ %(entra)s %(vozr)s)))
    %(fb1)s
    (CallFunction|V6Say :Clip (Utilities|Array|Get(acopy) %(vow)s %(k)s)))
  (if (and %(fb)s (and (< %(asat)s 0.0) (>= %(t)s (- %(voe)s %(lado)s))))
    %(ast)s
    (CallFunction|V6AlmaAside))
  (if (and %(fb)s (>= %(t)s (- %(voe)s %(solape)s)))
    %(go5)s))
''' % dict(fa=G('bFA'), fa1=S('bFA', 'true'), fb=G('bFB'), fb1=S('bFB', 'true'), pt=G('PT'), t=G('T'), entra=G('AlmaEntraTrasVelo'),
           vozr=G('AlmaVozRetardo'), vow=G('VoWelcome'), k=G('K'), asat=G('AsideAt'), as0=S('AsideAt', '-1.0'), ast=S('AsideAt', G('T')),
           voe=G('VoEndT'), lado=G('AlmaAlLadoDur'), solape=G('InstrSolapeVoz'), go5=GO('5'))
D['V6F05'] = '''(fn V6F05 ()
  ;; 5 Instrucciones: si Alma todavia no se corrio, se corre ahora; el panel (StageIntro) abre recien cuando Alma llego al
  ;; costado (AsideAt + Alma_AlLadoDur). Sale con bInstrReady del guion (tope Instr_Tope[K]).
  (if (not %(fa)s)
    %(fa1)s
    (if (< %(asat)s 0.0)
      %(ast)s
      (CallFunction|V6AlmaAside)))
  (if (and (not %(fb)s) (>= %(t)s (+ %(asat)s %(lado)s)))
    %(fb1)s
    %(v1)s
    (CallFunction|V6StageCall)
    %(p)s)
  (if %(fb)s
    (CallFunction|V6StageRead))
  (if (and %(fb)s (or %(ready)s (>= %(pt)s (Utilities|Array|Get(acopy) %(tope)s %(k)s))))
    %(go6)s))
''' % dict(fa=G('bFA'), fa1=S('bFA', 'true'), fb=G('bFB'), fb1=S('bFB', 'true'), asat=G('AsideAt'), ast=S('AsideAt', G('T')), t=G('T'),
           pt=G('PT'), lado=G('AlmaAlLadoDur'), v1=S('Verb', '1'), ready=G('bReady'), tope=G('InstrTope'), k=G('K'), go6=GO('6'),
           p=P('V6: panel de instrucciones (Alma ya al costado)'))
D['V6SoulOverVeil'] = '''(fn V6SoulOverVeil ()
  ;; el alma se dibuja SOBRE el velo negro de la carga final y del viaje (VERIFICACION 1): Soul.OverVeil
  (Utilities|IsValid %(soul)s
    (:"Is Valid"
      (Class|BPSoulV6SC|OverVeil %(soul)s))))
''' % dict(soul=G('Soul'))


# (agente Unreal, B2) BP_SoulV6_SC.OverVeil: los cuerpos y anillos "normales" toman el material de HUD (sin prueba de
# profundidad: el anillo normal es OPACO y el velo lo tapaba) y todo el alma sube su orden de translucidez por encima del velo
# (32600). Se llama una vez, al empezar la carga final; la obra no vuelve atras (el OpenLevel del final reinicia todo).
SOULC = {'OverVeil': '''(fn OverVeil ()
  (Rendering|Material|SetMaterial (Variables|Default|GetBodyN) 0 (Rendering|Material|GetMaterial (Variables|Default|GetBodyH) 0))
  (Rendering|Material|SetMaterial (Variables|Default|GetRingN) 0 (Rendering|Material|GetMaterial (Variables|Default|GetRingH) 0))
  (Rendering|Material|SetMaterial (Variables|Default|GetRingN) 1 (Rendering|Material|GetMaterial (Variables|Default|GetRingH) 1))
  (Rendering|SetTranslucentSortPriority (Variables|Default|GetBodyN) 32660)
  (Rendering|SetTranslucentSortPriority (Variables|Default|GetBodyH) 32660)
  (Rendering|SetTranslucentSortPriority (Variables|Default|GetRingN) 32661)
  (Rendering|SetTranslucentSortPriority (Variables|Default|GetRingH) 32661)
  (Rendering|SetTranslucentSortPriority (Variables|Default|GetHalo) 32655)
  (Rendering|SetTranslucentSortPriority (Variables|Default|GetPopCore) 32662)
  (Rendering|SetTranslucentSortPriority (Variables|Default|GetPopWave) 32663)
  (Rendering|SetTranslucentSortPriority (Variables|Default|GetEssence) 32656)
  (Rendering|SetTranslucentSortPriority (Variables|Default|GetTrail) 32656)
  (Development|PrintString "SOUL6 OverVeil" :bPrintToScreen false))
'''}

# (agente Unreal, fase C / T30) Alma tenida por etapa: AlmaTint (35 %) de mezcla de su CoreColor/RimColor hacia VeilHor[K]
# (solo K 0-4; en el Hall y el final, su color propio). Se escribe UNA vez por cambio de K en el MID del Body de Alma;
# M_Alma no se edita.
D['V6Run'] = D['V6Run'].replace('  (CallFunction|V6DustTick', '  (CallFunction|V6AlmaTint)\n  (CallFunction|V6DustTick', 1)
assert 'V6AlmaTint' in D['V6Run']
D['V6AlmaTint'] = """(fn V6AlmaTint ()
  (if (!= %(k)s %(tk)s)
    %(tk1)s
    (bind _m (select (and (>= %(k)s 0) (<= %(k)s 4)) %(mix)s 0.0))
    (bind _h (Utilities|Array|Get(acopy) %(hor)s (Math|Integer|Clamp(Integer) %(k)s 0 4)))
    (Utilities|IsValid %(alma)s
      (:"Is Valid"
        (Rendering|Material|SetColorParameterValueonMaterials (Class|BPAlmaSC|GetBody %(alma)s) "CoreColor" (Math|Color|Lerp(LinearColor) (Class|BPAlmaSC|GetCoreColor %(alma)s) _h _m))
        (Rendering|Material|SetColorParameterValueonMaterials (Class|BPAlmaSC|GetBody %(alma)s) "RimColor" (Math|Color|Lerp(LinearColor) (Class|BPAlmaSC|GetRimColor %(alma)s) _h _m))))))
""" % dict(k=G('K'), tk=G('TintK'), tk1=S('TintK', G('K')), mix=G('AlmaTint'), hor=G('VeilHor'), alma=G('Alma'))
# ================================================================================================= los guiones: <p>Res + StageOutro
import b1_dsl as B1D
GU = {}
RES_BODY = {
    'SHa': lambda G, S: '(fn SHaRes ()\n  ;; el Hall no entrega resultados\n  (Development|PrintString "V6 StageHall: sin resultados" :bPrintToScreen false))\n',
    'SEn': lambda G, S: '(fn SEnRes ()\n  ;; BREATH: un puntaje 0-1 por ciclo guiado (CycleScores de BP_BreathStage_SC, como ResBreath de la demo)\n  %s)\n'
                        % valid(G('BS'), S('ResScores', '(Class|BPBreathStageSC|GetCycleScores %s)' % G('BS'))),
    'SRe': lambda G, S: '(fn SReRes ()\n  ;; HEART: latidos sentidos = pulsos x BeatDiv (ResHeart de la demo)\n  %s)\n'
                        % valid(G('HM'), S('ResBeats', '(* (Class|BPHeartManagerSC|GetBeatCount %s) (Class|BPHeartManagerSC|GetBeatDiv %s))' % (G('HM'), G('HM')))),
    'SLo': lambda G, S: ('(fn SLoRes ()\n  ;; FOCUS: el Loving minimo (BP_MindDirector_SC Mode 1) no mide foco: quedan -1 ("--") hasta T23b, que los llena desde\n'
                         '  ;; BP_LovingFocus_V6_SC (ResFocusSec, ResFocusTotal, ResMerged).\n  (Development|PrintString "V6 StageLoving: sin foco medido (Loving minimo)" :bPrintToScreen false))\n'),
    'SAt': lambda G, S: ('(fn SAtRes ()\n  ;; MELODY: las notas guardadas por el mundo (EvV voz, EvPh fase del bucle, EvVel fuerza), solo las EvCount validas\n  %s)\n'
                         % valid(G('AW'), '''(Utilities|Array|Clear %(v)s)
(Utilities|Array|Clear %(p)s)
(Utilities|Array|Clear %(e)s)
(for _i (range (Class|BPAttractWorldSC|GetEvCount %(aw)s))
  (Utilities|Array|Add %(v)s (Utilities|Array|Get(acopy) (Class|BPAttractWorldSC|GetEvV %(aw)s) _i))
  (Utilities|Array|Add %(p)s (Utilities|Array|Get(acopy) (Class|BPAttractWorldSC|GetEvPh %(aw)s) _i))
  (Utilities|Array|Add %(e)s (Utilities|Array|Get(acopy) (Class|BPAttractWorldSC|GetEvVel %(aw)s) _i)))''' % dict(v=G('ResNotesV'), p=G('ResNotesPh'), e=G('ResNotesVel'), aw=G('AW')))),
    'SSu': lambda G, S: '(fn SSuRes ()\n  ;; el dibujo: tinta usada y trazos (ResDraw de la demo)\n  %s)\n'
                        % valid(G('TB'), S('ResInk', '(Class|BPTBDirectorNC|GetInkUsed %s)' % G('TB')) + '\n'
                                + S('ResStrokes', '(Utilities|Array|Length (Class|BPCTBToolNC|GetStrokeHistory (Class|BPTBDirectorNC|GetTBTool %s)))' % G('TB'))),
}
for b in B1.BPS:
    bp, p = b['name'], b['prefix']
    g, s = mk(bp)
    C1, _, _, _ = B1D.common(b)
    out = C1['StageOutro'].replace('  (CallFunction|%sOutroMech)' % p, '  (CallFunction|%sRes)\n  (CallFunction|%sOutroMech)' % (p, p), 1) \
        .replace(';; las herramientas dejan las manos (los Res* para los resultados: Fase B3 / T27)',
                 ';; (B2) primero los resultados (Res*, con la mecanica todavia viva); despues las herramientas dejan las manos')
    assert '%sRes)' % p in out
    GU[bp] = {'StageOutro': out, p + 'Res': RES_BODY[p](g, s)}


def strip_comments(code):
    return '\n'.join(l for l in code.splitlines() if not l.strip().startswith(';;')) + '\n'


def check(name, codes):
    for k, v in codes.items():
        body = strip_comments(v)
        if body.count('(') != body.count(')'):
            raise SystemExit('parentesis desparejos en %s.%s: %d vs %d' % (name, k, body.count('('), body.count(')')))
        if not body.startswith('(fn %s ' % k):
            raise SystemExit('%s.%s no empieza con (fn %s' % (name, k, k))


if __name__ == '__main__':
    allf = {}
    for b in T14.BPS + SB.BPS:
        allf.setdefault(b['name'], []).extend(f[0] for f in b['funcs'])
    for f in D:
        if f not in allf['BP_ObraV6_SC'] and f not in [x[0] for x in SB.DIR_FUNCS_B2]:
            raise SystemExit('funcion del director sin estructura: ' + f)
    falta = [f for f in SB.NEW_DIR_FUNCS if f not in D]
    rfalta = [f for f in allf[RB] if f not in R]
    if falta or rfalta:
        raise SystemExit('sin codigo: %s %s' % (falta, rfalta))
    check('BP_ObraV6_SC', D)
    check(RB, R)
    out = []
    targets = [('BP_ObraV6_SC', D, None), (RB, R, R_EVG)] + [(bp, c, None) for bp, c in GU.items()]
    targets.append(('BP_SoulV6_SC', SOULC, None))
    paths = {b['name']: b['path'] for b in T14.BPS + SB.BPS}
    for bp, codes, evg in targets:
        check(bp, codes)
        d = os.path.join(HERE, 'dsl', bp)
        os.makedirs(d, exist_ok=True)
        for k, v in codes.items():
            open(os.path.join(d, k + '.dsl'), 'w', encoding='utf-8').write(v)
        if evg:
            open(os.path.join(d, 'EventGraph.dsl'), 'w', encoding='utf-8').write(evg)
        # orden: las funciones nuevas antes que los reemplazos que las llaman (todas existen igual tras el modo estructura)
        order = sorted(codes.keys(), key=lambda k: (k.startswith('V6F'), k))
        ent = {'bp': paths[bp] + '.' + bp, 'order': order, 'codes': {k: strip_comments(codes[k]) for k in order}}
        if evg:
            ent['evg'] = evg
        out.append(ent)
    json.dump({'bps': out}, open(os.path.join(HERE, 'b2_dsl.json'), 'w', encoding='utf-8'), indent=1, ensure_ascii=False)
    print('b2_dsl.json:', ', '.join('%s %d' % (o['bp'].split('.')[-1], len(o['order'])) for o in out))
