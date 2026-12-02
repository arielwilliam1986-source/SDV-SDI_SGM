# Matriz de precondiciones y aborto — PC-02 R6 / C7 — R5

**Uso:** cada fila se comprueba **antes** de la operación que la consume. Si falla, el protocolo
**aborta** con el código indicado, **registra el motivo exacto** (con `errno` cuando lo haya) y **no
borra, mueve ni renombra nada**.

La matriz de R5 conserva íntegra la de R4 (**95 precondiciones**, `P-01`…`P-95`; **33 condiciones de
aborto**, `A-C7-00`…`A-C7-32`, cuyos identificadores no cambian) y **añade dos precondiciones**
(`P-96` y `P-97`) para cerrar los dos defectos de clasificación por tipo del check 14 adjudicados sobre
R4: **97 precondiciones** y **las mismas 33 condiciones de aborto**, sin retirar ni rebajar ninguna. La
tabla §2 documenta los cambios de R1, la §2bis los de R2, la §2ter los de R3, la §2quater los de R4 y la
§2quinquies los de R5.

**No hay reestructuración.** Ni R2, ni R3, ni R4 ni R5 cambian la numeración, ni el orden de bloques, ni el
significado de ninguna fila existente: sólo **endurecen la lectura** de campos que ya estaban en la
matriz (`P-71`, `P-72`, `P-73`, `P-74`) y añaden filas nuevas al final de B0.0 y de B8.

---

## 1. Convenciones

### 1.1 `errno` y clasificación

| `errno` | Clasificación | Lo que **no** se puede decir |
| --- | --- | --- |
| `EACCES` / `EPERM` | `FAIL_ACCESO` | «no existe» |
| `ENOENT` | `FAIL_AUSENTE` | «sin permisos» |
| `ENOTDIR` / `EISDIR` / tipo inesperado | `FAIL_TIPO` | «vacío» |
| `ELOOP` / enlace simbólico | `FAIL_ENLACE` | «ruta inválida» |
| otro `errno` | `UNKNOWN` | «PASS» |

**Regla:** cada operación relevante sobre el compartido registra **su propio `errno`**. Un fallo de
acceso **nunca** se convierte en ausencia de archivo, y una comprobación que no puede concluirse
**nunca** es PASS: es `UNKNOWN` o aborto.

### 1.2 Estados

`PASS` · `FAIL` · `FAIL_ACCESO` · `FAIL_AUSENTE` · `FAIL_TIPO` · `FAIL_ENLACE` · `UNKNOWN` ·
`NOT_RUN`. **`UNKNOWN` y `NOT_RUN` no se convierten nunca en `PASS`.**

### 1.3 Códigos de salida

El código de salida del bloque es el número del aborto para `A-C7-08`…`A-C7-35`; `A-C7-00` sale con
`90`; `A-C7-01`→2, `A-C7-02`→2, `A-C7-03`→7, `A-C7-04`→3, `A-C7-05`→5, `A-C7-06`→2, `A-C7-07`→3
(heredados de R0). `1` = auditoría con fallo confirmado; `4` = auditoría o clasificación no
concluyente.

---

## 2. Cambios respecto a R0 (trazabilidad de la corrección)

| Defecto de la auditoría | Corrección en R1 | Precondiciones nuevas | Abortos nuevos |
| --- | --- | --- | --- |
| **D1** B0.0 podía sobrescribir la configuración (`>` sobre ruta existente) | creación con `O_CREAT\|O_EXCL\|O_NOFOLLOW`, modo `0600`, `umask 077`, relectura comparada y aborto si existe | P-45, P-46, P-47 | A-C7-30 |
| **D2a** B3 daba por bueno un `android_sdk=` vacío o `NO_DISPONIBLE` | tres estados separados (comando inutilizable / valor ausente o inválido / valor correcto) y validación de formato por propiedad; `uname -m` y `uid` con su propia comprobación | P-49, P-50, P-51, P-52; P-14 se conserva como agregado | A-C7-21, A-C7-22, A-C7-23 |
| **D2b** B4 imprimía `B4=OK` tras registrar errores y no exigía capacidades | tres dependencias obligatorias con aborto propio, `O_DIRECTORY` y `O_NOFOLLOW` obligatorias y separadas, `O_PATH` informativa, prohibición explícita de inferir B1/B2 de una importación | P-53, P-54, P-55, P-56, P-57; P-21 se conserva como agregado | A-C7-24 |
| **D2c** B5 confundía acceso con ausencia y no clasificaba por separado | clasificación independiente de los siete casos, `errno` por operación, `UNKNOWN` cuando no se puede concluir, sin ficheros de prueba en el destino, sin afirmar exclusividad por `mkdir`/`scandir`/inodo | P-58, P-59, P-60, P-61 | A-C7-25, A-C7-26, A-C7-27, A-C7-28 |
| **D3** B6 usaba `set -e` con efectos persistentes y escribía auxiliares sin exclusividad | invocación encapsulada en subshell, ningún `set -e` en el paquete, tres auxiliares creados con `O_EXCL`/`noclobber`, verificación explícita de rc, JSON, versión y `NOT_EXECUTED` | P-62, P-63, P-64, P-65 | A-C7-29, A-C7-30 |
| **D4** B7 tenía barreras insuficientes | barrera que exige seis registros de bloque regulares, de la misma sesión y en `PASS`, SHA-256 de cada evidencia, re-verificación en vivo de B0 y de la candidata, `json/` vacío, sin salidas previas, destino idéntico al registrado y vacío | P-66, P-67, P-68, P-69 | A-C7-31, A-C7-32 |
| **D5** B8 producía PASS incompletos | 16 comprobaciones estrictas, campo ausente ⇒ `UNKNOWN`, `null`/lista vacía/clave inexistente nunca favorables, artefactos exactos y contrastados contra el disco. B8 **no aborta**: clasifica (`AUDITORIA=OK/FAIL/UNKNOWN`) y lo escribe | P-70, P-71, P-72, P-73, P-74 | — (se expresa como `AUDITORIA=FAIL/UNKNOWN`) |
| **D6** B9 clasificaba con `grep` y podía declarar PASS por existir un JSON | clasificación en python: auditoría legible y completa (16/16, 0 fallos, 0 desconocidos), evidencias obligatorias completas, `rc_run=0`; PASS sólo con todo lo anterior | P-75 | — (clasifica; `A-C7-17` si el registro ya existe) |

### 2bis. Cambios de R2 respecto a R1 (defectos D1–D5 de la auditoría de R1)

