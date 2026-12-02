# Protocolo PC-02 R6 / C7 — ejecución en almacenamiento compartido Android — R5

**Estado de este documento:** preparación **documental y estática**. C7 **no se ha ejecutado**.
Ningún comando de este paquete se ha lanzado contra un dispositivo; ninguno ejecuta la sonda. La
ejecución requiere **auditoría de Cris**, **adjudicación explícita** y **autorización expresa del
usuario**.

| Dato | Valor |
| --- | --- |
| Paquete | `AT01_R6_ANDROID_C7_PREP_R5/` (tercera revisión correctiva; corrige los defectos residuales adjudicados sobre `AT01_R6_ANDROID_C7_PREP_R2/`) |
| Candidata de referencia | `AT01_R6/candidata/sonda_pc02_soundfile_io_at01r6.py` |
| Versión | `1.5.2-at01r6` |
| SHA-256 esperado | `cef96275a0f644549cb7412169e3986c699c034f5b4acfaf62f54b856044709f` |
| Git blob esperado | `b986cf3d8c04349bd1128c85fd68ef16e2df0a56` |
| Dominio evaluado | `android_compartido` = `/storage/emulated/0` |
| Dominio **no** evaluado en C7 | `termux_privado` (ya cubierto por R6-C6; **no se repite**) |
| Base documental | commit `c780273bf99aeb89e6cc68fc3538f2d6471a004e` (R4); R3 en `91284eab3149c56dfeac646730bde9bf3669aaa5`; R2 en `3879c12dcd5a7572ae698e1a91e6487b18a6a94d`; R1 en `60d27668b31aa265833ac9b2b69f9c51961974f6`; R0 en `bef76dc3bd1d9161a03aad86386e6012456cbef0` |
| `android_compartido` | **NOT_EXECUTED** |

---

## 0. Nota de nomenclatura (importante para la auditoría)

En la numeración de **R6**:

| Checkpoint | Contenido | Estado |
| --- | --- | --- |
| C6 | ejecución real en **almacenamiento privado** de Termux | **PASS** (adjudicado por Cris, `AT01_R6_ANDROID_C6/`, commit `b9c5b9e`) |
| **C7** | ejecución real en **almacenamiento compartido** `/storage/emulated/0` | **NO EJECUTADO** (este documento lo prepara) |

En `PC02_ANDROID_PREP_01/COMANDOS_TERMUX_PROPUESTOS.md` esa misma operación se llamaba **C8**
(«ejecución en almacenamiento compartido»), mientras que **C7** era el **sellado** de la evidencia.
No son el mismo objeto y **no se mezclan**: aquí «C7» significa siempre *ejecución en compartido*;
cuando se cita el sellado se dice «sellado (PREP-C7)».

---

## 1. Objetivo y alcance

**Objetivo:** obtener evidencia reproducible de que la candidata `1.5.2-at01r6` valida H3 y ejecuta
B1/B2 con WAV y FLAC sintéticos en un **directorio dedicado del almacenamiento compartido** Android,
con el JSON y los registros en **almacenamiento privado** de Termux.

**Dentro del alcance**

- sesión privada **nueva y exclusiva** para C7, con un registro por bloque;
- preflight de dispositivo, dependencias, capacidades y almacenamiento;
- acreditación de la candidata por SHA-256 (sin ejecutarla) y **reacreditación** en la barrera de B7;
- directorio dedicado vacío bajo `/storage/emulated/0/fase0_…`, con acceso **efectivo** comprobado y
  `errno` registrado en cada operación;
- ejecución futura **sólo** con `--dir-compartido`;
- JSON y logs en privado; captura de stdout, stderr y `rc` sin tuberías ni `PIPESTATUS`;
- auditoría posterior estricta (16 comprobaciones) y clasificación PASS / FAIL / UNKNOWN;
- conservación manual de todo, sin borrado automático.

**Fuera del alcance (prohibido en C7)**

- ejecutar la sonda en el dominio privado (eso fue C6);
- PC-01, PC-03, PC-04 y la Fase 0 completa;
- motores Hardened / EVO / MQR, audio real, música;
- modificar la candidata, R4, R5, R6, `PC02_ANDROID_PREP_01/` ni la fuente congelada;
- limpieza automática, borrado, renombrado o vaciado de evidencias;
- declarar ganador entre B1 y B2.

---

## 2. Contrato de la candidata (verificado por inspección estática, sin ejecutarla)

Estos hechos se comprobaron **leyendo** `sonda_pc02_soundfile_io_at01r6.py`. Cualquier divergencia
respecto al fichero acreditado por SHA-256 ⇒ **abortar** (`A-C7-03`), no reinterpretar.

### 2.1 Interfaz de línea de comandos

`--plan` (por defecto; describe y **no** ejecuta), una opción explícita de autorización de ejecución
—cuyo nombre exacto aparece **una sola vez** en todo el paquete, en el bloque B7 de
`COMANDOS_TERMUX_C7_PROPUESTOS.md`—, `--dir-compartido`, `--dir-privado` y `--json-out`. Sin `--dir-*`
devuelve `status=NOT_EXECUTED` y código 2. Con dependencias ausentes devuelve `UNKNOWN` y código 1.

### 2.2 Dominio compartido

