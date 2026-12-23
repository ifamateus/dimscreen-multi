# -*- coding: utf-8 -*-
"""
DimScreen Multi
===============
Escurecedor de tela para Windows com suporte real a MULTIPLOS MONITORES.

Cria uma janela preta semitransparente por monitor (layered + click-through +
always on top). Cada monitor tem seu proprio nivel de escurecimento, salvo em
%APPDATA%\\DimScreenMulti\\config.json.

Sem dependencias externas: so ctypes/win32 da stdlib.
"""

import ctypes
import json
import os
import sys
import winreg
from ctypes import wintypes, byref, sizeof, POINTER

APP_NAME = "DimScreen Multi"
APP_ID = "DimScreenMulti"
CONFIG_DIR = os.path.join(os.environ.get("APPDATA", os.path.expanduser("~")), APP_ID)
CONFIG_PATH = os.path.join(CONFIG_DIR, "config.json")

# ---------------------------------------------------------------- win32 setup
user32 = ctypes.WinDLL("user32", use_last_error=True)
gdi32 = ctypes.WinDLL("gdi32", use_last_error=True)
shell32 = ctypes.WinDLL("shell32", use_last_error=True)
kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)

LRESULT = ctypes.c_ssize_t
HMONITOR = wintypes.HANDLE

WS_POPUP = 0x80000000
WS_EX_LAYERED = 0x00080000
WS_EX_TRANSPARENT = 0x00000020
WS_EX_TOOLWINDOW = 0x00000080
WS_EX_TOPMOST = 0x00000008
WS_EX_NOACTIVATE = 0x08000000
LWA_ALPHA = 0x02

SW_HIDE = 0
SW_SHOWNA = 8
HWND_TOPMOST = -1
SWP_NOSIZE = 0x0001
SWP_NOMOVE = 0x0002
SWP_NOACTIVATE = 0x0010
SWP_NOOWNERZORDER = 0x0200

WM_NULL = 0x0000
WM_DESTROY = 0x0002
WM_SETTINGCHANGE = 0x001A
WM_SETCURSOR = 0x0020
WM_MOUSEACTIVATE = 0x0021
WM_NCHITTEST = 0x0084
WM_DISPLAYCHANGE = 0x007E
WM_COMMAND = 0x0111
WM_TIMER = 0x0113
WM_LBUTTONDOWN = 0x0201
WM_LBUTTONUP = 0x0202
WM_RBUTTONDOWN = 0x0204
WM_RBUTTONUP = 0x0205
WM_MBUTTONDOWN = 0x0207
WM_HOTKEY = 0x0312
WM_APP = 0x8000
WM_TRAY = WM_APP + 1
WM_WAKE = WM_APP + 2

GWL_EXSTYLE = -20
ES_CONTINUOUS = 0x80000000
ES_SYSTEM_REQUIRED = 0x00000001

HTTRANSPARENT = -1
HTCLIENT = 1
MA_NOACTIVATE = 3

NIM_ADD, NIM_MODIFY, NIM_DELETE = 0, 1, 2
NIF_MESSAGE, NIF_ICON, NIF_TIP = 0x01, 0x02, 0x04

MF_STRING = 0x0000
MF_POPUP = 0x0010
MF_SEPARATOR = 0x0800
MF_CHECKED = 0x0008
MF_BYCOMMAND = 0x0000
TPM_RIGHTBUTTON = 0x0002
TPM_NONOTIFY = 0x0080
TPM_RETURNCMD = 0x0100

MONITOR_DEFAULTTONEAREST = 2
MONITORINFOF_PRIMARY = 0x01
EDD_GET_DEVICE_INTERFACE_NAME = 0x01

SM_CXSMICON = 49
BI_RGB = 0
DIB_RGB_COLORS = 0

MOD_ALT, MOD_CONTROL, MOD_SHIFT, MOD_WIN, MOD_NOREPEAT = 1, 2, 4, 8, 0x4000

TIMER_TOPMOST = 1

WNDPROC = ctypes.WINFUNCTYPE(LRESULT, wintypes.HWND, wintypes.UINT,
                             wintypes.WPARAM, wintypes.LPARAM)
MONITORENUMPROC = ctypes.WINFUNCTYPE(wintypes.BOOL, HMONITOR, wintypes.HDC,
                                     POINTER(wintypes.RECT), wintypes.LPARAM)


class GUID(ctypes.Structure):
    _fields_ = [("Data1", wintypes.DWORD), ("Data2", wintypes.WORD),
                ("Data3", wintypes.WORD), ("Data4", ctypes.c_byte * 8)]


class WNDCLASSEXW(ctypes.Structure):
    _fields_ = [("cbSize", wintypes.UINT), ("style", wintypes.UINT),
                ("lpfnWndProc", WNDPROC), ("cbClsExtra", ctypes.c_int),
                ("cbWndExtra", ctypes.c_int), ("hInstance", wintypes.HINSTANCE),
                ("hIcon", wintypes.HICON), ("hCursor", wintypes.HANDLE),
                ("hbrBackground", wintypes.HBRUSH),
                ("lpszMenuName", wintypes.LPCWSTR),
                ("lpszClassName", wintypes.LPCWSTR), ("hIconSm", wintypes.HICON)]


class MONITORINFOEXW(ctypes.Structure):
    _fields_ = [("cbSize", wintypes.DWORD), ("rcMonitor", wintypes.RECT),
                ("rcWork", wintypes.RECT), ("dwFlags", wintypes.DWORD),
                ("szDevice", wintypes.WCHAR * 32)]


