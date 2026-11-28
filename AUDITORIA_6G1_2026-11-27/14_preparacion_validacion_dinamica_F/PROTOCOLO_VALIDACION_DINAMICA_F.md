# FASE 6G.1 — PROTOCOLO DE VALIDACIÓN DINÁMICA DEL HALLAZGO F

- **Estado del documento:** `DISEÑO PROPUESTO — NO EJECUTADO — PENDIENTE_REVISION_CRIS`
- **Estado de ejecución dinámica:** `NOT_EXECUTED` (`validacion_dinamica = "PENDIENTE"`)
- **Destinatario técnico:** CRIS (ChatGPT)
- **Repositorio:** `https://github.com/arielwilliam1986-source/SDV-SDI_SGM`
- **Punto de partida inmutable (R10):** `de20e52d3c099d6c3a5e6c14bc7d04ecf4198953` (padre R9: `95e15e226b7ae3a34e897d2211278f034b81e2cf`)
- **Fecha:** 2026-11-28 (UTC)
- **Plataforma objetivo principal:** Android / Termux (ARM64, Bionic libc)
- **Plataforma auxiliar de pre-verificación:** Linux (x86_64 / ARM64, glibc)

> **DECLARACIÓN EXPRESA DE NO EJECUCIÓN:** Este documento constituye exclusivamente una especificación técnica de diseño y auditoría previa. No se ha creado ningún script ejecutable, no se ha importado ni ejecutado ningún motor (`Hardened`, `EVO`, `MQR`), no se ha corrido ninguna batería histórica ni escenario `A1–E1`, no se ha instalado ninguna dependencia y el `FAIL` histórico `D18-R1 C5` permanece intacto. Todo bloque de pseudocódigo incluido en este documento es estrictamente ilustrativo y está etiquetado como **NO EJECUTABLE**.

---

## Bloque A — Objetivo y propiedad exacta que se pretende demostrar

### A.1. Contexto del Hallazgo F y límite del veredicto estático R10

En los tres motores del proyecto (`Hardened`, `EVO` y `MQR`), las máscaras espectrales en disco se crean mediante `np.lib.format.open_memmap(..., mode="w+", dtype=MASK_SAVE_DTYPE, shape=(plan.bins, plan.K))` dentro de un diccionario `mm`. Al concluir el bucle DSP, la secuencia destinada a volcar y liberar dichos mapeos es:

- `Hardened` (`run_experiment`, bajo `if write_masks:`) y `EVO` (`run_experiment`, bajo `if write_masks:`):
  `for arr in mm.values(): arr.flush()` seguido de `arr = None` y `del mm`.
- `MQR` (`_run_core`, incondicional):
  `for arr in mm.values(): arr.flush()` seguido de `arr = None`, `del mm` y `ctx["_recursos_6g1"].pop("memmaps", None)`.

En **R10** (`de20e52d3c099d6c3a5e6c14bc7d04ecf4198953`), el detector estático F verificó sobre el AST intraprocedural que los tres motores presentan la secuencia léxica completa sin patrones conservadores de retención conocidos (`CONCLUYENTE_TRUE` estático). Sin embargo, un análisis AST intraprocedural **no demuestra** el comportamiento real en memoria virtual ni en la tabla de descriptores del kernel durante la ejecución real bajo `gc.disable()`.

El objetivo del presente protocolo es definir cómo demostrar experimentalmente —cuando CRIS lo autorice— que, tras ejecutarse la secuencia de liberación natural (`flush()` -> `arr = None` -> eliminación de `mm` y de todo registro auxiliar), **todos los objetos `numpy.memmap` abiertos en `mm` (incluido específicamente el último elemento visitado por la variable de iteración `arr`) y sus recursos subyacentes de sistema operativo quedan liberados de forma natural y determinista por conteo de referencias, sin invocar manualmente `_mmap.close()` y con el recolector cíclico deshabilitado (`gc.disable()`)**.

### A.2. Separación estricta de los cinco hechos del ciclo de vida (`H1`–`H5`)

El protocolo prohíbe tratar «liberación del memmap» como un suceso monolítico. Se distinguen cinco hechos observables en capas distintas de la pila Python / NumPy / CPython / Kernel POSIX:

| ID | Hecho definido | Capa técnica | Condición exacta que lo define |
|---|---|---|---|
| **`H1`** | **Liberación de referencias Python del programa** | Ámbitos léxicos y contenedores Python | Todas las variables locales (`arr`, alias), entradas de contenedores (`mm`, `ctx["_recursos_6g1"]["memmaps"]`, listas/tuplas/dicts), cierres (`__closure__`, `__defaults__`, `__kwdefaults__`), atributos (`dtype.metadata`, `dtype.fields`) y marcos de excepción (`__traceback__`) del código evaluado han dejado de apuntar a cada instancia `numpy.memmap` y a cualquier vista derivada. |
| **`H2`** | **Desaparición (deallocación) del objeto `numpy.memmap`** | Runtime CPython / C-API de NumPy (`PyArrayObject`) | El contador `ob_refcnt` de la instancia `numpy.memmap` llega a `0` y CPython ejecuta `subtype_dealloc` -> `array_dealloc`, liberando la cabecera `PyArrayObject` y decrementando `PyArray_BASE(arr)` y `arr.__dict__["_mmap"]`. Observable mediante `weakref.ref(arr)() is None`. |
| **`H3`** | **Liberación / cierre natural del objeto `mmap.mmap`** | Módulo C `mmap` de CPython (`Modules/mmapmodule.c`) | El contador `ob_refcnt` del objeto `mmap.mmap` subyacente (`m = arr._mmap`) llega a `0` de forma natural (sin llamada previa a `m.close()`), disparando `mmap_object_dealloc`, que invoca internamente `munmap(m->data, m->size)` y `close(m->fd)` sobre el descriptor duplicado por `mmap.mmap`. Observable en CPython mediante `weakref.ref(m)() is None`. |
| **`H4`** | **Desaparición de las entradas VMA en `/proc/<pid>/maps`** | Gestor de memoria virtual del kernel (`mm_struct` / `vm_area_struct`) | Una lectura completa e íntegra (`status == "complete"`, `0` líneas no interpretables) de `/proc/<pid>/maps` registra `0` regiones de memoria virtual cuya identidad `(major(st_dev), minor(st_dev), st_ino)` coincida con el inodo del archivo `.npy`. |
| **`H5`** | **Desaparición de descriptores asociados en `/proc/<pid>/fd`** | Tabla de descriptores del proceso en el kernel (`files_struct`) | Un inventario completo y anclado (`complete == True`) de `/proc/<pid>/fd` registra `0` descriptores abiertos cuya identidad `fstat`/`stat` sea `(major(st_dev), minor(st_dev), st_ino)` cuando la apertura fue por ruta (`open_memmap(path)`), o registra únicamente los descriptores propietarios predeclarados por el llamante antes de su propio cierre verificado. |

### A.3. Demostración de no equivalencia y no simultaneidad entre `H1`–`H5`

Ningún subconjunto de `{H1, H2, H3, H4, H5}` implica automáticamente al resto ni ocurre necesariamente en el mismo instante:

