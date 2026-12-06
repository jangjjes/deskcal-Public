# -*- coding: utf-8 -*-
"""장재원수학 바탕화면 달력

평소(잠자기): 달력 모습을 찍어서 '진짜 바탕화면 그림'에 합쳐 넣어요.
  → 아이콘은 달력 위에 자연스럽게 보이고, 클릭·끌기에 전혀 반응하지 않아요. (모든 윈도우 버전)
날짜 더블클릭: 그 자리에 달력 창이 나와 편집창이 열려요. 다른 곳을 누르면 저장하고 다시 그림으로.
⚙ 한 번 클릭 → 비밀번호 → 끌어서 옮기기·크기 조절·설정.
핸드폰에서 고치면 바탕화면 그림도 다시 만들어져요 (잠깐 창이 보였다 사라짐).
'달력 끄기'를 누르면 원래 바탕화면으로 돌아가요.
Ctrl+Alt+K: 비상용으로 달력 창 불러오기.
화면은 GitHub의 index.html (https://jangjjes.github.io/mycal/) 을 띄워요.
"""
import os, sys, json, time, threading, ctypes
from ctypes import wintypes
from pathlib import Path

TITLE = 'JJES 바탕화면 달력'
URL = 'https://jangjjes.github.io/mycal/'
APPDIR = Path(os.environ.get('APPDATA', str(Path.home()))) / 'JJES_DeskCal'
APPDIR.mkdir(parents=True, exist_ok=True)
CFG_FILE = APPDIR / 'config.json'
LOG_FILE = APPDIR / 'log.txt'

user32 = ctypes.windll.user32
try:
    ctypes.windll.shcore.SetProcessDpiAwareness(2)
except Exception:
    try:
        ctypes.windll.user32.SetProcessDPIAware()
    except Exception:
        pass
kernel32 = ctypes.windll.kernel32
LRESULT = ctypes.c_ssize_t
WNDENUMPROC = ctypes.WINFUNCTYPE(wintypes.BOOL, wintypes.HWND, wintypes.LPARAM)
HOOKPROC = ctypes.WINFUNCTYPE(LRESULT, ctypes.c_int, wintypes.WPARAM, wintypes.LPARAM)


class MSLLHOOKSTRUCT(ctypes.Structure):
    _fields_ = [('pt', wintypes.POINT), ('mouseData', wintypes.DWORD), ('flags', wintypes.DWORD),
                ('time', wintypes.DWORD), ('dwExtraInfo', ctypes.c_size_t)]


class LVHITTESTINFO(ctypes.Structure):
    _fields_ = [('pt', wintypes.POINT), ('flags', wintypes.UINT), ('iItem', ctypes.c_int),
                ('iSubItem', ctypes.c_int), ('iGroup', ctypes.c_int)]


def _sig(fn, res, *args):
    fn.restype = res
    fn.argtypes = list(args)


H = wintypes.HWND
_sig(user32.FindWindowW, H, wintypes.LPCWSTR, wintypes.LPCWSTR)
_sig(user32.FindWindowExW, H, H, H, wintypes.LPCWSTR, wintypes.LPCWSTR)
_sig(user32.GetForegroundWindow, H)
_sig(user32.SetForegroundWindow, wintypes.BOOL, H)
_sig(user32.GetWindowLongW, ctypes.c_long, H, ctypes.c_int)
_sig(user32.SetWindowLongW, ctypes.c_long, H, ctypes.c_int, ctypes.c_long)
_sig(user32.SetWindowPos, wintypes.BOOL, H, H, ctypes.c_int, ctypes.c_int, ctypes.c_int, ctypes.c_int, ctypes.c_uint)
_sig(user32.SetLayeredWindowAttributes, wintypes.BOOL, H, wintypes.DWORD, ctypes.c_ubyte, wintypes.DWORD)
_sig(user32.ShowWindow, wintypes.BOOL, H, ctypes.c_int)
_sig(user32.IsIconic, wintypes.BOOL, H)
_sig(user32.IsWindow, wintypes.BOOL, H)
_sig(user32.GetWindowRect, wintypes.BOOL, H, ctypes.POINTER(wintypes.RECT))
_sig(user32.GetCursorPos, wintypes.BOOL, ctypes.POINTER(wintypes.POINT))
_sig(user32.GetAsyncKeyState, ctypes.c_short, ctypes.c_int)
_sig(user32.SetParent, H, H, H)
_sig(user32.GetParent, H, H)
_sig(user32.SendMessageTimeoutW, LRESULT, H, wintypes.UINT, wintypes.WPARAM, wintypes.LPARAM, wintypes.UINT, wintypes.UINT, ctypes.POINTER(ctypes.c_size_t))
_sig(user32.SendMessageW, LRESULT, H, wintypes.UINT, wintypes.WPARAM, wintypes.LPARAM)
_sig(user32.EnumWindows, wintypes.BOOL, WNDENUMPROC, wintypes.LPARAM)
_sig(user32.MapWindowPoints, ctypes.c_int, H, H, ctypes.POINTER(wintypes.POINT), wintypes.UINT)
_sig(user32.WindowFromPoint, H, wintypes.POINT)
_sig(user32.GetAncestor, H, H, wintypes.UINT)
_sig(user32.GetClassNameW, ctypes.c_int, H, wintypes.LPWSTR, ctypes.c_int)
_sig(user32.SetWindowsHookExW, ctypes.c_void_p, ctypes.c_int, HOOKPROC, wintypes.HINSTANCE, wintypes.DWORD)
_sig(user32.CallNextHookEx, LRESULT, ctypes.c_void_p, ctypes.c_int, wintypes.WPARAM, wintypes.LPARAM)
_sig(user32.GetMessageW, wintypes.BOOL, ctypes.POINTER(wintypes.MSG), H, wintypes.UINT, wintypes.UINT)
_sig(user32.RegisterHotKey, wintypes.BOOL, H, ctypes.c_int, wintypes.UINT, wintypes.UINT)
_sig(user32.GetDoubleClickTime, wintypes.UINT)
_sig(user32.GetWindowThreadProcessId, wintypes.DWORD, H, ctypes.POINTER(wintypes.DWORD))
_sig(user32.ScreenToClient, wintypes.BOOL, H, ctypes.POINTER(wintypes.POINT))
_sig(user32.keybd_event, None, ctypes.c_ubyte, ctypes.c_ubyte, wintypes.DWORD, ctypes.c_size_t)
_sig(user32.FlashWindow, wintypes.BOOL, H, wintypes.BOOL)
_sig(user32.SystemParametersInfoW, wintypes.BOOL, wintypes.UINT, wintypes.UINT, ctypes.c_void_p, wintypes.UINT)
_sig(user32.GetSystemMetrics, ctypes.c_int, ctypes.c_int)
_sig(user32.IsWindowVisible, wintypes.BOOL, H)
_sig(user32.SetCursorPos, wintypes.BOOL, ctypes.c_int, ctypes.c_int)
_sig(user32.mouse_event, None, wintypes.DWORD, wintypes.DWORD, wintypes.DWORD, wintypes.DWORD, ctypes.c_size_t)
_sig(user32.MessageBoxW, ctypes.c_int, H, wintypes.LPCWSTR, wintypes.LPCWSTR, wintypes.UINT)
try:
    _sig(user32.GetDpiForWindow, wintypes.UINT, H)
except AttributeError:
    pass
