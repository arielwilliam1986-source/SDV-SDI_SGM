# -*- coding: utf-8 -*-
"""
AT-01-R3 — ciclo de vida del handle nativo (`SNDFILE*`) y límites de la
verificación de identidad del descriptor.

Regresión: estos 13 casos se ejecutan contra la candidata AT-01-R4 sin cambios
de expectativa, salvo el nombre del campo de evidencia del flush (`pre_flush_ok`
-> `flush_outcome`), que AT-01-R4 sustituye por la atribución instrumentada.

Casos exigidos por la misión AT-01-R3:

- H3-A-01 cierre normal y liberación
- H3-A-02 excepción antes de `sf_close`
- H3-A-03 excepción durante/después de `sf_close`
- H3-A-04 destrucción posterior al cierre
- H3-A-05 ausencia de doble liberación
- H3-B-01 reutilización del número de descriptor con OTRO inodo
- H3-B-02 reutilización del número de descriptor con el MISMO inodo
- H3-B-03 cierre externo concurrente (controlado)
- H3-B-04 segundo `close()` de la clase propietaria
- H3-B-05 ausencia de cierre de descriptor ajeno

Reglas de evidencia: `SndSpy` NO sustituye a libsndfile; sólo cuenta y, cuando
se le pide, inyecta un fallo en una función concreta. La liberación nativa no se
infiere de `SoundFile.closed`, sino de la política registrada en
`reader.native_release` (que soundfile haya despachado `sf_close` sin error, o
que esta clase lo haya despachado y haya recibido 0).
"""

import os
import unittest

import common_at01_r6 as C

CASE_META = {
    "test_r3_a01_normal_close_releases_native_handle": {
        "case": "H3-A-01",
        "evidence": "REAL_LIBSNDFILE + REAL_SOUNDFILE + SndSpy (conteo)",
        "requirement": "Cierre normal: sf_close se despacha una vez y libera el handle",
    },
    "test_r3_a02_exception_before_sf_close_is_compensated": {
        "case": "H3-A-02",
        "evidence": "REAL_LIBSNDFILE + inyección en sf_write_sync (flush interno)",
        "requirement": "Excepción antes de sf_close: liberación nativa única, sin fuga",
    },
    "test_r3_a03_exception_after_sf_close_is_not_retried": {
        "case": "H3-A-03",
        "evidence": "REAL_LIBSNDFILE + sf_close devuelve error (uso después de liberar)",
        "requirement": "Excepción durante/después de sf_close: no repetir la liberación",
    },
    "test_r3_a03b_unclassifiable_handle_is_not_released_blindly": {
        "case": "H3-A-03b",
        "evidence": "injección: el binding sf_close falla sin liberar",
        "requirement": "Fallo del binding: intento único, estado no confirmado, sin doble uso",
    },
    "test_r3_a04_no_native_action_after_close": {
        "case": "H3-A-04",
        "evidence": "REAL_LIBSNDFILE + REAL_SOUNDFILE + SndSpy (conteo)",
        "requirement": "Destrucción posterior: __del__ no vuelve a entrar en libsndfile",
    },
    "test_r3_a05_no_double_release": {
        "case": "H3-A-05",
        "evidence": "REAL_LIBSNDFILE + doble cierre (propio y de soundfile)",
        "requirement": "Ausencia de doble liberación del handle nativo",
    },
    "test_r3_a07_release_failure_never_leaks_the_descriptor": {
        "case": "H3-A-07",
        "evidence": "injección sobre _release_native_sndfile (fallo y BaseException)",
        "requirement": "La liberación nativa no puede impedir el cierre del descriptor",
    },
    "test_r3_a06_confirmation_requires_demonstrated_release": {
        "case": "H3-A-06",
        "evidence": "ESTÁTICO (función pura _native_release_confirmed)",
        "requirement": "CLOSED_CONFIRMED no se declara sin liberación nativa demostrada",
    },
    "test_r3_b01_reused_fd_number_with_other_inode_is_refused": {
        "case": "H3-B-01",
        "evidence": "REAL_LIBSNDFILE + dup2 (kernel), inodo distinto",
        "requirement": "Reutilización con otro inodo: no se cierra el descriptor reciclado",
    },
    "test_r3_b02_reused_fd_number_with_same_inode_is_closed_limitation": {
        "case": "H3-B-02",
        "evidence": "REAL_LIBSNDFILE + dup2 (kernel), mismo inodo",
        "requirement": "Reutilización con el mismo inodo: límite declarado, no garantía",
    },
    "test_r3_b03_external_close_leaves_state_unconfirmed": {
        "case": "H3-B-03",
        "evidence": "REAL_LIBSNDFILE + cierre externo controlado (EBADF)",
        "requirement": "Invalidación por operación externa: no se confirma el cierre",
    },
    "test_r3_b04_second_close_is_idempotent": {
        "case": "H3-B-04",
        "evidence": "REAL_LIBSNDFILE + segundo close() de la clase",
        "requirement": "Segundo close(): ni doble sf_close ni doble close() de fd",
    },
    "test_r3_b05_foreign_descriptor_is_never_closed": {
        "case": "H3-B-05",
        "evidence": "REAL_LIBSNDFILE (kernel), descriptor ajeno vivo",
        "requirement": "Ausencia de cierre de descriptores ajenos",
    },
}


