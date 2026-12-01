# robot_v6.py (agente Unreal, 2026-11-21) - el robot de Windows de la V6: fuentes del enlace BP_MirrorLink_V6_SC (copia de
# BP_MirrorLink_SC) y del modo SEGUIDOR del director BP_ObraV6_SC. Diseno: ../../out/robot_v6_diseno.md
#   python robot_v6.py -> spec_robot.json + dsl_robot_link.json + dsl_robot_dir.json (formato de split.py)
import json, os
HERE = os.path.dirname(os.path.abspath(__file__))
V6 = '/Game/SoulCharger/ObraV6/Blueprints/'
DIRC = V6 + 'BP_ObraV6_SC.BP_ObraV6_SC_C'
LINKC = V6 + 'BP_MirrorLink_V6_SC.BP_MirrorLink_V6_SC_C'
LINK = V6 + 'BP_MirrorLink_V6_SC.BP_MirrorLink_V6_SC'
DIR = V6 + 'BP_ObraV6_SC.BP_ObraV6_SC'
RIG = '/SC_Breath/Blueprints/BP_BreathRig_SC.BP_BreathRig_SC_C'
HM = '/Game/SoulCharger/Mechanics/Heart/Blueprints/BP_HeartManager_SC.BP_HeartManager_SC_C'

spec = {'bps': [
    dict(name='BP_MirrorLink_V6_SC', path=V6 + 'BP_MirrorLink_V6_SC', create=False,
         vars=[['DirRef', 'obj:' + DIRC, 'Default', False, False], ['bQuietRead', 'bool', 'Z-Estado', False, False]],
         funcs=[], comps=[], cdo={}),
    dict(name='BP_ObraV6_SC', path=V6 + 'BP_ObraV6_SC', create=False,
         vars=[['bFollower', 'bool', 'Z-Robot', False, False], ['bRemOk', 'bool', 'Z-Robot', False, False],
               ['bForce', 'bool', 'Z-Robot', False, False], ['bLinkLook', 'bool', 'Z-Robot', False, False],
               ['bRemLost', 'bool', 'Z-Robot', False, False], ['bRobotCmd', 'bool', 'Z-Robot', False, False],
               ['RemFase', 'int', 'Z-Robot', False, False], ['RemK', 'int', 'Z-Robot', False, False],
               ['LinkV6', 'obj:' + LINKC, 'Z-Robot', False, False]],
         funcs=[['V6Follow', []], ['V6FollowJump', []]], comps=[], cdo={'RemK': -1})]}

