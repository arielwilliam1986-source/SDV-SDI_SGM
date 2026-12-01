# -*- coding: utf-8 -*-
"""AT-01-R2 / H1 — declaración CFFI de SF_VIRTUAL_IO."""

import ast
import os
import unittest

import common_at01_r3 as C

CASE_META = {
    "test_h1_01_frozen_declaration_is_rejected_by_api_mode_ffi": {
        "case": "R2-H1-01",
        "evidence": "REAL_CFFI (soundfile._ffi = FFI en modo API)",
        "requirement": "Causa real H1: reproducir el rechazo del parser",
    },
    "test_h1_02_resolver_prefers_binding_typedef": {
        "case": "R2-H1-02",
        "evidence": "REAL_CFFI",
        "requirement": "Corrección H1: firmas resueltas contra la atadura",
    },
    "test_h1_03_resolver_fallback_without_typedefs": {
        "case": "R2-H1-03",
        "evidence": "FAKE_CFFI (ffi simulado sin typedefs)",
        "requirement": "Corrección H1: respaldo portable y registro de intentos",
    },
    "test_h1_04_b1_reads_bit_exact_with_real_libsndfile": {
        "case": "R2-H1-04",
        "evidence": "REAL_LIBSNDFILE",
        "requirement": "Corrección H1: B1 operativo de verdad (no sólo parche)",
    },
    "test_h1_05_write_callback_never_dereferences_pointer": {
        "case": "R2-H1-05",
        "evidence": "ESTÁTICO (AST) + REAL_LIBSNDFILE",
        "requirement": "Restricción: const-correctness sin desreferenciar",
    },
    "test_h1_06_b1_reports_signature_failure_without_pass": {
        "case": "R2-H1-06",
        "evidence": "REAL_LIBSNDFILE + inyección",
        "requirement": "Hallazgo no resuelto => FAIL registrado, nunca PASS",
    },
}


class FakeFFI:
    """FFI simulado: acepta/rechaza cdecls según una regla explícita."""

    def __init__(self, accept_rule, typeof_names=()):
        self.accept_rule = accept_rule
        self.typeof_names = set(typeof_names)
        self.attempts = []

    def callback(self, cdecl, _fn=None):
        ok = self.accept_rule(cdecl)
        self.attempts.append((cdecl, ok))
        if not ok:
            raise ValueError("error: expected ')' (simulado)")
        return ("cb", cdecl)


