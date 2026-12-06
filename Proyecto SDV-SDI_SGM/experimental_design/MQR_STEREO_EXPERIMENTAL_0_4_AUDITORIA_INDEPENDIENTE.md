# Auditoría independiente — MQR Stereo Experimental 0.4

## Ficha de auditoría

- **Repositorio:** `arielwilliam1986-source/SDV-SDI_SGM` — [GitHub](https://github.com/arielwilliam1986-source/SDV-SDI_SGM)
- **Rama auditada / de entrega:** `arena/4da09b39-sdv-sdi-sgm` — [rama en GitHub](https://github.com/arielwilliam1986-source/SDV-SDI_SGM/tree/arena/4da09b39-sdv-sdi-sgm)
- **Commit padre previsto de este informe:** [`9e2ee8dbae39b2be0523239f69b9137efdae52a0`](https://github.com/arielwilliam1986-source/SDV-SDI_SGM/commit/9e2ee8dbae39b2be0523239f69b9137efdae52a0) (punta remota verificada antes de editar; rama activa).
- **Checkout local de trabajo examinado:** `/home/user/SDV-SDI_SGM`, rama `arena/4da09b39-sdv-sdi-sgm`, `HEAD=b64f15ae8b28e46eef3c024dc62c85fe27c69494`; la revisión/publicación se preparó sobre el descendiente remoto `9e2ee8dbae39b2be0523239f69b9137efdae52a0`.
- **Baseline:** `Proyecto SDV-SDI_SGM/sdv_sdi_mqr_engine.py`
- **SHA-256 baseline esperado y observado:** `5990ebe41177b62c57290a7b95a4a0408774878a7217341c40ab87d53737a479` — **coincide**.
- **Enlace directo al baseline en el commit padre:** [fuente histórica](https://github.com/arielwilliam1986-source/SDV-SDI_SGM/blob/9e2ee8dbae39b2be0523239f69b9137efdae52a0/Proyecto%20SDV-SDI_SGM/sdv_sdi_mqr_engine.py)
- **Objeto MQR Stereo 0.4 examinado:** el texto proporcionado por el usuario; no se localizó una copia versionada en el repositorio.
- **Archivo/hash canónico de la especificación 0.4:** no encontrado en el checkout ni en el árbol remoto auditado al inicio. No hay ruta/commit que permita verificar identidad criptográfica del texto suministrado.
- **Ruta de este informe:** `Proyecto SDV-SDI_SGM/experimental_design/MQR_STEREO_EXPERIMENTAL_0_4_AUDITORIA_INDEPENDIENTE.md`
- **Estado requerido:** `REVIEW_COMPLETE — IMPLEMENTATION_NOT_EXECUTED`
- **Audio:** `AUDIO_NOT_PROCESSED`
- **Pruebas:** `TESTS_NOT_EXECUTED`
- **Implementación:** `NOT_AUTHORIZED_FOR_IMPLEMENTATION`

> El SHA-256 del informe, el SHA completo del commit que lo contiene y su enlace directo se registran en la ficha de entrega. No se insertan en el mismo archivo valores autorreferenciales que cambiarían al editarlo. El commit padre sí está identificado arriba.

---

## Dictamen

# `NOT_READY_FOR_DOCUMENTARY_APPROVAL`

El diseño `PER_CHANNEL_ONLY` puede auditarse contra comportamientos históricos verificables, pero la evidencia disponible no alcanza para aprobación documental final: falta una versión 0.4 canónica con hash/ruta; la política L/R para `MISALIGNED` y `UNKNOWN` no establece de manera verificable las acciones de ejecución/certificación ni la autoridad para ellas; quedan por cerrar las fronteras D1/K(N) (incluido `N=0` y padding parcial); y no se pudo comprobar un crosswalk normativo de T1–T13 para 0.4. La fórmula, el esquema de manifiesto y la adopción de parámetros/criterios de 0.3 también requieren verificarse contra el texto 0.4 versionado, sin inferir omisiones a partir de un archivo inexistente.

Este dictamen es exclusivamente documental. **No** aprueba implementación, ejecución experimental, evaluación acústica ni certificación para evaluación. No se atribuye autorización al propietario.

---

## Método y referencias

Se realizó una auditoría documental/estática del baseline en la punta de la rama indicada y de las referencias disponibles para 0.4 en la solicitud. El texto 0.4 no está archivado en el repositorio; se usa 0.3 versionado solo como antecedente verificable para revisar continuidad y T1–T13, no como sustituto de la especificación 0.4. Cuando no es posible cotejar una frase o criterio concreto de 0.4, se marca `NO VERIFICADO` y no se presupone que falte o que haya sido aprobado. No se ejecutó Python del motor, self-test, pruebas ni procesamiento de audio.

Las referencias de línea siguientes apuntan al baseline con el SHA indicado. Son líneas del archivo, no resultados de pruebas.

| Ref. | Código auditado | Uso en este informe |
|---|---|---|
| B1 | [`mono_downmix`, `FileInfo`, `probe_file`, `validate_mix`, `validate_guide`](../sdv_sdi_mqr_engine.py#L445-L575) | Definición del downmix, metadatos y validación histórica de canales/SR. |
| B2 | [`compare_durations`, `PairMeta`, `load_manifest`](../sdv_sdi_mqr_engine.py#L577-L661) | D1, metadatos y esquema real del manifiesto. |
| B3 | [`interactive_collect_inputs`](../sdv_sdi_mqr_engine.py#L683-L736) | Campos solicitados en el flujo interactivo. |
| B4 | [`analyze_alignment`](../sdv_sdi_mqr_engine.py#L853-L930) | Correlación, tolerancias, `ALIGNED`/`WARNING`/`MISALIGNED` y errores. |
| B5 | [`stream_level_stats`, `analyze_guide_scale`](../sdv_sdi_mqr_engine.py#L938-L1013) | RMS, factores y política `GUIDE_SCALE_COMPENSATION`. |
| B6 | [`FramePlan`, `read_span`, `stft_span_frames`, `OlaStream`](../sdv_sdi_mqr_engine.py#L1015-L1175) | Fórmula de frames K, padding, STFT y OLA multicanal. |
| B7 | [`compute_vocal_mask`, `apply_optional_smoothing`](../sdv_sdi_mqr_engine.py#L1166-L1195) | Fórmula, epsilon, smoothing y ausencia de validación numérica dentro de la fórmula. |
| B8 | [`PairwiseAccum`, `GlobalMaskAccum`, `confidence_and_disagreement`, `consensus_from_masks`](../sdv_sdi_mqr_engine.py#L1248-L1444) | Fórmulas históricas de consenso, confianza y desacuerdo. |
| B9 | [`StereoAccum`, `IPDAccum`](../sdv_sdi_mqr_engine.py#L1542-L1610) | Índices de canal y métricas estéreo/intercanal. |
| B10 | [`CandidateMetrics`, `CandidateRunner`](../sdv_sdi_mqr_engine.py#L1698-L2015) | Métricas, writers y cierre de candidatos. |
| B11 | [`_open_memmap`, `run_experiment`, `_run_core`](../sdv_sdi_mqr_engine.py#L2027-L2533) | Memmaps, estado de alineación, D1, bloques y rutas de cierre. |
| B12 | [`post_wav_identity`](../sdv_sdi_mqr_engine.py#L2534-L2597) | Identidad tras WAV y downmix de medición. |
| B13 | [Metadatos, reportes y estados](../sdv_sdi_mqr_engine.py#L2598-L2915) | Esquema y estados informados. |
| B14 | [`run_self_test`](../sdv_sdi_mqr_engine.py#L3085-L3282) | Alcance de pruebas internas históricas. |
| B15 | [`build_arg_parser`, `main`](../sdv_sdi_mqr_engine.py#L3348-L3505) | Parámetros, validación de `power`/`epsilon` y `allow_misaligned`. |
| B16 | [Constantes de entrada, STFT, máscara, consenso y bloques](../sdv_sdi_mqr_engine.py#L212-L285) | Valores y políticas declaradas por el baseline. |
| D3 | [Especificación 0.3 conservada en la rama](MQR_STEREO_EXPERIMENTAL_0_3_ESPECIFICACION_TECNICA.md) | Referencia de los T1–T13 definidos en la versión documental anterior; no prueba que 0.4 los adopte sin cambios. |

---

## Hallazgos numerados

### H00 — Artefacto 0.4 y trazabilidad del objeto auditado

**Clasificación:** `NO VERIFICADO` · `CORRECCIÓN NECESARIA`

El texto 0.4 está disponible en el mensaje del usuario, pero no se encontró un Markdown 0.4 con ruta/commit en el checkout ni en el árbol remoto de la rama en el punto de inicio. Por ello no se pudo comprobar si el texto pegado es idéntico al archivo que se pretende aprobar, calcular su SHA-256 ni enlazar una versión canónica. El SHA del baseline sí fue verificado y coincide.

**Corrección requerida:** publicar/versionar la especificación 0.4 como artefacto identificable antes de emitir aprobación documental final, o declarar expresamente que el objeto revisado es únicamente el texto citado en la solicitud. No se inventa el hash de la especificación.

### H01 — Fidelidad general respecto al baseline

**Clasificación:** `HECHO COMPROBADO` · `NO VERIFICADO` · `CORRECCIÓN NECESARIA`

**Hecho comprobado:** el baseline implementa `Mv=V^power/(V^power+I^power+epsilon)` y `Mi=1-Mv`; construye las salidas aplicando máscaras reales al STFT complejo del Mix; calcula los consensos `weighted_mean`, `median` y `confidence_weighted_mean`; declara `POWER_DEFAULT=2.0`, `EPSILON_DEFAULT=1e-9`, precisión de cálculo float64, mapas persistidos float32 y `GUIDE_SCALE_COMPENSATION="none"`. [B7][B8][B11][B16]

**No verificado:** al no haber una copia canónica 0.4 en el árbol, no se puede certificar por comparación de archivo cada parámetro, fórmula y decisión de fidelidad del texto 0.4. El documento 0.3 sí contiene un contrato detallado de continuidad, pero no sustituye a 0.4. [D3]

**Corrección requerida:** versionar 0.4 y acompañarla de una tabla explícita de parámetros/decisiones heredados, modificados o pendientes, con las referencias históricas correspondientes. No deducir una modificación por omisión ni trasladar en silencio un valor del baseline.

### H02 — Arquitectura `PER_CHANNEL_ONLY` e independencia L/R

**Clasificación:** `HECHO COMPROBADO` · `RIESGO` · `NO VERIFICADO`

El baseline ya lee spans `(samples,channels)`, devuelve STFT `(channels,bins,frames)` y admite OLA multicanal; sin embargo, `_run_core()` reduce cada guía a mono antes de calcular su STFT y máscara. Esa reducción impide que el recorrido histórico demuestre independencia efectiva L/R. [B6][B11]

El antecedente 0.3 (§6) propone explícitamente C=2, eje de canal separado del eje de modelos, mapas `(2,B,F)` por bloque y `(2,B,K)` persistidos, `0=L`, `1=R`, con consenso por canal. [D3] Esas son afirmaciones de diseño, no evidencia de que una implementación las cumpla.

**No verificado:** el documento 0.4 canónico no está disponible para verificar si conserva las mismas formas, orden de ejes, validaciones o aserciones entre lectura, máscara, memmap, candidato y writer.

**Riesgo/corrección requerida:** la especificación aprobable debe hacer normativos esos invariantes (o sustituirlos explícitamente con justificación), prohibir reducción/intercambio entre canales en máscaras y pesos, y exigir una prueba con L/R deliberadamente distintos. `PER_CHANNEL_ONLY` como etiqueta no demuestra independencia por sí sola.

### H03 — Independencia de máscaras, confianza y consensos

**Clasificación:** `HECHO COMPROBADO` · `NO VERIFICADO` · `CORRECCIÓN NECESARIA`

El baseline implementa los tres métodos `weighted_mean`, `median` y `confidence_weighted_mean`; define desacuerdo como `std` poblacional entre modelos, confianza `clip(1-2*std,0,1)`, acuerdo leave-one-out `c_k=1-mean_{j!=k}|Mv_k-Mv_j|` y pesos normalizados `clip(c_k,floor)^beta`, con `beta=1.0` y `floor=1e-6`. Para `N=1`, devuelve confianza 1, desacuerdo 0 y máscara ponderada degenerada igual a la entrada. [B8][B16]

El antecedente 0.3 especifica esos mismos cálculos sobre el eje de modelos para un canal fijo y conserva los tres métodos. [D3] **No verificado:** no se puede comprobar contra una versión canónica si 0.4 transcribe estas fórmulas, defaults, normalización por bin/frame y caso `N=1`.

**Corrección requerida:** fijar esos invariantes matemáticos por canal en 0.4 (o documentar cualquier desviación y decisión propietaria). Debe quedar explícito que `std`, `c_k`, normalización de pesos y consenso se calculan para un canal fijo, sin que máscaras/confianza/pesos L afecten R o viceversa.

### H04 — Fórmula de máscara y notación de canal/exponente

**Clasificación:** `HECHO COMPROBADO` · `NO VERIFICADO` · `CORRECCIÓN NECESARIA`

El baseline implementa `Mv=V^power/(V^power+I^power+epsilon)` sobre magnitudes de guías de igual bin/frame, recibe `power` y `epsilon` como parámetros y deriva `Mi=1-Mv`. El CLI histórico exige `power>0` y `epsilon>0`; la fórmula por sí sola no comprueba finitud ni no negatividad de entradas. [B7][B15][B16]

**No verificado:** al no disponer del artefacto 0.4 versionado no se puede confirmar su notación literal ni si diferencia el índice de canal del exponente de potencia. No se atribuye aquí un error tipográfico concreto al texto del usuario.

**Corrección requerida para aprobación:** en la copia canónica, escribir la fórmula por canal sin sobrecargar símbolos; por ejemplo `c∈{L,R}` para canal y `power` para exponente:

`Mv[c] = V[c]^power / (V[c]^power + I[c]^power + epsilon)`

Definir que `V[c]` e `I[c]` son magnitudes no negativas, del mismo asset/rol temporal, bin y frame; registrar el caso cubierto `V=I=0` (`Mv=0` por epsilon) y distinguirlo de D1 (sin cobertura: 0.5). No adivinar estas reglas durante una implementación futura.

### H05 — Inventario `mono_downmix()` y reducciones indirectas

**Clasificación:** `HECHO COMPROBADO` · `RIESGO`

El inventario del baseline auditado contiene la definición `mono_downmix()` en L445 y once llamadas:

| Línea(s) | Clase | Hecho del baseline / implicación que debe cotejarse con 0.4 |
|---|---|---|
| 885 y 887 | **B — alineación/diagnóstico** | Downmix de Mix/guía en `analyze_alignment()`. Puede conservarse como diagnóstico mono histórico, no como decisión de máscara ni sustituto de offsets L/R. [B4] |
| 952 | **C — métrica/escala** | `stream_level_stats()` calcula RMS/energía mono; la constante es `none` y factores no se aplican salvo la rama `rms_match`. El antecedente 0.3 mantiene `none`; verificar explícitamente si 0.4 preserva ese contrato. [B5][B16][D3] |
| 1805–1807 | **C — métricas/validación** | `CandidateMetrics.update_time()` downmixea Mix/SDV/SDI para error/RMS/correlaciones; una métrica mono puede ocultar errores que se cancelan entre L/R. Si se conserva, solo como métrica auxiliar. [B10] |
| 2325–2326 | **A — procesamiento central**, además de referencia para correlaciones | `_run_core()` reduce cada guía antes de STFT/máscara; este punto impide independencia L/R en el baseline. La variante per-channel debe eliminar esta dependencia de decisión, no necesariamente todo diagnóstico mono. [B11] |
| 2556–2558 | **C — validación post-WAV** | `post_wav_identity()` downmixea Mix/SDV/SDI; una variante estéreo necesita identidad por canal y agregado, con mono únicamente auxiliar. [B12] |
| Sin llamada directa adicional en builders/PNG/self-test | **D — informes/visualización; E — pruebas** | Los builders reciben estructuras agregadas/2D; el self-test interno T7 construye canales duplicados y llama indirectamente a `run_experiment()`. No demuestra independencia L/R. [B13][B14] |

**RIESGO:** `CandidateMetrics.update_freq()` también agrega magnitudes/energía entre canales sin llamar a `mono_downmix()`. Distinguir métricas `L`, `R`, `stereo_aggregate` y `mono_aux`; un agregado no sustituye al valor de cada canal. [B10]

El inventario A–E clasifica finalidad y consecuencias; cada llamada debe revisarse en contexto. No se recomienda eliminar llamadas a ciegas ni atribuir al texto 0.4 una política no cotejada.

### H06 — Umbral histórico y estados de alineación por canal

**Clasificación:** `HECHO COMPROBADO` · `NO VERIFICADO` · `CORRECCIÓN NECESARIA`

La política real del baseline no es solo “10 ms”: `analyze_alignment()` clasifica `ALIGNED` con `|offset|≤1` muestra; `WARNING` para `1<|offset|≤441` muestras (`int(10 ms * 44100)`); y `MISALIGNED` solo para `|offset|>441`. Una excepción da `classification="ERROR"`. En `run_experiment()`, solo registros `MISALIGNED` activan la compuerta: en modo interactivo puede solicitarse confirmación; en modo no interactivo se aborta salvo `--allow-misaligned`. `WARNING` y `ERROR` no aparecen en esa lista de bloqueo. [B4][B11][B15][B16]

El algoritmo histórico calcula una estimación mono por archivo, no diagnósticos L/R. **No verificado:** sin el artefacto 0.4 no se puede certificar que sus umbrales, intervalo WARNING, método de estimación por canal y relación con el diagnóstico mono estén descritos con esta precisión.

**Corrección requerida:** reflejar sin simplificar el esquema histórico y especificar por separado cómo se producen/agrupan estimaciones L/R. No equiparar un `MISALIGNED` L/R al resultado mono ni heredar la compuerta del motor histórico sin decisión expresa. La clasificación histórica está definida; la política para la variante estéreo necesita un contrato propio.

### H07 — `MISALIGNED`, `UNKNOWN`, ejecución experimental y certificación

**Clasificación:** `DECISIÓN PENDIENTE DEL PROPIETARIO` · `NO VERIFICADO` · `CORRECCIÓN NECESARIA`

La revisión debe separar el **estado diagnóstico**, la **decisión de permitir una corrida experimental** y la **aptitud/certificación de sus resultados para evaluación**. No son equivalentes. La copia 0.4 no está versionada, por lo que no puedo verificar literalmente su matriz de decisiones ni atribuirle una regla omitida. En el antecedente 0.3 (§9) se propone que los offsets L/R sean diagnósticos detect-only y que no se introduzca una compuerta nueva; eso no resuelve qué hacer si 0.4 introduce explícitamente `MISALIGNED`/`UNKNOWN`. [D3]

| Estado observado | Hecho del baseline histórico | Decisión necesaria para la variante experimental |
|---|---|---|
| `MISALIGNED` | Solo el estado mono del baseline activa la compuerta; la corrida aborta sin confirmación interactiva o `--allow-misaligned`. | El propietario debe decidir si aborta, permite solo exploración bajo autorización registrada o define otra conducta. No heredar automáticamente el permiso histórico. |
| `UNKNOWN` | No existe como clasificación de `analyze_alignment()`; una excepción produce `ERROR`, y `ERROR` no entra en la lista de bloqueo histórica. | No convertirlo a `ALIGNED` ni a `PASS`. El propietario debe decidir si impide toda ejecución o, como mínimo, toda certificación, y especificar el registro. |
| `WARNING` / estados L/R mixtos | El baseline clasifica cada estimación mono; no define prioridad agregada entre L/R. | Fijar precedencia para pares/roles y estados mixtos, incluido `ERROR`, antes de aprobar. |

**Decisión pendiente:** no hay autorización de esta auditoría para ejecutar una prueba experimental ni para certificar una corrida. El propietario debe definir expresamente: (a) los permisos/consentimientos requeridos para ejecutar, (b) qué estados impiden la ejecución, (c) qué evidencia habilita evaluación y (d) que `NOT_EXECUTED`/`UNKNOWN` nunca equivalen a aprobación. Esta auditoría no concede ni infiere ninguno de esos permisos.

**Conclusión específica:** la política de alineación de la variante L/R **no está suficientemente definida para aprobación documental final** mientras no exista una matriz de acciones aprobada y verificable.

### H08 — D1 y fórmula de cobertura `K(N)`

**Clasificación:** `HECHO COMPROBADO` · `RIESGO` · `NO VERIFICADO` · `CORRECCIÓN NECESARIA`

El baseline calcula `pad=n_fft//2`, `last_needed=pad+N-1` y `K=last_needed//hop+1`, equivalente a:

`K(N)=1+floor((n_fft//2 + N - 1)/hop)`

En `_run_core()`, D1 asigna máscara neutra 0.5 a los frames cuyo índice es `>=K_vocal` **o** `>=K_instrumental`. [B6][B11][B16] El antecedente 0.3 (§9.2) conserva la regla de 0.5 fuera de cobertura, pero no expone todos los detalles de la frontera por `K(N)`. [D3] **No verificado:** la copia canónica 0.4 no está disponible para cotejar su expresión exacta de `K(N)` ni su definición de “cobertura”.

Dos fronteras comprobadas requieren decisión explícita:

1. **Archivo de cero frames:** `validate_mix()`/`validate_guide()` no rechazan `frames=0`. Para `N=0`, el `FramePlan` histórico todavía produce `K>0`; con `n_fft=4096`, `hop=1024`, `K(0)=2`. Esos índices se consideran cubiertos por la comparación `frame<K`; guías V/I vacías producen magnitudes cero y la fórmula histórica da `Mv=0`, no el neutral D1 0.5. [B1][B6][B7][B11]
2. **Bordes/ventanas parcialmente cubiertos:** `read_span()` agrega zero-padding fuera de `[0,N)`. El baseline considera cubierto cada frame con índice `<K(N)`, aunque parte de su ventana sea padding; D1 no calcula fracción de muestras válidas. [B6][B11]

**Corrección requerida:** declarar una precondición `N>0` o definir expresamente cobertura vacía para `N=0`; describir si cobertura es por índice de frame o por muestras válidas de ventana, y resolver `N=1`, `N<n_fft`, último frame, duración desigual V/I y cualquier diferencia de longitud de solo uno o pocos frames. No decir que D1 “replica histórico” sin fijar esa frontera. La fórmula literal de 0.4 queda `NO VERIFICADO` hasta disponer de su versión canónica.

### H09 — Compensación de escala

**Clasificación:** `HECHO COMPROBADO` · `NO VERIFICADO` · `CORRECCIÓN NECESARIA`

La constante histórica es `GUIDE_SCALE_COMPENSATION="none"`. `analyze_guide_scale()` calcula y reporta factores; con `none`, los `applied_factors` permanecen en 1.0. Solo la rama `rms_match` los aplica al dominio de máscara. [B5][B16] El antecedente 0.3 (§12) conserva `none` como configuración inicial y prohíbe nuevos factores independientes L/R. [D3]

**No verificado:** no se puede comprobar contra el texto 0.4 versionado si se mantienen exactamente `none`, si se permiten estimaciones solo de diagnóstico o si se prohíben todas las aplicaciones.

**Corrección requerida:** declarar sin ambigüedad que factor estimado/reportado no equivale a factor aplicado; documentar el valor aplicado (1.0 bajo `none`) y no introducir `rms_match` ni ganancias por canal sin una decisión/versión posterior autorizada.

### H10 — Frecuencia, canales y validación de entradas

**Clasificación:** `HECHO COMPROBADO` · `RIESGO` · `NO VERIFICADO`

**Hecho comprobado:** el MQR histórico sí exige `REQUIRED_SAMPLE_RATE=44100`; `validate_mix()` y `validate_guide()` rechazan una tasa distinta y el código declara resampling no implementado. Esto es una política existente del baseline, no un requisito nuevo inferido por esta auditoría. Históricamente se admiten 1–2 canales; mono produce warning en Mix y guía. `validate_mix()` restringe extensión `.wav` y subtipos `PCM_16/24/32/FLOAT`; `validate_guide()` acepta `.wav/.flac` y deja cualquier subtipo legible (`GUIDE_ALLOWED_SUBTYPES=None`). [B1][B16]

El diseño 0.3 (§§4.1–4.2) propone dos canales por entrada para la variante, sin duplicar mono, pero mantiene intacta la política D6 mono del ejecutable histórico. [D3] **No verificado:** no se puede confirmar qué contrato de SR/canales/subtipos adopta el texto 0.4 canónico.

**Riesgos concretos del preflight histórico:** `frames=0` no se rechaza; aunque `probe_file()` registra `info.format`, `validate_mix()`/`validate_guide()` validan extensión y subtipo, no comparan explícitamente el contenedor informado; tampoco comprueban igualdad de cantidad de canales entre Mix/V/I. [B1][B2]

**Corrección requerida:** para la variante, declarar reglas por rol/asset —SR, contenedor/subtipo, `frames>0`, conteo y coherencia de canales— y estados de error antes de STFT. Si se conserva compatibilidad de 44.1 kHz, citarlo como regla histórica verificada; cualquier otra tasa requeriría decisión expresa, no resampling silencioso. No modificar D6 ni el validador histórico.

### H11 — Orden de canales y manifiestos

**Clasificación:** `HECHO COMPROBADO` · `RIESGO` · `NO VERIFICADO` · `CORRECCIÓN NECESARIA`

El parser histórico `load_manifest()` lee `mix_original` y los campos de cada par; `PairMeta` y el flujo interactivo tampoco almacenan `channel_order`. Se verificó el esquema antes de concluirlo: los campos documentados no incluyen mapeo L/R y el parser no consumiría una propiedad añadida por sí sola. No se debe alterar el parser histórico. [B2][B3]

El antecedente 0.3 (§§4.3,15) propone una extensión versionada separada, con orden declarado por asset y rechazo preflight cuando falta en modo no interactivo. [D3] **No verificado:** no se puede comprobar si el artefacto 0.4 define el nombre/ubicación del campo, validador, versión de esquema, asociación a `pair_id` y política para manifiestos legacy.

El orden declarado es un dato de procedencia/atestación, no prueba acústica de que el archivo esté semánticamente orientado L/R; `channels=2` solo confirma conteo.

**Corrección requerida:** si 0.4 requiere orden L/R, definir un esquema/parser experimental separado, validación por cada Mix/guía, estados distintos para ausente/inválido/atestiguado y conducta de ejecución. No exigir ni fingir que el campo ya existe en el manifiesto histórico.

### H12 — Memoria, buffers y alineación

**Clasificación:** `HECHO COMPROBADO` · `RIESGO` · `CORRECCIÓN NECESARIA`

El baseline procesa la máscara por chunks, pero `analyze_alignment()` lee bloques de hasta `1<<20` muestras, conserva listas `mix_chunks`/`guide_chunks`, concatena las señales mono completas y crea envolventes completas antes de correlación. Por tanto, el diagnóstico de alineación no es completamente streaming en memoria. [B4]

Los mapas persistentes se escriben en memmaps por bloques; por bloque, `_run_core()` mantiene guías, STFT/magnitudes, `pair_data`, mapas individuales, `np.stack` de máscaras y temporales de consenso en RAM. El número real depende de la configuración y el proceso; no se midió RSS. [B8][B11]

**Riesgo:** un diagnóstico histórico mono más diagnósticos por canal pueden repetir arrays completos o buffers. No debe suponerse que el coste sea “solo el doble” ni confundir bytes estimados de mapas con RAM/RSS observado.

**Corrección requerida:** documentar vidas útiles y liberación de arrays, si L/R se procesa secuencial o simultáneamente, reutilización segura de buffers y estrategia de alineación; hacer que T12 mida coste incremental, memoria pico, disco y cierres en el dispositivo informado. No imponer un presupuesto RSS universal ni presentar estimaciones como mediciones.

### H13 — Precisión y tolerancias

**Clasificación:** `HECHO COMPROBADO` · `DECISIÓN PENDIENTE DEL PROPIETARIO` · `NO VERIFICADO`

El baseline declara lectura/procesamiento float64, STFT compleja, cálculo de máscara float64, persistencia de mapas float32, OLA float64 y WAV de salida subtype `FLOAT` (32-bit). El bloque aplica la máscara float64 en memoria; la conversión a float32 se usa para los memmaps y no es la máscara aplicada en esa misma pasada. [B6][B7][B10][B11][B16]

El documento 0.3 (§§11,16/T8) propone usar máscara float64 para aplicación, mapear a float32 solo al persistir, complementariedad preguardado `<=1e-12`, error de mapas float32 `<=1e-7`, OLA `<=1e-12` y comparar WAV re-leído con la cuantización float32 esperada. Son criterios propuestos, no resultados medidos; el propio documento deja su aceptación pendiente. [D3] **No verificado:** no se puede comprobar si 0.4 adopta, modifica o justifica estos criterios.

**Decisión pendiente del propietario/equipo técnico:** aprobar la ruta efectiva de precisión y justificar cada tolerancia con oráculos sintéticos antes de una futura implementación/certificación. No reportar esos umbrales como PASS ni proponer nuevas tolerancias como si estuvieran medidas.

### H14 — Fase, relación intercanal y espacialidad

**Clasificación:** `HECHO COMPROBADO` · `RIESGO` · `NO VERIFICADO`

El baseline aplica máscaras reales al STFT complejo del Mix. `StereoAccum` trata índice 0 como L e índice 1 como R; `IPDAccum` agrega la relación intercanal y la diferencia de fase salida–Mix. [B9][B10][B11]

Matemáticamente, multiplicar un coeficiente no nulo por una máscara real positiva conserva su fase individual; con máscara cero la fase no está definida. Si los valores de máscara difieren entre canales/bins, la relación intercanal, la energía Mid/Side, los niveles y la percepción espacial agregada pueden cambiar. No se debe prometer espacialidad idéntica por preservar fase individual.

**No verificado:** falta el artefacto 0.4 para comprobar sus afirmaciones literales y sus criterios de prueba. **Riesgo/corrección requerida:** el plan versionado debe identificar oráculos y métricas por canal/intercanal y distinguir “cambio observado” de “error” con tolerancias justificadas; ninguna identidad MQR basta como medida de calidad acústica.

### H15 — Recursos en éxito, error e interrupción

**Clasificación:** `HECHO COMPROBADO` · `RIESGO` · `CORRECCIÓN NECESARIA` · `NO VERIFICADO`

En el baseline, el `finally` de `_run_core()` cierra `hmix` y handles de guías si se alcanza el bucle de procesamiento. Sin embargo, los `CandidateRunner`/writers se cierran en ruta normal mediante `runner.close()`; no hay un `finally` global que garantice su cierre si `_run_core()` falla antes de la sección normal. `CandidateRunner.close()` captura excepciones de `close()` y las descarta con `pass`; flush/eliminación de referencias de memmaps ocurre después del bucle normal. Además, los memmaps, runners y readers se abren antes del `try/finally` del bucle, por lo que una apertura parcial fallida puede dejar recursos anteriores abiertos. `run_experiment()` conserva/renombra el directorio parcial al capturar error/interrupción, pero eso no demuestra que todos los handles se hayan cerrado. [B10][B11]

El antecedente 0.3 (§13/T12) requiere medir cierre en éxito/error y propone un `finally`; no declara un resultado medido. [D3] **No verificado:** no se puede comprobar la matriz completa 0.4 de limpieza y status de error.

**Corrección requerida:** describir propiedad/vida útil/orden de cierre para lectores, writers y memmaps; hacer que cada apertura parcial quede protegida; garantizar cierre en `finally` para éxito, excepción y `KeyboardInterrupt`; propagar o registrar errores de cleanup sin suprimirlos; no cerrar un memmap con vistas activas. T12 debe probar explícitamente esas rutas. No afirmar cierre correcto sin evidencia.

### H16 — Revisión documental de T1–T13

**Clasificación:** `HECHO COMPROBADO` · `NO VERIFICADO` · `CORRECCIÓN NECESARIA`

El archivo 0.3 versionado contiene un plan T1–T13 completo en formato objetivo/entrada/procedimiento/resultado/PASS/fallo. La copia canónica 0.4 no está en el árbol de la rama, así que no se puede verificar si conserva, corrige o reemplaza cada test ni declarar cobertura de 0.4. La siguiente matriz audita el plan 0.3 disponible contra los riesgos que esta revisión debe controlar; ninguna prueba se ejecutó. [D3]

| Test 0.3 | Cobertura documental comprobada | Observación para el crosswalk 0.4 |
|---|---|---|
| T1 — integridad/aislamiento | Hash del baseline, separación de rutas y prohibición de marcar una prueba no ejecutada como PASS. | Adecuado como control de identidad; no ejecutado en motor. |
| T2 — comparación histórica | Comparación sintética en carpetas separadas; no declarar ganador. | Conserva MQR histórico como referencia, no como evaluación acústica. |
| T3 — independencia L/R | Guías sintéticas distintas por canal; inspección de máscaras, pesos, confianza y consensos. | Es el oráculo central; verificar formas/dimensiones y no solo que los WAV tengan dos canales. |
| T4 — mapeo máscara/Mix | Seguir L→L y R→R desde lectura hasta WAV. | Añadir validación de orden declarado por cada asset y errores de mapeo ausente/inválido. |
| T5 — fase/estéreo | Tonos controlados, máscara positiva/cero, IPD, correlación y Mid/Side. | Adecuado para no prometer geometría invariante; tolerancias espaciales siguen por definir. |
| T6 — consensos | Oráculos de media, mediana, ponderación y caso `N=1`. | Preserva los tres métodos; comprobar separación por canal y defaults exactos. |
| T7 — alineación/D1 | Offset común, offsets L/R solo diagnósticos, duraciones distintas y frames no cubiertos a 0.5; prohíbe nueva compuerta arbitraria. | No especifica `UNKNOWN`, la precedencia de estados L/R ni la acción de ejecución/certificación; no cubre `N=0` ni cobertura parcial de borde. |
| T8 — precisión | Propone tolerancias `1e-12`, `1e-7`, `1e-12` y comparación de WAV con cuantización float32 esperada. | Criterios documentales no medidos; requieren justificación/aceptación técnica antes de usarlos como PASS. |
| T9 — métricas L/R | Oráculos por canal, agregado por energía y estados de silencio/ceros. | Adecuado para evitar cancelación mono; asegurar que agregado no sustituya valores L/R. |
| T10 — silencios/límites | Distingue guía cubierta en cero (`Mv=0`), D1 (`0.5`), no finitos y `NOT_CALCULABLE`. | Añadir archivo de longitud cero, `N=1`, longitudes menores que FFT y bordes de ventana. |
| T11 — bloques | Comparación chunked, carry/flush y continuidad L/R. | Debe comprobar mismo contrato/tolerancia que T8 sin smoothing/halo no autorizado. |
| T12 — recursos | Estima/ mide memoria/disco y prueba excepción controlada; espera cierre en éxito/error. | No explicita `KeyboardInterrupt`, apertura parcial ni fallo de `close()`/flush; añadirlos. |
| T13 — procedencia | Hashes, configuración, orden/dimensiones y estado; distingue `UNKNOWN`, `NOT_EXECUTED`, error y PASS con evidencia. | Adecuado para trazabilidad, pero no decide si `UNKNOWN` permite ejecutar o certifica evaluación. |

El antecedente 0.3 (§14.2) mantiene distintos los estados `VALID`, `NOT_APPLICABLE`, `NOT_CALCULABLE`, `ERROR` y `UNKNOWN`; el crosswalk 0.4 debe preservarlos y no convertir `UNKNOWN`/`NOT_EXECUTED` en PASS. [D3]

El `run_self_test()` histórico no equivale a esta matriz: tiene sus propios T1–T7 (STFT/OLA, escala, complementariedad, consenso, pesos, convención de offset y pipeline mínimo); su T7 duplica los canales de entrada y no comprueba independencia estéreo. [B14] Todos los T1–T13 de diseño permanecen `NOT_EXECUTED`; el self-test también quedó `NOT_EXECUTED`.

**Corrección requerida:** incorporar en la especificación 0.4 canónica una tabla de correspondencia por identificador T1–T13 con versión, entrada, procedimiento, resultado esperado, criterio PASS/fallo, tolerancia y requisito cubierto; indicar expresamente qué contenido 0.3 se conserva/reemplaza. Resolver en ella las brechas indicadas (especialmente estados `UNKNOWN`/`MISALIGNED`, bordes D1, `N=0`, esquema por asset y cierre en interrupción). Ningún estado se marca PASS sin ejecución/evidencia futura.

### H17 — Gobernanza y límites de autorización

**Clasificación:** `HECHO COMPROBADO`

El alcance autorizado para esta tarea es auditoría documental. Se preservó el baseline y los documentos históricos; no se modificaron el motor MQR, EVO, v3, `main` ni la especificación 0.3. No se ejecutaron motores, self-tests, pruebas T1–T13 ni procesamiento de audio. El estado `NOT_AUTHORIZED_FOR_IMPLEMENTATION` no se interpreta como permiso para ejecutar un experimento ni para certificar resultados.

La publicación solicitada es únicamente este informe en la rama activa. No equivale a aprobación de implementación, autorización para experimentación, evaluación acústica ni certificación.

---

## Decisiones que requieren explícitamente al propietario

**Clasificación:** `DECISIÓN PENDIENTE DEL PROPIETARIO`

La información verificable no permite inferir las decisiones siguientes ni la autoridad que las concede:

1. ¿`MISALIGNED` impide siempre cualquier ejecución, puede autorizarse solo como exploración, o depende del caso? ¿Quién autoriza y cómo queda registrado?
2. ¿`UNKNOWN` impide cualquier ejecución o únicamente impide certificar para evaluación? No promoverlo a `ALIGNED` ni a PASS por defecto.
3. ¿Qué constituye exactamente “permiso para ejecución experimental”, cuál es su alcance y qué condiciones lo revocan?
4. ¿Qué evidencia y aprobación separadas se requieren para que una corrida experimental pueda ser usada en evaluación? Ejecutar no certifica.
5. ¿Qué precedencia rige cuando L/R, vocal/instrumental o diferentes pares presentan `ALIGNED`, `WARNING`, `MISALIGNED`, `UNKNOWN` o `ERROR`?
6. ¿Qué contrato de precisión/tolerancias se aprueba y con qué justificación/oráculos?

La auditoría no elige respuestas por el propietario, no concede permiso de ejecución/certificación y no convierte estados desconocidos o no ejecutados en aprobación.

---

## Síntesis de correcciones/decisiones antes de aprobación

1. **`CORRECCIÓN NECESARIA`** — Versionar el artefacto 0.4 con ruta/SHA-256 y comprobar que coincide con el texto auditado.
2. **`CORRECCIÓN NECESARIA`** — En la copia canónica, verificar que canal/exponente se distinguen; fijar magnitudes, fórmula, consensos/confianza/desacuerdo y defaults contra el baseline, o documentar la desviación.
3. **`CORRECCIÓN NECESARIA`** — Especificar umbrales exactos y protocolo L/R de `ALIGNED`/`WARNING`/`MISALIGNED`/`UNKNOWN`/`ERROR`, incluidos estados mixtos y la diferencia con la alineación mono.
4. **`DECISIÓN PENDIENTE DEL PROPIETARIO`** — Determinar por separado acción ante `MISALIGNED`/`UNKNOWN`, autorización de ejecución experimental y criterios de certificación para evaluación; no atribuir permiso.
5. **`CORRECCIÓN NECESARIA`** — Precisar D1/K(N) como cobertura histórica por índice de frame y cerrar `N=0`, `N=1`, padding/ventana parcial, duración desigual y último frame.
6. **`CORRECCIÓN NECESARIA`** — Definir SR, formatos/subtipos, canales y preflight por asset; si se requiere orden L/R, usar un esquema experimental versionado sin alterar el parser ni D6 del baseline.
7. **`CORRECCIÓN NECESARIA`** — Documentar vidas útiles/buffers y cierre de readers, writers y memmaps en éxito, fallo, apertura parcial e interrupción; diferenciar estimaciones de RSS medido.
8. **`DECISIÓN PENDIENTE DEL PROPIETARIO`** — Aprobar contrato de precisión/tolerancias con justificación y oráculos antes de usarlo como criterio PASS.
9. **`CORRECCIÓN NECESARIA`** — Publicar crosswalk T1–T13 específico de 0.4 con entradas, procedimiento, resultado, PASS/fallo y tolerancias, identificando qué cambia respecto de 0.3. Mantener todas las pruebas `NOT_EXECUTED`.

---

## Estado final de esta revisión

- **Dictamen:** `NOT_READY_FOR_DOCUMENTARY_APPROVAL`
- **Revisión:** `REVIEW_COMPLETE — IMPLEMENTATION_NOT_EXECUTED`
- **Audio:** `AUDIO_NOT_PROCESSED`
- **Pruebas:** `TESTS_NOT_EXECUTED`
- **Implementación:** `NOT_AUTHORIZED_FOR_IMPLEMENTATION`
- **Baseline SHA-256:** coincide con la referencia; no modificado.
- **0.3 y documentos históricos:** conservados sin modificación.
- **Decisión del propietario:** pendiente; no inferida.

El informe es una auditoría del texto 0.4 proporcionado y del código baseline verificado. No constituye aprobación de implementación, certificación para evaluación ni afirmación de calidad acústica.


---

### Enlaces de referencia

[B1]: ../sdv_sdi_mqr_engine.py#L445-L575
[B2]: ../sdv_sdi_mqr_engine.py#L577-L661
[B3]: ../sdv_sdi_mqr_engine.py#L683-L736
[B4]: ../sdv_sdi_mqr_engine.py#L853-L930
[B5]: ../sdv_sdi_mqr_engine.py#L938-L1013
[B6]: ../sdv_sdi_mqr_engine.py#L1015-L1175
[B7]: ../sdv_sdi_mqr_engine.py#L1166-L1195
[B8]: ../sdv_sdi_mqr_engine.py#L1248-L1444
[B9]: ../sdv_sdi_mqr_engine.py#L1542-L1610
[B10]: ../sdv_sdi_mqr_engine.py#L1698-L2015
[B11]: ../sdv_sdi_mqr_engine.py#L2027-L2533
[B12]: ../sdv_sdi_mqr_engine.py#L2534-L2597
[B13]: ../sdv_sdi_mqr_engine.py#L2598-L2915
[B14]: ../sdv_sdi_mqr_engine.py#L3085-L3282
[B15]: ../sdv_sdi_mqr_engine.py#L3348-L3505
[B16]: ../sdv_sdi_mqr_engine.py#L212-L285
[D3]: MQR_STEREO_EXPERIMENTAL_0_3_ESPECIFICACION_TECNICA.md
