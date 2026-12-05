# Informe técnico — harness F-A/F-B para MOTOR_SEP_SDV-SDI_v3

**Estado:** entregado para auditoría independiente de Cris; **NO APROBADO**.

**Ejecución del motor/harness en esta sesión:** `NOT_EXECUTED`.

**Alcance:** instrumentación observacional limitada a `run_processing` y a los code objects seleccionados del motor baseline v3. La clasificación de excepciones se basa en el resultado/retorno observable; no se especializa ni se exime ningún tipo de excepción por nombre.

## 1. Identidad de la fuente

- Repositorio: `arielwilliam1986-source/SDV-SDI_SGM`.
- Base del informe técnico previo: `b64f15ae8b28e46eef3c024dc62c85fe27c69494`.
- Base exacta de partida para esta corrección de excepciones: `d4129a201a6be610dbb9620ea95b1e1614afe456` (rama `arena/4da09b39-sdv-sdi-sgm`).
- Motor: `Proyecto SDV-SDI_SGM/MOTOR_SEP_SDV-SDI_v3.py`.
- SHA-256 comprobado directamente en esta sesión: `a0550a01cefb1095a0086824e1accfe1d7909b717ff1804920ae6c24d8d8487e`.
- La inspección íntegra del archivo confirmó que es v3.0.0 `Consensus-Complete`. El harness fija este hash y no carga otro motor.
- El reporte del harness usa ahora schema `sdv-sdi-f-ab-v3/3` para incluir `processing_outcome` por pase y eventos diagnósticos de excepción clasificados.
- Referencia experimental no aprobada: `SDV-SDI_SGM_CODERABBIT_LAB`, commit `c8e9a9f5d30a4895e0815ee3cd6996897516683d`. Se revisó como antecedente de riesgos, no se copió como solución.

La identidad del archivo baseline del repositorio no prueba por sí sola que otro ejemplar en Android sea idéntico. El harness vuelve a comprobar el SHA-256 antes de cargarlo.

## 2. Diseño del escenario previsto

El harness genera en un directorio nuevo tres archivos **sintéticos** PCM16 estéreo, duración 1,5 s, 44,1 kHz, por aritmética entera determinista y sin RNG ni fuentes externas. En cada muestra, `mix = vocal + instrumental` antes de codificar PCM16. El único par de guías permite ejercitar la reconstrucción `normal` con consenso `magnitudes_first`.

Todos los artefactos de ejecución se restringen a `/storage/emulated/0/Download/GitHub Store/lab_sgm/Proyecto SDV-SDI_SGM/Pruebas Diciembre`. `--run-dir` debe ser exactamente esa ruta si aún no existe, o un directorio nuevo de un solo nivel dentro de ella (la opción prevista cuando la carpeta de evidencias ya existe). No se admiten otros destinos. El harness exige una ruta absoluta canónica, rechaza `.`/`..`, separadores redundantes y enlaces simbólicos en cualquier componente; también conserva el rechazo de ancestros `.git` y de destinos existentes. El motor se sigue resolviendo exclusivamente desde el checkout bajo `$HOME`.

Se hacen dos llamadas consecutivas y sincrónicas a la función real `run_processing`, con `n_fft=2048`, `hop=512` y `chunk_frames=16`. El proceso permanece vivo durante ambas observaciones. No se invoca `main`, no se ejecutan las auditorías previas de `main`, no se suministran referencias y no se usan LOO.

`write_wavs=False` es intencional: evita escritores y reaperturas de salida, `true_peak_wav`, SciPy y WAVs de salida. El motor aún lee las tres entradas sintéticas y realiza su STFT/OLA normal. La comprobación funcional lee únicamente el resumen de reconstrucción que el propio motor calcula mientras emite SDV+SDI; no vuelve a procesar ni altera la señal.

## 3. Inspección estática del motor y alcance

La ruta medida es `run_processing(opt, mix_info, pairs, ...)`. En ella se crean handles SoundFile para mezcla y guías, el plan de tramas, dos `OlaStream`, acumuladores métricos y buffers/arreglos NumPy. Los callbacks de OLA mantienen referencias a handles y estado durante el procesamiento; por eso la observación se realiza sólo después del retorno de la función.

El texto del motor examinado no contiene uso de `memmap`, `mmap`, `/proc`, `unlink`, `rmdir` ni creación de temporales. Esta conclusión es estática y limitada a este archivo; no describe internals de NumPy, SoundFile/libsndfile ni del sistema operativo.

