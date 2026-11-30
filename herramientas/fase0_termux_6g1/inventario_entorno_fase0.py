#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Inventario ligero y pasivo de entorno para Fase 0 (Android 16 / HyperOS / Termux aarch64).

Propósito:
- Describir versión de Python, arquitectura, kernel/uname y metadatos de paquetes
  relevantes mediante `importlib.metadata` / `importlib.util.find_spec` cuando el
  usuario lo invoque explícitamente con `--recolectar-inventario`.
- NO importa NumPy, SciPy, Matplotlib ni SoundFile (la carga real de SoundFile y
  sus dependencias queda reservada exclusivamente para `PC-02`).
- NO ejecuta pruebas de audio ni ninguna sonda (`PC-01`, `PC-02`, `PC-03`).
- NO declara `PASS` sobre capacidades técnicas aún no probadas.
- NO crea archivos temporales ni modifica el entorno.
- Al importarse como módulo no ejecuta ninguna acción.
"""

import argparse
import importlib.metadata as importlib_metadata
import importlib.util as importlib_util
import json
import os
import platform
import sys
import time

TOOL_ID = "FASE0-INVENTARIO-ENTORNO"
TOOL_VERSION = "1.1.0"

PACKAGE_SPECS = (
    ("numpy", ("numpy",), "numpy"),
    ("cffi", ("cffi",), "cffi"),
    ("soundfile", ("soundfile", "PySoundFile"), "soundfile"),
    ("scipy", ("scipy",), "scipy"),
    ("matplotlib", ("matplotlib",), "matplotlib"),
)


def build_plan_description():
    return {
        "tool_id": TOOL_ID,
        "tool_version": TOOL_VERSION,
        "status": "NOT_EXECUTED",
        "purpose": (
            "Inventario descriptivo ligero de plataforma y metadatos de paquetes "
            "mediante importlib.metadata sin importar bibliotecas pesadas ni ejecutar sondas."
        ),
        "operations_if_authorized": [
            "Leer metadatos de proceso Python (sys.version, platform.uname, machine).",
            "Comprobar presencia booleana de indicadores de entorno Termux/Android "
            "(TERMUX_VERSION, PREFIX, ANDROID_ROOT) sin exponer variables privadas.",
            "Consultar metadatos de distribución con importlib.metadata (y presencia "
            "de especificación de módulo de primer nivel con importlib.util.find_spec) "
            "para numpy, cffi, soundfile, scipy y matplotlib SIN importar dichos módulos.",
            "Clasificar por separado paquetes con versión, paquetes ausentes, versiones "
            "no disponibles en metadatos y errores de consulta.",
            "Emitir JSON descriptivo por salida estándar sin declarar PASS sobre capacidades técnicas.",
        ],
        "probes_executed": [],
    }


def _query_package_lightweight(pkg_key, dist_names, top_module_name):
    """
    Consulta metadatos de paquete sin importar el módulo objetivo.
    Distingue explícitamente:
      - METADATA_FOUND
      - PACKAGE_ABSENT
      - VERSION_UNAVAILABLE
      - QUERY_ERROR
    """
    dist_obj = None
    dist_used = None
    for cand in dist_names:
        try:
            dist_obj = importlib_metadata.distribution(cand)
            dist_used = cand
            break
        except importlib_metadata.PackageNotFoundError:
            continue
        except Exception as exc:
            return {
                "package": pkg_key,
                "query_state": "QUERY_ERROR",
                "installed": None,
                "version": None,
                "distribution_queried": cand,
                "error_type": type(exc).__name__,
                "detail": f"Error consultando importlib.metadata ({type(exc).__name__}): {exc}",
            }

    try:
        spec = importlib_util.find_spec(top_module_name)
        spec_present = spec is not None
    except Exception as exc:
        return {
            "package": pkg_key,
            "query_state": "QUERY_ERROR",
            "installed": True if dist_obj is not None else None,
            "version": None,
            "error_type": type(exc).__name__,
            "detail": f"Error consultando find_spec ({type(exc).__name__}): {exc}",
        }

    if dist_obj is not None:
        try:
            raw_ver = dist_obj.metadata.get("Version") if dist_obj.metadata is not None else None
        except Exception as exc:
            return {
                "package": pkg_key,
                "query_state": "QUERY_ERROR",
                "installed": True,
                "version": None,
                "distribution_name": dist_used,
                "module_spec_found": spec_present,
                "error_type": type(exc).__name__,
                "detail": f"Error leyendo Version de metadatos ({type(exc).__name__}): {exc}",
            }

        ver_clean = str(raw_ver).strip() if raw_ver is not None else ""
        if ver_clean:
            return {
                "package": pkg_key,
                "query_state": "METADATA_FOUND",
                "installed": True,
                "version": ver_clean,
                "distribution_name": dist_used,
                "module_spec_found": spec_present,
                "imported_during_inventory": False,
            }
        return {
            "package": pkg_key,
            "query_state": "VERSION_UNAVAILABLE",
            "installed": True,
            "version": None,
            "distribution_name": dist_used,
            "module_spec_found": spec_present,
            "imported_during_inventory": False,
            "detail": "Distribución localizada pero sin campo Version en metadatos.",
        }

    if spec_present:
        return {
            "package": pkg_key,
            "query_state": "VERSION_UNAVAILABLE",
            "installed": True,
            "version": None,
            "distribution_name": None,
            "module_spec_found": True,
            "imported_during_inventory": False,
            "detail": (
                "Módulo localizado en sys.path sin metadatos .dist-info/.egg-info; "
                "no se importa el paquete en el inventario para evitar carga pesada."
            ),
        }

    return {
        "package": pkg_key,
        "query_state": "PACKAGE_ABSENT",
        "installed": False,
        "version": None,
        "distribution_name": None,
        "module_spec_found": False,
        "imported_during_inventory": False,
        "detail": "Ni metadatos de distribución ni especificación de módulo hallados.",
    }


def collect_inventory():
    uname = platform.uname()
    prefix_val = os.environ.get("PREFIX", "")
    is_termux_prefix = bool(prefix_val and "com.termux" in prefix_val)

    packages = {}
    by_state = {
        "METADATA_FOUND": [],
        "PACKAGE_ABSENT": [],
        "VERSION_UNAVAILABLE": [],
        "QUERY_ERROR": [],
    }
    for pkg_key, dist_names, mod_name in PACKAGE_SPECS:
        info = _query_package_lightweight(pkg_key, dist_names, mod_name)
        packages[pkg_key] = info
        by_state[info["query_state"]].append(pkg_key)

    inventory_state = (
        "QUERY_ERROR" if by_state["QUERY_ERROR"] else "DESCRIPTIVE_ONLY"
    )

    return {
        "tool_id": TOOL_ID,
        "tool_version": TOOL_VERSION,
        "timestamp_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "status": inventory_state,
        "capabilities_validation_status": {
            "PC-01": "NOT_EXECUTED",
            "PC-02": "NOT_EXECUTED",
            "PC-03": "NOT_EXECUTED",
        },
        "note": (
            "Este inventario sólo describe metadatos estáticos del entorno sin importar "
            "NumPy, SciPy, Matplotlib ni SoundFile; NO prueba capacidades técnicas ni "
            "declara PASS sobre ninguna sonda. La carga real de SoundFile y sus "
            "dependencias queda reservada para PC-02."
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
        "packages": packages,
        "package_classification": {
            "metadata_found": by_state["METADATA_FOUND"],
            "absent_packages": by_state["PACKAGE_ABSENT"],
            "version_unavailable": by_state["VERSION_UNAVAILABLE"],
            "query_errors": by_state["QUERY_ERROR"],
        },
        "modules_loaded_in_sys_modules": {
            name: (name in sys.modules)
            for name in ("numpy", "cffi", "soundfile", "scipy", "matplotlib")
        },
    }


def build_arg_parser():
    parser = argparse.ArgumentParser(
        prog="inventario_entorno_fase0.py",
        description=(
            "Inventario ligero de entorno para Fase 0 mediante importlib.metadata "
            "(sin importar bibliotecas pesadas ni ejecutar sondas)."
        ),
    )
    parser.add_argument(
        "--plan",
        action="store_true",
        help="Muestra qué operaciones realizaría sin recolectar inventario (por defecto).",
    )
    parser.add_argument(
        "--recolectar-inventario",
        action="store_true",
        help="Ejecuta únicamente la consulta pasiva de metadatos (requiere acción explícita).",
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
    return 0 if out["status"] == "DESCRIPTIVE_ONLY" else 1


if __name__ == "__main__":
    sys.exit(main())
