# Matriz formal de cobertura F-A/F-B — cinco motores baseline

**Versión documental:** corrección de cobertura estática, 2026-12-05  
**Commit de fuentes de referencia:** `e406f57647d0f6bd1000468ba949ca7ce27269c6`  
**Hallazgo F global:** `UNKNOWN`  
**Tipo de evidencia de esta matriz:** inspección estática. No es un resultado de ejecución.

Esta matriz formaliza la cobertura estática en el archivo ya existente; no crea una segunda matriz dinámica ni sustituye los resultados históricos. Los resultados dinámicos previos y sus SHA permanecen en [MATRIZ_COMPARATIVA_FA_FB.md](MATRIZ_COMPARATIVA_FA_FB.md), [INFORME_CONSOLIDADO_HALLAZGO_F.md](INFORME_CONSOLIDADO_HALLAZGO_F.md) e [INDICE_EVIDENCIAS_HALLAZGO_F.md](INDICE_EVIDENCIAS_HALLAZGO_F.md), sin cambiar sus veredictos.

## 1. Definición histórica y relación de subcategorías

Se conserva sin cambios la definición histórica de Hallazgo F:

- **F-A:** liberación de objetos instrumentados.
- **F-B:** liberación de cadenas de recursos capturadas.

Las categorías siguientes son subcategorías de cobertura; no redefinen F-A/F-B ni implican que una subcategoría pruebe automáticamente otra.

| Subcategoría | Alcance de evidencia | Relación con F-A/F-B |
|---|---|---|
| **F-A1 — objetos Python, propietarios y referencias** | Owners, variables, atributos, colecciones, callbacks y referencias fuertes/aliases. | Evidencia directa sobre los objetos instrumentados de **F-A**. Para **F-B** solo aporta el extremo Python de una cadena; no prueba su backing ni su liberación. |
| **F-A2 — lectores, writers y objetos de archivo** | Wrappers `SoundFile`, Tee, objetos de informe, adquisición, owner y llamada visible de cierre. | Evidencia directa de objetos/cierres de wrapper para **F-A**. Aporta evidencia parcial de **F-B** si el wrapper se liga a una ruta; no acredita por sí sola fd ni recurso nativo. |
| **F-A3 — buffers, arrays, memmaps y referencias de memoria** | Arrays de chunk, vistas, OLA carries, objetos `memmap`, owners y retenciones como `arr` tras `del mm`. | Evidencia directa de objetos/buffers de **F-A**. Solo cubre **F-B** cuando se observa la cadena del array/memmap hasta su backing y liberación subyacente. |
| **F-B1 — cadenas desde objeto Python hasta recurso subyacente** | Referencias Python → wrapper/array → backing/path → recurso del SO/biblioteca, hasta donde haya evidencia. | Evidencia primaria de **F-B**; el owner Python de origen también informa **F-A**. Un eslabón inferido se mantiene `PARTIAL` o `UNKNOWN`. |
| **F-B2 — descriptores, mappings y recursos nativos** | fd, mappings del kernel, estado de bibliotecas nativas (incluido libsndfile) y backing de NumPy. | Evidencia primaria de **F-B**. `SoundFile.close()`, `memmap.flush()` o `del mm` no acreditan automáticamente estos estados. |
| **F-B3 — terminación y persistencia** | Rutas normal, excepción, `KeyboardInterrupt`, señales, flush/cierre y persistencia de artefactos/directorios. | Afecta **ambos**: si se libera el objeto instrumentado (**F-A**) y si se libera toda su cadena (**F-B**). Las rutas deben analizarse por separado. |

### Estados estáticos

| Estado | Definición inequívoca en esta matriz |
|---|---|
| `COVERED` | El código visible contiene adquisición y una acción explícita de liberación para **todas las rutas incluidas en la fila**. Solo afirma cobertura del código; no es una prueba dinámica. |
| `PARTIAL` | Hay evidencia estática de owners, cierres o cadenas, pero falta al menos un owner, eslabón, recurso o ruta de salida dentro del alcance. |
| `NOT_COVERED` | Se adquiere el objeto/ recurso del alcance y no se ve una acción explícita de liberación para él en la ruta examinada. No demuestra que permanezca abierto: puede existir finalización implícita no medida. |
| `UNKNOWN` | El texto fuente no permite determinar un estado necesario —por ejemplo, fd real, mapping de kernel, recurso nativo o efecto de finalización— y no hay observación dinámica admisible para resolverlo. |
| `NOT_APPLICABLE` | El objeto/recurso no se adquiere en el flujo concreto inspeccionado. No se usa como sinónimo de `COVERED`, `NOT_COVERED` ni “prueba pasada”. |

**Lectura de referencias:** `B`, `H`, `E`, `V` y `M` en las tablas remiten, respectivamente, a los cinco paths baseline de la sección 2. Los números de línea corresponden a esos blobs en `e406f57647d0f6bd1000468ba949ca7ce27269c6`. `D1–D6` son demostraciones futuras recomendadas; no se realizaron en esta misión.

## 2. Fuentes baseline y SHA-256

