import numpy as np, comps_e5, eleg_model as EM, e5_build as E5
Ms={n:EM.build(n,verbose=False) for n in comps_e5.POSES}; A,B,C=(Ms[n] for n in comps_e5.POSES)
az=A['az']; c,s=np.cos(az)[None,:],np.sin(az)[None,:]
plan=A['plan']; crest=[k for k,(kd,i,p) in enumerate(plan) if kd=='crest' and p==-1.0]
def el(t):
    w=E5.pesos(t,A['R'],c,s); Rm=sum(w[j]*M['R'] for j,M in enumerate((A,B,C))); Hm=sum(w[j]*M['H'] for j,M in enumerate((A,B,C)))
    return np.degrees(np.arctan2(Hm[crest]-EM.EYE,Rm[crest]))
v=[]; per=[]
for t in np.arange(0,1200,10.0):
    d=np.abs(el(t+0.5)-el(t-0.5)); v.append(d.max()); per.append(d.max(1))
per=np.array(per)
print('silueta grados/s: max %.3f p95 %.3f | por cresta max: %s'%(max(v),np.percentile(v,95),' '.join('%.2f'%x for x in per.max(0))))
# cambio de vista: diferencia media de elevacion de crestas visibles al frente entre t y t+60 / t+120
fr=np.abs(np.degrees(az))<50
d60=[np.abs(el(t+60)-el(t))[:,fr].mean() for t in np.arange(0,600,30)]; d120=[np.abs(el(t+120)-el(t))[:,fr].mean() for t in np.arange(0,600,30)]
print('cambio medio de silueta al frente: en 60 s %.2f grados, en 120 s %.2f grados'%(np.mean(d60),np.mean(d120)))
