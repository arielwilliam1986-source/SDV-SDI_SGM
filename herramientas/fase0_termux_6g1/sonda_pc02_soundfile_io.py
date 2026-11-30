#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Sonda independiente PC-02 — Lectura controlada de audio WAV / FLAC (B1 vs B2).

Propósito:
- Evaluar de forma metodológicamente independiente en Android 16 / HyperOS /
  Termux ARM64 (`aarch64`), sin declarar ganador por anticipado, las dos
  alternativas de lectores con cursores independientes de `6G.1`:
    * B1 — `PreadVirtualIO` (`SF_VIRTUAL_IO` de `libsndfile` sobre `os.pread`).
    * B2 — `ReopenVerifiedFD` (`os.open` independiente + verificación `fstat`
      contra `InputAnchor` vivo + `sf_open_fd(..., closefd=False)`).
- Obtiene la referencia PCM por una vía independiente tanto de B1 como de B2:
    * WAV (`FLOAT`): verdad matemática cuantizada `float32 -> float64` verificada
      contra un parser RIFF/WAVE en Python puro sobre bytes leídos con `os.pread`.
    * FLAC (`PCM_16`): verdad matemática cuantizada `int16 / 32768.0` verificada
      contra cabecera RFC 9639 `STREAMINFO` en Python puro + decodificación en
      memoria `io.BytesIO` independiente de B1 y B2.
- Un fallo en la referencia marca las comparaciones afectadas como `UNKNOWN` sin
  favorecer a ninguna alternativa; un fallo de B1 no impide evaluar B2 y viceversa.
- Conserva todos los archivos sintéticos creados e informa sus rutas e identidades
  `(st_dev, st_ino)` (cero borrado automático; limpieza manual por el usuario).
