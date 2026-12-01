# PC-02-ANDROID-PREP-01 — Matriz de aceptación PASS / FAIL / UNKNOWN / NOT_RUN

**Uso:** esta matriz se aplica al JSON producido por una ejecución **futura y autorizada** de la
candidata `1.5.0-at01r4` en el Poco X6 Pro (Termux ARM64). **No** se ha ejecutado nada: todas las
filas están hoy en `NOT_RUN`, **salvo M-13**, que está en `UNKNOWN` por limitación conocida de
plataforma (§2bis). Revisión PC-02-ANDROID-PREP-02: los estados de esta matriz y los de
`RESULTADOS.json` son **idénticos** (§2bis es el espejo).

**Estados admitidos:** `PASS`, `FAIL`, `UNKNOWN`, `NOT_RUN`.
**Regla suprema:** ningún `PASS` sin evidencia registrada en el JSON o en el log; ningún `PASS`
por ausencia de error visible.

---

## 0. Definiciones operativas

| Estado | Significado | Condición mínima |
| --- | --- | --- |
| `PASS` | el criterio se cumplió y quedó registrado de forma verificable | todos los campos objetivos requeridos por la fila, con log completo |
| `FAIL` | hay evidencia de incumplimiento | algún campo objetivo en valor prohibido (diferencia ≠ 0, fase `ERROR`, cierre no confirmado, excepción escapada) |
| `UNKNOWN` | el criterio **se ejecutó o se evaluó**, pero la evidencia no permite determinar la propiedad | existe una entrada de evaluación (ejecución, o análisis de la plataforma) que explica por qué no puede decidirse, **y** se nombra la evidencia que faltaría |
| `NOT_RUN` | el criterio **no se intentó** en esta sesión | no hubo intento de medirlo, o el protocolo se detuvo antes |

### 0.1. `UNKNOWN` frente a `NOT_RUN` (regla de decisión)

1. Si la propiedad **podría medirse** en el entorno objetivo y **no se ha intentado**, el estado es
   `NOT_RUN`, no `UNKNOWN`. (`NOT_RUN` es una deuda de ejecución.)
2. Si la propiedad **no puede medirse** con los medios disponibles porque la plataforma carece de la
   herramienta, y esa carencia está **acreditada**, el estado es `UNKNOWN` con clase
   `LIMITACION_CONOCIDA_DE_PLATAFORMA`. (`UNKNOWN` es una deuda de instrumentación.)
3. Si la propiedad se midió pero el resultado no permite decidir (campo ausente, identidad no
   acreditable, ejecución interrumpida), el estado es `UNKNOWN` con clase
   `EVIDENCIA_INSUFICIENTE`.
4. Ninguna fila puede figurar como `UNKNOWN` sin una entrada de evaluación que lo justifique, ni como
   `NOT_RUN` si ya se intentó medir.
5. El estado nunca se hereda de otra fila ni se deduce por analogía.

### 0.2. Espejo con `RESULTADOS.json`

`RESULTADOS.json` repite, para cada fila, `id`, `status` y `state_class`. Ambas fuentes deben
coincidir **exactamente** (mismo identificador, mismo estado, misma clase). Si discrepan, prevalece
esta matriz y el JSON se corrige antes de cualquier publicación.

## 1. Criterios por alternativa y formato

### 1.1. B1 — `B1_PreadVirtualIO` sobre WAV (M-01) y FLAC (M-02)

Ruta en el JSON: `locations.<ubicación>.by_format.<WAV|FLAC>.B1`.

| Campo observable | Exigido para `PASS` |
| --- | --- |
| `status` | `"PASS"` |
| `phases.reference_preparation` | `"OK"` |
| `phases.open` | `"OK"` |
| `phases.seek` | `"OK"` |
| `phases.read` | `"OK"` (reensamblado parcial íntegro) |
| `phases.eof_handling` | `"OK"` |
| `phases.truncation_detection` | `"OK"` |
| `phases.integrity` | `"OK"` |
| `phases.final_verification` | `"OK"` |
| `phases.close` | `"OK"` |
| `max_abs_diff_reader1` | exactamente `0.0` |
| `max_abs_diff_reader2` | exactamente `0.0` |
| `close_states.r1`, `close_states.r2` | `"CLOSED_CONFIRMED"` (o `"NOT_ENTERED"` si el lector no llegó a abrirse, lo que impide `PASS`) |
| `close_states.rt_trunc` | `"CLOSED_CONFIRMED"` o `"NOT_ENTERED"` |
| `close_states.anchor` | `"CLOSED_CONFIRMED"` |
| `teardown_errors` | lista vacía |
| `failure_category` / `failure_detail` | ausentes o `null` |

