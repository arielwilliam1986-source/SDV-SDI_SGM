# -*- coding: utf-8 -*-
"""
Reproducción de los tres defectos SOBRE LA FUENTE CONGELADA (sólo lectura).

No modifica el archivo congelado, no llama a `main()` y no toca Android/Termux.
Cada bloque imprime evidencia de kernel (`os.fstat`) y el resultado observable.

    python3 -B AT01_R3/tests/reproduce_frozen_defects.py
"""

import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import common_at01_r3 as C

FROZEN = C.load_module("frozen_pc02", C.FROZEN_PATH)


class _FFIConstShim:
    """
    Doble DECLARADO de `soundfile._ffi` (equivalente al `SF_B1` de AT-01/HyperAI).

    Reescribe únicamente la forma prefija `const void *` por `void *` (ABI
    idéntica) para poder ejercitar la lógica H2 de la fuente congelada, que de
    otro modo no llega a abrir B1 por el defecto H1. No es evidencia nativa.
    """

    def __init__(self, real):
        self._real = real

    def callback(self, cdecl, fn=None):
        if "const void *" in cdecl:
            cdecl = cdecl.replace("const void *", "void *")
        if fn is None:
            return self._real.callback(cdecl)
        return self._real.callback(cdecl, fn)

    def __getattr__(self, name):
        return getattr(self._real, name)


class _SFShim:
    def __init__(self, real):
        self._real = real
        self._ffi = _FFIConstShim(real._ffi)
        self._snd = real._snd

    def __getattr__(self, name):
        return getattr(self._real, name)


def emit(title, payload):
    print("\n=== %s ===" % title)
    print(json.dumps(payload, indent=2, ensure_ascii=False, default=str))


def defect_h1():
    with C.synthetic_workspace() as info:
        res = FROZEN._evaluate_b1_independent(
            C.sf, C.np, info["dir_fd"], info["name"], info["ref"], info["ref_diag"]
        )
    emit(
        "H1 — B1 de la fuente congelada frente a soundfile real",
        {
            "probe_version": FROZEN.PROBE_VERSION,
            "status": res["status"],
            "failure_category": res["failure_category"],
            "phases": res["phases"],
            "detail": res["detail"],
            "conclusion": (
                "B1 no llega a abrir con libsndfile real: la declaración en línea "
                "`const void *` es rechazada por el parser de cffi en modo API."
            ),
        },
    )


def defect_h3_fd_leak():
    def raising_close(self):
        if self._file is None:
            return
        self._file = None
        raise RuntimeError("sf_close falló (simulado)")

    with C.synthetic_workspace() as info:
        anchor = FROZEN.InputAnchorProbe(info["dir_fd"], info["name"])
        anchor.open_and_seal()
        reader = FROZEN.B2ReopenVerifiedReader(C.sf, anchor).open()
        fd_r = reader.fd_r
        try:
            with C.patch_attr(C.sf.SoundFile, "close", raising_close):
                st = reader.close()
        finally:
            anchor.close()
        leaked = C.fd_is_open(fd_r)
        if leaked:
            try:
                os.close(fd_r)
            except OSError:
                pass
    emit(
        "H3-F1 — fuga de fd_r cuando sf_obj.close() falla",
        {
            "close_state": st,
            "fd_r_leaked_after_close": leaked,
            "conclusion": (
                "Con `closefd=False` el descriptor sigue siendo propiedad de "
                "Python; la fuente congelada retorna sin cerrarlo."
            ),
        },
    )


def _run_frozen_b1_with_interruption(exc):
    """Ejecuta B1 congelado con el doble declarado y devuelve (propagó, resultado)."""
    shim = _SFShim(C.sf)
    with C.synthetic_workspace() as info:
        try:
            with C.patch_pread_inside_callbacks(lambda: exc):
                res = FROZEN._evaluate_b1_independent(
                    shim,
                    C.np,
                    info["dir_fd"],
                    info["name"],
                    info["ref"],
                    info["ref_diag"],
                )
            return False, res
        except BaseException as raised:  # noqa: BLE001 - se clasifica explícitamente
            return True, raised


def defect_h2_systemexit():
    se_propagated, se_res = _run_frozen_b1_with_interruption(SystemExit(5))
    ki_propagated, ki_res = _run_frozen_b1_with_interruption(KeyboardInterrupt("ki"))
    emit(
        "H2-F2 — SystemExit y KeyboardInterrupt dentro de un callback SF_VIRTUAL_IO",
        {
            "double_declaration": "SF_B1: _ffi.callback reescribe `const void *` -> `void *`",
            "systemexit_propagated": se_propagated,
            "systemexit_evaluator_returned": not se_propagated,
            "systemexit_status": None if se_propagated else se_res["status"],
            "systemexit_failure_category": None if se_propagated else se_res["failure_category"],
            "systemexit_detail": None if se_propagated else se_res["detail"],
            "keyboardinterrupt_propagated": ki_propagated,
            "keyboardinterrupt_type": None if not ki_propagated else type(ki_res).__name__,
            "conclusion": (
                "Asimetría confirmada: KeyboardInterrupt se propaga, SystemExit se "
                "convierte en error de lectura ordinario (FAIL/read) y no se propaga."
            ),
        },
    )


def main():
    emit(
        "Entorno",
        {
            "frozen": os.path.relpath(C.FROZEN_PATH, C.REPO_ROOT),
            "frozen_sha256": C.sha256_file(C.FROZEN_PATH),
            "frozen_sha256_expected": C.FROZEN_SHA256,
            "sha256_matches": C.sha256_file(C.FROZEN_PATH) == C.FROZEN_SHA256,
            "env": C.env_summary(),
        },
    )
    if not C.HAVE_REAL_STACK:
        emit("NOT_RUN", {"reason": "requiere cffi + numpy + soundfile"})
        return 2
    defect_h1()
    defect_h3_fd_leak()
    defect_h2_systemexit()
    return 0


if __name__ == "__main__":
    sys.exit(main())
