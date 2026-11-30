#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Sonda independiente PC-01 — Evaluación de renameat2(RENAME_NOREPLACE) en Android/Termux.

Propósito:
- Evaluar en un directorio temporal aislado (privado de Termux y/o compartido
  de Android `/storage/emulated/0/<carpeta_dedicada>`) la disponibilidad real y
  semántica de `renameat2(..., RENAME_NOREPLACE)` anclado a `dir_fd`.
- Comprobar: (1) resolución del símbolo en Bionic/libc (`aarch64`), (2) metadatos
  `fstat` del directorio padre (`st_uid`, permisos `0o022`), (3) publicación cuando
  el destino no existe, (4) rechazo `EEXIST` cuando el destino existe, (5) ausencia
  total de sobrescritura del destino existente y (6) adjunción atómica entre dos
  `dir_fd` (`stage -> subdirectorio`).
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
PROBE_VERSION = "1.0.0"

RENAME_NOREPLACE = 1
NR_RENAMEAT2_BY_ARCH = {
    "aarch64": 276,
    "arm64": 276,
    "x86_64": 316,
}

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
        "has_termux_prefix": bool(
            "com.termux" in os.environ.get("PREFIX", "")
        ),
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
            "Validar que cada ruta de prueba sea una carpeta dedicada y aislada "
            "(nunca raíz de HOME, raíz de /storage/emulated/0, carpetas personales ni del proyecto).",
            "Abrir el directorio base con O_RDONLY|O_DIRECTORY|O_NOFOLLOW y registrar fstat.",
            "Crear subdirectorio único pc01_run_<utc>_<pid> con mkdir(..., dir_fd=...).",
            "Crear directorios sintéticos prov_dir y rival_dir con marcadores de 24 bytes.",
            "Invocar renameat2(fd_run, 'prov_dir', fd_run, 'final_dir', RENAME_NOREPLACE) "
            "cuando 'final_dir' no existe.",
            "Invocar renameat2(fd_run, 'rival_dir', fd_run, 'final_dir', RENAME_NOREPLACE) "
            "cuando 'final_dir' ya existe y verificar EEXIST e integridad intacta.",
            "Invocar renameat2 entre dos dir_fd (stage_sub -> final_dir/sub_anclado).",
            "Conservar artefactos sintéticos por defecto o limpiar sólo inodos propios "
            "verificados si se pasa --limpiar-propios-verificados.",
        ],
    }


def _validate_isolated_target_dir(raw_path):
    """Rechaza rutas del repositorio, raíces de usuario o carpetas personales."""
    if not raw_path or not raw_path.strip():
        return False, "ruta vacía"
    norm = os.path.normpath(raw_path)
    if not os.path.isabs(norm):
        return False, "se exige ruta absoluta explícita para evitar ambigüedad de cwd"

    try:
        st_l = os.lstat(norm)
    except OSError as exc:
        return False, f"el directorio dedicado debe existir previamente ({exc})"

    if stat.S_ISLNK(st_l.st_mode):
        return False, "la ruta indicada es un enlace simbólico (rechazado)"
    if not stat.S_ISDIR(st_l.st_mode):
        return False, "la ruta indicada no es un directorio"

    real_target = os.path.realpath(norm)
    script_repo = os.path.realpath(
        os.path.join(os.path.dirname(__file__), "..", "..")
    )
    if real_target == script_repo or real_target.startswith(script_repo + os.sep):
        return False, "prohibido usar rutas dentro del árbol del repositorio"

    home_real = os.path.realpath(os.path.expanduser("~"))
    prefix_real = os.path.realpath(os.environ.get("PREFIX", "/nonexistent_prefix"))
    forbidden_exact = {
        "/",
        "/sdcard",
        "/storage",
        "/storage/emulated",
        "/storage/emulated/0",
        home_real,
        prefix_real,
    }
    if real_target in forbidden_exact or norm in forbidden_exact:
        return (
            False,
            "prohibido usar directamente la raíz de HOME, PREFIX o /storage/emulated/0; "
            "cree primero una subcarpeta vacía dedicada (ej. ~/fase0_pc01_test)",
        )

    parts_lower = [p.lower() for p in real_target.split(os.sep) if p]
    if parts_lower and parts_lower[-1] in FORBIDDEN_BASENAMES:
        return False, f"nombre final de carpeta reservado o personal no permitido: {parts_lower[-1]}"
    for seg in parts_lower:
        if seg in {
            "dcim",
            "music",
            "whatsapp",
            "telegram",
            "proyecto sdv-sdi_sgm",
            "etapa_6g1_correccion_lectura_segura",
        }:
            return False, f"prohibido operar dentro de carpeta protegida: {seg}"

    return True, real_target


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


def _write_exclusive_marker(dir_fd, name, payload_bytes, ledger):
    flags = os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW | getattr(os, "O_CLOEXEC", 0)
    fd = os.open(name, flags, 0o600, dir_fd=dir_fd)
    try:
        st = os.fstat(fd)
        mv = memoryview(payload_bytes)
        written = 0
        while written < len(mv):
            n = os.write(fd, mv[written:])
            if n <= 0:
                raise OSError(errno.EIO, "escritura corta cero en marcador")
            written += n
        os.fsync(fd)
    finally:
        os.close(fd)
    ledger.append({"kind": "file", "parent_fd_role": name, "dev": int(st.st_dev), "ino": int(st.st_ino)})
    return int(st.st_dev), int(st.st_ino), hashlib.sha256(payload_bytes).hexdigest()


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