_sig(kernel32.GetModuleHandleW, wintypes.HMODULE, wintypes.LPCWSTR)
_sig(kernel32.GetTickCount, wintypes.DWORD)
_sig(kernel32.OpenProcess, wintypes.HANDLE, wintypes.DWORD, wintypes.BOOL, wintypes.DWORD)
_sig(kernel32.VirtualAllocEx, ctypes.c_void_p, wintypes.HANDLE, ctypes.c_void_p, ctypes.c_size_t, wintypes.DWORD, wintypes.DWORD)
_sig(kernel32.VirtualFreeEx, wintypes.BOOL, wintypes.HANDLE, ctypes.c_void_p, ctypes.c_size_t, wintypes.DWORD)
_sig(kernel32.WriteProcessMemory, wintypes.BOOL, wintypes.HANDLE, ctypes.c_void_p, ctypes.c_void_p, ctypes.c_size_t, ctypes.c_void_p)
_sig(kernel32.CloseHandle, wintypes.BOOL, wintypes.HANDLE)

GWL_EXSTYLE, GWL_STYLE = -20, -16
WS_CHILD, WS_POPUP = 0x40000000, 0x80000000
BUILD = sys.getwindowsversion().build
WS_EX_TOOLWINDOW, WS_EX_APPWINDOW, WS_EX_LAYERED = 0x80, 0x40000, 0x80000
HWND_TOP, HWND_BOTTOM, HWND_TOPMOST, HWND_NOTOPMOST = [H(v) for v in (0, 1, -1, -2)]
SWP_NOSIZE, SWP_NOMOVE, SWP_NOZORDER, SWP_NOACTIVATE, SWP_SHOWWINDOW, SWP_NOOWNERZORDER = 0x1, 0x2, 0x4, 0x10, 0x40, 0x200
Z_ONLY = SWP_NOSIZE | SWP_NOMOVE | SWP_NOACTIVATE | SWP_NOOWNERZORDER
MIN_W, MIN_H = 420, 320


def log(*a):
    try:
        with open(LOG_FILE, 'a', encoding='utf-8') as f:
            f.write(time.strftime('%m-%d %H:%M:%S ') + ' '.join(str(x) for x in a) + '\n')
    except Exception:
        pass


def msgbox(text):
    try:
        user32.MessageBoxW(None, text, '바탕화면 달력', 0x40)
    except Exception:
        pass


log('start', sys.executable, sys.version.split()[0], 'windows build', sys.getwindowsversion().build)
# 두 번 켜지지 않게
RESTART_N = next((int(a.split('=')[1]) for a in sys.argv if a.startswith('--restart=')), 0)
_mutex = kernel32.CreateMutexW(None, False, 'JJES_DeskCal_once')
_dup = kernel32.GetLastError() == 183
if _dup and RESTART_N:                       # 스스로 다시 켜는 중: 먼저 켜져 있던 것이 꺼질 때까지 잠깐 기다림
    for _ in range(40):
        kernel32.CloseHandle(_mutex)
        time.sleep(0.25)
        _mutex = kernel32.CreateMutexW(None, False, 'JJES_DeskCal_once')
        _dup = kernel32.GetLastError() == 183
        if not _dup:
            break
if _dup:
    log('already running')
    msgbox('바탕화면 달력이 이미 켜져 있어요.\n\n안 보이면 Ctrl+Alt+K 를 눌러 보세요.\n그래도 안 보이면 작업 관리자에서 DeskCalendar(또는 pythonw)를 끝내고 다시 켜 주세요.')
    sys.exit(0)

try:
    import webview  # pip install pywebview
except Exception as e:
    log('import webview failed', repr(e))
    msgbox('필요한 부품(pywebview)이 없어요.\n같은 폴더의 install.bat 을 먼저 실행해 주세요.\n\n' + repr(e))
    sys.exit(1)


def load_cfg():
    c = {'rect': None, 'w': 1000, 'h': 680, 'op': 100, 'auto': True, 'pin': 'image', 'v': 7}
    try:
        old = json.loads(CFG_FILE.read_text(encoding='utf-8'))
        if old.get('v', 0) < 7:      # 새 방식: 달력을 바탕화면 그림으로 넣기 (모든 윈도우에서 동작)
            old['pin'] = 'image'
            old['v'] = 7
        c.update(old)
    except Exception:
        pass
    return c


CFG = load_cfg()


def save_cfg():
    try:
        CFG_FILE.write_text(json.dumps(CFG, ensure_ascii=False), encoding='utf-8')
    except Exception:
        pass


def set_autostart(on):
    import winreg
    key = winreg.OpenKey(winreg.HKEY_CURRENT_USER, r'Software\Microsoft\Windows\CurrentVersion\Run', 0, winreg.KEY_SET_VALUE)
    try:
        if on:
            if getattr(sys, 'frozen', False):  # exe 버전 (파이썬 없이)
                cmd = f'"{Path(sys.executable).resolve()}"'
            else:
                exe = Path(sys.executable)
                w = exe.with_name('pythonw.exe')
                if w.exists():
                    exe = w
                cmd = f'"{exe}" "{Path(__file__).resolve()}"'
            winreg.SetValueEx(key, 'JJES_DeskCal', 0, winreg.REG_SZ, cmd)
        else:
            try:
                winreg.DeleteValue(key, 'JJES_DeskCal')
            except FileNotFoundError:
                pass
    finally:
        winreg.CloseKey(key)


win = None
HWND = None
win2 = None       # 작은 편집창
HWND2 = None
TITLE2 = 'JJES 달력 편집'
STATE = {'pinned': False, 'edit': False, 'alarm': False, 'layer': None, 'how': None, 'style': None, 'asleep': False}
LOCK = threading.RLock()


def cls_name(h):
    b = ctypes.create_unicode_buffer(64)
    user32.GetClassNameW(h, b, 64)
    return b.value


def get_rect():
    r = wintypes.RECT()
    user32.GetWindowRect(HWND, ctypes.byref(r))
    return [r.left, r.top, r.right, r.bottom]


def set_alpha():
    ex = user32.GetWindowLongW(HWND, GWL_EXSTYLE) | WS_EX_LAYERED
    user32.SetWindowLongW(HWND, GWL_EXSTYLE, ex)
    user32.SetLayeredWindowAttributes(HWND, 0, int(CFG['op'] * 255 / 100), 2)


# ---------- 바탕화면 아이콘 뒤 층(WorkerW) 찾기 ----------
def find_wallpaper_layer():
    progman = user32.FindWindowW('Progman', None)
    if not progman:
        return None
    res = ctypes.c_size_t()
    user32.SendMessageTimeoutW(progman, 0x052C, 0xD, 0x1, 0, 1000, ctypes.byref(res))
    user32.SendMessageTimeoutW(progman, 0x052C, 0, 0, 0, 1000, ctypes.byref(res))
    time.sleep(0.15)
    found = [None]

    def cb(h, l):
        if user32.FindWindowExW(h, None, 'SHELLDLL_DefView', None):
            nxt = user32.FindWindowExW(None, h, 'WorkerW', None)
            if nxt:
                found[0] = nxt
        return True
    user32.EnumWindows(WNDENUMPROC(cb), 0)
    return found[0]


def desktop_listview():
    progman = user32.FindWindowW('Progman', None)
    dv = user32.FindWindowExW(progman, None, 'SHELLDLL_DefView', None)
    if not dv:
        found = [None]

        def cb(h, l):
            d = user32.FindWindowExW(h, None, 'SHELLDLL_DefView', None)
            if d:
                found[0] = d
                return False
            return True
        user32.EnumWindows(WNDENUMPROC(cb), 0)
        dv = found[0]
    return user32.FindWindowExW(dv, None, 'SysListView32', None) if dv else None