Se detectaron además riesgos estáticos de cierre que el escenario normal no inyecta: preparación de `OlaStream` y callbacks tras abrir handles pero antes del `try/finally` principal; un fallo en `flush()` puede evitar los cierres siguientes; y un error en un cierre secuencial puede impedir los posteriores. La corrida prevista no fuerza fallos y no valida esas rutas.

El inventario íntegro de recursos y cierres está en `INVENTARIO_RECURSOS.md`; la matriz de cobertura está en `MATRIZ_COBERTURA_FAB.md`.

## 4. F-A — vida de objetos capturados

El trace hook filtra los code objects de `SoundFile.__init__`, `run_processing`, `FramePlan`, `OlaStream`, acumuladores, `read_span`, `stft_span`, `consensus`, `apply_mask`, `OlaStream.push` y `OlaStream.flush`. Cuando el tipo admite weakref, el registro guarda únicamente una referencia débil y metadatos escalares; no mantiene el objeto ni los arrays.

Cada callback `exception` de esos frames agrega un evento `trace_exception` con tipo, mensaje, pase, etiqueta de función, archivo, nombre cualificado, línea e instruction offset. El evento se conserva en `observation.events` y también se expone en `observation.exception_diagnostics`; al observar el retorno se completa su `classification`. El tipo de excepción no se usa como lista blanca.

`run_processing` sólo se clasifica `RETURNED_EXPECTED` si emite un retorno normal cuyo valor es un `dict` con las claves de resultado/reconstrucción que consume el harness. Una o más excepciones en ese frame seguidas por ese retorno se marcan `captured_then_expected_return`: quedan en los eventos y el contador diagnóstico, pero no se agregan a `tracker.errors`. Una excepción que sale del frame, un `dict` incompleto, un tipo de retorno inesperado o una distinción no demostrable dejan un estado no aprobado y bloquean `PASS_LIMITED`.

Para los demás frames instrumentados también se registran todos los callbacks de excepción. Los retornos `ndarray`/tupla se contrastan con su forma esperada; los frames cuyo retorno normal previsto es `None` se contrastan contra el opcode de retorno observado. Si el frame devuelve `None` por desenrollado de excepción o no se puede resolver esa diferencia, el error se conserva y el resultado no puede ser `PASS_LIMITED`. Una excepción que escapa de un helper instrumentado es bloqueante aunque un frame superior la capture; así no se oculta un fallo local. Las excepciones capturadas con retorno esperado en esos helpers quedan como diagnósticos, sin contaminar `tracker.errors`.

La función auxiliar que llama a `run_processing` copia sólo escalares del resultado, ejecuta `del result` y retorna. La instantánea ocurre después de que esa función auxiliar retorna. Por tanto, ni el diccionario devuelto ni la variable temporal `result` del harness siguen vivos durante la observación. No se toma una fotografía prematura en el frame que conserva el resultado.

Una captura viva en una sola observación se clasifica `UNKNOWN`. `FAIL` requiere que una misma firma de captura (etiqueta, categoría, tipo y ordinal) aparezca viva después de ambas corridas, con la instrumentación, cobertura y comprobación funcional completas. La firma repetida demuestra reproducibilidad del patrón, no identidad del mismo objeto entre llamadas. `PASS_LIMITED` sólo informa que las capturas weakrefables seleccionadas estaban muertas en ambas instantáneas.

## 5. F-B — cadenas, owners, handles y límites nativos

Para los retornos y buffers seleccionados, el harness sigue `ndarray.base` y, si aparece, `memoryview.obj`; guarda weakrefs a nodos y no conserva bases fuertes. Registra owners y buffers de `FramePlan`, `OlaStream`, `SisrAccum` y `BandAccum`. Un base no reconocido, un objeto que no admita weakref o un mapping observado impide un `PASS_LIMITED` F-B.

SoundFile se evalúa en columnas separadas:

1. vida del objeto Python mediante weakref;
2. intento/retorno de `close()` observado en el método real;
3. propiedad Python `closed` leída al retornar del cierre y, si el wrapper sigue vivo, durante la instantánea;
4. recurso nativo de libsndfile: `UNKNOWN_NOT_INSPECTED`.

No se inspeccionan descriptores ni `/proc/self/maps` o `/proc/self/fd`. La ausencia de una entrada en esas fuentes no se utiliza como prueba de liberación. `close()` con `closed=True` es evidencia del estado Python expuesto por SoundFile, no demuestra la liberación completa de todo recurso nativo.

