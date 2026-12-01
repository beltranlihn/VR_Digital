import numpy as np, comps_e5, eleg_model as EM
az=np.radians(np.arange(-180,180,0.25))
for n in comps_e5.POSES:
    T,_=EM.comp_at(n,az)
    E=np.degrees(np.arctan2(T['Zc']-EM.EYE,T['Rc']))
    s=[]
    for i in range(T['n']):
        h=T['G'][i]>0.5
        s.append('%d:%.1f/%.1f/%.1f'%(i+1,np.percentile(E[i][h],50) if h.any() else 0,E[i][h].max() if h.any() else 0, E[i].min()))
    print(n,'fila: p50 lomas / max / min  ', '  '.join(s))