class DISPLAY_DEVICEW(ctypes.Structure):
    _fields_ = [("cb", wintypes.DWORD), ("DeviceName", wintypes.WCHAR * 32),
                ("DeviceString", wintypes.WCHAR * 128),
                ("StateFlags", wintypes.DWORD),
                ("DeviceID", wintypes.WCHAR * 128),
                ("DeviceKey", wintypes.WCHAR * 128)]


class NOTIFYICONDATAW(ctypes.Structure):
    _fields_ = [("cbSize", wintypes.DWORD), ("hWnd", wintypes.HWND),
                ("uID", wintypes.UINT), ("uFlags", wintypes.UINT),
                ("uCallbackMessage", wintypes.UINT), ("hIcon", wintypes.HICON),
                ("szTip", wintypes.WCHAR * 128), ("dwState", wintypes.DWORD),
                ("dwStateMask", wintypes.DWORD), ("szInfo", wintypes.WCHAR * 256),
                ("uVersion", wintypes.UINT), ("szInfoTitle", wintypes.WCHAR * 64),
                ("dwInfoFlags", wintypes.DWORD), ("guidItem", GUID),
                ("hBalloonIcon", wintypes.HICON)]


class ICONINFO(ctypes.Structure):
    _fields_ = [("fIcon", wintypes.BOOL), ("xHotspot", wintypes.DWORD),
                ("yHotspot", wintypes.DWORD), ("hbmMask", wintypes.HBITMAP),
                ("hbmColor", wintypes.HBITMAP)]


class BITMAPINFOHEADER(ctypes.Structure):
    _fields_ = [("biSize", wintypes.DWORD), ("biWidth", wintypes.LONG),
                ("biHeight", wintypes.LONG), ("biPlanes", wintypes.WORD),
                ("biBitCount", wintypes.WORD), ("biCompression", wintypes.DWORD),
                ("biSizeImage", wintypes.DWORD), ("biXPelsPerMeter", wintypes.LONG),
                ("biYPelsPerMeter", wintypes.LONG), ("biClrUsed", wintypes.DWORD),
                ("biClrImportant", wintypes.DWORD)]


def _sig():
    """Assinaturas explicitas: obrigatorio em 64 bits (HWND e ponteiro)."""
    user32.DefWindowProcW.argtypes = [wintypes.HWND, wintypes.UINT,
                                      wintypes.WPARAM, wintypes.LPARAM]
    user32.DefWindowProcW.restype = LRESULT
    user32.CreateWindowExW.argtypes = [
        wintypes.DWORD, wintypes.LPCWSTR, wintypes.LPCWSTR, wintypes.DWORD,
        ctypes.c_int, ctypes.c_int, ctypes.c_int, ctypes.c_int,
        wintypes.HWND, wintypes.HMENU, wintypes.HINSTANCE, wintypes.LPVOID]
    user32.CreateWindowExW.restype = wintypes.HWND
    user32.RegisterClassExW.argtypes = [POINTER(WNDCLASSEXW)]
    user32.RegisterClassExW.restype = wintypes.ATOM
    user32.SetLayeredWindowAttributes.argtypes = [wintypes.HWND, wintypes.COLORREF,
                                                  wintypes.BYTE, wintypes.DWORD]
    user32.SetLayeredWindowAttributes.restype = wintypes.BOOL
    user32.SetWindowPos.argtypes = [wintypes.HWND, wintypes.HWND, ctypes.c_int,
                                    ctypes.c_int, ctypes.c_int, ctypes.c_int,
                                    wintypes.UINT]
    user32.SetWindowPos.restype = wintypes.BOOL
    user32.ShowWindow.argtypes = [wintypes.HWND, ctypes.c_int]
    user32.DestroyWindow.argtypes = [wintypes.HWND]
    user32.EnumDisplayMonitors.argtypes = [wintypes.HDC, POINTER(wintypes.RECT),
                                           MONITORENUMPROC, wintypes.LPARAM]
    user32.EnumDisplayMonitors.restype = wintypes.BOOL
    user32.GetMonitorInfoW.argtypes = [HMONITOR, ctypes.c_void_p]
    user32.GetMonitorInfoW.restype = wintypes.BOOL
    user32.MonitorFromPoint.argtypes = [wintypes.POINT, wintypes.DWORD]
    user32.MonitorFromPoint.restype = HMONITOR
    user32.EnumDisplayDevicesW.argtypes = [wintypes.LPCWSTR, wintypes.DWORD,
                                           POINTER(DISPLAY_DEVICEW), wintypes.DWORD]
    user32.EnumDisplayDevicesW.restype = wintypes.BOOL
    user32.CreatePopupMenu.restype = wintypes.HMENU
    user32.AppendMenuW.argtypes = [wintypes.HMENU, wintypes.UINT,
                                   ctypes.c_size_t, wintypes.LPCWSTR]
    user32.AppendMenuW.restype = wintypes.BOOL
    user32.CheckMenuRadioItem.argtypes = [wintypes.HMENU, wintypes.UINT,
                                          wintypes.UINT, wintypes.UINT,
                                          wintypes.UINT]
    user32.TrackPopupMenu.argtypes = [wintypes.HMENU, wintypes.UINT, ctypes.c_int,
                                      ctypes.c_int, ctypes.c_int, wintypes.HWND,
                                      ctypes.c_void_p]
    user32.TrackPopupMenu.restype = wintypes.BOOL
    user32.DestroyMenu.argtypes = [wintypes.HMENU]
    user32.SetForegroundWindow.argtypes = [wintypes.HWND]
    user32.PostMessageW.argtypes = [wintypes.HWND, wintypes.UINT,
                                    wintypes.WPARAM, wintypes.LPARAM]
    user32.RegisterHotKey.argtypes = [wintypes.HWND, ctypes.c_int,
                                      wintypes.UINT, wintypes.UINT]
    user32.RegisterHotKey.restype = wintypes.BOOL
    user32.UnregisterHotKey.argtypes = [wintypes.HWND, ctypes.c_int]
    user32.SetTimer.argtypes = [wintypes.HWND, ctypes.c_size_t, wintypes.UINT,
                                ctypes.c_void_p]
    user32.SetTimer.restype = ctypes.c_size_t
    user32.KillTimer.argtypes = [wintypes.HWND, ctypes.c_size_t]
    user32.GetMessageW.argtypes = [POINTER(wintypes.MSG), wintypes.HWND,
                                   wintypes.UINT, wintypes.UINT]
    user32.GetMessageW.restype = ctypes.c_int
    user32.CreateIconIndirect.argtypes = [POINTER(ICONINFO)]
    user32.CreateIconIndirect.restype = wintypes.HICON
    user32.DestroyIcon.argtypes = [wintypes.HICON]
    user32.MessageBoxW.argtypes = [wintypes.HWND, wintypes.LPCWSTR,
                                   wintypes.LPCWSTR, wintypes.UINT]
    gdi32.CreateSolidBrush.argtypes = [wintypes.COLORREF]
    gdi32.CreateSolidBrush.restype = wintypes.HBRUSH
    gdi32.CreateDIBSection.argtypes = [wintypes.HDC, ctypes.c_void_p, wintypes.UINT,
                                       POINTER(ctypes.c_void_p), wintypes.HANDLE,
                                       wintypes.DWORD]
    gdi32.CreateDIBSection.restype = wintypes.HBITMAP
    gdi32.CreateBitmap.argtypes = [ctypes.c_int, ctypes.c_int, wintypes.UINT,
                                   wintypes.UINT, ctypes.c_void_p]
    gdi32.CreateBitmap.restype = wintypes.HBITMAP
    gdi32.DeleteObject.argtypes = [wintypes.HGDIOBJ]
    shell32.Shell_NotifyIconW.argtypes = [wintypes.DWORD, POINTER(NOTIFYICONDATAW)]
    shell32.Shell_NotifyIconW.restype = wintypes.BOOL
    kernel32.GetModuleHandleW.argtypes = [wintypes.LPCWSTR]
    kernel32.GetModuleHandleW.restype = wintypes.HMODULE
    kernel32.SetThreadExecutionState.argtypes = [wintypes.DWORD]
    kernel32.SetThreadExecutionState.restype = wintypes.DWORD
    user32.GetWindowLongPtrW.argtypes = [wintypes.HWND, ctypes.c_int]
    user32.GetWindowLongPtrW.restype = ctypes.c_ssize_t
    user32.SetWindowLongPtrW.argtypes = [wintypes.HWND, ctypes.c_int,
                                         ctypes.c_ssize_t]
    user32.SetWindowLongPtrW.restype = ctypes.c_ssize_t
    user32.SetCursor.argtypes = [wintypes.HANDLE]
    user32.SetCursor.restype = wintypes.HANDLE


