"""mb_shading.py - el SOMBREADO COMPLETO de M_BreathBlob_SC, portado tal cual (leido del material vivo el 2026-11-22).

Custom_0 (cola, despues del march):
  nrm = normalize(float3(dx-dc, dy-dc, dz-dc) + 0.00001)      diferencias hacia adelante, o = Rad*0.06, en np
  giro alrededor de X por GPh; balanceo de la luz: giro alrededor de Z por 0.7*sin(GPh*0.375)
  campo de flujo: q = np*FlowScale; fl = 3 senos con dominio deformado; nrm = normalize(nrm + (FlowAmt+Mot)*fl)
  return float4(nrm, cov)
Grafo despues del Custom (verificado con get_expression_inputs): ComponentMask rgb -> Dot(L = Constant3Vector_0
(0.42,-0.57,0.71)) -> *0.5 -> +0.5 -> Saturate -> Lerp(ColorShadow, ColorLight) -> *BreathBright -> Emissive;
Opacity = cov (alfa del Custom). Material Translucent + Unlit. NO hay fresnel, rim ni wrap.
La malla usa EXACTAMENTE esta funcion (mismo codigo de normal) en el PS: BlobShade().
"""
import numpy as np
from mb_field import PAR


def _field_np(p, P, R, k):
    res = np.full(p.shape[:-1], 100000.0)
    for j in range(P.shape[0]):
        ds = np.linalg.norm(p - P[j], axis=-1) - R[j]
        h = np.clip(0.5 + 0.5 * (res - ds) / k, 0, 1)
        res = res + (ds - res) * h - k * h * (1 - h)
    return res


def BlobNormalFD(p, P, R, k, Rad):
    """La normal del Custom_0, literal: diferencias hacia adelante con o = Rad*0.06."""
    o = Rad * 0.06
    dc = _field_np(p, P, R, k)
    dx = _field_np(p + [o, 0, 0], P, R, k)
    dy = _field_np(p + [0, o, 0], P, R, k)
    dz = _field_np(p + [0, 0, o], P, R, k)
    g = np.stack([dx - dc, dy - dc, dz - dc], -1) + 0.00001
    return g / np.linalg.norm(g, axis=-1, keepdims=True)


def BlobShade(np_, nrm, GPh, Mot, bright, par=PAR):
    """Cola del Custom_0 + grafo -> emisivo lineal (H,W,3)."""
    nx, ny, nz = nrm[..., 0], nrm[..., 1], nrm[..., 2]
    gc, gs = np.cos(GPh), np.sin(GPh)
    nx, ny, nz = nx, gc * ny - gs * nz, gs * ny + gc * nz
    sw = 0.7 * np.sin(GPh * 0.375)
    zc, zs = np.cos(sw), np.sin(sw)
    nx, ny, nz = zc * nx - zs * ny, zs * nx + zc * ny, nz
    q = np_ * max(par['FlowScale'], 0.001)
    qx, qy, qz = q[..., 0], q[..., 1], q[..., 2]
    fx = np.sin(qy * 1.3 + GPh * 0.875 + 1.7 * np.sin(qz * 0.8 - GPh * 0.5))
    fy = np.sin(qz * 1.1 - GPh * 0.625 + 1.7 * np.sin(qx * 1.2 + GPh * 0.75))
    fz = np.sin(qx * 0.9 + GPh * 1.125 + 1.7 * np.sin(qy * 1.0 - GPh * 0.375))
    a = par['FlowAmt'] + Mot
    n = np.stack([nx + a * fx, ny + a * fy, nz + a * fz], -1)
    n /= np.linalg.norm(n, axis=-1, keepdims=True) + 1e-12
    L = np.array(par['L'])
    t = np.clip((n @ L) * 0.5 + 0.5, 0, 1)[..., None]
    return (np.array(par['ColorShadow']) * (1 - t) + np.array(par['ColorLight']) * t) * bright


def to_srgb(lin):
    lin = np.clip(lin, 0, 1)
    return np.where(lin <= 0.0031308, lin * 12.92, 1.055 * lin ** (1 / 2.4) - 0.055)
