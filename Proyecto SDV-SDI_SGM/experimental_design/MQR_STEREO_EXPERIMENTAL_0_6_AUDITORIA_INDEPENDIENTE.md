# Auditoría documental independiente — MQR Stereo Experimental 0.6

## 1. Identidad y control de la revisión

- **Repositorio:** `arielwilliam1986-source/SDV-SDI_SGM`
- **Fecha de auditoría:** `2026-12-05` (UTC).
- **Rama activa:** `arena/4da09b39-sdv-sdi-sgm`
- **HEAD del checkout local durante la revisión:** `b64f15ae8b28e46eef3c024dc62c85fe27c69494`; padres registrados en el objeto: `063017306f4b30e560b2e8b6c15371fb74b46951` y `e21013cd466ac1aeed20beeb9b18a2c62ae603d0`.
- **Punta remota consultada:** [`b288fc3ed1d10a23692e203ba7af2b260464c5a5`](https://github.com/arielwilliam1986-source/SDV-SDI_SGM/commit/b288fc3ed1d10a23692e203ba7af2b260464c5a5), padre `56d0a619fda1083cb91e80c2b6da0d51b04913d2`. Es descendiente del HEAD local; al verificarla, el checkout estaba 18 commits por detrás.
- **`main` remoto al verificar:** `b64f15ae8b28e46eef3c024dc62c85fe27c69494`.
- **Padre del commit que publica este informe:** `b288fc3ed1d10a23692e203ba7af2b260464c5a5` (punta remota de la rama antes de publicar; relación fast-forward desde el HEAD local).
- **Archivo recibido:** `/tmp/arena-coding-uploads/MQR STEREO EXPERIMENTAL v3.md`.
- **Identidad declarada por el contenido:** `MQR STEREO EXPERIMENTAL 0.6`, versión `0.6` (líneas 1 y 6). El sufijo `v3` del nombre del adjunto no se toma como versión del documento ni como referencia a un motor v3.
- **SHA-256 exacto de los bytes auditados, sin normalizar CRLF:** `40636b870ea0538595c87167095a830c4fa744c84cf498234d44080b88c79fd9`.
- **Tamaño/formato:** 18.039 bytes; 443 terminadores CRLF y última línea sin terminador (444 líneas lógicas).
- **Baseline protegido:** `Proyecto SDV-SDI_SGM/sdv_sdi_mqr_engine.py`.
- **SHA-256 declarado y comprobado en el checkout y en el árbol remoto `b288fc3`:** `5990ebe41177b62c57290a7b95a4a0408774878a7217341c40ab87d53737a479` — coincide.
- **Referencias versionadas usadas para continuidad:** especificación 0.3, SHA-256 `3d30df67afb4737ae7c3732c709d8c92c64590262b330fb9777edb26b72b061f`; auditoría Arena 0.4, SHA-256 `ec48c5fbf7ef35950ec2cb57e2738a1e51df39009e5b752fa7b1f0abad2f8b43`; informe Arena 0.5, SHA-256 `81ec5500b6ea20706be104720c3dc41275ed9770afb69e96082ec602f65f595e`.
- **Ruta de este informe:** `Proyecto SDV-SDI_SGM/experimental_design/MQR_STEREO_EXPERIMENTAL_0_6_AUDITORIA_INDEPENDIENTE.md`.
- **Estado:** `REVIEW_COMPLETE — IMPLEMENTATION_NOT_EXECUTED`; audio `AUDIO_NOT_PROCESSED`; pruebas/oráculos/benchmarks `NOT_EXECUTED`; aprobación de implementación `NOT_GRANTED`.

> El informe identifica el adjunto por hash; no se encontró una copia versionada de 0.6 en el árbol de la punta remota consultada. Los antecedentes 0.3–0.5 se usaron solo para verificar continuidad, IDs, decisiones del baseline y afirmaciones históricas; no sustituyen los bytes auditados.

## 2. Dictamen requerido

# `NOT_READY_FOR_DOCUMENTARY_APPROVAL`

La revisión es exclusivamente estática. 0.6 mejora aspectos importantes de 0.5: escribe la precedencia propuesta de estados, distingue ejecución exploratoria de certificación, especifica `K_pair=min(K_vocal,K_instrumental)`, prohíbe descartar parejas neutralizadas, rechaza `N=0`, separa fase con máscara positiva de fase indefinida con máscara cero y declara los estados iniciales `NOT_EXECUTED`/`NOT_GRANTED`.

No obstante, el contrato central de separación no incluye la fórmula de máscara ni la ecuación complementaria/reconstrucción; `PER_CHANNEL_ONLY` sigue sin formas/ejes de datos; la regla de confianza no define el caso de una sola pareja; la matriz T1–T13 falta y además redefine en conflicto los IDs de pruebas de 0.3; el manifiesto admite expresamente que aún no tiene JSON Schema; y la sección de `mono_downmix()` da un total y categorías generales, no el inventario que 0.6 exige. También quedan sin cerrar parámetros STFT/formatos, fórmulas de métricas y ciclo de vida de recursos. No se localizó un informe Arena independiente de 0.3 ni auditorías CodeRabbit independientes 0.3–0.5; tampoco hay constancia verificable de aprobación del propietario.

El resultado **no** aprueba implementación, certificación ni experimentación y no concede autorización para ejecutar pruebas u oráculos.

## 3. Método, fuentes y límites

Se verificaron estáticamente los bytes exactos del adjunto, el hash del baseline y el árbol de la rama remota. Se consultaron la especificación versionada 0.3, la auditoría Arena 0.4 y el informe Arena 0.5 para contrastar IDs, requisitos, hallazgos anteriores y continuidad. Los títulos T1–T13 se conservan como **tests históricos** según el plan 0.3 (§16, líneas 403–523); no se renombran como IDs de requisitos.

En el árbol versionado consultado se localizaron la especificación 0.3 y auditorías Arena 0.4 y 0.5; no se localizó un informe Arena independiente de 0.3 ni informes/revisiones CodeRabbit independientes de 0.3, 0.4 o 0.5. Esta ausencia en el checkout/refs consultados no demuestra que no existan fuera de ellos. El documento 0.3 sí registra `Diseño CodeRabbit=REVIEWED` y `Comparación técnica=COMPLETED`, pero declara que son estados suministrados por el usuario, no comprobaciones realizadas en ese documento (línea 24; estado, líneas 598–603). Por tanto, el contenido y conclusiones de una revisión CodeRabbit independiente quedan `NO VERIFICADO`; no se infieren.

No se ejecutó código del proyecto, motor, self-test, prueba, oráculo, DSP, benchmark ni procesamiento de audio. Sí se ejecutó un pequeño fragmento Python local exclusivamente para contar los terminadores CRLF y comprobar si el adjunto acababa en salto de línea; no ejecutó ni importó el proyecto. No se accedió a audio para probar el diseño. El baseline, EVO, v3, `main` y los documentos históricos no se modificaron. No se formulan hipótesis de comportamiento basadas en ejecución; lo que no se pudo establecer por lectura se etiqueta `NO VERIFICADO` o `UNKNOWN`.

### Referencias de línea

| Ref. | Fuente | Uso |
|---|---|---|
| S | Adjunto exacto `MQR STEREO EXPERIMENTAL v3.md`, SHA-256 `40636b87…b88c79fd9` | Las referencias S son líneas del adjunto original con CRLF. |
| B1 | [`sdv_sdi_mqr_engine.py`, constantes y validadores](../sdv_sdi_mqr_engine.py#L218-L258), [validadores](../sdv_sdi_mqr_engine.py#L518-L575) | Canales/SR/subtipos, FFT/hop, precisión y defaults históricos. |
| B2 | [`PairMeta`/`load_manifest`](../sdv_sdi_mqr_engine.py#L597-L658) | Manifiesto MQR histórico. |
| B3 | [`analyze_alignment`](../sdv_sdi_mqr_engine.py#L853-L931) | Downmix mono, clasificación y memoria del diagnóstico. |
| B4 | [`stream_level_stats`](../sdv_sdi_mqr_engine.py#L938-L968), [`analyze_guide_scale`](../sdv_sdi_mqr_engine.py#L970-L1008) | Downmix y diagnóstico de escala. |
| B5 | [`FramePlan`/STFT](../sdv_sdi_mqr_engine.py#L1015-L1073), [`compute_vocal_mask`](../sdv_sdi_mqr_engine.py#L1166-L1175) | K(N), geometría y fórmula histórica de máscara. |
| B6 | [`confidence_and_disagreement`/`consensus_from_masks`](../sdv_sdi_mqr_engine.py#L1350-L1412) | Fórmulas y caso degenerado del baseline. |
| B7 | [`CandidateMetrics`](../sdv_sdi_mqr_engine.py#L1759-L1838) | Agregaciones y métricas temporales mono. |
| B8 | [`CandidateRunner.close`](../sdv_sdi_mqr_engine.py#L1970-L2010), [`_run_core` y cleanup](../sdv_sdi_mqr_engine.py#L2227-L2312), [`finally`/cierre normal](../sdv_sdi_mqr_engine.py#L2455-L2469) | Apertura y liberación estática de recursos. |
| B9 | [`_run_core`: downmix, D1 y máscaras aplicadas](../sdv_sdi_mqr_engine.py#L2320-L2347), [aplicación al Mix](../sdv_sdi_mqr_engine.py#L2395-L2422) | Ruta central del baseline. |
| B10 | [`post_wav_identity`](../sdv_sdi_mqr_engine.py#L2534-L2591) | Validación post-WAV mono. |
| H3 | [0.3, plan histórico T1–T13](https://github.com/arielwilliam1986-source/SDV-SDI_SGM/blob/b288fc3ed1d10a23692e203ba7af2b260464c5a5/Proyecto%20SDV-SDI_SGM/experimental_design/MQR_STEREO_EXPERIMENTAL_0_3_ESPECIFICACION_TECNICA.md#L403-L523) | Identidad exacta de los trece tests. |
| H4 | [Auditoría Arena 0.4, crosswalk T1–T13](https://github.com/arielwilliam1986-source/SDV-SDI_SGM/blob/b288fc3ed1d10a23692e203ba7af2b260464c5a5/Proyecto%20SDV-SDI_SGM/experimental_design/MQR_STEREO_EXPERIMENTAL_0_4_AUDITORIA_INDEPENDIENTE.md#L257-L282) | Continuidad de IDs y brechas documentadas. |
| H5 | [Auditoría Arena 0.5, H04–H14 y matriz](https://github.com/arielwilliam1986-source/SDV-SDI_SGM/blob/b288fc3ed1d10a23692e203ba7af2b260464c5a5/Proyecto%20SDV-SDI_SGM/experimental_design/MQR_STEREO_EXPERIMENTAL_0_5_AUDITORIA_INDEPENDIENTE.md#L116-L269) | Consenso, D1, alineación, manifiesto, métricas, recursos, fase y trazabilidad. |

## 4. Hallazgos numerados

### H01 — Falta la fórmula que define la separación y la reconstrucción

- **Severidad:** `CRÍTICA`
- **Clasificación:** `HECHO COMPROBADO` · `CORRECCIÓN NECESARIA`
- **Ubicación exacta:** 0.6 §§4.1–4.4, líneas 69–106; §6, líneas 145–171; §9, líneas 190–198.
- **Evidencia:** §4 define los consensos sobre máscaras ya existentes; §6 solo da los casos especiales `M_i=0.5` y `M_i=0`; §9 habla de fase y conservación del canal, pero no formula la máscara general ni SDV/SDI. El baseline define `Mv=V^power/(V^power+I^power+epsilon)` en B5, líneas 1166–1174, y aplica la máscara/complemento a la STFT compleja del Mix en B9, líneas 2415–2418. El antecedente 0.3 y la auditoría 0.5 también documentan esa fórmula.
- **Explicación técnica:** Sin definir `V`, `I`, magnitudes por guía/canal/bin/frame, `power`, `epsilon`, `Mv`, `Mi=1-Mv` y su sustitución por el consenso, no queda especificado qué decide la separación ni qué se reconstruye. No se debe asumir que una referencia genérica a “parámetros históricos” reemplaza la ecuación.
- **Corrección documental concreta:** incluir las ecuaciones de magnitudes, máscara individual, complemento y reconstrucción desde el Mix del mismo canal; especificar cómo se insertan las máscaras consensuadas y qué configuración efectiva de `power`/`epsilon` se registra.
- **¿Requiere decisión del propietario?:** `PARCIAL`. La fórmula debe cotejarse con el baseline; la selección/aprobación de defaults efectivos requiere autorización explícita.

### H02 — `PER_CHANNEL_ONLY` no tiene contrato dimensional verificable

- **Severidad:** `CRÍTICA`
- **Clasificación:** `HECHO COMPROBADO` · `RIESGO` · `CORRECCIÓN NECESARIA`
- **Ubicación exacta:** §2, líneas 40–55; criterios §16.1–16.2, líneas 317–318.
- **Evidencia:** se describen recorridos conceptuales L y R y un oráculo futuro, pero no se fijan formas, orden de ejes, shapes de STFT/máscara/confianza/pesos/consenso/memmap, ni índices de guías/modelos. En el baseline las guías se downmixean en `_run_core()` (B9, líneas 2325–2330) y una máscara 2D se difunde a todos los canales del Mix (B9, líneas 2415–2418); esto es evidencia del comportamiento de referencia, no de una futura variante.
- **Explicación técnica:** “Un canal no altera el otro” expresa una propiedad deseada, pero no permite revisar si el eje canal se mezcló con el de pares, modelos o bins, ni demostrar el mapeo hasta el WAV. 0.6 declara que las dimensiones son criterio de aceptación, sin especificarlas.
- **Corrección documental concreta:** definir en una tabla cada tensor desde lectura hasta reconstrucción, ejes con nombres/índices y correspondencias canal–par–modelo; especificar qué intermediarios y perturbaciones L/R constituyen evidencia suficiente del oráculo.
- **¿Requiere decisión del propietario?:** no para identificar la omisión; la aprobación del contrato resultante sí corresponde al propietario.

### H03 — El caso de una sola pareja deja indefinida la confianza ponderada

- **Severidad:** `ALTA`
- **Clasificación:** `HECHO COMPROBADO` · `RIESGO` · `CORRECCIÓN NECESARIA`
- **Ubicación exacta:** §4.3, líneas 81–95; §4.4, líneas 97–106.
- **Evidencia:** `c_i=1-mean_{j!=i}(|M_i-M_j|)` opera sobre un conjunto vacío cuando hay una sola pareja; 4.4 permite `una sola pareja válida` únicamente si se documenta el comportamiento degenerado, pero no lo define. El baseline resuelve explícitamente `N=1`: confianza 1, desacuerdo 0 y consenso ponderado igual a la única máscara (B6, líneas 1350–1365 y 1382–1412).
- **Explicación técnica:** “Documentarlo” aparece como condición, no como regla ejecutable. Aunque “local” sugiere una confianza por bin/frame, 0.6 no declara expresamente el shape/ejes del resultado `c_i` ni de la normalización de pesos; tampoco acota “pareja inválida” por rol/canal. La media igualitaria y la mediana pueden degenerar a una máscara, pero la confianza leave-one-out requiere un caso explícito.
- **Corrección documental concreta:** declarar por método el resultado para una pareja, con cero/más de una pareja; definir validez por archivo/rol/canal y si una sola falla rechaza toda la entrada; fijar el eje sobre el que se calcula `c_i` y normalizan pesos. La fórmula de 0.6 es compatible con el piso `1e-6` y exponente `1.0` del baseline, una vez acotadas las máscaras válidas.
- **¿Requiere decisión del propietario?:** `SÍ` para confirmar el default de `confidence_weighted_mean` ya marcado como propuesta; el caso degenerado debe quedar documentalmente definido antes de cualquier uso.

### H04 — Se cambia el significado histórico de T1–T13 y se contradice el propio texto

- **Severidad:** `CRÍTICA`
- **Clasificación:** `HECHO COMPROBADO` · `CORRECCIÓN NECESARIA`
- **Ubicación exacta:** §15, líneas 293–311; encargo §11, línea 401.
- **Evidencia:** §15 llama T1–T13 “identificadores de requisitos del plan versionado 0.3” (línea 295), pero a continuación prohíbe reinterpretar “identificadores de pruebas históricas” como requisitos T1–T13 (línea 307). El documento 0.3 titula su sección §16 “Plan de pruebas futuro — T1–T13, no ejecutadas” (líneas 403–405) y define cada T como un test con objetivo, entrada, procedimiento, resultado esperado, PASS y fallo (líneas 407–523). La auditoría Arena 0.4 los llama “Test 0.3” (líneas 260–276) y la 0.5 conserva los títulos de pruebas históricas.
- **Explicación técnica:** no hay en el plan 0.3 un conjunto distinto de IDs de requisitos T1–T13 que permita sostener la primera frase. La discrepancia invierte la semántica de trazabilidad y puede convertir tests no ejecutados en requisitos aparentemente satisfechos.
- **Corrección documental concreta:** conservar T1–T13 como IDs de tests de 0.3; si se necesitan IDs de requisitos de diseño, crear una nomenclatura distinta y un crosswalk que relacione requisitos con tests sin renombrar, reemplazar ni marcar PASS a los históricos.
- **¿Requiere decisión del propietario?:** `PARCIAL`. La corrección de la historia verificable no requiere decisión; la creación de otra nomenclatura/organización de requisitos sí debe aprobarla el propietario.

### H05 — La matriz trazable que 0.6 exige no está incluida

- **Severidad:** `ALTA`
- **Clasificación:** `HECHO COMPROBADO` · `CORRECCIÓN NECESARIA`
- **Ubicación exacta:** §15, líneas 293–311; criterios §16.8, líneas 313–328.
- **Evidencia:** §15 anuncia los campos de la matriz, pero el documento pasa directamente de esa sección a §16; no hay filas T1–T13. §16.8 exige trazabilidad y criterios verificables como condición de completitud. El presente informe añade un crosswalk documental en §6, sin declararlo PASS ni sustituir la tabla requerida en la especificación.
- **Explicación técnica:** una lista de columnas no proporciona el requisito exacto, su sección, componente, evidencia, aceptación ni estado por cada ID. Por el hallazgo H04, la matriz tampoco puede etiquetar como requisito lo que 0.3 define como test.
- **Corrección documental concreta:** incorporar una matriz T1–T13 completa, con los títulos y semántica de test preservados, sección 0.6 relacionada, evidencia documental requerida, criterio de aceptación y estado `UNKNOWN`/`NOT_EXECUTED` cuando corresponda.
- **¿Requiere decisión del propietario?:** no para incluir el crosswalk histórico; sí si se pretenden crear IDs nuevos de requisitos.

### H06 — Alineación: buena precedencia propuesta, pero mapping de `ERROR`/`UNKNOWN` necesita cierre

- **Severidad:** `MEDIA`
- **Clasificación:** `HECHO COMPROBADO` · `PROPUESTA` · `DECISIÓN PENDIENTE DEL PROPIETARIO`
- **Ubicación exacta:** §§5–5.2, líneas 108–143; tabla de estados, líneas 132–139.
- **Evidencia:** 0.6 conserva los umbrales y `abs(int(round(sub)))` del baseline; establece la precedencia explícita `ERROR > MISALIGNED > UNKNOWN > WARNING > ALIGNED`; `ERROR` no admite excepción; `WARNING` permite exploración pero no certifica; `ALIGNED` solo queda elegible; y toda política queda pendiente del propietario. Los umbrales numéricos coinciden con `ALIGNED_TOL_SAMPLES=1`, `MISALIGNED_TOL_MS=10.0` a 44.100 Hz y el clasificador del baseline (B1, líneas 249–255; B3, líneas 910–930).
- **Explicación técnica:** la precedencia sí resuelve el orden de estados mixtos. Aún se solapan las descripciones: una excepción/cálculo imposible es `ERROR`, mientras la imposibilidad de calcular o verificar es `UNKNOWN`. Debe precisarse qué evidencia faltante produce `UNKNOWN` y qué fallo real produce `ERROR`, sobre todo en agregación por activo, rol, pareja y canal. La tabla de §5.2 además está escrita como texto con pipes, sin separador de tabla Markdown.
- **Corrección documental concreta:** definir el mapping de causas a `ERROR` o `UNKNOWN`, la agregación sobre todos los activos requeridos y el registro del estado original tras override; maquetar la tabla correctamente. Mantener por separado diagnóstico, admisión y certificación.
- **¿Requiere decisión del propietario?:** `SÍ`; la precedencia y el régimen excepcional están declarados como propuestas pendientes.

### H07 — D1 mejora respecto de 0.5; precisar intervalo de índices y preflight

- **Severidad:** `MEDIA`
- **Clasificación:** `HECHO COMPROBADO` · `RIESGO` · `CORRECCIÓN NECESARIA`
- **Ubicación exacta:** §6, líneas 145–171.
- **Evidencia:** para `N>0`, `K(N)` coincide con `FramePlan.K` del baseline (B5, líneas 1022–1037). `K_pair=min(K_vocal,K_instrumental)` equivale a neutralizar desde que cualquiera deja de cubrir; neutralizar antes del consenso y no omitir parejas está expresamente indicado. La consideración de ventanas parciales como cubiertas coincide con el comportamiento histórico de `f<K(N)`; el baseline, sin embargo, no rechaza expresamente `frames=0` en sus validadores (B1, líneas 518–574).
- **Explicación técnica:** 0.6 cierra gran parte de la ambigüedad D1 previa y la fórmula no presenta contradicción para entradas no vacías. Para un contrato verificable aún conviene declarar el intervalo de índices (p. ej. `0 <= frame < K_pair`), su anclaje temporal/plan STFT y que el rechazo `N=0` ocurre antes de calcular `K` o abrir mapas.
- **Corrección documental concreta:** fijar el intervalo por pareja/canal y orden de preflight; conservar las reglas actuales de neutralización y no descarte.
- **¿Requiere decisión del propietario?:** no para expresar el intervalo; cualquier cambio respecto de la fórmula histórica requeriría aprobación.

### H08 — Manifiesto: 0.6 reconoce que aún no hay JSON Schema validado

- **Severidad:** `ALTA`
- **Clasificación:** `HECHO COMPROBADO` · `NO VERIFICADO` · `CORRECCIÓN NECESARIA`
- **Ubicación exacta:** §§3 y 11, líneas 57–67 y 215–237; criterio §16.6, línea 322.
- **Evidencia:** §11 dice expresamente que la lista es contrato mínimo propuesto, no un esquema validado (línea 237). Enumera `pair_id`, roles, hashes, canales y fuente L/R, pero no presenta JSON Schema, tipos, patrones, cardinalidades, unicidad efectiva, relaciones entre archivos ni respuestas de validación.
- **Explicación técnica:** exigir un orden explícito no verifica por sí mismo que el canal 0 sea L; 0.6 reconoce correctamente que el hash solo fija bytes. El tipo de fuente admisible para atestar orden, su procedencia, y el fail-closed concreto no están definidos. Tampoco se especifica allowlist de contenedores/subtipos por rol; el baseline acepta Mix WAV con subtipos `PCM_16`, `PCM_24`, `PCM_32` o `FLOAT`, y guías WAV/FLAC sin allowlist de subtipo (B1, líneas 218–224; B1, líneas 518–574), además de permitir mono con advertencia, más laxo que la propuesta de dos canales.
- **Corrección documental concreta:** publicar el esquema versionado y reglas de validación por Mix/guía, incluyendo formatos/subtipos, SR/canales/frames, `pair_id`, roles, relación V/I, hashes, evidencia del orden real y resultado ante ausencia/contradicción. Mantener la política estéreo como ruta de variante, sin cambiar el baseline.
- **¿Requiere decisión del propietario?:** `SÍ` para aprobar qué fuentes pueden atestar el orden L/R y qué formatos se aceptan.

### H09 — Geometría STFT y parámetros efectivos no quedan fijados

- **Severidad:** `ALTA`
- **Clasificación:** `HECHO COMPROBADO` · `NO VERIFICADO` · `CORRECCIÓN NECESARIA`
- **Ubicación exacta:** §§4.4 y 10, líneas 97–106 y 200–213; criterios §16.2/16.9, líneas 318 y 325.
- **Evidencia:** 0.6 enumera cuatro constantes de precisión que coinciden con el baseline (`MASK_SAVE_DTYPE=float32`, `MASK_PRECISION=float64`, `SOURCE_PRECISION=float64`, `OUTPUT_SUBTYPE=FLOAT`; B1, líneas 230–242 y 273). A la vez, pide preservar `power`/`epsilon` sin escribir sus valores, y no fija FFT, hop, ventana, padding, OLA, chunking ni defaults. El baseline define `POWER_DEFAULT=2.0`, `EPSILON_DEFAULT=1e-9`, `N_FFT_ALLOWED=(2048,4096,8192)`, `N_FFT_DEFAULT=4096`, hop default 1024, Hann y `center=True` (B1, líneas 226–242).
- **Explicación técnica:** decir “no cambiar constantes” no identifica qué configuración es obligatoria o elegible ni el valor efectivo que se debe documentar. Tampoco deja fijada la geometría contra la que se evalúan `K(N)`, ventanas parciales y chunks.
- **Corrección documental concreta:** añadir una tabla normativa de valores históricos y opciones permitidas/defaults, distinguiendo dato de código de selección propuesta; incluir su serialización por corrida. No inventar ni cambiar valores.
- **¿Requiere decisión del propietario?:** `SÍ` para ratificar defaults/opciones que deban ser normativos; el contraste con el baseline es un hecho técnico.

### H10 — El inventario `mono_downmix()` está descrito como encargo, no entregado en 0.6

- **Severidad:** `ALTA`
- **Clasificación:** `HECHO COMPROBADO` · `RIESGO` · `CORRECCIÓN NECESARIA`
- **Ubicación exacta:** §12, líneas 239–256; criterios §16.7, línea 323.
- **Evidencia:** §12 indica que hay 11 llamadas en cinco zonas y que la auditoría debe reportar ubicación/destino, pero no lista las ocurrencias. El baseline tiene la definición en línea 445 y 11 llamadas directas listadas en §5 de este informe. La auditoría 0.5 ya había agrupado las mismas cinco funciones en su H14 (H5, líneas 235–253).
- **Explicación técnica:** las seis categorías nuevas de §12 no son mutuamente excluyentes ni mapean explícitamente la taxonomía histórica A–E de la auditoría 0.5; p. ej. `stream_level_stats()` es métrica y alimenta el análisis auxiliar de escala, mientras `post_wav_identity()` sirve a métricas y validación. No basta el conteo ni se deben borrar las llamadas auxiliares sin revisar su efecto.
- **Corrección documental concreta:** incorporar o referenciar una tabla versionada con las 11 ocurrencias individuales, función, entrada/salida, finalidad, clasificación 0.6, equivalencia con A–E y destino propuesto. El inventario estático de abajo satisface esta parte del encargo de auditoría, pero no afirma que el diseño esté implementado.
- **¿Requiere decisión del propietario?:** no para el inventario; la elección final de cuáles diagnósticos auxiliares conservar debe aprobarse antes de implementar.

### H11 — Métricas: campos requeridos, pero sin fórmulas ni reglas de validez

- **Severidad:** `MEDIA`
- **Clasificación:** `HECHO COMPROBADO` · `CORRECCIÓN NECESARIA`
- **Ubicación exacta:** §14, líneas 275–291; §16.10, línea 326.
- **Evidencia:** se enumeran L, R, agregado, estado, método, parejas, frames neutralizados, alineación y parámetros, pero no las fórmulas de RMS/error/SNR/energía agregada, tratamiento de silencio/no calculable o propagación del fallo/UNKNOWN de un canal.
- **Explicación técnica:** la regla “el agregado no puede ocultar” expresa una intención sin definir cómo se calcula ni qué estado se asigna. En el baseline, `CandidateMetrics.update_time()` downmixa Mix/SDV/SDI para métricas temporales (B7, líneas 1798–1829); `update_freq()` agrega sobre canales (B7, líneas 1759–1795), por lo que la variante requiere especificar las medidas por canal antes del agregado.
- **Corrección documental concreta:** fijar cada métrica y su denominador/dominio, fórmula de agregado, silencios/ceros/NA, estados y campos de procedencia; métricas mono, si existen, deben identificarse como auxiliares.
- **¿Requiere decisión del propietario?:** `PARCIAL`; la formulación técnica puede documentarse, pero la aprobación de métricas de aceptación compete al propietario.

### H12 — Memoria y ciclo de vida quedan diferidos a la implementación

- **Severidad:** `ALTA`
- **Clasificación:** `HECHO COMPROBADO` · `RIESGO` · `CORRECCIÓN NECESARIA`
- **Ubicación exacta:** §13, líneas 258–273; criterio §16.9, línea 325.
- **Evidencia:** 0.6 recomienda chunks, memmaps, buffers y secuencialidad, pero deja explícitamente para “la futura implementación” la propiedad, vida útil, cierre, liberación y excepciones. En el baseline, el diagnóstico de alineación concatena arrays mono completos (B3, líneas 875–905); `CandidateRunner.close()` descarta excepciones de cierre (B8, líneas 2001–2009); lectores se abren antes del `try` de procesamiento (B8, líneas 2303–2312). Esto es riesgo estático, no fuga medida.
- **Explicación técnica:** la condición de aceptación 16.9 pide contratos explícitos, mientras §13 deja el contrato de recursos sin definir. Decir que no se fija RSS arbitrario es correcto; no sustituye propiedad y cleanup.
- **Corrección documental concreta:** fijar ownership, orden de apertura/cierre, buffers y referencias, rutas de apertura parcial/error/interrupción, tratamiento de errores de cleanup y vistas vivas; separar estimación lógica de RSS medido. No atribuir mediciones ni cierres verificados.
- **¿Requiere decisión del propietario?:** no para definir el ciclo de vida; sí para cualquier límite/objetivo de RSS y entorno de aceptación.

### H13 — Los datos disponibles no permiten verificar una auditoría CodeRabbit ni aprobaciones del propietario

- **Severidad:** `MEDIA`
- **Clasificación:** `HECHO COMPROBADO` · `NO VERIFICADO` · `DECISIÓN PENDIENTE DEL PROPIETARIO`
- **Ubicación exacta:** encargo §0.6, líneas 364–369; estado 0.3, líneas 22–25 y 598–603; estado 0.6, líneas 330–342.
- **Evidencia:** la rama contiene la spec 0.3 y los informes Arena 0.4/0.5, pero no informes CodeRabbit 0.3/0.4/0.5. La única afirmación `CodeRabbit=REVIEWED` localizada está atribuida por el propio 0.3 a un estado suministrado por el usuario, no a una revisión reproducible. 0.6 se declara pendiente de validación del propietario y la lista disponible de PRs no muestra una revisión MQR que pueda aportar esos artefactos.
- **Explicación técnica:** no es posible contrastar conclusiones de CodeRabbit ni identificar decisiones “expresamente aprobadas” que no estén registradas en los documentos disponibles. No se toma el estado `REVIEWED` como prueba, ni se interpreta la ausencia como rechazo.
- **Corrección documental concreta:** adjuntar/vincular cada auditoría CodeRabbit pertinente con versión, fecha y hash, o marcarla `NO VERIFICADO`; mantener separadas propuestas, revisión y aprobación expresa del propietario.
- **¿Requiere decisión del propietario?:** `SÍ` para facilitar/confirmar fuentes y aprobaciones previas; hasta entonces, se conserva `NO VERIFICADO`.

### H14 — El requisito de clasificar afirmaciones no se aplica de forma completa

- **Severidad:** `MEDIA`
- **Clasificación:** `HECHO COMPROBADO` · `CORRECCIÓN NECESARIA`
- **Ubicación exacta:** §18, líneas 344–354; tabla de §5.2, líneas 132–139.
- **Evidencia:** §18 exige clasificar toda afirmación relevante, pero buena parte de las frases normativas/descriptivas de §§2–4, 6 y 11–16 no está etiquetada como hecho, propuesta, hipótesis, riesgo o no verificado. El estado global de borrador no sustituye ese etiquetado individual. La tabla de §5.2 usa pipes sin sintaxis de tabla.
- **Explicación técnica:** sin distinción visible, constantes observadas del baseline, reglas propuestas y propiedades aún no verificadas pueden leerse como si tuvieran el mismo estatus. El encabezado de borrador ayuda, pero §16.11 prohíbe presentar propuestas como hechos.
- **Corrección documental concreta:** etiquetar cada aseveración relevante o cada bloque homogéneo con una categoría y evidencia; convertir §5.2 a tabla Markdown válida. No elevar propuestas a `HECHO COMPROBADO`.
- **¿Requiere decisión del propietario?:** no para mejorar clasificación y formato; sí para aprobar propuestas técnicas.

## 5. Inventario estático de las 11 llamadas directas a `mono_downmix()`

El orden 1–11 de esta tabla es solo numeración local de ocurrencias, **no** nuevos IDs T1–T13. Se cuenta cada expresión de llamada; la definición de la función en línea 445 no es una llamada. Las categorías de 0.6 son las seis de §12 (S, líneas 243–250); donde se solapan, se indica clase primaria/secundaria. La columna A–E conserva el crosswalk de la auditoría Arena 0.5, no renumera pruebas.

| N.º | Función y línea exacta | Entrada → salida / finalidad | Categoría 0.6; A–E previa | Destino propuesto y riesgo |
|---:|---|---|---|---|
| 1 | `analyze_alignment()`, 885 | Bloque del Mix `(muestras, canales)` → mono para correlación/envolvente. | Alineación (3); B. | Conservar solo como referencia mono auxiliar; añadir L/R. Puede ocultar offsets específicos por canal; no desplaza audio. |
| 2 | `analyze_alignment()`, 887 | Bloque de guía vocal/instrumental → mono para diagnóstico de alineación. | Alineación (3); B. | Mismo destino que #1; añadir diagnóstico por canal y conservar la convención histórica. |
| 3 | `stream_level_stats()`, 952 | Bloque de Mix/guía → mono para RMS/energía consumidos por análisis de escala. | Métricas/diagnósticos (4) y escalado auxiliar (6); C. | Mantener solo como diagnóstico auxiliar si no decide máscaras; añadir estadísticas L/R. El promedio puede ocultar niveles distintos; `GUIDE_SCALE_COMPENSATION="none"` no autoriza aplicar factores. |
| 4 | `CandidateMetrics.update_time()`, 1805 | Región temporal Mix → mono para RMS, energía y error de identidad. | Métricas/diagnósticos (4); C. | Sustituir como métrica principal por valor L/R y agregado definido; un error puede cancelarse entre canales. |
| 5 | `CandidateMetrics.update_time()`, 1806 | Región temporal SDV → mono para métricas/correlaciones. | Métricas/diagnósticos (4); C. | Igual que #4; mono solo etiquetado como auxiliar. |
| 6 | `CandidateMetrics.update_time()`, 1807 | Región temporal SDI → mono para métricas/correlaciones. | Métricas/diagnósticos (4); C. | Igual que #4; reportar R/L por separado y agregado. |
| 7 | `_run_core()`, 2325 | Span de guía vocal → mono antes de STFT/magnitud/máscara. | Cálculo de máscaras (2); A. | **Sustituir** por cálculo separado L/R; esta llamada participa directamente en la decisión central. |
| 8 | `_run_core()`, 2326 | Span de guía instrumental → mono antes de STFT/magnitud/máscara. | Cálculo de máscaras (2); A. | **Sustituir** por cálculo separado L/R; no promediar con el otro canal. |
| 9 | `post_wav_identity()`, 2556 | Bloque releído del Mix → mono para residual de identidad. | Validación (5) y diagnóstico (4); C. | Añadir residual/validación por canal; mono no puede certificar mapeo estéreo. |
| 10 | `post_wav_identity()`, 2557 | Bloque releído de SDV → mono para residual de identidad. | Validación (5) y diagnóstico (4); C. | Añadir comprobación por canal y geometría; un swap/residual L/R puede ocultarse. |
| 11 | `post_wav_identity()`, 2558 | Bloque releído de SDI → mono para residual de identidad. | Validación (5) y diagnóstico (4); C. | Igual que #9–10; el resumen mono queda solo como auxiliar. |

**Recuento y zonas:** 11 llamadas directas en cinco funciones (`analyze_alignment`, `stream_level_stats`, `CandidateMetrics.update_time`, `_run_core`, `post_wav_identity`). No se encontró llamada directa adicional en reportes/visualización ni en el cuerpo de `run_self_test()`. El T7 interno del self-test entra indirectamente en `run_experiment()` y usa canales duplicados, por lo que no es evidencia de independencia L/R (H5, B15, líneas 3200–3234). `update_freq()` además agrega magnitudes/energía por canal sin llamar a `mono_downmix()`; debe identificarse como reducción indirecta y no sumarse al conteo directo.

## 6. Crosswalk de los T1–T13 históricos (sin reinterpretarlos)

Los nombres y los IDs siguientes son exactamente las pruebas del plan 0.3 (H3, líneas 403–523). Esta tabla es una revisión documental; **no** afirma que el diseño cumpla el criterio, no convierte tests en requisitos nuevos y no ejecuta nada.

| ID y título histórico exacto | Cobertura en 0.6 | Resultado de la trazabilidad documental |
|---|---|---|
| **T1. Integridad del baseline y aislamiento** | §§1, 16–17. | El hash del baseline está declarado y coincide; se prohíbe modificarlo. El test de hash/rutas continúa `NOT_EXECUTED`. |
| **T2. Comparación con MQR histórico** | §1 y exclusiones. | El baseline se llama referencia comparativa y no se declara ganador; faltan protocolo, campos de comparación y evidencia experimental, correctamente no ejecutados. `PARTIAL`. |
| **T3. Independencia efectiva L/R** | §§2, 16.1–2. | Se afirma flujo separado y oráculo futuro; sin dimensiones/ejes e intermediarios no puede verificarse la independencia. `PARTIAL / UNKNOWN`. |
| **T4. Correspondencia de máscaras y Mix** | §§2, 9, 11. | Se exige canal correspondiente y orden L/R, pero faltan ecuación de máscara/reconstrucción, shapes y esquema de atestación. `PARTIAL / UNKNOWN`. |
| **T5. Conservación de geometría estéreo** | §§9, 14. | La condición de fase estrictamente positiva es correcta; no hay métricas espaciales nombradas ni criterios/tolerancias. `PARTIAL`. |
| **T6. Validación de los tres consensos** | §4. | Media, mediana y confianza ponderada están descritas y en general coinciden con el baseline; el caso N=1 y validez punto a punto siguen sin definición. `PARTIAL`. |
| **T7. Alineación y D1** | §§5–6. | Umbrales/precedencia y D1 mejoran respecto de omisiones anteriores; queda mapping ERROR/UNKNOWN, autoridad del override y límite de índice/preflight. `PARTIAL`. |
| **T8. Complementariedad y precisión** | §§4, 9–10. | Precisión histórica contrastable y fase matizada; falta fórmula `Mv`, complemento/reconstrucción y tolerancias. `INCOMPLETO`. |
| **T9. Métricas L/R y agregadas** | §14. | Se exigen campos por canal/agregados, pero no fórmulas, agregación ni estados de silencio/error. `PARTIAL`. |
| **T10. Silencios y casos límite** | §§4.4, 6. | N=0 y ceros cubiertos/fuera de cobertura están distinguidos; faltan reglas de finitud/overflow y de validez exacta por activo/canal. `PARTIAL`. |
| **T11. Procesamiento por bloques** | §§8, 13. | Se prefiere chunking y buffers acotados, pero no se fija geometría STFT/OLA, fronteras ni equivalencia. `PARTIAL`. |
| **T12. Memoria, disco y liberación** | §13. | RSS lógico/medido se distingue, pero lifecycle/ownership/cleanup se delega a implementación futura. `INCOMPLETO`. |
| **T13. Procedencia y trazabilidad** | §§11, 14–17. | Lista mínima de inputs y estados, pero sin JSON Schema validado ni contrato completo de resultados/configuración. `PARTIAL / UNKNOWN`. |

**Estado de ejecución:** los 13 tests históricos permanecen `NOT_EXECUTED`. Los estados de la tabla son solo cobertura documental de 0.6, no PASS.

## 7. Aciertos estáticos y decisiones todavía no aprobadas

1. **HECHO COMPROBADO:** el SHA declarado del baseline coincide. Las constantes de precisión y `OUTPUT_SUBTYPE` enumeradas en §10 coinciden con el código.
2. **HECHO COMPROBADO:** los umbrales `ALIGNED`/`WARNING`/`MISALIGNED`, frecuencia y regla de redondeo reproducen los históricos. La nueva precedencia está escrita como propuesta, no como decisión ya aprobada.
3. **HECHO COMPROBADO:** `K(N)` coincide con la geometría `FramePlan` para entradas no vacías; `K_pair=min(...)` corresponde al criterio histórico de neutralizar cuando termina cualquiera de las dos guías.
4. **HECHO COMPROBADO:** §9 limita correctamente la preservación de fase a máscara estrictamente positiva; máscara cero produce coeficiente cero sin fase definida.
5. **PROPUESTA:** rechazo de parejas inválidas, dos canales obligatorios, fuente verificable de orden L/R, default de consenso y precedente de estados. Su inclusión no equivale a validación del propietario.
6. **NO VERIFICADO:** pruebas de independencia, alineación por canal, D1, memoria, métricas y precisión. No se ejecutaron ni midieron.

## 8. Correcciones documentales requeridas antes de aprobación

1. Añadir la fórmula de máscara por guía/canal, `power`/`epsilon`, complemento y ecuaciones SDV/SDI desde Mix.
2. Especificar dimensiones/ejes e invariantes desde lectura hasta consenso, aplicación y salida.
3. Cerrar la fórmula local del consenso, normalización por bin/frame, tratamiento N=1, validez de parejas y política del método de salida; someter el default propuesto a decisión del propietario.
4. Corregir la semántica T1–T13 para conservarlos como tests históricos; añadir matriz completa y separar cualquier ID nuevo de requisito.
5. Cerrar mapping de ERROR/UNKNOWN y decisiones de override/certificación con autoridad propietaria; preservar estado original y no certificar `WARNING`/excepciones.
6. Explicitar la cobertura por índices `0 <= frame < K_pair`, preflight de `N=0` y geometry usada; mantener neutralización antes del consenso y no descartar parejas.
7. Publicar JSON Schema, política de formatos, regla verificable de atestación L/R y vinculación de hashes a pares/roles.
8. Fijar FFT/hop/ventana/padding/OLA/chunks y parámetros/defaults permitidos únicamente tras contraste con baseline y decisión correspondiente.
9. Completar fórmulas/estados de métricas por canal y agregado; no permitir que el agregado o el mono escondan `ERROR`/`UNKNOWN`.
10. Documentar ownership, buffers, vida útil y cleanup ante éxito, aperturas parciales, errores e interrupciones; no atribuir RSS ni recursos medidos sin medición autorizada.
11. Integrar el inventario individual de 11 llamadas y un crosswalk entre las seis categorías 0.6 y A–E históricas.
12. Adjuntar hashes o referencias de las auditorías CodeRabbit y de las decisiones aprobadas que se quieran tratar como evidencia; si no se aportan, conservar `NO VERIFICADO`.
13. Aplicar explícitamente las etiquetas `HECHO COMPROBADO`, `PROPUESTA`, `HIPÓTESIS`, `RIESGO` o `NO VERIFICADO` a las afirmaciones relevantes.

## 9. Estado final

- **Dictamen:** `NOT_READY_FOR_DOCUMENTARY_APPROVAL`
- **Revisión:** `REVIEW_COMPLETE — IMPLEMENTATION_NOT_EXECUTED`
- **Audio:** `AUDIO_NOT_PROCESSED`
- **Pruebas T1–T13/oráculos:** `TESTS_NOT_EXECUTED`
- **Implementación:** `NOT_AUTHORIZED_FOR_IMPLEMENTATION`
- **Certificación:** `NOT_GRANTED`
- **Baseline:** hash verificado; no modificado.
- **Especificaciones 0.1–0.5 y auditorías anteriores:** conservadas sin modificación.
- **Decisiones del propietario no registradas:** `NO VERIFICADO / PENDING`; no inferidas.

Este informe es una auditoría del adjunto 0.6 identificado por hash y de evidencia estática del baseline. No constituye aprobación de implementación, certificación ni permiso para ejecutar código, motores, tests, oráculos o audio.