| Defecto de la auditoría | Corrección en R2 | Precondiciones nuevas | Abortos nuevos |
| --- | --- | --- | --- |
| **D1** B0.0 podía ocultar el código de salida (comandos tras el heredoc) y se leía la configuración después de un fallo de creación | `rc=$?` en la línea inmediatamente posterior, `exit "$rc"` sin transformar, ninguna lectura antes del `exit`; el `cat` de revisión queda después del `exit` | P-76 | ninguno (reutiliza `A-C7-30` si existe y el código propagado si falla la creación) |
| **D2** B8 exigía `rt_trunc` a B2 y no verificaba el conjunto exacto de cierres | contrato por alternativa leído de la candidata R6, conjunto exacto de claves, `anchor` obligatoriamente en `CLOSED_CONFIRMED` | P-77, P-78 (y P-73 reescrita) | ninguno (se expresa como `check=14`) |
| **D3** B8 no comprobaba integridad PCM ni fases por alternativa y toleraba `teardown_errors` ausente | `max_abs_diff_reader1/2` exactamente `0.0`; fases exactas por alternativa; `teardown_errors` lista vacía presente; `partial_read_reassembly_exercised` sólo en B1 | P-79, P-80, P-81 | ninguno (checks 10 y 14) |
| **D4** B9 aceptaba `checks_fail` ausente como cero (`None ≈ 0`) | contadores obligatorios y estrictos, `≠0` ⇒ `FAIL`, coherencia con `AUDITORIA`, `None` nunca vale `0` | P-82, P-83, P-84 (y P-74 reescrita) | ninguno (clasifica; sigue `A-C7-17` si el registro existe) |
| **D5** no había fixture positivo derivado del contrato | fixture positivo completo de B1 y B2 que supera B8 16/16 y B9 con PASS, sin relajar reglas | P-85 | ninguno |

**Precondiciones retiradas en R2:** ninguna. **Renumeradas:** ninguna. **Reescritas sin cambiar de
id:** `P-73`, `P-74` (ahora exigen el contrato por alternativa y los cuatro contadores).

### 2ter. Cambios de R3 respecto a R2 (defectos residuales D1–D4)

| Defecto de la auditoría | Corrección en R3 | Precondiciones nuevas | Abortos nuevos |
| --- | --- | --- | --- |
| **D1** B8 podía omitir la validación del destino compartido y usaba `os.path.isdir` como criterio | la evidencia de B5 se relee y se contrasta con el disco: `ruta` textual, absoluta y no vacía, `estado=PASS`, `sesion` propia, identidad `(st_dev, st_ino)` numérica y coincidente; `lstat` + `scandir` obligatorios con su `errno`. Ausencia o imposibilidad ⇒ `UNKNOWN`; contradicción ⇒ `FAIL` | P-86, P-87, P-88, P-89 | ninguno (se expresa como `check=11`) |
| **D2** no se demostraba la relación entre el destino acreditado y `run_dir_path` | `run_dir_path` debe ser hijo **directo** del destino acreditado, el destino debe contener **exactamente** ese nombre y la identidad del directorio de ejecución debe coincidir con la declarada en `generated_artifacts`; los artefactos deben pertenecer a esa ejecución | P-90, P-91 | ninguno (`check=11` y `check=13`) |
| **D3** checks 7 y 8 mezclaban ausencia y contradicción | regla uniforme: ausente, nulo, vacío o tipo incorrecto ⇒ `UNKNOWN`; presente y contradictorio ⇒ `FAIL`; excepción de tipo documentada para los campos numéricos de diferencia PCM | P-92 | ninguno (checks 7, 8, 9, 15 y 16) |
| **D4** pruebas no reproducibles por terceros | banco publicado (`PRUEBAS_REPRODUCIBLES_C7.py`, `FIXTURES_C7/`, `RESULTADOS_PRUEBAS_C7.json`) que extrae los bloques del documento y publica el resultado por caso | P-93 | ninguno |

**Precondiciones retiradas en R3:** ninguna. **Renumeradas:** ninguna. **Reescritas sin cambiar de
id:** `P-71`, `P-72`, `P-73` (ahora nombran el check 11 como `artefactos_y_destino_exactos`).

### 2quater. Cambios de R4 respecto a R3 (defectos D1 y D2 de clasificación por tipo)

La auditoría de R3 señaló que los checks 7 y 16 seguían usando `valor is not None` como criterio de
contradicción: eso clasificaba como `FAIL` cualquier valor no nulo, incluidos los de tipo incorrecto y
las cadenas vacías, que no son valores interpretables. R4 sustituye esa prueba por un **contrato de
tipo explícito** (`null | str`) con seis ramas, derivado de la candidata congelada R6.

| Defecto de la auditoría | Corrección en R4 | Precondiciones nuevas | Abortos nuevos |
| --- | --- | --- | --- |
| **D1** check 7 (`h3_destination_validation.reason`): `""`, `"   "`, `7`, `true`, `[]` y `{}` producían `FAIL` | clave ausente ⇒ `UNKNOWN`; `null` ⇒ conforme (contribuye a `PASS`); cadena vacía o de sólo espacios ⇒ `UNKNOWN`; otro tipo ⇒ `UNKNOWN`; cadena no vacía ⇒ `FAIL`. Contrato documentado a partir de la candidata: `reason` nace `None`, recibe texto en cada rechazo y vuelve a `None` en el camino `PASS` | P-94 | ninguno (`check=7`) |
| **D2** check 16 (`winner_declared`): misma prueba de nulidad, sin contrato de tipo | mismo tratamiento; `null` es el estado pendiente admitido (la candidata escribe siempre `"winner_declared": None`), tipos incorrectos ⇒ `UNKNOWN` y nunca `FAIL` por inferencia; texto no vacío ⇒ `FAIL` sin definir valores textuales admitidos | P-95 | ninguno (`check=16`) |

**Precondiciones retiradas en R4:** ninguna. **Renumeradas:** ninguna. **Reescritas sin cambiar de
id:** `P-92` (la regla uniforme remite ahora a los contratos de tipo de `P-94`/`P-95` para los checks 7
y 16) y `P-93` (el banco se cita con 72 casos en lugar de 52). **Nuevas:** `P-94`, `P-95`.

### 2quinquies. Cambios de R5 respecto a R4 (defectos D1–D3 de clasificación por tipo en el check 14)

R4 clasificaba cada cierre y cada fase del check 14 comparando directamente contra su valor esperado.
Un valor de **tipo incorrecto** —que no es un estado interpretable— acababa en `FAIL`, y con lista u
objeto la comparación `valor not in CIERRES_OK` lanzaba `TypeError`. El ancla se validaba dos veces, así
que un tipo incorrecto podía producir `FAIL` y `UNKNOWN` a la vez.

