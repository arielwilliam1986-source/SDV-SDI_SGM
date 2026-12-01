# PC-02-ANDROID-PREP-01 — Análisis de compatibilidad con Android 16 / Termux ARM64

**Misión:** PC-02-ANDROID-PREP-01 (preparación documental y revisión estática).
**Base:** AT-01-R4, commit `359bc06a591b4c142f4ea54c0979778f093817c5`, candidata
`AT01_R4/candidata/sonda_pc02_soundfile_io_at01r4.py`, `PROBE_VERSION = "1.5.0-at01r4"`,
SHA-256 `a340b099630ebb5ba6884a698a934d2040b666e4dac1effb14cb545e6dd7b266`.
**Fuente congelada:** `herramientas/fase0_termux_6g1/sonda_pc02_soundfile_io.py`,
SHA-256 `428f43e6…5081f`, blob `6a07dbdc…8618` — **no modificada**.

Clases de evidencia usadas en todo el documento: `DOCUMENTED_FACT` (código o documentación
citada), `EXPERIMENTAL_RESULT` (medición reproducible en el contenedor Linux de preparación),
`THEORETICAL_DEDUCTION` (consecuencia de hechos citados), `HYPOTHESIS` (plausible, no
verificada), `UNKNOWN` (no hay evidencia suficiente).

> **Advertencia de método.** Esta misión **no ejecutó** la sonda, ni sus pruebas, ni nada en el
> teléfono; **no instaló** paquetes y **no** descubrió versiones reales del dispositivo. Todo lo
> que sigue sobre el terminal es análisis estático de la candidata, de las dependencias publicadas
> y de la documentación pública. **Ninguna afirmación de este documento constituye una prueba de
> funcionamiento en el dispositivo.**

---

## 1. Entorno objetivo declarado (a registrar por el usuario)

| Elemento | Valor declarado | Estado de verificación |
| --- | --- | --- |
| Dispositivo | Poco X6 Pro | `UNKNOWN` (no verificado por esta misión) |
| Sistema | Android 16 / HyperOS 3 | `UNKNOWN` |
| Arquitectura | `aarch64` / `arm64-v8a` | `UNKNOWN` en el equipo; el contrato del código asume `aarch64` |
| Entorno | Termux ARM64 (Google Play / F-Droid) | `UNKNOWN` |
| Almacenamiento | privado de Termux (`$HOME`) y compartido (`/storage/emulated/0`) | `UNKNOWN` |

Los valores reales (`ro.product.model`, `ro.build.version.release`, `ro.build.version.sdk`,
`ro.product.cpu.abi`, versión de Termux, de Python y de las bibliotecas) **deben quedar
registrados por el usuario** en la fase de preflight (`COMANDOS_TERMUX_PROPUESTOS.md`, bloque C3),
cuando exista autorización para ejecutar la prueba.

---

## 2. Requisitos de la candidata (estático, sobre el código)

