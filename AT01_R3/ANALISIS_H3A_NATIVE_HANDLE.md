# AT-01-R3 — H3-A: ciclo de vida del handle nativo `SNDFILE*`

**Ámbito.** Un `B2ReopenVerifiedReader` abre el WAV con `sf.SoundFile(fd=fd_r, mode="r", closefd=False)`.
El descriptor es propiedad de Python; el `SNDFILE*` lo es de libsndfile. AT-01-R2 detectó que, si
`soundfile.SoundFile.close()` falla **antes** de despachar `sf_close`, el objeto quedaba con
`_file` apuntando a un `SNDFILE*` vivo y la candidata lo “neutralizaba” con `_file = None`.
Este documento responde a dos preguntas: **¿libera `_file = None` el recurso nativo?** y, si no,
**¿qué política de liberación es segura, verificable e idempotente?**

Clasificación de cada afirmación: `DOCUMENTED_FACT` (código fuente citado), `EXPERIMENTAL_RESULT`
(medición reproducible en este contenedor), `THEORETICAL_DEDUCTION` (consecuencia de hechos
citados), `HYPOTHESIS` (no verificada aquí) o `UNKNOWN`.

---

## 1. Hechos

### 1.1. `SoundFile.close()` del binding instalado — `DOCUMENTED_FACT`

Inspeccionado en tiempo de ejecución (`inspect.getsource`) en los tres entornos
(`logs/09_inspeccion_close_soundfile_py3.11_sf0.12.1.log`, `logs/09b_inspeccion_close_soundfile_py3.11_sf0.14.0.log`).
El cuerpo es **idéntico** en soundfile 0.12.1 y 0.14.0:

```python
def close(self):
    if not self.closed:
        # be sure to flush data to disk before closing the file
        self.flush()
        err = _snd.sf_close(self._file)
        self._file = None
        _error_check(err)
```

De ahí se sigue, sin interpretación:

- `flush()` ocurre **antes** de `sf_close`;
- `self._file = None` ocurre **después** de `sf_close` y **antes** de `_error_check(err)`;
- una excepción de `flush()` deja `_file` vinculado y `sf_close` **sin despachar**;
- un código de error de `sf_close` deja `_file` desvinculado y propaga después;
- `closed` es `self._file is None`, y `__del__` llama a `self.close()` (`DOCUMENTED_FACT`, misma inspección).
  Por tanto `_file = None` **no libera nada**: sólo hace que `closed` sea `True` y que `close()`
  temprano-retorne.

`flush()` es, a su vez, `self._check_if_closed(); try: _snd.sf_write_sync(self._file) except AttributeError: pass`
(`DOCUMENTED_FACT`, inspección del entorno).

### 1.2. `sf_close()` de libsndfile — `DOCUMENTED_FACT`

Fuente upstream consultada para **1.2.0** (`src/sndfile.c`, `src/file_io.c`) y **1.2.2**; `sf_close`,
`psf_close` y `psf_fclose` son idénticos en ambas:

```c
sf_close (SNDFILE *sndfile)
{   SF_PRIVATE *psf ;
    VALIDATE_SNDFILE_AND_ASSIGN_PSF (sndfile, psf, 1) ;
    return psf_close (psf) ;
}
```

```c
psf_close (SF_PRIVATE *psf)
{   int error = 0 ;
    if (psf->codec_close)     { error = psf->codec_close (psf) ; psf->codec_close = NULL ; } ;
    if (psf->container_close)   error = psf->container_close (psf) ;
    error = psf_fclose (psf) ;
    psf_close_rsrc (psf) ;
    free (psf->header.ptr) ; ... free (psf->cart_16k) ;
    free (psf) ;
    return error ;
}
```

- `psf_close` **no tiene retornos tempranos**: `free (psf)` se ejecuta siempre, también cuando el
  códec o el contenedor devuelven error. ⇒ *un solo `sf_close` sobre un handle válido libera la
  estructura, con independencia del código devuelto.*
