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
PROBE_VERSION = "1.0.0"

FORBIDDEN_BASENAMES = frozenset(
    {
        "",
        "/",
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
        "proyecto sdv-sdi_sgm",
        "etapa_6g1_correccion_lectura_segura",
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
            "Validar que las rutas --dir-privado / --dir-compartido sean carpetas aisladas dedicadas.",
            "Crear subdirectorio pc03_run_<utc>_<pid> y dos archivos sintéticos (8 KiB y 4 KiB).",
            "Etapa A (control positivo): mantener abiertos fd_run (dir O_RDONLY), fd_rd (reg O_RDONLY + mmap RO) "
            "y fd_wr (reg O_WRONLY), y verificar visibilidad exacta por (st_dev, st_ino) y flags en "
            "/proc/self/fd, /proc/self/fdinfo y /proc/self/maps.",
            "Etapa B (post-cierre con ancla): cerrar fd_wr y fd_rd y soltar la referencia Python "
            "del mmap (mm_obj = None, sin mmap.close() manual ni gc.collect()) conservando fd_run "
            "como AUTHORIZED_ANCHOR, verificando partición {AUTHORIZED_ANCHOR, OWNED_PENDING, "
            "FOREIGN_FD, UNIDENTIFIED_FD} + ausencia de VMAs vivas sólo si la Etapa A fue positiva.",
        ],
    }


def _validate_isolated_target_dir(raw_path):
    if not raw_path or not raw_path.strip():
        return False, "ruta vacía"
    norm = os.path.normpath(raw_path)
    if not os.path.isabs(norm):
        return False, "se exige ruta absoluta explícita"
    try:
        st_l = os.lstat(norm)
    except OSError as exc:
        return False, f"el directorio dedicado debe existir previamente ({exc})"
    if stat.S_ISLNK(st_l.st_mode):
        return False, "enlace simbólico rechazado"
    if not stat.S_ISDIR(st_l.st_mode):
        return False, "no es un directorio"

    real_target = os.path.realpath(norm)
    script_repo = os.path.realpath(
        os.path.join(os.path.dirname(__file__), "..", "..")
    )
    if real_target == script_repo or real_target.startswith(script_repo + os.sep):
        return False, "prohibido operar dentro del árbol del repositorio"

    home_real = os.path.realpath(os.path.expanduser("~"))
    prefix_real = os.path.realpath(os.environ.get("PREFIX", "/nonexistent_prefix"))
    if real_target in {"/", "/sdcard", "/storage", "/storage/emulated", "/storage/emulated/0", home_real, prefix_real}:
        return False, "prohibido usar directamente raíz de HOME, PREFIX o /storage/emulated/0"

    parts_lower = [p.lower() for p in real_target.split(os.sep) if p]
    if parts_lower and parts_lower[-1] in FORBIDDEN_BASENAMES:
        return False, f"nombre final reservado no permitido: {parts_lower[-1]}"
    for seg in parts_lower:
        if seg in {"dcim", "music", "whatsapp", "telegram", "proyecto sdv-sdi_sgm", "etapa_6g1_correccion_lectura_segura"}:
            return False, f"carpeta protegida no permitida: {seg}"
    return True, real_target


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
                    # Sólo se descarta si lstat confirma que la entrada ya se cerró y no es ancla esperada
                    if fd_num in expected_anchors:
                        unidentified.append({"fd": fd_num, "reason": "expected_anchor_vanished"})
                        continue
                    try:
                        os.lstat(name, dir_fd=fd_scan)
                        # El enlace existe pero el destino no (symlink roto vivo) => UNIDENTIFIED_FD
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
            # Caso crítico Android FUSE passthrough: VMA visible por ruta pero (dev, ino)
            # del filesystem inferior no coincide con st_dev/st_ino de os.fstat().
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


def _write_probe_bytes(dir_fd, name, size_bytes, byte_val):
    flags = os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW | getattr(os, "O_CLOEXEC", 0)
    fd = os.open(name, flags, 0o600, dir_fd=dir_fd)
    try:
        st = os.fstat(fd)
        payload = bytes([byte_val]) * size_bytes
        mv = memoryview(payload)
        off = 0
        while off < len(mv):
            off += os.write(fd, mv[off:])
        os.fsync(fd)
    finally:
        os.close(fd)
    return (int(st.st_dev), int(st.st_ino))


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
        # Tocar primer byte para materializar la página en tablas de memoria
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
        # Liberación estrictamente por caída de referencia Python (sin cierre manual de mmap)
        mm_obj = None
        if fd_wr is not None:
            os.close(fd_wr)
        os.close(fd_rd)