L = {}
L['FindFlow'] = '''(fn FindFlow ()
  (Utilities|IsValid (Variables|Default|GetDirRef)
    (:"Is Not Valid"
      (Variables|Default|SetDirRef (Actor|GetActorOfClass "%s")))))
''' % DIRC
L['StFlow'] = '''(fn StFlow ()
  (CallFunction|FindFlow)
  (Utilities|IsValid (Variables|Default|GetDirRef)
    (:"Is Valid"
      (Utilities|Array|SetArrayElem (Variables|Z-Estado|GetStF) 0 (Math|Conversions|ToFloat(Integer) (Class|BPObraV6SC|GetResBeats (Variables|Default|GetDirRef))))
      (Utilities|Array|SetArrayElem (Variables|Z-Estado|GetStF) 2 (Math|Conversions|ToFloat(Integer) (Class|BPObraV6SC|GetFase (Variables|Default|GetDirRef))))
      (Utilities|Array|SetArrayElem (Variables|Z-Estado|GetStF) 3 (select (Class|BPObraV6SC|GetRight (Variables|Default|GetDirRef)) 1.0 0.0))
      (Utilities|Array|SetArrayElem (Variables|Z-Estado|GetStF) 6 (Math|Conversions|ToFloat(Integer) (Class|BPObraV6SC|GetK (Variables|Default|GetDirRef)))))))
'''
L['UiFlow'] = '''(fn UiFlow ()
  (Variables|Z-Estado|SetUiActive false))
'''
L['UiGate'] = '''(fn UiGate ()
  (Variables|Z-Estado|SetUiActive false))
'''
# (el director solo es seguidor con -MirrorRole=2 EXPLICITO: en PIE y en la prueba de humo sin visor el enlace queda receptor
# automatico y el director tiene que correr solo)
# robot: la respiracion y el latido abren su umbral con la pose recibida (los mandos del robot no figuran "trackeados").
# En la V6 las mecanicas viven en celdas que se cargan despues: se repite en cada cuadro del receptor (barato en PC).
L['RobotSetup'] = '''(fn RobotSetup ()
  (if (== (Variables|Z-Estado|GetMode) 2)
    (for _b (Actor|GetAllActorsOfClass "%s")
      (Class|BPBreathRigSC|SetIgnoreTracking :self (Utilities|Casting|CastToBP_BreathRig_SC _b) :bIgnoreTracking true))
    (for _h (Actor|GetAllActorsOfClass "%s")
      (Class|BPHeartManagerSC|SetIgnoreTracking :self (Utilities|Casting|CastToBP_HeartManager_SC _h) :bIgnoreTracking true))))
''' % (RIG, HM)
# -MirrorQuiet (Robot_grabar.bat): sin cartel de conexion (StatusView 2 = oculto) para grabar el trailer
L['FollowStep'] = '''(fn FollowStep ()
  (if (not (Variables|Z-Estado|GetQuietRead))
    (Variables|Z-Estado|SetQuietRead true)
    (if (Utilities|ParseParam (Utilities|GetCommandLine) "MirrorQuiet")
      (Variables|Default|SetStatusView 2)
      (Development|PrintString "MIRROR: modo grabacion (-MirrorQuiet): sin cartel de conexion" :bPrintToScreen false)))
  (CallFunction|RobotSetup))
'''

D = {}
D['V6Follow'] = '''(fn V6Follow ()
  (if (not (Variables|Z-Robot|GetLinkLook))
    (Variables|Z-Robot|SetLinkLook true)
    (Variables|Z-Robot|SetLinkV6 (Actor|GetActorOfClass "%s"))
    (bind (_mv _mf) (Utilities|ParseParamValue (Utilities|GetCommandLine) "MirrorRole="))
    (Variables|Z-Robot|SetRobotCmd (and _mf (== (Utilities|String|StringToInteger _mv) 2))))
  (Utilities|IsValid (Variables|Z-Robot|GetLinkV6)
    (:"Is Valid"
      (Variables|Z-Robot|SetFollower (and (Variables|Z-Robot|GetRobotCmd) (== (Class|BPMirrorLinkV6SC|GetMode (Variables|Z-Robot|GetLinkV6)) 2)))
      (Variables|Z-Robot|SetRemLost (Class|BPMirrorLinkV6SC|GetLinkLost (Variables|Z-Robot|GetLinkV6)))
      (bind _st (Class|BPMirrorLinkV6SC|GetRStF (Variables|Z-Robot|GetLinkV6)))
      (if (and (Variables|Z-Robot|GetFollower) (>= (Utilities|Array|Length _st) 9))
        (if (>= (Utilities|Array|Get(acopy) _st 5) 1.5)
          (if (not (Variables|Z-Robot|GetRemOk))
            (Development|PrintString "V6 ROBOT: llego el estado del Quest: el director lo sigue" :bPrintToScreen false))
          (Variables|Z-Robot|SetRemOk true)
          (Variables|Z-Robot|SetRemFase (Math|Float|Round (Utilities|Array|Get(acopy) _st 2)))
          (Variables|Z-Robot|SetRemK (Math|Float|Round (Utilities|Array|Get(acopy) _st 6)))
          (if (>= (Utilities|Array|Get(acopy) _st 0) 0.0)
            (Variables|Y-Resultados|SetResBeats (Math|Float|Round (Utilities|Array|Get(acopy) _st 0)))))))))
''' % LINKC
D['V6FollowJump'] = '''(fn V6FollowJump ()
  (if (and (!= (Variables|Z-Robot|GetRemK) (Variables|Z-Estado|GetK)) (and (>= (Variables|Z-Robot|GetRemK) 0) (and (>= (Variables|Z-Robot|GetRemFase) 2) (<= (Variables|Z-Robot|GetRemFase) 9))))
    (Variables|Z-Estado|SetK (Variables|Z-Robot|GetRemK))
    (Variables|Z-Estado|SetFaseNext (select (== (Variables|Z-Robot|GetRemFase) 2) 2 3))
    (Variables|Z-Robot|SetForce true)
    (Development|PrintString "V6 ROBOT: el Quest cambio de etapa" :bPrintToScreen false)
    (CallFunction|V6GoFase)
    (else
      (if (and (!= (Variables|Z-Estado|GetFase) (Variables|Z-Robot|GetRemFase)) (not (and (or (== (Variables|Z-Estado|GetFase) 3) (== (Variables|Z-Estado|GetFase) 11)) (not (Variables|Z-Estado|GetCellVis)))))
        (Variables|Z-Estado|SetK (Variables|Z-Robot|GetRemK))
        (Variables|Z-Estado|SetFaseNext (Variables|Z-Robot|GetRemFase))
        (Variables|Z-Robot|SetForce true)
        (CallFunction|V6GoFase)))))
'''
D['V6GoFase'] = '''(fn V6GoFase ()
  (if (or (not (Variables|Z-Robot|GetFollower)) (or (Variables|Z-Robot|GetForce) (and (== (Variables|Z-Estado|GetFaseNext) (Variables|Z-Robot|GetRemFase)) (== (Variables|Z-Estado|GetK) (Variables|Z-Robot|GetRemK)))))
    (Variables|Z-Robot|SetForce false)
    (Variables|Z-Estado|SetFase (Variables|Z-Estado|GetFaseNext))
    (Variables|Z-Estado|SetPT 0.0)
    (Variables|Z-Estado|SetFA false)
    (Variables|Z-Estado|SetFB false)
    (Variables|Z-Estado|SetFC false)
    (Variables|Z-Estado|SetFD false)
    (Variables|Z-Estado|SetSaid false)
    (Variables|Z-Estado|SetDone false)
    (Variables|Z-Estado|SetReady false)
    (CallFunction|V6Mark)
    (else
      (Variables|Z-Estado|SetK (Variables|Z-Robot|GetRemK)))))
'''

