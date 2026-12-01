# AT-01-R4 — Análisis del doble flush y de la atribución del cierre

**Objeto.** AT-01-R3 ejecutaba un `sf_obj.flush()` preventivo y después `sf_obj.close()`, que a su
vez ejecuta otro `flush()` antes de `sf_close()`. Un primer flush correcto no demuestra nada sobre el
segundo, así que un fallo posterior con `_file` vinculado quedaba ambiguo: podía ser el segundo
flush (handle intacto) o el interior de `sf_close` (handle quizá liberado). R3 resolvía la duda de
forma conservadora —no liberar— y dejaba una fuga de ≈ 10.9 KB por handle en esa rama.

Este documento fija: (1) el orden real de etapas, (2) qué puede lanzar cada una, (3) qué deja
observable en `_file`, (4) si el fallo del flush puede distinguirse del fallo de `sf_close`, y
(5) cómo se hace sin modificar soundfile. Clasificación: `DOCUMENTED_FACT`, `EXPERIMENTAL_RESULT`,
`THEORETICAL_DEDUCTION`, `HYPOTHESIS`, `UNKNOWN`.

---

## 1. Orden de etapas en `SoundFile.close()` — `DOCUMENTED_FACT`

Código inspeccionado en ejecución (`logs/09_inspeccion_close_soundfile_py3.11_sf0.12.1.log`,
`logs/09b_inspeccion_close_soundfile_py3.11_sf0.14.0.log`); cuerpo **idéntico** en 0.12.1 y 0.14.0:

```python
def close(self):
    if not self.closed:
        self.flush()                    # (1)
        err = _snd.sf_close(self._file) # (2)
        self._file = None               # (3)
        _error_check(err)               # (4)
```

con

```python
closed = property(lambda self: self._file is None)

def flush(self):
    self._check_if_closed()             # (1a)
    try:
        _snd.sf_write_sync(self._file)  # (1b)
    except AttributeError:
        pass
```

También es `DOCUMENTED_FACT` (`logs/14_instrumentacion_flush.log`) que:

- `SoundFile.__setattr__` sólo intercepta los nombres de meta-datos de texto
  (`if name in _str_types: ... else: object.__setattr__(self, name, value)`), de modo que un
  atributo de instancia puede envolver `flush` sin tocar la clase ni el módulo;
- `__getattr__` sólo resuelve meta-datos y lanza `AttributeError` para cualquier otro nombre, así
  que la resolución normal (instancia → clase) sigue intacta al retirar la envoltura.

## 2. Qué puede lanzar cada etapa

| Etapa | Excepciones posibles | Estado de `_file` al propagarse |
| --- | --- | --- |
| (1a) `_check_if_closed()` | `SoundFileRuntimeError` si ya estaba cerrado | `None` (no entra en la rama) |
| (1b) `_snd.sf_write_sync` | errores del binding (conversión CFFI), fallos inyectados, `BaseException` asíncrona | **vinculado** |
| (2) `_snd.sf_close` | error de conversión del binding (antes de entrar en C), `BaseException` asíncrona; **no devuelve excepción por código de error** | **vinculado** |
| (3) `self._file = None` | no llama a libsndfile (`__setattr__` delega en `object.__setattr__`) | `None` |
| (4) `_error_check(err)` | `LibsndfileError` si `err != 0` | `None` (ya desvinculado) |

`THEORETICAL_DEDUCTION`: por el orden, **toda** excepción de la etapa (1) deja el handle vinculado y
no despachado; toda excepción de la etapa (4) implica `sf_close` despachado. Sólo la etapa (2) es
ambigua: puede haber entrado en C o no.

`DOCUMENTED_FACT` adicional (libsndfile 1.2.0 y 1.2.2, `src/sndfile.c`): `sf_close` devuelve el
resultado de `psf_close`, que **no tiene retornos tempranos** y termina en `free (psf)`. Un código
distinto de 0 no indica “no liberado”; indica error en el cierre (p. ej. `close(2)` del descriptor
interno) y la estructura se libera igualmente.

## 3. Por qué el estado de `_file` no basta

