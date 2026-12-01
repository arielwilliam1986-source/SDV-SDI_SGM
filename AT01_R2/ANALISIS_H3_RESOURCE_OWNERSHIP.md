# ANALISIS_H3_RESOURCE_OWNERSHIP.md

**Misión:** AT-01-R2 · **Fuente congelada:** `sonda_pc02_soundfile_io.py` @ `cc120f96…` (`1.2.1`)
**Candidata:** `AT01_R2/candidata/sonda_pc02_soundfile_io_at01r2.py` (`1.3.0-at01r2`)
**Evidencia:** `logs/04_reproduccion_defectos_fuente_congelada.log`, casos `R2-H3-01…09` (`RESULTADOS.json`).

---

## 1. Hallazgos reportados

| Fuente | Formulación |
| --- | --- |
| HyperAI (H3) | «descriptor `fd_r` abierto después de fallar `sf_obj.close()`» (caso AT01-13, verificado con `fstat` ≠ `EBADF`). |
| Antigravity (H2-F1) | «si `B2ReopenVerifiedReader.close()` encuentra una excepción en `sf_obj.close()`, el descriptor `fd_r` permanece abierto» (`q1_fd_leaked_on_sf_close_exc == True`). |

Ambas observaciones son **la misma** y se confirmaron independientemente.

`EXPERIMENTAL_RESULT` — reproducción sobre la fuente congelada (`logs/04`, libsndfile 1.2.0 real):

```json
{ "close_state": "CLOSE_ATTEMPTED_UNCONFIRMED", "fd_r_leaked_after_close": true }
```

---

## 2. Las siete preguntas del pliego

### 2.1 ¿Quién posee el descriptor antes de abrir SoundFile?

`EXPERIMENTAL_RESULT` (código): `B2ReopenVerifiedReader.open()` hace `os.open(anchor.filename, flags, dir_fd=…)`
y **desde ese retorno** el descriptor es propiedad de esa instancia Python. Antes de construir `SoundFile` ya se
valida `fstat` (regular, `(st_dev, st_ino)` iguales al ancla) y se guarda `stamp_r`, que es la identidad con la
que después se autorizará el cierre.

### 2.2 ¿Se transfiere la propiedad a libsndfile?

**No.** `DOCUMENTED_FACT` (soundfile 0.12.1 y 0.14.0, `SoundFile._open`):

```python
elif isinstance(file, int):
    file_ptr = _snd.sf_open_fd(file, mode_int, self._info, closefd)
```

El cuarto argumento de `sf_open_fd` es `close_desc`. `DOCUMENTED_FACT` (contrato de libsndfile): libsndfile
cierra el descriptor al llamar a `sf_close` **sólo si `close_desc` es distinto de cero**. Con `closefd=False` se
pasa `0`; por tanto libsndfile **lee pero no cierra**, y la responsabilidad sigue en Python.

Verificación empírica (`R2-H3-01`): tras `SoundFile(fd_r, closefd=False)` y un `sf_obj.close()` **exitoso**,
`os.fstat(fd_r)` sigue funcionando → libsndfile no cerró el descriptor.

### 2.3 ¿Qué significa exactamente `closefd` en la versión utilizada?

`DOCUMENTED_FACT` (docstring de `SoundFile.__init__` en 0.12.1/0.14.0): «Whether to close the file descriptor on
`close()`. Only applicable if the *file* argument is a file descriptor». No es un alias de `io.open(closefd=…)`
(aunque comparte la idea): aquí se propaga literalmente como `close_desc` a libsndfile. No afecta a la propiedad
del objeto `SoundFile`, sólo a quién cierra el descriptor.

### 2.4 ¿Qué sucede con el descriptor cuando `sf_close` falla?

`DOCUMENTED_FACT` (soundfile, `SoundFile.close`):

```python
if not self.closed:
    self.flush()
    err = _snd.sf_close(self._file)
    self._file = None
    _error_check(err)
```

- `_file` se desvincula **antes** de validar el código de retorno.
- Si `sf_close` retorna distinto de `0`, `_error_check` lanza `LibsndfileError` y el `SoundFile` queda marcado
  como cerrado, **pero el descriptor sigue abierto** (porque `close_desc = 0`).
