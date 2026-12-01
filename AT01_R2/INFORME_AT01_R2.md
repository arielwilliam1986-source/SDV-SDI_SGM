# INFORME_AT01_R2.md

**Misión:** AT-01-R2 — consolidación correctiva de PC-02 H2 (SoundFile / libsndfile)
**Proyecto:** SDV-SDI_SGM · **Laboratorio:** G-mini · **Prioridad:** alta
**Tipo:** auditoría técnica independiente, corrección controlada y pruebas sintéticas
**Fecha de emisión:** 2026-11-28 (UTC) · **Estado de Fase 0:** **NO autorizada, no ejecutada, no validada**

---

## 0. Resumen ejecutivo

| Hallazgo | Dictamen | Corrección en la candidata |
| --- | --- | --- |
| **H1** — declaración CFFI de `SF_VIRTUAL_IO` | **CONFIRMADO**. Causa real: el parser de tipos del `FFI` en **modo API** (el que expone `soundfile`) rechaza la forma **prefija** `const void *` en `ffi.callback()`. No es error de sintaxis C, ni de typedefs, ni regresión de versión de cffi, ni desajuste de tipos. | Resolución **registrada** de firmas por rol, prefiriendo el typedef `sf_vio_*` de la atadura; respaldos `void const *` y `void *`; fallo explícito `DeclaracionCFFIVirtualIOFallida6G1` si ninguno sirve. |
| **H2** — `SystemExit` en callbacks | **CONFIRMADO** (asimetría: `KeyboardInterrupt` propaga, `SystemExit` se convertía en error de lectura). | Contrato explícito: captura en la frontera C conservando **objeto y traceback**, re-lanzamiento con **identidad** al volver de C; `Exception` → fallo determinista, `BaseException` → propagación; violaciones de protocolo separadas. |
| **H3** — `fd_r` tras fallo de `sf_obj.close()` | **CONFIRMADO** (fuga real verificada con `fstat` ≠ `EBADF`). | Propiedad explícita: `closefd=False` **no** transfiere el descriptor; se cierra siempre, con verificación de identidad previa, sin doble cierre, con neutralización del handle y estado `CLOSE_ATTEMPTED_UNCONFIRMED` cuando no se confirma. |

**Resultado de la suite:** **30/30 casos `PASS`** en tres combinaciones reales (cffi 2.0.0 / 2.1.0 / 2.1.1;
soundfile 0.12.1 / 0.14.0; libsndfile 1.2.0 / 1.2.2), **0 `NOT_RUN`** dentro de la suite.
**B1 con libsndfile real alcanza `PASS`** (dato que AT-01 no pudo obtener por el defecto H1).
**No se declara PC-02 validado ni Fase 0 autorizada.**

---

## 1. Fuente canónica y trazabilidad

| Campo | Valor observado | Estado |
| --- | --- | --- |
| Repositorio | `arielwilliam1986-source/SDV-SDI_SGM` | — |
| Commit de origen | `cc120f96d25663864a938cf848d0596d1ab797c5` | verificado (`git log`) |
| Ruta | `herramientas/fase0_termux_6g1/sonda_pc02_soundfile_io.py` | — |
| SHA-256 observado | `428f43e669471504a7e53d2ca57869c300f23659e113fc3f5f49479c7105081f` | **coincide** con el declarado |
| Git blob observado | `6a07bdbc208aaf14ad5ba78c9c9ad7df08f08618` | **coincide** con el declarado |
| `PROBE_VERSION` de la fuente | `1.2.1` | — |
| Modificación de la fuente | **ninguna** (hash reverificado al cierre) | 0 bytes alterados |

Artefactos producidos (todos nuevos; nada sobrescrito):

```
AT01_R2/
├── INFORME_AT01_R2.md
├── ANALISIS_H1_CFFI.md
├── ANALISIS_H2_EXCEPTIONS.md
├── ANALISIS_H3_RESOURCE_OWNERSHIP.md
├── RESULTADOS.json
├── SHA256SUMS.txt
├── candidata/sonda_pc02_soundfile_io_at01r2.py      (2603 líneas, PROBE_VERSION 1.3.0-at01r2)
├── tests/common_at01_r2.py
├── tests/test_h1_cffi.py
├── tests/test_h2_exceptions.py
├── tests/test_h3_ownership.py
├── tests/test_shared_contract.py
├── tests/run_all.py
├── tests/baseline_report.py
├── tests/h1_matrix_probe.py
├── tests/reproduce_frozen_defects.py
└── logs/01…08_*.log
```

