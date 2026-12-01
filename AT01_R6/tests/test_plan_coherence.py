# -*- coding: utf-8 -*-
"""
AT-01-R6 — COHERENCIA DEL PLAN DE EJECUCIÓN (`--plan`) CON EL ANCLAJE H3 IMPLEMENTADO.

Defecto que corrige R6: `build_plan_description()` seguía describiendo el anclaje de R4
(«abrir '/' como descriptor de directorio y recorrer componente a componente»), mientras
que el código de R5/R6 usa un ancla accesible y descenso relativo.

Estas pruebas comprueban dos cosas distintas y complementarias:

1. que el TEXTO del plan afirma lo que el código hace (y no afirma lo que no hace);
2. que esas afirmaciones se sostienen CONDUCTUALMENTE al ejecutar la validación con
   `os.open` instrumentado.

Ninguna prueba de este módulo toca Android/Termux, audio real ni `main()` con una
ubicación válida. Todo se ejecuta en Linux.
"""

import contextlib
import io
import json
import os
import re
import subprocess
import sys
import unittest

import common_at01_r6 as C

CASE_META = {
    "test_p01_plan_es_json_valido_y_no_ejecutado": {
        "case": "R6-P-01",
        "evidence": "REAL (subproceso --plan en el intérprete actual)",
        "requirement": "La salida de --plan sigue siendo JSON válido con status NOT_EXECUTED",
    },
    "test_p02_plan_no_describe_abrir_la_raiz_como_ancla": {
        "case": "R6-P-02",
        "evidence": "ESTÁTICO (texto del plan)",
        "requirement": "El plan ya no describe abrir '/' como ancla",
    },
    "test_p03_plan_describe_ancla_accesible_y_descenso_relativo": {
        "case": "R6-P-03",
        "evidence": "ESTÁTICO (texto del plan)",
        "requirement": "El plan describe la estrategia de anclaje accesible y el descenso relativo",
    },
    "test_p04_plan_no_atribuye_a_opath_capacidades_que_no_tiene": {
        "case": "R6-P-04",
        "evidence": "ESTÁTICO (texto del plan) + conductual en P-10",
        "requirement": "O_PATH sólo tránsito; nunca descriptor del destino",
    },
    "test_p05_plan_refleja_reapertura_obligatoria_con_o_rdonly": {
        "case": "R6-P-05",
        "evidence": "ESTÁTICO (texto del plan)",
        "requirement": "El plan declara la reapertura O_RDONLY obligatoria y el FAIL si no se logra",
    },
    "test_p06_realpath_es_solo_contraste_de_canonicidad": {
        "case": "R6-P-06",
        "evidence": "ESTÁTICO (texto del plan)",
        "requirement": "realpath no se presenta como sustituto del anclaje por descriptores",
    },
    "test_p07_plan_declara_limites_de_toctou_y_de_mismo_uid": {
        "case": "R6-P-07",
        "evidence": "ESTÁTICO (texto del plan)",
        "requirement": "Límites TOCTOU y de modificaciones del mismo UID declarados",
    },
    "test_p08_plan_deriva_de_las_constantes_del_codigo": {
        "case": "R6-P-08",
        "evidence": "ESTÁTICO (constantes del módulo)",
        "requirement": "Estrategia, flags y límites del plan son los mismos objetos que usa el código",
    },
    "test_p09_comportamiento_observado_coincide_con_el_plan": {
        "case": "R6-P-09",
        "evidence": "REAL (os.open instrumentado sobre un HOME temporal)",
        "requirement": "Sin apertura de '/', descenso con dir_fd y reapertura final O_RDONLY",
    },
    "test_p10_sin_o_rdonly_en_el_destino_el_resultado_es_fail": {
        "case": "R6-P-10",
        "evidence": "INYECCIÓN (O_RDONLY denegado, O_PATH permitido)",
        "requirement": "O_PATH no acredita contenido: FAIL, nunca PASS",
    },
    "test_p11_plan_no_promete_garantias_inexistentes": {
        "case": "R6-P-11",
        "evidence": "ESTÁTICO (texto del plan)",
        "requirement": "Sin promesas de atomicidad, exclusividad, inmunidad o protección universal",
    },
    "test_p12_r5_describia_la_raiz_y_r6_no": {
        "case": "R6-P-12",
        "evidence": "DIFERENCIAL (plan de R5 frente a plan de R6)",
        "requirement": "Regresión: el defecto existía en R5 y ya no existe en R6, con R5 intacta",
    },
    "test_p13_plan_no_tiene_efectos_secundarios": {
        "case": "R6-P-13",
        "evidence": "REAL (os.open instrumentado durante main con --plan)",
        "requirement": "El plan no abre directorios ni crea objetos",
    },
    "test_p14_plan_es_determinista": {
        "case": "R6-P-14",
        "evidence": "REAL (dos invocaciones en el mismo proceso)",
        "requirement": "El plan no cambia entre invocaciones",
    },
}

