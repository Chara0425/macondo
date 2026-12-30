"""Starts a test game on a Windows desktop of its own, which nobody sees, so that it can never take the person's focus, mouse or keyboard. For film.py.

Needs in the work folder: fab\\lib with the eight libraries of Fabric (names in BUILD.txt). The rest comes from the installed 1.21.11-OptiFine_J9.
The window library of the game (GLFW) is copied, and in the copy the functions that hold the mouse or bring a window to the front are swapped for harmless ones.
desk.py guard <pid>   runs beside every game and ends it at the first sign of interference.
"""
import ctypes, glob, json, msvcrt, os, shutil, struct, subprocess, sys, time
from ctypes import wintypes as wt
WORK = os.environ['MACONDO_WORK'].replace('/', '\\'); GD = os.path.join(WORK, r'film\game'); ROOT = os.environ.get('MACONDO_MC', r'D:\PCL\.minecraft'); NAME = '1.21.11-OptiFine_J9'; V = rf'{ROOT}\versions\{NAME}'; JAVA = os.environ['APPDATA'] + r'\.minecraft\runtime\java-runtime-delta\bin\java.exe'; GLFW = os.path.join(WORK, 'glfw_nomouse.dll')
u, k = ctypes.windll.user32, ctypes.windll.kernel32; DESK = 'macondo_test'; DETACHED = 0x08004200


# ---------------------------------------------------------------- the desktop and the window on it
u.CreateDesktopW.restype = wt.HANDLE; u.CreateDesktopW.argtypes = [wt.LPCWSTR, wt.LPCWSTR, ctypes.c_void_p, wt.DWORD, wt.DWORD, ctypes.c_void_p]; _desk = None
def desktop():
    global _desk
    _desk = _desk or u.CreateDesktopW(DESK, None, None, 0, 0x10000000, None)
    if not _desk: raise SystemExit('no private desktop: not starting anything on the visible one')
    return _desk


def window():
    pid = int(open(GD + r'\pid').read()); out = []
    @ctypes.WINFUNCTYPE(wt.BOOL, wt.HWND, wt.LPARAM)
    def each(h, _):
        p = wt.DWORD(); u.GetWindowThreadProcessId(h, ctypes.byref(p)); b = ctypes.create_unicode_buffer(200); u.GetClassNameW(h, b, 200)
        if p.value == pid and b.value.startswith('GLFW') and u.IsWindowVisible(h): out.append(h)
        return True
    u.EnumDesktopWindows(wt.HANDLE(desktop()), each, 0); return out[0] if out else None


def stop(): u.PostMessageW(window(), 0x10, 0, 0); print('closing')


# ---------------------------------------------------------------- what the game is started with
def classpath():
    out = []
    for l in json.load(open(rf'{V}\{NAME}.json', encoding='utf-8'))['libraries']:
        ok = 'rules' not in l
        for r in l.get('rules', []):
            if 'os' not in r or r['os'].get('name') == 'windows': ok = r['action'] == 'allow'
        if not ok or 'optifine' in l['name'].lower(): continue
        p = l.get('downloads', {}).get('artifact', {}).get('path')
        if not p: g, a, v = l['name'].split(':')[:3]; p = f"{g.replace('.', '/')}/{a}/{v}/{a}-{v}.jar"
        f = os.path.join(ROOT, 'libraries', p.replace('/', '\\')); os.path.exists(f) and out.append(f)
    return ';'.join(dict.fromkeys(glob.glob(os.path.join(WORK, r'fab\lib\*.jar')) + out + [rf'{V}\{NAME}.jar']))