### 1.1 Desviación de publicación declarada

El pliego pedía publicar en una rama independiente de **G-mini**. Este entorno **no tiene permiso de escritura**
sobre `arielwilliam1986-source/G-mini` (sólo lectura), por lo que:

- **no** se publicó nada en G-mini;
- **no** se sobrescribieron ni modificaron las evidencias de Antigravity ni de HyperAI (siguen intactas en
  `public/AT-01_Hyper` y `public/AT-01_PC02_H2_Fault_Injection`, rama `arielwilliam1986-source-chatgpt_1`);
- los artefactos se publicaron en la rama de trabajo `arena/745dadaf-sdv-sdi-sgm` del checkout de SDV-SDI_SGM,
  bajo `AT01_R2/`, en un **commit único** cuyo SHA se informa en el mensaje de entrega;
- `main` de SDV-SDI_SGM **no** se tocó y no se abrió PR ni se integró nada.

`DOCUMENTED_FACT`: las citas de los informes de Antigravity/HyperAI incluidas aquí provienen de sus ficheros
publicados en G-mini y de los registros de ejecución que aportaron.

---

## 2. ¿Cuál era la causa real de cada hallazgo?

### H1 — CFFI / `SF_VIRTUAL_IO`

**Causa real (`EXPERIMENTAL_RESULT`):** el `ffi` que expone `soundfile` es un `FFI` de **módulo compilado**
(*API mode*). Su parser de tipos en tiempo de ejecución no acepta la forma **prefija** `const <tipo base> *`
dentro del cdecl de `ffi.callback()`, y emite `error: expected ')'` señalando el token posterior a `const`.
La misma declaración con `const` **postfijo** (`void const *`) o sin `const` es aceptada; un `cffi.FFI()` en modo
ABI acepta las tres formas. Matriz completa en `ANALISIS_H1_CFFI.md` §3 y `logs/01…03`.

**No** era: error de sintaxis C, falta de typedefs, desajuste de tipos de retorno/argumentos, ni incompatibilidad
de versión (idéntico en cffi 2.0.0, 2.1.0 y 2.1.1).

**Evidencia de contraste:** con la fuente congelada, B1 devuelve `FAIL/open` con
`detail = "error: expected ')'\nsf_count_t(const void *, sf_count_t, void *)\n                 ^"`
(`logs/04`). Con la candidata, B1 abre, lee y compara con `max_abs_diff = 0.0` (R2-H1-04 / R2-X-04).

### H2 — `SystemExit` en la frontera C

**Causa real (`EXPERIMENTAL_RESULT` + lectura de código):** `_PreadVirtualState.record_exc` clasifica como señal
**sólo** `KeyboardInterrupt`; cualquier otra `BaseException` cae en `sticky_error` y `_check_post_c_call` la
convierte en `LecturaVirtualFallida6G1`, es decir, en error de lectura con pérdida de identidad. Además,
`KeyboardInterrupt` se propagaba creando una **instancia nueva** (identidad también perdida).

**Evidencia de contraste:** `logs/04` reproduce `systemexit_propagated = false` con
`detail = "LecturaVirtualFallida6G1: … sticky_error=('read', 'SystemExit', '5')"` y, en el mismo montaje,
`keyboardinterrupt_propagated = true`. La asimetría queda demostrada, no inferida.

### H3 — propiedad de `fd_r`

**Causa real (`DOCUMENTED_FACT` + `EXPERIMENTAL_RESULT`):** `SoundFile(fd, closefd=False)` propaga `close_desc = 0`
a `sf_open_fd`; libsndfile **no** cierra el descriptor. `SoundFile.close()` desvincula `_file` y **después**
valida el retorno de `sf_close`; si `sf_close` falla, el `SoundFile` queda cerrado pero **el descriptor sigue
abierto y sigue siendo propiedad de Python**. El `close()` congelado retornaba en esa rama sin `os.close`, dejando
la fuga (`fd_r_leaked_after_close = true`, `logs/04`).