_sig()


def set_dpi_aware():
    """PER_MONITOR_AWARE_V2: retangulos batem com pixels fisicos mesmo com
    monitores em escalas de DPI diferentes."""
    ptr = 0xFFFFFFFFFFFFFFFC if sizeof(ctypes.c_void_p) == 8 else 0xFFFFFFFC
    try:
        user32.SetProcessDpiAwarenessContext.argtypes = [ctypes.c_void_p]
        user32.SetProcessDpiAwarenessContext.restype = wintypes.BOOL
        if user32.SetProcessDpiAwarenessContext(ctypes.c_void_p(ptr)):
            return
    except AttributeError:
        pass
    try:
        ctypes.WinDLL("shcore").SetProcessDpiAwareness(2)
    except Exception:
        user32.SetProcessDPIAware()


# ------------------------------------------------------------------- monitores
def _friendly_name(device_name):
    """Nome real do monitor lido do EDID no registro (ex.: 'U2412M')."""
    dd = DISPLAY_DEVICEW()
    dd.cb = sizeof(dd)
    if not user32.EnumDisplayDevicesW(device_name, 0, byref(dd),
                                      EDD_GET_DEVICE_INTERFACE_NAME):
        return None, None
    fallback = dd.DeviceString or None
    parts = dd.DeviceID.split("#")
    if len(parts) < 3:
        return fallback, None
    path = "SYSTEM\\CurrentControlSet\\Enum\\DISPLAY\\%s\\%s\\Device Parameters" % (
        parts[1], parts[2])
    try:
        with winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, path) as k:
            edid = winreg.QueryValueEx(k, "EDID")[0]
    except OSError:
        return fallback, "%s_%s" % (parts[1], parts[2])

    name = serial = None
    for off in (54, 72, 90, 108):
        d = edid[off:off + 18]
        if len(d) < 18 or d[0] or d[1] or d[2]:
            continue
        text = bytes(d[5:18]).split(b"\n")[0].decode("cp1252", "ignore").strip()
        if d[3] == 0xFC and text:
            name = text
        elif d[3] == 0xFF and text:
            serial = text
    return (name or fallback), "%s_%s" % (parts[1], serial or parts[2])


