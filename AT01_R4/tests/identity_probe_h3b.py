#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
AT-01-R3 / H3-B — qué identifica realmente `(st_dev, st_ino)`.

Comprueba en el kernel de este contenedor:

1. dos `open()` independientes del MISMO archivo -> `(st_dev, st_ino)` idéntico,
   aunque las descripciones de archivo abiertas (OFD) son distintas;
2. `dup()` del mismo descriptor -> `(st_dev, st_ino)` idéntico y mismo OFD;
3. `kcmp(KCMP_FILE)` como único mecanismo de discriminación de OFD disponible en
   el kernel: se informa si está permitido o no en este entorno.

Conclusión que sostiene el análisis: la identidad de inodo NO identifica una
OFD y, por tanto, no puede usarse como prueba de propiedad de un descriptor.
"""

import ctypes
import os
import sys
import tempfile

SYS_KCMP = 312  # x86_64
KCMP_FILE = 0


def identity(fd):
    st = os.fstat(fd)
    return int(st.st_dev), int(st.st_ino)


def try_kcmp(fd1, fd2):
    """Intenta kcmp(KCMP_FILE, ...) contra el propio proceso."""
    try:
        libc = ctypes.CDLL(None, use_errno=True)
    except OSError as exc:  # pragma: no cover
        return {"available": False, "reason": f"libc: {exc}"}
    pid = os.getpid()
    ctypes.set_errno(0)
    rc = libc.syscall(
        ctypes.c_long(SYS_KCMP),
        ctypes.c_int(pid),
        ctypes.c_int(pid),
        ctypes.c_int(KCMP_FILE),
        ctypes.c_ulong(fd1),
        ctypes.c_ulong(fd2),
    )
    errno = ctypes.get_errno()
    return {
        "available": rc >= 0,
        "return": int(rc),
        "errno": errno,
        "errno_name": os.strerror(errno) if errno else None,
    }


def main():
    tmpdir = tempfile.mkdtemp(prefix="at01r4_ident_")
    path = os.path.join(tmpdir, "sintetico_pc02.wav")
    with open(path, "wb") as fh:
        fh.write(b"RIFF....WAVEfmt sintetico")
    other = os.path.join(tmpdir, "otro.bin")
    with open(other, "wb") as fh:
        fh.write(b"otro inodo")

    f1 = os.open(path, os.O_RDONLY)
    f2 = os.open(path, os.O_RDONLY)
    f3 = os.dup(f1)
    g1 = os.open(other, os.O_RDONLY)
    try:
        print("python            :", sys.version.split()[0])
        print("plataforma        :", sys.platform)
        print("archivo           :", path)
        print()
        print("identidad f1      :", identity(f1))
        print("identidad f2      :", identity(f2), "(otro open() del mismo archivo)")
        print("identidad f3=dup  :", identity(f3), "(dup de f1)")
        print("identidad g1      :", identity(g1), "(otro archivo)")
        print()
        print("¿(st_dev, st_ino) distingue f1 de f2?      ->", identity(f1) != identity(f2))
        print("¿(st_dev, st_ino) distingue f1 de dup(f1)? ->", identity(f1) != identity(f3))
        print("¿(st_dev, st_ino) distingue f1 de otro?    ->", identity(f1) != identity(g1))
        print()
        print("kcmp(KCMP_FILE, f1, f2):", try_kcmp(f1, f2))
        print("kcmp(KCMP_FILE, f1, f3):", try_kcmp(f1, f3))
        print("kcmp(KCMP_FILE, f1, g1):", try_kcmp(f1, g1))
        print()
        print(
            "Lectura: la identidad de inodo sólo separa archivos distintos. "
            "No distingue OFDs del mismo inodo ni confirma propiedad."
        )
    finally:
        for fd in (f1, f2, f3, g1):
            try:
                os.close(fd)
            except OSError:
                pass


if __name__ == "__main__":
    raise SystemExit(main())