`allowed_root = /storage/emulated/0`; la ruta debe ser **absoluta y canónica** (sin `//`, `.`, `..`),
estar **dentro** de esa raíz y su **primer componente** debe empezar por `fase0_` (comparación sin
distinguir mayúsculas). Segmentos prohibidos: `storage`, `emulated`, `0`, `sdcard`, `dcim`, `music`,
`download`, `downloads`, `documents`, `pictures`, `movies`, `whatsapp`, `telegram`, `sdv-sdi_sgm`,
`proyecto sdv-sdi_sgm`, `etapa_6g1_correccion_lectura_segura`, `herramientas`, `.git`.

### 2.3 Destino y artefactos

El directorio `--dir-compartido` debe **existir y estar vacío**. La sonda crea dentro
`pc02_run_<UTC>_<pid>/` con `sintetico_pc02.wav` y `sintetico_pc02.flac`, abiertos con
`O_WRONLY|O_CREAT|O_EXCL|O_NOFOLLOW` y registrados **inmediatamente** en `generated_artifacts` con
`kind`, `path`, `identity_confirmed`, `st_dev`, `st_ino`, `size_bytes` y `write_complete`.

> **Hecho relevante para B8:** el esquema **no** incluye un campo `sha256` en `generated_artifacts`
> (el SHA-256 aparece en el sello interno de lectura, `independent_reference.sealed_sha256`). Por eso
> B8 **mide** el hash de cada artefacto y lo registra como medición de la auditoría; **no** compara
> contra un campo inexistente ni declara coincidencia que no haya medido.

### 2.4 `--json-out`

Ruta absoluta `.json`, canónica, con el **directorio padre vacío** y válido para H3. La sonda escribe
el informe **sin** el bloque de transporte y luego intenta el fichero; el resultado queda en
`json_out = {attempted, path, written, error_type, error, payload_excludes}`. Si la escritura falla,
el estado degrada y nunca se declara PASS. En C7 el JSON va a **privado**:
`$HOME/fase0_pc02_c7_<UTC>/json/resultado.json`.

### 2.5 H3 (anclaje y destino)

Con `--dir-compartido` el ancla se busca entre los ancestros del destino hasta el padre de la raíz
permitida (`/storage/emulated/0`), **nunca `/`**; el descenso es relativo con `dir_fd` y
`O_DIRECTORY|O_NOFOLLOW`; la canonicidad se contrasta con `realpath` **sólo** como comprobación (no
como mecanismo de anclaje); el destino se reabre con `O_RDONLY` para enumerarlo y debe estar vacío.
El informe `h3_destination_validation` contiene, entre otras claves:
`status`, `strategy`, `probe_version`, `root_slash_used`, `symlinks_followed`, `reason`,
`anchor_path`, `anchor_flags`, `anchor_identity_confirmed`, `anchor_realpath_matches`,
`anchor_opath_only`, `components`, `candidates`, `destination_identity_confirmed`,
`empty_dir_confirmed`, `opath_used_for_traversal`, `descriptors_closed`, `limits`.

### 2.6 Estructura del informe

Claves de primer nivel: `probe_id`, `probe_name`, `probe_version`, `timestamp_utc`, `platform`,
`dependencies` (`numpy_version`, `soundfile_version`, `libsndfile_version`, `cffi_exposed`),
`cleanup_policy`, `locations`, `status`, `json_out`.

Cada ubicación (`locations.android_compartido`) trae: `location_label`, `run_dir_path`, `status`,
`by_format`, `by_alternative`, `winner_declared`, `adjudication_note`, `h3_destination_validation`,
`generated_artifacts`, `cleanup_policy`.

`by_format.<WAV|FLAC>` trae `container`, `independent_reference`, `B1`, `B2` y `container_status`.
`B1`/`B2` traen `alternative`, `status`, `failure_category`, `phase`, `detail`, `phases`,
`teardown_errors` (lista), `close_states`, `elapsed_ms` y `max_abs_diff_reader1/2`. **El contrato es
distinto por alternativa y se toma de la candidata, no de un fixture:**

| Campo | B1 `PreadVirtualIO` | B2 `ReopenVerifiedFD` |
| --- | --- | --- |
| `close_states` | `r1`, `r2`, `rt_trunc`, `anchor` | `q1`, `q2`, `anchor` |
| `partial_read_reassembly_exercised` | presente y debe ser `true` | **no pertenece** a su contrato |
| `phases.truncation_detection` | `OK` | `VALIDATED_BY_ANCHOR_STAMP_WINDOW` |
| `phases` (resto) | `reference_preparation`, `open`, `seek`, `read`, `eof_handling`, `integrity`, `final_verification`, `close` | idénticas |
| `max_abs_diff_reader1/2` | presentes y exactamente `0.0` | presentes y exactamente `0.0` |

El conjunto de claves de `close_states` y de `phases` se exige **exacto**: una clave de menos o una de
más es `FAIL`, no una tolerancia. `anchor` debe estar en `CLOSED_CONFIRMED` en ambas alternativas. Los
estados de cierre son `NOT_ENTERED`, `OPEN_OWNED`, `CLOSE_DISPATCHED`, `CLOSED_CONFIRMED`,
`CLOSE_ATTEMPTED_UNCONFIRMED`; en un PASS sólo se admiten `CLOSED_CONFIRMED` y `NOT_ENTERED`.

`independent_reference` trae `status`, `phase`, `method`, `sealed_sha256`,
`cross_check_max_abs_diff`.

