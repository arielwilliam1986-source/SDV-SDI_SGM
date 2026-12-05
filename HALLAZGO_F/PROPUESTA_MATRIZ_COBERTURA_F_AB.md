# Propuesta de matriz común de cobertura F-A/F-B

- **Estado:** diseño futuro; **no ejecutado**.
- **Hallazgo F global:** `UNKNOWN`.
- **Alcance actual:** lectura estática y diseño de verificación. No se autoriza ni se realiza ninguna prueba, ejecución de motor/harness, creación/procesamiento de audio, `gc.collect()` o limpieza.

Esta propuesta acompaña la [auditoría estática comparativa](AUDITORIA_ESTATICA_COMPARATIVA_CINCO_MOTORES.md). No modifica los motores baseline ni reemplaza los tres documentos consolidados aceptados.

## 1. Regla de comparación

`PASS_LIMITED` describe solo la ruta, recursos y sondas que quedaron cubiertos en una ejecución concreta; no es una clase común entre motores por compartir el mismo rótulo.

- v3: contenido de `harness_report.json` de `FA_FB_V3_20261205_03` examinado en conversación de auditoría; JSON original y hash no localizados en este checkout; reproducción independiente `NOT_PERFORMED`.
- Base, Hardened, EVO y MQR: veredictos `PASS_LIMITED` comunicados y resúmenes técnicos previamente examinados; informes originales y hashes no localizados en este checkout; ruta/harness exacto y reproducción independiente `UNKNOWN` / `NOT_PERFORMED`.
- Ninguna de esas brechas significa que la prueba no haya ocurrido. Ningún estado se eleva a `PASS`.

## 2. Matriz común propuesta

Cada ejecución futura tendría que registrar estado por recurso y por ruta; los escenarios de esta tabla son **requisitos de evidencia**, no acciones realizadas.

