# ANALISIS_H1_CFFI.md

**Misión:** AT-01-R2 — consolidación correctiva de PC-02 H2
**Artefacto analizado:** fuente congelada `herramientas/fase0_termux_6g1/sonda_pc02_soundfile_io.py`
@ `cc120f96d25663864a938cf848d0596d1ab797c5` (SHA-256 `428f43e6…081f`, git blob `6a07bdbc…8618`)
**Candidata derivada:** `AT01_R2/candidata/sonda_pc02_soundfile_io_at01r2.py` (`1.3.0-at01r2`)
**Fecha:** 2026-11-28 (UTC) · **Entorno de ensayo:** contenedor Linux x86_64, Python 3.11.2, numpy 2.3.5,
soundfile 0.12.1/0.14.0, libsndfile 1.2.0/1.2.2, cffi 2.0.0 / 2.1.0 / 2.1.1 (ver `logs/01…03`).

> Clasificación de evidencia usada en todo el documento:
> `DOCUMENTED_FACT` · `EXPERIMENTAL_RESULT` · `THEORETICAL_DEDUCTION` · `HYPOTHESIS` · `UNKNOWN`.

---

## 1. Hallazgo reportado (evidencia externa)

| Fuente | Formulación |
| --- | --- |
| HyperAI (H1) | «error al construir la declaración CFFI de `SF_VIRTUAL_IO` en los entornos probados»: `ffi.callback("sf_count_t(const void *, sf_count_t, void *)")` es rechazado con `expected ')'` (cffi 2.0.0/Linux y cffi 2.1.0/Android 16) y la vista B1 queda inoperante (`FAIL/open`). |
| Antigravity | No reporta H1 (su contenedor no tenía `cffi`/`soundfile`): el caso nativo quedó `NOT_RUN`. |

El defecto se reproducía **sólo** al usar `soundfile._ffi` (es decir, el `FFI` real de la atadura) y **no** en un
`cffi.FFI()` recién creado. Esa asimetría es la clave del diagnóstico y no fue explicada en los informes previos.

---

## 2. Método (experimento controlado, sin ejecutar la sonda)

`tests/h1_matrix_probe.py` construye, para seis declaraciones candidatas, dos matrices independientes:

1. **Modo ABI**: `ffi = cffi.FFI()` + `cdef("typedef long long sf_count_t;")` → `ffi.callback(cdecl, fn)`.
2. **Modo API**: el mismo `ffi.callback(cdecl, fn)` sobre `soundfile._ffi`
   (que es `_cffi_backend.FFI('_soundfile', …)`, un módulo compilado generado en `_soundfile.py`).

Se ejecuta en tres combinaciones reales (logs `01`, `02`, `03`):

| Log | Python | cffi | soundfile | libsndfile |
| --- | --- | --- | --- | --- |
| `01_matriz_cffi_2.0.0_soundfile_0.12.1.log` | 3.11.2 | 2.0.0 | 0.12.1 | 1.2.0 |
| `02_matriz_cffi_2.1.0_soundfile_0.14.0.log` | 3.11.2 | 2.1.0 | 0.14.0 | 1.2.2 |
| `03_matriz_cffi_2.1.1_soundfile_0.12.1.log` | 3.11.2 | 2.1.1 | 0.12.1 | 1.2.0 |

No se abrió audio real, no se llamó a `main()`, no se tocó Termux ni `/storage/emulated/0`.

---

## 3. Resultado experimental

`EXPERIMENTAL_RESULT` — idéntico en las tres combinaciones (cffi 2.0.0, 2.1.0 y 2.1.1):

| Declaración | Modo ABI (`cffi.FFI()`) | Modo API (`soundfile._ffi`) |
| --- | --- | --- |
| `sf_count_t(void *)` | acepta | acepta |
| `sf_count_t(void const *)` | acepta | **acepta** |
| `sf_count_t(const void *)` | acepta | **RECHAZA** `error: expected ')'` |
| `sf_count_t(void *, sf_count_t, void *)` | acepta | acepta |
| `sf_count_t(void const *, sf_count_t, void *)` | acepta | **acepta** |
| `sf_count_t(const void *, sf_count_t, void *)` (forma del código congelado) | acepta | **RECHAZA** `error: expected ')'` |

Observaciones adicionales medidas:

- El rechazo apunta al token siguiente a `const` (caret bajo `void`), no a los tipos ni a `sf_count_t`.
- El mensaje del modo API (`error: expected ')'`) difiere del modo ABI (`error: expected ')'` con prefijo
  `error:`), señal de que **son parsers distintos**.
- `ffi.typeof()` demuestra que cffi **descarta el `const` sobre `void`** en su modelo de tipos: tanto
  `void *` como `void const *` producen `<ctype 'int64_t(*)(void *, int64_t, void *)'>`.
