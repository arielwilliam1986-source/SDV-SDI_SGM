# -*- coding: utf-8 -*-
"""
Experimento controlado AT-01-R2 / H1: comportamiento del parser de tipos de
cffi para las declaraciones de `SF_VIRTUAL_IO`.

Compara, en el entorno donde se ejecute:

  1. `ffi.callback(cdecl)` sobre un `cffi.FFI()` en modo ABI;
  2. `ffi.callback(cdecl)` sobre `soundfile._ffi` (FFI en modo API).

No abre audio, no ejecuta la sonda PC-02 y no escribe bytecode.
"""

import json
import sys


def emit(payload):
    print(json.dumps(payload, indent=2, ensure_ascii=False))


def stub(*_a):
    return 0


def main():
    import cffi

    report = {
        "python": sys.version.split()[0],
        "machine": __import__("platform").machine(),
        "cffi": cffi.__version__,
        "soundfile": None,
        "libsndfile": None,
        "abi_mode": {},
        "api_mode_soundfile": {},
        "soundfile_typedefs": {},
        "resolver": {},
    }
    try:
        import soundfile as sf

        report["soundfile"] = sf.__version__
        report["libsndfile"] = sf.__libsndfile_version__
    except ImportError:
        emit(report)
        return 0

    cdecs = [
        "sf_count_t(void *)",
        "sf_count_t(void const *)",
        "sf_count_t(const void *)",
        "sf_count_t(void *, sf_count_t, void *)",
        "sf_count_t(void const *, sf_count_t, void *)",
        "sf_count_t(const void *, sf_count_t, void *)",
    ]

    abi = cffi.FFI()
    abi.cdef("typedef long long sf_count_t;")
    for cdecl in cdecs:
        try:
            cb = abi.callback(cdecl, stub)
            report["abi_mode"][cdecl] = {"accepted": True, "type": str(abi.typeof(cb))}
        except Exception as exc:
            report["abi_mode"][cdecl] = {
                "accepted": False,
                "error": f"{type(exc).__name__}: {' '.join(str(exc).split())}",
            }

    for cdecl in cdecs:
        try:
            cb = sf._ffi.callback(cdecl, stub)
            report["api_mode_soundfile"][cdecl] = {
                "accepted": True,
                "type": str(sf._ffi.typeof(cb)),
            }
        except Exception as exc:
            report["api_mode_soundfile"][cdecl] = {
                "accepted": False,
                "error": f"{type(exc).__name__}: {' '.join(str(exc).split())}",
            }

    for name in (
        "sf_vio_get_filelen",
        "sf_vio_seek",
        "sf_vio_read",
        "sf_vio_write",
        "sf_vio_tell",
        "SF_VIRTUAL_IO",
    ):
        try:
            report["soundfile_typedefs"][name] = str(sf._ffi.typeof(name))
        except Exception as exc:
            report["soundfile_typedefs"][name] = f"<{type(exc).__name__}: {exc}>"

    sys.path.insert(0, __import__("os").path.dirname(__import__("os").path.abspath(__file__)))
    import common_at01_r4 as C

    try:
        resolved, attempts = C.CAND._resolve_vio_cdecls(sf._ffi)
        report["resolver"] = {"resolved": resolved, "attempts": attempts}
    except Exception as exc:
        report["resolver"] = {"error": f"{type(exc).__name__}: {exc}"}

    emit(report)
    return 0


if __name__ == "__main__":
    sys.exit(main())