| Defecto de la auditoría | Corrección en R5 | Precondiciones nuevas | Abortos nuevos |
| --- | --- | --- | --- |
| **D1** `validar_cierres`: tipos incorrectos ⇒ `FAIL`, lista/objeto ⇒ `TypeError`, ancla validada dos veces | `clasificar_estado_textual` (6 ramas): ausente, `null`, vacío o de espacios y tipo incorrecto ⇒ `UNKNOWN`; texto admitido por `CIERRES_OK` ⇒ conforme; texto fuera ⇒ `FAIL`. Ancla con `{CLOSED_CONFIRMED}` en **una** comprobación: `NOT_ENTERED` ⇒ `FAIL`, tipo incorrecto ⇒ `UNKNOWN` | P-96 | ninguno (`check=14`) |
| **D2** `validar_fases`: tipos incorrectos ⇒ `FAIL` | mismo helper con `admitidos={esperado}` tomado de `FASES_B1`/`FASES_B2`, sin valores nuevos | P-97 | ninguno (`check=14`) |
| **D3** clave obligatoria ausente y contenedor de tipo incorrecto se trataban como contradicciones | clave obligatoria ausente ⇒ `UNKNOWN`; contenedor ausente/`null`/tipo incorrecto ⇒ `UNKNOWN`; clave ajena al contrato de la alternativa ⇒ `FAIL` | P-96, P-97 | ninguno (`check=14`) |

**Precondiciones retiradas en R5:** ninguna. **Renumeradas:** ninguna. **Reescritura sin cambiar de id:**
`P-93` (el banco se cita con 342 casos). **Nuevas:** `P-96`, `P-97`.

**Cambio de expectativa declarado:** el caso `H02_b1_sin_rt_trunc` pasa de esperar `FAIL` a esperar
`UNKNOWN`, porque R5 clasifica una clave obligatoria ausente como dato ausente. No se elimina, no se
renombra y no se debilita la mutación; el `FAIL` estructural se conserva para claves ajenas (`H01`,
`CE14_B1_extra_q1`, `CE14_B2_extra_r1`).

**Precondiciones retiradas:** ninguna. **Divididas:** `P-14` (Android identificable) queda como
agregado de `P-49`…`P-52`; `P-21` (capacidades POSIX) queda como agregado de `P-56` y `P-57`.
**Movidas:** `P-44` pasa de la sección B8/B9 a B9 (es el registro final, no la auditoría).

---

## 3. Precondiciones por bloque

### 3.1 B0.0 — Configuración de rutas (creación exclusiva)

| Id | Condición | Evidencia | Éxito | Error | Aborto | Clasificación |
| --- | --- | --- | --- | --- | --- | --- |
| P-45 | La configuración no existía y se creó con `O_EXCL` | salida de B0.0 | `creado=…` | `FileExistsError` | A-C7-30 | NOT_RUN |
| P-76 | El código del heredoc se captura en la línea inmediatamente posterior (`rc=$?`) y se propaga **tal cual** (`exit "$rc"`); ninguna lectura (`cat`/`read`/`source`) se ejecuta antes de ese `exit` | código de salida del bloque y su `stderr` | `0` con `B0.0=OK` | código distinto de 0 | el propio código, sin transformar | NOT_RUN si ≠ 0 |
| P-46 | Modo `0600` y contenido idéntico tras relectura | salida de B0.0 | `bytes` y `sha256_contenido_verificado=True` | relectura distinta | A-C7-01 | NOT_RUN |
| P-47 | `umask 077` y helpers disponibles en la shell | B0 | `B0=OK` | helper ausente | A-C7-01 | NOT_RUN |

### 3.2 B0 — Barrera de entorno

| Id | Condición | Evidencia | Éxito | Error | Aborto | Clasificación |
| --- | --- | --- | --- | --- | --- | --- |
| P-01 | Existe el fichero de rutas | `$HOME/.pc02_c7_rutas.env` | legible | ausente | A-C7-01 | NOT_RUN |
| P-02 | `CAND` definida y absoluta | `sesion.txt` | absoluta | vacía o relativa | A-C7-01 | NOT_RUN |
| P-03 | `CAND` es fichero regular y no enlace | `lstat` en B0 | regular | enlace o no fichero | A-C7-02 | NOT_RUN |
| P-04 | `python3` ejecutable en `$PREFIX/bin` | `sesion.txt` | `[ -x ]` | no ejecutable | A-C7-04 | NOT_RUN |
| P-05 | `HOME` y `PREFIX` no vacíos y absolutos | `sesion.txt` | absolutos | vacíos o relativos | A-C7-01 | NOT_RUN |

### 3.3 B1 — Sesión privada

| Id | Condición | Evidencia | Éxito | Error | Aborto | Clasificación |
| --- | --- | --- | --- | --- | --- | --- |
| P-06 | La sesión no existe (ni como enlace) | `lstat` | `ENOENT` | existe | A-C7-05 | NOT_RUN |
| P-07 | `mkdir` de la sesión y de sus cinco subdirectorios | códigos de `mkdir` | 0 | distinto de 0 | A-C7-05 | NOT_RUN |
| P-08 | Los cinco subdirectorios son directorios reales y `0700` | `sesion.txt` | `estructura=OK` | tipo o modo incorrecto | A-C7-05 | NOT_RUN |
| P-09 | `json/` queda vacío | `scandir` | 0 entradas | alguna entrada | A-C7-05 | NOT_RUN |
| P-48 | Registro `control/bloques/B1.txt` creado en exclusiva, con sesión y hash | `B1.txt` | creado | ya existía | A-C7-30 | NOT_RUN |

### 3.4 B2 — Acreditación de la candidata

| Id | Condición | Evidencia | Éxito | Error | Aborto | Clasificación |
| --- | --- | --- | --- | --- | --- | --- |
| P-10 | SHA-256 de la candidata | `entrada.txt` | `cef96275…709f` | distinto | A-C7-03 | NOT_RUN |
| P-11 | Git blob | `entrada.txt` | `b986cf3d…0a56` | distinto | A-C7-03 | NOT_RUN |
| P-12 | `PROBE_VERSION` leída sin ejecutar | `entrada.txt` | `1.5.2-at01r6` | distinta o ausente | A-C7-03 | NOT_RUN |
| P-13 | `registro/entrada.txt` no existía | `open(…, "x")` | creado | ya existía | A-C7-30 | NOT_RUN |

### 3.5 B3 — Identificación del dispositivo

| Id | Condición | Evidencia | Éxito | Error | Aborto | Clasificación |
| --- | --- | --- | --- | --- | --- | --- |
| P-49 | `getprop` localizable y ejecutable | `preflight.txt` | `getprop_ruta=/system/bin/getprop` | no localizable o `rc≠0` | A-C7-21 | NOT_RUN |
| P-50 | `ro.build.version.sdk` numérico (`^\d{2,3}$`) | `prop_android_sdk_*` | valor numérico | vacío, `NO_DISPONIBLE` o no numérico | A-C7-22 | NOT_RUN |
| P-51 | `ro.build.version.release` con formato válido | `prop_android_release_*` | `16`, `16.0`, … | vacío o malformado | A-C7-22 | NOT_RUN |
| P-52 | `ro.product.model` no vacío | `prop_dispositivo_valor` | texto | vacío o inválido | A-C7-22 | NOT_RUN |
| P-14 | Android identificable (agregado de P-49…P-52) | `preflight.txt` | `estado=PASS` | exclusión de P-49…P-52 | A-C7-21/22 | NOT_RUN |
| P-15 | Arquitectura ARM64 | `uname_m`, `arquitectura` | `aarch64`/`arm64` | otra | A-C7-23 | NOT_RUN |
| P-16 | UID numérico y positivo | `uid` | entero > 0 | no numérico | A-C7-07 | NOT_RUN |
| P-17 | `logs/preflight.txt` no existía | `open(…, "x")` | creado | ya existía | A-C7-30 | NOT_RUN |