1. **`H1` no implica `H2` (y el fallo original F era una violación parcial de `H1`):**
   - En el Hallazgo F original (`for arr in mm.values(): arr.flush(); del mm`), el contenedor `mm` se eliminaba, pero la variable local de iteración `arr` seguía viva apuntando al último memmap (`model_disagreement_map.npy`).
   - En `MQR`, tras `arr = None; del mm` (L2717–2718), `ctx["_recursos_6g1"]["memmaps"]` retiene todavía el diccionario durante una sentencia adicional hasta `.pop("memmaps", None)` (L2719).
   - Incluso si todas las variables léxicas visibles se ponen a `None` (`H1` aparente en variables locales), si existe un ciclo de referencias (p. ej. `arr.dtype = np.dtype("f4", metadata={"self": arr})` estudiado en R10, o un contenedor autorreferente) y **`gc.disable()` está activo**, `ob_refcnt(arr)` nunca baja a `0`: se cumple la limpieza léxica local pero **`H2` no ocurre**.
2. **`H2` no implica `H3`:**
   - En NumPy `1.26.4` (`numpy/core/memmap.py`, líneas 268–272), `self = ndarray.__new__(subtype, ..., buffer=mm)` guarda `mm` (`mmap.mmap`) en `PyArray_BASE(self)` y además en `self._mmap = mm`.
   - Si otro objeto retiene directamente `mm` sin retener `arr` —por ejemplo `mv = memoryview(arr._mmap)`, `buf_arr = np.frombuffer(arr._mmap, dtype=np.float32)`, una vista convertida cuyo `.base` sea `mm`, o un error del propio arnés que guarde `m = arr._mmap` en una variable fuerte—, al ejecutar `arr = None; del mm` el objeto `arr` muere (`weakref.ref(arr)() is None`, **`H2` cumplido**), pero `ob_refcnt(mm) > 0`: **`H3`, `H4` y `H5` NO ocurren** y el archivo permanece mapeado en escritura.
3. **`H3` no implica `H4`:**
   - `H3` acredita únicamente la destrucción de una instancia Python `mmap.mmap` concreta. Si el proceso abrió un segundo mapeo independiente sobre el mismo inodo `(major, minor, ino)`, `weakref.ref(m1)() is None` (`H3` para `m1`), pero `/proc/<pid>/maps` continúa mostrando una VMA activa para ese inodo (`H4` falso). Asimismo, si `/proc/<pid>/maps` no puede leerse de forma completa (`READ_UNREADABLE` o `READ_INCOMPLETE`), `H3` no autoriza deducir `H4`.
4. **`H4` y `H5` son ortogonales en POSIX/Linux/Android (`H4` no implica `H5` y `H5` no implica `H4`):**
   - **`H4` verdadero con `H5` falso (descriptor externo vivo sin mapeo):** cuando `np.memmap` se construye sobre un `fileobj` ya abierto (`memmap.py:226-227`, `nullcontext(filename)`) o sobre `/proc/self/fd/<fd_motor>` (caso demostrado `R2-C-A` en `D18-R2`), al destruirse `arr` y `mm` se ejecutan `munmap` y `close(fd_dup)` (`H4` se cumple: `maps == 0`), pero `fd_motor` permanece legítimamente abierto en `/proc/<pid>/fd` hasta que su propietario lo cierre.
   - **`H5` verdadero con `H4` falso (mapeo vivo sin ningún descriptor abierto en `/proc/<pid>/fd`):** en el estándar POSIX (`mmap(2)`), el kernel mantiene viva la referencia al `struct file` en `vma->vm_file` aunque el proceso cierre **todos** sus descriptores de archivo (`close(fd)`). En CPython 3.x sobre POSIX, `mmap.mmap` conserva un `dup(fd)` interno sólo para soportar `.size()`/`.resize()`; cualquier mapeo creado por una biblioteca C que cierre su `fd` inmediatamente tras `mmap(2)` tendrá **`0` entradas en `/proc/<pid>/fd` (`H5` cumplido) mientras la región sigue mapeada y escribible en `/proc/<pid>/maps` (`H4` incumplido)**. Por tanto, observar únicamente `/proc/<pid>/fd` produciría un falso positivo crítico.

### A.4. Propiedad compuesta que define la superación dinámica del Hallazgo F

Para cada archivo `.npy` creado en el diccionario `mm` (y en particular para todos los elementos `0 .. N-1`, incluido el último elemento `N-1` ligado a `arr`), la liberación natural queda demostrada **si y sólo si**, inmediatamente después de la secuencia de liberación bajo `gc.disable()` y con `0` colecciones del GC registradas por `gc.callbacks`:

1. `weakref.ref(arr_i)() is None` para todo `i in 0..N-1` (**`H2`** acreditado);
2. `weakref.ref(mmap_i)() is None` para todo `i in 0..N-1` (**`H3`** acreditado);
3. Lectura de `/proc/<pid>/maps` con `status == "complete"` y `count_for_identity(st_i) == 0` para todo `i in 0..N-1` (**`H4`** acreditado);
4. Inventario de `/proc/<pid>/fd` con `complete == True` y `matched_for_identity(st_i) == []` para todo `i in 0..N-1` en aperturas por ruta `open_memmap(path)` (**`H5`** acreditado);
5. Ninguna llamada a `mmap.close()` fue invocada en ningún punto del ciclo y el proceso no recibió señales de fallo de memoria (`SIGSEGV`, `SIGBUS`).

---

## Bloque B — Instrumentación de observación no intrusiva

La especificación detallada de estructuras de datos y formato JSON se recoge en `ESPECIFICACION_INSTRUMENTACION_F.md`. Aquí se fijan los instrumentos permitidos, su protocolo de aislamiento para **no alterar el conteo de referencias** y sus limitaciones intrínsecas.

### B.1. Invariante de no-retención del observador (*Observer-Retention Invariant*)

Un error clásico al auditar liberación por `refcount` en Python consiste en que el propio código de medición retenga accidentalmente el objeto observado o retrase su liberación. El protocolo impone cinco reglas estrictas de instrumentación:

1. **Registro de referencias débiles en función auxiliar efímera:** la extracción de `weakref.ref(arr)` y `weakref.ref(getattr(arr, "_mmap", None))` debe ocurrir dentro de una función auxiliar dedicada `registrar_sonda(arr)` que reciba `arr`, construya las tuplas de `weakref.ref` (sin *callbacks* que capturen variables locales) y retorne únicamente un identificador entero de sonda (`probe_id`). Al retornar `registrar_sonda`, su marco de pila CPython se destruye inmediatamente, dejando **`0` referencias fuertes adicionales** sobre `arr` y sobre `arr._mmap`.
2. **Prohibición de `gc.get_referrers()` y `inspect.stack()` durante las fases activas (`F0`–`F7`):** `gc.get_referrers(obj)` materializa listas nuevas con referencias fuertes a marcos y contenedores internos, alterando el grafo de referencias que se pretende medir.
3. **Prohibición de capturar tracebacks vivos con marcos que contengan `arr`:** en Python 3, `except Exception as exc:` liga `exc.__traceback__`, cuyos `tb_frame.f_locals` mantienen vivas **todas** las variables locales del marco donde ocurrió la excepción (incluido `arr`!). Toda captura diagnóstica debe formatear inmediatamente una cadena plana (`type(exc).__name__`, `errno`) o ejecutar `traceback.clear_frames` / salir del bloque sin conservar el objeto excepción.
4. **Prohibición de `sys.getrefcount(arr)` como prueba primaria:** `sys.getrefcount(x)` crea una referencia temporal en los argumentos de llamada (`+1`), depende de optimizaciones internas del intérprete (p. ej. objetos inmortales / *stack refs* en versiones recientes de Python) y sobre `arr` **no detecta** referencias directas mantenidas sobre `arr._mmap`. Se admite únicamente como telemetría secundaria informativa dentro de una función hoja aislada, jamás como criterio único.
5. **Separación de contenedores de telemetría:** las instantáneas de observación guardan exclusivamente tipos primitivos serializables (`int`, `str`, `bool`, listas/diccionarios de primitivos), nunca instancias de `ndarray`, `memmap`, `mmap`, `dtype` ni descriptores abiertos.

