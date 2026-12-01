# compare_skel.py — the RT written by AmebaSkeleton.hlsl (run on the CPU) against the lab's skeleton() (neuron.js)
import json, numpy as np
ref = json.load(open('ref_skeleton.json'))
W, H = 89, 15
worst = 0
for c, R in enumerate(ref):
    rt = np.fromfile(f'port_rt_{c}.f32', np.float32).reshape(H, W, 3)
    P = np.array(R['prims']).reshape(89, 16); O = np.array(R['own']).reshape(89, 16)
    Q = np.array(R['pieces']).reshape(19, 8); A = np.array(R['arms']).reshape(7, 20)
    exp = np.zeros((H, W, 3))
    exp[0, :, :] = P[:, 1:4]; exp[1, :, :] = P[:, 4:7]; exp[2, :, :] = P[:, [7, 8, 9]]; exp[3, :, :] = P[:, [10, 11, 0]]
    exp[4, :, :] = P[:, 12:15]; exp[5, :, 0] = P[:, 15]; exp[5, :, 1] = O[:, 7]; exp[5, :, 2] = O[:, 8]; exp[6, :, :] = O[:, 1:4]
    exp[7, :19, :] = Q[:, [0, 1, 2]]; exp[8, :19, 0] = Q[:, 3]; exp[8, :19, 1] = R['Rc']; exp[9, :19, :] = Q[:, 4:7]
    for k in range(5): exp[10 + k, :7, :] = A[:, 4 * k:4 * k + 3]
    err = np.abs(rt - exp)
    rows = [float(err[r].max()) for r in range(H)]
    worst = max(worst, max(rows))
    print(f"case {c} a={R['a']} T={R['T']}: max err {max(rows):.2e}  per row " + ' '.join(f'{x:.0e}' for x in rows))
    if max(rows) > 1e-3:
        r = int(np.argmax(rows)); x = int(np.argmax(err[r].max(1)))
        print('   worst at row', r, 'col', x, 'port', rt[r, x], 'ref', exp[r, x])
print('WORST', worst)
