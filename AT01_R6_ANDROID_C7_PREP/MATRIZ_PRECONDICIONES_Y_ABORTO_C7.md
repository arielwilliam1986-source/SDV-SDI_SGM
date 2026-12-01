# Matriz de precondiciones y aborto — PC-02 R6 / C7

**Uso:** cada fila se comprueba **antes** del bloque que la consume. Si la comprobación falla, el
protocolo **aborta** con el código indicado, **registra el motivo** y **no borra nada**.

Convención de errores (obligatoria en todo el protocolo):

| `errno` | Clasificación | Lo que **no** se puede decir |
| --- | --- | --- |
| `EACCES` / `EPERM` | `FAIL_ACCESO` | «no existe» |
| `ENOENT` | `FAIL_AUSENTE` | «sin permisos» |
| `ENOTDIR` / tipo inesperado | `FAIL_TIPO` | «vacío» |
| `ELOOP` / enlace | `FAIL_ENLACE` | «ruta inválida» |

---

## 1. Precondiciones por bloque

### B0 — Barrera de entorno

| Id | Precondición | Comprobación | Esperado | Aborto | Código |
| --- | --- | --- | --- | --- | --- |
| P-01 | Fichero de rutas presente | `[ -f "$HOME/.pc02_c7_rutas.env" ]` | cierto | A-C7-01 | 2 |
| P-02 | `CAND` definida y absoluta | `case "$CAND" in /*)` | absoluta | A-C7-01 | 2 |
| P-03 | Candidata es fichero regular, no enlace | `[ -f ]` + `[ ! -L ]` | cierto | A-C7-02 | 2 |
| P-04 | `python3` en `$PREFIX/bin` ejecutable | `[ -x "$PY" ]` | cierto | A-C7-04 | 3 |
| P-05 | `HOME` y `PREFIX` no vacíos y absolutos | `case`/`[ -n ]` | cierto | A-C7-01 | 2 |

### B1 — Sesión privada

| Id | Precondición | Comprobación | Esperado | Aborto | Código |
| --- | --- | --- | --- | --- | --- |
| P-06 | La sesión no existe (ni como enlace) | `[ -e ]` / `[ -L ]` | falso | A-C7-05 | 5 |
| P-07 | `mkdir` de la sesión y de sus 4 subdirectorios | código de `mkdir` | 0 | A-C7-05 | 5 |
| P-08 | Los 4 subdirectorios son directorios reales | `lstat` + `S_ISDIR` + no `S_ISLNK` | cierto | A-C7-05 | 5 |
| P-09 | `json/` vacío | `os.scandir` sin entradas | 0 entradas | A-C7-05 | 5 |

### B2 — Acreditación de la candidata

| Id | Precondición | Comprobación | Esperado | Aborto | Código |
| --- | --- | --- | --- | --- | --- |
| P-10 | SHA-256 de la candidata | `hashlib.sha256` | `cef96275…709f` | A-C7-03 | 7 |
| P-11 | Git blob | `sha1("blob N\0"+bytes)` | `b986cf3d…0a56` | A-C7-03 | 7 |
| P-12 | `PROBE_VERSION` leída del fuente (sin ejecutarlo) | regex `^PROBE_VERSION` | `1.5.2-at01r6` | A-C7-03 | 7 |
| P-13 | `registro/entrada.txt` no existía | `[ -e ]` | falso | A-C7-06 | 5 |

### B3 — Preflight del dispositivo

| Id | Precondición | Comprobación | Esperado | Aborto | Código |
| --- | --- | --- | --- | --- | --- |
| P-14 | Android identificable | `getprop ro.build.version.sdk` | valor numérico | A-C7-07 | 3 |
| P-15 | Arquitectura aarch64/ARM64 | `uname -m` | `aarch64`/`arm64` | A-C7-07 | 3 |
| P-16 | UID de Termux | `id -u` | numérico (referencia: `10070`) | A-C7-07 | 3 |
| P-17 | `logs/preflight.txt` no existía | `[ -e ]` | falso | A-C7-07 | 5 |

### B4 — Dependencias

| Id | Precondición | Comprobación | Esperado | Aborto | Código |
| --- | --- | --- | --- | --- | --- |
| P-18 | `numpy` importable | `import numpy` | versión impresa | A-C7-08 | 3 |
| P-19 | `soundfile` + `libsndfile` importables | `__version__`, `__libsndfile_version__` | versiones impresas | A-C7-08 | 3 |
| P-20 | `cffi` importable | `import cffi` | versión impresa | A-C7-08 | 3 |
| P-21 | `O_DIRECTORY` y `O_NOFOLLOW` disponibles | `hasattr(os, …)` | cierto | A-C7-08 | 3 |
| P-22 | `O_PATH` (informativo) | `hasattr(os, "O_PATH")` | registrado, no exigido | — | — |

> Referencia del entorno validado en C6: Python 3.14.6, NumPy 2.5.4, CFFI 2.1.0, SoundFile 0.14.0,
> libsndfile 1.2.2. Una versión distinta **no** es FAIL por sí misma: se registra y se decide en la
> auditoría (`UNKNOWN` si impide comparar).

