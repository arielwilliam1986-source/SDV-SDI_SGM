# ANALISIS_H2_EXCEPTIONS.md

**Misión:** AT-01-R2 · **Fuente congelada:** `sonda_pc02_soundfile_io.py` @ `cc120f96…` (`1.2.1`)
**Candidata:** `AT01_R2/candidata/sonda_pc02_soundfile_io_at01r2.py` (`1.3.0-at01r2`)
**Evidencia de ejecución:** `logs/04_reproduccion_defectos_fuente_congelada.log`,
`logs/06_suite_cffi_2.0.0_soundfile_0.12.1.log` (+ variantes `07`, `08`).

---

## 1. Hallazgos reportados

| Fuente | Formulación |
| --- | --- |
| HyperAI (H2) | «asimetría de tratamiento de `SystemExit` dentro del callback»: `_PreadVirtualState.record_exc` sólo trata `KeyboardInterrupt` como señal; `SystemExit` cae en `sticky_error` y `_check_post_c_call` lo convierte en `LecturaVirtualFallida6G1` → `FAIL` sin propagación (caso AT01-19). |
| Antigravity (H2-F2) | Idéntico: «`SystemExit` dentro de `_cb_read` se convierte en un error de lectura, mientras que fuera del callback se propaga» (caso 7e). |

---

## 2. Reproducción sobre la fuente congelada

`logs/04_reproduccion_defectos_fuente_congelada.log`, bloque *H2-F2*, sobre libsndfile 1.2.0 real y cffi 2.0.0:

```json
{
  "systemexit_propagated": false,
  "systemexit_evaluator_returned": true,
  "systemexit_status": "FAIL",
  "systemexit_detail": "LecturaVirtualFallida6G1: sf_open_virtual: sticky_error=('read', 'SystemExit', '5')",
  "keyboardinterrupt_propagated": true,
  "keyboardinterrupt_type": "KeyboardInterrupt"
}
```

`EXPERIMENTAL_RESULT`: la asimetría **se reproduce** y es exactamente la descrita.
Nota metodológica: como el defecto H1 impide que B1 abra con `soundfile` real, la reproducción usa el **doble
declarado** `SF_B1` (un `_ffi` que reescribe `const void *` → `void *`, ABI idéntica) — el mismo recurso que
HyperAI declaró en su informe. No se presenta como comportamiento nativo sin ese doble.

### 2.1 Causa real

`EXPERIMENTAL_RESULT` + lectura de código:

1. `record_exc(where, exc)` sólo marca `interrupted = True` si `isinstance(exc, KeyboardInterrupt)`.
2. Cualquier otra `BaseException` (incluida `SystemExit`) cae en `sticky_error = (where, tipo, mensaje)`.
3. `_check_post_c_call` traduce `sticky_error` a `LecturaVirtualFallida6G1` → el evaluador lo clasifica como
   `FAIL` de lectura. La identidad del `SystemExit` se pierde (sólo queda su nombre y su `str`).
4. `KeyboardInterrupt` sí se propaga, pero se re-lanza una **instancia nueva** (`raise KeyboardInterrupt()`),
   perdiendo el objeto original y su traceback.

`UNKNOWN`: si el comportamiento de `SystemExit` fue una decisión deliberada del autor (no hay comentario que lo
justifique en la fuente congelada).

---

## 3. Contrato explícito de la candidata (frontera C)