- `psf_fclose` respeta la propiedad del descriptor: con `virtual_io` o `do_not_close_descriptor`
  sólo pone `filedes = -1` y retorna 0; en otro caso hace `close()` del fd que libsndfile abrió.
  Con `closefd=False` (`sf_open_fd`), libsndfile **no** cierra `fd_r`.
- `psf_fsync` sólo ejecuta `fsync()` si el modo es `SFM_WRITE`/`SFM_RDWR`: en modo lectura
  `sf_write_sync` es un **no-op** (`DOCUMENTED_FACT`). Esto habilita el “pre-flush” de la §3.
- `VALIDATE_SNDFILE_AND_ASSIGN_PSF` retorna **0** cuando el puntero es `NULL`, el descriptor no es
  válido o el `Magick` no coincide, **sin liberar nada** y leyendo memoria del objeto (UB si ya se
  liberó). ⇒ *un segundo `sf_close` sobre un handle liberado puede devolver 0 (éxito aparente)
  tras un uso después de liberación.* Consecuencia de diseño: el código de retorno `0` sólo es
  evidencia de liberación si la llamada es la **primera y única**.

---

## 2. Medición: la fuga existe y la política R3 la elimina

`tests/leak_probe_h3a.py` ejecuta 300 ciclos completos (ancla + B2 + cierre con fallo inyectado)
y mide la retención de heap con `mallinfo2().uordblks`. Log completo: `logs/11_leak_h3a.log`.

| entorno (cffi / soundfile / libsndfile) | modo | R2 `1.3.0-at01r2` | R3 `1.4.0-at01r3` |
| --- | --- | --- | --- |
| 2.0.0 / 0.12.1 / 1.2.0 | `flush_fail` (fallo antes de `sf_close`) | **10 914 B/iter**, `sf_close` 0 veces, 300 × `CLOSE_ATTEMPTED_UNCONFIRMED` | **12.7 B/iter**, `sf_close` 300 veces (1/iter), 300 × `CLOSED_CONFIRMED` |
| 2.1.0 / 0.14.0 / 1.2.2 | `flush_fail` | **10 913 B/iter**, `sf_close` 0 | **9.0 B/iter**, `sf_close` 300, `CLOSED_CONFIRMED` |
| 2.1.1 / 0.12.1 / 1.2.0 | `flush_fail` | **10 914 B/iter**, `sf_close` 0 | **9.7 B/iter**, `sf_close` 300, `CLOSED_CONFIRMED` |
| los tres | `close_raise` (fallo dentro del paso `sf_close`) | 10 914 B/iter | 10 914 B/iter (residual declarado, §4) |

`EXPERIMENTAL_RESULT`: con la vía R2 (`_file = None` + cierre del fd) el heap crece ≈ 10.9 KB por
iteración — consistente con la estructura `SF_PRIVATE` + buffers de decodificación que `free(psf)`
habría liberado — mientras que la vía R3 queda en el ruido de medición (≈ 10 B/iter). El coste de
la fuga no es constante por byte de audio sino **por handle**: es una fuga de recurso nativo, no de
buffer temporal (`THEORETICAL_DEDUCTION` sobre la constancia observada).

La rama `close_raise` se incluye a propósito: mide el coste del **residual aceptado** (§4.1).

---

## 3. Política adoptada (`PROBE_VERSION = "1.4.0-at01r3"`)

### 3.1. Orden de operaciones en `B2ReopenVerifiedReader.close()`

1. Desvincular `sf_obj` y `fd_r` de la instancia (idempotencia: una reentrada o un segundo `close()`
   no puede volver a tocar ni el handle ni el número de descriptor).
2. Delegar la liberación nativa en `_release_native_sndfile(sf_obj, soundfile._snd)`.
3. Cerrar `fd_r` con la verificación de identidad de R2 **después** de liberar el handle, para que
   libsndfile no pueda volver a usar ese número.
4. `CLOSED_CONFIRMED` sólo si `close_pending_exc is None` **y** el descriptor quedó cerrado
   **y** `_native_release_confirmed(native_release)`.

### 3.2. Reglas de `_release_native_sndfile()`

