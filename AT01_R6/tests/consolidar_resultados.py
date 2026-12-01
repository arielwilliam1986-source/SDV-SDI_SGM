# -*- coding: utf-8 -*-
"""
Consolida las ejecuciones de la suite AT-01-R6 en un único RESULTADOS.json.

Uso:
    python3 -B AT01_R6/tests/consolidar_resultados.py \
        --a /tmp/res_r6_a.json --b /tmp/res_r6_b.json --c /tmp/res_r6_c.json \
        --out AT01_R6/RESULTADOS.json

No inventa resultados: copia el estado por caso de cada ejecución y declara que
TODAS son Linux y que Android/Termux no se ha medido.
"""

import argparse
import datetime
import hashlib
import json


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
    idx_b = {c["case"]: c for c in runs["B"]["cases"]}
    idx_c = {c["case"]: c for c in runs["C"]["cases"]}
    casos = []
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
                "not_run_reason_C": cc.get("detail", "")
                if cc.get("status") == "NOT_RUN"
                else "",
            }
        )

    entornos = []
    etiquetas = {
        "A": (
            "python 3.11.2 / cffi 2.1.1 / numpy 2.4.6 / soundfile 0.14.0 / libsndfile 1.2.2",
            "AT01_R6/logs/02_suite_env_A_py311_numpy2.4.6_soundfile0.14.0_cffi2.1.1.log",
        ),
        "B": (
            "python 3.11.2 / cffi 2.0.0 / numpy 1.26.4 / soundfile 0.12.1 / libsndfile 1.2.0",
            "AT01_R6/logs/03_suite_env_B_py311_numpy1.26.4_soundfile0.12.1_cffi2.0.0.log",
        ),
        "C": (
            "python 3.11.2 del sistema SIN numpy ni soundfile (entorno mínimo)",
            "AT01_R6/logs/04_suite_env_C_py311_sin_numpy_soundfile.log",
        ),
    }
    for clave in ("A", "B", "C"):
        desc, log = etiquetas[clave]
        entornos.append(
            {
                "id": f"ENV_{clave}",
                "description": desc,
                "platform": "linux_contenedor",
                "environment": runs[clave]["environment"],
                "summary": runs[clave]["summary"],
                "unittest": runs[clave]["unittest_summary"],
                "command": "python3 -B AT01_R6/tests/run_all.py --verbose --json <tmp> --log " + log,
                "log": log,
            }
        )

    cand_path = "AT01_R6/candidata/sonda_pc02_soundfile_io_at01r6.py"
    resumen_por_entorno = {e["id"]: e["summary"] for e in entornos}
    payload = {
        "mission": "AT-01-R6",
        "objective": base["objective"],
        "generated_utc": datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "candidate": {
            "path": cand_path,
            "sha256": sha256(cand_path),
            "git_blob": blob(cand_path),
            "probe_version": base["candidate"]["probe_version"],
            "provenance": base["candidate"]["provenance"],
        },
        "parent_candidate_r5": base["parent_candidate_r5"],
        "parent_candidate_r4_historica": base["parent_candidate_r4_historica"],
        "frozen_source": base["frozen_source"],
        "platform_scope": {
            "suite_executed_on": "linux_contenedor (Debian 12, kernel 6.1.158+, x86_64)",
            "android_executed": False,
            "android_status": "NOT_RUN",
            "android_unknown_items": [
                "comportamiento de open/openat con estos flags en Android 16 (Termux ARM64)",
                "O_PATH en bionic para los descriptores intermedios del descenso",
                "estabilidad de (st_dev, st_ino) en /storage/emulated/0 (FUSE)",
                "comportamiento de --plan en el dispositivo (sólo texto, sin syscalls)",
            ],
            "linux_results_are_not_android_evidence": True,
        },
        "environments": entornos,
        "summary": {
            "total_cases": len(casos),
            "per_environment": resumen_por_entorno,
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
        "verdict": dict(
            base["verdict"],
            candidate_ready_for_independent_audit=True,
            r6_accepted_by_cris=False,
            requirements_not_claimable=[
                "PASS de Android/Termux para el anclaje H3 o para --plan (no medido)",
                "que la coherencia del texto demuestre el comportamiento en el dispositivo",
                "atomicidad o exclusividad frente a procesos con el mismo UID",
            ],
        ),
        "checksums_file": "AT01_R6/SHA256SUMS.txt",
        "documents": {
            "informe_tecnico": "AT01_R6/INFORME_TECNICO_R6.md",
            "analisis_seguridad": "AT01_R6/ANALISIS_SEGURIDAD_Y_LIMITES.md",
            "diff": "AT01_R6/DIFF_R5_R6.patch",
            "suite": "AT01_R6/tests/",
            "logs": "AT01_R6/logs/",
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
