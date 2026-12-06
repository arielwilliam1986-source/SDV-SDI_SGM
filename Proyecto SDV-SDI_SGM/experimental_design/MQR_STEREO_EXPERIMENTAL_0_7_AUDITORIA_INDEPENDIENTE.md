# Auditoría documental independiente — MQR Stereo 0.7

## 1. Identidad y control de la revisión

- **Repositorio:** `arielwilliam1986-source/SDV-SDI_SGM`
- **Fecha de auditoría:** `2026-12-05` (UTC).
- **Rama activa:** `arena/4da09b39-sdv-sdi-sgm`.
- **HEAD al iniciar la revisión:** `1d953cdec96c225c5ec32f223a4a6a879bf01fd5` (informe 0.6); `main` observado: `b64f15ae8b28e46eef3c024dc62c85fe27c69494`.
- **Fuente auditada:** `/tmp/arena-coding-uploads/MQR STEREO EXPERIMENTAL v7.md`.
- **Identidad en el contenido:** `MQR STEREO 0.7 — ESPECIFICACIÓN TÉCNICA CONSOLIDADA` (líneas 1–7). El nombre `v7` del archivo coincide con 0.7; no se confunde con el baseline ni con otra versión del motor.
- **SHA-256 exacto de la fuente auditada:** `95e092e60ce788ccbabe84fe574213db2ce1358ee91218c15d806eb1d4546a15`.
- **Estado de versionado de la fuente:** el texto 0.7 se recibió como adjunto; no había copia 0.7 versionada en el HEAD inicial.
- **Baseline protegido:** `Proyecto SDV-SDI_SGM/sdv_sdi_mqr_engine.py`.
- **SHA-256 esperado y observado:** `5990ebe41177b62c57290a7b95a4a0408774878a7217341c40ab87d53737a479` — coincide.
- **Documentos históricos usados:**
  - Especificación 0.3: `Proyecto SDV-SDI_SGM/experimental_design/MQR_STEREO_EXPERIMENTAL_0_3_ESPECIFICACION_TECNICA.md`; SHA-256 `3d30df67afb4737ae7c3732c709d8c92c64590262b330fb9777edb26b72b061f`.
  - Auditoría Arena 0.4: SHA-256 `ec48c5fbf7ef35950ec2cb57e2738a1e51df39009e5b752fa7b1f0abad2f8b43`.
  - Auditoría Arena 0.5: SHA-256 `81ec5500b6ea20706be104720c3dc41275ed9770afb69e96082ec602f65f595e`.
  - Auditoría Arena 0.6: SHA-256 `7994e3e67038fc6d7e1ebbd92a479459f115e1251200916d7dbf2569f1aaafd3`.
  - Fuente 0.6 de la auditoría anterior (adjunto llamado `MQR STEREO EXPERIMENTAL v3.md`, cuyo contenido declara versión 0.6): SHA-256 `40636b870ea0538595c87167095a830c4fa744c84cf498234d44080b88c79fd9`.
- **Ruta de este informe:** `Proyecto SDV-SDI_SGM/experimental_design/MQR_STEREO_EXPERIMENTAL_0_7_AUDITORIA_INDEPENDIENTE.md`.
- **Estados de esta tarea:** `REVIEW_COMPLETE — IMPLEMENTATION_NOT_EXECUTED`; audio `AUDIO_NOT_PROCESSED`; pruebas T1–T13, motores y oráculos `NOT_EXECUTED`; aprobación de implementación `NOT_GRANTED`.

## 2. Dictamen

# `NOT_READY_FOR_DOCUMENTARY_APPROVAL`

0.7 resuelve varios problemas importantes de la documentación 0.6: ahora especifica la fórmula de máscara y su aplicación al STFT complejo del mismo canal; define dimensiones L/R/P/F/K y que el consenso reduce sobre P; rechaza explícitamente `N=0`; evita atribuir confianza empírica perfecta a una única pareja; incorpora parámetros STFT históricos comprobables y no impone un ganador de consenso. La normalización OLA y la distinción entre máscara neutral por falta de cobertura y silencio cubierto son coherentes con el baseline.

Persisten, sin embargo, bloqueos documentales concretos: la tabla dimensional no representa de forma inequívoca los dos roles de guía ni sus longitudes potencialmente diferentes; D1 deja sin definir cómo se calcula la cobertura de una pareja Vocal/Instrumental y remite la agregación a la futura implementación; la regla de alineación no fija el estimador/redondeo ni la precedencia por pareja/canal; y el texto afirma que existe una decisión aprobada por el propietario sin aportar una referencia auditable, mientras mantiene parte de la política pendiente. Además, los criterios de 0.7 exigen una matriz T1–T13 específica y un contrato verificable del manifiesto que el borrador no incorpora ni enlaza. El inventario de las 11 llamadas sí aparece en auditorías previas y se vuelve a entregar en §6, pero 0.7 no lo referencia. La lista de métricas tampoco conserva explícitamente las fórmulas y estados del T9 histórico.

El dictamen es documental. No aprueba implementación, ejecución experimental, certificación ni calidad perceptual; no autoriza pruebas o procesamiento de audio.

## 3. Método, fuentes y límites

Se leyeron estáticamente los bytes exactos del adjunto 0.7, el baseline y los documentos versionados 0.3–0.6 disponibles. La fuente 0.6 adjunta en la revisión previa se contrastó mediante su hash y su informe publicado; se distingue de las auditorías versionadas 0.4–0.6. Las citas `S` apuntan a líneas del adjunto original 0.7, sin normalizar CRLF.

No se ejecutó código del proyecto, motores, scripts del proyecto, self-tests, pruebas, benchmarks ni oráculos. No se procesó ni se accedió a audio para pruebas. No se modificaron el baseline, EVO, v3, `main`, la especificación 0.3 ni las auditorías 0.4–0.6. El análisis del baseline es lectura de texto y Git, no resultado dinámico. No se hicieron mediciones de RSS, calidad de audio ni liberación de recursos.

Las etiquetas de este informe distinguen `HECHO COMPROBADO` (texto o código verificable), `PROPUESTA` (regla aún no aprobada), `RIESGO` (posible efecto técnico, no medido), `PENDIENTE DE APROBACIÓN` y `NO VERIFICADO`. No se infieren hipótesis de rendimiento o calidad a partir de ejecución.

