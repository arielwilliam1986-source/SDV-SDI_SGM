#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Sonda independiente PC-01 — Evaluación de renameat2(RENAME_NOREPLACE) en Android/Termux.

Propósito:
- Evaluar en un directorio aislado, permitido y previamente vacío (privado de Termux
  bajo `$HOME/fase0_...` y/o compartido de Android bajo `/storage/emulated/0/fase0_...`,
  recorridos componente a componente desde `/` con `O_DIRECTORY | O_NOFOLLOW`) la
  disponibilidad real y semántica de `renameat2(..., RENAME_NOREPLACE)` anclado a `dir_fd`.
- Comprobar: (1) resolución del símbolo en Bionic/libc (`aarch64`), (2) metadatos
  `fstat` del directorio padre (`st_uid`, permisos `0o022`), (3) publicación cuando
  el destino no existe, (4) rechazo `EEXIST` cuando el destino existe, (5) ausencia
  total de sobrescritura del destino existente y (6) adjunción atómica entre dos
  `dir_fd` (`stage -> subdirectorio`).
- Registra inmediatamente cada directorio y archivo creado en `generated_artifacts`
  (incluyendo fallos parciales y marcando `identity_confirmed = False` sin inventar
  `(st_dev, st_ino)` si la acreditación de identidad posterior a la creación fallara).
