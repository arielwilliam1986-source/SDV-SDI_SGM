# -*- coding: utf-8 -*-
"""
AT-01-R4 — doble flush y atribución del cierre nativo H3-A.

Casos exigidos por la misión AT-01-R4:

- R4-A01 cierre normal (un solo flush, `sf_close` rc 0, una sola liberación)
- R4-A02 fallo del flush en el binding (`sf_write_sync`) antes de `sf_close`
- R4-A03 fallo del flush interno de `SoundFile.close()` (atribución en R4)
- R4-A04 `sf_close` devuelve error: sin segunda liberación
- R4-A05 interrupción (`KeyboardInterrupt` / `SystemExit`) durante el flush
- R4-A06 interrupción durante `sf_close`: no se infiere el estado del handle
- R4-A07 `__del__` posterior a cada ruta de cierre
- R4-A08 idempotencia de `close()`

Evidencia: `SndSpy` **delega** en el binding real (libsndfile real vía soundfile
real); sólo la función forzada falla. Ningún fake se presenta como evidencia
nativa. `sf_obj.closed` no se usa como prueba de liberación: se exige la política
registrada en `reader.native_release`.
"""

import os
import unittest

import common_at01_r6 as C

CASE_META = {
    "test_r4_a01_normal_close_single_flush_single_release": {
        "case": "R4-A01",
        "evidence": "REAL_LIBSNDFILE + REAL_SOUNDFILE + SndSpy (conteo de flush y sf_close)",
        "requirement": "Cierre normal: un solo flush, sf_close rc 0, una sola liberación",
    },
    "test_r4_a02_binding_flush_failure_is_attributed": {
        "case": "R4-A02",
        "evidence": "REAL_LIBSNDFILE + inyección en sf_write_sync",
        "requirement": "Fallo del flush antes de sf_close: liberación propia única",
    },
    "test_r4_a03_internal_flush_failure_is_attributed": {
        "case": "R4-A03",
        "evidence": "REAL_LIBSNDFILE + SoundFile.flush que lanza (fallo interno)",
        "requirement": "El fallo del segundo flush se distingue y no deja el handle abandonado",
    },
    "test_r4_a04_sf_close_error_is_not_retried": {
        "case": "R4-A04",
        "evidence": "REAL_LIBSNDFILE + sf_close que devuelve error tras liberar",
        "requirement": "Fallo dentro de sf_close: sin segunda liberación",
    },
    "test_r4_a05a_keyboardinterrupt_during_flush": {
        "case": "R4-A05a",
        "evidence": "injección de KeyboardInterrupt en el flush",
        "requirement": "Interrupción durante el flush: identidad preservada y sin doble liberación",
    },
    "test_r4_a05b_systemexit_during_flush": {
        "case": "R4-A05b",
        "evidence": "injección de SystemExit en el flush",
        "requirement": "Interrupción durante el flush: identidad preservada y sin doble liberación",
    },
    "test_r4_a06a_keyboardinterrupt_during_sf_close": {
        "case": "R4-A06a",
        "evidence": "injección de KeyboardInterrupt en sf_close",
        "requirement": "Interrupción en sf_close: no se infiere liberación ni vida del handle",
    },
    "test_r4_a06b_systemexit_during_sf_close": {
        "case": "R4-A06b",
        "evidence": "injección de SystemExit en sf_close",
        "requirement": "Interrupción en sf_close: no se infiere liberación ni vida del handle",
    },
    "test_r4_a07_destructor_after_each_route": {
        "case": "R4-A07",
        "evidence": "REAL_LIBSNDFILE + __del__/close() tras cada ruta",
        "requirement": "El destructor no reutiliza un handle liberado ni duplica la liberación",
    },
    "test_r4_a08_repeated_close_is_idempotent": {
        "case": "R4-A08",
        "evidence": "REAL_LIBSNDFILE + cinco close() consecutivos",
        "requirement": "Idempotencia: sin repetir sf_close ni el cierre del descriptor",
    },
}