`FAIL` si: alguna fase en `"ERROR"`; alguna diferencia ≠ `0.0`; algún `close_state` en
`"CLOSE_ATTEMPTED_UNCONFIRMED"`; `status` en `"FAIL"`.

`UNKNOWN` si: `phases.integrity == "UNKNOWN"` (referencia independiente no acreditable); dependencia
ausente; `status` en `"UNKNOWN"` por límite del entorno; interrupción externa.

`NOT_RUN` si el bloque B1 no llegó a ejecutarse (el JSON no contiene la clave o `status` es
`"NOT_RUN"`).

### 1.2. B2 — `B2_ReopenVerifiedFD` sobre WAV (M-03) y FLAC (M-04)

Ruta: `locations.<ubicación>.by_format.<WAV|FLAC>.B2`.

| Campo observable | Exigido para `PASS` |
| --- | --- |
| `status` | `"PASS"` |
| `phases.open`, `seek`, `read`, `eof_handling`, `integrity`, `final_verification`, `close` | `"OK"` |
| `phases.truncation_detection` | `"VALIDATED_BY_ANCHOR_STAMP_WINDOW"` o `"OK"` |
| `max_abs_diff_reader1`, `max_abs_diff_reader2` | exactamente `0.0` |
| `close_states.q1`, `close_states.q2` | `"CLOSED_CONFIRMED"` |
| `close_states.anchor` | `"CLOSED_CONFIRMED"` |
| `teardown_errors` | vacío |
| `failure_category` | `null` |

Mismas reglas de `FAIL`/`UNKNOWN`/`NOT_RUN` que B1.

> `sf_open_fd` con `closefd=False` implica que libsndfile **no** cierra el descriptor: el cierre del
> descriptor es responsabilidad del propietario Python y debe quedar en `CLOSED_CONFIRMED`
> (`DOCUMENTED_FACT` del código y de libsndfile). Un `close_state` `CLOSED_CONFIRMED` sólo se emite
> en R4 cuando la liberación nativa y el cierre del descriptor se han confirmado por separado.

---

## 2. Criterios transversales

