# Inventario estático de recursos — MOTOR_SEP_SDV-SDI_v3

**Fuente inspeccionada íntegramente:** `Proyecto SDV-SDI_SGM/MOTOR_SEP_SDV-SDI_v3.py`, SHA-256 `a0550a01cefb1095a0086824e1accfe1d7909b717ff1804920ae6c24d8d8487e`.

**Naturaleza:** inspección del código; no equivale a ejecución ni demuestra liberación dinámica.

## 1. Recursos dentro de `run_processing`

| Punto real | Recurso | Retención/propietario durante el procesamiento | Cierre o fin de vida visible en el código | Instrumentación propuesta |
|---|---|---|---|---|
| Apertura inicial de `hmix` | `soundfile.SoundFile` de mezcla, lectura/seek | Local `hmix`, lista temporal `opened_pre`, callbacks de reconstrucción | `hmix.close()` en el `finally` principal | Observar `SoundFile.__init__` y `SoundFile.close` por code object; weakref, evento de cierre y lectura de `.closed` |
| Bucle de pares `hvs` / `his` | `soundfile.SoundFile` por cada guía vocal e instrumental | Listas `hvs` / `his`, `opened_pre`, variables de iteración y callbacks que capturan handles relacionados | Cada handle recibe `.close()` en el `finally` principal | Igual que mezcla. Fixture usa un par, por tanto se esperan 2 handles de guía |
| `hrv` / `hri` | Handles de referencias externas opcionales | Variables locales y callbacks SI-SDR | Cierre condicional en `finally` | Excluidos: el escenario no entrega referencias |
| `wv` / `wi` | Handles SoundFile escritores de WAV de salida | Variables locales y writers de `OlaStream` | Cierre condicional en `finally` | Excluidos: `write_wavs=False`; no se crean escritores ni WAVs de salida |
| `opened_pre` | Lista Python con referencias fuertes a handles ya abiertos | Local de `run_processing` hasta que el frame termina | En error de apertura, recorre handles y llama `close()`; la lista deja de ser raíz local al salir de la función | No se observa como objeto independiente; se detectan los handles contenidos mediante weakrefs |
| `FramePlan` | Owner Python; `window`, `win_sq` NumPy; parámetros enteros | Variable local `plan`; cada `OlaStream` también apunta a `plan` | Sin cierre explícito; vida esperada hasta salir `run_processing` y caer sus referencias | Weakref del owner y cadenas base de `window`/`win_sq` |
| `OlaStream` ×2 | Owners Python; `carry_y`, `carry_w` NumPy; referencia `plan`; `writer`; callback | `ola_v`, `ola_i`; callbacks `_on_final_v/i` cierran sobre handles, acumuladores y estado de reconstrucción | `flush()` vacía/reinicia carry; el owner deja de ser local al retornar | Weakref del owner; buffers al init, después de `push` y después de `flush`; sólo metadatos/weakrefs |
| `SisrAccum` ×2 | Owner y seis arrays NumPy por canal (`n`, `se`, `sr`, `see`, `srr`, `ser`) | `sisrd_v`, `sisrd_i`; callbacks de salida usan `update` | Sin `close`; vida esperada hasta formar el resultado y salir la función | Weakref del owner y de los seis arrays |
| `PearsonAccum` ×2; `OnsetAccum` ×2 | Owners y acumuladores escalares Python | Locales `loo_*`, `onset_*` | Sin cierre; fin de vida al salir de la función | Weakref del owner; no se capturan campos escalares |
| `BandAccum` ×2 | Owner y array `energy` NumPy | Locales `band_v`, `band_i` | Sin cierre; `finalize()` incorpora datos escalares/listas al resultado | Weakref del owner y de `energy` |
| `read_span` | Array float64 nuevo `(muestras, canales)` | Local de la comprensión/lista/bucle que lo consume | No aplica; referencia temporal hasta finalizar uso en `stft_span`/callback | Cadena weakref de cada retorno seleccionado |
| `stft_span` | Ventanas, vistas, array contiguo, FFT compleja | Locales temporales y elementos de `Vs`, `Is`, `mix_stft` | No aplica; función/bucle y frame de `run_processing` | Cadena weakref del array retornado; arrays internos no retornados fuera de cobertura |
| `consensus` | Array complejo combinado o copia de guía | `Vc`, `Ic` durante iteración | No aplica; fin de iteración/frame | Cadena weakref del retorno |
| `apply_mask` | Arrays `Xsdv`, `Xsdi` y dict de diagnóstico | Iteración y entradas a `OlaStream.push` | No aplica; fin de iteración/frame | Cadenas weakref de los dos arrays; el dict diagnóstico se excluye |
| `recon`, `coh_*`, contadores/listas/dicts | Contenedores Python y referencias a bloques/callbacks | Variables locales y closures de `_on_final_*` | Fin de vida esperado al salir `run_processing` | Identificados estáticamente; no se capta el grafo arbitrario de closures/dicts |
| `freqs`, `v_shifts`, `i_shifts`, `v_gains`, `i_gains`, spans/FFT/temporales | Arrays/listas de trabajo | Variables locales de la función | Fin de iteración o de `run_processing` | Parcial: los arrays retornados de puntos seleccionados, no todos los temporales internos |