| Requisito | Qué exige exactamente | Clase |
| --- | --- | --- |
| Intérprete | CPython con `argparse, hashlib, io, json, math, os, platform, stat, struct, sys, time` (sólo biblioteca estándar) | `DOCUMENTED_FACT` (imports del módulo) |
| Sintaxis | f-strings, `dict` por comprensión, `memoryview`, `getattr(os, …, default)`; **sin** `match/case`, `:=`, uniones PEP 604 ni genéricos de tipos incorporados | `DOCUMENTED_FACT` (inspección del texto) ⇒ compatible con CPython ≥ 3.6 por sintaxis; entorno objetivo declara 3.14.x |
| Terceros | `numpy` y `soundfile` (importados **sólo** dentro de `main()` tras `--ejecutar-sonda-fase0`) | `DOCUMENTED_FACT` |
| CFFI | no se importa directamente: se usan `soundfile._ffi` y `soundfile._snd` | `DOCUMENTED_FACT` |
| libsndfile | la que cargue `soundfile` (`sf_open_virtual`, `sf_open_fd`, `sf_readf_double`, `sf_seek`, `sf_close`, `sf_strerror`) | `DOCUMENTED_FACT` |
| syscalls | `open/openat`, `mkdirat`, `fstat`, `lstat`, `pread`, `write`, `fsync`, `scandir`, `getdents64` | `DOCUMENTED_FACT` (código) |
| Privilegios | ninguno especial: ni root, ni `sudo`, ni permisos del sistema | `DOCUMENTED_FACT` |
| Variables | `HOME` (dominio `termux_privado`); `TERMUX_VERSION`/`PREFIX` sólo se **leen** para el informe | `DOCUMENTED_FACT` |
| Rutas | destino absoluto, canónico, vacío y **hijo directo** de `$HOME` o `/storage/emulated/0`, con nombre `fase0_*`; sin enlaces simbólicos en ningún componente | `DOCUMENTED_FACT` (`_validate_and_open_isolated_empty_dir`) |
| Rutas del protocolo | **ninguna** ruta local se asume: la candidata, la fuente congelada y la raíz las declara el usuario (`$HOME/.pc02_rutas.env`) | `DOCUMENTED_FACT` (C0) |
| Escritura | `O_CREAT|O_EXCL`, modo 0600, sin sobrescritura; JSON con `O_EXCL` en directorio vacío | `DOCUMENTED_FACT` |

**Conclusión estática:** la candidata no depende de ninguna API específica de Linux-glibc ni de
CPython moderno; su portabilidad al intérprete de Termux depende de la pila `numpy`/`cffi`/
`soundfile`/`libsndfile` y del comportamiento del sistema de archivos, no del código de la sonda.

---

## 3. Cadena de dependencias en Termux

### 3.1. Paquetes empaquetados por Termux — `DOCUMENTED_FACT`

Consultado `termux/termux-packages` (rama `master`, árbol completo de 14 623 entradas, descargado
el 2026-12-01):

| Paquete | Versión en el repositorio | Observaciones |
| --- | --- | --- |
| `python` | **3.14.10** (revisión 1) | provee `python3`; dependencias `libffi, openssl, ncurses, …`; recomienda `python-pip` |
| `python-numpy` | **2.5.5** | dependencias `libc++, libopenblas, python` |
| `libsndfile` | **1.2.2** (revisión 3) | dependencias `libflac, libmp3lame, libmpg123, libogg, libopus, libvorbis` ⇒ **FLAC habilitado** |
| `python-pip` | presente | gestor de paquetes de Python |
| `libflac`, `binutils` | presentes | soporte FLAC / utilidades |
| `python-cffi` | **ausente** | no hay paquete con ese nombre en el árbol |
| `python-soundfile` | **ausente** | no hay paquete con ese nombre |
| `python-typing-extensions` | **ausente** con ese nombre exacto | podría existir con otro nombre; en su defecto, rueda pura de PyPI |
| `clang` | **no localizado** con ese nombre exacto en el árbol consultado | la disponibilidad del toolchain el día de la prueba es `UNKNOWN`; se registra con `pkg list-all` en el preflight (sólo lectura) |

**Consecuencia (`THEORETICAL_DEDUCTION`):** `numpy` y `libsndfile` pueden instalarse como paquetes
de Termux; **`cffi` y `soundfile` deben venir de PyPI** (pip). Esa es la única dependencia con
compilación potencial.

### 3.2. Metadatos de PyPI — `DOCUMENTED_FACT`

Consultado `pypi.org/pypi/{soundfile,cffi,numpy}/json` el 2026-12-01:

| Paquete | Versión actual | `requires_python` | Dependencias | Ruedas |
| --- | --- | --- | --- | --- |
| `soundfile` | 0.14.0 | `>=3.10` | `cffi>=1.0`, `numpy`, `typing-extensions` | `py2.py3-none-any` (pura) + `manylinux_2_28_{aarch64,x86_64}` + macOS/Windows (estas **empaquetan** libsndfile) + `sdist` |
| `cffi` | 2.1.1 | `>=3.10` | `pycparser` | 100 archivos: `manylinux`/`musllinux`/macOS/Windows/iOS; **ninguna rueda Android**; existen `cp314` para `manylinux2014_aarch64` |
| `numpy` | 2.5.5 | `>=3.12` | — | `manylinux`/`musllinux`/macOS/Windows; **ninguna rueda Android** |

