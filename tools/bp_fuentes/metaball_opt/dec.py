import json,base64,glob,os,sys
for f in sorted(glob.glob('*.txt')):
    p=f[:-4]+'.png'
    if os.path.exists(p): continue
    s=open(f).read()
    try:
        d=json.loads(s)
        if isinstance(d,str): d=json.loads(d)
        open(p,'wb').write(base64.b64decode(d['image']['data'])); print('ok',p)
    except Exception as e: print('ERR',f,s[:150])