| ID | Recurso / escenario | F-A: objetos y owners a observar | F-B: backing / recurso externo a observar | Ruta por motor que debe identificarse | Evidencia mínima futura |
|---|---|---|---|---|---|
| C0 | Identidad, entorno y límites del pase | Owner del informe/harness y referencias a resultado | SHA-256 de motor, harness, fixture y reporte; versión Python/NumPy/SoundFile/OS | `main` y core efectivo, con argv/configuración registrados | ID, hora, entorno, commits, hashes, salida completa y schema; no basta un nombre de engine |
| A1 | `FramePlan`, `OlaStream`, `CandidateRunner`, acumuladores y callbacks | Weakrefs donde sea posible; owners explícitos (`plan`, `carry_y/w`, writer, métricas y callbacks); resultado liberado antes de la instantánea | Cadenas `ndarray.base`, `memoryview.obj`, propietarios y buffers seleccionados | v3 `run_processing`; Base/Hardened/EVO `run_experiment`; MQR `_run_core` | Inventario declarado antes del pase, capturas/eventos por pase y lista de objetos no weakrefables/`UNKNOWN` |
| A2 | Temporales STFT/FFT y buffers por chunk | Retorno de `read_span`, ventanas/vistas, STFT/FFT, máscaras y outputs OLA; separar retornos de temporales internos | Cadena completa de views/base reconocida; no inferir owner por el nombre de variable | Core específico más el modo/chunk realmente usado | Cobertura de code objects/funciones, cantidades observadas y límites; las predicciones de la matriz v3 no sustituyen conteos del JSON |
| B1 | Handles SoundFile de entrada (mix y guías) | Wrapper Python, referencias que retienen handles y vida después del retorno | `close()`/`closed` del wrapper **y** fd/nombre de backing cuando el SO lo permita | Preflight más adquisición en el core; probar número de pares declarado | Ledger de cada apertura/cierre y snapshots de descriptores antes, abiertos y después |
| B2 | Referencias externas y callbacks de métricas | Owners `hrv/hri`, callbacks OLA, acumuladores y lecturas de referencia | Fds SoundFile separados de los fds de entrada; cierres incluso si falta una referencia | Solo v3 ofrece estos argumentos explícitos en `run_processing`; en otros motores, marcar `N/A` solo si fuente y modo lo prueban | Diferenciar escenario sin referencias de escenarios con referencias; `N/A` no equivale a `PASS` |
| B3 | Writers SoundFile SDV/SDI y candidatos | Objetos writers y owners (`CandidateRunner`, OLA, closures) | `closed`, fd abierto/cerrado, archivo WAV y posible handle libsndfile | v3 `write_wavs` on/off; Base/Hardened/EVO `full_mode` y `write_all_candidates`; MQR `full_processing` / candidatos | Pase sin WAV y pase con salida se informan separados; fallo en la segunda apertura no puede ocultarse |
| M1 | Maps NumPy de escritura (`open_memmap`, modo `w+`) | Objeto map, referencias en dict `mm`, variable `arr` del bucle de flush, views derivadas y liberación de raíces | `flush`, path `.npy`, fd/map de kernel y persistencia del backing | Base siempre en rutas de procesamiento (no `dry_run`); Hardened/EVO con `png` o `keep_masks`; MQR en todo modo distinto de `dry_run`; v3 `N/A` en el motor inspeccionado | Catálogo por archivo, bytes/shape/dtype, snapshots de mapas/fds y confirmación de que los datos de evidencia no se borraron |
| M2 | Maps de lectura (`np.load(mmap_mode="r")`) | Owner memmap, vista `np.asarray`/slice y referencias retenidas por plotting | Mapping read-only y backing file luego del retorno de PNG | Base/Hardened/EVO/MQR con PNG activado; v3 sin ruta equivalente hallada | Separar maps de lectura y escritura; informar cuando PNG está desactivado como ruta no ejecutada, no como resultado |
| L1 | Tee/logs, manifest, provenance y reportes | Global Tee, `sys.stdout/stderr`, objetos de archivo y stack dueño | Fd de log/report, apertura y cierre por éxito, error e interrupción | `main` de cada motor; direct-core no prueba el logger | `engine_log.txt`, `provenance.json`, `analysis.json/txt` y modo de escritura según motor; preservar archivos |
| D1 | Directorios, temporales y rename | Owners Python de paths/context managers | Creación de `partial`, `final`, `aborted`, `masks/`, `candidates/`, `png/`; conservar ubicación | Base/Hardened/EVO cambian parcial→final/aborted; v3 crea run dir; MQR parcial→final/aborted | Inventario de paths por etapa y SHA de artefactos; **no** ejecutar limpieza bajo la restricción actual |
| X1 | Fallo durante adquisición parcial | Qué owners llegaron a existir antes del error | Qué handles/mapas/writers siguen abiertos inmediatamente después | Forzar una falla en apertura número N dentro de un harness aislado; sin tocar fuentes baseline | Capturas separadas para error de construcción (solo lógica Python) y prueba real con SoundFile/libsndfile |
| X2 | Excepciones en `flush()` y `.close()` | Owners y orden en que se intentan cierres posteriores | Error de cierre, fd/map que permanece y ruta del artefacto parcial | `OlaStream.flush`, writer close, cada input close, `memmap.flush`, `Tee.close` | Evento de fallo, lista de cierres intentados, recursos remanentes y archivo preservado; nunca clasificar como PASS si falta cobertura |
| X3 | Interrupción (`KeyboardInterrupt`) en adquisición/proceso/cierre | Retención por frames/locals/closures al unwind | Fds/maps que permanecen después de retorno/terminación | `main` y core por separado; interrupción en puntos predefinidos | Estado `ABORTED` y registro completo; no se limpia el directorio de evidencia |
| N1 | Recursos nativos de libsndfile/NumPy | Wrapper Python frente a owner/backing nativo | Descriptores y `/proc/self/maps` asociados; recursos no atribuibles o sonda no disponible | Solo en dispositivo/OS autorizado y para cada ruta con SoundFile/map | Evidencia OS pre/durante/post. Si `/proc`/fd no es observable, `UNKNOWN_NOT_INSPECTED`; `closed=True` no demuestra liberación nativa |
| R1 | Core frente al entrypoint | Capturas de recurso mantenidas por preflight, `main`, reportes y callbacks | Fds temporales y outputs creados antes/después del core | Ejecutar/analizar por separado `run_processing`, `run_experiment`, `_run_core` y `main` según el motor | No mezclar una medición del core con cobertura de todo `main`; guardar ruta/flags exactos |

