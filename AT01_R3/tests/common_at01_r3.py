# -*- coding: utf-8 -*-
"""
Utilidades comunes de la suite sintética AT-01-R3.

Esta suite NO es una sonda de Fase 0 y no ejecuta `main()` de PC-02 ni ninguna
ruta de Android/Termux. Trabaja sobre:

- la versión candidata (``AT01_R3/candidata/sonda_pc02_soundfile_io_at01r3.py``),
  importada por ruta con ``importlib`` y sin escribir bytecode;
- la fuente canónica CONGELADA (sólo lectura, para reproducir el defecto H1 y
  verificar su SHA-256);
- ficheros WAV sintéticos generados en directorios temporales del propio
  contenedor Linux (nunca audio musical real, nunca almacenamiento Android).
"""

import contextlib
import hashlib
import importlib.util
import os
import sys
import tempfile

TESTS_DIR = os.path.dirname(os.path.abspath(__file__))
PACKAGE_DIR = os.path.dirname(TESTS_DIR)
REPO_ROOT = os.path.dirname(PACKAGE_DIR)

CANDIDATE_PATH = os.path.join(
    PACKAGE_DIR, "candidata", "sonda_pc02_soundfile_io_at01r3.py"
)
FROZEN_PATH = os.path.join(
    REPO_ROOT, "herramientas", "fase0_termux_6g1", "sonda_pc02_soundfile_io.py"
)
FROZEN_SHA256 = "428f43e669471504a7e53d2ca57869c300f23659e113fc3f5f49479c7105081f"
FROZEN_GIT_BLOB = "6a07bdbc208aaf14ad5ba78c9c9ad7df08f08618"
FROZEN_COMMIT = "cc120f96d25663864a938cf848d0596d1ab797c5"


def load_module(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


CAND = load_module("at01r3_candidate", CANDIDATE_PATH)

try:
    import numpy as np

    HAVE_NUMPY = True
except ImportError:  # pragma: no cover - entorno mínimo
    np = None
    HAVE_NUMPY = False

try:
    import soundfile as sf

    HAVE_SOUNDFILE = True
except ImportError:  # pragma: no cover - entorno mínimo
    sf = None
    HAVE_SOUNDFILE = False

try:
    import cffi

    HAVE_CFFI = True
except ImportError:  # pragma: no cover - entorno mínimo
    cffi = None
    HAVE_CFFI = False

HAVE_REAL_STACK = bool(HAVE_NUMPY and HAVE_SOUNDFILE and HAVE_CFFI)
HAVE_PROCFS = os.path.isdir("/proc/self/fd")


def env_summary():
    return {
        "python": sys.version.split()[0],
        "platform": sys.platform,
        "cffi": getattr(cffi, "__version__", None),
        "numpy": getattr(np, "__version__", None),
        "soundfile": getattr(sf, "__version__", None),
        "libsndfile": getattr(sf, "__libsndfile_version__", None),
    }


def fd_is_open(fd):
    """Comprobación de kernel: True si el descriptor existe en este proceso."""
    if fd is None:
        return False
    try:
        os.fstat(fd)
        return True
    except OSError:
        return False


def open_fd_count():
    if not HAVE_PROCFS:
        return None
    return len(os.listdir("/proc/self/fd"))


@contextlib.contextmanager
def synthetic_workspace(frames=None, channels=None):
    """
    Directorio temporal con un WAV sintético de referencia.

    Usa el tamaño canónico de la sonda (4096 frames, 2 canales) por defecto
    porque los evaluadores verifican exactamente esa geometría.
    """
    frames = CAND.SYNTH_FRAMES if frames is None else frames
    channels = CAND.SYNTH_CHANNELS if channels is None else channels
    name = "sintetico_pc02.wav"
    tmpdir = tempfile.mkdtemp(prefix="at01r3_")
    path = os.path.join(tmpdir, name)
    t = np.arange(frames, dtype=np.float64) / float(CAND.SYNTH_SR)
    data = np.stack(
        [
            0.25 * np.sin(2.0 * np.pi * 220.0 * t),
            0.20 * np.sin(2.0 * np.pi * 330.0 * t),
        ][:channels],
        axis=1,
    )
    sf.write(path, data, CAND.SYNTH_SR, subtype="PCM_16", format="WAV")
    ref, _ = sf.read(path, dtype="float64", always_2d=True)
    dir_fd = os.open(tmpdir, os.O_RDONLY | os.O_DIRECTORY)
    info = {
        "tmpdir": tmpdir,
        "name": name,
        "path": path,
        "dir_fd": dir_fd,
        "ref": ref,
        "ref_diag": {"status": "OK"},
        "size": os.stat(path).st_size,
    }
    try:
        yield info
    finally:
        try:
            os.close(dir_fd)
        except OSError:
            pass


def make_anchor(info):
    anchor = CAND.InputAnchorProbe(info["dir_fd"], info["name"])
    anchor.open_and_seal()
    return anchor


@contextlib.contextmanager
def patch_attr(obj, name, value):
    original = getattr(obj, name)
    setattr(obj, name, value)
    try:
        yield original
    finally:
        setattr(obj, name, original)


@contextlib.contextmanager
def patch_pread_inside_callbacks(exc_factory):
    """
    Parchea `os.pread` para que falle SÓLO cuando lo invoca un callback `_cb_*`.

    Se filtra por el nombre del frame llamante para no interferir con el sellado
    ni con la verificación final del ancla, que también usan `os.pread`.
    """
    real_pread = os.pread

    def fake_pread(fd, nbytes, offset):
        frame = sys._getframe(1)
        if frame.f_code.co_name.startswith("_cb_"):
            raise exc_factory()
        return real_pread(fd, nbytes, offset)

    os.pread = fake_pread
    try:
        yield
    finally:
        os.pread = real_pread


# --------------------------------------------------------------------------- #
# Utilidades AT-01-R3 (H3-A / H3-B)
# --------------------------------------------------------------------------- #
class SndSpy:
    """
    Proxy de `soundfile._snd` que cuenta las llamadas a `sf_close`.

    Sirve para demostrar CUÁNTAS veces se despacha `sf_close` —dato que
    `SoundFile.closed` no revela— sin sustituir libsndfile: todo lo demás se
    delega en el binding real. `on_write_sync` permite simular un fallo de
    `flush()` (antes de `sf_close`).
    """

    def __init__(self, real, on_write_sync=None, close_result=None, close_raises=None):
        self._real = real
        self._on_write_sync = on_write_sync
        self._close_result = close_result
        self._close_raises = close_raises
        self.sf_close_calls = 0
        self.sf_write_sync_calls = 0

    def sf_write_sync(self, *args):
        self.sf_write_sync_calls += 1
        if self._on_write_sync is not None:
            raise self._on_write_sync
        return self._real.sf_write_sync(*args)

    def sf_close(self, *args):
        self.sf_close_calls += 1
        if self._close_raises is not None:
            raise self._close_raises
        rc = self._real.sf_close(*args)
        return self._close_result if self._close_result is not None else rc

    def __getattr__(self, name):
        return getattr(self._real, name)


def native_handle(sf_obj):
    """Devuelve el `SNDFILE*` (cdata) vinculado al `SoundFile`, o None."""
    return getattr(sf_obj, "_file", None)