| Clave | Motor / archivo inspeccionado desde `e406...` | SHA-256 de fuente verificado |
|---|---|---|
| **B** | `Proyecto SDV-SDI_SGM/MOTOR_SEP_SDV-SDI.py` | `896d3b32446ad8a8fab95506acc38a5ef60ec828162e88fe097b912b8d1bf9e0` |
| **H** | `Proyecto SDV-SDI_SGM/MOTOR_SEP_SDV-SDI_v3.1.1_Hardened_Final.py` | `5141fb5005656db1f6b2ede6165dbc77e6f74375a77e9db2570e69d8c6409dbd` |
| **E** | `Proyecto SDV-SDI_SGM/MOTOR_SEP_SDV-SDI_EVO.py` | `003e698e187b6d6286c39a4f461e924420544ee4bf59c0b66a72258efc35774f` |
| **V** | `Proyecto SDV-SDI_SGM/MOTOR_SEP_SDV-SDI_v3.py` | `a0550a01cefb1095a0086824e1accfe1d7909b717ff1804920ae6c24d8d8487e` |
| **M** | `Proyecto SDV-SDI_SGM/sdv_sdi_mqr_engine.py` | `5990ebe41177b62c57290a7b95a4a0408774878a7217341c40ab87d53737a479` |

## 3. Tabla de estados por motor y subcategoría

Los estados de esta tabla son exclusivamente estáticos. Los resultados dinámicos históricos `PASS_LIMITED...` conservados en los documentos anteriores no se cambian ni se reinterpretan por esta tabla.

| Motor | F-A1 objetos/owners | F-A2 readers/writers/archivos | F-A3 buffers/arrays/memmap | F-B1 cadena Python→recurso | F-B2 fd/mapping/nativo | F-B3 terminación/persistencia |
|---|---|---|---|---|---|---|
| Base | `PARTIAL` | `PARTIAL` | `PARTIAL` | `PARTIAL` — extremo nativo `UNKNOWN` | `PARTIAL` — fd/nativo `UNKNOWN` | `PARTIAL` |
| Hardened | `PARTIAL` | `PARTIAL` | `PARTIAL` | `PARTIAL` — extremo nativo `UNKNOWN` | `PARTIAL` — fd/nativo `UNKNOWN` | `PARTIAL` |
| EVO | `PARTIAL` | `PARTIAL` | `PARTIAL` | `PARTIAL` — extremo nativo `UNKNOWN` | `PARTIAL` — fd/nativo `UNKNOWN` | `PARTIAL` |
| v3 | `PARTIAL` | `PARTIAL` | `PARTIAL` — memmap de escritura `NOT_APPLICABLE` | `PARTIAL` — extremo nativo `UNKNOWN` | `PARTIAL` — fd/nativo `UNKNOWN`; memmap `NOT_APPLICABLE` | `PARTIAL` |
| MQR | `PARTIAL` | `PARTIAL` | `PARTIAL` | `PARTIAL` — extremo nativo `UNKNOWN` | `PARTIAL` — fd/nativo `UNKNOWN` | `PARTIAL` |

Justificación breve: los cinco tienen objetos/buffers cuyo ciclo se puede seguir parcialmente en el source; todos conservan alguna brecha de salida, propietario o backing dentro del alcance. v3 no crea memmaps en el flujo inspeccionado, pero sí tiene SoundFile y arrays OLA, por lo que la subcategoría general F-A3 y F-B2 no pasa a `NOT_APPLICABLE`.

## 4. Matriz comparativa formal

### F-A1 — objetos Python, propietarios y referencias

| Motor | Objeto; owner; adquisición; referencias retenedoras | Normal | Excepción | `KeyboardInterrupt` | SIGTERM / SIGKILL | Cierre/liberación y evidencia (archivo:línea) | Límite / demostración futura | Estado |
|---|---|---|---|---|---|---|---|---|
| Base | `run_experiment`: `mm`, `handles`, `runners`; `CandidateRunner` crea OLA/métricas; `OlaStream` retiene `writer` y carries. Retención por variables locales, diccionario y lista. | Runners se cierran; handles se cierran; `del mm`; las referencias locales siguen hasta retorno. | El handler no recorre runners, handles ni mm. | El handler no recorre esos owners. | No hay manejador de señal dedicado; SIGKILL no es interceptable. | `B:1191–1220, 1375–1435, 1607–1616, 1674–1688` | No se instrumentó el grafo completo ni aliases/finalizadores. **D1/D2/D5**. | `PARTIAL` |
| Hardened | Mismos owners que Base; mapas opcionales; añade ramas de validación. `arr` puede sobrevivir a `del mm` si hubo mapas. | Cierre lineal de runners/handles y caída del ámbito al retorno. | Cierra algunos handles de input; no recorre writers/runners/mm. | No hace cleanup adicional de estos owners. | Sin manejador de señal dedicado; SIGKILL no es interceptable. | `H:1193–1219, 1377–1438, 1611–1621, 1679–1698` | No hay ledger dinámico de aliases; `arr` es una referencia adicional. **D1/D2/D4/D5**. | `PARTIAL` |
| EVO | `mm`, `handles`, `runners`, `CandidateRunner`/OLA y arrays temporales de rama híbrida; owners en locales y listas. | Cierre normal explícito y retorno de la función. | El handler intenta cerrar inputs, no runners/writers/maps. | No se hace cleanup de owners en el handler de interrupción. | Sin handler dedicado; SIGKILL no es interceptable. | `E:1228–1256, 1482–1544, 1757–1767, 1825–1845` | Los arrays derivados de stacks/máscaras no se siguen por grafo completo. **D1/D2/D4/D5**. | `PARTIAL` |
| v3 | `opened_pre`, `hvs`/`his`, `hmix`, `hrv/hri`, `wv/wi`, OLA, métricas y callbacks `_on_final_v/i`; owners en listas, locales y closures. | Handles/writers se cierran en `finally` si se alcanza y completa. | La preparación después de aperturas y antes del `try` principal no está protegida por ese `finally`. | En la fase de adquisición, `except Exception` no captura `KeyboardInterrupt`; el `main` lo captura después, sin cerrar estos owners. | `V:1902` registra SIGINT como `KeyboardInterrupt`; no se observa handler SIGTERM; SIGKILL no es interceptable. | `V:1365–1462, 1516–1528, 2241–2258` | Los callbacks/temporales internos y el unwind no se midieron. **D1/D2/D5**. | `PARTIAL` |
| MQR | `_run_core`: `mm`, `handles`, `runners`, `default_runner`, `last_span_ctx`; `CandidateRunner` retiene OLA/métricas/writers. | Flush de maps y `del mm`; cierre de runners luego del loop; retorno descarta locales. | Si se aborta antes del flush/cierre final, el handler externo no visita los owners locales. | Durante el loop, el `finally` de inputs corre si llega a ejecutarse; los writers/mapas no tienen cleanup equivalente. | No se observa handler SIGTERM; SIGKILL no es interceptable. | `M:2227–2311, 2433–2469, 2185–2213` | `last_span_ctx` retiene el chunk final hasta retornar `_run_core`; no indica acumulación de todos los chunks. **D1/D2/D5**. | `PARTIAL` |

