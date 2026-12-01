# -*- coding: utf-8 -*-
"""AT-01-R2 / H2 — contrato de excepciones en la frontera C."""

import ast
import unittest

import common_at01_r3 as C

CASE_META = {
    "test_h2_01_ordinary_exception_in_callback_preserves_identity": {
        "case": "R2-H2-01",
        "evidence": "REAL_LIBSNDFILE + inyección en os.pread (callbacks reales)",
        "requirement": "Prueba 9: excepción ordinaria dentro del callback",
    },
    "test_h2_02_keyboardinterrupt_in_callback_propagates_and_cleans": {
        "case": "R2-H2-02",
        "evidence": "REAL_LIBSNDFILE + inyección",
        "requirement": "Prueba 10: KeyboardInterrupt dentro del callback",
    },
    "test_h2_03_systemexit_in_callback_propagates_not_converted": {
        "case": "R2-H2-03",
        "evidence": "REAL_LIBSNDFILE + inyección",
        "requirement": "Prueba 11: SystemExit dentro del callback (hallazgo F2)",
    },
    "test_h2_04_keyboardinterrupt_outside_callback_propagates_after_cleanup": {
        "case": "R2-H2-04",
        "evidence": "REAL_LIBSNDFILE + inyección",
        "requirement": "Prueba 12: KeyboardInterrupt fuera del callback",
    },
    "test_h2_05_systemexit_outside_callbacks_propagates_after_cleanup": {
        "case": "R2-H2-05",
        "evidence": "REAL_LIBSNDFILE + inyección en B2",
        "requirement": "Prueba 12: SystemExit fuera de callbacks",
    },
    "test_h2_06_interruption_during_close_propagates_and_frees_fd": {
        "case": "R2-H2-06",
        "evidence": "REAL_LIBSNDFILE + inyección en SoundFile.close",
        "requirement": "Prueba 13: interrupción durante el cierre",
    },
    "test_h2_07_close_failure_is_fail_never_pass": {
        "case": "R2-H2-07",
        "evidence": "REAL_LIBSNDFILE + inyección",
        "requirement": "Requisito 5: fallo de cierre jamás PASS",
    },
    "test_h2_08_teardown_interruption_never_replaces_original_signal": {
        "case": "R2-H2-08",
        "evidence": "UNITARIO (helper de propagación)",
        "requirement": "Requisito 7: no absorber ni sustituir interrupciones",
    },
    "test_h2_09_static_boundary_contract": {
        "case": "R2-H2-09",
        "evidence": "ESTÁTICO (AST)",
        "requirement": "Contrato explícito: sin captura indiscriminada",
    },
    "test_h2_10_truncation_detection_preserved": {
        "case": "R2-H2-10",
        "evidence": "REAL_LIBSNDFILE",
        "requirement": "Conservar detección de truncamiento (no regresión)",
    },
}


