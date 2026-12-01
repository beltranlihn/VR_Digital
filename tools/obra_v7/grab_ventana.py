"""grab_ventana.py (2026-11-23, QA) - captura de la vista de JUEGO del PIE desde Windows, sin Unreal y sin assets nuevos.

En PIE, CaptureViewport dibuja el mundo del EDITOR, y no hay herramienta MCP para HighResShot. Esta herramienta copia la ventana del
editor (o la del PIE flotante) con PrintWindow(PW_RENDERFULLCONTENT): funciona aunque otra ventana la tape. Si sale negra, usa
ImageGrab de la zona de la pantalla.

  python tools/obra_v7/grab_ventana.py lista                        # ventanas visibles de UnrealEditor.exe (hwnd, titulo, rect)
  python tools/obra_v7/grab_ventana.py captura <nombre> [--hwnd N] [--titulo texto]
        -> VR_Test/Saved/ClaudeScripts/ObraV7/caps/win/<nombre>.png (+ .json con hwnd, rect, metodo, % de pixeles negros)

Por defecto toma la ventana más grande de UnrealEditor.exe (con PIE en el viewport, ahí está la vista de juego).
"""
import ctypes, ctypes.wintypes as W, json, os, sys, time

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
SAL = os.path.join(ROOT, "VR_Test", "Saved", "ClaudeScripts", "ObraV7", "caps", "win")
u32 = ctypes.windll.user32
g32 = ctypes.windll.gdi32
k32 = ctypes.windll.kernel32
try:
    u32.SetProcessDpiAwareness = None
    ctypes.windll.shcore.SetProcessDpiAwareness(2)   # pixeles reales (el monitor tiene escala de Windows)
except Exception:
    pass


def proceso(hwnd):
    pid = W.DWORD()
    u32.GetWindowThreadProcessId(hwnd, ctypes.byref(pid))
    h = k32.OpenProcess(0x1000, False, pid.value)   # PROCESS_QUERY_LIMITED_INFORMATION
    if not h:
        return ""
    buf = ctypes.create_unicode_buffer(512)
    n = W.DWORD(512)
    k32.QueryFullProcessImageNameW(h, 0, buf, ctypes.byref(n))
    k32.CloseHandle(h)
    return os.path.basename(buf.value)


def ventanas():
    res = []
    CB = ctypes.WINFUNCTYPE(ctypes.c_bool, W.HWND, W.LPARAM)

    def cb(hwnd, _):
        if not u32.IsWindowVisible(hwnd):
            return True
        if proceso(hwnd).lower() != "unrealeditor.exe":
            return True
        n = u32.GetWindowTextLengthW(hwnd)
        t = ctypes.create_unicode_buffer(n + 1)
        u32.GetWindowTextW(hwnd, t, n + 1)
        r = W.RECT()
        u32.GetWindowRect(hwnd, ctypes.byref(r))
        res.append({"hwnd": int(hwnd), "titulo": t.value, "rect": [r.left, r.top, r.right, r.bottom],
                    "area": (r.right - r.left) * (r.bottom - r.top), "minimizada": bool(u32.IsIconic(hwnd))})
        return True
    u32.EnumWindows(CB(cb), 0)
    return sorted(res, key=lambda x: -x["area"])


def print_window(hwnd):
    from PIL import Image
    r = W.RECT()
    u32.GetWindowRect(hwnd, ctypes.byref(r))
    w, h = r.right - r.left, r.bottom - r.top
    hdc = u32.GetWindowDC(hwnd)
    mdc = g32.CreateCompatibleDC(hdc)
    bmp = g32.CreateCompatibleBitmap(hdc, w, h)
    g32.SelectObject(mdc, bmp)
    ok = u32.PrintWindow(hwnd, mdc, 2)   # PW_RENDERFULLCONTENT: incluye lo que dibuja DirectX
    class BIH(ctypes.Structure):
        _fields_ = [("biSize", W.DWORD), ("biWidth", W.LONG), ("biHeight", W.LONG), ("biPlanes", W.WORD), ("biBitCount", W.WORD),
                    ("biCompression", W.DWORD), ("biSizeImage", W.DWORD), ("biXPelsPerMeter", W.LONG), ("biYPelsPerMeter", W.LONG),
                    ("biClrUsed", W.DWORD), ("biClrImportant", W.DWORD)]
    bi = BIH(ctypes.sizeof(BIH), w, -h, 1, 32, 0, 0, 0, 0, 0, 0)
    buf = ctypes.create_string_buffer(w * h * 4)
    g32.GetDIBits(mdc, bmp, 0, h, buf, ctypes.byref(bi), 0)
    g32.DeleteObject(bmp); g32.DeleteDC(mdc); u32.ReleaseDC(hwnd, hdc)
    im = Image.frombuffer("RGB", (w, h), buf, "raw", "BGRX", 0, 1)
    return im, bool(ok), [r.left, r.top, r.right, r.bottom]


def negro(im):
    g = im.convert("L").resize((200, 120))
    px = list(g.getdata())
    return sum(1 for p in px if p < 6) / float(len(px))


def captura(nombre, hwnd=None, titulo=None):
    from PIL import ImageGrab
    vs = ventanas()
    if titulo:
        vs = [v for v in vs if titulo.lower() in v["titulo"].lower()]
    if hwnd:
        vs = [v for v in vs if v["hwnd"] == hwnd]
    if not vs:
        raise SystemExit("no hay ventana de UnrealEditor.exe que cumpla")
    v = vs[0]
    im, ok, rect = print_window(v["hwnd"])
    metodo, n = "PrintWindow", negro(im)
    if not ok or n > 0.97:
        im = ImageGrab.grab(bbox=tuple(rect), all_screens=True)
        metodo, n = "ImageGrab", negro(im)
    os.makedirs(SAL, exist_ok=True)
    p = os.path.join(SAL, nombre + ".png")
    im.save(p)
    meta = {"png": p, "hwnd": v["hwnd"], "titulo": v["titulo"], "rect": rect, "metodo": metodo, "negro": round(n, 3),
            "tam": list(im.size), "hora": time.strftime("%H:%M:%S")}
    with open(os.path.join(SAL, nombre + ".json"), "w", encoding="utf-8") as f:
        json.dump(meta, f, ensure_ascii=False, indent=1)
    return meta


if __name__ == "__main__":
    a = sys.argv[1:]
    if not a or a[0] == "lista":
        print(json.dumps(ventanas(), ensure_ascii=False, indent=1))
    elif a[0] == "captura":
        hw = int(a[a.index("--hwnd") + 1]) if "--hwnd" in a else None
        ti = a[a.index("--titulo") + 1] if "--titulo" in a else None
        print(json.dumps(captura(a[1], hw, ti), ensure_ascii=False))
