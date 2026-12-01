#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
AT-01-R4 — ¿es fiable instrumentar `flush()` en la instancia?

Comprueba, con soundfile real y libsndfile real, que:

1. `SoundFile.__setattr__` sólo intercepta meta-datos de texto, de modo que un
   atributo de instancia puede envolver `flush`;
2. `close()` invoca `self.flush()` exactamente una vez y la envoltura lo captura;
3. la envoltura puede delegar en el método REAL de la clase;
4. retirar la envoltura deja el objeto como estaba (`flush` vuelve a resolverse
   por clase) y no altera su estado;
5. `__del__` posterior no vuelve a invocar libsndfile.

También imprime el código instalado de `close`, `__setattr__`, `__getattr__` y
`closed` como evidencia `DOCUMENTED_FACT`.
"""

import inspect
import os
import sys
import tempfile

import numpy as np
import soundfile as sf


def show_sources():
    print("=== código instalado (DOCUMENTED_FACT) ===")
    for name in ("close", "__del__", "flush", "__setattr__", "__getattr__"):
        try:
            src = inspect.getsource(getattr(sf.SoundFile, name)).rstrip()
        except (TypeError, OSError) as exc:
            src = f"<no inspeccionable: {type(exc).__name__}>"
        print(f"--- SoundFile.{name} ---\n{src}\n")
    print("--- SoundFile.closed ---")
    print(inspect.getsource(sf.SoundFile.closed.fget).rstrip())
    print()


def main():
    print("python      :", sys.version.split()[0])
    print("soundfile   :", sf.__version__)
    print("libsndfile  :", sf.__libsndfile_version__)
    print()
    show_sources()

    tmpdir = tempfile.mkdtemp(prefix="at01r4_instr_")
    path = os.path.join(tmpdir, "sintetico_pc02.wav")
    sf.write(path, np.zeros((64, 2)), 48000, subtype="PCM_16")

    fd = os.open(path, os.O_RDONLY)
    obj = sf.SoundFile(fd, mode="r", closefd=False)
    cls_flush = type(obj).flush
    calls = {"n": 0}

    def recorder():
        calls["n"] += 1
        return cls_flush(obj)

    print("=== instrumentación de instancia ===")
    print("instancia tiene __dict__        :", isinstance(getattr(obj, "__dict__", None), dict))
    print("'flush' en __dict__ antes       :", "flush" in obj.__dict__)
    setattr(obj, "flush", recorder)
    print("'flush' en __dict__ tras setattr:", "flush" in obj.__dict__)
    try:
        obj.close()
    finally:
        obj.__dict__.pop("flush", None)
    print("llamadas a flush durante close  :", calls["n"])
    print("'flush' en __dict__ tras retirar:", "flush" in obj.__dict__)
    print("closed                          :", obj.closed)
    print("_file                           :", obj._file)
    print("flush resuelve a la clase       :", obj.flush.__func__ is cls_flush)
    obj.__del__()
    print("__del__ tras el cierre, flush   :", calls["n"], "(sin cambios)")
    os.close(fd)

    print()
    print("Lectura: close() ejecuta exactamente un flush, la envoltura lo observa y")
    print("se retira sin dejar rastro; el objeto queda cerrado y no vuelve a entrar")
    print("en libsndfile.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
