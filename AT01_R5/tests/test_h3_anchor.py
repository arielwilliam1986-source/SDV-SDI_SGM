# -*- coding: utf-8 -*-
"""
AT-01-R5 / H3 — ANCLAJE en Android 16 / Termux ARM64.

Evidencia del dispositivo que motiva la corrección:
  - open("/") con O_RDONLY|O_DIRECTORY  -> EACCES
  - open("/") con O_NOFOLLOW            -> EACCES
  - open("/") con O_PATH|O_DIRECTORY|O_NOFOLLOW -> PASS
  - openat("data") desde ese descriptor -> EACCES
  - open(HOME), open(PREFIX), open(PARENT_HOME) -> PASS

Estas pruebas se ejecutan SÓLO en Linux (contenedor). Simulan las denegaciones
del dispositivo inyectando OSError(EACCES) en `os.open`; NO son evidencia de
Android y no se declaran como tales. El estado de Android es UNKNOWN/NOT_RUN.
"""

import errno
import os
import stat
import unittest

import common_at01_r5 as C

EACCES = errno.EACCES

CASE_META = {
    "test_a01_raiz_denegada_no_impide_el_anclaje": {
        "case": "R5-A-01",
        "evidence": "SIMULACIÓN LINUX (EACCES inyectado en os.open('/'))",
        "requirement": "Apertura de raíz denegada; anclaje privado sin abrir '/'",
    },
    "test_a02_opath_no_resuelve_el_recorrido_descendiente": {
        "case": "R5-A-02",
        "evidence": "SIMULACIÓN LINUX (O_PATH permitido; descendientes y O_RDONLY denegados)",
        "requirement": "O_PATH sólo sirve para atravesar; el destino exige O_RDONLY",
    },
    "test_a03_anclaje_alternativo_padre_accesible_de_home": {
        "case": "R5-A-03",
        "evidence": "SIMULACIÓN LINUX (HOME denegado; padre accesible)",
        "requirement": "Anclaje desde un padre accesible con descenso relativo",
    },
    "test_a04_symlink_en_cada_componente": {
        "case": "R5-A-04",
        "evidence": "REAL (sistema de archivos del contenedor)",
        "requirement": "Rechazo de enlaces simbólicos en cualquier componente",
    },
    "test_a05_sustitucion_de_directorio_durante_la_validacion": {
        "case": "R5-A-05",
        "evidence": "INYECCIÓN (os.lstat devuelve otra identidad en la relectura)",
        "requirement": "Testigo TOCTOU: sustitución detectada",
    },
    "test_a06_identidad_lstat_fstat_discordante": {
        "case": "R5-A-06",
        "evidence": "INYECCIÓN (os.fstat devuelve otro inodo)",
        "requirement": "Comparación lstat/fstat obligatoria",
    },
    "test_a07_directorio_destino_no_vacio": {
        "case": "R5-A-07",
        "evidence": "REAL",
        "requirement": "El destino debe estar vacío",
    },
    "test_a08_directorio_inexistente": {
        "case": "R5-A-08",
        "evidence": "REAL",
        "requirement": "Un error de acceso/ausencia se declara como tal, nunca como PASS",
    },
    "test_a09_cierre_de_descriptores_en_todos_los_caminos": {
        "case": "R5-A-09",
        "evidence": "KERNEL (/proc/self/fd)",
        "requirement": "Cierre de descriptores en todos los caminos",
    },
}