@unittest.skipUnless(C.HAVE_REAL_STACK, "requiere cffi + numpy + soundfile")
class TestH2Callbacks(unittest.TestCase):
    def _reader(self, info, extra_locked=0):
        anchor = C.make_anchor(info)
        reader = C.CAND.B1PreadVirtualReader(
            C.sf,
            C.np,
            anchor.fd,
            anchor.stamp0["st_size"] + extra_locked,
            max_pread_slice=512,
        )
        return anchor, reader

    def test_h2_01_ordinary_exception_in_callback_preserves_identity(self):
        marker = ValueError("fallo sintético de pread (identidad)")
        with C.synthetic_workspace() as info:
            anchor, reader = self._reader(info)
            try:
                reader.open()
                with C.patch_pread_inside_callbacks(lambda: marker):
                    with self.assertRaises(ValueError) as ctx:
                        reader.read_span(0, 128)
                # identidad conservada: el mismo objeto, no una copia ni un wrapper
                self.assertIs(ctx.exception, marker)
                snap = reader.vstate.callback_snapshot()
                self.assertEqual(snap["pending_exc_type"], "ValueError")
                self.assertEqual(snap["pending_where"], "read")
                self.assertFalse(snap["pending_exc_is_signal"])
            finally:
                self.assertEqual(reader.close(), C.CAND.ST_CLOSED_CONFIRMED)
                self.assertEqual(anchor.close(), C.CAND.ST_CLOSED_CONFIRMED)

    def test_h2_02_keyboardinterrupt_in_callback_propagates_and_cleans(self):
        marker = KeyboardInterrupt("ki sintético en callback")
        with C.synthetic_workspace() as info:
            anchor, reader = self._reader(info)
            try:
                reader.open()
                with C.patch_pread_inside_callbacks(lambda: marker):
                    with self.assertRaises(KeyboardInterrupt) as ctx:
                        reader.read_span(0, 128)
                self.assertIs(ctx.exception, marker)
                self.assertTrue(reader.vstate.callback_snapshot()["pending_exc_is_signal"])
            finally:
                reader.close()
                anchor.close()

    def test_h2_03_systemexit_in_callback_propagates_not_converted(self):
        marker = SystemExit(7)
        with C.synthetic_workspace() as info:
            anchor, reader = self._reader(info)
            try:
                reader.open()
                with C.patch_pread_inside_callbacks(lambda: marker):
                    try:
                        reader.read_span(0, 128)
                    except SystemExit as exc:
                        self.assertIs(exc, marker)
                        self.assertEqual(exc.code, 7)
                    except C.CAND.LecturaVirtualFallida6G1 as exc:  # pragma: no cover
                        self.fail(
                            "SystemExit convertido en fallo ordinario de lectura: %r" % exc
                        )
                    else:  # pragma: no cover
                        self.fail("SystemExit no se propagó")
                # la vista queda envenenada y no se declara PASS
                self.assertIsNotNone(reader.vstate.pending_exc)
            finally:
                reader.close()
                anchor.close()

    def test_h2_04_keyboardinterrupt_outside_callback_propagates_after_cleanup(self):
        before = C.open_fd_count()

        def raising_seek(self, _idx):
            raise KeyboardInterrupt("ki sintético fuera de callback")

        with C.synthetic_workspace() as info:
            with C.patch_attr(C.CAND.B1PreadVirtualReader, "seek_frame", raising_seek):
                with self.assertRaises(KeyboardInterrupt):
                    C.CAND._evaluate_b1_independent(
                        C.sf,
                        C.np,
                        info["dir_fd"],
                        info["name"],
                        info["ref"],
                        info["ref_diag"],
                    )
        if before is not None:
            self.assertEqual(C.open_fd_count(), before, "fuga de descriptores tras KI")

    def test_h2_05_systemexit_outside_callbacks_propagates_after_cleanup(self):
        before = C.open_fd_count()

        def raising_read(self, _num_frames):
            raise SystemExit(9)

        with C.synthetic_workspace() as info:
            with C.patch_attr(C.CAND.B2ReopenVerifiedReader, "read_frames", raising_read):
                with self.assertRaises(SystemExit) as ctx:
                    C.CAND._evaluate_b2_independent(
                        C.sf,
                        C.np,
                        info["dir_fd"],
                        info["name"],
                        info["ref"],
                        info["ref_diag"],
                    )
        self.assertEqual(ctx.exception.code, 9)
        if before is not None:
            self.assertEqual(C.open_fd_count(), before, "fuga de descriptores tras SystemExit")

    def test_h2_06_interruption_during_close_propagates_and_frees_fd(self):
        marker = KeyboardInterrupt("ki sintético durante close")
        with C.synthetic_workspace() as info:
            anchor = C.make_anchor(info)
            reader = C.CAND.B2ReopenVerifiedReader(C.sf, anchor).open()
            fd_r = reader.fd_r

            def raising_close(self):
                # reproduce la semántica real de soundfile: `_file = None`
                # antes de propagar el error de sf_close
                if self._file is None:
                    return
                self._file = None
                raise marker

            try:
                with C.patch_attr(C.sf.SoundFile, "close", raising_close):
                    st = reader.close()
            finally:
                anchor.close()
            self.assertEqual(st, C.CAND.ST_CLOSE_ATTEMPTED_UNCONFIRMED)
            self.assertIs(reader.close_pending_exc, marker)
            # el descriptor se liberó PESE a la interrupción
            self.assertFalse(C.fd_is_open(fd_r))

    def test_h2_07_close_failure_is_fail_never_pass(self):
        def raising_close(self):
            if self._file is None:
                return
            self._file = None
            raise RuntimeError("fallo sintético de SoundFile.close")

        with C.synthetic_workspace() as info:
            with C.patch_attr(C.sf.SoundFile, "close", raising_close):
                res = C.CAND._evaluate_b2_independent(
                    C.sf,
                    C.np,
                    info["dir_fd"],
                    info["name"],
                    info["ref"],
                    info["ref_diag"],
                )
        self.assertNotEqual(res["status"], "PASS")
        self.assertEqual(res["status"], "FAIL")
        self.assertEqual(res["failure_category"], "close")
        self.assertEqual(res["phases"]["close"], "ERROR")