**No existe** un bloque `teardown` de nivel superior: el teardown se audita **por alternativa**
(`teardown_errors` + `close_states`). El protocolo no inventa ese bloque.

### 2.7 Política y códigos

`cleanup_policy = MANUAL_ONLY_CONSERVED_FOR_INSPECTION`. Código de salida `0` sólo si
`status == "PASS"`; `1` en cualquier otro caso ejecutado; `2` si no se indicó ningún directorio.

---

## 3. Arquitectura de la sesión C7

Todo lo que se escribe queda en **privado**, salvo el directorio dedicado del compartido y los
artefactos que crea la sonda.

```
$HOME/
└── fase0_pc02_c7_<UTC>/                        ← sesión privada, hija directa de $HOME
    ├── registro/
    │   ├── sesion.txt                          ← B1: sesión, entorno, UTC
    │   ├── entrada.txt                         ← B2: candidata, SHA-256, blob, versión
    │   └── estado_c7.txt                       ← B9: PASS / FAIL / UNKNOWN + motivos
    ├── logs/
    │   ├── preflight.txt                       ← B3: getprop con estado por propiedad
    │   ├── dependencias.txt                    ← B4: versiones + capacidades obligatorias
    │   ├── plan.txt / plan_err.txt / plan_rc.txt
    │   ├── plan_verificacion.txt               ← B6: verificación del plan
    │   ├── run.txt / run_err.txt                ← B7: stdout y stderr separados
    │   └── run_rc.txt                           ← B7: rc_run sin normalizar
    ├── control/
    │   ├── bloques/                            ← B1…B9: un registro por bloque
    │   │   └── B1.txt … B9.txt                 (sesión, estado, UTC, hash de cada evidencia)
    │   ├── compartido_pre.txt                  ← B5: errno de cada operación sobre el compartido
    │   ├── barrera_b7.txt                      ← B7: resultado de la barrera de precondiciones
    │   └── auditoria.txt                        ← B8: 16 comprobaciones + AUDITORIA=…
    └── json/                                   ← VACÍO antes de B7
        └── resultado.json                      ← lo escribe la sonda

/storage/emulated/0/
└── fase0_pc02_c7_<UTC>/                        ← prefijo fase0_ obligatorio
    └── compartido/                             ← --dir-compartido (debe estar VACÍO)
        └── pc02_run_<UTC>_<pid>/               ← lo crea la sonda
            ├── sintetico_pc02.wav
            └── sintetico_pc02.flac
```

**Prohibiciones estructurales:** no se crea nada bajo `/storage/emulated/0` fuera de la carpeta
dedicada; no se escribe JSON ni log en el compartido; no se crean ficheros de prueba dentro de
`compartido/`; no se borra nada, ni siquiera tras un aborto.

### 3.1 Evidencias (nombres canónicos)

Los nombres son **idénticos** en el protocolo, en los comandos, en la matriz y en la plantilla:

| Evidencia | La produce | Contenido mínimo |
| --- | --- | --- |
| `registro/sesion.txt` | B1 | sesión, `HOME`, `PREFIX`, intérprete, UID, UTC, dominio |
| `registro/entrada.txt` | B2 | candidata, bytes, SHA-256, blob, versión, coincidencias |
| `logs/preflight.txt` | B3 | `getprop` por propiedad con su estado y formato; arquitectura; UID |
| `logs/dependencias.txt` | B4 | versiones y capacidades obligatorias/informativas |
| `control/compartido_pre.txt` | B5 | `errno` de cada operación, tipo, vacío, identidad, clasificación |
| `logs/plan.txt` | B6 | plan JSON (`status=NOT_EXECUTED`) |
| `logs/plan_rc.txt` | B6 | `rc_plan` sin normalizar |
| `logs/plan_err.txt` | B6 | stderr del plan (puede quedar vacío: se exige el fichero, no el contenido) |
| `logs/plan_verificacion.txt` | B6 | verificación del plan y del destino tras el plan |
| `control/barrera_b7.txt` | B7 | precondiciones re-verificadas y estado de la barrera |
| `logs/run.txt` | B7 | stdout de la sonda |
| `logs/run_err.txt` | B7 | stderr de la sonda |
| `logs/run_rc.txt` | B7 | `rc_run` tal cual, argumentos y UTC |
| `json/resultado.json` | sonda (vía B7) | informe canónico |
| `control/auditoria.txt` | B8 | 16 comprobaciones, mediciones, `AUDITORIA=…` |
| `registro/estado_c7.txt` | B9 | clasificación y motivos |
| `control/bloques/B1.txt`…`B9.txt` | B1…B9 | bloque, estado, sesión, UTC y SHA-256 de sus evidencias |

---

## 4. Fases del protocolo

| Fase | Bloques | Qué hace | ¿Toca el compartido? | ¿Ejecuta la sonda? |
| --- | --- | --- | --- | --- |
| Configuración | B0.0 | crea el fichero de rutas **en exclusiva** | no | no |
| Preparación | B0, B1, B2 | barrera de entorno, sesión privada, acreditación | no | no |
| Preflight | B3, B4, B5 | dispositivo, dependencias/capacidades, directorio dedicado | **sí (crear y leer)** | no |
| Planificación | B6 | `--plan` y su verificación | no | no |
| Ejecución futura | B7 | la sonda con `--dir-compartido` **exclusivamente** | sí | **sí** (sólo con autorización) |
| Auditoría | B8 | 16 comprobaciones contra el JSON y contra el disco | **sí (sólo lectura)** | no |
| Clasificación | B9 | `PASS` / `FAIL` / `UNKNOWN` con motivos | no | no |