---

## 3. ¿Qué cambió exactamente?

Un solo archivo nuevo: `AT01_R2/candidata/sonda_pc02_soundfile_io_at01r2.py` (`+674 / −101` líneas respecto de la
fuente congelada; 2603 líneas totales; `PROBE_VERSION = "1.3.0-at01r2"`, `CANDIDATE_PROVENANCE` embebido).

| Zona | Cambio |
| --- | --- |
| Cabecera | Nota de procedencia (commit, SHA-256, blob), alcance H1–H3 y declaración de no integración |
| Constantes | `CANDIDATE_PROVENANCE`; `_os_fstat` / `_os_close` como seams de instrumentación (por defecto las funciones reales) |
| Nuevo | `DeclaracionCFFIVirtualIOFallida6G1`, `VIO_ROLE_CANDIDATES`, `_resolve_vio_cdecls()`, `_annotate_exception()` |
| `LecturaVirtualFallida6G1` | Redefinido como error **de protocolo** (no absorbe excepciones Python) |
| `InputAnchorProbe` | `stamp_fd0`, cierre total e idempotente con verificación de identidad, `close_errors`, `close_pending_exc`, `fd_close_info` |
| `_PreadVirtualState` | `pending_exc` + `pending_tb` + `pending_where`, `violation`, `record_violation()`, `callback_snapshot()`; desaparece la clasificación ad hoc de señales |
| `B1PreadVirtualReader` | Resolución de firmas, `vio_signature`/`vio_signature_attempts`, `_check_post_c_call` con identidad, `close()` total que registra y no absorbe |
| `B2ReopenVerifiedReader` | `stamp_r`, `fd_policy`, rollback de apertura con cierre verificado, `close()` que **siempre** libera `fd_r`, `_neutralize_sf_object()` |
| Helpers | `_close_owned_fd()`, `_safe_close_handle()` (con `base_errors`), `_safe_verify_final_anchor()` (con `base_errors`), `_propagate_teardown_base_errors()` |
| Evaluadores B1/B2 | `finally` único que cierra todo, recoge interrupciones y **sólo después** las re-lanza; la verificación final se omite si hay una `BaseException` en vuelo |

**No se tocó:** validación de directorios, creación de artefactos, referencia PCM independiente, comparación de
integritud, reglas de muestreo/truncamiento, formato de informe, `main()`, ni ninguna fórmula DSP (no hay DSP en
esta sonda) ni componentes `Hardened`/`EVO`/`MQR`.

---

## 4. ¿Qué pruebas se ejecutaron?

**Entorno:** contenedor Linux x86_64 (glibc), Python 3.11.2, `numpy` 2.3.5, con tres combinaciones reales:

| Log | cffi | soundfile | libsndfile | Resultado |
| --- | --- | --- | --- | --- |
| `logs/06_…` (principal) | 2.0.0 | 0.12.1 | 1.2.0 | **30/30 PASS** |
| `logs/07_…` | 2.1.0 | 0.14.0 | 1.2.2 | **30/30 PASS** |
| `logs/08_…` | 2.1.1 | 0.12.1 | 1.2.0 | **30/30 PASS** |

Cumplimiento del pliego de pruebas (§6 del encargo):