def over_icon(x, y):
    """그 자리에 바탕화면 아이콘이 있는지 (있으면 달력은 반응 안 함)"""
    try:
        lv = desktop_listview()
        if not lv:
            return False
        pid = wintypes.DWORD()
        user32.GetWindowThreadProcessId(lv, ctypes.byref(pid))
        hp = kernel32.OpenProcess(0x8 | 0x10 | 0x20, False, pid.value)
        if not hp:
            return False
        try:
            mem = kernel32.VirtualAllocEx(hp, None, 64, 0x1000, 0x04)
            pt = wintypes.POINT(x, y)
            user32.ScreenToClient(lv, ctypes.byref(pt))
            info = LVHITTESTINFO(pt, 0, -1, 0, 0)
            kernel32.WriteProcessMemory(hp, mem, ctypes.byref(info), ctypes.sizeof(info), None)
            idx = user32.SendMessageW(lv, 0x1012, 0, mem)  # LVM_HITTEST
            kernel32.VirtualFreeEx(hp, mem, 0, 0x8000)
            return idx >= 0
        finally:
            kernel32.CloseHandle(hp)
    except Exception as e:
        log('over_icon', e)
        return False


def is_desktop_at(x, y):
    h = user32.WindowFromPoint(wintypes.POINT(x, y))
    if not h:
        return False
    root = user32.GetAncestor(h, 2)  # GA_ROOT
    return cls_name(root) in ('Progman', 'WorkerW') or cls_name(h) in ('SysListView32', 'SHELLDLL_DefView')


# ---------- 잠자기 = 달력을 '진짜 바탕화면 그림'으로 / 깨우기 = 창으로 ----------
# 윈도우 버전과 상관없이 되도록: 달력 화면을 찍어서 바탕화면 그림에 합쳐 넣어요.
# 그래서 아이콘은 자연스럽게 달력 위에 보이고, 클릭·끌기에도 전혀 반응하지 않아요.
import zlib, struct, winreg

WS_EX_TRANSPARENT = 0x20
gdi32 = ctypes.windll.gdi32


class BITMAPINFOHEADER(ctypes.Structure):
    _fields_ = [('biSize', wintypes.DWORD), ('biWidth', ctypes.c_long), ('biHeight', ctypes.c_long),
                ('biPlanes', wintypes.WORD), ('biBitCount', wintypes.WORD), ('biCompression', wintypes.DWORD),
                ('biSizeImage', wintypes.DWORD), ('biXPelsPerMeter', ctypes.c_long), ('biYPelsPerMeter', ctypes.c_long),
                ('biClrUsed', wintypes.DWORD), ('biClrImportant', wintypes.DWORD)]


_sig(user32.GetDC, wintypes.HDC, H)
_sig(user32.ReleaseDC, ctypes.c_int, H, wintypes.HDC)
_sig(user32.PaintDesktop, wintypes.BOOL, wintypes.HDC)
_sig(gdi32.CreateCompatibleDC, wintypes.HDC, wintypes.HDC)
_sig(gdi32.CreateCompatibleBitmap, wintypes.HBITMAP, wintypes.HDC, ctypes.c_int, ctypes.c_int)
_sig(gdi32.SelectObject, wintypes.HGDIOBJ, wintypes.HDC, wintypes.HGDIOBJ)
_sig(gdi32.BitBlt, wintypes.BOOL, wintypes.HDC, ctypes.c_int, ctypes.c_int, ctypes.c_int, ctypes.c_int, wintypes.HDC, ctypes.c_int, ctypes.c_int, wintypes.DWORD)
_sig(gdi32.GetDIBits, ctypes.c_int, wintypes.HDC, wintypes.HBITMAP, wintypes.UINT, wintypes.UINT, ctypes.c_void_p, ctypes.c_void_p, wintypes.UINT)
_sig(gdi32.DeleteObject, wintypes.BOOL, wintypes.HGDIOBJ)
_sig(gdi32.DeleteDC, wintypes.BOOL, wintypes.HDC)
_sig(user32.PrintWindow, wintypes.BOOL, H, wintypes.HDC, wintypes.UINT)
_sig(user32.GetMonitorInfoW, wintypes.BOOL, wintypes.HMONITOR, ctypes.c_void_p)
_sig(user32.EnumDisplayMonitors, wintypes.BOOL, wintypes.HDC, ctypes.c_void_p, ctypes.c_void_p, wintypes.LPARAM)
_sig(gdi32.SetWindowOrgEx, wintypes.BOOL, wintypes.HDC, ctypes.c_int, ctypes.c_int, ctypes.c_void_p)
BASE_LOCK = threading.Lock()

BASE_FILE = APPDIR / 'base.bmp'          # 원래 바탕화면 (달력 없이)
WALL_FILES = [APPDIR / 'wall_a.bmp', APPDIR / 'wall_b.bmp']
BASE = {'x': 0, 'y': 0, 'w': 0, 'h': 0, 'px': None}      # BGRA, 위에서 아래로


def screen_size():
    """모니터 전체(여러 대면 다 합친 영역): x, y, 너비, 높이"""
    vx, vy = user32.GetSystemMetrics(76), user32.GetSystemMetrics(77)
    vw, vh = user32.GetSystemMetrics(78), user32.GetSystemMetrics(79)
    if vw <= 0 or vh <= 0:
        return 0, 0, user32.GetSystemMetrics(0), user32.GetSystemMetrics(1)
    return vx, vy, vw, vh


def _grab(fill, w, h):
    """fill(memdc) 로 그린 것을 BGRA 바이트로"""
    sdc = user32.GetDC(None)
    mdc = gdi32.CreateCompatibleDC(sdc)
    bmp = gdi32.CreateCompatibleBitmap(sdc, w, h)
    old = gdi32.SelectObject(mdc, bmp)
    try:
        fill(mdc, sdc)
        bi = BITMAPINFOHEADER(ctypes.sizeof(BITMAPINFOHEADER), w, -h, 1, 32, 0, 0, 0, 0, 0, 0)
        buf = ctypes.create_string_buffer(w * h * 4)
        gdi32.GetDIBits(mdc, bmp, 0, h, buf, ctypes.byref(bi), 0)
        return bytearray(buf.raw)
    finally:
        gdi32.SelectObject(mdc, old)
        gdi32.DeleteObject(bmp)
        gdi32.DeleteDC(mdc)
        user32.ReleaseDC(None, sdc)


def grab_desktop():
    vx, vy, w, h = screen_size()

    def fill(m, s):
        gdi32.SetWindowOrgEx(m, vx, vy, None)  # 그림 좌표 = 화면 좌표 (왼쪽 모니터는 음수)
        user32.PaintDesktop(m)
    return _grab(fill, w, h), w, h


def grab_rect(l, t, r, b):
    w, h = r - l, b - t
    return _grab(lambda m, s: gdi32.BitBlt(m, 0, 0, w, h, s, l, t, 0x00CC0020 | 0x40000000), w, h)


def grab_window(w, h):
    return _grab(lambda m, s: user32.PrintWindow(HWND, m, 2), w, h)  # PW_RENDERFULLCONTENT