Secuencia estricta: **B0.0 → B0 → B1 → B2 → B3 → B4 → B5 → B6 → [auditoría + autorización] → B7 →
B8 → B9**. Ningún bloque se salta ni se reordena.

### 4.1 Estado de shell y ficheros auxiliares (corrección D3)

- **No se activa `set -e` en ningún bloque.** No hay ningún modo de aborto automático que pueda
  cambiar en silencio el comportamiento de los bloques posteriores: cada paso comprueba su código de
  salida y aborta con su condición de aborto.
- Las invocaciones de python van **encapsuladas en una subshell** `( … )`: si dentro se cambia una
  opción de shell, el cambio **no sobrevive** al bloque.
- Todo fichero se crea **en exclusiva**: `O_CREAT|O_EXCL` (python y configuración) o `noclobber`
  (`set -C`) con comprobación previa de existencia y de enlace. Si el destino ya existe, el bloque
  **aborta** (`A-C7-30`), no lo lee y no lo sobrescribe.
- Las salidas de la sonda se redirigen a ficheros **creados vacíos por el propio bloque** antes de la
  invocación, de modo que `>` nunca escribe sobre evidencia anterior.

---

## 5. Puntos críticos de seguridad del compartido

### 5.1 Los permisos POSIX del compartido no son los del privado

`/storage/emulated/0` es un punto de montaje **FUSE**. El protocolo **no** da por supuestas las
propiedades del privado:

| Suposición del privado | En el compartido |
| --- | --- |
| los bits `rwx` describen el acceso efectivo | depende del demonio FUSE y de la política de Android |
| `st_dev`/`st_ino` estables y significativos | pueden tener semántica distinta; no son identificador global |
| `O_NOFOLLOW`/`O_DIRECTORY` con el mismo comportamiento | se **comprueban** (P-56, P-57), no se asumen |
| `fsync` garantiza durabilidad | un `fsync` correcto **no** garantiza durabilidad del compartido |

Por eso B5 comprueba **acceso efectivo** (crear y enumerar) en lugar de inferirlo de los bits, y
registra el `errno` de **cada** operación.

### 5.2 Errores de acceso ≠ ausencia de archivos

Cada comprobación clasifica por separado: raíz ausente (`ENOENT`), raíz inaccesible
(`EACCES`/`EPERM`), permiso insuficiente al crear, creación fallida por otro motivo, enumeración
fallida, destino no vacío e identidad no verificable. Nunca se escribe «no existe» a partir de un
error de permisos, y **una comprobación que no puede concluirse es `UNKNOWN` o aborto, nunca PASS**.

### 5.3 Identidad, `mkdir` y `scandir` no son exclusividad

`(st_dev, st_ino)` **reconoce** el mismo objeto entre dos comprobaciones; no demuestra que nadie más
pueda modificarlo. Un `mkdir` exitoso acredita escritura **en ese momento**; un `scandir` exitoso
acredita enumeración **en ese momento**. Ninguno de los tres demuestra **exclusividad frente a
terceros**, y el protocolo no lo afirma en ningún documento ni en ninguna evidencia.

### 5.4 `fsync` no es durabilidad universal

La sonda hace `os.fsync` de los ficheros y del JSON. En C7 eso acredita que la llamada no falló, **no**
que el contenido sea durable frente a reinicios, desmontajes o comportamiento del FUSE.

### 5.5 TOCTOU, mismo UID y terceros

La ventana TOCTOU se reduce pero **no se elimina**; no hay inmunidad frente al mismo UID; no se
demuestra exclusividad frente a terceros. En el compartido hay otras aplicaciones con acceso
potencial.

### 5.6 Sin borrado automático

**Ningún bloque borra, mueve, renombra ni vacía.** Un aborto deja todo como está y lo documenta. La
limpieza es **manual, posterior y fuera del protocolo**.

---

## 6. Captura de stdout, stderr y código de salida

```sh
# Patrón de captura. Los argumentos exactos de la sonda están SOLO en el bloque B7 de
# COMANDOS_TERMUX_C7_PROPUESTOS.md: aquí se representan con $ARGV_SONDA para que el paquete
# contenga una única invocación textual de la sonda.
( set +e
  "$PY" "$CAND" $ARGV_SONDA \
        > "$SESION/logs/run.txt" 2> "$SESION/logs/run_err.txt"
  exit $?
)
rc_run=$?
```

1. **No hay tubería**, así que no hay `PIPESTATUS` que capturar ni arreglo que se pueda perder: la
   clase de defecto H-02 no puede reproducirse.
2. `stdout` y `stderr` quedan en ficheros distintos: un diagnóstico en `stderr` no contamina el JSON.
3. `$?` es el código **real**, sin normalizar; se escribe tal cual en `logs/run_rc.txt` junto al
   origen del valor.
4. La invocación va en **subshell**: ninguna opción de shell modificada dentro sale de ahí.
5. No se usa `|| true`, no se usa `pipefail` (no hay pipeline) y no se reordena la captura.

---

## 7. Barrera de ejecución (B7)

