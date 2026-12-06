# Auditoría documental independiente — MQR Stereo Experimental 0.5

## 1. Identidad del objeto y ficha de auditoría

- **Proyecto/repositorio:** `SDV-SDI_SGM` — [`arielwilliam1986-source/SDV-SDI_SGM`](https://github.com/arielwilliam1986-source/SDV-SDI_SGM)
- **Rama de trabajo activa:** `arena/4da09b39-sdv-sdi-sgm` — [ver rama](https://github.com/arielwilliam1986-source/SDV-SDI_SGM/tree/arena/4da09b39-sdv-sdi-sgm)
- **HEAD del checkout local al iniciar esta auditoría:** `b64f15ae8b28e46eef3c024dc62c85fe27c69494`; el objeto de commit registra como padres `063017306f4b30e560b2e8b6c15371fb74b46951` y `e21013cd466ac1aeed20beeb9b18a2c62ae603d0`.
- **Punta remota actual observada mediante `git ls-remote` y fetch:** [`56d0a619fda1083cb91e80c2b6da0d51b04913d2`](https://github.com/arielwilliam1986-source/SDV-SDI_SGM/commit/56d0a619fda1083cb91e80c2b6da0d51b04913d2), padre directo `9e2ee8dbae39b2be0523239f69b9137efdae52a0`. Es descendiente del HEAD local y está 17 commits por delante; el SHA del baseline también se verificó desde este árbol remoto.
- **Padre previsto para el commit de publicación de este informe:** `56d0a619fda1083cb91e80c2b6da0d51b04913d2`, sujeto a comprobar de nuevo la punta antes de publicar.
- **Archivo de especificación recibido:** `/tmp/arena-coding-uploads/MQR STEREO EXPERIMENTAL.md`
- **Identidad interna declarada:** título `MQR STEREO EXPERIMENTAL 0.5`, `Versión: 0.5` (líneas 1 y 7 del archivo recibido).
- **SHA-256 de la especificación exacta auditada (bytes originales, CRLF):** `671582e38466cc5a2c531d03216f07f66a8e6c268f37dad2bbd87babc5dfc010`
- **Tamaño:** 18.585 bytes; 489 líneas de texto; 488 terminadores CRLF y última línea sin terminador.
- **Identidad del adjunto:** su nombre recibido es `MQR STEREO EXPERIMENTAL.md`; el contenido declara título y versión 0.5. Para impedir sustituirlo por otro texto, este informe fija como objeto auditado únicamente los bytes del adjunto identificados por el SHA-256 anterior; no normalicé saltos de línea ni usé los resúmenes o las especificaciones 0.1–0.4 como objeto de auditoría. No se encontró una copia versionada de esta especificación 0.5 en el HEAD local ni en la punta remota observada.
- **Baseline:** `Proyecto SDV-SDI_SGM/sdv_sdi_mqr_engine.py`
- **SHA-256 declarado por 0.5, esperado y verificado en el checkout de trabajo y en la punta remota:** `5990ebe41177b62c57290a7b95a4a0408774878a7217341c40ab87d53737a479` — **coincide**.
- **Enlace al baseline en el padre previsto de publicación:** [archivo en el commit `56d0a619`](https://github.com/arielwilliam1986-source/SDV-SDI_SGM/blob/56d0a619fda1083cb91e80c2b6da0d51b04913d2/Proyecto%20SDV-SDI_SGM/sdv_sdi_mqr_engine.py)
- **Ruta de este informe:** `Proyecto SDV-SDI_SGM/experimental_design/MQR_STEREO_EXPERIMENTAL_0_5_AUDITORIA_INDEPENDIENTE.md`
- **Estado de revisión:** `REVIEW_COMPLETE — IMPLEMENTATION_NOT_EXECUTED`
- **Audio:** `AUDIO_NOT_PROCESSED`
- **Pruebas:** `TESTS_NOT_EXECUTED`
- **Implementación:** `NOT_AUTHORIZED_FOR_IMPLEMENTATION`

> El SHA completo del commit que contiene este informe y el SHA-256 del propio Markdown se entregan en la ficha de publicación. No pueden incrustarse autorreferencialmente sin cambiar el commit o el hash del archivo; el padre directo sí queda registrado arriba.

## 2. Dictamen general

# `NOT_READY_FOR_DOCUMENTARY_APPROVAL`

La versión 0.5 fija de forma clara varias decisiones importantes: `PER_CHANNEL_ONLY`, uso del Mix como única fuente de reconstrucción, no modificar el baseline, no compensar escala, suavizado desactivado, frecuencia de 44.100 Hz, entradas estéreo, distinción entre `UNKNOWN` y errores, y prohibición expresa de certificar una ejecución exploratoria autorizada con `MISALIGNED` o `UNKNOWN`. La fórmula y los umbrales históricos de alineación coinciden en lo esencial con el código verificado.

Aun así, quedan ambigüedades que afectan el cálculo y la admisión: §5 enumera qué debe definirse para los tres consensos, pero no define sus fórmulas/defaults ni el criterio de guía válida; §6 deja los límites de cobertura/padding parcial para una futura implementación; §7.2 tiene precedencias no resueltas entre `ERROR`, `UNKNOWN` y `MISALIGNED` y no define con claridad si `WARNING` es certificable; §11 no aporta un esquema JSON ejecutable ni resuelve la validación efectiva del orden L/R; §4/§10 no fijan los valores/configuración STFT aprobados; y §18 delega la matriz T1–T13 sin enumerar su correspondencia dentro de 0.5. También faltan reglas concretas para elegir qué método de consenso emite los WAV finales y para hacer explícito en la procedencia que un override nunca certifica.

El dictamen se limita al documento exacto identificado arriba y a hechos estáticos del baseline. **No** aprueba implementación, ejecución experimental, evaluación acústica ni certificación. La especificación 0.5 no concede autorización para esta auditoría para ejecutar nada.

## 3. Método, límites y referencias

Se hizo inspección estática del adjunto 0.5, del baseline con el SHA indicado y de los documentos históricos únicamente para verificar la identidad de la matriz T1–T13 que 0.5 ordena conservar. No se usó una versión anterior como sustituto de 0.5. El plan T1–T13 se mapea por sus nombres exactos del documento 0.3; la auditoría 0.4 se usa solo como evidencia de que la correspondencia histórica también se venía solicitando. Ningún test fue ejecutado.

### Referencias al adjunto exacto 0.5

Las referencias `S` citan el archivo recibido `/tmp/arena-coding-uploads/MQR STEREO EXPERIMENTAL.md`, SHA-256 `671582e3…dfc010`; los números son sus líneas de texto.

| Ref. | Sección/líneas 0.5 | Tema |
|---|---:|---|
| S1 | §2, 33–45 | Baseline intacto y tres consensos. |
| S2 | §3, 47–85 | `PER_CHANNEL_ONLY`, fuente de reconstrucción e independencia. |
| S3 | §4, 87–127 | Fórmula, complementaria, STFT compleja del Mix y geometría. |
| S4 | §5, 129–147 | Requisitos que se pide especificar para consenso y guías. |
| S5 | §6, 149–171 | `K(N)`, D1, `N=0`, ceros y padding. |
| S6 | §7, 173–218 | Alineación, agregación, admisión y excepciones. |
| S7 | §§8–10, 220–269 | Escala, suavizado, SR, canales y geometría. |
| S8 | §11, 271–298 | Manifiesto y procedencia. |
| S9 | §§12–14, 300–369 | Precisión, memoria, recursos y liberación. |
| S10 | §§15–16, 371–405 | Fase/espacialidad, salidas y reconstrucción. |
| S11 | §§17–21, 407–489 | Inventario downmix, matriz T1–T13, aprobación y límites. |

### Referencias al baseline y material histórico

| Ref. | Código auditado | Uso |
|---|---|---|
| B1 | [`mono_downmix`, `probe_file`, validadores, constantes](../sdv_sdi_mqr_engine.py#L212-L258) | Tipos de entrada, SR, downmix y defaults históricos. |
| B2 | [`validate_mix`, `validate_guide`](../sdv_sdi_mqr_engine.py#L445-L575) | Política histórica por rol y ausencia de rechazo por `frames=0`. |
| B3 | [`PairMeta`, `load_manifest`, prompts](../sdv_sdi_mqr_engine.py#L597-L729) | Esquema real sin `channel_order`. |
| B4 | [`analyze_alignment`](../sdv_sdi_mqr_engine.py#L853-L930) | Downmix del diagnóstico, redondeo, umbrales y `ERROR`. |
| B5 | [`stream_level_stats`, `analyze_guide_scale`](../sdv_sdi_mqr_engine.py#L938-L1008) | Métrica mono y compensación `none`. |
| B6 | [`FramePlan`, `read_span`, `stft_span_frames`, `OlaStream`, `compute_vocal_mask`](../sdv_sdi_mqr_engine.py#L1015-L1175) | K(N), padding, shapes, precisión y fórmula de máscara. |
| B7 | [`confidence_and_disagreement`, `consensus_from_masks`](../sdv_sdi_mqr_engine.py#L1350-L1412) | Fórmulas, pesos/defaults y caso `N=1`. |
| B8 | [`StereoAccum`, `IPDAccum`](../sdv_sdi_mqr_engine.py#L1542-L1610) | Métricas intercanal; no acreditan percepción espacial. |
| B9 | [`CandidateMetrics`](../sdv_sdi_mqr_engine.py#L1698-L1967) | Agregaciones espectrales y métricas temporales mono. |
| B10 | [`CandidateRunner.close`](../sdv_sdi_mqr_engine.py#L1970-L2010) | Apertura y cierre de writers. |
| B11 | [`run_experiment`, `_run_core`, `_open_memmap`](../sdv_sdi_mqr_engine.py#L2027-L2533) | Validación, gate de alineación, broadcast de máscara, memmaps y cleanup. |
| B12 | [`post_wav_identity`](../sdv_sdi_mqr_engine.py#L2534-L2591) | Validación post-WAV por downmix. |
| B13 | [Metadatos y estado de validación](../sdv_sdi_mqr_engine.py#L2598-L2648) | `allow_misaligned`, estado/configuración y procedencia actuales. |
| B14 | [`build_validation_status`](../sdv_sdi_mqr_engine.py#L2882-L2913) | Estado global histórico después de override. |
| B15 | [`run_self_test`](../sdv_sdi_mqr_engine.py#L3085-L3282) | T1–T7 internos del motor, diferentes de la matriz histórica 0.3. |
| B16 | [`build_arg_parser`, `main`](../sdv_sdi_mqr_engine.py#L3348-L3505) | Defaults y validación de `power`, `epsilon`, FFT, hop y override. |
| H3 | [MQR Stereo Experimental 0.3, SHA-256 `3d30df67afb4737ae7c3732c709d8c92c64590262b330fb9777edb26b72b061f`](https://github.com/arielwilliam1986-source/SDV-SDI_SGM/blob/56d0a619fda1083cb91e80c2b6da0d51b04913d2/Proyecto%20SDV-SDI_SGM/experimental_design/MQR_STEREO_EXPERIMENTAL_0_3_ESPECIFICACION_TECNICA.md), líneas 403–523. | Fuente versionada en el padre remoto para los títulos/criterios T1–T13; no es el objeto auditado. |
| H4 | [Auditoría 0.4, SHA-256 `ec48c5fbf7ef35950ec2cb57e2738a1e51df39009e5b752fa7b1f0abad2f8b43`](https://github.com/arielwilliam1986-source/SDV-SDI_SGM/blob/56d0a619fda1083cb91e80c2b6da0d51b04913d2/Proyecto%20SDV-SDI_SGM/experimental_design/MQR_STEREO_EXPERIMENTAL_0_4_AUDITORIA_INDEPENDIENTE.md), § crosswalk T1–T13, líneas 257–280. | Evidencia histórica secundaria de continuidad de IDs; no es el objeto auditado. |

## 4. Hallazgos numerados

### H01 — Identidad exacta del documento y baseline

**Severidad:** `BAJA` · **Clasificación:** `HECHO COMPROBADO`

El adjunto declara título y versión 0.5 (S1, líneas 1–9). Su hash raw se calculó sin normalizar CRLF y se registró en la ficha. El archivo no está versionado en el árbol de la rama bajo el nombre canónico solicitado; la auditoría queda vinculada al adjunto recibido por su contenido, encabezado y SHA-256, no por una suposición sobre el nombre. El SHA declarado del baseline coincide exactamente con el archivo inspeccionado tanto en el checkout local como en la punta de la rama.

**Límite:** no existe una copia de repositorio con la que cotejar que el nombre canónico y el adjunto sean byte por byte el mismo objeto. La identidad exacta de esta auditoría es el hash citado, y ninguna otra versión fue sustituida en su lugar.

### H02 — Arquitectura estéreo e independencia efectiva

**Severidad:** `ALTA` · **Clasificación:** `HECHO COMPROBADO` · `CORRECCIÓN NECESARIA`

0.5 define expresamente `PER_CHANNEL_ONLY`, prohíbe máscara compartida y cruce L→R/R→L, exige intermediarios trazables y recuerda que dos salidas estéreo no prueban independencia (S2, líneas 49–85). Es una definición normativa correcta de la intención.

El baseline, sin embargo, no acredita esa arquitectura: `_run_core()` aplica `mono_downmix()` a cada guía vocal/instrumental antes de STFT y máscara (B11, líneas 2320–2334). Luego `mv_c` es una máscara 2D común y se aplica con `mv_c[None,:,:]` a todos los canales del STFT del Mix (B11, líneas 2400–2418). El resultado histórico puede ser estéreo, pero la decisión de máscara es compartida/mono.

**Corrección requerida:** 0.5 debe fijar invariantes de dimensión/orden de ejes (por ejemplo, canal L/R separado del eje de guías/modelos), formas de STFT/máscara/consenso/memmap, y qué intermediarios de procedencia demuestran que una perturbación en L no altera R. No basta con `PER_CHANNEL_ONLY` ni con el número de canales de salida.

### H03 — Fórmula, magnitudes y parámetros

**Severidad:** `MEDIA` · **Clasificación:** `HECHO COMPROBADO` · `CORRECCIÓN NECESARIA`

La fórmula de 0.5 conserva el exponente y `epsilon`, define la máscara instrumental como complemento y especifica que las máscaras reales no negativas se aplican a la STFT compleja del Mix correspondiente (S3, líneas 89–127). Esto coincide con el principio MQR: `compute_vocal_mask()` eleva las magnitudes a `power`, añade `epsilon` y el motor deriva `Mi=1-Mv` (B6, líneas 1166–1174); el candidato se construye sobre la STFT compleja del Mix (B11, líneas 2395–2418).

El baseline declara `POWER_DEFAULT=2.0`, `EPSILON_DEFAULT=1e-9`, CLI `power>0`/`epsilon>0`; esos son hechos históricos y no parámetros nuevos (B1, líneas 235–242; B16, líneas 3364–3423). 0.5 acierta al no declarar un valor universal y pedir que la configuración quede documentada (S3, líneas 111–113).

**Correcciones necesarias:**

1. Definir explícitamente `V_g,c(f,t)=|STFT(vocal_guide_g,c)|` e `I_g,c(f,t)=|STFT(instrumental_guide_g,c)|`, con el mismo par/rol, plan STFT, índice temporal y convención de bins. En S3 se llaman “magnitudes”, pero no se define su construcción exacta ni cómo se asegura la correspondencia V/I.
2. Evitar que `i` signifique simultáneamente índice de guía y “instrumental” en `M_{i,i}`; usar símbolos distintos para máscara instrumental e identidad de guía.
3. Aclarar si `M_v(c)` en las ecuaciones SDV/SDI es cada máscara individual o el resultado consensuado. §16 indica que la salida es consensuada, pero §4 no lo expresa dentro de la fórmula de reconstrucción.
4. Registrar los valores efectivos/configuración de `power` y `epsilon` por corrida; el baseline aporta defaults, pero 0.5 no determina si esos defaults se heredan o solo se permiten configuraciones explícitas.

### H04 — Consenso, confianza y guías válidas

**Severidad:** `ALTA` · **Clasificación:** `HECHO COMPROBADO` · `CORRECCIÓN NECESARIA` · `NO VERIFICADO`

0.5 conserva los tres nombres y prohíbe inventar pesos/parámetros; §5, no obstante, lista lo que cada método “deberá identificar” y no proporciona las definiciones (S1, líneas 39–45; S4, líneas 129–147).

El baseline sí respalda fórmulas exactas (B7): `weighted_mean` es la media aritmética con pesos iguales; `median` es la mediana por bin/frame; el desacuerdo es `std` poblacional (`ddof=0`), la confianza `clip(1-2*std,0,1)`, el acuerdo leave-one-out `c_k=1-mean_{j!=k}|Mv_k-Mv_j|`, y el peso normalizado es `clip(c_k,floor)^beta/sum_j(...)`, con `beta=1.0`, `floor=1e-6`. Para `N=1`, confianza=1, desacuerdo=0 y el consenso ponderado coincide con la máscara única. Los tres métodos están en `CONSENSUS_METHODS` y el default histórico es `confidence_weighted_mean` (B1, líneas 243–247; B7, líneas 1350–1412).

**Corrección necesaria:** incorporar esas definiciones por canal o declarar una desviación aprobada. Definir también si una guía válida se evalúa por archivo, par o canal; si un par V/I inválido se rechaza completo o se excluye; qué cuenta como número insuficiente; y el tratamiento exacto de ceros/no finitos. El baseline rechaza el experimento si cualquier guía de un par está inválida; no tiene lógica de omisión de guías inválidas (B11, líneas 2062–2077). `N=1` es admisible históricamente, con caso degenerado documentado.

**NO VERIFICADO:** 0.5 no declara qué método consensuado emite `SDV.wav`/`SDI.wav`, si se escriben tres pares de salidas o cuál es el default. El baseline usa `confidence_weighted_mean` por defecto y puede escribir otros candidatos, pero esa política no debe suponerse para la variante.

### H05 — Cobertura D1, `K(N)` y padding

**Severidad:** `ALTA` · **Clasificación:** `HECHO COMPROBADO` · `RIESGO` · `CORRECCIÓN NECESARIA`

Para entradas no vacías, la fórmula 0.5 `K(N)=1+floor((floor(n_fft/2)+N-1)/hop)` coincide con `FramePlan.K`: `pad=n_fft//2`, `last_needed=pad+N-1`, `K=last_needed//hop+1` (S5, líneas 149–171; B6, líneas 1015–1037). La distinción conceptual también es correcta: cobertura ausente no equivale a una región cubierta donde V=I=0; la fórmula cubierta da `Mv=0`, mientras D1 reserva `0.5` para fuera de cobertura (S5, líneas 163–168; B6, líneas 1166–1174).

0.5 fija que `N=0` es inválido, lo cual cierra la cobertura positiva artificial si se aplica en preflight. El baseline no lo hace: `validate_mix()`/`validate_guide()` no comprueban `frames>0`; con `n_fft=4096`, `hop=1024`, `FramePlan(0).K` resultaría 2 si se llega a crear (B2, líneas 518–574; B6, líneas 1022–1033). Por tanto, la regla 0.5 es una validación nueva que debe ejecutarse antes del cálculo de K.

**Frontera aún ambigua:** `read_span()` hace zero-padding fuera del archivo. El baseline D1 considera cubierto todo frame `f<K(N)` y pone `0.5` desde `f>=K_vocal OR f>=K_instrumental`; no mide una fracción de muestras reales por ventana (B6, líneas 1046–1060; B11, líneas 2335–2346). 0.5 afirma que padding no es contenido real, pero deja los límites exactos de frames, padding parcial y muestra/frame para la futura implementación/pruebas (S5, líneas 164–169). No determina si un frame con soporte real parcial se considera cubierto, si requiere soporte completo, ni cómo combinar duraciones distintas V/I en cada canal.

**Corrección requerida:** expresar como regla normativa el intervalo de cobertura por frame, el tratamiento del primer/último frame con padding y el caso en que una guía vocal o instrumental termina antes que la otra. El neutral debe aplicarse solo según esa regla y antes del consenso. Aclarar además que “antes del filtrado” no autoriza suavizado en el flujo principal, pues §9 lo excluye (S5, línea 167; S7, líneas 237–254).

### H06 — Alineación, precedencia y admisión

**Severidad:** `CRÍTICA` · **Clasificación:** `HECHO COMPROBADO` · `RIESGO` · `CORRECCIÓN NECESARIA` · `DECISIÓN PENDIENTE DEL PROPIETARIO`

Los umbrales 0.5 sí coinciden con el baseline: `ALIGNED` si `abs(int(round(sub)))<=1`; `WARNING` de 2 a 441 muestras inclusive; `MISALIGNED` desde 442; `ERROR` ante excepción/cálculo imposible (S6, líneas 183–190; B4, líneas 910–930). En Python, `round()` resuelve empates exactos al entero par; si esa semántica es parte del contrato, debe conservarse y cubrirse por un oráculo sintético. El baseline primero hace `int(round(sub))`, luego toma valor absoluto y clasifica (B4, líneas 910–923).

0.5 define explícitamente que `MISALIGNED`, `UNKNOWN` y `ERROR` bloquean por defecto; permite `WARNING` con advertencia; y establece que una excepción autorizada para `MISALIGNED` o `UNKNOWN` es exploratoria y no certificable (S6, líneas 204–218). Esta separación ejecución/certificación es correcta y no equivale a una autorización actual de ejecución.

**Contradicciones/ambigüedades que impiden aprobar la política agregada:**

- §7.2.1 ordena agregado `MISALIGNED` si cualquier canal válido lo es; §7.2.5 exige conservar `ERROR`. No define el agregado cuando un canal da `MISALIGNED` y el otro `ERROR`.
- §7.2.2 convierte cualquier canal “no evaluable” en `UNKNOWN`; §7.2.5 conserva `ERROR`. No define si `ERROR` está excluido de “no evaluable” ni si el agregado debe ser `ERROR` o `UNKNOWN`.
- La agregación se define para L/R, pero certificación abarca “todos los canales y guías exigidos”; no se especifica cómo agregar después entre Mix, roles vocal/instrumental, pares/guías y sus resultados mono/L/R.
- `WARNING` es “admisible” para evaluación experimental con advertencia, pero “certificación” exige alineación completa y válida. No se define si `WARNING` puede certificarse.
- Se conserva el diagnóstico mono histórico y se agregan offsets L/R, pero no se fija la convención de signo en el registro L/R; el baseline define `offset>0` como guía aparece después en el Mix (B4, líneas 853–865).

**Excepción y baseline:** la regla 0.5 “override nunca certifica” es explícita. No se debe heredar sin más la ruta histórica: el baseline pide confirmación interactiva o admite `--allow-misaligned`; el flag no activa `misalignment_user_authorized` en el bloque que solo corre cuando el flag es falso, y el estado global histórico puede quedar `pass` si no hay warning, aunque haya un item `MISALIGNED` (B11, líneas 2117–2133; B14, líneas 2897–2911). La futura variante necesita un `certification_status`/latch explícito que permanezca no certificable tras cualquier excepción, con autorización/caso/motivo persistidos.

**Decisión pendiente del propietario:** no se elige aquí una precedencia para `ERROR`/`UNKNOWN`/`MISALIGNED`, ni se concede autorización para ejecutar una excepción. La regla 0.5 ya dice que una excepción no certifica; debe concretarse el alcance y la salida persistida.

### H07 — Entradas, SR, canales y formato

**Severidad:** `MEDIA` · **Clasificación:** `HECHO COMPROBADO` · `RIESGO` · `CORRECCIÓN NECESARIA`

0.5 requiere 44.100 Hz, exactamente dos canales, orden explícito y rechazo fail-closed de mono, más de dos canales, archivos ilegibles/vacíos o geometría incompatible (S7, líneas 256–269). Esos 44.100 Hz están verificados en el baseline (`REQUIRED_SAMPLE_RATE=44100`, ambos validadores rechazan discrepancia y el código declara que no hay resampling) (B1–B2).

El baseline histórico, que no debe modificarse, admite 1–2 canales y emite warning para mono; `validate_mix()` acepta WAV/subtipos `PCM_16`, `PCM_24`, `PCM_32`, `FLOAT`, mientras las guías pueden ser WAV/FLAC con cualquier subtipo legible (B1–B2). La condición de dos canales en 0.5 es una regla más estricta de la variante, no una instrucción para cambiar D6 ni el motor histórico.

**Corrección requerida:** 0.5 no define una allowlist de contenedores/subtipos por rol ni igualdad de frames/canales entre todos los activos. “Formato y precisión” se registran en el manifiesto, pero no se declara qué valores acepta la variante. Definirlo explícitamente o referir un esquema aprobado. La prueba estática encontró que los validadores históricos comprueban extensión/subtipo y no rechazan `frames=0`; 0.5 debe asegurar que sus nuevas reglas se ejecutan realmente antes de STFT, sin resampling ni conversión silenciosa.

### H08 — Manifiesto, orden L/R y procedencia

**Severidad:** `ALTA` · **Clasificación:** `HECHO COMPROBADO` · `RIESGO` · `CORRECCIÓN NECESARIA` · `NO VERIFICADO`

0.5 exige versión de esquema, hashes por archivo, roles, formato/precisión, geometría, estados de alineación, excepciones y hashes de resultados; exige orden `L,R` por activo y declara que ausencia/inversión/contradicción invalida certificación (S8, líneas 271–298). Esto es una buena lista de procedencia.

El baseline `PairMeta`/`load_manifest()` no contiene ni consume `channel_order`; guarda `pair_id`, `family`, `variant`, `configuration`, vocal/instrumental, `source` y `overlap`, y resuelve rutas relativas al manifest (B3, líneas 597–658). No se propone alterar ese parser, correctamente.

**Correcciones necesarias:**

1. Convertir la lista en un esquema concreto versionado (tipos, nombres, campos obligatorios, reglas de validación y asociación por `pair_id` de cada vocal/instrumental). La representación escrita `"["L","R"]"` no deja claro si el valor del campo es un array JSON o un string. La lista tampoco nombra explícitamente `pair_id`/identidad de modelo/configuración usados históricamente.
2. Diferenciar `order_missing`, `order_invalid`, `order_reversed` y `order_attested`; definir si esos estados bloquean ejecución, permiten solo exploración o únicamente impiden certificación. En §10 se exige orden explícito, pero §11 solo dice que invalida certificación.
3. Un hash ata una declaración a bytes concretos, pero no demuestra semánticamente que el canal 0 del archivo sea L. Definir quién/qué fuente atestigua el orden real y cómo se registra la posible inversión; no se puede inferirlo solo de `channels=2` ni del parser histórico.
4. Para reproducibilidad, incluir explícitamente versión/hash de la especificación 0.5 y hashes/identidad de baseline y ejecutable experimental en el registro de corrida, no solo hashes de entradas y resultados. La matriz histórica T13 pide identidad de ambos motores.

**NO VERIFICADO:** el documento no contiene JSON Schema ni define un valor concreto de `schema_version`; la existencia de la lista mínima no acredita que el manifiesto sea validable sin ambigüedad.

### H09 — Geometría STFT y selección de salida

**Severidad:** `ALTA` · **Clasificación:** `HECHO COMPROBADO` · `CORRECCIÓN NECESARIA` · `NO VERIFICADO`

0.5 prohíbe alterar FFT, hop, ventana, padding, OLA, chunking o reconstrucción respecto de los parámetros aprobados y requiere geometría consistente con baseline (S3, línea 127; S7, líneas 256–269). El baseline declara `N_FFT_ALLOWED=(2048,4096,8192)`, default 4096; hop default 1024; ventana Hann; `center=True` con padding `n_fft//2`; `FramePlan` exige `n_fft%hop==0`; chunk default 256 frames (B1, líneas 226–231 y 260–262; B6, líneas 1015–1043).

**Corrección necesaria:** 0.5 no enumera cuáles de esos parámetros son valores normativos, cuáles configurables, ni qué configuración aprobada prevalece. “No alterar respecto de los parámetros aprobados” no identifica en este documento el conjunto aprobado ni resuelve si se permiten las opciones históricas de `n_fft`/`hop`. Debe fijar o enlazar una tabla versionada que indique los valores permitidos/defaults y su serialización en el manifiesto.

Tampoco se declara qué consenso se usa para `SDV.wav`/`SDI.wav` ni si se emiten todos los consensos. §2/§5 obligan a conservar los tres y §16 habla de salidas con máscaras consensuadas, pero no define el método de salida. El default histórico es `confidence_weighted_mean`, no una elección automática que se pueda atribuir a 0.5.

### H10 — Precisión y tolerancias

**Severidad:** `MEDIA` · **Clasificación:** `HECHO COMPROBADO` · `NO VERIFICADO` · `CORRECCIÓN NECESARIA`

El baseline trabaja con muestras float64, STFT complex128, cálculo de máscaras float64, memmaps float32, acumuladores OLA float64 y salida subtype `FLOAT` (float32) (B1, líneas 230–242; B6, líneas 1063–1073 y 1083–1125; B11, líneas 2415–2418; salida B1/B9). 0.5 etiqueta correctamente los primeros tipos como “hipótesis de diseño”, no como mejora demostrada, y pide que las tolerancias provengan de oráculos en vez de números arbitrarios (S9, líneas 300–317).

**No verificado:** 0.5 no fija ruta de precisión, tolerancias numéricas, oracle, aceptación para conversión float32 ni métricas por canal para escritura WAV. Eso es honesto como propuesta, pero no completa el contrato requerido para aprobación/implementación. La auditoría no propone tolerancias nuevas ni declara resultados medidos.

**Corrección requerida:** antes de fijar el contrato, documentar por etapa tipo efectivo, máscara usada para aplicación versus la persistida, redondeo WAV, métricas L/R y oráculos/criterios aceptados. Los tipos actuales del baseline son hechos de código, no evidencia de que su precisión sea perceptualmente superior.

### H11 — Memoria lógica, buffers y RSS

**Severidad:** `MEDIA` · **Clasificación:** `HECHO COMPROBADO` · `RIESGO` · `NO VERIFICADO`

0.5 distingue correctamente memoria lógica, temporales, copias, RSS medido, referencias y recursos del sistema; prohíbe confundir tamaño de mapas con RSS y no impone un límite arbitrario (S9, líneas 319–342). No se tomó ninguna medición ni se creó una estimación de RSS para esta auditoría.

El baseline escribe mapas de máscara por chunks, pero apila temporalmente modelos y consensos (`np.stack`) (B7, líneas 1358–1375 y 1390–1407; B11, líneas 2227–2248 y 2370–2393). Además, `analyze_alignment()` lee bloques de hasta `1<<20` muestras, guarda listas de chunks, concatena la señal mono completa y calcula envolventes completas antes de correlación (B4, líneas 867–905). Esto es una ruta real de memoria completa, no plenamente streaming.

**Riesgo/corrección:** 0.5 pide conservar el diagnóstico mono histórico y evitar acumulación completa “cuando pueda procesarse por bloques”, pero no define un algoritmo streaming ni el criterio de equivalencia de offsets/clasificación frente al cálculo histórico. Determinar el plan de buffers y la prueba de equivalencia antes de cambiar esa ruta; conservar la semántica de redondeo/umbral. No asumir ni afirmar ahorro/RSS sin medir en entorno autorizado futuro.

### H12 — Ciclo de vida y cleanup

**Severidad:** `ALTA` · **Clasificación:** `HECHO COMPROBADO` · `RIESGO` · `CORRECCIÓN NECESARIA`

La sección 14 fija principios sólidos: propiedad/liberación de lectores, writers, memmaps, arrays raíz, vistas, iteradores y temporales; cleanup en éxito, errores de lectura/cálculo/escritura e interrupciones; no inferir cierre por `close`/`flush`/`del`/GC; no cerrar mmap con vistas vivas y no descartar errores de cleanup (S9, líneas 344–369).

El baseline tiene rutas donde esto no se demuestra: los readers se abren antes del `try` que los cierra; el `finally` del bucle cierra los handles si se llega a él, pero un fallo durante apertura parcial puede dejar recursos previos abiertos (B11, líneas 2303–2311 y 2455–2458). Los `CandidateRunner`/writers y memmaps se crean antes; su cierre/flush está en ruta normal (B10, líneas 1984–2009; B11, líneas 2227–2301 y 2460–2469). `CandidateRunner.close()` descarta excepción de `close()` con `pass` (B10, líneas 2001–2009). El orquestador preserva el directorio parcial al capturar excepción/interrupción, pero eso no prueba que todo recurso se haya liberado.

**Corrección requerida:** convertir los principios de §14 en matriz de propiedad/lifetime, apertura parcial, orden de cierre y estado resultante si falla cleanup; precisar el comportamiento ante `KeyboardInterrupt` y la conservación de evidencias. No afirmar que el baseline libera todo ni que una implementación futura ya está cerrada: no se ejecutaron ni midieron recursos.

### H13 — Fase por bin frente a espacialidad

**Severidad:** `MEDIA` · **Clasificación:** `HECHO COMPROBADO` · `CORRECCIÓN NECESARIA`

0.5 acierta al separar fase por bin de espacialidad perceptual, reconocer que máscaras L/R distintas pueden cambiar relación intercanal/IPD/imagen estéreo, declarar nula la fase de bins nulos y prohibir inferir espacialidad preservada por usar STFT compleja (S10, líneas 371–384). El baseline conserva fase del Mix en el candidato al multiplicar su STFT compleja por máscaras reales (B10, líneas 1970–1973; B11, líneas 2395–2418).

**Corrección necesaria:** la frase “máscaras reales no negativas conservan la fase de cada bin complejo no nulo” necesita además `M>0`: si una máscara es exactamente cero, un bin de Mix no nulo produce un coeficiente de salida nulo y la fase de salida no está definida. Expresar la garantía como “Mix bin no nulo y máscara estrictamente positiva, antes de la reconstrucción”. Esto no implica que OLA conserve fase individual de cada frame/bin ni imagen perceptual.

### H14 — Inventario completo de `mono_downmix()` A–E

**Severidad:** `INFORMATIVA` · **Clasificación:** `HECHO COMPROBADO` · `RIESGO`

El baseline contiene la definición en L445 y **11 llamadas** en cinco sitios. Inventario solicitado por S11, líneas 407–421:

| Clase / ubicación | Propósito, entrada → salida | Decisión propuesta para 0.5 | Riesgo | Prueba futura necesaria (no ejecutada) | Criterio de aceptación futuro | Estado actual |
|---|---|---|---|---|---|---|
| **A — central:** `_run_core()`, 2325–2326 (dos llamadas) | Span de guía vocal/instrumental `(muestras, canales)` → promedio mono → STFT/magnitudes y máscara. Participa directamente en la decisión central. | Sustituir por magnitudes y máscaras independientes por canal; no promediar L/R para máscara, consenso o aplicación. | La decisión central puede ser común a L/R; la salida estéreo no demuestra independencia. | T3/T4: guías y Mix sintéticos con contenido L/R distinto; inspeccionar shapes, máscaras, consenso y mapeo. | L no modifica estados de R; cada máscara se aplica al mismo canal/índice del Mix; no hay downmix ni broadcast entre canales en la ruta central. | Llamadas confirmadas estáticamente; pruebas `NOT_EXECUTED`. |
| **B — alineación:** `analyze_alignment()`, 885 y 887 | Bloques del Mix y guía `(muestras, canales)` → mono; después concatenación, envolventes y correlación. Solo diagnóstico, no desplaza muestras. | Conservar el resultado mono histórico como referencia auxiliar identificada; añadir offsets L/R sin corregir automáticamente. | Un offset específico de canal puede ocultarse; la ruta además materializa señales completas. | T7/T11: offsets conocidos común/L/R; si se cambia a bloques, contrastar offsets y clases con el método histórico. | Ninguna señal se desplaza; conservar convención, redondeo y umbrales históricos, y reportar estados L/R separados; cualquier equivalencia streaming debe demostrarse. | Llamadas confirmadas estáticamente; pruebas `NOT_EXECUTED`. |
| **C — escala/métricas:** `stream_level_stats()`, 952 | Bloque de audio → downmix mono → RMS/energía, consumidos por el análisis de escala. Con `GUIDE_SCALE_COMPENSATION="none"` no se aplican factores; la rama histórica `rms_match` sí podría aplicarlos. | Mantener, si acaso, como diagnóstico auxiliar; no activar compensación ni permitir que una métrica mono altere máscaras. | El resumen mono puede ocultar diferencias L/R; un factor efectivo contradiría §8. | T9: entradas sintéticas con niveles L/R distintos; verificar reporte por canal y que la configuración `none` no cambia las máscaras. | Métricas por canal; no se aplica escala ni cambia una decisión de separación. | Llamada confirmada estáticamente; prueba `NOT_EXECUTED`. |
| **C — métricas temporales:** `CandidateMetrics.update_time()`, 1805–1807 | Regiones Mix/SDV/SDI estéreo → mono para energía, error y correlaciones temporales; luego existen acumuladores estéreo aparte. | No usar métricas mono como resultado principal; emitir resultados L/R y etiquetar cualquier agregado mono como auxiliar. | Errores de signo contrario entre canales pueden cancelarse en el downmix. | T9: errores sintéticos distintos por canal y canal silencioso; comparar cada campo con su oráculo. | Ningún error de canal queda oculto; métricas L/R y agregado quedan separados; el mono no decide calidad. | Llamadas confirmadas estáticamente; prueba `NOT_EXECUTED`. |
| **C — post-WAV:** `post_wav_identity()`, 2556–2558 | Bloques releídos de Mix/SDV/SDI → mono para residual y resumen de identidad; antes verifica igualdad de frames. | Conservar solo como diagnóstico complementario; añadir validación de forma, SR, orden e identidad por canal. | Swap, canal erróneo o residual de un canal puede ocultarse; igualdad de frames no valida geometría completa. | T4/T8/T9: seguimiento L→L/R→R, escritura/relectura y residual controlado por canal. | Identidad y errores calculados por canal; geometría y orden comprobados; ningún agregado mono se presenta como prueba estéreo. | Llamadas confirmadas estáticamente; prueba `NOT_EXECUTED`. |
| **D — reportes/visualización:** no hay llamada directa adicional en builders/PNG. | Reciben métricas/acumulados ya calculados; el downmix indirecto no se repite en esta clase. | Mostrar L/R y un agregado claramente etiquetado; no presentar promedios mono como evidencia estéreo. | Un agregado aguas abajo puede ocultar la fuente mono de una métrica o aparentar calidad. | T9: inspección futura del esquema y de los reportes generados, sin ejecutarlos en esta auditoría. | Cada métrica indica su dimensión; hay valores L/R y el agregado no sustituye a los canales. | Sin llamada directa encontrada; pruebas `NOT_EXECUTED`. |
| **E — pruebas internas:** no hay llamada directa adicional en `run_self_test()`. | El T7 interno entra indirectamente en `run_experiment()`; allí el Mix y ambas guías tienen canales duplicados (B15, 3200–3234). | No tomar ese self-test como prueba de independencia; añadir el oráculo diferencial de T3 al plan futuro. | El fixture duplicado puede pasar aunque la ruta mezcle canales. | T3: perturbar solo L con R fijo e inspeccionar máscaras, confianza, pesos y consenso de R; no ejecutar ahora. | La independencia por canal se demuestra con datos L/R distintos; un T7 duplicado no cuenta como esa evidencia. | No hay llamada directa; el carácter duplicado del fixture estático. T1–T13 y self-test `NOT_EXECUTED`. |

**Reducciones indirectas:** `CandidateMetrics.update_freq()` agrega energía y promedia magnitudes sobre el eje de canales (B9, líneas 1759–1795); `StereoAccum`/`IPDAccum` producen resúmenes intercanal (B8). No son llamadas directas a `mono_downmix`, pero tampoco sustituyen métricas L/R. El conteo A–E no debe ampliarse inventando llamadas inexistentes.

### H15 — Salidas y certificación persistida

**Severidad:** `ALTA` · **Clasificación:** `CORRECCIÓN NECESARIA` · `NO VERIFICADO`

§16 prohíbe normalización, ganancia, limitación, compresión, EQ, dither no especificado, resampling, mono de salida y procesamiento adicional; declara reconstrucción desde Mix con máscara consensuada (S10, líneas 386–405). El subtipo `FLOAT` se corresponde con `OUTPUT_SUBTYPE="FLOAT"` del baseline (B1, línea 273).

**No verificado/corrección:** la lista de procedencia no nombra explícitamente un campo `certification_status` separado del estado de admisión, ni regla mecánica para hacerlo `NOT_CERTIFIED` cuando exista excepción de `MISALIGNED`/`UNKNOWN`. La prosa de §7.3 sí prohíbe certificar esas ejecuciones; el reporte futuro debe hacer imposible que un estado global tipo `pass` se interprete como certificación. También faltan requisitos de métricas post-WAV por canal: la validación histórica es mono y no verifica igualdad de canales/SR de los tres WAV (B12, líneas 2541–2589).

### H16 — Gobernanza y autorización

**Severidad:** `INFORMATIVA` · **Clasificación:** `HECHO COMPROBADO`

Las prohibiciones de §20 y estados de §21 (S11, líneas 458–489) son compatibles con el alcance: no modificar baseline, implementar, ejecutar, procesar audio, probar DSP, tocar EVO/v3/main, hacer integración destructiva ni eliminar históricos. La especificación deja explícito `NOT_EXECUTED`, `NOT_AUTHORIZED`, `NOT_APPROVED` y `NOT_CERTIFIED`.

El trabajo presente es solo documental. No se ha interpretado la opción futura de excepción para `MISALIGNED`/`UNKNOWN` como autorización actual para ejecutar una experiencia o certificarla.

## 5. Matriz completa de trazabilidad T1–T13

Los nombres siguientes conservan exactamente los identificadores y títulos de la matriz histórica 0.3 (H3, líneas 403–523); no se crean ni renumeran pruebas. La auditoría 0.4 mantiene el mismo orden/temas (H4, líneas 262–278). Las columnas de prueba futura y criterio de aceptación resumen requisitos documentales; no afirman evidencia ni PASS y no autorizan ejecutar las pruebas.

| ID y título histórico exacto | Requisito de diseño 0.5 | Función/componente afectado | Evidencia estática del baseline | Cambio propuesto para 0.5 | Riesgo asociado | Prueba futura necesaria (no ejecutada) | Criterio de aceptación | Estado actual |
|---|---|---|---|---|---|---|---|---|
| **T1. Integridad del baseline y aislamiento** | §§2, 20: proteger el MQR y separar la variante. | `sdv_sdi_mqr_engine.py`; rutas y procedencia de ambas variantes. | SHA-256 real coincide con el declarado; el código no fue modificado en esta auditoría. | Mantener baseline intacto y variante/salidas separadas. | Contaminación entre motores o declarar PASS sin evidencia. | T1: registrar hashes y diff de rutas antes/después de una futura preparación/ejecución autorizada. | Hash idéntico al declarado, ningún diff del baseline/EVO/v3/`main`, rutas separadas y sin PASS prematuro. | SHA `HECHO COMPROBADO`; T1 `NOT_EXECUTED`. |
| **T2. Comparación con MQR histórico** | §§1–2, 19: comparar sin reemplazar baseline ni elegir ganador. | Baseline y futura variante, con directorios/procedencias separados. | Fórmula y consenso históricos están en B6–B7; el procesamiento histórico de guías es mono, distinto de la intención per-channel. | Comparar con mismas entradas/configuración cuando aplique; reportar diferencias descriptivas. | Interpretar una diferencia como mejora o calidad perceptual demostrada. | T2: en el futuro, usar mismos fixtures sintéticos y hashes con ambos motores en rutas separadas. | Reportes identifican motores/entradas/config; diferencias sin declarar ganador ni calidad no medida. | Correspondencia estática `HECHO COMPROBADO`; comparación `NOT_EXECUTED`. |
| **T3. Independencia efectiva L/R** | §§3.1–3.3, 5: cálculo y consenso separados por canal. | `_run_core()`, `confidence_and_disagreement()`, `consensus_from_masks()`. | B11, 2320–2334, downmixa las guías; B7 apila máscaras sobre el eje de modelos. | Mantener guías, máscaras, confianza, pesos y consenso independientes L/R; definir shapes/ejes. | Broadcast, eje equivocado o mezcla entre canales puede parecer estéreo sin ser independiente. | T3: máscaras/bins testigo distintos L/R; variar solo L e inspeccionar todos los intermediarios y R. | El resultado R no depende de la perturbación L; ambos canales coinciden con sus oráculos y shapes acordadas. | Intención documental `HECHO COMPROBADO`; prueba `NOT_EXECUTED`; shapes `UNKNOWN`. |
| **T4. Correspondencia de máscaras y Mix** | §§3.1, 4, 11, 16: máscara de canal aplicada al mismo canal del Mix. | `stft_span_frames()`, `CandidateRunner`, aplicación en `_run_core()` y writers. | B11, 2415–2418, aplica máscara 2D común con broadcast a todos los canales; B10 toma fase del Mix. | Aplicar `Mv_L` a `Mix_L` y `Mv_R` a `Mix_R`, con orden por activo comprobado. | Swap, broadcast, permutación o vínculo guía/Mix incorrecto. | T4: seguir índices/canales desde lectura, STFT y máscara hasta OLA/WAV con entradas sintéticas diferentes por canal. | Mapeo L→L y R→R en cada etapa, dos canales de salida y ausencia de cruces/broadcast; orden documentado. | Regla normativa `HECHO COMPROBADO`; prueba `NOT_EXECUTED`; schema `UNKNOWN`. |
| **T5. Conservación de geometría estéreo** | §§15–16: preservar L/R y no inferir invariancia perceptual. | `StereoAccum`, `IPDAccum`, `CandidateMetrics`. | B8 calcula resúmenes intercanal/IPD; no demuestra preservación perceptual. El Mix aporta la STFT compleja. | Conservar canales y limitar las afirmaciones de fase/espacialidad. | Cambios de máscara pueden variar IPD/imagen; con máscara cero la fase de salida es indefinida. | T5: tonos/fases sintéticos, máscaras positivas y cero; inspeccionar fase válida, IPD, correlación y Mid/Side. | Distinguir bins cero/no definidos y cambios intercanal; no afirmar imagen invariante; tolerancias fijadas con oráculo. | Base cualitativa `HECHO COMPROBADO`; prueba `NOT_EXECUTED`; tolerancias `UNKNOWN`. |
| **T6. Validación de los tres consensos** | §§2, 5: conservar tres métodos y calcularlos independientemente L/R. | `confidence_and_disagreement()`, `consensus_from_masks()`. | B7, 1350–1412, define tres fórmulas, `beta`, piso y caso `N=1`. | Especificar y conservar los tres consensos por canal; determinar cuál emite cada WAV. | 0.5 no define fórmulas ni validez/omisión de guías o selección de salida. | T6: oráculos por canal para tres métodos, `N=1`, ceros, no finitos y entradas ausentes/inválidas. | Coincidencia con fórmulas/valores históricos o desviación aprobada; reglas de entrada/salida explícitas; sin cruce de canales. | Fórmulas históricas `HECHO COMPROBADO`; prueba `NOT_EXECUTED`; contrato 0.5 incompleto=`UNKNOWN`. |
| **T7. Alineación y D1** | §§6–7: diagnóstico mono y L/R, D1, admisión/excepciones. | `analyze_alignment()`, `FramePlan`, lógica D1 de `_run_core()`. | B4 reproduce redondeo/umbrales; B6 K(N); B11 usa neutral fuera de cobertura. Validadores no rechazan explícitamente `N=0`. | Conservar diagnóstico sin desplazamiento; añadir L/R; fijar D1 y hacer no certificable toda excepción. | Precedencia de estados y fronteras de padding no definidas; posible cobertura artificial para `N=0`. | T7: offsets conocidos, empates de redondeo, combinaciones de estado, guías de distinta duración y bordes de padding; no ejecutar ahora. Tratar `N=0` en T10. | Umbrales/semántica históricos; D1 en límites definidos; overrides nunca certifican. `N=0` se rechaza antes de K según T10. | `NOT_EXECUTED`; precedencia y cobertura parcial `UNKNOWN`. |
| **T8. Complementariedad y precisión** | §§4, 12, 16: fórmula, complemento y precisión por etapa. | `compute_vocal_mask()`, mapas, OLA y writer WAV. | B6, 1166–1174, confirma fórmula; B1/B6/B11 contienen tipos float64/float32; salida `FLOAT`. | Documentar tipos y conversiones; no reducir precisión sin evidencia. | Sin tolerancias aprobadas ni política de no finitos; los tipos actuales no demuestran superioridad. | T8: oráculos para máscara, complemento, finitud/rango, OLA y WAV releído. | Oráculos/tolerancias justificados antes de prueba; resultados por canal; no ocultar NaN/Inf, cuantización ni errores. | `NOT_EXECUTED`; contrato/tolerancias `UNKNOWN`. |
| **T9. Métricas L/R y agregadas** | §§3.3, 15–16: evitar cancelación mono y separar canales de agregados. | `CandidateMetrics.update_time()`, `update_freq()`, `post_wav_identity()`. | B9 agrega canales en métricas espectrales y downmixa las temporales; B12 verifica residual post-WAV en mono. | Reportar métricas L/R y agregado definido; mono solo auxiliar. | Un error opuesto L/R puede cancelarse; identidad no equivale a separación/calidad. | T9: errores controlados distintos por canal y un canal silencioso, comparados con oráculos. | Campos por canal y agregado por energía definidos; estados no calculables explícitos; no promediar dB ni usar mono como evidencia principal. | `NOT_EXECUTED`; esquema/agrupación `UNKNOWN`. |
| **T10. Silencios y casos límite** | §§4–6, 10: separar ceros cubiertos, fuera de cobertura y entradas inválidas. | `compute_vocal_mask()`, validadores y `FramePlan`. | B2 no comprueba frames positivos; B6 puede dar K positivo en `N=0`; V=I=0 cubiertos produce Mv=0. | Rechazar `N=0`; usar 0.5 solo según cobertura D1; fallar explícitamente ante entradas inválidas. | No finitos, overflow, longitudes cortas y guías ausentes/inválidas sin política completa. | T10: silencios, V/I cero, no finitos, `N=0`, `N=1`, longitudes menores y guía corta/ausente. | Validación antes de K; cero cubierto da 0 y fuera de cobertura 0.5 según regla de borde; no finitos generan error localizado; estado `NOT_CALCULABLE` explícito donde aplique. | Reglas parciales `HECHO COMPROBADO`; pruebas `NOT_EXECUTED`; política de inválidos `UNKNOWN`. |
| **T11. Procesamiento por bloques** | §§4, 13, 16: chunks/OLA sin transformar el flujo autorizado. | `FramePlan`, `read_span()`, `OlaStream`, `analyze_alignment()`. | B6 soporta spans/OLA por chunks; B4 acumula y concatena señales mono completas para correlación. | Mantener chunking y evitar copias; definir equivalencia si alineación se hace por bloques. | Fronteras/flush pueden desincronizar; correlación completa aumenta buffers. | T11: comparar bloque único y tamaños/fronteras; si se cambia alineación, contrastar offsets/clases con histórico. | Sin muestras perdidas/duplicadas, correspondencia L/R estable, criterio de alineación preservado y sin smoothing/halo añadidos. | `NOT_EXECUTED`; chunk/geometry aprobada `UNKNOWN`. |
| **T12. Memoria, disco y liberación** | §§13–14: distinguir RSS, buffers y liberar recursos en todas las rutas. | `_open_memmap()`, `_run_core()`, `CandidateRunner.close()`, readers/writers. | B10 suprime errores de `close()`; B11 abre handles antes del `try` y cierra writers/maps en la ruta normal. Es riesgo estático, no fuga observada. | Definir ownership, orden de cierre y cleanup/error persistido. | Apertura parcial/interrupción puede dejar recursos; estimación lógica puede confundirse con RSS. | T12: éxito, error de lectura/cálculo/escritura, apertura parcial, interrupción y fallo de cleanup; medición solo en entorno autorizado. | Rutas documentadas y cleanup no silenciado; memmaps liberados sin vistas vivas; RSS real separado de estimaciones, sin límite inventado. | `NOT_EXECUTED`; cleanup y RSS `UNKNOWN`. |
| **T13. Procedencia y trazabilidad** | §§11, 18–19, 21: esquema, hashes, orden, estados y resultados. | `PairMeta`, `load_manifest()`, `build_document_meta()`, reportes. | B3 no valida `channel_order` ni versión de esquema; B13 guarda configuración histórica sin el mapeo 0.5 requerido. | Manifiesto versionado, identidad por activo/par y estado de certificación separado. | Reproducibilidad falsa por orden no atestado, campos ausentes o status ambiguo. | T13: validar esquema/hash por activo y repetir fixtures sintéticos con configuración idéntica, sin procesar audio aquí. | Registrar spec/baseline/ejecutable, roles/pares/orden, parámetros, alineación/excepciones, entradas/salidas y status; distinguir UNKNOWN/ERROR/NOT_EXECUTED/PASS con evidencia. | `NOT_EXECUTED`; schema/identidad/status `UNKNOWN`. |

## 6. Correcciones necesarias antes de aprobación documental

1. **Consenso:** transcribir fórmulas históricas exactas, defaults, normalización, `N=1`, política de guías inválidas/ausentes y método que produce cada salida; si difieren, indicar decisión/versionado.
2. **Shapes e independencia:** fijar dimensiones y ejes desde lectura hasta memmap, aplicación Mix y WAV, junto con invariantes de trazabilidad para demostrar independencia real L/R.
3. **Alineación:** resolver precedencias contradictorias entre `MISALIGNED`, `UNKNOWN` y `ERROR`; definir agregación sobre todos los pares/roles; decidir expresamente si `WARNING` es certificable; fijar convención de signo y un latch de no-certificación tras override.
4. **D1:** mantener `N=0` inválido con preflight; definir cobertura por frame, padding parcial, intervalos y combinación de longitudes vocal/instrumental antes de usar 0.5.
5. **Manifiesto:** publicar un esquema versionado concreto; definir tipos JSON, pares/roles, hashes, orden L/R attested, acción ante ausencia/inversión/contradicción y salida de `certification_status`.
6. **Geometría y formato:** especificar FFT/hop/ventana/padding/OLA/chunks permitidos/defaults y formatos/subtipos por rol; no alterar D6 histórico ni introducir resampling.
7. **Precisión:** preservar la distinción hipótesis/hecho; fijar criterios numéricos solo con oráculos justificados, sin tratar tolerancias propuestas como mediciones.
8. **Memoria y recursos:** concretar estrategia para alineación por bloques, buffers, propiedad de arrays/vistas/memmaps y cleanup ante apertura parcial, excepción e interrupción; RSS solo si se mide en entorno aprobado.
9. **Fase:** limitar explícitamente la garantía de fase a bins Mix no nulos con máscara estrictamente positiva, antes de OLA.
10. **Trazabilidad:** incorporar o adoptar la matriz exacta T1–T13 anterior como anexo versionado, preservando sus nombres e identificadores; marcar criterios no resueltos `UNKNOWN`.

## 7. Estado de ejecución y cierre

- **Dictamen:** `NOT_READY_FOR_DOCUMENTARY_APPROVAL`
- **Auditoría:** `REVIEW_COMPLETE — IMPLEMENTATION_NOT_EXECUTED`
- **Audio:** `AUDIO_NOT_PROCESSED`
- **Pruebas DSP/T1–T13:** `TESTS_NOT_EXECUTED`
- **Implementación:** `NOT_AUTHORIZED_FOR_IMPLEMENTATION`
- **Self-test, benchmark, fixtures y otros motores:** `NOT_EXECUTED`
- **Baseline:** SHA-256 coincide; no modificado.
- **Especificación 0.5 auditada:** solo el adjunto exacto identificado por SHA-256 en §1; no se sustituyó por otra versión.
- **Documentos históricos:** no modificados ni sobrescritos.
- **Autorización de ejecución/certificación:** no concedida ni inferida.

El cumplimiento documental de una regla no demuestra que una implementación la cumpla. Ninguna conclusión de este informe autoriza implementación, pruebas, procesamiento de audio ni certificación.

---

### Enlaces de referencia al baseline

[B1]: ../sdv_sdi_mqr_engine.py#L212-L258
[B2]: ../sdv_sdi_mqr_engine.py#L445-L575
[B3]: ../sdv_sdi_mqr_engine.py#L597-L729
[B4]: ../sdv_sdi_mqr_engine.py#L853-L930
[B5]: ../sdv_sdi_mqr_engine.py#L938-L1008
[B6]: ../sdv_sdi_mqr_engine.py#L1015-L1175
[B7]: ../sdv_sdi_mqr_engine.py#L1350-L1412
[B8]: ../sdv_sdi_mqr_engine.py#L1542-L1610
[B9]: ../sdv_sdi_mqr_engine.py#L1698-L1967
[B10]: ../sdv_sdi_mqr_engine.py#L1970-L2010
[B11]: ../sdv_sdi_mqr_engine.py#L2027-L2533
[B12]: ../sdv_sdi_mqr_engine.py#L2534-L2591
[B13]: ../sdv_sdi_mqr_engine.py#L2598-L2648
[B14]: ../sdv_sdi_mqr_engine.py#L2882-L2913
[B15]: ../sdv_sdi_mqr_engine.py#L3085-L3282
[B16]: ../sdv_sdi_mqr_engine.py#L3348-L3505
