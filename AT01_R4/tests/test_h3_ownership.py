# -*- coding: utf-8 -*-
"""AT-01-R2 / H3 — propiedad y cierre del descriptor `fd_r` (y del ancla).

Regresión ejecutada contra la candidata AT-01-R4; los 10 casos se conservan y
sólo se ajusta el campo de evidencia que AT-01-R4 renombra (ver R2-H3-09).

Los casos se conservan sin cambios salvo R2-H3-09, cuyo estado esperado cambia
en AT-01-R3 porque el handle nativo deja de quedar sin liberar.
"""

import os
import unittest

import common_at01_r4 as C

CASE_META = {
    "test_h3_01_libsndfile_does_not_close_fd_r_with_closefd_false": {
        "case": "R2-H3-01",
        "evidence": "REAL_LIBSNDFILE (kernel)",
        "requirement": "Determinar quién posee fd_r y qué significa closefd",
    },
    "test_h3_02_sf_close_failure_still_closes_fd_r": {
        "case": "R2-H3-02",
        "evidence": "REAL_LIBSNDFILE + inyección (hallazgo F1)",
        "requirement": "Prueba 5/6: fallo de sf_obj.close() no filtra el descriptor",
    },
    "test_h3_03_no_double_close": {
        "case": "R2-H3-03",
        "evidence": "REAL_LIBSNDFILE + seam _os_close",
        "requirement": "Prueba 7: ausencia de doble cierre",
    },
    "test_h3_04_refuses_to_close_recycled_descriptor": {
        "case": "R2-H3-04",
        "evidence": "REAL_LIBSNDFILE + dup2 (kernel)",
        "requirement": "Prueba 8: no cerrar un descriptor ajeno o reutilizado",
    },
    "test_h3_05_externally_closed_fd_is_not_closed_twice": {
        "case": "R2-H3-05",
        "evidence": "REAL_LIBSNDFILE (EBADF)",
        "requirement": "Prueba 6: verificación del descriptor tras cada ruta",
    },
    "test_h3_06_open_failure_rollback_frees_fd": {
        "case": "R2-H3-06",
        "evidence": "REAL_LIBSNDFILE + inyección",
        "requirement": "Prueba 4: fallo de apertura de SoundFile libera el fd",
    },
    "test_h3_07_canonical_five_states_only": {
        "case": "R2-H3-07",
        "evidence": "ESTÁTICO + REAL_LIBSNDFILE",
        "requirement": "Estados canónicos: sin sexto estado, sin CLOSED falso",
    },
    "test_h3_10_rollback_closes_fresh_fd_without_identity_seal": {
        "case": "R2-H3-10",
        "evidence": "REAL_LIBSNDFILE + seam _os_fstat (fallo inmediato)",
        "requirement": "Prueba 4: el rollback no deja descriptores sin sello",
    },
    "test_h3_09_handle_is_neutralized_before_fd_release": {
        "case": "R2-H3-09",
        "evidence": "REAL_LIBSNDFILE + inyección (fallo antes de desvincular)",
        "requirement": (
            "Prevención de uso de un descriptor ya cerrado por libsndfile "
            "(AT-01-R3: además libera el SNDFILE* una sola vez)"
        ),
    },
    "test_h3_08_anchor_refuses_close_on_identity_mismatch": {
        "case": "R2-H3-08",
        "evidence": "REAL_LIBSNDFILE + seam _os_fstat",
        "requirement": "Política de propiedad también para el ancla",
    },
}


