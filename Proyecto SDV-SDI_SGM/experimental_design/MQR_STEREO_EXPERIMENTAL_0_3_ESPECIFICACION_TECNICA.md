# MQR Stereo Experimental 0.3

## Especificación técnica consolidada para auditoría independiente

- **Proyecto:** SDV-SDI_SGM
- **Motor de referencia:** MQR histórico
- **Versión documental:** 0.3
- **Arquitectura objetivo:** `PER_CHANNEL_ONLY`
- **Estado:** `DESIGN_COMPLETE — INDEPENDENT_REVIEW_PENDING`
- **Implementación:** `NOT_EXECUTED`
- **Pruebas T1–T13:** `NOT_EXECUTED`
- **Aprobación de implementación:** `NOT_APPROVED`
- **Evaluación acústica:** `NOT_EVALUATED`
- **Rama de trabajo:** `arena/4da09b39-sdv-sdi-sgm`
- **Checkout local de auditoría:** `/home/user/SDV-SDI_SGM`, `HEAD=b64f15ae8b28e46eef3c024dc62c85fe27c69494`
- **Fecha de auditoría estática:** 2026-12-05

> Esta especificación consolida y sustituye como documento vigente las propuestas 0.1, 0.2 y la adenda técnica complementaria. Los documentos anteriores se conservan como historial; no se eliminan. La propuesta 0.1 publicada previamente no define el modo operativo de 0.3.
>
> **Alcance de autorización:** auditoría documental y preparación técnica únicamente. Este documento no autoriza implementar, ejecutar motores, procesar audio real ni ejecutar T1–T13. No se modifican el baseline, EVO, v3 ni `main`.

### Estados de revisión recibidos

El archivo de instrucciones recibido declara `Diseño Arena=REVIEWED`, `Diseño CodeRabbit=REVIEWED` y `Comparación técnica=COMPLETED`. Se registran como estados suministrados por el usuario, no como comprobaciones realizadas en este turno. El propio encargo deja `Auditoría independiente 0.3=PENDING`; implementación, pruebas y aprobación permanecen pendientes.

---

## 1. Objetivo y principio rector

**PROPUESTA DE DISEÑO.** Diseñar una variante experimental independiente de MQR cuyo único modo de separación sea `PER_CHANNEL_ONLY`: Mix, guías, máscaras, consensos, confianza, desacuerdo, aplicación y métricas mantienen L/R por separado.

Objetivos:

1. Calcular máscaras específicas L/R.
2. Mantener independencia de consenso, confianza y desacuerdo por canal.
3. Aplicar cada máscara exclusivamente al mismo canal del Mix original.
4. Conservar la fase compleja del Mix de cada canal.
5. Reconstruir SDV/SDI con geometría temporal coherente.
6. Conservar D1, el procesamiento por bloques y las reglas matemáticas MQR.
7. Registrar métricas L/R y agregadas, precisión, memoria, procedencia y resultados.

**HECHO COMPROBADO EN CÓDIGO.** El MQR histórico hace downmix de las guías antes de generar las máscaras; a continuación aplica una máscara TF 2D compartida a todos los canales del STFT del Mix. La STFT del Mix y `OlaStream` sí conservan canales. [C1][C4][C10]

**DECISIÓN ARQUITECTÓNICA PROPUESTA.** En MQR Stereo 0.3 no existirá un modo operativo `mono_shared`. El MQR histórico permanecerá intacto como referencia arquitectónica, comparador histórico, fuente de propiedades que se preservan y oráculo de comparación. No se alterará para hacer más fácil o artificialmente favorable la comparación. [C1][C10]

**Principio rector:** preservar la información estéreo original y evitar dependencias artificiales entre canales. La identidad `SDV+SDI=Mix` valida reconstrucción, no calidad acústica.

---

## 2. Baseline histórico protegido

### 2.1 Identificación y comprobación

**HECHO COMPROBADO EN CÓDIGO.** Repositorio: `arielwilliam1986-source/SDV-SDI_SGM`. Archivo localizado y comprobado:

`Proyecto SDV-SDI_SGM/sdv_sdi_mqr_engine.py`

SHA-256 de referencia solicitado:

`5990ebe41177b62c57290a7b95a4a0408774878a7217341c40ab87d53737a479`

SHA-256 observado en el checkout local antes del diseño 0.3: **coincide** con la referencia. El archivo está rastreado en `HEAD`; el OID Git del blob observado es `a223b51e380756dc7e41751ed9b3bf01810bdb7c` (OID Git, no SHA-256). La punta remota de la rama de trabajo al comenzar esta revisión era `91d63dd3a96901a424412ef0c5f1c88066a75b89`; la copia local examinada seguía en `b64f15ae8b28e46eef3c024dc62c85fe27c69494`.

La verificación de SHA-256 se repitió para esta actualización: sigue coincidiendo. También se comprobó el contenido del baseline en el checkout remoto usado para preparar la entrega 0.3. Se repetirá después de crear el commit documental.

### 2.2 Protección y uso permitido

**PROPUESTA DE DISEÑO.** El baseline se mantiene intacto. La nueva variante será un ejecutable independiente, con su propia identidad y un campo de procedencia que pinne el SHA-256 del archivo anterior. Si la verificación de esa dependencia falla, el motor experimental deberá abortar antes de procesar entradas.

El baseline se utilizará únicamente para:

- referencia arquitectónica;
- comparación de comportamiento en pruebas sintéticas;
- identificación de invariantes y parámetros históricos;
- auditoría de regresión/aislamiento.

No se cambia su nombre, contenido, configuración, modo histórico, D6, parser, defaults ni reglas para facilitar MQR Stereo. [C1][C2][C3][C4][C5]

---

## 3. Referencias al código auditado

Los enlaces apuntan al archivo con el SHA-256 indicado arriba. La ruta es relativa a este documento.