## 3. Adaptación por motor

| Motor | Ruta mínima de core a cubrir | Otra ruta obligatoria para comparabilidad | Mapeos/archivos distintivos | Bloqueo o cautela bajo las restricciones actuales |
|---|---|---|---|---|
| Base | `run_experiment` | `main`, incluyendo modos disponibles; resolver antes el flujo estático `MODE_SINGLE_FILE` vs `MODE_SINGLE_PAIR` en una tarea autorizada, sin modificar baseline por defecto | Maps de escritura siempre en rutas de procesamiento (no `dry_run`); mapas de lectura en PNG; eliminación automática de `masks/` al éxito | Toda ejecución de motor está prohibida ahora. La ruta de éxito llama `shutil.rmtree`; con la prohibición actual de borrado no debe correrse tal cual |
| v3 | `run_processing` | `main`/preflight/provenance/reportes, que el harness actual no recorre | Sin memmap de masks hallado en fuente; writers opcionales con `write_wavs`; referencias opcionales | Harness y audio sintético están prohibidos ahora; ejecución reportada no reproducida |
| Hardened v3.1.1 | `run_experiment` | `main`, opciones `png`, `keep_masks`, `write_all_candidates`, `single_pair` y `analysis_only` por separado | Mapas condicionales y mapa de lectura PNG; limpieza de `masks/` aun con `keep_masks` | Toda ejecución está prohibida; la limpieza automática impide un pase de éxito bajo prohibición actual salvo adaptador externo expresamente aprobado |
| EVO | `run_experiment` | `main`, rama `hybrid_asymmetric` y preflight de alineación que cae a `ALIGNED_BY_IDENTITY` en excepción | Mapas condicionales, PNG y limpieza igual a Hardened; arrays extra de modo híbrido | Toda ejecución está prohibida; comparte el bloqueo por limpieza automática con Hardened; no se ejecuta la ruta de fallback |
| MQR | `_run_core` mediante `run_experiment` | `main`, `analysis_only`, `single_file`, `full_processing` y `--self-test` como escenarios separados; self-test no es F-A/F-B | Maps de escritura siempre fuera de `dry_run`; lectura PNG; conserva `masks/` en outputs normales | Toda ejecución está prohibida; `--self-test` añade WAVs sintéticos y `TemporaryDirectory` con limpieza automática, por lo que no es elegible bajo estas restricciones |

Las variaciones de modo y flags de cada motor no se deben condensar en un solo veredicto: cambian la presencia de writers, mapas, preflight, log, reporte, memmap de solo lectura y rutas de interrupción.

## 4. Reglas de veredicto sugeridas

- **F-A `PASS_LIMITED`:** solo los objetos/owners declarados para ese escenario, con cobertura completa y weakrefs disponibles, no quedan vivos tras el retorno y después de eliminar las referencias fuertes del harness. No usar `gc.collect()`. Si el ciclo de GC o un objeto no weakrefable impide decidir, `UNKNOWN`.
- **F-A `FAIL`:** una captura atribuible permanece viva después de las fronteras de liberación especificadas y vuelve a aparecer en la repetición definida, con su owner/path documentado. Distinguir repetición de firma de identidad del mismo objeto.
- **F-B `PASS_LIMITED`:** cadenas `.base`/`memoryview.obj` seleccionadas completas, backing conocido, cierre de wrapper observado y sondas de sistema operativo y nativas previstas disponibles para el alcance declarado. Aun así, limitar la conclusión a ese motor, modo y artefactos.
- **F-B `UNKNOWN`:** un base/owner no reconocido, fd/map no observable, fallo de instrumentación, callback de excepción, cierre incompleto o recurso nativo no medido. Un `flush()` exitoso y `del mm` no significan cierre observado del mapping.
- **Global `PASS`:** no es criterio de este harness. Hallazgo F no cambia de `UNKNOWN` hasta que la autoridad del proyecto defina un criterio global comparable y se archive evidencia primaria suficiente para las cinco fuentes/rutas.