### 3.6 B4 — Dependencias y capacidades

| Id | Condición | Evidencia | Éxito | Error | Aborto | Clasificación |
| --- | --- | --- | --- | --- | --- | --- |
| P-53 | `numpy` importable (obligatoria) | `dependencias.txt` | `numpy_import=OK` | error de importación | A-C7-08 | NOT_RUN |
| P-54 | `cffi` importable (obligatoria) | `dependencias.txt` | `cffi_import=OK` | error de importación | A-C7-08 | NOT_RUN |
| P-55 | `soundfile` con `__libsndfile_version__` (obligatoria) | `dependencias.txt` | `soundfile_import=OK`, `libsndfile=1.2.2` | error o atributo ausente | A-C7-08 | NOT_RUN |
| P-56 | `O_DIRECTORY` presente (obligatoria) | `capacidad_O_DIRECTORY` | `presente` | `AUSENTE` | A-C7-24 | NOT_RUN |
| P-57 | `O_NOFOLLOW` presente (obligatoria) | `capacidad_O_NOFOLLOW` | `presente` | `AUSENTE` | A-C7-24 | NOT_RUN |
| P-18 | `numpy` con versión legible | `dependencias.txt` | versión impresa | `ERROR` | A-C7-08 | NOT_RUN |
| P-19 | `soundfile` y `libsndfile` con versión legible | `dependencias.txt` | versiones impresas | `ERROR` | A-C7-08 | NOT_RUN |
| P-20 | `cffi` con versión legible | `dependencias.txt` | versión impresa | `ERROR` | A-C7-08 | NOT_RUN |
| P-21 | Capacidades obligatorias presentes (agregado de P-56 y P-57) | `dependencias.txt` | ambas `presente` | cualquiera `AUSENTE` | A-C7-24 | NOT_RUN |
| P-22 | `O_PATH` registrada (informativa, no exigida) | `capacidad_O_PATH` | presente o ausente | — | — | informativo |

> Referencia del entorno validado en C6: Python 3.14.6, NumPy 2.5.4, CFFI 2.1.0, SoundFile 0.14.0,
> libsndfile 1.2.2. Una versión distinta **no** es FAIL por sí misma, pero **tampoco** se convierte en
> PASS: se registra y se decide en la auditoría (`UNKNOWN` si impide comparar). La importación
> correcta **no** se interpreta como compatibilidad de B1/B2.

### 3.7 B5 — Almacenamiento compartido

| Id | Condición | Evidencia | Éxito | Error | Aborto | Clasificación |
| --- | --- | --- | --- | --- | --- | --- |
| P-23 | `/storage/emulated/0` existe | `compartido_pre.txt` | `raiz_lstat=OK` | `ENOENT` | A-C7-09 | FAIL_AUSENTE |
| P-58 | La raíz se puede enumerar (acceso efectivo de lectura) | `raiz_scandir` | `OK` | `EACCES`/`EPERM` | A-C7-25 | FAIL_ACCESO |
| P-59 | Cada operación registra su `errno` exacto | `*_errno*` | todas las claves presentes | falta el `errno` | A-C7-26 | UNKNOWN |
| P-24 | `fase0_pc02_c7_<UTC>/` no existía | `nodo_lstat` | `ENOENT` | existe | A-C7-10 | NOT_RUN |
| P-25 | `mkdir` del directorio dedicado | `mkdir_raiz_dedicada` | `OK` | `EACCES`/`EPERM` | A-C7-11 | FAIL_ACCESO |
| P-26 | `mkdir` de `compartido/` | `mkdir_destino` | `OK` | otro `errno` | A-C7-26 | UNKNOWN |
| P-27 | `compartido/` es directorio real, no enlace | `destino_isdir`, `destino_es_enlace` | `isdir=True`, `enlace=False` | tipo incorrecto | A-C7-12 | FAIL_TIPO |
| P-60 | Identidad del destino verificable (dos `lstat`/`stat` coincidentes) | `destino_identidad_estable` | `True` | discordancia o `lstat` fallido | A-C7-28 | UNKNOWN |
| P-28 | `compartido/` está vacío | `destino_vacio` | `True` | entradas | A-C7-12 | FAIL |
| P-29 | La enumeración del destino no falla | `destino_scandir` | `OK` | `OSError` | A-C7-27 | UNKNOWN |
| P-61 | El destino queda registrado y es el que se reutiliza | `ruta=` | ruta única | ruta ausente o distinta | A-C7-27 | UNKNOWN |
| P-30 | Nombre sin segmentos prohibidos (revisión estática del literal) | INFORME §4 | sin segmentos | segmento prohibido | A-C7-10 | NOT_RUN |

> `os.access` es **orientativo**: los permisos efectivos del FUSE no se deducen de los bits. La prueba
> de escritura es el `mkdir` exitoso; la de lectura, el `scandir` exitoso. **Ninguno de los dos
> demuestra exclusividad frente a terceros**, y la matriz no lo afirma.

### 3.8 B6 — Planificación

| Id | Condición | Evidencia | Éxito | Error | Aborto | Clasificación |
| --- | --- | --- | --- | --- | --- | --- |
| P-62 | `plan.txt`, `plan_err.txt` y `plan_rc.txt` creados en exclusiva | `logs/plan*` | creados | ya existían | A-C7-30 | NOT_RUN |
| P-63 | `rc_plan` guardado tal cual, sin normalizar | `plan_rc.txt` | `rc_plan=0` | otro valor | A-C7-13 | UNKNOWN |
| P-31 | `--plan` termina bien | `plan_rc.txt` | 0 | ≠ 0 | A-C7-13 | UNKNOWN |
| P-32 | El plan es JSON parseable | `plan.txt` | parsea | no parsea | A-C7-13 | UNKNOWN |
| P-33 | El plan declara `NOT_EXECUTED` | `plan.txt` | `NOT_EXECUTED` | otro estado | A-C7-13 | UNKNOWN |
| P-34 | Versión del plan | `plan.txt` | `1.5.2-at01r6` | distinta | A-C7-13 | UNKNOWN |
| P-35 | El plan no declara abrir `/` como ancla | `plan.txt` | `root_slash_used=False` | `True` o ausente | A-C7-13 | UNKNOWN |
| P-64 | El plan no escribió en el destino | `destino_entradas_tras_plan` | `0` | entradas | A-C7-29 | FAIL |
| P-65 | El estado de opciones de shell no persiste (subshell) — verificación estática | INFORME §5 | `( … )` y sin `set -e` | opción que sobrevive | — (estática) | — |