| Estado observado | Acción | `policy` | ¿Confirma liberación? |
| --- | --- | --- | --- |
| `_file is None` antes de intervenir (`SoundFile` ya cerrado) | no se llama a `close()` ni a `sf_close` | `handle_ausente_antes_del_cierre` | sí (por invariante de soundfile; documentado en `inference`) |
| `flush()` previo falla | `snd.sf_close(handle)` **una vez** | `sf_close_por_propietario_python` (rc 0) / `..._fallido` / `..._interrumpido` | sólo con `rc == 0` |
| `flush()` previo OK y `close()` retorna | ninguna llamada extra | `sf_close_por_soundfile` | sí |
| `flush()` previo OK, `close()` lanza, `_file is None` | ninguna llamada extra | `sf_close_despachado_por_soundfile_sin_confirmar` | **no** |
| `flush()` previo OK, `close()` lanza, `_file` sigue siendo el mismo handle | **ninguna** llamada extra (riesgo de doble liberación) | `sf_close_no_atribuible_sin_reintento` | **no** |
| `_file` cambió a otro valor, o no hay acceso a `_snd` | ninguna llamada | `handle_nativo_no_demostrable` | **no** |

Después, en todos los casos, el objeto se neutraliza (`_neutralize_sf_object`) para que
`__del__`/`close()` no vuelvan a entrar en libsndfile sobre un descriptor que vamos a cerrar.
La neutralización **no** se cuenta como liberación.

### 3.3. Por qué el “pre-flush” hace atribuible el fallo

`EXPERIMENTAL_RESULT` + `DOCUMENTED_FACT`: en un `SoundFile` abierto en lectura, `flush()` es un
no-op en libsndfile (`psf_fsync` sólo hace `fsync` en escritura). Ejecutarlo **antes** de
`sf_obj.close()` convierte el fallo en atribuible:

- si el pre-flush falla, el fallo es de una etapa **anterior** a `sf_close` ⇒ liberar nosotros una
  vez es seguro y no cambia el comportamiento de lectura (no hay efecto en el archivo);
- si el pre-flush pasa y `close()` aún falla con `_file` vinculado, el fallo ocurrió **dentro** del
  paso `sf_close` y no es atribuible ⇒ no se reintenta.

Sin esta separación, “`close()` lanzó y `_file` sigue vinculado” mezclaría dos situaciones
opuestas (nada despachado / quizá despachado) y cualquier decisión sería una apuesta. `THEORETICAL_DEDUCTION`.

### 3.4. Cota de seguridad del cierre del descriptor

La liberación nativa va envuelta en `try/except BaseException` dentro de `close()`: si fallara de
forma inesperada, se registra el motivo, se intenta la neutralización y **se cierra igualmente
`fd_r`**, dejando el estado en `CLOSE_ATTEMPTED_UNCONFIRMED`. Caso `H3-A-07`. Esto evita cambiar
una fuga de handle por una fuga de descriptor.

---

## 4. Límites declarados (lo que la política **no** garantiza)

### 4.1. Rama “no atribuible” — `UNKNOWN` acotado

Si `sf_close` levanta una excepción **después** de entrar en libsndfile, el handle puede haber
quedado liberado o no, y no existe en este entorno un observador fiable (ver §5). La candidata
**no reintenta** y deja el cierre sin confirmar. Coste medido del residual: ≈ 10.9 KB por handle
(`logs/11_leak_h3a.log`, modo `close_raise`), es decir, el mismo orden que la fuga de R2 pero
**restringido a un camino que con el binding real no se ha reproducido**: con soundfile 0.12.1 y
0.14.0 inspeccionados, ese camino sólo sería alcanzable por un fallo del propio binding al convertir
argumentos (`UNKNOWN` no observable aquí). Se prefiere una fuga acotada y declarada a una doble
liberación silenciosa: `VALIDATE_SNDFILE_AND_ASSIGN_PSF` puede devolver 0 sobre un handle ya
liberado (§1.2).

### 4.2. Versiones no inspeccionadas — `HYPOTHESIS`