### B5 — Almacenamiento compartido

| Id | Precondición | Comprobación | Esperado | Aborto | Código |
| --- | --- | --- | --- | --- | --- |
| P-23 | `/storage/emulated/0` existe | `[ -d ]` | cierto | A-C7-09 | 9 |
| P-24 | `fase0_pc02_c7_<UTC>/` no existía | `[ -e ]` / `[ -L ]` | falso | A-C7-10 | 9 |
| P-25 | `mkdir` de `fase0_pc02_c7_<UTC>/` | código de `mkdir` | 0 | A-C7-11 | 9 |
| P-26 | `mkdir` de `compartido/` | código de `mkdir` | 0 | A-C7-11 | 9 |
| P-27 | `compartido/` es directorio real, no enlace | `lstat` + `S_ISDIR` + no `S_ISLNK` | cierto | A-C7-12 | 9 |
| P-28 | `compartido/` está **vacío** | `os.scandir` | 0 entradas | A-C7-12 | 9 |
| P-29 | Se puede enumerar | `os.scandir` sin excepción | sin excepción | A-C7-12 | 9 |
| P-30 | Nombre sin segmentos prohibidos | revisión del nombre | ninguno de la lista | A-C7-10 | 9 |

### B6 — Planificación

| Id | Precondición | Comprobación | Esperado | Aborto | Código |
| --- | --- | --- | --- | --- | --- |
| P-31 | `--plan` termina bien | `rc_plan` | 0 | A-C7-13 | 3 |
| P-32 | El plan es JSON válido | `json.loads` | parsea | A-C7-13 | 3 |
| P-33 | `status` del plan | `d["status"]` | `NOT_EXECUTED` | A-C7-13 | 3 |
| P-34 | Versión del plan | `d["probe_version"]` | `1.5.2-at01r6` | A-C7-13 | 3 |
| P-35 | El plan no declara abrir `/` | búsqueda en `operations_if_authorized` | ausente | A-C7-13 | 3 |

### B7 — Ejecución (tras autorización)

| Id | Precondición | Comprobación | Esperado | Aborto | Código |
| --- | --- | --- | --- | --- | --- |
| P-36 | Autorización expresa | `C7_AUTORIZADO=SI` | cierto | A-C7-00 | 90 |
| P-37 | Evidencias B1–B6 presentes | `[ -f ]` ×6 | todas | A-C7-14 | 3 |
| P-38 | Candidata acreditada | `sha256_match=True` en `entrada.txt` | cierto | A-C7-03 | 7 |
| P-39 | Compartido sigue vacío | `compartido_pre.txt` | `vacio=True` | A-C7-12 | 9 |
| P-40 | No existe `json/resultado.json` | `[ -e ]` | falso | A-C7-15 | 5 |
| P-41 | No existe `logs/run.txt` | `[ -e ]` | falso | A-C7-15 | 5 |

### B8/B9 — Auditoría y cierre

| Id | Precondición | Comprobación | Esperado | Aborto | Código |
| --- | --- | --- | --- | --- | --- |
| P-42 | Existe JSON que auditar | `[ -f ]` | cierto | A-C7-16 | 3 |
| P-43 | JSON parseable | `json.load` | parsea | A-C7-16 | 4 (UNKNOWN) |
| P-44 | `estado_c7.txt` no existía | `[ -e ]` | falso | A-C7-17 | 5 |

---

## 2. Condiciones de aborto

| Código | Condición | Qué se hace | Efecto en la clasificación |
| --- | --- | --- | --- |
| **A-C7-00** | Se invoca B7 sin `C7_AUTORIZADO=SI` | no se ejecuta nada | `NOT_RUN` |
| **A-C7-01** | Falta el fichero de rutas o una variable esencial está vacía/no absoluta | detener, pedir la ruta real | `NOT_RUN` |
| **A-C7-02** | `CAND` no es un fichero regular o es un enlace | detener; no se sigue con otra copia | `NOT_RUN` |
| **A-C7-03** | SHA-256, blob o versión de la candidata no coinciden | detener; **no** se corrige ni se descarga otra | `NOT_RUN` (si aún no se ejecutó) / `UNKNOWN` |
| **A-C7-04** | No hay `python3` en `$PREFIX/bin` | detener | `NOT_RUN` |
| **A-C7-05** | Colisión o fallo al crear la sesión privada | detener; **no** borrar ni renombrar la existente | `NOT_RUN` |
| **A-C7-06** | Falta `SESION`, o una evidencia previa ya existe | detener | `NOT_RUN` |
| **A-C7-07** | Preflight del dispositivo insuficiente | detener y documentar | `NOT_RUN` |
| **A-C7-08** | Falta una dependencia o un flag POSIX exigido | detener y documentar | `NOT_RUN` |
| **A-C7-09** | `/storage/emulated/0` inaccesible o no existe | **distinguir** `EACCES` de `ENOENT` | `FAIL_ACCESO` / `FAIL_AUSENTE` |
| **A-C7-10** | Ya existe `fase0_pc02_c7_<UTC>/` o hay un enlace con ese nombre | detener; usar **otra** sesión con nueva marca UTC | `NOT_RUN` |
| **A-C7-11** | `mkdir` rechazado en el compartido | registrar `errno` exacto | `FAIL_ACCESO` |
| **A-C7-12** | `compartido/` no está vacío, es enlace o no es directorio | detener | `FAIL_TIPO` / `FAIL_ESTADO` |
| **A-C7-13** | `--plan` falla o su contenido no cuadra | detener | `UNKNOWN` |
| **A-C7-14** | Faltan evidencias B1–B6 | detener | `UNKNOWN` |
| **A-C7-15** | Ya existe salida de una ejecución previa | detener; **no** sobrescribir | `NOT_RUN` |
| **A-C7-16** | No hay JSON o no parsea | auditar lo disponible | `UNKNOWN` |
| **A-C7-17** | `estado_c7.txt` ya existe | detener; **no** reescribir | `NOT_RUN` |
| **A-C7-18** | `rc_run != 0` | auditar JSON y stderr | `FAIL` (o `UNKNOWN` si no hay diagnóstico) |
| **A-C7-19** | Error de acceso al auditar un artefacto | registrar `errno`, no concluir ausencia | `FAIL_ACCESO` / `UNKNOWN` |
| **A-C7-20** | Discrepancia de tamaño, SHA-256 o identidad respecto al JSON | registrar la discrepancia | `FAIL` |