class TestH2PropagationPolicy(unittest.TestCase):
    def test_h2_08_teardown_interruption_never_replaces_original_signal(self):
        sink = []
        ki = KeyboardInterrupt("teardown")
        se = SystemExit(3)
        with self.assertRaises(SystemExit) as ctx:
            C.CAND._propagate_teardown_base_errors([("b2_fd_r", ki)], se, sink)
        self.assertIs(ctx.exception, se)  # se conserva la interrupción original
        self.assertIs(ctx.exception.__cause__, ki)
        # interrupción de teardown + fallo ordinario en vuelo => prevalece la interrupción
        sink2 = []
        err = RuntimeError("cuerpo")
        with self.assertRaises(KeyboardInterrupt) as ctx2:
            C.CAND._propagate_teardown_base_errors([("b2_fd_r", ki)], err, sink2)
        self.assertIs(ctx2.exception, ki)
        self.assertIs(ctx2.exception.__cause__, err)
        # sin interrupciones de teardown no se altera el flujo
        C.CAND._propagate_teardown_base_errors([], None, [])

    def test_h2_09_static_boundary_contract(self):
        with open(C.CANDIDATE_PATH, encoding="utf-8") as fh:
            tree = ast.parse(fh.read())
        base_handlers = []
        for node in ast.walk(tree):
            if isinstance(node, ast.ExceptHandler) and node.type is not None:
                names = []
                if isinstance(node.type, ast.Name):
                    names = [node.type.id]
                elif isinstance(node.type, ast.Tuple):
                    names = [e.id for e in node.type.elts if isinstance(e, ast.Name)]
                if "BaseException" in names:
                    base_handlers.append(node)
        self.assertTrue(base_handlers, "debe existir captura explícita en frontera C")
        for handler in base_handlers:
            body_dump = ast.dump(ast.Module(body=handler.body, type_ignores=[]))
            uses_exc = bool(handler.name) and (
                body_dump.count("id=%r" % handler.name) >= 1
            )
            self.assertTrue(
                ("raise" in body_dump) or uses_exc,
                "un `except BaseException` no puede descartar la excepción capturada",
            )
            self.assertFalse(
                all(
                    isinstance(stmt, (ast.Pass, ast.Break, ast.Continue))
                    for stmt in handler.body
                ),
                "un `except BaseException: pass` sería absorción silenciosa",
            )
        # el límite entre alternativas captura EXCLUSIVAMENTE Exception
        boundary = [
            n
            for n in tree.body
            if isinstance(n, ast.FunctionDef)
            and n.name == "_run_isolated_alternative_boundary"
        ][0]
        handler_names = []
        for node in ast.walk(boundary):
            if isinstance(node, ast.ExceptHandler) and isinstance(node.type, ast.Name):
                handler_names.append(node.type.id)
        self.assertEqual(handler_names, ["Exception"])

    def test_h2_10_truncation_detection_preserved(self):
        with C.synthetic_workspace() as info:
            anchor = C.make_anchor(info)
            reader = C.CAND.B1PreadVirtualReader(
                C.sf,
                C.np,
                anchor.fd,
                anchor.stamp0["st_size"] + 64,
                max_pread_slice=2048,
            )
            try:
                with self.assertRaises(C.CAND.LecturaVirtualFallida6G1) as ctx:
                    reader.open()
                    reader.read_span(0, C.CAND.SYNTH_FRAMES)
                self.assertIn("TRUNCATED_BEFORE_LOCKED_SIZE", str(ctx.exception))
            finally:
                reader.close()
                anchor.close()


if __name__ == "__main__":
    unittest.main(verbosity=2)