## 5. Secuencia futura, condicionada a autorización

La siguiente secuencia es una propuesta de trabajo posterior, no una autorización para ejecutarla ahora.

1. **Congelar procedencia:** identificar commit/SHA exacto de cada motor, harness, fixture, configuración y entorno; ligar cada `PASS_LIMITED` a su informe original y hash. Para v3, recuperar de la ubicación autorizada el JSON original de `FA_FB_V3_20261205_03` sin reemplazarlo.
2. **Acordar escenarios:** separar un escenario de lectura/core sin WAVs, uno de escrituras SDV/SDI/candidatos y uno de `main`/preflight/reportes. Mismo fixture sintético determinista si se autoriza, pero no asumir que la misma función existe en todos los motores.
3. **Matriz de objetos:** observar owners y arrays seleccionados tras cada chunk, `flush` y retorno; soltar raíces del harness antes de snapshots. No forzar GC. Marcar `UNKNOWN` cuando la retención no sea atribuible.
4. **Ciclo de archivos:** instantáneas de handles SoundFile de entrada, referencias, salidas y Tee, incluidos fallos al abrir/cerrar en posiciones sucesivas. Usar dobles de prueba solo para evaluar el orden/contrato de cierre en Python; tratarlos como evidencia separada de la prueba con libsndfile real.
5. **Mapas NumPy:** cubrir escritura `open_memmap` y lectura `mmap_mode="r"` separadamente; registrar `.npy`, shape/dtype, flush y el backing del kernel. Retener los archivos de evidencia; no ejecutar cleanup.
6. **Nativo/OS:** en entorno autorizado, registrar descriptors y mappings antes, durante y después (por ejemplo, fuentes de `/proc` si están disponibles), relacionarlos con archivos y handles concretos y clasificar sonda no soportada como `UNKNOWN_NOT_INSPECTED`.
7. **Errores/interrupciones:** inyectar puntos de fallo solo desde un harness externo aprobado y preservar el directorio parcial/aborted. Separar fallos simulados de fallos de bibliotecas reales y no reescribir fuentes baseline.
8. **Comparación final:** entregar ledger por motor/modo/handle/mapping, outputs/hashes, excepciones y sondas disponibles. Solo comparar veredictos si la cobertura, flags, objetos y criterios son realmente equivalentes.

## 6. Qué no puede ejecutarse hoy

Bajo las restricciones vigentes de esta tarea, **ninguna** de las corridas dinámicas anteriores puede reproducirse: no se ejecutan motores, harnesses, pruebas ni audio real/sintético, no se usa `gc.collect()` y no se borra/limpia ningún path.

Además, aunque se levantara solo la prohibición de ejecutar motores, permanecerían incompatibles con la prohibición de limpieza las rutas normales de Base/Hardened/EVO que llaman automáticamente a `shutil.rmtree(masks_dir)`, y la ruta MQR `--self-test` que usa `TemporaryDirectory`. Para una futura prueba sin borrado se requeriría una decisión explícita y un adaptador de harness no destructivo fuera de los fuentes baseline, o una revisión expresa de la política de cleanup. Sin esa decisión, esas rutas quedan bloqueadas; no se modifican baselines en esta tarea.

La observación de libsndfile, descriptores y mappings exige un proceso vivo en una plataforma compatible y, por lo tanto, también queda `NOT_PERFORMED` ahora. Ninguna inferencia estática se sustituye por un resultado de ejecución.

## 7. Resultado

La matriz propone separar F-A/F-B por objeto, backing, ruta y nivel de entrada. Los resultados comunicados siguen `PASS_LIMITED`; la cobertura comparativa y el estado de los recursos que no se midieron permanecen `UNKNOWN`/`NOT_VERIFIED`. **Hallazgo F global: `UNKNOWN`.**