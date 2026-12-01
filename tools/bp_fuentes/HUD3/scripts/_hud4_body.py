

# ======================================================================================================================
# v4 (2026-11-23): the charge, three ways. Around each cradle the zone is now three pieces: the cup (membrana, to
# MEM_J), a RING (r MEM_J..RING_OUT) where the charge lives, and the face. The ring of the right container is one of:
#   A  a fine channel with a ribbon of light at its bottom, in 5 arcs (thin tail → thick head), dark line at rest
#   B  5 stone SEGMENTS (pieces with crisp edges) on a pale floor; a ribbon of light at the foot of each one; the
#      segment rises a little as its stage charges
#   C  5 fine engraved arcs that are DRAWN with light as the stage charges (like the hand lines of the scan)
# The left container (the stage data) gets the same ring, plain. The loose container is the HUD's end made round.
# ======================================================================================================================
def stage_at(th):
    """the charge arc of a direction around the cradle: (k, s 0..1 clockwise from the thin tail) or None."""
    span = G['ARC_SPAN']
    for k, (nm, thc) in enumerate(STAGES):
        d = (math.degrees(th) - thc + 180.0) % 360.0 - 180.0
        if abs(d) <= span / 2:
            return k, 0.5 - d / span
    return None


def taper(s, h0, h1):
    """half width along a charge arc: thin tail → thick head, rounded ends."""
    hw = h0 + (h1 - h0) * s ** 1.25
    e = min(s, 1 - s) / 0.035
    return hw * math.sqrt(max(0.0, min(1.0, e)))


def numeric_normals(Pg, closed_cols=True):
    """normals of a rows × cols grid from central differences (consistent orientation: column × row)."""
    if closed_cols:
        tc = np.roll(Pg, -1, 1) - np.roll(Pg, 1, 1)
    else:
        tc = np.gradient(Pg, axis=1)
    tr = np.gradient(Pg, axis=0)
    n = np.cross(tc, tr)
    l = np.linalg.norm(n, axis=-1, keepdims=True)
    return np.where(l > 1e-12, n / np.maximum(l, 1e-12), np.array([0.0, 0.0, 1.0]))


def build_membrane(name, side, cx):
    """the cup (cradle) as a lathe around the container center: flat rim → fillet → sphere down to the bottom."""
    NTC = G['NTC']; RS, ZC, RHO, MJ = G['RS'], G['ZC'], G['RHO'], G['MEM_J']
    rows = []
    for k in range(NTC):
        th = 2 * math.pi * k / NTC; ct, sn = math.cos(th), math.sin(th)
        z0 = float(z_face(np.array(cx + MJ * ct), np.array(MJ * sn)))
        zf_ = z0 - RHO; rf = math.sqrt((RS + RHO) ** 2 - (zf_ - ZC) ** 2)
        col = []
        for r in (MJ, 0.5 * (MJ + rf)):
            px, py = cx + r * ct, r * sn
            col.append((px, py, float(z_face(np.array(px), np.array(py))), *n_face(np.array(px), np.array(py)), MJ - r))
        phs = math.atan2(ZC - zf_, -rf)
        if phs < 0:
            phs += 2 * math.pi
        for m in range(0, 8):
            ph = math.pi / 2 + (phs - math.pi / 2) * m / 7
            rr = rf + RHO * math.cos(ph); zz = zf_ + RHO * math.sin(ph)
            col.append((cx + rr * ct, rr * sn, zz, math.cos(ph) * ct, math.cos(ph) * sn, math.sin(ph), MJ - rr))
        psT = math.asin(min(1.0, (rf + RHO * math.cos(phs)) / RS))
        for m in range(1, 15):
            ps = psT * (1 - m / 14)
            rr = RS * math.sin(ps); zz = ZC - RS * math.cos(ps)
            col.append((cx + rr * ct, rr * sn, zz, -math.sin(ps) * ct, -math.sin(ps) * sn, math.cos(ps), MJ - rr))
        rows.append(col)
    M = np.array(rows).transpose(1, 0, 2)
    add_island(name, 'membrana', side, M[..., :3].reshape(-1, 3), M[..., 3:6].reshape(-1, 3), M[..., 6].ravel(),
               grid_faces(M.shape[0], NTC, closed=True, degen_last=True))