### B.2. Catálogo de instrumentos y limitaciones de cada uno

| Instrumento | Qué observa directamente | Limitaciones y modos de fallo | Rol en el protocolo |
|---|---|---|---|
| **`weakref.ref(arr)`** | Destrucción de la instancia `np.memmap` / `np.ndarray` (`H2`) en CPython (`PyArray_Type` define `tp_weaklistoffset`). | No detecta supervivencia de `arr._mmap` si otra referencia apunta directamente al `mmap.mmap`. Falla con `TypeError` si se intenta sobre tipos sin soporte de referencias débiles (`memoryview`, `tuple`, `bytes`). | Necesario para `H2`; insuficiente sin `weakref(_mmap)` y `/proc`. |
| **`weakref.ref(arr._mmap)`** | Destrucción de la instancia `mmap.mmap` (`H3`) en CPython (`mmap_object_type` define `tp_weaklistoffset`). | Si `arr` no es `np.memmap` o `_mmap` es `None` (p. ej. tras copia materializada), no aplica. No detecta un segundo `mmap` independiente abierto sobre el mismo archivo en el mismo proceso. | Necesario para `H3` en CPython; insuficiente sin `/proc/<pid>/maps`. |
| **`gc.disable()` + `gc.callbacks` + `gc.get_stats()`** | Garantiza que la liberación observada ocurre por caída determinista de `ob_refcnt` a `0` y no por barrido del recolector cíclico; detecta cualquier `gc.collect()` explícito invocado durante la prueba. | `gc.disable()` **no bloquea** llamadas explícitas a `gc.collect()` hechas por código externo; por ello `gc.callbacks` es indispensable para invalidar la corrida (`UNKNOWN` o `FAIL` de protocolo) si `collections_delta > 0`. | Condición de contorno obligatoria de toda la secuencia. |
| **`/proc/<pid>/maps` por `(major, minor, ino)`** | Presencia o ausencia real de regiones VMA mapeadas en el kernel (`H4`), independientemente de Python. | Sensible a errores de lectura o líneas malformadas (`R1-A` de `D18-R2`: nunca descartar líneas no interpretables; si ocurren -> `READ_INCOMPLETE` -> `UNKNOWN`). El kernel puede dividir una región en múltiples líneas VMA si cambian permisos/`madvise`; debe contarse el total de líneas con ese `(major, minor, ino)`. | Prueba primaria de kernel para `H4`. |
| **`/proc/<pid>/fd` + `/proc/<pid>/fdinfo` vía `os.scandir(dirfd)`** | Presencia o ausencia de descriptores abiertos hacia `(major, minor, ino)` (`H5`) y su modo de acceso (`O_RDONLY`, `O_WRONLY`, `O_RDWR`). | `os.listdir("/proc/self/fd")` induce falsos `ENOENT` por su propio descriptor temporal de enumeración (documentado en `D18-R2 R6-R2`); debe usarse `with os.scandir(dirfd) as it:` + `os.stat(entry.name, dir_fd=dirfd)` en línea (`R6-R3`). Cualquier error de enumeración, `stat` o `close(dirfd)` marca `complete=False` -> `UNKNOWN`. No detecta mapeos cuyo `fd` ya se cerró (`H5 != H4`). | Prueba primaria de kernel para `H5`. |
| **Identidad de archivo `fstat` / `lstat` (`major`, `minor`, `ino`, `size`, `sha256`)** | Garantiza que el archivo observado en disco es exactamente el creado por la prueba y no sufrió truncamiento, reemplazo por symlink ni borrado encubierto. | En sistemas de archivos virtuales FUSE/sdcardfs de Android los números de inodo o `st_dev` pueden sintetizarse dinámicamente si se usa almacenamiento compartido; exige ejecutar el directorio temporal sobre filesystem POSIX privado nativo (`ext4`/`f2fs` de `$TMPDIR` en Termux). | Ancla de correlación entre objeto, `fd` y `maps`. |
| **Metadatos de plataforma y versiones** | Registra `PID`, `Python`, `NumPy`, kernel, arquitectura, `PAGESIZE`, `ALLOCATIONGRANULARITY`, entorno Termux/Android y modo SELinux. | Informativo; no demuestra liberación, pero evita extrapolar resultados entre arquitecturas o versiones incompatibles. | Trazabilidad obligatoria por corrida. |

---

## Bloque C — Ciclo de vida y secuencia experimental controlada

### C.1. Estructura en dos niveles y prohibición de cierre forzado

El protocolo organiza los experimentos futuros (sujetos a aprobación previa de CRIS) en una batería controlada de casos aislados (**Serie S**, `S1`–`S9`), donde cada caso se ejecutaría en un **subproceso Python limpio e independiente** con `gc.disable()` activado antes de crear ningún `memmap`. En ningún paso del protocolo se invoca jamás `arr._mmap.close()` ni `mmap.close()`.

Para reproducir fielmente la cardinalidad real del diccionario `mm` de los motores (que abren múltiples máscaras y donde el defecto F retenía exclusivamente el **último** valor iterado), cada caso abre un diccionario `mm` con **`K = 4` archivos `.npy` distintos** (`m0.npy`, `m1.npy`, `m2.npy`, `m3.npy`, de tamaño pequeño y seguro, p. ej. `shape=(64, 64)`, `dtype=np.float32`, `16 KiB` de carga útil + cabecera `.npy`), verificando por separado los primeros `m0..m2` y el último `m3`.

### C.2. Fases canónicas de observación (`F0`–`F7`) en el camino principal (`S1`: secuencia corregida con `arr = None`)

