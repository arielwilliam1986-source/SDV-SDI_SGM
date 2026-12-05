#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Harness F-A/F-B de alcance limitado para MOTOR_SEP_SDV-SDI_v3.

Este archivo no modifica el motor. Las sondas usan sys.settrace filtrado por los
code objects inspeccionados; no sustituyen clases, funciones, argumentos ni
valores de retorno. No ejecuta el harness al importarse.

La ejecución crea tres WAV PCM16 sintéticos nuevos en un directorio de corrida
exclusivo bajo la ubicación de evidencias autorizada y los conserva. `--run-dir`
debe ser esa carpeta si aún no existe o un hijo directo nuevo de ella. No lee
audio externo, no escribe WAVs de salida del motor, no fuerza GC ni elimina
archivos/directorios.
"""
from __future__ import annotations

import argparse
import dis
import gc
import hashlib
import json
import math
import mmap
import os
import platform
import struct
import subprocess
import sys
import wave
import weakref
from collections import Counter, defaultdict
from pathlib import Path
from types import ModuleType, SimpleNamespace
from typing import Any, Callable

EXPECTED_ENGINE_SHA256 = "a0550a01cefb1095a0086824e1accfe1d7909b717ff1804920ae6c24d8d8487e"
EXPECTED_ENGINE_BASENAME = "MOTOR_SEP_SDV-SDI_v3.py"
SCHEMA = "sdv-sdi-f-ab-v3/3"

SAMPLE_RATE = 44_100
DURATION_NUMERATOR = 3
DURATION_DENOMINATOR = 2
N_FRAMES = SAMPLE_RATE * DURATION_NUMERATOR // DURATION_DENOMINATOR
N_CHANNELS = 2
PCM_SCALE = 32_768.0
N_FFT = 2_048
HOP = 512
CHUNK_FRAMES = 16
EXPECTED_PASSES = 2
RECONSTRUCTION_RMS_TOLERANCE = 1.0e-9

EXPECTED_RUNTIME = {
    "python": "3.14.6",
    "numpy": "2.5.4",
    "soundfile": "0.14.0",
    "machine": ("aarch64", "arm64"),
    "android_api": 36,
    "termux_prefix_suffix": "/com.termux/files/usr",
}
ANDROID_API_PROBE_TIMEOUT_SECONDS = 5.0

FORBIDDEN_ENGINE_STORAGE_FRAGMENT = "/storage/emulated/0"
AUTHORIZED_EVIDENCE_ROOT = Path(
    "/storage/emulated/0/Download/GitHub Store/lab_sgm/Proyecto SDV-SDI_SGM/Pruebas Diciembre"
)


class HarnessError(RuntimeError):
    """Precondición o instrumentación incompleta; no implica fallo del motor."""


def error_info(exc: BaseException) -> dict[str, str]:
    """Serializa una excepción sin conservar el objeto ni su traceback."""
    try:
        message = str(exc)
    except BaseException:
        message = "<mensaje no disponible>"
    return {"type": type(exc).__name__, "message": message[:1000]}


def trace_error_info(argument: Any) -> dict[str, str]:
    """Extrae texto de un evento trace sin conservar excepción ni traceback."""
    try:
        exc_type, exc_value, _traceback = argument
        type_name = getattr(exc_type, "__name__", type(exc_value).__name__)
        try:
            message = str(exc_value)
        except BaseException:
            message = "<mensaje no disponible>"
        return {"type": str(type_name), "message": message[:1000]}
    except BaseException:
        return {"type": "UnknownException", "message": "evento exception no interpretable"}


def processing_result_issue(result: Any) -> tuple[str, str] | None:
    """Comprueba la forma mínima que el harness consume del resultado v3."""
    if type(result) is not dict:
        return "UNEXPECTED_RETURN", f"run_processing devolvió {type(result).__name__}, no dict"
    required = {"branch", "consensus_method", "n_frames", "reconstruction"}
    missing = sorted(required.difference(result))
    if missing:
        return "INCOMPLETE_RESULT", "faltan claves de resultado: " + ", ".join(missing)
    reconstruction = result.get("reconstruction")
    if type(reconstruction) is not dict:
        return "INCOMPLETE_RESULT", "reconstruction no es dict"
    required_reconstruction = {"metric", "value_db", "rms_error", "n_samples", "method"}
    missing_reconstruction = sorted(required_reconstruction.difference(reconstruction))
    if missing_reconstruction:
        return (
            "INCOMPLETE_RESULT",
            "faltan claves de reconstruction: " + ", ".join(missing_reconstruction),
        )
    return None


def frame_return_opcode(frame: Any) -> bool | None:
    """True/False si f_lasti apunta a RETURN_*; None si no se puede probar."""
    try:
        offset = int(frame.f_lasti)
        for instruction in dis.get_instructions(frame.f_code):
            if instruction.offset == offset:
                return instruction.opname in {"RETURN_VALUE", "RETURN_CONST"}
    except BaseException:
        return None
    return None


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1 << 20), b""):
            digest.update(block)
    return digest.hexdigest()


def is_within(path: Path, parent: Path) -> bool:
    try:
        return os.path.commonpath((str(path), str(parent))) == str(parent)
    except (OSError, ValueError):
        return False


def reject_engine_storage_path(raw_path: str) -> None:
    # El motor permanece en el checkout privado de $HOME, nunca en storage compartido.
    normalized = raw_path.replace("\\", "/")
    if FORBIDDEN_ENGINE_STORAGE_FRAGMENT in normalized:
        raise HarnessError("--engine no puede apuntar al almacenamiento compartido.")


def canonical_absolute_path(raw_path: str, option: str) -> Path:
    expanded = os.path.expanduser(raw_path)
    if not Path(expanded).is_absolute():
        raise HarnessError(f"{option} debe ser una ruta absoluta canónica.")
    if (
        expanded.startswith("//")
        or "\\" in expanded
        or os.path.normpath(expanded) != expanded
        or ".." in Path(expanded).parts
    ):
        raise HarnessError(f"{option} no admite '.', '..', barras redundantes ni separadores no canónicos.")
    requested = Path(expanded)
    if str(requested) != expanded:
        raise HarnessError(f"{option} debe usar su forma canónica absoluta.")
    return requested


def require_existing_directory_chain_without_symlinks(directory: Path, label: str) -> None:
    cursor = Path(directory.anchor)
    for component in directory.parts[1:]:
        cursor = cursor / component
        if cursor.is_symlink():
            raise HarnessError(f"No se admiten enlaces simbólicos en {label}: {cursor}")
        if not cursor.is_dir():
            raise FileNotFoundError(f"Componente inexistente o no directorio en {label}: {cursor}")


def ensure_new_run_root(raw_path: str) -> Path:
    requested = canonical_absolute_path(raw_path, "--run-dir")
    evidence_root = AUTHORIZED_EVIDENCE_ROOT
    if requested != evidence_root and requested.parent != evidence_root:
        raise HarnessError(
            "--run-dir debe ser exactamente la ubicación autorizada o un hijo directo nuevo de ella."
        )
    if requested.name in ("", ".", "..", ".git"):
        raise HarnessError("Nombre de directorio de corrida inválido o reservado.")

    parent = requested.parent
    require_existing_directory_chain_without_symlinks(parent, "--run-dir")
    parent_real = parent.resolve(strict=True)
    if parent_real != parent:
        raise HarnessError("La ruta resuelta del padre de --run-dir no es canónica.")

    for ancestor in (parent, *parent.parents):
        if os.path.lexists(str(ancestor / ".git")):
            raise HarnessError("El directorio de corrida debe quedar fuera de todo repositorio Git.")

    if os.path.lexists(str(requested)):
        raise FileExistsError(f"El directorio de corrida ya existe; no se reutiliza: {requested}")
    os.mkdir(requested, 0o700)
    return requested


def resolve_engine_path(raw_path: str) -> Path:
    reject_engine_storage_path(raw_path)
    expanded = os.path.expanduser(raw_path)
    if not Path(expanded).is_absolute():
        raise HarnessError("--engine debe ser una ruta absoluta bajo $HOME.")
    requested = Path(os.path.abspath(expanded))
    home = Path(os.path.abspath(str(Path.home())))
    if not is_within(requested, home):
        raise HarnessError("--engine debe estar bajo $HOME; no se accede a almacenamiento compartido.")
    if home.is_symlink():
        raise HarnessError("No se admite un HOME simbólico para resolver --engine.")
    cursor = home
    for component in requested.relative_to(home).parts:
        cursor = cursor / component
        if cursor.is_symlink():
            raise HarnessError("No se admiten symlinks en la ruta de --engine.")
    resolved = requested.resolve(strict=True)
    if not is_within(resolved, home.resolve(strict=True)):
        raise HarnessError("La ruta resuelta de --engine sale de $HOME.")
    if resolved.name != EXPECTED_ENGINE_BASENAME:
        raise HarnessError(f"--engine debe nombrar {EXPECTED_ENGINE_BASENAME}.")
    if not resolved.is_file():
        raise HarnessError("--engine no es un archivo regular.")
    return resolved


def probe_android_api_level() -> tuple[int | None, dict[str, str] | None]:
    """Lee ro.build.version.sdk sin shell y falla cerradamente ante cualquier anomalía."""
    try:
        completed = subprocess.run(
            ["/system/bin/getprop", "ro.build.version.sdk"],
            shell=False,
            capture_output=True,
            text=True,
            encoding="utf-8",
            timeout=ANDROID_API_PROBE_TIMEOUT_SECONDS,
            check=False,
        )
        if completed.returncode != 0:
            stderr = completed.stderr.strip()
            detail = f"; stderr={stderr[:500]!r}" if stderr else ""
            raise RuntimeError(
                f"getprop ro.build.version.sdk terminó con código {completed.returncode}{detail}"
            )

        output = completed.stdout.strip()
        if not output or not output.isascii() or not output.isdecimal():
            raise ValueError(
                "getprop ro.build.version.sdk debe devolver un entero decimal ASCII positivo."
            )
        android_api = int(output, 10)
        if android_api <= 0:
            raise ValueError("getprop ro.build.version.sdk debe ser mayor que cero.")
        return android_api, None
    except Exception as exc:
        return None, error_info(exc)


def environment_report() -> tuple[dict[str, Any], Any, Any, bool]:
    """Importa dependencias y evalúa las condiciones obligatorias de ejecución."""
    import numpy as np
    import soundfile as sf

    android_api, android_api_error = probe_android_api_level()

    prefix = os.environ.get("PREFIX", "")
    machine = platform.machine().lower()
    checks = {
        "python_exact": sys.version.split()[0] == EXPECTED_RUNTIME["python"],
        "cpython": platform.python_implementation() == "CPython",
        "numpy_exact": getattr(np, "__version__", None) == EXPECTED_RUNTIME["numpy"],
        "soundfile_exact": getattr(sf, "__version__", None) == EXPECTED_RUNTIME["soundfile"],
        "aarch64": machine in EXPECTED_RUNTIME["machine"],
        "android_api_36": android_api == EXPECTED_RUNTIME["android_api"],
        "termux_prefix": prefix.replace("\\", "/").endswith(
            EXPECTED_RUNTIME["termux_prefix_suffix"]
        ),
    }
    report = {
        "python": sys.version.split()[0],
        "python_implementation": platform.python_implementation(),
        "platform": platform.platform(),
        "system": platform.system(),
        "release": platform.release(),
        "machine": platform.machine(),
        "android_api_level": android_api,
        "android_api_probe_error": android_api_error,
        "termux_prefix_observed": prefix,
        "numpy": getattr(np, "__version__", "UNKNOWN"),
        "soundfile": getattr(sf, "__version__", "UNKNOWN"),
        "libsndfile": getattr(sf, "__libsndfile_version__", "UNKNOWN"),
        "checks": checks,
        "target_environment_match": all(checks.values()),
    }
    return report, np, sf, all(checks.values())


def write_fixture_wav(path: Path, payload: bytearray) -> None:
    # Exclusivo: nunca sobrescribe ni trunca una entrada preexistente.
    with path.open("xb") as raw:
        with wave.open(raw, "wb") as output:
            output.setnchannels(N_CHANNELS)
            output.setsampwidth(2)
            output.setframerate(SAMPLE_RATE)
            output.writeframes(payload)


def create_deterministic_fixture(root: Path) -> dict[str, Any]:
    """Genera mix = vocal + instrumental en PCM16 mediante aritmética entera."""
    payloads = {
        "mix": bytearray(N_FRAMES * N_CHANNELS * 2),
        "vocal": bytearray(N_FRAMES * N_CHANNELS * 2),
        "instrumental": bytearray(N_FRAMES * N_CHANNELS * 2),
    }
    mix_sum_sq = 0
    mix_peak = 0
    for frame in range(N_FRAMES):
        vocal_l = ((frame * 127 + 17) % 6_001) - 3_000
        vocal_r = ((frame * 193 + 29) % 5_001) - 2_500
        inst_l = ((frame * 337 + 11) % 7_001) - 3_500
        inst_r = ((frame * 223 + 43) % 4_001) - 2_000
        mix_l = vocal_l + inst_l
        mix_r = vocal_r + inst_r
        if not (-32_768 <= mix_l <= 32_767 and -32_768 <= mix_r <= 32_767):
            raise AssertionError("El generador excedió el rango PCM16.")
        offset = frame * N_CHANNELS * 2
        struct.pack_into("<hh", payloads["vocal"], offset, vocal_l, vocal_r)
        struct.pack_into("<hh", payloads["instrumental"], offset, inst_l, inst_r)
        struct.pack_into("<hh", payloads["mix"], offset, mix_l, mix_r)
        mix_sum_sq += mix_l * mix_l + mix_r * mix_r
        mix_peak = max(mix_peak, abs(mix_l), abs(mix_r))

    paths: dict[str, Path] = {}
    for name in ("mix", "vocal", "instrumental"):
        path = root / f"synthetic_{name}.wav"
        write_fixture_wav(path, payloads[name])
        paths[name] = path

    return {
        "format": "WAV / PCM_16 / little-endian",
        "generation": "integer modular arithmetic; no RNG or external samples",
        "frames": N_FRAMES,
        "duration_seconds": DURATION_NUMERATOR / DURATION_DENOMINATOR,
        "sample_rate": SAMPLE_RATE,
        "channels": N_CHANNELS,
        "identity": "mix[n,c] == vocal[n,c] + instrumental[n,c] before PCM encoding",
        "mix_peak_pcm16": mix_peak,
        "mix_rms_normalized": math.sqrt(mix_sum_sq / (N_FRAMES * N_CHANNELS)) / PCM_SCALE,
        "paths": {name: str(path) for name, path in paths.items()},
        "sha256": {name: sha256_file(path) for name, path in paths.items()},
    }


def load_baseline_module(engine_path: Path, engine_bytes: bytes) -> ModuleType:
    module = ModuleType("_sdv_sdi_baseline_v3_resource_harness")
    module.__file__ = str(engine_path)
    module.__package__ = None
    code = compile(engine_bytes, str(engine_path), "exec", dont_inherit=True)
    exec(code, module.__dict__)
    return module


class ResourceTracker:
    """Registra sólo valores escalares y weakrefs; no conserva los recursos."""

    def __init__(self, np: Any, sf: Any, expected_chunks: int):
        self.np = np
        self.sf = sf
        self.expected_chunks = expected_chunks
        self.current_pass: int | None = None
        self.in_processing = False
        self.processing_returns: Counter[int] = Counter()
        self.processing_exceptions: Counter[int] = Counter()
        self.processing_outcomes: dict[int, dict[str, Any]] = {}
        self.coverage: dict[int, Counter[str]] = defaultdict(Counter)
        self.events: list[dict[str, Any]] = []
        self.errors: list[dict[str, Any]] = []
        self.chain_groups: list[dict[str, Any]] = []
        self._records: list[tuple[dict[str, Any], weakref.ReferenceType[Any] | None]] = []
        self._ordinals: Counter[tuple[int, str, str, str]] = Counter()
        self._soundfile_ids: dict[int, int] = {}
        self._pending_trace_exceptions: dict[tuple[int, str], list[int]] = defaultdict(list)

    def event(self, event_name: str, **details: Any) -> dict[str, Any]:
        row = {"sequence": len(self.events), "event": event_name}
        row.update(details)
        self.events.append(row)
        return row

    @staticmethod
    def exception_key(frame: Any, label: str) -> tuple[int, str]:
        return id(frame), label

    def record_trace_exception(self, frame: Any, label: str, argument: Any) -> dict[str, Any]:
        details = trace_error_info(argument)
        try:
            code = frame.f_code
            location = {
                "file": str(code.co_filename),
                "function": str(getattr(code, "co_qualname", code.co_name)),
                "line": int(frame.f_lineno),
                "instruction_offset": int(frame.f_lasti),
            }
        except BaseException as exc:
            location = {
                "file": None,
                "function": label,
                "line": None,
                "instruction_offset": None,
                "location_error": error_info(exc),
            }
        row = self.event(
            "trace_exception",
            pass_id=self.current_pass,
            function=label,
            type=details["type"],
            message=details["message"],
            location=location,
            classification="pending",
        )
        self._pending_trace_exceptions[self.exception_key(frame, label)].append(row["sequence"])
        return row

    def pending_exception_count(self, frame: Any, label: str) -> int:
        return len(self._pending_trace_exceptions.get(self.exception_key(frame, label), ()))

    def resolve_trace_exceptions(self, frame: Any, label: str, classification: str) -> int:
        key = self.exception_key(frame, label)
        sequences = self._pending_trace_exceptions.pop(key, [])
        for sequence in sequences:
            if 0 <= sequence < len(self.events):
                self.events[sequence]["classification"] = classification
        return len(sequences)

    def finalize_pass_observation(self, pass_id: int) -> None:
        unresolved_keys = [
            key for key, sequences in self._pending_trace_exceptions.items()
            if sequences and any(
                self.events[sequence].get("pass_id") == pass_id
                for sequence in sequences if sequence < len(self.events)
            )
        ]
        for key in unresolved_keys:
            sequences = self._pending_trace_exceptions.pop(key, [])
            for sequence in sequences:
                if 0 <= sequence < len(self.events):
                    self.events[sequence]["classification"] = "unresolved"
            self.errors.append({
                "where": key[1],
                "source": "trace_classifier",
                "pass_id": pass_id,
                "error": "no se pudo resolver el evento de excepción antes de terminar el pase",
                "exception_event_count": len(sequences),
            })

        outcome = self.processing_outcomes.get(pass_id)
        if outcome is None or outcome.get("status") in {"NOT_STARTED", "IN_PROGRESS"}:
            self.processing_outcomes[pass_id] = {
                "status": "INCOMPLETE",
                "detail": "run_processing no produjo un evento de retorno clasificable",
            }
            self.errors.append({
                "where": "run_processing",
                "source": "trace_classifier",
                "pass_id": pass_id,
                "error": "retorno de run_processing incompleto o no observado",
            })
            self.event(
                "processing_outcome",
                pass_id=pass_id,
                status="INCOMPLETE",
                detail="run_processing no produjo un evento de retorno clasificable",
            )

    def _safe_meta(self, obj: Any) -> tuple[str, dict[str, Any]]:
        cls = type(obj)
        qualified = f"{getattr(cls, '__module__', '?')}.{getattr(cls, '__qualname__', cls.__name__)}"
        metadata: dict[str, Any] = {}
        if isinstance(obj, self.np.ndarray):
            try:
                metadata["shape"] = [int(v) for v in obj.shape]
                metadata["dtype"] = str(obj.dtype)
                metadata["nbytes"] = int(obj.nbytes)
            except BaseException as exc:
                self.errors.append({"where": "array_metadata", **error_info(exc)})
        return qualified, metadata

    def capture(
        self,
        obj: Any,
        label: str,
        category: str,
        *,
        path: str | None = None,
        chain_group: int | None = None,
    ) -> int:
        if self.current_pass is None or not self.in_processing:
            self.errors.append({"where": label, "error": "captura fuera del procesamiento observado"})
            return -1
        qualified, extra = self._safe_meta(obj)
        ordinal_key = (self.current_pass, label, category, qualified)
        ordinal = self._ordinals[ordinal_key]
        self._ordinals[ordinal_key] += 1
        number = len(self._records)
        row: dict[str, Any] = {
            "number": number,
            "pass": self.current_pass,
            "label": label,
            "category": category,
            "type": qualified,
            "ordinal": ordinal,
            "path": path,
            "chain_group": chain_group,
            "weakref_supported": True,
        }
        row.update(extra)
        try:
            reference = weakref.ref(obj)
        except TypeError as exc:
            reference = None
            row["weakref_supported"] = False
            row["weakref_error"] = error_info(exc)
        self._records.append((row, reference))
        if category == "soundfile_handle":
            self._soundfile_ids[id(obj)] = number
        self.coverage[self.current_pass][f"capture:{category}"] += 1
        self.event("capture", number=number, pass_id=self.current_pass, label=label, category=category)
        return number

    def _record_chain_node(
        self,
        current: Any,
        label: str,
        chain_group: int,
        node_index: int,
    ) -> tuple[Any | None, bool, str]:
        if isinstance(current, self.np.ndarray):
            is_memmap = isinstance(current, self.np.memmap)
            category = "array_memmap" if is_memmap else ("array_root" if node_index == 0 else "array_base")
            next_obj = current.base
            if is_memmap:
                try:
                    backing = getattr(current, "_mmap", None)
                except BaseException as exc:
                    self.errors.append({"where": label, **error_info(exc)})
                    backing = None
                if backing is not None:
                    self.capture(backing, label + ".memmap_backing", "mapping_backing", chain_group=chain_group)
            return next_obj, True, category
        if isinstance(current, memoryview):
            try:
                next_obj = current.obj
            except BaseException as exc:
                self.errors.append({"where": label, **error_info(exc)})
                return None, False, "memoryview"
            return next_obj, True, "memoryview"
        if isinstance(current, mmap.mmap):
            return None, True, "mmap_backing"
        return None, False, "unsupported_base"

    def capture_array_chain(self, obj: Any, label: str) -> None:
        if not isinstance(obj, self.np.ndarray):
            self.errors.append({"where": label, "error": "el retorno observado no es ndarray"})
            return
        if self.current_pass is None or not self.in_processing:
            self.errors.append({"where": label, "error": "cadena fuera del procesamiento observado"})
            return
        group_id = len(self.chain_groups)
        seen_ids: set[int] = set()
        current: Any | None = obj
        node_index = 0
        complete = True
        nodes: list[int] = []
        while current is not None:
            current_id = id(current)
            if current_id in seen_ids:
                complete = False
                self.errors.append({"where": label, "error": "ciclo detectado en la cadena base"})
                break
            seen_ids.add(current_id)
            next_obj, node_supported, category = self._record_chain_node(
                current, label, group_id, node_index
            )
            number = self.capture(
                current,
                f"{label}.chain[{node_index}]",
                category,
                chain_group=group_id,
            )
            if number >= 0:
                nodes.append(number)
            if not node_supported:
                complete = False
            # El observador conserva sólo weakrefs/metadatos; el temporal se
            # suelta antes de seguir el siguiente eslabón.
            del current
            current = next_obj
            node_index += 1
        self.chain_groups.append({
            "group": group_id,
            "pass": self.current_pass,
            "label": label,
            "nodes": nodes,
            "complete": complete,
        })
        self.event("base_chain", group=group_id, pass_id=self.current_pass, label=label, complete=complete)

    def capture_owner(self, obj: Any, label: str, attributes: tuple[str, ...] = ()) -> None:
        self.capture(obj, label, "owner")
        for attribute in attributes:
            try:
                value = getattr(obj, attribute)
            except BaseException as exc:
                self.errors.append({"where": label + "." + attribute, **error_info(exc)})
                continue
            if isinstance(value, self.np.ndarray):
                self.capture_array_chain(value, label + "." + attribute)
            # No se conservan otros atributos del owner: listas, callbacks y
            # acumuladores se describen estáticamente en la documentación.

    def soundfile_number(self, obj: Any) -> int | None:
        number = self._soundfile_ids.get(id(obj))
        if number is None:
            return None
        row, reference = self._records[number]
        if reference is None:
            return None
        try:
            return number if reference() is obj else None
        except BaseException:
            return None

    @staticmethod
    def read_state(obj: Any, attribute: str) -> tuple[Any, dict[str, str] | None]:
        try:
            value = getattr(obj, attribute)
            if isinstance(value, (bool, int, float, str)) or value is None:
                return value, None
            return repr(value)[:200], None
        except BaseException as exc:
            return "UNKNOWN", error_info(exc)

    def snapshot(self, pass_id: int, stage: str) -> dict[str, Any]:
        rows: list[dict[str, Any]] = []
        for metadata, reference in self._records:
            if metadata["pass"] != pass_id:
                continue
            row = dict(metadata)
            if reference is None:
                row["alive"] = "UNKNOWN"
                rows.append(row)
                continue
            obj = reference()
            row["alive"] = obj is not None
            if obj is not None and row["category"] == "soundfile_handle":
                closed, state_error = self.read_state(obj, "closed")
                row["closed_at_snapshot"] = closed
                if state_error:
                    row["state_error"] = state_error
            elif obj is not None and row["category"] in ("mmap_backing", "mapping_backing"):
                closed, state_error = self.read_state(obj, "closed")
                row["closed_at_snapshot"] = closed
                if state_error:
                    row["state_error"] = state_error
            # Quitar siempre la referencia fuerte temporal antes de la próxima
            # fila. La instantánea conserva sólo valores serializables.
            del obj
            rows.append(row)
        return {
            "stage": stage,
            "pass": pass_id,
            "process_alive": True,
            "pid": os.getpid(),
            "gc_enabled": gc.isenabled(),
            "objects": rows,
            "event_count": len(self.events),
        }


def processing_return_assessment(
    frame: Any, result: Any, exception_count: int
) -> tuple[str, str | None, str | None, str | None]:
    issue = processing_result_issue(result)
    if issue is None:
        classification = "captured_then_expected_return" if exception_count else None
        return "RETURNED_EXPECTED", classification, None, None

    issue_status, detail = issue
    if exception_count and result is None:
        normal_return = frame_return_opcode(frame)
        if normal_return is False:
            return (
                "ESCAPED_EXCEPTION",
                "escaped_from_run_processing",
                "run_processing terminó por excepción sin devolver el dict esperado",
                "engine",
            )
        if normal_return is None:
            return (
                "UNKNOWN",
                "unknown_return_outcome",
                "no se pudo distinguir excepción escapada de retorno None",
                "trace_classifier",
            )
        return "UNEXPECTED_RETURN", "captured_then_unexpected_return", detail, "engine"

    classification = "captured_then_unexpected_return" if exception_count else None
    return issue_status, classification, detail, "engine"


def instrumented_return_assessment(
    action: str, target: dict[str, Any], frame: Any, result: Any, tracker: ResourceTracker
) -> tuple[str, str | None, str | None]:
    """Clasifica excepciones de targets no-run_processing sin asumir que todo trace es fatal."""
    label = target["label"]
    if action == "array_return":
        if label == "apply_mask":
            ndarray_type = getattr(tracker.np, "ndarray", None)
            expected = (
                isinstance(result, tuple)
                and len(result) >= 2
                and isinstance(ndarray_type, type)
                and isinstance(result[0], ndarray_type)
                and isinstance(result[1], ndarray_type)
            )
        else:
            ndarray_type = getattr(tracker.np, "ndarray", None)
            expected = isinstance(ndarray_type, type) and isinstance(result, ndarray_type)
        if expected:
            return "captured_then_expected_return", None, None
        if result is None:
            normal_return = frame_return_opcode(frame)
            if normal_return is False:
                return "escaped_from_instrumented_function", "engine", "la excepción salió del frame instrumentado"
            if normal_return is None:
                return (
                    "unknown_return_classification",
                    "trace_classifier",
                    "no se pudo distinguir retorno None de desenrollado por excepción",
                )
        return "captured_then_unexpected_return", "engine", "retorno incompatible tras excepción"

    if action in {"owner_init", "owner_method", "soundfile_init", "soundfile_close"}:
        if result is not None:
            return "captured_then_unexpected_return", "engine", "retorno distinto de None tras excepción"
        normal_return = frame_return_opcode(frame)
        if normal_return is True:
            return "captured_then_expected_return", None, None
        if normal_return is False:
            return "escaped_from_instrumented_function", "engine", "la excepción salió del frame instrumentado"
        return (
            "unknown_return_classification",
            "trace_classifier",
            "no se pudo distinguir retorno normal None de desenrollado por excepción",
        )

    return "unknown_return_classification", "trace_classifier", "contrato de retorno no definido"


def build_trace(engine: ModuleType, sf: Any, tracker: ResourceTracker) -> tuple[Callable[..., Any], dict[str, Any]]:
    """Crea sondas de trace por code object sin envolver funciones/clases."""
    targets: dict[Any, list[dict[str, Any]]] = defaultdict(list)
    availability: dict[str, bool] = {}

    def add(label: str, function: Any, action: str, **details: Any) -> None:
        code = getattr(function, "__code__", None)
        availability[label] = code is not None
        if code is not None:
            targets[code].append({"label": label, "action": action, **details})

    add("run_processing", engine.run_processing, "processing")
    for name in ("read_span", "stft_span", "consensus", "apply_mask"):
        add(name, getattr(engine, name), "array_return", function_name=name)

    owner_specs = (
        (engine.FramePlan, "FramePlan", ("window", "win_sq")),
        (engine.OlaStream, "OlaStream", ("carry_y", "carry_w")),
        (engine.SisrAccum, "SisrAccum", ("n", "se", "sr", "see", "srr", "ser")),
        (engine.PearsonAccum, "PearsonAccum", ()),
        (engine.OnsetAccum, "OnsetAccum", ()),
        (engine.BandAccum, "BandAccum", ("energy",)),
    )
    for cls, label, attributes in owner_specs:
        add(label + ".__init__", cls.__init__, "owner_init", owner_label=label, attributes=attributes)

    add("OlaStream.push", engine.OlaStream.push, "owner_method", method_name="push")
    add("OlaStream.flush", engine.OlaStream.flush, "owner_method", method_name="flush")
    add("SoundFile.__init__", sf.SoundFile.__init__, "soundfile_init")
    add("SoundFile.close", sf.SoundFile.close, "soundfile_close")

    def trace(frame: Any, event: str, argument: Any) -> Any:
        descriptors = targets.get(frame.f_code)
        if not descriptors:
            return None
        if event == "call":
            frame.f_trace_lines = False
            frame.f_trace_opcodes = False
        for target in descriptors:
            action = target["action"]
            label = target["label"]
            pending_count = tracker.pending_exception_count(frame, label)
            trace_exception: dict[str, Any] | None = None
            try:
                if event == "exception":
                    trace_exception = tracker.record_trace_exception(frame, label, argument)
                    if action == "processing" and tracker.current_pass is not None:
                        tracker.processing_exceptions[tracker.current_pass] += 1

                elif event == "return" and action == "processing":
                    status, classification, detail, error_source = processing_return_assessment(
                        frame, argument, pending_count
                    )
                    if pending_count:
                        tracker.resolve_trace_exceptions(frame, label, classification or "unknown_return_outcome")
                    if status != "RETURNED_EXPECTED":
                        tracker.errors.append({
                            "where": label,
                            "source": error_source or "engine",
                            "pass_id": tracker.current_pass,
                            "error": detail or "run_processing no devolvió el resultado esperado",
                            "exception_event_count": pending_count,
                        })

                    return_type = type(argument).__name__
                    outcome: dict[str, Any] = {
                        "status": status,
                        "return_type": return_type,
                        "exception_event_count": pending_count,
                    }
                    if detail:
                        outcome["detail"] = detail
                    if tracker.current_pass is not None:
                        pass_id = tracker.current_pass
                        tracker.processing_outcomes[pass_id] = outcome
                        if status == "RETURNED_EXPECTED":
                            tracker.processing_returns[pass_id] += 1
                            tracker.event(
                                "processing_return",
                                pass_id=pass_id,
                                exception_event_count=pending_count,
                            )
                        else:
                            return_event = (
                                "processing_return_without_result"
                                if argument is None else "processing_return_unexpected"
                            )
                            tracker.event(
                                return_event,
                                pass_id=pass_id,
                                status=status,
                                return_type=return_type,
                                exception_event_count=pending_count,
                                detail=detail,
                            )
                        tracker.event("processing_outcome", pass_id=pass_id, **outcome)
                    else:
                        tracker.errors.append({
                            "where": label,
                            "source": "trace_classifier",
                            "pass_id": None,
                            "error": "retorno observado fuera de un pase activo",
                        })

                elif event == "return" and pending_count:
                    classification, error_source, detail = instrumented_return_assessment(
                        action, target, frame, argument, tracker
                    )
                    tracker.resolve_trace_exceptions(frame, label, classification)
                    if classification != "captured_then_expected_return":
                        tracker.errors.append({
                            "where": label,
                            "source": error_source or "trace_classifier",
                            "pass_id": tracker.current_pass,
                            "error": detail or classification,
                            "exception_event_count": pending_count,
                        })

                if action == "processing":
                    if event == "call":
                        if tracker.in_processing:
                            tracker.errors.append({
                                "where": label,
                                "source": "instrumentation",
                                "pass_id": tracker.current_pass,
                                "error": "llamada reentrante",
                            })
                        tracker.in_processing = True
                        if tracker.current_pass is not None:
                            tracker.processing_outcomes[tracker.current_pass] = {"status": "IN_PROGRESS"}
                        tracker.event("processing_start", pass_id=tracker.current_pass)
                    elif event == "exception":
                        tracker.event(
                            "processing_exception",
                            pass_id=tracker.current_pass,
                            trace_event_sequence=(trace_exception or {}).get("sequence"),
                        )
                    elif event == "return":
                        tracker.in_processing = False
                    continue

                if not tracker.in_processing or tracker.current_pass is None:
                    continue

                if action == "array_return":
                    if event == "return":
                        tracker.coverage[tracker.current_pass][label] += 1
                        if label == "apply_mask":
                            if not isinstance(argument, tuple) or len(argument) < 2:
                                tracker.errors.append({"where": label, "error": "retorno no compatible con (Xsdv, Xsdi, diag)"})
                            else:
                                tracker.capture_array_chain(argument[0], "apply_mask.return[0]")
                                tracker.capture_array_chain(argument[1], "apply_mask.return[1]")
                        else:
                            tracker.capture_array_chain(argument, label + ".return[0]")
                    elif event == "exception":
                        tracker.coverage[tracker.current_pass][label + ".exception"] += 1

                elif action == "owner_init":
                    if event == "return":
                        tracker.coverage[tracker.current_pass][label] += 1
                        owner = frame.f_locals.get("self")
                        if owner is None:
                            tracker.errors.append({"where": label, "error": "self no disponible al retornar __init__"})
                        else:
                            tracker.capture_owner(owner, target["owner_label"], target["attributes"])
                    elif event == "exception":
                        tracker.coverage[tracker.current_pass][label + ".exception"] += 1

                elif action == "owner_method":
                    if event == "return":
                        tracker.coverage[tracker.current_pass][label] += 1
                        owner = frame.f_locals.get("self")
                        if owner is None:
                            tracker.errors.append({"where": label, "error": "self no disponible al retornar método"})
                        else:
                            tracker.capture_owner(owner, "OlaStream." + target["method_name"] + ".owner", ("carry_y", "carry_w"))
                    elif event == "exception":
                        tracker.coverage[tracker.current_pass][label + ".exception"] += 1

                elif action == "soundfile_init":
                    if event == "return":
                        tracker.coverage[tracker.current_pass][label] += 1
                        obj = frame.f_locals.get("self")
                        if obj is None:
                            tracker.errors.append({"where": label, "error": "self no disponible al retornar SoundFile.__init__"})
                        else:
                            raw_name, _ = tracker.read_state(obj, "name")
                            path = raw_name if isinstance(raw_name, str) else None
                            tracker.capture(obj, "SoundFile", "soundfile_handle", path=path)
                            tracker.event("soundfile_init_return", pass_id=tracker.current_pass, path=path)
                    elif event == "exception":
                        tracker.coverage[tracker.current_pass][label + ".exception"] += 1
                        tracker.event(
                            "soundfile_init_exception",
                            pass_id=tracker.current_pass,
                            trace_event_sequence=(trace_exception or {}).get("sequence"),
                        )

                elif action == "soundfile_close":
                    obj = frame.f_locals.get("self")
                    number = tracker.soundfile_number(obj) if obj is not None else None
                    if event == "call":
                        tracker.coverage[tracker.current_pass][label + ".attempt"] += 1
                        tracker.event("soundfile_close_attempt", pass_id=tracker.current_pass, number=number)
                    elif event == "return":
                        closed, state_error = tracker.read_state(obj, "closed") if obj is not None else ("UNKNOWN", {"type": "MissingSelf", "message": "self no disponible"})
                        if pending_count:
                            tracker.event("soundfile_close_return_after_exception", pass_id=tracker.current_pass, number=number, closed=closed, state_error=state_error, exception_event_count=pending_count)
                        else:
                            tracker.coverage[tracker.current_pass][label + ".return"] += 1
                            tracker.event("soundfile_close_return", pass_id=tracker.current_pass, number=number, closed=closed, state_error=state_error)
                    elif event == "exception":
                        tracker.coverage[tracker.current_pass][label + ".exception"] += 1
                        tracker.event(
                            "soundfile_close_exception",
                            pass_id=tracker.current_pass,
                            number=number,
                            trace_event_sequence=(trace_exception or {}).get("sequence"),
                        )
            except BaseException as exc:
                # El trace hook no debe hacer que el motor cambie de ruta.
                # El fallo del observador bloquea cualquier PASS_LIMITED.
                tracker.errors.append({
                    "where": label,
                    "source": "instrumentation",
                    "pass_id": tracker.current_pass,
                    **error_info(exc),
                })

        return trace

    return trace, availability


def summarize_result(result: dict[str, Any]) -> dict[str, Any]:
    reconstruction = result.get("reconstruction") or {}
    def finite_or_none(value: Any) -> float | None:
        try:
            number = float(value)
        except (TypeError, ValueError, OverflowError):
            return None
        return number if math.isfinite(number) else None

    try:
        reconstruction_samples = int(reconstruction.get("n_samples", -1))
    except (TypeError, ValueError, OverflowError):
        reconstruction_samples = -1
    try:
        n_frames = int(result.get("n_frames", -1))
    except (TypeError, ValueError, OverflowError):
        n_frames = -1
    return {
        "branch": str(result.get("branch", "UNKNOWN")),
        "consensus_method": str(result.get("consensus_method", "UNKNOWN")),
        "n_frames": n_frames,
        "reconstruction": {
            "metric": str(reconstruction.get("metric", "UNKNOWN")),
            "value_db": finite_or_none(reconstruction.get("value_db")),
            "rms_error": finite_or_none(reconstruction.get("rms_error")),
            "n_samples": reconstruction_samples,
            "method": str(reconstruction.get("method", "UNKNOWN")),
        },
    }


def invoke_and_release_result(engine: ModuleType, arguments: tuple[Any, ...]) -> dict[str, Any]:
    """Obtiene un resumen escalar y suelta result antes de volver al observador."""
    result = engine.run_processing(*arguments)
    summary = summarize_result(result)
    del result
    return summary


def expected_coverage(n_chunks: int) -> dict[str, int]:
    return {
        "run_processing_return": 1,
        "FramePlan.__init__": 1,
        "OlaStream.__init__": 2,
        "SisrAccum.__init__": 2,
        "PearsonAccum.__init__": 2,
        "OnsetAccum.__init__": 2,
        "BandAccum.__init__": 2,
        "SoundFile.__init__": 3,
        "SoundFile.close_return": 3,
        "stft_span": 3 * n_chunks,
        "consensus": 2 * n_chunks,
        "apply_mask": n_chunks,
        "OlaStream.push": 2 * n_chunks,
        "OlaStream.flush": 2,
        "read_span": 3 * n_chunks,
    }


def coverage_check(tracker: ResourceTracker, pass_id: int, expected: dict[str, int]) -> dict[str, Any]:
    counts = tracker.coverage[pass_id]
    observed = {
        "run_processing_return": tracker.processing_returns[pass_id],
        "FramePlan.__init__": counts["FramePlan.__init__"],
        "OlaStream.__init__": counts["OlaStream.__init__"],
        "SisrAccum.__init__": counts["SisrAccum.__init__"],
        "PearsonAccum.__init__": counts["PearsonAccum.__init__"],
        "OnsetAccum.__init__": counts["OnsetAccum.__init__"],
        "BandAccum.__init__": counts["BandAccum.__init__"],
        "SoundFile.__init__": counts["SoundFile.__init__"],
        "SoundFile.close_return": counts["SoundFile.close.return"],
        "stft_span": counts["stft_span"],
        "consensus": counts["consensus"],
        "apply_mask": counts["apply_mask"],
        "OlaStream.push": counts["OlaStream.push"],
        "OlaStream.flush": counts["OlaStream.flush"],
        "read_span": counts["read_span"],
    }
    missing: dict[str, dict[str, int]] = {}
    for name, minimum in expected.items():
        actual = observed.get(name, 0)
        if actual < minimum:
            missing[name] = {"minimum": minimum, "observed": actual}
    return {"pass": pass_id, "observed": observed, "missing": missing, "complete": not missing}


def signature(row: dict[str, Any]) -> tuple[Any, ...]:
    return (row.get("label"), row.get("category"), row.get("type"), row.get("ordinal"))


def alive_signatures(snapshot: dict[str, Any], categories: set[str] | None = None) -> set[tuple[Any, ...]]:
    return {
        signature(row)
        for row in snapshot["objects"]
        if row.get("alive") is True and (categories is None or row.get("category") in categories)
    }


def live_resource_signatures(snapshot: dict[str, Any]) -> set[tuple[Any, ...]]:
    """Incluye recursos/backings vivos, no meros wrappers SoundFile ya cerrados."""
    resource_categories = {
        "owner", "array_root", "array_base", "array_memmap", "memoryview",
        "mmap_backing", "mapping_backing", "unsupported_base",
    }
    live: set[tuple[Any, ...]] = set()
    for row in snapshot["objects"]:
        if row.get("alive") is not True:
            continue
        category = row.get("category")
        if category in resource_categories:
            live.add(signature(row))
        elif category == "soundfile_handle" and row.get("closed_at_snapshot") is False:
            live.add(signature(row))
    return live


def open_handle_signatures(snapshot: dict[str, Any]) -> set[tuple[Any, ...]]:
    return {
        signature(row)
        for row in snapshot["objects"]
        if row.get("category") == "soundfile_handle"
        and row.get("alive") is True
        and row.get("closed_at_snapshot") is False
    }


def classify_verdicts(
    snapshots: list[dict[str, Any]],
    coverage: list[dict[str, Any]],
    availability: dict[str, bool],
    tracker: ResourceTracker,
    functional: dict[str, Any],
) -> dict[str, Any]:
    if len(snapshots) != EXPECTED_PASSES:
        return {
            "F-A": {"status": "UNKNOWN", "reason": "No se completaron las dos observaciones requeridas."},
            "F-B": {"status": "UNKNOWN", "reason": "No se completaron las dos observaciones requeridas."},
            "global_engine_status": "UNKNOWN",
        }

    instrumentation_available = all(availability.values())
    complete_coverage = all(item["complete"] for item in coverage)
    weakref_unknown = any(
        not row.get("weakref_supported", False)
        for snapshot in snapshots
        for row in snapshot["objects"]
    )
    blocking_observation_errors = bool(tracker.errors)
    process_ok = all(
        tracker.processing_returns[p] == 1
        and tracker.processing_outcomes.get(p, {}).get("status") == "RETURNED_EXPECTED"
        for p in (1, 2)
    )

    live_a = [alive_signatures(snap) for snap in snapshots]
    repeated_a = live_a[0] & live_a[1]
    any_live_a = bool(live_a[0] or live_a[1])
    fa_problems = (
        not instrumentation_available or not complete_coverage or weakref_unknown
        or blocking_observation_errors or not process_ok
        or functional.get("status") != "PASS_LIMITED"
    )
    if fa_problems:
        fa_status = "UNKNOWN"
        fa_reason = "Cobertura, weakrefs, retorno esperado, observación/procesamiento o comprobación funcional incompletos."
    elif repeated_a:
        fa_status = "FAIL"
        fa_reason = "La misma firma de captura sigue viva inmediatamente después de ambas corridas; el harness soltó el resultado y conserva sólo weakrefs."
    elif any_live_a:
        fa_status = "UNKNOWN"
        fa_reason = "Se observó al menos un objeto vivo en una sola fotografía; no se atribuye fuga reproducible."
    else:
        fa_status = "PASS_LIMITED"
        fa_reason = "Todas las capturas weakrefables seleccionadas estaban muertas en ambas fotografías post-retorno."

    live_b = [live_resource_signatures(snap) for snap in snapshots]
    repeated_b = live_b[0] & live_b[1]
    any_live_b = bool(live_b[0] or live_b[1])

    close_events = [event for event in tracker.events if event.get("event") == "soundfile_close_return"]
    close_errors = [event for event in tracker.events if event.get("event") == "soundfile_close_exception"]
    closes_by_pass: dict[int, list[dict[str, Any]]] = defaultdict(list)
    for event in close_events:
        if event.get("pass_id") in (1, 2):
            closes_by_pass[event["pass_id"]].append(event)
    close_complete = all(
        len(closes_by_pass[pass_id]) == 3
        and all(event.get("closed") is True and event.get("number") is not None for event in closes_by_pass[pass_id])
        for pass_id in (1, 2)
    ) and not close_errors

    chain_groups = [group for group in tracker.chain_groups if group.get("pass") in (1, 2)]
    chains_complete = bool(chain_groups) and all(group.get("complete") for group in chain_groups)
    has_mapping = any(
        row.get("category") in ("array_memmap", "mmap_backing", "mapping_backing")
        for snapshot in snapshots for row in snapshot["objects"]
    )
    open_by_pass = [open_handle_signatures(snap) for snap in snapshots]
    repeated_open_handles = open_by_pass[0] & open_by_pass[1]
    repeated_nonhandle_resources = repeated_b - repeated_open_handles
    fb_problems = (
        fa_problems or not chains_complete or not close_complete or has_mapping
    )
    if repeated_open_handles and availability.get("SoundFile.__init__") and availability.get("SoundFile.close"):
        fb_status = "FAIL"
        fb_reason = "La misma firma SoundFile permanece viva y con closed=False inmediatamente después de ambas corridas."
    elif repeated_nonhandle_resources and not fa_problems and chains_complete and not has_mapping:
        fb_status = "FAIL"
        fb_reason = "La misma firma de owner/cadena de buffers sigue viva en ambas fotografías post-retorno."
    elif fb_problems:
        fb_status = "UNKNOWN"
        fb_reason = "No se completó la observación de todas las cadenas/handles instrumentados, o apareció un mapping inesperado."
    elif any_live_b:
        fb_status = "UNKNOWN"
        fb_reason = "Se observó un recurso de la cadena/owner/handle abierto vivo en una sola fotografía."
    else:
        fb_status = "PASS_LIMITED"
        fb_reason = "Cadenas Python seleccionadas sin supervivientes y tres cierres SoundFile observados por corrida; recursos nativos no demostrados."

    return {
        "F-A": {
            "status": fa_status,
            "reason": fa_reason,
            "scope": "Objetos weakrefables capturados en run_processing; no todas las asignaciones ni el grafo completo.",
            "live_signatures_by_pass": [len(value) for value in live_a],
            "repeated_live_signatures": [list(item) for item in sorted(repeated_a, key=repr)],
        },
        "F-B": {
            "status": fb_status,
            "reason": fb_reason,
            "scope": "Cadenas ndarray.base/memoryview.obj observadas, owners seleccionados y handles SoundFile abiertos durante run_processing.",
            "chains_complete": chains_complete,
            "soundfile_close_returns_closed_true": close_complete,
            "unexpected_mapping_observed": has_mapping,
            "live_signatures_by_pass": [len(value) for value in live_b],
            "repeated_live_signatures": [list(item) for item in sorted(repeated_b, key=repr)],
            "native_soundfile_resource": "UNKNOWN_NOT_INSPECTED",
            "file_descriptor_state": "UNKNOWN_NOT_INSPECTED",
            "kernel_mappings": "UNKNOWN_NOT_INSPECTED",
        },
        "global_engine_status": "UNKNOWN",
    }


def check_functional(summary: dict[str, Any], expected_frames: int) -> dict[str, Any]:
    reconstruction = summary.get("reconstruction", {})
    rms_error = reconstruction.get("rms_error")
    frame_count_ok = reconstruction.get("n_samples") == N_FRAMES * N_CHANNELS
    branch_ok = summary.get("branch") == "normal"
    method_ok = summary.get("consensus_method") == "magnitudes_first"
    n_frames_ok = summary.get("n_frames") == expected_frames
    error_ok = isinstance(rms_error, (int, float)) and math.isfinite(rms_error) and rms_error <= RECONSTRUCTION_RMS_TOLERANCE
    passed = frame_count_ok and branch_ok and method_ok and n_frames_ok and error_ok
    return {
        "status": "PASS_LIMITED" if passed else "UNKNOWN",
        "evidence": "Métrica de reconstrucción SDV+SDI vs mix producida dentro del motor; no se escriben WAVs de salida ni se vuelve a procesar la señal.",
        "branch_normal": branch_ok,
        "consensus_magnitudes_first": method_ok,
        "expected_reconstruction_scalar_samples": N_FRAMES * N_CHANNELS,
        "observed_reconstruction_scalar_samples": reconstruction.get("n_samples"),
        "rms_error": rms_error,
        "rms_error_tolerance": RECONSTRUCTION_RMS_TOLERANCE,
        "n_frames": summary.get("n_frames"),
        "n_frames_check": n_frames_ok,
        "status_note": "Esta comprobación funcional no valida calidad de separación ni libera F-A/F-B por sí sola.",
    }


def aggregate_functional_status(
    functional_checks: list[dict[str, Any]], run_reports: list[dict[str, Any]]
) -> str:
    if len(functional_checks) != EXPECTED_PASSES or len(run_reports) != EXPECTED_PASSES:
        return "UNKNOWN"
    checks_ok = all(item.get("status") == "PASS_LIMITED" for item in functional_checks)
    returns_ok = all(
        item.get("processing_outcome", {}).get("status") == "RETURNED_EXPECTED"
        for item in run_reports
    )
    return "PASS_LIMITED" if checks_ok and returns_ok else "UNKNOWN"


def run_pass(engine: ModuleType, sf: Any, tracker: ResourceTracker, root: Path, pass_id: int) -> tuple[dict[str, Any], dict[str, Any]]:
    tracker.current_pass = pass_id
    tracker.coverage[pass_id] = Counter()
    tracker.processing_returns[pass_id] = 0
    tracker.processing_exceptions[pass_id] = 0
    tracker.processing_outcomes[pass_id] = {"status": "NOT_STARTED"}

    mix_path = root / "synthetic_mix.wav"
    vocal_path = root / "synthetic_vocal.wav"
    instrumental_path = root / "synthetic_instrumental.wav"
    mix_info = engine.FileInfo(
        str(mix_path), N_CHANNELS, SAMPLE_RATE, N_FRAMES, "PCM_16", "WAV", "synthetic mix"
    )
    pair = engine.PairMeta(
        "synthetic_pair", "synthetic", "deterministic", str(vocal_path), str(instrumental_path)
    )
    opt = SimpleNamespace(
        n_fft=N_FFT,
        hop=HOP,
        chunk_frames=CHUNK_FRAMES,
        power=1.95,
        epsilon=1.0e-12,
        mask_mode="per_channel",
        smoothing="none",
    )
    arguments = (
        opt,
        mix_info,
        [pair],
        "normal",
        "magnitudes_first",
        str(root),
        False,       # write_wavs: no WAVs de salida / no true_peak_wav
        None,        # ref_v
        None,        # ref_i
        {},          # shifts
        {},          # gains
        False,       # enable_loo
    )

    trace, availability = build_trace(engine, sf, tracker)
    if sys.getprofile() is not None or sys.gettrace() is not None:
        raise HarnessError("Hay profiler/tracer previo; no se reemplaza ni altera.")
    try:
        sys.settrace(trace)
        summary = invoke_and_release_result(engine, arguments)
    finally:
        sys.settrace(None)
        tracker.finalize_pass_observation(pass_id)
    # La función auxiliar ya retornó y su variable result fue borrada. La
    # fotografía se toma en este frame exterior, con el proceso vivo.
    snapshot = tracker.snapshot(pass_id, "post_run_processing_after_result_release")
    coverage = coverage_check(tracker, pass_id, expected_coverage(tracker.expected_chunks))
    return snapshot, {
        "summary": summary,
        "coverage": coverage,
        "availability": availability,
        "processing_outcome": dict(tracker.processing_outcomes.get(pass_id, {})),
        "processing_exception_events": tracker.processing_exceptions[pass_id],
    }


def make_not_executed_report(reason: str, root: Path, report: dict[str, Any]) -> int:
    report["execution"] = "NOT_EXECUTED"
    report["execution_reason"] = reason
    report["verdicts"] = {
        "F-A": {"status": "NOT_EXECUTED"},
        "F-B": {"status": "NOT_EXECUTED"},
        "global_engine_status": "UNKNOWN",
    }
    report["report_path"] = str(root / "harness_report.json")
    write_report(root, report)
    print(report["report_path"])
    return 1


def write_report(root: Path, report: dict[str, Any]) -> None:
    report_path = root / "harness_report.json"
    with report_path.open("x", encoding="utf-8") as output:
        json.dump(report, output, indent=2, ensure_ascii=False, sort_keys=True)
        output.write("\n")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--engine", required=True, help="Ruta absoluta al motor baseline v3 en $HOME")
    parser.add_argument(
        "--run-dir",
        required=True,
        help="Directorio nuevo en la ubicación de evidencias autorizada, fuera de cualquier Git",
    )
    args = parser.parse_args(argv)

    root = ensure_new_run_root(args.run_dir)
    report: dict[str, Any] = {
        "schema": SCHEMA,
        "harness": {
            "path": str(Path(__file__).resolve()),
            "sha256": None,
        },
        "engine": {
            "requested_path": args.engine,
            "expected_basename": EXPECTED_ENGINE_BASENAME,
            "expected_sha256": EXPECTED_ENGINE_SHA256,
            "path": None,
            "sha256": None,
        },
        "execution": "NOT_EXECUTED",
        "run_directory": str(root),
        "execution_parameters": {
            "passes": EXPECTED_PASSES,
            "n_fft": N_FFT,
            "hop": HOP,
            "chunk_frames": CHUNK_FRAMES,
            "branch": "normal",
            "consensus": "magnitudes_first",
            "write_wavs": False,
            "references": None,
            "loo": False,
            "gc_collect_called": False,
            "gc_enabled_by_harness": False,
            "proc_scanned": False,
            "unlink_or_rmdir_called": False,
        },
        "functional_check": {"status": "NOT_EXECUTED"},
        "verdicts": {
            "F-A": {"status": "NOT_EXECUTED"},
            "F-B": {"status": "NOT_EXECUTED"},
            "global_engine_status": "UNKNOWN",
        },
        "limitations": [
            "Sólo abarca code paths y recursos seleccionados de run_processing.",
            "Weakref viva/muerta describe objetos Python observados, no ausencia global de aliases ni recursos nativos.",
            "No se sondean /proc/self/maps, /proc/self/fd ni descriptores del kernel.",
            "SoundFile.close retornado con closed=True no demuestra por sí solo la liberación completa de libsndfile.",
            "No se instrumentan arrays temporales de NumPy no devueltos, todos los atributos, asignaciones internas ni excepciones fuera de los frames objetivo; la traza no cubre todas las rutas de error o interrupción.",
            "Los resultados son limitados al instrumento, al entorno exacto y a dos corridas sintéticas; no aprueban el motor ni cierran una fase.",
        ],
    }

    tracker: ResourceTracker | None = None
    snapshots: list[dict[str, Any]] = []
    run_reports: list[dict[str, Any]] = []
    try:
        report["harness"]["sha256"] = sha256_file(Path(__file__).resolve())
        engine_path = resolve_engine_path(args.engine)
        engine_bytes = engine_path.read_bytes()
        engine_hash = hashlib.sha256(engine_bytes).hexdigest()
        report["engine"].update({"path": str(engine_path), "sha256": engine_hash})
        if engine_hash != EXPECTED_ENGINE_SHA256:
            return make_not_executed_report("SHA-256 del motor no coincide con el baseline auditado.", root, report)

        environment, np, sf, environment_ok = environment_report()
        report["environment"] = environment
        if not environment_ok:
            return make_not_executed_report("El entorno no coincide con Android 16 / Termux aarch64 y versiones requeridas.", root, report)

        if sys.getprofile() is not None or sys.gettrace() is not None:
            return make_not_executed_report("Existe un profiler/tracer previo; se evita reemplazarlo.", root, report)

        fixture = create_deterministic_fixture(root)
        report["fixture"] = fixture
        engine = load_baseline_module(engine_path, engine_bytes)

        expected_frames = (N_FFT // 2 + N_FRAMES - 1) // HOP + 1
        expected_chunks = (expected_frames + CHUNK_FRAMES - 1) // CHUNK_FRAMES
        report["processing_plan"] = {
            "frames": expected_frames,
            "chunks": expected_chunks,
            "n_samples_source_per_channel": N_FRAMES,
            "stereo": True,
        }
        tracker = ResourceTracker(np, sf, expected_chunks)

        for pass_id in range(1, EXPECTED_PASSES + 1):
            snapshot, pass_report = run_pass(engine, sf, tracker, root, pass_id)
            snapshots.append(snapshot)
            run_reports.append(pass_report)

        functional_checks = [
            check_functional(item["summary"], expected_frames)
            for item in run_reports
        ]
        functional_status = aggregate_functional_status(functional_checks, run_reports)
        report["execution"] = "COMPLETED"
        report["processing_runs"] = run_reports
        report["observation"] = {
            "after_processing": snapshots,
            "events": tracker.events,
            "exception_diagnostics": [
                event for event in tracker.events if event.get("event") == "trace_exception"
            ],
            "processing_outcomes": tracker.processing_outcomes,
            "chain_groups": tracker.chain_groups,
            "observation_errors": tracker.errors,
            "instrumentation_errors": [
                error for error in tracker.errors
                if error.get("source") in (None, "instrumentation")
            ],
            "processing_errors": [
                error for error in tracker.errors if error.get("source") == "engine"
            ],
            "trace_classifier_errors": [
                error for error in tracker.errors if error.get("source") == "trace_classifier"
            ],
            "gc_enabled_during_observation": gc.isenabled(),
            "process_alive_during_observation": all(item["process_alive"] for item in snapshots),
        }
        report["functional_check"] = {
            "status": functional_status,
            "per_run": functional_checks,
            "note": "No es una validación de calidad ni una aprobación global.",
        }
        report["verdicts"] = classify_verdicts(
            snapshots,
            [item["coverage"] for item in run_reports],
            run_reports[0]["availability"],
            tracker,
            {"status": functional_status},
        )
        report["execution_reason"] = "Dos corridas sincrónicas terminadas; resultado liberado antes de cada fotografía."
        report["report_path"] = str(root / "harness_report.json")
        write_report(root, report)
        print(report["report_path"])
        print("F-A:", report["verdicts"]["F-A"]["status"])
        print("F-B:", report["verdicts"]["F-B"]["status"])
        return 2 if any(report["verdicts"][case]["status"] == "FAIL" for case in ("F-A", "F-B")) else 0

    except BaseException as exc:
        processing_started = bool(
            tracker is not None
            and any(event.get("event") == "processing_start" for event in tracker.events)
        )
        report["execution"] = "ENGINE_ERROR" if processing_started else "ERROR"
        report["exception"] = error_info(exc)
        verdict_state = "UNKNOWN" if processing_started else "NOT_EXECUTED"
        if tracker is not None:
            report["partial_processing_runs"] = run_reports
            report["partial_observation"] = {
                "after_processing": snapshots,
                "events": tracker.events,
                "exception_diagnostics": [
                    event for event in tracker.events if event.get("event") == "trace_exception"
                ],
                "processing_outcomes": tracker.processing_outcomes,
                "chain_groups": tracker.chain_groups,
                "observation_errors": tracker.errors,
                "instrumentation_errors": [
                    error for error in tracker.errors
                    if error.get("source") in (None, "instrumentation")
                ],
                "processing_errors": [
                    error for error in tracker.errors if error.get("source") == "engine"
                ],
                "trace_classifier_errors": [
                    error for error in tracker.errors if error.get("source") == "trace_classifier"
                ],
                "process_alive": True,
            }
        report["verdicts"] = {
            "F-A": {"status": verdict_state},
            "F-B": {"status": verdict_state},
            "global_engine_status": "UNKNOWN",
        }
        report["report_path"] = str(root / "harness_report.json")
        try:
            write_report(root, report)
        except BaseException as report_exc:
            print("No se pudo completar el JSON:", error_info(report_exc), file=sys.stderr)
        print("Error del harness:", error_info(exc), file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
