# Auditoría estática comparativa corregida — Hallazgo F / cinco motores baseline

- **Destinatario:** Arena.ai; **dirección técnica y auditoría:** Cris; **autoridad final:** usuario.
- **Commit de referencia para fuentes:** `e406f57647d0f6bd1000468ba949ca7ce27269c6`.
- **Corte:** 2026-12-05.
- **Fuente de evidencia:** blobs Git del commit indicado, leídos estáticamente; no se usó la fuente del checkout como sustituto.
- **Pruebas, motores, harnesses o audio en esta corrección:** ninguno ejecutado.
- **Estado global de Hallazgo F:** `UNKNOWN`; no se declara cerrado ni aprobado.

Esta es una corrección documental de la auditoría existente, no una nueva auditoría dinámica. Para la matriz extensa de objetos, propietarios, rutas y estados estáticos, ver [Matriz formal F-A/F-B](PROPUESTA_MATRIZ_COBERTURA_F_AB.md). Los resultados dinámicos históricos —incluidos los siete informes JSON y sus hashes consignados— permanecen en la [matriz histórica de resultados](MATRIZ_COMPARATIVA_FA_FB.md), el [informe consolidado](INFORME_CONSOLIDADO_HALLAZGO_F.md) y el [índice](INDICE_EVIDENCIAS_HALLAZGO_F.md); no se recalcularon ni cambiaron.

## 1. Definición histórica y alcance de la corrección

Se conserva literalmente la definición histórica de Hallazgo F:

- **F-A:** liberación de objetos instrumentados.
- **F-B:** liberación de cadenas de recursos capturadas.

Las etiquetas F-A1–F-A3 y F-B1–F-B3 que se usan aquí son **subcategorías para ordenar evidencia**, no definiciones nuevas ni equivalencias automáticas:

| Subcategoría | Lectura de esta auditoría |
|---|---|
| F-A1 | Objetos Python, propietarios y referencias. Evidencia directa de owners/aliases para F-A. |
| F-A2 | Lectores, writers y objetos de archivo. Estado de objetos/wrappers para F-A; solo evidencia parcial de F-B si se liga a backing/ruta. |
| F-A3 | Buffers, arrays, memmaps y referencias de memoria. Vida de objetos/buffers para F-A; la cadena al backing requiere evidencia separada para F-B. |
| F-B1 | Cadena de recurso desde el objeto Python hasta su recurso subyacente. Evidencia primaria de F-B. |
| F-B2 | Descriptores, mappings y recursos nativos. Evidencia primaria de F-B; no se infiere de un método Python. |
| F-B3 | Rutas normal, excepción, interrupción y persistencia asociada. Afecta F-A y F-B; cada ruta se evalúa separadamente. |

La matriz mantiene `COVERED`, `PARTIAL`, `NOT_COVERED`, `UNKNOWN` y `NOT_APPLICABLE` como estados distintos. `COVERED` solo significa que la ruta de liberación está visible estáticamente para el alcance definido; **no** significa prueba dinámica. `NOT_APPLICABLE` se reserva para un recurso que no se adquiere en el flujo inspeccionado. La ausencia de memmaps de escritura en v3 es `NOT_APPLICABLE`, no `COVERED`.

## 2. Identidad de las fuentes

Los SHA-256 corresponden a los blobs fuente del commit `e406f57647d0f6bd1000468ba949ca7ce27269c6` y se conservan de la auditoría anterior.