- Los typedefs de la atadura son:
  `sf_vio_get_filelen = int64_t(*)(void *)`, `sf_vio_seek = int64_t(*)(int64_t, int, void *)`,
  `sf_vio_read = int64_t(*)(void *, int64_t, void *)`, **`sf_vio_write = int64_t(*)(void *, int64_t, void *)`**,
  `sf_vio_tell = int64_t(*)(void *)`. Es decir: **la propia atadura ya perdió el `const`** al generar el módulo.

`EXPERIMENTAL_RESULT` — el defecto **no es una regresión de versión**: cffi 2.0.0, 2.1.0 y 2.1.1 fallan igual en
modo API y aceptan igual en modo ABI. Actualizar cffi no corrige el defecto.

---

## 4. Dictamen

### 4.1 Causa real

**`EXPERIMENTAL_RESULT` + `THEORETICAL_DEDUCTION`:** el error no está en la sintaxis C de la declaración (es C
válido y libsndfile lo declara así), ni en la ausencia de typedefs, ni en un desajuste de tipos de retorno o de
argumentos. Está en el **parser de tipos en tiempo de ejecución del `FFI` en modo API** que expone soundfile:
ese parser no admite la forma **prefija** `const <tipo base> *` dentro del cdecl que recibe `ffi.callback()`,
mientras que el parser del `FFI` en modo ABI sí la admite. La forma **postfija** `void const *` es aceptada por
ambos.

`THEORETICAL_DEDUCTION`: la causa plausible es que el modo API resuelve el cdecl contra la tabla de tipos
precompilada (`_typenames`, `_types`) y aplica una gramática reducida para tipos nuevos, donde `const` sólo se
reconoce en posición postfija del declarador. `UNKNOWN`: el punto exacto del código C de cffi responsable; no se
dispone del árbol fuente de `_cffi_backend` en este contenedor y **no se afirma**.

### 4.2 Firmas reales exigidas por `SF_VIRTUAL_IO`

`DOCUMENTED_FACT` (contrato público de libsndfile, `sndfile.h`):

```c
typedef struct {
    sf_count_t (*get_filelen)(void *user_data);
    sf_count_t (*seek) (sf_count_t offset, int whence, void *user_data);
    sf_count_t (*read) (void *ptr, sf_count_t count, void *user_data);
    sf_count_t (*write)(const void *ptr, sf_count_t count, void *user_data);
    sf_count_t (*tell) (void *user_data);
} SF_VIRTUAL_IO;
```

- El único parámetro con `const` es el buffer de **escritura**.
- El `const` califica al *pointee*; **no cambia la representación ni la convención de llamada**. La firma del
  callback es ABI-compatible con o sin `const` (`DOCUMENTED_FACT` de C: la calificación `const` de un parámetro
  por puntero no forma parte del tipo de la función a efectos de compatibilidad de llamada; el compilador puede
  avisar, no cambia el ABI).
- Retorno y argumentos del código congelado (`sf_count_t` frente a los `void *`, `sf_count_t`, `void *` reales)
  **coinciden** con el contrato: el defecto no era de tipos, era de parser.

### 4.3 ¿Se puede simplemente sustituir `const void *` por `void *`?

No de forma automática, y la candidata **no lo hace como primera opción**. Razonamiento:

1. `EXPERIMENTAL_RESULT`: la atadura de soundfile **ya eliminó** el `const` (`sf_vio_write` es
   `int64_t(*)(void *, int64_t, void *)`). Por tanto, escribir `const` en la declaración *en línea* no añade
   const-correctness real en tiempo de ejecución: cffi lo descarta de todos modos.
2. La const-correctness relevante se preserva en dos planos verificables:
   - **Contrato documentado**: el comentario del callback en la candidata reproduce la firma de `sndfile.h` y
     explica por qué la forma prefija no es utilizable con el `FFI` de soundfile.
   - **Comportamiento**: el callback `write` **nunca desreferencia ni escribe** el puntero. Sólo registra la
     violación `EPERM` y devuelve `0`. Se verifica estáticamente (test `R2-H1-05`: el cuerpo no contiene
     `ffi.buffer`, ni indexación de `_ptr`, ni `ctypes`) y dinámicamente (en `SFM_READ` libsndfile no invoca
     `write`: `vstate.violation is None` tras una lectura completa, test `R2-H1-04`).
3. Por eso la candidata **prefiere** no escribir ninguna firma en línea: usa el typedef `sf_vio_*` de la propia
   atadura, que es exactamente el tipo que la estructura `SF_VIRTUAL_IO` espera (elimina toda ambigüedad y
   funciona en modo API y ABI). Sólo si el typedef no existiera cae a `void const *` (conserva el `const` en el
   texto) y, como último recurso documentado, a `void *`.

---

## 5. Corrección implementada en la candidata

### 5.1 Resolución explícita y registrada de firmas