@unittest.skipUnless(C.HAVE_REAL_STACK, "requiere cffi + numpy + soundfile")
class TestH3Ownership(unittest.TestCase):
    def test_h3_01_libsndfile_does_not_close_fd_r_with_closefd_false(self):
        with C.synthetic_workspace() as info:
            anchor = C.make_anchor(info)
            reader = C.CAND.B2ReopenVerifiedReader(C.sf, anchor).open()
            fd_r = reader.fd_r
            try:
                self.assertEqual(reader.fd_policy, "POSEIDO_POR_PYTHON_NO_TRANSFERIDO")
                # cerramos SÓLO SoundFile: si libsndfile respetara closefd=False,
                # el descriptor debe seguir abierto (propiedad en Python)
                reader.sf_obj.close()
                self.assertTrue(
                    C.fd_is_open(fd_r),
                    "libsndfile cerró un descriptor que no le pertenecía",
                )
            finally:
                st = reader.close()
                self.assertEqual(st, C.CAND.ST_CLOSED_CONFIRMED)
                self.assertEqual(anchor.close(), C.CAND.ST_CLOSED_CONFIRMED)
            self.assertFalse(C.fd_is_open(fd_r))

    def test_h3_02_sf_close_failure_still_closes_fd_r(self):
        def raising_close(self):
            if self._file is None:
                return
            self._file = None
            raise RuntimeError("sf_close falló (simulado)")

        with C.synthetic_workspace() as info:
            anchor = C.make_anchor(info)
            reader = C.CAND.B2ReopenVerifiedReader(C.sf, anchor).open()
            fd_r = reader.fd_r
            try:
                with C.patch_attr(C.sf.SoundFile, "close", raising_close):
                    st = reader.close()
            finally:
                anchor.close()
            self.assertEqual(st, C.CAND.ST_CLOSE_ATTEMPTED_UNCONFIRMED)
            self.assertFalse(C.fd_is_open(fd_r), "el descriptor quedó abierto (H3-F1)")
            self.assertTrue(any("sf_obj.close()" in e for e in reader.close_errors))
            self.assertEqual(reader.fd_policy, "CIERRE_NO_CONFIRMADO")

    def test_h3_03_no_double_close(self):
        calls = []
        real_close = os.close

        def counting_close(fd):
            calls.append(fd)
            return real_close(fd)

        with C.synthetic_workspace() as info:
            anchor = C.make_anchor(info)
            reader = C.CAND.B2ReopenVerifiedReader(C.sf, anchor).open()
            fd_r = reader.fd_r
            try:
                with C.patch_attr(C.CAND, "_os_close", counting_close):
                    st1 = reader.close()
                    st2 = reader.close()
                    st3 = reader.close()
            finally:
                anchor.close()
            self.assertEqual(st1, C.CAND.ST_CLOSED_CONFIRMED)
            self.assertEqual(st2, st1)
            self.assertEqual(st3, st1)
            self.assertEqual(calls.count(fd_r), 1, "doble cierre del mismo descriptor")
            self.assertEqual(len(calls), 1)

    def test_h3_04_refuses_to_close_recycled_descriptor(self):
        with C.synthetic_workspace() as info:
            anchor = C.make_anchor(info)
            reader = C.CAND.B2ReopenVerifiedReader(C.sf, anchor).open()
            victim = reader.fd_r
            other_path = os.path.join(info["tmpdir"], "otro_archivo.bin")
            with open(other_path, "wb") as fh:
                fh.write(b"AT01R2" * 8)
            fd_other = os.open(other_path, os.O_RDONLY)
            os.dup2(fd_other, victim)  # el número de fd_r ahora apunta a otro inodo
            os.close(fd_other)
            try:
                st = reader.close()
                self.assertEqual(st, C.CAND.ST_CLOSE_ATTEMPTED_UNCONFIRMED)
                self.assertTrue(
                    C.fd_is_open(victim),
                    "se cerró un descriptor ajeno/reutilizado",
                )
                self.assertIn("identidad_divergente", reader.fd_close_info["policy"])
            finally:
                anchor.close()
                try:
                    os.close(victim)
                except OSError:
                    pass

    def test_h3_05_externally_closed_fd_is_not_closed_twice(self):
        with C.synthetic_workspace() as info:
            anchor = C.make_anchor(info)
            reader = C.CAND.B2ReopenVerifiedReader(C.sf, anchor).open()
            fd_r = reader.fd_r
            reader.sf_obj.close()
            os.close(fd_r)  # un tercero (o libsndfile) lo cerró antes
            try:
                st = reader.close()
                self.assertEqual(st, C.CAND.ST_CLOSE_ATTEMPTED_UNCONFIRMED)
                self.assertEqual(reader.fd_close_info["policy"], "fstat_previo_fallido")
                self.assertTrue(any("fstat previo" in e for e in reader.close_errors))
            finally:
                anchor.close()

    def test_h3_06_open_failure_rollback_frees_fd(self):
        def raising_soundfile(*_a, **_k):
            raise ValueError("SoundFile no pudo abrir (simulado)")

        with C.synthetic_workspace() as info:
            anchor = C.make_anchor(info)
            before = C.open_fd_count()
            reader = C.CAND.B2ReopenVerifiedReader(C.sf, anchor)
            try:
                with C.patch_attr(C.sf, "SoundFile", raising_soundfile):
                    with self.assertRaises(ValueError):
                        reader.open()
                self.assertIsNone(reader.fd_r)
                self.assertEqual(reader.lifecycle_state, C.CAND.ST_NOT_ENTERED)
                self.assertEqual(reader.fd_close_info["policy"], "close_confirmado")
                if before is not None:
                    self.assertEqual(
                        C.open_fd_count(), before, "fuga de descriptor tras rollback"
                    )
            finally:
                anchor.close()

    def test_h3_07_canonical_five_states_only(self):
        canonical = {
            C.CAND.ST_NOT_ENTERED,
            C.CAND.ST_OPEN_OWNED,
            C.CAND.ST_CLOSE_DISPATCHED,
            C.CAND.ST_CLOSED_CONFIRMED,
            C.CAND.ST_CLOSE_ATTEMPTED_UNCONFIRMED,
        }
        self.assertEqual(len(canonical), 5)
        with C.synthetic_workspace() as info:
            anchor = C.make_anchor(info)
            reader = C.CAND.B2ReopenVerifiedReader(C.sf, anchor)
            self.assertEqual(reader.lifecycle_state, C.CAND.ST_NOT_ENTERED)
            self.assertEqual(reader.close(), C.CAND.ST_NOT_ENTERED)
            reader.open()
            self.assertEqual(reader.lifecycle_state, C.CAND.ST_OPEN_OWNED)
            st = reader.close()
            self.assertIn(st, {C.CAND.ST_CLOSED_CONFIRMED,
                              C.CAND.ST_CLOSE_ATTEMPTED_UNCONFIRMED})
            self.assertNotEqual(st, C.CAND.ST_CLOSE_DISPATCHED)
            anchor.close()

    def test_h3_08_anchor_refuses_close_on_identity_mismatch(self):
        class ForeignStat:
            st_dev = 424242
            st_ino = 999999
            st_mode = 0o100000

        with C.synthetic_workspace() as info:
            anchor = C.make_anchor(info)
            fd_anchor = anchor.fd
            real_fstat = C.CAND._os_fstat
            try:
                C.CAND._os_fstat = lambda _fd: ForeignStat()
                st = anchor.close()
            finally:
                C.CAND._os_fstat = real_fstat
            self.assertEqual(st, C.CAND.ST_CLOSE_ATTEMPTED_UNCONFIRMED)
            self.assertTrue(C.fd_is_open(fd_anchor))
            self.assertEqual(anchor.fd_close_info["policy"], "identidad_divergente")
            self.assertEqual(anchor.close(), C.CAND.ST_CLOSE_ATTEMPTED_UNCONFIRMED)
            try:
                os.close(fd_anchor)
            except OSError:
                pass


    def test_h3_10_rollback_closes_fresh_fd_without_identity_seal(self):
        captured = []
        real_fstat = C.CAND._os_fstat

        def failing_fstat(fd):
            # sólo falla para el descriptor que abrirá B2 (no para el ancla)
            if captured and fd == captured[0]:
                raise OSError(5, "fstat simulado tras os.open")
            return real_fstat(fd)

        real_open = os.open

        def tracking_open(*args, **kwargs):
            fd = real_open(*args, **kwargs)
            if str(args[0] if args else kwargs.get("path", "")).endswith(
                "sintetico_pc02.wav"
            ):
                captured.append(fd)
            return fd

        with C.synthetic_workspace() as info:
            anchor = C.make_anchor(info)
            before = C.open_fd_count()
            reader = C.CAND.B2ReopenVerifiedReader(C.sf, anchor)
            try:
                with C.patch_attr(C.CAND, "_os_fstat", failing_fstat):
                    with C.patch_attr(os, "open", tracking_open):
                        with self.assertRaises(OSError):
                            reader.open()
                self.assertIsNone(reader.fd_r)
                self.assertEqual(reader.lifecycle_state, C.CAND.ST_NOT_ENTERED)
                self.assertEqual(
                    reader.fd_close_info["policy"],
                    "cierre_de_descriptor_recien_abierto",
                )
                if before is not None:
                    self.assertEqual(
                        C.open_fd_count(), before, "fuga en rollback sin sello"
                    )
            finally:
                anchor.close()

    def test_h3_09_handle_is_neutralized_before_fd_release(self):
        """AT-01-R3: un fallo en `flush()` ya no deja el `SNDFILE*` sin liberar.

        `SoundFile.close()` hace `flush()` antes de `sf_close`; si `flush()`
        falla, soundfile propaga sin liberar el handle. La candidata R3 verifica
        el flujo por su cuenta y libera el handle una sola vez, y sólo después
        libera el descriptor. El caso "fallo no atribuible" (posible doble
        liberación) se cubre aparte en `H3-A-03b`.
        """

        def raising_flush(self):
            raise RuntimeError("flush falló antes de sf_close (simulado)")

        with C.synthetic_workspace() as info:
            anchor = C.make_anchor(info)
            reader = C.CAND.B2ReopenVerifiedReader(C.sf, anchor).open()
            sf_obj = reader.sf_obj
            fd_r = reader.fd_r
            spy = C.SndSpy(C.sf._snd)
            try:
                with C.patch_attr(C.sf.SoundFile, "flush", raising_flush):
                    with C.patch_attr(C.sf, "_snd", spy):
                        st = reader.close()
            finally:
                anchor.close()
            self.assertEqual(st, C.CAND.ST_CLOSED_CONFIRMED)
            self.assertEqual(
                reader.native_release["policy"], "sf_close_por_propietario_python"
            )
            self.assertEqual(reader.native_release["rc"], 0)
            # AT-01-R4: el campo `pre_flush_ok` desaparece (no hay flush preventivo);
            # la atribución se hace sobre el único flush interno.
            self.assertEqual(reader.native_release["flush_outcome"], "exception")
            self.assertEqual(spy.sf_close_calls, 1)
            self.assertFalse(C.fd_is_open(fd_r))
            # el handle quedó neutralizado: `__del__` no volverá a usar el fd
            self.assertIsNone(getattr(sf_obj, "_file", None))
            self.assertTrue(sf_obj.closed)
            self.assertTrue(reader.retired_handle_neutralized)
            # cerrar de nuevo el objeto ya neutralizado no produce efecto alguno
            sf_obj.close()
            self.assertEqual(spy.sf_close_calls, 1)

if __name__ == "__main__":
    unittest.main(verbosity=2)
