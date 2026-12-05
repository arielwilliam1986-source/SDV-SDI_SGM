# Diseño técnico independiente — MQR Stereo Experimental 0.1

- **Proyecto:** SDV-SDI_SGM
- **Responsable técnico:** Cris
- **Autoridad final:** Usuario
- **Fase:** diseño técnico independiente
- **Estado de implementación:** `NOT_IMPLEMENTED`
- **Estado de este encargo:** `DESIGN_COMPLETE — IMPLEMENTATION_NOT_EXECUTED`
- **Fecha de auditoría estática:** 2026-12-05
- **Rama de trabajo examinada:** `arena/4da09b39-sdv-sdi-sgm`
- **Checkout examinado al iniciar:** `/home/user/SDV-SDI_SGM`, `HEAD=b64f15ae8b28e46eef3c024dc62c85fe27c69494`

> **Alcance.** Este archivo es una propuesta experimental independiente. No es una especificación oficial del baseline ni autorización para implementarla. No se modificó el motor, EVO, v3 ni documentación existente; no se ejecutó ningún motor, self-test o prueba, y no se procesó audio real. Los estados de aceptación de la sección 12 son propuestas, no resultados.

---

## 1. Resumen ejecutivo

**HECHO COMPROBADO EN CÓDIGO.** El archivo MQR inspeccionado es un motor mono-compartido para la generación de máscaras de guías: `_run_core()` reduce cada guía vocal e instrumental a mono, calcula una máscara TF 2D por par y la difunde sobre el eje de canales del STFT complejo del Mix. La STFT del Mix y la reconstrucción OLA sí conservan el eje de canales. La máscara instrumental se define como `1 - Mv`; las tres reglas de consenso existentes se generan en cada bloque. [R4][R5][R6][R10]

**PROPUESTA DE DISEÑO.** Crear una variante en un archivo ejecutable nuevo, `MQR Stereo Experimental 0.1`, con un selector independiente `mask_mode`:

- `mono_shared`: rama histórica de separación, sin cambiar fórmulas, orden de operaciones, dimensiones guardadas ni parámetros. Es el valor predeterminado de la variante.
- `per_channel`: Mix y guías estéreo se procesan con sus canales conservados. Cada guía produce una máscara por canal; la confianza, el desacuerdo y el consenso se calculan por separado en L y R. Cada máscara se aplica solamente al mismo canal del Mix. No se promedian máscaras L/R antes de aplicarlas.

La forma recomendada para artefactos nuevos de `per_channel` es `(channels, frequency_bins, frames)`, es decir, `(2, B, K)`, consistente con la salida de `stft_span_frames()`. En `mono_shared` se preserva el formato histórico `(B, K)` para no cambiar el contrato de sus archivos. [R4][R10]

**PROPUESTA DE DISEÑO.** `per_channel` acepta únicamente Mix estéreo y pares de guías vocal/instrumental también estéreo, con índices fijos `0=L`, `1=R`. Se rechaza una guía mono en ese modo: duplicarla silenciosamente produciría dos copias de una sola observación, no dos guías estéreo independientes. La alternativa operativa para esas entradas es ejecutar `mono_shared`. `mono_shared` conserva la política histórica de advertir, pero aceptar, una guía mono. [R1][R2]

**PROPUESTA DE DISEÑO.** Los cambios se aíslan en un motor nuevo y pruebas sintéticas nuevas. No se altera `sdv_sdi_mqr_engine.py`, ni se cambia su modo predeterminado. La identidad exacta de la variante, el `mask_mode`, la procedencia del baseline y las métricas L/R se registrarían en los reportes del motor experimental.

**NO VERIFICADO.** No hay una implementación de `MQR Stereo Experimental 0.1`; por tanto, compatibilidad, rendimiento, memoria en Termux y resultados de las pruebas aún no han sido validados dinámicamente.

---

## 2. Estado y SHA-256 del baseline

### 2.1 Comprobación previa

**HECHO COMPROBADO EN CÓDIGO.** El repositorio es `arielwilliam1986-source/SDV-SDI_SGM`, en la rama `arena/4da09b39-sdv-sdi-sgm`. El archivo encontrado es:

`Proyecto SDV-SDI_SGM/sdv_sdi_mqr_engine.py`

SHA-256 esperado y observado antes de iniciar el diseño:

`5990ebe41177b62c57290a7b95a4a0408774878a7217341c40ab87d53737a479`

El hash de la copia de trabajo **coincide** con el valor de referencia del encargo. También se comprobó que el archivo está rastreado y que el objeto del archivo en `HEAD` corresponde al mismo contenido. El OID Git del blob es `a223b51e380756dc7e41751ed9b3bf01810bdb7c`; ese OID Git **no** sustituye al SHA-256 anterior.

**HECHO COMPROBADO EN CÓDIGO.** En la inspección inicial, el `HEAD` local era `b64f15ae8b28e46eef3c024dc62c85fe27c69494`. La referencia de código de este diseño es el contenido identificado por SHA-256, no una suposición de que cualquier ZIP, copia o rama remota sea el baseline correcto.

**HECHO COMPROBADO EN CÓDIGO.** No se editó el baseline. La verificación SHA-256 se repetirá tras preparar/publicar el documento y se registrará en la respuesta de entrega.

### 2.2 Identidad y parámetros observables

**HECHO COMPROBADO EN CÓDIGO.** El baseline declara `ENGINE_NAME = "SDV-SDI MQR Engine"`, `ENGINE_VERSION = "1.0.0"`, `REQUIRED_SAMPLE_RATE = 44100`, límite de dos canales, FFT por defecto 4096, hop 1024, `POWER_DEFAULT=2.0`, `EPSILON_DEFAULT=1e-9`, máscaras calculadas en `float64` y guardadas en `float32`. Los tres métodos de consenso y sus parámetros se declaran en constantes. [R15]

**PROPUESTA DE DISEÑO.** La variante debe declarar `MQR Stereo Experimental 0.1` como identidad separada y guardar el SHA-256 exacto del baseline en sus metadatos. No debe reemplazar ni alterar la identidad del baseline ni cambiar sus constantes.

---

## 3. Mapa del código real afectado

Las referencias de línea de esta sección apuntan al archivo baseline con el SHA-256 indicado en la sección 2. Los enlaces son relativos a este documento.