- `_file` **vinculado** no prueba que `sf_close` no se ejecutara: la etapa (2) puede lanzar antes de
  la desvinculación (conversión del binding) o ser interrumpida asíncronamente.
- `_file = None` no prueba liberación: es una asignación de atributo; la liberación la hace
  `sf_close` (etapa 2), y el `None` de la etapa (3) sólo ocurre después de que la llamada retornó.

En R3, el chequeo `_file is None` se usaba sólo como evidencia **negativa** (si es `None`, la etapa 2
ocurrió), lo cual es correcto; el problema era la rama `_file` vinculado, que mezclaba (1) con (2).

## 4. Cómo se distingue el fallo del flush del fallo de `sf_close`

**Método adoptado.** Envolver `flush` **en la instancia** durante el cierre, delegando en el método
real de la clase y retirando la envoltura en `finally`:

```python
flush_target = type(sf_obj).flush
def _flush_recorder():
    native["flush_called"] = True
    try:
        result = flush_target(sf_obj)      # método REAL
    except BaseException as exc:
        native["flush_outcome"] = "exception" if isinstance(exc, Exception) else "base_exception"
        raise
    native["flush_outcome"] = "ok"
    return result
setattr(sf_obj, "flush", _flush_recorder)
```

Evidencia de que el mecanismo es fiable (`EXPERIMENTAL_RESULT`):

- `close()` ejecuta `self.flush()` **exactamente una vez** y la envoltura lo captura: medido en
  0.12.1 y 0.14.0 (`logs/14_instrumentacion_flush.log`), con libsndfile real.
- La envoltura delega en el método real: el objeto queda cerrado normalmente, `_file` sigue la ruta
  documentada y `closed` pasa a `True`.
- Al retirarla, `flush` vuelve a resolverse por clase (`obj.flush.__func__ is SoundFile.flush`) y el
  objeto no conserva residuo.
- No se modifica soundfile: no se altera la clase, ni el módulo, ni `_snd` global.

**Por qué no se instrumenta `_snd.sf_close`.** `_snd` es un global del módulo soundfile: sustituirlo
afecta a todo el proceso y a cualquier otro usuario concurrente, y obligaría a restaurarlo en una
ventana que incluye la llamada. Es más invasivo que un atributo de instancia y además no informa del
flush. Rechazado (`THEORETICAL_DEDUCTION` sobre el alcance del cambio).

**Por qué no se usa `sf_error(handle)` para “ver si el handle sigue vivo”.** Lee memoria de
`SF_PRIVATE`: si el handle ya se liberó, es un uso después de liberación. Rechazado.

**Límites del método.** Si una versión futura llamara `SoundFile.flush(self)` directamente en vez de
`self.flush()`, la envoltura no se activaría: `flush_called` quedaría en `False` y la política cae en
la rama conservadora (no atribuye, no libera). Si no puede instalarse la envoltura (objeto sin
`__dict__`, nombre ocupado), ocurre lo mismo: `instrumentation = "no_disponible"`. Nunca se convierte
un fallo de instrumentación en una confirmación (`HYPOTHESIS` sobre versiones no examinadas;
comportamiento verificado por el código de R4).

## 5. El doble flush: medición y eliminación

`logs/13_conteo_flush_por_cierre.log` (libsndfile real, cierre normal):

| candidata | llamadas a `sf_write_sync` por cierre | `sf_close` | estado |
| --- | --- | --- | --- |
| AT-01-R3 | **2** (preventivo + interno) | 1 | `CLOSED_CONFIRMED` |
| AT-01-R4 | **1** (interno, instrumentado) | 1 | `CLOSED_CONFIRMED` |

`EXPERIMENTAL_RESULT`: el flush preventivo de R3 era un requisito para atribuir el fallo, pero
duplicaba el trabajo y no resolvía el caso del segundo flush. R4 elimina el preventivo y obtiene la
atribución observando el único flush existente.

## 6. El caso que R3 no resolvía, medido

Se hace fallar **el flush interno de `close()`** (`SoundFile.flush` con contador: falla la 2.ª
llamada en R3 —la 1.ª es su preventivo— y la 1.ª en R4), 300 iteraciones por entorno
(`logs/11_leak_h3a.log`, modo `class_flush_fail`):