`C7_AUTORIZADO=SI` es una **barrera accidental**: evita que un copiar-y-pegar, un script o una
repetición de historial lancen la sonda por descuido. **No es una autorización humana verificable**:
la shell no puede demostrar quién escribió la variable ni con qué consentimiento. La autorización
real es externa al paquete (auditoría + adjudicación + autorización expresa).

Antes de invocar, la barrera exige **todas** estas condiciones y las deja escritas en
`control/barrera_b7.txt`:

| Grupo | Condición |
| --- | --- |
| B0 en vivo | configuración de rutas regular y no enlace; `CAND` absoluta y regular; intérprete ejecutable |
| Candidata | SHA-256 recalculado igual al acreditado |
| Registros | `control/bloques/B1.txt`…`B6.txt` regulares, con `sesion` = sesión actual y `estado=PASS` |
| Evidencias | las siete obligatorias presentes y regulares; el SHA-256 de **cada** una igual al del registro |
| Plan | `rc_plan == 0`; `status == NOT_EXECUTED`; versión `1.5.2-at01r6` |
| Salidas | `json/` vacío; sin `run.txt`, `run_err.txt`, `run_rc.txt` ni `resultado.json` previos |
| Destino | igual al registrado en B5, directorio real, sin enlace y **vacío** |

Si falta una evidencia, hay un `UNKNOWN`/`FAIL`, o existe cualquier incoherencia, **no se invoca la
sonda** y se aborta con el código correspondiente (`A-C7-31`, `A-C7-32`, `A-C7-12`, `A-C7-15`,
`A-C7-13`, `A-C7-25`, `A-C7-27`).

---

## 8. Auditoría (B8) y clasificación (B9)

### 8.1 Las 16 comprobaciones de B8

1. `rc_run == 0`, leído del fichero sin normalizar.
2. JSON parseable (sin claves duplicadas) y con la estructura esperada, incluido `json_out.written`.
3. `probe_version == "1.5.2-at01r6"`.
4. `status` global `== "PASS"`.
5. `locations.termux_privado.status == "NOT_EXECUTED"`.
6. `locations.android_compartido.status == "PASS"`.
7. H3 `PASS` con sus campos críticos presentes, del tipo esperado y con `limits` no vacío.
8. B1 y B2 `PASS` en WAV y en FLAC, con `container_status == "PASS"` presente y textual.
9. Referencias independientes presentes, `OK`, con `method` y `sealed_sha256` válidos.
10. `cross_check_max_abs_diff`, `max_abs_diff_reader1` y `max_abs_diff_reader2` presentes, numéricos,
    finitos y **exactamente** `0.0` en WAV y en FLAC. Ausente o nulo ⇒ `UNKNOWN`; texto, `NaN`, `±inf`
    o distinto de cero ⇒ `FAIL`.
11. `artefactos_y_destino_exactos`: el destino compartido que B5 acreditó se revalida contra el disco
    —`ruta` textual, absoluta y no vacía, `estado=PASS`, `sesion` propia, `destino_st_dev`/`destino_st_ino`
    numéricos e iguales a los del objeto real, directorio real sin enlace y enumerable— y `run_dir_path`
    debe ser su **hijo directo**: el destino contiene exactamente ese nombre y los artefactos caen bajo
    él. Además, exactamente el directorio de ejecución y los dos ficheros: sin omisiones ni extras,
    también en disco.
12. Cada artefacto con tipo, tamaño, identidad y SHA-256 medido y registrado.
13. Tamaños, `(st_dev, st_ino)` y hashes coincidentes.
14. `flujo_por_alternativa`: `teardown_errors` presente y lista vacía; `close_states` con el conjunto
    **exacto** de su alternativa y todos los estados en `CLOSED_CONFIRMED`/`NOT_ENTERED`, con `anchor`
    obligatoriamente `CLOSED_CONFIRMED`; `phases` con el conjunto exacto de nueve claves y el valor
    esperado por alternativa; `partial_read_reassembly_exercised` `true` en B1 y **ausente** en B2;
    `by_alternative.<B1|B2>.<WAV|FLAC>` coherente con el detalle y `overall_status == "PASS"`.
15. `cleanup_policy` manual, textual y no vacía, en el informe y en la ubicación.
16. `winner_declared` presente y `null`; `by_alternative.B1/B2.overall_status == "PASS"`.

**Reglas de lectura del JSON:** un campo **ausente** no es un PASS (es `UNKNOWN`); `null`, `None`,
listas vacías y claves inexistentes **no** se convierten en resultados favorables; `grep` no se usa
como validación de estructura ni de integridad.

**Regla uniforme de clasificación (R3).** En las comprobaciones 7, 8, 9, 15 y 16:

| Situación del campo obligatorio | Clasificación |
| --- | --- |
| ausente, nulo, cadena vacía o de tipo distinto del esperado | `UNKNOWN` (no se puede interpretar) |
| presente, del tipo esperado y con valor contrario al contrato | `FAIL` (contradicción demostrada) |
| presente, conforme, con el resto de condiciones satisfechas | contribuye a `PASS` |

**Excepción de tipo, documentada y única:** en los campos numéricos de diferencia PCM
(`max_abs_diff_reader1/2`, `cross_check_max_abs_diff`, comprobación 10), un valor presente que no sea un
número JSON es `FAIL`, no `UNKNOWN`: el contrato exige un número y `"0.0"` no se convierte en cero.