### F-A2 — lectores, writers y objetos de archivo

| Motor | Objeto; owner; adquisición; referencias retenedoras | Normal | Excepción | `KeyboardInterrupt` | SIGTERM / SIGKILL | Cierre visible y evidencia (archivo:línea) | Límite / demostración futura | Estado |
|---|---|---|---|---|---|---|---|---|
| Base | `sf.SoundFile` de mix/guías en `hmix`/`handles`; writers en `CandidateRunner` y OLA; Tee global. | Cierra inputs y writers; reportes usan `with open`. | Los handlers de `run_experiment` no cierran inputs/writers. | Tampoco cierran inputs/writers; sí cierran Tee. | Sin handler SIGTERM; SIGKILL no ejecuta cleanup Python. | `B:603–624, 1191–1220, 1431–1435, 1611–1614, 1674–1688, 1760–1809` | `analyze_guide_scale` crea ambos handles antes del `try`; falla de la segunda apertura no alcanza su `finally`. `SoundFile.close` no es observación del fd nativo. **D1–D3**. | `PARTIAL` |
| Hardened | Mismos tipos; readers en `hmix`/`handles`, writers en runners/OLA; Tee global. | Cierres explícitos de readers/writers y reportes con `with`. | Handler genérico intenta cerrar solo readers; no runners/writers; fallos en un close pueden saltar los restantes. | Handler no cierra readers ni writers. | Sin handler SIGTERM; SIGKILL no ejecuta cleanup Python. | `H:603–624, 1193–1219, 1434–1438, 1611–1618, 1679–1698, 1771–1819` | Mismo hueco del helper de escala; wrapper `closed`/fd nativo no medido. **D1–D3**. | `PARTIAL` |
| EVO | Readers en `hmix`/`handles`; writers en runners/OLA; Tee global. | Cierre normal de inputs y writers; reportes usan `with`. | Intenta cerrar inputs; no hace cleanup de writers/runners. | No limpia readers ni writers. | Sin handler SIGTERM; SIGKILL no ejecuta cleanup Python. | `E:627–653, 1228–1256, 1539–1544, 1761–1764, 1832–1845, 1917–1965` | Mismo gap de adquisición de escala; estado nativo desconocido. **D1–D3**. | `PARTIAL` |
| v3 | Inputs, refs opcionales y outputs en `opened_pre`; `hvs`/`his`, `wv/wi`; Tee global. | El `finally` cierra SoundFile si el flush anterior no lanza; reportes con `with`. | Apertura parcial: `except Exception` cierra lo registrado. `KeyboardInterrupt` no deriva de `Exception`; antes del `finally` no hay otro cleanup. | Durante la adquisición interrumpe el `except Exception`; `main` captura después pero no llama a `close()` de esos objetos. En el loop, `finally` sí se ejecuta si el flush no interrumpe la secuencia. | SIGINT se convierte en `KeyboardInterrupt` (`V:1902`); sin handler SIGTERM; SIGKILL no ejecuta cleanup Python. | `V:1365–1404, 1462, 1516–1528, 1787–1807, 2213, 2251–2267` | Un objeto abierto durante la adquisición interrumpida puede quedar fuera de `opened_pre`/sin cierre explícito; no es evidencia de fuga dinámica. **D1–D3**. | `PARTIAL` |
| MQR | Inputs en `hmix`/`handles`; writers en runners/OLA; Tee global que además sustituye `sys.stdout`/`sys.stderr`. | `finally` cierra inputs; después se cierran runners; log se restaura/cierra; informes con `with`. | Apertura de inputs ocurre antes del `try`; error del loop salta cierre posterior de writers. Los handlers exteriores cierran Tee, no owners locales. | Interrupción dentro del loop pasa por el `finally` de inputs; no hay cleanup equivalente de runners/maps. | No se observa handler SIGTERM; SIGKILL no ejecuta cleanup Python. | `M:308–363, 1970–2009, 2304–2311, 2455–2469, 2185–2213, 2875–2879, 3073–3074` | `SoundFile.close()` representa la llamada al wrapper; no se contaron fd/lib handles. **D1–D3**. | `PARTIAL` |