### Referencias de línea

| Ref. | Fuente | Uso |
|---|---|---|
| S | Adjunto `MQR STEREO EXPERIMENTAL v7.md`, SHA-256 `95e092e6…b4546a15` | Líneas de la especificación 0.7 original. |
| B1 | [Constantes MQR](../sdv_sdi_mqr_engine.py#L218-L273), [validadores](../sdv_sdi_mqr_engine.py#L518-L575) | SR, STFT, precisión, salida, canales y formatos. |
| B2 | [`FramePlan`, STFT y `OlaStream`](../sdv_sdi_mqr_engine.py#L1015-L1144) | Geometría K/F, padding, Hann y normalización OLA. |
| B3 | [`compute_vocal_mask`](../sdv_sdi_mqr_engine.py#L1166-L1175), [consenso/confianza](../sdv_sdi_mqr_engine.py#L1350-L1412) | Fórmula, métodos, pesos y caso de una pareja en el baseline. |
| B4 | [`coverage_K`](../sdv_sdi_mqr_engine.py#L2148-L2159), [neutralización y consenso D1](../sdv_sdi_mqr_engine.py#L2335-L2393) | Cobertura por guías, máscara neutral y participación de cada pareja. |
| B5 | [Constantes de alineación](../sdv_sdi_mqr_engine.py#L249-L255), [`analyze_alignment`](../sdv_sdi_mqr_engine.py#L853-L931) | Estimador mono, redondeo, umbrales y clasificación histórica. |
| B6 | [`mono_downmix` definition](../sdv_sdi_mqr_engine.py#L445-L445), [alignment/statistics calls](../sdv_sdi_mqr_engine.py#L853-L968), [metric calls](../sdv_sdi_mqr_engine.py#L1798-L1808), [mask calls](../sdv_sdi_mqr_engine.py#L2320-L2330), [post-WAV calls](../sdv_sdi_mqr_engine.py#L2534-L2559) | Inventario de los once sitios y sus contextos. |
| B7 | [`run_experiment` preflight/alignment](../sdv_sdi_mqr_engine.py#L2040-L2213), [`_run_core`](../sdv_sdi_mqr_engine.py#L2227-L2470) | Cardinalidad, preflight, alineación, bloques y apertura/cierre. |
| B8 | [`post_wav_identity`](../sdv_sdi_mqr_engine.py#L2534-L2591) | Validación post-WAV con downmix histórico. |
| H3 | [Plan histórico 0.3, T1–T13](MQR_STEREO_EXPERIMENTAL_0_3_ESPECIFICACION_TECNICA.md#L403-L523) | Títulos, objetivos, entradas, procedimientos y resultados que se conservan literalmente en la matriz §7. |
| H4 | [Auditoría Arena 0.4](MQR_STEREO_EXPERIMENTAL_0_4_AUDITORIA_INDEPENDIENTE.md) | Continuidad histórica de alineación, D1 y trazabilidad. |
| H5 | [Auditoría Arena 0.5, H13–H16](MQR_STEREO_EXPERIMENTAL_0_5_AUDITORIA_INDEPENDIENTE.md#L227-L282) | Fase, inventario `mono_downmix()` y matriz histórica. |
| H6 | [Auditoría Arena 0.6, resumen y H01–H14](MQR_STEREO_EXPERIMENTAL_0_6_AUDITORIA_INDEPENDIENTE.md#L21-L193) | Hallazgos previos, D1, matriz, manifiesto, métricas, recursos y gobernanza. |

## 4. Hallazgos numerados

### H01 — La tabla de dimensiones no declara el eje de rol ni longitudes guía independientes

- **Severidad:** `ALTA`.
- **Clasificación:** `HECHO COMPROBADO` · `RIESGO` · `CORRECCIÓN NECESARIA`.
- **Ubicación:** 0.7 §3.2, líneas 57–70; §4.3, líneas 103–121; §8, líneas 245–247.
- **Evidencia:** la tabla presenta `Guías temporales [P,N,2]` y `Magnitudes de guías [P,2,F,K]`, pero cada pareja `p` contiene dos archivos/roles distintos —vocal e instrumental— y §8 declara una longitud de muestras para cada guía. No se dice si esas formas representan dos tensores por rol, un eje de rol omitido, arrays ragged o padding; tampoco se declaran `N_{p,vocal}`/`N_{p,instrumental}` y sus respectivos K. El plan histórico T7 exige guías de distinta duración (0.3 §16, líneas 463–467), así que no se puede asumir una sola N/K común.
- **Explicación técnica:** si la tabla se interpreta como un solo tensor, falta el eje de rol para distinguir V de I; si se interpreta como varios tensores, no se declara esa separación ni cómo representan longitudes diferentes. Esto impide contrastar la correspondencia de cada guía con el canal y determinar qué magnitudes existen en el último frame de cada rol.
- **Corrección mínima:** definir `V[p,c,f,k]` e `I[p,c,f,k]` como tensores separados, o añadir un eje de rol explícito; fijar longitudes `N_{p,r}` y frames `K_{p,r}` o una política explícita de padding más máscara de validez. Mantener el eje C independiente y la reducción de consenso exclusivamente sobre P.
- **¿Requiere decisión del propietario?:** `NO` para eliminar la ambigüedad matemática; `SÍ` si se cambia el requisito de dos canales o la política de entradas.

### H02 — D1 no define la cobertura de una pareja cuando sus guías tienen longitudes distintas

- **Severidad:** `ALTA`.
- **Clasificación:** `HECHO COMPROBADO` · `RIESGO` · `CORRECCIÓN NECESARIA`.
- **Ubicación:** 0.7 §5, líneas 147–169; relación con §3.2, líneas 57–66.
- **Evidencia:** se define `K(N)` para una señal no vacía y se afirma que cada pareja tiene su propia cobertura. No se especifica si `N` es longitud del Mix, vocal o instrumental; qué regla define cobertura de pareja cuando `K_vocal != K_instrumental`; ni cómo se agrega una pareja neutral a otra cubierta. La línea 169 delega el comportamiento exacto de esa agregación a la futura implementación. El baseline calcula K por separado para cada guía y neutraliza el frame si se agota cualquiera (`K_pair=min(K_vocal,K_instrumental)` en efecto), antes de incluir todas las parejas en `masks_list` (B4, líneas 2153–2159 y 2335–2374). La fuente 0.6 previa también había escrito `K_pair=min(...)` y neutralización antes del consenso (adjunto 0.6, líneas 145–169; auditoría H6, §2 y H07).
- **Explicación técnica:** aunque 0.7 distingue bien `Mv=Mi=0.5` fuera de cobertura de `Mv=0, Mi=1` cuando ambas magnitudes son cero dentro de cobertura, el conjunto de frames de cada pareja no queda calculable con una regla completa. Además, la mediana, la media y la media ponderada producen resultados distintos si una máscara neutral se incluye frente a excluirla. La especificación no puede dejar ese efecto de separación a la implementación.
- **Corrección mínima:** declarar longitudes por asset, `K_vocal` y `K_instrumental`, el intervalo de frames cubiertos (por ejemplo `0 <= k < min(K_vocal,K_instrumental)`), la neutralización si cualquiera de las guías no cubre el frame y si esa máscara neutral permanece en el eje P antes del consenso. Si se desea una regla distinta de la histórica, escribirla y justificarla. Rechazar `N=0` para cada asset requerido antes de STFT, no solo para el Mix.
- **¿Requiere decisión del propietario?:** `PARCIAL`. Mantener la regla histórica puede documentarse sin nueva decisión; apartarse de ella o excluir parejas del consenso requiere una decisión explícita y trazable.

### H03 — La alineación L/R conserva umbrales, pero no fija estimador, redondeo ni admisión combinada

- **Severidad:** `ALTA`.
- **Clasificación:** `HECHO COMPROBADO` · `PROPUESTA` · `PENDIENTE DE APROBACIÓN` · `RIESGO`.
- **Ubicación:** 0.7 §§7.1–7.2, líneas 199–231.
- **Evidencia:** los umbrales numéricos coinciden con el baseline a 44.100 Hz si se aplican al desplazamiento entero redondeado: `ALIGNED` hasta 1 muestra; `WARNING` hasta 441 muestras (10 ms); `MISALIGNED` por encima. El baseline calcula `int(round(sub))` antes de clasificar (B5, líneas 910–923). Sin embargo, su estimador actual downmixea a mono (B5, líneas 875–905); el documento 0.7 propone resultados separados L/R, pero no indica si se aplica el mismo estimador a cada canal, qué ventana/búsqueda/convenio se conserva ni si el umbral se aplica a `sub` o al valor redondeado. 0.7 exige conservar ambos estados L/R (línea 229), pero declara que la precedencia completa queda pendiente (línea 231).
- **Explicación técnica:** los números por sí solos no definen un clasificador reproducible si el redondeo y el procedimiento por canal pueden cambiar el offset. Tampoco está cerrada la regla de admisión cuando L y R difieren o cuando uno resulta `ERROR`/`UNKNOWN`. La política de “ejecución certificable” y la propuesta de bloqueo de corrida deben permanecer separadas.
- **Corrección mínima:** referenciar el estimador baseline ejecutado sobre cada canal sin downmix (o definir sustituto), conservar explícitamente la convención de offset y `abs(int(round(sub)))` si se pretende compatibilidad, y fijar la regla de admisión por pareja sin ocultar el peor canal. Mantener por separado permiso de ejecución exploratoria, elegibilidad de evaluación y certificación.
- **¿Requiere decisión del propietario?:** `SÍ` para la precedencia final, las excepciones y el efecto de estados mixtos; no para documentar el redondeo que ya usa el baseline.

### H04 — “Decisión ya aprobada” no tiene procedencia auditable y su alcance no coincide con la propuesta

- **Severidad:** `MEDIA`.
- **Clasificación:** `HECHO COMPROBADO` · `NO VERIFICADO` · `PENDIENTE DE APROBACIÓN`.
- **Ubicación:** 0.7 §7.2, líneas 213–231; contraste con auditoría 0.6 H13, líneas 183–191 y conclusión, líneas 270–280.
- **Evidencia:** 0.7 llama “DECISIÓN YA APROBADA POR EL PROPIETARIO” a que `MISALIGNED` y `UNKNOWN` bloquean la ejecución certificable por defecto y que una exploración requiere autorización expresa (líneas 215–219). No cita fecha, registro, versión, alcance ni fuente de aprobación. La auditoría 0.6 anterior dejó las aprobaciones no documentadas como `NO VERIFICADO / PENDING`. En §7.2, 0.7 presenta además como propuesta bloquear `MISALIGNED` y `UNKNOWN` “por defecto” (líneas 221–231), sin precisar si el bloqueo afecta toda corrida o solo certificación.
- **Explicación técnica:** la afirmación nueva puede ser una declaración del autor/propietario del borrador, pero no permite a un auditor identificar qué se aprobó exactamente ni distinguir esa aprobación del bloqueo propuesto para otra capa. No se la rechaza como falsa; se clasifica como declarada por el borrador y no corroborada por un registro disponible.
- **Corrección mínima:** citar el artefacto/decisión aprobatoria con fecha, versión, alcance y autoridad, o etiquetar la regla `NO VERIFICADO / PENDIENTE DE APROBACIÓN`. Separar en una tabla acción de ejecución, admisión de pareja, aptitud para evaluación y certificación.
- **¿Requiere decisión del propietario?:** `SÍ` para confirmar la fuente/alcance de la aprobación alegada o ratificarla expresamente; no hace falta redecidir su contenido si ya existe un registro verificable.

### H05 — El manifiesto es una lista de campos, no todavía un contrato validable ni T13 completo

- **Severidad:** `ALTA`.
- **Clasificación:** `HECHO COMPROBADO` · `NO VERIFICADO` · `CORRECCIÓN NECESARIA`.
- **Ubicación:** 0.7 §8, líneas 233–256; §11, líneas 303–319; criterio §15.6, línea 375.
- **Evidencia:** §8 enumera campos útiles y admite expresamente que el JSON Schema formal queda pendiente como artefacto separado. No hay tipos, formatos/subtipos, cardinalidades/validaciones completas, regla de atestación del orden L/R ni un artefacto enlazado con ejemplos válidos e inválidos. Tampoco pide hashes SHA-256 de cada entrada. El T13 histórico sí exige hashes de ejecutable/baseline, entradas y salidas, configuración, estado y repetibilidad (0.3 §16, líneas 515–522); §11 de 0.7 no especifica hashes de salida ni un estado de ejecución normativo. El tratamiento de `P=0` tampoco está escrito, aunque el consenso requiere al menos una pareja; el baseline rechaza lista vacía y más de `MAX_PAIRS=16` en su preflight (B7, líneas 2056–2061).
- **Explicación técnica:** un identificador de ruta y un conteo de canales no identifican los bytes procesados; una mera lista de nombres no permite validar de forma determinista un JSON ni comprobar que cada pareja contiene ambos roles y canales. El orden declarado puede ser un metadato de entrada, pero 0.7 no define qué fuente lo acredita. La regla `N=0` debe aplicarse a cada archivo necesario; un consenso vacío debe rechazarse.
- **Corrección mínima:** adjuntar o enlazar un esquema versionado separado (como permite §8) con tipos, formatos/subtipos y restricciones; incluir `1 <= P` y política para límite de parejas; documentar cómo se atesta L/R y qué ocurre si falta o contradice; registrar hashes de todos los audios y del baseline/ejecutable, más hashes/estado de salidas en el informe de corrida T13. No hace falta fijar un límite de RSS sin evidencia.
- **¿Requiere decisión del propietario?:** `PARCIAL`. La definición formal de campos puede documentarse técnicamente; la autoridad de orden L/R y cualquier cambio de formatos/canales deben ser aprobados por el propietario.

### H06 — §14 describe las columnas requeridas para T1–T13, pero no contiene la matriz

- **Severidad:** `ALTA`.
- **Clasificación:** `HECHO COMPROBADO` · `CORRECCIÓN DOCUMENTAL`.
- **Ubicación:** 0.7 §14, líneas 348–364; criterio §15.8, línea 377.
- **Evidencia:** §14 conserva correctamente que T1–T13 son IDs históricos de pruebas y lista campos para la futura matriz, pero no incluye filas ni una referencia a una matriz externa. El plan 0.3 sí contiene, para cada T, título, objetivo, entrada, procedimiento, resultado esperado, PASS y fallo (H3, líneas 403–523). La auditoría 0.5 ya publicó un crosswalk; la auditoría 0.6 volvió a contrastar títulos e indicó que todos permanecían `NOT_EXECUTED` (H6, §6, líneas 223–243).
- **Explicación técnica:** una lista de columnas no establece trazabilidad individual ni permite ver qué evidencia futura cubrirá cada test. Este informe añade la matriz histórica completa en §7 como entregable de auditoría; eso no modifica 0.7 ni convierte ningún test en PASS. Para que el documento 0.7 cumpla su propio criterio, debe incorporarla o citarla inequívocamente como anexo versionado.
- **Corrección mínima:** integrar o referenciar la matriz de §7 de este informe, preservando literalmente nombres y objetivos del plan 0.3, indicando cobertura parcial y `NOT_EXECUTED` para las trece pruebas.
- **¿Requiere decisión del propietario?:** `NO` para la trazabilidad histórica; `SÍ` solo si se crean requisitos o pruebas nuevos, que deberán usar IDs distintos.

### H07 — 0.7 repite el total de 11 downmix, pero no su inventario individual

- **Severidad:** `MEDIA`.
- **Clasificación:** `HECHO COMPROBADO` · `CORRECCIÓN DOCUMENTAL` · `RIESGO`.
- **Ubicación:** 0.7 §10, líneas 286–301; criterio §15.7, línea 376.
- **Evidencia:** §10 informa que auditorías 0.6 identificaron 11 llamadas y especifica correctamente las columnas que debe tener una tabla, pero no enumera función, ubicación ni destino de ninguna de ellas. El baseline contiene 11 sitios de llamada en cinco funciones, además de la definición de `mono_downmix()` en línea 445 (B6/B7/B8). La auditoría Arena 0.5 ya había identificado las mismas cinco zonas (H5, §4, líneas 235–251), y la 0.6 publicó el inventario detallado en §5, líneas 202–221.
- **Explicación técnica:** el total no permite decidir cuáles llamadas afectan la separación y cuáles son diagnósticos. No se deben eliminar indiscriminadamente las de métricas/alineación, pero las dos llamadas anteriores al cálculo de máscaras son centrales para la variante.
- **Corrección mínima:** incorporar o referenciar el inventario individual de §6 de este informe antes de implementación. El inventario aquí entregado no implementa ni elimina llamadas.
- **¿Requiere decisión del propietario?:** `NO` para documentar las once llamadas; `SÍ` antes de elegir qué diagnósticos conservar o cambiar en una futura implementación.

### H08 — Las métricas no fijan agregados, estado de no cálculo ni definición de desacuerdo global

- **Severidad:** `MEDIA`.
- **Clasificación:** `HECHO COMPROBADO` · `PROPUESTA` · `CORRECCIÓN NECESARIA`.
- **Ubicación:** 0.7 §§6 y 11, líneas 179–195 y 303–319; T9 histórico, 0.3 §16, líneas 479–486.
- **Evidencia:** 0.7 enumera métricas por canal y agrega, con buena regla de no ocultar diferencias L/R, pero no define la fórmula de los agregados ni el estado para silencio/valor no calculable. Define `c_k` para ponderación, no el mapa de desacuerdo ni si se conserva la fórmula histórica `std` poblacional / `clip(1-2*std,0,1)` del baseline (B3, líneas 1350–1366). T9 histórico pide RMS, máximo de error, RMS de error, SNR y energía por canal, agregado por energía y no promediar dB; esos criterios no aparecen en §11.
- **Explicación técnica:** “registrar por canal y de forma agregada” no define qué significa el agregado ni cómo se propaga el estado de un canal silencioso o con error. La confianza local usada para pesos no es automáticamente la misma métrica que la confianza global reportada.
- **Corrección mínima:** mantener el alcance de métricas que 0.7 realmente desea, pero definir fórmulas por canal, agregado, denominadores/estados de silencio y si el desacuerdo global preserva o reemplaza la fórmula histórica. Usar T9 como trazabilidad, sin presentar métricas mono como prueba estéreo.
- **¿Requiere decisión del propietario?:** `PARCIAL`; las definiciones técnicas deben escribirse, y cualquier cambio de métrica de aceptación respecto a T9 requiere aprobación.

### H09 — El contrato numérico no define el rechazo de no finitos/overflow

- **Severidad:** `MEDIA`.
- **Clasificación:** `HECHO COMPROBADO` · `RIESGO` · `CORRECCIÓN NECESARIA`.
- **Ubicación:** 0.7 §4.3, líneas 103–121; precisión §9.1, líneas 260–270.
- **Evidencia:** la fórmula coincide con `compute_vocal_mask()` del baseline y los defaults `power=2.0`, `epsilon=1e-9` coinciden (B1, líneas 235–242; B3, líneas 1166–1175). La fuente declara `power>0`, `epsilon>0` y máscara en `[0,1]`, pero no acota explícitamente magnitudes finitas ni define el estado de NaN/Inf/overflow. El baseline aplica `np.power` y la división sin guardas de finitud dentro de esa función. T8/T10 históricos requieren error explícito para no finitos, sin sanitización silenciosa (0.3 §16, líneas 470–495).
- **Explicación técnica:** valores positivos de `power` y `epsilon` no garantizan por sí solos una máscara válida si las magnitudes contienen NaN/Inf o si la exponenciación desborda. No se afirma que esto haya ocurrido; es un caso límite documental que ya está en el plan histórico.
- **Corrección mínima:** definir entradas finitas/no negativas y que cualquier valor no finito o desbordamiento produzca un error localizado y registrado, sin clamping ni sustitución silenciosa. Mantener los casos T8/T10 como evidencia futura, actualmente `NOT_EXECUTED`.
- **¿Requiere decisión del propietario?:** `NO` para evitar aceptar valores matemáticamente inválidos; `SÍ` si se propone sanitización/clamping distinto del error explícito histórico.

### H10 — La garantía de fase omite que el coeficiente original también debe ser no nulo

- **Severidad:** `BAJA`.
- **Clasificación:** `HECHO COMPROBADO` · `CORRECCIÓN DOCUMENTAL`.
- **Ubicación:** 0.7 §4.4, línea 133; relación con §4.5, líneas 135–145.
- **Evidencia:** 0.7 dice que la fase se conserva cuando la máscara es positiva y que con máscara cero queda indefinida. Si el coeficiente complejo del Mix ya es cero, su fase también es indefinida aunque la máscara sea positiva. La auditoría 0.5 había identificado esa misma condición: la garantía necesita un bin de Mix no nulo y máscara estrictamente positiva (H5, H13, líneas 227–233).
- **Explicación técnica:** la operación `X * M` conserva la fase de `X` cuando `X != 0` y `M > 0`; no puede preservar una fase inexistente cuando `X=0`.
- **Corrección mínima:** sustituir la frase por “para `X[c,f,k] != 0` y `M[c,f,k] > 0`, se conserva la fase individual de X; si cualquiera es cero, la fase de salida no está definida”.
- **¿Requiere decisión del propietario?:** `NO`.

### H11 — El objetivo de bloques no define la memoria de la nueva alineación por canal

- **Severidad:** `MEDIA`.
- **Clasificación:** `HECHO COMPROBADO` · `RIESGO` · `CORRECCIÓN NECESARIA`.
- **Ubicación:** 0.7 §§1, 7.1 y 9.2, líneas 15–22, 199–211 y 272–284; baseline B5, líneas 875–905.
- **Evidencia:** 0.7 propone alineación independiente L/R y procesamiento por bloques para limitar memoria, y aclara correctamente que una estimación lógica no es RSS. El baseline `analyze_alignment()` lee bloques, conserva listas de chunks y concatena señales mono completas antes de refinar la correlación; repetir un procedimiento análogo por canal puede materializar datos por canal/pareja. No es medición de memoria ni prueba de que una implementación futura lo haga.
- **Explicación técnica:** la sección de memoria establece objetivos generales pero no aclara si la garantía por bloques cubre el estimador de alineación. El riesgo de crecer por canal/pareja afecta el diseño de esa fase, no justifica exigir un RSS arbitrario.
- **Corrección mínima:** especificar si la alineación usa buffers acotados/streaming o si materializa datos completos, y registrar esa elección en el diseño de bloques. Mantener separadas estimación lógica, medición de RSS y liberación real.
- **¿Requiere decisión del propietario?:** `NO` para documentar la estrategia; `SÍ` únicamente para un presupuesto de RAM/RSS o entorno objetivo obligatorio.

## 5. Aciertos comprobados y evolución respecto de 0.3–0.6

1. **Máscaras y reconstrucción:** la ecuación `Mv=V^power/(V^power+I^power+epsilon)`, `Mi=1-Mv` y la aplicación al STFT complejo del mismo canal coinciden con el baseline (B3/B7). Esto corrige la omisión central de 0.6 H01.
2. **Dimensiones:** introducir ejes C/P/F/K y obligar a reducir consenso solo en P es una mejora real frente a la falta de shapes señalada en 0.6 H02; queda pendiente el eje de rol y longitudes por guía (H01 de este informe).
3. **Consenso N=1:** la regla de una máscara individual con confianza/desacuerdo `NOT_APPLICABLE` evita comunicar una confianza empírica perfecta. La ejecución permanece `NOT_EXECUTED`.
4. **D1 y ceros:** rechazo de `N=0` y diferencia entre neutral `0.5` fuera de cobertura y `Mv=0/Mi=1` en silencio cubierto son correctos. La cobertura individual de cada rol está bien planteada; falta componerla en cobertura de pareja y consenso.
5. **Alineación:** umbrales y frecuencia coinciden con baseline si se usa el offset entero redondeado. No se debe afirmar que el baseline ya calcula alineación L/R: lo hace con downmix mono.
6. **STFT/OLA y precisión:** `n_fft` admitidos/default, `hop` default, Hann periódica, centrado con `n_fft//2`, `float64`, WAV FLOAT y normalización por suma de ventanas al cuadrado coinciden con B1/B2. La tabla de 0.7 no modifica esos valores.
7. **Consenso sin ganador:** dejar método predeterminado no obligatorio y registrar el método futuro es más prudente que declarar ganador sin mediciones.
8. **Memoria/gobernanza:** distinguir estimación lógica de RSS, no fijar límite sin entorno medido y no afirmar liberación nativa probada son salvaguardas correctas. §12 proporciona una lista útil para la implementación futura; este informe no convierte esa lista en evidencia de que recursos ya se liberen.
9. **Trazabilidad:** 0.7 repara la semántica histórica de T1–T13 (los llama correctamente tests); no obstante, aún falta la matriz de filas que §14/§15 exige. La matriz completa aparece en §7.

### Continuidad de hallazgos 0.3–0.6

| Antecedente | Hecho/hallazgo histórico consultado | Estado en 0.7 |
|---|---|---|
| 0.3 — especificación y plan de pruebas (H3, §16, líneas 403–523) | Define los títulos, objetivos, entradas, procedimientos y resultados esperados T1–T13; todos eran futuros y `NOT_EXECUTED`. T7 pide duraciones guía distintas y T8–T10 incluyen finitud, métricas por canal y silencios. | 0.7 conserva que T1–T13 son pruebas, pero §14 solo enumera campos y no contiene la matriz. La matriz literal/crosswalk está en §7 de este informe; los 13 tests siguen `NOT_EXECUTED`. |
| 0.4 — auditoría Arena (H4, §H07, §H08 y §H16, líneas 147–178 y 256–282) | Mantuvo pendiente la autoridad para `MISALIGNED`/`UNKNOWN`, las fronteras D1 y el crosswalk de pruebas; no autorizó experimentos. | 0.7 separa mejor estados y ejecución certificable, rechaza `N=0` y señala estados por L/R; aún falta la procedencia auditable de la aprobación, el estimador/redondeo y la cobertura conjunta de las dos guías. No se usa la auditoría 0.4 como evidencia de una aprobación del propietario. |
| 0.5 — auditoría Arena (H5, H13–H16, líneas 227–282) | H13 requirió que fase garantizada necesitara Mix no nulo y máscara positiva; H14 publicó el inventario individual de 11 llamadas y reducciones indirectas; H16 mantuvo los límites de autorización. | 0.7 mejora la frase de fase pero todavía omite `X != 0` (H10). §10 reconoce el total y pide tabla, pero no incluye el inventario; este informe lo aporta en §6. Límites de autorización y no ejecución se conservan. |
| 0.6 — fuente adjunta SHA `40636b87…b88c79fd9` y auditoría Arena (H6, §2/H01–H14) | La auditoría 0.6 detectó ausencia de fórmula, shapes, caso de una pareja, matriz, JSON Schema, inventario, métricas completas y lifecycle; documentó `K_pair=min(K_vocal,K_instrumental)`, neutralización antes del consenso y decisión propietaria no registrada. | 0.7 corrige fórmula, N=1, rechazo N=0 y parte de las dimensiones/estados; pero deja D1 de pareja a implementación, aún no incluye matriz/inventario/schema, no completa métricas y ahora afirma una aprobación sin fuente que la verifique. §12 mejora el checklist de recursos, sin ser prueba dinámica. |

## 6. Inventario estático de las 11 llamadas directas a `mono_downmix()`

Se cuenta cada **sitio de llamada en el código**; la definición de la función en la línea 445 no se cuenta. Un sitio puede ejecutarse muchas veces durante una corrida. La tabla cumple el inventario pedido por la auditoría; no propone eliminar auxiliares a ciegas ni modifica el motor.

| N.º | Función y línea | Entrada → resultado | Papel en el baseline | Tratamiento/riesgo para la variante |
|---:|---|---|---|---|
| 1 | `analyze_alignment()`, 885 | Bloque del Mix `mx` `(muestras, canales)` → mono, añadido a `mix_chunks`. | Diagnóstico de envolvente/correlación; no aplica desplazamiento. | Mantener solo como referencia mono si se necesita continuidad; añadir estimación L/R. La ruta concatena señal completa, riesgo de memoria al repetir por canal. |
| 2 | `analyze_alignment()`, 887 | Bloque de una guía `gx` → mono, añadido a `guide_chunks`. | Diagnóstico de alineación de esa guía respecto del Mix. | Igual que #1; el mono no sustituye offsets L/R y puede ocultar diferencias. |
| 3 | `stream_level_stats()`, 952 | Bloque de Mix/guía → mono para suma de cuadrados/RMS/energía. | Estadística de escala; `GUIDE_SCALE_COMPENSATION="none"` deja factores aplicados en 1.0. | Puede permanecer como auxiliar si no decide máscaras; añadir estadísticas L/R. Procesa por bloques, pero oculta diferencias de nivel entre canales. |
| 4 | `CandidateMetrics.update_time()`, 1805 | Región temporal de Mix → mono. | RMS/energía/error temporal y denominador de métricas históricas. | Sustituir como métrica primaria por L/R y agregado especificado; errores opuestos podrían cancelarse en el mono. |
| 5 | `CandidateMetrics.update_time()`, 1806 | Región temporal de SDV → mono. | Energía/correlaciones y residual de identidad. | Mismo tratamiento que #4; conservar el mono solo como auxiliar claramente etiquetado. |
| 6 | `CandidateMetrics.update_time()`, 1807 | Región temporal de SDI → mono. | Energía/correlaciones y residual de identidad. | Mismo tratamiento que #4; no permitir que el agregado esconda un canal. El bloque limita el tamaño temporal de entrada. |
| 7 | `_run_core()`, 2325 | Span de la guía vocal `v_span` → mono antes de STFT/magnitud/máscara. | Ruta central de cálculo de la máscara. | Reemplazar por `V[p,c,f,k]` independiente por canal; el downmix hace compartida la decisión del baseline y pierde información L/R. |
| 8 | `_run_core()`, 2326 | Span de la guía instrumental `i_span` → mono antes de STFT/magnitud/máscara. | Ruta central de cálculo de la máscara. | Reemplazar por `I[p,c,f,k]` independiente por canal; no reutilizar un promedio ni difundir máscara L/R. |
| 9 | `post_wav_identity()`, 2556 | Bloque leído del Mix `m` → mono. | Residual de identidad post-WAV. | Mantener solo como resumen auxiliar; añadir validación/residual por canal. El bloque es acotado, pero el mono puede ocultar error geométrico. |
| 10 | `post_wav_identity()`, 2557 | Bloque releído de SDV `v` → mono. | Residual de identidad post-WAV. | Añadir cálculo L/R para verificar mapeo y reconstrucción; no certificar estéreo con el resumen mono. |
| 11 | `post_wav_identity()`, 2558 | Bloque releído de SDI `i` → mono. | Residual de identidad post-WAV. | Igual que #9–10; conservar cualquier agregado solo como complemento a las medidas por canal. |

**Recuento:** 11 sitios directos, en cinco funciones. No hay sitio directo adicional en `run_self_test()`. El T7 interno del self-test llega a `run_experiment()` indirectamente y usa canales duplicados, por lo que no demuestra independencia L/R (0.5, H14, líneas 249–251). `CandidateMetrics.update_freq()` también reduce/agrega sobre canales, pero no llama directamente a `mono_downmix()` y no se incluye en el total de once.

## 7. Matriz histórica de trazabilidad T1–T13

Los títulos, objetivos, entradas, procedimientos y resultados esperados de la columna histórica se recuperan del plan 0.3 §16, líneas 403–523. Se mantienen los IDs de **pruebas** y sus nombres; las notas de cobertura son análisis documental de 0.7, no redefiniciones del test. Los trece estados permanecen `NOT_EXECUTED`; no hay PASS.

| ID y título histórico exacto | Objetivo histórico exacto | Entrada/condición y procedimiento histórico | Resultado esperado histórico | Relación con 0.7 y evidencia futura a conservar | Estado |
|---|---|---|---|---|---|
| **T1. Integridad del baseline y aislamiento** | “demostrar protección del archivo histórico y separación de archivos de implementación.” | Entrada: ninguna, inspección de archivo/repo. Procedimiento: hashear baseline antes/después; comprobar archivo/versionado nuevo y diff de rutas. | SHA se conserva; variante y salidas en rutas propias. | §§1,16. Registrar hashes y diff antes/después de una futura preparación/ejecución autorizada. El SHA se comprobó documentalmente en esta auditoría, pero T1 no se ejecutó. | `NOT_EXECUTED` |
| **T2. Comparación con MQR histórico** | “comparar comportamiento sin modificar artificialmente el baseline ni asumir ganador.” | Entrada: mismo Mix y pares sintéticos de guías estéreo, L/R distintos, hashes por archivo. Procedimiento: en el futuro ejecutar baseline protegido y 0.3 en carpetas separadas, misma configuración aplicable, comparar máscaras/candidatos/métricas. | Baseline refleja máscara mono compartida; 0.3 produce canales independientes; la diferencia no prueba superioridad. | §§1,4,16. Futuro reporte debe separar identidades/configuraciones y describir diferencias sin declarar ganador ni calidad no medida. | `NOT_EXECUTED` |
| **T3. Independencia efectiva L/R** | “verificar que distintos datos guía por canal generan decisiones distintas.” | Entrada: pares V/I con magnitudes opuestas en bins testigo y varios modelos. Procedimiento: inspeccionar magnitudes, máscaras, pesos, confianza, desacuerdo y consensos antes de aplicación. | Valores L/R distintos conforme a fórmula; cada mapa depende solo de modelos del mismo canal. | §§3–6. Requiere shapes explícitos por rol/canal/pareja y evidencia diferencial hasta el consenso; H01 debe cerrarse antes de implementar el oráculo. | `NOT_EXECUTED` |
| **T4. Correspondencia de máscaras y Mix** | “probar el mapeo L→L y R→R extremo a extremo.” | Entrada: STFT complejos L/R deliberadamente distintos, máscara conocida por canal y metadato/atestación explícita de orden. Procedimiento: seguir cada canal desde lectura a STFT, memmap, aplicación, OLA y WAV. | `SDV_L=Mix_L*Mv_L`, `SDI_L=Mix_L*(1-Mv_L)` y equivalentes R, sin mapping cruzado. | §§3–4 y 8. Evidencia futura de shape/índices, orden L/R, longitud, outputs y correspondencia por asset. | `NOT_EXECUTED` |
| **T5. Conservación de geometría estéreo** | “auditar fase individual, relación intercanal y correspondencia espacial.” | Entrada: tonos/bins L/R con fases/amplitudes controladas, máscaras positivas y casos de máscara cero. Procedimiento: comparar fase por bin, IPD/coherencia, correlación y energía Mid/Side. | Fase del Mix donde máscara positiva; fase no definida en bins anulados; métricas intercanal pueden cambiar. La garantía requiere además coeficiente de Mix no nulo (H10). | §§4.4–4.5 y 11. Evidencia futura distingue fase individual, IPD y agregados y marca bins inválidos; no afirmar espacialidad invariante. | `NOT_EXECUTED` |
| **T6. Validación de los tres consensos** | “preservar semántica y cálculo separado por canal.” | Entrada: 3+ máscaras conocidas por canal y caso de una pareja. Procedimiento: oráculos de media igualitaria, mediana y media ponderada con beta/floor históricos. | Tres métodos originales por L/R; `N=1` explícitamente degenerado. | §6. Evidencia futura calcula exclusivamente sobre P, comprueba beta 1.0/floor 1e-6 y registra `NOT_APPLICABLE` para confianza/desacuerdo entre parejas cuando P=1. | `NOT_EXECUTED` |
| **T7. Alineación y D1** | “preservar una referencia temporal común y validar regiones de guía incompletas.” | Entrada: señales estéreo con offset común; offsets por canal distintos solo diagnósticos; guías de distinta duración. Procedimiento: medir offset histórico mono y L/R, verificar que nada se desplaza y forzar cobertura corta. | Offsets con convención histórica, ninguna corrección independiente, duraciones registradas y frames no cubiertos a 0.5 en ambos canales bajo el mismo índice temporal. | §§5,7. Evidencia futura incluye estimador/redondeo, cobertura por pareja y estados L/R. La política nueva de bloqueo debe trazarse sin cambiar el significado del PASS histórico. | `NOT_EXECUTED` |
| **T8. Complementariedad y precisión** | “comprobar rango, finitud, redondeo y contrato numérico en todos los pasos.” | Entrada: magnitudes normales, ceros, límites, overflow y no finitos. Procedimiento: oráculo float64; revisar máscara, complemento, memmap float32, OLA y WAV re-leído. | Conversiones declaradas; no finitos provocan error, no sanitización. | §§4,9. Evidencia futura mantiene los criterios históricos propuestos: complemento preguardado `<=1e-12`, mapa float32 `<=1e-7`, OLA `<=1e-12` y comparación WAV con cuantización float32 esperada, o registra una decisión aprobada que los cambie. No se ejecutaron. | `NOT_EXECUTED` |
| **T9. Métricas L/R y agregadas** | “evitar cancelación mono y validar resultados agregados.” | Entrada: Mix/salidas con errores distintos L/R y un canal silencioso. Procedimiento: comparar RMS, error máximo, RMS de error, SNR y energía por canal; comprobar agregado por energía. | Campos L/R y `stereo_aggregate`; silencio/ceros `NOT_CALCULABLE`/NA; agregado no promedia dB; mono solo auxiliar. | §11. La lista existe, pero fórmulas/estado/agregado siguen parciales (H08); evidencia futura contra oráculo por canal y por energía. | `NOT_EXECUTED` |
| **T10. Silencios y casos límite** | “hacer explícito el comportamiento de silencios, epsilon, valores inválidos y máscaras límite.” | Entrada: Mix cero, V/I cero cubiertos, una guía cero, D1 sin cobertura, valores grandes y NaN/Inf. Procedimiento: comparar fórmula, guardas de finitud/rango, estados e informes. | Cubierto V=I=0 da `Mv=0`; D1 da 0.5; silencio Mix se marca `NOT_CALCULABLE`; no finitos provocan error localizado. | §§4.3,5,8. 0.7 distingue bien silencio y cobertura, pero debe cerrar preflight `N=0` por asset y el fallo ante no finitos (H02/H09). | `NOT_EXECUTED` |
| **T11. Procesamiento por bloques** | “comprobar continuidad y consistencia del flujo L/R sin añadir halo/interpolación/smoothing.” | Entrada: señal/máscara deterministas, longitud no múltiplo de chunk, transitorios en límites, smoothing OFF; caso smoothing opcional separado. Procedimiento: comparar bloque único y chunks; revisar índices, carry y flush por canal. | Duración/correspondencia L/R exactas; fronteras según comportamiento existente; no ocultar seams con tecnología nueva. | §§4.5,9.2. Evidencia futura fija chunk, carry/flush y equivalencia numérica; la alineación necesita aclarar si queda cubierta por procesamiento por bloques (H11). | `NOT_EXECUTED` |
| **T12. Memoria, disco y liberación** | “medir coste incremental de MQR Stereo y comprobar recursos en el entorno informado.” | Entrada: fixture/proporción de pares y bloques iguales para baseline y 0.3, suficiente para memmaps, excepción controlada. Procedimiento histórico: medir Poco X6 Pro/Termux cuando esté disponible, RSS pico, estimación, espacio, mapas, tiempo y recursos; comparar delta 0.3-baseline. | Crecimiento por canal, sin K completa en RAM, mapas legibles y lectores/escritores cerrados en éxito/error; límites universales no impuestos. | §§9.2,12. La especificación distingue correctamente estimación/RSS y requiere documentar cleanup; evidencia futura solo en entorno autorizado. No hay medición en esta auditoría. | `NOT_EXECUTED` |
| **T13. Procedencia y trazabilidad** | “reproducir e identificar inequívocamente la ejecución.” | Entrada: inputs sintéticos con semilla fija y hash por archivo. Procedimiento: repetir config en carpetas separadas y comprobar manifiesto/reporte/artefactos, excluyendo timestamp y rutas temporales. | Identidad 0.3, hashes de ejecutable/baseline/inputs/outputs, método, FFT/hop, parámetros, guía count, SR, orden/dimensiones, precisión, memoria estimada/RSS, warnings y estado. | §§8,11,14,17. El manifiesto/reporte enumeran varios campos, pero no hashes de assets/outputs ni el contrato completo (H05); incorporar esquema/reporting y comparar artefactos. | `NOT_EXECUTED` |

**Nota de estado:** los títulos y objetivos anteriores son del plan histórico 0.3, no requisitos T1–T13 nuevos. Las notas de cobertura y la existencia de este informe no convierten ninguna prueba en PASS.

## 8. Decisiones pendientes del propietario

1. **Aprobación de alineación citada en §7.2:** confirmar el registro y alcance de la aprobación declarada, o mantenerla `NO VERIFICADO / PENDIENTE`. No se infiere ni se rechaza la decisión.
2. **D1:** si la cobertura de pareja no será la intersección histórica por la guía más corta, aprobar y registrar la regla alternativa; decidir si una pareja neutralizada permanece en el consenso.
3. **Admisión por estados:** confirmar precedencia y tratamiento de L/R mixtos, `ERROR`, `MISALIGNED`, `UNKNOWN`, `WARNING`; separar corrida exploratoria, elegibilidad y certificación. El método de consenso ganador/default no necesita fijarse ahora: 0.7 correctamente lo deja abierto y requiere reportar el utilizado.
4. **Manifiesto:** aprobar las fuentes admitidas para declarar/atestiguar L/R y cualquier cambio de formatos/canales respecto del baseline. Los tipos, hashes y validaciones deben quedar en el artefacto versionado, no inferirse.
5. **Métricas:** aprobar cambios de aceptación respecto del T9 histórico si se proponen; la ausencia de métrica de calidad perceptual no debe suplirse con afirmaciones de calidad.
6. **Recursos:** no hay decisión que imponga un límite RSS universal; si se requiere uno, debe fijarse para un entorno objetivo con autorización y medición futura.

## 9. Cierre

- **Dictamen:** `NOT_READY_FOR_DOCUMENTARY_APPROVAL`.
- **Revisión:** `REVIEW_COMPLETE — IMPLEMENTATION_NOT_EXECUTED`.
- **Audio:** `AUDIO_NOT_PROCESSED`.
- **T1–T13, pruebas, motores y oráculos:** `NOT_EXECUTED`.
- **Implementación/certificación:** `NOT_GRANTED`.
- **Baseline:** SHA verificado; sin cambios.
- **Documentos 0.3–0.6:** leídos solo para continuidad; sin modificaciones.
- **Alcance:** este informe es auditoría estática del adjunto 0.7 identificado por SHA-256; no aprueba implementación ni autoriza correcciones automáticas, pruebas o procesamiento de audio.
