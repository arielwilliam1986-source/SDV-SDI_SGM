# Matriz de cobertura F-A/F-B — v3

**Matriz de diseño, no resultado de ejecución.** En esta entrega el harness y el motor están `NOT_EXECUTED`; no hay evidencia dinámica ni PASS.

## Escenario previsto

| Parámetro | Valor |
|---|---:|
| Fuente | WAV PCM16 sintético determinista, no audio real |
| Duración | 1,5 s |
| Frecuencia de muestreo | 44 100 Hz |
| Canales | Estéreo (2) |
| Muestras por canal | 66 150 |
| `n_fft` | 2 048 |
| `hop` | 512 |
| `chunk_frames` | 16 |
| Pares | 1 sintético, `mix = vocal + instrumental` |
| Rama / consenso | `normal` / `magnitudes_first` |
| Repeticiones | 2 llamadas secuenciales en el mismo proceso |
| Escritura de WAVs de salida | Desactivada (`write_wavs=False`) |
| Referencias externas / LOO / PNG | Ninguna / desactivado / no invocado |
| Recolección forzada / cierre forzado | Prohibidos y no usados |

La planificación estática del motor da 132 tramas y 9 chunks para este tamaño, con la fórmula `K = (n_fft//2 + N - 1)//hop + 1`. Si la cobertura dinámica observada difiere de los mínimos previstos, el dictamen no puede ser `PASS_LIMITED`.

## Cobertura instrumentada prevista

| Recurso/punto real | F-A (vida de objeto) | F-B (cadena/propietario/backing) | Cobertura dinámica esperada por corrida | Estado actual |
|---|---|---|---:|---|
| `SoundFile.__init__` — mezcla + vocal + instrumental | Weakref al objeto Python; metadatos de nombre/tipo | Crea la raíz para revisar `closed` y el cierre | 3 inicializaciones | `NOT_EXECUTED` |
| `SoundFile.close` | No sustituido; evento de llamada/retorno | Comprueba retorno y propiedad Python `closed` | 3 retornos con `closed=True` | `NOT_EXECUTED`; recurso nativo `UNKNOWN_NOT_INSPECTED` |
| `FramePlan.__init__` | Weakref del owner | Cadenas `window` y `win_sq` | 1 owner; 2 arrays raíz | `NOT_EXECUTED` |
| `OlaStream.__init__` ×2 | Weakref de cada owner | `carry_y`/`carry_w` iniciales | 2 owners; 4 arrays raíz | `NOT_EXECUTED` |
| `OlaStream.push` / `flush` | Owner observado en los métodos reales | Cadenas de buffers de carry después de cada método | 18 `push`; 2 `flush` | `NOT_EXECUTED` |
| `SisrAccum.__init__` ×2 | Weakref del owner | Seis arrays de acumulación por owner | 2 owners; 12 arrays | `NOT_EXECUTED` |
| `PearsonAccum`, `OnsetAccum` | Weakref del owner | Campos escalares documentados, no una cadena de backing | 2 de cada owner | `NOT_EXECUTED` |
| `BandAccum` | Weakref del owner | Cadena de `energy` | 2 owners; 2 arrays | `NOT_EXECUTED` |
| `read_span` | Weakref de cada retorno | Cadena `ndarray.base` desde cada retorno | ≥27 retornos | `NOT_EXECUTED` |
| `stft_span` | Weakref de cada retorno | Cadena `ndarray.base` desde cada retorno | 27 retornos | `NOT_EXECUTED` |
| `consensus` | Weakref de cada retorno | Cadena `ndarray.base` | 18 retornos | `NOT_EXECUTED` |
| `apply_mask` | Weakrefs de `Xsdv` y `Xsdi` | Cadenas de ambos arrays | 9 llamadas / 18 arrays | `NOT_EXECUTED` |
| `np.memmap`, `mmap`, memoryview u otro base | Weakref si es posible; de lo contrario `UNKNOWN` | Distingue nodo/backing y estado `.closed` si expuesto | No esperado por lectura estática | `NOT_EXECUTED`; nunca se infiere ausencia global |
| Cierre/vida nativa SoundFile, fds, mappings del kernel | Fuera de weakref Python | No se incluye sonda fiable y no intrusiva | Ninguno | `UNKNOWN_NOT_INSPECTED` |

Las cantidades son mínimos y predicciones de cobertura del escenario; no representan eventos medidos. Los callbacks de reconstrucción producen lecturas adicionales a `read_span`; por eso su criterio es un mínimo.

## Reglas de dictamen

| Resultado | Regla operativa prevista |
|---|---|
| `PASS_LIMITED` F-A | Dos retornos normales; precondiciones/cobertura completas; objetos seleccionados admiten weakref y todos estaban muertos después de liberar el resultado en ambas instantáneas. |
| `FAIL` F-A | Una misma firma de captura (label, categoría, tipo, ordinal) continúa viva inmediatamente después de ambas llamadas; el resultado se resumió y borró antes de observar. La firma no afirma identidad del objeto entre llamadas. |
| `UNKNOWN` F-A | Objeto vivo sólo en una fotografía, weakref no disponible, cobertura incompleta, error de instrumentación o comprobación funcional inesperada. |
| `PASS_LIMITED` F-B | Cadenas seleccionadas completas y sin supervivientes, sin mapping inesperado, y tres cierres SoundFile expuestos con `closed=True` en cada corrida. No demuestra liberación nativa de libsndfile. |
| `FAIL` F-B | Firma de backing/owner viva repetidamente o handle SoundFile vivo con `closed=False` en ambas instantáneas, con sondas de esa ruta operativas. |
| `UNKNOWN` F-B | Cadena/base no reconocida, weakref/estado no observable, cierre incompleto, mapping inesperado o supervivencia no repetida. |
| `NOT_EXECUTED` | Entorno/sha/precondición incompatible antes de iniciar procesamiento. |

F-A y F-B nunca se agregan a un PASS global. El campo global del informe está fijado a `UNKNOWN`; una aprobación del motor y el cierre de fases quedan fuera del harness.