- Si el fallo ocurre **antes** (`flush()`), `_file` queda vinculado y el objeto **no** se marca cerrado.

`EXPERIMENTAL_RESULT`: por eso el `close()` congelado retorna en la rama de error sin ejecutar `os.close(fd_r)`
y el descriptor se filtra.

### 2.5 ¿Es seguro intentar un cierre explícito posterior?

**Sí, con dos condiciones:** (a) que el descriptor siga siendo el mismo que se adquirió, y (b) que se cierre
**una sola vez**. La candidata implementa ambas:

```python
def _close_owned_fd(fd, label, expected_identity):
    # 1. fstat previo -> EBADF => no se cierra (ya no existe)
    # 2. (st_dev, st_ino) != identidad capturada => no se cierra (reciclado/ajeno)
    # 3. os.close(fd) protegido => confirmado sólo si no hubo error
```

Además, la identidad se captura en el mismo instante de la adquisición, de modo que la comparación detecta
reciclajes del **número** de descriptor.

### 2.6 ¿Cómo se impide el doble cierre y el cierre de un descriptor ajeno o reutilizado?

| Mecanismo | Implementación | Evidencia |
| --- | --- | --- |
| Desvinculación previa | `self.fd_r = None` y `self.sf_obj = None` **antes** de tocar el kernel; el `finally` del evaluador reutiliza el mismo objeto y su `close()` es idempotente por estado | `R2-H3-03` (un único `os.close` en tres llamadas) |
| Idempotencia por estado | `CLOSED_CONFIRMED` / `CLOSE_ATTEMPTED_UNCONFIRMED` / `CLOSE_DISPATCHED` retornan sin acción | `R2-H3-03`, `R2-H3-07` |
| Verificación de identidad | `fstat` previo + `(st_dev, st_ino)` contra `stamp_r` | `R2-H3-04` (`dup2` de otro inodo en el mismo número → **no** se cierra; el fd ajeno sigue abierto) |
| Descriptor ya inexistente | `EBADF` en el `fstat` previo ⇒ no se intenta `close`; se registra `fstat_previo_fallido` | `R2-H3-05` |
| Handle de libsndfile neutralizado | `_neutralize_sf_object()` fija `_file = None` antes de liberar el fd, para que `SoundFile.__del__` no vuelva a llamar a libsndfile sobre un descriptor cerrado/reciclado | `R2-H3-09` |
| Ancla | Misma política con `stamp_fd0` | `R2-H3-08` (identidad divergente ⇒ no se cierra) |
| Descriptor recién abierto sin sello | `_close_freshly_opened_fd()`: excepción **acotada** a la ventana entre `os.open` y `fstat`, donde el descriptor no se publicó ni se compartió | `R2-H3-10` |

Por qué **no** basta un `os.close(fd_r)` indiscriminado en un `finally`:

- `DOCUMENTED_FACT`: `SoundFile.__init__(fd, closefd=True)` sí transfiere el cierre a libsndfile; cerrar siempre
  produciría doble cierre sobre un número potencialmente **reciclado** (y el kernel no ofrece "close-if-same").
- Un `finally` ciego cerraría también cuando el descriptor nunca se abrió (o cuando ya lo cerró un tercero).
- Un `finally` ciego no distingue "cerrado" de "intentado y no confirmado", lo que impide registrar el fallo
  como error.

### 2.7 ¿Cómo se representa «cierre intentado pero no confirmado»?

- Estado del recurso: `CLOSE_ATTEMPTED_UNCONFIRMED` (estado canónico nº 5).
- Motivo detallado: `reader.close_errors` (lista textual) + `reader.fd_close_info` con `policy ∈ {close_confirmado,
  close_fallido, close_interrumpido, fstat_previo_fallido, identidad_divergente, sin_sello_de_identidad,
  sin_descriptor_que_cerrar}`.
- Visibilidad en el evaluador: el estado se publica en `close_states` y, además, **toda** desviación de
  `CLOSED_CONFIRMED` (o cualquier entrada en `close_errors`) marca `phases["close"] = "ERROR"` y fuerza
  `status = FAIL` (nunca `PASS`).

---

## 3. Estados canónicos y transiciones