**Subrutas de archivo cubiertas estáticamente:** las lecturas/escrituras de informes mediante `with open` cierran su objeto Python en el bloque. Esa cobertura puntual no eleva a `COVERED` toda F-A2, que incluye readers/writers de procesamiento y rutas anormales.

### F-A3 — buffers, arrays, memmaps y referencias de memoria

| Motor | Objeto; owner; adquisición; referencias retenedoras | Normal | Excepción | `KeyboardInterrupt` | SIGTERM / SIGKILL | Liberación visible y evidencia (archivo:línea) | Límite / demostración futura | Estado |
|---|---|---|---|---|---|---|---|---|
| Base | Buffers `FramePlan`/OLA/temporales; mapas `open_memmap` en `mm`; variable de bucle `arr`. | `for arr in mm.values(): arr.flush()` y luego `del mm`; OLA `flush` emite carry, sin vaciar explícitamente sus arrays. | El flush de maps y `del mm` se omiten en los handlers. | Igual: no hay flush/del explícito en el handler. | No hay cleanup garantizado ante señal no capturada; SIGKILL no interceptable. | `B:645–751, 1232–1233, 1375–1390, 1615–1616` | Tras `del mm`, `arr` puede conservar el último mapa hasta salir de `run_experiment`. Esto no prueba mapping persistente ni fuga. `flush()` escribe, no cierra. **D4/D5**. | `PARTIAL` |
| Hardened | Buffers OLA/temporales; maps condicionales; `mm` y `arr`. | Si `write_masks`, flush por `arr` y `del mm`; `arr` sigue ligado al último objeto. Sin mapas, esa iteración no ocurre. | No hay flush/del explícito en el handler. | No hay flush/del explícito en el handler. | Sin handler de limpieza de memoria/mapas; SIGKILL no interceptable. | `H:686–751, 1234, 1377–1392, 1619–1621` | `del mm` no invalida la referencia local `arr`; la liberación al salir del ámbito queda por confirmar dinámicamente. **D4/D5**. | `PARTIAL` |
| EVO | Buffers OLA y arrays de consenso/híbridos; mapas condicionales; `mm` y `arr`. | Flush condicional seguido de `del mm`; `arr` retiene el último mapa si existía. `OlaStream.flush()` no pone explícitamente los carries a cero. | El flush/del se omite en error. | El flush/del se omite en interrupción. | Sin handler; SIGKILL no interceptable. | `E:721–786, 1269, 1482–1497, 1765–1767` | `arr` no demuestra una fuga; el efecto de abandonar la referencia al salir del ámbito es una cuestión dinámica. **D4/D5**. | `PARTIAL` |
| v3 | Ventana, spans, vistas, FFT y `OlaStream` carries; no se halló mapa de masks. | `OlaStream.flush()` pone carries a cero; los arrays locales se abandonan por alcance. | Un error antes/durante el `finally` puede interrumpir esa secuencia; no hay memmap de escritura. | El flujo usa el mismo `finally` después de entrar al procesamiento; la adquisición parcial tiene el gap F-A2. | SIGINT convierte a `KeyboardInterrupt`; SIGTERM sin handler; SIGKILL no interceptable. | `V:390–439, 442–498, 1349–1609` | `open_memmap`/`mmap_mode` de masks `NOT_APPLICABLE`; los buffers NumPy y workspaces de bibliotecas no se midieron. **D5**. | `PARTIAL` *(memmap: `NOT_APPLICABLE`)* |
| MQR | Buffers OLA; mapas siempre en `mm`; `arr` queda tras bucle; `last_span_ctx` referencia arrays del último chunk. | `arr.flush()` por mapa y `del mm`; `arr` puede retener el último mapa. OLA conserva carries tras `flush`; locales se mantienen hasta retorno. | En una excepción anterior al bloque, no se llega a flush/del; stack unwinding no prueba el momento de unmap. | Igual en aborto del core; `finally` solo cubre readers. | Sin handler SIGTERM; SIGKILL no interceptable. | `M:1075–1144, 2227–2248, 2310, 2433–2463` | `last_span_ctx` sobrescribe chunks previos y mantiene el último para métricas finales; no es una lista creciente. `arr` evita afirmar que `del mm` retiró todas las refs. **D4/D5**. | `PARTIAL` |

**Corrección B — referencia residual de `arr`:** en Base, Hardened, EVO y MQR se usa el patrón `for arr in mm.values(): arr.flush()` seguido de `del mm`. La asignación deja el nombre local `arr` referido al último mapa iterado. Por ello no puede afirmarse que `del mm` eliminó todas las referencias. La función/ámbito termina más adelante; sin sonda no se determina cuándo se desrefiere/desmapea realmente. **No se concluye fuga ni mapping persistente.** En Hardened/EVO este detalle aplica solo cuando `write_masks` hizo que `mm` contuviera mapas.

### F-B1 — cadena de owners Python hasta el recurso subyacente