def _run_pc03_on_location(label, raw_dir, clean_verified):
    ok_path, validated_or_msg = _validate_isolated_target_dir(raw_dir)
    if not ok_path:
        return {
            "location_label": label,
            "status": "FAIL",
            "reason": f"Ruta rechazada por guarda de seguridad: {validated_or_msg}",
        }

    dir_flags = os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW | getattr(os, "O_CLOEXEC", 0)
    run_name = f"pc03_run_{time.strftime('%Y%m%dT%H%M%SZ', time.gmtime())}_{os.getpid()}"
    rd_name = f"lectura_pc03_{os.getpid()}.bin"
    wr_name = f"escritura_pc03_{os.getpid()}.bin"

    fd_base = os.open(validated_or_msg, dir_flags)
    fd_run = None
    try:
        os.mkdir(run_name, 0o700, dir_fd=fd_base)
        fd_run = os.open(run_name, dir_flags, dir_fd=fd_base)
        st_run = os.fstat(fd_run)
        run_ident = (int(st_run.st_dev), int(st_run.st_ino))

        rd_ident = _write_probe_bytes(fd_run, rd_name, 8192, 0x5A)
        wr_ident = _write_probe_bytes(fd_run, wr_name, 4096, 0xA5)
        run_scope = {run_ident, rd_ident, wr_ident}

        # --- Etapa A: Control positivo con descriptores y mmap vivos ---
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
                "authorized_anchors_count": len(scan_a_fd.get("authorized_anchors_verified", [])),
                "owned_open_detected_count": len(scan_a_fd.get("owned_pending", [])),
                "unidentified_count": len(scan_a_fd.get("unidentified_fd", [])),
            },
            "maps_scan_summary": {
                "readable": scan_a_maps.get("readable"),
                "parse_errors": scan_a_maps.get("parse_errors"),
                "matched_by_dev_ino_count": len(scan_a_maps.get("matched_by_dev_ino", [])),
                "fuse_dev_ino_mismatch_detected": len(
                    scan_a_maps.get("probe_name_seen_with_mismatched_dev_ino", [])
                )
                > 0,
            },
        }

        # --- Etapa B: Compuerta tras cierre con fd_run como única ancla autorizada ---
        scan_b_fd = _scan_proc_self_fd_and_fdinfo(run_scope, {fd_run: run_ident})
        scan_b_maps = _scan_proc_self_maps(run_scope, rd_name)

        # Regla crítica: sin control positivo previo demostrado, la ausencia en Etapa B
        # NUNCA se convierte en PASS, sino en UNKNOWN.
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

        cleanup_state = "CONSERVED_FOR_AUDIT"
        if clean_verified and verdict == "PASS":
            actions = []
            for fname, f_ident in ((rd_name, rd_ident), (wr_name, wr_ident)):
                st_f = os.lstat(fname, dir_fd=fd_run)
                if stat.S_ISREG(st_f.st_mode) and (
                    int(st_f.st_dev),
                    int(st_f.st_ino),
                ) == f_ident:
                    os.unlink(fname, dir_fd=fd_run)
                    actions.append(f"UNLINK_OK:{fname}")
            st_rl = os.lstat(run_name, dir_fd=fd_base)
            if (int(st_rl.st_dev), int(st_rl.st_ino)) == run_ident:
                os.rmdir(run_name, dir_fd=fd_base)
                actions.append(f"RMDIR_OK:{run_name}")
            cleanup_state = actions

        return {
            "location_label": label,
            "run_subdir": run_name,
            "status": verdict,
            "reason": verdict_reason,
            "stage_a_positive_control": stage_a,
            "stage_b_post_close_gate": stage_b,
            "cleanup": cleanup_state,
        }
    except Exception as exc:
        return {
            "location_label": label,
            "run_subdir": run_name,
            "status": "UNKNOWN",
            "reason": f"Excepción durante observación ({type(exc).__name__}): {exc}",
            "cleanup": "CONSERVED_ON_EXCEPTION",
        }
    finally:
        if fd_run is not None:
            try:
                os.close(fd_run)
            except OSError:
                pass
        os.close(fd_base)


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
        help="Ruta absoluta de carpeta dedicada vacía en almacenamiento privado Termux.",
    )
    p.add_argument(
        "--dir-compartido",
        default=None,
        help="Ruta absoluta de carpeta dedicada vacía en almacenamiento compartido Android.",
    )
    p.add_argument(
        "--json-out",
        default=None,
        help="Ruta opcional de archivo nuevo (O_CREAT|O_EXCL) donde guardar el JSON.",
    )
    p.add_argument(
        "--limpiar-propios-verificados",
        action="store_true",
        help="Limpia únicamente los archivos sintéticos propios verificados por inodo.",
    )
    return p


def _write_json_exclusive(out_path, payload):
    data = (json.dumps(payload, indent=2, ensure_ascii=False) + "\n").encode("utf-8")
    flags = os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW | getattr(os, "O_CLOEXEC", 0)
    fd = os.open(out_path, flags, 0o600)
    try:
        mv = memoryview(data)
        off = 0
        while off < len(mv):
            off += os.write(fd, mv[off:])
        os.fsync(fd)
    finally:
        os.close(fd)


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
                    "reason": "Indique --dir-privado y/o --dir-compartido dedicado.",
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
        "locations": {},
    }

    if args.dir_privado:
        report["locations"]["termux_privado"] = _run_pc03_on_location(
            "termux_privado",
            args.dir_privado,
            args.limpiar_propios_verificados,
        )
    else:
        report["locations"]["termux_privado"] = {"status": "NOT_EXECUTED"}

    if args.dir_compartido:
        report["locations"]["android_compartido"] = _run_pc03_on_location(
            "android_compartido",
            args.dir_compartido,
            args.limpiar_propios_verificados,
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