class Monitor(object):
    def __init__(self, handle, info, index):
        self.handle_value = ctypes.cast(handle, ctypes.c_void_p).value
        self.device = info.szDevice
        self.rect = (info.rcMonitor.left, info.rcMonitor.top,
                     info.rcMonitor.right, info.rcMonitor.bottom)
        self.primary = bool(info.dwFlags & MONITORINFOF_PRIMARY)
        self.index = index
        name, uid = _friendly_name(self.device)
        self.name = name or ("Monitor %d" % (index + 1))
        self.key = uid or self.device
        self.hwnd = None
        self.level = 0

    @property
    def width(self):
        return self.rect[2] - self.rect[0]

    @property
    def height(self):
        return self.rect[3] - self.rect[1]

    def label(self):
        return "%d. %s  %dx%d%s" % (
            self.index + 1, self.name, self.width, self.height,
            "  (principal)" if self.primary else "")


def enum_monitors():
    found = []

    def cb(hmon, hdc, lprc, data):
        mi = MONITORINFOEXW()
        mi.cbSize = sizeof(MONITORINFOEXW)
        if user32.GetMonitorInfoW(hmon, byref(mi)):
            found.append((hmon, mi))
        return True

    proc = MONITORENUMPROC(cb)
    user32.EnumDisplayMonitors(None, None, proc, 0)
    # ordena pela posicao na area de trabalho virtual (esquerda -> direita)
    found.sort(key=lambda t: (t[1].rcMonitor.left, t[1].rcMonitor.top))
    return [Monitor(h, mi, i) for i, (h, mi) in enumerate(found)]


# ----------------------------------------------------------------- icone tray
def _light_theme():
    try:
        path = "Software\\Microsoft\\Windows\\CurrentVersion\\Themes\\Personalize"
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, path) as k:
            return bool(winreg.QueryValueEx(k, "SystemUsesLightTheme")[0])
    except OSError:
        return False


def make_tray_icon(level):
    """Disco cuja luminosidade representa o quanto a tela esta escurecida."""
    size = user32.GetSystemMetrics(SM_CXSMICON) or 16
    light = _light_theme()
    fg = (40, 40, 40) if light else (245, 245, 245)
    inner = int(round(255 * (1.0 - level / 100.0)))
    if light:
        inner = int(round(inner * 0.82 + 25))
    c = (size - 1) / 2.0
    r_out = size / 2.0 - 0.6
    r_in = max(1.0, r_out - max(1.6, size / 8.0))

    buf = bytearray(size * size * 4)
    ss = 3  # supersampling, so pra borda nao ficar serrilhada
    total = float(ss * ss)
    for y in range(size):
        for x in range(size):
            ring = disc = 0
            for sy in range(ss):
                for sx in range(ss):
                    px = x + (sx + 0.5) / ss - c
                    py = y + (sy + 0.5) / ss - c
                    d = (px * px + py * py) ** 0.5
                    if d <= r_in:
                        disc += 1
                    elif d <= r_out:
                        ring += 1
            a_disc, a_ring = disc / total, ring / total
            a = a_disc + a_ring
            if a <= 0.002:
                continue
            b = (inner * a_disc + fg[2] * a_ring) / a
            g = (inner * a_disc + fg[1] * a_ring) / a
            r = (inner * a_disc + fg[0] * a_ring) / a
            alpha = int(round(255 * min(1.0, a)))
            o = (y * size + x) * 4
            # BGRA com alpha pre-multiplicado
            buf[o] = int(b * alpha / 255.0)
            buf[o + 1] = int(g * alpha / 255.0)
            buf[o + 2] = int(r * alpha / 255.0)
            buf[o + 3] = alpha

    bmi = BITMAPINFOHEADER()
    bmi.biSize = sizeof(BITMAPINFOHEADER)
    bmi.biWidth = size
    bmi.biHeight = -size  # top-down
    bmi.biPlanes = 1
    bmi.biBitCount = 32
    bmi.biCompression = BI_RGB
    bits = ctypes.c_void_p()
    hbm = gdi32.CreateDIBSection(None, byref(bmi), DIB_RGB_COLORS, byref(bits),
                                 None, 0)
    if not hbm:
        return None
    ctypes.memmove(bits, bytes(buf), len(buf))
    hbm_mask = gdi32.CreateBitmap(size, size, 1, 1, None)
    ii = ICONINFO(True, 0, 0, hbm_mask, hbm)
    hicon = user32.CreateIconIndirect(byref(ii))
    gdi32.DeleteObject(hbm)
    gdi32.DeleteObject(hbm_mask)
    return hicon


# -------------------------------------------------------------------- hotkeys
VK = {
    "up": 0x26, "down": 0x28, "left": 0x25, "right": 0x27, "home": 0x24,
    "end": 0x23, "pgup": 0x21, "pageup": 0x21, "pgdn": 0x22, "pagedown": 0x22,
    "ins": 0x2D, "insert": 0x2D, "del": 0x2E, "delete": 0x2E, "space": 0x20,
    "esc": 0x1B, "escape": 0x1B, "pause": 0x13, "tab": 0x09, "enter": 0x0D,
    "backspace": 0x08, "printscreen": 0x2C, "scrolllock": 0x91,
    "numplus": 0x6B, "numminus": 0x6D, "plus": 0xBB, "minus": 0xBD,
}
for _i in range(12):
    VK["f%d" % (_i + 1)] = 0x70 + _i
for _ch in "0123456789":
    VK[_ch] = ord(_ch)
for _ch in "abcdefghijklmnopqrstuvwxyz":
    VK[_ch] = ord(_ch.upper())

MODS = {"ctrl": MOD_CONTROL, "control": MOD_CONTROL, "alt": MOD_ALT,
        "shift": MOD_SHIFT, "win": MOD_WIN}


def parse_hotkey(text):
    mods = 0
    vk = None
    for part in str(text).lower().replace(" ", "").split("+"):
        if not part:
            continue
        if part in MODS:
            mods |= MODS[part]
        elif part in VK:
            vk = VK[part]
        else:
            return None
    return (mods | MOD_NOREPEAT, vk) if vk else None