### 3.9 B7 — Barrera de ejecución

| Id | Condición | Evidencia | Éxito | Error | Aborto | Clasificación |
| --- | --- | --- | --- | --- | --- | --- |
| P-36 | Barrera accidental `C7_AUTORIZADO=SI` | `barrera_b7.txt` | `SI` | ausente o distinto | A-C7-00 | NOT_RUN |
| P-66 | Registros `B1`…`B6` existen, son regulares, de esta sesión y en `PASS` | `barrera_b7.txt` | seis `PASS` | falta, enlace, otra sesión, `FAIL` | A-C7-31 | NOT_RUN |
| P-38 | La candidata sigue siendo la acreditada (SHA-256 recalculado) | `barrera_b7.txt` | `cef96275…709f` | distinto | A-C7-03 | NOT_RUN |
| P-37 | Evidencias obligatorias de B1–B6 presentes y regulares | `barrera_b7.txt` | siete `OK` | falta alguna | A-C7-32 | NOT_RUN |
| P-67 | El SHA-256 de cada evidencia coincide con el registrado | `evidencia_*` | `SHA256_OK` | `SHA256_DISTINTO` | A-C7-32 | NOT_RUN |
| P-68 | `json/` vacío y sin salidas de una ejecución previa | `json_entradas`, `previo_*` | `0` y `AUSENTE_OK` | restos | A-C7-15 | NOT_RUN |
| P-69 | El destino es el registrado en B5 y sigue vacío | `destino_registrado`, `destino_vacio` | igual y vacío | distinto o con entradas | A-C7-31 / A-C7-12 | FAIL |
| P-39 | El compartido sigue vacío y accesible | `destino_vacio` | `True` | entradas o `EACCES` | A-C7-12/25 | FAIL / FAIL_ACCESO |
| P-40 | No existe `json/resultado.json` | `previo_json_resultado_json` | `AUSENTE_OK` | existe | A-C7-15 | NOT_RUN |
| P-41 | No existe `logs/run.txt` | `previo_logs_run_txt` | `AUSENTE_OK` | existe | A-C7-15 | NOT_RUN |

### 3.10 B8 — Auditoría

