# AT-01-R5 — Informe técnico de decisiones H3 (anclaje Android/Termux) y del informe de errores

**Misión:** AT-01-R5 — H3 ANDROID ANCHOR + REPORTING
**Candidata:** `AT01_R5/candidata/sonda_pc02_soundfile_io_at01r5.py`, versión `1.5.1-at01r5`
**Padre:** `AT01_R4/candidata/sonda_pc02_soundfile_io_at01r4.py` (`a340b099…b266`, blob `e62f5530…0c51`), commit R4 `359bc06a591b4c142f4ea54c0979778f093817c5`
**Fuente congelada de referencia:** `herramientas/fase0_termux_6g1/sonda_pc02_soundfile_io.py` (`428f43e6…5081f`, blob `6a07dbdc…8618`) — **no modificada**
**Naturaleza:** corrección documental y de código, con pruebas sintéticas y de inyección de fallos **en Linux**. **Ningún resultado de este informe es evidencia de Android/Termux.**

**Estado:** H3 anclaje corregido y demostrado **en Linux**; Android **`UNKNOWN`/`NOT_RUN`**; PC-02 **no validado**; aceptación pendiente de auditoría de Cris.

---

## 1. Defecto de R4 (medido en el dispositivo por Cris)

R4 validaba el directorio destino así:

1. `os.lstat("/")`, después `os.open("/", O_RDONLY | O_DIRECTORY | O_NOFOLLOW)`;
2. descenso componente a componente desde `/` con `os.lstat(comp, dir_fd=…)` y `os.open(comp, O_RDONLY | O_DIRECTORY | O_NOFOLLOW, dir_fd=…)`;
3. comparación `lstat`/`fstat` de `(st_dev, st_ino)` en cada paso;
4. comprobación de directorio vacío.

Evidencia aportada del dispositivo (Android 16 / HyperOS 3 / Termux ARM64), que se cita **como dato**, no como medición de esta misión:

| Operación | Resultado en el dispositivo |
| --- | --- |
| `open("/")` con `O_RDONLY \| O_DIRECTORY` | **EACCES** |
| `open("/")` con `O_NOFOLLOW` | **EACCES** |
| `open("/")` con `O_PATH \| O_DIRECTORY \| O_NOFOLLOW` | PASS |
| `openat(fd_O_PATH_de_"/", "data", O_RDONLY \| O_DIRECTORY \| O_NOFOLLOW)` | **EACCES** |
| `open(HOME)` con `O_RDONLY \| O_DIRECTORY \| O_NOFOLLOW` | PASS |
| `open(PREFIX)` | PASS |
| `open(PARENT_HOME)` | PASS |
| `lstat("/")` vs `fstat` del descriptor `O_PATH` de `/` | identidad coincidente |

Conclusión: **el paso 1 de R4 es imposible en el dispositivo** y, como el paso 2 parte de ese descriptor, la validación completa falla con `no se pudo abrir '/' como directorio con O_NOFOLLOW (EACCES)`. El defecto no es de permisos del usuario sobre su propio directorio: es de **punto de anclaje**.

---

## 2. Alternativas evaluadas

### Alternativa 1 — Anclaje privado desde HOME (elegida como camino principal)

Ancla = ancestro accesible **más profundo** del destino; en el caso normal `$HOME`, y si el destino está más abajo, el primer ancestro accesible. Desde el ancla se desciende **relativamente** con `dir_fd`, componente a componente, hasta el destino.

- **Qué protege exactamente:** los componentes **por debajo del ancla** quedan verificados uno a uno: rechazo de enlaces (`O_NOFOLLOW` + `S_ISLNK`), tipo (`S_ISDIR`), e identidad `(st_dev, st_ino)` contrastada entre `lstat` y `fstat`; además se **relee** cada componente tras abrirlo para detectar sustitución.
- **Qué no protege:** los componentes **por encima del ancla**. Al abrir el ancla por ruta absoluta, el núcleo resuelve ese prefijo. R5 no puede verificar esos componentes uno a uno sin abrirlos (que es justo lo denegado), así que aplica dos mitigaciones: (a) el ancla es lo **más profunda** posible, minimizando el prefijo resuelto por el núcleo; (b) se contrasta `os.path.realpath(ancla) == ancla` y se **rechaza** la ruta si difiere (indicador de enlace en el prefijo). `realpath` se usa **sólo como contraste**, nunca como mecanismo de anclaje.
- **Cumple** el requisito de la misión: no depende de `/`, usa `O_NOFOLLOW` donde corresponde, compara `lstat`/`fstat` y `(st_dev, st_ino)`, verifica tipo, rechaza symlinks y rutas no canónicas.

