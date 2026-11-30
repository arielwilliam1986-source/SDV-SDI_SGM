#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Sonda independiente PC-03 — Observabilidad de recursos en /proc/self/{fd,fdinfo,maps}.

Propósito:
- Evaluar de forma separada y rigurosa en Android 16 / HyperOS / Termux `aarch64`:
    1. Enumeración e identificación por `(st_dev, st_ino)` en `/proc/self/fd`.
    2. Lectura y clasificación de modo de apertura (`flags:` octal) en `/proc/self/fdinfo/<fd>`.
    3. Enumeración de VMAs y correspondencia `(dev, ino)` contra `os.fstat()` en `/proc/self/maps`.
- Regla epistémica estricta:
    * Cualquier error de acceso, lectura, enumeración o identificación produce `UNKNOWN`.
    * La ausencia de una entrada en `/proc` NUNCA se interpreta como ausencia del recurso
      a menos que un control positivo previo en el mismo montaje haya demostrado primero
      que los descriptores abiertos y el `mmap` vivo SÍ eran observables con el mismo
      par `(st_dev, st_ino)`.
- Valida los directorios destino recorriendo desde `/` cada componente con `dir_fd`,
  `os.lstat` y `os.open(O_DIRECTORY | O_NOFOLLOW)` y comprobando que estén vacíos.
- Registra inmediatamente cada directorio y archivo creado en `generated_artifacts`
  (incluyendo fallos parciales y marcando `identity_confirmed = False` sin inventar
  `(st_dev, st_ino)` si fallara la acreditación de identidad).
- Cero borrado automático (`MANUAL_ONLY_CONSERVED_FOR_INSPECTION`).
- No vuelca rutas ajenas ni datos personales del proceso; por defecto (`--plan`) -> `NOT_EXECUTED`.
"""

import argparse
import errno
import json
import mmap
import os
import platform
import stat
import sys
import time

PROBE_ID = "PC-03"
PROBE_NAME = "proc_self_fd_fdinfo_maps_observability"
PROBE_VERSION = "1.2.0"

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
            "Evaluar observabilidad real en /proc/self/fd, /proc/self/fdinfo y "
            "/proc/self/maps con control positivo previo obligatorio."
        ),
        "operations_if_authorized": [
            "Abrir '/' como descriptor de directorio y recorrer componente a componente "
            "(lstat + open O_DIRECTORY|O_NOFOLLOW + comparación lstat/fstat) toda la raíz "
            "permitida ($HOME o /storage/emulated/0) y la subruta fase0_..., comprobando "
            "que el directorio destino esté vacío antes de crear objetos.",
            "Crear subdirectorio pc03_run_<utc>_<pid> y dos archivos sintéticos (8 KiB y 4 KiB) "
            "registrando cada objeto inmediatamente al crearlo.",
            "Etapa A (control positivo): mantener abiertos fd_run (dir O_RDONLY), fd_rd "
            "(reg O_RDONLY + mmap RO) y fd_wr (reg O_WRONLY), y verificar visibilidad exacta "
            "por (st_dev, st_ino) y flags en /proc/self/fd, /proc/self/fdinfo y /proc/self/maps.",
            "Etapa B (post-cierre con ancla): cerrar fd_wr y fd_rd y soltar la referencia Python "
            "del mmap (mm_obj = None, sin mmap.close() manual ni gc.collect()) conservando fd_run "
            "como AUTHORIZED_ANCHOR, verificando partición {AUTHORIZED_ANCHOR, OWNED_PENDING, "
            "FOREIGN_FD, UNIDENTIFIED_FD} + ausencia de VMAs vivas sólo si la Etapa A fue positiva.",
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
    - Comprueba que el directorio destino esté vacío antes de crear archivos.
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
        return False, f"dominio desconocido: {expected_domain}"

    root_parts = allowed_root[1:].split("/")
    if any(p in ("", ".", "..") for p in root_parts):
        return False, "la raíz permitida contiene componentes inválidos"

    if not cleaned.startswith(allowed_root + "/"):
        return (
            False,
            f"la ruta no está dentro de la ubicación permitida ({allowed_root}/fase0_...)",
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
                return False, f"componente '{comp}' ({role}) no es directorio real"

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
                return False, f"componente '{comp}' ({role}) coincide con inodo protegido"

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
                    return False, "el directorio destino NO está vacío"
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
        return False, f"error validando directorio aislado ({type(exc).__name__}: {exc})"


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


def _write_probe_bytes_and_register(dir_fd, name, full_path, size_bytes, byte_val, artifacts):
    """
    Crea archivo sintético exclusivo registrándolo INMEDIATAMENTE en `artifacts`
    tras `os.open(O_CREAT|O_EXCL)` y `fstat` antes de escribir el contenido (H1).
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
                        "limitation": f"fstat inicial falló ({exc_st}) y lstat no acreditó regular",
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

        payload = bytes([byte_val]) * size_bytes
        mv = memoryview(payload)
        off = 0
        try:
            while off < len(mv):
                n = os.write(fd, mv[off:])
                if n <= 0:
                    raise OSError(errno.EIO, "escritura corta cero en sonda PC-03")
                off += n
            os.fsync(fd)
        except OSError as exc_w:
            entry["size_bytes"] = off
            entry["limitation"] = f"escritura parcial o fallo en fsync ({type(exc_w).__name__}: {exc_w})"
            raise

        try:
            st_end = os.fstat(fd)
            entry["size_bytes"] = int(st_end.st_size)
            if (int(st_end.st_dev), int(st_end.st_ino)) != (entry["st_dev"], entry["st_ino"]):
                entry["identity_confirmed"] = False
                entry["st_dev"] = None
                entry["st_ino"] = None
                entry["limitation"] = "discrepancia de (st_dev, st_ino) tras escritura"
        except OSError as exc_end:
            entry["size_bytes"] = off
            entry["limitation"] = f"escritura completada pero fstat final falló ({exc_end})"

        entry["write_complete"] = True
        return entry
    finally:
        os.close(fd)


