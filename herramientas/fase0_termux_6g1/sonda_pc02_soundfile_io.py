#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Sonda independiente PC-02 — Lectura controlada de audio WAV / FLAC (B1 vs B2).

Propósito:
- Evaluar y comparar en Android 16 / HyperOS / Termux ARM64 (`aarch64`), sin
  declarar de antemano ganador alguno, las dos alternativas de lectores con
  cursores independientes definidas en `ESPECIFICACION_CONSOLIDADA_FINAL_6G1.md`:
    * B1 — `PreadVirtualIO` (`SF_VIRTUAL_IO` de `libsndfile` sobre `os.pread`).
    * B2 — `ReopenVerifiedFD` (`os.open` independiente + verificación `fstat`
      contra `InputAnchor` vivo + `sf_open_fd(..., closefd=False)`).
- Usa exclusivamente micro-señales matemáticas sintéticas generadas en una
  carpeta temporal aislada (`4096` frames a `44100 Hz`, 2 canales, WAV y FLAC).
- Cero canciones reales, cero archivos del proyecto, cero algoritmos DSP de
  separación, cero ejecución automática al importar (`--plan` devuelve `NOT_EXECUTED`).
"""

import argparse
import errno
import hashlib
import json
import math
import os
import platform
import stat
import sys
import time

PROBE_ID = "PC-02"
PROBE_NAME = "soundfile_wav_flac_b1_vs_b2"
PROBE_VERSION = "1.0.0"

# Cinco estados canónicos aprobados
ST_NOT_ENTERED = "NOT_ENTERED"
ST_OPEN_OWNED = "OPEN_OWNED"
ST_CLOSE_DISPATCHED = "CLOSE_DISPATCHED"
ST_CLOSED_CONFIRMED = "CLOSED_CONFIRMED"
ST_CLOSE_ATTEMPTED_UNCONFIRMED = "CLOSE_ATTEMPTED_UNCONFIRMED"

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
            "Comparar de forma controlada B1 (PreadVirtualIO sobre SF_VIRTUAL_IO) y "
            "B2 (ReopenVerifiedFD sobre sf_open_fd closefd=False) con WAV y FLAC "
            "sintéticos, verificando cursores independientes y frontera CFFI segura."
        ),
        "operations_if_authorized": [
            "Validar que las rutas --dir-privado / --dir-compartido sean carpetas aisladas dedicadas.",
            "Importar numpy y soundfile registrando versiones exactas (incl. libsndfile).",
            "Crear subdirectorio pc02_run_<utc>_<pid> y dos señales sintéticas de 4096 frames "
            "(sintetico_pc02.wav y sintetico_pc02.flac) mediante descriptores exclusivos.",
            "Adquirir InputAnchor (O_RDONLY|O_NONBLOCK) y sello ObjectStamp6G1 de 7 campos con pread.",
            "Ejecutar batería B1 (get_filelen, seek, tell, read con reensamblado de lecturas parciales, "
            "lectura concurrente intercalada de 2 lectores sobre el mismo fd_anchor, distinción no "
            "destructiva entre EOF legítimo y lectura corta antes de locked_size, y frontera CFFI sin "
            "excepciones no capturadas).",
            "Ejecutar batería B2 (2 descriptores independientes verificados por (st_dev, st_ino) contra "
            "InputAnchor vivo, lectura concurrente intercalada y cierre único closefd=False).",
            "Comparar resultados WAV/FLAC y tiempos sin declarar automáticamente ganador.",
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


def _sha256_pread_stable(fd):
    """Calcula ObjectStamp6G1 de 7 campos mediante os.pread bajo ventana estable S0 == S1."""
    st0 = os.fstat(fd)
    if not stat.S_ISREG(st0.st_mode):
        return None, "no_es_regular"
    h = hashlib.sha256()
    offset = 0
    while True:
        chunk = os.pread(fd, 65536, offset)
        if not chunk:
            break
        h.update(chunk)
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
        return None, "inestable_durante_lectura"
    return {
        "st_dev": meta0[0],
        "st_ino": meta0[1],
        "st_mode": meta0[2],
        "st_size": meta0[3],
        "st_mtime_ns": meta0[4],
        "st_ctime_ns": meta0[5],
        "sha256": h.hexdigest(),
    }, None


class InputAnchorProbe:
    """Ancla de entrada con propietario único y máquina de 5 estados."""

    def __init__(self, path):
        self.path = path
        self.fd = None
        self.state = ST_NOT_ENTERED
        self.stamp0 = None

    def open_and_seal(self):
        flags = os.O_RDONLY | os.O_NONBLOCK | getattr(os, "O_CLOEXEC", 0)
        fd = os.open(self.path, flags)
        self.fd = fd
        self.state = ST_OPEN_OWNED
        stamp, err = _sha256_pread_stable(fd)
        if err is not None:
            self.close()
            raise RuntimeError(f"Sello inicial fallido ({err})")
        self.stamp0 = stamp
        return stamp

    def verify_final(self):
        if self.state != ST_OPEN_OWNED or self.fd is None:
            return False, f"estado inválido en verify_final: {self.state}"
        stamp_fin, err = _sha256_pread_stable(self.fd)
        if err is not None or stamp_fin != self.stamp0:
            return False, f"cambio en descriptor anclado ({err})"
        st_path = os.stat(self.path)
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
            return False, "la ruta nominal dejó de coincidir con Stamp_0"
        return True, "OK"

    def close(self):
        if self.state in (ST_CLOSED_CONFIRMED, ST_CLOSE_ATTEMPTED_UNCONFIRMED, ST_CLOSE_DISPATCHED):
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
    Implementación de referencia B1 sobre SF_VIRTUAL_IO (libsndfile vía CFFI).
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
                        # 0 bytes antes de alcanzar locked_size => truncado ilegal, NO EOF limpio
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

        # Mantener referencias fuertes vivas hasta después de sf_close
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

    def read_span(self, start_frame, num_frames):
        if self.lifecycle_state != ST_OPEN_OWNED or self._sndfile is None:
            raise RuntimeError(f"Lector B1 no abierto ({self.lifecycle_state})")
        snd = self._snd
        ffi = self._ffi
        rc_seek = int(snd.sf_seek(self._sndfile, int(start_frame), os.SEEK_SET))
        self._check_post_c_call("sf_seek")
        if rc_seek < 0:
            err_s = ffi.string(snd.sf_strerror(self._sndfile)).decode("utf-8", "replace")
            raise RuntimeError(f"sf_seek falló ({rc_seek}): {err_s}")

        arr = self._np.empty((int(num_frames), self.channels), dtype=self._np.float64)
        ptr = ffi.cast("double *", arr.ctypes.data)
        got = int(snd.sf_readf_double(self._sndfile, ptr, int(num_frames)))
        self._check_post_c_call("sf_readf_double")
        return arr[:got]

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
        # Sólo tras retornar sf_close se invalida la vista y se liberan handles CFFI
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
    Implementación de referencia B2: nueva descripción del kernel os.open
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
        flags = os.O_RDONLY | os.O_NONBLOCK | getattr(os, "O_CLOEXEC", 0)
        fd_r = os.open(self._anchor.path, flags)
        try:
            st_r = os.fstat(fd_r)
            if not stat.S_ISREG(st_r.st_mode):
                raise RuntimeError("fd_r no es archivo regular")
            if (int(st_r.st_dev), int(st_r.st_ino)) != (
                self._anchor.stamp0["st_dev"],
                self._anchor.stamp0["st_ino"],
            ):
                raise RuntimeError("identidad (st_dev, st_ino) de fd_r no coincide con InputAnchor")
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

    def read_span(self, start_frame, num_frames):
        if self.lifecycle_state != ST_OPEN_OWNED or self.sf_obj is None:
            raise RuntimeError(f"Lector B2 no abierto ({self.lifecycle_state})")
        self.sf_obj.seek(int(start_frame))
        return self.sf_obj.read(int(num_frames), dtype="float64", always_2d=True)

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
            # Prohibido reintentar sf_obj.close() o cerrar fd_r a ciegas si sf_close falló
            self.lifecycle_state = ST_CLOSE_ATTEMPTED_UNCONFIRMED
            return self.lifecycle_state
        try:
            os.close(fd_r)
            self.lifecycle_state = ST_CLOSED_CONFIRMED
        except OSError:
            self.lifecycle_state = ST_CLOSE_ATTEMPTED_UNCONFIRMED
        return self.lifecycle_state


def _write_synthetic_audio_exclusive(sf_mod, np_mod, dir_fd, filename, fmt, subtype):
    sr = 44100
    n_frames = 4096
    t = np_mod.arange(n_frames, dtype=np_mod.float64) / float(sr)
    ch0 = 0.25 * np_mod.sin(2.0 * math.pi * 220.0 * t) + 0.10 * np_mod.cos(
        2.0 * math.pi * 660.0 * t
    )
    ch1 = 0.20 * np_mod.sin(2.0 * math.pi * 330.0 * t) - 0.08 * np_mod.sin(
        2.0 * math.pi * 880.0 * t
    )
    sig = np_mod.stack([ch0, ch1], axis=1)

    flags = os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW | getattr(os, "O_CLOEXEC", 0)
    fd_w = os.open(filename, flags, 0o600, dir_fd=dir_fd)
    try:
        st = os.fstat(fd_w)
        writer = sf_mod.SoundFile(
            fd_w,
            mode="w",
            samplerate=sr,
            channels=2,
            format=fmt,
            subtype=subtype,
            closefd=False,
        )
        writer.write(sig)
        writer.flush()
        writer.close()
        os.fsync(fd_w)
    finally:
        os.close(fd_w)
    return (int(st.st_dev), int(st.st_ino)), n_frames, sr


def _evaluate_container(sf_mod, np_mod, full_path, container_label):
    result = {"container": container_label, "b1": {}, "b2": {}}
    anchor = InputAnchorProbe(full_path)
    anchor.open_and_seal()
    try:
        # Lectura de referencia única mediante B2 secuencial
        ref_reader = B2ReopenVerifiedReader(sf_mod, anchor).open()
        try:
            ref_pcm = ref_reader.read_span(0, 4096)
        finally:
            ref_close_st = ref_reader.close()
        if ref_close_st != ST_CLOSED_CONFIRMED:
            result["status"] = "UNKNOWN"
            result["reason"] = f"Cierre de lector de referencia: {ref_close_st}"
            return result

        # --- Evaluación B1 (PreadVirtualIO) ---
        if not (hasattr(sf_mod, "_ffi") and hasattr(sf_mod, "_snd")):
            result["b1"] = {
                "status": "UNKNOWN",
                "reason": "soundfile no expone _ffi/_snd para SF_VIRTUAL_IO directo",
            }
        else:
            t0 = time.monotonic()
            r1 = B1PreadVirtualReader(
                sf_mod, np_mod, anchor.fd, anchor.stamp0["st_size"], max_pread_slice=512
            )
            r2 = B1PreadVirtualReader(
                sf_mod, np_mod, anchor.fd, anchor.stamp0["st_size"], max_pread_slice=1024
            )
            try:
                r1.open()
                r2.open()
                # Lecturas concurrentes intercaladas en distintos offsets
                a1 = r1.read_span(0, 1024)
                b1 = r2.read_span(2048, 1024)
                a2 = r1.read_span(1024, 1024)
                b2 = r2.read_span(0, 2048)
                a3 = r1.read_span(2048, 2048)
                b3 = r2.read_span(3072, 1024)
                cat_r1 = np_mod.concatenate([a1, a2, a3], axis=0)
                cat_r2 = np_mod.concatenate([b2, b1, b3], axis=0)
                diff_r1 = float(np_mod.max(np_mod.abs(cat_r1 - ref_pcm)))
                diff_r2 = float(np_mod.max(np_mod.abs(cat_r2 - ref_pcm)))
                partial_iters = r1.vstate.partial_loop_iterations
            finally:
                c1 = r1.close()
                c2 = r2.close()
            elapsed_b1_ms = (time.monotonic() - t0) * 1000.0

            # Verificación no destructiva de detección de truncamiento vs EOF limpio:
            # declarar locked_size = st_size + 64 sin modificar el archivo hace que
            # al llegar al final físico os.pread devuelva b"" antes de locked_size.
            trunc_detected_cleanly = False
            rt = B1PreadVirtualReader(
                sf_mod,
                np_mod,
                anchor.fd,
                anchor.stamp0["st_size"] + 64,
                max_pread_slice=2048,
            )
            try:
                rt.open()
                _ = rt.read_span(0, 4096)
            except LecturaVirtualFallida6G1 as exc_v:
                trunc_detected_cleanly = "TRUNCATED_BEFORE_LOCKED_SIZE" in str(exc_v)
            finally:
                ct = rt.close()

            b1_ok = (
                diff_r1 == 0.0
                and diff_r2 == 0.0
                and partial_iters > r1.vstate.read_calls
                and c1 == ST_CLOSED_CONFIRMED
                and c2 == ST_CLOSED_CONFIRMED
                and trunc_detected_cleanly
                and ct == ST_CLOSED_CONFIRMED
            )
            result["b1"] = {
                "status": "PASS" if b1_ok else "FAIL",
                "max_abs_diff_reader1": diff_r1,
                "max_abs_diff_reader2": diff_r2,
                "partial_read_reassembly_exercised": partial_iters > r1.vstate.read_calls,
                "truncation_vs_eof_detected_safely": trunc_detected_cleanly,
                "close_states": [c1, c2, ct],
                "elapsed_ms": round(elapsed_b1_ms, 3),
            }

        # --- Evaluación B2 (ReopenVerifiedFD) ---
        t1 = time.monotonic()
        q1 = B2ReopenVerifiedReader(sf_mod, anchor)
        q2 = B2ReopenVerifiedReader(sf_mod, anchor)
        try:
            q1.open()
            q2.open()
            x1 = q1.read_span(0, 1500)
            y1 = q2.read_span(2500, 1596)
            x2 = q1.read_span(1500, 2596)
            y2 = q2.read_span(0, 2500)
            cat_q1 = np_mod.concatenate([x1, x2], axis=0)
            cat_q2 = np_mod.concatenate([y2, y1], axis=0)
            diff_q1 = float(np_mod.max(np_mod.abs(cat_q1 - ref_pcm)))
            diff_q2 = float(np_mod.max(np_mod.abs(cat_q2 - ref_pcm)))
        finally:
            cq1 = q1.close()
            cq2 = q2.close()
        elapsed_b2_ms = (time.monotonic() - t1) * 1000.0

        b2_ok = (
            diff_q1 == 0.0
            and diff_q2 == 0.0
            and cq1 == ST_CLOSED_CONFIRMED
            and cq2 == ST_CLOSED_CONFIRMED
        )
        result["b2"] = {
            "status": "PASS" if b2_ok else "FAIL",
            "max_abs_diff_reader1": diff_q1,
            "max_abs_diff_reader2": diff_q2,
            "close_states": [cq1, cq2],
            "elapsed_ms": round(elapsed_b2_ms, 3),
        }

        fin_ok, fin_msg = anchor.verify_final()
        result["anchor_final_verification"] = {"ok": fin_ok, "detail": fin_msg}
    finally:
        anchor_close = anchor.close()
        result["anchor_close_state"] = anchor_close

    statuses = [
        result["b1"].get("status", "UNKNOWN"),
        result["b2"].get("status", "UNKNOWN"),
    ]
    if not result.get("anchor_final_verification", {}).get("ok") or result["anchor_close_state"] != ST_CLOSED_CONFIRMED:
        result["status"] = "FAIL"
    elif "FAIL" in statuses:
        result["status"] = "FAIL"
    elif "UNKNOWN" in statuses:
        result["status"] = "UNKNOWN"
    else:
        result["status"] = "PASS"
    return result


def _run_pc02_on_location(label, raw_dir, sf_mod, np_mod, clean_verified):
    ok_path, validated_or_msg = _validate_isolated_target_dir(raw_dir)
    if not ok_path:
        return {
            "location_label": label,
            "status": "FAIL",
            "reason": f"Ruta rechazada por guarda de seguridad: {validated_or_msg}",
        }

    dir_flags = os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW | getattr(os, "O_CLOEXEC", 0)
    run_name = f"pc02_run_{time.strftime('%Y%m%dT%H%M%SZ', time.gmtime())}_{os.getpid()}"
    fd_base = os.open(validated_or_msg, dir_flags)
    fd_run = None
    try:
        os.mkdir(run_name, 0o700, dir_fd=fd_base)
        fd_run = os.open(run_name, dir_flags, dir_fd=fd_base)
        st_run = os.fstat(fd_run)
        run_ident = (int(st_run.st_dev), int(st_run.st_ino))

        wav_ident, _, _ = _write_synthetic_audio_exclusive(
            sf_mod, np_mod, fd_run, "sintetico_pc02.wav", "WAV", "FLOAT"
        )
        flac_ident, _, _ = _write_synthetic_audio_exclusive(
            sf_mod, np_mod, fd_run, "sintetico_pc02.flac", "FLAC", "PCM_16"
        )

        run_path = os.path.join(validated_or_msg, run_name)
        wav_res = _evaluate_container(
            sf_mod, np_mod, os.path.join(run_path, "sintetico_pc02.wav"), "WAV"
        )
        flac_res = _evaluate_container(
            sf_mod, np_mod, os.path.join(run_path, "sintetico_pc02.flac"), "FLAC"
        )

        sts = [wav_res["status"], flac_res["status"]]
        overall = "FAIL" if "FAIL" in sts else ("UNKNOWN" if "UNKNOWN" in sts else "PASS")

        cleanup_state = "CONSERVED_FOR_AUDIT"
        if clean_verified and overall == "PASS":
            actions = []
            for fname, f_ident in (
                ("sintetico_pc02.wav", wav_ident),
                ("sintetico_pc02.flac", flac_ident),
            ):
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
            "status": overall,
            "containers": {"WAV": wav_res, "FLAC": flac_res},
            "adjudication_note": (
                "Sonda comparativa: no adjudica automáticamente B1 ni B2; "
                "la selección corresponde a Cris/Usuario sobre evidencia completa."
            ),
            "cleanup": cleanup_state,
        }
    except Exception as exc:
        return {
            "location_label": label,
            "run_subdir": run_name,
            "status": "UNKNOWN",
            "error": f"{type(exc).__name__}: {exc}",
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
        prog="sonda_pc02_soundfile_io.py",
        description="Sonda PC-02: evaluación comparativa B1 (PreadVirtualIO) vs B2 (ReopenVerifiedFD).",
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
        "locations": {},
    }

    if args.dir_privado:
        report["locations"]["termux_privado"] = _run_pc02_on_location(
            "termux_privado",
            args.dir_privado,
            sf_mod,
            np_mod,
            args.limpiar_propios_verificados,
        )
    else:
        report["locations"]["termux_privado"] = {"status": "NOT_EXECUTED"}

    if args.dir_compartido:
        report["locations"]["android_compartido"] = _run_pc02_on_location(
            "android_compartido",
            args.dir_compartido,
            sf_mod,
            np_mod,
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