| ID | Criterio | Evidencia objetiva | PASS | FAIL | UNKNOWN | NOT_RUN |
| --- | --- | --- | --- | --- | --- | --- |
| M-05 | PCM exacto en B1 | `max_abs_diff_reader1/2` en WAV y FLAC | ambos `0.0` en ambos formatos | alguno ≠ 0 | campo ausente o `integrity == UNKNOWN` | B1 no ejecutado |
| M-06 | PCM exacto en B2 | idem | ambos `0.0` | alguno ≠ 0 | idem | B2 no ejecutado |
| M-07 | Excepciones ordinarias no escapan | `escaped_exception`, `failure_category`, presencia de ambos bloques en el JSON | ningún `escaped_unexpected_exception`; ambos bloques presentes | excepción escapada o ausencia de un bloque por causa imputable al otro | bloque ausente sin explicación | no ejecutado |
| M-08 | `KeyboardInterrupt` se propaga | log del proceso: traza con `KeyboardInterrupt`, ausencia de JSON de resultados, directorio conservado | interrupción propagada, sin JSON, sin borrado | la sonda captura y silencia `KeyboardInterrupt` o escribe `PASS` | no se provocó interrupción | por defecto: `NOT_RUN` (requiere prueba específica autorizada) |
| M-09 | `SystemExit` se propaga | idem con `SystemExit` | idem | idem | no se provocó | `NOT_RUN` por defecto |
| M-10 | Cierre del handle nativo | `close_states` de `r1,r2,rt_trunc,anchor` (B1) y `q1,q2,anchor` (B2) | todos `CLOSED_CONFIRMED` (o `NOT_ENTERED` sólo donde el objeto no existió) | algún `CLOSE_ATTEMPTED_UNCONFIRMED` | no hay campo de estado o la instrumentación fue `no_disponible` y el cierre quedó sin confirmar | no ejecutado |
| M-11 | Cierre del descriptor | `close_states` + `teardown_errors` + ausencia de `EBADF` en `close_errors` | sin errores de cierre y estados confirmados | error de cierre de descriptor o identidad divergente | no observable | no ejecutado |
| M-12 | Idempotencia del cierre | requiere la suite de pruebas R4 (no disponible en el dispositivo) | suite ejecutada con 10/10 | fallo de la suite | medible si se autoriza la suite y el resultado no decide ⇒ `UNKNOWN` **sólo si se intentó** | `NOT_RUN` mientras no se haya intentado (**estado actual**, ver §2bis) |
| M-13 | Ausencia de fugas observables | `mallinfo2` (glibc) o conteo de descriptores en `/proc/self/fd` | instrumentación válida sin retención | retención medida > 0 con instrumentación válida | **`UNKNOWN` (limitación conocida)**: `mallinfo2` es exclusivo de glibc y no existe en Bionic; el conteo de descriptores no detecta retención de heap (**estado actual**, ver §2bis) | no aplica: no hay medio de medición en Android |
| M-14 | Integridad de artefactos | `generated_artifacts[]`: `size_bytes`, `st_dev`, `st_ino`, `identity_confirmed`; hashes externos del bloque P4 | todos `identity_confirmed is True`; tamaño estable; hashes estables en dos pasadas | tamaño/identidad discrepante o `identity_confirmed false` con `overall PASS` | hashes inestables sin explicación | no ejecutado |
| M-15 | Aislamiento y no sobrescritura | `platform.destination_validation`, `run_dir_path`, `cleanup_policy` | destino canónico, vacío, bajo `fase0_*`; sin symlinks; `cleanup_policy == MANUAL_ONLY_CONSERVED_FOR_INSPECTION` | destino no conforme o escritura sobre fichero existente | no registrado | no ejecutado |
| M-16 | Registro del entorno | `platform.metadata`, `dependencies.*` | todas las versiones no nulas (`python_version`, `numpy_version`, `soundfile_version`, `libsndfile_version`) | incoherencia con el preflight P1 | faltan campos | no ejecutado |
| M-17 | Independencia B1 → B2 | ambos bloques con `status` propio y `phases` propios | un `FAIL`/`UNKNOWN` de B1 coexiste con B2 evaluado | B2 ausente o abortado a causa de B1 | B2 presente pero vacío | no ejecutado |
| M-18 | Sin limpieza automática | árbol de ejecución intacto tras el proceso | fixtures y directorio presentes tras el cierre | algún artefacto eliminado | no verificable | no ejecutado |
| M-19 | Captura íntegra de los códigos del pipeline (C6) | `logs/run_rc.txt` con `rc_run` y `rc_helper`; `status` del JSON | ambos numéricos, `rc_helper=0`, y `rc_run` coherente con el `status` (0 ⇔ `PASS`; 1 ⇔ no `PASS`; 2 ⇒ uso incorrecto) | `rc_helper≠0`, códigos ausentes o no numéricos, o `rc_run=0` con `status≠PASS` | fichero presente pero incompleto por interrupción externa | C6 no ejecutado |
| M-20 | Sellado con inventario final idéntico (C7) | `registro/control/sellado_estado.txt` + `hashes_1` vs `hashes_2` + `inventario_final.txt` | `sellado=OK`, pasadas idénticas e inventario final idéntico | cualquier `FAIL_*` | estado ausente habiendo artefactos de sellado | C7 no ejecutado |

---

## 2bis. Estado actual de cada fila (espejo exacto de `RESULTADOS.json`)

Ninguna prueba se ha ejecutado. Los estados siguientes son los que declaran **ambas** fuentes:

