#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
AT-01-R4 — ¿cuántas veces se ejecuta `flush()` en un cierre normal?

Mide, con libsndfile real, cuántas llamadas a `sf_write_sync` (la operación que
`SoundFile.flush()` ejecuta) produce un `close()` del lector B2:

- candidata AT-01-R3: flush preventivo + flush interno de `SoundFile.close()`
- candidata AT-01-R4: sólo el flush interno

Sirve como evidencia directa del “doble flush” que motiva AT-01-R4.
"""

import importlib.util
import os
import sys
import tempfile

import numpy as np
import soundfile as sf


def load_module(path):
    spec = importlib.util.spec_from_file_location("flush_candidate", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class CountingSpy:
    def __init__(self, real):
        self._real = real
        self.sf_write_sync_calls = 0
        self.sf_close_calls = 0

    def sf_write_sync(self, *args):
        self.sf_write_sync_calls += 1
        return self._real.sf_write_sync(*args)

    def sf_close(self, *args):
        self.sf_close_calls += 1
        return self._real.sf_close(*args)

    def __getattr__(self, name):
        return getattr(self._real, name)


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    for path in argv:
        cand = load_module(path)
        tmpdir = tempfile.mkdtemp(prefix="at01r4_flush_")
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
        dir_fd = os.open(tmpdir, os.O_RDONLY | os.O_DIRECTORY)
        anchor = cand.InputAnchorProbe(dir_fd, name)
        anchor.open_and_seal()
        reader = cand.B2ReopenVerifiedReader(sf, anchor).open()
        spy = CountingSpy(sf._snd)
        sf._snd = spy
        try:
            state = reader.close()
        finally:
            sf._snd = spy._real
            anchor.close()
            os.close(dir_fd)
        native = getattr(reader, "native_release", None) or {}
        print(f"module            : {path}")
        print(f"probe_version     : {cand.PROBE_VERSION}")
        print(f"soundfile         : {sf.__version__} (libsndfile {sf.__libsndfile_version__})")
        print(f"close state       : {state}")
        print(f"flush (sf_write_sync) calls en un cierre: {spy.sf_write_sync_calls}")
        print(f"sf_close calls    : {spy.sf_close_calls}")
        print(f"policy            : {native.get('policy')}")
        print()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