| Id | Condición | Evidencia | Éxito | Error | Aborto | Clasificación |
| --- | --- | --- | --- | --- | --- | --- |
| P-42 | Existe JSON que auditar | `json/resultado.json` | regular | ausente | A-C7-16 | UNKNOWN |
| P-43 | El JSON parsea sin claves duplicadas | `json_estado`, `check=02` | `PASS` | no parsea o duplicado | A-C7-16 | UNKNOWN |
| P-70 | Campos obligatorios presentes, del tipo esperado y no nulos | `check=02..07` | `PASS` | ausente, nulo o tipo | — (check `UNKNOWN`) | UNKNOWN |
| P-71 | Artefactos exactamente los esperados (sin omisiones ni extras) **y pertenecientes a la ejecución**: sus rutas caen bajo el `run_dir_path` acreditado | `check=11`, `disco_nivel1/2` | `PASS` | artefacto de otra ruta, duplicado, sobrante en disco o registro ausente | — (check 11 ⇒ FAIL/UNKNOWN) | FAIL / UNKNOWN |
| P-72 | Hashes, tamaños e identidades contrastados, incluida la identidad del directorio de ejecución | `check=13`, `*_sha256_medido` | `PASS` | discrepancia | — (check 13 ⇒ FAIL) | FAIL |
| P-86 | La evidencia de B5 existe, es legible y trae `ruta`, `estado`, `sesion`, `destino_st_dev` y `destino_st_ino` sin claves repetidas | `check=11`, `compartido_*_b5` | campos presentes y coherentes | evidencia ausente, vacía, de otra sesión, con clave repetida o con identidad no numérica | — (check 11 ⇒ UNKNOWN) | UNKNOWN |
| P-87 | `ruta` de B5 es textual, no vacía, sin espacios ni barra final y absoluta | `check=11`, `compartido_ruta_b5` | absoluta y limpia | vacía, `null`, no textual, relativa o con espacios | — (check 11 ⇒ UNKNOWN) | UNKNOWN |
| P-88 | El destino existe, es directorio real (no enlace) y su identidad coincide con la registrada por B5 | `check=11`, `compartido_lstat/isdir/st_dev/st_ino` | coincide | no existe, es enlace, no es directorio o la identidad discrepa | — (check 11 ⇒ FAIL) | FAIL |
| P-89 | El destino se puede enumerar y `estado` de B5 era `PASS` | `check=11`, `compartido_scandir`, `compartido_pre_estado_b5` | enumera y `PASS` | `EACCES`/`EPERM` o error de lectura (⇒ UNKNOWN); `estado≠PASS` (⇒ FAIL) | — (check 11) | FAIL / UNKNOWN |
| P-90 | `run_dir_path` es textual, absoluto, sin barra final y **hijo directo** del destino acreditado | `check=11`, `run_dir_padre/nombre/hijo_directo` | hijo directo | ausente, relativo, fuera o anidado | — (check 11 ⇒ UNKNOWN/FAIL) | UNKNOWN / FAIL |
| P-91 | El destino contiene **exactamente** el nombre del directorio de ejecución y su identidad coincide con la declarada | `check=11`, `check=13`, `disco_nivel1`, `*_st_dev/st_ino` | coincide | otro contenido o identidad distinta | — (check 11/13) | FAIL |
| P-92 | Clasificación uniforme en los checks 7, 8, 9, 15 y 16: ausencia, nulidad, cadena vacía o tipo incorrecto ⇒ `UNKNOWN`; valor presente y contrario ⇒ `FAIL` | `check=7/8/9/15/16` | coherente | clasificación invertida | — (los propios checks) | UNKNOWN / FAIL |
| P-93 | Las pruebas de B8/B9 son reproducibles por un tercero con los fixtures publicados | `PRUEBAS_REPRODUCIBLES_C7.py`, `RESULTADOS_PRUEBAS_C7.json` | 72/72 casos en el valor esperado, 0 PASS indebidos | alguna divergencia | — | — |
| P-94 | `h3_destination_validation.reason` cumple el contrato `null \| str`: clave presente, `null` o cadena no vacía; ausencia, cadena vacía o de espacios y tipo incorrecto no se interpretan | `check=7`, `h3_reason` | `null` (único valor conforme en un `PASS`) | ausente, `""`, `"   "`, entero, booleano, lista u objeto (⇒ UNKNOWN); cadena no vacía (⇒ FAIL) | — (check 7) | UNKNOWN / FAIL |
| P-95 | `winner_declared` cumple el contrato `null \| str` con `null` como estado pendiente admitido | `check=16`, `winner_declared` | `null` | ausente, `""`, `"   "`, entero, booleano, lista u objeto (⇒ UNKNOWN); cualquier texto no vacío (⇒ FAIL) | — (check 16) | UNKNOWN / FAIL |
| P-96 | Cada cierre de `close_states` es textual e interpretable: `CLOSED_CONFIRMED`/`NOT_ENTERED` en un cierre ordinario y `CLOSED_CONFIRMED` en el ancla; ausente, `null`, vacío, espacios y tipo incorrecto ⇒ `UNKNOWN`; texto fuera del contrato ⇒ `FAIL`; clave ajena ⇒ `FAIL` | `check=14`, `*_cierres`, `*_cierre_*` | B1 `{r1,r2,rt_trunc,anchor}`, B2 `{q1,q2,anchor}`, `anchor=CLOSED_CONFIRMED` | ausente, `null`, `""`, `"   "`, entero, booleano, lista u objeto (⇒ UNKNOWN); texto no admitido, `NOT_ENTERED` en el ancla o clave ajena (⇒ FAIL) | — (check 14) | UNKNOWN / FAIL |
| P-97 | Cada fase de `phases` es textual e igual al valor esperado de `FASES_B1`/`FASES_B2`; ausente, `null`, vacío, espacios y tipo incorrecto ⇒ `UNKNOWN`; texto distinto ⇒ `FAIL` | `check=14`, `*_fases`, `*_fase_*` | las 9 fases de cada alternativa con su valor de `FASES_B1`/`FASES_B2` | ausente, `null`, `""`, `"   "`, entero, booleano, lista u objeto (⇒ UNKNOWN); texto distinto o clave ajena (⇒ FAIL) | — (check 14) | UNKNOWN / FAIL |
| P-73 | `flujo_por_alternativa`: teardown sin errores, cierres y fases con el contrato de **cada** alternativa, `by_alternative` coherente con el detalle | `check=14` | `PASS` | errores, clave de menos o de más, estado no cerrado, fase con valor ajeno, celda agregada incoherente | — (check 14 ⇒ FAIL/UNKNOWN) | FAIL / UNKNOWN |
| P-74 | Las 16 comprobaciones se ejecutaron completas y sus contadores son legibles | `checks_total`, `checks_ok`, `checks_fail`, `checks_unknown` | `16`, `16`, `0`, `0` como enteros | menos, ausente, no numérico | A-C7-16 | UNKNOWN (o FAIL si `checks_fail ≠ 0`) |
| P-77 | `close_states` de B1 tiene **exactamente** `{r1, r2, rt_trunc, anchor}` | `check=14` | conjunto exacto | falta `rt_trunc` u otra; clave extra; conjunto de B2 | — (check 14 ⇒ FAIL/UNKNOWN) | FAIL / UNKNOWN |
| P-78 | `close_states` de B2 tiene **exactamente** `{q1, q2, anchor}` y `anchor` está en `CLOSED_CONFIRMED` en ambas alternativas | `check=14` | conjunto exacto y `anchor` cerrado | `rt_trunc` impuesto a B2, clave ausente o extra, `anchor` en otro estado | — (check 14 ⇒ FAIL/UNKNOWN) | FAIL / UNKNOWN |
| P-79 | `max_abs_diff_reader1` y `max_abs_diff_reader2` presentes, numéricos, finitos y exactamente `0.0`; `cross_check_max_abs_diff` igual | `check=10` | `0.0` en ambas alternativas y formatos | ausente/nulo, texto, `NaN`, `±inf`, ≠ 0 | — (check 10 ⇒ FAIL/UNKNOWN) | FAIL / UNKNOWN |
| P-80 | `partial_read_reassembly_exercised` presente y `true` en B1; **ausente** en B2 | `check=14` | `true` / ausente | `false`, no booleano, o presente en B2 | — (check 14 ⇒ FAIL/UNKNOWN) | FAIL / UNKNOWN |
| P-81 | `teardown_errors` presente, lista y vacía en cada alternativa; `phases` con las nueve claves exactas y el valor esperado por alternativa | `check=14` | lista vacía y fases correctas | ausente, no lista, con elementos, fase ausente/extra o con el valor de la otra alternativa | — (check 14 ⇒ FAIL/UNKNOWN) | FAIL / UNKNOWN |
| P-82 | `checks_fail` presente, entero decimal y exactamente `0` | `control/auditoria.txt` | `checks_fail=0` | ausente, `null`, no numérico | — (B9) | UNKNOWN |
| P-83 | `checks_total`, `checks_ok` y `checks_unknown` presentes, enteros y coherentes (`16/16/0`) | `control/auditoria.txt` | `16`, `16`, `0` | ausente, no numérico o distinto | — (B9) | UNKNOWN |
| P-84 | El valor declarado de `AUDITORIA` es coherente con sus contadores | `control/auditoria.txt` | `OK` con 16/16/0/0 | `OK` con otros contadores; `FAIL` con 0 fallos; `UNKNOWN` con 0 desconocidos | — (B9) | UNKNOWN / FAIL |
| P-85 | Cada celda de `by_alternative.<B1\|B2>.<WAV\|FLAC>` coincide con el `status` de su detalle y `overall_status == "PASS"` | `check=14`, `agregado_*` | coincidentes | celda distinta del detalle | — (check 14 ⇒ FAIL/UNKNOWN) | FAIL / UNKNOWN |

### 3.11 B9 — Clasificación

| Id | Condición | Evidencia | Éxito | Error | Aborto | Clasificación |
| --- | --- | --- | --- | --- | --- | --- |
| P-44 | `registro/estado_c7.txt` no existía | `open(…, "x")` | creado | ya existía | A-C7-17 | NOT_RUN |
| P-75 | La clasificación es coherente con la auditoría y con las evidencias | `estado_c7.txt` | `PASS`/`FAIL`/`UNKNOWN` motivado | incoherencia | — | UNKNOWN |

### 3.12 Evidencias canónicas

Estos nombres son **exactamente** los mismos en este documento, en el protocolo, en los comandos y en
la plantilla. No se admiten variantes, sufijos ni renombrados.