def harmless(src, dst):
    """Copies the window library with other names in its table of imports."""
    swap = {'ClipCursor': 'IsWindow', 'SetCursorPos': 'IsChild', 'SetForegroundWindow': 'IsWindow', 'BringWindowToTop': 'IsWindow', 'SystemParametersInfoW': 'IsWindow'}; b = bytearray(open(src, 'rb').read()); left = set(swap)
    pe = struct.unpack_from('<I', b, 0x3c)[0]; n, o = struct.unpack_from('<H', b, pe + 6)[0], struct.unpack_from('<H', b, pe + 20)[0]; opt = pe + 24; parts = [struct.unpack_from('<IIII', b, opt + o + 40 * i + 8) for i in range(n)]; at = lambda r: next(r - va + raw for vs, va, rs, raw in parts if va <= r < va + max(vs, rs)); d = at(struct.unpack_from('<I', b, opt + 120)[0])
    while True:
        a = struct.unpack_from('<5I', b, d); d += 20
        if not a[3]: break
        t = at(a[0] or a[4])
        while v := struct.unpack_from('<Q', b, t)[0]:
            t += 8
            if v >> 63: continue
            q = at(v) + 2; name = bytes(b[q:q + 60]).split(b'\0')[0].decode()
            if name in swap: b[q:q + len(name)] = swap[name].encode().ljust(len(name), b'\0'); left.discard(name)
    assert not left, left; open(dst, 'wb').write(b)


def start(world, w=1600, h=900, extra_opts={}):
    o = {'pauseOnLostFocus': 'false', 'lang': 'en_us', 'simulationDistance': '6', 'fov': '0.25', 'fovEffectScale': '0.0', 'guiScale': '2', 'maxFps': os.environ.get('MAXFPS', '60'), 'soundCategory_master': '0.0', 'skipMultiplayerWarning': 'true', 'joinedFirstServer': 'true', 'onboardAccessibility': 'false',
         'tutorialStep': 'none', 'version': '4671', 'graphicsPreset': '"custom"', 'enableVsync': 'false', 'narrator': '0', 'bobView': 'false', 'fullscreen': 'false', 'inactivityFpsLimit': '"minimized"', 'ofCustomSky': 'true'} | extra_opts; os.makedirs(GD, exist_ok=True); open(GD + r'\options.txt', 'w').write('\n'.join(f'{a}:{b}' for a, b in o.items()) + '\n')
    nat = GD + r'\natives'; os.path.exists(nat) or shutil.copytree(rf'{V}\{NAME}-natives', nat)
    if not os.path.exists(GLFW): harmless(next(p for p in glob.glob(nat + r'\**\*glfw*.dll', recursive=True) if '32' not in os.path.basename(p)), GLFW)
    run([JAVA, '-Xmx' + os.environ.get('HEAP', '6g'), '-Xms1g', '-Dfile.encoding=UTF-8', f'-Djava.library.path={nat}', f'-Djna.tmpdir={nat}', f'-Dorg.lwjgl.system.SharedLibraryExtractPath={nat}', f'-Dio.netty.native.workdir={nat}', '-Dorg.lwjgl.glfw.libname=' + GLFW, *os.environ.get('JARGS', '').split(), '-cp', classpath(), 'net.fabricmc.loader.impl.launch.knot.KnotClient',
         '--username', 'Visitor', '--version', '1.21.11', '--gameDir', GD, '--assetsDir', ROOT + r'\assets', '--assetIndex', '29', '--uuid', '0' * 30 + '0f', '--accessToken', '0', '--versionType', 'test', '--width', str(w), '--height', str(h), '--quickPlaySingleplayer', world])