### Alternativa 2 — Anclaje desde un padre accesible de HOME + recorrido relativo del componente final (elegida como respaldo automático)

Si el ancla preferida no se puede abrir (por ejemplo, `$HOME` con `O_RDONLY` denegado en un dispositivo o un contenedor concreto), se prueba el siguiente ancestro hacia arriba, hasta `dirname($HOME)`, y el descenso **incluye el componente final de HOME** (`home`, `files`, …). Es literalmente «anclar en un padre accesible y recorrer relativamente el componente final».

- **Qué protege:** idéntico a la alternativa 1, más un componente adicional verificado (el propio `$HOME`).
- **Qué no protege:** un nivel más de prefijo resuelto por el núcleo; mismas limitaciones de concurrencia.
- **Coste:** una comprobación más por nivel añadido; ningún cambio de contrato.

### Alternativa 3 — Basadas en `O_PATH` (evaluada y **rechazada como anclaje global**)

`O_PATH|O_DIRECTORY|O_NOFOLLOW` sí abre `/` en el dispositivo, pero **no habilita el recorrido**: `openat` hacia `data` desde ese descriptor devuelve EACCES (evidencia del dispositivo). `O_PATH` no concede permiso de búsqueda sobre el descendiente; sólo describe el objeto. Por tanto:

- **Rechazada** como ancla en `/`: permitiría abrir la raíz, pero no llegar a `$HOME`.
- **Admitida** como descriptor de **tránsito** donde el proceso sí tiene permiso de búsqueda (por ejemplo, un ancestro atravesable pero no legible), y **nunca** como descriptor final: el destino debe reabrirse con `O_RDONLY|O_DIRECTORY|O_NOFOLLOW` para poder acreditar que está vacío. Si esa reapertura falla, el resultado es **`FAIL`**, nunca `PASS`.
- La igualdad `lstat("/") == fstat(O_PATH("/"))` es un dato de identidad correcto, pero **no aporta capacidad**: se documenta y no se usa como sustituto.

**No se asume que `O_PATH` resuelva el problema**: la prueba `R5-A-02` demuestra los tres hechos (R4 sigue fallando con `O_PATH` disponible; R5 pasa sin tocar `/`; si se deniega `O_RDONLY` en todos los directiorios, R5 falla en lugar de declarar `PASS`).

---

## 3. Decisión e implementación

Se sustituye el cuerpo de `_validate_and_open_isolated_empty_dir(raw_path, expected_domain, anchor_report=None)` —misma firma y mismo contrato de retorno `(True, (fd, ruta_canonica))` / `(False, motivo)`— por el anclaje privado con descenso relativo. **No se elimina ninguna comprobación**: la validación léxica de R4 (absoluta, canónica, sin `//`, sin `.`/`..`, bajo la raíz permitida, primer subdirectorio `fase0_`, segmentos prohibidos) se conserva íntegra y **antes** de tocar el sistema de archivos.

### 3.1 Secuencia verificada

| # | Paso | Comprobación | Si falla |
| --- | --- | --- | --- |
| 1 | Validación léxica y de dominio | idéntica a R4 | `FAIL` con motivo |
| 2 | Candidatos de ancla | ancestros del destino, del más profundo a `dirname(raíz permitida)`; **nunca `/`** | `FAIL` si no hay candidatos |
| 3 | Ancla candidata | `lstat` real, no enlace; `realpath(cand) == cand`; apertura `O_RDONLY\|O_DIRECTORY\|O_NOFOLLOW` (respaldo `O_PATH`); `fstat` == `lstat`; `S_ISDIR` | se prueba el siguiente candidato; el fallo se registra con su motivo |
| 4 | Descenso (por componente) | `lstat(dir_fd)` → no enlace, es directorio; `open(comp, O_DIRECTORY\|O_NOFOLLOW, dir_fd)`; `fstat` == `lstat`; **relectura** del componente tras abrir (testigo de sustitución); cierre del descriptor anterior; inodo protegido si el componente está en o bajo la raíz permitida | `FAIL` (no se «adivina» otro ancla) |
| 5 | Destino | reapertura con `O_RDONLY\|O_DIRECTORY\|O_NOFOLLOW`; identidad igual a la del descriptor alcanzado; `scandir` vacío | `FAIL` con motivo explícito |
| 6 | Salida | transferencia del descriptor; todos los demás cerrados | verificado por `R5-A-09` (`/proc/self/fd`) |