| Fase | Acción controlada ejecutada | Estado esperado (`H1`–`H5`) | Observación verificable exigida | Condición de interrupción inmediata |
|---|---|---|---|---|
| **`F0` — Línea base pre-apertura** | Crear directorio exclusivo `0700`, activar `gc.disable()`, registrar `gc.callbacks`, crear o preparar rutas `m0..m3` sin mapear aún (o verificar inexistencia previa). | Sin objetos ni mapeos ni fds sobre `m0..m3`. | `maps_complete == True`, `fd_complete == True`, `0` entradas previas, `gc_enabled == False`, `gc_collections_delta == 0`. | Si `gc.isenabled()` es `True`, si `/proc/self/maps` o `/proc/self/fd` es ilegible/incompleto -> abortar caso con **`UNKNOWN`**. |
| **`F1` — Apertura y referencia original viva en `mm`** | Poblar `mm["m0"] .. mm["m3"]` mediante `np.lib.format.open_memmap(path_i, mode="w+", dtype=np.float32, shape=(64, 64))`, escribir un patrón determinista por tajadas `mm[k][0:4, :] = valor_k` sin crear variables duraderas y registrar sondas débiles `probe_0..probe_3`. | `H1..H5` **ACTIVOS** (no liberados) para los 4 archivos `m0..m3`. | Para todo `i in 0..3`: `weakref_arr[i]` vivo, `weakref_mmap[i]` vivo, `maps_count[i] >= 1` (`rw-s`), `fds_matched[i]` contiene `1` fd (`O_RDWR` en `fdinfo`), `gc_collections_delta == 0`. | Si algún `maps_count[i] == 0` o lectura `/proc` incompleta -> interrumpir (`UNKNOWN` si `/proc` incompleto; `FAIL` de precondición si `maps_count[i] == 0` con lectura completa). |
| **`F2` — Bucle `flush()` finalizado, variable `arr` aún viva** | Ejecutar `for arr in mm.values(): arr.flush()` (sin ejecutar todavía `arr = None` ni `del mm`). | `mm` retiene `m0..m3` y `arr` retiene adicionalmente `m3` (último en orden de inserción de `dict`). | Para `i in 0..3`: `weakref_arr[i]` vivo, `weakref_mmap[i]` vivo, `maps_count[i] >= 1`, `fds_matched[i]` no vacío. | Lectura `/proc` incompleta (`UNKNOWN`) o `gc_collections_delta > 0` (`UNKNOWN`). |
| **`F3a` — Paso intermedio diagnóstico (en `S2`) o reasignación `arr = None` (en `S1`)** | En `S1`: ejecutar `arr = None` manteniendo aún `mm` vivo un paso para observar que `mm` sigue reteniendo `m0..m3`. (En `S2`, contraste sin `arr = None`: ejecutar directamente `del mm` y comprobar que `m0..m2` se liberan pero **`m3` queda retenido**!). | En `S1`: `m0..m3` siguen vivos únicamente a través de `mm`. | En `S1`: para `i in 0..3`, `weakref_arr[i]` vivo, `maps_count[i] >= 1`. | Lectura `/proc` incompleta (`UNKNOWN`) o `gc_collections_delta > 0` (`UNKNOWN`). |
| **`F4` — Eliminación del contenedor `del mm` (liberación natural)** | En `S1`: ejecutar `del mm` (y en la variante `S1-MQR`, primero `del mm` comprobando que `ctx["_recursos_6g1"]["memmaps"]` aún retiene `m0..m3`, y acto seguido `ctx["_recursos_6g1"].pop("memmaps", None)`). | **`H1`–`H5` CUMPLIDOS** para los 4 archivos `m0..m3` por caída determinista de `ob_refcnt` a `0` sin GC. | Para **todo** `i in 0..3`: `weakref_arr[i] is None`, `weakref_mmap[i] is None`, `maps_count[i] == 0` (`READ_COMPLETE`), `fds_matched[i] == []` (`complete == True`), `gc_collections_delta == 0`. | Si cualquier lectura `/proc` es incompleta -> `UNKNOWN`. Si con lectura completa algún `i` mantiene `weakref != None`, `maps_count[i] > 0` o `fds_matched[i] != []` -> **`FAIL`**. |
| **`F5` — Verificación de persistencia e integridad en disco post-liberación** | Con los 4 memmaps ya liberados (`maps == 0`, `fds == []`), comprobar mediante `os.lstat` que `m0..m3` siguen existiendo con el mismo `(st_dev, st_ino)` y tamaño exacto esperado, y calcular su `SHA-256` por lectura secuencial ordinaria (`with open(..., "rb")`) cerrando el fd al salir del bloque `with`. | Archivos íntegros en disco, `0` mapeos y `0` fds residuales tras el cálculo de hash. | `identidad_actual == identidad_inicial`, `sha256` estable en dos lecturas consecutivas, `maps_count == 0`, `fds_matched == []`. | Si el inodo cambió o faltan bytes volcados por `flush()` -> **`FAIL`**. |

### C.3. Matriz completa de casos experimentales (`S1`–`S9`) para distinguir cada mecanismo de retención

Además de la secuencia positiva `S1`, el protocolo exige controles negativos y de retención escalonada (`S2`–`S9`) para demostrar que la instrumentación **detecta con sensibilidad real** cada familia de retención identificada entre R1 y R10 y observa la liberación natural exacta cuando desaparece la última referencia:

