#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Sonda independiente PC-01 — Evaluación de renameat2(RENAME_NOREPLACE) en Android/Termux.

Propósito:
- Evaluar en un directorio aislado, permitido y previamente vacío (privado de Termux
  bajo `$HOME/fase0_...` y/o compartido de Android bajo `/storage/emulated/0/fase0_...`)
  la disponibilidad real y semántica de `renameat2(..., RENAME_NOREPLACE)` anclado a `dir_fd`.
- Comprobar: (1) resolución del símbolo en Bionic/libc (`aarch64`), (2) metadatos
  `fstat` del directorio padre (`st_uid`, permisos `0o022`), (3) publicación cuando
  el destino no existe, (4) rechazo `EEXIST` cuando el destino existe, (5) ausencia
  total de sobrescritura del destino existente y (6) adjunción atómica entre dos
  `dir_fd` (`stage -> subdirectorio`).
- Conserva íntegramente todos los archivos y directorios sintéticos generados e
  informa sus rutas e identidades `(st_dev, st_ino)` (cero borrado automático;
  la limpieza posterior de Fase 0 es estrictamente manual bajo decisión del usuario).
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
PROBE_VERSION = "1.1.0"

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
            "Validar sin seguir enlaces simbólicos que cada directorio destino sea ruta "
            "absoluta canónica, directorio real dentro de una ubicación expresamente "
            "permitida ($HOME/fase0_... o /storage/emulated/0/fase0_...) y esté vacío.",
            "Abrir el directorio validado con O_RDONLY|O_DIRECTORY|O_NOFOLLOW y registrar fstat.",
            "Crear subdirectorio único pc01_run_<utc>_<pid> con mkdir(..., dir_fd=...).",
            "Crear directorios sintéticos prov_dir y rival_dir con marcadores exclusivos.",
            "Invocar renameat2(fd_run, 'prov_dir', fd_run, 'final_dir', RENAME_NOREPLACE) "
            "cuando 'final_dir' no existe.",
            "Invocar renameat2(fd_run, 'rival_dir', fd_run, 'final_dir', RENAME_NOREPLACE) "
            "cuando 'final_dir' ya existe y verificar EEXIST e integridad intacta.",
            "Invocar renameat2 entre dos dir_fd (stage_sub -> final_dir/sub_anclado).",
            "Conservar todos los archivos sintéticos creados e informar sus rutas e "
            "identidades (st_dev, st_ino) sin ejecutar ningún borrado automático.",
        ],
    }


def _protected_inodes_nofollow():
    inodes = set()
    candidates = [".", os.path.dirname(__file__) or "."]
    for c in candidates:
        try:
            st = os.lstat(c)
            inodes.add((int(st.st_dev), int(st.st_ino)))
        except OSError:
            pass
    return inodes


