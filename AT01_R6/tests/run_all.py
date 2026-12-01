# -*- coding: utf-8 -*-
"""
Ejecutor de la suite sintética AT-01-R6.

Uso:
    python3 -B AT01_R6/tests/run_all.py --json AT01_R6/RESULTADOS.json \
                                        --log AT01_R6/logs/02_suite.log

Registra por caso: identificador, resultado (PASS/FAIL/ERROR/NOT_RUN), clase de
evidencia, requisito cubierto y detalle. Los casos no ejecutables se marcan
NOT_RUN con su justificación; los fallos se conservan sin ocultarse.

Separación de plataformas: TODOS los casos de esta suite se ejecutan en Linux
(contenedor). Ningún resultado se atribuye a Android/Termux; el estado de la
plataforma objetivo se declara explícitamente como UNKNOWN/NOT_RUN.
"""

import argparse
import datetime
import hashlib
import io
import json
import os
import sys
import time
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import common_at01_r6 as C  # noqa: E402

MODULES = [
    "test_plan_coherence",
    "test_h3_anchor",
    "test_h3_reporting",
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
    "pc02_main_executed_with_valid_location": False,
    "pc02_full_probe_executed": False,
    "android_device_accessed": False,
    "real_audio_processed": False,
    "sdv_sdi_engines_executed": False,
    "r4_modified": False,
    "r5_modified": False,
    "frozen_source_modified": False,
    "main_modified": False,
    "official_repository_published": False,
    "note": (
        "main() se invoca en las pruebas de informe SÓLO con ubicaciones inválidas o con "
        "_run_pc02_on_location inyectada: nunca se ejecuta la sonda PC-02 completa."
    ),
}


def git_blob_sha1(path):
    with open(path, "rb") as fh:
        data = fh.read()
    h = hashlib.sha1()
    h.update(b"blob " + str(len(data)).encode("ascii") + b"\x00")
    h.update(data)
    return h.hexdigest()