### 3.2 Diagnóstico emitido (nuevo bloque `h3_destination_validation`)

`strategy`, `probe_version`, `candidates_planned`, `candidates[]` (ruta, `ok`, motivo, flags), `anchor_path`, `anchor_flags`, `anchor_identity_confirmed`, `anchor_realpath_matches`, `anchor_opath_only`, `components[]` (nombre, rol, ruta, flags, identidad confirmada, `opath`), `destination_identity_confirmed`, `empty_dir_confirmed`, `opath_used_for_traversal`, `descriptors_closed`, `root_slash_used=false`, `symlinks_followed=false` y `limits[]` con las limitaciones declaradas.

El bloque se incorpora al informe de **cada ubicación** (`locations.<dominio>.h3_destination_validation`), también cuando la validación falla: el motivo no se pierde.

---

## 4. ALANCE B — informe y errores

### 4.1 Defecto de R4

`main()` construía el informe y llamaba a `_write_json_exclusive(args.json_out, report)` **antes** de `print(...)`. Si la escritura fallaba (directorio de salida rechazado por H3, `EEXIST`, `EACCES`, `ENOSPC`…), la excepción escapaba de `main()`: el proceso terminaba con **traceback**, **no** se imprimía el informe y el motivo real de la validación de la ubicación quedaba oculto. Lo mismo ocurría en la rama de `ImportError`.

### 4.2 Corrección

| Requisito | Implementación |
| --- | --- |
| Conservar el resultado de cada ubicación | `_run_pc02_on_location` devuelve su dict íntegro (incluido `h3_destination_validation`); `main()` no lo reescribe |
| Capturar y registrar el fallo de escritura | `_attempt_json_out()` devuelve `{attempted, path, written, error_type, error, diagnostic_preserved}` |
| Imprimir siempre el diagnóstico | el informe se emite por `stdout` **después** del intento, con el bloque `json_out` incluido |
| No declarar PASS si falla la evidencia exigida | si `written=False` y el estado era `PASS` → `UNKNOWN` + `status_reason`; código de salida 1 |
| No ocultar `BaseException` | `except BaseException` re-lanza lo que **no** es `Exception`: `KeyboardInterrupt` y `SystemExit` se propagan (contrato H2 intacto; prueba `R5-B-07`) |
| No borrar ni sobrescribir artefactos | se conserva `O_EXCL`; la segunda escritura se rechaza (prueba `R5-B-01`) |
| Código de salida no satisfactorio | `return 0 if status == "PASS" else 1`; `3`/`2` no cambian |

**Detalle declarado:** el fichero escrito con `--json-out` contiene el informe **sin** el bloque `json_out` (bloque de transporte, conocido sólo después de escribir). Por eso `_attempt_json_out` marca `payload_excludes: ["json_out"]`. La emisión por `stdout` sí lo incluye.

---

## 5. Pruebas

### 5.1 Casos nuevos

| Caso | Qué prueba | Resultado Linux |
| --- | --- | --- |
| `R5-A-01` | `open("/")` denegado: R4 falla, R5 ancla en HOME y **no abre `/`** | PASS |
| `R5-A-02` | `O_PATH` abre `/` pero `openat("data")` se deniega; `O_PATH` como respaldo; `O_RDONLY` denegado en todo ⇒ FAIL | PASS |
| `R5-A-03` | `$HOME` inaccesible ⇒ ancla en su padre y descenso relativo del componente final | PASS |
| `R5-A-04` | symlink en el destino, en un componente intermedio, en `HOME` y saliendo de la raíz | PASS |
| `R5-A-05` | sustitución del directorio entre las dos lecturas (TOCTOU) | PASS |
| `R5-A-06` | identidad `lstat`/`fstat` discordante | PASS |
| `R5-A-07` | destino no vacío | PASS |
| `R5-A-08` | destino inexistente (error explícito, nunca «vacío»/`PASS`) | PASS |
| `R5-A-09` | cierre de descriptores en todos los caminos (`/proc/self/fd`) | PASS |
| `R5-B-01` | escritura exclusiva correcta y no sobrescritura | PASS |
| `R5-B-02` | fallo de escritura por destino no vacío: se captura, no lanza | PASS |
| `R5-B-03` | fallo de escritura por ruta inexistente: se captura | PASS |
| `R5-B-04` | `main()` con doble fallo (validación + escritura): sin traceback, doble diagnóstico, rc=1 | PASS |
| `R5-B-05` | el motivo original sobrevive al fallo de escritura | PASS |
| `R5-B-06` | `PASS` no declarable si falla la escritura exigida (→`UNKNOWN`, rc=1) | PASS |
| `R5-B-07` | `KeyboardInterrupt`/`SystemExit` no se capturan | PASS |
| `R5-B-08` | `main()` no fuga descriptores | PASS |

