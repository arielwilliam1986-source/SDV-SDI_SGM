# Auditoría estática comparativa — Hallazgo F / cinco motores

- **Corte:** 2026-12-05
- **Snapshot de inspección:** `91f0f4a3e06f731603fdce5322d02de26b7fb12e`
- **Modo de auditoría:** solo lectura; análisis de fuentes y documentación. No se ejecutaron motores, harnesses, pruebas, audio ni rutinas de limpieza.
- **Dictamen global:** `UNKNOWN`.

## 1. Resumen ejecutivo

Los cinco motores no presentan una superficie F-A/F-B común por el mero hecho de compartir transformadas STFT y reconstrucción OLA. Sus rutas de archivo y vida de recursos difieren de forma material:

- **Base, Hardened y EVO** contienen un `run_experiment` que concentra el procesamiento, abre mapas NumPy en disco y puede abrir varios pares de escritores SoundFile. Base abre mapas siempre; Hardened y EVO condicionan su creación a `png`/`keep_masks`. Los tres contienen una ruta de éxito que llama a `shutil.rmtree(masks_dir)`. En Hardened y EVO la creación condicionada no evita esa eliminación incondicional, por lo que `keep_masks` no garantiza conservarlos en el cierre normal.
- **v3** separa `main` de `run_processing`. El harness F-A/F-B v3 documentado invoca `run_processing` directamente dos veces, sin pasar por las auditorías previas, el logger/provenance de `main` ni sus rutas de reportes. El motor v3 no contiene `open_memmap` ni `np.load(..., mmap_mode=...)` en su ruta de separación.
- **MQR** tiene `main → run_experiment → _run_core`, crea mapas de escritura en todos los modos que superan `dry_run`, y conserva el directorio de máscaras en la corrida normal. Su `--self-test` es una ruta distinta, con WAVs sintéticos y `TemporaryDirectory`; no es una evidencia F-A/F-B equivalente.

Según la revisión de auditoría comunicada en la conversación, el contenido del reporte de `FA_FB_V3_20261205_03` fue extraído y examinado para entorno, dos pasadas, cobertura, excepciones, cadenas, cierres SoundFile y veredictos F-A/F-B. El JSON original y su SHA-256 no están en el checkout y no se hizo reproducción independiente. Para los otros cuatro motores se conservan los `PASS_LIMITED` reportados y los resúmenes técnicos previamente examinados, pero el checkout no contiene un harness F-A/F-B específico por motor, ni los informes originales y sus hashes. Esa limitación no afirma que no se hayan ejecutado pruebas; deja su ruta exacta como `UNKNOWN`.

Las rutas nativas de libsndfile, descriptores de archivo, mappings del kernel, cadenas completas de propietarios y cierres ante fallo/interrupción no quedan cubiertos por un `PASS_LIMITED` de objetos Python seleccionados. No se promueve ningún resultado a `PASS`; Hallazgo F sigue `UNKNOWN`.

## 2. Alcance, identidad y reglas de evidencia

Se inspeccionaron estáticamente los cinco archivos baseline y la documentación v3 ya versionada. Los hashes siguientes coinciden con los consignados en el índice consolidado de Hallazgo F; son identidad de fuente, no hashes de ejecuciones.