| # | Evidencia | Bloque |
| --- | --- | --- |
| 1 | `registro/sesion.txt` | B1 |
| 2 | `registro/entrada.txt` | B2 |
| 3 | `logs/preflight.txt` | B3 |
| 4 | `logs/dependencias.txt` | B4 |
| 5 | `control/compartido_pre.txt` | B5 |
| 6 | `logs/plan.txt` | B6 |
| 7 | `logs/plan_rc.txt` | B6 |
| 8 | `logs/plan_err.txt` | B6 |
| 9 | `logs/plan_verificacion.txt` | B6 |
| 10 | `control/barrera_b7.txt` | B7 |
| 11 | `logs/run.txt` | B7 |
| 12 | `logs/run_err.txt` | B7 |
| 13 | `logs/run_rc.txt` | B7 |
| 14 | `json/resultado.json` | sonda (vía B7) |
| 15 | `control/auditoria.txt` | B8 |
| 16 | `registro/estado_c7.txt` | B9 |

Además, cada bloque deja su registro `control/bloques/B1.txt` … `control/bloques/B9.txt`, con el
estado, la sesión, la hora UTC y el SHA-256 de las evidencias que declara.

---

## 4. Clasificación final

### 4.1 `C7=PASS` — requiere **todas** las condiciones a la vez

| # | Condición | Fuente |
| --- | --- | --- |
| 1 | `rc_run == 0` (leído sin normalizar) | `logs/run_rc.txt` |
| 2 | JSON parseable, sin claves duplicadas y con la estructura esperada (`json_out.written=true`) | `json/resultado.json` |
| 3 | `probe_version == "1.5.2-at01r6"` | JSON |
| 4 | `status` global `== "PASS"` | JSON |
| 5 | `locations.termux_privado.status == "NOT_EXECUTED"` | JSON |
| 6 | `locations.android_compartido.status == "PASS"` | JSON |
| 7 | H3 `PASS` con `strategy`, `root_slash_used=false`, `symlinks_followed=false`, `anchor_identity_confirmed=true`, `anchor_realpath_matches=true`, `destination_identity_confirmed=true`, `empty_dir_confirmed=true`, `opath_used_for_traversal=false`, `descriptors_closed=true`, `reason=null`, `limits` no vacío | JSON |
| 8 | WAV y FLAC: `container_status`, B1 y B2 `PASS` | JSON `by_format` |
| 9 | Referencias independientes `OK`, con `method` y `sealed_sha256` válidos | JSON `independent_reference` |
| 10 | `cross_check_max_abs_diff`, `max_abs_diff_reader1/2` presentes, numéricos, finitos y exactamente `0.0` en WAV y FLAC | JSON, B8 `check=10` |
| 11 | Destino compartido acreditado por B5 (ruta, estado, sesión e identidad) y `run_dir_path` como hijo directo suyo; exactamente el directorio de ejecución y los dos ficheros, sin omisiones ni extras, también en disco | B8 `check=11` |
| 12 | Cada artefacto con tipo, tamaño, identidad y SHA-256 medido y registrado | B8 `check=12` |
| 13 | Tamaños, `(st_dev, st_ino)` y hashes coincidentes | B8 `check=13` |
| 14 | `teardown_errors` lista vacía; `close_states` y `phases` con el conjunto **exacto** de cada alternativa (`B1 {r1,r2,rt_trunc,anchor}`, `B2 {q1,q2,anchor}`), estados en `CLOSED_CONFIRMED`/`NOT_ENTERED` y `anchor` cerrado; `partial_read_reassembly_exercised` `true` en B1 y ausente en B2; `by_alternative` coherente con el detalle | B8 `check=14` |
| 15 | `cleanup_policy == "MANUAL_ONLY_CONSERVED_FOR_INSPECTION"` en el informe y en la ubicación | B8 `check=15` |
| 16 | `winner_declared` presente y `null`; `by_alternative.B1/B2 == PASS` | B8 `check=16` |
| 17 | **Todas** las evidencias obligatorias presentes y regulares | B9 |
| 18 | `AUDITORIA=OK` con `checks_total=16`, `checks_ok=16`, `checks_fail=0`, `checks_unknown=0`, los cuatro presentes y leídos como enteros | `control/auditoria.txt` |

**Excepción de tipo documentada (D3).** En los campos numéricos de diferencia PCM
(`max_abs_diff_reader1`, `max_abs_diff_reader2`, `cross_check_max_abs_diff`) un valor **presente** que no
sea un número JSON —por ejemplo `"0.0"` entre comillas— se clasifica `FAIL` y no `UNKNOWN`: el contrato
exige un número, y un texto no se convierte en cero ni se degrada a «desconocido». En el resto de
campos, un tipo incorrecto es `UNKNOWN`, porque el valor no se puede interpretar contra el contrato.
Esta es la única excepción y está justificada: convertir `"0.0"` en 0.0 sería exactamente el tipo de
normalización silenciosa que la auditoría de Cris señaló.

Un `PASS` de C7 valida **esta carpeta dedicada** en **este dispositivo**. No valida el almacenamiento
compartido en general, ni PC-02 completo, ni la Fase 0.

### 4.2 `FAIL`

Falla confirmada: cualquier condición de §4.1 con valor presente y distinto del esperado; `status` del
JSON `== "FAIL"`; `rc_run != 0`; artefactos que faltan o sobran; discrepancia de tamaño, identidad o
hash; `teardown_errors` no vacío; error de acceso (`FAIL_ACCESO`); error de tipo (`FAIL_TIPO`).

### 4.3 `UNKNOWN`

No se puede concluir: JSON ausente, ilegible o no parseable; campo obligatorio **ausente**, nulo,
vacío o de tipo inesperado; evidencia de B5 ausente o inutilizable; destino que no se puede identificar
o enumerar (`EACCES`/`EPERM`); `run_dir_path` ausente o no relacionable; `rc_run` ausente; contador de
auditoría ausente, nulo o no numérico; auditoría incompleta (`checks_ok < 16`); evidencia obligatoria
ausente; entorno que impide comparar; ambigüedad no resuelta por la evidencia.

### 4.4 `NOT_RUN`

C7 no ejecutado, o abortado antes de B7 (`A-C7-00`…`A-C7-32`). Se registra el motivo exacto y **nunca**
se convierte en PASS ni en UNKNOWN.

---

## 5. Condiciones de aborto