| Ubicación de la excepción | `Exception` | `KeyboardInterrupt` | `SystemExit` | Otras `BaseException` |
| --- | --- | --- | --- | --- |
| **Dentro de un callback `_cb_*`** | Capturada; objeto + traceback guardados; centinela devuelto a C (`0` lectura / `-1` seek, tell, filelen); re-lanzada **con identidad** al volver de C | Ídem (idéntico trato) | Ídem (idéntico trato) | Ídem (idéntico trato) |
| **Al volver de la llamada C** (`_check_post_c_call`) | Se re-lanza el objeto original; el evaluador la clasifica como fallo determinista (`FAIL`, fase actual) | Se re-lanza el objeto original; **no** la captura el evaluador (`except Exception`) → se propaga | Ídem | Ídem |
| **Fuera de callbacks (cuerpo del evaluador)** | Capturada por el evaluador → `FAIL` con fase y detalle | Propaga; `finally` cierra todo | Propaga; `finally` cierra todo | Propaga |
| **Durante el cierre (`close()`)** | Registrada en `close_errors`; estado `CLOSE_ATTEMPTED_UNCONFIRMED`; el recurso se libera igual | Registrada en `close_pending_exc`; el recurso se libera igual; se propaga al final del teardown | Ídem | Ídem |
| **Durante la verificación final** | Registrada en `verify_errors` → fase `ERROR` → `FAIL` | Registrada y propagada | Ídem | Ídem |

Reglas transversales:

1. **Ninguna excepción Python atraviesa la frontera C.** Los callbacks capturan `BaseException` (es el único punto
   donde esa captura es obligatoria: una excepción que escape de un callback de cffi se imprime y se sustituye por
   el valor por defecto, es decir, se perdería).
2. **Ninguna captura es silenciosa.** Toda `except BaseException` de la candidata registra el objeto y lo
   re-lanza o lo entrega a la capa superior (verificado estáticamente en `R2-H2-09`).
3. **Identidad preservada.** Se guarda `(exc, exc.__traceback__, where)` y se re-lanza con
   `raise exc.with_traceback(tb)`. Los tests comparan con `assertIs`, no con `assertRaises` a secas.
4. **El límite entre alternativas sigue capturando sólo `Exception`** (`_run_isolated_alternative_boundary`), de
   modo que `KeyboardInterrupt`/`SystemExit` nunca se convierten en resultado de la sonda.
5. **Las violaciones de protocolo no son excepciones Python.** Truncamiento, escritura prohibida y `whence`
   inválido se registran en `vstate.violation` y se convierten en `LecturaVirtualFallida6G1` **después** de volver
   de C.

---

## 4. Implementación (resumen verificable)

```python
class _PreadVirtualState:
    def record_exc(self, where, exc):          # objeto original + traceback + ubicación
        self.callback_error_count += 1
        self.faulted = True
        if self.pending_exc is None:
            self.pending_exc = exc
            self.pending_tb = exc.__traceback__
            self.pending_where = where

    def record_violation(self, where, code, detail): ...   # protocolo, no excepción
    def signal_pending(self): ...                          # pending_exc no-Exception
    def callback_snapshot(self): ...                       # evidencia serializable
```

```python
def _check_post_c_call(self, context_op):
    if vs.pending_exc is not None:
        _annotate_exception(exc, "AT01R2: … callback … tras retornar de {context_op}")
        raise exc.with_traceback(vs.pending_tb)      # identidad, sin conversión
    if vs.violation is not None:
        raise LecturaVirtualFallida6G1(...)         # protocolo
```

Teardown:

- `close()` de `InputAnchorProbe`, `B1PreadVirtualReader` y `B2ReopenVerifiedReader` es **total** (no propaga):
  fija el estado, libera lo que pueda y deja la interrupción en `close_pending_exc`.
- `_safe_close_handle(handle, label, sink, base_errors)` acumula en `base_errors` las `BaseException` de cierre.
- `_propagate_teardown_base_errors(base_errors, inflight, sink)` decide, **después** de cerrar todo:
  - si ya había una `BaseException` en vuelo → se conserva **esa** como primaria (`raise inflight from first`);
  - si lo que había era un fallo ordinario → la interrupción del teardown **prevalece** (`raise first from inflight`);
  - si no había nada en vuelo → se lanza la interrupción del teardown.
- El cuerpo del evaluador captura `sys.exc_info()[1]` al entrar en `finally` para distinguir estos casos.

---

## 5. Evidencia de ejecución

