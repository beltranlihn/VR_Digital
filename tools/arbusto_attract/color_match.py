"""color_match.py - compare the palette of reference images and lab captures, region by region, in CIELAB.
Usage: python color_match.py img1 [img2 ...]
Regions (colour-based, the same rule for every image):
  sky    : rows above the horizon line (first row where the lower content starts, estimated per image: arg)
  below  : rows below; split into 'bush' (chroma >= C_SPLIT) and 'sand' (chroma < C_SPLIT)
  bush is then split by lightness tertiles: 'fold' (darkest 20 %), 'body' (middle), 'light' (brightest 20 %)
Prints L* (lightness), C* (chroma), h (hue angle, deg) medians + the sRGB of the median Lab of each region.
"""
import sys
import numpy as np
from PIL import Image

C_SPLIT = 18.0


def srgb_to_lab(rgb):
    c = rgb / 255.0
    c = np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)
    M = np.array([[0.4124, 0.3576, 0.1805], [0.2126, 0.7152, 0.0722], [0.0193, 0.1192, 0.9505]])
    xyz = c @ M.T / np.array([0.95047, 1.0, 1.08883])
    f = np.where(xyz > 0.008856, np.cbrt(xyz), 7.787 * xyz + 16 / 116)
    L = 116 * f[..., 1] - 16; a = 500 * (f[..., 0] - f[..., 1]); b = 200 * (f[..., 1] - f[..., 2])
    return np.stack([L, a, b], -1)


def lab_to_srgb(lab):
    L, a, b = lab
    fy = (L + 16) / 116; fx = fy + a / 500; fz = fy - b / 200
    f = np.array([fx, fy, fz])
    xyz = np.where(f ** 3 > 0.008856, f ** 3, (f - 16 / 116) / 7.787) * np.array([0.95047, 1.0, 1.08883])
    Mi = np.linalg.inv(np.array([[0.4124, 0.3576, 0.1805], [0.2126, 0.7152, 0.0722], [0.0193, 0.1192, 0.9505]]))
    c = np.clip(Mi @ xyz, 0, 1)
    c = np.where(c <= 0.0031308, c * 12.92, 1.055 * c ** (1 / 2.4) - 0.055)
    return (c * 255 + 0.5).astype(int)


def horizon_row(lab):
    # the horizon: the first row (from the top) where the row's chroma or lightness variance jumps
    H = lab.shape[0]
    rowC = np.hypot(lab[..., 1], lab[..., 2]).std(1) + lab[..., 0].std(1)
    base = np.median(rowC[: H // 5])
    for y in range(H // 5, H):
        if rowC[y] > base * 2.2 + 2:
            return y
    return H // 2


def describe(name, lab):
    out = {}
    if len(lab) == 0:
        return out
    C = np.hypot(lab[:, 1], lab[:, 2]); h = np.degrees(np.arctan2(lab[:, 2], lab[:, 1])) % 360
    med = np.median(lab, 0)
    out = dict(n=len(lab), L=np.median(lab[:, 0]), C=np.median(C), h=np.median(h), rgb=lab_to_srgb(med),
               Lp=(np.percentile(lab[:, 0], 10), np.percentile(lab[:, 0], 90)))
    print(f'  {name:6s} {out["n"]:6d}px  L* {out["L"]:5.1f} (p10-p90 {out["Lp"][0]:4.1f}-{out["Lp"][1]:4.1f})  '
          f'C* {out["C"]:5.1f}  h {out["h"]:5.1f}°   #{out["rgb"][0]:02x}{out["rgb"][1]:02x}{out["rgb"][2]:02x}')
    return out


def analyse(path, hz=None):
    im = np.asarray(Image.open(path).convert('RGB').resize((480, 270)), np.float64)
    lab = srgb_to_lab(im)
    y0 = horizon_row(lab) if hz is None else int(hz * lab.shape[0])
    print(f'== {path.split(chr(92))[-1].split("/")[-1]}  (horizon at row {y0}/{lab.shape[0]})')
    sky = lab[: max(y0 - 3, 1)].reshape(-1, 3)
    top = lab[: max(y0 // 4, 1)].reshape(-1, 3); hor = lab[max(y0 - 12, 0): max(y0 - 2, 1)].reshape(-1, 3)
    below = lab[y0 + 2:].reshape(-1, 3)
    Cb = np.hypot(below[:, 1], below[:, 2])
    bush = below[Cb >= C_SPLIT]; sand = below[Cb < C_SPLIT]
    r = {}
    r['skyTop'] = describe('skyTop', top); r['skyHor'] = describe('skyHor', hor)
    r['sand'] = describe('sand', sand)
    if len(bush):
        q20, q80 = np.percentile(bush[:, 0], [20, 80])
        r['fold'] = describe('fold', bush[bush[:, 0] <= q20])
        r['body'] = describe('body', bush[(bush[:, 0] > q20) & (bush[:, 0] < q80)])
        r['light'] = describe('light', bush[bush[:, 0] >= q80])
    print(f'  bush share of lower area: {len(bush) / max(len(below), 1) * 100:.0f} %')
    return r


if __name__ == '__main__':
    for a in sys.argv[1:]:
        p, _, hz = a.partition('@')
        analyse(p, float(hz) if hz else None)