**Contrato de tipo de cierres y fases (R5).** En el check 14 (`flujo_por_alternativa`), cada cierre de
`close_states` y cada fase de `phases` se clasifica con un contrato de tipo explícito; los valores
esperados son los que ya fijaban `CIERRES_OK`, `CONTRATO`, `FASES_B1` y `FASES_B2` en R4, sin añadir
ninguno:

| Situación del campo | Clasificación | Efecto |
| --- | --- | --- |
| clave ausente | `UNKNOWN` | dato ausente, no contradicción |
| `null` | `UNKNOWN` | no hay estado que interpretar |
| cadena vacía o de sólo espacios | `UNKNOWN` | no es un estado interpretable |
| otro tipo (entero, booleano, lista, objeto, …) | `UNKNOWN` | tipo incorrecto: nunca `FAIL` por inferencia |
| texto admitido (cierre: `CLOSED_CONFIRMED` o `NOT_ENTERED`; ancla: `CLOSED_CONFIRMED`; fase: su valor esperado) | **conforme** | contribuye a `PASS` si se cumplen las demás condiciones |
| texto no vacío fuera del contrato (incluido `NOT_ENTERED` en el ancla) | `FAIL` | contradicción demostrada |

Una **clave ajena** al contrato de la alternativa (`rt_trunc` en B2, `r1` en B1, una fase inexistente)
sigue siendo `FAIL`: el informe afirma un cierre o una fase que esa alternativa no tiene. El contenedor
`close_states`/`phases` ausente, `null` o de tipo incorrecto es `UNKNOWN`. El ancla se valida en una
sola comprobación: `NOT_ENTERED` es `FAIL` y un tipo incorrecto es `UNKNOWN`, nunca las dos cosas.

**Contrato de tipo de los campos `null | str` (R4).** En el check 7 el campo
`h3_destination_validation.reason` y en el check 16 el campo `winner_declared` tienen un contrato de
tipo explícito, derivado de la candidata congelada R6:

| Situación del campo | Clasificación | Efecto |
| --- | --- | --- |
| clave ausente | `UNKNOWN` | no contribuye a `PASS` |
| `null` | **conforme** | contribuye a `PASS` si se cumplen las demás condiciones del check |
| cadena vacía o de sólo espacios | `UNKNOWN` | no es un valor interpretable |
| otro tipo (entero, booleano, lista, objeto, …) | `UNKNOWN` | tipo incorrecto: nunca `FAIL` por inferencia |
| cadena no vacía | `FAIL` | tipo válido con valor contradictorio |

`null` es conforme en los dos campos porque así lo hace la candidata: `reason` se inicializa a `None`,
recibe un texto en cada rechazo y vuelve a `None` en el camino `PASS`; `winner_declared` se escribe
**siempre** como `null`, porque C7 no declara ganador. Por eso cualquier texto no vacío contradice el
estado exigido con independencia de su contenido, y no se define ningún valor textual admitido.

**El destino no se da por bueno (R3).** B8 no usa `os.path.isdir` como criterio: `isdir` oculta `EACCES`
y no demuestra identidad. Se usa `lstat`/`stat`/`scandir` con su `errno`, se exige la identidad
registrada por B5 y se demuestra que el directorio de ejecución es hijo directo de ese destino. Si la
evidencia falta o la comprobación no puede concluirse, el resultado es `UNKNOWN`; jamás `PASS` por
omisión.

### 8.2 Clasificación

| Resultado | Cuándo |
| --- | --- |
| `PASS` | `AUDITORIA=OK` con `checks_total=16`, `checks_ok=16`, `checks_fail=0`, `checks_unknown=0` (los cuatro **leídos como enteros**, no inferidos), `rc_run=0`, destino compartido acreditado y **todas** las evidencias obligatorias presentes |
| `FAIL` | fallo confirmado: valor presente y distinto del esperado, `rc_run != 0`, artefacto que falta o sobra, discrepancia de tamaño/hash/identidad, teardown con errores, error de acceso |
| `UNKNOWN` | JSON ausente/ilegible/no parseable, campo obligatorio ausente, nulo, vacío o de tipo inesperado, evidencia de B5 ausente o inutilizable, destino no identificable o no enumerable (`EACCES`/`EPERM`), `run_dir_path` ausente o no relacionable, contador de auditoría ausente o no numérico, auditoría incompleta, evidencia ausente, entorno que impide comparar |
| `NOT_RUN` | C7 no ejecutado o abortado antes de B7 |

`UNKNOWN` y `NOT_RUN` **nunca** se convierten en `PASS`. No se clasifica por el mero hecho de que
exista un JSON.

**Contadores de la auditoría (B9).** `checks_total`, `checks_ok`, `checks_fail` y `checks_unknown` son
obligatorios y se leen como enteros estrictos sobre el texto del fichero:

| Situación | Efecto |
| --- | --- |
| falta la clave, está vacía, vale `null`/`None`/`nulo` o no es un entero decimal no negativo | `UNKNOWN` |
| `checks_fail` presente y distinto de 0 | `FAIL` confirmado, aunque `AUDITORIA` diga `OK` |
| `checks_total != 16`, `checks_ok != 16` o `checks_unknown != 0` | `UNKNOWN` |
| `AUDITORIA=OK` con contadores que no son 16/16/0/0 | `UNKNOWN` (incoherencia) |
| `AUDITORIA=FAIL` con `checks_fail=0`, o `AUDITORIA=UNKNOWN` con `checks_unknown=0` | incoherencia: `FAIL` / `UNKNOWN` según el caso, nunca `PASS` |