| Ref. | Símbolos y ubicación | Hechos relevantes comprobados |
|---|---|---|
| R1 | [`mono_downmix`, `FileInfo`, `probe_file`, `validate_mix`, `validate_guide`](../sdv_sdi_mqr_engine.py#L445-L575) | `mono_downmix()` promedia el eje de canales; se guardan metadatos de SR, canales y frames; Mix y guías mono se advierten, y más de dos canales se rechazan. |
| R2 | [`compare_durations`, `analyze_alignment`](../sdv_sdi_mqr_engine.py#L577-L930) | Duración se mide en muestras; alineación detecta un offset y declara `detect_only_no_correction`; su señal de correlación es mono. |
| R3 | [`stream_level_stats`, `analyze_guide_scale`](../sdv_sdi_mqr_engine.py#L938-L1013) | RMS/energía se calculan tras downmix; los factores de escala son mediciones y la política declarada es `none`. |
| R4 | [`FramePlan`, `read_span`, `stft_span_frames`, `OlaStream`](../sdv_sdi_mqr_engine.py#L1015-L1175) | Lectura por span conserva `(samples, channels)`; STFT produce `(channels, bins, frames)`; OLA acepta y emite múltiples canales. |
| R5 | [`compute_vocal_mask`, `apply_optional_smoothing`, estadísticas de máscara](../sdv_sdi_mqr_engine.py#L1166-L1236) | La fórmula actual recibe magnitudes 2D `(bins, F)`; `Mi=1-Mv`; smoothing es 2D y opcional. |
| R6 | [`PairwiseAccum`, `GlobalMaskAccum`, `confidence_and_disagreement`, `consensus_from_masks`](../sdv_sdi_mqr_engine.py#L1248-L1444) | Comparación, confianza, desacuerdo y consenso trabajan con listas de máscaras 2D; las funciones apilan modelos y conservan las tres reglas de consenso. |
| R7 | [`StereoAccum`, `IPDAccum`](../sdv_sdi_mqr_engine.py#L1542-L1610) | El diagnóstico estéreo interpreta canal 0 como L y canal 1 como R; calcula correlación mid/side e indicadores intercanal. |
| R8 | [`CandidateMetrics`, `CandidateRunner`](../sdv_sdi_mqr_engine.py#L1698-L2015) | Métricas temporales reducen Mix/salidas a mono; las métricas espectrales agregan el eje de canales; el candidato aplica máscaras al STFT del Mix y mantiene OLA/canales. |
| R9 | [`run_experiment`](../sdv_sdi_mqr_engine.py#L2040-L2215) | Valida entradas, analiza alineación/escala, crea el plan y organiza el pipeline y los reportes. |
| R10 | [`_open_memmap`, `_run_core`](../sdv_sdi_mqr_engine.py#L2027-L2533) | Memmaps de máscara; lectura de Mix/guías por bloques; reducción mono de guías en el recorrido central; consenso y aplicación al Mix por bloque; flush/cierre al finalizar. |
| R11 | [`post_wav_identity`](../sdv_sdi_mqr_engine.py#L2534-L2597) | Validación post-WAV streaming que actualmente downmixea Mix, SDV y SDI antes de la identidad; comprueba frames, no una igualdad completa de canales/SR. |
| R12 | [`build_document_meta`, `build_input_integrity`, `write_reports`, `build_validation_status`, `write_analysis_txt`](../sdv_sdi_mqr_engine.py#L2598-L3080) | Reportes registran motor/configuración, integridad, métricas y estados; el código conserva un esquema de 24 secciones y un informe legible. |
| R13 | [`run_self_test`](../sdv_sdi_mqr_engine.py#L3085-L3282) | Pruebas internas T1–T7; el caso end-to-end sintético usa canales duplicados, por lo que no demuestra independencia L/R. |
| R14 | [`write_pngs`, `build_arg_parser`, `main`](../sdv_sdi_mqr_engine.py#L3283-L3505) | PNG asume mapas 2D; `--mode` selecciona la etapa de ejecución, no un modo de canales; existe `--self-test`. |
| R15 | [Constantes de identidad, audio, máscara, consenso y bloques](../sdv_sdi_mqr_engine.py#L212-L285) | Parámetros originales que deben permanecer fijados para la comparación experimental. |

### 3.1 Flujo actual comprobado

1. `probe_file()` obtiene sample rate, canales, frames y SHA-256; `validate_mix()` y `validate_guide()` exigen 44100 Hz y admiten como máximo dos canales. No existe en esas funciones una regla de igualdad de canales entre Mix y cada guía. [R1][R15]
2. `run_experiment()` analiza alineación y escala y crea un `FramePlan` basado en los frames del Mix. Las guías más cortas se registran; la decisión D1 asigna máscara neutra fuera de su cobertura. [R2][R3][R9][R10]
3. `read_span()` conserva todos los canales leídos. `stft_span_frames()` ya emite un STFT complejo con eje de canal. [R4]
4. En cambio, `_run_core()` ejecuta `mono_downmix()` sobre cada span vocal e instrumental, calcula una máscara 2D por par y la usa para ambos canales del STFT del Mix mediante broadcasting. [R10]
5. `CandidateRunner` aplica `Mv` y `1-Mv` al STFT complejo del Mix; la fase de salida procede del Mix. OLA conserva el número de canales de entrada. [R8][R10]
6. `CandidateMetrics`, los reportes, el post-test y los PNG contienen agregaciones que en algunos casos son mono o 2D; deberán distinguirse de los resultados L/R de la variante. [R8][R11][R12][R14]

**HECHO COMPROBADO EN CÓDIGO.** El header del baseline también declara como invariantes la complementariedad de máscaras, la fase del Mix y el procesamiento single-pass por bloques; sus constantes acústicas están separadas de los modos CLI. [R15]

---

## 4. Inventario completo de `mono_downmix()` y clasificación funcional

**HECHO COMPROBADO EN CÓDIGO.** Se encontró una definición y once llamadas a `mono_downmix()` en el baseline. La función promedia los canales en `axis=1`; no es correcto eliminar todas sus llamadas indiscriminadamente. [R1]

| Llamada | Clase | Función actual | Decisión para la variante |
|---|---|---|---|
| `analyze_alignment()`, líneas 885 y 887 | **B — alineación/diagnóstico temporal** | Construye señales mono de Mix y guía para la correlación. La política no corrige muestras. La función acumula los bloques leídos en listas y concatena las señales completas antes de estimar el offset. [R2] | Puede continuar como **diagnóstico mono**. En `per_channel` se registra como offset común del archivo, nunca como dos offsets de aplicación independientes. No usar esa señal mono para calcular máscaras. Añadir diagnóstico L/R es opcional y no corrige canales; si las estimaciones discrepan, se informa la discrepancia. |
| `stream_level_stats()`, línea 952 | **C — métricas/validación** con relación indirecta a A | RMS y energía de nivel se calculan sobre la señal mono; `analyze_guide_scale()` registra factores. La política constante `GUIDE_SCALE_COMPENSATION` es `none`. [R3][R15] | Puede seguir como medición auxiliar identificada como mono. Mantener `none`; no crear normalización por canal. Si en otra versión se habilitara compensación, requeriría aprobación independiente y un diseño explícito; no forma parte de 0.1. |
| `CandidateMetrics.update_time()`, líneas 1805–1807 | **C — métricas/validación** | Calcula identidad y correlaciones temporales con señales mono. Un error de L puede cancelarse parcialmente con uno de R antes de medirlo. [R8] | Conservar los campos mono solo como `mono_aux`; agregar reconstrucción/SNR verdaderamente por canal y agregado estéreo. La métrica mono no será la métrica primaria de `per_channel`. |
| `_run_core()`, líneas 2325–2326 | **A — procesamiento central de separación** | Downmix de cada guía vocal/instrumental antes de STFT y máscara. Es el punto que impide máscaras independientes L/R. [R10] | **Debe bifurcarse por `mask_mode`.** Se conserva literalmente en `mono_shared`; en `per_channel` se lee y transforma cada canal de guía por separado. Se prohíbe usar su media como entrada de máscara o promediar máscaras después. Puede producirse una señal mono separada únicamente para métricas auxiliares etiquetadas. |
| `post_wav_identity()`, líneas 2556–2558 | **C — métricas/validación** | Downmix de Mix, SDV y SDI re-leídos para validar `Mix ≈ SDV+SDI`. [R11] | Se agrega comprobación por canal y agregada; la identidad mono permanece como diagnóstico auxiliar. Se validan además sample rate, canales y frames de los tres WAV. |
| No hay llamadas directas en builders, PNG ni self-test | **D — informes/visualizaciones; E — pruebas internas** | Son consumidores indirectos de matrices/métricas. `write_pngs()` espera mapas 2D; T7 crea Mix y guías con L/R idénticos. [R12][R13][R14] | Actualizar reportes y PNG para seleccionar L/R sin promediar. Añadir pruebas independientes de canales; no declarar que el self-test actual las cubre. |

### 4.1 Reducciones de canal que no usan `mono_downmix()`

**HECHO COMPROBADO EN CÓDIGO.** `CandidateMetrics.update_freq()` agrega magnitudes/energía a través del eje de canales y calcula perfiles promedio; `StereoAccum` e `IPDAccum` son métricas intercanal. Estas operaciones no son llamadas adicionales a `mono_downmix()`, pero sí deben clasificarse para evitar que una estadística agregada sea presentada como resultado L/R. [R7][R8]

**PROPUESTA DE DISEÑO.** Mantener las métricas espectrales agregadas existentes para compatibilidad, añadir sus formas por canal cuando midan propiedades de separación, y etiquetar cada salida como `L`, `R`, `stereo_aggregate` o `mono_aux`. No promediar máscaras, confianza ni desacuerdo para generar la salida.

---

## 5. Arquitectura propuesta para `per_channel`

### 5.1 Contrato de dimensiones

**PROPUESTA DE DISEÑO.** Para `C=2`, `B=n_fft//2+1` y `K=plan.K`:

- STFT del Mix: `X_mix.shape == (C, B, F)` por chunk.
- Máscara vocal individual: `Mv[pair, c].shape == (B, F)`.
- Máscara instrumental individual: `Mi[pair, c] = 1 - Mv[pair, c]`.
- Mapas de confianza/desacuerdo: `(C, B, F)` por chunk.
- Consensos vocales/instrumentales: `(C, B, F)` por chunk.
- Memmaps de `per_channel`: `(C, B, K)`; canal 0=L y canal 1=R.
- Memmaps de `mono_shared`: se conservan como `(B, K)` para no cambiar el formato histórico.

La forma por canal sigue directamente el orden que ya devuelve `stft_span_frames()` y evita una convención de ejes nueva. [R4][R10]

### 5.2 Cálculo por canal

**PROPUESTA DE DISEÑO.** Para cada par de guías `p` y canal `c`:

- `Mv[p,c] = V[p,c]^power / (V[p,c]^power + I[p,c]^power + epsilon)`
- `Mi[p,c] = 1 - Mv[p,c]`

Se mantienen `power`, `epsilon`, smoothing opcional y precisiones del baseline. El smoothing, si está habilitado, se aplica a cada plano 2D `(B,F)` por separado; el eje de canal no entra en el filtro 3×3. La cobertura D1 también se aplica por canal: a los frames sin cobertura de la guía se asigna `NEUTRAL_MASK_VALUE=0.5` y se registra la advertencia existente. [R5][R10][R15]

### 5.3 Aplicación al Mix

**PROPUESTA DE DISEÑO.** Para cada candidato y bin/frame:

```text
SDV_X[L] = X_mix[L] * Mv[L]
SDI_X[L] = X_mix[L] * (1 - Mv[L])
SDV_X[R] = X_mix[R] * Mv[R]
SDI_X[R] = X_mix[R] * (1 - Mv[R])
```

Equivalente vectorial: `SDV_X = X_mix * Mv` y `SDI_X = X_mix * (1-Mv)`, con ambos tensores de forma `(C,B,F)`. `OlaStream` ya acepta STFT de varios canales; la variante debe conservar el mismo `FramePlan`, el mismo índice de frame para L/R y un OLA por candidato. [R4][R8]

**Invariante propuesta por canal:**

- `Mv[c] + Mi[c] = 1`
- `SDV_X[c] + SDI_X[c] = X_mix[c]`

La identidad de reconstrucción es una comprobación de consistencia numérica, no evidencia de calidad de separación; el propio baseline lo declara así. [R8][R11]

**Prohibición explícita.** No calcular `mean(Mv[L], Mv[R])`, no apilar L/R como si fueran modelos de consenso y no promediar magnitudes de guías para alimentar `compute_vocal_mask()` en `per_channel`. La dimensión de consenso de modelos y la dimensión de canales son distintas. [R5][R6]

### 5.4 Pseudocódigo no ejecutable

```text
mask_mode = selector_explicitamente_registrado()
if mask_mode == "mono_shared":
    ejecutar_rama_historica_sin_cambios()
else:  # per_channel
    validar_mix_y_todas_las_guias_estereo_compatibles()
    para cada bloque de frames:
        X_mix = STFT(span_mix)                       # (2, B, F)
        para c en [0, 1]:
            masks_p = []
            para cada par p:
                Vc = STFT(span_vocal_p[:, c:c+1])[0]
                Ic = STFT(span_instr_p[:, c:c+1])[0]
                masks_p.append(formula_MQR(Vc, Ic))  # cada máscara (B, F)
            confidence[c], disagreement[c], c_k[c] = funciones_MQR(masks_p)
            consensus[c] = tres_consensos_MQR(masks_p, c_k[c])
            escribir_memmaps_del_canal(c, bloque)
        para cada candidato:
            Mv = leer_solo_el_bloque_del_candidato()  # (2, B, F)
            Mi = 1 - Mv
            aplicar_a_X_mix_sin_mezclar_canales()
            OLA_y_metricas_por_bloque()
```

Este pseudocódigo solo explica la propuesta; no es código implementado ni modifica el motor.

---

## 6. Compatibilidad con `mono_shared`

**HECHO COMPROBADO EN CÓDIGO.** En el baseline, `_run_core()` obtiene una máscara 2D de guías mono y la aplica como `mv_c[None, :, :]` al STFT del Mix; el broadcasting hace que esa máscara sea compartida por L/R. Las máscaras guardadas son 2D. [R10]

**PROPUESTA DE DISEÑO.** `mono_shared` debe conservar exactamente ese recorrido y ser el valor predeterminado de la variante experimental. El selector de canales es un concepto distinto del `--mode` actual (`dry_run`, `analysis_only`, `single_file`, `full_processing`). Se propone una opción nueva, independiente, por ejemplo `--mask-mode {mono_shared,per_channel}`, con default `mono_shared`; no se cambia `--mode` ni el baseline. [R14][R15]

La regresión debe mantener, en el mismo entorno y con los mismos parámetros:

- downmix histórico y su orden de operaciones;
- dimensiones `(B,F)` de mapas y nombres históricos de archivos;
- fórmula MQR, smoothing y política de cobertura;
- los tres candidatos de consenso y el candidato seleccionado;
- fase del Mix, OLA y salidas;
- significado de los campos de informe existentes.

**PROPUESTA DE DISEÑO.** La variante puede añadir al informe `engine_variant="MQR Stereo Experimental 0.1"` y `mask_mode="mono_shared"` sin alterar los resultados de audio/máscaras. Para reproducibilidad de resultados, comparar arrays/muestras y métricas de algoritmo, no el JSON completo: timestamps y la identidad de variante necesariamente diferirán. [R12]

**NO VERIFICADO.** La equivalencia todavía no ha sido ejecutada; se exige T1 antes de aprobar cualquier implementación.

---

## 7. Adaptación de los tres métodos de consenso

**HECHO COMPROBADO EN CÓDIGO.** `CONSENSUS_METHODS` contiene exactamente `weighted_mean`, `median` y `confidence_weighted_mean`. `consensus_from_masks()` devuelve los tres métodos; la media usa pesos iguales, la mediana opera por bin y la media ponderada usa `c_k`, `CONFIDENCE_BETA` y `CONFIDENCE_WEIGHT_FLOOR`. El default del baseline es `confidence_weighted_mean`, y el pipeline calcula los tres candidatos. [R6][R15]

**PROPUESTA DE DISEÑO.** En `per_channel`, se invocan las mismas reglas **una vez por canal**, usando solo la lista de modelos de ese canal:

- `weighted_mean[c] = mean_p(Mv[p,c])`.
- `median[c] = median_p(Mv[p,c])`.
- `confidence_weighted_mean[c] = sum_p(w[p,c] * Mv[p,c])`, con `w[p,c] = clip(c_k[p,c], floor)^beta / sum_j(...)`.

La dimensión de modelos es `p`; no incluye el canal. Se conserva el caso `N=1`, donde cada método equivale a la máscara individual. Se respetan los parámetros y el candidato de consenso seleccionado por la opción histórica `--consensus`. [R6][R15]

**Prohibido.** No se reemplaza un consenso por otro, no se introduce ponderación entre canales y no se selecciona un método nuevo. Las estadísticas de comparación de métodos y de modelos se informan por canal, además de cualquier agregado descriptivo explícitamente ponderado por cantidad de elementos.

---

## 8. Confianza y desacuerdo por canal

**HECHO COMPROBADO EN CÓDIGO.** Para `N>=2`, `confidence_and_disagreement()` calcula `disagreement=std(masks, axis=model)` y `confidence=clip(1-2*std,0,1)`. Calcula `c_k` como acuerdo leave-one-out `1-mean_j|Mv_k-Mv_j|`. Para `N=1`, devuelve confianza 1 y desacuerdo 0, degeneración que el informe debe declarar. [R6]

**PROPUESTA DE DISEÑO.** Aplicar esas mismas fórmulas por `(c,b,f)`, con la desviación entre modelos `p` dentro de un canal fijo. Guardar `confidence_L`, `confidence_R`, `disagreement_L` y `disagreement_R` (o tensores con eje `C` claramente documentado). Los resúmenes agregados deben ser pooling de sumas y conteos, no promedios de mapas usados para producir audio. `confidence` sigue significando concordancia entre modelos, **no** probabilidad de que la separación sea físicamente correcta. [R6][R12]

**PROPUESTA DE DISEÑO.** Los reportes deben incluir la forma exacta de cada mapa, orden de ejes, dtype de cálculo/almacenamiento, número de modelos, método y parámetros (`beta`, `floor`). Los mapas no se colapsan a mono para guardarse ni para visualizarlos.

---

## 9. Alineación, fase y geometría estéreo

### 9.1 Alineación temporal común

**HECHO COMPROBADO EN CÓDIGO.** `analyze_alignment()` lee Mix y guía en bloques, los convierte a mono, estima una correlación gruesa y una refinada, etiqueta `ALIGNED`/`WARNING`/`MISALIGNED` y declara `detect_only_no_correction`. El baseline no desplaza el audio automáticamente. [R2]

**PROPUESTA DE DISEÑO.** En 0.1, la alineación sigue siendo detect-only. Cada archivo de guía obtiene un solo offset de diagnóstico compartido por sus dos canales. No se estiman ni aplican desplazamientos L/R separados. Así se evita crear un retardo diferencial artificial. Si en una futura etapa se autorizara corrección, tendría que aplicarse el mismo offset entero a L y R de esa guía; esa corrección no forma parte de este diseño.

**HIPÓTESIS PENDIENTE.** Un downmix de alineación puede ocultar offsets distintos por canal o cancelaciones de contenido. Si se agregan diagnósticos de offset L/R, deben etiquetarse como diagnósticos y nunca cambiar el offset común de procesamiento sin una decisión posterior. No se establece aquí un umbral acústico nuevo. [R2]

### 9.2 Fase, orientación y geometría

**HECHO COMPROBADO EN CÓDIGO.** `stft_span_frames()` conserva el canal y `CandidateRunner` aplica máscaras reales al STFT complejo del Mix. `StereoAccum` interpreta `x[:,0]` como L y `x[:,1]` como R; `IPDAccum` informa relación intercanal. [R4][R7][R8]

**PROPUESTA DE DISEÑO.** Mantener orden fijo `0=L`, `1=R` desde lectura hasta WAV y reportarlo. No ordenar, permutar, balancear ni intercambiar canales automáticamente. Como las máscaras son escalares reales no negativas, no se aplica una rotación explícita de fase; cada canal conserva la fase del STFT del Mix en bins con máscara distinta de cero. Los niveles relativos y la anchura estéreo sí pueden cambiar porque `Mv_L` y `Mv_R` pueden diferir; por eso se conservan e informan `StereoAccum`/`IPDAccum` y métricas de reconstrucción por canal. Los bins donde un canal queda en cero tienen fase no definida y deben tratarse como tales en la interpretación del diagnóstico. [R4][R7][R8]

### 9.3 Política de canales incompatibles

**HECHO COMPROBADO EN CÓDIGO.** Las validaciones actuales aceptan 1–2 canales de forma independiente y generan warning para un Mix o guía mono; no comprueban que canales de Mix y guías coincidan. [R1]

**PROPUESTA DE DISEÑO.** Política v0.1:

| Entrada / modo | Resultado propuesto |
|---|---|
| `mono_shared`, Mix mono | Conservar el comportamiento histórico de un canal. |
| `mono_shared`, Mix estéreo y guía mono | Conservar aceptación con warning y máscara compartida histórica; reportar que la guía era mono. No declarar dos observaciones independientes. |
| `per_channel`, Mix estéreo y cada guía vocal/instrumental estéreo | Aceptar si todos los demás requisitos son válidos; mapear canal 0→L y 1→R. |
| `per_channel`, Mix mono | Rechazar: no existe par L/R que procesar. Usar `mono_shared` si se desea ejecutar el caso mono. |
| `per_channel`, cualquier guía mono, o V/I con números de canales diferentes | Rechazar antes del procesamiento. No duplicar el canal mono ni difundir máscaras. |
| Más de dos canales | Rechazar, como la política actual. |

No se propone una opción `duplicate_mono` en 0.1. Si se considerara más adelante, exigiría un modo nombrado, consentimiento explícito y reportes que digan que ambos planos provienen de la misma señal mono; no sería la ruta `per_channel` definida aquí.

### 9.4 Frecuencia de muestreo y duración

**HECHO COMPROBADO EN CÓDIGO.** Mix y guías se validan contra 44100 Hz; el código declara que no resamplea. Las diferencias de duración se miden y advierten, sin trimming automático. La cobertura de una guía corta usa `0.5` en frames sin guía. [R1][R2][R10][R15]

**PROPUESTA DE DISEÑO.** Mantener esas reglas sin conversiones implícitas:

- SR distinto de 44100 Hz: error de validación; no resamplear.
- Longitudes distintas: registrar frames y milisegundos de diferencia; no truncar archivos ni estirar audio. Si la guía es más corta, aplicar D1 por igual a L/R en los frames sin cobertura. Si es más larga, ignorar el excedente fuera del plan del Mix. Mantener el warning de duración.
- Canal count no compatible con `per_channel`: error, no broadcast ni duplicación.
- Las salidas se escriben con el mismo número de canales, sample rate y longitud que el Mix; el post-test comprueba esos metadatos y la identidad por canal.

---

## 10. Memoria, bloques y Termux/Android

### 10.1 Hechos del baseline

**HECHO COMPROBADO EN CÓDIGO.** El baseline usa `CHUNK_FRAMES_DEFAULT=256`, limita pares con `MAX_PAIRS=16`, guarda máscaras en memmaps `float32`, y procesa STFT/OLA por bloques. En cada bloque, sin embargo, mantiene datos TF de pares en `pair_data`; `confidence_and_disagreement()` y `consensus_from_masks()` apilan listas con `np.stack`; se crean temporalmente mapas y candidatos. Los memmaps actuales suman `2*N + 8` matrices `(B,K)`: dos máscaras por par, seis máscaras de consenso y dos mapas de confianza/desacuerdo. [R6][R10][R15]

**HECHO COMPROBADO EN CÓDIGO.** Hay `flush()` de memmaps y cierre normal de entradas/escritores al final del recorrido. El cierre de los writers se hace mediante `CandidateRunner.close()` en la ruta de éxito; la implementación futura debe asegurar su cierre también ante excepciones. El código no registra actualmente un máximo de RSS/memoria en el reporte; sí mide tiempo monotónico y lo registra en el log. [R8][R9][R10][R12]

### 10.2 Estimación de crecimiento

**HIPÓTESIS PENDIENTE — estimación estática, no medición.** Con los defaults, `B=2049` y `F=256`; un mapa `(B,F)` ocupa aproximadamente 4.00 MiB en `float64` o 2.00 MiB en `float32`. Con 16 pares, solo los tres mapas TF retenidos por par (`v_mag`, `i_mag`, `Mv`) representan aproximadamente 192 MiB para un canal, antes de `np.stack`, mapas de consenso, STFT complejas, arrays temporales y candidatos. Si se mantienen ambos canales simultáneamente, esa parte puede aproximarse al doble. No es una medida de RSS ni un límite de dispositivo. [R6][R10][R15]

El tamaño de almacenamiento de máscaras es, aproximadamente:

`bytes_memmaps = (2*N + 8) * C * B * K * sizeof(float32)`

Para `mono_shared` se mantiene `C=1` en el layout de máscaras; para `per_channel`, `C=2`. Por tanto, el almacenamiento persistente de mapas se duplica frente a un layout de un solo plano. No se cargarán máscaras completas de `K` frames en RAM. [R10]

### 10.3 Estrategia propuesta

**PROPUESTA DE DISEÑO.** Para 0.1:

1. Conservar el procesamiento del audio por bloques y `FramePlan`/`OlaStream`; no cambiar FFT, hop, ventana, power, epsilon, precisión, subtype ni smoothing default. [R4][R15]
2. En `per_channel`, generar máscaras, estadísticas, confianza/desacuerdo y consenso por canal; liberar las matrices de trabajo de L antes de acumular el conjunto equivalente de R cuando sea posible.
3. Escribir cada plano del bloque a memmap y, para cada candidato, leer únicamente la rebanada necesaria. El audio final continúa pasando por el Mix STFT del bloque; no se retienen máscaras completas por pista.
4. Evitar `np.stack` redundantes entre el cálculo de confianza y el cálculo de consenso. Si una copia no se puede eliminar sin cambiar resultados, documentarla y presupuestarla; no cambiar la definición matemática.
5. Preservar como `mono_aux` las mediciones actuales de nivel, alineación y correlación con guías. En el camino de separación, ninguna máscara `per_channel` depende de esos downmixes.
6. Medir memoria máxima mediante una fuente disponible sin dependencia nueva: preferir `VmHWM`/`VmRSS` de `/proc/self/status` en Android/Linux; usar `resource.getrusage` solo si está disponible y normalizar sus unidades. Registrar fuente y bytes; si ninguna fuente es válida, escribir `null` y `unavailable`, nunca inventar un valor. `tracemalloc` solo no representa las asignaciones nativas de NumPy/SciPy y no bastaría como RSS.
7. Envolver inputs, writers y memmaps en cierre/flush garantizado por `try/finally`; si ocurre una excepción, soltar las referencias a memmaps después de `flush()` y cerrar los `SoundFile` abiertos. No añadir `psutil` u otra dependencia.

**RIESGO.** Si se conserva toda la pila `(N,C,B,F)` de guías/máscaras en RAM, el coste puede exceder la memoria disponible en Termux. La estrategia exacta de reuso/spooling debe verificarse con T12 en un dispositivo objetivo antes de autorizar despliegue.

**NO VERIFICADO.** No se midió RSS, tiempo, presión de memoria ni escritura de memmaps en este encargo.

---

## 11. Métricas e informes

### 11.1 Métricas requeridas para el resultado real

**PROPUESTA DE DISEÑO.** Cada candidato debe exponer `L`, `R` y `stereo_aggregate`, sin sustituirlos por un downmix:

- **Reconstrucción por canal:** `err_c = Mix_c - SDV_c - SDI_c`; `rms_error_c = sqrt(sum(err_c²)/N)`; `SNR_c = 10*log10(sum(Mix_c²)/sum(err_c²))`, con casos silenciosos/no finitos representados explícitamente.
- **Agregado estéreo:** usar pooling de energía/suma de cuadrados: `SNR_stereo = 10*log10((Σ_c Σ_n Mix[c,n]²)/(Σ_c Σ_n err[c,n]²))`; no calcular la media aritmética de `SNR_L` y `SNR_R`. Documentar si RMS agregado divide entre `C*N`.
- **Complementariedad por canal:** máximos y medias de `|Mv_c+Mi_c-1|`, y dimensión/dtype del mapa. Debido a almacenamiento `float32`, definir tolerancia de cuantización antes de ejecutar pruebas; la identidad usada para aplicar audio debe derivarse del mismo `Mv` de cálculo.
- **Dimensiones de máscaras:** `mask_mode`, `mask_shape`, orden de ejes, `L/R`, bins, frames, número de guías y dtype de cálculo/guardado.
- **Confianza/desacuerdo:** medias/distribuciones y forma por canal, más definición exacta y cantidad de modelos.
- **Memoria/tiempo:** máximo RSS observado y su fuente; duración monotónica total y, si se instrumenta, tiempos de lectura/STFT/máscaras/consenso/OLA/reportes.
- **Identidad/procedencia:** `engine_variant="MQR Stereo Experimental 0.1"`, SHA-256 del baseline, `mask_mode`, valores acústicos, versión de Python/NumPy/SciPy/soundfile, hashes de entradas y disposición `0=L,1=R`.

La SNR de identidad exacta no debe presentarse como calidad de separación; el baseline declara expresamente que su prueba mide el coste numérico de reconstrucción, no la calidad. [R8][R11]

### 11.2 Compatibilidad del reporte

**HECHO COMPROBADO EN CÓDIGO.** `build_document_meta()` registra la versión actual, el modo CLI y config snapshot, pero no hay identidad de variante ni `mask_mode`. Los 24 nombres de secciones del `analysis.json` y su salida legible se construyen en `write_reports()`/`write_analysis_txt()`. [R12]

**PROPUESTA DE DISEÑO.** Mantener los nombres/orden de secciones existentes; agregar campos, no renombrar las claves históricas. Distinguir explícitamente:

- `processing_mode` (los modos CLI actuales) de `mask_mode` (`mono_shared`/`per_channel`);
- `engine`/`engine_version` del identificador exacto de la variante experimental;
- las métricas `mono_aux` de `L`, `R` y `stereo_aggregate`;
- mapas/métricas que se calcularon por canal de estadísticas que son solo agregadas.

En `analysis.txt`, incluir arriba identidad de variante y `mask_mode`, luego una tabla L/R/agregado; en `analysis.json`, incluir dimensiones y mapeo de canales. No registrar `PASS` por el mero hecho de que `SDV+SDI≈Mix`; no reinterpretar `UNKNOWN` ni `NOT_EXECUTED` como aprobación. [R12]

### 11.3 Visualización

**HECHO COMPROBADO EN CÓDIGO.** `write_pngs()` carga cuatro mapas con supuesta forma 2D y dibuja un único `imshow`. [R14]

**PROPUESTA DE DISEÑO.** Para `per_channel`, generar archivos separados como `confidence_L.png`, `confidence_R.png`, `disagreement_L.png`, `disagreement_R.png` y máscaras de consenso por canal. Nunca crear una imagen promedio L/R que pueda confundirse con la máscara aplicada. Para `mono_shared`, conservar imágenes/nombres históricos.

---

## 12. Pruebas de aceptación propuestas — no ejecutadas

**Estado global de las pruebas:** `NOT_EXECUTED`. La existencia de estas definiciones no es evidencia de que pasen. Todas las entradas serán sintéticas, generadas determinísticamente y en directorios temporales. No se usarán `Lethean River`, `Highlights` ni audio real. Se conservarán los parámetros acústicos originales; ningún ensayo de esta propuesta se ejecutó.

### T1. Regresión de `mono_shared`

- **Objetivo:** demostrar que la rama histórica de la variante coincide con el baseline.
- **Entrada sintética:** Mix estéreo determinista con L/R distintos y dos pares V/I sintéticos; mismos archivos de entrada para baseline y variante.
- **Procedimiento:** en el mismo intérprete/dependencias/configuración, producir máscaras, mapas y WAV en directorios separados con `mask_mode=mono_shared`; comparar arrays de máscaras y muestras WAV, además de métricas algorítmicas relevantes.
- **Resultado esperado:** downmix, máscara compartida, consenso y salidas iguales; solo los campos de identidad/versionado nuevos difieren en reportes.
- **PASS:** en el mismo entorno, `np.array_equal` para todos los arrays de máscaras y muestras WAV decodificadas; se excluyen campos de reporte que por diseño difieren (timestamp e identidad de variante). `mask_mode` queda registrado como `mono_shared`.
- **Fallo:** cualquier diferencia de máscara, muestra, consenso, parámetro o default; etiqueta de modo ausente/incorrecta.

### T2. Geometría correcta de máscaras L/R

- **Objetivo:** comprobar canales/ejes de STFT, máscaras, confianza y desacuerdo.
- **Entrada sintética:** Mix y guías estéreo de distinta señal en cada canal, número de frames no múltiplo de `chunk_frames`.
- **Procedimiento:** inspeccionar shapes en todos los bloques y los memmaps resultantes.
- **Resultado esperado:** STFT por bloque `(2,B,F)`; máscaras/maps en disco `(2,B,K)` con índice 0=L y 1=R; `B=n_fft//2+1` y `K=FramePlan.K`.
- **PASS:** todos los shapes, etiquetas y cobertura coinciden; ningún eje se invierte o pierde.
- **Fallo:** forma 2D en `per_channel`, broadcasting implícito, canal permutado o dimensión de canal mezclada con modelos.

### T3. Independencia cuando las guías L/R difieren

- **Objetivo:** comprobar que L y R pueden producir máscaras distintas.
- **Entrada sintética:** en un bin/frame, guía L con magnitud vocal alta e instrumental baja; guía R con relación opuesta; repetir para más de un par con valores deterministas.
- **Procedimiento:** calcular las máscaras en cada canal y seguirlas hasta los memmaps y candidatos.
- **Resultado esperado:** `Mv_L` y `Mv_R` difieren en el bin elegido de acuerdo con la fórmula MQR; la diferencia sobrevive al consenso por canal.
- **PASS:** las fórmulas por canal se verifican y `Mv_L != Mv_R` en los puntos testigo; no se produce una media L/R posterior.
- **Fallo:** ambas máscaras se vuelven idénticas por un downmix/broadcast, o la diferencia solo aparece en una visualización y no en la aplicación.

### T4. Complementariedad por canal

- **Objetivo:** comprobar `Mi_L=1-Mv_L` y `Mi_R=1-Mv_R`.
- **Entrada sintética:** máscaras con valores interiores, 0 y cercanos a 1, procesadas en float64 y guardadas con el dtype declarado.
- **Procedimiento:** verificar complemento antes de almacenar y al reabrir memmaps; medir también `Mv+Mi` con tolerancia que cubra únicamente cuantización float32 definida antes del test.
- **Resultado esperado:** cada canal mantiene su pareja complementaria; no hay optimización independiente de `Mi`.
- **PASS:** antes de guardar, `max_abs(Mv+Mi-1) <= 1e-12`; al reabrir mapas float32, `max_abs(Mv+Mi-1) <= 1e-7`; ambos canales se comprueban por separado.
- **Fallo:** complemento calculado entre canales, error fuera de esos límites o uso de máscaras instrumental/vocal independientes.

### T5. Aplicación correcta de máscaras al Mix

- **Objetivo:** demostrar que cada máscara solo afecta su canal correspondiente.
- **Entrada sintética:** dos STFT complejas distintas con amplitudes y fases distintas por canal; máscaras L/R distintas conocidas.
- **Procedimiento:** comparar cada salida TF con multiplicación esperada y sumar SDV+SDI por canal.
- **Resultado esperado:** `Xv[c]=Xmix[c]*Mv[c]`, `Xi[c]=Xmix[c]*(1-Mv[c])`; identidad compleja por canal dentro de tolerancia numérica.
- **PASS:** las cuatro ecuaciones L/R se verifican con `rtol=1e-12`, `atol=1e-12`; no hay promedio L/R antes de multiplicar.
- **Fallo:** máscara L aplicada a R, fase tomada de guía, máscara promediada o diferencia de identidad fuera de esa tolerancia.

### T6. Funcionamiento de los tres consensos

- **Objetivo:** preservar los tres métodos y sus fórmulas, por canal.
- **Entrada sintética:** al menos tres mapas de modelos por canal con valores conocidos; incluir `N=1`.
- **Procedimiento:** comparar `weighted_mean`, `median` y `confidence_weighted_mean` por separado para L y R usando los parámetros originales (`beta`, `floor`).
- **Resultado esperado:** media aritmética, mediana por bin y ponderación de confianza leave-one-out; `N=1` trivial para los tres.
- **PASS:** los tres nombres existen, los resultados coinciden con cálculo de referencia y cada canal solo recibe sus propios modelos.
- **Fallo:** método eliminado/renombrado, peso distinto, consenso entre canales o salida ausente.

### T7. Confianza y desacuerdo por canal

- **Objetivo:** verificar independencia y fórmulas de mapas.
- **Entrada sintética:** conjuntos de máscaras con varianzas diferentes en L y R; casos `N=1` y `N>=2`.
- **Procedimiento:** calcular referencia directa de `std`, `clip(1-2*std)` y `c_k` leave-one-out para cada canal.
- **Resultado esperado:** confianza/desacuerdo L/R distintos cuando los modelos difieren; degenerate `N=1` explícito.
- **PASS:** valores por canal coinciden con las fórmulas del baseline y reportan el número de modelos; no se usa confianza como verdad física.
- **Fallo:** se calcula `std` sobre canal junto con modelo, hay mezcla L/R, o `N=1` se oculta.

### T8. Métricas de reconstrucción por canal

- **Objetivo:** comprobar RMS/SNR L, R y agregado sin cancelación mono.
- **Entrada sintética:** arrays temporales con Mix y errores controlados distintos en L y R, incluyendo canal silencioso como caso definido.
- **Procedimiento:** alimentar la capa de métricas con `Mix`, SDV y SDI sintéticos; comparar contra sumas de cuadrados de referencia independientes y agregadas.
- **Resultado esperado:** `rms_error_L`, `rms_error_R`, `SNR_L`, `SNR_R` y pooling `stereo_aggregate`; la métrica mono, si existe, queda secundaria.
- **PASS:** cada valor concuerda con cálculo independiente y el SNR agregado usa razón de energías sumadas, no promedio de dB.
- **Fallo:** cancelación L/R oculta error, agregación incorrecta o se interpreta identidad como calidad.

### T9. Continuidad entre bloques

- **Objetivo:** verificar que no hay saltos, muestras duplicadas/perdidas ni reinicio de OLA entre bloques.
- **Entrada sintética:** señal estéreo determinista, longitud no múltiplo de bloque, máscaras L/R conocidas y `smoothing=False` para aislar continuidad del filtro opcional.
- **Procedimiento:** comparar salida de una pasada con una configuración de un bloque frente a múltiples bloques y último bloque parcial; comprobar índices emitidos por OLA en L/R.
- **Resultado esperado:** mismo número de muestras/canales, límites continuos y señales iguales dentro de tolerancia numérica.
- **PASS:** longitud exacta del Mix, cobertura sin huecos/solapes y `max_abs_diff <= 1e-12` entre las dos particiones; `flush` no duplica región.
- **Fallo:** desalineación de canal, salto en frontera, `flush` que duplica/omite muestras o acumulación de estado distinto por canal.

### T10. Manejo de guías mono y estéreo

- **Objetivo:** hacer visible y determinista la política de canales.
- **Entrada sintética:** casos Mix mono/estéreo, guías mono/estéreo y par V/I con conteos diferentes.
- **Procedimiento:** probar cada combinación en `mono_shared` y `per_channel` antes de abrir el pipeline TF.
- **Resultado esperado:** `mono_shared` conserva warning histórico para guía mono; `per_channel` acepta solo Mix y todos los V/I en estéreo, sin duplicación.
- **PASS:** cada caso tiene decisión/log/reporte inequívocos; una guía mono no se reporta como dos guías independientes.
- **Fallo:** broadcast, duplicación automática, aceptación silenciosa o forma de salida distinta del Mix.

### T11. Validación de canales, duración y sample rate

- **Objetivo:** cubrir incompatibilidades y la política de no convertir silenciosamente.
- **Entrada sintética:** archivos temporales generados a 44100 Hz y casos de control a 48000 Hz; 1, 2 y >2 canales; frames iguales, guía más corta y guía más larga.
- **Procedimiento:** correr validación de metadatos únicamente en la futura suite sintética; comprobar estados antes de procesar y cobertura D1 para las duraciones distintas.
- **Resultado esperado:** SR distinto y canales incompatibles para `per_channel` se rechazan; más de 2 canales se rechazan; duración distinta se advierte, no se recorta ni resamplea; guía corta usa máscara neutra en frames sin cobertura y guía larga ignora excedente.
- **PASS:** errores/warnings, frames, sample rates, canales y decisión de cobertura quedan registrados y corresponden exactamente a la política.
- **Fallo:** resample/trim/cambio de canal no autorizado, ausencia de warning o aceptación de guía incompatible como estéreo.

### T12. Memoria y estabilidad

- **Objetivo:** comprobar uso acotado de RAM, escrituras memmap, cierre de recursos y ejecución en Termux.
- **Entrada sintética:** fixture determinista estéreo; perfiles de duración corta y al menos 3× duración, pares y `chunk_frames` fijos; corrida específica con el máximo de pares soportado como estrés.
- **Procedimiento:** medir RSS máximo mediante la fuente registrada; verificar dimensiones/tamaño de memmaps, límites de bloques y que el crecimiento de duración no materializa matrices `(B,K)` completas en RAM. Ejecutar la prueba en un dispositivo Termux objetivo con presupuesto de memoria declarado en el fixture del dispositivo.
- **Resultado esperado:** RAM de trabajo acotada por bloque/modelos/candidatos; disco de máscaras crece conforme a `(2*N+8)*C*B*K*4`; lectores y escritores se cierran incluso con excepción inducida en un test sintético.
- **PASS:** `peak_rss_bytes` está disponible y no supera el presupuesto predeclarado del dispositivo; no hay crecimiento proporcional a K en las estructuras RAM; todos los memmaps/WAV son legibles y los recursos quedan cerrados. Sin presupuesto de dispositivo o sin medidor RSS fiable, el estado es `NOT_EXECUTED`, no PASS.
- **Fallo:** OOM, RSS supera presupuesto, matrices TF completas cargadas, archivo truncado, descriptor abierto o memoria que crece con toda la duración.

### T13. Procedencia y reproducibilidad

- **Objetivo:** poder identificar exactamente variante, baseline, entradas y parámetros de cada resultado.
- **Entrada sintética:** mismo fixture determinista generado con semilla fija y SHA-256 calculado para Mix/guías.
- **Procedimiento:** dos ejecuciones separadas de la futura implementación con entorno/configuración idénticos; comparar hashes de máscaras/WAV y metadatos; excluir timestamp/paths temporales de igualdad literal del JSON.
- **Resultado esperado:** ambos reportes nombran `MQR Stereo Experimental 0.1`, SHA-256 del baseline, `mask_mode`, mapeo L/R, parámetros, consenso, hashes de entradas, versiones de dependencias, dimensiones, tiempo y fuente de memoria.
- **PASS:** identidad completa presente; artefactos deterministas iguales bajo el mismo entorno y configuración; se registran los estados honestamente.
- **Fallo:** el reporte solo dice `SDV-SDI MQR Engine 1.0.0`, no identifica modo/canales, difieren artefactos sin explicación o transforma `UNKNOWN`/`NOT_EXECUTED` en PASS.

---

## 13. Riesgos técnicos

| Riesgo | Evidencia/causa | Mitigación propuesta |
|---|---|---|
| Broadcasting accidental o eje confundido | Baseline usa mapas 2D y broadcasting de máscara compartida; estadísticas/consenso esperan `(B,F)`. [R5][R6][R10] | Aserciones de shape en límites de STFT, máscara, memmap y candidato; tests T2/T5. |
| Aumento de memoria/RAM insuficiente en Android | Pares acumulados y `np.stack`; per-channel duplica planos si ambos canales se retienen. [R6][R10] | Procesar un canal por vez para cálculo de máscaras, memmaps por bloque, medir RSS y ejecutar T12 en dispositivo objetivo. |
| Falsa confianza del consenso | El baseline define confianza como acuerdo entre modelos, no verdad física. [R6][R12] | Mantener ese caveat en JSON/TXT y mapas L/R. |
| Downmix de alineación oculta discrepancias L/R | La correlación del baseline usa una señal mono y no corrige offset. [R2] | Offset de archivo común, detect-only; diagnósticos por canal opcionales y no aplicados. |
| Guía mono representada como dos guías | Validadores históricos permiten mono con warning. [R1] | Rechazar mono en `per_channel`; `mono_shared` es alternativa explícita. |
| Diferencias de duración interpretadas como ceros útiles | El baseline marca D1 con máscara neutra fuera de cobertura. [R10] | Mantener warning, registrar frames y explicar el uso de 0.5 por canal. |
| Cambios de anchura/energía intercanal | Máscaras reales distintas cambian amplitudes L/R aunque no roten explícitamente la fase de cada canal. [R7][R8] | Métricas estéreo, IPD, niveles y gráficos L/R; no prometer conservación exacta de la imagen estéreo. |
| Regresión del modo histórico | El procesamiento cruza lectores, consenso, memmaps, candidatos y métricas. [R9][R10] | Rama de código `mono_shared` aislada y T1 obligatoria. |
| Métrica de identidad confundida con calidad | Identidad es algebraica y el baseline la describe como validación del camino numérico. [R8][R11] | Presentarla separada de bleeding/fidelity y no como prueba de separación. |
| Reporte o PNG ambiguo | Los reportes actuales no declaran `mask_mode`; PNG carga mapas 2D. [R12][R14] | Añadir variant/mode/layout y visualización independiente L/R. |
| Recurso sin cerrar tras error | `CandidateRunner.close()` se llama en la ruta normal. [R8][R10] | `try/finally` probado con fallo sintético, flush de memmaps y cierre garantizado. |
| Deriva de baseline | El diseño depende de un archivo exacto. | Fijar el SHA-256 esperado en la variante, validarlo antes de ejecutar y registrar hash en el reporte; abortar ante discrepancia. |

---

## 14. Alternativas de implementación consideradas

### A. Mantener solo `mono_shared`

**HECHO COMPROBADO EN CÓDIGO.** Es el comportamiento actual: guías mono y máscara compartida aplicada al Mix multicanal. [R10]

**Decisión:** conservarlo como modo histórico y default; por sí solo no cumple el objetivo de máscaras independientes.

### B. Promediar magnitudes L/R y generar una máscara compartida nueva

**PROPUESTA DESCARTADA.** Seguiría generando una máscara compartida y no permitiría resultados independientes por canal. Cambiaría además la relación entre la magnitud del downmix y el promedio de magnitudes; no es el objetivo `per_channel`.

### C. Máscaras L/R independientes según este diseño

**PROPUESTA SELECCIONADA PARA EVALUACIÓN.** Mantiene fórmula, parámetros, modelos y consensos; añade únicamente una dimensión de canal en `per_channel`. Es la única alternativa aquí que satisface directamente la independencia solicitada.

### D. Máscaras Mid/Side o consenso entre L/R

**PROPUESTA DESCARTADA PARA 0.1.** Cambiaría el dominio de cálculo, geometría y definición algorítmica; no equivale a procesar L/R independientemente ni está solicitado.

### E. Duplicar guías mono automáticamente en `per_channel`

**PROPUESTA DESCARTADA PARA 0.1.** Crearía dos entradas numéricamente iguales a partir de una sola guía y podría presentarlas engañosamente como observaciones estéreo. La política propuesta es rechazo explícito.

### F. Modificar el archivo baseline en sitio

**PROPUESTA DESCARTADA.** Contradice el requisito de proteger SHA/configuración del motor original y dificultaría la reproducción histórica.

### G. Extraer lógica común a una biblioteca refactorizando baseline

**PROPUESTA DESCARTADA PARA LA PRIMERA ENTREGA.** Sería posible en otra evolución, pero requeriría alterar el baseline o su organización, expresamente fuera de alcance.

### H. Archivo experimental independiente basado en la copia verificada

**PROPUESTA RECOMENDADA.** Crear un hermano experimental que declare la procedencia SHA-256 del baseline y contenga las bifurcaciones; conservar intacto el original. Reduce el acoplamiento del modo experimental al runtime del baseline, a costa de duplicación y riesgo de deriva, mitigado por el pin de hash y T1.

---

## 15. Estimación de complejidad

**HIPÓTESIS PENDIENTE — estimación de planificación, no medición.** Complejidad **alta / XL** por el alcance transversal, no por la fórmula de máscara aislada.

| Trabajo futuro | Estimación orientativa |
|---|---:|
| Variante separada, identidad y selector de modo; puerta de SHA baseline | 1–2 días de ingeniería |
| Tensores por canal, consenso/confianza y memmaps por canal | 2–4 días |
| Aplicación/OLA, métricas L/R/agregadas y post-WAV | 2–4 días |
| Validación mono/estéreo, duración/SR, reportes y PNG | 1–3 días |
| T1–T13, revisión CodeRabbit/técnica y perfil Termux | 3–5 días |
| **Total** | **9–18 días de ingeniería** |

El coste de cálculo de máscara/guía puede acercarse a 2× en `per_channel` frente a downmix de guías, y el almacenamiento de mapas se duplica por el eje de canal. El crecimiento asintótico por audio sigue siendo por bloques; el factor de RAM real depende de la gestión de temporales y debe medirse con T12. Esta estimación no autoriza ni inicia esos trabajos.

---

## 16. Recomendación técnica final

**PROPUESTA DE DISEÑO.** Recomiendo someter a decisión del responsable técnico la siguiente propuesta, sin implementarla aún:

1. Crear un ejecutable hermano `sdv_sdi_mqr_stereo_experimental.py`, versión exacta `MQR Stereo Experimental 0.1`, con procedencia fijada al SHA-256 del baseline auditado.
2. Mantener `mono_shared` como default y preservar su camino numérico; añadir selector independiente `--mask-mode` en el nuevo ejecutable.
3. Definir `per_channel` como modo estrictamente estéreo: Mix y todas las guías V/I deben tener dos canales y 44100 Hz; no duplicar guías mono ni resamplear.
4. Usar máscaras `(2,B,F)` por bloque y `(2,B,K)` en memmap; ejecutar fórmulas, confianza/desacuerdo y cada consenso separadamente por canal. Aplicar cada máscara solo al canal homólogo del STFT complejo del Mix.
5. Conservar todos los parámetros acústicos originales, guías históricas, política D1 y los tres métodos de consenso; no incorporar procesado adicional.
6. Mantener métricas mono existentes solo como auxiliares explícitamente etiquetadas; hacer primarias las métricas L, R y el agregado por energía. Registrar memoria, tiempo, variant, mode, dimensiones y hashes de entrada.
7. No considerar aprobado el diseño ni construido el motor hasta que la autoridad final seleccione o combine propuestas y autorice una fase de implementación. Después, T1–T13 deberán ejecutarse en fixtures sintéticos y T12 en Termux; sus estados se reportarán sin convertir `NOT_EXECUTED` en `PASS`.

**Estado final de este documento:** `DESIGN_COMPLETE — IMPLEMENTATION_NOT_EXECUTED`.
**Estado de MQR Stereo Experimental 0.1:** `NOT_IMPLEMENTED`, `NOT_TESTED`, `NOT_APPROVED`.

---

## 17. Archivos para una implementación futura

**PROPUESTA DE DISEÑO — lista mínima y no ejecutada:**

| Archivo | Tratamiento futuro propuesto |
|---|---|
| `Proyecto SDV-SDI_SGM/sdv_sdi_mqr_engine.py` | **No modificar.** SHA-256 protegido `5990ebe41177b62c57290a7b95a4a0408774878a7217341c40ab87d53737a479`. |
| `Proyecto SDV-SDI_SGM/sdv_sdi_mqr_stereo_experimental.py` | **Añadir** como motor separado, identidad `MQR Stereo Experimental 0.1`; contiene modo histórico y bifurcación `per_channel`. |
| `Proyecto SDV-SDI_SGM/experimental_design/tests/test_mqr_stereo_experimental.py` | **Añadir** tests sintéticos T1–T13; sin audios reales. |
| Este documento | Mantener como diseño separado; no convertirlo automáticamente en aprobación ni modificar documentación oficial existente. |
| `MOTOR_SEP_SDV-SDI_EVO.py`, `MOTOR_SEP_SDV-SDI_v3*.py` | **No modificar.** Fuera de alcance absoluto. |

No se requiere nueva dependencia Python en el diseño propuesto; se reutilizan NumPy, SciPy y soundfile ya exigidos por el baseline. [R15]

---

## Registro de revisión estática

- **Baseline inspeccionado:** `Proyecto SDV-SDI_SGM/sdv_sdi_mqr_engine.py`.
- **SHA-256 de referencia:** `5990ebe41177b62c57290a7b95a4a0408774878a7217341c40ab87d53737a479`.
- **Resultado previo al diseño:** coincide.
- **Método:** inspección estática de fuente, funciones, constantes y referencias; verificación de SHA-256 y del archivo rastreado en `HEAD`.
- **No ejecutado:** baseline, self-test, harness, motores, procesamiento de audio, T1–T13.
- **No declarado:** validación dinámica, calidad de separación, aprobación o implementación.
- **Trazabilidad de esta entrega:** rama, SHA completo del commit, SHA-256 de este Markdown y enlaces directos se proporcionan en la ficha de entrega asociada al commit; no se incrustan autorreferencialmente dentro del propio archivo.