def save(name, bp, codes):
    json.dump({'bps': [{'bp': bp, 'order': list(codes.keys()), 'codes': codes}]}, open(os.path.join(HERE, name), 'w', encoding='utf-8'), indent=1)

if __name__ == '__main__':
    import sys
    sys.path.insert(0, os.path.join(HERE, '..', 'b2'))
    run_src = json.load(open(os.path.join(HERE, 'dsl_BP_ObraV6_SC.json'), encoding='utf-8'))['bps'][0]['codes']['V6Run']
    a = '  (switch Utilities|FlowControl|Switch|SwitchonInt'
    assert a in run_src
    head, sw = run_src.split(a, 1)
    sw = (a + sw).rstrip()
    assert sw.endswith(')')
    sw = sw[:-1]  # quita el cierre del fn
    body_sw = '\n'.join('  ' + l for l in sw.splitlines())
    D['V6Run'] = (head + '  (CallFunction|V6Follow)\n'
                  '  (if (and (Variables|Z-Robot|GetFollower) (and (Variables|Z-Robot|GetRemOk) (not (Variables|Z-Robot|GetRemLost))))\n'
                  '    (CallFunction|V6FollowJump))\n'
                  '  (if (or (not (Variables|Z-Robot|GetFollower)) (and (Variables|Z-Robot|GetRemOk) (not (Variables|Z-Robot|GetRemLost))))\n'
                  + body_sw + '))\n')
    for c in list(L.values()) + list(D.values()):
        assert c.count('(') == c.count(')'), c[:60]
    json.dump(spec, open(os.path.join(HERE, 'spec_robot.json'), 'w', encoding='utf-8'), indent=1)
    save('dsl_robot_link.json', LINK, L)
    save('dsl_robot_dir.json', DIR, D)
    print('ok', len(L), len(D))