**Lecturas (`THEORETICAL_DEDUCTION`, sujetas a verificación en el preflight):**

1. `pip` en Termux no acepta etiquetas `manylinux` (dependen de glibc, ausente en Bionic) ⇒ para
   `soundfile` elegiría la rueda **pura** `py2.py3-none-any`, que **no** incluye `_soundfile_data`
   y por tanto usa la libsndfile del sistema; para `cffi` no hay rueda compatible ⇒ **compilación
   desde `sdist`** con el toolchain de Termux.
2. Si `pip` instalara la rueda `manylinux_2_28_aarch64` de `soundfile`, su `libsndfile_arm64.so`
   está enlazada contra glibc y fallará al cargarse en Bionic.
3. La compilación de `cffi` en Termux es `HYPOTHESIS`: requiere compilador y cabeceras de
   `libffi`; **no se ha verificado aquí** y no se instala nada en esta misión.

### 3.3. Cómo localiza `soundfile` a libsndfile — `DOCUMENTED_FACT` (código instalado)

En soundfile 0.12.1 y 0.14.0 el orden es:

1. intenta una biblioteca **empaquetada**: `import _soundfile_data` y
   `_ffi.dlopen(<dir>/libsndfile_arm64.so)` en `linux/aarch64`;
2. si eso falla (`OSError`, `ImportError`, `TypeError`): `ctypes.util.find_library('sndfile')`
   y `_ffi.dlopen(nombre)`;
3. si también falla: `_ffi.dlopen('libsndfile.so')` (nombre explícito).

**Consecuencias para Termux (`THEORETICAL_DEDUCTION` / `UNKNOWN`):**

- Con la rueda pura, el paso 1 no aplica; el paso 2 depende de que `find_library` encuentre
  `sndfile` en Bionic (habitualmente basado en `ldconfig`/`gcc`, que pueden no existir) ⇒ puede
  devolver `None`;
- el paso 3 resuelve `libsndfile.so` por el camino de búsqueda del enlazador; en Termux,
  `$PREFIX/lib` está en el `RUNPATH` del intérprete, por lo que **es plausible** que cargue —
  `UNKNOWN` hasta ejecutarlo;
- si los tres pasos fallan, `import soundfile` lanza `OSError` y la sonda devolvería `UNKNOWN`
  (dependencia no disponible) sin tocar disco.

**Diagnóstico previsto (sólo lectura, en el preflight):** imprimir `soundfile.__file__`,
`soundfile.__libsndfile_version__`, `hasattr(soundfile, "_snd")`, y probar
`ctypes.CDLL("libsndfile.so")` y `ctypes.CDLL("$PREFIX/lib/libsndfile.so")` para localizar el
punto exacto de fallo. No se modifica ninguna variable ni configuración.

### 3.4. Matriz de escenarios de dependencias

| Escenario | Probabilidad | Efecto en PC-02 | Clase |
| --- | --- | --- | --- |
| `numpy` y `libsndfile` por `pkg`, `cffi` compilado por pip, `soundfile` puro por pip, `dlopen` resuelve | media | entorno válido; PC-02 puede ejecutarse | `HYPOTHESIS` |
| `cffi` no compila con el toolchain disponible | media | `import soundfile` falla ⇒ `UNKNOWN`, sin escritura | `UNKNOWN` |
| `find_library`/`dlopen` no encuentran libsndfile | media | `UNKNOWN` de dependencia | `THEORETICAL_DEDUCTION` |
| Se instala la rueda `manylinux` de `soundfile` | baja | `dlopen` del `.so` glibc falla; si cargara, ABI incompatible ⇒ riesgo de caída | `HYPOTHESIS` |
| Versión de `soundfile` distinta de 0.12.1/0.14.0 | media | la instrumentación de `flush` puede no aplicarse ⇒ estados conservadores, nunca `PASS` falso | `THEORETICAL_DEDUCTION` (ver §6) |