def build_ring(name, side, cx, var):
    """the ring around a cradle (r MEM_J..RING_OUT). var: 'plain' | 'A' | 'B' | 'C'."""
    NT_ = G['NRING']; MJ, RO, RG = G['MEM_J'], G['RING_OUT'], G['RING_R']
    ths = 2 * math.pi * np.arange(NT_) / NT_
    cols = []
    for th in ths:
        st = stage_at(th) if var in ('A', 'B', 'C') else None
        k, s = st if st else (-1, 0.0)
        gu = (k + min(0.999, max(0.0, s))) if st else -1.0
        if var == 'A':
            hw = taper(s, G['A_HW0'], G['A_HW1']) if st else 0.0
            dep = G['A_DEP'] * min(1.0, hw / 0.007)
            prof = [(MJ, 0, 0), (MJ + 0.012, 0, 0), (RG - hw - 0.010, 0, 0), (RG - hw - 0.004, 0, 0), (RG - hw, -0.45 * dep, 0),
                    (RG - hw + 0.003, -dep, 1), (RG, -dep, 1), (RG + hw - 0.003, -dep, 1), (RG + hw, -0.45 * dep, 0),
                    (RG + hw + 0.004, 0, 0), (RG + hw + 0.010, 0, 0), (RO - 0.012, 0, 0), (RO, 0, 0)]
            lk = 1.0 if st else 0.0
        elif var == 'B':
            sk = G['B_SINK']
            prof = [(MJ, 0, 0), (MJ + 1e-4, -sk * 0.5, 0), (MJ + 2e-4, -sk, 0), (MJ + 0.02, -sk, 0), (0.5 * (MJ + RO), -sk, 0),
                    (RO - 0.02, -sk, 0), (RO - 2e-4, -sk, 0), (RO - 1e-4, -sk * 0.5, 0), (RO, 0, 0)]
            lk, gu = 0.0, -1.0
        else:                                               # 'C' and 'plain': flat, rows dense around the line
            hw = taper(s, G['C_HW0'], G['C_HW1']) if (st and var == 'C') else 0.0
            prof = [(r, 0, 0) for r in (MJ, MJ + 0.015, RG - 0.02, RG - 0.01, RG - 0.004, RG, RG + 0.004, RG + 0.01, RG + 0.02, RO - 0.015, RO)]
            lk = 2.0 if (st and var == 'C') else 0.0
        col = []
        for (r, dz, msk) in prof:
            px, py = cx + r * math.cos(th), r * math.sin(th)
            z = float(z_face(np.array(px), np.array(py))) + dz
            if var == 'C' and lk == 2.0:
                lm = (abs(r - RG) - hw)                        # signed distance to the line's edge (RC): < 0 inside
            else:
                lm = float(msk)
            jd = 9.0 if var == 'B' else min(r - MJ, RO - r)
            col.append((px, py, z, jd, gu, lk, lm))
        cols.append(col)
    Rg = np.array(cols).transpose(1, 0, 2)                  # rows × cols × 7
    P = Rg[..., :3]
    N = numeric_normals(P)
    if N[..., 2].mean() < 0:
        N = -N
    piece = 'piso' if var == 'B' else 'aro'
    add_island(name, piece, side, P.reshape(-1, 3), N.reshape(-1, 3), Rg[..., 3].ravel(),
               grid_faces(Rg.shape[0], NT_, closed=True), Rg[..., 4].ravel(), Rg[..., 5].ravel(), Rg[..., 6].ravel())
    if var == 'B':
        build_segments(name, side, cx)


def rrect(L, w, cr, n_edge, n_side, n_corner):
    """a rounded rectangle [0, L] × [−w/2, w/2] (s, n), counterclockwise: points + outward normals."""
    P, N = [], []
    def arc(cs, cn, a0, a1, m):
        for i in range(m):
            a = a0 + (a1 - a0) * i / m
            P.append((cs + cr * math.cos(a), cn + cr * math.sin(a))); N.append((math.cos(a), math.sin(a)))
    def edge(p0, p1, nrm, m):
        for i in range(m):
            t = i / m; P.append((p0[0] + (p1[0] - p0[0]) * t, p0[1] + (p1[1] - p0[1]) * t)); N.append(nrm)
    h = w / 2
    edge((cr, -h), (L - cr, -h), (0, -1), n_edge); arc(L - cr, -h + cr, -math.pi / 2, 0, n_corner)
    edge((L, -h + cr), (L, h - cr), (1, 0), n_side); arc(L - cr, h - cr, 0, math.pi / 2, n_corner)
    edge((L - cr, h), (cr, h), (0, 1), n_edge); arc(cr, h - cr, math.pi / 2, math.pi, n_corner)
    edge((0, h - cr), (0, -h + cr), (-1, 0), n_side); arc(cr, -h + cr, math.pi, 1.5 * math.pi, n_corner)
    return np.array(P), np.array(N)