| Motor | Cadena visible; adquisición; owner y referencias | Normal | Excepción | `KeyboardInterrupt` | SIGTERM / SIGKILL | Evidencia y cierre visible | Límite / demostración futura | Estado |
|---|---|---|---|---|---|---|---|---|
| Base | `handles`/`CandidateRunner` → `SoundFile` wrapper → ruta; `mm`/`arr` → memmap → `.npy`. | Se invoca cierre de wrappers y flush de mapas. | No se cierra la cadena completa de readers/writers/maps desde el handler. | No se cierra la cadena de readers/writers/maps desde el handler. | Sin handler SIGTERM; SIGKILL no interceptable. | `B:1232–1233, 1431–1435, 1607–1616, 1674–1688` | El último eslabón hacia fd, libsndfile o mapping del kernel no se captura. **D1/D4**. | `PARTIAL` *(endpoint real `UNKNOWN`)* |
| Hardened | Igual que Base, con memmap condicional y cleanup adicional de inputs ante excepción ordinaria. | Wrapper y maps tienen acciones visibles en éxito. | Cleanup de input parcial; writers/maps quedan fuera. | No existe cleanup equivalente en esta ruta. | Sin handler SIGTERM; SIGKILL no interceptable. | `H:1377–1438, 1611–1621, 1686–1698` | El cierre del wrapper no es una captura del recurso nativo; `arr` mantiene un eslabón Python. **D1/D4**. | `PARTIAL` *(endpoint real `UNKNOWN`)* |
| EVO | Cadena Base/Hardened; además arrays de la rama híbrida y mapas condicionales. | Cierres visibles de wrappers y flush de mapas. | Faltan writers/maps en cleanup. | Falta cleanup explícito de handles/owners en el handler. | Sin handler SIGTERM; SIGKILL no interceptable. | `E:1482–1497, 1539–1544, 1757–1767, 1832–1845` | No hay observación de fd/native/backing; ninguna fórmula DSP se usa como evidencia de release. **D1/D4**. | `PARTIAL` *(endpoint real `UNKNOWN`)* |
| v3 | `opened_pre`/listas/OLA → `SoundFile` wrapper → ruta; arrays OLA no mapeados a archivo por la ruta inspeccionada. | El `finally` cierra wrappers si alcanza su fin. | `except Exception` cierra aperturas parciales ante excepciones ordinarias. | **No** captura `KeyboardInterrupt`; la adquisición puede dejar objetos ya abiertos fuera de ese handler antes del `finally` de procesamiento. | Solo SIGINT se convierte a `KeyboardInterrupt`; sin SIGTERM; SIGKILL no interceptable. | `V:1365–1404, 1516–1528, 1902, 2251–2258` | No se recorre cadena wrapper→fd/lib. Ausencia de memmap de escritura es `NOT_APPLICABLE`, no cobertura del chain F-B. **D1/D2**. | `PARTIAL` *(endpoint real `UNKNOWN`)* |
| MQR | `handles`/runners → `SoundFile`; `mm`/`arr` → memmap → `.npy`; `last_span_ctx` → arrays, no recurso nativo de archivo. | Wrappers se cierran si el bloque principal llega al final; maps se flush/del. | Fallo de apertura antes del `try` o excepción posterior puede evitar cleanup de algunos eslabones. | En el loop, el `finally` de inputs corre; no garantiza cierre de writer/mapa. | Sin handler SIGTERM; SIGKILL no interceptable. | `M:2304–2311, 2433–2469, 2460–2463` | No hay sonda fd/map/native; `last_span_ctx` no prueba extensión de F-B a un fd. **D1/D4/D5**. | `PARTIAL` *(endpoint real `UNKNOWN`)* |

### F-B2 — descriptores, mappings y recursos nativos

| Motor | Recurso y punto de adquisición; owner/refs | Normal | Excepción | `KeyboardInterrupt` | SIGTERM / SIGKILL | Liberación visible; evidencia | Límite / demostración futura | Estado |
|---|---|---|---|---|---|---|---|---|
| Base | Fds potenciales de `SoundFile`; mapas `.npy` creados por `open_memmap`; `mm`/`arr`. | `SoundFile.close()` y `arr.flush()` aparecen; `del mm`; luego `rmtree(masks_dir)`. | No hay cleanup explícito de fds/maps en handler. | No hay cleanup explícito de fds/maps. | Sin handler SIGTERM; SIGKILL no interceptable. | `B:1232–1233, 1431–1435, 1613–1616, 1656–1662, 1821–1833` | No se inspecciona fd real, `/proc/self/maps`, libsndfile, backing ni resultado de `rmtree`; `flush`/`del` no cierran por sí mismos el mapping. El mapa PNG de lectura no tiene cierre explícito (`NOT_COVERED` para ese subobjeto; resultado de finalización `UNKNOWN`). **D1/D4**. | `PARTIAL` *(estado nativo `UNKNOWN`)* |
| Hardened | Fds SoundFile y mappings condicionales; owner `mm`/`arr`. | Invoca `SoundFile.close()` en wrappers y flushea mapas; borra carpeta aun con `keep_masks`. El estado real del fd/recurso nativo queda `UNKNOWN`; la llamada al wrapper no demuestra liberación efectiva del descriptor ni del recurso nativo. | Cierre parcial solo para inputs en excepción ordinaria; no mappings/writers. | Sin cleanup de fds/maps en la rama KI. | Sin handler SIGTERM; SIGKILL no interceptable. | `H:1377–1392, 1434–1438, 1617–1621, 1661–1667, 1686–1698, 1832–1845` | Sin descriptor/map del kernel observado; eliminación puede depender de OS y refs. El mapa PNG de lectura no tiene cierre explícito (`NOT_COVERED` para ese subobjeto; resultado de finalización `UNKNOWN`). **D1/D4**. | `PARTIAL` *(estado nativo `UNKNOWN`)* |
| EVO | Igual patrón de fds SoundFile y mappings condicionales. | `close`, flush, `del mm`, `rmtree` visibles. | Error: cleanup de inputs, no writers/maps. | No cleanup explícito. | Sin handler SIGTERM; SIGKILL no interceptable. | `E:1269, 1482–1497, 1539–1544, 1763–1767, 1807–1813, 1832–1845, 1978–1991` | El estado fd/mmap real no se conoce. El mapa PNG de lectura no tiene cierre explícito (`NOT_COVERED` para ese subobjeto; resultado de finalización `UNKNOWN`). **D1/D4**. | `PARTIAL` *(estado nativo `UNKNOWN`)* |
| v3 | Fds asociados a SoundFile inputs/refs/writers; **no** map de escritura de masks en fuente. | Cierra wrappers en `finally` si se completa. | Apertura parcial ordinaria tiene cleanup; excepción en flush puede saltar cierres posteriores. | Interrupción durante adquisición no entra al `except Exception`; en el loop `finally` intenta liberar si termina. | `SIGINT` interceptado como KI; sin handler SIGTERM; SIGKILL no interceptable. | `V:1365–1404, 1516–1528, 1902` | Map de escritura `NOT_APPLICABLE`. Fd/lib/native no medidos; SoundFile cerrado no equivale a captura del fd real. **D1/D2**. | `PARTIAL` *(mapa N/A; fd/nativo `UNKNOWN`)* |
| MQR | Fds SoundFile; mappings `open_memmap` siempre en `_run_core`; read maps si PNG. | Cierra wrappers, flush de mapas, `del mm`; el output `masks/` persiste. | Fallos pueden omitir flush/del y cierre de writers; readers solo están protegidos tras alcanzar `try`. | El `finally` cubre readers del loop; no garantiza mappings/writers. | Sin handler SIGTERM; SIGKILL no interceptable. | `M:2227–2248, 2304–2311, 2455–2469, 3293–3298, 3313–3322` | Ningún fd/map/native del proceso fue observado; `np.load(mmap_mode="r")` tampoco se cierra explícitamente (`NOT_COVERED` para el cierre explícito del mapa PNG; resultado de finalización `UNKNOWN`). **D1/D4**. | `PARTIAL` *(estado nativo `UNKNOWN`)* |