---

## 4. APIs del sistema operativo usadas por la candidata

La sonda usa exclusivamente `os` (módulo estándar). Estado esperado en Android/Bionic:

| API | Uso en la candidata | Estado esperado en Android | Clase |
| --- | --- | --- | --- |
| `os.open` con `dir_fd` (`openat`) | recorrido de la ruta y creación de fixtures | soportado por Bionic desde API 21; CPython lo expone en Linux | `DOCUMENTED_FACT` (CPython) + `THEORETICAL_DEDUCTION` |
| `os.O_DIRECTORY`, `os.O_NOFOLLOW`, `os.O_CLOEXEC`, `os.O_NONBLOCK` | aperturas seguras | constantes definidas en Bionic; `os.O_CLOEXEC` con reserva `getattr(..., 0)` | ídem |
| `os.O_CREAT|O_EXCL`, `O_NOFOLLOW` | creación exclusiva de evidencia; rechazo de enlaces | POSIX: `O_EXCL` falla con `EEXIST` si el **nombre** existe, aunque sea un enlace roto; Bionic implementa `openat(2)` con esas banderas | `DOCUMENTED_FACT` (POSIX) + `THEORETICAL_DEDUCTION` (Bionic) |
| `os.fstat`, `os.lstat(dir_fd=…)` | identidad `(st_dev, st_ino)` | `fstatat` disponible | ídem |
| `os.mkdir(..., dir_fd=…)` | creación del subdirectorio de ejecución | `mkdirat` disponible | ídem |
| `os.scandir(fd)` | comprobar que el destino está vacío | CPython acepta descriptor desde 3.7; usa `getdents64` | ídem |
| `os.pread` | lectura sellada y callbacks B1 | `pread` disponible | ídem |
| `os.write`, `os.fsync` | escritura del JSON | `fsync` puede devolver `EINVAL`/`EIO` en algunos FUSE | `HYPOTHESIS` (ver §5) |
| `os.pipe`, `os.dup2`, `os.lseek` | **sólo** en las pruebas R4, no en la sonda | no aplica al protocolo | `DOCUMENTED_FACT` |
| `mallinfo2` (glibc) | **no** en la candidata; sí en `AT01_R4/tests/leak_probe_h3a.py` | **no existe en Bionic** | `DOCUMENTED_FACT` (glibc vs Bionic) |
| `kcmp(KCMP_FILE)` | no se usa | `ENOSYS`/`EPERM` frecuente; irrelevante aquí | `UNKNOWN` |

**Consecuencia:** la superficie de riesgo de la sonda en Android es pequeña y está concentrada en
`fsync` sobre FUSE y en la estabilidad de `(st_dev, st_ino)` en almacenamiento compartido.

---

## 5. Almacenamiento privado de Termux frente a almacenamiento compartido

| Aspecto | `$HOME` de Termux (`/data/data/com.termux/files/home`) | `/storage/emulated/0` (compartido) |
| --- | --- | --- |
| Naturaleza | sistema de archivos de la partición `/data` (ext4/f2fs) | montaje FUSE de Android (almacenamiento scoped) |
| Clase de evidencia | `DOCUMENTED_FACT` (documentación pública de Android) | ídem |
| Estabilidad de `(st_dev, st_ino)` | alta (inodos reales del FS) | **`UNKNOWN`**: los inodos pueden ser sintéticos o cambiar entre aperturas |
| `O_NOFOLLOW`/`dir_fd` | soportados | soportados por FUSE, pero el recorrido de componentes puede atravesar montajes |
| `fsync` | normal | puede fallar (`EINVAL`/`EIO`) en algunas implementaciones FUSE ⇒ `HYPOTHESIS` |
| Permisos | propios del uid de la app | requieren `termux-setup-storage` (acción del usuario) y permiso de almacenamiento |
| Acceso desde Termux | directo | mediante `/storage/emulated/0` o `~/storage/...` (enlaces simbólicos) |
| Uso recomendado en PC-02 | **primario** | **secundario/opcional**, con su propio directorio de sesión |