```python
VIO_ROLE_CANDIDATES = (
    ("get_filelen", ("sf_vio_get_filelen", "sf_count_t(void *)")),
    ("seek",        ("sf_vio_seek", "sf_count_t(sf_count_t, int, void *)")),
    ("read",        ("sf_vio_read", "sf_count_t(void *, sf_count_t, void *)")),
    ("write",       ("sf_vio_write",
                     "sf_count_t(void const *, sf_count_t, void *)",
                     "sf_count_t(void *, sf_count_t, void *)")),
    ("tell",        ("sf_vio_tell", "sf_count_t(void *)")),
)
```

- `_resolve_vio_cdecls(ffi)` prueba cada candidata **antes** de usarla y devuelve
  `(firmas_resueltas, intentos)`; cada intento registra `role`, `cdecl`, `accepted` y el `error` textual.
- Si un rol no tiene ninguna forma aceptada → `DeclaracionCFFIVirtualIOFallida6G1` con la lista de intentos.
  El evaluador B1 la registra como `FAIL/open` (test `R2-H1-06`); **nunca** `PASS`.
- El lector expone `vio_signature` (firma elegida por rol) y `vio_signature_attempts` (evidencia de lo probado).
- La construcción de la estructura se protege aparte: si `ffi.new("SF_VIRTUAL_IO *", {...})` no acepta la firma,
  se levanta la misma excepción con el detalle del fallo de asignación.

### 5.2 Semántica conservada (verificada)

| Propiedad | Cómo se conserva | Evidencia |
| --- | --- | --- |
| Lecturas parciales | `_cb_read` sigue troceando en `max_pread_slice` y contando `partial_loop_iterations` | `R2-H1-04`, `R2-X-04` (fase `read` = `OK`, `partial_read_reassembly_exercised`) |
| EOF correcto | `req <= 0 or pos >= locked_size` → `0`; `sf_readf_double` devuelve 0 frames al final | `R2-X-04` (fase `eof_handling` = `OK`) |
| Detección de truncamiento | `_cb_read` registra `TRUNCATED_BEFORE_LOCKED_SIZE` y se convierte en `LecturaVirtualFallida6G1` **después** de volver de C | `R2-H2-10` |
| Validación de posiciones/tamaños | `seek` valida `whence` y rango `[0, locked_size]`; violaciones registradas, no excepciones a través de C | `R2-H2-10`, `R2-X-04` |
| Ausencia de escrituras | `_cb_write` devuelve `0` sin tocar memoria | `R2-H1-05`, `R2-H1-04` |
| Errores del callback seguros | `except BaseException` **dentro** del callback, con centinela; re-lanzado fuera de C | `ANALISIS_H2_EXCEPTIONS.md` |

### 5.3 Cambio de comportamiento observable (deliberado)

Antes: B1 no podía abrir con `soundfile` real en ninguna plataforma probada.
Ahora: B1 abre, lee y compara **bit a bit** contra una referencia independiente con libsndfile 1.2.0 y 1.2.2
(`R2-H1-04`, `R2-X-04`, `logs/05_linea_base_candidata.log`: `max_abs_diff = 0.0`).

---

## 6. Riesgos y límites que permanecen

| Clase | Contenido |
| --- | --- |
| `EXPERIMENTAL_RESULT` | Medido en x86_64/glibc con libsndfile 1.2.0 y 1.2.2 empaquetados en el wheel de soundfile. |
| `UNKNOWN` | Comportamiento en **Android 16 / aarch64 / Termux** con el libsndfile del sistema (`1.2.2`) y cffi 2.1.0: no ejecutado, no medido. |
| `THEORETICAL_DEDUCTION` | Si una versión futura de soundfile dejara de exponer `sf_vio_*`, la candidata caería a `void const *` (soportado por ambos parsers medidos) y seguiría funcionando. |
| `HYPOTHESIS` | Otras ataduras (p. ej. `soundfile` compilado contra libsndfile con API extendida) podrían exponer `SF_VIRTUAL_IO` sin typedefs; no probado. |
| Riesgo residual | La firma elegida se registra, pero **no se valida contra `sndfile.h` en tiempo de ejecución** (no hay cabeceras en el objetivo). La validación es la asignación a la estructura del `FFI` + lectura real correcta. |

---

## 7. Qué evidencia adicional pediría a HyperAI

1. Ejecutar **la suite de la candidata** en Android 16/aarch64 (Termux, cffi 2.1.0, soundfile 0.14.0, libsndfile
   1.2.2) y adjuntar `RESULTADOS.json` + log completo.
2. Repetir la matriz `tests/h1_matrix_probe.py` en el dispositivo: confirma si el parser en modo API se comporta
   igual en aarch64 y en Python 3.14.6.
3. Reportar `soundfile._ffi.typeof("sf_vio_write")` en el dispositivo: verifica si el typedef existe y si el
   `const` fue descartado también allí.
4. Medir `pread` sobre `/storage/emulated/0` (FUSE) con el `max_pread_slice` del lector: es el único punto donde
   el comportamiento del kernel podría diferir del medido aquí.
