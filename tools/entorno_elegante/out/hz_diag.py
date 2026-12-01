import sys, numpy as np, comps_e5, eleg_model as EM, eleg_check as EC
for name in sys.argv[1:]:
    M = EM.build(name, verbose=False)
    e_cr, t_cr, e_hz = EC.silueta(M, name)
    azd, eh, kidx = M["_hz_diag"]
    plan = M["plan"]
    p99 = np.percentile(eh, 99)
    top = np.argsort(-eh)[:12]
    az = M["az"]; S = len(az)
    az2 = np.append(az, az[0] + 2*np.pi); azm = 0.5*(az2[:-1]+az2[1:])
    T, _ = EM.comp_at(name, np.radians(azd))
    E = np.degrees(np.arctan2(T["Zc"] - EM.EYE, T["Rc"]))
    srt = np.sort(E, 0)
    gap12 = srt[-1] - srt[-2]                        # distancia entre las dos crestas mas altas
    top_row = np.argmax(E, 0)
    # paso de sector en esos azimuts
    dsec = np.degrees(np.diff(az2))
    fr = np.abs(np.degrees(np.angle(np.exp(1j*azm)))) <= EC.FRONT
    dsf = dsec[fr]
    print(name, "horiz p99 %.3f px  (n=%d)" % (p99, len(eh)))
    for t in top:
        k = kidx[t]
        print("  az %7.2f  err %.3f px  anillo %d %s  | fila top %d  margen con la 2a fila %.3f grados  | paso de sector %.3f grados" % (azd[t], eh[t], k, plan[k], top_row[t], gap12[t], dsf[t]))
    # cuantos de los >p99 estan en un cruce (margen < 0,3 grados)
    big = eh > 0.05
    print("  >0,05 px: %d sectores; en cruce de filas (margen<0,3 grados): %d; el maximo de la malla NO es una fila de cresta: %d" % (big.sum(), (big & (gap12 < 0.3)).sum(), sum(1 for t in np.where(big)[0] if plan[kidx[t]][0] != "crest")))