def _conservative_cleanup_run_dir(fd_base, run_name, fd_run, expected_tree):
    """
    Elimina exclusivamente los archivos y subdirectorios sintéticos creados en
    esta corrida si y sólo si su (st_dev, st_ino) actual coincide con el
    registrado en el momento de su creación exclusiva. Cero uso de rmtree.
    """
    log_actions = []
    # Orden hojas -> raíz
    for rel_dir, files_in_dir, dir_ident in expected_tree:
        fd_sub = fd_run if rel_dir == "." else os.open(
            rel_dir,
            os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW | getattr(os, "O_CLOEXEC", 0),
            dir_fd=fd_run,
        )
        try:
            st_d = os.fstat(fd_sub)
            if (int(st_d.st_dev), int(st_d.st_ino)) != dir_ident:
                log_actions.append(f"SKIP_DIR_MISMATCH:{rel_dir}")
                continue
            for fname, f_ident in files_in_dir:
                try:
                    st_f = os.lstat(fname, dir_fd=fd_sub)
                except FileNotFoundError:
                    continue
                if not stat.S_ISREG(st_f.st_mode) or (
                    int(st_f.st_dev),
                    int(st_f.st_ino),
                ) != f_ident:
                    log_actions.append(f"SKIP_FILE_MISMATCH:{rel_dir}/{fname}")
                    continue
                os.unlink(fname, dir_fd=fd_sub)
                log_actions.append(f"UNLINK_OK:{rel_dir}/{fname}")
        finally:
            if fd_sub != fd_run:
                os.close(fd_sub)

        if rel_dir != ".":
            st_sub_l = os.lstat(rel_dir, dir_fd=fd_run)
            if stat.S_ISDIR(st_sub_l.st_mode) and (
                int(st_sub_l.st_dev),
                int(st_sub_l.st_ino),
            ) == dir_ident:
                os.rmdir(rel_dir, dir_fd=fd_run)
                log_actions.append(f"RMDIR_OK:{rel_dir}")

    st_run_l = os.lstat(run_name, dir_fd=fd_base)
    st_run_f = os.fstat(fd_run)
    if (int(st_run_l.st_dev), int(st_run_l.st_ino)) == (
        int(st_run_f.st_dev),
        int(st_run_f.st_ino),
    ):
        os.rmdir(run_name, dir_fd=fd_base)
        log_actions.append(f"RMDIR_RUN_OK:{run_name}")
    return log_actions