| ID | Criterio (resumen) | Estado actual | `state_class` | Justificación |
| --- | --- | --- | --- | --- |
| M-01 | B1 WAV | `NOT_RUN` | `NO_INTENTADO` | no se ha ejecutado ninguna prueba en el dispositivo |
| M-02 | B1 FLAC | `NOT_RUN` | `NO_INTENTADO` | idem |
| M-03 | B2 WAV | `NOT_RUN` | `NO_INTENTADO` | idem |
| M-04 | B2 FLAC | `NOT_RUN` | `NO_INTENTADO` | idem |
| M-05 | PCM exacto en B1 | `NOT_RUN` | `NO_INTENTADO` | idem |
| M-06 | PCM exacto en B2 | `NOT_RUN` | `NO_INTENTADO` | idem |
| M-07 | excepciones ordinarias no escapan | `NOT_RUN` | `NO_INTENTADO` | idem |
| M-08 | `KeyboardInterrupt` se propaga | `NOT_RUN` | `NO_INTENTADO` | medible con una prueba autorizada; no intentado |
| M-09 | `SystemExit` se propaga | `NOT_RUN` | `NO_INTENTADO` | idem |
| M-10 | cierre del handle nativo | `NOT_RUN` | `NO_INTENTADO` | idem |
| M-11 | cierre del descriptor | `NOT_RUN` | `NO_INTENTADO` | idem |
| M-12 | idempotencia del cierre | `NOT_RUN` | `NO_INTENTADO` | medible si se autoriza la suite R4 en Termux; no se ha intentado |
| M-13 | ausencia de fugas observables | `UNKNOWN` | `LIMITACION_CONOCIDA_DE_PLATAFORMA` | evaluado estáticamente: `mallinfo2` es glibc-only y no existe en Bionic; el conteo de descriptores no mide retención de heap. Evidencia faltante: instrumentación alternativa aceptada por Cris |
| M-14 | integridad de artefactos | `NOT_RUN` | `NO_INTENTADO` | no se ha ejecutado la sonda |
| M-15 | aislamiento y no sobrescritura | `NOT_RUN` | `NO_INTENTADO` | idem |
| M-16 | registro del entorno | `NOT_RUN` | `NO_INTENTADO` | idem |
| M-17 | independencia B1 → B2 | `NOT_RUN` | `NO_INTENTADO` | idem |
| M-18 | sin limpieza automática | `NOT_RUN` | `NO_INTENTADO` | idem |
| M-19 | captura de códigos del pipeline (C6) | `NOT_RUN` | `NO_INTENTADO` | C6 no se ha ejecutado; H-02 sólo está validado sintácticamente |
| M-20 | sellado con inventario final idéntico (C7) | `NOT_RUN` | `NO_INTENTADO` | C7 no se ha ejecutado; H-01 y H-03 sólo están validados sintácticamente |

**Regla de actualización:** al ejecutar una sesión autorizada, cada fila pasa de `NOT_RUN` a
`PASS`/`FAIL`/`UNKNOWN` **sólo** con la evidencia indicada en §1 y §2; M-13 permanece `UNKNOWN`
mientras no exista instrumentación válida en el dispositivo.

---

## 3. Agregación

```
status_final =
  FAIL      si algún criterio aplicable = FAIL
  UNKNOWN   si no hay FAIL y algún criterio aplicable = UNKNOWN
  PASS      si todos los criterios aplicables = PASS (y como mínimo M-01..M-06, M-10, M-11, M-14, M-15)
  NOT_RUN   si no se ejecutó ninguno
```

- Un `PASS` agregado **exige** que `identity_confirmed` sea `True` en todos los artefactos; si no,
  la propia sonda degrada a `UNKNOWN` (`DOCUMENTED_FACT` de `_run_pc02_on_location`).
- **Nunca** se declara vencedor entre B1 y B2: `winner_declared` es siempre `null`; la adjudicación
  corresponde a Cris y al usuario.
- Un `FAIL` en la ubicación compartida **no** degrada la ubicación privada: cada una se evalúa por
  separado, y se informa por separado.

---

## 4. Inferencias prohibidas (lista negra)

1. “No hubo error visible ⇒ no hay fugas.” **Inválido.** La ausencia de fugas requiere medición.
2. “`sf_close` devolvió 0 ⇒ el handle se liberó.” **Inválido** (ya refutado en AT-01-R3/R4).
3. “`sf_obj.closed` es `True` ⇒ liberación nativa.” **Inválido.**
4. “Funcionó en Linux x86_64 ⇒ funcionará en Android.” **Inválido** (bionic, FUSE, aarch64).
5. “Los comandos son correctos porque son POSIX.” **Inválido**: no se probaron en Android.
6. “El JSON existe ⇒ la ejecución fue correcta.” Sólo el contenido y el código de salida lo dicen.
7. “B1 pasó ⇒ B2 también.” Alternativas independientes; se evalúan por separado.
8. “`UNKNOWN` equivale a aprobado.” No: es falta de evidencia.