| # exigido | Caso | Evidencia |
| --- | --- | --- |
| 1. Construcción de la interfaz CFFI | `R2-H1-01`, `R2-H1-02`, `R2-H1-03`, `R2-H1-06` | real + fake |
| 2. Fallo de construcción de B1 | `R2-H1-06`, `R2-X-02` | real + inyección |
| 3. Fallo de construcción de B2 | `R2-X-02` (variante B2) | real + inyección |
| 4. Fallo de apertura de SoundFile | `R2-H3-06`, `R2-H3-10` | real + inyección |
| 5. Fallo de `sf_obj.close()` | `R2-H3-02`, `R2-H2-07` | real + inyección |
| 6. Verificación del descriptor tras cada ruta de cierre | `R2-H3-01…05`, `R2-H3-08`, `R2-H3-10` | kernel (`fstat`/`EBADF`) |
| 7. Ausencia de doble cierre | `R2-H3-03` | seam `_os_close` (conteo real) |
| 8. No cerrar descriptor ajeno/reciclado | `R2-H3-04`, `R2-H3-05` | `dup2` real |
| 9. Excepción ordinaria en el callback | `R2-H2-01` | real, identidad con `assertIs` |
| 10. `KeyboardInterrupt` en el callback | `R2-H2-02` | real |
| 11. `SystemExit` en el callback | `R2-H2-03` | real (`code == 7`) |
| 12. `KeyboardInterrupt`/`SystemExit` fuera del callback | `R2-H2-04`, `R2-H2-05` | real |
| 13. Interrupciones durante el cierre | `R2-H2-06` | real |
| 14. Independencia de referencias y estados | `R2-X-01` | real |
| 15. B2 después de fallo ordinario de B1 | `R2-X-02` | límite de excepción real |

Casos adicionales: `R2-H1-04` (B1 real bit-exacto), `R2-H1-05` (const-correctness estática),
`R2-H2-08/09/10`, `R2-H3-07/09/10`, `R2-X-03` (fuente congelada intacta), `R2-X-04` (línea base `PASS`).

**Clases de evidencia (sin mezclarlas):**

- `REAL_LIBSNDFILE`: libsndfile 1.2.0/1.2.2 reales, enlazados por el wheel de soundfile, con `pread` real sobre
  ficheros temporales y verificación con `fstat`.
- `REAL_CFFI`: `cffi` real, incluido el `FFI` en modo API de `soundfile`.
- `FAKE_CFFI`: `FFI` simulado, sólo para probar la cadena de respaldo del resolutor (R2-H1-03).
- `ESTÁTICO`: AST y SHA-256 (R2-H2-09, R2-X-03, R2-H1-05).
- `NOT_RUN`: todo lo relativo a Android/Termux, FUSE y la sonda completa (ver §6).

---

## 5. ¿Qué pasó y qué falló?

- **30/30 `PASS`** en las tres combinaciones; **0 fallos**, **0 errores**, **0 `NOT_RUN`** dentro de la suite.
- Durante el desarrollo hubo fallos propios del arnés, corregidos y **no ocultados** (los logs finales reflejan el
  estado corregido; se documentan aquí porque afectaban a la validez de la medición):
  1. `R2-H1-03` usaba un `FFI` simulado que aceptaba typedefs `sf_vio_*` de forma implícita, invalidando la prueba
     de respaldo → el doble pasa a rechazarlos explícitamente.
  2. `R2-H2-10` esperaba el truncamiento en lectura, pero libsndfile lo dispara ya en `sf_open_virtual` → la
     aserción abarca apertura + lectura.
  3. `R2-H2-09` (AST) exigía `raise` literal en toda captura de `BaseException`; se ajustó a «la excepción
     capturada se usa o se re-lanza, y nunca hay `pass`».
  4. `R2-H3-06` medía el conteo de fds fuera del ámbito del ancla → se mide dentro, tras sellar el ancla.

---

## 6. Limitaciones abiertas (`NOT_RUN`) y riesgos

**No ejecutado (y por qué):**

| Elemento | Estado | Motivo |
| --- | --- | --- |
| PC-01, PC-03, `inventario_entorno_fase0.py` | `NOT_RUN` | Prohibido por el encargo |
| `main()` / PC-02 completo | `NOT_RUN` | Prohibido por el encargo; sólo se invocan evaluadores aislados |
| Cualquier ruta Android/Termux, `/storage/emulated/0` | `NOT_RUN` | Sin dispositivo; prohibido |
| Audio musical real | `NOT_RUN` | Sólo WAV sintéticos en `$TMPDIR` |
| Motores SDV/SDI | `NOT_RUN` | Fuera de alcance |
| FLAC | `NOT_RUN` | La suite usa WAV; la ruta FLAC se conserva intacta pero no se ejercitó |

**Riesgos que permanecen:**