| Motor | Fuente | SHA-256 |
|---|---|---|
| Base | `Proyecto SDV-SDI_SGM/MOTOR_SEP_SDV-SDI.py` | `896d3b32446ad8a8fab95506acc38a5ef60ec828162e88fe097b912b8d1bf9e0` |
| Hardened v3.1.1 | `Proyecto SDV-SDI_SGM/MOTOR_SEP_SDV-SDI_v3.1.1_Hardened_Final.py` | `5141fb5005656db1f6b2ede6165dbc77e6f74375a77e9db2570e69d8c6409dbd` |
| EVO | `Proyecto SDV-SDI_SGM/MOTOR_SEP_SDV-SDI_EVO.py` | `003e698e187b6d6286c39a4f461e924420544ee4bf59c0b66a72258efc35774f` |
| v3 | `Proyecto SDV-SDI_SGM/MOTOR_SEP_SDV-SDI_v3.py` | `a0550a01cefb1095a0086824e1accfe1d7909b717ff1804920ae6c24d8d8487e` |
| MQR | `Proyecto SDV-SDI_SGM/sdv_sdi_mqr_engine.py` | `5990ebe41177b62c57290a7b95a4a0408774878a7217341c40ab87d53737a479` |

La matriz formal usa referencias `archivo:Lx–Ly` que corresponden a los blobs en ese commit; no se ejecutó ni se sustituyó ningún motor.

## 3. Conclusión ejecutiva estática

Los cinco motores muestran owners y algunas acciones de cierre visibles en rutas normales, pero no una cobertura estática completa común de los objetos instrumentados **y** de sus cadenas hasta el recurso subyacente. Se conservan las diferencias por arquitectura:

- **Base:** crea memmaps durante el pipeline; en los handlers de excepción e interrupción no hay cierre explícito de los readers/writers de procesamiento ni flush/liberación explícita de mapas.
- **Hardened:** añade cierre de `hmix` y `handles` en `except Exception`, pero no en `KeyboardInterrupt`, y no incorpora cleanup equivalente de `CandidateRunner`/writers o memmaps en esos handlers. Los mapas son condicionales, aunque el éxito borra `masks/` incluso con `keep_masks`.
- **EVO:** comparte en lo esencial el ciclo de recursos de Hardened; sus arrays de consenso híbrido amplían el trabajo en memoria, no la evidencia de liberación nativa.
- **v3:** no se encontró memmap de escritura de masks. `opened_pre` intenta limpiar aperturas parciales en `except Exception`; **ese bloque no captura `KeyboardInterrupt`**. El `finally` de procesamiento comienza después de la secuencia de aperturas/preparación y comienza haciendo flush OLA antes de cerrar los handles.
- **MQR:** cierra inputs en un `finally` una vez dentro del loop, pero los abre antes de ese `try`. El cierre de runners y el flush de mapas están después del loop; un error que salte ese tramo no tiene allí cleanup explícito equivalente. Su `last_span_ctx` conserva el último chunk para métricas finales hasta que retorna `_run_core`.

No se concluye que los motores tengan fugas dinámicas. Los objetos wrapper, los descriptores del proceso, los mappings del kernel y recursos nativos no se midieron en esta tarea.

## 4. Tabla de estados estáticos por motor y subcategoría

La justificación por objeto/ruta está en la [matriz formal](PROPUESTA_MATRIZ_COBERTURA_F_AB.md). Estos estados no alteran ningún resultado dinámico histórico.

| Motor | F-A1 objetos/owners | F-A2 readers/writers/archivos | F-A3 buffers/arrays/memmap | F-B1 cadenas | F-B2 fd/mapping/nativo | F-B3 terminación/persistencia |
|---|---|---|---|---|---|---|
| Base | `PARTIAL` | `PARTIAL` | `PARTIAL` | `PARTIAL` — endpoint nativo `UNKNOWN` | `PARTIAL` — fd/nativo `UNKNOWN` | `PARTIAL` |
| Hardened | `PARTIAL` | `PARTIAL` | `PARTIAL` | `PARTIAL` — endpoint nativo `UNKNOWN` | `PARTIAL` — fd/nativo `UNKNOWN` | `PARTIAL` |
| EVO | `PARTIAL` | `PARTIAL` | `PARTIAL` | `PARTIAL` — endpoint nativo `UNKNOWN` | `PARTIAL` — fd/nativo `UNKNOWN` | `PARTIAL` |
| v3 | `PARTIAL` | `PARTIAL` | `PARTIAL`; memmap de escritura `NOT_APPLICABLE` | `PARTIAL` — endpoint nativo `UNKNOWN` | `PARTIAL`; memmap `NOT_APPLICABLE`; fd/nativo `UNKNOWN` | `PARTIAL` |
| MQR | `PARTIAL` | `PARTIAL` | `PARTIAL` | `PARTIAL` — endpoint nativo `UNKNOWN` | `PARTIAL` — fd/nativo `UNKNOWN` | `PARTIAL` |