| Caso | Escenario | Resultado |
| --- | --- | --- |
| `R2-H2-01` | `ValueError` inyectada en `os.pread` (callback real) | `PASS`: el objeto re-lanzado **es** el mismo (`assertIs`), `pending_where="read"` |
| `R2-H2-02` | `KeyboardInterrupt` inyectada en el callback | `PASS`: identidad conservada, vista envenenada, recursos cerrados |
| `R2-H2-03` | `SystemExit(7)` inyectado en el callback | `PASS`: `code == 7`, **no** convertido en `LecturaVirtualFallida6G1` |
| `R2-H2-04` | `KeyboardInterrupt` fuera del callback (`seek_frame`) | `PASS`: propaga y el conteo de fds vuelve al valor inicial |
| `R2-H2-05` | `SystemExit(9)` fuera de callbacks (B2 `read_frames`) | `PASS`: propaga con `code == 9`, sin fugas |
| `R2-H2-06` | `KeyboardInterrupt` dentro de `SoundFile.close()` | `PASS`: propaga, estado `CLOSE_ATTEMPTED_UNCONFIRMED`, **descriptor liberado** |
| `R2-H2-07` | `RuntimeError` en `SoundFile.close()` | `PASS`: `FAIL/close`, fase `close` = `ERROR`, jamás `PASS` |
| `R2-H2-08` | política de propagación (unitario) | `PASS`: no se sustituye ni absorbe la interrupción original |
| `R2-H2-09` | contrato estático (AST) | `PASS`: ninguna `except BaseException` descarta la excepción; el límite captura sólo `Exception` |
| `R2-H2-10` | truncamiento antes de `locked_size` | `PASS`: sigue detectándose (`TRUNCATED_BEFORE_LOCKED_SIZE`) |

Todas las pruebas se ejecutaron en tres combinaciones (cffi 2.0.0/2.1.0/2.1.1; soundfile 0.12.1/0.14.0;
libsndfile 1.2.0/1.2.2): `30/30` casos `PASS` en cada una.

---

## 6. Separación explícita de conceptos

| Concepto | Representación en la candidata | Efecto en el resultado |
| --- | --- | --- |
| Error de lectura | Excepción (propia o capturada) o `violation` | `status = FAIL`, `failure_category ∈ {read, seek, eof_handling, truncation_detection}` |
| Error de cierre | `close_errors` + estado ≠ `CLOSED_CONFIRMED` | fase `close` = `ERROR` → `FAIL/close` (nunca `PASS`) |
| Error de verificación final | `verify_errors` | fase `final_verification` = `ERROR` → `FAIL` |
| Interrupción | `pending_exc` / `close_pending_exc` + re-lanzamiento | **no** produce resultado: aborta y propaga |

---

## 7. Límites y riesgos abiertos

| Clase | Contenido |
| --- | --- |
| `EXPERIMENTAL_RESULT` | Las interrupciones se inyectan como **objetos Python** (`KeyboardInterrupt(...)`, `SystemExit(n)`) en los puntos reales de la ruta (callback cffi real, `close` real). |
| `HYPOTHESIS` | Que un `SIGINT` real entregado por el kernel se comporte igual: en CPython la señal se convierte en `KeyboardInterrupt` en el siguiente *bytecode boundary*; el callback ejecuta bytecode Python, por lo que la excepción nace dentro del `try` del callback igual que en la inyección. **No se probó con señales reales** (implicaría enviar señales al proceso de pruebas; no aporta evidencia sobre Termux). |
| `UNKNOWN` | Comportamiento en Android 16 / Termux: no ejecutado. |
| Riesgo residual | Si durante el teardown llegan **dos** interrupciones distintas, se propaga la primera y la segunda queda como `__cause__`; no se garantiza que el llamador vea ambas más allá de la cadena de causas. |
| Riesgo residual | `_annotate_exception` usa `BaseException.add_note` (Python ≥ 3.11). En versiones anteriores es un no-op silencioso; no altera la propagación. |
| `THEORETICAL_DEDUCTION` | La captura de `BaseException` en los callbacks es imprescindible también por una razón de cffi: una excepción que escape del callback se reporta por `sys.stderr` y se sustituye por el valor por defecto, perdiendo la señal. |