1. `UNKNOWN` — Comportamiento en Android 16/aarch64 con el libsndfile del sistema y cffi 2.1.0: **no medido**.
2. `UNKNOWN` — `pread` y `O_NOFOLLOW`/`dir_fd` sobre FUSE (`/storage/emulated/0`): no medido.
3. `HYPOTHESIS` — Si una versión futura de soundfile dejara de exponer los typedefs `sf_vio_*`, la candidata
   caería al respaldo `void const *` (aceptado por los tres cffi probados) o, en último término, a `void *`.
4. `THEORETICAL_DEDUCTION` — El modelo de tipos de cffi descarta el `const` sobre `void`; la const-correctness se
   preserva por contrato documentado y por el hecho verificado de que `write` nunca desreferencia el puntero.
5. Riesgo residual — La neutralización del handle usa un atributo privado (`SoundFile._file`); si cambia de
   nombre, la protección se pierde de forma detectable (`retired_handle_neutralized == False`, test R2-H3-09).
6. Riesgo residual — Sonda monohilo: la ventana `fstat`→`close` no está protegida contra reciclaje concurrente.
7. `UNKNOWN` — Si libsndfile incumpliese `close_desc = 0` en alguna versión; la verificación de identidad previa
   impediría cerrar un descriptor reciclado, pero el fallo no sería distinguible de un cierre externo.

---

## 7. ¿Está la candidata lista para auditoría independiente?

**Sí, para auditoría estática y sintética**, con estas condiciones explícitas:

- La suite es reproducible con `python3 -B AT01_R2/tests/run_all.py --json … --log …` y no necesita red.
- Todos los artefactos tienen hash en `SHA256SUMS.txt` y el origen de la fuente congelada está verificado
  (`R2-X-03`).
- **No** hay evidencia de comportamiento en Android/Termux; cualquier afirmación en ese sentido sería infundada.
- La candidata es un artefacto separado: **no** sustituye a la fuente congelada ni debe integrarse sin la revisión
  de Cris.

---

## 8. ¿Qué evidencia adicional necesita HyperAI para una validación dinámica posterior?

1. `sha256sum` de la candidata (debe coincidir con `SHA256SUMS.txt` / `RESULTADOS.json`) antes de ejecutar nada.
2. Ejecución **de la suite completa** en Android 16/aarch64 (Python 3.14.6, cffi 2.1.0, soundfile 0.14.0,
   libsndfile 1.2.2) con `RESULTADOS.json` y log íntegro adjuntos; en particular los casos `R2-H1-04`,
   `R2-H3-04`, `R2-H3-09`, `R2-H2-06`.
3. Matriz `tests/h1_matrix_probe.py` en el dispositivo (modo ABI vs modo API) para confirmar que el parser se
   comporta igual en aarch64/Python 3.14.
4. `soundfile._ffi.typeof("sf_vio_write")` en el dispositivo (existencia del typedef y pérdida de `const`).
5. Ensayo de `pread` con `max_pread_slice` (512/1024/2048) sobre `/storage/emulated/0` y sobre `$HOME`, midiendo
   lecturas parciales reales (FUSE puede devolver menos bytes por llamada).
6. Si se desea medir `SIGINT` real: enviar la señal al proceso de pruebas con el callback activo y registrar
   (a) tipo de excepción propagada, (b) `close_states` de los recursos y (c) `fstat` de los descriptores.
7. Registro de `soundfile.__version__`, `soundfile.__libsndfile_version__` y `cffi.__version__` del dispositivo,
   tal como exige el propio informe de AT-01.

---

## 9. Declaraciones explícitas

- **`DOCUMENTED_FACT`**: la fuente canónica no fue modificada; su SHA-256 y su blob se verificaron antes y
  después del trabajo.
- **No** se ejecutó la Fase 0, **no** se ejecutó PC-02 completo, **no** se ejecutaron PC-01 ni PC-03, **no** se
  procesó audio real, **no** se ejecutaron motores SDV/SDI.
- **PC-02 no está validado**; la Fase 0 **no está autorizada** como consecuencia de esta misión.
- **No** se integró nada en `main`, no se abrió PR y no se declaró aprobación alguna.
- La versión candidata queda a revisión de Cris antes de cualquier validación dinámica adicional.