def _inspect_fdinfo_single(fd_num):
    """Lee /proc/self/fdinfo/<fd_num> y extrae modo de acceso y pos."""
    path = f"/proc/self/fdinfo/{fd_num}"
    try:
        fd_i = os.open(path, os.O_RDONLY | getattr(os, "O_CLOEXEC", 0))
    except OSError as exc:
        return {
            "readable": False,
            "accmode": "MODE_UNKNOWN",
            "error": f"{type(exc).__name__}:{exc.errno}",
        }
    try:
        raw = b""
        while True:
            chunk = os.read(fd_i, 4096)
            if not chunk:
                break
            raw += chunk
        text = raw.decode("ascii", "replace")
    except OSError as exc:
        return {
            "readable": False,
            "accmode": "MODE_UNKNOWN",
            "error": f"{type(exc).__name__}:{exc.errno}",
        }
    finally:
        os.close(fd_i)

    flags_int = None
    pos_int = None
    for line in text.splitlines():
        if line.startswith("flags:"):
            tok = line.split(":", 1)[1].strip()
            try:
                flags_int = int(tok, 8)
            except ValueError:
                return {"readable": True, "accmode": "MODE_UNKNOWN", "error": "flags_parse_error"}
        elif line.startswith("pos:"):
            tok = line.split(":", 1)[1].strip()
            try:
                pos_int = int(tok, 10)
            except ValueError:
                pos_int = None

    if flags_int is None:
        return {"readable": True, "accmode": "MODE_UNKNOWN", "error": "missing_flags_field"}

    accmode_bits = flags_int & os.O_ACCMODE
    if accmode_bits == os.O_RDONLY:
        accmode_str = "O_RDONLY"
    elif accmode_bits == os.O_WRONLY:
        accmode_str = "O_WRONLY"
    elif accmode_bits == os.O_RDWR:
        accmode_str = "O_RDWR"
    else:
        accmode_str = "MODE_UNKNOWN"

    return {
        "readable": True,
        "accmode": accmode_str,
        "has_pos": pos_int is not None,
    }


