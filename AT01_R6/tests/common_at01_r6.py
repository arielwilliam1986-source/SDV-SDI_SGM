# -*- coding: utf-8 -*-
"""
Utilidades comunes de la suite sintética AT-01-R6.

Esta suite NO es una sonda de Fase 0 y no ejecuta `main()` de PC-02 ni ninguna
ruta de Android/Termux. Trabaja sobre:

- la versión candidata (``AT01_R6/candidata/sonda_pc02_soundfile_io_at01r6.py``),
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
import unittest

# La suite no debe dejar artefactos junto a la candidata: sin bytecode en disco.
sys.dont_write_bytecode = True

TESTS_DIR = os.path.dirname(os.path.abspath(__file__))
PACKAGE_DIR = os.path.dirname(TESTS_DIR)
REPO_ROOT = os.path.dirname(PACKAGE_DIR)

CANDIDATE_PATH = os.path.join(
    PACKAGE_DIR, "candidata", "sonda_pc02_soundfile_io_at01r6.py"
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


CAND = load_module("at01r6_candidate", CANDIDATE_PATH)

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
    if not HAVE_REAL_STACK:
        raise unittest.SkipTest(
            "requiere cffi + numpy + soundfile: el espacio de trabajo sintético no "
            "puede construirse en un entorno mínimo (se declara NOT_RUN, no PASS)"
        )
    frames = CAND.SYNTH_FRAMES if frames is None else frames
    channels = CAND.SYNTH_CHANNELS if channels is None else channels
    name = "sintetico_pc02.wav"
    tmpdir = tempfile.mkdtemp(prefix="at01r5_")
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


# ---------------------------------------------------------------------------
# Utilidades específicas de AT-01-R5/R6 (H3 anclaje, informe y coherencia del plan)
# ---------------------------------------------------------------------------

R4_CANDIDATE_PATH = os.path.join(
    REPO_ROOT, "AT01_R4", "candidata", "sonda_pc02_soundfile_io_at01r4.py"
)
R4_CANDIDATE_SHA256 = (
    "a340b099630ebb5ba6884a698a934d2040b666e4dac1effb14cb545e6dd7b266"
)
R4_CANDIDATE_GIT_BLOB = "e62f5530cd1a6b5238120c52e00e9125029d0c51"

# La candidata R4 se carga SÓLO para comparar su comportamiento de anclaje
# (evidencia del defecto que corrige R5). No se modifica ni se ejecuta su `main()`.
CAND_R4 = load_module("at01r4_candidate_referencia", R4_CANDIDATE_PATH)

# Candidata R5: se carga SÓLO para comparar su descripción del plan con la de R6
# (evidencia del defecto documental que corrige R6). No se modifica ni se ejecuta su `main()`.
R5_CANDIDATE_PATH = os.path.join(
    REPO_ROOT, "AT01_R5", "candidata", "sonda_pc02_soundfile_io_at01r5.py"
)
R5_CANDIDATE_SHA256 = (
    "ffe79ba1e03d5168f9481684a325eb70ed1f3ecda60f4b5e69d56fae6f001013"
)
R5_CANDIDATE_GIT_BLOB = "f6c3c905277a5246078d856a3682d2fbaf5c9124"
CAND_R5 = load_module("at01r5_candidate_referencia", R5_CANDIDATE_PATH)


@contextlib.contextmanager
def home_temporal(base=None):
    """HOME temporal aislado; restaura el valor previo al salir."""
    base = base or tempfile.mkdtemp(prefix="at01r6_home_")
    prev = os.environ.get("HOME")
    os.environ["HOME"] = base
    try:
        yield base
    finally:
        if prev is None:
            os.environ.pop("HOME", None)
        else:
            os.environ["HOME"] = prev


@contextlib.contextmanager
def registrar_os_open():
    """
    Registra cada llamada a `os.open` del proceso: (path, flags, dir_fd).

    Permite demostrar, por ejemplo, que el anclaje R5 no abre '/' en ningún caso.
    """
    llamadas = []
    real = os.open

    def envuelto(path, flags, mode=0o777, *, dir_fd=None):
        llamadas.append({"path": path, "flags": flags, "dir_fd": dir_fd})
        return real(path, flags, mode, dir_fd=dir_fd)

    os.open = envuelto
    try:
        yield llamadas
    finally:
        os.open = real


@contextlib.contextmanager
def denegar_os_open(predicado, errno_value=13):
    """
    Hace que `os.open` levante OSError(errno) cuando `predicado(path, flags, dir_fd)`
    sea verdadero. Simula las denegaciones observadas en Android 16 sin tocar el
    sistema de archivos real.
    """
    real = os.open

    def envuelto(path, flags, mode=0o777, *, dir_fd=None):
        if predicado(path, flags, dir_fd):
            raise OSError(errno_value, os.strerror(errno_value), path)
        return real(path, flags, mode, dir_fd=dir_fd)

    os.open = envuelto
    try:
        yield
    finally:
        os.open = real


@contextlib.contextmanager
def sustituir_lstat(nombre, apariciones_para_fallo=2, delta_ino=1):
    """
    Devuelve una identidad distinta a partir de la N-ésima lectura de `nombre`.

    Simula que el componente se sustituye durante la validación (TOCTOU).
    """
    real = os.lstat
    contador = {"n": 0}

    def envuelto(path, *, dir_fd=None):
        st = real(path, dir_fd=dir_fd)
        if path == nombre:
            contador["n"] += 1
            if contador["n"] >= apariciones_para_fallo:
                return stat_result_con_ino(st, int(st.st_ino) + delta_ino)
        return st

    os.lstat = envuelto
    try:
        yield contador
    finally:
        os.lstat = real


def stat_result_con_ino(st, nuevo_ino):
    """Copia un stat_result cambiando `st_ino` (para inyectar discordancias)."""
    return os.stat_result(
        (
            st.st_mode,
            nuevo_ino,
            st.st_dev,
            st.st_nlink,
            st.st_uid,
            st.st_gid,
            st.st_size,
            st.st_atime,
            st.st_mtime,
            st.st_ctime,
        )
    )


@contextlib.contextmanager
def forzar_fstat_discordante(fd_objetivo, delta_ino=1):
    """Hace que `os.fstat(fd_objetivo)` devuelva un inodo distinto."""
    real = os.fstat

    def envuelto(fd):
        st = real(fd)
        if fd == fd_objetivo:
            return stat_result_con_ino(st, int(st.st_ino) + delta_ino)
        return st

    os.fstat = envuelto
    try:
        yield
    finally:
        os.fstat = real


def preparar_estructura(home, nombre="fase0_destino", vacio=True):
    """Crea HOME/<nombre> (vacío o con un fichero) y devuelve su ruta absoluta."""
    destino = os.path.join(home, nombre)
    os.mkdir(destino)
    if not vacio:
        with open(os.path.join(destino, "ocupado.txt"), "w", encoding="utf-8") as fh:
            fh.write("x")
    return destino


def validar(ruta, dominio="termux_privado"):
    """Ejecuta la validación H3 de la candidata y devuelve (ok, resultado, informe)."""
    rep = {}
    ok, res = CAND._validate_and_open_isolated_empty_dir(ruta, dominio, rep)
    return ok, res, rep