### F-B3 — terminación normal, excepción, interrupción y persistencia

| Motor | Objeto/recurso y owner | Normal | Excepción | `KeyboardInterrupt` | SIGTERM / SIGKILL | Cierre/persistencia y evidencia | Límite / demostración futura | Estado |
|---|---|---|---|---|---|---|---|---|
| Base | Readers, writers, `mm`, Tee y directorio parcial. | Cierra runners/inputs, flush/del maps, borra `masks/`, cierra Tee y renombra partial→final. | Renombra a `_aborted`, cierra Tee; no cierra explícitamente readers/writers/maps. | Renombra a `_aborted`, cierra Tee; no cierra readers/writers/maps. | No handler SIGTERM; SIGKILL no interceptable. | `B:1607–1672, 1674–1688` | `rmtree` es best-effort; el orden rename→close Tee en abort puede depender del OS. **D1–D4**. | `PARTIAL` |
| Hardened | Mismos owners que Base; mapas condicionales; `keep_masks`; Tee/directorio parcial. | Cierres normales; elimina `masks/` aunque se pidió conservarla; partial→final. | Cierra inputs y Tee, no writers/maps; partial→aborted. | Cierra Tee y renombra, pero no inputs/writers/maps. | No handler SIGTERM; SIGKILL no interceptable. | `H:1611–1677, 1679–1699` | `keep_masks` contradictorio; renombre y limpieza no se probaron en OS objetivo. **D1–D4**. | `PARTIAL` |
| EVO | Mismo ciclo que Hardened, más buffers híbridos. | Flush/cierre, `rmtree`, partial→final. | Intenta cerrar inputs; writers/maps pueden quedar sin cierre explícito; partial→aborted. | Sin cleanup de readers/writers/maps; partial→aborted. | No handler SIGTERM; SIGKILL no interceptable. | `E:1757–1823, 1825–1845` | No se observó comportamiento de filesystem ante refs de mmap abiertas. **D1–D4**. | `PARTIAL` |
| v3 | `opened_pre`, writers/OLA, Tee y directorio `motorV3_run_*`. | `finally` cierra tras flush; informes después cierran Tee al éxito. | `finally` cubre el loop; errores en `main` retornan sin `close_tee`; run dir no se renombra a `_aborted`. | Durante adquisiciones: cleanup `except Exception` no la captura; durante loop: `finally` si se completa; `main` retorna sin cerrar Tee. | SIGINT→KI explícito; sin handler SIGTERM; SIGKILL no interceptable. | `V:1365–1404, 1516–1528, 2160–2170, 2241–2268` | No hay una misma transacción partial/final que en los otros motores; no se prueba la salida forzada. **D1–D5**. | `PARTIAL` |
| MQR | Readers, writers, mm, Tee; directorio `mqr_run_*_partial`. | Flush/del maps, cierra runners, informes/PNG, partial→final; conserva masks. | `_run_core` propaga; outer handler intenta partial→aborted y cierra Tee, no owners locales ya desenrollados. | Dentro del loop: `finally` de inputs y catch exterior; runners/maps no reciben cleanup garantizado. | Sin handler SIGTERM; SIGKILL no interceptable. | `M:2185–2213, 2439–2529` | El rename conserva evidencia; no demuestra liberación. `last_span_ctx` sigue local hasta retorno. **D1–D5**. | `PARTIAL` |