Un subconjunto léxico de archivos de informe usa `with open(...)`, por lo que su cierre de objeto Python es `COVERED` para ese bloque. Eso no cubre readers, writers, log, mapping o rutas de fallo de la subcategoría completa. Los objetos/mapas de PNG cargados con `mmap_mode="r"` no tienen cierre explícito localizado; ese subobjeto estático es `NOT_COVERED`, mientras su resultado de finalización nativa sigue `UNKNOWN`.

## 5. Correcciones obligatorias incorporadas

### A. v3: adquisición interrumpida por `KeyboardInterrupt`

En `run_processing`, la secuencia de adquisición (`hmix`, guías, referencias opcionales, `wv` y `wi`) está dentro de un `try` con `except Exception` que cierra `opened_pre` y vuelve a lanzar (`MOTOR_SEP_SDV-SDI_v3.py:1365–1404`). `KeyboardInterrupt` no deriva de `Exception`, de modo que no entra a ese cleanup. Si la interrupción llega mientras se están adquiriendo esos objetos, readers y/o writers ya abiertos no reciben el cierre de ese bloque. El `finally` del loop empieza después, en la ruta principal (`1462, 1516–1528`); el handler de `main` captura KI y retorna sin cerrar esa lista (`2251–2258`). Esto es una **brecha estática explícita**, no una afirmación de fuga dinámica.

### B. `arr` después de `del mm`

Base, Hardened, EVO y MQR tienen el patrón:

```python
for arr in mm.values():
    arr.flush()
del mm
```

El nombre local `arr` queda enlazado al último mapa iterado, aunque se elimine el diccionario `mm`. En Hardened/EVO solo ocurre si se crearon mapas (`write_masks`). Esto impide concluir que todas las referencias al mapping desaparecieron inmediatamente con `del mm`; no demuestra una fuga ni que el mapping permanezca abierto. Al salir del ámbito, `arr` deja de ser una referencia local, pero el cierre efectivo del mapping/backing no se observó.

Referencias: Base `1615–1616`; Hardened `1619–1621`; EVO `1765–1767`; MQR `2460–2463`.

### C. Estado `NOT_APPLICABLE`

Se agregó como estado formal. El motor v3 no adquiere un memmap de escritura de masks en el flujo fuente inspeccionado; esa fila es `NOT_APPLICABLE`. El estado no se extiende a sus arrays OLA, SoundFile ni a F-B2 en general.

### D. Hardened F-B2: llamada al wrapper, estado real desconocido

En Hardened, la ruta normal contiene llamadas a `SoundFile.close()`. Eso acredita la llamada al método del wrapper, no la liberación efectiva del descriptor del proceso ni del recurso nativo de libsndfile. El estado real del fd y la liberación nativa permanecen `UNKNOWN`; no se infieren a partir del wrapper. La fila F-B2 correspondiente está en [la matriz formal](PROPUESTA_MATRIZ_COBERTURA_F_AB.md).

### E. Continuidad histórica

