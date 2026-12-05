# Análisis de riesgos de instrumentación F-A/F-B

## A. Observación prematura del resultado

**Riesgo heredado:** el harness experimental anterior fotografiaba inmediatamente después del retorno mientras su variable `result` aún mantenía una referencia fuerte.

**Mitigación implementada:** no se envuelve `run_processing` ni se toma la instantánea en el callback del evento de retorno. Una función auxiliar recibe el diccionario, extrae sólo valores escalares de la métrica, ejecuta `del result` y retorna el resumen. La función auxiliar ya terminó cuando se toma la instantánea. El motor también salió de su frame y el harness no guarda el resultado, arrays, handles ni owners en el tracker.

La tabla de objetos conserva únicamente primitivas/strings y `weakref.ref` sin callback. Al leer `.closed`, el observador toma una referencia fuerte local transitoria desde la weakref, lee el atributo y elimina esa variable antes de la siguiente fila. No se retiene el objeto entre instantáneas.

## B. Alcance SoundFile y recursos nativos

El trace hook observa el método real `SoundFile.__init__` y `SoundFile.close`; no instala una subclase. La corrida usa tres handles de entrada por pasada. Se registran por separado vida Python, llamada/retorno de cierre y `.closed`.

El harness no obtiene ni inspecciona de forma fiable el descriptor nativo de libsndfile. No ejecuta `close()` por sí mismo, no cierra a la fuerza, no duplica fd y no consulta `/proc`. Aunque el cierre devuelva y `closed=True`, el estado nativo se informa como `UNKNOWN_NOT_INSPECTED`; no se extrapola una liberación completa.

## C. Intrusión y cambios en el comportamiento observado

- No se aplica monkeypatch, wrapper, proxy o subclase al motor ni a SoundFile.
- `sys.settrace` filtra por identidad de code object y observa llamadas, excepciones y retornos existentes. En frames objetivo desactiva eventos de línea/opcode. Añade coste temporal; no se usa como benchmark.
- El trace hook se activa sólo alrededor de cada llamada síncrona a `run_processing`. Si existe `sys.getprofile()` o `sys.gettrace()` previo, se aborta sin reemplazarlo. Tras la llamada se restaura a `None`.
- El callback registra errores como texto y no propaga errores de su propia captura al motor. Una excepción del motor o un error de cobertura impide un PASS.
- Weakref y lectura de atributos son observaciones en proceso. No demuestran ausencia de referencias fuera del conjunto instrumentado ni recursos del kernel.

## D. Retención y criterio de reproducibilidad

Una observación viva en una sola pasada se conserva como `UNKNOWN`, no como fuga. `FAIL` necesita la misma firma de captura viva inmediatamente después de las dos llamadas, cobertura completa y comprobación funcional limitada. La firma está formada por etiqueta, categoría, tipo y ordinal; las llamadas son del mismo proceso, pero no se afirma que sea el mismo objeto Python entre ambas.

El tracker nunca llama `gc.collect()`, no deshabilita GC y no registra callbacks de GC. No fuerza destrucción, cierres ni liberación de buffers. La duración entre las dos instantáneas es corta y deliberada; una referencia que desaparezca por GC normal no se interpreta como prueba de liberación nativa.

## E. Cadenas base y mappings

Se inspeccionan `ndarray.base`, `memoryview.obj` y, únicamente si aparece una instancia `np.memmap`, el atributo de backing `_mmap` para observación débil/estado disponible. No se cierra mapping alguno. Un tipo de base no reconocido, objeto no weakrefable o mapping inesperado deja F-B en `UNKNOWN`. Que el archivo del motor no use `memmap` no demuestra que ninguna biblioteca lo use.

## F. Señal, ficheros y limpieza

- Sólo se genera una fixture sintética determinista: `mix = vocal + instrumental`, PCM16 estéreo, 1,5 s a 44,1 kHz.
- La generación escribe exclusivamente tres ficheros nuevos y el reporte dentro de `/storage/emulated/0/Download/GitHub Store/lab_sgm/Proyecto SDV-SDI_SGM/Pruebas Diciembre`: el `--run-dir` puede ser esa ruta si no existe o un hijo directo nuevo. Se rechazan otros destinos, rutas no canónicas (`.`/`..` o separadores redundantes), symlinks en cualquier componente, destinos existentes y cualquier ancestro `.git`.
- Se conservan todos los ficheros. No se invocan `unlink`, `rmdir`, `remove`, `rmtree` ni equivalente.
- El motor recibe `write_wavs=False`; no se escriben resultados SDV/SDI. La comprobación funcional usa la métrica interna de reconstrucción del motor y no re-procesa audio.
- Si una creación o corrida falla, el directorio y cualquier artefacto parcial se conservan para auditoría; no se intenta limpieza.

## G. Falsos positivos/negativos y cobertura no observada

Un ciclo Python puede seguir vivo hasta una recolección automática futura; no se fuerza una. Una función interna podría guardar referencias en globals no instrumentados. Arrays temporales internos que no se retornan pueden pasar inadvertidos. La lectura de `.closed` no prueba estados del kernel. Los owners se capturan con campos de buffers explícitos, no se recorre arbitrariamente cada atributo de todos los objetos. La ruta de salida WAV, referencias externas, auditorías de `main`, modos alternativos, errores de apertura, fallos en `flush`, fallo de `close` e interrupciones quedan excluidos.

Por estos límites, `PASS_LIMITED` sólo tiene el significado escrito en la matriz, nunca equivale a “sin fugas”, aprobación de motor, ganador, validación de Android realizada o cierre del hallazgo.