**Corrección A — v3 y `KeyboardInterrupt`:** el bloque `try` de adquisición de `run_processing` está emparejado con `except Exception` (`V:1368–1404`). `KeyboardInterrupt` no deriva de `Exception`; por tanto, una interrupción durante la secuencia `hmix` → guías → refs opcionales → `wv`/`wi` no ejecuta ese cleanup de aperturas parciales. La excepción se captura más arriba en `main` (`V:2251–2253`), pero allí no se cierra esa colección. Un `KeyboardInterrupt` en la adquisición puede ocurrir después de abrir readers, refs y/o writers. Esto es una **brecha estática de cierre explícito**, no evidencia de fuga dinámica.

**Corrección C — v3 y memmaps:** el recurso «memmap de escritura de máscaras» no se adquiere en el flujo v3 inspeccionado. Su estado puntual es `NOT_APPLICABLE`, no `COVERED`. F-A3 y F-B2 globales siguen siendo aplicables a otros buffers o SoundFile de v3, por eso sus estados agregados no se reducen a `NOT_APPLICABLE`.

## 5. Diferencias arquitectónicas conservadas

- **Base:** mapas de escritura siempre en el pipeline; los handlers de error/interrupción no hacen cleanup explícito de handles/writers/maps. El normal intenta borrar `masks/`.
- **Hardened:** mapas condicionados a `png`/`keep_masks`; añade cierre de inputs en `except Exception`, no en `KeyboardInterrupt`, y no cubre writers/maps. `masks/` se borra en éxito aun si se creó por `keep_masks`.
- **EVO:** la rama `hybrid_asymmetric` y arrays derivados añaden trabajo/buffers por chunk, sin cambiar sustancialmente el patrón de cleanup de Hardened.
- **v3:** sin mapas de escritura de masks; `opened_pre` cubre aperturas parciales solo para excepciones ordinarias; `finally` empieza después de completar adquisición/preparación; `flush` precede los cierres secuenciales; Tee no se cierra en handlers de `main` de error/interrupción.
- **MQR:** `main → run_experiment → _run_core`; maps persistentes; los input handles se abren antes del try del loop; el cierre de runners/maps queda después de ese loop; `last_span_ctx` conserva el contexto del último chunk para métricas tras el flush OLA.

## 6. Incógnitas que requieren instrumentación futura

Estas pruebas no se ejecutaron. Son requisitos para resolver las incógnitas, no instrucciones para esta misión documental:

| ID futuro | Incógnita | Observación admisible futura |
|---|---|---|
| **D0 — procedencia y escenario** | ¿Cada resultado queda ligado a motor, harness, fixture, argv/configuración y entorno exactos? | Registrar IDs/fechas, hashes de fuente/harness/fixture/reporte, schema, versiones y salida completa. Distinguir archivo primario presente de hash reportado externamente; no declarar rehash independiente si el JSON no está disponible. |
| **D1 — SoundFile** | ¿El wrapper y el fd real cierran tras éxito, excepción ordinaria y KI, incluida la segunda/última apertura parcial? | Ledger de constructor/`close`, `closed`, contadores de fd del proceso, y errores inyectados en cada posición. Diferenciar wrapper, fd y libsndfile. |
| **D2 — writers** | ¿Se cierran ambos writers si falla el segundo open, un `write`, `OlaStream.flush` o `.close`? | Contar open/close, inyectar fallo y comprobar artefacto parcial y todos los cierres intentados. |
| **D3 — Tee** | ¿Se cierra y, en MQR, se restauran stdout/stderr en todas las rutas? | Verificar antes/después de init, error, KI, escritura de informe y rename. Separar el cierre del handle de la persistencia del log. |
| **D4 — mappings/PNG** | ¿Qué referencias sobreviven a `flush`/`del mm`/salida de ámbito y se libera el mapping del kernel? | Instrumentar `arr`, referencias/vistas, maps RW y RO, archivo backing y filesystem objetivo. Verificar `masks/` sin invocar limpieza no autorizada. |
| **D5 — memoria/chunk final** | ¿Cuál es el RSS y el conjunto de referencias tras el flush/informe? | Medir ejecuciones repetidas controladas, `write_wavs`/PNG/pares/chunks relevantes y el último bloque MQR; observar `last_span_ctx` hasta retorno. |
| **D6 — señales/terminación** | ¿Qué alcanza cleanup al recibir SIGINT, SIGTERM y una terminación forzada? | Separar `KeyboardInterrupt`/SIGINT del default SIGTERM y SIGKILL; no inferir que un proceso muerto ejecutó `finally`. |

También permanece desconocido el comportamiento de `shutil.rmtree`/rename con mappings o archivos abiertos en cada OS, el efecto de finalizadores de Python/NumPy, los bytes/liberación de buffers nativos y los workspaces internos de SoundFile/NumPy/SciPy/Matplotlib. No hay mediciones de `/proc/self/fd`, `/proc/self/maps`, memoria residente o contadores nativos en esta auditoría estática.

## 7. Conservación de resultados dinámicos y dictamen

Los estados de esta matriz **no reemplazan, recalculan ni invalidan** los valores dinámicos históricos. En particular, se preservan las referencias a siete informes JSON y sus SHA-256 reportados externamente, consignados en las secciones aditivas de [MATRIZ_COMPARATIVA_FA_FB.md](MATRIZ_COMPARATIVA_FA_FB.md), [INFORME_CONSOLIDADO_HALLAZGO_F.md](INFORME_CONSOLIDADO_HALLAZGO_F.md) e [INDICE_EVIDENCIAS_HALLAZGO_F.md](INDICE_EVIDENCIAS_HALLAZGO_F.md). Los JSON primarios no están presentes en este checkout y esos hashes no se recalculan aquí. Los rótulos dinámicos `PASS_LIMITED...` se mantienen como evidencia reportada en su alcance histórico; no son estados de esta matriz estática.