**Regla de protocolo derivada:** la ejecución **primaria** se hace en `$HOME`; la ejecución en
almacenamiento compartido es un bloque **separado y opcional**, y su resultado se clasifica como
`UNKNOWN` si falla la acreditación de identidad o `fsync`, sin afectar a la ejecución privada.

---

## 6. Revisión estática de la candidata R4 (sin modificarla)

| Aspecto | Hallazgo | Clase / gravedad |
| --- | --- | --- |
| Instrumentación de `SoundFile.flush` | `_release_native_sndfile()` instala una envoltura **en la instancia** (`setattr(sf_obj, "flush", recorder)`) que delega en `type(sf_obj).flush`; no toca la clase ni el módulo. Requiere que `SoundFile` admita atributos de instancia y que `__setattr__` no los intercepte: verificado en 0.12.1/0.14.0 (`__setattr__` sólo trata nombres de metadatos de texto) | `DOCUMENTED_FACT` (código del binding) |
| Restauración | se retira en `finally` con `sf_obj.__dict__.pop("flush", None)` y se registra `instrumentation_restored` | `DOCUMENTED_FACT` |
| Versión distinta de soundfile | si no hay `__dict__`, si el nombre está ocupado o si `flush` no es invocable, la instrumentación queda en `no_disponible` y la política cae en la rama conservadora (no atribuye, no libera) ⇒ **nunca un `PASS` falso**, pero sí estados `CLOSE_ATTEMPTED_UNCONFIRMED` | `THEORETICAL_DEDUCTION` (lectura del código) / gravedad baja |
| Propiedad del `SNDFILE*` | una sola ejecución de `sf_close` por cierre; ramas mutuamente excluyentes; la liberación propia sólo ocurre si el flush observado lanzó antes de `sf_close` | `DOCUMENTED_FACT` (código) + `EXPERIMENTAL_RESULT` (AT-01-R4, Linux) |
| Cierre del descriptor | `_close_owned_fd()` verifica identidad `(st_dev, st_ino)` y no cierra si diverge o si `fstat` falla | `DOCUMENTED_FACT` |
| `BaseException` | el flush observado y el cierre nativo preservan la interrupción en `close_pending_exc`; los límites de B1/B2 capturan sólo `Exception` ⇒ `KeyboardInterrupt`/`SystemExit` se propagan | `DOCUMENTED_FACT` |
| Rutas de aborto | ruta rechazada ⇒ `FAIL` con motivo y **sin crear nada**; excepción ordinaria del coordinador ⇒ `UNKNOWN`; interrupción ⇒ propaga y no escribe JSON | `DOCUMENTED_FACT` |
| Aislamiento | exige ruta canónica, sin symlinks, vacía, bajo `$HOME/fase0_*` o `/storage/emulated/0/fase0_*`; protege el inodo de `.` y del directorio del script; prohíbe segmentos como `herramientas`, `.git`, `music`, `downloads`, `emulated`, `0` | `DOCUMENTED_FACT` |
| APIs no disponibles en Android | ninguna de las usadas por la candidata es exclusiva de glibc; `mallinfo2` está **fuera** de la candidata (sólo en la herramienta de medición) | `DOCUMENTED_FACT` |
| `--json-out` | exige directorio padre **vacío** y lo valida de nuevo; si el árbol ya contiene resultados, rechaza la escritura (no sobrescribe) | `DOCUMENTED_FACT` |
| Bloques B1/B2 | se ejecutan **en el mismo proceso**; no hay opción `--solo-b1/--solo-b2`; B1 y B2 están aislados entre sí (un fallo de B1 no impide B2) | `DOCUMENTED_FACT`; carencia documentada, propuesta en §8 |

**No se detectó ninguna incompatibilidad que impida usar R4 tal cual en Termux.** Las
incompatibilidades posibles son de la pila de dependencias (§3) y del sistema de archivos (§5), no
del código de la candidata. Cualquier propuesta de mejora se documenta abajo **sin implementarla**.