| candidata | estado | `sf_close` | flush/iter | retención de heap |
| --- | --- | --- | --- | --- |
| AT-01-R3 | 300 × `CLOSE_ATTEMPTED_UNCONFIRMED` | 0 | 2.00 | **10 913.8 / 10 913.1 / 10 913.2 B/iter** |
| AT-01-R4 | 300 × `CLOSED_CONFIRMED` | 300 (1/iter) | 1.00 | **9.0 / 7.9 / 8.4 B/iter** |

(valores para cffi 2.0.0/soundfile 0.12.1, 2.1.0/0.14.0 y 2.1.1/0.12.1 respectivamente.)

`EXPERIMENTAL_RESULT`: el fallo interno del flush ya no deja el handle abandonado ni queda ambiguo.
La razón es estructural: **`flush()` no puede liberar el handle** (para lectura es un no-op:
`sf_write_sync` → `psf_fsync`, que sólo hace `fsync` en escritura o lectura/escritura —
`DOCUMENTED_FACT`), así que un fallo o interrupción del flush implica que el handle sigue siendo del
propietario y liberarlo una vez es seguro.

## 7. Tabla de atribución de AT-01-R4

| Observación | `policy` | `sf_close` ejecutado | Estado |
| --- | --- | --- | --- |
| `close()` retorna | `sf_close_por_soundfile` | 1 (soundfile, rc 0) | `CLOSED_CONFIRMED` |
| `close()` retorna y el flush no se observó | `sf_close_por_soundfile_sin_flush_observado` | 1 (soundfile) | `CLOSED_CONFIRMED` |
| `close()` lanza y el flush observado lanzó | `sf_close_por_propietario_python` (`rc`) / `..._fallido` / `..._interrumpido` | 1 (propietario) | confirmado sólo con `rc == 0` y sin `BaseException` |
| `close()` lanza, flush `ok`, `_file is None` | `sf_close_despachado_por_soundfile_sin_confirmar` | 1 (soundfile, error) | `CLOSE_ATTEMPTED_UNCONFIRMED` |
| `close()` lanza, flush `ok`, `_file` vinculado | `sf_close_no_atribuible_sin_reintento` | 1 (desconocido si liberó) | `CLOSE_ATTEMPTED_UNCONFIRMED` |
| sin instrumentación y `_file` vinculado | `sf_close_no_atribuible_sin_reintento` | 1 (desconocido) | `CLOSE_ATTEMPTED_UNCONFIRMED` |
| `_file is None` antes de intervenir | `handle_ausente_antes_del_cierre` | 0 | `CLOSED_CONFIRMED` |

En ninguna fila se ejecuta `sf_close` dos veces: las ramas son mutuamente excluyentes y la rama
propia sólo se alcanza cuando el flush observado prueba que la etapa (2) no ocurrió.

## 8. Lo que sigue siendo `UNKNOWN`

1. Si `sf_close` lanza tras entrar en C (conversión imposible en el binding instalado; interrupción
   asíncrona posible), no hay forma de saber si liberó: no se reintenta y el handle puede quedar
   retenido. Medido: ≈ 10.9 KB por handle (`close_raise`, `logs/11_leak_h3a.log`), misma cifra en R3
   y R4 porque la rama es la misma y sigue siendo deliberadamente conservadora.
2. El coste de esa rama es por handle, no por byte de audio; no se convierte en fuga progresiva salvo
   que el binding falle repetidamente en el paso de cierre.
3. Versiones de soundfile/libsndfile no examinadas: la atribución depende de que `close()` siga
   llamando `self.flush()` antes de `sf_close` y de que `sf_close` libere siempre. Ambas cosas están
   fijadas por pruebas (`R4-A01..A08`) que fallarían si el orden cambiara.
4. Concurrencia multi-hilo sobre el mismo `SoundFile`: la instrumentación del atributo de instancia
   no es atómica frente a otros hilos. Fuera de alcance (`NOT_RUN`), igual que en R3.