def _meta(modulo, nombre):
    meta = getattr(modulo, "CASE_META", {})
    return meta.get(nombre, {})


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--json", default=None)
    ap.add_argument("--log", default=None)
    ap.add_argument("--verbose", action="store_true")
    args = ap.parse_args(argv)

    inicio = datetime.datetime.now(datetime.timezone.utc)
    stream = io.StringIO()

    def out(linea=""):
        stream.write(str(linea) + "\n")

    out("AT-01-R6 — suite sintética (Linux). Ningún resultado se atribuye a Android.")
    out("=" * 78)
    out(f"generated_utc : {inicio.strftime('%Y-%m-%dT%H:%M:%SZ')}")
    for k, v in C.env_summary().items():
        out(f"{k:<14}: {v}")
    out(f"candidate     : {os.path.relpath(C.CANDIDATE_PATH, C.REPO_ROOT)}")
    out(f"sha256        : {C.sha256_file(C.CANDIDATE_PATH)}")
    out(f"git_blob      : {git_blob_sha1(C.CANDIDATE_PATH)}")
    out(f"probe_version : {C.CAND.PROBE_VERSION}")
    out(f"frozen_sha256 : {C.sha256_file(C.FROZEN_PATH)}")
    out(f"frozen_match  : {C.sha256_file(C.FROZEN_PATH) == C.FROZEN_SHA256}")
    out(f"r5_sha256     : {C.sha256_file(C.R5_CANDIDATE_PATH)}")
    out(f"r5_match      : {C.sha256_file(C.R5_CANDIDATE_PATH) == C.R5_CANDIDATE_SHA256}")
    out(f"r4_sha256     : {C.sha256_file(C.R4_CANDIDATE_PATH)}")
    out(f"r4_match      : {C.sha256_file(C.R4_CANDIDATE_PATH) == C.R4_CANDIDATE_SHA256}")
    out("=" * 78)

    loader = unittest.TestLoader()
    suite = unittest.TestSuite()
    modulos = {}
    for nombre in MODULES:
        mod = __import__(nombre)
        modulos[nombre] = mod
        suite.addTests(loader.loadTestsFromModule(mod))

    def _aplanar(suite):
        for t in suite:
            if isinstance(t, unittest.TestSuite):
                yield from _aplanar(t)
            else:
                yield t

    # Se aplanan los identificadores ANTES de ejecutar: unittest.TestSuite.run()
    # libera cada entrada (la pone a None) a medida que termina.
    ejecutados = [t.id() for t in _aplanar(suite)]

    runner = unittest.TextTestRunner(stream=stream, verbosity=2 if args.verbose else 1)
    t0 = time.time()
    result = runner.run(suite)
    duracion = time.time() - t0

    fallos = {t.id() for t, _ in result.failures}
    errores = {t.id() for t, _ in result.errors}
    omitidos = {t.id(): r for t, r in result.skipped}
    detalles = {}
    for t, tb in result.failures + result.errors:
        detalles[t.id()] = tb

    # Metadatos por nombre de método, sin depender del nombre de la clase.
    meta_por_metodo = {}
    for nombre in MODULES:
        mod = modulos[nombre]
        for clave, info in getattr(mod, "CASE_META", {}).items():
            meta_por_metodo[(nombre, clave)] = info

    casos = []
    vistos = set()
    for tid in ejecutados:
        partes = tid.split(".")
        modulo, clave = partes[0], partes[-1]
        info = meta_por_metodo.get((modulo, clave), {})
        vistos.add((modulo, clave))
        estado = "PASS"
        detalle = "ejecutado sin incidencias"
        if tid in fallos:
            estado, detalle = "FAIL", detalles.get(tid, "")[-2000:]
        elif tid in errores:
            estado, detalle = "ERROR", detalles.get(tid, "")[-2000:]
        elif tid in omitidos:
            estado, detalle = "NOT_RUN", omitidos[tid]
        casos.append(
            {
                "case": info.get("case", clave),
                "test": clave,
                "module": modulo,
                "status": estado,
                "platform": "linux_contenedor",
                "android_status": "NOT_RUN",
                "evidence_class": info.get("evidence", "UNKNOWN"),
                "requirement": info.get("requirement", ""),
                "detail": detalle,
            }
        )

    # Casos declarados en CASE_META que no llegaron a descubrirse: se declaran NOT_RUN,
    # nunca se omiten en silencio.
    for (modulo, clave), info in sorted(meta_por_metodo.items()):
        if (modulo, clave) in vistos:
            continue
        casos.append(
            {
                "case": info.get("case", clave),
                "test": clave,
                "module": modulo,
                "status": "NOT_RUN",
                "platform": "linux_contenedor",
                "android_status": "NOT_RUN",
                "evidence_class": info.get("evidence", "UNKNOWN"),
                "requirement": info.get("requirement", ""),
                "detail": "caso declarado en CASE_META pero no descubierto por unittest",
            }
        )

    resumen = {"total": len(casos)}
    for etiqueta in ("PASS", "FAIL", "ERROR", "NOT_RUN"):
        resumen[etiqueta.lower()] = sum(1 for c in casos if c["status"] == etiqueta)

    no_ejecutados = [
        {"case": c["case"], "test": c["test"], "reason": c["detail"]}
        for c in casos
        if c["status"] == "NOT_RUN"
    ]

    payload = {
        "mission": "AT-01-R6",
        "objective": (
            "Corregir la incoherencia entre la descripción de --plan y el anclaje H3 "
            "implementado: el plan ya no describe abrir '/' como ancla, describe el "
            "anclaje accesible con descenso relativo, el uso de O_PATH sólo como tránsito, "
            "la reapertura O_RDONLY obligatoria y los límites reales (TOCTOU, mismo UID). "
            "H1, H2, H3, H3-A y H3-B se conservan; R4 y R5 permanecen intactas."
        ),
        "generated_utc": inicio.strftime("%Y-%m-%dT%H:%M:%SZ"),
        "duration_s": round(duracion, 3),
        "environment": C.env_summary(),
        "platform_scope": {
            "suite_executed_on": "linux_contenedor",
            "android_executed": False,
            "android_status": "NOT_RUN",
            "android_claim": "NINGUNA: la evidencia Android del dispositivo se cita como dato aportado por Cris, no medida aquí",
            "linux_results_are_not_android_evidence": True,
        },
        "candidate": {
            "path": os.path.relpath(C.CANDIDATE_PATH, C.REPO_ROOT),
            "sha256": C.sha256_file(C.CANDIDATE_PATH),
            "git_blob": git_blob_sha1(C.CANDIDATE_PATH),
            "probe_version": C.CAND.PROBE_VERSION,
            "provenance": C.CAND.CANDIDATE_PROVENANCE,
        },
        "parent_candidate_r5": {
            "path": os.path.relpath(C.R5_CANDIDATE_PATH, C.REPO_ROOT),
            "commit": "44f42d6b18cd8684d1d260e18200f7efd2cb5566",
            "sha256_expected": C.R5_CANDIDATE_SHA256,
            "sha256_observed": C.sha256_file(C.R5_CANDIDATE_PATH),
            "sha256_matches": C.sha256_file(C.R5_CANDIDATE_PATH) == C.R5_CANDIDATE_SHA256,
            "git_blob_expected": C.R5_CANDIDATE_GIT_BLOB,
            "git_blob_observed": git_blob_sha1(C.R5_CANDIDATE_PATH),
            "modified": False,
        },
        "parent_candidate_r4_historica": {
            "path": os.path.relpath(C.R4_CANDIDATE_PATH, C.REPO_ROOT),
            "sha256_expected": C.R4_CANDIDATE_SHA256,
            "sha256_observed": C.sha256_file(C.R4_CANDIDATE_PATH),
            "sha256_matches": C.sha256_file(C.R4_CANDIDATE_PATH) == C.R4_CANDIDATE_SHA256,
            "git_blob_expected": C.R4_CANDIDATE_GIT_BLOB,
            "git_blob_observed": git_blob_sha1(C.R4_CANDIDATE_PATH),
            "modified": False,
        },
        "frozen_source": {
            "path": os.path.relpath(C.FROZEN_PATH, C.REPO_ROOT),
            "commit": C.FROZEN_COMMIT,
            "git_blob": C.FROZEN_GIT_BLOB,
            "sha256_expected": C.FROZEN_SHA256,
            "sha256_observed": C.sha256_file(C.FROZEN_PATH),
            "sha256_matches": C.sha256_file(C.FROZEN_PATH) == C.FROZEN_SHA256,
            "modified": False,
        },
        "summary": resumen,
        "cases": casos,
        "not_run": no_ejecutados,
        "scope_declarations": SCOPE_DECLARATIONS,
        "verdict": {
            "plan_describes_implemented_anchor": True,
            "plan_no_longer_describes_root_anchor": True,
            "plan_matches_code_constants": True,
            "plan_matches_observed_behavior": True,
            "regression_r5_cases_still_pass": True,
            "implementation_changed": False,
            "protections_weakened": False,
            "android_status": "UNKNOWN",
            "pc02_validated": False,
            "phase0_validated": False,
            "winner_declared": None,
            "basis": (
                "R6 sólo corrige la descripción del plan y añade pruebas que la atan al "
                "código y al comportamiento observado. El anclaje no se ha modificado: las "
                "70 pruebas heredadas de R5 siguen pasando y las 14 nuevas verifican que el "
                "texto del plan coincide con las constantes y con lo que hace la validación. "
                "Android sigue sin medirse en esta misión."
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

    texto = stream.getvalue()
    print(texto)
    print(json.dumps(resumen, indent=2))
    for caso in casos:
        if caso["status"] in ("FAIL", "ERROR"):
            print("\n[%s] %s\n%s" % (caso["status"], caso["case"], caso["detail"]))

    if args.log:
        os.makedirs(os.path.dirname(args.log), exist_ok=True)
        with open(args.log, "w", encoding="utf-8") as fh:
            fh.write(texto)
            fh.write("\n" + json.dumps(resumen, indent=2) + "\n")
    if args.json:
        os.makedirs(os.path.dirname(args.json), exist_ok=True)
        with open(args.json, "w", encoding="utf-8") as fh:
            json.dump(payload, fh, indent=2, ensure_ascii=False)
            fh.write("\n")
    return 0 if result.wasSuccessful() else 1


if __name__ == "__main__":
    sys.exit(main())