`PASS_LIMITED` F-B sólo abarcaría las cadenas capturadas sin supervivientes y tres retornos de cierre SoundFile con `closed=True` por corrida. Cualquier callback de excepción dentro de `SoundFile.close` impide completar la condición F-B, aunque el método retorne después; los recursos nativos, descriptores y mappings del kernel siguen fuera de la conclusión.

## 6. Observación no intrusiva y limitaciones

No hay monkeypatch, subclase, proxy ni wrapper de funciones/clases del motor. `sys.settrace` filtra code objects y observa llamadas, excepciones y retornos reales sin sustituir argumentos o resultados; para frames objetivo desactiva eventos de línea y opcode. El trace hook sólo se activa alrededor de cada llamada síncrona y se restaura a `None`; si existe un profiler o tracer previo, el harness se detiene sin reemplazarlo.

El trace hook puede alterar tiempos y añade trabajo a llamadas Python. La instrumentación no es una ejecución sin observación ni un benchmark. El acceso a weakrefs y atributos añade lecturas transitorias; la referencia fuerte temporal usada para leer el estado se descarta antes de continuar. El harness no llama a `gc.collect()`, no deshabilita GC y no fuerza cierres.

La cobertura excluye arrays temporales que no son retornados por los puntos instrumentados, el grafo completo de referencias, todos los recursos internos de bibliotecas, excepciones en funciones no instrumentadas y todas las rutas de interrupción, modo `write_wavs=True`, `true_peak_wav`, `main` y sus auditorías. Un error del trace hook/clasificador/cobertura, una excepción escapada, retorno inesperado o incompleto, incompatibilidad de entorno o discrepancia funcional mantiene `UNKNOWN`/`NOT_EXECUTED`; no se convierte en `PASS`.

## 7. Condiciones de ejecución y estado real

El harness exige Android API 36, prefijo Termux, aarch64, CPython 3.14.6, NumPy 2.5.4 y SoundFile 0.14.0. El nivel de API se consulta invocando el ejecutable del sistema mediante `subprocess.run(["/system/bin/getprop", "ro.build.version.sdk"], shell=False, capture_output=True, timeout=5.0)`; no se resuelve `getprop` mediante `PATH` ni se usa `sys.getandroidapilevel()` como alternativa. Sólo acepta salida no vacía compuesta por dígitos ASCII cuyo entero sea positivo, y exige código de salida cero. Si `getprop` falla, expira o devuelve salida vacía, no numérica, no ASCII o cero, `android_api_level` queda `null`, se registra `android_api_probe_error` y `android_api_36`/`target_environment_match` no pueden ser verdaderos. La comparación válida se mantiene contra `EXPECTED_RUNTIME["android_api"]` (36). Si cualquier requisito falla, el reporte es `NOT_EXECUTED` y no comienza el procesamiento. No requiere SciPy porque se omite `true_peak_wav`.

El reporte previo de dos llamadas en Android 16/API 36 con `StopIteration` y retorno normal se mantiene como antecedente informado por el usuario, no verificado ni reproducido en esta sesión.

**Esta sesión no ejecutó** el harness, el motor, `getprop` en Android, ni una prueba de audio en PC, Android o Termux. Tampoco generó WAVs de prueba durante el desarrollo. Sí ejecutó únicamente las trece pruebas aisladas de `HARNESS_F_AB_V3/tests/test_exception_classification.py`, con funciones, clases, arrays y SoundFile falsos; no importan el motor, NumPy ni SoundFile reales y no leen ni procesan audio. Cubren excepción capturada/escapada en `run_processing` y helpers, retorno inesperado/incompleto, error de instrumentación, persistencia JSON y `global_engine_status == "UNKNOWN"`; una prueba verifica que una excepción capturada por el `close()` falso quede clasificada como diagnóstico y aun así impida `PASS_LIMITED` F-B. La generación de WAVs sintéticos ocurre sólo si el harness se ejecuta posteriormente bajo autorización, después de la auditoría de Cris y la decisión de Will. La ruta de consulta y sus casos de fallo se revisaron estáticamente; la detección efectiva de API 36 en el dispositivo continúa `NO_VERIFICADO`.

Los estados F-A y F-B permanecen separados. `global_engine_status` siempre es `UNKNOWN`; el harness no produce una aprobación global ni cierra una fase.
