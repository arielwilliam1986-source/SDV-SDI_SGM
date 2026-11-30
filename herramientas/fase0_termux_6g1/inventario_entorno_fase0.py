#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Inventario pasivo de entorno para Fase 0 (Android 16 / HyperOS / Termux aarch64).

Propósito:
- Registrar versión de Python, arquitectura, kernel/uname y versiones de bibliotecas
  relevantes (`soundfile`, `libsndfile`, `numpy`, `cffi`, `scipy`, `matplotlib`)
  cuando el usuario lo invoque explícitamente con `--recolectar-inventario`.
- NO importa ni ejecuta ninguna sonda (`PC-01`, `PC-02`, `PC-03`).
- NO crea archivos temporales ni modifica el entorno.
- Al importarse como módulo no ejecuta ninguna acción.
"""

import argparse
import importlib
import json
import os
import platform
import sys
import time

TOOL_ID = "FASE0-INVENTARIO-ENTORNO"
TOOL_VERSION = "1.0.0"

FORBIDDEN_ENV_DUMP = True  # Nunca volcar variables personales ni rutas privadas completas


def build_plan_description():
    return {
        "tool_id": TOOL_ID,
        "tool_version": TOOL_VERSION,
        "status": "NOT_EXECUTED",
        "purpose": (
            "Inventario pasivo de versiones de plataforma, arquitectura y "
            "bibliotecas instaladas en Termux/Android sin ejecutar sondas PC-01..PC-03."
        ),
        "operations_if_authorized": [
            "Leer metadatos de proceso Python (sys.version, platform.uname, machine).",
            "Comprobar presencia booleana de indicadores de entorno Termux/Android "
            "(TERMUX_VERSION, PREFIX, ANDROID_ROOT) sin exponer variables privadas.",
            "Importar de forma aislada numpy, cffi, soundfile, scipy y matplotlib "
            "únicamente para consultar sus cadenas de versión.",
            "Emitir JSON estructurado por salida estándar (cero creación de archivos temporales).",
        ],
        "probes_executed": [],
    }


def _probe_module_version(mod_name):
    try:
        mod = importlib.import_module(mod_name)
    except ImportError as exc:
        return {"available": False, "version": None, "detail": f"ImportError: {exc}"}
    except Exception as exc:
        return {
            "available": None,
            "version": None,
            "detail": f"Error al importar ({type(exc).__name__}): {exc}",
        }
    ver = getattr(mod, "__version__", None)
    extra = {}
    if mod_name == "soundfile":
        extra["libsndfile_version"] = getattr(mod, "__libsndfile_version__", None)
        extra["has_cffi_handles"] = bool(
            hasattr(mod, "_ffi") and hasattr(mod, "_snd")
        )
    return {"available": True, "version": str(ver) if ver is not None else None, **extra}


def collect_inventory():
    uname = platform.uname()
    prefix_val = os.environ.get("PREFIX", "")
    is_termux_prefix = bool(prefix_val and "com.termux" in prefix_val)

    modules = {}
    for name in ("numpy", "cffi", "soundfile", "scipy", "matplotlib"):
        modules[name] = _probe_module_version(name)

    return {
        "tool_id": TOOL_ID,
        "tool_version": TOOL_VERSION,
        "timestamp_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "status": "PASS" if modules["soundfile"].get("available") is True else "UNKNOWN",
        "note": (
            "Inventario meramente informativo de versiones; NO demuestra viabilidad "
            "de PC-01, PC-02 ni PC-03."
        ),
        "probes_executed": [],
        "platform": {
            "sys_platform": sys.platform,
            "python_version": sys.version,
            "python_implementation": platform.python_implementation(),
            "machine": uname.machine,
            "system": uname.system,
            "release": uname.release,
            "libc_ver": list(platform.libc_ver()),
            "pointer_bits": 64 if sys.maxsize > 2**32 else 32,
        },
        "termux_indicators": {
            "termux_version": os.environ.get("TERMUX_VERSION"),
            "has_termux_prefix": is_termux_prefix,
            "has_android_root_env": "ANDROID_ROOT" in os.environ,
            "has_android_data_env": "ANDROID_DATA" in os.environ,
        },
        "dependencies": modules,
    }


def build_arg_parser():
    parser = argparse.ArgumentParser(
        prog="inventario_entorno_fase0.py",
        description="Inventario pasivo de entorno para Fase 0 (sin ejecutar sondas).",
    )
    parser.add_argument(
        "--plan",
        action="store_true",
        help="Muestra qué operaciones realizaría sin recolectar inventario (por defecto).",
    )
    parser.add_argument(
        "--recolectar-inventario",
        action="store_true",
        help="Ejecuta únicamente la consulta pasiva de versiones (requiere acción explícita).",
    )
    return parser


def main(argv=None):
    parser = build_arg_parser()
    args = parser.parse_args(argv)
    if not args.recolectar_inventario:
        out = build_plan_description()
        print(json.dumps(out, indent=2, ensure_ascii=False))
        return 0
    out = collect_inventory()
    print(json.dumps(out, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
