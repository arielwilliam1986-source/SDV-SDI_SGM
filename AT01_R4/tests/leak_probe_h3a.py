#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
AT-01-R3 / H3-A — medición de retención de heap al cerrar un B2 con fallo inyectado.

No es un caso de la suite (no hay aserción de PASS/FAIL): es la evidencia
cuantitativa de que neutralizar `_file` NO libera el `SNDFILE*` y de que la
política R3 sí lo libera, además del coste residual aceptado en la rama
"no atribuible".

Uso:
    python3 -B AT01_R4/tests/leak_probe_h3a.py --iters 300 \
        --module AT01_R4/candidata/sonda_pc02_soundfile_io_at01r4.py \
        --mode flush_fail

Modos:
    flush_fail  falla `sf_write_sync` (antes de `sf_close`): escenario H3-A-02
    close_raise `sf_close` levanta dentro del paso de liberación: H3-A-03b

Se mide con `mallinfo2().uordblks` (glibc): retención de heap del proceso.
"""

import argparse
import ctypes
import ctypes.util
import gc
import importlib.util
import os
import tempfile

import numpy as np
import soundfile as sf


class MallInfo2(ctypes.Structure):
    _fields_ = [
        (name, ctypes.c_size_t)
        for name in (
            "arena",
            "ordblks",
            "smblks",
            "hblks",
            "hblkhd",
            "usmblks",
            "fsmblks",
            "uordblks",
            "fordblks",
            "keepcost",
        )
    ]


def load_module(path):
    spec = importlib.util.spec_from_file_location("leak_candidate", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class InjectFail:
    """Delega todo en el binding real salvo la función que se quiere hacer fallar."""

    def __init__(self, real, mode):
        self._real = real
        self._mode = mode
        self.sf_close_calls = 0

    def sf_write_sync(self, *args):
        if self._mode == "flush_fail":
            raise RuntimeError("flush simulado antes de sf_close")
        return self._real.sf_write_sync(*args)

    def sf_close(self, *args):
        self.sf_close_calls += 1
        if self._mode == "close_raise":
            raise RuntimeError("sf_close simulado que no libera")
        return self._real.sf_close(*args)

    def __getattr__(self, name):
        return getattr(self._real, name)


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--module", required=True)
    ap.add_argument("--iters", type=int, default=300)
    ap.add_argument(
        "--mode",
        choices=("flush_fail", "close_raise", "class_flush_fail"),
        default="flush_fail",
    )
    ap.add_argument(
        "--fail-flush-call",
        type=int,
        default=1,
        help="en class_flush_fail: número de llamada a flush que falla (1-based)",
    )
    args = ap.parse_args(argv)

    libc = ctypes.CDLL(ctypes.util.find_library("c"), use_errno=True)
    libc.mallinfo2.restype = MallInfo2

    cand = load_module(args.module)
    tmpdir = tempfile.mkdtemp(prefix="at01r4_leak_")
    name = "sintetico_pc02.wav"
    t = np.arange(cand.SYNTH_FRAMES, dtype=np.float64) / float(cand.SYNTH_SR)
    data = np.stack(
        [
            0.25 * np.sin(2.0 * np.pi * 220.0 * t),
            0.20 * np.sin(2.0 * np.pi * 330.0 * t),
        ][: cand.SYNTH_CHANNELS],
        axis=1,
    )
    sf.write(os.path.join(tmpdir, name), data, cand.SYNTH_SR, subtype="PCM_16")

    real_snd = sf._snd
    real_flush = sf.SoundFile.flush
    dir_fd = os.open(tmpdir, os.O_RDONLY | os.O_DIRECTORY)
    states = {}
    close_calls = 0
    policy = None
    flush_calls = 0

    def once():
        nonlocal policy, flush_calls
        anchor = cand.InputAnchorProbe(dir_fd, name)
        anchor.open_and_seal()
        reader = cand.B2ReopenVerifiedReader(sf, anchor).open()
        proxy = InjectFail(real_snd, args.mode)
        counter = {"n": 0}

        def flaky_flush(self):
            counter["n"] += 1
            if counter["n"] >= args.fail_flush_call:
                raise RuntimeError(
                    f"flush simulado (llamada {counter['n']}) antes de sf_close"
                )
            return real_flush(self)

        sf._snd = proxy
        if args.mode == "class_flush_fail":
            sf.SoundFile.flush = flaky_flush
        try:
            state = reader.close()
        finally:
            sf.SoundFile.flush = real_flush
            sf._snd = real_snd
        anchor.close()
        flush_calls += counter["n"]
        native = getattr(reader, "native_release", None) or {}
        policy = native.get("policy")
        return state, proxy.sf_close_calls

    try:
        base = libc.mallinfo2().uordblks
        for _ in range(args.iters):
            state, calls = once()
            states[state] = states.get(state, 0) + 1
            close_calls += calls
        gc.collect()
        after = libc.mallinfo2().uordblks
    finally:
        os.close(dir_fd)

    delta = after - base
    print(f"module            : {args.module}")
    print(f"probe_version     : {cand.PROBE_VERSION}")
    print(f"soundfile         : {sf.__version__} (libsndfile {sf.__libsndfile_version__})")
    print(f"mode              : {args.mode}")
    print(f"iterations        : {args.iters}")
    print(f"close states      : {states}")
    print(f"sf_close calls    : {close_calls}")
    print(f"flush calls/iter  : {flush_calls / max(1, args.iters):.2f}")
    print(f"last policy       : {policy}")
    print(f"heap delta        : {delta} bytes ({delta / args.iters:.1f} B/iter)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