| Caso | Fenómeno del ciclo de vida evaluado | Secuencia tras `for arr in mm.values(): arr.flush()` | Observación intermedia exigida (antes de soltar la retención extra) | Observación final tras soltar la última referencia (sin `gc.collect()`, salvo sonda diagnóstica en `S9`) | Propósito metodológico |
|---|---|---|---|---|---|
| **`S1`** | **Secuencia corregida estándar (`Hardened`/`EVO`)** | `arr = None; del mm` | Tras `arr = None` (con `mm` vivo): `4/4` vivos. | Tras `del mm`: `0/4` vivos (`H2..H5` cumplidos en `m0..m3`). | Demostrar liberación natural completa con `arr = None; del mm` bajo `gc.disable()`. |
| **`S1b`** | **Secuencia corregida con registro auxiliar (`MQR`)** | `arr = None; del mm` y después `ctx["_recursos_6g1"].pop("memmaps", None)` | Tras `arr = None; del mm` (con `ctx` aún reteniendo el dict): `4/4` siguen vivos (`maps >= 1`). | Tras `.pop("memmaps", None)`: `0/4` vivos (`H2..H5` cumplidos en `m0..m3`). | Demostrar el efecto exacto del segundo alias del diccionario `mm` en `MQR`. |
| **`S2`** | **Reproducción controlada del Hallazgo F original (control negativo de sensibilidad)** | Omitir `arr = None`: ejecutar sólo `del mm` | `m0, m1, m2` pasan a `0` (`weakref is None`, `maps == 0`, `fds == []`), mientras **`m3` (último iterado) permanece VIVO** (`weakref_arr[3]` vivo, `maps_count[3] >= 1`, `fds_matched[3] != []`). | Al ejecutar después `arr = None`: `m3` cae inmediatamente a `0` (`H2..H5` cumplidos). | Probar que el protocolo reproduce y detecta inequívocamente el Hallazgo F sin falsos positivos. |
| **`S3`** | **Alias directo `b = arr`** | Crear `b = arr`; ejecutar `arr = None; del mm` | `m0..m2` liberados; `m3` retenido por `b` (`maps_count[3] >= 1`). | Ejecutar `b = None`: `m3` se libera naturalmente (`maps_count[3] == 0`, `fds == []`). | Distinguir referencia de variable de bucle frente a alias secundario. |
| **`S4`** | **Vistas derivadas simples y encadenadas (`v1 = arr[4:16]`, `v2 = v1[2:6]`)** | Ejecutar `arr = None; del mm`; luego `v1 = None`; finalmente `v2 = None` | Tras `arr = None; del mm`: `m3` sigue mapeado. Tras `v1 = None` (con `v2` viva): **`m3` sigue mapeado** (`maps_count[3] >= 1`, `weakref_mmap[3]` vivo). | Tras `v2 = None`: `m3` se desmapea naturalmente (`maps_count[3] == 0`, `fds == []`). | Demostrar retención transitiva por vistas y cadena `.base`/`_mmap` (`R2-A2`/`R2-A3`). |
| **`S5`** | **Vista convertida a `np.ndarray` / `memoryview(arr._mmap)` (`H2` cumplido pero `H3`–`H5` retenidos)** | Crear `mv = memoryview(arr._mmap)`; ejecutar `arr = None; del mm`; luego `mv.release(); del mv` | Tras `arr = None; del mm`: **`weakref_arr[3] is None` (`H2` cumplido)**, pero `weakref_mmap[3]` sigue vivo, `maps_count[3] >= 1` y `fds_matched[3] != []` (`H3`–`H5` incumplidos). | Tras `mv.release(); del mv`: `weakref_mmap[3] is None`, `maps_count[3] == 0`, `fds_matched[3] == []`. | Demostrar experimentalmente la no equivalencia `H2 != H3` y por qué `weakref(arr)` solo no basta. |
| **`S6`** | **Contenedores y comprensiones/generadores/cierres (R9)** | Subcasos: `(a)` comprensión inmediata `[arr[0:4].sum() for _ in (1,)]` (no retiene); `(b)` generador perezoso `g = (x for x in arr)` y `g2 = (arr for arr in arr)` (retienen iterador sobre `m3`); `(c)` `fn = lambda arr=arr: None` (retiene en `__defaults__`). | Tras `arr = None; del mm`: en `(a)` `0/4` retenidos; en `(b)` y `(c)` `m3` permanece mapeado (`maps_count[3] >= 1`). | Tras `g = None; g2 = None; fn = None`: `m3` se libera naturalmente (`maps_count[3] == 0`). | Conectar las garantías estáticas de R9 con evidencia dinámica real. |
| **`S7`** | **Retención a través de `arr.dtype.metadata` (R10)** | Adjuntar `arr.dtype = np.dtype(np.float32, metadata={"holder": arr[0:4]})` (vista acíclica sobre `m3` guardada en `metadata`); hacer `saved_dt = arr.dtype`; ejecutar `arr = None; del mm`; luego `saved_dt = None`. | Tras `arr = None; del mm` (con `saved_dt` viva): `saved_dt.metadata["holder"]` mantiene viva la vista sobre `m3` -> **`maps_count[3] >= 1` y `fds_matched[3] != []`**. | Tras `saved_dt = None`: `m3` se libera naturalmente (`maps_count[3] == 0`, `fds_matched[3] == []`) sin necesidad de GC porque `saved_dt -> metadata -> slice -> m3` (donde `m3.dtype` se restauró o cuando `holder` apunta a una vista de otro memmap `m2`!) es un DAG acíclico. *(Nota importante sobre ciclos en `S8` abajo).* | Validar dinámicamente la justificación C-API de la Revisión 10 (`PyArray_Descr.metadata`). |
| **`S8`** | **Ciclo de referencias bajo `gc.disable()` (`arr.dtype` autorreferente o lista cíclica)** | Crear ciclo explícito `ciclo = [arr]; ciclo.append(ciclo)` (o `arr.dtype = np.dtype(np.float32, metadata={"self": arr})`); ejecutar `arr = None; del mm; del ciclo` manteniendo `gc.disable()`. | Con `gc.disable()`: aunque **no queda ninguna variable léxica viva** (`H1` léxico cumplido), `ob_refcnt > 0` por el ciclo -> `weakref_arr[3]` vivo, `maps_count[3] >= 1`, `fds_matched[3] != []`. | Bajo `gc.disable()`, el recurso **NO se libera** (demuestra que cualquier patrón cíclico fracasaría en producción bajo `gc.disable()`). Como paso diagnóstico final aislado antes de salir del subproceso, una llamada controlada a `gc.collect()` verifica la ruptura del ciclo sin convertir jamás un ciclo de motor en `PASS`. | Separar rigurosamente conteo de referencias frente a recolección cíclica. |

> **Nota técnica fina sobre `S7` vs `S8`:** si se asigna `arr.dtype = np.dtype(np.float32, metadata={"self": arr})` sobre el mismo `arr`, se forma el ciclo `arr -> descr -> metadata -> arr`, que pertenece a `S8` (no se libera bajo `gc.disable()` ni siquiera tras `saved_dt = None`!). En cambio, si `arr_3.dtype = np.dtype(np.float32, metadata={"other": mm["m2"]})` (sin ciclo) y se conserva `saved_dt = arr_3.dtype`, tras `arr = None; del mm` el grafo `saved_dt -> metadata -> m2` es **acíclico**: `m3` muere al instante, `m2` queda retenido exclusivamente por `saved_dt`, y al hacer `saved_dt = None` `m2` se libera de forma 100 % determinista bajo `gc.disable()`. Incluir ambos (`S7` acíclico y `S8` cíclico) aísla con precisión matemática los dos efectos.

### C.4. Pseudocódigo ilustrativo de la secuencia controlada (NO EJECUTABLE)

```text
# ============================================================================
# PSEUDOCÓDIGO ILUSTRATIVO — NO EJECUTABLE
# Prohibida su ejecución sin revisión y autorización expresa de CRIS.
# No importa motores, no usa _mmap.close(), no usa shutil.rmtree().
# ============================================================================

PROCEDIMIENTO_ILUSTRATIVO_CASO_S1(directorio_raiz_temporal_aislado):
    1. VERIFICAR que realpath(directorio_raiz_temporal_aislado) NO solapa con el repositorio.
    2. CREAR subdirectorio único con os.mkdir(ruta_caso, modo=0o700) [O_EXCL implícito en mkdir].
    3. EJECUTAR gc.disable() y REGISTRAR callback en gc.callbacks para auditar colecciones = 0.
    4. TOMAR instantánea F0 (/proc/self/maps completo, /proc/self/fd vía scandir(dirfd) completo).
       SI F0 no es completa o gc está habilitado -> ABORTAR caso con estado UNKNOWN.

    5. ABRIR diccionario mm = {} con 4 entradas ("m0".."m3") vía np.lib.format.open_memmap:
         PARA cada clave k_i en ("m0", "m1", "m2", "m3"):
             mm[k_i] = open_memmap(ruta_unica_i, mode="w+", dtype=float32, shape=(64, 64))
             identidad_i = fstat_por_ruta_sin_symlink(ruta_unica_i)   # (major, minor, ino, size)
             sonda_i = REGISTRAR_SONDA_EFIMERA(mm[k_i])               # guarda solo weakref(arr) y weakref(_mmap)

    6. TOMAR instantánea F1 -> exigir 4/4 vivos en weakref_arr, weakref_mmap, maps y fds.

    7. EJECUTAR bucle de volcado:
         PARA arr EN mm.values():
             arr.flush()
       TOMAR instantánea F2 -> exigir 4/4 vivos (mm + variable de bucle arr sobre "m3").

    8. EJECUTAR limpieza de variable de iteración:
         arr = None
       TOMAR instantánea F3 -> 4/4 vivos aún por mm.

    9. EJECUTAR eliminación del contenedor (SIN tocar jamás _mmap.close()):
         del mm
       TOMAR instantánea F4:
         - SI maps_status != "complete" O fd_inventory.complete != True O gc_collections_delta != 0:
               CLASIFICAR caso como UNKNOWN y saltar a limpieza segura.
         - VERIFICAR para i en 0..3:
               weakref_arr[i]() == None
               AND weakref_mmap[i]() == None
               AND maps_count(identidad_i) == 0
               AND fds_matched(identidad_i) == []

   10. TOMAR instantánea F5 de integridad en disco (lstat == identidad_i, SHA-256 estable, 0 fds/maps).

   11. EN BLOQUE finally (limpieza quirúrgica sin shutil.rmtree):
         SOLO SI para un archivo propio i se acreditó maps_count(identidad_i) == 0
         Y fds_matched(identidad_i) == [] Y lstat(ruta_unica_i) == identidad_i:
             os.unlink(ruta_unica_i)
         SI el directorio ruta_caso quedó vacío y su lstat coincide con el creado en paso 2:
             os.rmdir(ruta_caso)
```

