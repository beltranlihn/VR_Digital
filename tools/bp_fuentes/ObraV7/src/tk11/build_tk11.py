# build_tk11.py: genera jobs/p5.py y jobs/p6.py (cabecera comun de ../tk09/job_header.txt)
import json, os
HERE=os.path.dirname(os.path.abspath(__file__))
O='C:/Users/beltr/Desktop/Alma Digital Studio/Projects/VR Unreal/VR_Test/Saved/ClaudeScripts/ObraV7/out/'
HDR=open(os.path.join(HERE,'..','tk09','job_header.txt'),encoding='utf-8').read().replace('__O__',O)
B={f:open(os.path.join(HERE,'dir_%s.dsl'%f),encoding='utf-8').read() for f in ['V7Flow','V7FlowSinCmd','V7Veil','V7Final','V7Salida','V7Cmd']}
os.makedirs(os.path.join(HERE,'jobs'),exist_ok=True)
for n in ['p5','p6','p7']:
    s=HDR+open(os.path.join(HERE,'job_%s.txt'%n),encoding='utf-8').read().replace('__BODIES__',json.dumps(B))
    compile(s,n,'exec'); open(os.path.join(HERE,'jobs',n+'.py'),'w',encoding='utf-8').write(s)
print('ok')