def build_segments(name, side, cx):
    """B: five stone segments on the ring, crisp rounded edges, the light ribbon at their foot."""
    rin, rout = G['B_RIN'], G['B_ROUT']; rm = 0.5 * (rin + rout); w = rout - rin
    span = math.radians(G['ARC_SPAN']); L = rm * span; cr = G['B_CR']; re = G['B_RE']
    for k, (nm, thc) in enumerate(STAGES):
        th0 = math.radians(thc) + span / 2
        mp = lambda s_, n_: (cx + (rm + n_) * math.cos(th0 - s_ / rm), (rm + n_) * math.sin(th0 - s_ / rm))
        O2, N2 = rrect(L, w, cr, 64, 3, 6)
        nO = len(O2)
        rows = []
        for j in range(nO):
            s_, n_ = O2[j]; ns, nn = N2[j]
            px, py = mp(s_, n_)
            zf = float(z_face(np.array(px), np.array(py)))
            zt, zfl = zf + G['B_H'], zf - G['B_SINK']
            col = []
            for i in range(6):                                    # top edge (rounded)
                a = math.pi / 2 * i / 5
                u = re - re * math.sin(a); z = zt - re + re * math.cos(a)
                col.append((s_ - ns * u, n_ - nn * u, z, 0.0))
            for z, m in ((zfl + 0.016, 0.0), (zfl + 0.012, 1.0), (zfl - 0.5 * G['B_LIFT'], 1.0), (zfl - G['B_LIFT'], 1.0)):
                col.append((s_, n_, z, m))
            rows.append(col)
        Rg = np.array(rows).transpose(1, 0, 2)                    # rows × cols × 4 (s, n, z, mask)
        XY = np.array([[mp(a_, b_) for a_, b_ in zip(Rg[i, :, 0], Rg[i, :, 1])] for i in range(Rg.shape[0])])
        P = np.concatenate([XY, Rg[..., 2:3]], -1)
        N = numeric_normals(P)
        if N[0, :, 2].mean() < 0:
            N = -N
        gu = k + np.clip(Rg[..., 0] / L, 0, 0.999)
        Pw = P.reshape(-1, 3); Nw_ = N.reshape(-1, 3)
        Fw = grid_faces(Rg.shape[0], nO, closed=True)
        # the top: a flat patch inside row 0
        loop = XY[0]
        keepT = lambda x, y, lp=loop: pip(np.atleast_1d(x), np.atleast_1d(y), lp)
        ss, nn_ = np.meshgrid(np.arange(re + 0.02, L - re - 0.01, 0.035), np.arange(-w / 2 + re + 0.012, w / 2 - re - 0.01, 0.025))
        st = np.array([mp(a_, b_) for a_, b_ in zip(ss.ravel(), nn_.ravel())]).reshape(-1, 2)
        zt_f = lambda x, y: z_face(x, y) + G['B_H']
        Pt, Nt, Ft, nbt = cdt_region([loop], [], st, zt_f, n_face, keepT)
        remap = np.zeros(len(Pt), dtype=np.int64); extraP, extraN = [], []
        nxt = len(Pw)
        for i in range(len(Pt)):
            if i < nO:
                remap[i] = i
            else:
                remap[i] = nxt; nxt += 1; extraP.append(Pt[i]); extraN.append(Nt[i])
        Pall = np.concatenate([Pw, np.array(extraP).reshape(-1, 3)], 0); Nall = np.concatenate([Nw_, np.array(extraN).reshape(-1, 3)], 0)
        su = np.zeros(len(Pall)); su[:len(Pw)] = gu.ravel()
        # the top's inner vertices: progress from their angle
        if len(extraP):
            ex = np.array(extraP); thv = np.arctan2(ex[:, 1], ex[:, 0] - cx)
            sv = ((th0 - thv + math.pi) % (2 * math.pi) - math.pi) * rm / L
            su[len(Pw):] = k + np.clip(sv, 0, 0.999)
        msk = np.zeros(len(Pall)); msk[:len(Pw)] = Rg[..., 3].ravel()
        add_island(f'{name}_seg{k}', 'segmento', side, Pall, Nall, np.full(len(Pall), 9.0), Fw + remap[Ft].tolist(),
                   su, np.ones(len(Pall)), msk)