---

## Bloque D — Seguridad, aislamiento y recuperación

### D.1. Aislamiento físico del espacio de trabajo temporal

1. **Ubicación estrictamente externa al repositorio:** el directorio base temporal se ubicará bajo el directorio temporal nativo del usuario (`$TMPDIR` en Termux, típicamente `/data/data/com.termux/files/usr/tmp`, o `/tmp` en Linux), verificando antes de crear nada:
   - que su sistema de archivos sea local POSIX (`ext4`, `f2fs`, `tmpfs` con espacio acreditado por `os.statvfs >= 64 MiB` libres; en Android queda **prohibido** usar `/sdcard` o `/storage/emulated/...` por capas FUSE/sdcardfs);
   - que `os.path.realpath(base_tmp)` no sea igual, ancestro ni descendiente de `os.path.realpath(REPO_ROOT)`, verificando también desigualdad de `(st_dev, st_ino)` contra la raíz del repositorio, `ETAPA_6G1_CORRECCION_LECTURA_SEGURA/` y `AUDITORIA_6G1_2026-11-27/`.
2. **Nombres únicos por ejecución y creación exclusiva:**
   - Identificador de corrida: `f6g1_dynf_<YYYYMMDDTHHMMSSZ>_p<pid>_<token_hex_64bits>`.
   - El directorio de la corrida se crea únicamente mediante `os.mkdir(ruta_corrida, 0o700)` (sin `exist_ok=True`; si ya existe, se aborta de inmediato sin tocar nada).
   - Cada subcaso `S1..S9` crea su propio subdirectorio `0700` exclusivo y sus propios nombres `m0_<token>.npy .. m3_<token>.npy`.

### D.2. Regla de limpieza no destructiva y prohibición absoluta de `shutil.rmtree()`

1. **Prohibición absoluta de `shutil.rmtree()`:** no se empleará `shutil.rmtree()` sobre ninguna ruta (ni siquiera sobre el directorio temporal de la corrida).
2. **Registro de propiedad acreditada por inodo (`OWNED_RESOURCES`):** cada archivo o subdirectorio creado por la propia prueba se inscribe en una tabla en memoria con `(ruta_absoluta, st_dev, st_ino, tipo)` en el instante de su creación.
3. **Condición previa obligatoria antes de `os.unlink()`:** un archivo temporal propio **sólo** puede eliminarse en el bloque `finally` si se cumplen **las cuatro** condiciones siguientes:
   - figura en `OWNED_RESOURCES`;
   - `os.lstat(ruta)` (sin seguir enlaces simbólicos) confirma que `S_ISREG(st_mode)` y `(st_dev, st_ino)` coinciden exactamente con el registro;
   - la última lectura de `/proc/<pid>/maps` es `READ_COMPLETE` con `0` entradas para ese `(major, minor, ino)`;
   - el último inventario de `/proc/<pid>/fd` es `complete == True` con `0` descriptores para ese `(major, minor, ino)`.
4. **Actuación ante mapeo residual o observación ambigua:** si el mapeo sigue activo (`FAIL` o control negativo retenido) o la lectura de `/proc` resultó `UNKNOWN`, el protocolo **NO ejecuta `os.unlink()`** sobre ese archivo temporal (evitando crear mapeos huérfanos `... (deleted)` difíciles de auditar y evitando enmascarar el estado), deja constancia explícita de la ruta conservada en el registro de evidencia y finaliza limpiamente el subproceso hijo para que el kernel libere las páginas al extinguirse el proceso.

### D.3. Prevención garantizada de `SIGSEGV`, `SIGBUS` y corrupción del repositorio

1. **Prevención de `SIGSEGV` (`SEGV_MAPERR` / `SEGV_ACCERR`, lección directa de `D18-R1 C5`):**
   - Cuando `ndarray.__new__(..., buffer=mm)` construye un `np.memmap`, NumPy obtiene temporalmente un `Py_buffer` sobre `mm`, copia el puntero crudo `char *data` a `PyArray_DATA(arr)` y **libera inmediatamente el `Py_buffer`** (`PyBuffer_Release`), manteniendo vivo `mm` sólo mediante `Py_INCREF(mm)` en `PyArray_BASE(arr)` y `arr._mmap`. Por ello `mm->exports == 0` y una llamada manual a `mm.close()` **no lanza `BufferError`**, sino que ejecuta `munmap()` dejando punteros C colgantes en cualquier array o vista viva -> `SIGSEGV`.
   - El protocolo elimina de raíz esta clase de fallo al **prohibir toda llamada a `mm.close()` / `_mmap.close()`**: `munmap()` sólo puede ejecutarse desde `mmap_object_dealloc` cuando el propio runtime CPython acredita `ob_refcnt(mm) == 0` (momento en el que es imposible que exista en Python ningún `ndarray` o `memoryview` vivo con `base == mm`).
2. **Prevención de `SIGBUS` (`BUS_ADRERR`):**
   - Prohibición total de `os.truncate()` / `os.ftruncate()` sobre archivos creados o mapeados.
   - Tamaño fijo pequeño (`<= 64 KiB` por archivo `.npy`, `< 512 KiB` por subcaso) previa comprobación de espacio libre suficiente (`statvfs`), evitando fallos de reserva de bloques en escrituras `MAP_SHARED` durante `flush()`.
3. **Aislamiento por subproceso e inmunidad del repositorio:**
   - Cada subcaso dinámico correría en su propio proceso hijo con `cwd = ruta_corrida` (fuera del repositorio) y sin permisos de escritura necesarios sobre el árbol Git.
   - Si un subproceso recibiera `SIGINT`, `SIGTERM`, `SIGKILL` (p. ej. *Phantom Process Killer* de Android) o cualquier señal fatal, el repositorio permanece intacto (`0` archivos tocados) y el supervisor padre clasifica la terminación anormal por código de salida (`returncode < 0` -> señal recibida).

---

## Bloque E — Criterios formales de adjudicación y separación por plataforma

### E.1. Tabla de estados de adjudicación

Se mantiene la precedencia estricta del proyecto: **`FAIL > UNKNOWN > PASS`**, con el estado previo **`NOT_EXECUTED`** mientras no exista autorización expresa de CRIS y ejecución real.

