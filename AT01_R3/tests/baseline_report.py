# -*- coding: utf-8 -*-
"""
Línea base verificable de la candidata: B1 y B2 sobre un WAV sintético con
libsndfile real. Imprime el resultado completo de cada evaluador en JSON.

No llama a `main()`, no ejecuta la sonda completa ni ninguna ruta Android/Termux.

    python3 -B AT01_R3/tests/baseline_report.py
"""

import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import common_at01_r3 as C


def main():
    if not C.HAVE_REAL_STACK:
        print(json.dumps({"status": "NOT_RUN", "reason": "cffi/numpy/soundfile"},
                         indent=2))
        return 2
    with C.synthetic_workspace() as info:
        b1 = C.CAND._evaluate_b1_independent(
            C.sf, C.np, info["dir_fd"], info["name"], info["ref"], info["ref_diag"]
        )
        b2 = C.CAND._evaluate_b2_independent(
            C.sf, C.np, info["dir_fd"], info["name"], info["ref"], info["ref_diag"]
        )
    report = {
        "environment": C.env_summary(),
        "candidate": {
            "path": os.path.relpath(C.CANDIDATE_PATH, C.REPO_ROOT),
            "probe_version": C.CAND.PROBE_VERSION,
            "sha256": C.sha256_file(C.CANDIDATE_PATH),
        },
        "B1": b1,
        "B2": b2,
        "aggregate": C.CAND._aggregate_statuses([b1["status"], b2["status"]]),
    }
    print(json.dumps(report, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
