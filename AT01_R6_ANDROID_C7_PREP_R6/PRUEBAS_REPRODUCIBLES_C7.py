#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Banco de pruebas reproducible de AT-01-R6-C7-PREP-R6 (reproduce el paquete R5).

IDENTIFICACIÓN DE REVISIÓN
    Este ejecutor pertenece a la revisión R6, pero el paquete que valida es el de R5; por eso el
    resultado declara `revision: "R5"` (revisión validada) y `base_documental` con el commit de R4
    `c780273…`, que es la base documental de ese paquete. Ojo: R6 es quien reproduce y R4 es la base
    documental del texto validado; son datos distintos y no se confunden.

QUÉ HACE
    Extrae los bloques B0.0, B8 y B9 del propio documento
    `COMANDOS_TERMUX_C7_PROPUESTOS.md` del paquete (no de una copia), construye
    sesiones sintéticas desechables en un directorio temporal y ejecuta la
    auditoría y la clasificación reales sobre los fixtures de `FIXTURES_C7/`.

QUÉ NO HACE
    No ejecuta la sonda R6, ni C7, ni nada en Android/Termux; no toca
    `/storage/emulated/0`; no crea WAV ni FLAC reales (los dos ficheros del
    fixture son bytes fijos sin audio); no escribe fuera del directorio temporal
    salvo el JSON de resultados que se le pida.

REQUISITOS
    Python 3.8+ (sólo biblioteca estándar) y bash para `--sintaxis`.

USO
    python3 PRUEBAS_REPRODUCIBLES_C7.py                 # todos los casos
    python3 PRUEBAS_REPRODUCIBLES_C7.py --sintaxis      # sólo bash -n
    python3 PRUEBAS_REPRODUCIBLES_C7.py --json SALIDA   # escribe resultados
    python3 PRUEBAS_REPRODUCIBLES_C7.py --caso D2_04    # filtra por prefijo
    python3 PRUEBAS_REPRODUCIBLES_C7.py --detalle       # muestra los motivos

CÓDIGO DE SALIDA
    0  todos los casos en el valor esperado y ningún PASS indebido
    1  algún caso no coincide con lo esperado
    2  error de entorno (falta el documento de comandos o un fixture)