@unittest.skipUnless(C.HAVE_REAL_STACK, "requiere cffi + numpy + soundfile")
class TestR4DoubleFlush(unittest.TestCase):
    # ------------------------------------------------------------------ helpers
    def _open(self, info):
        anchor = C.make_anchor(info)
        return anchor, C.CAND.B2ReopenVerifiedReader(C.sf, anchor).open()

    # ------------------------------------------------------------------ casos
    def test_r4_a01_normal_close_single_flush_single_release(self):
        with C.synthetic_workspace() as info:
            anchor, reader = self._open(info)
            sf_obj = reader.sf_obj
            fd_r = reader.fd_r
            spy = C.SndSpy(C.sf._snd)
            try:
                with C.patch_attr(C.sf, "_snd", spy):
                    st = reader.close()
            finally:
                anchor.close()

            native = reader.native_release
            self.assertEqual(st, C.CAND.ST_CLOSED_CONFIRMED)
            self.assertEqual(native["policy"], "sf_close_por_soundfile")
            self.assertTrue(native["close_returned"])
            self.assertTrue(native["flush_called"])
            self.assertEqual(native["flush_outcome"], "ok")
            self.assertEqual(native["instrumentation"], "instancia_flush")
            self.assertTrue(native["instrumentation_restored"])
            self.assertEqual(spy.sf_write_sync_calls, 1, "se ejecutó más de un flush")
            self.assertEqual(spy.sf_close_calls, 1, "sf_close no se despachó una sola vez")
            self.assertEqual(reader.native_close_calls, 0)
            self.assertIsNone(C.native_handle(sf_obj))
            self.assertFalse(C.fd_is_open(fd_r))

    def test_r4_a02_binding_flush_failure_is_attributed(self):
        with C.synthetic_workspace() as info:
            anchor, reader = self._open(info)
            sf_obj = reader.sf_obj
            fd_r = reader.fd_r
            spy = C.SndSpy(
                C.sf._snd, on_write_sync=RuntimeError("flush simulado en el binding")
            )
            try:
                with C.patch_attr(C.sf, "_snd", spy):
                    st = reader.close()
            finally:
                anchor.close()

            native = reader.native_release
            self.assertEqual(st, C.CAND.ST_CLOSED_CONFIRMED)
            self.assertEqual(native["policy"], "sf_close_por_propietario_python")
            self.assertEqual(native["rc"], 0)
            self.assertTrue(native["by_us"])
            self.assertTrue(native["flush_called"])
            self.assertEqual(native["flush_outcome"], "exception")
            self.assertEqual(native["handle_after"], "same")
            self.assertEqual(spy.sf_write_sync_calls, 1)
            self.assertEqual(spy.sf_close_calls, 1, "liberación propia duplicada")
            self.assertEqual(reader.native_close_calls, 1)
            self.assertIsNone(C.native_handle(sf_obj))
            self.assertFalse(C.fd_is_open(fd_r))

    def test_r4_a03_internal_flush_failure_is_attributed(self):
        # El caso que en R3 quedaba ambiguo: el flush interno de close() falla
        # después de que un flush preventivo hubiera funcionado. En R4 no hay
        # flush preventivo y el único flush se observa: el fallo se atribuye a la
        # etapa anterior a sf_close y el handle se libera una sola vez.
        def raising_flush(self):
            raise RuntimeError("flush interno simulado")

        with C.synthetic_workspace() as info:
            anchor, reader = self._open(info)
            sf_obj = reader.sf_obj
            fd_r = reader.fd_r
            spy = C.SndSpy(C.sf._snd)
            try:
                with C.patch_attr(C.sf.SoundFile, "flush", raising_flush):
                    with C.patch_attr(C.sf, "_snd", spy):
                        st = reader.close()
            finally:
                anchor.close()

            native = reader.native_release
            self.assertEqual(st, C.CAND.ST_CLOSED_CONFIRMED)
            self.assertEqual(native["policy"], "sf_close_por_propietario_python")
            self.assertEqual(native["rc"], 0)
            self.assertTrue(native["flush_called"])
            self.assertEqual(native["flush_outcome"], "exception")
            self.assertFalse(native["close_returned"])
            self.assertEqual(native["handle_after"], "same")
            self.assertEqual(spy.sf_write_sync_calls, 0, "el flush nunca llegó al binding")
            self.assertEqual(spy.sf_close_calls, 1)
            self.assertTrue(native["instrumentation_restored"])
            self.assertIsNone(C.native_handle(sf_obj))
            self.assertFalse(C.fd_is_open(fd_r))

    def test_r4_a04_sf_close_error_is_not_retried(self):
        with C.synthetic_workspace() as info:
            anchor, reader = self._open(info)
            fd_r = reader.fd_r
            spy = C.SndSpy(C.sf._snd, close_result=1)
            try:
                with C.patch_attr(C.sf, "_snd", spy):
                    st = reader.close()
            finally:
                anchor.close()

            native = reader.native_release
            self.assertEqual(spy.sf_close_calls, 1, "no debe repetirse sf_close")
            self.assertEqual(
                native["policy"], "sf_close_despachado_por_soundfile_sin_confirmar"
            )
            self.assertEqual(native["flush_outcome"], "ok")
            self.assertEqual(native["handle_after"], "none")
            self.assertFalse(native["by_us"])
            self.assertFalse(C.CAND._native_release_confirmed(native))
            self.assertEqual(st, C.CAND.ST_CLOSE_ATTEMPTED_UNCONFIRMED)
            self.assertFalse(C.fd_is_open(fd_r))

    def _interrupt_during_flush(self, exc):
        def raising_flush(self):
            raise exc

        with C.synthetic_workspace() as info:
            anchor, reader = self._open(info)
            fd_r = reader.fd_r
            spy = C.SndSpy(C.sf._snd)
            try:
                with C.patch_attr(C.sf.SoundFile, "flush", raising_flush):
                    with C.patch_attr(C.sf, "_snd", spy):
                        st = reader.close()
                        sink, base_errors = [], []
                        C.CAND._safe_close_handle(reader, "b2_fd_r", sink, base_errors)
            finally:
                anchor.close()

            native = reader.native_release
            self.assertEqual(native["flush_outcome"], "base_exception")
            self.assertEqual(native["policy"], "sf_close_por_propietario_python")
            self.assertEqual(native["rc"], 0)
            self.assertEqual(spy.sf_close_calls, 1, "doble liberación tras la interrupción")
            self.assertEqual(st, C.CAND.ST_CLOSE_ATTEMPTED_UNCONFIRMED)
            self.assertFalse(C.fd_is_open(fd_r), "la interrupción dejó el fd abierto")
            # identidad de la excepción: el mismo objeto, sin sustitución
            self.assertIs(reader.close_pending_exc, exc)
            self.assertIsInstance(reader.close_pending_exc, type(exc))
            self.assertEqual(base_errors, [("b2_fd_r", exc)])
            self.assertIs(base_errors[0][1], exc)

    def test_r4_a05a_keyboardinterrupt_during_flush(self):
        self._interrupt_during_flush(KeyboardInterrupt("interrupción en flush"))

    def test_r4_a05b_systemexit_during_flush(self):
        self._interrupt_during_flush(SystemExit(7))

    def _interrupt_during_sf_close(self, exc):
        with C.synthetic_workspace() as info:
            anchor, reader = self._open(info)
            fd_r = reader.fd_r
            spy = C.SndSpy(C.sf._snd, close_raises=exc)
            try:
                with C.patch_attr(C.sf, "_snd", spy):
                    st = reader.close()
            finally:
                anchor.close()

            native = reader.native_release
            self.assertEqual(spy.sf_close_calls, 1, "no debe reintentarse sf_close")
            self.assertEqual(native["policy"], "sf_close_no_atribuible_sin_reintento")
            self.assertEqual(native["flush_outcome"], "ok")
            self.assertEqual(native["handle_after"], "same")
            self.assertFalse(native["by_us"])
            # NO se infiere ni liberación ni vida del handle
            self.assertFalse(C.CAND._native_release_confirmed(native))
            self.assertEqual(st, C.CAND.ST_CLOSE_ATTEMPTED_UNCONFIRMED)
            self.assertIs(reader.close_pending_exc, exc)
            self.assertFalse(C.fd_is_open(fd_r))

    def test_r4_a06a_keyboardinterrupt_during_sf_close(self):
        self._interrupt_during_sf_close(KeyboardInterrupt("interrupción en sf_close"))

    def test_r4_a06b_systemexit_during_sf_close(self):
        self._interrupt_during_sf_close(SystemExit(9))

    def test_r4_a07_destructor_after_each_route(self):
        routes = [
            ("normal", {}, False),
            (
                "flush_binding_fail",
                {"on_write_sync": RuntimeError("flush de binding simulado")},
                False,
            ),
            ("flush_internal_fail", {}, True),
            ("sf_close_error", {"close_result": 1}, False),
            ("sf_close_ambiguo", {"close_raises": RuntimeError("sf_close simulado")}, False),
        ]
        for label, spy_kwargs, class_flush_raise in routes:
            with C.synthetic_workspace() as info:
                anchor, reader = self._open(info)
                sf_obj = reader.sf_obj
                spy = C.SndSpy(C.sf._snd, **spy_kwargs)

                def raising_flush(self):
                    raise RuntimeError("flush interno simulado")

                try:
                    with C.patch_attr(C.sf, "_snd", spy):
                        if class_flush_raise:
                            with C.patch_attr(C.sf.SoundFile, "flush", raising_flush):
                                reader.close()
                        else:
                            reader.close()
                        calls_after = spy.sf_close_calls
                        flush_after = spy.sf_write_sync_calls
                        # El destructor y un cierre explícito posterior no deben
                        # volver a entrar en libsndfile.
                        sf_obj.__del__()
                        sf_obj.close()
                        self.assertEqual(
                            spy.sf_close_calls, calls_after, f"{label}: __del__ liberó de nuevo"
                        )
                        self.assertEqual(
                            spy.sf_write_sync_calls,
                            flush_after,
                            f"{label}: __del__ volvió a hacer flush",
                        )
                finally:
                    anchor.close()
                self.assertIsNone(C.native_handle(sf_obj), label)
                self.assertTrue(sf_obj.closed, label)

    def test_r4_a08_repeated_close_is_idempotent(self):
        with C.synthetic_workspace() as info:
            anchor, reader = self._open(info)
            spy = C.SndSpy(C.sf._snd)
            real_close = C.CAND._os_close
            closed_fds = []

            def tracking_close(fd):
                closed_fds.append(fd)
                return real_close(fd)

            try:
                with C.patch_attr(C.sf, "_snd", spy):
                    with C.patch_attr(C.CAND, "_os_close", tracking_close):
                        states = [reader.close() for _ in range(5)]
            finally:
                anchor.close()

            self.assertEqual(set(states), {C.CAND.ST_CLOSED_CONFIRMED})
            self.assertEqual(spy.sf_close_calls, 1, "sf_close se repitió")
            self.assertEqual(spy.sf_write_sync_calls, 1, "el flush se repitió")
            self.assertEqual(len(closed_fds), 1, "el descriptor se cerró más de una vez")
            self.assertEqual(reader.close_attempts, 1)


if __name__ == "__main__":
    unittest.main(verbosity=2)