def _validate_and_open_isolated_empty_dir(raw_path, expected_domain):
    """
    Valida y abre un directorio destino aislado cumpliendo H3:
    - Ruta absoluta canónica (sin '.', '..' ni segmentos vacíos).
    - Ubicación expresamente permitida:
        * termux_privado: $HOME/fase0_<...>
        * android_compartido: /storage/emulated/0/fase0_<...>
    - Recorrido componente a componente con O_RDONLY|O_DIRECTORY|O_NOFOLLOW y lstat
      sin seguir enlaces simbólicos en ningún tramo.
    - Comprobación demostrada de que el directorio destino está vacío antes de crear archivos.
    Devuelve (True, (fd_target, canonical_path)) o (False, motivo).
    """
    if not isinstance(raw_path, str) or not raw_path or raw_path.strip() != raw_path:
        return False, "ruta vacía o con espacios extremos"
    if not raw_path.startswith("/"):
        return False, "se exige ruta absoluta explícita"

    cleaned = raw_path[:-1] if (len(raw_path) > 1 and raw_path.endswith("/")) else raw_path
    if "//" in cleaned or os.path.normpath(cleaned) != cleaned:
        return False, "se exige ruta canónica normalizada sin '.', '..' ni barras duplicadas"

    dir_flags = os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW | getattr(os, "O_CLOEXEC", 0)
    protected_inos = _protected_inodes_nofollow()

    if expected_domain == "termux_privado":
        home_raw = os.environ.get("HOME", "")
        if not home_raw or not home_raw.startswith("/"):
            return False, "variable HOME ausente o no absoluta para validar ubicación privada"
        allowed_root = home_raw[:-1] if (len(home_raw) > 1 and home_raw.endswith("/")) else home_raw
        if os.path.normpath(allowed_root) != allowed_root or allowed_root == "/":
            return False, "raíz HOME inválida o no canónica"
        try:
            st_root_l = os.lstat(allowed_root)
        except OSError as exc:
            return False, f"no se pudo verificar HOME con lstat ({exc})"
        if stat.S_ISLNK(st_root_l.st_mode) or not stat.S_ISDIR(st_root_l.st_mode):
            return False, "HOME no es un directorio real (enlace simbólico o tipo inválido)"
    elif expected_domain == "android_compartido":
        allowed_root = "/storage/emulated/0"
        for anc in ("/storage", "/storage/emulated", "/storage/emulated/0"):
            try:
                st_anc = os.lstat(anc)
            except OSError as exc:
                return False, f"no se pudo verificar ancestro {anc} sin seguir symlinks ({exc})"
            if stat.S_ISLNK(st_anc.st_mode) or not stat.S_ISDIR(st_anc.st_mode):
                return False, f"ancestro {anc} es enlace simbólico o no es directorio real"
        st_root_l = st_anc
    else:
        return False, f"dominio de almacenamiento desconocido: {expected_domain}"

    if not cleaned.startswith(allowed_root + "/"):
        return (
            False,
            f"la ruta no está dentro de la ubicación expresamente permitida ({allowed_root}/fase0_...)",
        )

    rel_sub = cleaned[len(allowed_root) + 1 :]
    rel_parts = rel_sub.split("/")
    if not rel_parts or not rel_parts[0].lower().startswith("fase0_"):
        return (
            False,
            f"el primer subdirectorio bajo {allowed_root} debe comenzar por 'fase0_' "
            "(ubicación dedicada de Fase 0 obligatoria)",
        )

    for seg in rel_parts:
        if seg.lower() in FORBIDDEN_SEGMENTS:
            return False, f"segmento de ruta prohibido o reservado: {seg}"

    try:
        cur_fd = os.open(allowed_root, dir_flags)
    except OSError as exc:
        return False, f"no se pudo abrir raíz permitida con O_NOFOLLOW ({exc})"

    try:
        st_cur_f = os.fstat(cur_fd)
        if (int(st_cur_f.st_dev), int(st_cur_f.st_ino)) != (
            int(st_root_l.st_dev),
            int(st_root_l.st_ino),
        ):
            os.close(cur_fd)
            return False, "cambio concurrente de identidad en raíz permitida"
        if (int(st_cur_f.st_dev), int(st_cur_f.st_ino)) in protected_inos:
            os.close(cur_fd)
            return False, "raíz coincide con directorio protegido de trabajo/repositorio"

        for comp in rel_parts:
            try:
                st_l = os.lstat(comp, dir_fd=cur_fd)
            except OSError as exc:
                os.close(cur_fd)
                return False, f"componente '{comp}' inaccesible o inexistente ({exc})"
            if stat.S_ISLNK(st_l.st_mode):
                os.close(cur_fd)
                return False, f"enlace simbólico rechazado en componente '{comp}'"
            if not stat.S_ISDIR(st_l.st_mode):
                os.close(cur_fd)
                return False, f"componente '{comp}' no es un directorio real"

            try:
                next_fd = os.open(comp, dir_flags, dir_fd=cur_fd)
            except OSError as exc:
                os.close(cur_fd)
                return False, f"no se pudo abrir '{comp}' con O_NOFOLLOW ({exc})"
            os.close(cur_fd)
            cur_fd = next_fd

            st_f = os.fstat(cur_fd)
            ident_f = (int(st_f.st_dev), int(st_f.st_ino))
            if not stat.S_ISDIR(st_f.st_mode) or ident_f != (
                int(st_l.st_dev),
                int(st_l.st_ino),
            ):
                os.close(cur_fd)
                return False, f"identidad inconsistente al abrir componente '{comp}'"
            if ident_f in protected_inos:
                os.close(cur_fd)
                return False, f"componente '{comp}' coincide con inodo protegido del proyecto"

        # Demostrar que el directorio destino está vacío sin modificar nada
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
                first_entry = next(it, None)
                if first_entry is not None:
                    os.close(cur_fd)
                    return (
                        False,
                        "el directorio destino NO está vacío (se exige directorio vacío)",
                    )
        finally:
            os.close(fd_scan)

        return True, (cur_fd, cleaned)
    except BaseException as exc:
        try:
            os.close(cur_fd)
        except OSError:
            pass
        return False, f"error inesperado validando directorio aislado ({type(exc).__name__}: {exc})"


def _validate_isolated_target_dir(raw_path, expected_domain="termux_privado"):
    """Envoltura de validación H3 que cierra el descriptor si sólo se consulta validez."""
    ok, res = _validate_and_open_isolated_empty_dir(raw_path, expected_domain)
    if not ok:
        return False, res
    fd_t, clean_p = res
    os.close(fd_t)
    return True, clean_p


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