class TestH3Anclaje(unittest.TestCase):
    # -- A-01 ---------------------------------------------------------------
    def test_a01_raiz_denegada_no_impide_el_anclaje(self):
        with C.home_temporal() as home:
            destino = C.preparar_estructura(home)

            def denegar_raiz(path, flags, dir_fd):
                return dir_fd is None and path == "/"

            with C.registrar_os_open() as llamadas:
                with C.denegar_os_open(denegar_raiz, EACCES):
                    # Referencia: el anclaje de R4 depende de abrir '/'.
                    ok_r4, res_r4 = C.CAND_R4._validate_and_open_isolated_empty_dir(
                        destino, "termux_privado"
                    )
                    ok_r5, res_r5, rep = C.validar(destino)

            self.assertFalse(ok_r4, "R4 debía fallar al denegarse open('/')")
            self.assertIn("no se pudo abrir '/'", res_r4)
            self.assertTrue(ok_r5, f"R5 debía anclar sin '/': {res_r5}")
            self.assertTrue(rep["anchor_identity_confirmed"])
            self.assertFalse(rep["root_slash_used"])
            self.assertEqual(rep["anchor_path"], home)
            os.close(res_r5[0])
            aperturas_raiz = [c for c in llamadas if c["path"] == "/"]
            self.assertEqual(
                aperturas_raiz, [], f"R5 no debe abrir '/': {aperturas_raiz}"
            )

    # -- A-02 ---------------------------------------------------------------
    def test_a02_opath_no_resuelve_el_recorrido_descendiente(self):
        opath = getattr(os, "O_PATH", 0)
        self.assertTrue(opath, "la plataforma de pruebas debe exponer O_PATH")

        with C.home_temporal() as home:
            destino = C.preparar_estructura(home)

            # (a) O_PATH abre '/' pero el recorrido a 'data' se deniega.
            def denegar_data(path, flags, dir_fd):
                if dir_fd is None and path == "/":
                    return not (flags & opath)
                return dir_fd is not None and path == "data"

            with C.denegar_os_open(denegar_data, EACCES):
                ok_r4, res_r4 = C.CAND_R4._validate_and_open_isolated_empty_dir(
                    destino, "termux_privado"
                )
                ok_r5, res_r5, rep = C.validar(destino)
            self.assertFalse(ok_r4, "O_PATH en '/' no habilita el recorrido de R4")
            self.assertIn("no se pudo abrir '/'", res_r4)
            self.assertTrue(ok_r5, f"R5 no necesita '/': {res_r5}")
            self.assertFalse(rep["opath_used_for_traversal"])
            os.close(res_r5[0])

            # (b) O_PATH como respaldo real del ancla (O_RDONLY denegado en HOME).
            def denegar_rdonly_home(path, flags, dir_fd):
                return dir_fd is None and path == home and not (flags & opath)

            with C.denegar_os_open(denegar_rdonly_home, EACCES):
                ok_b, res_b, rep_b = C.validar(destino)
            self.assertTrue(ok_b, f"el respaldo O_PATH debía permitir el anclaje: {res_b}")
            self.assertTrue(rep_b["anchor_opath_only"])
            os.close(res_b[0])

            # (c) Si el destino no se puede reabrir con O_RDONLY, no hay PASS.
            def denegar_todo_rdonly(path, flags, dir_fd):
                return bool(flags & os.O_DIRECTORY) and not (flags & opath)

            with C.denegar_os_open(denegar_todo_rdonly, EACCES):
                ok_c, res_c, rep_c = C.validar(destino)
            self.assertFalse(ok_c, "sin O_RDONLY no puede acreditarse el contenido")
            self.assertIn("O_RDONLY", res_c)
            self.assertEqual(rep_c["status"], "FAIL")

    # -- A-03 ---------------------------------------------------------------
    def test_a03_anclaje_alternativo_padre_accesible_de_home(self):
        with C.home_temporal() as home:
            destino = C.preparar_estructura(home)
            padre = os.path.dirname(home)

            def denegar_home(path, flags, dir_fd):
                return dir_fd is None and path == home

            with C.denegar_os_open(denegar_home, EACCES):
                ok, res, rep = C.validar(destino)

            self.assertTrue(ok, f"debía anclar en el padre de HOME: {res}")
            self.assertEqual(rep["anchor_path"], padre)
            nombres = [c["name"] for c in rep["components"]]
            self.assertEqual(nombres, [os.path.basename(home), "fase0_destino"])
            self.assertTrue(all(c["identity_confirmed"] for c in rep["components"]))
            os.close(res[0])

    # -- A-04 ---------------------------------------------------------------
    def test_a04_symlink_en_cada_componente(self):
        with C.home_temporal() as home:
            # (a) el destino es un enlace
            real = os.path.join(home, "fase0_real")
            os.mkdir(real)
            enlace_destino = os.path.join(home, "fase0_enlace")
            os.symlink(real, enlace_destino)
            ok, res, rep = C.validar(enlace_destino)
            self.assertFalse(ok)
            self.assertIn("enlace simbólico", res)

            # (b) enlace en un componente intermedio del descenso
            medio = os.path.join(home, "fase0_medio")
            os.mkdir(medio)
            salida = os.path.join(home, "fuera")
            os.mkdir(salida)
            os.symlink(salida, os.path.join(medio, "fase0_salta"))
            ok, res, rep = C.validar(os.path.join(medio, "fase0_salta"))
            self.assertFalse(ok)
            self.assertIn("enlace simbólico", res)

            # (c) HOME es un enlace
            base2 = os.path.join(home, "base2")
            os.mkdir(base2)
            home_enlace = os.path.join(home, "home_enlace")
            os.symlink(base2, home_enlace)
            os.mkdir(os.path.join(base2, "fase0_x"))
            with C.home_temporal(home_enlace):
                ok, res, rep = C.validar(os.path.join(home_enlace, "fase0_x"))
            self.assertFalse(ok)
            self.assertIn("enlace simbólico", res)

            # (d) enlace que apunta fuera de la raíz permitida
            os.symlink("/etc", os.path.join(home, "fase0_escapa"))
            ok, res, rep = C.validar(os.path.join(home, "fase0_escapa"))
            self.assertFalse(ok)
            self.assertIn("enlace simbólico", res)

    # -- A-05 ---------------------------------------------------------------
    def test_a05_sustitucion_de_directorio_durante_la_validacion(self):
        with C.home_temporal() as home:
            destino = C.preparar_estructura(home)
            with C.sustituir_lstat("fase0_destino", apariciones_para_fallo=2):
                ok, res, rep = C.validar(destino)
            self.assertFalse(ok, "la sustitución debía rechazarse")
            self.assertIn("sustitución durante la validación", res)
            self.assertEqual(rep["status"], "FAIL")

    # -- A-06 ---------------------------------------------------------------
    def test_a06_identidad_lstat_fstat_discordante(self):
        with C.home_temporal() as home:
            destino = C.preparar_estructura(home)
            real_fstat = os.fstat

            def fstat_falso(fd):
                st = real_fstat(fd)
                if not stat.S_ISDIR(st.st_mode):
                    return st
                try:
                    objetivo = os.readlink(f"/proc/self/fd/{fd}")
                except OSError:
                    return st
                if objetivo.endswith("/fase0_destino"):
                    return C.stat_result_con_ino(st, st.st_ino + 1)
                return st

            with C.patch_attr(os, "fstat", fstat_falso):
                ok, res, rep = C.validar(destino)
            self.assertFalse(ok, "la discordancia lstat/fstat debía rechazarse")
            self.assertIn("inconsistencia lstat/fstat", res)

    # -- A-07 ---------------------------------------------------------------
    def test_a07_directorio_destino_no_vacio(self):
        with C.home_temporal() as home:
            destino = C.preparar_estructura(home, vacio=False)
            ok, res, rep = C.validar(destino)
            self.assertFalse(ok)
            self.assertIn("NO está vacío", res)
            self.assertFalse(rep["empty_dir_confirmed"])
            self.assertEqual(rep["status"], "FAIL")

    # -- A-08 ---------------------------------------------------------------
    def test_a08_directorio_inexistente(self):
        with C.home_temporal() as home:
            inexistente = os.path.join(home, "fase0_no_existe")
            ok, res, rep = C.validar(inexistente)
            self.assertFalse(ok)
            self.assertIn("inaccesible o inexistente", res)
            self.assertNotIn("NO está vacío", res)
            self.assertEqual(rep["status"], "FAIL")
            # la ruta no se convierte en "vacía" ni en PASS
            self.assertFalse(rep["empty_dir_confirmed"])
            self.assertFalse(rep["destination_identity_confirmed"])

    # -- A-09 ---------------------------------------------------------------
    def test_a09_cierre_de_descriptores_en_todos_los_caminos(self):
        self.assertTrue(C.HAVE_PROCFS, "se requiere /proc/self/fd")
        with C.home_temporal() as home:
            valido = C.preparar_estructura(home, "fase0_valido")
            lleno = C.preparar_estructura(home, "fase0_lleno", vacio=False)
            os.symlink(valido, os.path.join(home, "fase0_link"))

            base = C.open_fd_count()
            for ruta in (
                valido,
                lleno,
                os.path.join(home, "fase0_ausente"),
                os.path.join(home, "fase0_link"),
            ):
                ok, res, _rep = C.validar(ruta)
                if ok:
                    os.close(res[0])
            with C.sustituir_lstat("fase0_valido", apariciones_para_fallo=2):
                C.validar(valido)
            despues = C.open_fd_count()
            self.assertEqual(
                base, despues, "quedaron descriptores abiertos en algún camino"
            )