def grab_js(w, h):
    """달력 웹페이지가 스스로 자기 모습을 그림으로 만들어 줌 (화면 찍기가 안 되는 PC용, 깜빡임도 없음)"""
    import base64
    started = win.evaluate_js(f'window.__snapStart?(window.__snapStart({w},{h}),1):0')
    if not started:
        log('js snapshot: page has no __snapStart')
        return None
    res = None
    for _ in range(25):                       # 최대 2.5초 기다리기
        time.sleep(0.1)
        res = win.evaluate_js('window.__snapRes||""')
        if res:
            break
    if not res or res == 'ERR':
        log('js snapshot: no result', (res or '')[:20])
        return None
    rgba = bytearray(base64.b64decode(res))
    if len(rgba) != w * h * 4:
        log('js snapshot size mismatch', len(rgba), w * h * 4)
        return None
    bgra = bytearray(rgba)
    bgra[0::4] = rgba[2::4]
    bgra[2::4] = rgba[0::4]
    return bgra


def looks_like_base(px, l, t, r, b):
    """찍은 그림이 그냥 바탕화면(또는 새까만 그림)이면 찍기 실패"""
    W, vx, vy = BASE['w'], BASE['x'], BASE['y']
    cw, ch = r - l, b - t
    same = black = n = 0
    for y in range(max(vy, t) + 5, min(vy + BASE['h'], b), 23):
        for x in range(max(vx, l) + 5, min(vx + W, r), 29):
            i = ((y - t) * cw + (x - l)) * 4
            j = ((y - vy) * W + (x - vx)) * 4
            a, bb = px[i:i + 3], BASE['px'][j:j + 3]
            n += 1
            if all(abs(a[k] - bb[k]) < 10 for k in range(3)):
                same += 1
            if a[0] < 8 and a[1] < 8 and a[2] < 8:
                black += 1
    return n == 0 or same / n > 0.8 or black / n > 0.9


def write_bmp(path, px, w, h):
    """32비트 BMP (변환 없이 그대로 써서 빠름)"""
    stride = w * 4
    mv = memoryview(px)
    body = b''.join(mv[y * stride:(y + 1) * stride] for y in range(h - 1, -1, -1))
    head = b'BM' + struct.pack('<IHHI', 54 + len(body), 0, 0, 54) + \
        struct.pack('<IiiHHIIiiII', 40, w, h, 1, 32, 0, len(body), 2835, 2835, 0, 0)
    tmp = str(path) + '.tmp'
    with open(tmp, 'wb') as f:
        f.write(head)
        f.write(body)
    os.replace(tmp, path)


def read_bmp(path):
    data = open(path, 'rb').read()
    off, = struct.unpack_from('<I', data, 10)
    w, h, _, bpp = struct.unpack_from('<iiHH', data, 18)
    H_ = abs(h)
    px = bytearray(w * H_ * 4)
    if bpp == 32:
        stride = w * 4
        for i in range(H_):
            y = H_ - 1 - i if h > 0 else i
            px[y * stride:(y + 1) * stride] = data[off + i * stride: off + (i + 1) * stride]
        return px, w, H_
    row = w * 3
    pad = (4 - row % 4) % 4
    for i in range(H_):
        y = H_ - 1 - i if h > 0 else i
        src = data[off + i * (row + pad): off + i * (row + pad) + row]
        seg = bytearray(w * 4)
        seg[0::4] = src[0::3]
        seg[1::4] = src[1::3]
        seg[2::4] = src[2::3]
        seg[3::4] = b'\xff' * w
        px[y * w * 4:(y + 1) * w * 4] = seg
    return px, w, H_


def png_data_url(px, w, h):
    raw = bytearray()
    line = bytearray(w * 3)
    for y in range(h):
        src = px[y * w * 4:(y + 1) * w * 4]
        line[0::3] = src[2::4]
        line[1::3] = src[1::4]
        line[2::3] = src[0::4]
        raw += b'\0' + line

    def chunk(t, d):
        return struct.pack('>I', len(d)) + t + d + struct.pack('>I', zlib.crc32(t + d) & 0xffffffff)
    import base64
    png = b'\x89PNG\r\n\x1a\n' + chunk(b'IHDR', struct.pack('>IIBBBBB', w, h, 8, 2, 0, 0, 0)) + \
        chunk(b'IDAT', zlib.compress(bytes(raw), 3)) + chunk(b'IEND', b'')
    return 'data:image/png;base64,' + base64.b64encode(png).decode()


def current_wall():
    buf = ctypes.create_unicode_buffer(520)
    user32.SystemParametersInfoW(0x73, 520, buf, 0)
    return buf.value


def reg_get(name):
    try:
        k = winreg.OpenKey(winreg.HKEY_CURRENT_USER, r'Control Panel\Desktop')
        v = winreg.QueryValueEx(k, name)[0]
        winreg.CloseKey(k)
        return v
    except Exception:
        return None


def reg_set(name, val):
    k = winreg.OpenKey(winreg.HKEY_CURRENT_USER, r'Control Panel\Desktop', 0, winreg.KEY_SET_VALUE)
    winreg.SetValueEx(k, name, 0, winreg.REG_SZ, str(val))
    winreg.CloseKey(k)


def set_wall(path, style='0', tile='0'):
    reg_set('WallpaperStyle', style)
    reg_set('TileWallpaper', tile)
    buf = ctypes.create_unicode_buffer(str(path))
    ok = user32.SystemParametersInfoW(20, 0, buf, 3)  # SPI_SETDESKWALLPAPER, 저장+알림
    log('set wall', path, 'ok', ok, 'err', kernel32.GetLastError(), 'now', current_wall())


def ensure_base():
    with BASE_LOCK:
        _ensure_base()


def get_pil():
    """그림 처리 부품(Pillow). 없으면 한 번 자동 설치"""
    try:
        from PIL import Image
        return Image
    except Exception:
        pass
    if getattr(sys, 'frozen', False):
        return None
    try:
        import subprocess
        exe = Path(sys.executable)
        py = exe.with_name('python.exe') if exe.name.lower() == 'pythonw.exe' else exe
        log('installing pillow')
        subprocess.run([str(py), '-m', 'pip', 'install', '--quiet', 'pillow'], creationflags=0x08000000, timeout=300)
        from PIL import Image
        return Image
    except Exception as e:
        log('pillow failed', repr(e))
        return None


class MONITORINFO(ctypes.Structure):
    _fields_ = [('cbSize', wintypes.DWORD), ('rcMonitor', wintypes.RECT), ('rcWork', wintypes.RECT), ('dwFlags', wintypes.DWORD)]


MONITORENUMPROC = ctypes.WINFUNCTYPE(wintypes.BOOL, wintypes.HMONITOR, wintypes.HDC, ctypes.POINTER(wintypes.RECT), wintypes.LPARAM)


def monitors():
    out = []

    def cb(hm, hdc, rc, lp):
        mi = MONITORINFO()
        mi.cbSize = ctypes.sizeof(MONITORINFO)
        user32.GetMonitorInfoW(hm, ctypes.byref(mi))
        r = mi.rcMonitor
        out.append((r.left, r.top, r.right, r.bottom))
        return True
    user32.EnumDisplayMonitors(None, None, MONITORENUMPROC(cb), 0)
    return out