La política se apoya en el orden `flush → sf_close → _file = None → _error_check` verificado en
soundfile 0.12.1 y 0.14.0, y en `psf_close` verificado en libsndfile 1.2.0 y 1.2.2. Otras
combinaciones no se han medido aquí: si alguna versión desvinculara `_file` **antes** de `sf_close`
o liberara el handle sin pasar por `sf_close`, la atribución del §3.3 dejaría de ser válida. Las
pruebas `H3-A-01..07` son el detector: en un entorno nuevo deben ejecutarse antes de confiar en la
política.

### 4.3. Concurrencia — fuera de alcance

La disciplina de propiedad declarada es `ownership_discipline = "EXCLUSIVA_EN_PROCESO_MONOHILO"`.
Un `close()` concurrente desde otro hilo sobre el mismo objeto no está soportado: la idempotencia
se garantiza por la desvinculación de atributos, no por un candado. No se afirma seguridad
multi-hilo. `NOT_RUN`.

### 4.4. Android/Termux — `NOT_RUN`

No se ejecutó nada en Android/Termux ni con libsndfile empaquetado allí. Que la política se comporte
igual depende de que el binding y `psf_close` mantengan el mismo código; no se afirma.

### 4.5. Observación de liberación nativa — `UNKNOWN` en sentido estricto

No hay en la API pública de libsndfile ni de soundfile un contador de handles vivos, y `mallinfo2`
mide el heap del proceso (agregado, con arena de glibc). Por eso:
`sf_obj.closed` **no** se usa como prueba de liberación; la confirmación se apoya en (a) que
soundfile despachó `sf_close` y retornó, o (b) que lo despachamos nosotros con `rc == 0`. La prueba
*microscópica* de que el bloque se liberó es la medición agregada de heap del §2, no una aserción
por objeto.

---

## 5. Evidencia por caso

| Caso | Qué demuestra | Clase de evidencia |
| --- | --- | --- |
| `H3-A-01` | cierre normal: `sf_close` despachado 1 vez por soundfile, handle desvinculado, fd cerrado, `CLOSED_CONFIRMED` | `EXPERIMENTAL_RESULT` (libsndfile real + contador en el binding) |
| `H3-A-02` | fallo antes de `sf_close`: liberación propia única (`rc == 0`), fd cerrado, `CLOSED_CONFIRMED` | `EXPERIMENTAL_RESULT` + `DOCUMENTED_FACT` (§1.1) |
| `H3-A-03` | `sf_close` devuelve error tras liberar: no se repite la llamada; estado no confirmado | `EXPERIMENTAL_RESULT` |
| `H3-A-03b` | `sf_close` levanta sin liberar: un solo intento, sin reintento, estado no confirmado, handle neutralizado | `EXPERIMENTAL_RESULT` (inyección) |
| `H3-A-04` | `__del__` y segundo `close()` tras el cierre no vuelven a entrar en libsndfile | `EXPERIMENTAL_RESULT` |
| `H3-A-05` | cierre hecho primero por soundfile y luego por el propietario: sin doble liberación | `EXPERIMENTAL_RESULT` |
| `H3-A-06` | `CLOSED_CONFIRMED` exige política que demuestre liberación (función pura) | estático |
| `H3-A-07` | un fallo inesperado de la liberación nativa no filtra el descriptor | `EXPERIMENTAL_RESULT` (inyección) |

Nomenclatura de evidencia usada en la suite: `REAL_LIBSNDFILE` (libsndfile real vía soundfile real),
`injección`/`SndSpy` (proxy que **delega** en el binding real salvo la función forzada a fallar),
`ESTÁTICO`. Los fakes no se presentan como evidencia nativa en ningún caso.

## 6. Qué NO se afirma

- Que `_file = None` libere el `SNDFILE*`. Es falso (§1.1, §2).
- Que llamar a `sf_close` dos veces sea inocuo: puede devolver 0 tras un uso después de liberación
  (§1.2).
- Que `CLOSED_CONFIRMED` pruebe, por sí solo y en toda versión, la liberación de memoria nativa:
  prueba que la política ejecutó la liberación y que el descriptor se cerró (§3.2, §4.5).
- Que la candidata esté validada en Android/Termux o en PC-02 completo. No lo está (§4.4).