def _scan_proc_self_fd_and_fdinfo(run_scope_inodes, expected_anchors):
    """
    Escanea /proc/self/fd y /proc/self/fdinfo/<n> sin exponer rutas de descriptores ajenos.
    expected_anchors: dict {fd_num: (st_dev, st_ino)} de directorios ancla O_RDONLY permitidos.
    """
    flags = os.O_RDONLY | os.O_DIRECTORY | getattr(os, "O_CLOEXEC", 0)
    try:
        fd_scan = os.open("/proc/self/fd", flags)
    except OSError as exc:
        return {
            "enumerable": False,
            "status": "UNKNOWN",
            "error": f"open(/proc/self/fd) falló: {exc}",
        }

    authorized_seen = {}
    owned_pending = []
    foreign_count = 0
    unidentified = []
    observed_by_fd = {}

    try:
        st_scan_self = os.fstat(fd_scan)
        scan_self_ident = (int(st_scan_self.st_dev), int(st_scan_self.st_ino))
        with os.scandir(fd_scan) as it:
            for entry in it:
                name = entry.name
                if name in (".", ".."):
                    continue
                try:
                    fd_num = int(name, 10)
                except ValueError:
                    unidentified.append({"entry": "non_numeric", "reason": "parse_error"})
                    continue

                try:
                    st_target = os.stat(name, dir_fd=fd_scan)
                except FileNotFoundError:
                    if fd_num in expected_anchors:
                        unidentified.append({"fd": fd_num, "reason": "expected_anchor_vanished"})
                        continue
                    try:
                        os.lstat(name, dir_fd=fd_scan)
                        unidentified.append({"fd": fd_num, "reason": "dangling_proc_fd_link"})
                    except FileNotFoundError:
                        pass
                    except OSError as exc_l:
                        unidentified.append({"fd": fd_num, "reason": f"lstat_error:{exc_l.errno}"})
                    continue
                except OSError as exc:
                    unidentified.append(
                        {"fd": fd_num, "reason": f"stat_error:{exc.errno}"}
                    )
                    continue

                ident = (int(st_target.st_dev), int(st_target.st_ino))
                if fd_num == fd_scan and ident == scan_self_ident:
                    continue
                fdi = _inspect_fdinfo_single(fd_num)
                is_dir = stat.S_ISDIR(st_target.st_mode)
                is_reg = stat.S_ISREG(st_target.st_mode)

                if ident in run_scope_inodes or fd_num in expected_anchors:
                    observed_by_fd[fd_num] = {
                        "dev": ident[0],
                        "ino": ident[1],
                        "is_dir": is_dir,
                        "is_reg": is_reg,
                        "accmode": fdi["accmode"],
                        "fdinfo_readable": fdi["readable"],
                    }

                if fd_num in expected_anchors:
                    exp_ident = expected_anchors[fd_num]
                    if (
                        ident == exp_ident
                        and is_dir
                        and fdi["readable"]
                        and fdi["accmode"] == "O_RDONLY"
                    ):
                        authorized_seen[fd_num] = ident
                    elif fdi["accmode"] == "MODE_UNKNOWN":
                        unidentified.append(
                            {"fd": fd_num, "reason": "anchor_fdinfo_mode_unknown"}
                        )
                    else:
                        owned_pending.append(
                            {"fd": fd_num, "reason": "anchor_contract_mismatch", "accmode": fdi["accmode"]}
                        )
                elif ident in run_scope_inodes:
                    if fdi["accmode"] == "MODE_UNKNOWN":
                        unidentified.append(
                            {"fd": fd_num, "reason": "run_scope_fdinfo_mode_unknown"}
                        )
                    else:
                        owned_pending.append(
                            {
                                "fd": fd_num,
                                "dev": ident[0],
                                "ino": ident[1],
                                "accmode": fdi["accmode"],
                            }
                        )
                else:
                    foreign_count += 1
    except OSError as exc:
        return {
            "enumerable": False,
            "status": "UNKNOWN",
            "error": f"scandir(/proc/self/fd) interrumpido: {exc}",
        }
    finally:
        os.close(fd_scan)

    missing_anchors = [
        fd_a for fd_a in expected_anchors if fd_a not in authorized_seen
    ]
    return {
        "enumerable": True,
        "authorized_anchors_verified": sorted(authorized_seen.keys()),
        "missing_expected_anchors": missing_anchors,
        "owned_pending": owned_pending,
        "foreign_fd_count": foreign_count,
        "unidentified_fd": unidentified,
        "observed_scope_fds": observed_by_fd,
    }