Se conservan las definiciones históricas y se aclara que las subcategorías son solo un esquema de evidencia. No se reescriben resultados dinámicos previos. La [matriz histórica](MATRIZ_COMPARATIVA_FA_FB.md) y el [informe consolidado](INFORME_CONSOLIDADO_HALLAZGO_F.md) mantienen las entradas existentes, incluidos los siete hashes de informes JSON reportados externamente. Los JSON primarios no están en este checkout y sus hashes no se recalcularon aquí. Esta auditoría estática no convierte esos resultados en prueba de recursos nativos, no los invalida y no los re-ejecuta.

## 6. Diferencias y limitaciones concretas preservadas

- **Cierre de wrapper vs recurso nativo:** `SoundFile.close()` prueba que el código llama al método del wrapper; no constituye observación del fd del proceso ni del estado interno de libsndfile.
- **`flush()` vs cierre de memmap:** `arr.flush()` solicita writeback; no es una llamada explícita de cierre del mapping. `del mm` elimina la referencia del dict, pero el local `arr` puede retener el último objeto. El estado final se mantiene `UNKNOWN` sin instrumentación.
- **`plt.close(fig)`:** aparece después de `savefig` en la ruta normal de varios motores; no está en un `finally` que cubra cualquier fallo de plotting. No demuestra por sí solo la liberación de todos los buffers/mappings usados por Matplotlib.
- **Error ordinario vs interrupción:** Hardened/EVO distinguen la excepción ordinaria (cleanup parcial de inputs) de `KeyboardInterrupt` (sin ese cleanup); v3 diferencia de modo importante en adquisición porque `except Exception` no cubre KI; MQR usa `finally` para readers solo después de entrar en su loop.
- **Persistencia:** Base/Hardened/EVO/MQR usan directorios parciales y renombrados de éxito/aborto, con diferencias en masks; v3 crea el directorio de salida directamente. Preservar un directorio parcial no es liberación de un descriptor ni evidencia de fuga.
- **`last_span_ctx` en MQR:** se asigna en cada iteración, sustituyendo el valor previo; guarda `s0/s1`, mapas de referencias de registros y `mix_span` del chunk final. Se consume en la parte final de OLA para métricas y luego permanece en el frame de `_run_core` durante validación/informes hasta que retorna. Su código no muestra acumulación de todos los chunks ni una cadena a un descriptor; el tamaño/retención real queda para medición.
- **Señales:** v3 registra SIGINT como `KeyboardInterrupt` (`1902`). No se encontró un manejador SIGTERM en las cinco fuentes; SIGKILL no es interceptable por el proceso. No se afirma que una terminación forzada ejecute `finally`.

## 7. Incógnitas que requieren instrumentación futura

1. Conteo de apertura/cierre y descriptores reales antes/durante/después del procesamiento, incluidos fallos de adquisición parcial, error de lectura/escritura, cierre fallido y KI.
2. Si el cierre de wrapper SoundFile coincide con la liberación de fd y recurso nativo de libsndfile, en el OS y versión usados.
3. Momento de liberación del mapping RW/RO tras `flush`, el nombre residual `arr`, `del mm`, salida de ámbito y carga para PNG; backing `.npy` y mapas del kernel.
4. Resultado de `rmtree`/rename cuando existan wrappers/maps vivos en Linux/Android/Windows y en rutas de cleanup/error.
5. Buffers no weakrefables, views `.base`, backings, workspaces de NumPy/SciPy/Matplotlib y RSS a través de chunks, particularmente el contexto final de MQR.
6. Restauración/cierre del Tee ante excepción/interrupción, y diferencia entre SIGINT, SIGTERM y SIGKILL.
7. Cobertura de `main`/preflight/reportes frente a llamadas directas a `run_processing`, `run_experiment` o `_run_core`; no son rutas intercambiables.

La matriz formal define pruebas futuras D1–D6, no ejecutadas. Cualquier evidencia que no observe un descriptor/mapping/recurso se conserva como `UNKNOWN`; un close visible no se promueve a prueba de liberación dinámica.

## 8. Registro breve de cambios respecto a la versión anterior