# --------------------------------------------------------------------- config
DEFAULT_CONFIG = {
    "step": 10,
    "max_level": 90,
    "keep_on_top": True,
    "hotkeys": {
        "cursor_more": "ctrl+alt+down",
        "cursor_less": "ctrl+alt+up",
        "all_more": "ctrl+alt+shift+down",
        "all_less": "ctrl+alt+shift+up",
        "toggle_all": "ctrl+alt+d",
        "reset_all": "ctrl+alt+0",
        "sleep_mode": "ctrl+alt+s",
    },
    "levels": {},
}

ACTIONS = ["cursor_more", "cursor_less", "all_more", "all_less",
           "toggle_all", "reset_all", "sleep_mode"]


def load_config():
    cfg = json.loads(json.dumps(DEFAULT_CONFIG))
    try:
        with open(CONFIG_PATH, "r", encoding="utf-8") as f:
            saved = json.load(f)
        if isinstance(saved, dict):
            for k, v in saved.items():
                if k == "hotkeys" and isinstance(v, dict):
                    cfg["hotkeys"].update(v)
                elif k in cfg:
                    cfg[k] = v
    except (OSError, ValueError):
        pass
    try:
        cfg["step"] = max(1, min(50, int(cfg.get("step") or 10)))
        cfg["max_level"] = max(cfg["step"], min(95, int(cfg.get("max_level") or 90)))
    except (TypeError, ValueError):
        cfg["step"], cfg["max_level"] = 10, 90
    if not isinstance(cfg.get("levels"), dict):
        cfg["levels"] = {}
    return cfg


def save_config(cfg):
    try:
        os.makedirs(CONFIG_DIR, exist_ok=True)
        with open(CONFIG_PATH, "w", encoding="utf-8") as f:
            json.dump(cfg, f, indent=2, ensure_ascii=False)
    except OSError:
        pass


# ------------------------------------------------------------ inicio automatico
RUN_KEY = "Software\\Microsoft\\Windows\\CurrentVersion\\Run"


def startup_command():
    if getattr(sys, "frozen", False):
        return '"%s"' % sys.executable
    exe = sys.executable
    pyw = os.path.join(os.path.dirname(exe), "pythonw.exe")
    if os.path.exists(pyw):
        exe = pyw
    return '"%s" "%s"' % (exe, os.path.abspath(__file__))


def startup_enabled():
    try:
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, RUN_KEY) as k:
            return bool(winreg.QueryValueEx(k, APP_ID)[0])
    except OSError:
        return False


def set_startup(enable):
    try:
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, RUN_KEY, 0,
                            winreg.KEY_SET_VALUE) as k:
            if enable:
                winreg.SetValueEx(k, APP_ID, 0, winreg.REG_SZ, startup_command())
            else:
                try:
                    winreg.DeleteValue(k, APP_ID)
                except OSError:
                    pass
    except OSError:
        pass


# ------------------------------------------------------------------------- app
ID_RESET, ID_STARTUP, ID_ABOUT, ID_EXIT, ID_REFRESH, ID_KEEPTOP, ID_SLEEP = (
    900, 901, 902, 903, 904, 905, 906)
ID_ALL_BASE = 1000
ID_MON_BASE = 2000
ID_MON_STRIDE = 100

OVERLAY_CLASS = "DimScreenMultiOverlay"
MSG_CLASS = "DimScreenMultiMsgWnd"


