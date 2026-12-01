#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Sonda independiente PC-02 — Lectura controlada de audio WAV / FLAC (B1 vs B2).

Propósito:
- Evaluar de forma metodológica y operacionalmente independiente en Android 16 /
  HyperOS / Termux ARM64 (`aarch64`), sin declarar ganador por anticipado, las dos
  alternativas de lectores con cursores independientes de `6G.1`:
    * B1 — `PreadVirtualIO` (`SF_VIRTUAL_IO` de `libsndfile` sobre `os.pread`).
    * B2 — `ReopenVerifiedFD` (`os.open` independiente + verificación `fstat`
      contra `InputAnchor` vivo + `sf_open_fd(..., closefd=False)`).
- Obtiene la referencia PCM por una vía independiente tanto de B1 como de B2.
- Aísla B1 y B2 bajo límites de excepción `Exception` independientes (preservando
  `KeyboardInterrupt` y `SystemExit`), incluyendo sus fases de verificación final
  y cierre, sin compartir anclas, descriptores ni estado mutable.
- Registra inmediatamente cada directorio y archivo creado en `generated_artifacts`
  (incluyendo fallos parciales y marcando `identity_confirmed = False` sin inventar
  `(st_dev, st_ino)` si fallara la acreditación de identidad).
- Valida los directorios destino con ANCLAJE PRIVADO (AT-01-R5): ancla = ancestro
  accesible más profundo del destino (nunca `/`), descenso relativo componente a
  componente con `O_DIRECTORY | O_NOFOLLOW`, comparación `lstat`/`fstat` de
  `(st_dev, st_ino)` y del tipo, relectura de cada componente tras abrirlo
  (testigo de sustitución) y reapertura del destino con `O_RDONLY` para acreditar
  que está vacío. `O_PATH` se usa sólo para atravesar cuando `O_RDONLY` se deniega.
- Cero borrado automático (`MANUAL_ONLY_CONSERVED_FOR_INSPECTION`).
- Sin ejecución automática al importar (`--plan` devuelve `NOT_EXECUTED`).

Versión candidata AT-01-R2 (revisión técnica independiente de AT-01 PC-02 H2).
- Artefacto SEPARADO y trazable: NO sustituye a la fuente canónica congelada.
- Fuente congelada de referencia: SDV-SDI_SGM,
  herramientas/fase0_termux_6g1/sonda_pc02_soundfile_io.py @ commit
  cc120f96d25663864a938cf848d0596d1ab797c5 (SHA-256 428f43e6...081f,
  git blob 6a07bdbc...8618). Esa fuente no se modifica.
- Alcance heredado de AT-01-R2: H1 (declaración CFFI de SF_VIRTUAL_IO), H2
  (contrato de excepciones en la frontera C) y H3 (propiedad y cierre de fd_r).
- Alcance propio de AT-01-R3: H3-A (liberación del handle nativo `SNDFILE*`
  exactamente una vez) y H3-B (límites reales de la verificación de identidad
  del descriptor). H1 y H2 no se modifican.
- Alcance propio de AT-01-R4: H3-A, atribución del cierre nativo. Se elimina el
  flush preventivo de R3 (que provocaba un doble flush) y se instrumenta el
  ÚNICO `flush()` de `SoundFile.close()` para poder distinguir un fallo del
  flush de un fallo dentro de `sf_close()`. H3-B no cambia.
- Alcance propio de AT-01-R6: `build_plan_description()` (salida de `--plan`) describe el
  anclaje que el código ejecuta de verdad: ancla = ancestro accesible (nunca '/'), descenso
  relativo por componentes con `dir_fd`, `O_NOFOLLOW`, `lstat`/`fstat` y relectura, `O_PATH`
  sólo como tránsito, reapertura obligatoria del destino con `O_RDONLY` y `realpath` sólo como
  contraste de canonicidad. No cambia ninguna comprobación ni el comportamiento: sólo la
  descripción y las pruebas que impiden que vuelva a divergir.
- Alcance propio de AT-01-R5: (a) ANCLAJE H3 compatible con Android 16/Termux, que
  no depende de abrir `/` ni de recorrer `/data` desde un descriptor `O_PATH` de la
  raíz (ambas cosas devuelven EACCES en el dispositivo); (b) INFORME: un fallo al
  escribir `--json-out` ya no oculta mediante un traceback el diagnóstico de la
  validación, que se emite siempre por stdout. H1, H2, H3-A y H3-B no se alteran.