1. Se restauró la terminología histórica F-A/F-B y se añadió la relación explícita de subcategorías, sin convertirlas en definiciones nuevas.
2. Se añadió `NOT_APPLICABLE` y se cambió el memmap de escritura de v3 a ese estado, no `COVERED`.
3. Se corrigió la interpretación del handler v3: `except Exception` no cubre `KeyboardInterrupt` durante adquisición y la ruta superior no cierra explícitamente `opened_pre`.
4. Se registró el alias local `arr` que puede retener el último memmap después de `del mm` en Base, Hardened, EVO y MQR, sin afirmar fuga o mapping persistente.
5. Se separó la matriz formal estática de los resultados dinámicos históricos; se conservó el registro de los siete SHA-256 reportados externamente, sin recalcular esos valores ni cambiar los veredictos históricos.
6. Se añadió la tabla de estados por motor/subcategoría, las rutas normal/error/KI/señales, los límites de inspección y D1–D6 como instrumentación futura.
7. Se corrigió Hardened F-B2: `SoundFile.close()` es una llamada observada al wrapper; el fd real y la liberación nativa permanecen `UNKNOWN`.

## 9. Dictamen

La inspección estática identifica propietarios y liberaciones visibles en varias rutas, pero mantiene brechas de cierre por excepción/interrupción, referencias residuales y ausencia de observación de cadenas hasta fd/mappings/recursos nativos. Las conclusiones dinámicas históricas se conservan separadas y sin cambios. **Hallazgo F global: `UNKNOWN`. No se declara cerrado ni aprobado.**

En esta corrección documental no se modificaron los cinco motores baseline ni ningún harness; no se ejecutaron motores, pruebas o instrumentación, y no se procesó audio.

## 10. Adenda de continuidad de la auditoría estática de `e406`

Esta adenda recupera observaciones estáticas que constaban en la versión de auditoría del commit `e406f57647d0f6bd1000468ba949ca7ce27269c6` y que no cabían en la matriz formal legible. No reejecuta ni sustituye esa inspección. El documento anterior consignaba como snapshot de inspección `91f0f4a3e06f731603fdce5322d02de26b7fb12e`; esta versión fija `e406...` como referencia de los blobs baseline para sus anclajes de línea. Son referencias distintas: una identifica el snapshot de la revisión anterior y la otra el de las fuentes comparadas aquí.

### 10.1 Alcance histórico del harness v3 y procedencia

- Para `FA_FB_V3_20261205_03`, el contenido del reporte se examinó en la conversación de auditoría; el JSON primario no está en este checkout. El anexo recuperado [de trazabilidad](ANEXO_TRAZABILIDAD_JSON_Y_FIXTURES_20261205.md) conserva el SHA-256 comunicado por el usuario desde Termux. Aquí no se recalculó ese hash ni se reprodujo la corrida.
- El diseño documentado del harness llama directamente a `run_processing` dos veces en un proceso; no pasa por `main`, sus preflight, logger/provenance ni sus reportes. El escenario descrito es un par sintético, PCM16 estéreo, 1,5 s a 44,1 kHz, `n_fft=2048`, `hop=512`, `chunk_frames=16`, `write_wavs=False` y sin referencias externas/LOO. Estos son detalles del escenario de diseño, no contadores dinámicos inferidos por esta auditoría.
- F-A observa weakrefs de objetos seleccionados que admiten weakref después de liberar el dict de retorno en el wrapper; no inventaría todas las asignaciones ni el grafo completo. F-B sigue cadenas seleccionadas (`ndarray.base`, `memoryview.obj`), owners instrumentados y el estado Python del wrapper SoundFile (`close()`/`closed`); no inspecciona fd del proceso, `/proc/self/maps` ni la liberación nativa de libsndfile.
- Las cantidades previstas en `HARNESS_F_AB_V3/MATRIZ_COBERTURA_FAB.md` son mínimos/predicciones del escenario salvo donde el informe primario consigne observación. No se trasladan como contadores medidos por una inferencia estática.
- Para Base, Hardened, EVO y MQR se conservan como reportados los `PASS_LIMITED` y los resúmenes técnicos previamente examinados; no se dispone aquí de JSON primarios que permitan reproducirlos. Los siete SHA-256 incluidos en el anexo fueron comunicados por el usuario desde Termux; sin los JSON primarios, no se recalcularon ni verificaron independientemente en este checkout.