def _scan_proc_self_maps(run_scope_inodes, probe_basename):
    """
    Escanea /proc/self/maps buscando coincidencias por (dev, ino) en run_scope_inodes
    y detectando posibles discrepancias FUSE donde el nombre coincide pero (dev, ino) difiere.
    No conserva ni expone rutas del sistema ajenas a probe_basename.
    """
    try:
        fd_m = os.open("/proc/self/maps", os.O_RDONLY | getattr(os, "O_CLOEXEC", 0))
    except OSError as exc:
        return {
            "readable": False,
            "status": "UNKNOWN",
            "error": f"open(/proc/self/maps) falló: {exc}",
        }

    chunks = []
    try:
        while True:
            buf = os.read(fd_m, 65536)
            if not buf:
                break
            chunks.append(buf)
    except OSError as exc:
        return {
            "readable": False,
            "status": "UNKNOWN",
            "error": f"read(/proc/self/maps) falló: {exc}",
        }
    finally:
        os.close(fd_m)

    text = b"".join(chunks).decode("utf-8", "replace")
    matched_by_dev_ino = []
    basename_mismatch_dev_ino = []
    parse_errors = 0
    total_vmas = 0

    for line in text.splitlines():
        if not line.strip():
            continue
        total_vmas += 1
        parts = line.split(None, 5)
        if len(parts) < 5:
            parse_errors += 1
            continue
        perms = parts[1]
        dev_tok = parts[3]
        ino_tok = parts[4]
        pathname = parts[5].strip() if len(parts) == 6 else ""
        try:
            maj_s, min_s = dev_tok.split(":")
            dev_num = os.makedev(int(maj_s, 16), int(min_s, 16))
            ino_num = int(ino_tok, 10)
        except ValueError:
            parse_errors += 1
            continue

        ident = (int(dev_num), int(ino_num))
        if ident in run_scope_inodes:
            matched_by_dev_ino.append(
                {"dev": ident[0], "ino": ident[1], "perms": perms}
            )
        elif probe_basename and pathname.endswith("/" + probe_basename):
            basename_mismatch_dev_ino.append(
                {"vma_dev": ident[0], "vma_ino": ident[1], "perms": perms}
            )

    return {
        "readable": True,
        "total_vmas_parsed": total_vmas,
        "parse_errors": parse_errors,
        "matched_by_dev_ino": matched_by_dev_ino,
        "probe_name_seen_with_mismatched_dev_ino": basename_mismatch_dev_ino,
    }


def _execute_stage_a_positive_control(
    fd_run, run_ident, rd_name, rd_ident, wr_name, wr_ident, run_scope
):
    """
    Ejecuta el control positivo manteniendo vivos fd_rd, fd_wr y una región mmap RO,
    y al salir suelta únicamente la referencia Python `mm_obj = None` (prohibido
    invocar cierre manual de mmap ni gc.collect()) cerrando fd_wr y fd_rd.
    """
    fd_rd = os.open(
        rd_name,
        os.O_RDONLY | os.O_NOFOLLOW | getattr(os, "O_CLOEXEC", 0),
        dir_fd=fd_run,
    )
    fd_wr = None
    mm_obj = None
    try:
        fd_wr = os.open(
            wr_name,
            os.O_WRONLY | os.O_NOFOLLOW | getattr(os, "O_CLOEXEC", 0),
            dir_fd=fd_run,
        )
        mm_obj = mmap.mmap(fd_rd, 0, access=mmap.ACCESS_READ)
        _ = mm_obj[0]

        scan_a_fd = _scan_proc_self_fd_and_fdinfo(run_scope, {fd_run: run_ident})
        scan_a_maps = _scan_proc_self_maps(run_scope, rd_name)

        obs_fds = scan_a_fd.get("observed_scope_fds", {})
        pos_fd_ok = (
            scan_a_fd.get("enumerable") is True
            and len(scan_a_fd.get("unidentified_fd", [])) == 0
            and fd_run in scan_a_fd.get("authorized_anchors_verified", [])
            and obs_fds.get(fd_rd, {}).get("accmode") == "O_RDONLY"
            and (obs_fds.get(fd_rd, {}).get("dev"), obs_fds.get(fd_rd, {}).get("ino"))
            == rd_ident
            and obs_fds.get(fd_wr, {}).get("accmode") == "O_WRONLY"
            and (obs_fds.get(fd_wr, {}).get("dev"), obs_fds.get(fd_wr, {}).get("ino"))
            == wr_ident
        )
        pos_maps_ok = (
            scan_a_maps.get("readable") is True
            and scan_a_maps.get("parse_errors", 1) == 0
            and any(
                (m["dev"], m["ino"]) == rd_ident
                for m in scan_a_maps.get("matched_by_dev_ino", [])
            )
        )
        return pos_fd_ok, pos_maps_ok, scan_a_fd, scan_a_maps
    finally:
        mm_obj = None
        if fd_wr is not None:
            os.close(fd_wr)
        os.close(fd_rd)