def band_rows(C):
    """the band along the outline columns C: U = the face's edge (rows from the face down to the joint), Lr = the
    canto (joint → bottom edge → the step's underside)."""
    up_rows, lo_rows = [], []
    for (ox, oy, nx, ny) in C:
        px, py = ox - nx * G['RE_TOP'], oy - ny * G['RE_TOP']
        zf = float(z_face(np.array(px), np.array(py)))
        nf = n_face(np.array(px), np.array(py))
        col_u, col_l = [], []
        for k in range(9):
            ang = math.pi / 2 * k / 8
            u = G['RE_TOP'] - G['RE_TOP'] * math.sin(ang); z = zf - G['RE_TOP'] + G['RE_TOP'] * math.cos(ang)
            n3 = nf if k == 0 else np.array([nx * math.sin(ang), ny * math.sin(ang), math.cos(ang)])
            col_u.append((ox - nx * u, oy - ny * u, z, *n3))
        zj = float(joint_z(ox, oy)); z0 = zf - G['RE_TOP']
        for k in (1, 2):
            col_u.append((ox, oy, z0 + (zj - z0) * k / 2, nx, ny, 0.0))
        zbot = float(zb(ox)); z1 = zbot + G['RE_BOT']
        col_l.append((ox, oy, zj, nx, ny, 0.0))
        for k in (1, 2):
            col_l.append((ox, oy, zj + (z1 - zj) * k / 2, nx, ny, 0.0))
        for k in range(1, 7):
            ang = math.pi / 2 * k / 6
            u = G['RE_BOT'] - G['RE_BOT'] * math.cos(ang); z = zbot + G['RE_BOT'] - G['RE_BOT'] * math.sin(ang)
            col_l.append((ox - nx * u, oy - ny * u, z, nx * math.cos(ang), ny * math.cos(ang), -math.sin(ang)))
        col_l.append((ox - nx * G['INSET'], oy - ny * G['INSET'], zbot, 0.0, 0.0, -1.0))
        up_rows.append(col_u); lo_rows.append(col_l)
    return np.array(up_rows).transpose(1, 0, 2), np.array(lo_rows).transpose(1, 0, 2)


def build_container(VAR):
    """the loose container: the HUD's end made round, every piece a lathe around its center."""
    NCC = G['NCC']
    ts = 2 * math.pi * np.arange(NCC) / NCC
    C = [(math.cos(t), math.sin(t), math.cos(t), math.sin(t)) for t in ts]
    U, Lr = band_rows(C)
    # the face: a thin flat ring from the charge ring to the edge, then the edge and the side down to the joint
    RO = G['RING_OUT']; r0 = 1 - G['RE_TOP']
    pre = []
    for r in (RO, 0.5 * (RO + r0)):
        row = []
        for t in ts:
            px, py = r * math.cos(t), r * math.sin(t)
            row.append((px, py, float(z_face(np.array(px), np.array(py))), *n_face(np.array(px), np.array(py))))
        pre.append(row)
    Uc = np.concatenate([np.array(pre), U], 0)
    Pc = Uc[..., :3].reshape(-1, 3)
    jd = np.minimum(np.abs(Pc[:, 2] - joint_z(Pc[:, 0], Pc[:, 1])), np.abs(np.hypot(Pc[:, 0], Pc[:, 1]) - RO))
    add_island('cara', 'cara', 0, Pc, Uc[..., 3:].reshape(-1, 3), jd, grid_faces(Uc.shape[0], NCC, closed=True))
    Pl = Lr[..., :3].reshape(-1, 3)
    add_island('canto', 'canto', 0, Pl, Lr[..., 3:].reshape(-1, 3), np.abs(Pl[:, 2] - joint_z(Pl[:, 0], Pl[:, 1])),
               grid_faces(Lr.shape[0], NCC, closed=True))
    # the back: set in, deep (it holds the cup), a rounded bottom edge and a flat bottom
    e, zbB = G['POD_E'], G['POD_B']
    prof = []
    rw = 1 - G['INSET']
    for k in range(4):
        prof.append((rw, None, k / 3, 1.0, 0.0))
    for k in range(1, 9):
        b = math.pi / 2 * k / 8
        prof.append((rw - e + e * math.cos(b), zbB + e - e * math.sin(b), None, math.cos(b), -math.sin(b)))
    for k in range(1, 5):
        prof.append(((rw - e) * (1 - k / 4), zbB, None, 0.0, -1.0))
    rows = []
    for (r, z, f, nr, nz) in prof:
        row = []
        for t in ts:
            zbot = float(zb(math.cos(t)))
            zz = z if z is not None else zbot + (zbB + e - zbot) * f
            row.append((r * math.cos(t), r * math.sin(t), zz, nr * math.cos(t), nr * math.sin(t), nz))
        rows.append(row)
    E_ = np.array(rows)
    add_island('espalda', 'espalda', 0, E_[..., :3].reshape(-1, 3), E_[..., 3:].reshape(-1, 3), np.full(E_.shape[0] * NCC, 9.0),
               grid_faces(E_.shape[0], NCC, closed=True, degen_last=True))
    build_membrane('membrana', 0, 0.0)
    build_ring('aro', 0, 0.0, VAR)