### 10.2 Owners, acumuladores y buffers comunes

- `FileInfo` y `PairMeta` conservan rutas/metadatos; no son por sí mismos handles abiertos. `FramePlan` conserva el plan y arrays de ventana. `OlaStream` es owner de `carry_y`/`carry_w`, del plan y, según la variante, de writer/callback.
- `CandidateRunner` existe en Base, Hardened, EVO y MQR, no en v3. Conserva dos OLA, métricas, referencias al plan y opcionalmente dos writers SoundFile. La apertura SDV/SDI es secuencial: si la segunda apertura o la inicialización posterior falla, el constructor no muestra cleanup local explícito de writers ya creados. `close()` intenta cerrar cada writer por separado y silencia `Exception`; por ello el código no deja un registro de cierres satisfactorios. Al poner atributos del runner en `None`, cada `OlaStream.writer` todavía puede mantener una referencia Python al wrapper hasta que se liberen esos owners. Esto no afirma que el fd o el recurso nativo permanezca abierto.
- Entre los acumuladores nombrados en la inspección previa están `SisrAccum`, `PairwiseAccum`, `GlobalMaskAccum`, `BandAccum`, `FreqProfileAccum` y las métricas por candidato. `read_span`, `sliding_window_view`, `ascontiguousarray`, STFT/FFT, `stack`, máscaras y OLA crean o copian buffers; un array aislado no identifica necesariamente su owner/backing. Una búsqueda literal anterior no halló `.base` ni `memoryview` en las cinco fuentes; esa ausencia textual no demuestra ausencia de vistas o owners internos.
- Ningún baseline invoca explícitamente `np.memmap` ni inspecciona `_mmap`, `/proc/self/fd`, `/proc/self/maps`, weakrefs o fd. Base, Hardened, EVO y MQR sí usan `np.lib.format.open_memmap`; `flush()` y `del mm` no son observación de cierre nativo. En `for arr in mm.values()`, el nombre local puede retener el último mapa después de `del mm`, según ya se registra en §5.B y en la matriz formal.

### 10.3 Detalles estáticos por motor que se conservan