| Veredicto | Definición exacta y condiciones necesarias | Ejemplos concretos de activación |
|---|---|---|
| **`NOT_EXECUTED`** | Protocolo diseñado pero aún no autorizado por CRIS o aún no corrido en la plataforma correspondiente. **Estado actual obligatorio en todas las plataformas.** | Estado presente en esta entrega (`14_preparacion_validacion_dinamica_F/`). |
| **`PASS`** | **Todas** las condiciones siguientes se cumplen simultáneamente en la plataforma evaluada: (1) versión y entorno verificados; (2) `gc.disable()` activo desde antes de abrir `mm` y `gc_collections_delta == 0` verificado por `gc.callbacks`; (3) lecturas de `/proc/<pid>/maps` en `READ_COMPLETE` e inventarios de `/proc/<pid>/fd` en `complete == True` en todas las fases; (4) en `S1` y `S1b`, tras `arr = None; del mm` (+ `.pop("memmaps")` en `S1b`), los `4/4` memmaps cumplen `H2` (`weakref_arr is None`), `H3` (`weakref_mmap is None`), `H4` (`maps_count == 0`) y `H5` (`fds_matched == []`), con datos íntegros en disco (`F5`); (5) todos los controles de sensibilidad y retención (`S2`–`S8`) muestran exactamente la retención intermedia esperada mientras vive la referencia adicional y la liberación natural al soltarla (excepto `S8` bajo `gc.disable()`, que debe permanecer retenido mientras el ciclo exista); (6) `0` llamadas a `_mmap.close()` y `0` señales fatales. | Corrida completa e íntegra de `S1`–`S8` sin lecturas ambiguas ni colecciones GC. |
| **`FAIL`** | Existe evidencia reproducible con lecturas completas de cualquiera de estos hechos: (1) en `S1` o `S1b`, tras la secuencia completa de liberación natural, al menos un `memmap` conserva `weakref_arr != None`, `weakref_mmap != None`, `maps_count > 0` o `fds_matched != []`; (2) pérdida o corrupción de bytes tras `flush()` en `F5`; (3) terminación por señal (`SIGSEGV`, `SIGBUS`, `SIGABRT`); (4) un control negativo obligatorio (`S2`–`S8`) **no** detecta la retención esperada (ceguera del instrumento -> invalida la capacidad probatoria del arnés). | Retención real del último memmap tras `arr = None; del mm`, fallo de `flush()`, o instrumento incapaz de detectar `S2`. |
| **`UNKNOWN`** | Ausencia de `FAIL` probado, pero la evidencia es incompleta, inaccesible, contradictoria entre indicadores o dependiente de una condición no acreditada: (1) `/proc/<pid>/maps` devuelve `READ_UNREADABLE` o `READ_INCOMPLETE`; (2) `/proc/<pid>/fd` devuelve `complete == False` (p. ej. `EACCES`, `ENOENT` concurrente, fallo de `close(dirfd)`); (3) `gc.callbacks` detecta alguna colección no solicitada (`gc_collections_delta > 0`); (4) discrepancia no explicada entre indicadores (p. ej. `weakref_mmap is None` con `maps_count > 0` en ausencia de segundo mapeo conocido); (5) entorno sin la dependencia requerida (`numpy` ausente o versión distinta de la autorizada por CRIS). **Jamás se convierte `UNKNOWN` en `PASS`.** | Sandbox sin NumPy instalado; política SELinux que impide leer `/proc/self/maps` de forma completa; interrupción externa `SIGINT`. |

### E.2. Adjudicación desglosada por plataforma (Termux/Android principal vs Linux auxiliar)

El protocolo prohíbe extrapolar un resultado obtenido en Linux x86_64 para declarar cerrada la validación dinámica en Android/Termux:

| Escenario en Linux (auxiliar) | Escenario en Termux/Android (objetivo principal) | Adjudicación dinámica global del Hallazgo F | Justificación |
|---|---|---|---|
| `NOT_EXECUTED` | `NOT_EXECUTED` | **`NOT_EXECUTED` (`PENDIENTE`)** | Estado actual previo a autorización de CRIS. |
| `PASS` | `NOT_EXECUTED` | **`PENDIENTE` (no `PASS` global)** | Linux valida el mecanismo CPython/NumPy/POSIX auxiliar, pero no sustituye Bionic, kernel Android, ARM64 (4K/16K pages) ni políticas SELinux de Termux. |
| `PASS` | `UNKNOWN` | **`UNKNOWN` (no `PASS` global)** | Sin evidencia completa en la plataforma objetivo principal no se acredita cierre dinámico. |
| Cualquiera | `FAIL` | **`FAIL`** | Fallo demostrado en la plataforma objetivo principal. |
| `FAIL` | Cualquiera | **`FAIL` (bloqueante hasta diagnóstico)** | Un fallo reproducible en Linux revela retención o defecto del protocolo que debe resolverse antes de aceptar cierre. |
| `PASS` (o `NOT_EXECUTED` si se corre directo en móvil autorizado) | **`PASS`** | **`PASS` (únicamente en el alcance autorizado por CRIS)** | Evidencia completa y congruente acreditada directamente en Android/Termux. |

---

## Bloque F — Análisis detallado de riesgos y limitaciones

### F.1. Diferencias entre Android/Termux y Linux estándar

1. **Biblioteca C y llamadas al sistema (`Bionic` vs `glibc`):** en Termux, Python y NumPy enlazan contra Bionic libc de Android. `os.scandir(dirfd)` y `os.stat(name, dir_fd=dirfd)` delegan en `fdopendir`/`readdir`/`fstatat` de Bionic (compatibles en Python 3.7+ sin usar `ctypes` ni números de syscall dependientes de ABI), pero su disponibilidad efectiva debe verificarse en tiempo de ejecución mediante `os.scandir in os.supports_fd` y `os.stat in os.supports_dir_fd` (`D18-R2 R6-R3`). Si alguno no estuviera soportado, el modo `"path"` no anclado **debe declararse explícitamente** y cualquier carrera `ENOENT` produce `UNKNOWN`.
2. **Tamaño de página y granularidad de mapeo (`4 KiB` vs `16 KiB` en Android ARM64 moderno):** Android 15+ sobre ARM64 soporta kernels con `PAGESIZE = 16384` bytes (`16 KiB`) además de `4096` bytes (`4 KiB`). En `numpy/core/memmap.py` (líneas 265–268), `start = offset - offset % mmap.ALLOCATIONGRANULARITY`. Con cabecera `.npy` de `128` bytes, `start == 0` tanto en `4 KiB` como en `16 KiB`, por lo que `mmap` mapea desde el byte `0` del archivo; el protocolo registra siempre `mmap.PAGESIZE` y `mmap.ALLOCATIONGRANULARITY` y nunca codifica constantes fijas de alineación `4096`.
3. **Sistemas de archivos en Android (`ext4`/`f2fs` privado vs FUSE/`sdcardfs` compartido):** bajo `/sdcard` o `/storage/emulated/0`, Android interpone demonios FUSE que pueden alterar permisos, cachear cierres asíncronamente o sintetizar números de inodo/`st_dev`. El protocolo restringe el directorio temporal exclusivamente al espacio privado POSIX de Termux (`$TMPDIR`, en partición `/data` `ext4`/`f2fs`).
4. **Gestión agresiva de procesos en Android (*Phantom Process Killer* / LMKD):** Android 12+ puede terminar subprocesos intensivos con `SIGKILL` (código `-9`). Cada subcaso `S1..S9` usa archivos diminutos (`~16 KiB`) y duración de milisegundos; si aun así ocurriera `returncode == -9`, se registra como interrupción externa (`UNKNOWN` con causa `SIGKILL_EXTERNAL`), distinguida de `SIGSEGV` (`-11`) o `SIGBUS` (`-7`) que son `FAIL`.