_PATRON_ABRIR_RAIZ = re.compile(
    r"""(abrir|apertura|open)\s*\(?\s*['"]/['"]""", re.IGNORECASE
)


def _plan():
    return C.CAND.build_plan_description()


def _aplanar_textos(obj, omitir_claves=()):
    """Todos los textos de una estructura JSON, opcionalmente omitiendo claves."""
    if isinstance(obj, dict):
        for k, v in obj.items():
            if k in omitir_claves:
                continue
            yield from _aplanar_textos(v, omitir_claves)
    elif isinstance(obj, (list, tuple)):
        for v in obj:
            yield from _aplanar_textos(v, omitir_claves)
    elif isinstance(obj, str):
        yield obj


class TestPlanCoherence(unittest.TestCase):
    # ------------------------------------------------------------------ P-01
    def test_p01_plan_es_json_valido_y_no_ejecutado(self):
        proc = subprocess.run(
            [sys.executable, "-B", C.CANDIDATE_PATH, "--plan"],
            capture_output=True,
            text=True,
            timeout=120,
        )
        self.assertEqual(proc.returncode, 0, proc.stderr[-800:])
        plan = json.loads(proc.stdout)
        self.assertEqual(plan["status"], "NOT_EXECUTED")
        self.assertEqual(plan["probe_version"], "1.5.2-at01r6")
        self.assertIn("operations_if_authorized", plan)
        self.assertIn("h3_anchor", plan)

    # ------------------------------------------------------------------ P-02
    def test_p02_plan_no_describe_abrir_la_raiz_como_ancla(self):
        plan = _plan()
        for i, op in enumerate(plan["operations_if_authorized"]):
            self.assertIsNone(
                _PATRON_ABRIR_RAIZ.search(op),
                f"operación {i} del plan describe abrir '/': {op!r}",
            )
        # En el bloque estructurado del anclaje tampoco puede afirmarse.
        for texto in _aplanar_textos(plan["h3_anchor"], omitir_claves=("limits",)):
            self.assertIsNone(
                _PATRON_ABRIR_RAIZ.search(texto),
                f"el plan describe abrir '/' en h3_anchor: {texto!r}",
            )
        self.assertIs(plan["h3_anchor"]["root_slash_used"], False)
        self.assertIn("nunca", plan["h3_anchor"]["anchor_selection"].lower())

    # ------------------------------------------------------------------ P-03
    def test_p03_plan_describe_ancla_accesible_y_descenso_relativo(self):
        plan = _plan()
        ancla = plan["h3_anchor"]
        self.assertEqual(ancla["strategy"], C.CAND.H3_R5_STRATEGY)
        self.assertIn("ancestro", ancla["anchor_selection"].lower())
        self.assertIn("padre de la raíz permitida", ancla["anchor_selection"])
        descenso = ancla["descent"].lower()
        self.assertIn("componente a componente", descenso)
        self.assertIn("dir_fd", descenso)
        self.assertIn("openat", descenso)
        # Las operaciones visibles al usuario describen lo mismo.
        ops = " ".join(plan["operations_if_authorized"]).lower()
        self.assertIn("ancla", ops)
        self.assertIn("dir_fd", ops)
        self.assertIn("componente a componente", ops)

    # ------------------------------------------------------------------ P-04
    def test_p04_plan_no_atribuye_a_opath_capacidades_que_no_tiene(self):
        ancla = _plan()["h3_anchor"]
        politica = (ancla["opath_policy"] + " " + ancla["flags"]["opath_policy"]).lower()
        self.assertIn("tránsito", politica)
        self.assertIn("no permite leer", politica)
        self.assertIn("nunca se acepta como descriptor del destino", politica)
        # El destino no puede describirse como abierto con O_PATH.
        self.assertNotIn("O_PATH", ancla["destination_reopen_flags"])
        self.assertEqual(ancla["destination_reopen_flags"], C.CAND.H3_FLAGS_READONLY_LABEL)
        self.assertIn("O_PATH", ancla["flags"]["opath"])

    # ------------------------------------------------------------------ P-05
    def test_p05_plan_refleja_reapertura_obligatoria_con_o_rdonly(self):
        ancla = _plan()["h3_anchor"]
        self.assertIn("obligatoriamente", ancla["destination_reopen"].lower())
        self.assertIn("O_RDONLY", ancla["destination_reopen"])
        self.assertIn("FAIL", ancla["destination_reopen"])
        self.assertEqual(
            ancla["destination_reopen_flags"], C.CAND.H3_FLAGS_READONLY_LABEL
        )
        # La etiqueta corresponde a los flags que el módulo usa de verdad.
        flags = C.CAND._h3_dir_flags_readonly()
        self.assertEqual(flags & os.O_ACCMODE, os.O_RDONLY)
        self.assertTrue(flags & os.O_DIRECTORY)
        self.assertTrue(flags & os.O_NOFOLLOW)
        self.assertFalse(flags & getattr(os, "O_PATH", 0))

    # ------------------------------------------------------------------ P-06
    def test_p06_realpath_es_solo_contraste_de_canonicidad(self):
        ancla = _plan()["h3_anchor"]
        rol = ancla["realpath_role"].lower()
        self.assertIn("contrasta", rol)
        self.assertIn("no es mecanismo de anclaje", rol)
        validacion = " ".join(ancla["anchor_validation"]).lower()
        self.assertIn("realpath", validacion)
        self.assertIn("no se usa para abrir", validacion)
        # Coherencia con la limitación declarada del módulo.
        self.assertTrue(
            any("realpath" in lim for lim in ancla["limits"]),
            "los límites deben mencionar el papel de realpath",
        )

    # ------------------------------------------------------------------ P-07
    def test_p07_plan_declara_limites_de_toctou_y_de_mismo_uid(self):
        ancla = _plan()["h3_anchor"]
        self.assertIn("no se elimina", ancla["toctou"].lower())
        self.assertIn("toctou", ancla["toctou"].lower())
        mismo_uid = ancla["same_uid"].lower()
        self.assertTrue(
            "sin inmunidad" in mismo_uid or "no hay inmunidad" in mismo_uid, mismo_uid
        )
        self.assertIn("mismo uid", ancla["same_uid"].lower())
        self.assertEqual(ancla["limits"], list(C.CAND.H3_R5_LIMITS))
        self.assertTrue(any("TOCTOU" in lim for lim in ancla["limits"]))
        self.assertTrue(any("MISMO UID" in lim for lim in ancla["limits"]))

    # ------------------------------------------------------------------ P-08
    def test_p08_plan_deriva_de_las_constantes_del_codigo(self):
        plan = _plan()
        ancla = plan["h3_anchor"]
        self.assertEqual(ancla["strategy"], C.CAND.H3_R5_STRATEGY)
        self.assertEqual(ancla["flags"]["readonly"], C.CAND.H3_FLAGS_READONLY_LABEL)
        self.assertEqual(ancla["flags"]["opath"], C.CAND.H3_FLAGS_OPATH_LABEL)
        self.assertEqual(set(ancla["claims"]), set(C.CAND.H3_PLAN_CLAIMS))
        for clave, texto in C.CAND.H3_PLAN_CLAIMS.items():
            self.assertEqual(ancla["claims"][clave], texto)
        self.assertEqual(plan["probe_version"], C.CAND.PROBE_VERSION)
        # Las etiquetas describen flags que existen de verdad en este sistema.
        self.assertTrue(C.CAND._h3_dir_flags_opath(), "la plataforma debe exponer O_PATH para esta comprobación")

    # ------------------------------------------------------------------ P-09
    def test_p09_comportamiento_observado_coincide_con_el_plan(self):
        plan = _plan()["h3_anchor"]
        with C.home_temporal() as home:
            destino = C.preparar_estructura(home, "fase0_plan")
            with C.registrar_os_open() as llamadas:
                ok, res, rep = C.validar(destino)
            self.assertTrue(ok, rep.get("reason"))
            os.close(res[0])

        self.assertEqual(rep["status"], "PASS")
        # 1. Jamás se abre '/'.
        self.assertEqual([c for c in llamadas if c["path"] == "/"], [])
        self.assertFalse(any(c["path"] == "" for c in llamadas))
        # 2. Solo el ancla se abre por ruta; el resto es relativo (dir_fd no nulo).
        sin_dirfd = [c for c in llamadas if c["dir_fd"] is None]
        self.assertEqual(len(sin_dirfd), 1, sin_dirfd)
        self.assertEqual(sin_dirfd[0]["path"], rep["anchor_path"])
        # 3. Cada componente se abre una vez y con dir_fd.
        con_dirfd = [c for c in llamadas if c["dir_fd"] is not None]
        componentes = [c["name"] for c in rep["components"]]
        aperturas_comp = [c for c in llamadas if c["path"] in componentes and c["dir_fd"] is not None]
        self.assertEqual(len(aperturas_comp), len(componentes))
        # 4. La reapertura final del destino es con O_RDONLY y sin O_PATH.
        reaperturas = [c for c in llamadas if c["path"] == "." and c["dir_fd"] is not None]
        self.assertEqual(len(reaperturas), 1, reaperturas)
        flags = reaperturas[0]["flags"]
        self.assertEqual(flags & os.O_ACCMODE, os.O_RDONLY)
        self.assertTrue(flags & os.O_DIRECTORY)
        self.assertTrue(flags & os.O_NOFOLLOW)
        self.assertFalse(flags & getattr(os, "O_PATH", 0))
        self.assertEqual(plan["destination_reopen_flags"], C.CAND.H3_FLAGS_READONLY_LABEL)
        # 5. Ningún descriptor de tránsito quedó abierto.
        self.assertTrue(rep["descriptors_closed"])
        self.assertGreater(len(con_dirfd), 0)

    # ------------------------------------------------------------------ P-10
    def test_p10_sin_o_rdonly_en_el_destino_el_resultado_es_fail(self):
        # Todo lo que no sea O_PATH se deniega: el código cae a O_PATH para atravesar,
        # pero el destino ya no puede reabrirse con O_RDONLY.
        def denegar_si_no_es_opath(path, flags, dir_fd):
            return not (flags & getattr(os, "O_PATH", 0))

        with C.home_temporal() as home:
            destino = C.preparar_estructura(home, "fase0_opath")
            with C.denegar_os_open(denegar_si_no_es_opath):
                ok, res, rep = C.validar(destino)
        self.assertFalse(ok, "sin O_RDONLY en el destino no puede declararse PASS")
        self.assertEqual(rep["status"], "FAIL")
        self.assertIn("O_PATH no basta", rep["reason"])
        self.assertFalse(rep["empty_dir_confirmed"])
        self.assertFalse(rep["destination_identity_confirmed"])
        # El plan ya advierte exactamente de esto.
        self.assertIn("O_PATH no basta", _plan()["h3_anchor"]["destination_reopen"])

    # ------------------------------------------------------------------ P-11
    def test_p11_plan_no_promete_garantias_inexistentes(self):
        plan = _plan()
        textos = [t.lower() for t in _aplanar_textos(plan)]
        prohibidas = [
            "protección universal",
            "inmunidad total",
            "elimina el toctou",
            "elimina la ventana",
            "atómico",
            "atomicidad",
            "exclusividad garantizada",
            "imposible de sustituir",
        ]
        for prohibida in prohibidas:
            for texto in textos:
                self.assertNotIn(prohibida, texto, f"el plan promete «{prohibida}»")
        # Y las declaraciones negativas sí están presentes.
        mismo_uid = plan["h3_anchor"]["same_uid"].lower()
        self.assertTrue(
            "sin inmunidad" in mismo_uid or "no hay inmunidad" in mismo_uid, mismo_uid
        )
        self.assertIn("no se elimina", plan["h3_anchor"]["toctou"].lower())

    # ------------------------------------------------------------------ P-12
    def test_p12_r5_describia_la_raiz_y_r6_no(self):
        self.assertEqual(
            C.sha256_file(C.R5_CANDIDATE_PATH),
            C.R5_CANDIDATE_SHA256,
            "la candidata R5 debe permanecer intacta",
        )
        plan_r5 = C.CAND_R5.build_plan_description()
        self.assertIn("Abrir '/'", plan_r5["operations_if_authorized"][0])
        plan_r6 = _plan()
        self.assertNotIn("Abrir '/'", " ".join(plan_r6["operations_if_authorized"]))
        self.assertNotIn("h3_anchor", plan_r5, "R5 no tenía bloque estructurado de anclaje")

    # ------------------------------------------------------------------ P-13
    def test_p13_plan_no_tiene_efectos_secundarios(self):
        with C.registrar_os_open() as llamadas:
            buf = io.StringIO()
            with contextlib.redirect_stdout(buf):
                rc = C.CAND.main(["--plan"])
        self.assertEqual(rc, 0)
        json.loads(buf.getvalue())
        directorios = [c for c in llamadas if c["flags"] & os.O_DIRECTORY]
        self.assertEqual(directorios, [], "el plan no debe abrir directorios")
        self.assertEqual(
            [c for c in llamadas if c["path"] == "/"], [], "el plan no debe abrir '/'"
        )

    # ------------------------------------------------------------------ P-14
    def test_p14_plan_es_determinista(self):
        a = _plan()
        b = _plan()
        self.assertEqual(a, b)
        self.assertEqual(
            json.dumps(a, sort_keys=True), json.dumps(b, sort_keys=True)
        )


if __name__ == "__main__":
    unittest.main()