- **Base:** `main → run_experiment`; crea mapas antes de abrir los handles de audio. `main` compara con `MODE_SINGLE_FILE`, aunque la constante observada es `MODE_SINGLE_PAIR`; `run_experiment` también refiere `MODE_SINGLE_FILE` al formar `full_mode` para modos no `full`. Esto es una posible inconsistencia estática/`NameError`, no un resultado de ejecución. En `analyze_guide_scale`, el mix va en `with`, pero ambos handles de guía se crean antes del `try/finally`; una falla en la segunda apertura deja fuera de ese `finally` el primer handle.
- **Hardened v3.1.1:** sigue la arquitectura de Base con mapas condicionados por `png`/`keep_masks`; el éxito aún llama a `rmtree(masks_dir)`. Su `except Exception` intenta cerrar `hmix`/inputs, no writers/runners/maps, y no se aplica a `KeyboardInterrupt`; un fallo dentro del bucle de cierre puede impedir intentos posteriores. `MODE_SINGLE_PAIR` se usa coherentemente. `analysis_only` no equivale a un bypass general de `run_experiment`; los WAV dependen de `full_mode`. Mantiene el hueco de adquisición parcial de `analyze_guide_scale` descrito arriba.
- **EVO:** añade arrays/stacks por chunk en `hybrid_asymmetric`. En `analyze_alignment`, el `except Exception` documentado devuelve `classification="ALIGNED_BY_IDENTITY"`, offsets cero y continúa; el error de inspección no queda representado como `ERROR` en ese resultado. Esto es una limitación estática de comparabilidad del preflight, no prueba de fallo dinámico. Conserva el hueco de apertura secuencial de `analyze_guide_scale` y el cleanup parcial de Hardened.
- **v3:** no se encontró `open_memmap`, `np.memmap` ni `mmap_mode` en la ruta inspeccionada. El preflight de `main` incluye `audit_polarity`: abre cada guía mediante `with sf.SoundFile(...)`, hace `del S`, `Sc` y `sig_b` por banda, pero conserva otros arrays (`sigs`, espectros `SPEC` y estadísticas) hasta que retorna. `analysis_only` retorna después de las auditorías y antes de `run_processing`. El harness directo al core no observa esos arrays/rutas de `main`; la brecha de `KeyboardInterrupt` durante las aperturas de `run_processing` sigue siendo la corrección descrita en §5.A.
- **MQR:** `main → run_experiment → _run_core`. En la ruta ordinaria, `main` valida `n_fft`, que `hop` divida `n_fft`, `power`/`epsilon` positivos y `chunk_frames >= 8`, y después carga el manifest/inputs; `run_experiment` valida mix/guías y ejecuta su preflight de alineación/escala antes de crear la salida y llamar a `_run_core`. `dry_run` retorna después de validar inputs y generar el plan, antes del preflight de alineación/escala, los mapas o el core. En cambio, `analysis_only` llega a `_run_core` y escribe mapas/informes aunque `full_mode=False` evite WAV, y `single_file` reduce a un par y también queda fuera de `full_mode`. La ruta CLI `--self-test` llama a `run_self_test()` antes de las validaciones ordinarias y sale por una ruta separada; usa WAVs sintéticos y `tempfile.TemporaryDirectory`, no es una sonda F-A/F-B equivalente y no se ejecutó aquí. En `analyze_alignment`, se descartan `mix_chunks`/`guide_chunks` tras concatenar, pero `mix_mono`/`guide_mono` siguen siendo arrays locales hasta que retorna la auditoría. `last_span_ctx` se reasigna en cada iteración y conserva el contexto del último chunk para las métricas finales; no muestra acumulación creciente de todos los chunks.

### 10.4 Subrutas y limitaciones de cierre heredadas

- En Base, un error lineal durante `OlaStream.flush()`, `hmix.close()` o el cierre de un input puede saltar acciones posteriores. Los handlers exteriores renombran el directorio y cierran Tee, pero no visitan explícitamente todos los readers, writers o mapas.
- Hardened/EVO agregan cleanup parcial de inputs ante excepción ordinaria, no una rutina equivalente para runners/writers/maps ni para `KeyboardInterrupt`. El borrado normal de `masks/` y el renombre de directorios son acciones visibles de código, no evidencia dinámica de cierre de fd/mapping.
- En v3, el `finally` empieza después de aperturas/preparación; comienza con flush OLA y luego ejecuta cierres secuenciales. Un `flush`/`close` anterior que lance puede impedir cierres posteriores. Las ramas de error/interrupción de `main` tampoco son equivalentes a la ruta de éxito del core.
- En MQR, la adquisición de inputs sucede antes del `try/finally` del loop. Si el loop ya comenzó, el `finally` intenta cerrar inputs; un error en flush OLA puede impedir después el flush de mapas y el cierre explícito de writers. La excepción exterior renombra el directorio parcial y cierra Tee, pero no visita owners locales ya desenrollados.

Los puntos anteriores se conservan como evidencia estática heredada. No se validó dinámicamente ninguna ruta, no se modificaron motores/harnesses y no se reinterpretaron veredictos históricos.