- Sin ejecución automática al importar (`--plan` devuelve `NOT_EXECUTED`).
"""

import argparse
import errno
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
PROBE_VERSION = "1.1.0"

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
            "Validar sin seguir enlaces simbólicos que --dir-privado / --dir-compartido "
            "sean rutas absolutas canónicas dentro de $HOME/fase0_... o "
            "/storage/emulated/0/fase0_... y estén vacías.",
            "Importar numpy y soundfile registrando versiones exactas (incl. libsndfile).",
            "Crear subdirectorio pc02_run_<utc>_<pid> y dos archivos sintéticos exclusivos "
            "(sintetico_pc02.wav y sintetico_pc02.flac) de 4096 frames estéreo.",
            "Construir y verificar la referencia PCM por vía independiente de B1 y B2 "
            "(parser RIFF/IEEE-754 puro para WAV; STREAMINFO RFC 9639 + BytesIO cruzado "
            "con señal cuantizada exacta para FLAC).",
            "Evaluar B1 de forma aislada (apertura, búsqueda, lectura concurrente con "
            "reensamblado parcial, EOF legítimo, detección no destructiva de truncamiento, "
            "integridad frente a referencia independiente y cierre en 5 estados).",
            "Evaluar B2 de forma aislada e independiente de B1 (apertura con verificación "
            "fstat contra InputAnchor propio, búsqueda, lectura concurrente, EOF legítimo, "
            "integridad frente a referencia independiente y cierre único closefd=False).",
            "Conservar todos los archivos sintéticos e informar rutas e identidades (st_dev, st_ino).",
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
    - Ruta absoluta canónica.
    - Ubicación expresamente permitida ($HOME/fase0_... o /storage/emulated/0/fase0_...).
    - Cero seguimiento de enlaces simbólicos (O_NOFOLLOW + lstat componente a componente).
    - Directorio destino demostrado vacío antes de crear cualquier archivo.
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
            return False, "variable HOME ausente o no absoluta"
        allowed_root = home_raw[:-1] if (len(home_raw) > 1 and home_raw.endswith("/")) else home_raw
        if os.path.normpath(allowed_root) != allowed_root or allowed_root == "/":
            return False, "raíz HOME inválida o no canónica"
        try:
            st_root_l = os.lstat(allowed_root)
        except OSError as exc:
            return False, f"no se pudo verificar HOME con lstat ({exc})"
        if stat.S_ISLNK(st_root_l.st_mode) or not stat.S_ISDIR(st_root_l.st_mode):
            return False, "HOME no es un directorio real"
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
        return False, f"dominio desconocido: {expected_domain}"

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
            return False, "raíz coincide con directorio protegido"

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
                return False, f"componente '{comp}' no es directorio real"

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
                return False, f"componente '{comp}' coincide con inodo protegido"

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
        return False, f"error validando directorio aislado ({type(exc).__name__}: {exc})"


def _validate_isolated_target_dir(raw_path, expected_domain="termux_privado"):
    ok, res = _validate_and_open_isolated_empty_dir(raw_path, expected_domain)
    if not ok:
        return False, res
    fd_t, clean_p = res
    os.close(fd_t)
    return True, clean_p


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
        stamp, raw_bytes, err = _read_bytes_and_stamp_pread(fd)
        if err is not None:
            self.close()
            raise RuntimeError(f"Sello inicial fallido ({err})")
        self.stamp0 = stamp
        return stamp, raw_bytes

    def verify_final(self):
        if self.state != ST_OPEN_OWNED or self.fd is None:
            return False, f"estado inválido en verify_final: {self.state}"
        stamp_fin, _, err = _read_bytes_and_stamp_pread(self.fd)
        if err is not None or stamp_fin != self.stamp0:
            return False, f"cambio en descriptor anclado ({err})"
        st_path = os.lstat(self.filename, dir_fd=self.dir_fd)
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
        self._sf = sf_mod
        self._np = np_mod
        self._ffi = sf_mod._ffi
        self._snd = sf_mod._snd
        self.vstate = _PreadVirtualState(fd_anchor, locked_size, max_pread_slice)
        self.lifecycle_state = ST_NOT_ENTERED
        self._sndfile = None
        self._sfinfo = None
        self._vio = None
        self._callbacks = None
        self._userdata = None
        self.channels = 0
        self.samplerate = 0
        self.frames = 0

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
            return self.lifecycle_state

        self.lifecycle_state = ST_CLOSE_DISPATCHED
        snd_ptr = self._sndfile
        self._sndfile = None
        rc = int(self._snd.sf_close(snd_ptr))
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


def _write_synthetic_containers(sf_mod, np_mod, dir_fd):
    """
    Genera WAV (FLOAT IEEE-754) y FLAC (PCM_16 exacto) y devuelve sus identidades,
    tamaños y verdades matemáticas exactas para verificación independiente (H2).
    """
    sig_base = _build_analytic_base_signal(np_mod)
    flags = os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW | getattr(os, "O_CLOEXEC", 0)

    # 1. WAV FLOAT: cuantización explícita float32 -> float64 sin redondeo adicional
    sig_wav_f32 = sig_base.astype(np_mod.float32)
    expected_wav_f64 = sig_wav_f32.astype(np_mod.float64)
    fd_wav = os.open("sintetico_pc02.wav", flags, 0o600, dir_fd=dir_fd)
    try:
        writer_w = sf_mod.SoundFile(
            fd_wav,
            mode="w",
            samplerate=SYNTH_SR,
            channels=SYNTH_CHANNELS,
            format="WAV",
            subtype="FLOAT",
            closefd=False,
        )
        writer_w.write(sig_wav_f32)
        writer_w.flush()
        writer_w.close()
        os.fsync(fd_wav)
        st_wav = os.fstat(fd_wav)
    finally:
        os.close(fd_wav)

    # 2. FLAC PCM_16: enteros int16 exactos -> escala exacta 2^-15 en float64
    sig_flac_i16 = np_mod.round(sig_base * 16384.0).astype(np_mod.int16)
    expected_flac_f64 = sig_flac_i16.astype(np_mod.float64) / 32768.0
    fd_flac = os.open("sintetico_pc02.flac", flags, 0o600, dir_fd=dir_fd)
    try:
        writer_f = sf_mod.SoundFile(
            fd_flac,
            mode="w",
            samplerate=SYNTH_SR,
            channels=SYNTH_CHANNELS,
            format="FLAC",
            subtype="PCM_16",
            closefd=False,
        )
        writer_f.write(sig_flac_i16)
        writer_f.flush()
        writer_f.close()
        os.fsync(fd_flac)
        st_flac = os.fstat(fd_flac)
    finally:
        os.close(fd_flac)

    return {
        "WAV": {
            "filename": "sintetico_pc02.wav",
            "st_dev": int(st_wav.st_dev),
            "st_ino": int(st_wav.st_ino),
            "size_bytes": int(st_wav.st_size),
            "expected_math_f64": expected_wav_f64,
        },
        "FLAC": {
            "filename": "sintetico_pc02.flac",
            "st_dev": int(st_flac.st_dev),
            "st_ino": int(st_flac.st_ino),
            "size_bytes": int(st_flac.st_size),
            "expected_math_f64": expected_flac_f64,
        },
    }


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
        anchor_ref.close()
        return None, {
            "status": "ERROR",
            "phase": "reference_preparation",
            "method": "independent_pread_and_math_cross_check",
            "error": f"fallo al leer bytes sellados para referencia ({type(exc).__name__}: {exc})",
        }
    close_st = anchor_ref.close()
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


def _evaluate_b1_independent(sf_mod, np_mod, dir_fd, filename, ref_pcm, ref_diag):
    """Evalúa B1 de forma completamente aislada de B2, diferenciando fases de fallo."""
    phases = {
        "reference_preparation": ref_diag["status"],
        "open": "NOT_RUN",
        "seek": "NOT_RUN",
        "read": "NOT_RUN",
        "eof_handling": "NOT_RUN",
        "truncation_detection": "NOT_RUN",
        "integrity": "NOT_RUN",
        "close": "NOT_RUN",
    }

    if not (hasattr(sf_mod, "_ffi") and hasattr(sf_mod, "_snd")):
        return {
            "alternative": "B1_PreadVirtualIO",
            "status": "UNKNOWN",
            "failure_category": "open",
            "reason": "soundfile no expone _ffi/_snd para SF_VIRTUAL_IO directo",
            "phases": phases,
        }

    anchor = InputAnchorProbe(dir_fd, filename)
    try:
        anchor.open_and_seal()
    except Exception as exc:
        anchor.close()
        return {
            "alternative": "B1_PreadVirtualIO",
            "status": "UNKNOWN",
            "failure_category": "open",
            "reason": f"no se pudo abrir InputAnchor propio de B1 ({type(exc).__name__}: {exc})",
            "phases": phases,
        }

    t0 = time.monotonic()
    r1 = B1PreadVirtualReader(
        sf_mod, np_mod, anchor.fd, anchor.stamp0["st_size"], max_pread_slice=512
    )
    r2 = B1PreadVirtualReader(
        sf_mod, np_mod, anchor.fd, anchor.stamp0["st_size"], max_pread_slice=1024
    )
    rt = None
    failure_cat = None
    failure_detail = None
    diff_r1 = None
    diff_r2 = None
    partial_reassembly_ok = False

    try:
        # 1. Apertura
        try:
            r1.open()
            r2.open()
            phases["open"] = "OK"
        except Exception as exc:
            phases["open"] = "ERROR"
            failure_cat = "open"
            failure_detail = f"{type(exc).__name__}: {exc}"
            raise

        # 2. Búsqueda explícita (adelante y atrás)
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

        # 3. Lectura concurrente intercalada y reensamblado de lecturas parciales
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

        # 4. Manejo de EOF legítimo (lectura atravesando SYNTH_FRAMES y en EOF exacto)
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

        # 5. Detección no destructiva de truncamiento (locked_size = st_size + 64)
        trunc_ok = False
        rt = B1PreadVirtualReader(
            sf_mod,
            np_mod,
            anchor.fd,
            anchor.stamp0["st_size"] + 64,
            max_pread_slice=2048,
        )
        try:
            rt.open()
            _ = rt.read_span(0, SYNTH_FRAMES)
        except LecturaVirtualFallida6G1 as exc_v:
            trunc_ok = "TRUNCATED_BEFORE_LOCKED_SIZE" in str(exc_v)
        except Exception as exc_other:
            phases["truncation_detection"] = "ERROR"
            failure_cat = "truncation_detection"
            failure_detail = f"excepción inesperada en prueba de truncamiento ({type(exc_other).__name__}: {exc_other})"
            raise
        if not trunc_ok:
            phases["truncation_detection"] = "ERROR"
            failure_cat = "truncation_detection"
            failure_detail = "no se detectó TRUNCATED_BEFORE_LOCKED_SIZE antes de locked_size"
            raise RuntimeError(failure_detail)
        phases["truncation_detection"] = "OK"

        # 6. Integridad contra referencia independiente y consistencia entre cursores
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
    except KeyboardInterrupt:
        raise
    except Exception:
        pass
    finally:
        c1 = r1.close()
        c2 = r2.close()
        ct = rt.close() if rt is not None else ST_NOT_ENTERED
        fin_ok, fin_msg = anchor.verify_final()
        ca = anchor.close()

    elapsed_ms = round((time.monotonic() - t0) * 1000.0, 3)
    expected_closes_ok = (
        c1 in (ST_CLOSED_CONFIRMED, ST_NOT_ENTERED)
        and c2 in (ST_CLOSED_CONFIRMED, ST_NOT_ENTERED)
        and ct in (ST_CLOSED_CONFIRMED, ST_NOT_ENTERED)
        and ca == ST_CLOSED_CONFIRMED
    )
    phases["close"] = "OK" if (expected_closes_ok and fin_ok) else "ERROR"
    if phases["close"] == "ERROR" and failure_cat is None:
        failure_cat = "integrity" if not fin_ok else "close"
        failure_detail = fin_msg if not fin_ok else f"estados de cierre: {[c1, c2, ct, ca]}"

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
        "detail": failure_detail,
        "phases": phases,
        "max_abs_diff_reader1": diff_r1,
        "max_abs_diff_reader2": diff_r2,
        "partial_read_reassembly_exercised": partial_reassembly_ok,
        "close_states": {"r1": c1, "r2": c2, "rt_trunc": ct, "anchor": ca},
        "elapsed_ms": elapsed_ms,
    }


def _evaluate_b2_independent(sf_mod, np_mod, dir_fd, filename, ref_pcm, ref_diag):
    """Evalúa B2 de forma completamente aislada de B1, diferenciando fases de fallo."""
    phases = {
        "reference_preparation": ref_diag["status"],
        "open": "NOT_RUN",
        "seek": "NOT_RUN",
        "read": "NOT_RUN",
        "eof_handling": "NOT_RUN",
        "truncation_detection": "VALIDATED_BY_ANCHOR_STAMP_WINDOW",
        "integrity": "NOT_RUN",
        "close": "NOT_RUN",
    }

    anchor = InputAnchorProbe(dir_fd, filename)
    try:
        anchor.open_and_seal()
    except Exception as exc:
        anchor.close()
        return {
            "alternative": "B2_ReopenVerifiedFD",
            "status": "UNKNOWN",
            "failure_category": "open",
            "reason": f"no se pudo abrir InputAnchor propio de B2 ({type(exc).__name__}: {exc})",
            "phases": phases,
        }

    t0 = time.monotonic()
    q1 = B2ReopenVerifiedReader(sf_mod, anchor)
    q2 = B2ReopenVerifiedReader(sf_mod, anchor)
    failure_cat = None
    failure_detail = None
    diff_q1 = None
    diff_q2 = None

    try:
        # 1. Apertura verificada por (st_dev, st_ino)
        try:
            q1.open()
            q2.open()
            phases["open"] = "OK"
        except Exception as exc:
            phases["open"] = "ERROR"
            failure_cat = "open"
            failure_detail = f"{type(exc).__name__}: {exc}"
            raise

        # 2. Búsqueda explícita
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

        # 3. Lectura concurrente intercalada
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

        # 4. Manejo de EOF legítimo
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

        # 5. Integridad contra referencia independiente y consistencia entre cursores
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
    except KeyboardInterrupt:
        raise
    except Exception:
        pass
    finally:
        cq1 = q1.close()
        cq2 = q2.close()
        fin_ok, fin_msg = anchor.verify_final()
        ca = anchor.close()

    elapsed_ms = round((time.monotonic() - t0) * 1000.0, 3)
    closes_ok = (
        cq1 in (ST_CLOSED_CONFIRMED, ST_NOT_ENTERED)
        and cq2 in (ST_CLOSED_CONFIRMED, ST_NOT_ENTERED)
        and ca == ST_CLOSED_CONFIRMED
    )
    phases["close"] = "OK" if (closes_ok and fin_ok) else "ERROR"
    if phases["close"] == "ERROR" and failure_cat is None:
        failure_cat = "integrity" if not fin_ok else "close"
        failure_detail = fin_msg if not fin_ok else f"estados de cierre: {[cq1, cq2, ca]}"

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
        "detail": failure_detail,
        "phases": phases,
        "max_abs_diff_reader1": diff_q1,
        "max_abs_diff_reader2": diff_q2,
        "close_states": {"q1": cq1, "q2": cq2, "anchor": ca},
        "elapsed_ms": elapsed_ms,
    }


def _aggregate_statuses(statuses):
    if "FAIL" in statuses:
        return "FAIL"
    if "UNKNOWN" in statuses:
        return "UNKNOWN"
    return "PASS"


def _evaluate_container_independently(sf_mod, np_mod, fd_run, container_label, meta_entry):
    ref_pcm, ref_diag = _prepare_independent_pcm_reference(
        sf_mod, np_mod, fd_run, container_label, meta_entry
    )
    # B1 y B2 se ejecutan de forma independiente pase lo que pase en el otro
    b1_res = _evaluate_b1_independent(
        sf_mod, np_mod, fd_run, meta_entry["filename"], ref_pcm, ref_diag
    )
    b2_res = _evaluate_b2_independent(
        sf_mod, np_mod, fd_run, meta_entry["filename"], ref_pcm, ref_diag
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

        synth_meta = _write_synthetic_containers(sf_mod, np_mod, fd_run)
        for fmt_key in ("WAV", "FLAC"):
            m = synth_meta[fmt_key]
            artifacts.append(
                {
                    "kind": "file",
                    "format": fmt_key,
                    "path": f"{run_full_path}/{m['filename']}",
                    "st_dev": m["st_dev"],
                    "st_ino": m["st_ino"],
                    "size_bytes": m["size_bytes"],
                }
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
        os.close(fd_base)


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
        "cleanup_policy": "MANUAL_ONLY_NO_AUTOMATIC_DELETION",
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