- No altera fórmulas DSP, objetivos funcionales ni contratos ajenos a H1-H3.
- No ejecuta la sonda al importarse; `main()` sigue siendo la única entrada.
"""

import argparse
import hashlib
import io
import json
import math
import os
import platform
import stat
import struct
import sys
import time

# Seams de instrumentación (AT-01-R2): permiten a las pruebas sintéticas
# observar y simular fallos de las syscalls de cierre sin parchear el módulo
# `os` global. En ejecución normal son exactamente `os.fstat` / `os.close`.
_os_fstat = os.fstat
_os_close = os.close

PROBE_ID = "PC-02"
PROBE_NAME = "soundfile_wav_flac_b1_vs_b2"
PROBE_VERSION = "1.5.2-at01r6"

CANDIDATE_PROVENANCE = {
    "artifact": "AT-01-R6 coherencia del plan de ejecución H3 con el anclaje implementado",
    "canonical_source_repo": "arielwilliam1986-source/SDV-SDI_SGM",
    "canonical_source_commit": "cc120f96d25663864a938cf848d0596d1ab797c5",
    "canonical_source_path": (
        "herramientas/fase0_termux_6g1/sonda_pc02_soundfile_io.py"
    ),
    "canonical_source_sha256": (
        "428f43e669471504a7e53d2ca57869c300f23659e113fc3f5f49479c7105081f"
    ),
    "canonical_source_git_blob": "6a07bdbc208aaf14ad5ba78c9c9ad7df08f08618",
    "parent_artifact": "AT-01-R5 (histórico, inmutable)",
    "parent_commit": "44f42d6b18cd8684d1d260e18200f7efd2cb5566",
    "parent_candidate_path": "AT01_R5/candidata/sonda_pc02_soundfile_io_at01r5.py",
    "parent_candidate_sha256": (
        "ffe79ba1e03d5168f9481684a325eb70ed1f3ecda60f4b5e69d56fae6f001013"
    ),
    "parent_candidate_git_blob": "f6c3c905277a5246078d856a3682d2fbaf5c9124",
    "base_probe_version": "1.5.1-at01r5",
    "scope": (
        "coherencia del plan de ejecución (--plan) con el anclaje H3 implementado: "
        "sin abrir '/', descenso relativo, O_PATH sólo de tránsito, reapertura O_RDONLY "
        "obligatoria y realpath sólo como contraste (H1, H2, H3, H3-A y H3-B se conservan "
        "sin cambios; no se altera ninguna comprobación)"
    ),
    "h1_h2_h3a_h3b_contract_changed": False,
    "integrated_into_main": False,
    "phase0_authorized": False,
}

ST_NOT_ENTERED = "NOT_ENTERED"
ST_OPEN_OWNED = "OPEN_OWNED"
ST_CLOSE_DISPATCHED = "CLOSE_DISPATCHED"
ST_CLOSED_CONFIRMED = "CLOSED_CONFIRMED"
ST_CLOSE_ATTEMPTED_UNCONFIRMED = "CLOSE_ATTEMPTED_UNCONFIRMED"

SYNTH_SR = 44100
SYNTH_FRAMES = 4096
SYNTH_CHANNELS = 2

FORBIDDEN_SEGMENTS = frozenset(
    {
        "",
        ".",
        "..",
        "storage",
        "emulated",
        "0",
        "sdcard",
        "dcim",
        "music",
        "download",
        "downloads",
        "documents",
        "pictures",
        "movies",
        "whatsapp",
        "telegram",
        "sdv-sdi_sgm",
        "proyecto sdv-sdi_sgm",
        "etapa_6g1_correccion_lectura_segura",
        "herramientas",
        ".git",
    }
)


class LecturaVirtualFallida6G1(RuntimeError):
    """Error determinista de PROTOCOLO levantado al volver de C.

    AT-01-R2: agrupa únicamente violaciones detectadas por código propio
    (truncamiento antes de locked_size, intento de escritura, whence u offset
    inválido). Las excepciones Python capturadas en la frontera C NO se
    convierten en este error: se conservan y se re-lanzan con su identidad.
    """


class DeclaracionCFFIVirtualIOFallida6G1(RuntimeError):
    """
    Fallo al construir la interfaz `SF_VIRTUAL_IO` con las firmas resueltas.

    AT-01-R2 / H1: se levanta cuando ninguna de las declaraciones candidatas de
    un callback es aceptada por el parser de cffi del `ffi` en uso, o cuando la
    estructura no admite la firma resuelta. Conserva el detalle de los intentos
    para que el evaluador lo registre como evidencia (nunca se silencia).
    """


VIO_ROLE_CANDIDATES = (
    ("get_filelen", ("sf_vio_get_filelen", "sf_count_t(void *)")),
    ("seek", ("sf_vio_seek", "sf_count_t(sf_count_t, int, void *)")),
    ("read", ("sf_vio_read", "sf_count_t(void *, sf_count_t, void *)")),
    (
        "write",
        (
            "sf_vio_write",
            "sf_count_t(void const *, sf_count_t, void *)",
            "sf_count_t(void *, sf_count_t, void *)",
        ),
    ),
    ("tell", ("sf_vio_tell", "sf_count_t(void *)")),
)


def _probe_callback_stub(*_args):
    return 0


def _resolve_vio_cdecls(ffi):
    """
    Resuelve la declaración de cada callback de `SF_VIRTUAL_IO` contra la tabla
    de tipos del `ffi` recibido (AT-01-R2 / H1).

    Orden de preferencia por rol:
      1. El typedef `sf_vio_*` de la propia atadura de soundfile: expresa el
         tipo exacto que la estructura `SF_VIRTUAL_IO` espera y por tanto evita
         cualquier ambigüedad de declaración en línea.
      2. Una forma equivalente y portable de la firma C.
      3. Para `write`, la forma sin `const` como último recurso (ABI idéntica),
         documentada y registrada.

    Devuelve `(dict_rol_firma, lista_de_intentos)`. La lista de intentos es
    evidencia verificable: registra qué forma se aceptó y qué error produjo cada
    forma rechazada.
    """
    resolved = {}
    attempts = []
    for role, candidates in VIO_ROLE_CANDIDATES:
        chosen = None
        for cdecl in candidates:
            entry = {"role": role, "cdecl": cdecl}
            try:
                ffi.callback(cdecl, _probe_callback_stub)
            except Exception as exc:
                entry["accepted"] = False
                entry["error"] = (
                    f"{type(exc).__name__}: {' '.join(str(exc).split())}"
                )
                attempts.append(entry)
                continue
            entry["accepted"] = True
            attempts.append(entry)
            chosen = cdecl
            break
        if chosen is None:
            raise DeclaracionCFFIVirtualIOFallida6G1(
                f"ninguna firma aceptada para el callback SF_VIRTUAL_IO {role!r}: "
                f"{[a for a in attempts if a['role'] == role]}"
            )
        resolved[role] = chosen
    return resolved, attempts


def _annotate_exception(exc, note):
    """
    Añade una nota de contexto a una excepción conservada (Python >= 3.11).

    AT-01-R2 / H2: la excepción original se conserva y re-lanza con su
    identidad; la nota sólo añade trazabilidad del punto de la frontera C.
    """
    try:
        add_note = getattr(exc, "add_note", None)
        if add_note is not None:
            add_note(note)
    except Exception:
        pass


def _platform_metadata():
    uname = platform.uname()
    return {
        "sys_platform": sys.platform,
        "python_version": sys.version.split()[0],
        "machine": uname.machine,
        "system": uname.system,
        "release": uname.release,
        "termux_version": os.environ.get("TERMUX_VERSION"),
        "has_termux_prefix": bool("com.termux" in os.environ.get("PREFIX", "")),
    }


def build_plan_description():
    return {
        "probe_id": PROBE_ID,
        "probe_name": PROBE_NAME,
        "probe_version": PROBE_VERSION,
        "candidate_provenance": CANDIDATE_PROVENANCE,
        "status": "NOT_EXECUTED",
        "platform": _platform_metadata(),
        "purpose": (
            "Evaluar de forma independiente B1 (PreadVirtualIO sobre SF_VIRTUAL_IO) y "
            "B2 (ReopenVerifiedFD sobre sf_open_fd closefd=False) con WAV y FLAC "
            "sintéticos frente a una referencia PCM independiente de ambas alternativas."
        ),
        "operations_if_authorized": [
            "Validar la ruta destino y elegir un ancla ACCESIBLE: se prueban como ancla los "
            "ancestros del destino, del más profundo al más superficial, terminando en el "
            "padre de la raíz permitida ($HOME o /storage/emulated/0). '/' nunca se abre ni "
            "se usa como ancla.",
            "Descender desde esa ancla componente a componente con dir_fd y "
            "O_DIRECTORY|O_NOFOLLOW, comprobando en cada paso que el componente no es un "
            "enlace, que es un directorio real y que (st_dev, st_ino) coincide entre lstat y "
            "fstat, y releyendo el componente para detectar sustituciones. Si la apertura con "
            "O_RDONLY se deniega se atraviesa con O_PATH, que no permite leer ni enumerar.",
            "Reabrir el directorio destino con O_RDONLY|O_DIRECTORY|O_NOFOLLOW sobre el "
            "descriptor alcanzado (si la reapertura falla, la validación es FAIL; O_PATH no "
            "acredita el contenido) y comprobar con os.scandir que está vacío antes de crear "
            "objetos. os.path.realpath se usa sólo para contrastar la canonicidad del ancla.",

            "Importar numpy y soundfile registrando versiones exactas (incl. libsndfile).",
            "Crear subdirectorio pc02_run_<utc>_<pid> y los archivos sintetico_pc02.wav y "
            "sintetico_pc02.flac registrando cada objeto inmediatamente al crearlo.",
            "Construir y verificar la referencia PCM por vía independiente de B1 y B2.",
            "Ejecutar B1 y B2 bajo límites de excepción Exception independientes (incluyendo "
            "verificación final y cierre, sin compartir descriptores ni estado mutable y "
            "preservando KeyboardInterrupt/SystemExit).",
            "Conservar todos los artefactos sin ningún borrado automático.",
        ],
        "h3_anchor": _h3_plan_block(),
    }


def _protected_inodes_nofollow():
    inodes = set()
    for c in (".", os.path.dirname(__file__) or "."):
        try:
            st = os.lstat(c)
            inodes.add((int(st.st_dev), int(st.st_ino)))
        except OSError:
            pass
    return inodes


H3_R5_STRATEGY = "anclaje_privado_descenso_relativo"

# Etiquetas de los flags realmente usados. Se definen una sola vez y las comparten la
# implementación y la descripción del plan, para que no puedan divergir.
H3_FLAGS_READONLY_LABEL = "O_RDONLY|O_DIRECTORY|O_NOFOLLOW"
H3_FLAGS_OPATH_LABEL = "O_PATH|O_DIRECTORY|O_NOFOLLOW"

H3_R5_LIMITS = (
    "el ancla nunca es '/': en Android 16 open('/') con O_RDONLY|O_DIRECTORY devuelve EACCES, "
    "y openat('data') desde un descriptor O_PATH de '/' tambien devuelve EACCES",
    "los componentes situados por encima del ancla elegida no se abren uno a uno; su canonicidad "
    "se contrasta con os.path.realpath (solo como comprobacion, nunca como mecanismo de anclaje) "
    "y la ruta se rechaza si no coincide",
    "O_PATH se usa unicamente para atravesar y comparar identidad; el directorio destino se reabre "
    "con O_RDONLY|O_DIRECTORY|O_NOFOLLOW y, si eso falla, la validacion es FAIL (nunca PASS)",
    "queda una ventana TOCTOU entre la ultima comprobacion de identidad y el uso posterior del "
    "descriptor: se reduce releyendo cada componente tras abrirlo, pero no se elimina",
    "no hay inmunidad frente a modificaciones de otro proceso con el MISMO UID: puede crear, "
    "borrar o sustituir entradas dentro de directorios que ya controla",
    "no se afirma proteccion universal: el modelo es 'ancla accesible + descenso relativo "
    "verificado componente a componente'",
)


# Claims del plan: cada afirmación que la descripción hace sobre el anclaje, con el
# identificador que las pruebas de coherencia comprueban contra el código y contra el
# comportamiento observado. Si el código cambia y el plan no, las pruebas fallan.
H3_PLAN_CLAIMS = {
    "no_root_open": (
        "no se abre '/' en ningún momento: ni como ancla, ni como descriptor de directorio "
        "para iniciar el descenso"
    ),
    "anchor_selection": (
        "el ancla es un ancestro accesible del destino, elegido del más profundo al más "
        "superficial y terminando en el padre de la raíz permitida"
    ),
    "relative_descent": (
        "el descenso hasta el destino es relativo, componente a componente, con dir_fd"
    ),
    "identity_lstat_fstat": (
        "en cada paso se compara (st_dev, st_ino) y el tipo entre lstat y fstat"
    ),
    "substitution_reread": (
        "cada componente se relee tras abrirlo; si la identidad cambia, se rechaza"
    ),
    "opath_traversal_only": (
        "O_PATH sólo se usa como descriptor de tránsito cuando O_RDONLY se deniega; no "
        "permite leer ni enumerar y nunca se acepta como descriptor del destino"
    ),
    "destination_readonly_reopen": (
        "el destino se reabre con O_RDONLY|O_DIRECTORY|O_NOFOLLOW y, si falla, la validación "
        "es FAIL (nunca PASS)"
    ),
    "empty_dir_scan": (
        "el destino se enumera con os.scandir sobre el descriptor O_RDONLY y debe estar vacío"
    ),
    "realpath_crosscheck_only": (
        "os.path.realpath sólo contrasta la canonicidad del ancla candidata; no es mecanismo "
        "de anclaje ni sustituye a las comprobaciones con descriptores"
    ),
    "fail_closed": (
        "cualquier error de acceso, identidad o enumeración produce FAIL con motivo; nunca se "
        "interpreta como ausencia de archivo ni como PASS"
    ),
    "toctou_not_eliminated": (
        "la ventana TOCTOU se reduce con la relectura por componente, pero no se elimina"
    ),
    "same_uid_not_immune": (
        "no hay inmunidad frente a otro proceso con el mismo UID que controle los directorios "
        "implicados"
    ),
}


def _h3_plan_block():
    """
    Descripción estructurada del anclaje H3, derivada de las mismas constantes que usa la
    implementación (estrategia, etiquetas de flags y límites) para que no puedan divergir.
    """
    return {
        "strategy": H3_R5_STRATEGY,
        "root_slash_used": False,
        "anchor_selection": (
            "Se prueban como ancla los ancestros del destino, del más profundo al más "
            "superficial: se parte del padre del destino y se termina en el padre de la raíz "
            "permitida ($HOME para 'termux_privado'; /storage/emulated/0 para "
            "'android_compartido'). '/' nunca es candidata."
        ),
        "anchor_candidates_order": "padre_del_destino -> ... -> raiz_permitida -> padre_de_la_raiz_permitida",
        "anchor_validation": [
            "lstat del candidato: debe ser directorio real y no enlace simbólico",
            "os.path.realpath(candidato) debe coincidir exactamente con el candidato "
            "(contraste de canonicidad; el resultado NO se usa para abrir nada)",
            "apertura con " + H3_FLAGS_READONLY_LABEL + "; si el acceso se deniega, "
            "respaldo " + H3_FLAGS_OPATH_LABEL,
            "fstat del descriptor y comparación de (st_dev, st_ino) y del tipo con el lstat",
        ],
        "descent": (
            "Desde el ancla se desciende componente a componente con dir_fd (openat relativo), "
            "sin reconstruir rutas absolutas y sin suponer que '/' pueda abrirse como "
            "directorio."
        ),
        "per_component_checks": [
            "lstat(componente, dir_fd=descriptor_padre): rechazo de enlaces y de no-directorios",
            "open(componente, " + H3_FLAGS_READONLY_LABEL + ", dir_fd=descriptor_padre)",
            "fstat del nuevo descriptor y comparación de (st_dev, st_ino) con el lstat previo",
            "relectura del componente con el descriptor del padre (testigo de sustitución): "
            "si la identidad cambia, se rechaza",
            "cierre del descriptor del padre antes de continuar",
            "comprobación de inodo protegido ('.' y directorio del módulo) al alcanzar la raíz "
            "permitida",
        ],
        "flags": {
            "readonly": H3_FLAGS_READONLY_LABEL,
            "opath": H3_FLAGS_OPATH_LABEL,
            "opath_policy": H3_PLAN_CLAIMS["opath_traversal_only"],
        },
        "opath_policy": H3_PLAN_CLAIMS["opath_traversal_only"],
        "destination_reopen": (
            "El destino se reabre obligatoriamente con " + H3_FLAGS_READONLY_LABEL + " sobre "
            "el descriptor alcanzado; si esa reapertura falla, la validación es FAIL, porque "
            "O_PATH no basta para acreditar el contenido."
        ),
        "destination_reopen_flags": H3_FLAGS_READONLY_LABEL,
        "empty_dir_check": H3_PLAN_CLAIMS["empty_dir_scan"],
        "realpath_role": H3_PLAN_CLAIMS["realpath_crosscheck_only"],
        "identity_checks": H3_PLAN_CLAIMS["identity_lstat_fstat"],
        "toctou": H3_PLAN_CLAIMS["toctou_not_eliminated"],
        "same_uid": H3_PLAN_CLAIMS["same_uid_not_immune"],
        "fail_closed": H3_PLAN_CLAIMS["fail_closed"],
        "limits": list(H3_R5_LIMITS),
        "claims": dict(H3_PLAN_CLAIMS),
    }


class _H3DescentError(Exception):
    """Fallo interno del descenso relativo; se traduce a motivo de rechazo."""


def _h3_dir_flags_readonly():
    return os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW | getattr(os, "O_CLOEXEC", 0)


def _h3_dir_flags_opath():
    opath = getattr(os, "O_PATH", 0)
    if not opath:
        return None
    return opath | os.O_DIRECTORY | os.O_NOFOLLOW | getattr(os, "O_CLOEXEC", 0)


def _h3_close_quiet(fd):
    if fd is None:
        return
    try:
        os.close(fd)
    except OSError:
        pass


def _h3_anchor_candidates(cleaned, allowed_root):
    """
    Ancestros del destino utilizables como ancla, del mas profundo al mas superficial.

    Se empieza por el padre del destino (anclaje privado: cuantos menos componentes resuelva
    el nucleo, menos superficie) y se termina en el padre del root permitido, que corresponde
    a la alternativa 'padre accesible de HOME' con recorrido relativo del componente final.
    Nunca se incluye '/'.
    """
    cands = []
    cur = os.path.dirname(cleaned)
    while True:
        if cur and cur != "/":
            cands.append(cur)
        if cur == allowed_root or cur in ("", "/"):
            break
        cur = os.path.dirname(cur)
    parent = os.path.dirname(allowed_root)
    if parent and parent != allowed_root and parent != "/":
        cands.append(parent)
    return cands


def _h3_open_component(comp, dir_fd, role):
    """
    Abre un directorio con O_NOFOLLOW: primero O_RDONLY y, si el acceso se deniega, O_PATH.

    Devuelve (fd, descripcion_de_flags, motivo_de_error). `fd` es None si no se pudo abrir.
    """
    try:
        fd = os.open(comp, _h3_dir_flags_readonly(), dir_fd=dir_fd)
        return fd, H3_FLAGS_READONLY_LABEL, None
    except OSError as exc_ro:
        opath_flags = _h3_dir_flags_opath()
        if opath_flags is None:
            return (
                None,
                None,
                f"fallo al abrir '{comp}' ({role}) con O_DIRECTORY|O_NOFOLLOW ({exc_ro}); "
                "la plataforma no expone O_PATH",
            )
        try:
            fd = os.open(comp, opath_flags, dir_fd=dir_fd)
            return fd, H3_FLAGS_OPATH_LABEL, None
        except OSError as exc_op:
            return (
                None,
                None,
                f"fallo al abrir '{comp}' ({role}) con O_DIRECTORY|O_NOFOLLOW: "
                f"O_RDONLY={exc_ro}; O_PATH={exc_op}",
            )


def _h3_descender(fd_anchor, anchor_path, rest, allowed_root, protected_inos, rep):
    """
    Desciende componente a componente desde el ancla. Toma posesion de `fd_anchor`.

    En cada paso: lstat(dir_fd), rechazo de enlaces y no-directorios, apertura con
    O_DIRECTORY|O_NOFOLLOW, comparacion de (st_dev, st_ino) lstat/fstat, relectura del
    componente con el descriptor del padre (testigo TOCTOU) y cierre del descriptor anterior.

    Devuelve (fd_destino, motivo_de_error). Si hay error, devuelve (None, motivo) habiendo
    cerrado todos los descriptores que abrio.
    """
    cur_fd = fd_anchor
    cur_path = anchor_path
    transferido = False
    try:
        for comp in rest:
            cur_path = f"{cur_path}/{comp}"
            role = "root_component" if len(cur_path) <= len(allowed_root) else "target_subpath"
            try:
                st_l = os.lstat(comp, dir_fd=cur_fd)
            except OSError as exc:
                raise _H3DescentError(
                    f"componente '{comp}' ({role}) inaccesible o inexistente ({exc})"
                )
            if stat.S_ISLNK(st_l.st_mode):
                raise _H3DescentError(
                    f"enlace simbólico rechazado en componente '{comp}' ({role})"
                )
            if not stat.S_ISDIR(st_l.st_mode):
                raise _H3DescentError(
                    f"componente '{comp}' ({role}) no es directorio real"
                )

            fd_next, flags_desc, motivo = _h3_open_component(comp, cur_fd, role)
            if fd_next is None:
                raise _H3DescentError(motivo)
            try:
                st_f = os.fstat(fd_next)
            except OSError as exc:
                _h3_close_quiet(fd_next)
                raise _H3DescentError(f"fstat falló en componente '{comp}' ({role}) ({exc})")
            ident_l = (int(st_l.st_dev), int(st_l.st_ino))
            ident_f = (int(st_f.st_dev), int(st_f.st_ino))
            if not stat.S_ISDIR(st_f.st_mode) or ident_l != ident_f:
                _h3_close_quiet(fd_next)
                raise _H3DescentError(
                    f"inconsistencia lstat/fstat en componente '{comp}' ({role})"
                )

            # Testigo TOCTOU: se vuelve a leer el componente con el descriptor del padre.
            try:
                st_l2 = os.lstat(comp, dir_fd=cur_fd)
            except OSError as exc:
                _h3_close_quiet(fd_next)
                raise _H3DescentError(
                    f"relectura fallida en componente '{comp}' ({role}) ({exc})"
                )
            if (int(st_l2.st_dev), int(st_l2.st_ino)) != ident_l:
                _h3_close_quiet(fd_next)
                raise _H3DescentError(
                    f"sustitución durante la validación en componente '{comp}' ({role}): "
                    "la identidad cambió entre las dos lecturas"
                )

            _h3_close_quiet(cur_fd)
            cur_fd = fd_next
            rep["components"].append(
                {
                    "name": comp,
                    "role": role,
                    "path": cur_path,
                    "flags": flags_desc,
                    "identity_confirmed": True,
                    "opath": flags_desc.startswith("O_PATH"),
                }
            )
            if flags_desc.startswith("O_PATH"):
                rep["opath_used_for_traversal"] = True
            if len(cur_path) >= len(allowed_root) and ident_f in protected_inos:
                raise _H3DescentError(
                    f"componente '{comp}' ({role}) coincide con inodo protegido"
                )
        transferido = True
        return cur_fd, None
    except _H3DescentError as exc:
        return None, str(exc)
    finally:
        if not transferido:
            _h3_close_quiet(cur_fd)


def _validate_and_open_isolated_empty_dir(raw_path, expected_domain, anchor_report=None):
    """
    Valida y abre un directorio destino aislado con ANCLAJE PRIVADO (AT-01-R5).

    R4 anclaba en '/' (open('/') con O_RDONLY|O_DIRECTORY u O_NOFOLLOW devuelve EACCES en
    Android 16). R5 sustituye ese anclaje por:

      1. ancla = ancestro accesible mas profundo del destino (nunca '/');
      2. descenso relativo componente a componente desde esa ancla con O_DIRECTORY|O_NOFOLLOW;
      3. comparacion lstat/fstat de (st_dev, st_ino) y del tipo en cada paso;
      4. relectura del componente tras abrirlo (testigo de sustitucion);
      5. reapertura del destino con O_RDONLY|O_DIRECTORY|O_NOFOLLOW y comprobacion de vacio.

    No usa realpath() como mecanismo de anclaje (solo como contraste de canonicidad), no
    convierte errores de acceso en ausencia de archivos y no elimina ninguna comprobacion.
    Devuelve (True, (fd, ruta_canonica)) o (False, motivo).
    """
    rep = anchor_report if anchor_report is not None else {}
    rep.update(
        {
            "strategy": H3_R5_STRATEGY,
            "probe_version": PROBE_VERSION,
            "root_slash_used": False,
            "symlinks_followed": False,
            "status": "FAIL",
            "reason": None,
            "anchor_path": None,
            "anchor_flags": None,
            "anchor_identity_confirmed": False,
            "anchor_realpath_matches": None,
            "anchor_opath_only": None,
            "components": [],
            "candidates": [],
            "destination_identity_confirmed": False,
            "empty_dir_confirmed": False,
            "opath_used_for_traversal": False,
            "descriptors_closed": True,
            "limits": list(H3_R5_LIMITS),
        }
    )

    def _rechazo(motivo):
        rep["status"] = "FAIL"
        rep["reason"] = motivo
        return False, motivo

    if not isinstance(raw_path, str) or not raw_path or raw_path.strip() != raw_path:
        return _rechazo("ruta vacía o con espacios extremos")
    if not raw_path.startswith("/"):
        return _rechazo("se exige ruta absoluta explícita")

    cleaned = raw_path[:-1] if (len(raw_path) > 1 and raw_path.endswith("/")) else raw_path
    if cleaned == "/" or "//" in cleaned or os.path.normpath(cleaned) != cleaned:
        return _rechazo("se exige ruta canónica normalizada distinta de '/' sin '.', '..' ni '//'")

    if expected_domain == "termux_privado":
        home_raw = os.environ.get("HOME", "")
        if not home_raw or not home_raw.startswith("/") or home_raw.strip() != home_raw:
            return _rechazo("variable HOME ausente, con espacios o no absoluta")
        allowed_root = home_raw[:-1] if (len(home_raw) > 1 and home_raw.endswith("/")) else home_raw
        if allowed_root == "/" or "//" in allowed_root or os.path.normpath(allowed_root) != allowed_root:
            return _rechazo("raíz HOME inválida o no canónica")
    elif expected_domain == "android_compartido":
        allowed_root = "/storage/emulated/0"
    else:
        return _rechazo(f"dominio desconocido: {expected_domain}")

    root_parts = allowed_root[1:].split("/")
    if any(p in ("", ".", "..") for p in root_parts):
        return _rechazo("la raíz permitida contiene componentes inválidos")

    if not cleaned.startswith(allowed_root + "/"):
        return _rechazo(
            f"la ruta no está dentro de la ubicación permitida ({allowed_root}/fase0_...)"
        )

    rel_parts = cleaned[len(allowed_root) + 1 :].split("/")
    if not rel_parts or not rel_parts[0].lower().startswith("fase0_"):
        return _rechazo(
            f"el primer subdirectorio bajo {allowed_root} debe comenzar por 'fase0_'"
        )
    for seg in rel_parts:
        if seg.lower() in FORBIDDEN_SEGMENTS:
            return _rechazo(f"segmento de ruta prohibido o reservado: {seg}")

    protected_inos = _protected_inodes_nofollow()
    cands = _h3_anchor_candidates(cleaned, allowed_root)
    rep["candidates_planned"] = list(cands)
    if not cands:
        return _rechazo("no hay ancla candidata para la ruta (no se usa '/')")

    fd_dest = None
    try:
        fd_dest = None
        for cand in cands:
            intento = {"path": cand, "ok": False, "reason": None, "flags": None}
            rep["candidates"].append(intento)
            try:
                st_l = os.lstat(cand)
            except OSError as exc:
                intento["reason"] = f"lstat del ancla falló ({exc})"
                continue
            if stat.S_ISLNK(st_l.st_mode):
                return _rechazo(f"ancla candidata '{cand}' es un enlace simbólico")
            if not stat.S_ISDIR(st_l.st_mode):
                intento["reason"] = "el ancla no es un directorio"
                continue
            try:
                real = os.path.realpath(cand)
            except OSError as exc:
                intento["reason"] = f"realpath del ancla falló ({exc})"
                continue
            if real != cand:
                return _rechazo(
                    f"ancla candidata '{cand}' no es canónica (realpath={real!r}); "
                    "la ruta atraviesa enlaces"
                )

            fd_anchor, flags_anchor, motivo_anchor = _h3_open_component(cand, None, "ancla")
            if fd_anchor is None:
                intento["reason"] = motivo_anchor
                continue
            try:
                st_f = os.fstat(fd_anchor)
            except OSError as exc:
                _h3_close_quiet(fd_anchor)
                intento["reason"] = f"fstat del ancla falló ({exc})"
                continue
            if not stat.S_ISDIR(st_f.st_mode) or (
                int(st_l.st_dev),
                int(st_l.st_ino),
            ) != (
                int(st_f.st_dev),
                int(st_f.st_ino),
            ):
                _h3_close_quiet(fd_anchor)
                intento["reason"] = "identidad lstat/fstat discordante en el ancla"
                continue

            rep["anchor_path"] = cand
            rep["anchor_flags"] = flags_anchor
            rep["anchor_identity_confirmed"] = True
            rep["anchor_realpath_matches"] = True
            rep["anchor_opath_only"] = flags_anchor.startswith("O_PATH")
            intento["ok"] = True
            intento["flags"] = flags_anchor

            rest = [c for c in cleaned[len(cand) :].split("/") if c]
            fd_desc, motivo_desc = _h3_descender(
                fd_anchor, cand, rest, allowed_root, protected_inos, rep
            )
            if fd_desc is None:
                return _rechazo(motivo_desc)
            fd_dest = fd_desc
            break

        if fd_dest is None:
            return _rechazo(
                "ningún ancla accesible para el destino (anclas probadas: "
                + ", ".join(cands)
                + "); no se usa '/' como ancla"
            )

        # El destino debe quedar con un descriptor O_RDONLY para poder enumerarlo.
        try:
            fd_ro = os.open(".", _h3_dir_flags_readonly(), dir_fd=fd_dest)
        except OSError as exc:
            return _rechazo(
                "no se pudo reabrir el destino con O_RDONLY|O_DIRECTORY|O_NOFOLLOW "
                f"({exc}); O_PATH no basta para acreditar el contenido"
            )
        try:
            st_ro = os.fstat(fd_ro)
            st_dst = os.fstat(fd_dest)
            if (int(st_ro.st_dev), int(st_ro.st_ino)) != (
                int(st_dst.st_dev),
                int(st_dst.st_ino),
            ):
                _h3_close_quiet(fd_ro)
                return _rechazo("inconsistencia de identidad al reabrir el destino")
        except OSError as exc:
            _h3_close_quiet(fd_ro)
            return _rechazo(f"fstat falló al reabrir el destino ({exc})")
        _h3_close_quiet(fd_dest)
        fd_dest = fd_ro
        rep["destination_identity_confirmed"] = True

        try:
            with os.scandir(fd_dest) as it:
                if next(it, None) is not None:
                    return _rechazo("el directorio destino NO está vacío")
        except OSError as exc:
            return _rechazo(f"no se pudo enumerar el destino ({exc})")

        rep["empty_dir_confirmed"] = True
        rep["status"] = "PASS"
        rep["reason"] = None
        salida, fd_dest = fd_dest, None
        return True, (salida, cleaned)
    finally:
        _h3_close_quiet(fd_dest)


def _validate_isolated_target_dir(raw_path, expected_domain="termux_privado"):
    ok, res = _validate_and_open_isolated_empty_dir(raw_path, expected_domain)
    if not ok:
        return False, res
    fd_t, clean_p = res
    os.close(fd_t)
    return True, clean_p


def _mkdir_and_register_immediate(parent_fd, name, full_path, dir_flags, artifacts):
    """
    Crea un directorio con mkdir(..., dir_fd=...) y lo registra INMEDIATAMENTE en
    `artifacts`, marcando `identity_confirmed = False` sin inventar `(st_dev, st_ino)`
    si fallara su acreditación posterior.
    """
    os.mkdir(name, 0o700, dir_fd=parent_fd)
    fd_sub = None
    try:
        fd_sub = os.open(name, dir_flags, dir_fd=parent_fd)
        st_f = os.fstat(fd_sub)
    except OSError as exc_open:
        if fd_sub is not None:
            try:
                os.close(fd_sub)
            except OSError:
                pass
        try:
            st_l = os.lstat(name, dir_fd=parent_fd)
            if stat.S_ISDIR(st_l.st_mode) and not stat.S_ISLNK(st_l.st_mode):
                entry = {
                    "kind": "directory",
                    "path": full_path,
                    "identity_confirmed": True,
                    "identity_source": "lstat_fallback",
                    "st_dev": int(st_l.st_dev),
                    "st_ino": int(st_l.st_ino),
                    "limitation": f"directorio creado pero open/fstat falló ({exc_open})",
                }
            else:
                entry = {
                    "kind": "directory",
                    "path": full_path,
                    "identity_confirmed": False,
                    "st_dev": None,
                    "st_ino": None,
                    "limitation": "directorio creado pero lstat no acreditó S_ISDIR sin symlink",
                }
        except OSError as exc_l:
            entry = {
                "kind": "directory",
                "path": full_path,
                "identity_confirmed": False,
                "st_dev": None,
                "st_ino": None,
                "limitation": f"directorio creado pero fstat/lstat fallaron ({exc_open}; {exc_l})",
            }
        artifacts.append(entry)
        raise

    ident = (int(st_f.st_dev), int(st_f.st_ino))
    entry = {
        "kind": "directory",
        "path": full_path,
        "identity_confirmed": True,
        "st_dev": ident[0],
        "st_ino": ident[1],
    }
    artifacts.append(entry)
    return fd_sub, ident, entry


def _read_bytes_and_stamp_pread(fd):
    """Lee todos los bytes y calcula ObjectStamp6G1 de 7 campos bajo ventana S0 == S1."""
    st0 = os.fstat(fd)
    if not stat.S_ISREG(st0.st_mode):
        return None, None, "no_es_regular"
    h = hashlib.sha256()
    chunks = []
    offset = 0
    while True:
        chunk = os.pread(fd, 65536, offset)
        if not chunk:
            break
        h.update(chunk)
        chunks.append(chunk)
        offset += len(chunk)
    st1 = os.fstat(fd)
    meta0 = (
        int(st0.st_dev),
        int(st0.st_ino),
        int(st0.st_mode),
        int(st0.st_size),
        int(st0.st_mtime_ns),
        int(st0.st_ctime_ns),
    )
    meta1 = (
        int(st1.st_dev),
        int(st1.st_ino),
        int(st1.st_mode),
        int(st1.st_size),
        int(st1.st_mtime_ns),
        int(st1.st_ctime_ns),
    )
    if meta0 != meta1 or offset != int(st0.st_size):
        return None, None, "inestable_durante_lectura"
    stamp = {
        "st_dev": meta0[0],
        "st_ino": meta0[1],
        "st_mode": meta0[2],
        "st_size": meta0[3],
        "st_mtime_ns": meta0[4],
        "st_ctime_ns": meta0[5],
        "sha256": h.hexdigest(),
    }
    return stamp, b"".join(chunks), None


class InputAnchorProbe:
    """
    Ancla de entrada anclada a dir_fd con propietario único y 5 estados.

    AT-01-R2 / H3: el descriptor `fd` pertenece en exclusiva a esta instancia
    desde el retorno de `os.open` hasta el cierre confirmado. `close()` es total
    (no propaga excepciones), idempotente, verifica la identidad del descriptor
    antes de cerrarlo y registra el resultado en `close_errors` y, si hubiera una
    interrupción, en `close_pending_exc` para que la capa exterior la propague.
    """

    def __init__(self, dir_fd, filename):
        self.dir_fd = int(dir_fd)
        self.filename = filename
        self.fd = None
        self.state = ST_NOT_ENTERED
        self.stamp0 = None
        self.stamp_fd0 = None
        self.close_errors = []
        self.close_pending_exc = None
        self.close_attempts = 0
        self.fd_close_info = None

    def open_and_seal(self):
        flags = (
            os.O_RDONLY
            | os.O_NONBLOCK
            | os.O_NOFOLLOW
            | getattr(os, "O_CLOEXEC", 0)
        )
        fd = os.open(self.filename, flags, dir_fd=self.dir_fd)
        self.fd = fd
        self.state = ST_OPEN_OWNED
        sealed_ok = False
        try:
            st_ini = _os_fstat(fd)
            self.stamp_fd0 = {
                "st_dev": int(st_ini.st_dev),
                "st_ino": int(st_ini.st_ino),
            }
            stamp, raw_bytes, err = _read_bytes_and_stamp_pread(fd)
            if err is not None:
                raise RuntimeError(f"Sello inicial fallido ({err})")
            self.stamp0 = stamp
            sealed_ok = True
            return stamp, raw_bytes
        finally:
            if not sealed_ok:
                self.close()

    def verify_final(self):
        if self.state != ST_OPEN_OWNED or self.fd is None:
            return False, f"estado inválido en verify_final: {self.state}"
        try:
            stamp_fin, _, err = _read_bytes_and_stamp_pread(self.fd)
        except OSError as exc_r:
            return False, f"error OSError releyendo descriptor anclado ({exc_r})"
        if err is not None or stamp_fin != self.stamp0:
            return False, f"cambio en descriptor anclado ({err})"
        try:
            st_path = os.lstat(self.filename, dir_fd=self.dir_fd)
        except OSError as exc_l:
            return False, f"error lstat en entrada nominal dir_fd ({exc_l})"
        if stat.S_ISLNK(st_path.st_mode) or not stat.S_ISREG(st_path.st_mode):
            return False, "la entrada dejó de ser archivo regular sin symlinks"
        path_meta = (
            int(st_path.st_dev),
            int(st_path.st_ino),
            int(st_path.st_mode),
            int(st_path.st_size),
            int(st_path.st_mtime_ns),
            int(st_path.st_ctime_ns),
        )
        ref_meta = (
            self.stamp0["st_dev"],
            self.stamp0["st_ino"],
            self.stamp0["st_mode"],
            self.stamp0["st_size"],
            self.stamp0["st_mtime_ns"],
            self.stamp0["st_ctime_ns"],
        )
        if path_meta != ref_meta:
            return False, "la entrada nominal en dir_fd dejó de coincidir con Stamp_0"
        return True, "OK"

    def close(self):
        if self.state in (
            ST_CLOSED_CONFIRMED,
            ST_CLOSE_ATTEMPTED_UNCONFIRMED,
            ST_CLOSE_DISPATCHED,
        ):
            return self.state
        if self.state == ST_NOT_ENTERED or self.fd is None:
            return self.state
        self.state = ST_CLOSE_DISPATCHED
        fd_to_close = self.fd
        self.fd = None
        self.close_attempts += 1
        ok, err, base_exc, info = _close_owned_fd(
            fd_to_close, "anchor_fd", self.stamp_fd0
        )
        self.fd_close_info = info
        if err is not None:
            self.close_errors.append(err)
        if base_exc is not None:
            self.close_pending_exc = base_exc
        if ok and base_exc is None:
            self.state = ST_CLOSED_CONFIRMED
        else:
            self.state = ST_CLOSE_ATTEMPTED_UNCONFIRMED
        return self.state


class _PreadVirtualState:
    """
    Estado interno aislado de una vista B1 PreadVirtualIO.

    Contrato AT-01-R2 / H2 (frontera C):
    - Ningún callback deja escapar una excepción Python hacia C: captura
      `BaseException`, conserva el objeto original con su traceback y devuelve
      un centinela documentado (0 lecturas / -1 en seek, tell y filelen).
    - Al retornar la llamada C, `B1PreadVirtualReader._check_post_c_call`
      re-lanza el objeto original (misma identidad, mismo traceback) para que la
      capa Python exterior decida: `Exception` -> fallo determinista registrado
      por el evaluador; `KeyboardInterrupt` / `SystemExit` / otras `BaseException`
      -> propagación sin conversión.
    - Las violaciones de protocolo detectadas por código propio (truncamiento,
      escritura prohibida, whence u offset inválido) no son excepciones Python:
      se registran como `violation` y se convierten en `LecturaVirtualFallida6G1`
      sólo después de retornar de C.
    """

    def __init__(self, fd_anchor, locked_size, max_pread_slice=65536):
        self.fd_anchor = int(fd_anchor)
        self.locked_size = int(locked_size)
        self.max_pread_slice = max(64, int(max_pread_slice))
        self.pos = 0
        self.closed = False
        self.closing = False
        self.faulted = False
        self.violation = None
        self.pending_exc = None
        self.pending_tb = None
        self.pending_where = None
        self.callback_error_count = 0
        self.partial_loop_iterations = 0
        self.read_calls = 0
        self.seek_calls = 0

    def record_exc(self, where, exc):
        """Registra la excepción original capturada en la frontera C."""
        self.callback_error_count += 1
        self.faulted = True
        if self.pending_exc is None:
            self.pending_exc = exc
            self.pending_tb = exc.__traceback__
            self.pending_where = where

    def record_violation(self, where, code, detail):
        """Registra una violación de protocolo detectada por código propio."""
        self.faulted = True
        if self.violation is None:
            self.violation = (where, code, detail)

    def signal_pending(self):
        return self.pending_exc is not None and not isinstance(
            self.pending_exc, Exception
        )

    def callback_snapshot(self):
        exc = self.pending_exc
        return {
            "pending_exc_type": None if exc is None else type(exc).__name__,
            "pending_exc_is_signal": bool(
                exc is not None and not isinstance(exc, Exception)
            ),
            "pending_where": self.pending_where,
            "callback_error_count": self.callback_error_count,
            "violation": None if self.violation is None else list(self.violation),
            "faulted": self.faulted,
            "closing": self.closing,
            "read_calls": self.read_calls,
            "seek_calls": self.seek_calls,
            "partial_loop_iterations": self.partial_loop_iterations,
        }


class B1PreadVirtualReader:
    """
    Implementación B1 sobre SF_VIRTUAL_IO (libsndfile vía CFFI).

    AT-01-R2 / H1: la declaración de los callbacks no se escribe en línea con la
    forma prefija `const void *` (que el parser de cffi en modo API, el que
    expone `soundfile`, rechaza con `expected ')'`). Se resuelve contra la tabla
    de tipos del `ffi` de soundfile, prefiriendo el typedef `sf_vio_*` de la
    propia atadura, y se registra qué forma se aceptó en `vio_signature` y
    `vio_signature_attempts`.

    AT-01-R2 / H2: ninguna excepción Python atraviesa la frontera C; se conserva
    y se re-lanza después de retornar de la llamada C.

    AT-01-R2 / H3: esta vista NO es propietaria de ningún descriptor: usa en
    préstamo `fd_anchor` (propiedad de `InputAnchorProbe`) y jamás lo cierra.
    """

    def __init__(self, sf_mod, np_mod, fd_anchor, locked_size, max_pread_slice=65536):
        self.lifecycle_state = ST_NOT_ENTERED
        self._sndfile = None
        self._sfinfo = None
        self._vio = None
        self._callbacks = None
        self._userdata = None
        self.channels = 0
        self.samplerate = 0
        self.frames = 0
        self._sf = sf_mod
        self._np = np_mod
        self._ffi = sf_mod._ffi
        self._snd = sf_mod._snd
        self.vio_signature = None
        self.vio_signature_attempts = None
        self.close_errors = []
        self.close_pending_exc = None
        self.close_attempts = 0
        self.vstate = _PreadVirtualState(fd_anchor, locked_size, max_pread_slice)

    def _check_post_c_call(self, context_op):
        """
        Traduce el resultado de los callbacks una vez retornada la llamada C.

        1. Excepción Python capturada en la frontera C: se re-lanza el objeto
           original (identidad y traceback preservados) anotado con el callback
           y la operación C de origen.
        2. Violación de protocolo: se lanza `LecturaVirtualFallida6G1`.
        """
        vs = self.vstate
        if vs.pending_exc is not None:
            exc = vs.pending_exc
            _annotate_exception(
                exc,
                "AT01R2: excepción capturada en el callback "
                f"{vs.pending_where} y re-lanzada tras retornar de {context_op}",
            )
            if vs.pending_tb is not None:
                raise exc.with_traceback(vs.pending_tb)
            raise exc
        if vs.violation is not None:
            where, code, detail = vs.violation
            raise LecturaVirtualFallida6G1(
                f"{context_op}: {code} en callback {where}: {detail}"
            )

    def open(self):
        ffi = self._ffi
        snd = self._snd
        vs = self.vstate

        cdecls, attempts = _resolve_vio_cdecls(ffi)
        self.vio_signature_attempts = attempts
        self.vio_signature = dict(cdecls)

        @ffi.callback(cdecls["get_filelen"])
        def _cb_get_filelen(_ud):
            try:
                if vs.closed or vs.faulted or vs.locked_size < 0:
                    return -1
                return vs.locked_size
            except BaseException as exc:
                vs.record_exc("get_filelen", exc)
                return -1

        @ffi.callback(cdecls["seek"])
        def _cb_seek(offset, whence, _ud):
            try:
                if vs.closed or vs.faulted:
                    return -1
                vs.seek_calls += 1
                off = int(offset)
                w = int(whence)
                if w == os.SEEK_SET:
                    target = off
                elif w == os.SEEK_CUR:
                    target = vs.pos + off
                elif w == os.SEEK_END:
                    target = vs.locked_size + off
                else:
                    vs.record_violation("seek", "EINVAL", f"whence inválido: {w}")
                    return -1
                if target < 0 or target > vs.locked_size:
                    vs.record_violation(
                        "seek",
                        "EINVAL",
                        f"target={target} fuera de [0, {vs.locked_size}]",
                    )
                    return -1
                vs.pos = target
                return vs.pos
            except BaseException as exc:
                vs.record_exc("seek", exc)
                return -1

        @ffi.callback(cdecls["read"])
        def _cb_read(ptr, count, _ud):
            try:
                if vs.closed or vs.faulted:
                    return 0
                vs.read_calls += 1
                req = int(count)
                if req <= 0 or vs.pos >= vs.locked_size:
                    return 0
                want = min(req, vs.locked_size - vs.pos)
                out_buf = ffi.buffer(ptr, want)
                done = 0
                while done < want:
                    step = min(vs.max_pread_slice, want - done)
                    try:
                        chunk = os.pread(vs.fd_anchor, step, vs.pos + done)
                    except InterruptedError:
                        continue
                    if not chunk:
                        vs.record_violation(
                            "read",
                            "TRUNCATED_BEFORE_LOCKED_SIZE",
                            f"EOF prematuro en offset={vs.pos + done} < "
                            f"locked_size={vs.locked_size}",
                        )
                        break
                    n_got = len(chunk)
                    out_buf[done : done + n_got] = chunk
                    done += n_got
                    vs.partial_loop_iterations += 1
                vs.pos += done
                return done
            except BaseException as exc:
                vs.record_exc("read", exc)
                return 0

        # Contrato C (sndfile.h): `sf_count_t (*write)(const void *, sf_count_t, void *)`.
        # cffi en modo API (el que expone soundfile) rechaza la forma prefija
        # `const void *` en `ffi.callback` y su modelo de tipos descarta el
        # `const` sobre `void` (`ffi.typeof("sf_vio_write")` ==
        # `int64_t(*)(void *, int64_t, void *)`). Por eso se prefiere el typedef
        # de la atadura y, como respaldo portable, la forma postfija
        # `void const *`. La const-correctness se conserva en el contrato
        # documentado y, sobre todo, en que este callback NUNCA desreferencia ni
        # escribe el puntero: registra la violación y devuelve 0.
        @ffi.callback(cdecls["write"])
        def _cb_write(_ptr, _count, _ud):
            try:
                vs.record_violation("write", "EPERM", "escritura prohibida en vista B1")
                return 0
            except BaseException as exc:
                vs.record_exc("write", exc)
                return 0

        @ffi.callback(cdecls["tell"])
        def _cb_tell(_ud):
            try:
                if vs.closed or vs.faulted:
                    return -1
                return vs.pos
            except BaseException as exc:
                vs.record_exc("tell", exc)
                return -1

        self._callbacks = (_cb_get_filelen, _cb_seek, _cb_read, _cb_write, _cb_tell)
        self._userdata = ffi.new_handle(vs)
        try:
            self._vio = ffi.new(
                "SF_VIRTUAL_IO *",
                {
                    "get_filelen": _cb_get_filelen,
                    "seek": _cb_seek,
                    "read": _cb_read,
                    "write": _cb_write,
                    "tell": _cb_tell,
                },
            )
        except Exception as exc_build:
            raise DeclaracionCFFIVirtualIOFallida6G1(
                "no se pudo construir SF_VIRTUAL_IO con las firmas resueltas "
                f"({type(exc_build).__name__}: {exc_build}); intentos={attempts}"
            ) from exc_build
        self._sfinfo = ffi.new("SF_INFO *")
        snd_ptr = snd.sf_open_virtual(
            self._vio, snd.SFM_READ, self._sfinfo, self._userdata
        )
        if snd_ptr == ffi.NULL:
            self._check_post_c_call("sf_open_virtual")
            err_str = ffi.string(snd.sf_strerror(ffi.NULL)).decode("utf-8", "replace")
            raise RuntimeError(f"sf_open_virtual devolvió NULL: {err_str}")
        self._sndfile = snd_ptr
        self.lifecycle_state = ST_OPEN_OWNED
        self._check_post_c_call("sf_open_virtual")
        self.frames = int(self._sfinfo.frames)
        self.samplerate = int(self._sfinfo.samplerate)
        self.channels = int(self._sfinfo.channels)
        return self

    def seek_frame(self, frame_index):
        if self.lifecycle_state != ST_OPEN_OWNED or self._sndfile is None:
            raise RuntimeError(f"Lector B1 no abierto ({self.lifecycle_state})")
        rc_seek = int(self._snd.sf_seek(self._sndfile, int(frame_index), os.SEEK_SET))
        self._check_post_c_call("sf_seek")
        if rc_seek < 0:
            err_s = self._ffi.string(self._snd.sf_strerror(self._sndfile)).decode(
                "utf-8", "replace"
            )
            raise RuntimeError(f"sf_seek falló ({rc_seek}): {err_s}")
        return rc_seek

    def read_frames(self, num_frames):
        if self.lifecycle_state != ST_OPEN_OWNED or self._sndfile is None:
            raise RuntimeError(f"Lector B1 no abierto ({self.lifecycle_state})")
        req_f = int(num_frames)
        if req_f <= 0:
            return self._np.empty((0, self.channels), dtype=self._np.float64)
        arr = self._np.empty((req_f, self.channels), dtype=self._np.float64)
        ptr = self._ffi.cast("double *", arr.ctypes.data)
        got = int(self._snd.sf_readf_double(self._sndfile, ptr, req_f))
        self._check_post_c_call("sf_readf_double")
        return arr[:got]

    def read_span(self, start_frame, num_frames):
        self.seek_frame(start_frame)
        return self.read_frames(num_frames)

    def _detach(self):
        self.vstate.closed = True
        self.vstate.closing = True
        self.vstate.fd_anchor = -1
        self._vio = None
        self._callbacks = None
        self._userdata = None
        self._sfinfo = None

    def close(self):
        """
        Cierre total e idempotente del handle `SNDFILE` de B1.

        AT-01-R2: B1 no posee descriptores propios; el ancla se cierra aparte.
        Una interrupción durante `sf_close` se registra en `close_pending_exc`
        y se re-lanza fuera de este método, nunca se absorbe aquí.
        """
        if self.lifecycle_state in (
            ST_CLOSED_CONFIRMED,
            ST_CLOSE_ATTEMPTED_UNCONFIRMED,
            ST_CLOSE_DISPATCHED,
        ):
            return self.lifecycle_state
        if self.lifecycle_state == ST_NOT_ENTERED or self._sndfile is None:
            self._detach()
            return self.lifecycle_state

        self.lifecycle_state = ST_CLOSE_DISPATCHED
        self.close_attempts += 1
        self.vstate.closing = True
        snd_ptr = self._sndfile
        self._sndfile = None
        rc = None
        err = None
        base_exc = None
        try:
            rc = int(self._snd.sf_close(snd_ptr))
        except Exception as exc_c:
            err = f"sf_close falló ({type(exc_c).__name__}: {exc_c})"
        except BaseException as exc_b:
            base_exc = exc_b
            err = f"sf_close interrumpido por {type(exc_b).__name__}"
        self._detach()
        if err is None and rc != 0:
            err = f"sf_close devolvió {rc}"
        if err is not None:
            self.close_errors.append(err)
        if base_exc is not None:
            self.close_pending_exc = base_exc
        if err is None and base_exc is None:
            self.lifecycle_state = ST_CLOSED_CONFIRMED
        else:
            self.lifecycle_state = ST_CLOSE_ATTEMPTED_UNCONFIRMED
        return self.lifecycle_state


class B2ReopenVerifiedReader:
    """
    Implementación B2: nueva descripción del kernel os.open(..., dir_fd=...)
    verificada contra InputAnchor vivo + sf.SoundFile(fd_r, closefd=False).

    AT-01-R2 / H3 - política de propiedad (explícita y verificable):
    - `fd_r` lo adquiere y lo posee ESTA clase en el instante en que retorna
      `os.open`. La construcción de `SoundFile(fd_r, closefd=False)` NO
      transfiere la propiedad: libsndfile recibe `close_desc = 0`, por lo que
      debe leer pero no cerrar el descriptor.
    - Por eso `close()` despacha `sf_obj.close()` y, a continuación, cierra
      `fd_r` por su cuenta SIEMPRE, incluso si `sf_obj.close()` falló. Un fallo
      de libsndfile no libera al propietario Python de su obligación.
    - El cierre del descriptor exige confirmar antes la identidad
      `(st_dev, st_ino)` capturada al abrirlo: si el número de descriptor
      hubiera sido reciclado o ya cerrado por un tercero, NO se cierra y se
      registra el hecho (evita cerrar un descriptor ajeno o reutilizado).
    - `CLOSED_CONFIRMED` sólo se declara si se confirmaron el cierre de
      SoundFile y el del descriptor; cualquier otra combinación queda en
      `CLOSE_ATTEMPTED_UNCONFIRMED` con el motivo en `close_errors`.
    - Neutralización del handle: si `sf_obj.close()` deja `_file` vinculado
      (p. ej. porque `flush()` levantó antes de `sf_close`), el objeto se marca
      como cerrado antes de liberar `fd_r`. Así `SoundFile.__del__` no puede
      volver a llamar a libsndfile sobre un descriptor ya cerrado y quizá
      reciclado.

    AT-01-R3 / H3-A: neutralizar `_file` NO libera el `SNDFILE*`; sólo suelta la
    referencia Python. `close()` delega en `_release_native_sndfile()`, que
    ejecuta `sf_close` EXACTAMENTE UNA VEZ (la de soundfile o, si soundfile
    falló antes de despacharla, la de esta clase) y deja constancia en
    `native_release`.

    AT-01-R4 / H3-A: no hay flush preventivo ni doble flush. Se instrumenta el
    `flush()` que `SoundFile.close()` ejecuta (envoltura de instancia que delega
    en el método real y se retira en `finally`) para saber si el flush terminó;
    así un fallo del flush se atribuye a la etapa ANTERIOR a `sf_close` y sólo
    un fallo con el flush verificado correcto queda como no atribuible.

    AT-01-R3 / H3-B: `(st_dev, st_ino)` identifica el INODO, no la descripción
    de archivo abierta. La verificación previa protege frente a reciclaje del
    número con OTRO inodo; NO demuestra propiedad frente a un reciclaje con el
    mismo inodo ni elimina la carrera entre `fstat` y `close`. Garantía
    declarada: `ownership_discipline = "EXCLUSIVA_EN_PROCESO_MONOHILO"`.
    """

    def __init__(self, sf_mod, anchor):
        self._sf = sf_mod
        self._anchor = anchor
        self.fd_r = None
        self.sf_obj = None
        self.stamp_r = None
        self.lifecycle_state = ST_NOT_ENTERED
        self.close_errors = []
        self.close_pending_exc = None
        self.close_attempts = 0
        self.fd_policy = "SIN_ADQUIRIR"
        self.fd_close_info = None
        self._retired_sf_obj = None
        self.retired_handle_neutralized = False
        self.native_release = None
        self.native_close_calls = 0
        self.identity_strength = "st_dev_st_ino"
        self.ownership_discipline = "EXCLUSIVA_EN_PROCESO_MONOHILO"

    def open(self):
        if self._anchor.state != ST_OPEN_OWNED or self._anchor.fd is None:
            raise RuntimeError("InputAnchor debe estar vivo antes de abrir B2")
        flags = (
            os.O_RDONLY
            | os.O_NONBLOCK
            | os.O_NOFOLLOW
            | getattr(os, "O_CLOEXEC", 0)
        )
        fd_r = os.open(self._anchor.filename, flags, dir_fd=self._anchor.dir_fd)
        self.fd_policy = "ADQUIRIDO_NO_TRANSFERIDO"
        try:
            st_r = _os_fstat(fd_r)
            if not stat.S_ISREG(st_r.st_mode):
                raise RuntimeError("fd_r no es archivo regular")
            if (int(st_r.st_dev), int(st_r.st_ino)) != (
                self._anchor.stamp0["st_dev"],
                self._anchor.stamp0["st_ino"],
            ):
                raise RuntimeError(
                    "identidad (st_dev, st_ino) de fd_r no coincide con InputAnchor"
                )
            self.stamp_r = {
                "st_dev": int(st_r.st_dev),
                "st_ino": int(st_r.st_ino),
                "st_mode": int(st_r.st_mode),
            }
            sf_obj = self._sf.SoundFile(fd_r, mode="r", closefd=False)
        except BaseException as exc_open:
            if self.stamp_r is None:
                # No se pudo sellar la identidad: el descriptor es recién abierto
                # y no publicado, así que se cierra con la ruta acotada.
                ok_rb, err_rb, base_rb, info_rb = _close_freshly_opened_fd(
                    fd_r, "b2_fd_r_rollback_open"
                )
            else:
                ok_rb, err_rb, base_rb, info_rb = _close_owned_fd(
                    fd_r, "b2_fd_r_rollback_open", self.stamp_r
                )
            self.fd_close_info = info_rb
            if err_rb is not None:
                self.close_errors.append(err_rb)
            if base_rb is not None:
                # La interrupción durante la limpieza tiene prioridad: no se absorbe.
                _annotate_exception(
                    base_rb,
                    "AT01R2: interrupción al liberar fd_r tras fallo de apertura "
                    f"({type(exc_open).__name__})",
                )
                raise base_rb from exc_open
            if not ok_rb:
                self.fd_policy = "ROLLBACK_NO_CONFIRMADO"
            raise
        self.fd_r = fd_r
        self.sf_obj = sf_obj
        self.lifecycle_state = ST_OPEN_OWNED
        self.fd_policy = "POSEIDO_POR_PYTHON_NO_TRANSFERIDO"
        return self

    def seek_frame(self, frame_index):
        if self.lifecycle_state != ST_OPEN_OWNED or self.sf_obj is None:
            raise RuntimeError(f"Lector B2 no abierto ({self.lifecycle_state})")
        return int(self.sf_obj.seek(int(frame_index)))

    def read_frames(self, num_frames):
        if self.lifecycle_state != ST_OPEN_OWNED or self.sf_obj is None:
            raise RuntimeError(f"Lector B2 no abierto ({self.lifecycle_state})")
        return self.sf_obj.read(int(num_frames), dtype="float64", always_2d=True)

    def read_span(self, start_frame, num_frames):
        self.seek_frame(start_frame)
        return self.read_frames(num_frames)

    def close(self):
        """
        Cierre total e idempotente de B2: handle nativo `SNDFILE*` + descriptor.

        Orden y garantías (AT-01-R3, H3-A/H3-B):
        1. Los atributos se desvinculan ANTES de tocar el kernel: un segundo
           `close()` (o una reentrada) no puede volver a cerrar ni el handle ni
           el descriptor.
        2. `sf_obj.close()` se despacha protegido a través de
           `_release_native_sndfile()`, que garantiza que `sf_close` se ejecuta
           EXACTAMENTE UNA VEZ: o la ejecuta soundfile, o la ejecuta esta clase
           cuando soundfile falló antes de despacharla. Neutralizar `_file` por
           sí solo NO libera el `SNDFILE*`.
           AT-01-R4: no se ejecuta un flush preventivo; el único `flush()` es el
           interno de `SoundFile.close()`, observado para atribuir el fallo.
        3. El descriptor `fd_r` se cierra DESPUÉS de liberar el handle nativo,
           con verificación de identidad previa, de modo que libsndfile ya no
           puede volver a usar ese número.
        4. `CLOSED_CONFIRMED` exige liberación nativa demostrada (`native_release`)
           Y cierre de descriptor confirmado. Una `BaseException` se conserva en
           `close_pending_exc` para que la capa exterior la propague.
        """
        if self.lifecycle_state in (
            ST_CLOSED_CONFIRMED,
            ST_CLOSE_ATTEMPTED_UNCONFIRMED,
            ST_CLOSE_DISPATCHED,
        ):
            return self.lifecycle_state
        if self.lifecycle_state == ST_NOT_ENTERED:
            return self.lifecycle_state

        self.lifecycle_state = ST_CLOSE_DISPATCHED
        self.close_attempts += 1
        sf_obj = self.sf_obj
        fd_r = self.fd_r
        self.sf_obj = None
        self.fd_r = None
        base_exc = None
        if sf_obj is not None:
            self._retired_sf_obj = sf_obj
            try:
                native, base_exc = _release_native_sndfile(
                    sf_obj, getattr(self._sf, "_snd", None)
                )
            except BaseException as exc_release:
                # Blindaje: la liberación nativa nunca debe impedir el cierre del
                # descriptor (no cambiar una fuga de fd por una fuga de handle).
                native = None
                message = (
                    "liberación nativa interrumpida por "
                    f"{type(exc_release).__name__}"
                )
                if isinstance(exc_release, Exception):
                    message = (
                        "liberación nativa falló "
                        f"({type(exc_release).__name__}: {exc_release})"
                    )
                else:
                    if base_exc is None:
                        base_exc = exc_release
                self.close_errors.append(message)
                try:
                    _neutralize_sf_object(sf_obj)
                except Exception as exc_neutralize:
                    self.close_errors.append(
                        "neutralización del handle falló "
                        f"({type(exc_neutralize).__name__}: {exc_neutralize})"
                    )
            if native is not None:
                if native["by_us"]:
                    self.native_close_calls += 1
                if native["error"]:
                    self.close_errors.append(native["error"])
                self.native_release = native
                self.retired_handle_neutralized = native["neutralized"]
        native_confirmed = _native_release_confirmed(self.native_release)
        fd_ok, fd_err, fd_base, fd_info = _close_owned_fd(fd_r, "b2_fd_r", self.stamp_r)
        self.fd_close_info = fd_info
        if fd_err is not None:
            self.close_errors.append(fd_err)
        if fd_base is not None and base_exc is None:
            base_exc = fd_base
        self.close_pending_exc = base_exc
        if base_exc is None and fd_ok and native_confirmed:
            self.lifecycle_state = ST_CLOSED_CONFIRMED
            self.fd_policy = "CIERRE_CONFIRMADO"
        else:
            self.lifecycle_state = ST_CLOSE_ATTEMPTED_UNCONFIRMED
            self.fd_policy = "CIERRE_NO_CONFIRMADO"
        return self.lifecycle_state


def _build_analytic_base_signal(np_mod):
    t = np_mod.arange(SYNTH_FRAMES, dtype=np_mod.float64) / float(SYNTH_SR)
    ch0 = 0.25 * np_mod.sin(2.0 * math.pi * 220.0 * t) + 0.10 * np_mod.cos(
        2.0 * math.pi * 660.0 * t
    )
    ch1 = 0.20 * np_mod.sin(2.0 * math.pi * 330.0 * t) - 0.08 * np_mod.sin(
        2.0 * math.pi * 880.0 * t
    )
    return np_mod.stack([ch0, ch1], axis=1)


def _write_single_synthetic_container_and_register(
    sf_mod,
    dir_fd,
    run_full_path,
    filename,
    fmt,
    subtype,
    pcm_data,
    expected_math_f64,
    artifacts,
):
    """
    Crea un archivo de audio sintético exclusivo registrándolo INMEDIATAMENTE en
    `artifacts` nada más crear el inodo con `os.open(O_CREAT|O_EXCL)` y acreditar
    `fstat`/`lstat` (H1), antes de escribir muestras o pasar al siguiente archivo.
    """
    full_path = f"{run_full_path}/{filename}"
    flags = os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW | getattr(os, "O_CLOEXEC", 0)
    fd_w = os.open(filename, flags, 0o600, dir_fd=dir_fd)
    writer = None
    writer_close_unconfirmed = False
    entry = None
    try:
        try:
            st0 = os.fstat(fd_w)
            entry = {
                "kind": "file",
                "format": fmt,
                "path": full_path,
                "identity_confirmed": True,
                "st_dev": int(st0.st_dev),
                "st_ino": int(st0.st_ino),
                "size_bytes": 0,
                "write_complete": False,
            }
        except OSError as exc_st:
            try:
                st_l = os.lstat(filename, dir_fd=dir_fd)
                if stat.S_ISREG(st_l.st_mode) and not stat.S_ISLNK(st_l.st_mode):
                    entry = {
                        "kind": "file",
                        "format": fmt,
                        "path": full_path,
                        "identity_confirmed": True,
                        "identity_source": "lstat_fallback",
                        "st_dev": int(st_l.st_dev),
                        "st_ino": int(st_l.st_ino),
                        "size_bytes": int(st_l.st_size),
                        "write_complete": False,
                        "limitation": f"fstat inicial falló ({exc_st})",
                    }
                else:
                    entry = {
                        "kind": "file",
                        "format": fmt,
                        "path": full_path,
                        "identity_confirmed": False,
                        "st_dev": None,
                        "st_ino": None,
                        "size_bytes": None,
                        "write_complete": False,
                        "limitation": f"fstat inicial falló ({exc_st}) y lstat no acreditó regular",
                    }
            except OSError as exc_l:
                entry = {
                    "kind": "file",
                    "format": fmt,
                    "path": full_path,
                    "identity_confirmed": False,
                    "st_dev": None,
                    "st_ino": None,
                    "size_bytes": None,
                    "write_complete": False,
                    "limitation": f"archivo creado pero fstat/lstat fallaron ({exc_st}; {exc_l})",
                }
            artifacts.append(entry)
            raise

        # Registro inmediato en generated_artifacts antes de codificar audio (H1)
        artifacts.append(entry)

        try:
            writer = sf_mod.SoundFile(
                fd_w,
                mode="w",
                samplerate=SYNTH_SR,
                channels=SYNTH_CHANNELS,
                format=fmt,
                subtype=subtype,
                closefd=False,
            )
            writer.write(pcm_data)
            writer.flush()
            try:
                writer.close()
            except Exception as exc_wc:
                writer_close_unconfirmed = True
                raise RuntimeError(
                    f"SoundFile.close() de escritura falló ({type(exc_wc).__name__}: {exc_wc})"
                )
            writer = None
            os.fsync(fd_w)
        except Exception as exc_w:
            try:
                st_p = os.fstat(fd_w)
                entry["size_bytes"] = int(st_p.st_size)
            except OSError:
                pass
            entry["limitation"] = f"creado pero escritura de {fmt} incompleta ({type(exc_w).__name__}: {exc_w})"
            raise

        try:
            st_end = os.fstat(fd_w)
            entry["size_bytes"] = int(st_end.st_size)
            if (int(st_end.st_dev), int(st_end.st_ino)) != (entry["st_dev"], entry["st_ino"]):
                entry["identity_confirmed"] = False
                entry["st_dev"] = None
                entry["st_ino"] = None
                entry["limitation"] = "discrepancia de (st_dev, st_ino) tras escritura"
        except OSError as exc_end:
            entry["limitation"] = f"escritura completada pero fstat final falló ({exc_end})"

        entry["write_complete"] = True
        return {
            "filename": filename,
            "st_dev": entry["st_dev"],
            "st_ino": entry["st_ino"],
            "size_bytes": entry["size_bytes"],
            "expected_math_f64": expected_math_f64,
        }
    finally:
        if writer is not None and not writer_close_unconfirmed:
            try:
                writer.close()
            except Exception:
                writer_close_unconfirmed = True
        if not writer_close_unconfirmed:
            try:
                os.close(fd_w)
            except OSError:
                pass


def _write_synthetic_containers(sf_mod, np_mod, dir_fd, run_full_path, artifacts):
    """Genera WAV y FLAC registrando cada archivo inmediatamente al crearlo (H1)."""
    sig_base = _build_analytic_base_signal(np_mod)

    sig_wav_f32 = sig_base.astype(np_mod.float32)
    expected_wav_f64 = sig_wav_f32.astype(np_mod.float64)
    wav_meta = _write_single_synthetic_container_and_register(
        sf_mod,
        dir_fd,
        run_full_path,
        "sintetico_pc02.wav",
        "WAV",
        "FLOAT",
        sig_wav_f32,
        expected_wav_f64,
        artifacts,
    )

    sig_flac_i16 = np_mod.round(sig_base * 16384.0).astype(np_mod.int16)
    expected_flac_f64 = sig_flac_i16.astype(np_mod.float64) / 32768.0
    flac_meta = _write_single_synthetic_container_and_register(
        sf_mod,
        dir_fd,
        run_full_path,
        "sintetico_pc02.flac",
        "FLAC",
        "PCM_16",
        sig_flac_i16,
        expected_flac_f64,
        artifacts,
    )

    return {"WAV": wav_meta, "FLAC": flac_meta}


def _parse_wav_float32_pure_python(raw_bytes, np_mod):
    """Decodifica RIFF/WAVE IEEE-754 float32 en Python puro sin libsndfile, B1 ni B2."""
    if len(raw_bytes) < 44 or raw_bytes[0:4] != b"RIFF" or raw_bytes[8:12] != b"WAVE":
        raise ValueError("cabecera RIFF/WAVE inválida")
    offset = 12
    fmt_found = False
    data_payload = None
    channels = 0
    samplerate = 0
    bits_per_sample = 0
    is_ieee_float = False

    while offset + 8 <= len(raw_bytes):
        cid = raw_bytes[offset : offset + 4]
        csz = struct.unpack_from("<I", raw_bytes, offset + 4)[0]
        body_start = offset + 8
        body_end = body_start + csz
        if body_end > len(raw_bytes):
            raise ValueError(f"chunk WAV {cid!r} truncado")
        if cid == b"fmt ":
            if csz < 16:
                raise ValueError("chunk fmt demasiado corto")
            fmt_tag, channels, samplerate, _br, _ba, bits_per_sample = struct.unpack_from(
                "<HHIIHH", raw_bytes, body_start
            )
            if fmt_tag == 3:
                is_ieee_float = True
            elif fmt_tag == 0xFFFE and csz >= 40:
                subfmt_tag = struct.unpack_from("<H", raw_bytes, body_start + 24)[0]
                is_ieee_float = subfmt_tag == 3
            fmt_found = True
        elif cid == b"data":
            data_payload = raw_bytes[body_start:body_end]
            break
        offset = body_end + (csz & 1)

    if not fmt_found or data_payload is None:
        raise ValueError("chunks fmt/data no hallados en WAV")
    if not is_ieee_float or bits_per_sample != 32 or channels != SYNTH_CHANNELS or samplerate != SYNTH_SR:
        raise ValueError(
            f"formato WAV inesperado: float={is_ieee_float}, bps={bits_per_sample}, ch={channels}, sr={samplerate}"
        )
    expected_bytes = SYNTH_FRAMES * SYNTH_CHANNELS * 4
    if len(data_payload) != expected_bytes:
        raise ValueError(f"longitud PCM WAV inesperada: {len(data_payload)} != {expected_bytes}")

    arr_f32 = np_mod.frombuffer(data_payload, dtype="<f4").reshape(
        (SYNTH_FRAMES, SYNTH_CHANNELS)
    )
    return arr_f32.astype(np_mod.float64).copy()


def _verify_flac_streaminfo_pure_python(raw_bytes):
    """Verifica cabecera RFC 9639 fLaC + bloque STREAMINFO en Python puro."""
    if len(raw_bytes) < 42 or raw_bytes[0:4] != b"fLaC":
        raise ValueError("cabecera fLaC ausente o truncada")
    block_type = raw_bytes[4] & 0x7F
    block_len = int.from_bytes(raw_bytes[5:8], "big")
    if block_type != 0 or block_len != 34:
        raise ValueError(f"primer bloque FLAC inválido: type={block_type}, len={block_len}")
    packed64 = int.from_bytes(raw_bytes[18:26], "big")
    sr = (packed64 >> 44) & 0xFFFFF
    ch = ((packed64 >> 41) & 0x7) + 1
    bps = ((packed64 >> 36) & 0x1F) + 1
    total_samples = packed64 & 0xFFFFFFFFF
    if (sr, ch, bps, total_samples) != (SYNTH_SR, SYNTH_CHANNELS, 16, SYNTH_FRAMES):
        raise ValueError(
            f"STREAMINFO inesperado: sr={sr}, ch={ch}, bps={bps}, samples={total_samples}"
        )


def _prepare_independent_pcm_reference(
    sf_mod, np_mod, dir_fd, container_label, meta_entry
):
    """
    Prepara la referencia PCM sin utilizar B1 ni B2 (H2).
    Si falla cualquier verificación, devuelve status='ERROR' para que las
    comparaciones dependientes se marquen como UNKNOWN sin favorecer a nadie.
    """
    anchor_ref = InputAnchorProbe(dir_fd, meta_entry["filename"])
    try:
        stamp, raw_bytes = anchor_ref.open_and_seal()
    except Exception as exc:
        try:
            anchor_ref.close()
        except Exception:
            pass
        return None, {
            "status": "ERROR",
            "phase": "reference_preparation",
            "method": "independent_pread_and_math_cross_check",
            "error": f"fallo al leer bytes sellados para referencia ({type(exc).__name__}: {exc})",
        }

    try:
        close_st = anchor_ref.close()
    except Exception as exc_c:
        return None, {
            "status": "ERROR",
            "phase": "reference_preparation",
            "error": f"excepción cerrando ancla de referencia ({type(exc_c).__name__}: {exc_c})",
        }
    if close_st != ST_CLOSED_CONFIRMED:
        return None, {
            "status": "ERROR",
            "phase": "reference_preparation",
            "error": f"cierre de ancla de referencia no confirmado: {close_st}",
        }

    expected_math = meta_entry["expected_math_f64"]
    try:
        if container_label == "WAV":
            decoded_indep = _parse_wav_float32_pure_python(raw_bytes, np_mod)
            method_desc = "pure_python_riff_ieee754_parser_plus_analytic_f32_ground_truth"
        elif container_label == "FLAC":
            _verify_flac_streaminfo_pure_python(raw_bytes)
            with sf_mod.SoundFile(io.BytesIO(raw_bytes), mode="r") as bio_sf:
                decoded_indep = bio_sf.read(dtype="float64", always_2d=True)
            method_desc = "rfc9639_streaminfo_plus_inmemory_bytesio_verified_against_exact_int16"
        else:
            raise ValueError(f"contenedor no soportado: {container_label}")

        if decoded_indep.shape != (SYNTH_FRAMES, SYNTH_CHANNELS):
            raise ValueError(f"forma inesperada en referencia: {decoded_indep.shape}")
        cross_diff = float(np_mod.max(np_mod.abs(decoded_indep - expected_math)))
        if cross_diff != 0.0:
            raise ValueError(
                f"discrepancia entre decodificación independiente y señal matemática exacta: {cross_diff}"
            )
        return decoded_indep, {
            "status": "OK",
            "phase": "reference_preparation",
            "method": method_desc,
            "sealed_sha256": stamp["sha256"],
            "cross_check_max_abs_diff": cross_diff,
        }
    except Exception as exc:
        return None, {
            "status": "ERROR",
            "phase": "reference_preparation",
            "error": f"{type(exc).__name__}: {exc}",
        }


def _release_native_sndfile(sf_obj, snd):
    """
    Libera el handle nativo `SNDFILE*` de un `SoundFile` EXACTAMENTE UNA VEZ.

    AT-01-R3 / AT-01-R4. Hechos en los que se apoya la política (ver
    `ANALISIS_DOUBLE_FLUSH.md` y `ANALISIS_CIERRE_NATIVO.md`):

    - `soundfile.SoundFile.close()` (0.12.1 y 0.14.0, cuerpo idéntico) ejecuta,
      en este orden: `flush()` -> `sf_close(self._file)` -> `self._file = None`
      -> `_error_check(err)`.
    - `sf_close()` de libsndfile libera la estructura `SF_PRIVATE`/`SNDFILE`
      siempre, incluso cuando devuelve un código distinto de 0 (upstream 1.2.0 y
      1.2.2: `psf_close` termina en `free (psf)`).
    - Por tanto: (a) `_file = None` por sí solo NO libera nada; (b) repetir
      `sf_close` sobre un handle ya liberado es un uso después de liberación;
      (c) `_file` vinculado NO demuestra que `sf_close` no se haya despachado.

    Atribución (AT-01-R4). En R3 se ejecutaba un flush preventivo y se asumía que
    un `close()` posterior fallido con `_file` vinculado era ambiguo. Ese
    preventivo además duplicaba el flush (uno propio y otro interno). Ahora:

    1. NO hay flush preventivo: el único flush es el interno de `close()`.
    2. Se envuelve `flush` en la INSTANCIA para observar si llegó a ejecutarse y
       si terminó o lanzó (la envoltura delega en el método real de la clase y se
       retira en `finally`; no se modifica soundfile).
    3. Clasificación del resultado de `close()`:
       - retorna                     -> soundfile despachó `sf_close` con rc 0;
       - lanza y el flush observado lanzó -> el fallo es de una etapa ANTERIOR a
         `sf_close`; el handle sigue siendo del propietario y se libera una vez;
       - lanza, flush correcto y `_file is None` -> `sf_close` se despachó y
         devolvió error: no se repite;
       - lanza, flush correcto y `_file` vinculado -> el fallo ocurrió dentro del
         paso `sf_close` y no es atribuible: no se repite (riesgo de doble
         liberación) y el cierre queda sin confirmar;
       - sin instrumentación disponible -> no se atribuye: mismo criterio
         conservador.

    Devuelve `(native_release, base_exc)`; `base_exc` conserva la interrupción
    original para que la capa exterior la propague sin sustituirla.
    """
    native = {
        "policy": None,
        "attribute_available": hasattr(sf_obj, "_file"),
        "handle_present_before": False,
        "instrumentation": None,
        "instrumentation_restored": None,
        "flush_called": False,
        "flush_outcome": None,
        "close_returned": None,
        "handle_after": None,
        "dispatched_by_soundfile": False,
        "by_us": False,
        "rc": None,
        "neutralized": False,
        "error": None,
        "inference": None,
    }
    base_exc = None

    def _record(exc, stage):
        nonlocal base_exc
        if isinstance(exc, Exception):
            native["error"] = _append_error(
                native["error"],
                f"{stage} falló ({type(exc).__name__}: {exc})",
            )
        else:
            if base_exc is None:
                base_exc = exc
            native["error"] = _append_error(
                native["error"], f"{stage} interrumpido por {type(exc).__name__}"
            )

    def _release_own(handle, reason):
        if snd is None:
            native["policy"] = "handle_nativo_no_demostrable"
            native["error"] = _append_error(
                native["error"], f"{reason}; sin acceso a soundfile._snd"
            )
            return
        native["by_us"] = True
        try:
            native["rc"] = int(snd.sf_close(handle))
            native["policy"] = "sf_close_por_propietario_python"
        except Exception as exc_release:
            native["policy"] = "sf_close_por_propietario_fallido"
            native["error"] = _append_error(
                native["error"],
                "liberación propia de sf_close falló "
                f"({type(exc_release).__name__}: {exc_release})",
            )
        except BaseException as exc_b:
            native["policy"] = "sf_close_por_propietario_interrumpido"
            if base_exc is None:
                base_exc = exc_b
            native["error"] = _append_error(
                native["error"],
                f"liberación propia de sf_close interrumpida por {type(exc_b).__name__}",
            )

    if not native["attribute_available"]:
        native["policy"] = "handle_nativo_no_demostrable"
        native["error"] = _append_error(
            native["error"], "el objeto no expone `_file`: no se libera nada"
        )
        return native, base_exc

    handle_before = getattr(sf_obj, "_file", None)
    native["handle_present_before"] = handle_before is not None
    if handle_before is None:
        native["policy"] = "handle_ausente_antes_del_cierre"
        native["inference"] = (
            "`closed` era True antes de intervenir: no hay handle nativo que "
            "liberar ni que despachar. No se llama a close() ni a sf_close."
        )
        native["neutralized"] = _neutralize_sf_object(sf_obj)
        return native, base_exc

    # --- instrumentación del ÚNICO flush (el interno de SoundFile.close()) ----
    installed = False
    flush_target = getattr(type(sf_obj), "flush", None)
    instance_dict = getattr(sf_obj, "__dict__", None)
    if callable(flush_target) and isinstance(instance_dict, dict) and (
        "flush" not in instance_dict
    ):
        def _flush_recorder():
            native["flush_called"] = True
            try:
                result = flush_target(sf_obj)
            except BaseException as exc_flush:
                native["flush_outcome"] = (
                    "exception" if isinstance(exc_flush, Exception) else "base_exception"
                )
                native["flush_exception_type"] = type(exc_flush).__name__
                raise
            native["flush_outcome"] = "ok"
            return result

        try:
            setattr(sf_obj, "flush", _flush_recorder)
            installed = True
            native["instrumentation"] = "instancia_flush"
        except Exception as exc_install:
            native["instrumentation"] = "no_disponible"
            native["error"] = _append_error(
                native["error"],
                "no se pudo instrumentar flush() "
                f"({type(exc_install).__name__}: {exc_install})",
            )
    else:
        native["instrumentation"] = "no_disponible"

    try:
        try:
            sf_obj.close()
            native["close_returned"] = True
            native["dispatched_by_soundfile"] = True
            if native["flush_called"]:
                native["policy"] = "sf_close_por_soundfile"
            else:
                native["policy"] = "sf_close_por_soundfile_sin_flush_observado"
                native["inference"] = (
                    "close() retornó sin excepción y no se observó el flush: "
                    "soundfile ejecutó sf_close y éste devolvió 0; la liberación "
                    "queda confirmada por el retorno."
                )
        except BaseException as exc_close:
            native["close_returned"] = False
            _record(exc_close, "sf_obj.close()")
            left = getattr(sf_obj, "_file", None)
            native["handle_after"] = (
                "none" if left is None else ("same" if left is handle_before else "changed")
            )
            if native["flush_outcome"] in ("exception", "base_exception"):
                _release_own(handle_before, "el flush previo a sf_close falló")
                if native["flush_outcome"] == "base_exception":
                    native["inference"] = (
                        "el flush() interno lanzó una BaseException antes de que "
                        "soundfile pudiera despachar sf_close: el handle seguía "
                        "siendo del propietario y se libera una sola vez."
                    )
                else:
                    native["inference"] = (
                        "el flush() interno falló antes de sf_close (orden "
                        "documentado): sf_close no se había despachado y la "
                        "liberación propia es la única."
                    )
            elif left is None:
                native["dispatched_by_soundfile"] = True
                native["policy"] = "sf_close_despachado_por_soundfile_sin_confirmar"
                native["inference"] = (
                    "soundfile desvinculó `_file` antes de propagar: sf_close se "
                    "ejecutó y devolvió un código distinto de 0. No se repite."
                )
            elif left is handle_before:
                native["policy"] = "sf_close_no_atribuible_sin_reintento"
                native["inference"] = (
                    "el flush observado terminó correctamente y `_file` sigue "
                    "vinculado: el fallo ocurrió dentro del paso sf_close y no es "
                    "atribuible con certeza. No se repite sf_close (riesgo de "
                    "doble liberación) y el cierre queda sin confirmar."
                )
            else:
                native["policy"] = "handle_nativo_no_demostrable"
                native["inference"] = (
                    "el handle cambió respecto del observado: no se llama a sf_close."
                )
    finally:
        if installed:
            try:
                sf_obj.__dict__.pop("flush", None)
                native["instrumentation_restored"] = "flush" not in sf_obj.__dict__
            except Exception as exc_restore:
                native["instrumentation_restored"] = False
                native["error"] = _append_error(
                    native["error"],
                    "no se pudo retirar la instrumentación de flush() "
                    f"({type(exc_restore).__name__}: {exc_restore})",
                )

    native["neutralized"] = _neutralize_sf_object(sf_obj)
    return native, base_exc


def _append_error(previous, message):
    return message if not previous else f"{previous} | {message}"


def _native_release_confirmed(native):
    """True sólo si la liberación del handle nativo está demostrada (H3-A)."""
    if not native:
        return False
    policy = native.get("policy")
    if policy == "sf_close_por_soundfile":
        return True
    if policy == "sf_close_por_soundfile_sin_flush_observado":
        return True
    if policy == "sf_close_por_propietario_python":
        return native.get("rc") == 0
    if policy == "handle_ausente_antes_del_cierre":
        return True
    return False


def _neutralize_sf_object(sf_obj):
    """
    Neutraliza un `SoundFile` cuyo descriptor estamos a punto de cerrar (H3).

    `soundfile.SoundFile.close()` desvincula `_file` y después valida el código de
    retorno; si el fallo ocurre ANTES de desvincularlo (`flush()` o una excepción
    dentro de `sf_close`), el objeto queda con `_file` apuntando a un handle de
    libsndfile cuyo descriptor vamos a cerrar nosotros. `SoundFile.__del__` llama a
    `close()` de nuevo, y eso podría hacer que libsndfile operase sobre un
    descriptor ya cerrado y eventualmente reciclado por otro componente.

    La atadura no ofrece API pública para desvincular el handle, por lo que se
    fija `_file = None` (equivalente al estado "cerrado" que usa la propia
    biblioteca) para que ninguna ruta posterior de libsndfile use ese descriptor.

    AT-01-R3: esta función NO libera el handle nativo. Sólo impide que
    `SoundFile.__del__` vuelva a entrar en libsndfile. La liberación corresponde
    a `_release_native_sndfile()`, que ejecuta `sf_close` exactamente una vez.
    """
    if sf_obj is None:
        return False
    try:
        if getattr(sf_obj, "_file", None) is not None:
            sf_obj._file = None
            return True
    except Exception:
        return False
    return False


def _close_freshly_opened_fd(fd, label):
    """
    Cierra un descriptor recién adquirido cuyo sello de identidad no pudo tomarse.

    Se usa EXCLUSIVAMENTE en el rollback de `B2ReopenVerifiedReader.open()` cuando
    `fstat` falla inmediatamente después de `os.open`: el descriptor nunca llegó a
    publicarse ni a compartirse, de modo que cerrarlo no puede afectar a terceros.
    Se documenta como excepción acotada a la regla general de verificar identidad.
    """
    info = {
        "label": label,
        "fd": fd,
        "policy": "cierre_de_descriptor_recien_abierto",
        "closed_confirmed": False,
    }
    try:
        _os_close(fd)
    except Exception as exc_c:
        return (
            False,
            f"{label}: close({fd}) falló ({type(exc_c).__name__}: {exc_c})",
            None,
            info,
        )
    except BaseException as exc_b:
        return (
            False,
            f"{label}: close({fd}) interrumpido por {type(exc_b).__name__}",
            exc_b,
            info,
        )
    info["closed_confirmed"] = True
    return True, None, None, info


def _close_owned_fd(fd, label, expected_identity):
    """
    Cierra un descriptor de propiedad propia con verificación de identidad.

    AT-01-R2 / H3. Devuelve `(confirmado, error, base_exc, info)`:
    - `confirmado` sólo es True si se verificó la identidad del descriptor y el
      `close()` del kernel retornó sin error.
    - Si el descriptor ya no existe (`EBADF` en el `fstat` previo) o su
      identidad `(st_dev, st_ino)` no coincide con la capturada al adquirirlo,
      NO se cierra: se registra el motivo y se declara no confirmado. Esto evita
      cerrar un descriptor ajeno o reciclado.
    - `base_exc` conserva una `BaseException` ocurrida durante el cierre para que
      la capa exterior la propague; nunca se absorbe aquí.
    """
    info = {"label": label, "fd": fd, "policy": None, "closed_confirmed": False}
    if fd is None:
        info["policy"] = "sin_descriptor_que_cerrar"
        return True, None, None, info
    if expected_identity is None:
        info["policy"] = "sin_sello_de_identidad"
        return (
            False,
            f"{label}: sin sello de identidad previo; no se cierra fd={fd}",
            None,
            info,
        )
    try:
        st_now = _os_fstat(fd)
    except OSError as exc_st:
        info["policy"] = "fstat_previo_fallido"
        return (
            False,
            f"{label}: fstat previo al cierre falló ({type(exc_st).__name__}: "
            f"{exc_st}); no se intenta close (fd={fd})",
            None,
            info,
        )
    if (int(st_now.st_dev), int(st_now.st_ino)) != (
        int(expected_identity["st_dev"]),
        int(expected_identity["st_ino"]),
    ):
        info["policy"] = "identidad_divergente"
        return (
            False,
            f"{label}: identidad (st_dev, st_ino) divergente antes del close; "
            f"no se cierra fd={fd}",
            None,
            info,
        )
    try:
        _os_close(fd)
    except Exception as exc_c:
        info["policy"] = "close_fallido"
        return (
            False,
            f"{label}: close({fd}) falló ({type(exc_c).__name__}: {exc_c})",
            None,
            info,
        )
    except BaseException as exc_b:
        info["policy"] = "close_interrumpido"
        return (
            False,
            f"{label}: close({fd}) interrumpido por {type(exc_b).__name__}",
            exc_b,
            info,
        )
    info["policy"] = "close_confirmado"
    info["closed_confirmed"] = True
    return True, None, None, info


def _safe_close_handle(handle, label, sink, base_errors=None):
    """
    Cierra un recurso registrando estado y errores; nunca absorbe señales.

    AT-01-R2 / H2: las `BaseException` producidas durante el cierre se acumulan
    en `base_errors` para que el evaluador las re-lance al terminar todos los
    cierres; aquí sólo se registra la traza textual.
    """
    if handle is None:
        return ST_NOT_ENTERED
    try:
        st = handle.close()
    except Exception as exc:
        sink.append(f"close({label}): {type(exc).__name__}: {exc}")
        return getattr(handle, "lifecycle_state", ST_CLOSE_ATTEMPTED_UNCONFIRMED)
    except BaseException as exc:
        sink.append(f"close({label}): interrumpido por {type(exc).__name__}")
        if base_errors is not None:
            base_errors.append((label, exc))
        return getattr(handle, "lifecycle_state", ST_CLOSE_ATTEMPTED_UNCONFIRMED)
    inner = getattr(handle, "close_errors", None)
    if isinstance(inner, list):
        for item in inner:
            sink.append(f"close({label}): {item}")
    pending = getattr(handle, "close_pending_exc", None)
    if pending is not None:
        _annotate_exception(
            pending, f"AT01R2: interrupción registrada durante el cierre de {label}"
        )
        if base_errors is not None:
            base_errors.append((label, pending))
    if st not in (ST_CLOSED_CONFIRMED, ST_NOT_ENTERED):
        sink.append(f"close({label}): estado={st}")
    return st


def _safe_verify_final_anchor(anchor, verify_errors, base_errors=None):
    if anchor is None:
        return False, "anchor_not_initialized"
    try:
        ok, msg = anchor.verify_final()
    except Exception as exc:
        msg = f"verify_final: {type(exc).__name__}: {exc}"
        verify_errors.append(msg)
        return False, msg
    except BaseException as exc:
        msg = f"verify_final: interrumpido por {type(exc).__name__}"
        verify_errors.append(msg)
        if base_errors is not None:
            base_errors.append(("verify_final", exc))
        return False, msg
    if not ok:
        verify_errors.append(f"verify_final: {msg}")
    return ok, msg


def _propagate_teardown_base_errors(teardown_base_errors, inflight, sink):
    """
    Re-lanza las interrupciones ocurridas durante el teardown (AT-01-R2 / H2).

    Reglas:
    - Sin interrupciones de teardown: no hace nada (la excepción en vuelo, si la
      hay, sigue su curso natural: `Exception` se confina en el evaluador y
      `BaseException` se propaga).
    - Con interrupción de teardown y una `BaseException` ya en vuelo: se
      conserva la interrupción original como primaria y la de teardown como
      causa, sin sustituirla ni absorberla.
    - Con interrupción de teardown y un fallo ordinario en vuelo: la
      interrupción prevalece (se lanza como primaria) y el fallo ordinario queda
      como causa; jamás se convierte en resultado ordinario.
    """
    if not teardown_base_errors:
        return
    labels = ", ".join(label for label, _ in teardown_base_errors)
    first = teardown_base_errors[0][1]
    sink.append(f"teardown: interrupción no absorbida en {labels}")
    if isinstance(inflight, BaseException) and not isinstance(inflight, Exception):
        _annotate_exception(
            inflight,
            f"AT01R2: se conserva la interrupción original; durante el teardown "
            f"se produjo además {type(first).__name__} en {labels}",
        )
        raise inflight from first
    if isinstance(inflight, Exception):
        _annotate_exception(
            first,
            f"AT01R2: el cuerpo ya había fallado con {type(inflight).__name__}: "
            f"{inflight}",
        )
        raise first from inflight
    raise first


def _evaluate_b1_independent(sf_mod, np_mod, dir_fd, filename, ref_pcm, ref_diag):
    """
    Evalúa B1 de forma completamente aislada de B2, protegiendo bajo una única
    región `try ... finally` la adquisición del ancla propia, la construcción y
    apertura de los lectores (`r1`, `r2`, `rt`), la verificación final y los cierres (H2).
    """
    phases = {
        "reference_preparation": ref_diag["status"],
        "open": "NOT_RUN",
        "seek": "NOT_RUN",
        "read": "NOT_RUN",
        "eof_handling": "NOT_RUN",
        "truncation_detection": "NOT_RUN",
        "integrity": "NOT_RUN",
        "final_verification": "NOT_RUN",
        "close": "NOT_RUN",
    }

    if not (hasattr(sf_mod, "_ffi") and hasattr(sf_mod, "_snd")):
        return {
            "alternative": "B1_PreadVirtualIO",
            "status": "UNKNOWN",
            "failure_category": "open",
            "phase": "open",
            "detail": "soundfile no expone _ffi/_snd para SF_VIRTUAL_IO directo",
            "phases": phases,
        }

    close_errors = []
    verify_errors = []
    anchor = None
    anchor_sealed = False
    anchor_init_failed = False
    r1 = None
    r2 = None
    rt = None
    failure_cat = None
    failure_detail = None
    diff_r1 = None
    diff_r2 = None
    partial_reassembly_ok = False
    c1 = ST_NOT_ENTERED
    c2 = ST_NOT_ENTERED
    ct = ST_NOT_ENTERED
    ca = ST_NOT_ENTERED
    fin_ok = False
    fin_msg = "NOT_RUN"
    t0 = time.monotonic()

    try:
        try:
            anchor = InputAnchorProbe(dir_fd, filename)
            anchor.open_and_seal()
            anchor_sealed = True
        except Exception as exc:
            anchor_init_failed = True
            phases["open"] = "ERROR"
            failure_cat = "open"
            failure_detail = (
                f"no se pudo abrir InputAnchor propio de B1 ({type(exc).__name__}: {exc})"
            )
            raise

        try:
            r1 = B1PreadVirtualReader(
                sf_mod, np_mod, anchor.fd, anchor.stamp0["st_size"], max_pread_slice=512
            )
            r2 = B1PreadVirtualReader(
                sf_mod, np_mod, anchor.fd, anchor.stamp0["st_size"], max_pread_slice=1024
            )
            r1.open()
            r2.open()
            phases["open"] = "OK"
        except Exception as exc:
            phases["open"] = "ERROR"
            failure_cat = "open"
            failure_detail = f"{type(exc).__name__}: {exc}"
            raise

        try:
            pos_a = r1.seek_frame(2048)
            pos_b = r1.seek_frame(0)
            pos_c = r2.seek_frame(1024)
            if (pos_a, pos_b, pos_c) != (2048, 0, 1024):
                raise RuntimeError(f"posiciones de seek inesperadas: {(pos_a, pos_b, pos_c)}")
            phases["seek"] = "OK"
        except Exception as exc:
            phases["seek"] = "ERROR"
            failure_cat = "seek"
            failure_detail = f"{type(exc).__name__}: {exc}"
            raise

        try:
            a1 = r1.read_span(0, 1024)
            b1 = r2.read_span(2048, 1024)
            a2 = r1.read_span(1024, 1024)
            b2 = r2.read_span(0, 2048)
            a3 = r1.read_span(2048, 2048)
            b3 = r2.read_span(3072, 1024)
            cat_r1 = np_mod.concatenate([a1, a2, a3], axis=0)
            cat_r2 = np_mod.concatenate([b2, b1, b3], axis=0)
            if cat_r1.shape != (SYNTH_FRAMES, SYNTH_CHANNELS) or cat_r2.shape != (
                SYNTH_FRAMES,
                SYNTH_CHANNELS,
            ):
                raise RuntimeError("longitud de lectura concurrente incompleta")
            partial_reassembly_ok = r1.vstate.partial_loop_iterations > r1.vstate.read_calls
            phases["read"] = "OK" if partial_reassembly_ok else "ERROR"
            if not partial_reassembly_ok:
                failure_cat = "read"
                failure_detail = "no se ejercitó el reensamblado de lecturas parciales"
                raise RuntimeError(failure_detail)
        except Exception as exc:
            if failure_cat is None:
                phases["read"] = "ERROR"
                failure_cat = "read"
                failure_detail = f"{type(exc).__name__}: {exc}"
            raise

        try:
            tail = r1.read_span(SYNTH_FRAMES - 196, 300)
            at_eof = r1.read_frames(64)
            if tail.shape != (196, SYNTH_CHANNELS) or at_eof.shape != (0, SYNTH_CHANNELS):
                raise RuntimeError(
                    f"comportamiento de EOF legítimo inesperado: tail={tail.shape}, eof={at_eof.shape}"
                )
            phases["eof_handling"] = "OK"
        except Exception as exc:
            phases["eof_handling"] = "ERROR"
            failure_cat = "eof_handling"
            failure_detail = f"{type(exc).__name__}: {exc}"
            raise

        trunc_ok = False
        try:
            rt = B1PreadVirtualReader(
                sf_mod,
                np_mod,
                anchor.fd,
                anchor.stamp0["st_size"] + 64,
                max_pread_slice=2048,
            )
            rt.open()
            _ = rt.read_span(0, SYNTH_FRAMES)
        except LecturaVirtualFallida6G1 as exc_v:
            trunc_ok = "TRUNCATED_BEFORE_LOCKED_SIZE" in str(exc_v)
        except Exception as exc_other:
            phases["truncation_detection"] = "ERROR"
            failure_cat = "truncation_detection"
            failure_detail = (
                f"excepción inesperada en prueba de truncamiento ({type(exc_other).__name__}: {exc_other})"
            )
            raise
        if not trunc_ok:
            phases["truncation_detection"] = "ERROR"
            failure_cat = "truncation_detection"
            failure_detail = "no se detectó TRUNCATED_BEFORE_LOCKED_SIZE antes de locked_size"
            raise RuntimeError(failure_detail)
        phases["truncation_detection"] = "OK"

        internal_consistency_diff = float(np_mod.max(np_mod.abs(cat_r1 - cat_r2)))
        if internal_consistency_diff != 0.0:
            phases["integrity"] = "ERROR"
            failure_cat = "integrity"
            failure_detail = f"divergencia interna entre cursores B1: {internal_consistency_diff}"
            raise RuntimeError(failure_detail)

        if ref_pcm is None:
            phases["integrity"] = "UNKNOWN"
        else:
            diff_r1 = float(np_mod.max(np_mod.abs(cat_r1 - ref_pcm)))
            diff_r2 = float(np_mod.max(np_mod.abs(cat_r2 - ref_pcm)))
            if diff_r1 == 0.0 and diff_r2 == 0.0:
                phases["integrity"] = "OK"
            else:
                phases["integrity"] = "ERROR"
                failure_cat = "integrity"
                failure_detail = f"diferencia frente a referencia independiente: r1={diff_r1}, r2={diff_r2}"
    except Exception as exc_unexp:
        if failure_cat is None:
            failure_cat = "unexpected_body_exception"
            failure_detail = f"{type(exc_unexp).__name__}: {exc_unexp}"
    finally:
        # Cierre protegido de todos los recursos adquiridos (AT-01-R2 H2/H3).
        # Se registran los errores y, sólo después de cerrar TODO, se re-lanza
        # cualquier BaseException ocurrida en el teardown: nada se absorbe.
        inflight_exc = sys.exc_info()[1]
        teardown_base_errors = []
        c1 = _safe_close_handle(r1, "b1_r1", close_errors, teardown_base_errors)
        c2 = _safe_close_handle(r2, "b1_r2", close_errors, teardown_base_errors)
        ct = _safe_close_handle(rt, "b1_rt_trunc", close_errors, teardown_base_errors)
        if anchor_sealed and not (
            isinstance(inflight_exc, BaseException)
            and not isinstance(inflight_exc, Exception)
        ):
            fin_ok, fin_msg = _safe_verify_final_anchor(
                anchor, verify_errors, teardown_base_errors
            )
        ca = _safe_close_handle(anchor, "b1_anchor", close_errors, teardown_base_errors)
        if anchor_sealed and ca != ST_CLOSED_CONFIRMED and not any(
            "close(b1_anchor)" in err_item for err_item in close_errors
        ):
            close_errors.append(
                f"close(b1_anchor): se esperaba CLOSED_CONFIRMED, obtenido {ca}"
            )
        _propagate_teardown_base_errors(teardown_base_errors, inflight_exc, close_errors)

    elapsed_ms = round((time.monotonic() - t0) * 1000.0, 3)
    teardown_errors = verify_errors + close_errors

    if anchor_init_failed:
        if close_errors or (c1, c2, ct) != (
            ST_NOT_ENTERED,
            ST_NOT_ENTERED,
            ST_NOT_ENTERED,
        ) or ca not in (ST_CLOSED_CONFIRMED, ST_NOT_ENTERED):
            phases["close"] = "ERROR"
            detail_msg = (
                f"{failure_detail} | teardown: {'; '.join(teardown_errors)}"
                if teardown_errors
                else failure_detail
            )
            return {
                "alternative": "B1_PreadVirtualIO",
                "status": "FAIL",
                "error_state": "ERROR",
                "failure_category": "close",
                "phase": "close",
                "detail": detail_msg,
                "phases": phases,
                "teardown_errors": teardown_errors,
                "close_states": {"r1": c1, "r2": c2, "rt_trunc": ct, "anchor": ca},
                "elapsed_ms": elapsed_ms,
            }
        phases["close"] = "OK" if ca == ST_CLOSED_CONFIRMED else "NOT_RUN"
        return {
            "alternative": "B1_PreadVirtualIO",
            "status": "UNKNOWN",
            "error_state": "ERROR",
            "failure_category": "open",
            "phase": "open",
            "detail": failure_detail,
            "phases": phases,
            "teardown_errors": teardown_errors,
            "close_states": {"r1": c1, "r2": c2, "rt_trunc": ct, "anchor": ca},
            "elapsed_ms": elapsed_ms,
        }

    phases["final_verification"] = "OK" if fin_ok else "ERROR"
    expected_closes_ok = (
        c1 in (ST_CLOSED_CONFIRMED, ST_NOT_ENTERED)
        and c2 in (ST_CLOSED_CONFIRMED, ST_NOT_ENTERED)
        and ct in (ST_CLOSED_CONFIRMED, ST_NOT_ENTERED)
        and ca == ST_CLOSED_CONFIRMED
        and not close_errors
    )
    phases["close"] = "OK" if expected_closes_ok else "ERROR"

    if not fin_ok and failure_cat is None:
        failure_cat = "final_verification"
        failure_detail = fin_msg
    if phases["close"] == "ERROR" and failure_cat is None:
        failure_cat = "close"
        failure_detail = (
            "; ".join(close_errors)
            if close_errors
            else f"estados de cierre: {[c1, c2, ct, ca]}"
        )
    elif failure_cat not in (None, "final_verification", "close") and teardown_errors:
        failure_detail = f"{failure_detail} | teardown: {'; '.join(teardown_errors)}"

    if failure_cat is not None:
        status = "FAIL"
    elif phases["integrity"] == "UNKNOWN":
        status = "UNKNOWN"
        failure_cat = "reference_preparation"
        failure_detail = "comparación contra referencia declarada UNKNOWN por fallo en referencia independiente"
    else:
        status = "PASS"

    return {
        "alternative": "B1_PreadVirtualIO",
        "status": status,
        "failure_category": failure_cat,
        "phase": failure_cat,
        "detail": failure_detail,
        "phases": phases,
        "teardown_errors": teardown_errors,
        "max_abs_diff_reader1": diff_r1,
        "max_abs_diff_reader2": diff_r2,
        "partial_read_reassembly_exercised": partial_reassembly_ok,
        "close_states": {"r1": c1, "r2": c2, "rt_trunc": ct, "anchor": ca},
        "elapsed_ms": elapsed_ms,
    }


def _evaluate_b2_independent(sf_mod, np_mod, dir_fd, filename, ref_pcm, ref_diag):
    """
    Evalúa B2 de forma completamente aislada de B1, protegiendo bajo una única
    región `try ... finally` la adquisición del ancla propia, la construcción y
    apertura de los lectores (`q1`, `q2`), la verificación final y los cierres (H2).
    """
    phases = {
        "reference_preparation": ref_diag["status"],
        "open": "NOT_RUN",
        "seek": "NOT_RUN",
        "read": "NOT_RUN",
        "eof_handling": "NOT_RUN",
        "truncation_detection": "VALIDATED_BY_ANCHOR_STAMP_WINDOW",
        "integrity": "NOT_RUN",
        "final_verification": "NOT_RUN",
        "close": "NOT_RUN",
    }

    close_errors = []
    verify_errors = []
    anchor = None
    anchor_sealed = False
    anchor_init_failed = False
    q1 = None
    q2 = None
    failure_cat = None
    failure_detail = None
    diff_q1 = None
    diff_q2 = None
    cq1 = ST_NOT_ENTERED
    cq2 = ST_NOT_ENTERED
    ca = ST_NOT_ENTERED
    fin_ok = False
    fin_msg = "NOT_RUN"
    t0 = time.monotonic()

    try:
        try:
            anchor = InputAnchorProbe(dir_fd, filename)
            anchor.open_and_seal()
            anchor_sealed = True
        except Exception as exc:
            anchor_init_failed = True
            phases["open"] = "ERROR"
            failure_cat = "open"
            failure_detail = (
                f"no se pudo abrir InputAnchor propio de B2 ({type(exc).__name__}: {exc})"
            )
            raise

        try:
            q1 = B2ReopenVerifiedReader(sf_mod, anchor)
            q2 = B2ReopenVerifiedReader(sf_mod, anchor)
            q1.open()
            q2.open()
            phases["open"] = "OK"
        except Exception as exc:
            phases["open"] = "ERROR"
            failure_cat = "open"
            failure_detail = f"{type(exc).__name__}: {exc}"
            raise

        try:
            p1 = q1.seek_frame(1500)
            p2 = q1.seek_frame(0)
            p3 = q2.seek_frame(2500)
            if (p1, p2, p3) != (1500, 0, 2500):
                raise RuntimeError(f"posiciones de seek inesperadas en B2: {(p1, p2, p3)}")
            phases["seek"] = "OK"
        except Exception as exc:
            phases["seek"] = "ERROR"
            failure_cat = "seek"
            failure_detail = f"{type(exc).__name__}: {exc}"
            raise

        try:
            x1 = q1.read_span(0, 1500)
            y1 = q2.read_span(2500, 1596)
            x2 = q1.read_span(1500, 2596)
            y2 = q2.read_span(0, 2500)
            cat_q1 = np_mod.concatenate([x1, x2], axis=0)
            cat_q2 = np_mod.concatenate([y2, y1], axis=0)
            if cat_q1.shape != (SYNTH_FRAMES, SYNTH_CHANNELS) or cat_q2.shape != (
                SYNTH_FRAMES,
                SYNTH_CHANNELS,
            ):
                raise RuntimeError("longitud de lectura concurrente incompleta en B2")
            phases["read"] = "OK"
        except Exception as exc:
            phases["read"] = "ERROR"
            failure_cat = "read"
            failure_detail = f"{type(exc).__name__}: {exc}"
            raise

        try:
            tail = q1.read_span(SYNTH_FRAMES - 196, 300)
            at_eof = q1.read_frames(64)
            if tail.shape != (196, SYNTH_CHANNELS) or at_eof.shape != (0, SYNTH_CHANNELS):
                raise RuntimeError(
                    f"comportamiento de EOF legítimo inesperado en B2: tail={tail.shape}, eof={at_eof.shape}"
                )
            phases["eof_handling"] = "OK"
        except Exception as exc:
            phases["eof_handling"] = "ERROR"
            failure_cat = "eof_handling"
            failure_detail = f"{type(exc).__name__}: {exc}"
            raise

        internal_diff = float(np_mod.max(np_mod.abs(cat_q1 - cat_q2)))
        if internal_diff != 0.0:
            phases["integrity"] = "ERROR"
            failure_cat = "integrity"
            failure_detail = f"divergencia interna entre cursores B2: {internal_diff}"
            raise RuntimeError(failure_detail)

        if ref_pcm is None:
            phases["integrity"] = "UNKNOWN"
        else:
            diff_q1 = float(np_mod.max(np_mod.abs(cat_q1 - ref_pcm)))
            diff_q2 = float(np_mod.max(np_mod.abs(cat_q2 - ref_pcm)))
            if diff_q1 == 0.0 and diff_q2 == 0.0:
                phases["integrity"] = "OK"
            else:
                phases["integrity"] = "ERROR"
                failure_cat = "integrity"
                failure_detail = f"diferencia frente a referencia independiente: q1={diff_q1}, q2={diff_q2}"
    except Exception as exc_unexp:
        if failure_cat is None:
            failure_cat = "unexpected_body_exception"
            failure_detail = f"{type(exc_unexp).__name__}: {exc_unexp}"
    finally:
        # Cierre protegido de todos los recursos adquiridos (AT-01-R2 H2/H3).
        # Se registran los errores y, sólo después de cerrar TODO, se re-lanza
        # cualquier BaseException ocurrida en el teardown: nada se absorbe.
        inflight_exc = sys.exc_info()[1]
        teardown_base_errors = []
        cq1 = _safe_close_handle(q1, "b2_q1", close_errors, teardown_base_errors)
        cq2 = _safe_close_handle(q2, "b2_q2", close_errors, teardown_base_errors)
        if anchor_sealed and not (
            isinstance(inflight_exc, BaseException)
            and not isinstance(inflight_exc, Exception)
        ):
            fin_ok, fin_msg = _safe_verify_final_anchor(
                anchor, verify_errors, teardown_base_errors
            )
        ca = _safe_close_handle(anchor, "b2_anchor", close_errors, teardown_base_errors)
        if anchor_sealed and ca != ST_CLOSED_CONFIRMED and not any(
            "close(b2_anchor)" in err_item for err_item in close_errors
        ):
            close_errors.append(
                f"close(b2_anchor): se esperaba CLOSED_CONFIRMED, obtenido {ca}"
            )
        _propagate_teardown_base_errors(teardown_base_errors, inflight_exc, close_errors)

    elapsed_ms = round((time.monotonic() - t0) * 1000.0, 3)
    teardown_errors = verify_errors + close_errors

    if anchor_init_failed:
        if close_errors or (cq1, cq2) != (
            ST_NOT_ENTERED,
            ST_NOT_ENTERED,
        ) or ca not in (ST_CLOSED_CONFIRMED, ST_NOT_ENTERED):
            phases["close"] = "ERROR"
            detail_msg = (
                f"{failure_detail} | teardown: {'; '.join(teardown_errors)}"
                if teardown_errors
                else failure_detail
            )
            return {
                "alternative": "B2_ReopenVerifiedFD",
                "status": "FAIL",
                "error_state": "ERROR",
                "failure_category": "close",
                "phase": "close",
                "detail": detail_msg,
                "phases": phases,
                "teardown_errors": teardown_errors,
                "close_states": {"q1": cq1, "q2": cq2, "anchor": ca},
                "elapsed_ms": elapsed_ms,
            }
        phases["close"] = "OK" if ca == ST_CLOSED_CONFIRMED else "NOT_RUN"
        return {
            "alternative": "B2_ReopenVerifiedFD",
            "status": "UNKNOWN",
            "error_state": "ERROR",
            "failure_category": "open",
            "phase": "open",
            "detail": failure_detail,
            "phases": phases,
            "teardown_errors": teardown_errors,
            "close_states": {"q1": cq1, "q2": cq2, "anchor": ca},
            "elapsed_ms": elapsed_ms,
        }

    phases["final_verification"] = "OK" if fin_ok else "ERROR"
    closes_ok = (
        cq1 in (ST_CLOSED_CONFIRMED, ST_NOT_ENTERED)
        and cq2 in (ST_CLOSED_CONFIRMED, ST_NOT_ENTERED)
        and ca == ST_CLOSED_CONFIRMED
        and not close_errors
    )
    phases["close"] = "OK" if closes_ok else "ERROR"

    if not fin_ok and failure_cat is None:
        failure_cat = "final_verification"
        failure_detail = fin_msg
    if phases["close"] == "ERROR" and failure_cat is None:
        failure_cat = "close"
        failure_detail = (
            "; ".join(close_errors)
            if close_errors
            else f"estados de cierre: {[cq1, cq2, ca]}"
        )
    elif failure_cat not in (None, "final_verification", "close") and teardown_errors:
        failure_detail = f"{failure_detail} | teardown: {'; '.join(teardown_errors)}"

    if failure_cat is not None:
        status = "FAIL"
    elif phases["integrity"] == "UNKNOWN":
        status = "UNKNOWN"
        failure_cat = "reference_preparation"
        failure_detail = "comparación contra referencia declarada UNKNOWN por fallo en referencia independiente"
    else:
        status = "PASS"

    return {
        "alternative": "B2_ReopenVerifiedFD",
        "status": status,
        "failure_category": failure_cat,
        "phase": failure_cat,
        "detail": failure_detail,
        "phases": phases,
        "teardown_errors": teardown_errors,
        "max_abs_diff_reader1": diff_q1,
        "max_abs_diff_reader2": diff_q2,
        "close_states": {"q1": cq1, "q2": cq2, "anchor": ca},
        "elapsed_ms": elapsed_ms,
    }


def _run_isolated_alternative_boundary(alt_label, evaluator_fn, *args):
    """
    Límite de excepción independiente en el coordinador (H2):
    - Captura exclusivamente `Exception` (preservando `KeyboardInterrupt`,
      `SystemExit` y demás señales de interrupción del proceso).
    - Cualquier excepción ordinaria escapada produce resultado explícito
      `UNKNOWN` / `error_state = 'ERROR'` con fase y detalle identificables;
      jamás produce `PASS` ni impide ejecutar la otra alternativa.
    """
    try:
        res = evaluator_fn(*args)
    except Exception as exc:
        return {
            "alternative": alt_label,
            "status": "UNKNOWN",
            "error_state": "ERROR",
            "escaped_exception": True,
            "failure_category": "escaped_unexpected_exception",
            "phase": "coordinator_exception_boundary",
            "detail": f"{type(exc).__name__}: {exc}",
        }

    if not isinstance(res, dict) or res.get("status") not in ("PASS", "FAIL", "UNKNOWN"):
        return {
            "alternative": alt_label,
            "status": "UNKNOWN",
            "error_state": "ERROR",
            "escaped_exception": False,
            "failure_category": "invalid_evaluator_return",
            "phase": "coordinator_exception_boundary",
            "detail": f"retorno inválido del evaluador: {res!r}",
        }
    return res


def _aggregate_statuses(statuses):
    if "ERROR" in statuses or "FAIL" in statuses:
        return "FAIL"
    if "UNKNOWN" in statuses:
        return "UNKNOWN"
    return "PASS"


def _evaluate_container_independently(sf_mod, np_mod, fd_run, container_label, meta_entry):
    ref_pcm, ref_diag = _prepare_independent_pcm_reference(
        sf_mod, np_mod, fd_run, container_label, meta_entry
    )
    # Copias desacopladas + límites de excepción independientes (H2)
    ref_for_b1 = ref_pcm.copy() if ref_pcm is not None else None
    ref_for_b2 = ref_pcm.copy() if ref_pcm is not None else None

    b1_res = _run_isolated_alternative_boundary(
        "B1_PreadVirtualIO",
        _evaluate_b1_independent,
        sf_mod,
        np_mod,
        fd_run,
        meta_entry["filename"],
        ref_for_b1,
        dict(ref_diag),
    )
    b2_res = _run_isolated_alternative_boundary(
        "B2_ReopenVerifiedFD",
        _evaluate_b2_independent,
        sf_mod,
        np_mod,
        fd_run,
        meta_entry["filename"],
        ref_for_b2,
        dict(ref_diag),
    )
    return {
        "container": container_label,
        "independent_reference": ref_diag,
        "B1": b1_res,
        "B2": b2_res,
        "container_status": _aggregate_statuses([b1_res["status"], b2_res["status"]]),
    }


def _run_pc02_on_location(label, raw_dir, sf_mod, np_mod):
    h3_report = {}
    ok_path, open_res = _validate_and_open_isolated_empty_dir(raw_dir, label, h3_report)
    if not ok_path:
        return {
            "location_label": label,
            "status": "FAIL",
            "reason": f"Ruta rechazada por validación de directorio aislado (H3): {open_res}",
            "h3_destination_validation": h3_report,
            "generated_artifacts": [],
            "cleanup_policy": "MANUAL_ONLY_CONSERVED_FOR_INSPECTION",
        }

    fd_base, base_clean = open_res
    dir_flags = os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW | getattr(os, "O_CLOEXEC", 0)
    run_name = f"pc02_run_{time.strftime('%Y%m%dT%H%M%SZ', time.gmtime())}_{os.getpid()}"
    run_full_path = f"{base_clean}/{run_name}"
    artifacts = []
    fd_run = None

    try:
        fd_run, _run_ident, _run_art = _mkdir_and_register_immediate(
            fd_base, run_name, run_full_path, dir_flags, artifacts
        )

        synth_meta = _write_synthetic_containers(
            sf_mod, np_mod, fd_run, run_full_path, artifacts
        )

        wav_res = _evaluate_container_independently(
            sf_mod, np_mod, fd_run, "WAV", synth_meta["WAV"]
        )
        flac_res = _evaluate_container_independently(
            sf_mod, np_mod, fd_run, "FLAC", synth_meta["FLAC"]
        )

        b1_summary = {
            "WAV": wav_res["B1"]["status"],
            "FLAC": flac_res["B1"]["status"],
            "overall_status": _aggregate_statuses(
                [wav_res["B1"]["status"], flac_res["B1"]["status"]]
            ),
        }
        b2_summary = {
            "WAV": wav_res["B2"]["status"],
            "FLAC": flac_res["B2"]["status"],
            "overall_status": _aggregate_statuses(
                [wav_res["B2"]["status"], flac_res["B2"]["status"]]
            ),
        }
        overall = _aggregate_statuses(
            [b1_summary["overall_status"], b2_summary["overall_status"]]
        )
        if overall == "PASS" and not all(
            a.get("identity_confirmed") is True for a in artifacts
        ):
            overall = "UNKNOWN"

        return {
            "location_label": label,
            "run_dir_path": run_full_path,
            "status": overall,
            "by_format": {"WAV": wav_res, "FLAC": flac_res},
            "by_alternative": {"B1": b1_summary, "B2": b2_summary},
            "winner_declared": None,
            "adjudication_note": (
                "Evaluación independiente sin ganador predeclarado; la selección "
                "entre B1 y B2 corresponde a Cris/Usuario sobre evidencia completa."
            ),
            "h3_destination_validation": h3_report,
            "generated_artifacts": artifacts,
            "cleanup_policy": "MANUAL_ONLY_CONSERVED_FOR_INSPECTION",
        }
    except Exception as exc:
        return {
            "location_label": label,
            "run_dir_path": run_full_path,
            "status": "UNKNOWN",
            "error": f"{type(exc).__name__}: {exc}",
            "h3_destination_validation": h3_report,
            "generated_artifacts": artifacts,
            "cleanup_policy": "MANUAL_ONLY_CONSERVED_FOR_INSPECTION",
        }
    finally:
        if fd_run is not None:
            try:
                os.close(fd_run)
            except OSError:
                pass
        try:
            os.close(fd_base)
        except OSError:
            pass


def build_arg_parser():
    p = argparse.ArgumentParser(
        prog="sonda_pc02_soundfile_io.py",
        description="Sonda PC-02: evaluación independiente de B1 (PreadVirtualIO) y B2 (ReopenVerifiedFD).",
    )
    p.add_argument(
        "--plan",
        action="store_true",
        help="Describe las operaciones sin importar bibliotecas de audio ni tocar disco (por defecto).",
    )
    p.add_argument(
        "--ejecutar-sonda-fase0",
        action="store_true",
        help="Autoriza explícitamente ejecutar la sonda PC-02.",
    )
    p.add_argument(
        "--dir-privado",
        default=None,
        help="Ruta absoluta de carpeta dedicada vacía bajo $HOME/fase0_... en Termux.",
    )
    p.add_argument(
        "--dir-compartido",
        default=None,
        help="Ruta absoluta de carpeta dedicada vacía bajo /storage/emulated/0/fase0_...",
    )
    p.add_argument(
        "--json-out",
        default=None,
        help=(
            "Ruta absoluta opcional de archivo .json nuevo dentro de un directorio "
            "vacío permitido bajo $HOME/fase0_... o /storage/emulated/0/fase0_..."
        ),
    )
    return p


def _write_json_exclusive(out_path, payload):
    if not isinstance(out_path, str) or not out_path.startswith("/") or not out_path.endswith(".json"):
        raise ValueError("--json-out exige ruta absoluta terminada en .json")
    if "//" in out_path or os.path.normpath(out_path) != out_path:
        raise ValueError("--json-out exige ruta canónica sin '.' ni '..'")
    parent_dir = os.path.dirname(out_path)
    base_name = os.path.basename(out_path)
    domain = (
        "android_compartido"
        if out_path.startswith("/storage/emulated/0/")
        else "termux_privado"
    )
    h3_diag = {}
    ok_d, res_d = _validate_and_open_isolated_empty_dir(parent_dir, domain, h3_diag)
    if not ok_d:
        raise RuntimeError(
            f"Directorio de --json-out rechazado (H3): {res_d} | "
            f"ancla={h3_diag.get('anchor_path')!r} "
            f"flags={h3_diag.get('anchor_flags')!r}"
        )
    fd_parent, _ = res_d
    try:
        data = (json.dumps(payload, indent=2, ensure_ascii=False) + "\n").encode("utf-8")
        flags = os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW | getattr(os, "O_CLOEXEC", 0)
        fd = os.open(base_name, flags, 0o600, dir_fd=fd_parent)
        try:
            mv = memoryview(data)
            off = 0
            while off < len(mv):
                off += os.write(fd, mv[off:])
            os.fsync(fd)
        finally:
            os.close(fd)
    finally:
        os.close(fd_parent)


def _attempt_json_out(out_path, payload):
    """
    Intenta escribir el informe canónico en `out_path` SIN ocultar el diagnóstico.

    - Un fallo de escritura (validación H3 del directorio de salida, EEXIST, EACCES,
      ENOSPC, ...) se devuelve como bloque de transporte y NO interrumpe la emisión
      del informe: el diagnóstico original del intento sigue estando en `report`.
    - `KeyboardInterrupt` y `SystemExit` (BaseException que no es Exception) NO se
      capturan: se propagan intactos para preservar el contrato H2.
    """
    try:
        _write_json_exclusive(out_path, payload)
    except BaseException as exc:
        if not isinstance(exc, Exception):
            raise
        return {
            "attempted": True,
            "path": out_path,
            "written": False,
            "error_type": type(exc).__name__,
            "error": str(exc),
            "diagnostic_preserved": True,
            "note": (
                "el fallo de --json-out no sustituye el diagnóstico: el informe completo "
                "se emite por stdout y el estado no puede ser PASS"
            ),
        }
    return {
        "attempted": True,
        "path": out_path,
        "written": True,
        "error_type": None,
        "error": None,
        "payload_excludes": ["json_out"],
    }


def main(argv=None):
    parser = build_arg_parser()
    args = parser.parse_args(argv)

    if not args.ejecutar_sonda_fase0:
        print(json.dumps(build_plan_description(), indent=2, ensure_ascii=False))
        return 0

    if not args.dir_privado and not args.dir_compartido:
        print(
            json.dumps(
                {
                    "probe_id": PROBE_ID,
                    "status": "NOT_EXECUTED",
                    "reason": "Indique --dir-privado y/o --dir-compartido dedicado vacío.",
                },
                indent=2,
                ensure_ascii=False,
            )
        )
        return 2

    try:
        import numpy as np_mod
        import soundfile as sf_mod
    except ImportError as exc:
        rep = {
            "probe_id": PROBE_ID,
            "status": "UNKNOWN",
            "platform": _platform_metadata(),
            "reason": f"Dependencia requerida no disponible en este entorno: {exc}",
        }
        if args.json_out:
            rep["json_out"] = _attempt_json_out(args.json_out, rep)
            if not rep["json_out"]["written"]:
                rep["status_reason"] = (
                    "dependencia ausente (UNKNOWN) y escritura de --json-out fallida"
                )
        print(json.dumps(rep, indent=2, ensure_ascii=False))
        return 1

    report = {
        "probe_id": PROBE_ID,
        "probe_name": PROBE_NAME,
        "probe_version": PROBE_VERSION,
        "timestamp_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "platform": _platform_metadata(),
        "dependencies": {
            "numpy_version": getattr(np_mod, "__version__", None),
            "soundfile_version": getattr(sf_mod, "__version__", None),
            "libsndfile_version": getattr(sf_mod, "__libsndfile_version__", None),
            "cffi_exposed": bool(hasattr(sf_mod, "_ffi") and hasattr(sf_mod, "_snd")),
        },
        "cleanup_policy": "MANUAL_ONLY_CONSERVED_FOR_INSPECTION",
        "locations": {},
    }

    if args.dir_privado:
        report["locations"]["termux_privado"] = _run_pc02_on_location(
            "termux_privado",
            args.dir_privado,
            sf_mod,
            np_mod,
        )
    else:
        report["locations"]["termux_privado"] = {"status": "NOT_EXECUTED"}

    if args.dir_compartido:
        report["locations"]["android_compartido"] = _run_pc02_on_location(
            "android_compartido",
            args.dir_compartido,
            sf_mod,
            np_mod,
        )
    else:
        report["locations"]["android_compartido"] = {"status": "NOT_EXECUTED"}

    exec_st = [
        v["status"] for v in report["locations"].values() if v["status"] != "NOT_EXECUTED"
    ]
    if not exec_st:
        report["status"] = "NOT_EXECUTED"
    else:
        report["status"] = _aggregate_statuses(exec_st)

    # --- ALANCE B (AT-01-R5): la escritura de --json-out no puede ocultar el diagnóstico ---
    # El informe se serializa primero SIN el bloque de transporte; si la escritura falla,
    # el bloque `json_out` lo declara y el estado degrada: nunca se declara PASS sin la
    # evidencia canónica exigida por el protocolo. El resultado de CADA ubicación se
    # conserva tal cual, con su motivo original.
    if args.json_out:
        report["json_out"] = _attempt_json_out(args.json_out, report)
    else:
        report["json_out"] = {"attempted": False, "written": False, "path": None}

    if args.json_out and not report["json_out"]["written"] and report["status"] == "PASS":
        report["status"] = "UNKNOWN"
        report["status_reason"] = (
            "escritura de --json-out fallida: la evidencia canónica exigida por el "
            "protocolo no quedó persistida; PASS no declarable"
        )

    print(json.dumps(report, indent=2, ensure_ascii=False))
    return 0 if report["status"] == "PASS" else 1


if __name__ == "__main__":
    sys.exit(main())