**Dictamen global de Hallazgo F: `UNKNOWN`. No se declara el hallazgo cerrado ni aprobado.**

## 8. Continuidad del diseño de evidencia propuesto en `e406`

Esta tabla conserva el alcance del diseño futuro de la propuesta anterior sin mezclarlo con los estados estáticos de §3 ni convertirlo en autorización para ejecutar pruebas. La recuperación de los detalles estáticos por motor está desarrollada en [AUDITORIA_ESTATICA_COMPARATIVA_CINCO_MOTORES.md, §10](AUDITORIA_ESTATICA_COMPARATIVA_CINCO_MOTORES.md#10-adenda-de-continuidad-de-la-auditoría-estática-de-e406).

| ID histórico de `e406` | Alcance futuro que se mantiene | Correspondencia en esta matriz |
|---|---|---|
| C0 | Identidad de motor/harness/fixture/reporte, ID/hora, entorno, schema, argv/configuración y logs completos. Distinguir artefacto primario y hash reportado externamente. | D0; fuentes §2. Los siete hashes JSON quedan en las adendas; el archivo primario no se incorpora por este registro. |
| A1 | Owners/weakrefs disponibles, retornos y referencias fuertes, `ndarray.base`/`memoryview.obj`, objetos no instrumentables. | F-A1/F-A3; D5. |
| A2 | Temporales STFT/FFT, vistas, máscaras, buffers OLA y buffers internos por chunk; no deducir owner desde un nombre local. | F-A3; D5. |
| B1 | Readers SoundFile de mix/guías, wrapper frente a fd y backing, registro de aperturas/cierres por par. | F-A2/F-B1/F-B2; D1. |
| B2 | Referencias externas y callbacks opcionales (`hrv`/`hri`, callbacks OLA), separadas por escenario y motor. | F-A1/F-A2/F-B1; D1/D3. Marcar `NOT_APPLICABLE` solo cuando fuente y escenario lo demuestren. |
| B3 | Writers SDV/SDI y de candidatos, segunda apertura, `write`, `flush`, `.close`, WAV y handle nativo. | F-A2/F-B1/F-B2; D2. |
| M1/M2 | Maps de escritura `open_memmap` y maps de lectura `mmap_mode="r"`/PNG como recursos distintos, con backing y persistencia. | F-A3/F-B2; D4. Para el memmap de escritura v3, `NOT_APPLICABLE`. |
| L1 | Tee, stdout/stderr, logs, manifest, provenance e informes; distinguir core directo de `main`. | F-A2/F-B3; D0/D3 y auditoría §10. |
| D1 | Directorios `partial`/`final`/`aborted`, `masks/`, `candidates/`, `png/`, rename y hashes de artefactos; preservar la evidencia. | F-B3; D0/D4/D6. |
| X1/X2/X3 | Adquisición parcial; errores en `flush`/`close`; interrupción durante adquisición, proceso y cierre, con lista de acciones de cleanup intentadas. | F-A2/F-A3/F-B3; D1/D2/D4/D6. |
| N1 | Estado nativo de libsndfile, descriptores y mappings del kernel; registrar como `UNKNOWN_NOT_INSPECTED` cuando la sonda no esté disponible. | F-B2; D1/D4. |
| R1 | Ruta exacta (`main`, `run_experiment`, `run_processing`, `_run_core`), flags y diferencias de preflight. | F-B3 y auditoría §10.3; D0/D3. |

### Criterios dinámicos históricos: conservar como propuesta, no como veredicto actual

La propuesta de `e406` separaba los siguientes criterios de `PASS_LIMITED`/`FAIL`; se registran aquí como criterios **sugeridos entonces**, no como resultados nuevos ni como aprobación técnica:

- **F-A `PASS_LIMITED`:** solo el conjunto de objetos/owners declarado para ese escenario, con cobertura y weakrefs disponibles, no sigue vivo después de la frontera de liberación y de retirar las referencias fuertes del harness. No usar `gc.collect()`; si un objeto no admite weakref o el resultado no es decidible, `UNKNOWN`.
- **F-A `FAIL`:** una captura atribuible persiste tras la frontera definida y reaparece en la repetición establecida, con owner/path documentado.
- **F-B `PASS_LIMITED`:** cadenas seleccionadas completas, backing conocido, cierre del wrapper observado y sondas nativas/OS previstas disponibles; limitar la afirmación al motor, modo y artefactos observados.
- **F-B `UNKNOWN`:** base/owner no reconocido, fd/map no observable, fallo de instrumentación, cierre incompleto o recurso nativo no medido. `flush()` y `del mm` no son prueba de cierre del mapping.
- **PASS global:** no es criterio de un harness individual. Hallazgo F continúa `UNKNOWN` hasta que Cris y la autoridad final definan un criterio común y exista evidencia primaria suficiente para las cinco fuentes/rutas.

Toda la secuencia es futura y condicionada a autorización. En esta reconciliación no se ejecutaron motores/harnesses/pruebas, no se procesó audio, no se usó `gc.collect()` ni se activó `rmtree`, `TemporaryDirectory` u otra limpieza automática.
