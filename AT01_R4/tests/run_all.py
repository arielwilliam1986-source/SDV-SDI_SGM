# -*- coding: utf-8 -*-
"""
Ejecutor de la suite sintética AT-01-R3.

Uso:
    python3 -B AT01_R4/tests/run_all.py --json AT01_R4/RESULTADOS.json \
                                        --log AT01_R4/logs/03_suite_completa.log

Registra por caso: identificador, resultado (PASS/FAIL/ERROR/NOT_RUN), clase de
evidencia, requisito cubierto, duración y detalle. Los casos no ejecutables se
marcan NOT_RUN con su justificación; los fallos se conservan sin ocultarse.
"""

import argparse
import datetime
import io
import json
import os
import sys
import time
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import common_at01_r4 as C  # noqa: E402

MODULES = [
    "test_h1_cffi",
    "test_h2_exceptions",
    "test_h3_ownership",
    "test_h3_r3_lifecycle",
    "test_r4_double_flush",
    "test_shared_contract",
]

SCOPE_DECLARATIONS = {
    "fase0_executed": False,
    "pc01_executed": False,
    "pc02_main_executed": False,
    "pc02_full_probe_executed": False,
    "pc03_executed": False,
    "inventario_entorno_executed": False,
    "android_termux_executed": False,
    "real_audio_processed": False,
    "sdv_sdi_engines_executed": False,
    "canonical_source_modified": False,
    "integrated_into_main": False,
    "phase0_declared_approved": False,
    "kcmp_file_used": False,
    "android_termux_validated": False,
    "notes": (
        "Los evaluadores aislados de la candidata se ejecutan sobre directorios "
        "temporales de este contenedor Linux con WAV sintéticos. No se llamó a "
        "main(), no se recorrieron rutas de almacenamiento Android y no se abrió "
        "audio musical real."
    ),
}


class RecordingResult(unittest.TextTestResult):
    def __init__(self, *a, **k):
        super().__init__(*a, **k)
        self.records = {}
        self._t0 = {}

    def startTest(self, test):
        self._t0[test.id()] = time.monotonic()
        super().startTest(test)

    def _record(self, test, status, detail=""):
        elapsed = time.monotonic() - self._t0.get(test.id(), time.monotonic())
        self.records[test.id()] = {
            "status": status,
            "detail": detail,
            "duration_s": round(elapsed, 6),
        }

    def addSuccess(self, test):
        super().addSuccess(test)
        self._record(test, "PASS")

    def addFailure(self, test, err):
        super().addFailure(test, err)
        self._record(test, "FAIL", self._exc_info_to_string(err, test).strip())

    def addError(self, test, err):
        super().addError(test, err)
        self._record(test, "ERROR", self._exc_info_to_string(err, test).strip())

    def addSkip(self, test, reason):
        super().addSkip(test, reason)
        self._record(test, "NOT_RUN", reason)

    def addExpectedFailure(self, test, err):
        super().addExpectedFailure(test, err)
        self._record(test, "FAIL", "xfail inesperado en esta suite")

    def addUnexpectedSuccess(self, test):
        super().addUnexpectedSuccess(test)
        self._record(test, "FAIL", "unexpected success")