| Motor | Fuente baseline | SHA-256 de fuente | Referencia estática principal |
|---|---|---|---|
| Base | `Proyecto SDV-SDI_SGM/MOTOR_SEP_SDV-SDI.py` | `896d3b32446ad8a8fab95506acc38a5ef60ec828162e88fe097b912b8d1bf9e0` | [`run_experiment`, mapas y handles](https://github.com/arielwilliam1986-source/SDV-SDI_SGM/blob/arena/4da09b39-sdv-sdi-sgm/Proyecto%20SDV-SDI_SGM/MOTOR_SEP_SDV-SDI.py#L1268) |
| v3 | `Proyecto SDV-SDI_SGM/MOTOR_SEP_SDV-SDI_v3.py` | `a0550a01cefb1095a0086824e1accfe1d7909b717ff1804920ae6c24d8d8487e` | [`run_processing`](https://github.com/arielwilliam1986-source/SDV-SDI_SGM/blob/arena/4da09b39-sdv-sdi-sgm/Proyecto%20SDV-SDI_SGM/MOTOR_SEP_SDV-SDI_v3.py#L1349) |
| Hardened v3.1.1 | `Proyecto SDV-SDI_SGM/MOTOR_SEP_SDV-SDI_v3.1.1_Hardened_Final.py` | `5141fb5005656db1f6b2ede6165dbc77e6f74375a77e9db2570e69d8c6409dbd` | [`run_experiment` y mapas condicionales](https://github.com/arielwilliam1986-source/SDV-SDI_SGM/blob/arena/4da09b39-sdv-sdi-sgm/Proyecto%20SDV-SDI_SGM/MOTOR_SEP_SDV-SDI_v3.1.1_Hardened_Final.py#L1270) |
| EVO | `Proyecto SDV-SDI_SGM/MOTOR_SEP_SDV-SDI_EVO.py` | `003e698e187b6d6286c39a4f461e924420544ee4bf59c0b66a72258efc35774f` | [`run_experiment` y rutas de salida](https://github.com/arielwilliam1986-source/SDV-SDI_SGM/blob/arena/4da09b39-sdv-sdi-sgm/Proyecto%20SDV-SDI_SGM/MOTOR_SEP_SDV-SDI_EVO.py#L1370) |
| MQR | `Proyecto SDV-SDI_SGM/sdv_sdi_mqr_engine.py` | `5990ebe41177b62c57290a7b95a4a0408774878a7217341c40ab87d53737a479` | [`run_experiment`](https://github.com/arielwilliam1986-source/SDV-SDI_SGM/blob/arena/4da09b39-sdv-sdi-sgm/Proyecto%20SDV-SDI_SGM/sdv_sdi_mqr_engine.py#L2040) / [`_run_core`](https://github.com/arielwilliam1986-source/SDV-SDI_SGM/blob/arena/4da09b39-sdv-sdi-sgm/Proyecto%20SDV-SDI_SGM/sdv_sdi_mqr_engine.py#L2216) |

**Etiquetas usadas:**

- **Examinado en conversación:** el contenido técnico se revisó en la auditoría, pero no necesariamente está archivado como archivo primario en Git.
- **Reportado:** valor comunicado que se conserva sin reproducir.
- **No localizado en checkout:** describe el material disponible en este árbol; no demuestra inexistencia fuera de él ni que una prueba no ocurriera.
- **`NOT_PERFORMED` / `NOT_VERIFIED` / `UNKNOWN`:** no se convierten en aprobación.

Los tres documentos consolidados aceptados ([matriz](MATRIZ_COMPARATIVA_FA_FB.md), [informe](INFORME_CONSOLIDADO_HALLAZGO_F.md), [índice](INDICE_EVIDENCIAS_HALLAZGO_F.md)) no se modificaron para esta auditoría.

## 3. Evidencia previa y comparabilidad de F-A/F-B

### 3.1 v3 — `FA_FB_V3_20261205_03`

La revisión de auditoría en conversación examinó el contenido del `harness_report.json` y verificó los datos comunicados de entorno, dos pasadas, cobertura, excepciones, cadenas, cierres SoundFile y dictámenes F-A/F-B. Se mantienen los dos veredictos como `PASS_LIMITED`, sin elevarlos a `PASS` global.

- **Contenido de ejecución examinado en conversación:** disponible como antecedente de auditoría.
- **JSON original en este checkout:** no localizado.
- **SHA-256 del JSON original:** no disponible.
- **Reproducción independiente:** `NOT_PERFORMED`.
- **Alcance que describe el harness:** instrumentación observacional de `run_processing` y code objects seleccionados; dos llamadas secuenciales en el mismo proceso, un par fixture sintético, `write_wavs=False`, sin referencias externas, LOO, `main` ni auditorías previas. El diseño documentado especifica PCM16 sintético estéreo, 1,5 s, 44,1 kHz, `n_fft=2048`, `hop=512`, `chunk_frames=16`.
- **F-A:** weakrefs a objetos seleccionados que admiten weakref, tras liberar el dict de retorno en el wrapper; no enumera todas las asignaciones ni el grafo completo.
- **F-B:** sigue cadenas seleccionadas `ndarray.base` y `memoryview.obj`, owners instrumentados y el estado Python de SoundFile (`close()`/`closed`). No inspecciona `/proc/self/fd`, `/proc/self/maps` ni la liberación nativa de libsndfile.

Las cantidades del archivo `HARNESS_F_AB_V3/MATRIZ_COBERTURA_FAB.md` son predicciones/mínimos del escenario de diseño salvo donde el JSON dinámico revisado hubiera consignado cobertura observada. No se trasladan como contadores medidos a este documento, pues el JSON original no está archivado aquí. La revisión del reporte conversacional no equivale a reproducción independiente.

### 3.2 Base, Hardened, EVO y MQR

| Motor | Resultado conservado | Resumen técnico previo | Harness/ruta F-A/F-B original en checkout | Informe y hash de ejecución | Reproducción independiente |
|---|---|---|---|---|---|
| Base | F-A/F-B `PASS_LIMITED` reportado | Examinado previamente; evidencia secundaria | No hay harness F-A/F-B específico versionado para este motor; ruta exacta `UNKNOWN` | No localizados aquí / no disponibles | `NOT_PERFORMED` |
| Hardened | F-A/F-B `PASS_LIMITED` reportado | Examinado previamente; evidencia secundaria | No hay harness F-A/F-B específico versionado para este motor; ruta exacta `UNKNOWN` | No localizados aquí / no disponibles | `NOT_PERFORMED` |
| EVO | F-A/F-B `PASS_LIMITED` reportado | Examinado previamente; evidencia secundaria | No hay harness F-A/F-B específico versionado para este motor; ruta exacta `UNKNOWN` | No localizados aquí / no disponibles | `NOT_PERFORMED` |
| MQR | F-A/F-B `PASS_LIMITED` reportado | Examinado previamente; evidencia secundaria | No hay harness F-A/F-B específico versionado para este motor; ruta exacta `UNKNOWN` | No localizados aquí / no disponibles | `NOT_PERFORMED` |

En el árbol inspeccionado, el único harness F-A/F-B versionado es [`HARNESS_F_AB_V3/harness_f_ab_v3.py`](../HARNESS_F_AB_V3/harness_f_ab_v3.py) y su cobertura documentada es de v3. La existencia del `run_self_test()` de MQR no llena esta brecha: es un autodiagnóstico funcional/e2e distinto, no una sonda F-A/F-B comparable. La falta de los originales limita el archivo y la trazabilidad, no prueba ausencia de ejecución.

## 4. Inventario de owners, arrays y recursos por motor

### 4.1 Estructuras comunes

En los cinco motores, los recursos Python principales aparecen en la ruta de chunking STFT/OLA:

- `FileInfo` y `PairMeta` conservan rutas/metadatos; no son por sí mismos handles abiertos.
- `FramePlan` conserva el plan y arrays de ventana (`window`, `win_sq` o equivalentes).
- `OlaStream` es owner de buffers `carry_y`/`carry_w`, referencias al plan y, según el motor, writer/callback.
- `CandidateRunner` (Base, Hardened, EVO y MQR; no existe en v3) conserva dos OLA, métricas, referencias al plan y opcionalmente dos writers SoundFile. Su constructor abre SDV y SDI secuencialmente; si falla una apertura o la inicialización posterior, no hay un bloque local que cierre explícitamente los writers ya creados antes de propagar el error. Su método `close()` intenta cerrar cada writer por separado y silencia `Exception`, por lo que el código no deja un ledger de cierre satisfactorio. Aunque pone `writer_sdv`/`writer_sdi` en `None`, cada `OlaStream.writer` mantiene su referencia hasta que caen los owners; un wrapper SoundFile ya cerrado puede seguir vivo como objeto Python. v3 abre sus writers `wv`/`wi` dentro del bloque `opened_pre` y tiene otra ruta de cleanup de aperturas parciales.
- Acumuladores de calidad/consenso conservan arrays NumPy o escalares en owners como `SisrAccum`, `PairwiseAccum`, `GlobalMaskAccum`, `BandAccum`, `FreqProfileAccum` y métricas por candidato.
- `read_span` asigna arrays de bloques. `sliding_window_view` crea vistas; `ascontiguousarray`, STFT/FFT, `stack`, máscaras y OLA crean o copian otros buffers. Un `ndarray` visto aislado no revela todos sus owners/backings; la vida de temporales depende también de referencias locales y de las cadenas `.base`. La búsqueda literal en las cinco fuentes no encontró `.base` ni `memoryview`; eso no demuestra que no existan vistas, owners o backings internos.

Ningún motor baseline llama explícitamente a `np.memmap` ni audita `_mmap`, `/proc/self/fd`, `/proc/self/maps`, weakrefs o estado de fd. En las cuatro variantes con máscaras en disco se usa `np.lib.format.open_memmap`; `flush()` y `del mm` no son una sonda del cierre nativo del mapping. Además, en los bucles de flush `for arr in mm.values()`, Python conserva el nombre local `arr` ligado al último mapa; después de `del mm` ese objeto puede seguir referenciado hasta que salga el ámbito de la función (en Hardened/EVO, solo si `write_masks` es verdadero).

### 4.2 Inventario específico

| Motor | Owners/buffers Python más relevantes | `open_memmap` / lectura mmap | Handles y archivos / directorios |
|---|---|---|---|
| **Base** | `FramePlan`, `CandidateRunner`, `OlaStream`, `CandidateMetrics`, acumuladores, `handles`, `runners`, `mm` y `pair_data` por chunk. `OlaStream` posee `carry_y/w`; runners poseen writers cuando se activa escritura. | `open_memmap(mode="w+")` crea máscaras vocal/instrumental por par, mapas de consenso y mapas de confianza/desacuerdo, siempre que se entra al pipeline. Tipo guardado `float32`. `np.load(..., mmap_mode="r")` se usa al generar PNG; no se encontró cierre explícito de `_mmap` ni `del arr` en esa ruta. | `sf.SoundFile` para mix/guías; outputs SDV/SDI por consenso y opcionalmente todos los candidatos; `engine_log.txt`, `analysis.json`, `analysis.txt`, `masks/`, `png/`, subdirectorios de candidatos. Directorio parcial pasa a final/aborted. En éxito se invoca `shutil.rmtree(masks_dir)`. |
| **v3** | `FramePlan`, dos `OlaStream`, acumuladores y arrays por chunk. `opened_pre`, listas `hvs`/`his`, `hmix`, referencias opcionales `hrv/hri`, `wv/wi`; callbacks `_on_final_v/i` cierran sobre estado de reconstrucción/referencias. | No se encontró `open_memmap`, `np.memmap` ni `mmap_mode` en el motor v3. Las ventanas, spans, vistas y FFT son buffers Python/NumPy no persistidos como mapas por esta ruta. | `run_processing` abre entradas y, si `write_wavs`, dos writers SoundFile. `main` crea directorio de salida, `engine_log.txt`, `provenance.json`, `analysis_only.json` o `analysis.json`/`.txt`, y PNG opcional; no hay `rmtree` en el motor inspeccionado. |
| **Hardened v3.1.1** | Owners y acumuladores equivalentes a Base; agrega rutas de validación defensiva. | `open_memmap` solo si `opt.png` o `keep_masks`; `np.load(..., mmap_mode="r")` en PNG, sin cierre explícito de `_mmap` ni `del arr` localizado. Tipo de máscaras `float32`. El cierre normal elimina `masks/` aunque `keep_masks` haya causado su creación. | Los handles, writers, logs, informes y directorios son esencialmente los de Base. El `except Exception` intenta cerrar `hmix` y `handles`, pero no cierra explícitamente `runners`/writers ni mapas; no se aplica en el `except KeyboardInterrupt`. |
| **EVO** | Owners de la familia Base/Hardened; agrega cálculos de alineación por ventana activa, manejo de polaridad/gain y rama `hybrid_asymmetric`, que crea stacks y máscaras adicionales durante el chunk. | Igual patrón condicional de `open_memmap` (`png`/`keep_masks`) y lectura `mmap_mode="r"` para PNG, sin cierre explícito de `_mmap` ni `del arr` localizado; tipo `float32`. También elimina `masks/` en el éxito normal. | Misma clase de SoundFile inputs/writers, logs, reportes y directorios que Hardened. Comparte el cierre de inputs en excepción genérica sin limpieza de mapa/writers; interrupción tiene ruta aparte. |
| **MQR** | `FramePlan`, `CandidateRunner`, `OlaStream`, acumuladores adicionales y contexto `last_span_ctx`; `mm` conserva los memmaps de masks. | Siempre crea mapas `float32` con `open_memmap` en `_run_core`; `np.load(..., mmap_mode="r")` se usa en la ruta PNG sin cierre explícito de `_mmap` ni `del arr` localizado; el loader crea `np.asarray` y devuelve una vista para el plot. Tras `flush`, ejecuta `del mm`, sin invocar explícitamente cierre de cada mapping. El directorio `masks/` se conserva en el directorio final. | Inputs SoundFile se abren en `_run_core`; outputs SDV/SDI en candidatos según modo/flags; `engine_log.txt`, informes JSON/TXT, PNG opcional y `mqr_run_*_partial` renombrado a final/aborted. No se observó `rmtree` en la ruta productiva. `run_self_test` sí usa `TemporaryDirectory` y escritura de WAVs sintéticos. |

En el preflight de v3, `audit_polarity` abre cada guía con `with sf.SoundFile(...)` y elimina `S`, `Sc` y `sig_b` con `del` al terminar cada banda. Conserva otros arrays (`sigs`, espectros `SPEC` y estadísticas) hasta que retorna; es una ruta de `main` que el harness directo a `run_processing` no observa. Ese `del` local no demuestra liberación de workspaces nativos.

## 5. Ciclo de vida y rutas de cierre estáticas

### Base

- La preparación crea directorio parcial/log/mapas y luego `CandidateRunner`; los mapas se abren antes de los handles de audio ([líneas 1363–1435](https://github.com/arielwilliam1986-source/SDV-SDI_SGM/blob/arena/4da09b39-sdv-sdi-sgm/Proyecto%20SDV-SDI_SGM/MOTOR_SEP_SDV-SDI.py#L1363)).
- En éxito, `flush()` de cada OLA precede a cierre de runner; luego se cierran `hmix`/guías, se hace `flush()` de los memmaps y `del mm` ([líneas 1607–1616](https://github.com/arielwilliam1986-source/SDV-SDI_SGM/blob/arena/4da09b39-sdv-sdi-sgm/Proyecto%20SDV-SDI_SGM/MOTOR_SEP_SDV-SDI.py#L1607)). No hay cierre explícito del objeto mapping por separado; el nombre local `arr` del bucle de flush retiene el último mapa hasta salir de `run_experiment`.
- La secuencia es lineal: un error en `OlaStream.flush()`, `hmix.close()` o el cierre de un handle de guía puede saltar pasos posteriores; el cierre de writers dentro de `CandidateRunner.close()` intenta cada writer por separado y silencia excepciones. Los `except` exteriores renombran el directorio y cierran Tee, pero no hacen cierre explícito de handles, writers o memmaps; `KeyboardInterrupt` tampoco tiene `finally` de recursos ([líneas 1656–1688](https://github.com/arielwilliam1986-source/SDV-SDI_SGM/blob/arena/4da09b39-sdv-sdi-sgm/Proyecto%20SDV-SDI_SGM/MOTOR_SEP_SDV-SDI.py#L1656)).
- `analyze_guide_scale` en Base, Hardened y EVO abre el mix con `with`, construye el dict de handles vocal/instrumental y entra al `try/finally` después de crear ambos; si la segunda construcción falla, la primera no queda alcanzada por ese `finally` ([Base](https://github.com/arielwilliam1986-source/SDV-SDI_SGM/blob/arena/4da09b39-sdv-sdi-sgm/Proyecto%20SDV-SDI_SGM/MOTOR_SEP_SDV-SDI.py#L603), [Hardened](https://github.com/arielwilliam1986-source/SDV-SDI_SGM/blob/arena/4da09b39-sdv-sdi-sgm/Proyecto%20SDV-SDI_SGM/MOTOR_SEP_SDV-SDI_v3.1.1_Hardened_Final.py#L603), [EVO](https://github.com/arielwilliam1986-source/SDV-SDI_SGM/blob/arena/4da09b39-sdv-sdi-sgm/Proyecto%20SDV-SDI_SGM/MOTOR_SEP_SDV-SDI_EVO.py#L633)).
- En la ruta normal, `shutil.rmtree(masks_dir)` borra las máscaras antes de renombrar el directorio de corrida. No se ejecutó ese código durante esta auditoría.

### Hardened v3.1.1

- Conserva la ruta de Base, pero condiciona mapas a `png` o `keep_masks`; en éxito llama igualmente a `shutil.rmtree(masks_dir)`, así que el nombre `keep_masks` no refleja el resultado de persistencia de la ruta normal ([creación condicional](https://github.com/arielwilliam1986-source/SDV-SDI_SGM/blob/arena/4da09b39-sdv-sdi-sgm/Proyecto%20SDV-SDI_SGM/MOTOR_SEP_SDV-SDI_v3.1.1_Hardened_Final.py#L1378), [limpieza](https://github.com/arielwilliam1986-source/SDV-SDI_SGM/blob/arena/4da09b39-sdv-sdi-sgm/Proyecto%20SDV-SDI_SGM/MOTOR_SEP_SDV-SDI_v3.1.1_Hardened_Final.py#L1664)). Cuando `write_masks` es verdadero, el `arr` que queda enlazado al último resultado del bucle de flush sigue siendo una referencia local después de `del mm`, hasta salir de la función.
- En `except Exception` intenta cerrar mix y handles abiertos; el bucle completo está dentro de un `try` único: si falla un cierre, los siguientes pueden no intentarse. No incluye writers, `runners` ni memmaps. La ruta `KeyboardInterrupt` no usa esa limpieza adicional ([líneas 1679–1699](https://github.com/arielwilliam1986-source/SDV-SDI_SGM/blob/arena/4da09b39-sdv-sdi-sgm/Proyecto%20SDV-SDI_SGM/MOTOR_SEP_SDV-SDI_v3.1.1_Hardened_Final.py#L1679)).
- `MODE_SINGLE_PAIR` sí se usa en la comprobación de `full_mode`, a diferencia de la referencia `MODE_SINGLE_FILE` no definida en Base.

### EVO

- Mantiene el patrón de mapas condicionales y `rmtree` de Hardened; por tanto comparte las limitaciones de cierres de mapa/writer y de interrupción. Si `write_masks` es verdadero, el `arr` ligado al último mapa en el bucle de flush sigue vivo como variable local después de `del mm`, hasta que retorna `run_experiment`.
- Su `analyze_alignment` abre mix/guía con `with` y escanea una ventana activa de 15 s. Sin embargo, su `except Exception` devuelve `classification="ALIGNED_BY_IDENTITY"`, offsets cero y continúa con el registro; un fallo de inspección no queda marcado como `ERROR` en ese resultado ([líneas 529–625](https://github.com/arielwilliam1986-source/SDV-SDI_SGM/blob/arena/4da09b39-sdv-sdi-sgm/Proyecto%20SDV-SDI_SGM/MOTOR_SEP_SDV-SDI_EVO.py#L529)). Esto afecta la comparabilidad del preflight, no prueba un fallo dinámico.
- Su ruta `hybrid_asymmetric` genera operaciones/arrays adicionales por chunk, pero no agrega un sistema F-A/F-B, fd ni cierre nativo independiente.

### v3

- `run_processing` abre entradas y writers de forma protegida con `opened_pre`; ante `Exception` durante aperturas intenta cerrar todos los handles ya añadidos, uno por uno, y vuelve a lanzar el error ([líneas 1365–1404](https://github.com/arielwilliam1986-source/SDV-SDI_SGM/blob/arena/4da09b39-sdv-sdi-sgm/Proyecto%20SDV-SDI_SGM/MOTOR_SEP_SDV-SDI_v3.py#L1365)). No es cobertura de interrupción durante esa fase: `KeyboardInterrupt` no deriva de `Exception`.
- Owners OLA/callbacks y acumuladores se construyen tras las aperturas pero antes del `try/finally` que envuelve el bucle principal. Un fallo durante esa preparación puede ocurrir antes de que el `finally` proteja los handles.
- El `finally` comienza con `ola_v.flush(); ola_i.flush()` y después hace cierres secuenciales de mix, guías, referencias y writers ([líneas 1516–1528](https://github.com/arielwilliam1986-source/SDV-SDI_SGM/blob/arena/4da09b39-sdv-sdi-sgm/Proyecto%20SDV-SDI_SGM/MOTOR_SEP_SDV-SDI_v3.py#L1516)). Si un `flush`/`close` lanza, no hay guardas individuales que garanticen los cierres siguientes.
- `main` realiza preflight/provenance y `analysis_only` retorna antes de `run_processing`. En las ramas de excepción/interrupción de `run_processing`, `main` retorna sin `close_tee()`; el handle global de log no tiene una clausura explícita en esas ramas ([líneas 2224–2268](https://github.com/arielwilliam1986-source/SDV-SDI_SGM/blob/arena/4da09b39-sdv-sdi-sgm/Proyecto%20SDV-SDI_SGM/MOTOR_SEP_SDV-SDI_v3.py#L2224)). El harness directo no recorre estas rutas de `main`.

### MQR

- `_run_core` crea mapas y candidatos antes de abrir handles de input. Abre `hmix` y todo el dict `handles` antes del `try/finally` que protege el bucle ([líneas 2227–2311](https://github.com/arielwilliam1986-source/SDV-SDI_SGM/blob/arena/4da09b39-sdv-sdi-sgm/Proyecto%20SDV-SDI_SGM/sdv_sdi_mqr_engine.py#L2227)). Si una apertura intermedia falla, el `finally` todavía no está activo. En el preflight `analyze_alignment`, `del mix_chunks, guide_chunks` descarta las listas tras concatenarlas; `mix_mono` y `guide_mono` continúan como arrays locales hasta terminar la auditoría ([líneas 883–894](https://github.com/arielwilliam1986-source/SDV-SDI_SGM/blob/arena/4da09b39-sdv-sdi-sgm/Proyecto%20SDV-SDI_SGM/sdv_sdi_mqr_engine.py#L883)).
- Si el bucle ya comenzó, el `finally` cierra `hmix` y luego cada handle; un fallo en el primer cierre puede saltar los posteriores. Después se flushean los mapas, se ejecuta `del mm` y se cierran los writers de runners. El nombre local `arr` del bucle de flush todavía retiene el último mapa hasta que retorna `_run_core`. Un error en `OlaStream.flush()` permite alcanzar el `finally` de inputs, pero puede impedir luego el flush de mapas y el cierre de writers; un error en el flush de mapas también ocurre antes del cierre explícito de writers ([líneas 2455–2469](https://github.com/arielwilliam1986-source/SDV-SDI_SGM/blob/arena/4da09b39-sdv-sdi-sgm/Proyecto%20SDV-SDI_SGM/sdv_sdi_mqr_engine.py#L2455)).
- El orquestador preserva por rename el directorio parcial como `_aborted` y cierra Tee, pero no tiene un cierre explícito para mapas/writers locales cuando una excepción sale de `_run_core` ([líneas 2185–2213](https://github.com/arielwilliam1986-source/SDV-SDI_SGM/blob/arena/4da09b39-sdv-sdi-sgm/Proyecto%20SDV-SDI_SGM/sdv_sdi_mqr_engine.py#L2185)). Si el bucle ya entró, el `finally` de `_run_core` sí intenta cerrar los handles de entrada, incluso al desenrollarse una interrupción; una falla durante la apertura parcial ocurre antes de ese `finally`.
- `run_self_test()` llama `run_experiment` dentro de `tempfile.TemporaryDirectory()` y escribe WAVs sintéticos ([líneas 3085–3234](https://github.com/arielwilliam1986-source/SDV-SDI_SGM/blob/arena/4da09b39-sdv-sdi-sgm/Proyecto%20SDV-SDI_SGM/sdv_sdi_mqr_engine.py#L3085)); su limpieza automática no se activó ni se inspeccionó dinámicamente en este trabajo.

## 6. Diferencias de ruta: `run_processing`, `run_experiment` y `main`

| Motor | Ruta de procesamiento | Qué agrega `main` que una llamada al core podría saltarse | Diferencia de modo relevante |
|---|---|---|---|
| Base | `main → run_experiment`; no hay `run_processing` separado. | Parseo, carga de manifest/inputs, configuración y despacho. `run_experiment` contiene validación, preflight, logs, mapas, audio y reportes. | Se declara `MODE_SINGLE_PAIR`, pero `main` evalúa incondicionalmente `mode == MODE_SINGLE_FILE` en el recorte de pares, aunque ese nombre no está definido ([`main`](https://github.com/arielwilliam1986-source/SDV-SDI_SGM/blob/arena/4da09b39-sdv-sdi-sgm/Proyecto%20SDV-SDI_SGM/MOTOR_SEP_SDV-SDI.py#L1918)); además `run_experiment` referencia el mismo nombre al formar `full_mode` para modos distintos de full ([línea 1373](https://github.com/arielwilliam1986-source/SDV-SDI_SGM/blob/arena/4da09b39-sdv-sdi-sgm/Proyecto%20SDV-SDI_SGM/MOTOR_SEP_SDV-SDI.py#L1373)). Es una inconsistencia estática con potencial `NameError`; no se ejecutó para confirmar el efecto. El `dry_run` directo de `run_experiment` retorna antes de evaluar `full_mode`, pero no evita la comparación previa de `main`. |
| v3 | `main → preflight → run_processing`; no hay `run_experiment`. | Preflight de archivos, alineación/polaridad/geometría, Tee, directorio, provenance, reportes, PNG y salida CLI. | `analysis_only` retorna tras auditorías y antes del core. `single_pair` recorta pares y luego llama a `run_processing`. El harness F-A/F-B directo cubrió el core, no estas fases. |
| Hardened | `main → run_experiment`; no hay core separado. | Parseo, inputs/manifest y namespace; el propio `run_experiment` ejecuta preflight, procesamiento y outputs. | Usa `MODE_SINGLE_PAIR` de forma coherente. `analysis_only` no es un bypass general del pipeline de `run_experiment`; los WAVs dependen de `full_mode`. |
| EVO | `main → run_experiment`; no hay core separado. | Igual estructura general que Hardened, con validación defensiva y preflight EVO. | `MODE_SINGLE_PAIR` es reconocido. La detección de error del alineador tiene el fallback estático descrito arriba. |
| MQR | `main → run_experiment → _run_core`. | Parseo, self-test opcional, validación, manifest/inputs, preflight, run dir/log, contexto y despacho. | `dry_run` retorna antes de mapas. `analysis_only` sigue hasta `_run_core` y escribe mapas/informes, aunque `full_mode=False` evita WAVs. `single_file` reduce a un par y también queda fuera de `full_mode`; por tanto, su salida de audio difiere del modo full. |

Los nombres similares no acreditan la misma llamada, instrumentación ni camino de recursos. Para comparar, se deben registrar tanto el core utilizado como el nivel de entrada (`main`, `run_experiment`, `run_processing` o `_run_core`) y los flags efectivos.

## 7. Brechas que impiden resolver Hallazgo F

1. **Trazabilidad desigual:** cuatro pares de resultados tienen resumen técnico previo, pero no ruta/harness y artefacto primario archivados por motor. Para v3 existe evidencia de contenido examinada en conversación, pero faltan el JSON original y su hash.
2. **Owners incompletos:** la sonda v3 cubre code objects/weakrefs seleccionados; temporales, ciclos, arrays no retornados, closures no instrumentadas y grafo completo quedan fuera. Para los otros cuatro no hay un inventario dinámico comparable en el checkout.
3. **Mappings de escritura/lectura:** `open_memmap` crea mappings persistentes de escritura en Base, Hardened, EVO y MQR; `np.load(mmap_mode="r")` añade lecturas mapeadas de PNG. No hay medición de `._mmap`, cierres, backing files ni residuo de mapping del kernel.
4. **Recursos nativos:** `SoundFile.closed=True` cubre la propiedad del wrapper Python, no demuestra cierre de libsndfile ni cierre del fd real. NumPy, SciPy/FFT y la ruta opcional de Matplotlib/PNG pueden usar buffers o workspaces nativos que no son visibles en la tabla de weakrefs seleccionada; no se midieron.
5. **Descriptores y kernel:** los motores no miden `/proc/self/fd`, `/proc/self/maps`, números/targets de fd ni variación de mapas. Si la plataforma no permite esas sondas, deben quedar `UNKNOWN_NOT_INSPECTED`.
6. **Errores e interrupciones:** las rutas de constructor parcial, `flush`, close de un writer/handle, memmap, salida de reportes e interrupción no están cubiertas de modo comparable. Un fallo en cierre secuencial puede impedir cierres posteriores.
7. **Preflight frente a core:** el harness v3 omitió `main` y sus auditorías. En Base/Hardened/EVO/MQR el `run_experiment` incluye más rutas que un core de separación mínimo; MQR además divide `_run_core`.
8. **Limpieza automática:** Base/Hardened/EVO tienen `shutil.rmtree(masks_dir)` en el éxito; MQR `--self-test` usa limpieza automática de `TemporaryDirectory`. Estas rutas son incompatibles con la restricción actual de no ejecutar limpieza y no se activaron en esta auditoría.

## 8. Conclusión

La lectura estática muestra que la cobertura F-A/F-B v3 descrita es limitada a un core, un escenario y objetos/backings seleccionados; los otros `PASS_LIMITED` no se pueden alinear a ese mismo contrato desde los artefactos del checkout. Los cuatro motores con mapas de disco introducen rutas de owners y backings que el core v3 no tuvo. Faltan observaciones de fds, mappings del kernel, recursos nativos y rutas de cierre anormales, además de manifiestos primarios y hashes comparables.

Esta auditoría no ejecutó ninguna prueba ni alteró motores o evidencias. No recomienda modificar automáticamente los baselines. **Hallazgo F global: `UNKNOWN`.**