def _write_exclusive_marker(dir_fd, name, payload_bytes):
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
    return (
        int(st.st_dev),
        int(st.st_ino),
        len(payload_bytes),
        hashlib.sha256(payload_bytes).hexdigest(),
    )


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

        os.mkdir(run_name, 0o700, dir_fd=fd_base)
        fd_run = os.open(run_name, dir_flags, dir_fd=fd_base)
        st_run = os.fstat(fd_run)
        artifacts.append(
            {
                "kind": "directory",
                "path": run_full_path,
                "st_dev": int(st_run.st_dev),
                "st_ino": int(st_run.st_ino),
            }
        )

        # 1. Crear prov_dir y marcador original
        os.mkdir("prov_dir", 0o700, dir_fd=fd_run)
        fd_prov = os.open("prov_dir", dir_flags, dir_fd=fd_run)
        try:
            st_prov = os.fstat(fd_prov)
            prov_ident = (int(st_prov.st_dev), int(st_prov.st_ino))
            orig_dev, orig_ino, orig_sz, orig_sha = _write_exclusive_marker(
                fd_prov, "marcador.txt", b"PC01_ORIGINAL_PAYLOAD\n"
            )
        finally:
            os.close(fd_prov)

        # 2. Publicar prov_dir -> final_dir (destino NO existe)
        rc_pub, err_pub = renameat2_fn(
            fd_run, b"prov_dir", fd_run, b"final_dir", RENAME_NOREPLACE
        )
        if rc_pub != 0:
            artifacts.extend(
                [
                    {
                        "kind": "directory",
                        "path": f"{run_full_path}/prov_dir",
                        "st_dev": prov_ident[0],
                        "st_ino": prov_ident[1],
                    },
                    {
                        "kind": "file",
                        "path": f"{run_full_path}/prov_dir/marcador.txt",
                        "st_dev": orig_dev,
                        "st_ino": orig_ino,
                        "size_bytes": orig_sz,
                    },
                ]
            )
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
            artifacts.extend(
                [
                    {
                        "kind": "directory",
                        "path": f"{run_full_path}/final_dir",
                        "st_dev": final_ident[0],
                        "st_ino": final_ident[1],
                    },
                    {
                        "kind": "file",
                        "path": f"{run_full_path}/final_dir/marcador.txt",
                        "st_dev": orig_dev if marker_after_pub is None else marker_after_pub["dev"],
                        "st_ino": orig_ino if marker_after_pub is None else marker_after_pub["ino"],
                        "size_bytes": orig_sz,
                    },
                ]
            )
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
                riv_dev, riv_ino, riv_sz, _ = _write_exclusive_marker(
                    fd_rival, "marcador.txt", b"PC01_RIVAL_DO_NOT_OVERWRITE\n"
                )
            finally:
                os.close(fd_rival)
            artifacts.extend(
                [
                    {
                        "kind": "directory",
                        "path": f"{run_full_path}/rival_dir",
                        "st_dev": rival_ident[0],
                        "st_ino": rival_ident[1],
                    },
                    {
                        "kind": "file",
                        "path": f"{run_full_path}/rival_dir/marcador.txt",
                        "st_dev": riv_dev,
                        "st_ino": riv_ino,
                        "size_bytes": riv_sz,
                    },
                ]
            )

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
                st_stage = os.fstat(fd_stage)
                stage_ident = (int(st_stage.st_dev), int(st_stage.st_ino))
                sub_f_dev, sub_f_ino, sub_sz, sub_sha = _write_exclusive_marker(
                    fd_stage, "item.bin", b"\x89PNG\r\n\x1a\nSYNTH_STAGE"
                )
            finally:
                os.close(fd_stage)

            rc_sub, err_sub = renameat2_fn(
                fd_run, b"stage_sub", fd_final, b"sub_anclado", RENAME_NOREPLACE
            )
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
                artifacts.extend(
                    [
                        {
                            "kind": "directory",
                            "path": f"{run_full_path}/final_dir/sub_anclado",
                            "st_dev": sub_ident[0],
                            "st_ino": sub_ident[1],
                        },
                        {
                            "kind": "file",
                            "path": f"{run_full_path}/final_dir/sub_anclado/item.bin",
                            "st_dev": sub_f_dev if item_obs is None else item_obs["dev"],
                            "st_ino": sub_f_ino if item_obs is None else item_obs["ino"],
                            "size_bytes": sub_sz,
                        },
                    ]
                )
            else:
                artifacts.extend(
                    [
                        {
                            "kind": "directory",
                            "path": f"{run_full_path}/stage_sub",
                            "st_dev": stage_ident[0],
                            "st_ino": stage_ident[1],
                        },
                        {
                            "kind": "file",
                            "path": f"{run_full_path}/stage_sub/item.bin",
                            "st_dev": sub_f_dev,
                            "st_ino": sub_f_ino,
                            "size_bytes": sub_sz,
                        },
                    ]
                )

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
        "cleanup_policy": "MANUAL_ONLY_NO_AUTOMATIC_DELETION",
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