def collect_meta():
    meta = {}
    for name in MODULES:
        mod = __import__(name)
        for method, entry in getattr(mod, "CASE_META", {}).items():
            meta[method] = dict(entry, module=name)
    return meta


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--json", default=os.path.join(C.PACKAGE_DIR, "RESULTADOS.json"))
    ap.add_argument("--log", default=None)
    args = ap.parse_args(argv)

    loader = unittest.TestLoader()
    suite = unittest.TestSuite()
    for name in MODULES:
        suite.addTests(loader.loadTestsFromName(name))

    stream = io.StringIO()
    runner = unittest.TextTestRunner(
        stream=stream, verbosity=2, resultclass=RecordingResult
    )
    result = runner.run(suite)

    meta = collect_meta()
    cases = []
    for test_id, rec in sorted(result.records.items()):
        method = test_id.split(".")[-1]
        entry = meta.get(method, {})
        cases.append(
            {
                "case": entry.get("case", "UNMAPPED"),
                "test": test_id,
                "module": entry.get("module"),
                "status": rec["status"],
                "evidence_class": entry.get("evidence", "UNKNOWN"),
                "requirement": entry.get("requirement", ""),
                "duration_s": rec["duration_s"],
                "detail": rec["detail"],
            }
        )

    summary = {"total": len(cases)}
    for label in ("PASS", "FAIL", "ERROR", "NOT_RUN"):
        summary[label.lower()] = sum(1 for c in cases if c["status"] == label)

    not_run = [
        {"case": c["case"], "test": c["test"], "reason": c["detail"]}
        for c in cases
        if c["status"] == "NOT_RUN"
    ]

    payload = {
        "mission": "AT-01-R4",
        "objective": (
            "Corrección del doble flush y atribución del cierre nativo H3-A "
            "sobre la candidata AT-01-R3, con regresión completa de R3"
        ),
        "generated_utc": datetime.datetime.utcnow().strftime("%Y-%m-%dT%H:%M:%SZ"),
        "environment": C.env_summary(),
        "candidate": {
            "path": os.path.relpath(C.CANDIDATE_PATH, C.REPO_ROOT),
            "sha256": C.sha256_file(C.CANDIDATE_PATH),
            "probe_version": C.CAND.PROBE_VERSION,
            "provenance": C.CAND.CANDIDATE_PROVENANCE,
        },
        "frozen_source": {
            "path": os.path.relpath(C.FROZEN_PATH, C.REPO_ROOT),
            "commit": C.FROZEN_COMMIT,
            "git_blob": C.FROZEN_GIT_BLOB,
            "sha256_expected": C.FROZEN_SHA256,
            "sha256_observed": C.sha256_file(C.FROZEN_PATH),
            "sha256_matches": C.sha256_file(C.FROZEN_PATH) == C.FROZEN_SHA256,
        },
        "summary": summary,
        "cases": cases,
        "not_run": not_run,
        "scope_declarations": SCOPE_DECLARATIONS,
        "verdict": {
            "phase0_validated": False,
            "pc02_validated": False,
            "candidate_ready_for_independent_audit": result.wasSuccessful(),
            "basis": (
                "La candidata AT-01-R4 elimina el flush preventivo (un solo "
                "flush) y atribuye el fallo del cierre observando el flush interno: "
                "un fallo del flush ya no queda ambiguo y se libera el handle una "
                "sola vez; la evidencia es sintética y de libsndfile real en "
                "contenedor Linux. Android/Termux sigue sin medirse y no se "
                "declara validación alguna de Fase 0 ni de PC-02."
            ),
            "h3a_policy": (
                "un solo flush (el interno de close()) instrumentado para atribuir el "
                "fallo; sf_close despachado exactamente una vez"
            ),
            "h3b_policy": (
                "identidad (st_dev, st_ino) = defensa contra otro inodo; "
                "NO demuestra propiedad frente al mismo inodo"
            ),
        },
        "unittest_summary": {
            "tests_run": result.testsRun,
            "failures": len(result.failures),
            "errors": len(result.errors),
            "skipped": len(result.skipped),
            "was_successful": result.wasSuccessful(),
        },
    }

    text = stream.getvalue()
    print(text)
    print(json.dumps(summary, indent=2))
    for case in cases:
        if case["status"] in ("FAIL", "ERROR"):
            print("\n[%s] %s\n%s" % (case["status"], case["case"], case["detail"]))

    with open(args.json, "w", encoding="utf-8") as fh:
        json.dump(payload, fh, indent=2, ensure_ascii=False)
        fh.write("\n")

    if args.log:
        os.makedirs(os.path.dirname(args.log), exist_ok=True)
        with open(args.log, "w", encoding="utf-8") as fh:
            fh.write(text)
            fh.write("\n== RESUMEN ==\n")
            fh.write(json.dumps(summary, indent=2) + "\n")
            for case in cases:
                fh.write(
                    "[{status}] {case} ({evidence}) {test} {duration}s\n".format(
                        status=case["status"],
                        case=case["case"],
                        evidence=case["evidence_class"],
                        test=case["test"],
                        duration=case["duration_s"],
                    )
                )
                if case["detail"] and case["status"] != "PASS":
                    fh.write(case["detail"] + "\n")

    return 0 if result.wasSuccessful() else 1


if __name__ == "__main__":
    sys.exit(main())