| Código | Condición | Qué se hace | Efecto en la clasificación |
| --- | --- | --- | --- |
| **A-C7-00** | B7 invocado sin la barrera `C7_AUTORIZADO=SI` | no se ejecuta nada | NOT_RUN |
| **A-C7-01** | Falta la configuración de rutas, una variable esencial está vacía/no absoluta, faltan los helpers, o la relectura de la configuración no coincide | detener; pedir la ruta real; no se borra nada | NOT_RUN |
| **A-C7-02** | `CAND` no existe, no es fichero regular o es un enlace | detener; no se busca otra copia | NOT_RUN |
| **A-C7-03** | SHA-256, blob o versión de la candidata no coinciden (en B2 o en la barrera de B7) | detener; no se corrige ni se descarga otra | NOT_RUN |
| **A-C7-04** | No hay `python3` ejecutable | detener | NOT_RUN |
| **A-C7-05** | Colisión o fallo al crear la sesión privada | detener; no se borra ni renombra la existente | NOT_RUN |
| **A-C7-06** | Falta `SESION`/`SHARED_DIR`/`UTC`, o ya estaban definidas de una ejecución previa en la misma shell | detener | NOT_RUN |
| **A-C7-07** | Entorno no concluyente: `HOME`/`PREFIX` inválidos, UID no numérico | detener y documentar | NOT_RUN |
| **A-C7-08** | Dependencia obligatoria ausente o no importable (`numpy`, `cffi`, `soundfile`/`libsndfile`) | detener y documentar | NOT_RUN |
| **A-C7-09** | `/storage/emulated/0` no existe (`ENOENT`) | registrar `errno` | FAIL_AUSENTE |
| **A-C7-10** | Ya existe el nodo dedicado, o un enlace con ese nombre, o el nombre lleva un segmento prohibido | detener; otra marca UTC | NOT_RUN |
| **A-C7-11** | `mkdir` rechazado por permiso (`EACCES`/`EPERM`) | registrar `errno` exacto | FAIL_ACCESO |
| **A-C7-12** | El destino no está vacío, es enlace o no es directorio | detener; no se borra el contenido | FAIL / FAIL_TIPO |
| **A-C7-13** | `--plan` falla o su contenido no cuadra (rc, JSON, versión, estado, ancla) | detener | UNKNOWN |
| **A-C7-14** | *(reservado)* Faltan evidencias B1–B6 en el registro — en R1 lo cubren `A-C7-31` (registros) y `A-C7-32` (evidencias y hashes), que distinguen el caso | detener | UNKNOWN |
| **A-C7-15** | Existe salida de una ejecución previa (`run.txt`, `run_err.txt`, `run_rc.txt`, `resultado.json`) o `json/` no está vacío | detener; no se sobrescribe | NOT_RUN |
| **A-C7-16** | No hay JSON que auditar, no parsea, o la auditoría no puede completarse | auditar lo disponible | UNKNOWN |
| **A-C7-17** | `registro/estado_c7.txt` ya existe o no se puede escribir | detener; no se reescribe | NOT_RUN |
| **A-C7-18** | *(reservado)* `rc_run != 0` — en R1 lo expresa `check=01 ⇒ FAIL` de B8 y la clasificación de B9 | auditar JSON y stderr | FAIL (o UNKNOWN si no hay diagnóstico) |
| **A-C7-19** | *(reservado)* Error de acceso al auditar un artefacto — en R1 lo expresa `check=13` con `FAIL_ACCESO` y su `errno` | registrar `errno`; no concluir ausencia | FAIL_ACCESO / UNKNOWN |
| **A-C7-20** | *(reservado)* Discrepancia de tamaño, SHA-256 o identidad — en R1 lo expresa `check=13` | registrar la discrepancia | FAIL |
| **A-C7-21** | `getprop` no localizable, `rc≠0` o error de ejecución | detener; no se sustituye por otro método no documentado | NOT_RUN |
| **A-C7-22** | Propiedad Android vacía, `NO_DISPONIBLE`, `null` o con formato inválido | detener | NOT_RUN |
| **A-C7-23** | Arquitectura distinta de ARM64 | detener; no se asume compatibilidad | NOT_RUN |
| **A-C7-24** | Capacidad obligatoria ausente (`O_DIRECTORY`, `O_NOFOLLOW`) | detener | NOT_RUN |
| **A-C7-25** | Raíz compartida inaccesible (`EACCES`/`EPERM`) | registrar `errno` | FAIL_ACCESO |
| **A-C7-26** | `errno` distinto que impide concluir (raíz o `mkdir`) | registrar `errno` | UNKNOWN |
| **A-C7-27** | Enumeración del destino fallida o ruta no registrada | registrar `errno` | UNKNOWN / FAIL_ACCESO |
| **A-C7-28** | Identidad del destino no verificable (revalidación discordante o `lstat` fallido) | registrar `errno` | UNKNOWN |
| **A-C7-29** | El modo `--plan` dejó entradas en el destino, o el destino no se pudo verificar tras el plan | detener; no se borra nada | FAIL / UNKNOWN |
| **A-C7-30** | Colisión de evidencia: un fichero a crear ya existe (configuración, registro, auxiliar, auditoría) | detener; no se sobrescribe ni se lee la ajena | NOT_RUN |
| **A-C7-31** | Registro de bloque ausente, enlace, de otra sesión o en estado distinto de `PASS`; barrera incoherente | no se invoca la sonda | NOT_RUN |
| **A-C7-32** | Evidencia obligatoria ausente o con SHA-256 distinto del registrado | no se invoca la sonda | NOT_RUN |

**Regla transversal:** ningún aborto borra, mueve, renombra ni reescribe. Todo lo creado se conserva
para la auditoría. Tampoco se «repara» un aborto: se documenta y se detiene.

---

## 6. Límites que la matriz conserva

1. **TOCTOU**: la ventana entre la última comprobación de identidad y el uso existe; la relectura la
   reduce, no la elimina. R3 añade comprobaciones (destino, hijo directo, identidad), **no** atomicidad:
   entre el `lstat` del destino y la enumeración de su contenido el objeto puede cambiar.
2. **Mismo UID**: no hay inmunidad frente a otro proceso del mismo UID.
3. **Terceros**: no se demuestra exclusividad; en el compartido hay otras aplicaciones con acceso
   potencial. Ni `mkdir`, ni `scandir`, ni `(st_dev, st_ino)` acreditan exclusividad.
4. **Identidad**: `(st_dev, st_ino)` **reconoce** objetos; no garantiza exclusividad ni atomicidad.
   Que el destino y el directorio de ejecución tengan la identidad declarada demuestra **correspondencia
   con la evidencia**, no propiedad exclusiva: otro proceso del mismo UID puede escribir en el destino
   entre dos comprobaciones. R3 no convierte esa correspondencia en una garantía de exclusividad.
5. **`fsync`**: su éxito no garantiza durabilidad del almacenamiento compartido.
6. **Barrera accidental**: `C7_AUTORIZADO=SI` no prueba quién la escribió ni con qué consentimiento.
7. **Alcance**: un PASS de C7 valida **esta carpeta dedicada** en **este dispositivo**; no valida el
   almacenamiento compartido en general ni el dominio privado (que fue C6).

---

## 7. Qué se documenta si hay aborto

1. El código de aborto (`A-C7-xx`), el bloque y el `errno` exacto cuando exista.
2. La evidencia ya producida, **sin tocarla ni completarla a posteriori**.
3. La clasificación `NOT_RUN` / `FAIL_*` / `UNKNOWN` en `registro/estado_c7.txt` **sólo si** no
   existe; si existe, no se reescribe y se documenta el aborto en el informe de la misión.
4. La declaración explícita de que **no** se declara PASS y de que la limpieza es manual y posterior.