| Ref. | Símbolos, función y ubicación | Hecho que sustenta |
|---|---|---|
| C1 | [`mono_downmix`, `FileInfo`, `probe_file`, `validate_mix`, `validate_guide`](../sdv_sdi_mqr_engine.py#L445-L575) | Downmix por media de canales; metadatos de canales/SR/frames; política histórica de mono y máximo dos canales. |
| C2 | [`compare_durations`, `PairMeta`, `load_manifest`, prompts](../sdv_sdi_mqr_engine.py#L577-L736) | Detección de diferencias de duración; forma real del manifiesto y ausencia de un atributo `channel_order`. |
| C3 | [`analyze_alignment`, `stream_level_stats`, `analyze_guide_scale`](../sdv_sdi_mqr_engine.py#L853-L1013) | Alineación mono detect-only; reducción mono en métricas de nivel y política de escala. |
| C4 | [`FramePlan`, `read_span`, `stft_span_frames`, `OlaStream`](../sdv_sdi_mqr_engine.py#L1015-L1175) | Lectura `(samples,channels)`, STFT `(channels,bins,frames)` y OLA multicanal. |
| C5 | [`compute_vocal_mask`, smoothing y estadísticas](../sdv_sdi_mqr_engine.py#L1166-L1236) | Fórmula MQR, uso de epsilon y operación actual sobre mapas 2D. |
| C6 | [`PairwiseAccum`, `GlobalMaskAccum`, `confidence_and_disagreement`, `consensus_from_masks`](../sdv_sdi_mqr_engine.py#L1248-L1444) | Fórmulas históricas, stacking y consenso 2D por bloque. |
| C7 | [`StereoAccum`, `IPDAccum`](../sdv_sdi_mqr_engine.py#L1542-L1610) | Índices 0/1 para L/R y diagnósticos estéreo/intercanal. |
| C8 | [`CandidateMetrics`, `CandidateRunner`](../sdv_sdi_mqr_engine.py#L1698-L2015) | Métricas que agregan canales, identidad temporal mono y aplicación al STFT del Mix. |
| C9 | [`run_experiment`](../sdv_sdi_mqr_engine.py#L2040-L2215) | Validación, alineación, escala, configuración STFT y orquestación. |
| C10 | [`_open_memmap`, `_run_core`](../sdv_sdi_mqr_engine.py#L2027-L2533) | Memmaps, downmix central de guías, D1, consenso y aplicación por bloques. |
| C11 | [`post_wav_identity`](../sdv_sdi_mqr_engine.py#L2534-L2597) | Relectura de salidas y comprobación actual de identidad tras downmix. |
| C12 | [`build_document_meta`, `build_input_integrity`, builders/reportes`](../sdv_sdi_mqr_engine.py#L2598-L3080) | Metadatos, integridad de entradas, validación y reporte de 24 secciones. |
| C13 | [`run_self_test`](../sdv_sdi_mqr_engine.py#L3085-L3282) | Pruebas internas históricas; T7 end-to-end duplica L/R y no prueba independencia estéreo. |
| C14 | [`write_pngs`, `build_arg_parser`, `main`](../sdv_sdi_mqr_engine.py#L3283-L3505) | PNG 2D, modos CLI actuales y ausencia de selector de modo por canal. |
| C15 | [Constantes de entrada, STFT, máscaras, consenso, bloques y salida](../sdv_sdi_mqr_engine.py#L212-L285) | Parámetros y políticas declaradas por el baseline. |

### 3.1 Inventario del flujo histórico

**HECHO COMPROBADO EN CÓDIGO.** `probe_file()` registra SR, canales, frames, duración y SHA-256. `validate_mix()` y `validate_guide()` rechazan SR distinto de 44100 Hz, aceptan hasta dos canales y permiten mono con warning. `run_experiment()` compara duraciones y analiza alineación antes del procesamiento. `_run_core()` lee spans multicanal, hace downmix de las guías, genera la máscara 2D, calcula los tres consensos y aplica la máscara al STFT complejo del Mix. [C1][C2][C3][C9][C10]

---

## 4. Verificación de frecuencia de muestreo, canales y manifiestos

### 4.1 Frecuencia de muestreo

**HECHO COMPROBADO EN CÓDIGO.** La auditoría de la pregunta obligatoria de 0.3 concluye que el MQR histórico **sí exige exactamente 44.100 Hz**: `REQUIRED_SAMPLE_RATE=44100`, `validate_mix()` agrega error ante discrepancia y `validate_guide()` hace lo mismo. El comentario del baseline declara que resampling no está implementado. No es solo una frecuencia “preferida”. [C3][C15]

**PROPUESTA DE DISEÑO.** MQR Stereo 0.3 conserva 44.100 Hz como contrato de compatibilidad. No resamplea. Dar soporte a otras tasas sería una desviación explícita que requiere especificación, pruebas y autorización separadas; no se incluye en 0.3.

### 4.2 Conteo de canales

**HECHO COMPROBADO EN CÓDIGO.** Las validaciones del baseline aceptan 1–2 canales por archivo de forma independiente; no comparan el número de canales entre Mix y guías. El warning histórico para mono está declarado en `validate_mix()`/`validate_guide()`. [C1]

**PROPUESTA DE DISEÑO.** `PER_CHANNEL_ONLY` exige Mix, guía vocal y guía instrumental de cada par con exactamente dos canales. Entrada mono, par V/I con cantidades distintas, Mix mono o más de dos canales: error de validación previo a STFT; no duplicar, descartar, permutar ni difundir canales. Esto no cambia la política D6 del ejecutable histórico.

### 4.3 Correspondencia L/R y manifiesto

**HECHO COMPROBADO EN CÓDIGO.** `PairMeta` y el parser actual contienen rutas/identidad de pares, pero no un campo `channel_order`; el flujo interactivo tampoco pregunta por orden de canales. El formato documentado de `load_manifest()` usa `mix_original` como ruta y pares con `vocal_guide`/`instrumental_guide`. Se verificó, por tanto, el parser y el esquema antes de proponer un dato nuevo. [C2]

**LÍMITE COMPROBADO.** El metadato `channels=2` de `FileInfo` solo prueba el conteo, no demuestra que el contenido semántico de todos los archivos esté orientado igual. `StereoAccum` trata índice 0 como L e índice 1 como R; el resto del código no obtiene de `sf.info()` un mapa semántico de canales. [C1][C7]

**PROPUESTA DE DISEÑO.** No alterar `load_manifest()` del baseline. Para ejecuciones no interactivas de la futura variante, definir una extensión de manifiesto versionada, exclusiva del ejecutable experimental, que declare la correspondencia de **cada** asset: Mix, vocal e instrumental de cada par, `0=L, 1=R`. Si no existe esa declaración, detener el preflight con error explícito; no inferirla en silencio. En modo interactivo, solicitar y registrar la misma atestación por asset. La declaración es una atestación de procedencia, no una inferencia acústica; registrar esta limitación.

**Esquema ilustrativo, no implementado:** `mqr_stereo.schema_version` más `channel_order` por Mix y por cada `pair_id`/rol. El manifiesto histórico conserva sus campos y significado; el parser histórico no se modifica.

---

## 5. Auditoría de `mono_downmix()` y reducciones indirectas

**HECHO COMPROBADO EN CÓDIGO.** `mono_downmix(x2d)` convierte a `float64`; para más de un canal devuelve `arr.mean(axis=1)`. Se encontraron once llamadas en cinco sitios. No deben eliminarse todas sin evaluar su finalidad. [C1]

| Sitio/call site | Clase | Uso histórico | Tratamiento propuesto en MQR Stereo 0.3 |
|---|---|---|---|
| `analyze_alignment()`, líneas 885 y 887 | **B — alineación/diagnóstico** | Downmix de Mix y guía antes de correlación; detecta offset, no desplaza muestras. También acumula bloques y concatena las señales mono completas. [C3] | Conservar el dato mono como diagnóstico histórico compatible, sin usarlo para calcular máscaras ni corregir canales. Añadir diagnósticos L/R independientes con la misma referencia temporal. Ninguno de los offsets L/R se aplica por separado. No añadir un umbral de bloqueo nuevo. |
| `stream_level_stats()`, línea 952, llamada desde `analyze_guide_scale()` | **C — métricas/escala**, con dependencia condicional de A | Calcula RMS/energía mono y factores por rol; `GUIDE_SCALE_COMPENSATION` inicial es `none`. Si se cambiara esa constante a `rms_match`, el factor entraría en la fórmula de máscara. [C3][C15] | En 0.3 usar `none` como configuración inicial. Mantener el diagnóstico mono identificado; no calcular factores L/R separados. Si se habilitara la compensación histórica en otra autorización, usar un solo factor por archivo/rol, compartido por sus canales, preservando su semántica y registrándolo. |
| `CandidateMetrics.update_time()`, líneas 1805–1807 | **C — métricas/validación** | Downmix de Mix, SDV y SDI para identidad, RMS y correlaciones. Un error de L puede cancelarse con uno de R. [C8] | No usar como métrica principal. Puede conservarse como campo mono auxiliar si no influye en máscaras, pesos ni selección; añadir métricas verdaderas L/R y estéreo agregado. |
| `_run_core()`, líneas 2325–2326 | **A — procesamiento central**, además de referencia auxiliar para correlaciones | Downmix de guías vocal/instrumental antes de STFT y máscara; es el punto central que impide independencia L/R. Sus arrays mono también se pasan a métricas de guía. [C10] | El recorrido central debe procesar guías L y R por separado. No usar su media para máscaras, confianza, desacuerdo ni consenso. Si se mantiene una copia mono para comparar correlaciones históricas, será una rama diagnóstica etiquetada que no afecte las decisiones de separación. |
| `post_wav_identity()`, líneas 2556–2558 | **C — métricas/validación** | Downmix de WAV re-leídos para validar suma de salidas. Solo compara frames antes del bucle. [C11] | Añadir validación por canal y agregado; comprobar SR, frames y canales de los tres archivos. El valor mono, si se conserva, será auxiliar. |
| Builders/PNG y pruebas internas | **D — informes/visualización; E — pruebas** | No hay llamadas directas adicionales a `mono_downmix()` en esos builders. Sus estructuras de datos son 2D; el T7 interno construye canales idénticos. [C12][C13][C14] | Actualizar reportes y PNG para L/R, sin promediar máscaras. Añadir pruebas estéreo independientes; el self-test histórico no se considerará suficiente. |

### 5.1 Reducciones indirectas

**HECHO COMPROBADO EN CÓDIGO.** `CandidateMetrics.update_freq()` suma/agrupa energía espectral entre canales y promedia magnitudes para algunos perfiles; `StereoAccum`/`IPDAccum` resumen relaciones intercanal. No son llamadas directas a `mono_downmix()`, pero pueden ocultar una propiedad específica de canal si se presentan como métricas L/R. [C7][C8]

**PROPUESTA DE DISEÑO.** Etiquetar cada métrica como `L`, `R`, `stereo_aggregate` o `mono_aux`. Las auxiliares mono no pueden afectar máscaras, confianza, desacuerdo, pesos, selección de consenso ni aplicación.

---

## 6. Arquitectura `PER_CHANNEL_ONLY`

### 6.1 Flujo

**PROPUESTA DE DISEÑO.** Mix, cada guía vocal y cada guía instrumental conservan `(samples,2)` desde lectura. `stft_span_frames()` ya devuelve `(channels,bins,frames)` y `OlaStream` admite canales múltiples; la nueva variante aprovecharía esos contratos sin introducir un downmix en el camino central. [C4]

Para `C=2`, `B=n_fft//2+1`, `K=plan.K`:

- STFT Mix por bloque: `(2,B,F)`.
- Una máscara individual por par y canal: `Mv[p,c]` con forma `(B,F)`.
- Mapas de confianza/desacuerdo por bloque: `(2,B,F)`.
- Consensos y candidatos de máscara por bloque: `(2,B,F)`.
- Memmaps nuevos: `(2,B,K)`, con `0=L`, `1=R`.
- No hay máscara compartida ni modo mono dentro del ejecutable 0.3.

**Invariante de independencia:** el eje de modelos se reduce exclusivamente dentro de cada canal. Ninguna máscara/confianza/desacuerdo/peso L interviene en R, ni viceversa.

### 6.2 Correspondencia y aplicación

Para cada canal `c` y candidato:

```text
SDV_X[c] = X_mix[c] * Mv[c]
SDI_X[c] = X_mix[c] * (1 - Mv[c])
```

La forma aplicada es `(2,B,F)` y cada salida usa el STFT complejo del Mix del mismo índice de canal. El OLA conserva un `FramePlan`, mismos límites de bloque, frames y canales; no mezcla L/R. [C4][C10]

**Prohibido:** máscara común derivada de promedio L/R; compartir mapas de confianza/desacuerdo; usar un canal como guía del otro; duplicar una señal mono; combinar guías como audio final.

### 6.3 Integración futura

**PROPUESTA DE DISEÑO.** Implementar en un ejecutable hermano, `sdv_sdi_mqr_stereo_experimental.py`, con identidad `MQR Stereo Experimental 0.3`. No añadir un selector de `mono_shared`: el modo de separación siempre es `PER_CHANNEL_ONLY`. El MQR histórico se invoca por separado solo en pruebas de comparación sintéticas.

Los modos de operación de ejecución (`dry_run`, `analysis_only`, `single_file`, `full_processing`) son conceptualmente distintos del modo de arquitectura; si se preservan en la variante, todos deben aplicar per-channel y registrar su estado. [C14]

---

## 7. Construcción de máscaras e invariantes matemáticas

### 7.1 Fórmula preservada

**HECHO COMPROBADO EN CÓDIGO.** `compute_vocal_mask()` implementa `V^power/(V^power+I^power+epsilon)`; las salidas instrumentales históricas se derivan como `1-Mv`. El CLI exige `power>0` y `epsilon>0`. No se encuentra un clip ni una validación `isfinite()` dentro de la fórmula. [C5][C14]

**PROPUESTA DE DISEÑO.** Por canal:

- `Mv_L = V_L^p / (V_L^p + I_L^p + epsilon)`.
- `Mv_R = V_R^p / (V_R^p + I_R^p + epsilon)`.
- `Mi_L = 1 - Mv_L`.
- `Mi_R = 1 - Mv_R`.

Usar los mismos `power`, `epsilon` y demás parámetros declarados por MQR; no modificar FFT, hop, ventana, ganancia, EQ, normalización, limitación, dither ni fórmula.

### 7.2 Dominio, silencios y valores inválidos

**HECHO COMPROBADO EN CÓDIGO.** Si las magnitudes V/I son finitas y no negativas, `power>0` y `epsilon>0`, el denominador contiene epsilon; con ambas guías en cero la fórmula histórica devuelve `Mv=0` y `Mi=1`. Eso no es lo mismo que D1: `0.5` se usa para frames sin cobertura. El baseline no inspecciona explícitamente finitud de todas las muestras antes de transformar ni valida `isfinite()` dentro de `compute_vocal_mask()`. [C5][C10][C14]

**PROPUESTA DE DISEÑO.** Preservar el resultado histórico para una región cubierta donde V=I=0; no reemplazarlo silenciosamente por 0.5. En entrada/magnitudes/resultados de máscara, comprobar no finitos, overflow y rango. Ante `NaN`/`Inf`, error con archivo, rol, canal y región; no aplicar `nan_to_num`, clipping o ganancia correctiva. Para magnitudes finitas no negativas, comprobar rango esperado `[0,1)` y complementariedad. Los casos cubiertos silenciosos y sin cobertura se reportan por separado.

**RIESGO.** Potencias grandes o entradas float con valores extremos pueden desbordar `V^p`/`I^p`; epsilon evita división por cero de valores finitos normales, pero no corrige `Inf/Inf`. Debe cubrirse en T10 sin cambiar la fórmula. [C5][C14]

---

## 8. Consenso, confianza y desacuerdo

**HECHO COMPROBADO EN CÓDIGO.** Los únicos métodos actuales son `weighted_mean`, `median` y `confidence_weighted_mean`; default histórico `confidence_weighted_mean`; `beta=1.0` y floor `1e-6`. El cálculo y el mapa de confianza/desacuerdo operan sobre máscaras 2D apiladas por modelo. `N=1` produce confianza 1 y desacuerdo 0. [C6][C15]

**PROPUESTA DE DISEÑO.** Ejecutar los mismos tres métodos separadamente para cada `c`:

- `weighted_mean[c] = mean_p(Mv[p,c])`.
- `median[c] = median_p(Mv[p,c])` por bin/frame.
- `c_k[c] = 1 - mean_{j != k}|Mv[k,c]-Mv[j,c]|`.
- `confidence_weighted_mean[c] = sum_p(w[p,c]*Mv[p,c])`, `w[p,c] = clip(c_k[c], floor)^beta / sum_j(...)`.
- `disagreement[c] = std_p(Mv[p,c])`.
- `confidence[c] = clip(1 - 2*disagreement[c], 0, 1)`.

No se reemplaza, renombra ni elimina un método. Los modelos de un canal nunca se mezclan con los del otro. Los tres candidatos se conservan y el método que produce las salidas queda registrado. El `N=1` degenerado se declara, no se oculta.

La confianza representa concordancia entre guías, no verdad física ni probabilidad de separación correcta. Los resúmenes globales se calculan con sumas/conteos ponderados por número de bins, y no se usan para generar máscaras.

---

## 9. Alineación temporal y política D1

### 9.1 Referencia temporal común

**HECHO COMPROBADO EN CÓDIGO.** `analyze_alignment()` downmixea Mix/guía, estima correlación gruesa/refinada y declara `detect_only_no_correction`; no modifica las muestras. `compare_durations()` informa diferencia por frames y warning. D1 asigna `NEUTRAL_MASK_VALUE=0.5` a frames fuera de cobertura de las guías cortas. [C2][C3][C10][C15]

**PROPUESTA DE DISEÑO.** Una misma guía tiene un solo origen/índice temporal común para L/R. Mantener los canales alineados en el mismo `FramePlan`, sin desplazamiento independiente, trimming ni cambios de inicio/final. Conservar el diagnóstico mono histórico y añadir dos estimaciones L/R exclusivamente para análisis; ninguna se aplica a audio ni a máscaras. La salida por defecto de 0.3 es detect-only.

Los diagnósticos no introducirán umbrales nuevos que bloqueen el procesamiento. Si se conservan campos históricos como `ALIGNED`/`WARNING`/`MISALIGNED`, son resultados reportados; cualquier bloqueo futuro tendría que justificarse y autorizarse aparte. La política histórica del baseline permanece sin cambios.

### 9.2 D1 y duraciones diferentes

**PROPUESTA DE DISEÑO.** No exigir igualdad exacta de duración. Registrar frames, segundos, diferencia por asset y región válida. Conservar D1: en frames sin cobertura por guía corta, poner máscara neutra `0.5` en ambos canales bajo la misma referencia temporal. Una guía más larga se limita al plan temporal del Mix. No truncar, rellenar audio de guía como si contuviera información ni cambiar los límites sin reportarlo. Diferencias entre duración de V e I se reflejan en el cálculo de cobertura; no se inventa correspondencia de frames.

**HIPÓTESIS PENDIENTE.** La señal mono de alineación puede ocultar correlaciones distintas por canal; los offsets L/R son diagnósticos y no determinan corrección automática. El canal de contenido distinto no demuestra por sí solo desalineación. [C3]

---

## 10. STFT/OLA, bloques, fase y geometría estéreo

### 10.1 Bloques

**HECHO COMPROBADO EN CÓDIGO.** El baseline usa `FramePlan`, `stft_span_frames()` y `OlaStream` por spans/bloques. El STFT conserva canal y la salida OLA usa el mismo número de canales. `apply_optional_smoothing()` es mediana 3×3 2D, default OFF y se aplica por bloque en el motor actual. [C4][C5][C10][C15]

**PROPUESTA DE DISEÑO.** Mantener procesamiento bloqueado, tamaños/configuración disponibles y una frontera de frame común L/R. No añadir halo de una trama, interpolación, smoothing nuevo ni reconstrucción destinada a ocultar discontinuidades. Si el parámetro histórico de smoothing opcional se preserva, aplicar la función/kernel ya existente independientemente a cada plano 2D de canal; no filtrarlo a través del eje de canal ni cambiar su semántica. Toda discontinuidad encontrada se documenta y somete a un experimento posterior.

### 10.2 Fase

**HECHO COMPROBADO EN CÓDIGO.** `CandidateRunner` aplica máscaras reales al STFT complejo del Mix; el comentario del motor prohíbe usar guías como audio final. `IPDAccum` compara producto intercanal y `StereoAccum` mide correlación/energía Mid-Side. [C7][C8]

**PROPUESTA DE DISEÑO.** Aplicar máscaras reales no negativas al Mix complejo de su propio canal; no reconstruir fase desde las guías. Si `Mv[c,b,f]>0`, la fase de ese coeficiente de canal se conserva; con máscara cero la fase no está definida. No afirmar que la relación de fase intercanal agregada, correlación o coherencia de SDV/SDI quedará idéntica a la del Mix: L/R pueden recibir ponderaciones diferentes y cambiar las métricas/anchura espacial agregadas. Medir fase por canal, fase intercanal, correlación y energía Mid/Side; distinguir bins válidos y ceros.

**Precisión técnica:** en un bin donde ambas máscaras son positivas, multiplicar cada canal por un escalar real positivo no rota la fase de ese bin; la ponderación distinta entre bins/canales puede cambiar resúmenes intercanal y la geometría de nivel. La implementación y el informe no deben confundir estas dos afirmaciones. [C7][C8]

---

## 11. Precisión numérica: contrato propuesto

### 11.1 Hechos

**HECHO COMPROBADO EN CÓDIGO.** El baseline lee spans como `float64`; declara `SOURCE_PRECISION=float64`, `MASK_PRECISION=float64`, calcula/consensa máscaras en `float64`, guarda memmaps `float32`, acumula OLA en `float64` y escribe salida WAV subtype `FLOAT` (32-bit float). [C4][C5][C6][C10][C15]

### 11.2 Propuesta de contrato inicial

**PROPUESTA DE DISEÑO.** No se impondrá `float64` indiscriminadamente. Se propone conservar la precisión donde el baseline ya la exige y justificar cada etapa:

| Etapa | Propuesta 0.3 | Justificación / control |
|---|---|---|
| Lectura | `float64`, como `read_span()` | Compatibilidad con fuente de procesamiento histórica. |
| STFT | complejo `complex128` desde muestras `float64` | Consistencia del backend FFT existente y fase compleja. |
| Magnitudes, fórmula, confianza, consenso | `float64` | Mismo contrato de cálculo MQR; no cuantizar antes de construir/aplicar la máscara. |
| Aplicación al Mix | usar la máscara float64 del bloque; `Mi=1-Mv` a partir de esa misma matriz | Evita que aplicación y complemento se deriven de versiones cuantizadas distintas. |
| OLA y sumas de error | acumuladores float64 | Conserva precisión del camino numérico de reconstrucción. |
| Mapas persistidos | `float32` si T8 verifica tolerancia y se registra | Sigue la decisión D2; ahorra disco. No se vuelve a cargar la matriz completa a RAM. |
| WAV de salida | subtype `FLOAT` del baseline | Mantiene el formato histórico; medir el redondeo de escritura por separado. |

El almacenamiento `float32` es una conversión documentada; no redefine la máscara usada dentro del bloque. Si una estrategia futura requiere re-leer la máscara cuantizada para aplicarla, debe medir y justificar esa diferencia antes de sustituir esta propuesta.

### 11.3 Tolerancias propuestas para especificar antes de probar

- Fórmula/complementariedad pre-guardado `float64`: `max_abs(Mv + Mi - 1) <= 1e-12`.
- Mapa complementario reabierto en `float32`: `max_abs(Mv + Mi - 1) <= 1e-7`.
- OLA de señales sintéticas bajo la misma geometría: máximo error `<=1e-12`, conforme a la meta histórica del self-test.
- Escritura `FLOAT`: comparar muestras re-leídas con la cuantización esperada a float32; reportar error máximo y RMS por canal, no ocultarlos en downmix.
- Máscaras/resultados deben ser finitos; ningún fallo se corrige mediante clipping, normalización o ganancia.

**NO VERIFICADO.** Estas tolerancias son criterios de diseño, todavía no resultados medidos. La autoridad técnica debe aceptar el contrato antes de T8/implementación.

---

## 12. `rms_match` y nivel

**HECHO COMPROBADO EN CÓDIGO.** La constante actual es `GUIDE_SCALE_COMPENSATION="none"`. `analyze_guide_scale()` calcula estadísticas/factores, y el código contiene una rama histórica `rms_match` que opera en dominio de máscara. [C3][C15]

**PROPUESTA DE DISEÑO.** 0.3 inicia con `none`; no añade ganancia por canal. No alterar la semántica histórica de `rms_match`. Si se habilitara explícitamente más adelante, habría un único factor por archivo/rol compartido entre sus dos canales, nunca factores independientes L/R; esa ruta debe registrarse y pasar revisión separada. Las estadísticas mono auxiliares no afectan separación con la configuración inicial `none`.

---

## 13. Memoria y recursos — foco en coste incremental

### 13.1 Entorno conocido

**DATO PROPORCIONADO POR EL USUARIO, NO MEDIDO EN ESTE TURNO:** Poco X6 Pro, 12 GB RAM, 512 GB almacenamiento y aproximadamente 100 GB libres según el último dato comunicado. No se repite una evaluación general de capacidad del teléfono; el análisis se limita al coste incremental de 0.3. No se extrapola a otros dispositivos.

### 13.2 Estimación estática

**HECHO COMPROBADO EN CÓDIGO.** El baseline limita a 16 pares, usa bloques de 256 frames por default y guarda, por los artefactos actuales, `2*N + 8` mapas `(B,K)` en float32: máscaras vocal/instrumental por par, tres pares de consensos y dos mapas de confianza/desacuerdo. Los modelos/consensos se apilan temporalmente por bloque. [C6][C10][C15]

**HIPÓTESIS PENDIENTE — estimación, no medición.** Si la variante persiste el mismo conjunto lógico de mapas con eje `C=2`, el volumen de mapas sería aproximadamente:

`bytes_maps = (2*N + 8) * 2 * B * K * 4`

Esto equivale a aproximadamente el doble del volumen de máscaras 2D del baseline para el mismo `N`, `B` y `K`. Con `N=16`, el conteo lógico es 40 mapas bidimensionales por plano, 80 planos de canal; el tamaño real depende de los mapas que la implementación decida conservar y de K.

Para los defaults `n_fft=4096`, `B=2049`, `chunk_frames=256`, un bloque `(B,F)` float64 ocupa aproximadamente 4.00 MiB; un plano de canal float32 en disco, aproximadamente 2.00 MiB. Guías con transformadas L y R añaden trabajo de FFT respecto a la guía mono histórica; esa cifra no es un benchmark del tiempo total.

### 13.3 Preflight y eficiencia

**PROPUESTA DE DISEÑO.** Antes de cada corrida, estimar y registrar memoria temporal, tamaño total de mapas, espacio de temporales, duración estimada, SR, FFT/hop, cantidad de guías y si el cálculo mantiene canales secuenciales o simultáneos. Etiquetar toda estimación como estimación; no presentarla como medición.

- Mantener bloques y memmaps; no cargar máscaras completas `(B,K)` o `(2,B,K)` a RAM.
- Evaluar cálculo secuencial L/R, reutilización segura de buffers y liberación de arrays.
- No reducir memoria mezclando canales ni usar confianza de un canal para el otro.
- Evitar copias evitables de `np.stack` y temporales; documentar cualquier copia necesaria para preservar los tres consensos.
- Medir RSS máximo, memoria estimada, espacio temporal, tamaño de mapas, errores de I/O y liberación de recursos en futuras pruebas.
- Usar `/proc/self/status` (`VmHWM`/`VmRSS`) si está disponible en Android/Linux; `resource.getrusage` como alternativa con unidades documentadas. `tracemalloc` solo no representa toda la memoria nativa NumPy/SciPy.
- No exigir un límite universal de `1 GiB RSS`.
- No cerrar un memmap mientras haya vistas/referencias activas; asegurar cierre de lectores y escritores en rutas normales, excepción e interrupción.

**RIESGO.** El punto de mayor memoria probablemente será el conjunto de mapas TF temporales por modelos/canal y los stacks de consenso, no solo el tamaño de los archivos memmap. La cantidad real en Poco X6 Pro queda `NOT_MEASURED` hasta una prueba futura en el propio dispositivo.

---

## 14. Métricas y diagnósticos

**PROPUESTA DE DISEÑO.** Cada candidato deberá presentar resultados por canal y agregados; los campos mono históricos no sustituyen a L/R.

### 14.1 Métricas mínimas

- RMS/energía de Mix, SDV y SDI por L/R y agregado.
- Error por canal `e_c[n]=Mix_c[n]-SDV_c[n]-SDI_c[n]`, `RMS_c=sqrt(sum_n(e_c[n]^2)/N)` y error absoluto máximo.
- SNR por canal `10*log10(sum_n(Mix_c[n]^2)/sum_n(e_c[n]^2))` cuando esté definido. El agregado usa `10*log10((sum_c,n Mix_c[n]^2)/(sum_c,n e_c[n]^2))`, no media de dB; RMS agregado divide por el número total de muestras/canales.
- Si error es cero y energía Mix no nula, reportar estado de error cero/`+Infinity` de forma compatible con JSON; si energía Mix es cero, `NOT_CALCULABLE`. No sustituir esos casos por números fabricados.
- Reconstrucción L, reconstrucción R y reconstrucción estéreo agregada, antes y después de escribir/leer WAV.
- Complementariedad L/R y tolerancias numéricas.
- Dimensiones, dtype y rango de todas las máscaras.
- Confianza y desacuerdo por canal, distribución y número de modelos.
- Diferencia L/R de máscaras como diagnóstico; una diferencia no equivale a error.
- Alineación común y diagnósticos por canal; duración y regiones cubiertas.
- Fase por canal, relación de fase intercanal, correlación intercanal y energía Mid/Side.
- Silencios, bins/muestras en cero, `NaN`/`Inf`, denominadores problemáticos y errores I/O.
- RSS máximo observado, estimación de memoria, espacio de mapas/temp y duración del proceso.
- Identidad exacta del ejecutable, SHA-256 de ambos motores, configuración y hashes de entradas/salidas.

### 14.2 Estados

Cada medición debe distinguir `VALID`, `NOT_APPLICABLE`, `NOT_CALCULABLE`, `ERROR` y `UNKNOWN`, con valor/unidad/definición cuando corresponda. Para canal silencioso o error cero, el SNR puede no tener un valor real finito; se registra explícitamente en vez de fabricar un número. Valores JSON `null` no son PASS.

La identidad `SDV+SDI≈Mix` mide reconstrucción, no demuestra calidad de separación. Bleeding, fidelidad y demás mediciones deben mostrarse por separado. [C8][C11][C12]

### 14.3 Informe y visualización

**HECHO COMPROBADO EN CÓDIGO.** `document_meta` declara el motor/configuración actual pero no la variante 0.3; el `analysis.json` histórico mantiene 24 secciones; `write_pngs()` espera mapas 2D. [C12][C14]

**PROPUESTA DE DISEÑO.** En el ejecutable nuevo registrar `variant_name`, `variant_version`, `architecture=PER_CHANNEL_ONLY`, hashes de motor/baseline, esquema de entrada, `channel_order`, params, precision contract, dimensiones, método de consenso, warnings, memoria/tiempo y status. Agregar/organizar campos sin presentar mapas agregados como mapas L/R. Emitir visualizaciones L y R separadas; no promediar máscaras para un PNG común. Preservar nombres/campos históricos cuando sea útil para comparación, identificándolos como agregados o auxiliares.

---

## 15. Manifiestos y procedencia

**HECHO COMPROBADO EN CÓDIGO.** `load_manifest()` resuelve rutas relativas a la ubicación del JSON y lee identidad/guías del formato histórico. No consume `channel_order`; `build_input_integrity()` registra SHA-256, canales, sample rate, frames y duración de cada entrada. [C2][C12]

**PROPUESTA DE DISEÑO.** Mantener las rutas/campos históricos siempre que resulte compatible. Agregar al lector de la variante experimental, no al baseline, una extensión versionada que declare mapeo L/R por asset. En manifiesto no interactivo, falta de declaración implica error. No asumir que un nombre de archivo confirma orientación espacial. La salida registra:

- nombre/versión e identidad `MQR Stereo Experimental 0.3`;
- SHA-256 del ejecutable experimental y del baseline protegido;
- versión/esquema del manifiesto;
- hashes, canales, SR, frames/duración y correspondencia declarada de cada entrada;
- consenso, FFT/hop, número de guías, parámetros y precisión;
- memoria estimada y RSS observado, con fuente/unidades;
- nombres/hashes/dimensiones de mapas y WAV generados;
- errores, warnings y estado de ejecución.

---

## 16. Plan de pruebas futuro — T1–T13, no ejecutadas

**Estado actual de todas las pruebas:** `NOT_EXECUTED`. Usar exclusivamente señales sintéticas deterministas y oráculos analíticos; no audio real. Definir tolerancias antes de ejecutar. Ninguna prueba se considera PASS sin evidencia. Los códigos T1–T13 de 0.3 reemplazan los códigos/objetivos del plan anterior.

### T1. Integridad del baseline y aislamiento

- **Objetivo:** demostrar protección del archivo histórico y separación de archivos de implementación.
- **Entrada sintética necesaria:** ninguna; inspección de archivo/repo.
- **Procedimiento:** hashear baseline antes y después de preparar/ejecutar la variante; comprobar archivo/versionado nuevo y diff de rutas.
- **Resultado esperado:** SHA exacto se conserva; variante y salidas están en rutas propias.
- **PASS:** ambos hashes son `5990ebe41177b62c57290a7b95a4a0408774878a7217341c40ab87d53737a479`; ningún diff del baseline, EVO, v3 o `main`.
- **Fallo:** hash distinto, modificación de baseline, contaminación entre motores o registro de una prueba no ejecutada como PASS.

### T2. Comparación con MQR histórico

- **Objetivo:** comparar comportamiento sin modificar artificialmente el baseline ni asumir ganador.
- **Entrada sintética:** mismo Mix y mismos pares sintéticos de guías estéreo, con contenido distinto L/R; SHA de cada archivo.
- **Procedimiento:** ejecutar en el futuro el baseline protegido y MQR Stereo 0.3 en carpetas separadas, misma configuración cuando sea aplicable; comparar máscaras, candidatos y métricas descriptivas.
- **Resultado esperado:** baseline refleja su máscara mono compartida; 0.3 produce dos canales independientes. Diferencias son esperadas y no prueban superioridad.
- **PASS:** baseline conserva el SHA; ambos reportes identifican versión/config/entradas; comparación incluye diferencias sin seleccionar ganador ni declarar calidad no medida.
- **Fallo:** cambiar el baseline para comparar, mezclar archivos entre corridas, declarar outputs idénticos como requisito de 0.3 o presentar una diferencia como victoria acústica.

### T3. Independencia efectiva L/R

- **Objetivo:** verificar que distintos datos guía por canal generan decisiones distintas.
- **Entrada sintética:** pares V/I con magnitudes opuestas en bins testigo (V fuerte/I débil en L, relación inversa en R) y varios modelos.
- **Procedimiento:** inspeccionar magnitudes, máscaras individuales, pesos, confianza, desacuerdo y consensos antes de aplicación.
- **Resultado esperado:** valores L/R distintos conforme a fórmula; cada mapa depende solo de modelos del mismo canal.
- **PASS:** los oráculos por canal concuerdan y la diferencia sobrevive hasta los consensos; ninguna llamada mono participa en la decisión central.
- **Fallo:** máscaras idénticas por downmix, intercambio de canales, pesos compartidos o mezcla del eje de canal con el eje de modelos.

### T4. Correspondencia de máscaras y Mix

- **Objetivo:** probar el mapeo L→L y R→R extremo a extremo.
- **Entrada sintética:** STFT complejos L/R deliberadamente diferentes, máscara conocida por canal y metadato/atestación explícita de orden.
- **Procedimiento:** seguir cada canal desde la lectura al STFT, memmap, aplicación, OLA y WAV.
- **Resultado esperado:** `SDV_L=Mix_L*Mv_L`, `SDI_L=Mix_L*(1-Mv_L)`, y equivalentes R, sin cross-channel mapping.
- **PASS:** índices y fórmulas correctos para bins/frames testigo; wavs mantienen dos canales y la correspondencia declarada.
- **Fallo:** máscara L aplicada a R, difusión/broadcast, promedio previo o canal de salida permutado.

### T5. Conservación de geometría estéreo

- **Objetivo:** auditar fase individual, relación intercanal y correspondencia espacial.
- **Entrada sintética:** tonos/bins de L/R con fases y amplitudes controladas, máscaras reales positivas y casos de máscara cero.
- **Procedimiento:** comparar fase por bin antes/después, métricas IPD/coherencia, correlación y energía Mid/Side.
- **Resultado esperado:** fase individual del Mix se conserva donde la máscara es positiva; bin con máscara cero se marca como fase no definida; métricas intercanal pueden cambiar por ponderación distinta.
- **PASS:** sin fase tomada de guías ni swaps; reporte distingue fase individual, IPD y agregados, y señala bins inválidos.
- **Fallo:** giro de fase no explicado, máscara compleja/negativa, relación intercanal declarada invariante sin medición o canales combinados.

### T6. Validación de los tres consensos

- **Objetivo:** preservar semántica y cálculo separado por canal.
- **Entrada sintética:** 3+ máscaras con valores conocidos para cada canal y caso de un modelo.
- **Procedimiento:** calcular oráculos de media igualitaria, mediana y media ponderada por confianza con beta/floor históricos.
- **Resultado esperado:** tres métodos originales para L y R; N=1 explícitamente degenerado.
- **PASS:** todos los métodos están presentes y coinciden con oráculos dentro de tolerancia numérica; ninguna estadística cruza canales.
- **Fallo:** método omitido/renombrado, parámetros alterados o consenso L/R compartido.

### T7. Alineación y D1

- **Objetivo:** preservar una referencia temporal común y validar regiones de guía incompletas.
- **Entrada sintética:** señales estéreo con un offset común conocido; caso adicional con offsets por canal distintos solo para diagnóstico; guías de distinta duración.
- **Procedimiento:** medir alineación mono histórica y L/R; verificar que no se desplaza ninguna señal. Forzar cobertura corta para confirmar D1.
- **Resultado esperado:** offsets se informan con la convención histórica; no hay corrección independiente L/R; diferencias de duración se registran; frames no cubiertos reciben 0.5 en los dos canales bajo el mismo índice temporal.
- **PASS:** una misma referencia/plan para L/R, reporte de regiones/frames, D1 reproducible y ninguna compuerta nueva basada en umbral arbitrario.
- **Fallo:** recorte/pad no reportado, corrección de offset por canal, ausencia de D1 o un criterio nuevo que bloquea sin justificación.

### T8. Complementariedad y precisión

- **Objetivo:** comprobar rango, finitud, redondeo y contrato numérico en todos los pasos.
- **Entrada sintética:** magnitudes normales, ceros, valores cercanos a límites y casos que provoquen overflow/no finitos.
- **Procedimiento:** comparar fórmula con oráculo float64; inspeccionar máscara en memoria, complemento, memmap float32, OLA y WAV re-leído.
- **Resultado esperado:** conversiones declaradas; no finitos resultan en error explícito, no sanitización silenciosa.
- **PASS:** máscara finita/rango esperado; error complementario preguardado `<=1e-12`, mapas float32 `<=1e-7`; error OLA `<=1e-12`; escritura se compara contra cuantización float32 esperada y se reportan errores L/R.
- **Fallo:** NaN/Inf propagado como dato válido, clip/normalización añadida, tolerancia incumplida o precisión no registrada.

### T9. Métricas L/R y agregadas

- **Objetivo:** evitar cancelación mono y validar resultados agregados.
- **Entrada sintética:** Mix y salidas con errores controlados distintos en L/R, además de un canal silencioso.
- **Procedimiento:** comparar RMS, error máximo, error RMS, SNR y energía por canal con fórmulas independientes; verificar agregado por energía.
- **Resultado esperado:** campos L/R y `stereo_aggregate`; estados no calculable/NA explícitos para silencios y ceros.
- **PASS:** coincidencia con oráculo; agregado no promedia dB; métricas mono, si existen, quedan auxiliares.
- **Fallo:** error de un canal se cancela, estado de silencio incorrecto o identidad de reconstrucción presentada como calidad.

### T10. Silencios y casos límite

- **Objetivo:** hacer explícito el comportamiento de silencios, epsilon, valores inválidos y máscaras límite.
- **Entrada sintética:** Mix cero, guías V/I ambas cero cubiertas, una guía cero y otra activa, regiones sin cobertura D1, valores finitos grandes y muestras NaN/Inf.
- **Procedimiento:** comparar fórmula teórica, guardas de finitud/rango, estados de métricas y reportes.
- **Resultado esperado:** en guía cubierta V=I=0 la fórmula histórica da `Mv=0`; sin cobertura D1 da 0.5; silencios de Mix generan métricas `NOT_CALCULABLE` donde corresponda; valores no finitos producen error localizado.
- **PASS:** todos los casos siguen la regla prevista sin fabricar energía ni cambiar fórmula; ceros y no finitos se distinguen.
- **Fallo:** 0.5 usado para silencio cubierto, error silencioso, máscara no finita aceptada o métricas falsas.

### T11. Procesamiento por bloques

- **Objetivo:** comprobar continuidad y consistencia del flujo L/R sin añadir halo/interpolación/smoothing.
- **Entrada sintética:** señal y máscaras deterministas con longitud no múltiplo de chunk, transitorios antes/después de límites y smoothing OFF; caso con smoothing histórico opcional separado.
- **Procedimiento:** comparar la misma señal procesada como bloque único y en varios chunks, comprobar frame/sample indices, carry y flush por canal.
- **Resultado esperado:** duración y correspondencia de L/R exactas; se documentan las fronteras según comportamiento existente, sin tecnología nueva para ocultarlas.
- **PASS:** no hay muestras perdidas/duplicadas ni desincronización y la diferencia numérica está dentro del contrato T8; cualquier discontinuidad residual se informa.
- **Fallo:** estado OLA cruzado entre canales, límite que crea offset, smoothing nuevo o salida alterada para ocultar seam.

### T12. Memoria, disco y liberación

- **Objetivo:** medir coste incremental de MQR Stereo y comprobar recursos en el entorno informado.
- **Entrada sintética:** mismo fixture/proporción de pares, bloques y configuración para el baseline histórico y 0.3; duración/pista suficientes para crear memmaps; prueba de excepción controlada.
- **Procedimiento:** en Poco X6 Pro/Termux cuando esté disponible, medir RSS máximo, memoria estimada, espacio temporal, mapas, tiempo y recursos liberados; comparar delta 0.3-baseline. Mantener iguales versiones/runtime para la comparación.
- **Resultado esperado:** mapa de crecimiento por canal, sin matrices completas de K en RAM, memmaps legibles y lectores/escritores cerrados en éxito/error.
- **PASS:** mediciones atribuibles al dispositivo y configuración, no hay OOM/filtración, los recursos se liberan y el coste incremental queda registrado para decisión técnica. No se impone un límite universal de 1 GiB RSS; cualquier umbral de aceptación debe fijarlo la autoridad con evidencia del dispositivo.
- **Fallo:** presentar estimación como medición, usar benchmark de otro teléfono como del Poco, OOM/fuga, archivo truncado, handle abierto o canal mezclado para ahorrar memoria.

### T13. Procedencia y trazabilidad

- **Objetivo:** reproducir e identificar inequívocamente la ejecución.
- **Entrada sintética:** inputs generados con semilla fija y hash calculado por archivo.
- **Procedimiento:** repetir la misma configuración en directorios separados y comprobar manifiesto/reporte/artefactos, excluyendo timestamp y rutas temporales de igualdad literal.
- **Resultado esperado:** identidad MQR Stereo 0.3, SHA-256 de ejecutable y baseline, método, FFT/hop, parámetros, guía count, SR, orden/dimensiones, precisión, memory estimate/RSS, hashes de entrada y outputs, warnings y estado.
- **PASS:** toda procedencia presente; artefactos reproducibles bajo entorno idéntico; status distingue `UNKNOWN`, `NOT_EXECUTED`, error y PASS con evidencia.
- **Fallo:** reporte solo identifica el MQR histórico, falta un hash/mapeo, resultados cambiantes sin causa o estado no ejecutado presentado como PASS.

---

## 17. Riesgos pendientes

| Riesgo | Fundamento de código | Tratamiento requerido |
|---|---|---|
| Crecimiento de memoria por canal y stacks | `pair_data`, `np.stack`, memmaps por modelo/consenso. [C6][C10] | Perfil incremental en T12; procesamiento secuencial solo si preserva independencia y resultados. |
| Desalineación de canales/guías | Parser no declara orden L/R. [C2][C7] | Atestación por asset y error si falta; no inferir orientación acústica. |
| Downmix residual condiciona una decisión | Varias funciones usan `mono_downmix`. [C1][C3][C8][C10][C11] | Revisar dependencias directas e indirectas; cualquier mono conservado es `mono_aux`. |
| Silencio cubierto | Fórmula da máscara vocal 0 cuando ambas magnitudes son 0. [C5] | T10, reportar sin alterar fórmula. |
| No finitos/overflow | `compute_vocal_mask()` no valida finitud internamente. [C5] | Detectar y fallar explícitamente antes de crear salida válida. |
| Cambios en geometría espacial | Máscaras diferentes pueden reponderar canales/bins. [C7][C8] | Medir IPD, correlación y Mid/Side; no prometer geometría invariable. |
| Diferencias de duración/D1 | Cobertura histórica usa máscara neutra 0.5. [C10] | Reportar intervalos y probar ambos canales en la misma base temporal. |
| Cambio de frecuencia inadvertido | Baseline rechaza valores distintos de 44100. [C1][C15] | No resamplear; fallar validación. |
| Redondeo/precisión | Cálculo float64, mapas float32, WAV FLOAT. [C5][C10][C15] | Cerrar contrato T8 antes de implementar. |
| Falsa interpretación de identidad | El código la define como comprobación del camino numérico. [C8][C11] | Separar de bleeding/calidad y marcar limitaciones. |
| Cierre incompleto en excepción | `CandidateRunner.close()` y flush están en ruta normal. [C8][C10] | Garantizar `finally` y probar rutas de error en T12. |
| Deriva del baseline | Diseño vinculado a SHA exacto. | Verificar hash al iniciar y en T1/T13; nunca modificar el archivo histórico. |

Documentar un riesgo no significa que esté resuelto.

---

## 18. Alternativas examinadas y recomendación

### Alternativas

1. **Máscara mono compartida:** comportamiento histórico; queda fuera de la arquitectura operativa 0.3, pero el baseline intacto sirve de comparador. [C10]
2. **Promediar L/R y crear una máscara común:** no satisface independencia; descartada.
3. **Procesar L/R de forma independiente con fórmula/consenso existentes:** propuesta elegida para auditoría 0.3.
4. **Mid/Side o consenso entre L/R:** cambia el dominio/algoritmo y añade dependencia; fuera de alcance.
5. **Duplicar una guía mono:** falso estéreo; rechazado.
6. **Cambiar el baseline o extraer sus funciones refactorizándolo:** incompatible con la protección; rechazado.
7. **Ejecutable experimental independiente con comparación contra el baseline intacto:** recomendado para la futura fase, sujeto a autorización expresa.

### Recomendación

**PROPUESTA DE DISEÑO.** Recomiendo que la futura implementación —solo tras autorización de la autoridad final— sea un ejecutable hermano independiente, con `PER_CHANNEL_ONLY`, validación estricta estéreo, manifest versionado/atestación de L/R, fórmula/consensos históricos ejecutados por canal, D1 común y métricas L/R/agregadas. Mantener el archivo histórico inmutable. No decidir aprobación, calidad ni despliegue en este documento.

**HIPÓTESIS PENDIENTE.** La implementación tiene complejidad alta/XL, por la integración transversal de canal, memmaps, consensos, métricas, reportes y pruebas. Una estimación inicial de planificación es 9–18 días de ingeniería, no benchmark ni compromiso de calendario; debe revisarse al cerrar memoria/precisión/manifiesto.

---

## 19. Límites de autorización

Esta especificación autoriza exclusivamente auditoría documental y preparación técnica. No autoriza:

- implementar el motor;
- modificar `sdv_sdi_mqr_engine.py`;
- ejecutar motores o self-test;
- procesar audio real;
- ejecutar T1–T13;
- modificar EVO o v3;
- cambiar parámetros acústicos;
- añadir normalización/EQ/limitación/dither/ganancia;
- fusionar ramas, modificar `main`, limpiar o eliminar archivos/evidencias.

Cualquier autorización posterior debe indicar su alcance exacto. Este documento no convierte `UNKNOWN` ni `NOT_EXECUTED` en PASS.

---

## 20. Archivos y estado final

### Archivos para una implementación futura

| Archivo | Propuesta de tratamiento |
|---|---|
| `Proyecto SDV-SDI_SGM/sdv_sdi_mqr_engine.py` | **No modificar.** Baseline protegido por SHA-256. |
| `Proyecto SDV-SDI_SGM/sdv_sdi_mqr_stereo_experimental.py` | Añadir en una fase autorizada; arquitectura `PER_CHANNEL_ONLY`, identidad 0.3. |
| `Proyecto SDV-SDI_SGM/experimental_design/tests/test_mqr_stereo_experimental_0_3.py` | Añadir pruebas sintéticas T1–T13; no audios reales. |
| `Proyecto SDV-SDI_SGM/experimental_design/mqr_stereo_manifest_v0_3.schema.json` | Opcional, solo si se aprueba la extensión versionada de canal; no alterar parser histórico. |
| Este documento | Especificación experimental; no documentación oficial del motor. |
| EVO y `MOTOR_SEP_SDV-SDI_v3*.py` | **No modificar.** Fuera de alcance. |

### Estado

- **Diseño Arena:** `REVIEWED` según estado suministrado.
- **Diseño CodeRabbit:** `REVIEWED` según estado suministrado.
- **Comparación técnica previa:** `COMPLETED` según estado suministrado.
- **Auditoría independiente 0.3:** `PENDING`.
- **MQR Stereo Experimental 0.3:** `DESIGN_COMPLETE`, arquitectura `PER_CHANNEL_ONLY`.
- **Implementación:** `NOT_EXECUTED`.
- **T1–T13:** `NOT_EXECUTED`.
- **Aprobación:** `NOT_APPROVED`.
- **Evaluación acústica:** `NOT_EVALUATED`.
- **Baseline histórico:** `PROTECTED`; SHA-256 verificado y coincidente.

**Conclusión:** MQR Stereo Experimental 0.3 define una arquitectura estéreo independiente por canal que conserva la fórmula, consensos, fase del Mix, referencia temporal y D1 del MQR histórico sin introducir `mono_shared` como modo de MQR Stereo. El motor original permanece intacto como referencia/comparador. La implementación queda pendiente de auditoría y autorización expresa del usuario.

---

## Registro de esta auditoría documental

- Fuente de código: baseline MQR localizado en el repositorio indicado.
- SHA-256 antes de esta revisión: coincide con el valor de referencia.
- Ramas: rama activa examinada `arena/4da09b39-sdv-sdi-sgm`; copia local en `b64f15ae8b28e46eef3c024dc62c85fe27c69494`.
- Método: inspección estática de funciones, constantes, rutas de downmix, manifest, sample rate, bloques, métricas e informes.
- No ejecutado: baseline, variante, harness, self-test, T1–T13, benchmarks, audio real.
- No declarado: implementación, aprobación, PASS, calidad acústica o capacidad medida del Poco X6 Pro.
- Commit, SHA-256 del Markdown y enlaces directos se registran en la ficha de entrega asociada; no se incrustan autorreferencialmente dentro de este archivo.