`None` **nunca** equivale a `0`: un contador ausente no demuestra que no hubo fallos.

---

## 9. Reglas de evidencia

1. **Nada se reconstruye a posteriori.** Cada fichero lo escribe su bloque, en el momento, con
   creación exclusiva.
2. **Un registro por bloque** (`control/bloques/Bn.txt`): bloque, estado, sesión, UTC y SHA-256 de
   cada evidencia declarada. Ese registro es lo que B7 verifica y lo que permite detectar que una
   evidencia cambió entre bloques.
3. **La sesión es única por ejecución** (`fase0_pc02_c7_<UTC>`): la unicidad del nombre evita
   colisiones; no se usan sufijos ni renombrados.
4. **Los artefactos del compartido no se copian al privado**: se referencian por ruta, tamaño, hash
   medido e identidad. Copiar sería crear evidencia nueva, no auditarla.
5. **El JSON de la sonda es la evidencia canónica**; `estado_c7.txt` es una clasificación derivada y
   siempre cita la auditoría y el JSON.
6. **Los logs no se editan.** Si un bloque falla, se conserva lo escrito y se documenta; no se
   reescribe ni se completa a mano.

---

## 10. Qué NO se afirmará nunca al cerrar C7

- que el almacenamiento compartido esté **validado en general** (sólo se valida esta carpeta dedicada);
- que PC-02 esté completo, ni que la Fase 0 lo esté;
- que exista **ganador** entre B1 y B2;
- que `(st_dev, st_ino)`, `mkdir` o `scandir` garanticen **exclusividad** o inmunidad;
- que la correspondencia de identidad entre el destino acreditado y `run_dir_path` elimine el riesgo
  **TOCTOU** o demuestre exclusividad frente a otro proceso del mismo UID;
- que esa correspondencia equivalga a una garantía general de **durabilidad**;
- que `fsync` garantice **durabilidad** del compartido;
- que `C7_AUTORIZADO=SI` acredite una autorización humana;
- que PC-01, PC-03 o PC-04 estén validados;
- que exista **autorización de integración** en Hardened, EVO o MQR;
- que el proyecto 6G.1 esté desbloqueado.

---

## 11. Autorización y trazabilidad

| Requisito | Estado |
| --- | --- |
| Auditoría de Cris sobre este protocolo (R3) | **PENDIENTE** |
| Adjudicación explícita de aceptación | **PENDIENTE** |
| Autorización expresa del usuario para ejecutar C7 | **PENDIENTE** |
| Ejecución de C7 | **NO REALIZADA** |
| `android_compartido` en esta misión | **NOT_EXECUTED** |

La barrera `C7_AUTORIZADO=SI` (código 90 sin ella) es una protección contra el accidente, no una
autorización: el paquete se puede revisar y copiar sin riesgo de lanzar la sonda, y **tampoco** se
lanza por escribir esa variable si las precondiciones no están acreditadas.

---

## 12. Relación con R4, R3, R2, R1 y R0

R5 corrige **exclusivamente** la clasificación por tipo del check 14 (`validar_cierres` y
`validar_fases`). **No retira ni rebaja ninguna precondición**: añade `P-96` y `P-97`, y el banco crece
de 72 a 342 casos sin eliminar ninguno. Un caso de la herencia (`H02`) cambia de expectativa de forma
explícita —clave obligatoria ausente: `FAIL` → `UNKNOWN`— por mandato del contrato de esta misión.

| Defecto | Corrección en R5 | Dónde |
| --- | --- | --- |
| D1 `validar_cierres` clasificaba `FAIL` los tipos incorrectos, lanzaba `TypeError` con lista u objeto y comprobaba el ancla dos veces | `clasificar_estado_textual`: ausente/`null`/vacío/tipo incorrecto ⇒ `UNKNOWN`; texto fuera de `CIERRES_OK` ⇒ `FAIL`; ancla con `{CLOSED_CONFIRMED}` en una sola comprobación | §8.1 check 14 |
| D2 `validar_fases` clasificaba `FAIL` los tipos incorrectos | mismo helper con `admitidos={esperado}`, sin valores inventados | §8.1 check 14 |
| D3 ausencia de clave y tipo incorrecto del contenedor se confundían con contradicciones | clave obligatoria ausente ⇒ `UNKNOWN`; contenedor ausente/`null`/tipo incorrecto ⇒ `UNKNOWN`; clave ajena ⇒ `FAIL` | §8.1 check 14 |

R4 corrige **exclusivamente** la clasificación por tipo de los checks 7 y 16 (campos `h3.reason` y
`winner_declared`), que R3 todavía resolvía con `valor is not None`. **No retira ni rebaja ninguna
precondición**: añade `P-94` y `P-95`, los dos campos pasan a tener contrato de tipo documentado y el
banco crece de 52 a 72 casos sin eliminar ni debilitar ninguno.