**Regla transversal:** ningún aborto ejecuta `rm`, `mv`, `rmdir` ni reescribe un fichero existente.
Todo lo creado se conserva para auditoría.

---

## 3. Clasificación final

### 3.1 PASS — todas las condiciones a la vez

| # | Condición | Fuente |
| --- | --- | --- |
| 1 | `rc_run == 0` | `logs/run_rc.txt` |
| 2 | JSON presente y parseable | `json/resultado.json` |
| 3 | `probe_version == "1.5.2-at01r6"` | JSON |
| 4 | `locations.android_compartido.status == "PASS"` | JSON |
| 5 | `locations.termux_privado.status == "NOT_EXECUTED"` | JSON |
| 6 | `status` global `== "PASS"` | JSON |
| 7 | WAV y FLAC: B1 `PASS` y B2 `PASS` | JSON `by_format` |
| 8 | WAV y FLAC: `cross_check_max_abs_diff == 0.0` | JSON `independent_reference` |
| 9 | H3 `PASS`, estrategia `anclaje_privado_descenso_relativo`, `root_slash_used=false`, `symlinks_followed=false` | JSON `h3_destination_validation` |
| 10 | Destino: identidad confirmada y vacío confirmado | JSON |
| 11 | Artefactos: tipo, tamaño, SHA-256 e identidad coinciden con el JSON | B8 |
| 12 | `cleanup_policy == "MANUAL_ONLY_CONSERVED_FOR_INSPECTION"` | JSON |
| 13 | `winner_declared == null` | JSON |

### 3.2 FAIL

Falla cualquiera de las 13 condiciones, o aparece un error de acceso (`FAIL_ACCESO`), una
discrepancia de integridad (`FAIL`), o el estado del JSON es `FAIL`.

### 3.3 UNKNOWN

JSON ausente o no parseable con `rc_run == 0`; `rc_run != 0` sin diagnóstico concluyente; faltan
evidencias del registro; entorno incompatible con la comparación; auditoría incompleta por error de
acceso a un artefacto sin poder determinar su estado.

### 3.4 NOT_RUN

C7 no ejecutado, o abortado antes de B7 por cualquiera de las precondiciones A-C7-00…A-C7-15.
Se registra el motivo exacto; **nunca** se convierte en PASS.

---

## 4. Límites que la matriz conserva

1. **TOCTOU**: la ventana entre la última comprobación de identidad y el uso existe; la relectura la
   reduce, no la elimina.
2. **Mismo UID**: no hay inmunidad frente a otro proceso del mismo UID.
3. **Terceros**: no se demuestra exclusividad; en el compartido hay otras aplicaciones con acceso
   potencial.
4. **Identidad**: `(st_dev, st_ino)` reconoce objetos, **no** garantiza exclusividad ni atomicidad.
5. **`fsync`**: su éxito no garantiza durabilidad del almacenamiento compartido.
6. **Alcance**: un PASS de C7 valida **esta carpeta dedicada** en **este dispositivo**; no valida el
   almacenamiento compartido en general ni el dominio privado (que ya fue C6).

---

## 5. Qué se documenta si hay aborto

1. El código de aborto (`A-C7-xx`) y el `errno` exacto cuando exista.
2. La evidencia ya producida, **sin tocarla**.
3. Una nota en `registro/estado_c7.txt` **sólo si** no existe (si existe, se añade un fichero nuevo
   `registro/estado_c7_aborto.txt`, nunca se reescribe).
4. La declaración explícita de que **no** se declara PASS y de que la limpieza es manual y posterior.