class App(object):
    def __init__(self):
        self.cfg = load_config()
        self.monitors = []
        self.hicon = None
        self.hwnd = None
        self.hinst = kernel32.GetModuleHandleW(None)
        self.hotkey_errors = []
        self.last_levels = {}
        self.sleep = False  # modo dormir: 100% preto (nunca salvo)
        self._overlay_proc = WNDPROC(self._overlay_wndproc)
        self._msg_proc = WNDPROC(self._msg_wndproc)
        self._register_classes()

    # ------------------------------------------------------------- infra win32
    def _register_classes(self):
        wc = WNDCLASSEXW()
        wc.cbSize = sizeof(WNDCLASSEXW)
        wc.lpfnWndProc = self._overlay_proc
        wc.hInstance = self.hinst
        wc.hbrBackground = gdi32.CreateSolidBrush(0x000000)
        wc.lpszClassName = OVERLAY_CLASS
        user32.RegisterClassExW(byref(wc))

        wc2 = WNDCLASSEXW()
        wc2.cbSize = sizeof(WNDCLASSEXW)
        wc2.lpfnWndProc = self._msg_proc
        wc2.hInstance = self.hinst
        wc2.lpszClassName = MSG_CLASS
        user32.RegisterClassExW(byref(wc2))

    def _overlay_wndproc(self, hwnd, msg, wparam, lparam):
        if msg == WM_NCHITTEST:
            return HTCLIENT if self.sleep else HTTRANSPARENT
        if self.sleep:
            if msg == WM_SETCURSOR:
                user32.SetCursor(None)  # esconde o mouse na tela preta
                return 1
            if msg in (WM_LBUTTONDOWN, WM_RBUTTONDOWN, WM_MBUTTONDOWN):
                # clique em qualquer lugar acorda (e nao passa pra janela de baixo)
                user32.PostMessageW(self.hwnd, WM_WAKE, 0, 0)
                return 0
        if msg == WM_MOUSEACTIVATE:
            return MA_NOACTIVATE
        return user32.DefWindowProcW(hwnd, msg, wparam, lparam)

    def _msg_wndproc(self, hwnd, msg, wparam, lparam):
        if msg == WM_TRAY:
            ev = lparam & 0xFFFF
            if ev == WM_RBUTTONUP:
                self.show_menu()
            elif ev == WM_LBUTTONUP:
                if self.sleep:
                    self.set_sleep(False)
                else:
                    self.toggle_all()
            return 0
        if msg == WM_WAKE:
            self.set_sleep(False)
            return 0
        if msg == WM_COMMAND:
            self.on_command(wparam & 0xFFFF)
            return 0
        if msg == WM_HOTKEY:
            self.on_hotkey(int(wparam))
            return 0
        if msg == WM_TIMER and wparam == TIMER_TOPMOST:
            self.reassert_topmost()
            return 0
        if msg == WM_DISPLAYCHANGE:
            self.rebuild_monitors()
            return 0
        if msg == WM_SETTINGCHANGE:
            self.update_tray()
            return 0
        if msg == WM_DESTROY:
            user32.PostQuitMessage(0)
            return 0
        return user32.DefWindowProcW(hwnd, msg, wparam, lparam)

    # --------------------------------------------------------------- overlays
    def create_overlay(self, mon):
        left, top, right, bottom = mon.rect
        mon.hwnd = user32.CreateWindowExW(
            WS_EX_LAYERED | WS_EX_TRANSPARENT | WS_EX_TOPMOST |
            WS_EX_TOOLWINDOW | WS_EX_NOACTIVATE,
            OVERLAY_CLASS, None, WS_POPUP,
            left, top, right - left, bottom - top,
            None, None, self.hinst, None)
        self.apply_level(mon)

    def apply_level(self, mon):
        if not mon.hwnd:
            return
        level = max(0, min(self.cfg["max_level"], int(mon.level)))
        mon.level = level
        # no modo dormir a janela recebe clique (pra acordar); fora dele, click-through
        ex = user32.GetWindowLongPtrW(mon.hwnd, GWL_EXSTYLE)
        want = (ex & ~WS_EX_TRANSPARENT) if self.sleep else (ex | WS_EX_TRANSPARENT)
        if want != ex:
            user32.SetWindowLongPtrW(mon.hwnd, GWL_EXSTYLE, want)
        if level <= 0 and not self.sleep:
            user32.ShowWindow(mon.hwnd, SW_HIDE)
            return
        alpha = 255 if self.sleep else int(round(255 * level / 100.0))
        user32.SetLayeredWindowAttributes(mon.hwnd, 0, alpha, LWA_ALPHA)
        user32.ShowWindow(mon.hwnd, SW_SHOWNA)
        user32.SetWindowPos(mon.hwnd, wintypes.HWND(HWND_TOPMOST), 0, 0, 0, 0,
                            SWP_NOMOVE | SWP_NOSIZE | SWP_NOACTIVATE |
                            SWP_NOOWNERZORDER)

    def reassert_topmost(self):
        if not self.cfg.get("keep_on_top", True) and not self.sleep:
            return
        for mon in self.monitors:
            if mon.hwnd and (mon.level > 0 or self.sleep):
                user32.SetWindowPos(mon.hwnd, wintypes.HWND(HWND_TOPMOST),
                                    0, 0, 0, 0, SWP_NOMOVE | SWP_NOSIZE |
                                    SWP_NOACTIVATE | SWP_NOOWNERZORDER)

    def rebuild_monitors(self):
        for mon in self.monitors:
            if mon.hwnd:
                user32.DestroyWindow(mon.hwnd)
        self.monitors = enum_monitors()
        for mon in self.monitors:
            saved = self.cfg["levels"].get(mon.key, 0)
            try:
                saved = int(saved)
            except (TypeError, ValueError):
                saved = 0
            mon.level = max(0, min(self.cfg["max_level"], saved))
            self.create_overlay(mon)
        self.update_tray()

    # ------------------------------------------------------------- manipulacao
    def set_level(self, mon, level, persist=True):
        level = max(0, min(self.cfg["max_level"], int(level)))
        if level > 0:
            self.last_levels[mon.key] = level
        mon.level = level
        self.apply_level(mon)
        if persist:
            self.cfg["levels"][mon.key] = level
            save_config(self.cfg)
        self.update_tray()

    def _snap(self, value, delta):
        step = self.cfg["step"]
        return int(round(value / float(step)) * step) + delta * step

    def bump(self, mon, delta):
        self.set_level(mon, self._snap(mon.level, delta))

    def set_all(self, level):
        for mon in self.monitors:
            self.set_level(mon, level, persist=False)
        for mon in self.monitors:
            self.cfg["levels"][mon.key] = mon.level
        save_config(self.cfg)

    def bump_all(self, delta):
        base = max([m.level for m in self.monitors] or [0])
        self.set_all(self._snap(base, delta))

    def toggle_all(self):
        if any(m.level > 0 for m in self.monitors):
            for mon in self.monitors:
                if mon.level > 0:
                    self.last_levels[mon.key] = mon.level
            self.set_all(0)
            return
        for mon in self.monitors:
            self.set_level(mon, self.last_levels.get(mon.key, 40), persist=False)
        for mon in self.monitors:
            self.cfg["levels"][mon.key] = mon.level
        save_config(self.cfg)

    def set_sleep(self, on):
        """Modo dormir: todos os monitores 100% pretos, mouse escondido e o PC
        impedido de suspender. Sai com clique na tela, Ctrl+Alt+S ou bandeja."""
        on = bool(on)
        if on == self.sleep:
            return
        self.sleep = on
        kernel32.SetThreadExecutionState(
            ES_CONTINUOUS | (ES_SYSTEM_REQUIRED if on else 0))
        for mon in self.monitors:
            self.apply_level(mon)
        self.update_tray()

    def monitor_under_cursor(self):
        pt = wintypes.POINT()
        user32.GetCursorPos(byref(pt))
        hmon = user32.MonitorFromPoint(pt, MONITOR_DEFAULTTONEAREST)
        value = ctypes.cast(hmon, ctypes.c_void_p).value
        for mon in self.monitors:
            if mon.handle_value == value:
                return mon
        for mon in self.monitors:  # fallback: retangulo que contem o cursor
            left, top, right, bottom = mon.rect
            if left <= pt.x < right and top <= pt.y < bottom:
                return mon
        return self.monitors[0] if self.monitors else None

    # ----------------------------------------------------------------- hotkeys
    def register_hotkeys(self):
        self.hotkey_errors = []
        for i, action in enumerate(ACTIONS):
            text = self.cfg["hotkeys"].get(action)
            if not text:
                continue
            parsed = parse_hotkey(text)
            if not parsed:
                self.hotkey_errors.append("%s: '%s' invalido" % (action, text))
                continue
            mods, vk = parsed
            if not user32.RegisterHotKey(self.hwnd, i + 1, mods, vk):
                self.hotkey_errors.append("%s: '%s' ja esta em uso" % (action, text))

    def unregister_hotkeys(self):
        for i in range(len(ACTIONS)):
            user32.UnregisterHotKey(self.hwnd, i + 1)

    def on_hotkey(self, hid):
        if not 1 <= hid <= len(ACTIONS):
            return
        action = ACTIONS[hid - 1]
        if self.sleep:
            self.set_sleep(False)  # qualquer atalho so acorda
            return
        if action == "sleep_mode":
            self.set_sleep(True)
        elif action in ("cursor_more", "cursor_less"):
            mon = self.monitor_under_cursor()
            if mon:
                self.bump(mon, 1 if action == "cursor_more" else -1)
        elif action == "all_more":
            self.bump_all(1)
        elif action == "all_less":
            self.bump_all(-1)
        elif action == "toggle_all":
            self.toggle_all()
        elif action == "reset_all":
            self.set_all(0)

    # ----------------------------------------------------------------- bandeja
    def tray_data(self, flags):
        nid = NOTIFYICONDATAW()
        nid.cbSize = sizeof(NOTIFYICONDATAW)
        nid.hWnd = self.hwnd
        nid.uID = 1
        nid.uFlags = flags
        nid.uCallbackMessage = WM_TRAY
        return nid

    def tooltip(self):
        if self.sleep:
            return "%s\nMODO DORMIR (clique na tela pra sair)" % APP_NAME
        parts = ["M%d %d%%" % (m.index + 1, m.level) for m in self.monitors]
        return ("%s\n%s" % (APP_NAME, "  ".join(parts)))[:127]

    def add_tray(self):
        self.hicon = make_tray_icon(0)
        nid = self.tray_data(NIF_MESSAGE | NIF_ICON | NIF_TIP)
        nid.hIcon = self.hicon
        nid.szTip = self.tooltip()
        shell32.Shell_NotifyIconW(NIM_ADD, byref(nid))

    def update_tray(self):
        if not self.hwnd:
            return
        level = 100 if self.sleep else max([m.level for m in self.monitors] or [0])
        old = self.hicon
        self.hicon = make_tray_icon(level)
        nid = self.tray_data(NIF_ICON | NIF_TIP)
        nid.hIcon = self.hicon
        nid.szTip = self.tooltip()
        shell32.Shell_NotifyIconW(NIM_MODIFY, byref(nid))
        if old:
            user32.DestroyIcon(old)

    def remove_tray(self):
        shell32.Shell_NotifyIconW(NIM_DELETE, byref(self.tray_data(0)))
        if self.hicon:
            user32.DestroyIcon(self.hicon)
            self.hicon = None

    # -------------------------------------------------------------------- menu
    def levels_list(self):
        return list(range(0, self.cfg["max_level"] + 1, self.cfg["step"]))

    def _level_submenu(self, current, base_id):
        sub = user32.CreatePopupMenu()
        levels = self.levels_list()
        for j, lv in enumerate(levels):
            user32.AppendMenuW(sub, MF_STRING, base_id + j,
                               "%d%%" % lv if lv else "0%  (desligado)")
        nearest = min(range(len(levels)), key=lambda j: abs(levels[j] - current))
        user32.CheckMenuRadioItem(sub, base_id, base_id + len(levels) - 1,
                                  base_id + nearest, MF_BYCOMMAND)
        return sub

    def show_menu(self):
        menu = user32.CreatePopupMenu()
        for mon in self.monitors:
            base = ID_MON_BASE + mon.index * ID_MON_STRIDE
            user32.AppendMenuW(menu, MF_POPUP, self._level_submenu(mon.level, base),
                               "%s   [%d%%]" % (mon.label(), mon.level))
        if not self.monitors:
            user32.AppendMenuW(menu, MF_STRING, 0, "(nenhum monitor detectado)")
        user32.AppendMenuW(menu, MF_SEPARATOR, 0, None)

        base_all = max([m.level for m in self.monitors] or [0])
        user32.AppendMenuW(menu, MF_POPUP, self._level_submenu(base_all, ID_ALL_BASE),
                           "Todos os monitores")
        user32.AppendMenuW(menu, MF_STRING, ID_RESET, "Zerar tudo")
        user32.AppendMenuW(
            menu, MF_STRING | (MF_CHECKED if self.sleep else 0), ID_SLEEP,
            "Modo dormir (100%% preto)\t%s" % self.cfg["hotkeys"].get("sleep_mode", ""))
        user32.AppendMenuW(menu, MF_SEPARATOR, 0, None)
        user32.AppendMenuW(
            menu, MF_STRING | (MF_CHECKED if self.cfg.get("keep_on_top", True) else 0),
            ID_KEEPTOP, "Manter sempre no topo")
        user32.AppendMenuW(
            menu, MF_STRING | (MF_CHECKED if startup_enabled() else 0),
            ID_STARTUP, "Iniciar com o Windows")
        user32.AppendMenuW(menu, MF_STRING, ID_REFRESH, "Redetectar monitores")
        user32.AppendMenuW(menu, MF_SEPARATOR, 0, None)
        user32.AppendMenuW(menu, MF_STRING, ID_ABOUT, "Atalhos / sobre")
        user32.AppendMenuW(menu, MF_STRING, ID_EXIT, "Sair")

        pt = wintypes.POINT()
        user32.GetCursorPos(byref(pt))
        user32.SetForegroundWindow(self.hwnd)
        cmd = user32.TrackPopupMenu(
            menu, TPM_RIGHTBUTTON | TPM_RETURNCMD | TPM_NONOTIFY,
            pt.x, pt.y, 0, self.hwnd, None)
        user32.PostMessageW(self.hwnd, WM_NULL, 0, 0)
        user32.DestroyMenu(menu)
        if cmd:
            self.on_command(int(cmd))

    def on_command(self, cmd):
        levels = self.levels_list()
        if cmd == ID_SLEEP:
            self.set_sleep(not self.sleep)
            return
        if self.sleep and cmd != ID_EXIT:
            self.set_sleep(False)
        if cmd == ID_EXIT:
            user32.DestroyWindow(self.hwnd)
        elif cmd == ID_RESET:
            self.set_all(0)
        elif cmd == ID_REFRESH:
            self.rebuild_monitors()
        elif cmd == ID_KEEPTOP:
            self.cfg["keep_on_top"] = not self.cfg.get("keep_on_top", True)
            save_config(self.cfg)
            self.reassert_topmost()
        elif cmd == ID_STARTUP:
            set_startup(not startup_enabled())
        elif cmd == ID_ABOUT:
            self.show_about()
        elif ID_ALL_BASE <= cmd < ID_ALL_BASE + len(levels):
            self.set_all(levels[cmd - ID_ALL_BASE])
        elif cmd >= ID_MON_BASE:
            idx, j = divmod(cmd - ID_MON_BASE, ID_MON_STRIDE)
            if idx < len(self.monitors) and j < len(levels):
                self.set_level(self.monitors[idx], levels[j])

    def show_about(self):
        hk = self.cfg["hotkeys"]
        lines = [
            "%s - escurecedor multi-monitor" % APP_NAME, "",
            "Atalhos globais:",
            "  %-22s escurecer o monitor sob o mouse" % hk.get("cursor_more", "-"),
            "  %-22s clarear o monitor sob o mouse" % hk.get("cursor_less", "-"),
            "  %-22s escurecer TODOS" % hk.get("all_more", "-"),
            "  %-22s clarear TODOS" % hk.get("all_less", "-"),
            "  %-22s ligar/desligar tudo" % hk.get("toggle_all", "-"),
            "  %-22s zerar tudo" % hk.get("reset_all", "-"),
            "  %-22s modo dormir (100%% preto)" % hk.get("sleep_mode", "-"), "",
            "Modo dormir: clique em qualquer lugar da tela, use o atalho",
            "ou clique no icone da bandeja para voltar ao normal.", "",
            "Clique esquerdo no icone da bandeja = ligar/desligar tudo.", "",
            "Monitores detectados:",
        ]
        for mon in self.monitors:
            lines.append("  %s  ->  %d%%" % (mon.label(), mon.level))
        lines += ["", "Config: %s" % CONFIG_PATH]
        if self.hotkey_errors:
            lines += ["", "Atalhos que falharam:"] + \
                     ["  " + e for e in self.hotkey_errors]
        user32.MessageBoxW(None, "\n".join(lines), APP_NAME, 0x40)

    # ---------------------------------------------------------------- execucao
    def run(self):
        self.hwnd = user32.CreateWindowExW(
            0, MSG_CLASS, APP_NAME, 0, 0, 0, 0, 0, None, None, self.hinst, None)
        if not self.hwnd:
            raise ctypes.WinError(ctypes.get_last_error())
        self.rebuild_monitors()
        self.add_tray()
        self.register_hotkeys()
        user32.SetTimer(self.hwnd, TIMER_TOPMOST, 2500, None)

        msg = wintypes.MSG()
        while True:
            ret = user32.GetMessageW(byref(msg), None, 0, 0)
            if ret in (0, -1):
                break
            user32.TranslateMessage(byref(msg))
            user32.DispatchMessageW(byref(msg))

        user32.KillTimer(self.hwnd, TIMER_TOPMOST)
        kernel32.SetThreadExecutionState(ES_CONTINUOUS)
        self.unregister_hotkeys()
        self.remove_tray()
        for mon in self.monitors:
            if mon.hwnd:
                user32.DestroyWindow(mon.hwnd)


def single_instance():
    kernel32.CreateMutexW.argtypes = [ctypes.c_void_p, wintypes.BOOL,
                                      wintypes.LPCWSTR]
    kernel32.CreateMutexW.restype = wintypes.HANDLE
    kernel32.CreateMutexW(None, True, "Global\\%s_mutex" % APP_ID)
    return ctypes.get_last_error() != 183  # ERROR_ALREADY_EXISTS


def main():
    set_dpi_aware()
    if not single_instance():
        user32.MessageBoxW(None, "O %s ja esta rodando (veja a bandeja)." % APP_NAME,
                           APP_NAME, 0x40)
        return 0
    App().run()
    return 0


if __name__ == "__main__":
    sys.exit(main())