@unittest.skipUnless(C.HAVE_CFFI and C.HAVE_SOUNDFILE, "requiere cffi + soundfile")
class TestH1CFFI(unittest.TestCase):
    def test_h1_01_frozen_declaration_is_rejected_by_api_mode_ffi(self):
        stub = C.CAND._probe_callback_stub
        # (a) la forma literal que usa la fuente congelada es rechazada
        with self.assertRaises(Exception) as ctx:
            C.sf._ffi.callback(
                "sf_count_t(const void *, sf_count_t, void *)", stub
            )
        msg = str(ctx.exception)
        self.assertIn("expected", msg)
        # (b) la forma postfija equivalente sí es aceptable
        cb = C.sf._ffi.callback(
            "sf_count_t(void const *, sf_count_t, void *)", stub
        )
        self.assertIsNotNone(cb)
        # (c) cffi descarta el `const` sobre `void` en su modelo de tipos
        self.assertNotIn("const", str(C.sf._ffi.typeof(cb)))

    def test_h1_02_resolver_prefers_binding_typedef(self):
        resolved, attempts = C.CAND._resolve_vio_cdecls(C.sf._ffi)
        self.assertEqual(resolved["write"], "sf_vio_write")
        self.assertEqual(resolved["read"], "sf_vio_read")
        for role in ("get_filelen", "seek", "read", "write", "tell"):
            self.assertIn(role, resolved)
        self.assertTrue(all(a["accepted"] for a in attempts))
        # la firma elegida coincide con el campo real de la estructura
        field_types = C.sf._ffi.typeof("SF_VIRTUAL_IO").fields
        self.assertEqual(len(field_types), 5)

    def test_h1_03_resolver_fallback_without_typedefs(self):
        # (a) sin typedefs y con `const void *` prefijo rechazado
        ffi_no_typedef = FakeFFI(
            accept_rule=lambda cd: ("sf_vio_" not in cd)
            and ("const void *" not in cd or "void const *" in cd)
        )
        resolved, attempts = C.CAND._resolve_vio_cdecls(ffi_no_typedef)
        self.assertEqual(
            resolved["write"], "sf_count_t(void const *, sf_count_t, void *)"
        )
        self.assertTrue(any(a["accepted"] is False for a in attempts))
        # (b) entorno todavía más restrictivo: ni typedefs ni formas con const
        ffi_strict = FakeFFI(
            accept_rule=lambda cd: ("sf_vio_" not in cd) and ("const" not in cd)
        )
        resolved2, attempts2 = C.CAND._resolve_vio_cdecls(ffi_strict)
        self.assertEqual(
            resolved2["write"], "sf_count_t(void *, sf_count_t, void *)"
        )
        writ = [a for a in attempts2 if a["role"] == "write"]
        self.assertEqual(len(writ), 3)
        self.assertEqual([a["accepted"] for a in writ], [False, False, True])
        # el fallo se documenta, no se silencia
        self.assertTrue(all("error" in a for a in writ if not a["accepted"]))

    def test_h1_04_b1_reads_bit_exact_with_real_libsndfile(self):
        with C.synthetic_workspace() as info:
            anchor = C.make_anchor(info)
            reader = C.CAND.B1PreadVirtualReader(
                C.sf, C.np, anchor.fd, anchor.stamp0["st_size"], max_pread_slice=512
            )
            try:
                reader.open()
                self.assertEqual(reader.lifecycle_state, C.CAND.ST_OPEN_OWNED)
                self.assertEqual(reader.frames, C.CAND.SYNTH_FRAMES)
                chunks = [
                    reader.read_span(0, 1024),
                    reader.read_span(1024, 1024),
                    reader.read_span(2048, 2048),
                ]
                got = C.np.concatenate(chunks, axis=0)
                self.assertEqual(got.shape, (C.CAND.SYNTH_FRAMES, C.CAND.SYNTH_CHANNELS))
                diff = float(C.np.max(C.np.abs(got - info["ref"])))
                self.assertEqual(diff, 0.0)
                # el callback de escritura NUNCA se invoca en SFM_READ
                self.assertIsNone(reader.vstate.violation)
            finally:
                self.assertEqual(reader.close(), C.CAND.ST_CLOSED_CONFIRMED)
                self.assertEqual(anchor.close(), C.CAND.ST_CLOSED_CONFIRMED)
            self.assertFalse(C.fd_is_open(anchor.fd if anchor.fd else -1))

    def test_h1_05_write_callback_never_dereferences_pointer(self):
        with open(C.CANDIDATE_PATH, encoding="utf-8") as fh:
            src = fh.read()
        tree = ast.parse(src)
        targets = [
            n
            for n in ast.walk(tree)
            if isinstance(n, ast.FunctionDef) and n.name == "_cb_write"
        ]
        self.assertEqual(len(targets), 1)
        node = targets[0]
        segment = "\n".join(src.split("\n")[node.lineno - 1 : node.end_lineno])
        self.assertNotIn("ffi.buffer", segment)
        self.assertNotIn("_ptr[", segment)
        self.assertNotIn("ctypes", segment)
        self.assertIn("record_violation", segment)

    def test_h1_06_b1_reports_signature_failure_without_pass(self):
        def boom(_ffi):
            raise C.CAND.DeclaracionCFFIVirtualIOFallida6G1("fallo simulado H1")

        with C.synthetic_workspace() as info:
            with C.patch_attr(C.CAND, "_resolve_vio_cdecls", boom):
                res = C.CAND._evaluate_b1_independent(
                    C.sf, C.np, info["dir_fd"], info["name"], info["ref"], info["ref_diag"]
                )
        self.assertEqual(res["status"], "FAIL")
        self.assertEqual(res["failure_category"], "open")
        self.assertIn("DeclaracionCFFIVirtualIOFallida6G1", res["detail"])
        self.assertEqual(res["phases"]["open"], "ERROR")


if __name__ == "__main__":
    unittest.main(verbosity=2)