| Defecto | Corrección en R4 | Dónde |
| --- | --- | --- |
| D1 check 7 clasificaba `""`, `"   "`, `7`, `true`, `[]` o `{}` en `reason` como `FAIL` | contrato `null \| str`: ausencia, cadena vacía o de espacios y tipo incorrecto ⇒ `UNKNOWN`; `null` ⇒ conforme; texto no vacío ⇒ `FAIL` | §8.1 check 7 |
| D2 check 16 hacía lo mismo con `winner_declared` y sin contrato de tipo | mismo contrato; `null` es el estado pendiente admitido por la candidata; tipos incorrectos ⇒ `UNKNOWN`; texto no vacío ⇒ `FAIL` | §8.1 check 16 |

R3 corrige los cuatro defectos residuales que la auditoría adjudicó sobre R2. **No retira ni rebaja
ninguna precondición**: endurece el check 11 (destino y `run_dir_path`), unifica la clasificación de
los checks 7, 8, 9, 15 y 16, y publica un banco de pruebas reproducible.

| Defecto | Corrección en R3 | Dónde |
| --- | --- | --- |
| D1 B8 podía omitir la validación del destino compartido y usaba `os.path.isdir` | relectura y contraste de la evidencia de B5 con `lstat`/`stat`/`scandir` e identidad; enumeración obligatoria; ausencia ⇒ UNKNOWN, contradicción ⇒ FAIL | §8.1 check 11 |
| D2 no se demostraba la relación destino ↔ `run_dir_path` | hijo directo, nombre único en la enumeración e identidad coincidente con la declarada; artefactos dentro de esa ejecución | §8.1 checks 11 y 13 |
| D3 ausencias y contradicciones se clasificaban igual en los checks 7 y 8 | regla uniforme (arriba) aplicada a 7, 8, 9, 15 y 16, con la excepción de tipo documentada | §8.1 |
| D4 pruebas no reproducibles | `PRUEBAS_REPRODUCIBLES_C7.py` + `FIXTURES_C7/` + `RESULTADOS_PRUEBAS_C7.json`: 52 casos con resultado por caso | §8 de este documento y README |

R2 corrigió, a su vez, los cinco defectos que la auditoría adjudicó sobre R1. **No retira ninguna
condición de R1**: sólo endurece B0.0, B8, B9 y añade el banco de pruebas positivo.

| Defecto | Corrección en R2 | Dónde |
| --- | --- | --- |
| D1 B0.0 podía ocultar el código de salida y leer la configuración tras un fallo de creación | `rc=$?` inmediatamente tras el heredoc, `exit "$rc"` sin transformar, ninguna lectura antes del `exit`, el `cat` de revisión sólo si la creación fue correcta | §B0.0 |
| D2 B8 imponía un `close_states` único a las dos alternativas | contrato por alternativa leído de la candidata (`B1 {r1,r2,rt_trunc,anchor}`, `B2 {q1,q2,anchor}`), conjunto exacto, `anchor` obligado a `CLOSED_CONFIRMED` | §8.1 check 14 |
| D3 B8 no verificaba PCM ni fases por alternativa y toleraba `teardown_errors` ausente | `max_abs_diff_reader1/2` exactamente `0.0` y finitos, fases exactas por alternativa, `teardown_errors` lista vacía presente | §8.1 checks 10 y 14 |
| D4 B9 aceptaba `checks_fail` ausente como cero | contadores obligatorios y estrictos; `≠0` ⇒ `FAIL`; coherencia con `AUDITORIA` | §8.2 |
| D5 no había fixture positivo derivado del contrato | fixture positivo completo para B1 y B2 que supera B8 16/16 y B9 con PASS, sin relajar reglas | informe §5 |

R1, a su vez, corrigió los seis defectos señalados en la auditoría de
`AT01_R6_ANDROID_C7_PREP/`:

| Defecto | Corrección |
| --- | --- |
| D1 sobrescritura potencial de la configuración | creación exclusiva `O_CREAT\|O_EXCL\|O_NOFOLLOW`, `umask 077`, relectura comparada, aborto si existe |
| D2 falsos positivos en B3, B4 y B5 | estados separados por propiedad, obligatoriedad explícita de dependencias y capacidades, clasificación por `errno`, `UNKNOWN` cuando no se puede concluir |
| D3 estado de shell y auxiliares en B6 | sin `set -e`, invocación en subshell, auxiliares en exclusiva, verificación explícita del plan |
| D4 barreras de B7 | registros de bloque, SHA-256 de evidencias, reacreditación de la candidata, destino y `json/` verificados antes de invocar |
| D5 auditoría incompleta en B8 | 16 comprobaciones estrictas, ausencia ≠ PASS, artefactos contrastados contra el disco |
| D6 clasificación en B9 | clasificación en python con auditoría completa y evidencias presentes; nunca por existir un JSON |

El detalle precondición a precondición está en `MATRIZ_PRECONDICIONES_Y_ABORTO_C7.md` §2 (§2bis para R2,
§2ter para R3, §2quater para R4 y §2quinquies para R5). Los paquetes R0 (`AT01_R6_ANDROID_C7_PREP/`), R1
(`AT01_R6_ANDROID_C7_PREP_R1/`), R2 (`AT01_R6_ANDROID_C7_PREP_R2/`), R3
(`AT01_R6_ANDROID_C7_PREP_R3/`) y R4 (`AT01_R6_ANDROID_C7_PREP_R4/`) **permanecen intactos** como
evidencia histórica de las revisiones.