@unittest.skipUnless(C.HAVE_REAL_STACK, "requiere cffi + numpy + soundfile")
class TestH3R3Lifecycle(unittest.TestCase):
    # ------------------------------------------------------------------ H3-A
    def test_r3_a01_normal_close_releases_native_handle(self):
        with C.synthetic_workspace() as info:
            anchor = C.make_anchor(info)
            reader = C.CAND.B2ReopenVerifiedReader(C.sf, anchor).open()
            sf_obj = reader.sf_obj
            fd_r = reader.fd_r
            spy = C.SndSpy(C.sf._snd)
            try:
                with C.patch_attr(C.sf, "_snd", spy):
                    st = reader.close()
            finally:
                anchor.close()

            self.assertEqual(st, C.CAND.ST_CLOSED_CONFIRMED)
            self.assertEqual(reader.native_release["policy"], "sf_close_por_soundfile")
            self.assertEqual(spy.sf_close_calls, 1, "sf_close debe despacharse una vez")
            self.assertEqual(reader.native_close_calls, 0, "la clase no debía liberar")
            self.assertIsNone(C.native_handle(sf_obj), "el handle debe quedar desvinculado")
            self.assertFalse(C.fd_is_open(fd_r), "el descriptor debe quedar cerrado")
            self.assertEqual(reader.fd_close_info["policy"], "close_confirmado")
            self.assertEqual(reader.close_pending_exc, None)

    def test_r3_a02_exception_before_sf_close_is_compensated(self):
        # `SoundFile.close()` hace flush() ANTES de sf_close(): un fallo ahí deja
        # `_file` vinculado y en AT-01-R2 el handle nativo se filtraba.
        with C.synthetic_workspace() as info:
            anchor = C.make_anchor(info)
            reader = C.CAND.B2ReopenVerifiedReader(C.sf, anchor).open()
            sf_obj = reader.sf_obj
            fd_r = reader.fd_r
            spy = C.SndSpy(
                C.sf._snd, on_write_sync=RuntimeError("flush simulado antes de sf_close")
            )
            try:
                with C.patch_attr(C.sf, "_snd", spy):
                    st = reader.close()
            finally:
                anchor.close()

            self.assertEqual(st, C.CAND.ST_CLOSED_CONFIRMED)
            self.assertEqual(
                reader.native_release["policy"], "sf_close_por_propietario_python"
            )
            self.assertEqual(reader.native_release["rc"], 0)
            self.assertTrue(reader.native_release["by_us"])
            self.assertFalse(reader.native_release["dispatched_by_soundfile"])
            self.assertEqual(reader.native_release["flush_outcome"], "exception")
            self.assertEqual(spy.sf_close_calls, 1, "una sola liberación del handle")
            self.assertEqual(reader.native_close_calls, 1)
            self.assertIsNone(C.native_handle(sf_obj))
            self.assertFalse(C.fd_is_open(fd_r))
            # la excepción de flush() no se oculta, pero tampoco impide el cierre
            self.assertTrue(
                any("flush simulado" in e for e in reader.close_errors),
                reader.close_errors,
            )
            self.assertEqual(reader.close_pending_exc, None)

    def test_r3_a03_exception_after_sf_close_is_not_retried(self):
        # sf_close libera y devuelve un código distinto de 0: soundfile ya
        # desvinculó `_file` y luego `_error_check` levanta. Repetir la llamada
        # sería un uso después de liberar.
        with C.synthetic_workspace() as info:
            anchor = C.make_anchor(info)
            reader = C.CAND.B2ReopenVerifiedReader(C.sf, anchor).open()
            sf_obj = reader.sf_obj
            fd_r = reader.fd_r
            spy = C.SndSpy(C.sf._snd, close_result=1)
            try:
                with C.patch_attr(C.sf, "_snd", spy):
                    st = reader.close()
            finally:
                anchor.close()

            self.assertEqual(spy.sf_close_calls, 1, "no debe repetirse sf_close")
            self.assertEqual(
                reader.native_release["policy"],
                "sf_close_despachado_por_soundfile_sin_confirmar",
            )
            self.assertFalse(reader.native_release["by_us"])
            self.assertEqual(reader.native_close_calls, 0)
            self.assertEqual(st, C.CAND.ST_CLOSE_ATTEMPTED_UNCONFIRMED)
            self.assertFalse(C.fd_is_open(fd_r))

    def test_r3_a03b_unclassifiable_handle_is_not_released_blindly(self):
        # Si `sf_close` levanta dentro del paso de liberación (aquí forzado), la
        # clase no puede distinguir "no se despachó" de "se despachó y falló":
        # NO reintenta, registra el fallo y deja el cierre sin confirmar.
        with C.synthetic_workspace() as info:
            anchor = C.make_anchor(info)
            reader = C.CAND.B2ReopenVerifiedReader(C.sf, anchor).open()
            sf_obj = reader.sf_obj
            fd_r = reader.fd_r
            spy = C.SndSpy(C.sf._snd, close_raises=TypeError("binding simulado roto"))
            try:
                with C.patch_attr(C.sf, "_snd", spy):
                    st = reader.close()
            finally:
                anchor.close()

            self.assertEqual(spy.sf_close_calls, 1, "un solo intento, sin reintentos")
            self.assertEqual(
                reader.native_release["policy"],
                "sf_close_no_atribuible_sin_reintento",
            )
            self.assertFalse(reader.native_release["by_us"])
            self.assertEqual(st, C.CAND.ST_CLOSE_ATTEMPTED_UNCONFIRMED)
            self.assertTrue(any("simulado roto" in e for e in reader.close_errors))
            self.assertIsNone(C.native_handle(sf_obj), "se neutraliza para evitar reuso")
            self.assertFalse(C.fd_is_open(fd_r), "el descriptor se cierra igual")

    def test_r3_a04_no_native_action_after_close(self):
        with C.synthetic_workspace() as info:
            anchor = C.make_anchor(info)
            reader = C.CAND.B2ReopenVerifiedReader(C.sf, anchor).open()
            sf_obj = reader.sf_obj
            spy = C.SndSpy(C.sf._snd)
            try:
                with C.patch_attr(C.sf, "_snd", spy):
                    st = reader.close()
                    self.assertEqual(st, C.CAND.ST_CLOSED_CONFIRMED)
                    calls_after_close = spy.sf_close_calls
                    sf_obj.__del__()  # destrucción explícita tras el cierre
                    sf_obj.close()  # segunda entrada pública de soundfile
            finally:
                anchor.close()
            self.assertEqual(calls_after_close, 1)
            self.assertEqual(
                spy.sf_close_calls, 1, "__del__/close no deben entrar en libsndfile"
            )

    def test_r3_a05_no_double_release(self):
        with C.synthetic_workspace() as info:
            anchor = C.make_anchor(info)
            reader = C.CAND.B2ReopenVerifiedReader(C.sf, anchor).open()
            fd_r = reader.fd_r
            spy = C.SndSpy(C.sf._snd)
            try:
                with C.patch_attr(C.sf, "_snd", spy):
                    # soundfile cierra primero (liberación despachada por él)
                    reader.sf_obj.close()
                    self.assertEqual(spy.sf_close_calls, 1)
                    # el propietario termina el cierre sin volver a liberar
                    st = reader.close()
                    self.assertEqual(st, C.CAND.ST_CLOSED_CONFIRMED)
                    self.assertEqual(spy.sf_close_calls, 1, "doble liberación detectada")
                    self.assertEqual(
                        reader.native_release["policy"],
                        "handle_ausente_antes_del_cierre",
                    )
                    self.assertEqual(reader.native_close_calls, 0)
                    second = reader.close()
            finally:
                anchor.close()
            self.assertEqual(second, C.CAND.ST_CLOSED_CONFIRMED)
            self.assertEqual(spy.sf_close_calls, 1)
            self.assertFalse(C.fd_is_open(fd_r))

    def test_r3_a06_confirmation_requires_demonstrated_release(self):
        confirmed = C.CAND._native_release_confirmed
        self.assertTrue(confirmed({"policy": "sf_close_por_soundfile"}))
        self.assertTrue(
            confirmed({"policy": "sf_close_por_propietario_python", "rc": 0})
        )
        self.assertTrue(confirmed({"policy": "handle_ausente_antes_del_cierre"}))
        # políticas que NO demuestran liberación
        self.assertFalse(
            confirmed({"policy": "sf_close_por_propietario_python", "rc": 3})
        )
        self.assertFalse(
            confirmed({"policy": "sf_close_despachado_por_soundfile_sin_confirmar"})
        )
        self.assertFalse(confirmed({"policy": "handle_nativo_no_demostrable"}))
        self.assertFalse(confirmed({"policy": "sf_close_por_propietario_fallido"}))
        self.assertFalse(confirmed(None))

    def test_r3_a07_release_failure_never_leaks_the_descriptor(self):
        # Orden garantizado: aunque la liberación nativa falle de forma inesperada,
        # el descriptor se cierra y el estado no se declara confirmado.
        for exc in (RuntimeError("liberación nativa simétrica"), SystemExit(3)):
            with C.synthetic_workspace() as info:
                anchor = C.make_anchor(info)
                reader = C.CAND.B2ReopenVerifiedReader(C.sf, anchor).open()
                fd_r = reader.fd_r

                def boom(*_a, **_k):
                    raise exc

                original = C.CAND._release_native_sndfile
                try:
                    C.CAND._release_native_sndfile = boom
                    st = reader.close()
                finally:
                    C.CAND._release_native_sndfile = original
                    anchor.close()
                self.assertEqual(st, C.CAND.ST_CLOSE_ATTEMPTED_UNCONFIRMED)
                self.assertFalse(C.fd_is_open(fd_r), "el descriptor quedó filtrado")
                self.assertIsNone(reader.native_release)
                self.assertTrue(reader.close_errors)
                if isinstance(exc, SystemExit):
                    self.assertIsInstance(reader.close_pending_exc, SystemExit)
                else:
                    self.assertIsNone(reader.close_pending_exc)

    # ------------------------------------------------------------------ H3-B
    def test_r3_b01_reused_fd_number_with_other_inode_is_refused(self):
        with C.synthetic_workspace() as info:
            other_path = os.path.join(info["tmpdir"], "otro_inodo.wav")
            with open(other_path, "wb") as fh:
                fh.write(b"no es audio: solo otro inodo\n")
            anchor = C.make_anchor(info)
            reader = C.CAND.B2ReopenVerifiedReader(C.sf, anchor).open()
            fd_r = reader.fd_r
            other_fd = os.open(other_path, os.O_RDONLY)
            try:
                os.close(fd_r)  # cierre externo simulado
                os.dup2(other_fd, fd_r)  # el número se recicla con OTRO inodo
                st = reader.close()
                self.assertEqual(st, C.CAND.ST_CLOSE_ATTEMPTED_UNCONFIRMED)
                self.assertEqual(reader.fd_close_info["policy"], "identidad_divergente")
                self.assertTrue(
                    C.fd_is_open(fd_r), "se cerró un descriptor con otro inodo"
                )
                os.lseek(fd_r, 0, os.SEEK_SET)
                self.assertEqual(os.read(fd_r, 4), b"no e")
            finally:
                for fd in (fd_r, other_fd):
                    try:
                        os.close(fd)
                    except OSError:
                        pass
                anchor.close()

    def test_r3_b02_reused_fd_number_with_same_inode_is_closed_limitation(self):
        # LÍMITE DECLARADO: (st_dev, st_ino) es idéntico para descripciones de
        # archivo distintas del mismo inodo; la política cierra el número. La
        # prueba fija ese comportamiento en vez de prometer una garantía que el
        # proceso no puede dar sin `kcmp(KCMP_FILE)` (ENOSYS en este entorno).
        with C.synthetic_workspace() as info:
            anchor = C.make_anchor(info)
            reader = C.CAND.B2ReopenVerifiedReader(C.sf, anchor).open()
            fd_r = reader.fd_r
            same_a = os.open(info["path"], os.O_RDONLY)
            same_b = os.open(info["path"], os.O_RDONLY)
            try:
                st_seal = os.fstat(fd_r)
                st_alias = os.fstat(same_b)
                self.assertEqual(
                    (st_seal.st_dev, st_seal.st_ino), (st_alias.st_dev, st_alias.st_ino)
                )
                os.close(fd_r)
                os.dup2(same_b, fd_r)  # número reciclado, MISMO inodo
                st = reader.close()
                # se cierra el número: la identidad no distingue la descripción
                self.assertEqual(st, C.CAND.ST_CLOSED_CONFIRMED)
                self.assertEqual(reader.fd_close_info["policy"], "close_confirmado")
                self.assertFalse(C.fd_is_open(fd_r))
                # el dueño real de la descripción (same_b) sigue siendo usable
                self.assertTrue(C.fd_is_open(same_b))
                os.lseek(same_b, 0, os.SEEK_SET)
                self.assertEqual(os.pread(same_b, 4, 0), b"RIFF")
            finally:
                for fd in (fd_r, same_a, same_b):
                    try:
                        os.close(fd)
                    except OSError:
                        pass
                anchor.close()

    def test_r3_b03_external_close_leaves_state_unconfirmed(self):
        with C.synthetic_workspace() as info:
            anchor = C.make_anchor(info)
            reader = C.CAND.B2ReopenVerifiedReader(C.sf, anchor).open()
            fd_r = reader.fd_r
            try:
                os.close(fd_r)  # operación externa controlada
                st = reader.close()
            finally:
                anchor.close()
            self.assertEqual(st, C.CAND.ST_CLOSE_ATTEMPTED_UNCONFIRMED)
            self.assertEqual(reader.fd_close_info["policy"], "fstat_previo_fallido")
            self.assertFalse(C.fd_is_open(fd_r))
            self.assertTrue(
                any("fstat previo al cierre falló" in e for e in reader.close_errors)
            )

    def test_r3_b04_second_close_is_idempotent(self):
        with C.synthetic_workspace() as info:
            anchor = C.make_anchor(info)
            reader = C.CAND.B2ReopenVerifiedReader(C.sf, anchor).open()
            spy = C.SndSpy(C.sf._snd)
            real_close = C.CAND._os_close
            closed_fds = []

            def tracking_close(fd):
                closed_fds.append(fd)
                return real_close(fd)

            try:
                with C.patch_attr(C.sf, "_snd", spy):
                    with C.patch_attr(C.CAND, "_os_close", tracking_close):
                        first = reader.close()
                        second = reader.close()
                        third = reader.close()
            finally:
                anchor.close()
            self.assertEqual(first, C.CAND.ST_CLOSED_CONFIRMED)
            self.assertEqual(second, first)
            self.assertEqual(third, first)
            self.assertEqual(spy.sf_close_calls, 1)
            self.assertEqual(len(closed_fds), 1, "el descriptor se cerró más de una vez")

    def test_r3_b05_foreign_descriptor_is_never_closed(self):
        with C.synthetic_workspace() as info:
            foreign_path = os.path.join(info["tmpdir"], "ajeno.txt")
            with open(foreign_path, "wb") as fh:
                fh.write(b"descriptor ajeno\n")
            foreign_fd = os.open(foreign_path, os.O_RDONLY)
            anchor = C.make_anchor(info)
            reader = C.CAND.B2ReopenVerifiedReader(C.sf, anchor).open()
            try:
                st = reader.close()
                self.assertEqual(st, C.CAND.ST_CLOSED_CONFIRMED)
                self.assertTrue(C.fd_is_open(foreign_fd), "se cerró un descriptor ajeno")
                os.lseek(foreign_fd, 0, os.SEEK_SET)
                self.assertEqual(os.read(foreign_fd, 16), b"descriptor ajeno")
            finally:
                try:
                    os.close(foreign_fd)
                except OSError:
                    pass
                anchor.close()


if __name__ == "__main__":
    unittest.main(verbosity=2)
