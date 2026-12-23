"""pelletier_geomorph 의 반복문을 컴파일된 코드로 돌리기 위한 연결부.

같은 계산을 같은 순서로 하는 C 루틴(geomorph_kernels.c)을 한 번 컴파일해 불러온다.
환경변수 PB4_CKERNEL=0 이면 쓰지 않는다(원래 파이썬 반복문).
"""
from __future__ import annotations

import ctypes
import os
import subprocess
import sys
import tempfile
from pathlib import Path

import numpy as np

_LIB = None
_TRIED = False


def lib():
    global _LIB, _TRIED
    if _TRIED:
        return _LIB
    _TRIED = True
    if os.environ.get("PB4_CKERNEL", "1").strip() == "0":
        return None
    src = Path(__file__).with_name("geomorph_kernels.c")
    out_dir = Path(os.environ.get("PB4_CKERNEL_DIR", tempfile.gettempdir()))
    so = out_dir / f"pb4_geomorph_kernels_{int(src.stat().st_mtime)}_{src.stat().st_size}.so"
    if not so.exists():
        cc = os.environ.get("CC") or "gcc"
        tmp = so.with_suffix(f".{os.getpid()}.tmp")
        cmd = [cc, "-O2", "-fPIC", "-shared", "-ffp-contract=off", "-fno-fast-math", "-fopenmp", str(src), "-o", str(tmp), "-lm"]
        r = subprocess.run(cmd, capture_output=True, text=True)
        if r.returncode != 0:
            sys.stderr.write("[ckernels] 컴파일 실패, 파이썬 반복문으로 진행: " + r.stderr[-400:] + "\n")
            return None
        os.replace(tmp, so)
    L = ctypes.CDLL(str(so))
    d = ctypes.c_double
    i32 = ctypes.c_int
    i64 = ctypes.c_int64
    P = ctypes.c_void_p
    L.priority_flood.argtypes = [P, P, i32, i32, P, P, i32, P, P, P, P]
    L.priority_flood.restype = i32
    L.d8_receivers.argtypes = [P, P, P, i32, i32, d, P, P, P]
    L.d8_receivers.restype = None
    L.d8_accumulate.argtypes = [P, i64, i32, P, P, P]
    L.d8_accumulate.restype = None
    L.mfd_accumulate.argtypes = [P, P, P, i32, i32, d, d, P, i64, P]
    L.mfd_accumulate.restype = None
    L.sand_route.argtypes = [P, P, P, i32, i32, d, d, P, i64, P, i32, d, P, P, P, i32, P, P, P]
    L.sand_route.restype = None
    L.sand_route_coupled.argtypes = [P, P, P, i32, i32, d, d, P, i64, P, P, P, P, P, i32, P, P, P, P, i32, P, P, P]
    L.sand_route_coupled.restype = None
    L.lower_envelope.argtypes = [P, P, P, i64, d, d, i64, P]
    L.lower_envelope.restype = None
    L.lower_envelope_grid.argtypes = [P, i32, i32, d, d, i32, P]
    L.lower_envelope_grid.restype = None
    _LIB = L
    return _LIB


def f64(a):
    return np.ascontiguousarray(a, dtype=np.float64)


def u8(a):
    return np.ascontiguousarray(a, dtype=np.uint8)


def i64a(a):
    return np.ascontiguousarray(a, dtype=np.int64)


def ptr(a):
    return a.ctypes.data_as(ctypes.c_void_p)


def open_mask(shape, open_cells):
    m = np.zeros(shape, dtype=np.uint8)
    for r, c in open_cells:
        if 0 <= r < shape[0] and 0 <= c < shape[1]:
            m[int(r), int(c)] = 1
    return m
