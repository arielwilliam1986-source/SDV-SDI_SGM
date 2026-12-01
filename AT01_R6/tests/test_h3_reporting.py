# -*- coding: utf-8 -*-
"""
AT-01-R5 / ALANCE B — INFORME y ERRORES.

Un fallo de validación de una ubicación no debe quedar oculto porque el intento
posterior de escribir `--json-out` termine en traceback. Bajo prueba:

  - el resultado de cada ubicación se conserva íntegro;
  - el fallo de escritura del JSON se captura y se registra;
  - el informe diagnóstico se emite siempre por stdout;
  - no se declara PASS si la escritura exigida falla;
  - KeyboardInterrupt / SystemExit NO se capturan (contrato H2 intacto);
  - no se sobrescribe ningún artefacto existente (O_EXCL se conserva).
"""

import contextlib
import io
import json
import os
import unittest

import common_at01_r6 as C

CASE_META = {
    "test_b01_escritura_exclusiva_correcta_y_sin_sobrescritura": {
        "case": "R5-B-01",
        "evidence": "REAL (sistema de archivos del contenedor)",
        "requirement": "O_EXCL y no sobrescritura de artefactos",
    },
    "test_b02_fallo_de_escritura_por_destino_no_vacio_no_lanza": {
        "case": "R5-B-02",
        "evidence": "REAL",
        "requirement": "El fallo de --json-out se captura y se registra",
    },
    "test_b03_fallo_de_escritura_por_ruta_inexistente_no_lanza": {
        "case": "R5-B-03",
        "evidence": "REAL",
        "requirement": "Errores de acceso/ausencia no se convierten en PASS",
    },
    "test_b04_main_conserva_el_diagnostico_con_doble_fallo": {
        "case": "R5-B-04",
        "evidence": "REAL (validación H3 real + escritura real)",
        "requirement": "Fallo simultáneo de validación y de escritura JSON",
    },
    "test_b05_el_motivo_original_sobrevive_al_fallo_de_escritura": {
        "case": "R5-B-05",
        "evidence": "INYECCIÓN (ubicación simulada FAIL + escritura real fallida)",
        "requirement": "Conservación del diagnóstico original",
    },
    "test_b06_pass_no_declarable_si_falla_la_escritura_exigida": {
        "case": "R5-B-06",
        "evidence": "INYECCIÓN (ubicación simulada PASS + escritura real fallida)",
        "requirement": "Sin PASS cuando falla la evidencia canónica",
    },
    "test_b07_base_exceptions_no_se_ocultan": {
        "case": "R5-B-07",
        "evidence": "INYECCIÓN (KeyboardInterrupt / SystemExit)",
        "requirement": "H2: no ocultar BaseException",
    },
    "test_b08_main_no_fuga_descriptores": {
        "case": "R5-B-08",
        "evidence": "KERNEL (/proc/self/fd)",
        "requirement": "Cierre de descriptores en todos los caminos",
    },
}