### 5.2 Regresión (sin cambios de contrato)

`H1 CFFI` (12 casos), `H2 KeyboardInterrupt/SystemExit` (13), `H3-A cierre nativo` (23 entre `test_h3_ownership` y `test_h3_r3_lifecycle`), `H3-B identidad y límites del descriptor`, `R4 doble flush` y `contrato compartido` (WAV y FLAC sintéticos incluidos): **53 casos, todos PASS** en los dos entornos con pila de audio.

> Incidencia real durante la construcción: el propio caso `R2-X-03` (trazabilidad) detectó un error tipográfico en el blob Git de la fuente congelada dentro de `CANDIDATE_PROVENANCE` de R5 (`6a07dbdb…` en lugar de `6a07bdbc…`). Se corrigió en la candidata antes de generar la evidencia. La suite **muerde**.

### 5.3 Entornos y resultados

| Entorno | Pila | Resultado |
| --- | --- | --- |
| **A** | Python 3.11.2, cffi 2.1.1, numpy 2.4.6, soundfile 0.14.0, libsndfile 1.2.2 | **70/70 PASS** |
| **B** | Python 3.11.2, cffi 2.0.0, numpy 1.26.4, soundfile 0.12.1, libsndfile 1.2.0 | **70/70 PASS** |
| **C** | Python 3.11.2 del sistema, **sin** numpy ni soundfile | 11 PASS + 59 `NOT_RUN` (sin pila de audio) |
| **Android/Termux** | — | **`NOT_RUN`** para los 70 casos |

Kernel de las ejecuciones: `Linux 6.1.158+ x86_64`, Debian 12, glibc 2.36.

### 5.4 Separación Linux/Android (obligatoria)

- Las pruebas de Android son **simulaciones Linux**: se inyecta `OSError(EACCES)` en `os.open` para reproducir las denegaciones del dispositivo. **No** son evidencia de Android.
- `platform_scope` de `RESULTADOS.json` declara `android_executed: false`, `android_status: "NOT_RUN"` y enumera los `UNKNOWN` concretos (flags en bionic, `O_PATH`, estabilidad de `(st_dev, st_ino)` en FUSE, comportamiento del gestor de Termux).
- **No se declara Android PASS mediante simulación Linux.**

---

## 6. Lo que NO se ha hecho

- No se ejecutó la sonda PC-02 completa: `main()` sólo se invoca con ubicaciones inválidas o con `_run_pc02_on_location` inyectada; nunca se llegó a B1/B2 con datos reales del dispositivo.
- No se ejecutó nada en el teléfono. No se procesó audio real. No se ejecutaron motores SDV/SDI. No se ejecutó PC-01 ni PC-03.
- No se modificó R4, ni la fuente congelada, ni `main`, ni el repositorio oficial. No hubo merge ni integración.
- No se corrigieron ni relajaron H1, H2, H3-A ni H3-B.

## 7. Declaración de estados

| Elemento | Estado |
| --- | --- |
| Anclaje H3 en **Linux** (sintético + inyección) | **PASS** |
| Anclaje H3 en **Android 16/Termux** | **NOT_RUN / UNKNOWN** |
| Informe y errores (ALANCE B) en Linux | **PASS** |
| H1, H2, H3-A, H3-B (regresión) | **PASS** en los dos entornos con audio |
| PC-02 validado | **NO** |
| Fase 0 validada | **NO** |
| Ganador B1/B2 | **Ninguno declarado** |

La candidata y su evidencia se entregan para auditoría independiente de Cris. Este informe no declara aceptación alguna.
