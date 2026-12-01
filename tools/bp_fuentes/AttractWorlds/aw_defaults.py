import json
# aw_defaults.py - valores por defecto (CDO) de BP_AttractWorld_SC y los overrides por nivel. Escribe aw_defaults.json.
def C(r, g, b): return {'r': r, 'g': g, 'b': b, 'a': 1.0}
def R(p): return {'refPath': p}
def V3(x, y, z): return {'x': x, 'y': y, 'z': z}
H = '/Game/SoulCharger/Mechanics/Harp/'
CDO = {'Mode': 0, 'StageTime': 150.0, 'StartDelay': 2.0, 'EndHold': 16.0, 'FillFrac': 0.7, 'FloorCharge': 0.4,
       'Voices': 17, 'SymStep': 6, 'bDebugNotes': False, 'Gain': 0.16, 'HoldGain': 0.35, 'FlashDecay': 0.7, 'SpringW': 3.0,
       'Sympathy': 0.2, 'Drift': 0.004, 'DebugEvery': 0.8, 'DebugSpeed': 140.0,
       'EchoLives': 3, 'MaxEvents': 96, 'LoopLen': 8.0, 'Quant': 16.0, 'EchoSpeed': 80.0, 'EchoFlash': 0.45,
       'DroneA': R(H + 'Audio/SND_AttractDrone_A.SND_AttractDrone_A'), 'DroneB': R(H + 'Audio/SND_AttractDrone_B.SND_AttractDrone_B'),
       'DroneC': R(H + 'Audio/SND_AttractDrone_C.SND_AttractDrone_C'), 'DroneVol': 0.35,
       'RidgeMat': R(H + 'Materials/M_AttractRidge_SC.M_AttractRidge_SC'), 'RidgeMesh': R('/SC_Base/Meshes/SM_HeartMembraneLite_SC.SM_HeartMembraneLite_SC'),
       'bFlipAz': False, 'PeakDeg': 11.0, 'PeakW': 5.0, 'AzSpan': 80.0, 'AzGain': 1.0,
       'LayerR0': V3(1800, 3000, 4800), 'LayerRpk': V3(2600, 4200, 6500), 'LayerR1': V3(3400, 5400, 8000),
       'LayerH': V3(1.0, 0.8, 0.6), 'LayerFog': V3(0.25, 0.5, 0.75), 'LayerShift': V3(0, 2.5, -3.0),
       'SunMat': R(H + 'Materials/M_AttractSun_SC.M_AttractSun_SC'), 'SunMesh': R('/Game/SoulCharger/Core/Light/SM_GanzShell.SM_GanzShell'),
       'SunScale': 180.0, 'SunMinDeg': 3.0, 'SunMaxDeg': 50.0, 'SunElev': 7.0,
       'PearlMat': R('/Game/SoulCharger/Mechanics/Mind/Materials/M_MindMote_SC.M_MindMote_SC'), 'PearlMesh': R('/Engine/BasicShapes/Sphere.Sphere'),
       'AxisMesh': R('/Engine/BasicShapes/Cylinder.Cylinder'), 'SpiralOff': V3(300, 0, -20),
       'PearlCol': C(0.95, 0.55, 0.22), 'PearlColB': C(0.90, 0.40, 0.30), 'PearlRim': C(0.35, 0.14, 0.10), 'PearlGlow': C(1.0, 0.85, 0.6),
       'SpiralR': 55.0, 'RisePerLoop': 16.0, 'PearlSize': 0.06, 'SpiralZ0': -20.0,
       'EyePos': V3(362700, 100000, 120)}
json.dump(CDO, open('aw_defaults.json', 'w'))
print(len(CDO))