def run(a):
    for q in (0, 1, 2):                                                                # the game must not hold on to our own output
        try: os.set_handle_inheritable(msvcrt.get_osfhandle(q), False)
        except OSError: pass
    class SI(ctypes.Structure): _fields_ = [('cb', wt.DWORD), ('r', wt.LPWSTR), ('desk', wt.LPWSTR), ('title', wt.LPWSTR)] + [(f'd{i}', wt.DWORD) for i in range(7)] + [('flags', wt.DWORD), ('show', wt.WORD), ('cb2', wt.WORD), ('r2', ctypes.c_void_p), ('i', wt.HANDLE), ('o', wt.HANDLE), ('e', wt.HANDLE)]
    class PI(ctypes.Structure): _fields_ = [('hp', wt.HANDLE), ('ht', wt.HANDLE), ('pid', wt.DWORD), ('tid', wt.DWORD)]
    desktop(); f = open(GD + r'\out.log', 'w'); fh = msvcrt.get_osfhandle(f.fileno()); os.set_handle_inheritable(fh, True); si = SI(); si.cb = ctypes.sizeof(SI); si.desk = 'WinSta0\\' + DESK; si.flags = 0x100; si.o = si.e = fh; pi = PI()
    if not k.CreateProcessW(None, ctypes.create_unicode_buffer(subprocess.list2cmdline(a)), None, None, True, DETACHED, None, GD, ctypes.byref(si), ctypes.byref(pi)): raise SystemExit(f'not started {ctypes.GetLastError()}')
    subprocess.Popen([sys.executable, '-B', os.path.abspath(__file__), 'guard', str(pi.pid)], creationflags=0x08000008, stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, close_fds=True); open(GD + r'\pid', 'w').write(str(pi.pid)); print('pid', pi.pid)
    for _ in range(600):
        if window(): break
        time.sleep(.1)


def alive(p):
    h = k.OpenProcess(0x1000, False, p); c = wt.DWORD(); r = bool(h) and k.GetExitCodeProcess(h, ctypes.byref(c)) and c.value == 259; h and k.CloseHandle(h); return r


def turn(limit=2400):
    """Only one test game at a time on this machine: waits for its turn."""
    t = time.time(); f = os.path.join(WORK, 'game.turn')
    while time.time() - t < limit:
        try:
            p = int(open(f).read() or 0)
            if p and alive(p): time.sleep(3); continue
        except (OSError, ValueError): pass
        return f
    raise SystemExit('another test game is still running')


# ---------------------------------------------------------------- the guard
def guard(pid):
    h = k.OpenProcess(0x100001, False, pid); q = k.OpenProcess(0x410, False, pid); r = wt.RECT(); p = wt.DWORD(); x, y, w, d = (u.GetSystemMetrics(i) for i in (76, 77, 78, 79)); full = (x, y, x + w, y + d); m = ctypes.create_unicode_buffer(400); mods = (ctypes.c_void_p * 1024)(); need = wt.DWORD(); ps = ctypes.windll.psapi; log = open(GD + r'\guard.log', 'a'); since = time.time(); seen = False
    def say(t): log.write(f'{time.strftime("%H:%M:%S")} {t}\n'); log.flush()
    say(f'watching {pid}')
    while k.WaitForSingleObject(h, 40) == 0x102:
        u.GetClipCursor(ctypes.byref(r)); c = (r.left, r.top, r.right, r.bottom); u.GetWindowThreadProcessId(u.GetForegroundWindow(), ctypes.byref(p)); why = None
        if p.value == pid: why = 'it came to the front' if c == full else f'mouse confined to {c}'
        if not seen and time.time() - since > 3 and int(time.time() * 5) % 5 == 0 and ps.EnumProcessModulesEx(ctypes.c_void_p(q), mods, ctypes.sizeof(mods), ctypes.byref(need), 3):
            names = []
            for a in mods[:need.value // 8]: ps.GetModuleFileNameExW(ctypes.c_void_p(q), ctypes.c_void_p(a), m, 400); names.append(m.value.lower())
            g = [n for n in names if 'glfw' in n]
            if g:
                seen = True; say(f'window library: {g}')
                if any('nomouse' not in n for n in g): why = 'it loaded the ordinary window library'
        if why: k.TerminateProcess(h, 0); say(f'ended {pid}: {why}'); break
    say(f'over {pid}')


if __name__ == '__main__' and sys.argv[1:2] == ['guard']: guard(int(sys.argv[2]))
