#!/usr/bin/env python3
"""Windows only. watch.py <out.jsonl>: keeps a handle on every process it sees, and notes when each ended and with which exit code. Started without a console and outside of the tree that is watched.
Reads only: it sends nothing to any process. Ends when <out>.stop appears."""
import ctypes, json, sys, time
from ctypes import wintypes as w
from pathlib import Path
K = ctypes.WinDLL("kernel32", use_last_error=True)
class Entry(ctypes.Structure): _fields_ = [("size", w.DWORD), ("use", w.DWORD), ("pid", w.DWORD), ("heap", ctypes.c_size_t), ("module", w.DWORD), ("threads", w.DWORD), ("ppid", w.DWORD), ("pri", w.LONG), ("flags", w.DWORD), ("exe", ctypes.c_wchar * 260)]
K.CreateToolhelp32Snapshot.restype = w.HANDLE; K.OpenProcess.restype = w.HANDLE
for f, a in (("Process32FirstW", (w.HANDLE, ctypes.c_void_p)), ("Process32NextW", (w.HANDLE, ctypes.c_void_p)), ("CloseHandle", (w.HANDLE,)), ("GetExitCodeProcess", (w.HANDLE, ctypes.c_void_p)), ("GetProcessTimes", (w.HANDLE,) + (ctypes.c_void_p,) * 4)): getattr(K, f).argtypes = a
N = ctypes.WinDLL("ntdll"); N.NtQueryInformationProcess.argtypes = (w.HANDLE, ctypes.c_int, ctypes.c_void_p, w.ULONG, ctypes.c_void_p)
unix = lambda t: ((t.dwHighDateTime << 32) + t.dwLowDateTime) / 1e7 - 11644473600


def snapshot():
    h = K.CreateToolhelp32Snapshot(2, 0); e = Entry(); e.size = ctypes.sizeof(e); out = {}; more = K.Process32FirstW(h, ctypes.byref(e))
    while more: out[e.pid] = (e.ppid, e.exe); more = K.Process32NextW(h, ctypes.byref(e))
    K.CloseHandle(h); return out


def times(h):
    a, b, c, d = (w.FILETIME() for _ in range(4)); K.GetProcessTimes(h, *(ctypes.byref(x) for x in (a, b, c, d))); return unix(a), unix(b)


def line(h):
    b = ctypes.create_string_buffer(8192); n = w.ULONG()
    if N.NtQueryInformationProcess(h, 60, b, 8192, ctypes.byref(n)): return ""
    size = int.from_bytes(b.raw[:2], "little"); return b.raw[16:16 + size].decode("utf-16-le", "replace")


def main():
    out = Path(sys.argv[1]).open("w", encoding="utf-8", buffering=1); stop = Path(sys.argv[1] + ".stop"); alive = {}; code = w.DWORD()
    while not stop.exists():
        now = snapshot()
        for pid, (ppid, exe) in now.items():
            if pid in alive or pid < 8: continue
            h = K.OpenProcess(0x1000, False, pid)
            if h: alive[pid] = (h, ppid, exe, times(h)[0], line(h)); out.write(json.dumps({"new": pid, "ppid": ppid, "exe": exe, "from": alive[pid][3], "line": alive[pid][4][:300]}) + "\n")
        for pid, (h, ppid, exe, born, cmd) in list(alive.items()):
            K.GetExitCodeProcess(h, ctypes.byref(code))
            if code.value != 259 or pid not in now: out.write(json.dumps({"end": pid, "ppid": ppid, "exe": exe, "from": born, "to": times(h)[1], "code": code.value, "line": cmd[:300]}) + "\n"); K.CloseHandle(h); del alive[pid]
        time.sleep(0.02)


if __name__ == "__main__": main()