def _run_pc03_on_location(label, raw_dir):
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
    run_name = f"pc03_run_{time.strftime('%Y%m%dT%H%M%SZ', time.gmtime())}_{os.getpid()}"
    run_full_path = f"{base_clean}/{run_name}"
    rd_name = f"lectura_pc03_{os.getpid()}.bin"
    wr_name = f"escritura_pc03_{os.getpid()}.bin"
    artifacts = []

    fd_run = None
    try:
        fd_run, run_ident, _run_art = _mkdir_and_register_immediate(
            fd_base, run_name, run_full_path, dir_flags, artifacts
        )

        rd_art = _write_probe_bytes_and_register(
            fd_run, rd_name, f"{run_full_path}/{rd_name}", 8192, 0x5A, artifacts
        )
        wr_art = _write_probe_bytes_and_register(
            fd_run, wr_name, f"{run_full_path}/{wr_name}", 4096, 0xA5, artifacts
        )

        if not (rd_art.get("identity_confirmed") and wr_art.get("identity_confirmed")):
            return {
                "location_label": label,
                "run_dir_path": run_full_path,
                "status": "UNKNOWN",
                "reason": "No se pudo confirmar (st_dev, st_ino) de todos los archivos sintéticos creados.",
                "generated_artifacts": artifacts,
                "cleanup_policy": "MANUAL_ONLY_CONSERVED_FOR_INSPECTION",
            }

        rd_ident = (rd_art["st_dev"], rd_art["st_ino"])
        wr_ident = (wr_art["st_dev"], wr_art["st_ino"])
        run_scope = {run_ident, rd_ident, wr_ident}

        pos_fd_ok, pos_maps_ok, scan_a_fd, scan_a_maps = (
            _execute_stage_a_positive_control(
                fd_run, run_ident, rd_name, rd_ident, wr_name, wr_ident, run_scope
            )
        )

        stage_a = {
            "positive_fd_and_fdinfo_verified": pos_fd_ok,
            "positive_maps_dev_ino_verified": pos_maps_ok,
            "fd_scan_summary": {
                "enumerable": scan_a_fd.get("enumerable"),
                "authorized_anchors_count": len(
                    scan_a_fd.get("authorized_anchors_verified", [])
                ),
                "owned_open_detected_count": len(scan_a_fd.get("owned_pending", [])),
                "unidentified_count": len(scan_a_fd.get("unidentified_fd", [])),
            },
            "maps_scan_summary": {
                "readable": scan_a_maps.get("readable"),
                "parse_errors": scan_a_maps.get("parse_errors"),
                "matched_by_dev_ino_count": len(
                    scan_a_maps.get("matched_by_dev_ino", [])
                ),
                "fuse_dev_ino_mismatch_detected": len(
                    scan_a_maps.get("probe_name_seen_with_mismatched_dev_ino", [])
                )
                > 0,
            },
        }

        scan_b_fd = _scan_proc_self_fd_and_fdinfo(run_scope, {fd_run: run_ident})
        scan_b_maps = _scan_proc_self_maps(run_scope, rd_name)

        if not (pos_fd_ok and pos_maps_ok):
            verdict = "UNKNOWN"
            verdict_reason = (
                "El control positivo previo no demostró visibilidad exacta por (st_dev, st_ino) "
                "en fd/fdinfo/maps; la ausencia posterior no demuestra cierre limpio."
            )
        elif (
            not scan_b_fd.get("enumerable")
            or not scan_b_maps.get("readable")
            or scan_b_maps.get("parse_errors", 0) > 0
            or len(scan_b_fd.get("unidentified_fd", [])) > 0
            or len(scan_b_fd.get("missing_expected_anchors", [])) > 0
        ):
            verdict = "UNKNOWN"
            verdict_reason = "Observabilidad incompleta o entradas UNIDENTIFIED en Etapa B."
        elif (
            len(scan_b_fd.get("owned_pending", [])) > 0
            or len(scan_b_maps.get("matched_by_dev_ino", [])) > 0
        ):
            verdict = "FAIL"
            verdict_reason = "Recursos propios siguieron observables tras el cierre."
        else:
            verdict = "PASS"
            verdict_reason = (
                "Control positivo demostrado y Etapa B observó 0 recursos propios "
                "pendientes con fd_run acreditado como AUTHORIZED_ANCHOR."
            )

        stage_b = {
            "authorized_anchors_verified_count": len(
                scan_b_fd.get("authorized_anchors_verified", [])
            ),
            "owned_pending_count": len(scan_b_fd.get("owned_pending", [])),
            "foreign_fd_count": scan_b_fd.get("foreign_fd_count"),
            "unidentified_fd_count": len(scan_b_fd.get("unidentified_fd", [])),
            "live_run_vma_count": len(scan_b_maps.get("matched_by_dev_ino", [])),
        }

        return {
            "location_label": label,
            "run_dir_path": run_full_path,
            "status": verdict,
            "reason": verdict_reason,
            "stage_a_positive_control": stage_a,
            "stage_b_post_close_gate": stage_b,
            "generated_artifacts": artifacts,
            "cleanup_policy": "MANUAL_ONLY_CONSERVED_FOR_INSPECTION",
        }
    except Exception as exc:
        return {
            "location_label": label,
            "run_dir_path": run_full_path,
            "status": "UNKNOWN",
            "reason": f"Excepción durante observación ({type(exc).__name__}): {exc}",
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
        prog="sonda_pc03_proc_observabilidad.py",
        description="Sonda PC-03: evaluación de /proc/self/fd, /proc/self/fdinfo y /proc/self/maps.",
    )
    p.add_argument(
        "--plan",
        action="store_true",
        help="Describe las operaciones sin acceder a /proc ni tocar disco (por defecto).",
    )
    p.add_argument(
        "--ejecutar-sonda-fase0",
        action="store_true",
        help="Autoriza explícitamente ejecutar la sonda PC-03.",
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

    report = {
        "probe_id": PROBE_ID,
        "probe_name": PROBE_NAME,
        "probe_version": PROBE_VERSION,
        "timestamp_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "platform": _platform_metadata(),
        "cleanup_policy": "MANUAL_ONLY_CONSERVED_FOR_INSPECTION",
        "locations": {},
    }

    if args.dir_privado:
        report["locations"]["termux_privado"] = _run_pc03_on_location(
            "termux_privado",
            args.dir_privado,
        )
    else:
        report["locations"]["termux_privado"] = {"status": "NOT_EXECUTED"}

    if args.dir_compartido:
        report["locations"]["android_compartido"] = _run_pc03_on_location(
            "android_compartido",
            args.dir_compartido,
        )
    else:
        report["locations"]["android_compartido"] = {"status": "NOT_EXECUTED"}

    exec_st = [
        v["status"] for v in report["locations"].values() if v["status"] != "NOT_EXECUTED"
    ]
    if not exec_st:
        report["status"] = "NOT_EXECUTED"
    elif "FAIL" in exec_st:
        report["status"] = "FAIL"
    elif "UNKNOWN" in exec_st:
        report["status"] = "UNKNOWN"
    else:
        report["status"] = "PASS"

    if args.json_out:
        _write_json_exclusive(args.json_out, report)
    print(json.dumps(report, indent=2, ensure_ascii=False))
    return 0 if report["status"] == "PASS" else 1


if __name__ == "__main__":
    sys.exit(main())