## 2. Rutas de recursos fuera del escenario medido

| Ruta | Evidencia estática | Estado de cobertura del harness |
|---|---|---|
| `probe_file` / `sf.info` | Inspección de encabezado mediante SoundFile; llamada desde validación de `main` | Excluida: el harness instancia `FileInfo` desde parámetros conocidos y llama a `run_processing` directamente |
| `check_degeneration` | `with sf.SoundFile(...)` y lectura por bloques | Excluida: no se ejecuta `main` ni se validan guías con esta auditoría previa |
| `audit_polarity`, `audit_alignment`, `check_geometry`, `measure_guide_quality` | Aperturas con context manager para mezcla/guías | Excluidas: preauditorías de `main` |
| `true_peak_wav` | Reabre WAV de salida con `with sf.SoundFile`; importa `scipy.signal.resample_poly` | Excluida: `write_wavs=False`; SciPy no se invoca |
| `init_tee` / `_TEE_HANDLE` | Handle global de log, abierto desde `main` | Excluido: no se invoca `main` ni `init_tee` |
| `write_reports`, JSON de procedencia, `write_pngs` | Archivos de informe, hashes de entradas/salidas y figura opcional | Excluidos: pertenecen a `main`; el harness sólo escribe su propio `harness_report.json` en su directorio aislado |
| `os.makedirs` y WAVs SDV/SDI | Salidas creadas por `main`/`run_processing` si `write_wavs=True` | No se ejercitan; el harness no habilita escritores ni los borra |

## 3. Handles y bloqueos identificados

La apertura inicial usa una lista `opened_pre` y captura excepciones `Exception`; durante una falla de apertura se intenta cerrar lo abierto. El `try/finally` principal comienza después de crear `OlaStream`, acumuladores, callbacks y otros objetos, de modo que una excepción durante esa preparación queda fuera de ese `finally`. Dentro del `finally`, `ola_v.flush(); ola_i.flush()` antecede a los cierres. Una excepción en un `flush` puede impedir el resto de cierres; los cierres secuenciales tampoco están aislados individualmente.

Estas rutas de error no son inyectadas por este harness. La cobertura de cierre del escenario previsto es sólo la ruta normal completa de tres handles de entrada (mix + una guía vocal + una instrumental), dos veces.

## 4. Búsqueda estática de mappings y temporales

El archivo v3 inspeccionado no contiene llamadas explícitas a `numpy.memmap`, `mmap`, `tempfile`, `unlink`, `rmdir`, `remove` ni `rmtree`. Hay uso de arrays y `numpy.lib.stride_tricks.sliding_window_view`; esto no se interpreta como memmap.

Si una cadena observada revelara inesperadamente `np.memmap`, `mmap.mmap` o un backing de mapping, F-B quedaría `UNKNOWN`. No se forzaría su cierre ni se eliminaría el archivo. La inspección estática de un archivo no excluye recursos creados internamente por dependencias.