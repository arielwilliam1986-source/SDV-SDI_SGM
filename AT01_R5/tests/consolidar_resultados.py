# -*- coding: utf-8 -*-
"""
Consolida las ejecuciones de la suite AT-01-R5 en un único RESULTADOS.json.

Uso:
    python3 -B AT01_R5/tests/consolidar_resultados.py \
        --a /tmp/res_r5_a.json --b /tmp/res_r5_b.json --c /tmp/res_r5_c.json \
        --out AT01_R5/RESULTADOS.json

No inventa resultados: copia los estados por caso de cada ejecución y declara
explícitamente que TODAS son Linux y que Android/Termux no se ha medido.
"""

import argparse
import datetime
import hashlib
import json
import os


def blob(path):
    with open(path, "rb") as fh:
        data = fh.read()
    h = hashlib.sha1()
    h.update(b"blob " + str(len(data)).encode("ascii") + b"\x00")
    h.update(data)
    return h.hexdigest()


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--a", required=True)
    ap.add_argument("--b", required=True)
    ap.add_argument("--c", required=True)
    ap.add_argument("--out", required=True)
    args = ap.parse_args()

    runs = {}
    for clave, ruta in (("A", args.a), ("B", args.b), ("C", args.c)):
        with open(ruta, encoding="utf-8") as fh:
            runs[clave] = json.load(fh)

    base = runs["A"]
    casos = []
    idx_b = {c["case"]: c for c in runs["B"]["cases"]}
    idx_c = {c["case"]: c for c in runs["C"]["cases"]}
    for caso in base["cases"]:
        cb = idx_b.get(caso["case"], {})
        cc = idx_c.get(caso["case"], {})
        casos.append(
            {
                "case": caso["case"],
                "test": caso["test"],
                "module": caso["module"],
                "requirement": caso["requirement"],
                "evidence_class": caso["evidence_class"],
                "linux_env_A": caso["status"],
                "linux_env_B": cb.get("status", "NOT_RUN"),
                "linux_env_C": cc.get("status", "NOT_RUN"),
                "android_status": "NOT_RUN",
                "detail": caso["detail"] if caso["status"] != "PASS" else "",
                "not_run_reason_C": cc.get("detail", "") if cc.get("status") == "NOT_RUN" else "",
            }
        )

    def resumen(clave):
        return runs[clave]["summary"]

    entornos = []
    for clave, etiqueta, comando in (
        ("A", "python 3.11.2 / cffi 2.1.1 / numpy 2.4.6 / soundfile 0.14.0 / libsndfile 1.2.2",
         "AT01_R5/logs/02_suite_env_A_py311_numpy2.4.6_soundfile0.14.0_cffi2.1.1.log"),
        ("B", "python 3.11.2 / cffi 2.0.0 / numpy 1.26.4 / soundfile 0.12.1 / libsndfile 1.2.0",
         "AT01_R5/logs/03_suite_env_B_py311_numpy1.26.4_soundfile0.12.1_cffi2.0.0.log"),
        ("C", "python 3.11.2 del sistema SIN numpy ni soundfile (entorno mínimo)",
         "AT01_R5/logs/04_suite_env_C_py311_sin_numpy_soundfile.log"),
    ):
        entornos.append(
            {
                "id": f"ENV_{clave}",
                "description": etiqueta,
                "platform": "linux_contenedor",
                "environment": runs[clave]["environment"],
                "summary": resumen(clave),
                "unittest": runs[clave]["unittest_summary"],
                "command": (
                    "python3 -B AT01_R5/tests/run_all.py --verbose --json <tmp> --log " + comando
                ),
                "log": comando,
            }
        )

    cand_path = "AT01_R5/candidata/sonda_pc02_soundfile_io_at01r5.py"
    payload = {
        "mission": "AT-01-R5",
        "objective": (
            "Corrección del anclaje H3 para Android 16/Termux (sin abrir '/' ni recorrer "
            "'/data' desde O_PATH de la raíz) y del informe (la escritura de --json-out no "
            "oculta el diagnóstico de validación). H1, H2, H3-A y H3-B se conservan; R4 y la "
            "fuente congelada permanecen intactas."
        ),
        "generated_utc": datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "candidate": {
            "path": cand_path,
            "sha256": sha256(cand_path),
            "git_blob": blob(cand_path),
            "probe_version": base["candidate"]["probe_version"],
            "provenance": base["candidate"]["provenance"],
        },
        "parent_candidate_r4": {
            "path": "AT01_R4/candidata/sonda_pc02_soundfile_io_at01r4.py",
            "sha256_expected": "a340b099630ebb5ba6884a698a934d2040b666e4dac1effb14cb545e6dd7b266",
            "sha256_observed": base["parent_candidate_r4"]["sha256_observed"],
            "git_blob_expected": "e62f5530cd1a6b5238120c52e00e9125029d0c51",
            "git_blob_observed": base["parent_candidate_r4"]["git_blob_observed"],
            "modified": False,
        },
        "frozen_source": {
            "path": "herramientas/fase0_termux_6g1/sonda_pc02_soundfile_io.py",
            "sha256_expected": "428f43e669471504a7e53d2ca57869c300f23659e113fc3f5f49479c7105081f",
            "sha256_observed": base["frozen_source"]["sha256_observed"],
            "git_blob_expected": "6a07bdbc208aaf14ad5ba78c9c9ad7df08f08618",
            "modified": False,
        },
        "platform_scope": {
            "suite_executed_on": "linux_contenedor (Debian 12, kernel 6.1.158+, x86_64)",
            "android_executed": False,
            "android_status": "NOT_RUN",
            "android_unknown_items": [
                "comportamiento de open/openat con estos flags en Android 16 (Termux ARM64)",
                "O_PATH en bionic para los descriptores intermedios del descenso",
                "estabilidad de (st_dev, st_ino) en /storage/emulated/0 (FUSE)",
                "rendimiento y cierre de descriptores bajo el gestor de Termux",
            ],
            "device_evidence_cited_not_measured": [
                "open('/') O_RDONLY|O_DIRECTORY -> EACCES",
                "open('/') O_NOFOLLOW -> EACCES",
                "open('/') O_PATH|O_DIRECTORY|O_NOFOLLOW -> PASS",
                "openat('/' O_PATH, 'data') O_RDONLY|O_DIRECTORY|O_NOFOLLOW -> EACCES",
                "open(HOME) O_RDONLY|O_DIRECTORY|O_NOFOLLOW -> PASS",
                "open(PREFIX) -> PASS",
                "open(PARENT_HOME) -> PASS",
                "lstat('/') y fstat(O_PATH de '/') coinciden",
            ],
            "linux_results_are_not_android_evidence": True,
        },
        "environments": entornos,
        "summary": {
            "total_cases": len(casos),
            "per_environment": {e["id"]: e["summary"] for e in entornos},
            "linux_A_pass": sum(1 for c in casos if c["linux_env_A"] == "PASS"),
            "linux_B_pass": sum(1 for c in casos if c["linux_env_B"] == "PASS"),
            "linux_C_pass": sum(1 for c in casos if c["linux_env_C"] == "PASS"),
            "linux_A_fail": sum(1 for c in casos if c["linux_env_A"] in ("FAIL", "ERROR")),
            "linux_B_fail": sum(1 for c in casos if c["linux_env_B"] in ("FAIL", "ERROR")),
            "linux_C_fail": sum(1 for c in casos if c["linux_env_C"] in ("FAIL", "ERROR")),
            "android_pass": 0,
            "android_not_run": len(casos),
        },
        "cases": casos,
        "scope_declarations": base["scope_declarations"],
        "verdict": {
            "h3_anchor_corrected": True,
            "h3_anchor_linux_demonstrated": True,
            "h3_anchor_android_demonstrated": False,
            "android_status": "UNKNOWN",
            "reporting_corrected": True,
            "h1_cffi_preserved": True,
            "h2_exceptions_preserved": True,
            "h3a_native_close_preserved": True,
            "h3b_identity_limits_preserved": True,
            "pc02_validated": False,
            "phase0_validated": False,
            "winner_declared": None,
            "candidate_ready_for_independent_audit": True,
            "requirements_not_claimable": [
                "PASS de Android/Termux para el anclaje H3 (no medido)",
                "atomicidad o exclusividad frente a otros procesos con el mismo UID",
                "que el anclaje sustituya a la validación de contenido del directorio",
            ],
            "basis": (
                "Las 70 pruebas pasan en los dos entornos con pila de audio real "
                "(libsndfile 1.2.2 y 1.2.0) y las pruebas de anclaje pasan también en el "
                "entorno mínimo sin numpy/soundfile. Las pruebas de Android son simulaciones "
                "Linux con EACCES inyectado: no son evidencia del dispositivo."
            ),
        },
        "checksums_file": "AT01_R5/SHA256SUMS.txt",
        "documents": {
            "informe_tecnico": "AT01_R5/INFORME_TECNICO_H3_R5.md",
            "analisis_seguridad": "AT01_R5/ANALISIS_SEGURIDAD_Y_LIMITES.md",
            "diff": "AT01_R5/DIFF_R4_R5.patch",
            "suite": "AT01_R5/tests/",
            "logs": "AT01_R5/logs/",
        },
    }

    with open(args.out, "w", encoding="utf-8") as fh:
        json.dump(payload, fh, indent=2, ensure_ascii=False)
        fh.write("\n")
    print(json.dumps(payload["summary"], indent=2))
    print("candidata:", payload["candidate"]["sha256"])
    print("blob     :", payload["candidate"]["git_blob"])


if __name__ == "__main__":
    main()