### 6.1. Propuestas (no implementadas, requieren autorización)

| ID | Propuesta | Motivo | Pruebas necesarias |
| --- | --- | --- | --- |
| P-01 | Añadir `--solo-b1` / `--solo-b2` (o `--formato {WAV,FLAC}`) | permitir bloques independientes y reanudar sin repetir | suite R4 ampliada + ejecución en Linux |
| P-02 | Registrar en el informe `native_release` y `fd_close_info` de cada lector B2 | hoy sólo se publican `close_states`; más evidencia de cierre nativo | idem |
| P-03 | Añadir un contador opcional de `sf_close` vía proxy de `_snd` (sólo diagnóstico) | observar el número real de liberaciones en el dispositivo | idem + revisión de Cris |
| P-04 | Emitir el JSON también a `stdout` con marca de tiempo si `--json-out` no se usa | ya ocurre (el informe se imprime), pero conviene documentarlo como línea base | — |
| P-05 | Comprobar `os.supports_dir_fd`/`os.supports_fd` al inicio y reportarlo | diagnóstico explícito de capacidades | idem |

Ninguna de estas propuestas se implementa en esta misión ni modifica la candidata.

---

### 6.2. Contrato de invocación de la candidata (C-04)

La candidata tiene **cuatro modos** que no deben confundirse, y sólo los dos últimos ejecutan
`main()`:

| Modo | Cómo se produce | Qué se ejecuta | Efectos | Uso en el protocolo |
| --- | --- | --- | --- | --- |
| Importación del módulo | `import sonda_pc02_…` | cuerpo del módulo | ninguno en disco; **no** se usa | prohibido |
| Interfaz CLI | `python -B <candidata> [args]` | `main(argv)` | según argumentos | — |
| Modo planificación (`--plan`) | CLI **sin** `--ejecutar-sonda-fase0` | `main()` → `print(build_plan_description()); return 0` | sólo `stdout` | C5 (acreditado estáticamente) |
| Ejecución real | CLI con `--ejecutar-sonda-fase0` y `--dir-*` | imports, fixtures, B1/B2, JSON | escritura en el destino | C6 (prohibido en esta misión) |

`DOCUMENTED_FACT` (código de `main()`):

- la rama del plan es **la primera** de `main()`, antes de los `import numpy/soundfile` y antes de
  cualquier `os.open`/`os.mkdir`;
- `build_plan_description()` sólo construye un diccionario con constantes y `_platform_metadata()`
  (lectura de `platform`, `sys` y `os.environ`);
- con `--ejecutar-sonda-fase0` y sin `--dir-*`, la sonda devuelve `2` sin tocar disco;
- si al ejecutar de verdad falla el `import` de dependencias, la sonda devuelve `1` y **escribe** un
  JSON con `status: UNKNOWN` cuando se pasó `--json-out` (evidencia útil, no un `PASS`).

**Consecuencia:** el modo planificación es apto para C5 siempre que la candidata sea exactamente la
acreditada por SHA-256; en caso contrario C5 queda `NOT_RUN`. Detalle operativo en
`COMANDOS_TERMUX_PROPUESTOS.md` §B.

### 6.3. Creación exclusiva y sellado (C-02 / C-01 de PREP-03)

**Por qué `[ ! -e ]` no basta (`DOCUMENTED_FACT`):** un enlace simbólico **roto** no satisface `-e`
(no hay destino), de modo que una comprobación basada sólo en `-e` deja pasar el nombre y la
redirección `>` seguiría el enlace. El protocolo adopta por eso creación exclusiva con
`O_CREAT|O_EXCL|O_NOFOLLOW` desde Python:

| Garantía | Base |
| --- | --- |
| falla si el **nombre** existe, incluya o no un destino válido | `O_EXCL` (POSIX), `EEXIST` |
| no abre el destino de un enlace final | `O_NOFOLLOW` (`ELOOP`) |
| no trunca un fichero existente | no se usa `>`, `>>`, `tee`, `cat >`, `cp`, `mv` sobre evidencia |
| contenido íntegro antes de cerrar | `os.write` en bucle + `os.fsync` |