class TestH3Informe(unittest.TestCase):
    def _capturar_main(self, argv):
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            rc = C.CAND.main(argv)
        return rc, buf.getvalue()

    @unittest.skipUnless(C.HAVE_REAL_STACK, "requiere cffi + numpy + soundfile")
    def test_b01_escritura_exclusiva_correcta_y_sin_sobrescritura(self):
        with C.home_temporal() as home:
            destino = os.path.join(home, "fase0_salida")
            os.mkdir(destino)
            ruta = os.path.join(destino, "resultado.json")
            payload = {"probe_id": "PC-02", "status": "UNKNOWN"}
            r1 = C.CAND._attempt_json_out(ruta, payload)
            self.assertTrue(r1["written"])
            with open(ruta, encoding="utf-8") as fh:
                self.assertEqual(json.load(fh), payload)
            r2 = C.CAND._attempt_json_out(ruta, payload)
            self.assertFalse(r2["written"])
            # Tras la primera escritura el directorio deja de estar vacío, por lo que
            # la segunda pasada se rechaza antes de llegar a O_EXCL. En ambos casos el
            # resultado es el mismo: no se sobrescribe nada (fail-closed).
            self.assertIn(r2["error_type"], ("RuntimeError", "FileExistsError"))
            with open(ruta, encoding="utf-8") as fh:
                self.assertEqual(json.load(fh), payload, "se sobrescribió el artefacto")

    @unittest.skipUnless(C.HAVE_REAL_STACK, "requiere cffi + numpy + soundfile")
    def test_b02_fallo_de_escritura_por_destino_no_vacio_no_lanza(self):
        with C.home_temporal() as home:
            destino = os.path.join(home, "fase0_lleno")
            os.mkdir(destino)
            with open(os.path.join(destino, "x"), "w", encoding="utf-8") as fh:
                fh.write("x")
            r = C.CAND._attempt_json_out(
                os.path.join(destino, "salida.json"), {"a": 1}
            )
            self.assertFalse(r["written"])
            self.assertEqual(r["error_type"], "RuntimeError")
            self.assertIn("NO está vacío", r["error"])
            self.assertTrue(r["diagnostic_preserved"])

    @unittest.skipUnless(C.HAVE_REAL_STACK, "requiere cffi + numpy + soundfile")
    def test_b03_fallo_de_escritura_por_ruta_inexistente_no_lanza(self):
        with C.home_temporal() as home:
            ruta = os.path.join(home, "fase0_inexistente", "salida.json")
            r = C.CAND._attempt_json_out(ruta, {"a": 1})
            self.assertFalse(r["written"])
            self.assertIn(r["error_type"], ("RuntimeError",))
            self.assertNotEqual(r["error"], "")

    @unittest.skipUnless(C.HAVE_REAL_STACK, "requiere cffi + numpy + soundfile")
    def test_b04_main_conserva_el_diagnostico_con_doble_fallo(self):
        with C.home_temporal() as home:
            lleno = os.path.join(home, "fase0_lleno")
            os.mkdir(lleno)
            with open(os.path.join(lleno, "x"), "w", encoding="utf-8") as fh:
                fh.write("x")
            rc, salida = self._capturar_main(
                [
                    "--ejecutar-sonda-fase0",
                    "--dir-privado",
                    os.path.join(home, "fase0_ausente"),
                    "--json-out",
                    os.path.join(lleno, "salida.json"),
                ]
            )
            out = json.loads(salida)
            self.assertEqual(rc, 1)
            loc = out["locations"]["termux_privado"]
            self.assertEqual(loc["status"], "FAIL")
            self.assertIn("inaccesible o inexistente", loc["reason"])
            self.assertFalse(out["json_out"]["written"])
            self.assertFalse(os.path.exists(os.path.join(lleno, "salida.json")))
            self.assertNotEqual(out["status"], "PASS")

    @unittest.skipUnless(C.HAVE_REAL_STACK, "requiere cffi + numpy + soundfile")
    def test_b05_el_motivo_original_sobrevive_al_fallo_de_escritura(self):
        motivo = "motivo original de la ubicación (H3 simulado)"
        falso = {
            "location_label": "termux_privado",
            "status": "FAIL",
            "reason": motivo,
            "generated_artifacts": [],
        }
        with C.home_temporal() as home:
            lleno = os.path.join(home, "fase0_lleno")
            os.mkdir(lleno)
            with open(os.path.join(lleno, "x"), "w", encoding="utf-8") as fh:
                fh.write("x")
            with C.patch_attr(C.CAND, "_run_pc02_on_location", lambda *a, **k: dict(falso)):
                rc, salida = self._capturar_main(
                    [
                        "--ejecutar-sonda-fase0",
                        "--dir-privado",
                        os.path.join(home, "fase0_irrelevante"),
                        "--json-out",
                        os.path.join(lleno, "salida.json"),
                    ]
                )
            out = json.loads(salida)
            self.assertEqual(rc, 1)
            self.assertEqual(out["locations"]["termux_privado"]["reason"], motivo)
            self.assertFalse(out["json_out"]["written"])

    @unittest.skipUnless(C.HAVE_REAL_STACK, "requiere cffi + numpy + soundfile")
    def test_b06_pass_no_declarable_si_falla_la_escritura_exigida(self):
        falso = {
            "location_label": "termux_privado",
            "status": "PASS",
            "generated_artifacts": [],
        }
        with C.home_temporal() as home:
            lleno = os.path.join(home, "fase0_lleno")
            os.mkdir(lleno)
            with open(os.path.join(lleno, "x"), "w", encoding="utf-8") as fh:
                fh.write("x")
            with C.patch_attr(C.CAND, "_run_pc02_on_location", lambda *a, **k: dict(falso)):
                rc, salida = self._capturar_main(
                    [
                        "--ejecutar-sonda-fase0",
                        "--dir-privado",
                        os.path.join(home, "fase0_irrelevante"),
                        "--json-out",
                        os.path.join(lleno, "salida.json"),
                    ]
                )
            out = json.loads(salida)
            self.assertEqual(rc, 1)
            self.assertNotEqual(out["status"], "PASS")
            self.assertEqual(out["status"], "UNKNOWN")
            self.assertIn("json-out", out["status_reason"])

    @unittest.skipUnless(C.HAVE_REAL_STACK, "requiere cffi + numpy + soundfile")
    def test_b07_base_exceptions_no_se_ocultan(self):
        with C.home_temporal() as home:
            destino = os.path.join(home, "fase0_salida")
            os.mkdir(destino)
            ruta = os.path.join(destino, "salida.json")

            for exc_type in (KeyboardInterrupt, SystemExit):
                def lanzar(_p, _d, _t=exc_type):
                    raise _t()

                with C.patch_attr(C.CAND, "_write_json_exclusive", lanzar):
                    with self.assertRaises(exc_type):
                        C.CAND._attempt_json_out(ruta, {"a": 1})

    @unittest.skipUnless(C.HAVE_REAL_STACK, "requiere cffi + numpy + soundfile")
    def test_b08_main_no_fuga_descriptores(self):
        self.assertTrue(C.HAVE_PROCFS, "se requiere /proc/self/fd")
        with C.home_temporal() as home:
            lleno = os.path.join(home, "fase0_lleno")
            os.mkdir(lleno)
            with open(os.path.join(lleno, "x"), "w", encoding="utf-8") as fh:
                fh.write("x")
            argv = [
                "--ejecutar-sonda-fase0",
                "--dir-privado",
                os.path.join(home, "fase0_ausente"),
                "--json-out",
                os.path.join(lleno, "salida.json"),
            ]
            base = C.open_fd_count()
            for _ in range(3):
                self._capturar_main(argv)
            self.assertEqual(base, C.open_fd_count())