def base_from_file(path, style, vx, vy, w, h):
    """원래 바탕화면 그림 파일을 윈도우가 보여 주는 모양대로 모니터마다 깔기"""
    Image = get_pil()
    if not Image or not path or not os.path.isfile(path):
        return None
    src = Image.open(path).convert('RGB')
    canvas = Image.new('RGB', (w, h), (0, 0, 0))
    style = str(style or '10')

    def place(rect):
        l, t, r, b = rect
        mw, mh = r - l, b - t
        iw, ih = src.size
        if style == '2':                                    # 늘이기
            im = src.resize((mw, mh))
            canvas.paste(im, (l - vx, t - vy))
            return
        if style == '6':                                    # 맞춤 (전체 보이기)
            sc = min(mw / iw, mh / ih)
        elif style == '0':                                  # 가운데
            sc = 1.0
        else:                                               # 채우기(기본)·걸쳐 펼치기
            sc = max(mw / iw, mh / ih)
        nw, nh = max(1, round(iw * sc)), max(1, round(ih * sc))
        im = src.resize((nw, nh)) if (nw, nh) != (iw, ih) else src
        ox, oy = (mw - nw) // 2, (mh - nh) // 2
        crop = im.crop((max(0, -ox), max(0, -oy), max(0, -ox) + min(mw, nw), max(0, -oy) + min(mh, nh)))
        canvas.paste(crop, (l - vx + max(0, ox), t - vy + max(0, oy)))
    if style == '22':
        place((vx, vy, vx + w, vy + h))
    else:
        for m in monitors():
            place(m)
    return bytearray(canvas.tobytes('raw', 'BGRX'))


def _ensure_base():
    """원래 바탕화면 그림(달력 없는 것)을 준비. 사용자가 배경을 바꿨으면 새로 찍기"""
    cur = current_wall().lower()
    ours = any(cur == str(f).lower() for f in WALL_FILES)
    vx, vy, w, h = screen_size()
    if ours and BASE_FILE.exists() and CFG.get('base_v') == 2:
        if BASE['px'] is None or BASE['w'] != w or BASE['h'] != h or BASE['x'] != vx or BASE['y'] != vy:
            px, bw, bh = read_bmp(BASE_FILE)
            if (bw, bh) == (w, h) and CFG.get('base_xy') == [vx, vy]:
                BASE.update(px=px, w=w, h=h, x=vx, y=vy)
                return
        else:
            return
    if not ours:  # 처음이거나, 사용자가 배경화면을 바꿈 → 원래 정보 기억
        CFG['orig_wall'] = current_wall()
        CFG['orig_style'] = reg_get('WallpaperStyle')
        CFG['orig_tile'] = reg_get('TileWallpaper')
        save_cfg()
    px = None
    try:
        px = base_from_file(CFG.get('orig_wall'), CFG.get('orig_style'), vx, vy, w, h)
    except Exception as e:
        log('base_from_file', repr(e))
    how = 'file'
    if px is None:
        px, w, h = grab_desktop()
        how = 'paintdesktop'
    BASE.update(px=px, w=w, h=h, x=vx, y=vy)
    CFG['base_xy'] = [vx, vy]
    CFG['base_v'] = 2
    save_cfg()
    write_bmp(BASE_FILE, px, w, h)
    log('base made', how, vx, vy, w, h, 'orig', CFG.get('orig_wall'), CFG.get('orig_style'), 'monitors', monitors())


def compose_and_set(cal_px, l, t, r, b):
    ensure_base()
    W, Hh, vx, vy = BASE['w'], BASE['h'], BASE['x'], BASE['y']
    out = bytearray(BASE['px'])
    cw = r - l
    x0, x1 = max(vx, l), min(vx + W, r)
    for y in range(max(vy, t), min(vy + Hh, b)):
        sy, by = y - t, y - vy
        out[(by * W + x0 - vx) * 4:(by * W + x1 - vx) * 4] = cal_px[(sy * cw + (x0 - l)) * 4:(sy * cw + (x1 - l)) * 4]
    STATE['wall_i'] = 1 - STATE.get('wall_i', 0)
    f = WALL_FILES[STATE['wall_i']]
    write_bmp(f, out, W, Hh)
    multi = (vx, vy, W, Hh) != (0, 0, user32.GetSystemMetrics(0), user32.GetSystemMetrics(1))
    set_wall(f, '22' if multi else '0')  # 모니터 여러 대: '걸쳐 펼치기'로 한 장을 전체에


def restore_wall():
    if CFG.get('orig_wall') is not None:
        try:
            set_wall(CFG['orig_wall'], CFG.get('orig_style') or '10', CFG.get('orig_tile') or '0')
            log('wallpaper restored')
        except Exception as e:
            log('restore', e)


def set_clickthrough(on):
    ex = user32.GetWindowLongW(HWND, GWL_EXSTYLE) | WS_EX_LAYERED
    ex = (ex | WS_EX_TRANSPARENT) if on else (ex & ~WS_EX_TRANSPARENT)
    user32.SetWindowLongW(HWND, GWL_EXSTYLE, ex)
    user32.SetLayeredWindowAttributes(HWND, 0, int(CFG['op'] * 255 / 100), 2)


def quiet_grab(l, t, r, b):
    """달력을 앞으로 꺼내지 않고(거의 투명하게 맨 아래에 두고) 찍기"""
    try:
        ex = user32.GetWindowLongW(HWND, GWL_EXSTYLE) | WS_EX_LAYERED
        user32.SetWindowLongW(HWND, GWL_EXSTYLE, ex)
        user32.SetLayeredWindowAttributes(HWND, 0, 1, 2)
        user32.SetWindowPos(HWND, HWND_BOTTOM, 0, 0, 0, 0, Z_ONLY | SWP_SHOWWINDOW)
        time.sleep(0.3)
        return grab_window(r - l, b - t)
    finally:
        user32.ShowWindow(HWND, 0)
        user32.SetLayeredWindowAttributes(HWND, 0, int(CFG['op'] * 255 / 100), 2)


def snapshot_to_wall(px=None, how=None):
    """지금 달력 모습을 찍어서 바탕화면 그림으로 (창은 잠깐 맨 위에 보였다가 숨음)"""
    ensure_base()
    l, t, r, b = get_rect()
    if px is not None:
        log('snapshot ok', how, l, t, r, b)
        compose_and_set(px, l, t, r, b)
        return
    px, how = None, 'js'
    if CFG.get('js_snap', True):
        try:
            px = grab_js(r - l, b - t)
        except Exception as e:
            log('js snapshot error', repr(e))
        if px is None:
            CFG['js_snap'] = False      # 이 PC에선 안 됨 → 다음부터 바로 화면 찍기
            save_cfg()
    if px is None or looks_like_base(px, l, t, r, b):
        user32.SetWindowPos(HWND, HWND_TOPMOST, 0, 0, 0, 0, Z_ONLY | SWP_SHOWWINDOW)
        time.sleep(0.12)
        px = grab_rect(l, t, r, b)            # 화면 찍기 (이 PC에서 잘 됐던 방법)
        how = 'bitblt'
        if looks_like_base(px, l, t, r, b):
            # 찍기 실패 → 숨기지 말고 '통과하는 맨 아래 창'으로 (달력이 사라지지 않게)
            log('snapshot failed -> bottom', l, t, r, b)
            user32.SetWindowPos(HWND, HWND_NOTOPMOST, 0, 0, 0, 0, Z_ONLY)
            set_clickthrough(True)
            user32.SetWindowPos(HWND, HWND_BOTTOM, 0, 0, 0, 0, Z_ONLY)
            return
    log('snapshot ok', how, l, t, r, b)
    user32.SetWindowPos(HWND, HWND_NOTOPMOST, 0, 0, 0, 0, Z_ONLY)
    try:
        compose_and_set(px, l, t, r, b)
    except Exception as e:
        log('wall error', repr(e))
        set_clickthrough(True)
        user32.SetWindowPos(HWND, HWND_BOTTOM, 0, 0, 0, 0, Z_ONLY)
        return
    time.sleep(0.08)
    user32.ShowWindow(HWND, 0)  # 바탕화면 그림이 바뀐 뒤에 숨기기


def _safe(fn, *a):
    try:
        fn(*a)
    except Exception as e:
        log('wall error', repr(e))