**Lo que no se afirma:** la combinación «comprobar y luego crear» **no es atómica**; la atomicidad la
aporta únicamente `O_EXCL` sobre la existencia del nombre. Tampoco se resuelven aquí los componentes
intermedios de la ruta (posibles enlaces): eso lo cubren las precondiciones de sesión de C1/C6/C7 con
`pwd -P` y con `! -L` sobre cada directorio.

**Sellado determinista (`DOCUMENTED_FACT` del diseño):** el universo de C7 se congela en una lista de
rutas relativas ordenadas antes de las dos pasadas; el aparato de sellado vive en
`registro/control/`, excluido del universo por construcción; la comparación es byte a byte; y
`os.walk` se invoca con `onerror` para que un fallo de enumeración **no** se silencie (por defecto lo
haría). `UNKNOWN`/`NOT_RUN`: no se ha ejecutado, así que su comportamiento en el dispositivo no está
verificado (`RIESGOS` U-10).

### 6.4. Barrera de entorno, captura de códigos e inventario final (H-02…H-04)

**Barrera Termux/no-root (`DOCUMENTED_FACT` + `THEORETICAL_DEDUCTION`).** Termux instala en
`$PREFIX = …/com.termux/files/usr` y sitúa su `$HOME` en `…/com.termux/files/home`; la relación
`HOME == dirname(PREFIX)/home` es estructural y permite descartar entornos mixtos o prefijos
simulados. Se exige además que `$PREFIX` sea un **directorio real** y que exista `$PREFIX/bin`.
**No** se aceptan como prueba la presencia de `python`, que `uname` diga `Android` ni la existencia de
`/system/build.prop`: describen Android, no Termux. El UID se obtiene con `id -u` y debe ser numérico
y distinto de 0; si no puede determinarse, se aborta. **`UNKNOWN`:** el valor real de estas variables
en el dispositivo (no medido).

**Captura de `PIPESTATUS` (`DOCUMENTED_FACT`, manual de bash).** `PIPESTATUS` se reescribe tras
**cada** pipeline y también tras una orden simple. Por eso `rcsonda=${PIPESTATUS[0]}` seguido de
`rchelper=${PIPESTATUS[1]}` es incorrecto: la segunda lectura corresponde a la propia asignación
(arreglo de un elemento, valor 0). La forma correcta es copiar el arreglo completo en una sola
asignación —`pipeline_status=("${PIPESTATUS[@]}")`— inmediatamente después del pipeline y leer los
índices después; `set +e` evita que `errexit` corte antes de la copia y `$-` permite restaurar el
estado previo.

**Inventario final (`THEORETICAL_DEDUCTION`).** Dos recorridos no son un *snapshot* atómico: sin
bloqueos del sistema de archivos no puede garantizarse que nada cambie tras la última comprobación.
El protocolo, por tanto, (a) repite el recorrido con **las mismas reglas y exclusiones**, (b) compara
rutas relativas ordenadas y metadatos `(size, mtime_ns, mode)`, (c) lo hace lo más tarde posible y
(d) escribe en el propio estado `snapshot_atomico=false` y `exclusividad_frente_a_terceros=false`.
`OK` significa «pasadas idénticas **e** inventario idéntico», nunca «nada cambió nunca». Los cambios
posteriores a la última comprobación quedan fuera de lo demostrable (`UNKNOWN` por diseño).

**Inventario de directorios (PREP-05) (`DOCUMENTED_FACT` sobre POSIX).** Un directorio vacío no
aparece en ninguna lista de ficheros, y su `st_size` no es un identificador de contenido: en ext4 es
un múltiplo del tamaño de bloque y en f2fs/FUSE puede ser un valor arbitrario. Por eso el inventario
registra para cada directorio su ruta relativa, su tipo explícito (`dir`), su `mode` y su `mtime_ns`
—que cambia cuando se crea, borra o renombra una entrada dentro de él— y **no** su tamaño. La
existencia y los metadatos detectan altas, bajas y renombrados de directorios (incluidos los vacíos);
el contenido de los ficheros lo cubre el SHA-256 en dos pasadas. Los enlaces no se siguen: se
clasifican como rechazo si aparecen, igual que cualquier tipo no regular.