### F.2. Particularidades de `/proc` y diferencias de permisos

1. **Acceso a `/proc/self/*` frente a `/proc` global:** en Android (`u:r:untrusted_app` bajo SELinux) y en sistemas Linux endurecidos con `hidepid=2`, enumerar `/proc` global suele estar bloqueado (`EACCES`), pero `/proc/self/maps`, `/proc/self/fd` y `/proc/self/fdinfo` pertenecen al propio proceso (`euid` idéntico). Aun así, el protocolo **no asume** que sean siempre legibles: cualquier `PermissionError` / `OSError` en `/proc/self/*` produce `READ_UNREADABLE` o `complete=False` -> **`UNKNOWN`**, jamás `PASS`.
2. **No utilización de `/proc/self/pagemap` ni `/proc/self/smaps_rollup`:** en kernels Linux/Android modernos, `pagemap` restringe direcciones físicas sin `CAP_SYS_ADMIN` y `smaps` añade sobrecarga innecesaria; `/proc/self/maps` proporciona de forma estándar los campos `addr perms offset dev inode pathname` requeridos para identificar `(major, minor, ino)`.
3. **División o fusión de VMAs en `/proc/self/maps`:** el kernel puede representar un único `mmap` como más de una línea VMA si distintas páginas tienen estados distintos. Por ello, durante fases vivas (`F1`–`F3`) la condición exigida es `count_for_identity(st) >= 1` (no igualdad rígida a `1`), mientras que tras la liberación (`F4`–`F5`) la condición exigida es estrictamente **`count_for_identity(st) == 0`** sobre lectura completa.
4. **Carrera de enumeración en `/proc/self/fd`:** usar `os.listdir("/proc/self/fd")` abre internamente un descriptor temporal de directorio que aparece listado en el propio resultado y se cierra antes del posterior `os.stat`, provocando un `FileNotFoundError (ENOENT)` artificial (`D18-R2 R6-R2`). Se mitiga usando exclusivamente iteración en línea `with os.scandir(dirfd) as it:` con `os.stat(entry.name, dir_fd=dirfd)` antes de que `it` se agote (`R6-R3`).

### F.3. Comportamiento de `weakref`, referencias internas de NumPy, ciclos y `gc.disable()`

1. **Referencias internas de NumPy `1.26.4`:**
   - Una instancia raíz `arr = open_memmap(...)` mantiene **dos** enlaces internos al mismo `mmap.mmap`: `PyArray_BASE(arr)` (en C) y `arr._mmap` (en `arr.__dict__`). Ambos son acíclicos (`mm` no apunta a `arr`).
   - Una rebanada `v = arr[lo:hi]` sobre `np.memmap` ejecuta `memmap.__array_finalize__(self, arr)` (`memmap.py:289-294`), copiando `v._mmap = arr._mmap` además de enlazar `PyArray_BASE(v)`. Mientras `v` viva, `v._mmap` mantiene vivo el `mmap.mmap` aunque `arr` se destruya.
   - Atributos auxiliares de `ndarray` no escalares como `arr.flags` (`PyArrayFlagsObject`), `arr.ctypes` (`_ctypes` guarda `_arr`), `arr.flat` (`PyArrayIterObject`), `arr.data` (`memoryview`), `arr.T`/`arr.real`/`arr.imag` y `arr.dtype` con `metadata`/`fields` (demostrado en R10) **retienen** referencias al array o a su descriptor.
2. **Ciclos y `gc.disable()`:**
   - Los motores reales corren la batería de auditoría con `gc.disable()` permanente para exigir liberación determinista por conteo de referencias.
   - Bajo `gc.disable()`, cualquier referencia cíclica (directa o indirecta, p. ej. `dtype.metadata` autorreferente o un `traceback` retenido en una variable local) impide indefinidamente que `ob_refcnt` llegue a `0`.
   - `gc.disable()` no bloquea llamadas manuales `gc.collect()`: de ahí la obligatoriedad de `gc.callbacks` para detectar y descalificar cualquier colección accidental durante la medición.
3. **Sensibilidad a la versión de NumPy:**
   - El proyecto especifica `NumPy 1.26.4`. En `NumPy 2.0+` cambiaron rutas internas (`numpy._core.memmap`), reglas de copia (`copy=None` vs `False`) y parte de la infraestructura de `DType`. El protocolo registra `numpy.__version__` y exige declarar expresamente si una corrida auxiliar se ejecutase sobre cualquier versión distinta de `1.26.4` (no extrapolable como cierre sin validación en `1.26.4`).

### F.4. Matriz de falsos positivos (FP) y falsos negativos (FN) por indicador y neutralización conjunta

| Indicador aislado | Posible Falso Positivo (parece liberado pero NO lo está) | Posible Falso Negativo (parece retenido pero la secuencia del motor es correcta) | Cómo lo neutraliza la conjunción multi-indicador del protocolo |
|---|---|---|---|
| `weakref.ref(arr)() is None` | `arr` murió, pero `arr._mmap` sigue vivo por `memoryview(arr._mmap)` o `np.frombuffer(arr._mmap)` (`Caso S5`). | Un `traceback` o variable local del propio arnés retuvo `arr` por mala higiene de instrumentación. | Se combina obligatoriamente con `weakref.ref(_mmap)`, `/proc/<pid>/maps` y funciones hoja efímeras sin captura de marcos. |
| `weakref.ref(arr._mmap)() is None` | Un segundo `mmap` independiente abrió el mismo archivo en el proceso. | Una colección pendiente por marco del observador mantuvo vivo `_mmap`. | Se contrasta contra `count_for_identity(st) == 0` en `/proc/<pid>/maps`. |
| `/proc/<pid>/fd == []` | Un mapeo `mmap(2)` cuyo `fd` fue cerrado tras mapear sigue activo en memoria virtual (`H5` sin `H4`), o una excepción silenciosa en `listdir`/`stat` omitió entradas (`R1-B`). | El llamante mantenía legítimamente abierto un `fd_propietario` externo distinto del `fd_dup` de `mmap.mmap` (`R2-C-A`). | Se exige siempre `/proc/<pid>/maps == 0` en paralelo, inventario `scandir(dirfd)` con `complete == True` y distinción explícita de modo de apertura (por ruta vs por `fd` externo). |
| `/proc/<pid>/maps == 0` (si se filtrara por texto de ruta) | Filtrar por cadena de ruta falla si hubo symlinks, bind-mounts de Android o borrado `(deleted)`, reportando `0` cuando la VMA sigue activa! | Otro proceso distinto mapea el archivo (irrelevante porque se lee `/proc/<pid>/maps` del propio PID). | Prohibido filtrar por ruta textual: la correlación se hace **exclusivamente por `(major(st_dev), minor(st_dev), st_ino)`** sobre lectura `READ_COMPLETE`. |
| `gc.isenabled() == False` | Alguien llamó `gc.collect()` explícitamente pese a estar deshabilitado el GC automático, enmascarando un ciclo de referencias! | Colecciones ocurridas durante el arranque del intérprete *antes* de `gc.disable()`. | Se mide `gc_collections_delta` mediante `gc.callbacks` registrado *después* del arranque y *antes* de `F1`. |