"""

import argparse
import hashlib
import json
import os
import re
import shutil
import stat
import subprocess
import sys
import tempfile
import time

PAQUETE = os.path.dirname(os.path.abspath(__file__))
COMANDOS = os.path.join(PAQUETE, "COMANDOS_TERMUX_C7_PROPUESTOS.md")
FIXTURES = os.path.join(PAQUETE, "FIXTURES_C7")
PLANTILLA = os.path.join(FIXTURES, "positivo_combinado.json")
NODO_B1 = os.path.join(FIXTURES, "positivo_b1.json")
NODO_B2 = os.path.join(FIXTURES, "positivo_b2.json")

WAV_BYTES = b"RIFF" + b"\x00" * 512
FLAC_BYTES = b"fLaC" + b"\x00" * 300
RUN_NAME = "pc02_run_20261215T101010Z_4242"

VACIOS_PERMITIDOS = {"logs/run_err.txt", "logs/plan_err.txt"}


# --------------------------------------------------------------------------- #
# Extracción de los bloques desde el documento publicado
# --------------------------------------------------------------------------- #
def extraer_cuerpos(texto):
    """Devuelve {'b8': código, 'b9': código, ...} localizando cada heredoc por su ancla."""
    cuerpos = {}
    for parte in re.split(r"<<'PY'\n", texto)[1:]:
        if "\nPY\n" not in parte:
            continue
        cuerpo = parte.split("\nPY\n")[0]
        if 'check(16, "winner_declared_null"' in cuerpo:
            cuerpos["b8"] = cuerpo
        elif 'auditoria = datos.get("AUDITORIA")' in cuerpo:
            cuerpos["b9"] = cuerpo
        elif "creado=%s" in cuerpo:
            cuerpos["b00"] = cuerpo
    return cuerpos


def bloques_bash(texto):
    return re.findall(r"```bash\n(.*?)```", texto, re.S)


# --------------------------------------------------------------------------- #
# Fixtures
# --------------------------------------------------------------------------- #
def cargar_json(ruta):
    with open(ruta, encoding="utf-8") as fh:
        return json.load(fh)


def sha256_fichero(ruta):
    h = hashlib.sha256()
    with open(ruta, "rb") as fh:
        for trozo in iter(lambda: fh.read(65536), b""):
            h.update(trozo)
    return h.hexdigest()


CAMPOS_NUMERICOS = {
    "@@ST_DEV_DIR@@", "@@ST_INO_DIR@@",
    "@@ST_DEV_WAV@@", "@@ST_INO_WAV@@", "@@SIZE_WAV@@",
    "@@ST_DEV_FLAC@@", "@@ST_INO_FLAC@@", "@@SIZE_FLAC@@",
}


def sustituir(objeto, valores):
    """Sustituye los marcadores @@...@@ del fixture. Los numéricos se convierten a int."""
    if isinstance(objeto, dict):
        return {k: sustituir(v, valores) for k, v in objeto.items()}
    if isinstance(objeto, list):
        return [sustituir(v, valores) for v in objeto]
    if isinstance(objeto, str):
        nuevo = objeto
        for marca, valor in valores.items():
            nuevo = nuevo.replace(marca, str(valor))
        if objeto in CAMPOS_NUMERICOS and nuevo.isdigit():
            return int(nuevo)
        return nuevo
    return objeto


# --------------------------------------------------------------------------- #
# Construcción de la sesión sintética
# --------------------------------------------------------------------------- #
class Sesion(object):
    def __init__(self, base):
        self.base = base
        self.ses = os.path.join(base, "sesion")
        self.shared = os.path.join(base, "compartido")
        self.run_dir = os.path.join(self.shared, RUN_NAME)
        self.json_path = os.path.join(self.ses, "json", "resultado.json")

    def crear(self):
        for sub in ("logs", "control", os.path.join("control", "bloques"), "json", "registro"):
            os.makedirs(os.path.join(self.ses, sub), exist_ok=True)
        os.makedirs(self.run_dir, exist_ok=True)
        with open(os.path.join(self.run_dir, "sintetico_pc02.wav"), "wb") as fh:
            fh.write(WAV_BYTES)
        with open(os.path.join(self.run_dir, "sintetico_pc02.flac"), "wb") as fh:
            fh.write(FLAC_BYTES)
        self.escribir_informe()
        self.escribir_b5()
        with open(os.path.join(self.ses, "logs", "run_rc.txt"), "w", encoding="utf-8") as fh:
            fh.write("rc_run=0\nrc_plan=0\n")

    def valores(self):
        def ident(ruta):
            st = os.lstat(ruta)
            return int(st.st_dev), int(st.st_ino)
        dev_d, ino_d = ident(self.run_dir)
        dev_w, ino_w = ident(os.path.join(self.run_dir, "sintetico_pc02.wav"))
        dev_f, ino_f = ident(os.path.join(self.run_dir, "sintetico_pc02.flac"))
        return {
            "@@RUN_DIR@@": self.run_dir,
            "@@RUN_NAME@@": RUN_NAME,
            "@@JSON_OUT@@": self.json_path,
            "@@ST_DEV_DIR@@": dev_d, "@@ST_INO_DIR@@": ino_d,
            "@@ST_DEV_WAV@@": dev_w, "@@ST_INO_WAV@@": ino_w,
            "@@SIZE_WAV@@": os.path.getsize(os.path.join(self.run_dir, "sintetico_pc02.wav")),
            "@@ST_DEV_FLAC@@": dev_f, "@@ST_INO_FLAC@@": ino_f,
            "@@SIZE_FLAC@@": os.path.getsize(self.run_dir + "/sintetico_pc02.flac"),
            "@@SEALED_SHA_WAV@@": hashlib.sha256(WAV_BYTES).hexdigest(),
            "@@SEALED_SHA_FLAC@@": hashlib.sha256(FLAC_BYTES).hexdigest(),
        }

    def escribir_informe(self, informe=None):
        if informe is None:
            plantilla = cargar_json(PLANTILLA)
            informe = sustituir(plantilla, self.valores())
        with open(self.json_path, "w", encoding="utf-8") as fh:
            json.dump(informe, fh, ensure_ascii=False, indent=2)
        return informe

    def escribir_b5(self, lineas_extra=None):
        st = os.lstat(self.shared)
        base = [
            ("bloque", "B5"),
            ("utc", "2026-12-15T10:09:00Z"),
            ("raiz", "/storage/emulated/0"),
            ("ruta", self.shared),
            ("sesion", self.ses),
            ("destino_es_enlace", "False"),
            ("destino_isdir", "True"),
            ("destino_st_dev", str(int(st.st_dev))),
            ("destino_st_ino", str(int(st.st_ino))),
            ("destino_modo", "0o700"),
            ("destino_scandir", "OK"),
            ("destino_n_entradas", "0"),
            ("destino_vacio", "True"),
            ("destino_identidad_estable", "True"),
            ("exclusividad_frente_a_terceros", "NO_DEMOSTRADA"),
            ("estado", "PASS"),
            ("aborto", "NINGUNO"),
        ]
        if lineas_extra is not None:
            base = lineas_extra(base)
        with open(os.path.join(self.ses, "control", "compartido_pre.txt"), "w", encoding="utf-8") as fh:
            fh.write("".join("%s=%s\n" % (k, v) for k, v in base))

    # -- utilidades de mutación -------------------------------------------- #
    def leer_informe(self):
        return cargar_json(self.json_path)

    def mutar_informe(self, funcion):
        informe = self.leer_informe()
        funcion(informe)
        self.escribir_informe(informe)

    def compartido_comp(self):
        return self.leer_informe()["locations"]["android_compartido"]

    def mutar_compartido(self, funcion):
        def aplica(informe):
            funcion(informe["locations"]["android_compartido"])
        self.mutar_informe(aplica)

    def ruta_b5(self):
        return os.path.join(self.ses, "control", "compartido_pre.txt")

    def lineas_b5(self):
        with open(self.ruta_b5(), encoding="utf-8") as fh:
            return [ln.rstrip("\n") for ln in fh]

    def escribir_b5_lineas(self, lineas):
        with open(self.ruta_b5(), "w", encoding="utf-8") as fh:
            fh.write("".join(ln + "\n" for ln in lineas))

    def editar_b5(self, clave, valor=None):
        """Reemplaza (o elimina, con valor None) una clave de la evidencia de B5."""
        salida = []
        for ln in self.lineas_b5():
            if ln.split("=", 1)[0] == clave:
                if valor is not None:
                    salida.append("%s=%s" % (clave, valor))
                continue
            salida.append(ln)
        self.escribir_b5_lineas(salida)

    # -- evidencias para B9 ------------------------------------------------- #
    OBLIGATORIAS = [
        "registro/sesion.txt", "registro/entrada.txt", "logs/preflight.txt",
        "logs/dependencias.txt", "control/compartido_pre.txt", "logs/plan.txt",
        "logs/plan_rc.txt", "logs/plan_err.txt", "logs/plan_verificacion.txt",
        "control/barrera_b7.txt", "logs/run.txt", "logs/run_err.txt",
        "logs/run_rc.txt", "json/resultado.json", "control/auditoria.txt",
        "control/bloques/B1.txt", "control/bloques/B2.txt", "control/bloques/B3.txt",
        "control/bloques/B4.txt", "control/bloques/B5.txt", "control/bloques/B6.txt",
        "control/bloques/B7.txt", "control/bloques/B8.txt",
    ]

    def completar_evidencias(self):
        for rel in self.OBLIGATORIAS:
            ruta = os.path.join(self.ses, rel)
            if os.path.exists(ruta):
                continue
            os.makedirs(os.path.dirname(ruta), exist_ok=True)
            with open(ruta, "w", encoding="utf-8") as fh:
                fh.write("evidencia sintetica\n")

    def escribir_auditoria(self, datos_b8, overrides=None, quitar=()):
        """Compone control/auditoria.txt con el resultado real de B8 y los overrides pedidos."""
        pares = [
            ("AUDITORIA", datos_b8.get("AUDITORIA")),
            ("checks_total", datos_b8.get("checks_total")),
            ("checks_ok", datos_b8.get("checks_ok")),
            ("checks_fail", datos_b8.get("checks_fail")),
            ("checks_unknown", datos_b8.get("checks_unknown")),
        ]
        if overrides:
            pares = [(k, overrides.get(k, v)) for k, v in pares]
        lineas = ["sesion=%s" % self.ses]
        for k, v in pares:
            if k in quitar:
                continue
            lineas.append("%s=%s" % (k, "" if v is None else v))
        with open(os.path.join(self.ses, "control", "auditoria.txt"), "w", encoding="utf-8") as fh:
            fh.write("".join(ln + "\n" for ln in lineas))


# --------------------------------------------------------------------------- #
# Ejecución de los bloques extraídos
# --------------------------------------------------------------------------- #
def parsear_salida(texto):
    """Devuelve dict con listas de valores por clave (las claves pueden repetirse)."""
    datos = {}
    for ln in texto.splitlines():
        if "=" in ln and not ln.startswith("check="):
            k, v = ln.split("=", 1)
            datos.setdefault(k, []).append(v)
    return datos


def primero(datos, clave):
    valores = datos.get(clave)
    return valores[0] if valores else None


def ejecutar(codigo, ruta_script, ses, timeout=120):
    with open(ruta_script, "w", encoding="utf-8") as fh:
        fh.write(codigo)
    proc = subprocess.run(
        [sys.executable, ruta_script, ses],
        capture_output=True, text=True, timeout=timeout,
    )
    datos = parsear_salida(proc.stdout)
    return datos, proc.returncode, (proc.stderr or "").strip()


# --------------------------------------------------------------------------- #
# Casos
# --------------------------------------------------------------------------- #
def quitar_clave(nodo, clave):
    nodo.pop(clave, None)


# Casos que pueden legítimamente producir AUDITORIA=OK y clasificación PASS:
# el fixture positivo combinado y los dos casos que demuestran que el valor CONFORME
# (null) de cada campo no rompe el PASS. Cualquier otro PASS es indebido.
# Casos que pueden legítimamente producir AUDITORIA=OK y clasificación PASS: el positivo
# combinado, los dos casos de valor conforme de los checks 7 y 16 y los casos de check 14 cuyo
# valor ES exactamente el admitido por el contrato (cierre admitido, ancla CLOSED_CONFIRMED y
# fase con su valor esperado). Ningún caso de ausencia, nulidad, cadena vacía o tipo incorrecto
# está en este conjunto: se comprueba en `verificar_permiten_pass()`.
PERMITEN_PASS = set()


def verificar_permiten_pass(lista):
    """Ningún caso de ausencia/nulidad/vacío/tipo incorrecto puede figurar como PASS esperado."""
    sospechosos = []
    for cid, _g, _d, _m, b8, b9 in lista:
        if b9 != "PASS":
            continue
        if not cid.startswith(("CE14_", "FA14_")):
            continue
        if not cid.endswith(("_conforme", "_esperado", "_closed_confirmed")):
            sospechosos.append(cid)
    return sospechosos


def casos():
    """Lista de (id, grupo, descripción, mutador, esperado_b8, esperado_b9)."""
    lista = []

    def añade(cid, grupo, desc, mut, b8, b9):
        lista.append((cid, grupo, desc, mut, b8, b9))

    # ---- positivos ------------------------------------------------------- #
    añade("P01_positivo_combinado", "positivo",
          "Fixture combinado B1+B2 conforme al contrato R6 (WAV y FLAC)",
          None, "OK", "PASS")
    añade("P02_positivo_solo_b1", "positivo",
          "Sólo B1 presente: B1 conforme, B2 ausente en los dos formatos",
          lambda s: s.mutar_compartido(lambda c: [
              c["by_format"][f].pop("B2") for f in ("WAV", "FLAC")]),
          "UNKNOWN", "UNKNOWN")
    añade("P03_positivo_solo_b2", "positivo",
          "Sólo B2 presente: B2 conforme, B1 ausente en los dos formatos",
          lambda s: s.mutar_compartido(lambda c: [
              c["by_format"][f].pop("B1") for f in ("WAV", "FLAC")]),
          "UNKNOWN", "UNKNOWN")

    # ---- D1: destino compartido ------------------------------------------ #
    añade("D1_01_evidencia_b5_ausente", "D1",
          "No existe control/compartido_pre.txt",
          lambda s: os.unlink(s.ruta_b5()), "UNKNOWN", "UNKNOWN")
    añade("D1_02_ruta_vacia", "D1",
          "La evidencia de B5 trae ruta= vacía",
          lambda s: s.editar_b5("ruta", ""), "UNKNOWN", "UNKNOWN")
    añade("D1_03_ruta_nula", "D1",
          "La evidencia de B5 trae ruta=null",
          lambda s: s.editar_b5("ruta", "null"), "UNKNOWN", "UNKNOWN")
    añade("D1_04_ruta_inexistente", "D1",
          "La ruta registrada por B5 no existe en disco",
          lambda s: s.editar_b5("ruta", os.path.join(s.base, "no_existe")),
          "FAIL", "UNKNOWN")
    añade("D1_05_ruta_no_directorio", "D1",
          "La ruta registrada por B5 apunta a un fichero regular",
          lambda s: s.editar_b5("ruta", os.path.join(s.run_dir, "sintetico_pc02.wav")),
          "FAIL", "UNKNOWN")
    añade("D1_06_ruta_enlace", "D1",
          "La ruta registrada por B5 es un enlace simbólico al directorio real",
          lambda s: [os.rename(s.shared, s.shared + "_real"),
                     os.symlink(s.shared + "_real", s.shared)], "FAIL", "UNKNOWN")
    añade("D1_07_identidad_b5_discrepante", "D1",
          "destino_st_ino de B5 no coincide con el inodo real del destino",
          lambda s: s.editar_b5("destino_st_ino",
                                str(int(os.lstat(s.shared).st_ino) + 1)),
          "FAIL", "UNKNOWN")
    añade("D1_08_estado_b5_fail", "D1",
          "B5 no acreditó el destino (estado=FAIL)",
          lambda s: s.editar_b5("estado", "FAIL"), "FAIL", "UNKNOWN")
    añade("D1_09_b5_otra_sesion", "D1",
          "La evidencia de B5 pertenece a otra sesión",
          lambda s: s.editar_b5("sesion", "/tmp/otra_sesion"), "UNKNOWN", "UNKNOWN")
    añade("D1_10_b5_sin_identidad", "D1",
          "La evidencia de B5 no registra destino_st_dev ni destino_st_ino",
          lambda s: [s.editar_b5("destino_st_dev"), s.editar_b5("destino_st_ino")],
          "UNKNOWN", "UNKNOWN")
    añade("D1_11_b5_clave_repetida", "D1",
          "La evidencia de B5 repite la clave ruta",
          lambda s: s.escribir_b5_lineas(s.lineas_b5() + ["ruta=%s" % s.shared]),
          "UNKNOWN", "UNKNOWN")
    añade("D1_12_destino_no_enumerable", "D1",
          "El destino existe y es directorio, pero no se puede enumerar (modo 000)",
          lambda s: os.chmod(s.shared, 0o000), "UNKNOWN", "UNKNOWN")

    # ---- D2: run_dir_path ------------------------------------------------- #
    añade("D2_01_run_dir_ausente", "D2",
          "El JSON no trae run_dir_path",
          lambda s: s.mutar_compartido(lambda c: c.pop("run_dir_path")),
          "UNKNOWN", "UNKNOWN")
    añade("D2_02_run_dir_no_absoluto", "D2",
          "run_dir_path relativo",
          lambda s: s.mutar_compartido(lambda c: c.__setitem__("run_dir_path", RUN_NAME)),
          "UNKNOWN", "UNKNOWN")
    añade("D2_03_run_dir_fuera", "D2",
          "run_dir_path fuera del destino acreditado",
          lambda s: s.mutar_compartido(lambda c: c.__setitem__(
              "run_dir_path", os.path.join(s.base, "otro", RUN_NAME))),
          "FAIL", "UNKNOWN")
    añade("D2_04_run_dir_anidado", "D2",
          "run_dir_path anidado un nivel bajo el destino (no es hijo directo)",
          lambda s: s.mutar_compartido(lambda c: c.__setitem__(
              "run_dir_path", os.path.join(s.shared, "sub", RUN_NAME))),
          "FAIL", "UNKNOWN")
    añade("D2_05_run_dir_otro_nombre", "D2",
          "run_dir_path con otro nombre: el destino contiene un directorio distinto",
          lambda s: s.mutar_compartido(lambda c: c.__setitem__(
              "run_dir_path", os.path.join(s.shared, "pc02_run_OTRO"))),
          "FAIL", "UNKNOWN")
    añade("D2_06_identidad_run_dir_discrepante", "D2",
          "st_ino del directorio de ejecución en el JSON distinto del real",
          lambda s: s.mutar_compartido(lambda c: c["generated_artifacts"][0].__setitem__(
              "st_ino", int(os.lstat(s.run_dir).st_ino) + 1)),
          "FAIL", "UNKNOWN")
    añade("D2_07_artefacto_fuera_de_run_dir", "D2",
          "Un artefacto declara una ruta fuera del directorio de ejecución",
          lambda s: s.mutar_compartido(lambda c: c["generated_artifacts"][1].__setitem__(
              "path", os.path.join(s.base, "otro", "sintetico_pc02.wav"))),
          "FAIL", "UNKNOWN")
    añade("D2_08_artefacto_extra", "D2",
          "generated_artifacts declara un artefacto que no pertenece a la ejecución",
          lambda s: s.mutar_compartido(lambda c: c["generated_artifacts"].append(
              {"kind": "file", "format": "WAV", "path": "/tmp/ajeno.wav",
               "identity_confirmed": True, "st_dev": 1, "st_ino": 2,
               "size_bytes": 3, "write_complete": True})),
          "FAIL", "UNKNOWN")
    añade("D2_09_fichero_extra_en_disco", "D2",
          "El directorio de ejecución contiene un fichero de más",
          lambda s: open(os.path.join(s.run_dir, "sobrante.txt"), "w").write("x"),
          "FAIL", "UNKNOWN")
    añade("D2_10_run_dir_inexistente", "D2",
          "run_dir_path es hijo directo con el nombre correcto pero no existe en disco",
          lambda s: shutil.rmtree(s.run_dir), "FAIL", "UNKNOWN")

    # ---- D3: checks 7 y 8 ------------------------------------------------ #
    añade("D3_01_h3_status_ausente", "D3",
          "h3_destination_validation sin status (ausencia)",
          lambda s: s.mutar_compartido(lambda c: c["h3_destination_validation"].pop("status")),
          "UNKNOWN", "UNKNOWN")
    añade("D3_02_h3_status_contradictorio", "D3",
          "h3_destination_validation.status = FAIL (presente y contrario)",
          lambda s: s.mutar_compartido(lambda c: c["h3_destination_validation"].__setitem__(
              "status", "FAIL")),
          "FAIL", "UNKNOWN")
    añade("D3_03_h3_limits_vacio", "D3",
          "h3_destination_validation.limits vacío (presente y contrario)",
          lambda s: s.mutar_compartido(lambda c: c["h3_destination_validation"].__setitem__(
              "limits", [])),
          "FAIL", "UNKNOWN")
    añade("D3_04_h3_limits_ausente", "D3",
          "h3_destination_validation sin limits (ausencia)",
          lambda s: s.mutar_compartido(lambda c: c["h3_destination_validation"].pop("limits")),
          "UNKNOWN", "UNKNOWN")
    añade("D3_05_h3_tipo_incorrecto", "D3",
          "h3_destination_validation.root_slash_used = \"false\" (tipo incorrecto)",
          lambda s: s.mutar_compartido(lambda c: c["h3_destination_validation"].__setitem__(
              "root_slash_used", "false")),
          "UNKNOWN", "UNKNOWN")
    añade("D3_06_h3_reason_no_nulo", "D3",
          "h3_destination_validation.reason con texto (presente y contrario)",
          lambda s: s.mutar_compartido(lambda c: c["h3_destination_validation"].__setitem__(
              "reason", "rechazado")),
          "FAIL", "UNKNOWN")
    añade("D3_07_check8_status_ausente", "D3",
          "by_format.WAV.B1 sin status (ausencia)",
          lambda s: s.mutar_compartido(lambda c: c["by_format"]["WAV"]["B1"].pop("status")),
          "UNKNOWN", "UNKNOWN")
    añade("D3_08_check8_status_contradictorio", "D3",
          "by_format.WAV.B1.status = FAIL (presente y contrario)",
          lambda s: s.mutar_compartido(lambda c: c["by_format"]["WAV"]["B1"].__setitem__(
              "status", "FAIL")),
          "FAIL", "UNKNOWN")
    añade("D3_09_check8_container_no_textual", "D3",
          "by_format.FLAC.container_status = 0 (tipo incorrecto)",
          lambda s: s.mutar_compartido(lambda c: c["by_format"]["FLAC"].__setitem__(
              "container_status", 0)),
          "UNKNOWN", "UNKNOWN")
    añade("D3_10_check8_by_format_ausente", "D3",
          "android_compartido sin by_format (ausencia)",
          lambda s: s.mutar_compartido(lambda c: c.pop("by_format")),
          "UNKNOWN", "UNKNOWN")
    añade("D3_11_check8_b2_nulo", "D3",
          "by_format.WAV.B2 = null (ausencia)",
          lambda s: s.mutar_compartido(lambda c: c["by_format"]["WAV"].__setitem__("B2", None)),
          "UNKNOWN", "UNKNOWN")

    # ---- check 7: contrato de tipo de h3.reason (R4) --------------------- #
    # Contrato derivado de la candidata R6: `reason` se inicializa a None, se rellena con un
    # texto en cada rechazo y vuelve a None en el camino PASS. Tipo admitido: null | str.
    # null = conforme; texto no vacío = contradicción (FAIL); ausencia, cadena vacía o de
    # espacios y cualquier otro tipo = UNKNOWN.
    def pon_reason(valor):
        return lambda s: s.mutar_compartido(
            lambda c: c["h3_destination_validation"].__setitem__("reason", valor))

    def quita_reason():
        return lambda s: s.mutar_compartido(
            lambda c: c["h3_destination_validation"].pop("reason"))

    añade("CH7_01_ausente", "check7", "h3.reason sin la clave (ausencia)",
          quita_reason(), "UNKNOWN", "UNKNOWN")
    añade("CH7_02_nulo", "check7", "h3.reason = null (único valor conforme del contrato)",
          pon_reason(None), "OK", "PASS")
    añade("CH7_03_cadena_vacia", "check7", "h3.reason = \"\" (cadena vacía)",
          pon_reason(""), "UNKNOWN", "UNKNOWN")
    añade("CH7_04_cadena_espacios", "check7", "h3.reason = \"   \" (sólo espacios)",
          pon_reason("   "), "UNKNOWN", "UNKNOWN")
    añade("CH7_05_entero", "check7", "h3.reason = 7 (tipo incorrecto)",
          pon_reason(7), "UNKNOWN", "UNKNOWN")
    añade("CH7_06_booleano", "check7", "h3.reason = true (tipo incorrecto)",
          pon_reason(True), "UNKNOWN", "UNKNOWN")
    añade("CH7_07_lista", "check7", "h3.reason = [] (tipo incorrecto)",
          pon_reason([]), "UNKNOWN", "UNKNOWN")
    añade("CH7_08_objeto", "check7", "h3.reason = {} (tipo incorrecto)",
          pon_reason({}), "UNKNOWN", "UNKNOWN")
    añade("CH7_09_texto_contradictorio", "check7",
          "h3.reason con texto de rechazo (tipo válido, valor contradictorio)",
          pon_reason("rechazado: el directorio destino no está aislado"), "FAIL", "FAIL")
    añade("CH7_10_texto_alternativo", "check7",
          "h3.reason = \"OK\" (cualquier texto no vacío contradice el estado exigido)",
          pon_reason("OK"), "FAIL", "FAIL")

    # ---- check 16: contrato de tipo de winner_declared (R4) -------------- #
    # Contrato derivado de la candidata R6: la sonda escribe SIEMPRE null (no elige ganador).
    # Tipo admitido: null | str. null = conforme; texto no vacío = contradicción (FAIL);
    # ausencia, cadena vacía o de espacios y otros tipos = UNKNOWN. No se inventan valores
    # permitidos: ningún texto de alternativa es un estado conforme.
    def pon_winner(valor):
        return lambda s: s.mutar_compartido(lambda c: c.__setitem__("winner_declared", valor))

    def quita_winner():
        return lambda s: s.mutar_compartido(lambda c: c.pop("winner_declared"))

    añade("CH16_01_ausente", "check16", "winner_declared sin la clave (ausencia)",
          quita_winner(), "UNKNOWN", "UNKNOWN")
    añade("CH16_02_nulo", "check16", "winner_declared = null (estado pendiente admitido)",
          pon_winner(None), "OK", "PASS")
    añade("CH16_03_cadena_vacia", "check16", "winner_declared = \"\" (cadena vacía)",
          pon_winner(""), "UNKNOWN", "UNKNOWN")
    añade("CH16_04_cadena_espacios", "check16", "winner_declared = \"   \" (sólo espacios)",
          pon_winner("   "), "UNKNOWN", "UNKNOWN")
    añade("CH16_05_entero", "check16", "winner_declared = 1 (tipo incorrecto)",
          pon_winner(1), "UNKNOWN", "UNKNOWN")
    añade("CH16_06_booleano", "check16", "winner_declared = true (tipo incorrecto)",
          pon_winner(True), "UNKNOWN", "UNKNOWN")
    añade("CH16_07_lista", "check16", "winner_declared = [] (tipo incorrecto)",
          pon_winner([]), "UNKNOWN", "UNKNOWN")
    añade("CH16_08_objeto", "check16", "winner_declared = {} (tipo incorrecto)",
          pon_winner({}), "UNKNOWN", "UNKNOWN")
    añade("CH16_09_texto_contradictorio", "check16",
          "winner_declared = \"B2\" (declara ganador: contradice el estado exigido)",
          pon_winner("B2"), "FAIL", "FAIL")
    añade("CH16_10_texto_alternativa", "check16",
          "winner_declared = \"B1_PreadVirtualIO\" (texto válido, valor contradictorio)",
          pon_winner("B1_PreadVirtualIO"), "FAIL", "FAIL")

    # ---- check 14: contrato de tipo de close_states (R5) ------------------ #
    # Contrato R6/R4: B1 {r1, r2, rt_trunc, anchor}; B2 {q1, q2, anchor};
    # CIERRES_OK = {CLOSED_CONFIRMED, NOT_ENTERED}; el ancla exige CLOSED_CONFIRMED.
    # R5: ausente, null, cadena vacía o de espacios y tipo incorrecto => UNKNOWN;
    # texto no vacío fuera del contrato => FAIL; texto admitido => conforme.
    CIERRES_CONTRATO = {"B1": ("r1", "r2", "rt_trunc", "anchor"), "B2": ("q1", "q2", "anchor")}
    FASES_CONTRATO = {
        "B1": ("reference_preparation", "open", "seek", "read", "eof_handling",
               "truncation_detection", "integrity", "final_verification", "close"),
        "B2": ("reference_preparation", "open", "seek", "read", "eof_handling",
               "truncation_detection", "integrity", "final_verification", "close"),
    }
    FASE_ESPERADA = {"truncation_detection": {"B1": "OK", "B2": "VALIDATED_BY_ANCHOR_STAMP_WINDOW"}}

    TIPOS_INCORRECTOS = (("nulo", None), ("vacia", ""), ("espacios", "   "),
                         ("entero", 7), ("booleano", True), ("lista", []), ("objeto", {}))

    def en_ambos_formatos(alt, funcion):
        def muta(c):
            for fmt in ("WAV", "FLAC"):
                funcion(c["by_format"][fmt][alt])
        return lambda s: s.mutar_compartido(muta)

    # 2.1 cierres ordinarios: valor admitido, texto contradictorio y los siete de tipo incorrecto
    for alt in ("B1", "B2"):
        for clave in CIERRES_CONTRATO[alt]:
            if clave == "anchor":
                continue
            base = "CE14_%s_%s" % (alt, clave)
            añade(base + "_conforme", "check14",
                  "%s close_states.%s = CLOSED_CONFIRMED (admitido)" % (alt, clave),
                  en_ambos_formatos(alt, lambda n, k=clave: n["close_states"].__setitem__(
                      k, "CLOSED_CONFIRMED")), "OK", "PASS")
            añade(base + "_contradictorio", "check14",
                  "%s close_states.%s = CERRADO (texto fuera de CIERRES_OK)" % (alt, clave),
                  en_ambos_formatos(alt, lambda n, k=clave: n["close_states"].__setitem__(
                      k, "CERRADO")), "FAIL", "FAIL")
            for nombre, valor in TIPOS_INCORRECTOS:
                añade(base + "_" + nombre, "check14",
                      "%s close_states.%s = %r (tipo no interpretable)" % (alt, clave, valor),
                      en_ambos_formatos(alt, lambda n, k=clave, v=valor:
                                        n["close_states"].__setitem__(k, v)),
                      "UNKNOWN", "UNKNOWN")
            añade(base + "_ausente", "check14",
                  "%s close_states sin la clave obligatoria %s" % (alt, clave),
                  en_ambos_formatos(alt, lambda n, k=clave: n["close_states"].pop(k)),
                  "UNKNOWN", "UNKNOWN")

    # 2.2 ancla: CLOSED_CONFIRMED, NOT_ENTERED, otro texto y los siete de tipo incorrecto
    for alt in ("B1", "B2"):
        base = "CE14_%s_anchor" % alt
        añade(base + "_closed_confirmed", "check14",
              "%s close_states.anchor = CLOSED_CONFIRMED (exigido)" % alt,
              en_ambos_formatos(alt, lambda n: n["close_states"].__setitem__(
                  "anchor", "CLOSED_CONFIRMED")), "OK", "PASS")
        añade(base + "_not_entered", "check14",
              "%s close_states.anchor = NOT_ENTERED (admitido en un cierre ordinario, "
              "no en el ancla)" % alt,
              en_ambos_formatos(alt, lambda n: n["close_states"].__setitem__(
                  "anchor", "NOT_ENTERED")), "FAIL", "FAIL")
        añade(base + "_contradictorio", "check14",
              "%s close_states.anchor = ANCLA_SIN_CERRAR (texto contradictorio)" % alt,
              en_ambos_formatos(alt, lambda n: n["close_states"].__setitem__(
                  "anchor", "ANCLA_SIN_CERRAR")), "FAIL", "FAIL")
        for nombre, valor in TIPOS_INCORRECTOS:
            añade(base + "_" + nombre, "check14",
                  "%s close_states.anchor = %r (tipo no interpretable)" % (alt, valor),
                  en_ambos_formatos(alt, lambda n, v=valor:
                                    n["close_states"].__setitem__("anchor", v)),
                  "UNKNOWN", "UNKNOWN")
        añade(base + "_ausente", "check14",
              "%s close_states sin la clave obligatoria anchor" % alt,
              en_ambos_formatos(alt, lambda n: n["close_states"].pop("anchor")),
              "UNKNOWN", "UNKNOWN")

    # 2.3 contenedor close_states: ausente, null y tipo incorrecto
    for alt in ("B1", "B2"):
        añade("CE14_%s_close_states_ausente" % alt, "check14",
              "%s sin close_states" % alt,
              en_ambos_formatos(alt, lambda n: n.pop("close_states")), "UNKNOWN", "UNKNOWN")
        añade("CE14_%s_close_states_nula" % alt, "check14",
              "%s con close_states = null" % alt,
              en_ambos_formatos(alt, lambda n: n.__setitem__("close_states", None)),
              "UNKNOWN", "UNKNOWN")
        añade("CE14_%s_close_states_lista" % alt, "check14",
              "%s con close_states = [] (tipo incorrecto)" % alt,
              en_ambos_formatos(alt, lambda n: n.__setitem__("close_states", [])),
              "UNKNOWN", "UNKNOWN")
        añade("CE14_%s_close_states_texto" % alt, "check14",
              "%s con close_states = \"CLOSED_CONFIRMED\" (tipo incorrecto)" % alt,
              en_ambos_formatos(alt, lambda n: n.__setitem__("close_states", "CLOSED_CONFIRMED")),
              "UNKNOWN", "UNKNOWN")

    # 2.4 claves ajenas al contrato de la alternativa: siguen siendo FAIL
    añade("CE14_B1_extra_q1", "check14",
          "B1 con la clave q1, que pertenece a B2 (contradicción estructural)",
          en_ambos_formatos("B1", lambda n: n["close_states"].__setitem__(
              "q1", "CLOSED_CONFIRMED")), "FAIL", "FAIL")
    añade("CE14_B2_extra_r1", "check14",
          "B2 con la clave r1, que pertenece a B1 (contradicción estructural)",
          en_ambos_formatos("B2", lambda n: n["close_states"].__setitem__(
              "r1", "CLOSED_CONFIRMED")), "FAIL", "FAIL")

    # ---- check 14: contrato de tipo de phases (R5) ------------------------ #
    def fase_esperada(alt, clave):
        return FASE_ESPERADA.get(clave, {}).get(alt, "OK")

    for alt in ("B1", "B2"):
        for clave in FASES_CONTRATO[alt]:
            base = "FA14_%s_%s" % (alt, clave)
            esperado = fase_esperada(alt, clave)
            añade(base + "_esperado", "check14",
                  "%s phases.%s = %r (valor esperado del contrato)" % (alt, clave, esperado),
                  en_ambos_formatos(alt, lambda n, k=clave, e=esperado:
                                    n["phases"].__setitem__(k, e)), "OK", "PASS")
            añade(base + "_contradictorio", "check14",
                  "%s phases.%s = \"NO_EJECUTADA\" (texto contradictorio no vacío)" % (alt, clave),
                  en_ambos_formatos(alt, lambda n, k=clave:
                                    n["phases"].__setitem__(k, "NO_EJECUTADA")), "FAIL", "FAIL")
            for nombre, valor in TIPOS_INCORRECTOS:
                añade(base + "_" + nombre, "check14",
                      "%s phases.%s = %r (tipo no interpretable)" % (alt, clave, valor),
                      en_ambos_formatos(alt, lambda n, k=clave, v=valor:
                                        n["phases"].__setitem__(k, v)),
                      "UNKNOWN", "UNKNOWN")
            añade(base + "_ausente", "check14",
                  "%s phases sin la clave obligatoria %s" % (alt, clave),
                  en_ambos_formatos(alt, lambda n, k=clave: n["phases"].pop(k)),
                  "UNKNOWN", "UNKNOWN")

    # 2.5 contenedor phases: ausente, null y tipo incorrecto
    for alt in ("B1", "B2"):
        añade("FA14_%s_phases_ausente" % alt, "check14",
              "%s sin phases" % alt,
              en_ambos_formatos(alt, lambda n: n.pop("phases")), "UNKNOWN", "UNKNOWN")
        añade("FA14_%s_phases_nula" % alt, "check14",
              "%s con phases = null" % alt,
              en_ambos_formatos(alt, lambda n: n.__setitem__("phases", None)),
              "UNKNOWN", "UNKNOWN")
        añade("FA14_%s_phases_lista" % alt, "check14",
              "%s con phases = [] (tipo incorrecto)" % alt,
              en_ambos_formatos(alt, lambda n: n.__setitem__("phases", [])),
              "UNKNOWN", "UNKNOWN")
        añade("FA14_%s_phases_objeto_anidado" % alt, "check14",
              "%s con phases = {\"open\": {\"status\": \"OK\"}} (valor no textual)" % alt,
              en_ambos_formatos(alt, lambda n: n.__setitem__("phases", {"open": {"status": "OK"}})),
              "UNKNOWN", "UNKNOWN")

    # ---- heredados del contrato B1/B2 (R2) ------------------------------- #
    añade("H01_b2_con_cierres_b1", "heredado",
          "B2 con close_states de B1 (incluye rt_trunc)",
          lambda s: s.mutar_compartido(lambda c: c["by_format"]["WAV"]["B2"].__setitem__(
              "close_states", {"r1": "CLOSED_CONFIRMED", "r2": "CLOSED_CONFIRMED",
                               "rt_trunc": "CLOSED_CONFIRMED", "anchor": "CLOSED_CONFIRMED"})),
          "FAIL", "UNKNOWN")
    añade("H02_b1_sin_rt_trunc", "heredado",
          "B1 sin la clave obligatoria rt_trunc en close_states "
          "(R5: clave obligatoria ausente => UNKNOWN, no FAIL)",
          lambda s: s.mutar_compartido(
              lambda c: c["by_format"]["WAV"]["B1"]["close_states"].pop("rt_trunc")),
          "UNKNOWN", "UNKNOWN")
    añade("H03_reader_no_cero", "heredado",
          "max_abs_diff_reader1 = 1e-12",
          lambda s: s.mutar_compartido(lambda c: c["by_format"]["WAV"]["B1"].__setitem__(
              "max_abs_diff_reader1", 1e-12)),
          "FAIL", "UNKNOWN")
    añade("H04_teardown_con_errores", "heredado",
          "teardown_errors con un elemento",
          lambda s: s.mutar_compartido(lambda c: c["by_format"]["WAV"]["B2"].__setitem__(
              "teardown_errors", ["fd 9 sin cerrar"])),
          "FAIL", "UNKNOWN")
    añade("H05_b1_recomposicion_false", "heredado",
          "B1 con partial_read_reassembly_exercised = false",
          lambda s: s.mutar_compartido(lambda c: c["by_format"]["WAV"]["B1"].__setitem__(
              "partial_read_reassembly_exercised", False)),
          "FAIL", "UNKNOWN")
    añade("H06_b2_truncacion_ok", "heredado",
          "B2 con phases.truncation_detection = OK (valor de B1)",
          lambda s: s.mutar_compartido(lambda c: c["by_format"]["WAV"]["B2"]["phases"].__setitem__(
              "truncation_detection", "OK")),
          "FAIL", "UNKNOWN")
    añade("H07_ganador_declarado", "heredado",
          "winner_declared = B1",
          lambda s: s.mutar_compartido(lambda c: c.__setitem__("winner_declared", "B1")),
          "FAIL", "UNKNOWN")

    # ---- JSON ------------------------------------------------------------ #
    añade("J01_json_ausente", "json",
          "No existe json/resultado.json",
          lambda s: os.unlink(s.json_path), "UNKNOWN", "UNKNOWN")
    añade("J02_json_corrupto", "json",
          "json/resultado.json no parsea",
          lambda s: open(s.json_path, "w").write("{no es json,,"), "UNKNOWN", "UNKNOWN")
    añade("J03_json_incompleto", "json",
          "JSON sin locations (estructura incompleta)",
          lambda s: s.mutar_informe(lambda d: d.pop("locations")), "UNKNOWN", "UNKNOWN")

    # ---- B9: contadores -------------------------------------------------- #
    añade("B9_01_checks_fail_ausente", "B9",
          "auditoría sin checks_fail",
          lambda s: s.escribir_auditoria(s._b8, quitar=("checks_fail",)), "OK", "UNKNOWN")
    añade("B9_02_checks_fail_nulo", "B9",
          "checks_fail=None",
          lambda s: s.escribir_auditoria(s._b8, {"checks_fail": "None"}), "OK", "UNKNOWN")
    añade("B9_03_checks_fail_tres", "B9",
          "checks_fail=3 (fallo confirmado)",
          lambda s: s.escribir_auditoria(s._b8, {"checks_fail": "3", "checks_ok": "13"}),
          "OK", "FAIL")
    añade("B9_04_checks_ok_quince", "B9",
          "checks_ok=15 con AUDITORIA=OK",
          lambda s: s.escribir_auditoria(s._b8, {"checks_ok": "15"}), "OK", "UNKNOWN")
    añade("B9_05_evidencia_ausente", "B9",
          "Falta control/bloques/B4.txt",
          lambda s: os.unlink(os.path.join(s.ses, "control", "bloques", "B4.txt")),
          "OK", "UNKNOWN")
    añade("B9_06_estado_c7_preexistente", "B9",
          "registro/estado_c7.txt ya existe: B9 no debe reescribirlo",
          lambda s: open(os.path.join(s.ses, "registro", "estado_c7.txt"), "w").write("previo\n"),
          "OK", "ABORTO_17")

    # En los casos que no son de B9, la clasificación esperada se deduce de la auditoría:
    # AUDITORIA=OK -> PASS, y FAIL/UNKNOWN se propagan tal cual (nunca se convierten en PASS).
    mapa = {"OK": "PASS", "FAIL": "FAIL", "UNKNOWN": "UNKNOWN"}
    lista = [(cid, grupo, desc, mut, b8,
              (b9 if cid.startswith("B9_") else mapa[b8]))
             for (cid, grupo, desc, mut, b8, b9) in lista]
    return lista


for _cid, _g, _d, _m, _b8, _b9 in casos():
    if _b9 == "PASS":
        PERMITEN_PASS.add(_cid)


# --------------------------------------------------------------------------- #
# Ejecución de un caso
# --------------------------------------------------------------------------- #
def restaurar_permisos(base):
    """Devuelve permisos utilizables para que el directorio temporal se pueda borrar."""
    for raiz, dirs, ficheros in os.walk(base):
        for d in dirs:
            ruta = os.path.join(raiz, d)
            if not os.path.islink(ruta):
                os.chmod(ruta, 0o700)
        for f in ficheros:
            ruta = os.path.join(raiz, f)
            if not os.path.islink(ruta):
                os.chmod(ruta, 0o600)


def ejecutar_caso(caso, cuerpos, raiz_tmp, detalle=False):
    cid, grupo, desc, mut, esp_b8, esp_b9 = caso
    base = os.path.join(raiz_tmp, cid)
    os.makedirs(base, exist_ok=True)
    ses = Sesion(base)
    ses.crear()

    obs_b9 = None
    rc_b9 = None
    motivo_b9 = ""
    es_b9 = cid.startswith("B9_")

    if es_b9:
        # Primero la auditoría real sobre la sesión intacta: de ahí salen los contadores
        # que el caso manipula después.
        b8_path = os.path.join(base, "b8.py")
        datos_b8, rc_b8, err_b8 = ejecutar(cuerpos["b8"], b8_path, ses.ses)
        ses._b8 = {
            "AUDITORIA": primero(datos_b8, "AUDITORIA") or "",
            "checks_total": primero(datos_b8, "checks_total") or "",
            "checks_ok": primero(datos_b8, "checks_ok") or "",
            "checks_fail": primero(datos_b8, "checks_fail") or "",
            "checks_unknown": primero(datos_b8, "checks_unknown") or "",
        }
        ses.escribir_auditoria(ses._b8)
        ses.completar_evidencias()
        if mut is not None:
            mut(ses)
        b9_path = os.path.join(base, "b9.py")
        datos_b9, rc_b9, err_b9 = ejecutar(cuerpos["b9"], b9_path, ses.ses)
        obs_b9 = primero(datos_b9, "clasificacion")
        if rc_b9 == 17:
            obs_b9 = "ABORTO_17"
        if obs_b9 is None and rc_b9 != 17:
            obs_b9 = "SIN_SALIDA"
        motivo_b9 = " | ".join(datos_b9.get("motivo", [])[:2]) or err_b9
    else:
        if mut is not None:
            mut(ses)
        b8_path = os.path.join(base, "b8.py")
        datos_b8, rc_b8, err_b8 = ejecutar(cuerpos["b8"], b8_path, ses.ses)
        if esp_b9 is not None:
            ses._b8 = {
                "AUDITORIA": primero(datos_b8, "AUDITORIA") or "",
                "checks_total": primero(datos_b8, "checks_total") or "",
                "checks_ok": primero(datos_b8, "checks_ok") or "",
                "checks_fail": primero(datos_b8, "checks_fail") or "",
                "checks_unknown": primero(datos_b8, "checks_unknown") or "",
            }
            # La auditoría que lee B9 es la que acaba de escribir B8, sin recomponerla:
            # así la prueba reproduce el flujo real B8 -> B9.
            ses.completar_evidencias()
            b9_path = os.path.join(base, "b9.py")
            datos_b9, rc_b9, err_b9 = ejecutar(cuerpos["b9"], b9_path, ses.ses)
            obs_b9 = primero(datos_b9, "clasificacion")
            if rc_b9 == 17:
                obs_b9 = "ABORTO_17"
            if obs_b9 is None and rc_b9 != 17:
                obs_b9 = "SIN_SALIDA"
            motivo_b9 = " | ".join(datos_b9.get("motivo", [])[:2]) or err_b9

    obs_b8 = primero(datos_b8, "AUDITORIA")
    motivo_b8 = primero(datos_b8, "motivo") or primero(datos_b8, "fallo") or ""

    restaurar_permisos(base)

    ok_b8 = obs_b8 == esp_b8
    ok_b9 = esp_b9 is None or obs_b9 == esp_b9
    estado = "OK" if (ok_b8 and ok_b9) else "FALLO"
    if estado == "FALLO" and detalle:
        print("    b8 esperado=%r observado=%r rc=%s %s" % (esp_b8, obs_b8, rc_b8, motivo_b8[:200]))
        if esp_b9 is not None:
            print("    b9 esperado=%r observado=%r rc=%s %s" % (esp_b9, obs_b9, rc_b9, motivo_b9[:200]))

    return {
        "id": cid, "grupo": grupo, "descripcion": desc,
        "esperado_b8": esp_b8, "observado_b8": obs_b8, "rc_b8": rc_b8,
        "esperado_b9": esp_b9, "observado_b9": obs_b9, "rc_b9": rc_b9,
        "resultado": estado,
        "detalle_b8": motivo_b8[:300],
        "detalle_b9": motivo_b9[:300],
    }


def comprobar_sintaxis(texto):
    """bash -n sobre todos los bloques; compile() sobre todos los cuerpos Python."""
    fallos = []
    tmp = tempfile.mkdtemp(prefix="c7r5bash-")
    try:
        for i, bloque in enumerate(bloques_bash(texto), 1):
            ruta = os.path.join(tmp, "b%02d.sh" % i)
            with open(ruta, "w", encoding="utf-8") as fh:
                fh.write(bloque)
            proc = subprocess.run(["bash", "-n", ruta], capture_output=True, text=True)
            if proc.returncode != 0:
                fallos.append("bash -n bloque %d: %s" % (i, proc.stderr.strip()[:120]))
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    # Se compilan LOS DIEZ cuerpos Python del documento, no sólo los tres anclados:
    # un heredoc con sintaxis rota también rompería el paquete.
    todos = [p.split("\nPY\n")[0] for p in re.split(r"<<'PY'\n", texto)[1:] if "\nPY\n" in p]
    for i, codigo in enumerate(todos, 1):
        try:
            compile(codigo, "<cuerpo%d>" % i, "exec")
        except SyntaxError as exc:
            fallos.append("cuerpo python %d no compila: %s" % (i, exc))
    return fallos, len(bloques_bash(texto)), len(todos)


# --------------------------------------------------------------------------- #
# main
# --------------------------------------------------------------------------- #
def main():
    ap = argparse.ArgumentParser(description="Banco de pruebas reproducible C7 (paquete R5, ejecutor R6)")
    ap.add_argument("--json", metavar="RUTA", help="escribe el JSON de resultados en RUTA")
    ap.add_argument("--sintaxis", action="store_true", help="sólo comprueba sintaxis de los bloques")
    ap.add_argument("--caso", metavar="PREFIJO", help="ejecuta sólo los casos cuyo id empieza por PREFIJO")
    ap.add_argument("--detalle", action="store_true", help="muestra los motivos de los casos que fallan")
    ap.add_argument("--conservar", action="store_true", help="no borra el directorio temporal")
    args = ap.parse_args()

    for ruta in (COMANDOS, PLANTILLA, NODO_B1, NODO_B2):
        if not os.path.isfile(ruta):
            sys.stderr.write("ERROR: falta %s\n" % ruta)
            return 2

    with open(COMANDOS, encoding="utf-8") as fh:
        texto = fh.read()
    cuerpos = extraer_cuerpos(texto)
    for necesario in ("b8", "b9"):
        if necesario not in cuerpos:
            sys.stderr.write("ERROR: no se pudo extraer el bloque %s\n" % necesario)
            return 2

    fallos_sintaxis, n_bash, n_py = comprobar_sintaxis(texto)
    print("Sintaxis: %d bloques bash, %d cuerpos python, %d fallos" % (n_bash, n_py, len(fallos_sintaxis)))
    for f in fallos_sintaxis:
        print("  " + f)
    if args.sintaxis:
        return 0 if not fallos_sintaxis else 1

    disponibles = casos()
    if args.caso:
        disponibles = [c for c in disponibles if c[0].startswith(args.caso)]
        if not disponibles:
            sys.stderr.write("ERROR: ningún caso empieza por %r\n" % args.caso)
            return 2

    raiz = tempfile.mkdtemp(prefix="c7r5-")
    resultados = []
    try:
        print("\n%-32s %-10s %-9s %-9s %-9s %-9s %s" % (
            "caso", "grupo", "esp_b8", "obs_b8", "esp_b9", "obs_b9", "resultado"))
        for caso in disponibles:
            r = ejecutar_caso(caso, cuerpos, raiz, args.detalle)
            resultados.append(r)
            print("%-32s %-10s %-9s %-9s %-9s %-9s %s" % (
                r["id"], r["grupo"], r["esperado_b8"], r["observado_b8"],
                r["esperado_b9"] or "-", r["observado_b9"] or "-", r["resultado"]))
    finally:
        if not args.conservar:
            shutil.rmtree(raiz, ignore_errors=True)

    total = len(resultados)
    correctos = sum(1 for r in resultados if r["resultado"] == "OK")
    # PASS indebido = una clasificación final PASS donde no toca, o una auditoría OK en un caso
    # que no es el fixture positivo. Los casos B9 necesitan la auditoría OK como punto de partida:
    # en ellos lo que no puede aparecer es un PASS de clasificación.
    indebidos = []
    for r in resultados:
        if r["id"] in PERMITEN_PASS:
            continue
        if r["id"].startswith("B9_"):
            if r["observado_b9"] == "PASS":
                indebidos.append(r["id"])
        elif r["observado_b8"] == "OK" or r["observado_b9"] == "PASS":
            indebidos.append(r["id"])
    print("\nTotal: %d | en el valor esperado: %d | fuera: %d" % (total, correctos, total - correctos))
    print("PASS indebidos: %d %s" % (len(indebidos), indebidos if indebidos else ""))
    print("Sintaxis: %s" % ("OK" if not fallos_sintaxis else "FALLOS %d" % len(fallos_sintaxis)))

    if args.json:
        salida = {
            "_nota": (
                "Resultados de un banco de pruebas SINTÉTICO ejecutado en Linux con los bloques "
                "extraídos de COMANDOS_TERMUX_C7_PROPUESTOS.md. No es una ejecución de C7 ni de la "
                "sonda R6: no hay Android, ni /storage/emulated/0, ni audio real."
            ),
            "generado_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
            "revision": "R5",
            "base_documental": "c780273bf99aeb89e6cc68fc3538f2d6471a004e",
            "paquete": os.path.basename(PAQUETE),
            "comandos": {"fichero": os.path.basename(COMANDOS), "sha256": sha256_fichero(COMANDOS)},
            "fixtures": {os.path.basename(p): sha256_fichero(p) for p in (NODO_B1, NODO_B2, PLANTILLA)},
            "entorno": {
                "python": sys.version.split()[0],
                "plataforma": sys.platform,
                "uid": os.geteuid() if hasattr(os, "geteuid") else None,
            },
            "sintaxis": {"bloques_bash": n_bash, "cuerpos_python": n_py, "fallos": fallos_sintaxis},
            "resumen": {
                "total": total, "en_valor_esperado": correctos,
                "fuera": total - correctos, "pass_indebidos": indebidos,
                "permiten_pass": sorted(PERMITEN_PASS),
            },
            "casos": resultados,
        }
        with open(args.json, "w", encoding="utf-8") as fh:
            json.dump(salida, fh, ensure_ascii=False, indent=2)
            fh.write("\n")
        print("Resultados escritos en %s" % args.json)

    return 0 if (correctos == total and not indebidos and not fallos_sintaxis) else 1


if __name__ == "__main__":
    sys.exit(main())