def pin():
    """잠자기: 바탕화면 그림으로 (아무 반응 없음, 아이콘은 달력 위에)"""
    with LOCK:
        if not HWND or STATE['edit'] or STATE['alarm']:
            return
        if CFG.get('pin') == 'bottom':
            set_clickthrough(True)
            user32.SetWindowPos(HWND, HWND_BOTTOM, 0, 0, 0, 0, Z_ONLY)
            STATE['asleep'] = True
            return
        set_clickthrough(False)
        snapshot_to_wall()
        STATE['asleep'] = True


def refresh():
    """잠자는 중에 내용이 바뀌면(핸드폰에서 고침, 날짜 바뀜) 바탕화면 그림 다시 만들기"""
    with LOCK:
        if HWND and STATE.get('asleep') and CFG.get('pin') != 'bottom' and not STATE['edit'] and not STATE['alarm']:
            if CFG.get('quiet', True):
                try:
                    l, t, r, b = get_rect()
                    ensure_base()
                    px = quiet_grab(l, t, r, b)
                    if not looks_like_base(px, l, t, r, b):
                        snapshot_to_wall(px, 'quiet')
                        return
                    log('quiet grab failed -> use flash capture from now on')
                except Exception as e:
                    log('quiet grab error', repr(e))
                CFG['quiet'] = False
                save_cfg()
            user32.ShowWindow(HWND, 4)
            time.sleep(0.15)
            snapshot_to_wall()


def unpin(focus=True):
    """깨우기: 창으로 나와서 클릭·글쓰기 가능"""
    with LOCK:
        if not HWND:
            return
        STATE['asleep'] = False
        STATE['woke'] = time.time()
        STATE['seen_fg'] = False
        set_clickthrough(False)
        user32.ShowWindow(HWND, 5)
        if focus:
            user32.keybd_event(0x12, 0, 0, 0)
            user32.keybd_event(0x12, 0, 2, 0)
            user32.SetWindowPos(HWND, HWND_TOP, 0, 0, 0, 0, SWP_NOSIZE | SWP_NOMOVE | SWP_SHOWWINDOW)
            user32.SetForegroundWindow(HWND)


def redetect():
    CFG['pin'] = 'image'
    save_cfg()


def to_css(x, y):
    l, t, r, b = get_rect()
    scale = 1.0
    try:
        scale = (user32.GetDpiForWindow(HWND) or 96) / 96.0
    except Exception:
        pass
    return (x - l) / scale, (y - t) / scale


def open_editor(info):
    """그 날짜 칸 바로 옆에 작은 편집창 띄우기 (달력 전체는 바탕화면 그림 그대로)"""
    sc = 1.0
    try:
        sc = (user32.GetDpiForWindow(HWND) or 96) / 96.0
    except Exception:
        pass
    L, T, R, B = get_rect()
    cl, ct = L + info['l'] * sc, T + info['t'] * sc
    cw, ch = info['w'] * sc, info['h'] * sc
    W2, H2 = int(340 * sc), int(330 * sc)
    mon = next((m for m in monitors() if m[0] <= cl + cw / 2 < m[2] and m[1] <= ct + ch / 2 < m[3]), (L, T, R, B))
    sx = max(mon[0], min(cl, mon[2] - W2))      # 그 칸 자리에 바로 (칸 왼쪽 위에 맞춰 덮기)
    sy = max(mon[1], min(ct, mon[3] - H2))
    user32.SetWindowPos(HWND2, HWND_TOPMOST, int(sx), int(sy), W2, H2, SWP_NOACTIVATE)
    try:
        win2.show()        # 화면 그리기를 켜 주는 정식 방법 (그냥 보이게만 하면 빈 창이 됨)
    except Exception as e:
        log('win2.show', repr(e))
    user32.SetWindowPos(HWND2, HWND_TOPMOST, int(sx), int(sy), W2, H2, SWP_SHOWWINDOW)
    time.sleep(0.15)
    user32.keybd_event(0x12, 0, 0, 0)
    user32.keybd_event(0x12, 0, 2, 0)
    user32.SetForegroundWindow(HWND2)
    STATE['ed2'] = True
    STATE['ed2_t'] = time.time()
    win2.evaluate_js(f'window.openDay&&window.openDay("{info["d"]}")')
    focus_editor(int(sx), int(sy), W2, H2)
    set_korean()


def focus_editor(sx, sy, W2, H2):
    """편집창 글쓰는 칸에 진짜 키보드 커서가 가도록 (그 칸을 한 번 눌러 줌)"""
    time.sleep(0.12)
    try:   # 1) 프로그램 안에서 직접 커서 주기
        import clr  # noqa
        from System import Action
        form = win2.native
        wv = getattr(getattr(form, 'browser', None), 'web_view', None)
        if wv is not None:
            form.Invoke(Action(lambda: wv.Focus()))
    except Exception as e:
        log('focus native', repr(e))
    try:   # 2) 글쓰는 칸 가운데를 마우스로 한 번 눌러 주기 (마우스는 원래 자리로)
        old = wintypes.POINT()
        user32.GetCursorPos(ctypes.byref(old))
        px, py = sx + W2 // 2, sy + int(H2 * 0.42)
        user32.SetCursorPos(px, py)
        user32.mouse_event(0x0002, 0, 0, 0, 0)
        user32.mouse_event(0x0004, 0, 0, 0, 0)
        time.sleep(0.03)
        user32.SetCursorPos(old.x, old.y)
        time.sleep(0.05)
        win2.evaluate_js("(()=>{const t=document.getElementById('e2t');t.focus();t.setSelectionRange(t.value.length,t.value.length)})()")
    except Exception as e:
        log('focus click', repr(e))


def editor_done(changed):
    try:
        win2.hide()
    except Exception as e:
        log('win2.hide', repr(e))
        if HWND2:
            user32.ShowWindow(HWND2, 0)
    STATE['ed2'] = False
    if changed:
        try:
            win.evaluate_js('window.__reloadLocal&&window.__reloadLocal()')
        except Exception as e:
            log('reloadLocal', e)
        time.sleep(0.15)
        refresh()


def wake_at(x, y):
    """바탕화면에서 누른 자리를 달력에 전달 (날짜 더블클릭·설정 클릭)"""
    try:
        cx, cy = to_css(x, y)
        if HWND2 and win2:
            info = win.evaluate_js(f'window.__dateAt?window.__dateAt({cx:.1f},{cy:.1f}):null')
            if info and info.get('d'):
                open_editor(info)
                return
        unpin(True)
        time.sleep(0.12)
        win.evaluate_js(f'window.__dbl&&window.__dbl({cx:.1f},{cy:.1f})')
    except Exception as e:
        log('wake_at', e)


def is_button_at(x, y):
    try:
        cx, cy = to_css(x, y)
        return bool(win.evaluate_js(f'window.__hitBtn?window.__hitBtn({cx:.1f},{cy:.1f}):false'))
    except Exception as e:
        log('hitbtn', e)
        return False