def _run_probe_on_location(label, raw_dir, renameat2_fn, clean_verified):
    ok_path, validated_or_msg = _validate_isolated_target_dir(raw_dir)
    if not ok_path:
        return {
            "location_label": label,
            "status": "FAIL",
            "reason": f"Ruta rechazada por guarda de seguridad: {validated_or_msg}",
        }

    dir_flags = os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW | getattr(os, "O_CLOEXEC", 0)
    run_name = f"pc01_run_{time.strftime('%Y%m%dT%H%M%SZ', time.gmtime())}_{os.getpid()}"
    ledger = []
    checks = {}

    fd_base = os.open(validated_or_msg, dir_flags)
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

        os.mkdir(run_name, 0o700, dir_fd=fd_base)
        fd_run = os.open(run_name, dir_flags, dir_fd=fd_base)
        st_run = os.fstat(fd_run)
        run_ident = (int(st_run.st_dev), int(st_run.st_ino))

        # 1. Crear prov_dir y marcador original
        os.mkdir("prov_dir", 0o700, dir_fd=fd_run)
        fd_prov = os.open("prov_dir", dir_flags, dir_fd=fd_run)
        try:
            st_prov = os.fstat(fd_prov)
            prov_ident = (int(st_prov.st_dev), int(st_prov.st_ino))
            orig_dev, orig_ino, orig_sha = _write_exclusive_marker(
                fd_prov, "marcador.txt", b"PC01_ORIGINAL_PAYLOAD\n", ledger
            )
        finally:
            os.close(fd_prov)

        # 2. Publicar prov_dir -> final_dir (destino NO existe)
        rc_pub, err_pub = renameat2_fn(
            fd_run, b"prov_dir", fd_run, b"final_dir", RENAME_NOREPLACE
        )
        if rc_pub != 0:
            err_name = errno.errorcode.get(err_pub, str(err_pub))
            verdict = "FAIL" if err_pub in (errno.ENOSYS, errno.EINVAL, errno.EPERM, errno.EACCES) else "UNKNOWN"
            checks["publish_nonexistent_dest"] = {
                "status": verdict,
                "rc": rc_pub,
                "errno": err_pub,
                "errno_name": err_name,
            }
            return {
                "location_label": label,
                "run_subdir": run_name,
                "status": verdict,
                "checks": checks,
                "cleanup": "CONSERVED_ON_FAILURE",
            }

        # Verificar ausencia de prov_dir y presencia/identidad de final_dir
        prov_gone = False
        try:
            os.lstat("prov_dir", dir_fd=fd_run)
        except FileNotFoundError:
            prov_gone = True

        fd_final = os.open("final_dir", dir_flags, dir_fd=fd_run)
        try:
            st_final = os.fstat(fd_final)
            final_ident = (int(st_final.st_dev), int(st_final.st_ino))
            marker_after_pub, m_err = _read_verified_marker(fd_final, "marcador.txt")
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

            # 3. Colisión contra destino existente: rival_dir -> final_dir
            os.mkdir("rival_dir", 0o700, dir_fd=fd_run)
            fd_rival = os.open("rival_dir", dir_flags, dir_fd=fd_run)
            try:
                st_rival = os.fstat(fd_rival)
                rival_ident = (int(st_rival.st_dev), int(st_rival.st_ino))
                riv_dev, riv_ino, _ = _write_exclusive_marker(
                    fd_rival, "marcador.txt", b"PC01_RIVAL_DO_NOT_OVERWRITE\n", ledger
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

            # 4. Adjunción atómica entre dos dir_fd: stage_sub -> final_dir/sub_anclado
            os.mkdir("stage_sub", 0o700, dir_fd=fd_run)
            fd_stage = os.open("stage_sub", dir_flags, dir_fd=fd_run)
            try:
                sub_f_dev, sub_f_ino, sub_sha = _write_exclusive_marker(
                    fd_stage, "item.bin", b"\x89PNG\r\n\x1a\nSYNTH_STAGE", ledger
                )
            finally:
                os.close(fd_stage)

            rc_sub, err_sub = renameat2_fn(
                fd_run, b"stage_sub", fd_final, b"sub_anclado", RENAME_NOREPLACE
            )
            sub_ident = None
            sub_ok = False
            if rc_sub == 0:
                fd_sub_fin = os.open("sub_anclado", dir_flags, dir_fd=fd_final)
                try:
                    st_sf = os.fstat(fd_sub_fin)
                    sub_ident = (int(st_sf.st_dev), int(st_sf.st_ino))
                    item_obs, item_err = _read_verified_marker(fd_sub_fin, "item.bin")
                    sub_ok = item_err is None and item_obs["sha256"] == sub_sha
                finally:
                    os.close(fd_sub_fin)

            checks["cross_dirfd_atomic_attach"] = {
                "status": "PASS" if (rc_sub == 0 and sub_ok) else "FAIL",
                "rc": rc_sub,
                "errno": err_sub,
                "errno_name": errno.errorcode.get(err_sub, str(err_sub)) if rc_sub != 0 else "OK",
            }
        finally:
            os.close(fd_final)

        statuses = [c["status"] for c in checks.values() if "status" in c]
        if "FAIL" in statuses:
            overall = "FAIL"
        elif "UNKNOWN" in statuses:
            overall = "UNKNOWN"
        else:
            overall = "PASS"

        cleanup_summary = "CONSERVED_FOR_AUDIT"
        if clean_verified and overall == "PASS" and sub_ident is not None:
            expected_tree = [
                ("final_dir/sub_anclado", [("item.bin", (sub_f_dev, sub_f_ino))], sub_ident),
                ("final_dir", [("marcador.txt", (orig_dev, orig_ino))], final_ident),
                ("rival_dir", [("marcador.txt", (riv_dev, riv_ino))], rival_ident),
                (".", [], run_ident),
            ]
            cleanup_summary = _conservative_cleanup_run_dir(
                fd_base, run_name, fd_run, expected_tree
            )

        return {
            "location_label": label,
            "run_subdir": run_name,
            "status": overall,
            "checks": checks,
            "cleanup": cleanup_summary,
        }
    except Exception as exc:
        return {
            "location_label": label,
            "run_subdir": run_name,
            "status": "UNKNOWN",
            "error": f"{type(exc).__name__}: {exc}",
            "checks": checks,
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
        help="Ruta opcional de archivo nuevo (O_CREAT|O_EXCL) donde guardar el JSON de salida.",
    )
    p.add_argument(
        "--limpiar-propios-verificados",
        action="store_true",
        help="Limpia únicamente los inodos sintéticos creados y verificados en esta corrida.",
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
        plan = build_plan_description()
        print(json.dumps(plan, indent=2, ensure_ascii=False))
        return 0

    if not args.dir_privado and not args.dir_compartido:
        err_out = {
            "probe_id": PROBE_ID,
            "status": "NOT_EXECUTED",
            "reason": (
                "Debe indicar al menos --dir-privado o --dir-compartido con una carpeta "
                "aislada dedicada creada para Fase 0."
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
                args.limpiar_propios_verificados,
            )
        else:
            report["locations"]["termux_privado"] = {"status": "NOT_EXECUTED"}

        if args.dir_compartido:
            report["locations"]["android_compartido"] = _run_probe_on_location(
                "android_compartido",
                args.dir_compartido,
                renameat2_fn,
                args.limpiar_propios_verificados,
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