**Propagación del código de salida (PREP-05) (`DOCUMENTED_FACT`).** `exit N` con `N` en 0–255
conserva el código del proceso hijo tal como lo reporta `PIPESTATUS`; no hay truncamiento ni
normalización. Por eso C6 puede terminar con el código exacto de la sonda (`1` o `2`), y el valor
`1` queda reservado para sus propios abortos técnicos.

## 7. Riesgos específicos del dispositivo (declarados, no verificados)

| Riesgo | Efecto | Clase |
| --- | --- | --- |
| "Phantom process killer" de Android 12+ puede finalizar procesos en segundo plano | ejecución interrumpida ⇒ `NOT_RUN`; sin JSON | `HYPOTHESIS` (documentación pública de Android) |
| Ahorro de energía/Doze durante la ejecución | demora o corte | `HYPOTHESIS` |
| Termux de Google Play vs F-Droid (distinta versión de `targetSdk`) | diferencias de acceso a almacenamiento | `UNKNOWN` |
| `libsndfile` de Termux enlazada contra `libflac`/`libogg` presentes | FLAC disponible | `DOCUMENTED_FACT` (dependencias del paquete) |
| Actualizaciones de paquetes entre preparación y ejecución | versiones distintas a las registradas | `UNKNOWN` (el preflight las registra) |

**Mitigación de protocolo:** mantener la app en primer plano, ejecución corta (fixtures de 4096
frames × 2 canales), registrar versiones antes y después, y no borrar nada si el proceso se corta.

---

## 8. Límites de esta inspección

1. No se ejecutó código de la candidata ni pruebas: todo el análisis es lectura de código y de
   metadatos publicados.
2. No se accedió al dispositivo: las versiones reales son `UNKNOWN`.
3. No se verificó la compilación de `cffi` en Termux ni la carga de `libsndfile` en Bionic.
4. Las cifras de memoria y los resultados de AT-01-R2/R3/R4 son de Linux/glibc (`EXPERIMENTAL_RESULT`
   de misiones anteriores), no de Android.
5. `kcmp` y `mallinfo2` no están disponibles en el entorno objetivo: cualquier criterio que dependa
   de ellos queda `UNKNOWN` (ver `MATRIZ_PASS_FAIL_UNKNOWN.md`).

---

## 9. Fuentes consultadas (2026-12-01, reloj del contenedor de preparación)

| Fuente | Qué se tomó | Clase |
| --- | --- | --- |
| `github.com/termux/termux-packages` (API de contenidos y árbol `master`) | versiones y dependencias de `python`, `python-numpy`, `libsndfile`, presencia de `python-pip`, `libflac`, `binutils`; ausencia de `python-cffi`, `python-soundfile`, `python-typing-extensions`, `clang` (nombre exacto) | `DOCUMENTED_FACT` |
| `pypi.org/pypi/soundfile/json`, `…/cffi/json`, `…/numpy/json` | versiones, `requires_python`, dependencias y tipos de rueda | `DOCUMENTED_FACT` |
| Código instalado de soundfile 0.12.1 y 0.14.0 (lectura de texto) | `close()`, `flush()`, `__setattr__`, `closed`, búsqueda de `libsndfile`, `_soundfile_data` | `DOCUMENTED_FACT` |
| `AT01_R4/candidata/sonda_pc02_soundfile_io_at01r4.py` (lectura) | todas las afirmaciones sobre requisitos, rutas, APIs y aislamiento | `DOCUMENTED_FACT` |
| `AT01_R2/ANALISIS_H3_RESOURCE_OWNERSHIP.md`, `AT01_R3/ANALISIS_H3A_NATIVE_HANDLE.md`, `AT01_R4/ANALISIS_*.md` | comportamiento del cierre nativo ya demostrado en Linux | `EXPERIMENTAL_RESULT` / `DOCUMENTED_FACT` |