def click_watch():
    """잠자는 동안 마우스 왼쪽 버튼만 살짝 지켜봄 (시스템 훅 없이, 0.025초마다)
    - 설정·화살표 버튼 자리 한 번 클릭 → 깨워서 그 버튼 누르기
    - 날짜 자리 더블클릭 → 깨워서 편집창 열기
    - 그 밖의 클릭·끌기는 전부 무시 (바탕화면이 그대로 받음)"""
    prev = False
    last = {'t': 0, 'x': -99, 'y': -99}
    dbl = user32.GetDoubleClickTime()
    away = 0.0
    while True:
        time.sleep(0.025)
        try:
            if STATE.get('ed2') and HWND2:
                if user32.GetForegroundWindow() != HWND2 and time.time() - STATE.get('ed2_t', 0) > 0.6:
                    away2 = STATE.get('away2', 0) + 0.025
                    STATE['away2'] = away2
                    if away2 >= 0.15:
                        STATE['away2'] = 0
                        try:
                            if not win2.evaluate_js('window.__e2close?window.__e2close():false'):
                                editor_done(False)
                        except Exception as e:
                            log('e2close', e)
                            editor_done(False)
                else:
                    STATE['away2'] = 0
            # 깨어 있는데 다른 곳을 눌러 달력이 앞 창이 아니게 되면 → 다시 바탕화면 그림으로
            if HWND and not STATE.get('asleep') and not STATE['edit'] and not STATE['alarm']:
                fg = user32.GetForegroundWindow()
                if fg == HWND:
                    STATE['seen_fg'] = True
                    away = 0.0
                elif STATE.get('seen_fg') or time.time() - STATE.get('woke', 0) > 10:
                    away += 0.025
                    if away >= 0.15:
                        away = 0.0
                        ok = False
                        try:
                            ok = bool(win.evaluate_js('window.__sleepNow?window.__sleepNow():true'))
                        except Exception as e:
                            log('sleepNow', e)
                        if ok:
                            pin()
                        else:
                            STATE['woke'] = time.time()
                            STATE['seen_fg'] = False
            else:
                away = 0.0
            down = bool(user32.GetAsyncKeyState(0x01) & 0x8000)
            if down and not prev and HWND and STATE.get('asleep') and not STATE.get('ed2'):
                pt = wintypes.POINT()
                user32.GetCursorPos(ctypes.byref(pt))
                x, y = pt.x, pt.y
                L, T, R, B = get_rect()
                if L <= x < R and T <= y < B and is_desktop_at(x, y) and not over_icon(x, y):
                    now = kernel32.GetTickCount()
                    if now - last['t'] <= dbl and abs(x - last['x']) <= 6 and abs(y - last['y']) <= 6:
                        last['t'] = 0
                        threading.Thread(target=wake_at, args=(x, y), daemon=True).start()
                    else:
                        last.update(t=now, x=x, y=y)
                        # 버튼 자리인지 묻는 건 따로 (기다리는 동안 두 번째 클릭을 놓치지 않게)
                        def check_btn(x=x, y=y, t0=now):
                            if is_button_at(x, y) and last['t'] == t0 and STATE.get('asleep'):
                                last['t'] = 0
                                wake_at(x, y)
                        threading.Thread(target=check_btn, daemon=True).start()
                else:
                    last['t'] = 0
            prev = down
        except Exception as e:
            log('watch', e)
            time.sleep(1)


def day_watch():
    """날짜가 바뀌면(자정·절전에서 깨어남) 웹 화면 타이머에 기대지 않고 직접 오늘로 다시 그리기
    - 숨겨진 창은 웹 화면 타이머가 멈추거나 늦어질 수 있어서, 파이썬 쪽에서 30초마다 날짜를 봄"""
    last = time.strftime('%Y-%m-%d')
    while True:
        time.sleep(30)
        try:
            now = time.strftime('%Y-%m-%d')
            if now == last or not HWND or win is None:
                continue
            if STATE.get('edit') or STATE.get('alarm'):
                continue                      # 편집·알림 중이면 끝난 뒤 다시 시도
            log('day changed', last, '->', now)
            for js in ("try{dayKey=new Date().toDateString()}catch(e){}",
                       "try{if(!cal.editing())cal.render()}catch(e){}",
                       "try{pull(false)}catch(e){}"):
                try:
                    win.evaluate_js(js)
                except Exception as e:
                    log('day js', repr(e))
            time.sleep(1.2)
            refresh()
            last = now
        except Exception as e:
            log('day_watch', repr(e))
            time.sleep(5)


def hotkey_thread():
    user32.RegisterHotKey(None, 1, 0x1 | 0x2 | 0x4000, ord('K'))  # Ctrl+Alt+K: 비상용 깨우기
    msg = wintypes.MSG()
    while user32.GetMessageW(ctypes.byref(msg), None, 0, 0) > 0:
        if msg.message == 0x0312:
            threading.Thread(target=unpin, daemon=True).start()


def drag_loop(kind):
    """마우스 왼쪽 버튼을 놓을 때까지 창을 옮기거나 크기를 바꿔요"""
    p0 = wintypes.POINT()
    user32.GetCursorPos(ctypes.byref(p0))
    l0, t0, r0, b0 = get_rect()
    p = wintypes.POINT()
    while user32.GetAsyncKeyState(0x01) & 0x8000:
        user32.GetCursorPos(ctypes.byref(p))
        dx, dy = p.x - p0.x, p.y - p0.y
        l, t, r, b = l0, t0, r0, b0
        if kind == 'move':
            l, t, r, b = l0 + dx, t0 + dy, r0 + dx, b0 + dy
        else:
            if 'w' in kind:
                l = min(l0 + dx, r0 - MIN_W)
            if 'e' in kind:
                r = max(r0 + dx, l0 + MIN_W)
            if 'n' in kind:
                t = min(t0 + dy, b0 - MIN_H)
            if 's' in kind:
                b = max(b0 + dy, t0 + MIN_H)
        user32.SetWindowPos(HWND, None, l, t, r - l, b - t, SWP_NOZORDER | SWP_NOACTIVATE)
        time.sleep(0.012)
    CFG['rect'] = get_rect()
    save_cfg()
    try:
        win.evaluate_js('window.placeWall&&placeWall()')
    except Exception:
        pass


def wallpaper_info():
    """달력 뒤에 깔 원래 바탕화면 그림 (창으로 깨어 있을 때 비쳐 보이게)"""
    try:
        ensure_base()
        w, h = BASE['w'], BASE['h']
        return {'img': png_data_url(BASE['px'], w, h), 'sx': BASE['x'], 'sy': BASE['y'], 'sw': w, 'sh': h}
    except Exception as e:
        log('wallpaper_info', repr(e))
        return None


class GUITHREADINFO(ctypes.Structure):
    _fields_ = [('cbSize', wintypes.DWORD), ('flags', wintypes.DWORD), ('hwndActive', H), ('hwndFocus', H),
                ('hwndCapture', H), ('hwndMenuOwner', H), ('hwndMoveSize', H), ('hwndCaret', H), ('rcCaret', wintypes.RECT)]


def set_korean():
    """편집창이 열리면 입력을 한글로 (한/영 상태를 한글로 맞춤)"""
    try:
        time.sleep(0.15)
        imm32 = ctypes.windll.imm32
        _sig(imm32.ImmGetDefaultIMEWnd, H, H)
        _sig(user32.GetGUIThreadInfo, wintypes.BOOL, wintypes.DWORD, ctypes.POINTER(GUITHREADINFO))
        gti = GUITHREADINFO()
        gti.cbSize = ctypes.sizeof(GUITHREADINFO)
        target = user32.GetForegroundWindow()
        if user32.GetGUIThreadInfo(0, ctypes.byref(gti)) and gti.hwndFocus:
            target = gti.hwndFocus
        ime = imm32.ImmGetDefaultIMEWnd(target)
        if not ime:
            return
        mode = user32.SendMessageW(ime, 0x283, 0x1, 0)          # 지금 한/영 상태
        if not (mode & 1):
            user32.SendMessageW(ime, 0x283, 0x2, mode | 1)       # 한글로
            time.sleep(0.05)
            after = user32.SendMessageW(ime, 0x283, 0x1, 0)
            if not (after & 1):                                  # 그래도 영어면 한/영 키 한 번 누르기
                user32.keybd_event(0x15, 0, 0, 0)
                user32.keybd_event(0x15, 0, 2, 0)
            log('korean', mode, after)
        else:
            log('korean already', mode)
    except Exception as e:
        log('set_korean', repr(e))