```
NOT_ENTERED ──os.open──► OPEN_OWNED ──close()──► CLOSE_DISPATCHED ──┬─► CLOSED_CONFIRMED
                                                                    ├─► CLOSE_ATTEMPTED_UNCONFIRMED
                                                                    └─(reentrada)► sin efecto
```

- **Cinco estados, ninguno más.** La "transferencia de propiedad" **no** es un sexto estado: se representa como
  condición documentada en `fd_policy` (`ADQUIRIDO_NO_TRANSFERIDO`, `POSEIDO_POR_PYTHON_NO_TRANSFERIDO`,
  `CIERRE_CONFIRMADO`, `CIERRE_NO_CONFIRMADO`, `ROLLBACK_NO_CONFIRMADO`).
- `CLOSE_DISPATCHED` **nunca** se devuelve como estado final (test `R2-H3-07`).
- `CLOSED_CONFIRMED` exige `sf_obj.close()` sin excepción **y** `_os_close` sin error **y** identidad verificada.
  "Intentar cerrar" no basta: es exactamente el defecto que se corrige.
- B1 **no posee descriptores**: usa el `fd` del ancla en préstamo y jamás lo cierra (`b1_owns_fd = False`,
  `vstate.fd_anchor = -1` al cerrar). Documentado en el docstring del lector y verificado por `R2-X-01`
  (cerrar el ancla de B1 no afecta al descriptor de B2).

---

## 4. Evidencia de ejecución (`RESULTADOS.json`)

| Caso | Escenario | Resultado |
| --- | --- | --- |
| `R2-H3-01` | `closefd=False` + `SoundFile.close()` exitoso | `PASS`: libsndfile **no** cerró el fd |
| `R2-H3-02` | `sf_obj.close()` lanza | `PASS`: fd cerrado (EBADF) y estado `CLOSE_ATTEMPTED_UNCONFIRMED` |
| `R2-H3-03` | tres `close()` consecutivos | `PASS`: exactamente **un** `os.close` |
| `R2-H3-04` | `dup2` de otro inodo sobre el mismo número | `PASS`: no se cierra el fd ajeno; `identidad_divergente` |
| `R2-H3-05` | fd cerrado externamente | `PASS`: no se reintenta el cierre; `fstat_previo_fallido` |
| `R2-H3-06` | `SoundFile(...)` lanza al abrir | `PASS`: rollback libera el fd; conteo de fds intacto |
| `R2-H3-07` | estados observados | `PASS`: sólo los 5 canónicos; `CLOSE_DISPATCHED` nunca final |
| `R2-H3-08` | ancla con identidad divergente | `PASS`: no se cierra; estado no confirmado |
| `R2-H3-09` | fallo antes de desvincular `_file` | `PASS`: handle neutralizado, fd liberado, `__del__` inerte |
| `R2-H3-10` | `fstat` falla justo tras `os.open` (sin sello) | `PASS`: rollback cierra el descriptor recién abierto; sin fugas |

Las diez pruebas se ejecutaron en las tres combinaciones cffi/soundfile/libsndfile (30/30 `PASS` en cada una).

---

## 5. Límites y riesgos que permanecen

| Clase | Contenido |
| --- | --- |
| `UNKNOWN` | Comportamiento de `sf_close` y de `pread` sobre `/storage/emulated/0` (FUSE) en Android 16: no medido. |
| `UNKNOWN` | Si alguna versión de libsndfile cerrase el descriptor **aun con `close_desc = 0`** (incumplimiento del contrato). Mitigación parcial: la verificación de identidad previa impediría cerrar un descriptor reciclado. |
| `HYPOTHESIS` | La neutralización de `_file` depende de un atributo privado de soundfile; si una versión futura lo renombra, la neutralización pasa a ser un no-op (no rompe nada, pero se pierde esa protección). Se detecta porque `retired_handle_neutralized` quedaría en `False` y el test `R2-H3-09` fallaría. |
| Riesgo residual | La sonda es monohilo; con aperturas concurrentes, la ventana entre `fstat` y `close` podría permitir un reciclaje. Fuera del contrato de PC-02. |
| Riesgo residual | `os.close` puede ser interrumpido (señal) entre la comprobación y el cierre; la candidata registra `close_interrumpido` y propaga la interrupción, pero no reintenta (un reintento ciego podría cerrar un descriptor reciclado). |
