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
- Valida los directorios destino recorriendo desde `/` cada componente con `dir_fd`,
  `os.lstat` y `os.open(O_DIRECTORY | O_NOFOLLOW)` y comprobando que estén vacíos.
- Cero borrado automático (`MANUAL_ONLY_CONSERVED_FOR_INSPECTION`).
- Sin ejecución automática al importar (`--plan` devuelve `NOT_EXECUTED`).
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

PROBE_ID = "PC-02"
PROBE_NAME = "soundfile_wav_flac_b1_vs_b2"
PROBE_VERSION = "1.2.1"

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
    """Error determinista levantado al volver de C cuando la vista B1 registró fallo."""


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
            "Evaluar de forma independiente B1 (PreadVirtualIO sobre SF_VIRTUAL_IO) y "
            "B2 (ReopenVerifiedFD sobre sf_open_fd closefd=False) con WAV y FLAC "
            "sintéticos frente a una referencia PCM independiente de ambas alternativas."
        ),
        "operations_if_authorized": [
            "Abrir '/' como descriptor de directorio y recorrer componente a componente "
            "(lstat + open O_DIRECTORY|O_NOFOLLOW + comparación lstat/fstat) toda la raíz "
            "permitida ($HOME o /storage/emulated/0) y la subruta fase0_..., comprobando "
            "que el directorio destino esté vacío antes de crear objetos.",
            "Importar numpy y soundfile registrando versiones exactas (incl. libsndfile).",
            "Crear subdirectorio pc02_run_<utc>_<pid> y los archivos sintetico_pc02.wav y "
            "sintetico_pc02.flac registrando cada objeto inmediatamente al crearlo.",
            "Construir y verificar la referencia PCM por vía independiente de B1 y B2.",
            "Ejecutar B1 y B2 bajo límites de excepción Exception independientes (incluyendo "
            "verificación final y cierre, sin compartir descriptores ni estado mutable y "
            "preservando KeyboardInterrupt/SystemExit).",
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
    """Ancla de entrada anclada a dir_fd con propietario único y 5 estados."""

    def __init__(self, dir_fd, filename):
        self.dir_fd = int(dir_fd)
        self.filename = filename
        self.fd = None
        self.state = ST_NOT_ENTERED
        self.stamp0 = None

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
        try:
            os.close(fd_to_close)
            self.state = ST_CLOSED_CONFIRMED
        except OSError:
            self.state = ST_CLOSE_ATTEMPTED_UNCONFIRMED
        return self.state


class _PreadVirtualState:
    """Estado interno aislado de una vista B1 PreadVirtualIO."""

    def __init__(self, fd_anchor, locked_size, max_pread_slice=65536):
        self.fd_anchor = int(fd_anchor)
        self.locked_size = int(locked_size)
        self.max_pread_slice = max(64, int(max_pread_slice))
        self.pos = 0
        self.closed = False
        self.faulted = False
        self.interrupted = False
        self.sticky_error = None
        self.partial_loop_iterations = 0
        self.read_calls = 0
        self.seek_calls = 0

    def record_exc(self, where, exc):
        if isinstance(exc, KeyboardInterrupt):
            self.interrupted = True
        elif self.sticky_error is None:
            self.sticky_error = (where, type(exc).__name__, str(exc))
        self.faulted = True


class B1PreadVirtualReader:
    """
    Implementación B1 sobre SF_VIRTUAL_IO (libsndfile vía CFFI).
    Ninguna excepción Python puede escapar por los callbacks hacia C.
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
        self.vstate = _PreadVirtualState(fd_anchor, locked_size, max_pread_slice)

    def _check_post_c_call(self, context_op):
        if self.vstate.interrupted:
            raise KeyboardInterrupt()
        if self.vstate.sticky_error is not None:
            raise LecturaVirtualFallida6G1(
                f"{context_op}: sticky_error={self.vstate.sticky_error}"
            )

    def open(self):
        ffi = self._ffi
        snd = self._snd
        vs = self.vstate

        @ffi.callback("sf_count_t(void *)")
        def _cb_get_filelen(_ud):
            try:
                if vs.closed or vs.faulted or vs.locked_size < 0:
                    return -1
                return vs.locked_size
            except BaseException as exc:
                vs.record_exc("get_filelen", exc)
                return -1

        @ffi.callback("sf_count_t(sf_count_t, int, void *)")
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
                    vs.sticky_error = ("seek", "EINVAL", f"whence inválido: {w}")
                    vs.faulted = True
                    return -1
                if target < 0 or target > vs.locked_size:
                    vs.sticky_error = (
                        "seek",
                        "EINVAL",
                        f"target={target} fuera de [0, {vs.locked_size}]",
                    )
                    vs.faulted = True
                    return -1
                vs.pos = target
                return vs.pos
            except BaseException as exc:
                vs.record_exc("seek", exc)
                return -1

        @ffi.callback("sf_count_t(void *, sf_count_t, void *)")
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
                        vs.sticky_error = (
                            "read",
                            "TRUNCATED_BEFORE_LOCKED_SIZE",
                            f"EOF prematuro en offset={vs.pos + done} < locked_size={vs.locked_size}",
                        )
                        vs.faulted = True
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

        @ffi.callback("sf_count_t(const void *, sf_count_t, void *)")
        def _cb_write(_ptr, _count, _ud):
            try:
                vs.sticky_error = ("write", "EPERM", "escritura prohibida en vista B1")
                vs.faulted = True
                return 0
            except BaseException as exc:
                vs.record_exc("write", exc)
                return 0

        @ffi.callback("sf_count_t(void *)")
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

    def close(self):
        if self.lifecycle_state in (
            ST_CLOSED_CONFIRMED,
            ST_CLOSE_ATTEMPTED_UNCONFIRMED,
            ST_CLOSE_DISPATCHED,
        ):
            return self.lifecycle_state
        if self.lifecycle_state == ST_NOT_ENTERED or self._sndfile is None:
            self.vstate.closed = True
            self.vstate.fd_anchor = -1
            self._vio = None
            self._callbacks = None
            self._userdata = None
            self._sfinfo = None
            return self.lifecycle_state

        self.lifecycle_state = ST_CLOSE_DISPATCHED
        snd_ptr = self._sndfile
        self._sndfile = None
        try:
            rc = int(self._snd.sf_close(snd_ptr))
        except Exception:
            self.vstate.closed = True
            self.vstate.fd_anchor = -1
            self._vio = None
            self._callbacks = None
            self._userdata = None
            self.lifecycle_state = ST_CLOSE_ATTEMPTED_UNCONFIRMED
            return self.lifecycle_state

        self.vstate.closed = True
        self.vstate.fd_anchor = -1
        self._vio = None
        self._callbacks = None
        self._userdata = None
        if rc == 0 and not self.vstate.interrupted:
            self.lifecycle_state = ST_CLOSED_CONFIRMED
        else:
            self.lifecycle_state = ST_CLOSE_ATTEMPTED_UNCONFIRMED
        return self.lifecycle_state


class B2ReopenVerifiedReader:
    """
    Implementación B2: nueva descripción del kernel os.open(..., dir_fd=...)
    verificada contra InputAnchor vivo + sf.SoundFile(fd_r, closefd=False).
    """

    def __init__(self, sf_mod, anchor):
        self._sf = sf_mod
        self._anchor = anchor
        self.fd_r = None
        self.sf_obj = None
        self.lifecycle_state = ST_NOT_ENTERED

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
        try:
            st_r = os.fstat(fd_r)
            if not stat.S_ISREG(st_r.st_mode):
                raise RuntimeError("fd_r no es archivo regular")
            if (int(st_r.st_dev), int(st_r.st_ino)) != (
                self._anchor.stamp0["st_dev"],
                self._anchor.stamp0["st_ino"],
            ):
                raise RuntimeError(
                    "identidad (st_dev, st_ino) de fd_r no coincide con InputAnchor"
                )
            sf_obj = self._sf.SoundFile(fd_r, mode="r", closefd=False)
        except BaseException:
            try:
                os.close(fd_r)
            except OSError:
                pass
            raise
        self.fd_r = fd_r
        self.sf_obj = sf_obj
        self.lifecycle_state = ST_OPEN_OWNED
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
        if self.lifecycle_state in (
            ST_CLOSED_CONFIRMED,
            ST_CLOSE_ATTEMPTED_UNCONFIRMED,
            ST_CLOSE_DISPATCHED,
        ):
            return self.lifecycle_state
        if self.lifecycle_state == ST_NOT_ENTERED:
            return self.lifecycle_state

        self.lifecycle_state = ST_CLOSE_DISPATCHED
        sf_obj = self.sf_obj
        fd_r = self.fd_r
        self.sf_obj = None
        self.fd_r = None
        try:
            sf_obj.close()
        except Exception:
            self.lifecycle_state = ST_CLOSE_ATTEMPTED_UNCONFIRMED
            return self.lifecycle_state
        try:
            os.close(fd_r)
            self.lifecycle_state = ST_CLOSED_CONFIRMED
        except OSError:
            self.lifecycle_state = ST_CLOSE_ATTEMPTED_UNCONFIRMED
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


def _safe_close_handle(handle, label, close_errors):
    if handle is None:
        return ST_NOT_ENTERED
    try:
        st = handle.close()
    except Exception as exc:
        close_errors.append(f"close({label}): {type(exc).__name__}: {exc}")
        return ST_CLOSE_ATTEMPTED_UNCONFIRMED
    if st not in (ST_CLOSED_CONFIRMED, ST_NOT_ENTERED):
        close_errors.append(f"close({label}): estado={st}")
    return st


def _safe_verify_final_anchor(anchor, verify_errors):
    if anchor is None:
        return False, "anchor_not_initialized"
    try:
        ok, msg = anchor.verify_final()
    except Exception as exc:
        msg = f"verify_final: {type(exc).__name__}: {exc}"
        verify_errors.append(msg)
        return False, msg
    if not ok:
        verify_errors.append(f"verify_final: {msg}")
    return ok, msg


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
    unwinding_signal = True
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
        unwinding_signal = False
    except Exception as exc_unexp:
        unwinding_signal = False
        if failure_cat is None:
            failure_cat = "unexpected_body_exception"
            failure_detail = f"{type(exc_unexp).__name__}: {exc_unexp}"
    finally:
        # Cierre protegido de todos los recursos adquiridos (incluyendo fallos de construcción o señales)
        c1 = _safe_close_handle(r1, "b1_r1", close_errors)
        c2 = _safe_close_handle(r2, "b1_r2", close_errors)
        ct = _safe_close_handle(rt, "b1_rt_trunc", close_errors)
        if anchor_sealed and not unwinding_signal:
            fin_ok, fin_msg = _safe_verify_final_anchor(anchor, verify_errors)
        ca = _safe_close_handle(anchor, "b1_anchor", close_errors)
        if anchor_sealed and ca != ST_CLOSED_CONFIRMED and not any(
            "close(b1_anchor)" in err_item for err_item in close_errors
        ):
            close_errors.append(
                f"close(b1_anchor): se esperaba CLOSED_CONFIRMED, obtenido {ca}"
            )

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
    unwinding_signal = True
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
        unwinding_signal = False
    except Exception as exc_unexp:
        unwinding_signal = False
        if failure_cat is None:
            failure_cat = "unexpected_body_exception"
            failure_detail = f"{type(exc_unexp).__name__}: {exc_unexp}"
    finally:
        # Cierre protegido de todos los recursos adquiridos (incluyendo fallos de construcción o señales)
        cq1 = _safe_close_handle(q1, "b2_q1", close_errors)
        cq2 = _safe_close_handle(q2, "b2_q2", close_errors)
        if anchor_sealed and not unwinding_signal:
            fin_ok, fin_msg = _safe_verify_final_anchor(anchor, verify_errors)
        ca = _safe_close_handle(anchor, "b2_anchor", close_errors)
        if anchor_sealed and ca != ST_CLOSED_CONFIRMED and not any(
            "close(b2_anchor)" in err_item for err_item in close_errors
        ):
            close_errors.append(
                f"close(b2_anchor): se esperaba CLOSED_CONFIRMED, obtenido {ca}"
            )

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
            "generated_artifacts": artifacts,
            "cleanup_policy": "MANUAL_ONLY_CONSERVED_FOR_INSPECTION",
        }
    except Exception as exc:
        return {
            "location_label": label,
            "run_dir_path": run_full_path,
            "status": "UNKNOWN",
            "error": f"{type(exc).__name__}: {exc}",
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
            _write_json_exclusive(args.json_out, rep)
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

    if args.json_out:
        _write_json_exclusive(args.json_out, report)
    print(json.dumps(report, indent=2, ensure_ascii=False))
    return 0 if report["status"] == "PASS" else 1


if __name__ == "__main__":
    sys.exit(main())