---

## 5. Checklist por sesión (a rellenar en la ejecución futura)

| Comprobación | Evidencia en la sesión | Estado |
| --- | --- | --- |
| Hash de la candidata = `a340b099…b266` y blob `e62f5530…0c51` | `registro/entrada.txt` | ☐ |
| Hash de la fuente congelada = `428f43e6…5081f`, blob `6a07dbdc…8618` (si configurada) | idem | ☐ |
| Barrera Termux: `PREFIX` con forma correcta y `HOME` coherente | salida `barrera=OK` del bloque | ☐ |
| `id -u` ≠ 0 (barrera A-23) | salida `barrera=OK uid=…` + `logs/preflight.txt` | ☐ |
| ABI `aarch64` | `logs/preflight.txt` | ☐ |
| Versiones de Python/numpy/soundfile/cffi/libsndfile registradas | `logs/dependencias.txt` + `dependencies` del JSON | ☐ |
| Destino vacío, canónico, sin symlinks | `platform.destination_validation` | ☐ |
| Modo planificación sin efectos | `logs/plan.txt` + `logs/plan_rc.txt` | ☐ |
| B1 WAV / B1 FLAC | JSON | ☐ |
| B2 WAV / B2 FLAC | JSON | ☐ |
| Códigos de la sonda y del helper | `logs/run_rc.txt` (`rc_run`, `rc_helper`) | ☐ |
| Etiquetas derivadas coherentes con los códigos | `logs/run_rc.txt` (`resultado_sonda`, `resultado_global`) | ☐ |
| C6 terminó con el código de la sonda (no normalizado) | código de salida del bloque C6 | ☐ |
| Hashes estables en dos pasadas | `registro/control/hashes_1.txt` vs `hashes_2.txt` | ☐ |
| Directorios registrados en ambas pasadas e idénticos | `registro/control/directorios_1.txt` vs `directorios_2.txt` | ☐ |
| Sellado concluido (pasadas + inventario final de ficheros y directorios) | `registro/control/sellado_estado.txt` + `inventario_final.txt` | ☐ |
| Árbol intacto tras el cierre | `registro/control/listado.txt` | ☐ |
| Criterios `UNKNOWN` enumerados con la evidencia faltante | informe de sesión | ☐ |

Los nombres son **fijos** (sin sufijos temporales): la unicidad la aporta la raíz de sesión. Tabla
canónica en `COMANDOS_TERMUX_PROPUESTOS.md` §A.4; cualquier discrepancia de nombres es un defecto
documental, no una variante admitida.

---

## 6. Propiedades que hoy no pueden demostrarse (y qué faltaría)

| Propiedad | Estado | Evidencia que faltaría |
| --- | --- | --- |
| Ausencia de fugas de memoria en el dispositivo | `UNKNOWN` (limitación conocida de plataforma) | instrumentación de heap válida en Bionic o una alternativa aceptada por Cris; no existe `mallinfo2` |
| Idempotencia del cierre en el dispositivo | `NOT_RUN` (medible; no intentado) | ejecutar la suite R4 (o un subconjunto) en Termux, con autorización |
| Propagación de `KeyboardInterrupt`/`SystemExit` en el dispositivo | `NOT_RUN` (medible; no intentado) | prueba específica autorizada con interrupción controlada |
| Estabilidad de `(st_dev, st_ino)` en `/storage/emulated/0` | `NOT_RUN` (medible; no intentado) | una ejecución en el bloque compartido y comparación de identidades |
| Comportamiento de `fsync` en FUSE | `NOT_RUN` (medible; no intentado) | ejecución en el bloque compartido; observar error de `os.fsync` |
| Número real de llamadas a `sf_close` en el dispositivo | `NOT_RUN` (medible; no intentado) | propuesta P-03 (proxy de `_snd`), no implementada; hoy no hay medio sin modificar la candidata |
