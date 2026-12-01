# -*- coding: utf-8 -*-
"""AT-01-R2 — independencia entre alternativas, trazabilidad y línea base."""

import ast
import os
import unittest

import common_at01_r5 as C

CASE_META = {
    "test_x_01_independence_of_anchors_descriptors_and_state": {
        "case": "R2-X-01",
        "evidence": "REAL_LIBSNDFILE (kernel)",
        "requirement": "Prueba 14: independencia de referencias y estados mutables",
    },
    "test_x_02_b2_runs_after_ordinary_b1_failure": {
        "case": "R2-X-02",
        "evidence": "REAL_LIBSNDFILE + límite de excepción real",
        "requirement": "Prueba 15: B2 se ejecuta tras fallo ordinario de B1",
    },
    "test_x_03_frozen_source_and_traceability": {
        "case": "R2-X-03",
        "evidence": "ESTÁTICO (SHA-256 / AST)",
        "requirement": "Fuente congelada intacta y candidata trazable",
    },
    "test_x_04_baseline_pass_of_both_alternatives": {
        "case": "R2-X-04",
        "evidence": "REAL_LIBSNDFILE",
        "requirement": "Control: la corrección no rompe el contrato funcional",
    },
}


@unittest.skipUnless(C.HAVE_REAL_STACK, "requiere cffi + numpy + soundfile")
class TestSharedContract(unittest.TestCase):
    def test_x_01_independence_of_anchors_descriptors_and_state(self):
        with C.synthetic_workspace() as info:
            anchor_b1 = C.make_anchor(info)
            anchor_b2 = C.make_anchor(info)
            r1 = C.CAND.B1PreadVirtualReader(
                C.sf, C.np, anchor_b1.fd, anchor_b1.stamp0["st_size"], max_pread_slice=512
            ).open()
            q1 = C.CAND.B2ReopenVerifiedReader(C.sf, anchor_b2).open()
            try:
                self.assertNotEqual(anchor_b1.fd, anchor_b2.fd)
                self.assertNotEqual(q1.fd_r, anchor_b1.fd)
                self.assertIsNot(r1.vstate, q1)
                self.assertIs(r1.vstate.fd_anchor, anchor_b1.fd)
                # mutar el estado de B1 no altera B2
                r1.vstate.pos = 4096
                r1.vstate.record_violation("test", "X", "mutación local")
                self.assertEqual(q1.sf_obj.tell(), 0)
                self.assertEqual(q1.lifecycle_state, C.CAND.ST_OPEN_OWNED)
                # cerrar el ancla de B1 no afecta al descriptor propio de B2
                self.assertEqual(anchor_b1.close(), C.CAND.ST_CLOSED_CONFIRMED)
                self.assertTrue(C.fd_is_open(q1.fd_r))
            finally:
                r1.close()
                q1.close()
                anchor_b2.close()
            self.assertFalse(C.fd_is_open(anchor_b1.fd))
            self.assertFalse(C.fd_is_open(q1.fd_r))

    def test_x_02_b2_runs_after_ordinary_b1_failure(self):
        def raising_open(self):
            raise RuntimeError("fallo ordinario inyectado en B1.open")

        with C.synthetic_workspace() as info:
            with C.patch_attr(C.CAND.B1PreadVirtualReader, "open", raising_open):
                res_b1 = C.CAND._run_isolated_alternative_boundary(
                    "B1_PreadVirtualIO",
                    C.CAND._evaluate_b1_independent,
                    C.sf,
                    C.np,
                    info["dir_fd"],
                    info["name"],
                    info["ref"],
                    info["ref_diag"],
                )
                res_b2 = C.CAND._run_isolated_alternative_boundary(
                    "B2_ReopenVerifiedFD",
                    C.CAND._evaluate_b2_independent,
                    C.sf,
                    C.np,
                    info["dir_fd"],
                    info["name"],
                    info["ref"],
                    info["ref_diag"],
                )
        self.assertEqual(res_b1["status"], "FAIL")
        self.assertEqual(res_b1["failure_category"], "open")
        self.assertEqual(res_b2["status"], "PASS")
        self.assertEqual(
            C.CAND._aggregate_statuses([res_b1["status"], res_b2["status"]]), "FAIL"
        )

    def test_x_03_frozen_source_and_traceability(self):
        self.assertEqual(C.sha256_file(C.FROZEN_PATH), C.FROZEN_SHA256)
        prov = C.CAND.CANDIDATE_PROVENANCE
        self.assertEqual(prov["canonical_source_commit"], C.FROZEN_COMMIT)
        self.assertEqual(prov["canonical_source_sha256"], C.FROZEN_SHA256)
        self.assertEqual(prov["canonical_source_git_blob"], C.FROZEN_GIT_BLOB)
        self.assertFalse(prov["integrated_into_main"])
        self.assertFalse(prov["phase0_authorized"])
        # AT-01-R5: la versión cambia de revisión; se conserva la comprobación exacta.
        self.assertEqual(C.CAND.PROBE_VERSION, "1.5.1-at01r5")
        with open(C.CANDIDATE_PATH, "rb") as fh:
            cand_bytes = fh.read()
        with open(C.FROZEN_PATH, "rb") as fh:
            frozen_bytes = fh.read()
        self.assertNotEqual(cand_bytes, frozen_bytes)
        # el import no ejecuta la sonda
        self.assertEqual(C.CAND.build_plan_description()["status"], "NOT_EXECUTED")
        with open(C.CANDIDATE_PATH, encoding="utf-8") as fh:
            tree = ast.parse(fh.read())
        top_level_names = [
            n.name for n in tree.body if isinstance(n, ast.FunctionDef)
        ]
        self.assertIn("main", top_level_names)
        self.assertIn(
            "__main__",
            [
                n.test.comparators[0].value
                for n in tree.body
                if isinstance(n, ast.If) and isinstance(n.test, ast.Compare)
            ],
        )

    def test_x_04_baseline_pass_of_both_alternatives(self):
        with C.synthetic_workspace() as info:
            res_b1 = C.CAND._evaluate_b1_independent(
                C.sf, C.np, info["dir_fd"], info["name"], info["ref"], info["ref_diag"]
            )
            res_b2 = C.CAND._evaluate_b2_independent(
                C.sf, C.np, info["dir_fd"], info["name"], info["ref"], info["ref_diag"]
            )
        self.assertEqual(res_b1["status"], "PASS", res_b1.get("detail"))
        self.assertEqual(res_b2["status"], "PASS", res_b2.get("detail"))
        self.assertEqual(res_b1["close_states"]["anchor"], C.CAND.ST_CLOSED_CONFIRMED)
        self.assertEqual(res_b2["close_states"]["anchor"], C.CAND.ST_CLOSED_CONFIRMED)
        for res in (res_b1, res_b2):
            self.assertEqual(res["teardown_errors"], [])


if __name__ == "__main__":
    unittest.main(verbosity=2)