- Cero borrado automático (`MANUAL_ONLY_CONSERVED_FOR_INSPECTION`).
- Prohibido cualquier fallback silencioso al renombrado estándar de Python/POSIX.
- Sin ejecución automática al importar; por defecto (`--plan`) devuelve `NOT_EXECUTED`.
"""

import argparse
import ctypes
import errno
import hashlib
import json
import os
import platform
import stat
import sys
import time

PROBE_ID = "PC-01"
PROBE_NAME = "renameat2_noreplace_android_termux"
PROBE_VERSION = "1.2.0"

RENAME_NOREPLACE = 1
NR_RENAMEAT2_BY_ARCH = {
    "aarch64": 276,
    "arm64": 276,
    "x86_64": 316,
}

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
        "status": "NOT_EXECUTED",
        "platform": _platform_metadata(),
        "purpose": (
            "Verificar disponibilidad y semántica atómica de renameat2(RENAME_NOREPLACE) "
            "relativo a dir_fd en almacenamiento privado Termux y compartido Android."
        ),
        "operations_if_authorized": [
            "Abrir '/' como descriptor de directorio y recorrer componente a componente "
            "(lstat + open O_DIRECTORY|O_NOFOLLOW + comparación lstat/fstat) toda la raíz "
            "permitida ($HOME o /storage/emulated/0) y la subruta fase0_..., comprobando "
            "que el directorio destino esté vacío antes de crear objetos.",
            "Crear subdirectorio pc01_run_<utc>_<pid> y registrarlo de inmediato en "
            "generated_artifacts tras acreditar su identidad.",
            "Crear prov_dir, rival_dir y stage_sub con sus archivos sintéticos registrando "
            "cada objeto inmediatamente al crearlo (conservando registro ante fallos parciales).",
            "Evaluar publicación sin destino, rechazo EEXIST sin sobrescritura y adjunción "
            "atómica entre dos dir_fd mediante renameat2(..., RENAME_NOREPLACE).",
            "Conservar todos los artefactos sin ningún borrado automático.",
        ],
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


def _validate_and_open_isolated_empty_dir(raw_path, expected_domain):
    """
    Valida y abre un directorio destino aislado cumpliendo H3:
    - Comienza desde '/', abierto como descriptor de directorio (O_RDONLY|O_DIRECTORY|O_NOFOLLOW).
    - Recorre cada componente de la raíz permitida ($HOME o /storage/emulated/0) y cada
      componente del subárbol fase0_... usando dir_fd, os.lstat y os.open(O_DIRECTORY|O_NOFOLLOW),
      comparando (st_dev, st_ino) de lstat contra fstat en cada paso.
    - No usa realpath(); rechaza enlaces simbólicos, errores de acceso e inconsistencias.
    - Comprueba que el directorio destino esté vacío antes de crear cualquier archivo.
    Devuelve (True, (fd_target, canonical_path)) o (False, motivo).
    """
    if not isinstance(raw_path, str) or not raw_path or raw_path.strip() != raw_path:
        return False, "ruta vacía o con espacios extremos"
    if not raw_path.startswith("/"):
        return False, "se exige ruta absoluta explícita"

    cleaned = raw_path[:-1] if (len(raw_path) > 1 and raw_path.endswith("/")) else raw_path
    if cleaned == "/" or "//" in cleaned or os.path.normpath(cleaned) != cleaned:
        return False, "se exige ruta canónica normalizada distinta de '/' sin '.', '..' ni '//'"

    if expected_domain == "termux_privado":
        home_raw = os.environ.get("HOME", "")
        if not home_raw or not home_raw.startswith("/") or home_raw.strip() != home_raw:
            return False, "variable HOME ausente, con espacios o no absoluta"
        allowed_root = home_raw[:-1] if (len(home_raw) > 1 and home_raw.endswith("/")) else home_raw
        if allowed_root == "/" or "//" in allowed_root or os.path.normpath(allowed_root) != allowed_root:
            return False, "raíz HOME inválida o no canónica"
    elif expected_domain == "android_compartido":
        allowed_root = "/storage/emulated/0"
    else:
        return False, f"dominio de almacenamiento desconocido: {expected_domain}"

    root_parts = allowed_root[1:].split("/")
    if any(p in ("", ".", "..") for p in root_parts):
        return False, "la raíz permitida contiene componentes inválidos"

    if not cleaned.startswith(allowed_root + "/"):
        return (
            False,
            f"la ruta no está dentro de la ubicación expresamente permitida ({allowed_root}/fase0_...)",
        )

    rel_parts = cleaned[len(allowed_root) + 1 :].split("/")
    if not rel_parts or not rel_parts[0].lower().startswith("fase0_"):
        return (
            False,
            f"el primer subdirectorio bajo {allowed_root} debe comenzar por 'fase0_'",
        )
    for seg in rel_parts:
        if seg.lower() in FORBIDDEN_SEGMENTS:
            return False, f"segmento de ruta prohibido o reservado: {seg}"

    dir_flags = os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW | getattr(os, "O_CLOEXEC", 0)
    protected_inos = _protected_inodes_nofollow()

    # Paso inicial obligatorio en '/'
    try:
        st_slash_l = os.lstat("/")
    except OSError as exc:
        return False, f"no se pudo ejecutar lstat('/') ({exc})"
    if stat.S_ISLNK(st_slash_l.st_mode) or not stat.S_ISDIR(st_slash_l.st_mode):
        return False, "la raíz '/' no es un directorio real"

    try:
        cur_fd = os.open("/", dir_flags)
    except OSError as exc:
        return False, f"no se pudo abrir '/' como directorio con O_NOFOLLOW ({exc})"

    try:
        st_slash_f = os.fstat(cur_fd)
        if not stat.S_ISDIR(st_slash_f.st_mode) or (
            int(st_slash_f.st_dev),
            int(st_slash_f.st_ino),
        ) != (int(st_slash_l.st_dev), int(st_slash_l.st_ino)):
            os.close(cur_fd)
            return False, "inconsistencia de identidad lstat/fstat al abrir '/'"

        steps = [(comp, "allowed_root", idx == len(root_parts) - 1) for idx, comp in enumerate(root_parts)]
        steps.extend((comp, "target_subpath", True) for comp in rel_parts)

        for comp, role, check_protected in steps:
            try:
                st_l = os.lstat(comp, dir_fd=cur_fd)
            except OSError as exc:
                os.close(cur_fd)
                return False, f"componente '{comp}' ({role}) inaccesible o inexistente ({exc})"
            if stat.S_ISLNK(st_l.st_mode):
                os.close(cur_fd)
                return False, f"enlace simbólico rechazado en componente '{comp}' ({role})"
            if not stat.S_ISDIR(st_l.st_mode):
                os.close(cur_fd)
                return False, f"componente '{comp}' ({role}) no es un directorio real"

            try:
                next_fd = os.open(comp, dir_flags, dir_fd=cur_fd)
            except OSError as exc:
                os.close(cur_fd)
                return False, f"fallo al abrir componente '{comp}' ({role}) con O_DIRECTORY|O_NOFOLLOW ({exc})"
            os.close(cur_fd)
            cur_fd = next_fd

            st_f = os.fstat(cur_fd)
            ident_f = (int(st_f.st_dev), int(st_f.st_ino))
            if not stat.S_ISDIR(st_f.st_mode) or ident_f != (
                int(st_l.st_dev),
                int(st_l.st_ino),
            ):
                os.close(cur_fd)
                return False, f"inconsistencia lstat/fstat en componente '{comp}' ({role})"
            if check_protected and ident_f in protected_inos:
                os.close(cur_fd)
                return False, f"componente '{comp}' ({role}) coincide con inodo protegido del repositorio/trabajo"

        # Demostrar que el directorio destino está vacío antes de crear cualquier archivo
        fd_scan = os.open(".", dir_flags, dir_fd=cur_fd)
        try:
            st_scan = os.fstat(fd_scan)
            st_target = os.fstat(cur_fd)
            if (int(st_scan.st_dev), int(st_scan.st_ino)) != (
                int(st_target.st_dev),
                int(st_target.st_ino),
            ):
                os.close(cur_fd)
                return False, "inconsistencia de inodo al verificar directorio vacío"
            with os.scandir(fd_scan) as it:
                if next(it, None) is not None:
                    os.close(cur_fd)
                    return False, "el directorio destino NO está vacío (se exige directorio vacío)"
        finally:
            os.close(fd_scan)

        return True, (cur_fd, cleaned)
    except BaseException as exc:
        try:
            os.close(cur_fd)
        except OSError:
            pass
        if not isinstance(exc, Exception):
            raise
        return False, f"error inesperado validando directorio aislado ({type(exc).__name__}: {exc})"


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
    `artifacts`. Si la creación tuvo éxito pero fallara la acreditación de identidad,
    registra `identity_confirmed = False` con `st_dev = None, st_ino = None`.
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
                    "limitation": f"directorio creado pero open/fstat falló ({type(exc_open).__name__}: {exc_open})",
                }
            else:
                entry = {
                    "kind": "directory",
                    "path": full_path,
                    "identity_confirmed": False,
                    "st_dev": None,
                    "st_ino": None,
                    "limitation": "directorio creado pero lstat posterior no acreditó S_ISDIR sin symlink",
                }
        except OSError as exc_l:
            entry = {
                "kind": "directory",
                "path": full_path,
                "identity_confirmed": False,
                "st_dev": None,
                "st_ino": None,
                "limitation": (
                    f"directorio creado por mkdir pero no se pudo acreditar identidad "
                    f"fstat/lstat ({exc_open}; {exc_l})"
                ),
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


def _write_exclusive_marker_and_register(dir_fd, name, full_path, payload_bytes, artifacts):
    """
    Crea un archivo exclusivo con O_CREAT|O_EXCL|O_NOFOLLOW, registra de inmediato su
    existencia e identidad en `artifacts` antes de escribir el contenido, y actualiza
    `size_bytes` / `write_complete` al concluir o ante fallo parcial.
    """
    flags = os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW | getattr(os, "O_CLOEXEC", 0)
    fd = os.open(name, flags, 0o600, dir_fd=dir_fd)
    entry = None
    try:
        try:
            st0 = os.fstat(fd)
            entry = {
                "kind": "file",
                "path": full_path,
                "identity_confirmed": True,
                "st_dev": int(st0.st_dev),
                "st_ino": int(st0.st_ino),
                "size_bytes": 0,
                "write_complete": False,
            }
        except OSError as exc_st:
            try:
                st_l = os.lstat(name, dir_fd=dir_fd)
                if stat.S_ISREG(st_l.st_mode) and not stat.S_ISLNK(st_l.st_mode):
                    entry = {
                        "kind": "file",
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
                        "path": full_path,
                        "identity_confirmed": False,
                        "st_dev": None,
                        "st_ino": None,
                        "size_bytes": None,
                        "write_complete": False,
                        "limitation": f"fstat inicial falló ({exc_st}) y lstat no acreditó archivo regular",
                    }
            except OSError as exc_l:
                entry = {
                    "kind": "file",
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

        artifacts.append(entry)

        mv = memoryview(payload_bytes)
        written = 0
        try:
            while written < len(mv):
                n = os.write(fd, mv[written:])
                if n <= 0:
                    raise OSError(errno.EIO, "escritura corta cero en marcador")
                written += n
            os.fsync(fd)
        except OSError as exc_w:
            entry["size_bytes"] = written
            entry["limitation"] = f"escritura parcial o fallo en fsync ({type(exc_w).__name__}: {exc_w})"
            raise

        try:
            st_end = os.fstat(fd)
            entry["size_bytes"] = int(st_end.st_size)
            if (int(st_end.st_dev), int(st_end.st_ino)) != (entry["st_dev"], entry["st_ino"]):
                entry["identity_confirmed"] = False
                entry["st_dev"] = None
                entry["st_ino"] = None
                entry["limitation"] = "discrepancia de (st_dev, st_ino) entre apertura y post-fsync"
        except OSError as exc_end:
            entry["size_bytes"] = written
            entry["limitation"] = f"escritura completada pero fstat final falló ({exc_end})"

        entry["write_complete"] = True
        return (
            entry["st_dev"],
            entry["st_ino"],
            entry["size_bytes"],
            hashlib.sha256(payload_bytes).hexdigest(),
            entry,
        )
    finally:
        os.close(fd)


def _resolve_renameat2_callable():
    """Resuelve renameat2 en libc/Bionic sin ejecutar ninguna operación en disco."""
    candidates = (None, "libc.so", "libc.so.6")
    last_err = None
    libc = None
    lib_used = None
    for cand in candidates:
        try:
            libc = ctypes.CDLL(cand, use_errno=True)
            lib_used = cand if cand is not None else "RTLD_DEFAULT"
            break
        except OSError as exc:
            last_err = str(exc)

    if libc is None:
        return None, {
            "available": False,
            "mechanism": None,
            "detail": f"No se pudo cargar libc vía ctypes: {last_err}",
        }

    fn = getattr(libc, "renameat2", None)
    if fn is not None:
        fn.argtypes = [
            ctypes.c_int,
            ctypes.c_char_p,
            ctypes.c_int,
            ctypes.c_char_p,
            ctypes.c_uint,
        ]
        fn.restype = ctypes.c_int

        def _call_direct(oldfd, oldname_b, newfd, newname_b, flags):
            ctypes.set_errno(0)
            rc = fn(oldfd, oldname_b, newfd, newname_b, flags)
            err = ctypes.get_errno() if rc != 0 else 0
            return rc, err

        return _call_direct, {
            "available": True,
            "mechanism": f"{lib_used}:renameat2",
            "detail": "Símbolo C directo renameat2 disponible",
        }

    machine = platform.machine().lower()
    nr = NR_RENAMEAT2_BY_ARCH.get(machine)
    syscall_fn = getattr(libc, "syscall", None)
    if nr is not None and syscall_fn is not None:
        syscall_fn.argtypes = [
            ctypes.c_long,
            ctypes.c_int,
            ctypes.c_char_p,
            ctypes.c_int,
            ctypes.c_char_p,
            ctypes.c_uint,
        ]
        syscall_fn.restype = ctypes.c_long

        def _call_syscall(oldfd, oldname_b, newfd, newname_b, flags):
            ctypes.set_errno(0)
            rc = syscall_fn(nr, oldfd, oldname_b, newfd, newname_b, flags)
            err = ctypes.get_errno() if rc != 0 else 0
            return int(rc), err

        return _call_syscall, {
            "available": True,
            "mechanism": f"{lib_used}:syscall({nr})",
            "detail": f"Fallback a syscall __NR_renameat2={nr} para {machine}",
        }

    return None, {
        "available": False,
        "mechanism": None,
        "detail": (
            f"Ni símbolo renameat2 ni número de syscall conocido para arquitectura '{machine}'"
        ),
    }


def _read_verified_marker(dir_fd, name):
    flags = os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK | getattr(os, "O_CLOEXEC", 0)
    fd = os.open(name, flags, dir_fd=dir_fd)
    try:
        st0 = os.fstat(fd)
        if not stat.S_ISREG(st0.st_mode):
            return None, "no es archivo regular"
        chunks = []
        off = 0
        while True:
            buf = os.pread(fd, 4096, off)
            if not buf:
                break
            chunks.append(buf)
            off += len(buf)
        st1 = os.fstat(fd)
        stable = (
            st0.st_dev,
            st0.st_ino,
            st0.st_mode,
            st0.st_size,
            st0.st_mtime_ns,
            st0.st_ctime_ns,
        ) == (
            st1.st_dev,
            st1.st_ino,
            st1.st_mode,
            st1.st_size,
            st1.st_mtime_ns,
            st1.st_ctime_ns,
        ) and (off == st0.st_size)
        data = b"".join(chunks)
        return {
            "dev": int(st0.st_dev),
            "ino": int(st0.st_ino),
            "size": int(st0.st_size),
            "sha256": hashlib.sha256(data).hexdigest(),
            "read_window_stable": stable,
        }, None
    finally:
        os.close(fd)


def _update_renamed_artifact_entry(entry, new_path, obs_ident):
    if "previous_path" not in entry:
        entry["previous_path"] = entry["path"]
    entry["path"] = new_path
    if obs_ident is None:
        entry["identity_confirmed"] = False
        entry["st_dev"] = None
        entry["st_ino"] = None
        entry["limitation"] = "renombrado completado pero no se pudo re-acreditar identidad en el destino"
    elif (entry["st_dev"], entry["st_ino"]) != obs_ident:
        entry["pre_rename_identity"] = {"st_dev": entry["st_dev"], "st_ino": entry["st_ino"]}
        entry["st_dev"] = obs_ident[0]
        entry["st_ino"] = obs_ident[1]
        entry["limitation"] = "el sistema de archivos reportó un par (st_dev, st_ino) distinto tras renameat2"


def _run_probe_on_location(label, raw_dir, renameat2_fn):
    ok_path, open_res = _validate_and_open_isolated_empty_dir(raw_dir, label)
    if not ok_path:
        return {
            "location_label": label,
            "status": "FAIL",
            "reason": f"Ruta rechazada por validación de directorio aislado (H3): {open_res}",
            "generated_artifacts": [],
        }

    fd_base, base_clean = open_res
    dir_flags = os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW | getattr(os, "O_CLOEXEC", 0)
    run_name = f"pc01_run_{time.strftime('%Y%m%dT%H%M%SZ', time.gmtime())}_{os.getpid()}"
    run_full_path = f"{base_clean}/{run_name}"
    artifacts = []
    checks = {}

    fd_run = None
    try:
        st_base = os.fstat(fd_base)
        euid = os.geteuid() if hasattr(os, "geteuid") else None
        checks["parent_fstat_observation"] = {
            "st_dev": int(st_base.st_dev),
            "st_ino": int(st_base.st_ino),
            "mode_oct": oct(stat.S_IMODE(st_base.st_mode)),
            "uid_matches_geteuid": (int(st_base.st_uid) == int(euid)) if euid is not None else None,
            "group_or_other_writable": bool(
                st_base.st_mode & (stat.S_IWGRP | stat.S_IWOTH)
            ),
            "note": (
                "En montajes FUSE de Android (/storage/emulated/0) group_or_other_writable "
                "o st_uid distinto de geteuid bloquean crear_y_acreditar_dir_6g1 actual."
            ),
        }

        fd_run, _run_ident, _run_art = _mkdir_and_register_immediate(
            fd_base, run_name, run_full_path, dir_flags, artifacts
        )

        # 1. Crear prov_dir y marcador original con registro inmediato (H1)
        fd_prov, prov_ident, prov_art = _mkdir_and_register_immediate(
            fd_run, "prov_dir", f"{run_full_path}/prov_dir", dir_flags, artifacts
        )
        try:
            _orig_dev, _orig_ino, _orig_sz, orig_sha, orig_marker_art = (
                _write_exclusive_marker_and_register(
                    fd_prov,
                    "marcador.txt",
                    f"{run_full_path}/prov_dir/marcador.txt",
                    b"PC01_ORIGINAL_PAYLOAD\n",
                    artifacts,
                )
            )
        finally:
            os.close(fd_prov)

        # 2. Publicar prov_dir -> final_dir (destino NO existe)
        rc_pub, err_pub = renameat2_fn(
            fd_run, b"prov_dir", fd_run, b"final_dir", RENAME_NOREPLACE
        )
        if rc_pub != 0:
            err_name = errno.errorcode.get(err_pub, str(err_pub))
            verdict = (
                "FAIL"
                if err_pub in (errno.ENOSYS, errno.EINVAL, errno.EPERM, errno.EACCES)
                else "UNKNOWN"
            )
            checks["publish_nonexistent_dest"] = {
                "status": verdict,
                "rc": rc_pub,
                "errno": err_pub,
                "errno_name": err_name,
            }
            return {
                "location_label": label,
                "run_dir_path": run_full_path,
                "status": verdict,
                "checks": checks,
                "generated_artifacts": artifacts,
                "cleanup_policy": "MANUAL_ONLY_CONSERVED_FOR_INSPECTION",
            }

        # El renombrado tuvo éxito: actualizar rutas en el registro antes de siguientes operaciones
        prov_art["previous_path"] = prov_art["path"]
        prov_art["path"] = f"{run_full_path}/final_dir"
        orig_marker_art["previous_path"] = orig_marker_art["path"]
        orig_marker_art["path"] = f"{run_full_path}/final_dir/marcador.txt"

        prov_gone = False
        try:
            os.lstat("prov_dir", dir_fd=fd_run)
        except FileNotFoundError:
            prov_gone = True

        fd_final = os.open("final_dir", dir_flags, dir_fd=fd_run)
        try:
            st_final = os.fstat(fd_final)
            final_ident = (int(st_final.st_dev), int(st_final.st_ino))
            _update_renamed_artifact_entry(
                prov_art, f"{run_full_path}/final_dir", final_ident
            )
            marker_after_pub, m_err = _read_verified_marker(fd_final, "marcador.txt")
            obs_m_ident = (
                (marker_after_pub["dev"], marker_after_pub["ino"])
                if marker_after_pub is not None
                else None
            )
            _update_renamed_artifact_entry(
                orig_marker_art,
                f"{run_full_path}/final_dir/marcador.txt",
                obs_m_ident,
            )
            ino_preserved = final_ident == prov_ident
            checks["publish_nonexistent_dest"] = {
                "status": "PASS"
                if (
                    prov_gone
                    and m_err is None
                    and marker_after_pub["sha256"] == orig_sha
                    and marker_after_pub["read_window_stable"]
                    and ino_preserved
                )
                else ("UNKNOWN" if not ino_preserved else "FAIL"),
                "prov_removed": prov_gone,
                "dir_inode_preserved_across_rename": ino_preserved,
                "marker_sha256_match": (
                    marker_after_pub is not None and marker_after_pub["sha256"] == orig_sha
                ),
            }

            # 3. Colisión contra destino existente: rival_dir -> final_dir (registro inmediato H1)
            fd_rival, _rival_ident, _rival_art = _mkdir_and_register_immediate(
                fd_run, "rival_dir", f"{run_full_path}/rival_dir", dir_flags, artifacts
            )
            try:
                _write_exclusive_marker_and_register(
                    fd_rival,
                    "marcador.txt",
                    f"{run_full_path}/rival_dir/marcador.txt",
                    b"PC01_RIVAL_DO_NOT_OVERWRITE\n",
                    artifacts,
                )
            finally:
                os.close(fd_rival)

            rc_col, err_col = renameat2_fn(
                fd_run, b"rival_dir", fd_run, b"final_dir", RENAME_NOREPLACE
            )
            marker_post_col, m_err2 = _read_verified_marker(fd_final, "marcador.txt")
            st_final_post = os.fstat(fd_final)
            no_overwrite = (
                rc_col != 0
                and err_col == errno.EEXIST
                and m_err2 is None
                and marker_post_col["sha256"] == orig_sha
                and (int(st_final_post.st_dev), int(st_final_post.st_ino)) == final_ident
            )
            checks["reject_existing_dest_no_overwrite"] = {
                "status": "PASS" if no_overwrite else "FAIL",
                "rc": rc_col,
                "errno": err_col,
                "errno_name": errno.errorcode.get(err_col, str(err_col)),
                "original_payload_intact": (
                    marker_post_col is not None and marker_post_col["sha256"] == orig_sha
                ),
            }

            # 4. Adjunción atómica entre dos dir_fd: stage_sub -> final_dir/sub_anclado (registro inmediato H1)
            fd_stage, stage_ident, stage_art = _mkdir_and_register_immediate(
                fd_run, "stage_sub", f"{run_full_path}/stage_sub", dir_flags, artifacts
            )
            try:
                _sf_dev, _sf_ino, _sf_sz, sub_sha, sub_item_art = (
                    _write_exclusive_marker_and_register(
                        fd_stage,
                        "item.bin",
                        f"{run_full_path}/stage_sub/item.bin",
                        b"\x89PNG\r\n\x1a\nSYNTH_STAGE",
                        artifacts,
                    )
                )
            finally:
                os.close(fd_stage)

            rc_sub, err_sub = renameat2_fn(
                fd_run, b"stage_sub", fd_final, b"sub_anclado", RENAME_NOREPLACE
            )
            sub_ok = False
            sub_ino_preserved = False
            if rc_sub == 0:
                stage_art["previous_path"] = stage_art["path"]
                stage_art["path"] = f"{run_full_path}/final_dir/sub_anclado"
                sub_item_art["previous_path"] = sub_item_art["path"]
                sub_item_art["path"] = f"{run_full_path}/final_dir/sub_anclado/item.bin"

                fd_sub_fin = os.open("sub_anclado", dir_flags, dir_fd=fd_final)
                try:
                    st_sf = os.fstat(fd_sub_fin)
                    sub_ident = (int(st_sf.st_dev), int(st_sf.st_ino))
                    sub_ino_preserved = sub_ident == stage_ident
                    _update_renamed_artifact_entry(
                        stage_art, f"{run_full_path}/final_dir/sub_anclado", sub_ident
                    )
                    item_obs, item_err = _read_verified_marker(fd_sub_fin, "item.bin")
                    obs_item_ident = (
                        (item_obs["dev"], item_obs["ino"]) if item_obs is not None else None
                    )
                    _update_renamed_artifact_entry(
                        sub_item_art,
                        f"{run_full_path}/final_dir/sub_anclado/item.bin",
                        obs_item_ident,
                    )
                    sub_ok = (
                        item_err is None
                        and item_obs["sha256"] == sub_sha
                        and item_obs["read_window_stable"]
                    )
                finally:
                    os.close(fd_sub_fin)

            if rc_sub == 0 and sub_ok and sub_ino_preserved:
                sub_status = "PASS"
            elif rc_sub == 0 and sub_ok and not sub_ino_preserved:
                sub_status = "UNKNOWN"
            else:
                sub_status = "FAIL"

            checks["cross_dirfd_atomic_attach"] = {
                "status": sub_status,
                "rc": rc_sub,
                "errno": err_sub,
                "errno_name": errno.errorcode.get(err_sub, str(err_sub)) if rc_sub != 0 else "OK",
                "dir_inode_preserved_across_rename": sub_ino_preserved if rc_sub == 0 else None,
            }
        finally:
            os.close(fd_final)

        statuses = [c["status"] for c in checks.values() if "status" in c]
        all_ident_confirmed = all(a.get("identity_confirmed") is True for a in artifacts)
        if "FAIL" in statuses:
            overall = "FAIL"
        elif "UNKNOWN" in statuses or not all_ident_confirmed:
            overall = "UNKNOWN"
        else:
            overall = "PASS"

        return {
            "location_label": label,
            "run_dir_path": run_full_path,
            "status": overall,
            "checks": checks,
            "generated_artifacts": artifacts,
            "cleanup_policy": "MANUAL_ONLY_CONSERVED_FOR_INSPECTION",
        }
    except Exception as exc:
        return {
            "location_label": label,
            "run_dir_path": run_full_path,
            "status": "UNKNOWN",
            "error": f"{type(exc).__name__}: {exc}",
            "checks": checks,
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
        prog="sonda_pc01_renameat2.py",
        description="Sonda PC-01: evaluación aislada de renameat2(RENAME_NOREPLACE).",
    )
    p.add_argument(
        "--plan",
        action="store_true",
        help="Describe las operaciones sin tocar disco ni cargar libc (por defecto).",
    )
    p.add_argument(
        "--ejecutar-sonda-fase0",
        action="store_true",
        help="Autoriza explícitamente ejecutar la sonda PC-01.",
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
    ok_d, res_d = _validate_and_open_isolated_empty_dir(parent_dir, domain)
    if not ok_d:
        raise RuntimeError(f"Directorio de --json-out rechazado (H3): {res_d}")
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


def main(argv=None):
    parser = build_arg_parser()
    args = parser.parse_args(argv)

    if not args.ejecutar_sonda_fase0:
        plan = build_plan_description()
        print(json.dumps(plan, indent=2, ensure_ascii=False))
        return 0

    if not args.dir_privado and not args.dir_compartido:
        err_out = {
            "probe_id": PROBE_ID,
            "status": "NOT_EXECUTED",
            "reason": (
                "Debe indicar al menos --dir-privado o --dir-compartido con una carpeta "
                "aislada vacía bajo una ubicación permitida de Fase 0."
            ),
        }
        print(json.dumps(err_out, indent=2, ensure_ascii=False))
        return 2

    renameat2_fn, sym_info = _resolve_renameat2_callable()
    report = {
        "probe_id": PROBE_ID,
        "probe_name": PROBE_NAME,
        "probe_version": PROBE_VERSION,
        "timestamp_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "platform": _platform_metadata(),
        "symbol_resolution": sym_info,
        "cleanup_policy": "MANUAL_ONLY_CONSERVED_FOR_INSPECTION",
        "locations": {},
    }

    if renameat2_fn is None:
        report["status"] = "FAIL"
    else:
        if args.dir_privado:
            report["locations"]["termux_privado"] = _run_probe_on_location(
                "termux_privado",
                args.dir_privado,
                renameat2_fn,
            )
        else:
            report["locations"]["termux_privado"] = {"status": "NOT_EXECUTED"}

        if args.dir_compartido:
            report["locations"]["android_compartido"] = _run_probe_on_location(
                "android_compartido",
                args.dir_compartido,
                renameat2_fn,
            )
        else:
            report["locations"]["android_compartido"] = {"status": "NOT_EXECUTED"}

        executed_statuses = [
            v["status"]
            for v in report["locations"].values()
            if v["status"] != "NOT_EXECUTED"
        ]
        if not executed_statuses:
            report["status"] = "NOT_EXECUTED"
        elif "FAIL" in executed_statuses:
            report["status"] = "FAIL"
        elif "UNKNOWN" in executed_statuses:
            report["status"] = "UNKNOWN"
        else:
            report["status"] = "PASS"

    if args.json_out:
        _write_json_exclusive(args.json_out, report)
    print(json.dumps(report, indent=2, ensure_ascii=False))
    return 0 if report["status"] == "PASS" else 1


if __name__ == "__main__":
    sys.exit(main())
