#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
AT-01-R3 / H3-A — inspección del código instalado de `SoundFile.close()`.

Registra, para el entorno donde se ejecute, el cuerpo exacto de `close()`,
`__del__`, `flush()` y la propiedad `closed` de `soundfile.SoundFile`. Es la
evidencia `DOCUMENTED_FACT` que sostiene la política R3:

    flush() -> sf_close(self._file) -> self._file = None -> _error_check(err)

No abre audio, no ejecuta la sonda y no escribe bytecode.
"""

import inspect
import sys


def main():
    import soundfile as sf

    print("python           :", sys.version.split()[0])
    print("soundfile        :", sf.__version__)
    print("libsndfile       :", sf.__libsndfile_version__)
    print("soundfile.py     :", sf.__file__)
    print()
    for name in ("close", "__del__", "flush", "closed"):
        try:
            src = inspect.getsource(getattr(sf.SoundFile, name))
        except (TypeError, OSError) as exc:  # propiedades implementadas en C
            src = f"<no inspeccionable: {type(exc).__name__}: {exc}>\n"
        print(f"----- SoundFile.{name} -----")
        print(src.rstrip())
        print()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