class Api:
    def editor_done(self, changed=False):
        threading.Thread(target=editor_done, args=(bool(changed),), daemon=True).start()

    def set_korean(self):
        threading.Thread(target=set_korean, daemon=True).start()

    def get_wallpaper(self):
        return wallpaper_info()

    def get_pos(self):
        if not HWND:
            return None
        l, t, r, b = get_rect()
        sc = 1.0
        try:
            sc = (user32.GetDpiForWindow(HWND) or 96) / 96.0
        except Exception:
            pass
        return {'x': l, 'y': t, 'scale': sc}

    def get_cfg(self):
        return {'op': CFG['op'], 'auto': CFG['auto'], 'pin': CFG.get('pin', 'image'), 'build': BUILD}

    def pin(self):
        threading.Thread(target=pin, daemon=True).start()

    def unpin(self):
        threading.Thread(target=unpin, daemon=True).start()

    def drag(self, kind):
        if HWND and not STATE['pinned'] and kind in ('move', 'n', 's', 'e', 'w', 'ne', 'nw', 'se', 'sw'):
            threading.Thread(target=drag_loop, args=(kind,), daemon=True).start()

    def edit(self, on):
        STATE['edit'] = bool(on)
        if on:
            unpin(True)
        elif HWND:
            CFG['rect'] = get_rect()
            save_cfg()

    def alarm(self, on):
        STATE['alarm'] = bool(on)
        if not HWND:
            return
        if on:
            unpin(False)
            user32.SetWindowPos(HWND, HWND_TOPMOST, 0, 0, 0, 0, Z_ONLY)
            user32.FlashWindow(HWND, True)
        else:
            user32.SetWindowPos(HWND, HWND_NOTOPMOST, 0, 0, 0, 0, Z_ONLY)
            threading.Thread(target=pin, daemon=True).start()

    def set_opacity(self, op):
        CFG['op'] = max(40, min(100, int(op)))
        save_cfg()
        if HWND:
            set_clickthrough(bool(STATE.get('asleep')))

    def set_autostart(self, on):
        CFG['auto'] = bool(on)
        save_cfg()
        try:
            set_autostart(CFG['auto'])
        except Exception:
            pass

    def set_pin_mode(self, mode):
        CFG['pin'] = 'bottom' if mode == 'bottom' else 'image'
        if CFG['pin'] == 'bottom':
            threading.Thread(target=restore_wall, daemon=True).start()
        save_cfg()

    def refresh(self):
        threading.Thread(target=refresh, daemon=True).start()

    def redetect(self):
        redetect()
        log('pin mode', CFG['pin'], 'build', BUILD)

    def quit(self):
        restore_wall()
        win.destroy()


def find_editor():
    global HWND2
    for _ in range(100):
        HWND2 = user32.FindWindowW(None, TITLE2)
        if HWND2:
            break
        time.sleep(0.1)
    if HWND2:
        ex = user32.GetWindowLongW(HWND2, GWL_EXSTYLE)
        user32.SetWindowLongW(HWND2, GWL_EXSTYLE, (ex | WS_EX_TOOLWINDOW) & ~WS_EX_APPWINDOW)
        log('editor window ready')
    else:
        log('editor window not found')


def on_shown():
    global HWND
    for _ in range(50):
        HWND = user32.FindWindowW(None, TITLE)
        if HWND:
            break
        time.sleep(0.1)
    if not HWND:
        log('window not found')
        return
    threading.Thread(target=find_editor, daemon=True).start()
    ex = user32.GetWindowLongW(HWND, GWL_EXSTYLE)
    ex = (ex | WS_EX_TOOLWINDOW) & ~WS_EX_APPWINDOW  # 작업표시줄·Alt+Tab에 안 보이게
    user32.ShowWindow(HWND, 0)
    user32.SetWindowLongW(HWND, GWL_EXSTYLE, ex)
    if CFG['op'] < 100:
        set_alpha()
    if CFG.get('rect'):
        l, t, r, b = CFG['rect']
        user32.SetWindowPos(HWND, None, l, t, r - l, b - t, SWP_NOZORDER | SWP_NOACTIVATE)
    user32.ShowWindow(HWND, 4)
    time.sleep(1.5)  # 화면을 다 불러온 뒤 (로그인 창이 떠 있으면 웹페이지가 알아서 안 넣어요)
    try:
        win.evaluate_js("setTimeout(()=>{if(window.pywebview&&pywebview.api&&!document.getElementById('login').classList.contains('on'))pywebview.api.pin()},300)")
    except Exception as e:
        log('first pin', e)


def main():
    global win
    x = y = None
    if not CFG.get('rect'):
        sw = user32.GetSystemMetrics(0)
        x, y = max(0, sw - CFG['w'] - 40), 40
    if CFG['auto']:
        try:
            set_autostart(True)
        except Exception:
            pass
    win = webview.create_window(TITLE, url=URL + '?t=' + str(int(time.time())), js_api=Api(),  # 늘 최신 화면 받기
                                width=CFG['w'], height=CFG['h'], x=x, y=y,
                                frameless=True, easy_drag=False, resizable=True,
                                background_color='#13224A')
    win.events.shown += lambda *a: threading.Thread(target=on_shown, daemon=True).start()
    global win2
    win2 = webview.create_window(TITLE2, url=URL + '?mode=editor&t=' + str(int(time.time())), js_api=Api(),
                                 width=340, height=330, frameless=True, easy_drag=False, resizable=False,
                                 hidden=True, on_top=True, background_color='#FFFFFF')
    threading.Thread(target=hotkey_thread, daemon=True).start()
    threading.Thread(target=click_watch, daemon=True).start()
    threading.Thread(target=day_watch, daemon=True).start()
    webview.start(private_mode=False, storage_path=str(APPDIR / 'web'))


def relaunch():
    """갑자기 꺼졌을 때 스스로 다시 켜기 (연달아 3번까지만)"""
    import subprocess
    if getattr(sys, 'frozen', False):
        cmd = [sys.executable]
    else:
        cmd = [sys.executable, str(Path(__file__).resolve())]
    cmd.append('--restart=%d' % (RESTART_N + 1))
    subprocess.Popen(cmd, close_fds=True, creationflags=0x00000008)  # DETACHED_PROCESS
    log('relaunch', RESTART_N + 1)


if __name__ == '__main__':
    crashed = None
    try:
        main()
        log('main ended')
    except Exception:
        import traceback
        crashed = traceback.format_exc()
        log('crash', crashed)
    # 어떤 식으로 꺼지든 '어제 달력 그림'이 바탕화면에 남지 않게 원래 바탕화면으로 되돌림
    try:
        restore_wall()
    except Exception as e:
        log('restore at exit', repr(e))
    if crashed:
        if RESTART_N < 3:
            try:
                relaunch()
            except Exception as e:
                log('relaunch failed', repr(e))
                msgbox('달력이 꺼졌어요. 다시 켜 주세요.\n\n' + crashed[-700:])
        else:
            msgbox('달력이 자꾸 꺼져요. 이 창을 캡처해서 보여 주세요.\n\n' + crashed[-900:])
