# MQR Stereo 0.7.3 — Especificación técnica consolidada

**Estado documental:** `DOCUMENTARY_CONTRACT_FOR_OWNER_REVIEW`

**Implementación:** `NOT_AUTHORIZED` · **Pruebas T1–T13:** `NOT_EXECUTED` · **Audio:** `NOT_PROCESSED` · **Certificación:** `NOT_GRANTED`

**Documento de origen:** MQR Stereo 0.7.2, conservado sin cambios en `Proyecto SDV-SDI_SGM/experimental_design/MQR_STEREO_EXPERIMENTAL_0_7_2_ESPECIFICACION_TECNICA.md`; SHA-256 en el commit de partida `568e7b75a163e5737e349d495e5cf7e06c6333f5`: `aa5b6df940e48e684c1f62c14ddd8ed0184c98ba1431c975317d9ad1d52e8e97`.

Esta revisión documental desarrolla los hallazgos H072-01…H072-07. El estado de una fila de trazabilidad describe únicamente el tratamiento escrito en esta especificación; no es estado de implementación, prueba, audio ni certificación. La versión 0.7.2 y los demás artefactos históricos no se modifican.

## 1. Fuentes, identidad y trazabilidad

| Fuente | Identidad fijada | Uso y límite |
|---|---|---|
| Baseline protegido | Repositorio oficial `arielwilliam1986-source/SDV-SDI_SGM`, commit `b64f15ae8b28e46eef3c024dc62c85fe27c69494`, archivo `Proyecto SDV-SDI_SGM/sdv_sdi_mqr_engine.py`; SHA-256 `5990ebe41177b62c57290a7b95a4a0408774878a7217341c40ab87d53737a479`. | Referencia histórica de lectura estática. No se modifica. [Archivo fijado por commit](https://github.com/arielwilliam1986-source/SDV-SDI_SGM/blob/b64f15ae8b28e46eef3c024dc62c85fe27c69494/Proyecto%20SDV-SDI_SGM/sdv_sdi_mqr_engine.py). |
| Plan histórico T1–T13 | Commit `b288fc3ed1d10a23692e203ba7af2b260464c5a5`, `Proyecto SDV-SDI_SGM/experimental_design/MQR_STEREO_EXPERIMENTAL_0_3_ESPECIFICACION_TECNICA.md`; SHA-256 verificado: `3d30df67afb4737ae7c3732c709d8c92c64590262b330fb9777edb26b72b061f`. | Fuente obligatoria de los títulos, objetivos, procedimientos y criterios históricos. Los enlaces de la matriz apuntan a ese commit. Ese archivo no forma parte del árbol fijado en el commit del baseline indicado; el plan se cita en su propio commit histórico. [Plan 0.3, §16](https://github.com/arielwilliam1986-source/SDV-SDI_SGM/blob/b288fc3ed1d10a23692e203ba7af2b260464c5a5/Proyecto%20SDV-SDI_SGM/experimental_design/MQR_STEREO_EXPERIMENTAL_0_3_ESPECIFICACION_TECNICA.md#l403-l523). |
| Especificación anterior 0.7.2 | Repositorio oficial `arielwilliam1986-source/SDV-SDI_SGM`, commit `568e7b75a163e5737e349d495e5cf7e06c6333f5`, archivo `Proyecto SDV-SDI_SGM/experimental_design/MQR_STEREO_EXPERIMENTAL_0_7_2_ESPECIFICACION_TECNICA.md`; SHA-256 `aa5b6df940e48e684c1f62c14ddd8ed0184c98ba1431c975317d9ad1d52e8e97`. | Base documental de esta revisión; se conserva intacta. [Documento fijado por commit](https://github.com/arielwilliam1986-source/SDV-SDI_SGM/blob/568e7b75a163e5737e349d495e5cf7e06c6333f5/Proyecto%20SDV-SDI_SGM/experimental_design/MQR_STEREO_EXPERIMENTAL_0_7_2_ESPECIFICACION_TECNICA.md). |
| Especificación auditada 0.7.1 | Adjunto descrito en la fila histórica de 0.7.2; SHA-256 `2b3dd8b583372e2ff1597c1f30b39ac0157de0eaf583f95b3fd9206176561322`. | Antecedente documental; sus decisiones no se confunden con código implementado. |
| Auditoría Arena 0.7 | Commit `a51505b848227412753b8ed56b07e3d1b303eb66`; `MQR_STEREO_EXPERIMENTAL_0_7_AUDITORIA_INDEPENDIENTE.md`; SHA-256 `6361eacd886217c5c9a8cccf4182b629723fda2d5f5e2b1be40f002b26ade97d`. | Hallazgos Arena H01–H11. [Informe](MQR_STEREO_EXPERIMENTAL_0_7_AUDITORIA_INDEPENDIENTE.md). |
| Cierre Arena 0.7.1 | Commit `646736d31d3dd08414dd5c34dab9201fc8de28c8`; `MQR_STEREO_EXPERIMENTAL_0_7_1_AUDITORIA_CIERRE_INDEPENDIENTE.md`; SHA-256 `8181c1002015a7a6c001ef8b884ec718fcd07e61692c543d4e616cf344aaa4ef`. | Evaluación de cierre de Arena 0.7 y asuntos aún abiertos en el adjunto 0.7.1. [Informe](MQR_STEREO_EXPERIMENTAL_0_7_1_AUDITORIA_CIERRE_INDEPENDIENTE.md). |
| CodeRabbit 0.7 | Repositorio independiente `arielwilliam1986-source/SDV-SDI_SGM_CODERABBIT_LAB`, commit `290f36dd9ff48c0856fe13577ee4bcf9fced22f4`, `diseno_mqr_stereo/AUDITORIA_MQR_STEREO_0_7.md`. SHA-256 recalculado localmente sobre el contenido obtenido desde GitHub Contents API: `5b294f9a364b8ce5c92b703082af70556495efed24ceb3f4d637aaa912d2dba6` (30 481 bytes). | Hallazgos CodeRabbit H01–H11. [Informe fijado por commit](https://github.com/arielwilliam1986-source/SDV-SDI_SGM_CODERABBIT_LAB/blob/290f36dd9ff48c0856fe13577ee4bcf9fced22f4/diseno_mqr_stereo/AUDITORIA_MQR_STEREO_0_7.md). |
| CodeRabbit 0.7.1 | Repositorio independiente `arielwilliam1986-source/SDV-SDI_SGM_CODERABBIT_LAB`, commit `b9cd4dc0e29ff779ae547d558766aaa8b6bdd76a`, `diseno_mqr_stereo/AUDITORIA_MQR_STEREO_0_7_1.md`. SHA-256 recalculado localmente sobre el contenido obtenido desde GitHub Contents API: `f58adfaca59dd92eb22f9aae0beb7b507da6eac8729d3b4c7e6504d821845db2` (16 966 bytes). | Tabla de cierre de los once hallazgos CodeRabbit 0.7, cotejo con Arena 0.7 y precisiones adicionales. [Informe fijado por commit](https://github.com/arielwilliam1986-source/SDV-SDI_SGM_CODERABBIT_LAB/blob/b9cd4dc0e29ff779ae547d558766aaa8b6bdd76a/diseno_mqr_stereo/AUDITORIA_MQR_STEREO_0_7_1.md). |

Los dos informes CodeRabbit se recuperaron del **repositorio CodeRabbit indicado en la fila**, no del repositorio oficial. Se verificaron los commits, la ruta de cada archivo y sus contenidos; los SHA-256 indicados se calcularon sobre los bytes descargados en esta revisión. No se afirma haber recalculado otros SHA salvo donde se identifica expresamente.

### 1.1 Etiquetas de evidencia, estado y decisión

Las etiquetas se aplican a las afirmaciones técnicas relevantes de este documento:

- `HECHO COMPROBADO`: dato respaldado por el artefacto, commit, hash o fórmula histórica identificados; no implica que el algoritmo esté ejecutado.
- `PROPUESTA`: contrato o salvaguarda documental propuesta para una ejecución futura; no es código ni decisión ya adjudicada.
- `HIPÓTESIS`: supuesto que requiere comprobación independiente; no se usa como evidencia.
- `RIESGO`: modo de fallo o daño posible que la especificación busca hacer visible.
- `NO VERIFICADO`: declaración, resultado o propiedad que no se ha cotejado con evidencia suficiente.
- `OWNER_DECISION_REQUIRED`: elección reservada expresamente al propietario; no se resuelve por inferencia en esta revisión.

En la matriz H072, `RESOLVED`, `PARTIALLY_RESOLVED` y `OWNER_DECISION_REQUIRED` califican la cobertura documental, no el software. `UNKNOWN`, `NOT_VERIFIED`, `NOT_EXECUTED` y `NOT_APPLICABLE` son estados diferentes; ninguno equivale a `PASS`.

Aplicación en esta revisión: `HECHO COMPROBADO` — identidad/hash del baseline y del documento 0.7.2 citados en §1; `PROPUESTA` — recomendar `INTEGRITY_CHECK_ONLY` para activos mono; `HIPÓTESIS` — ninguna hipótesis de orientación se acepta como evidencia; `RIESGO` — duplicar mono puede fingir independencia; `NO VERIFICADO` — orientación L/R, resultados SNR y validación funcional; `OWNER_DECISION_REQUIRED` — política definitiva de admisión mono y autoridad de evidencia.

## 2. Objetivo, alcance y geometría

**`PER_CHANNEL_ONLY` es el invariante de MQR Stereo 0.7.3.** Toda estimación temporal, magnitud, potencia, máscara individual, consenso, producto complejo, reconstrucción y métrica estéreo se calcula de forma independiente para `L` y `R`, usando únicamente los datos observados y declarados para ese canal. `Mv[p,L,…]` y `Mv[p,R,…]` son decisiones distintas. Queda prohibido compartir una máscara mono entre L/R, transmitirla por broadcasting, sustituir el cálculo por downmix o usar datos/ponderaciones del otro canal. La misma regla se aplica a cada pareja `p` y a los roles Vocal (`V`) e Instrumental (`I`).

Las formas siguientes son lógicas: no exigen materializar simultáneamente todos los tensores. En una etapa de cálculo estéreo, `C=2` y cada columna se procesa separadamente. Si su atribución L/R no está verificada, se conservan como `column_0`/`column_1`, sin renombrarlas ni certificarlas; el modo de admisión de un activo mono sigue pendiente en §2.2, pero nunca lo convierte en dos canales.

| Dato | Forma lógica |
|---|---|
| Mix | `Mix: [N_mix, C_mix]` |
| Guía vocal de pareja p | `G[p,V]: [N[p,V], C[p,V]]` |
| Guía instrumental de pareja p | `G[p,I]: [N[p,I], C[p,I]]` |
| Magnitudes proyectadas a la rejilla del Mix | `V[p,c,f,k]`, `I[p,c,f,k]`, con `c∈{L,R}`, `k` en `K_mix` y cobertura D1 conservada |
| Máscara vocal individual | `Mv[p,c,f,k]` |
| Máscaras vocal e instrumental consensuadas | `Mv_consensus[c,f,k]`, `Mi_consensus[c,f,k]` |
| Espectros de salida | `SDV_STFT[c,f,k]`, `SDI_STFT[c,f,k]` |

`p` identifica parejas; `c` canales; `r∈{V,I}` roles; `f` bins; `k` frames. Cada activo conserva su longitud propia. No se fuerza padding de señales completas para igualar longitudes; solo los datos transformados se proyectan a la rejilla del Mix. El conjunto P se fija antes del cálculo y es el mismo para L/R. Ninguna muestra, magnitud, máscara o peso de R puede calcular valores de L, ni viceversa.

Quedan fuera de alcance: cambios al baseline, EVO, v3, `main`, motores/código, arquitectura, fórmulas históricas, otros perfiles de potencia/epsilon, consensos, STFT/ISTFT, FFT/hop, chunking, halo, suavizado activado, compensación de escala, downmix, duplicación mono, corrección automática de alineación, ganancia, inversión de polaridad, resampling o cambio de formato.

### 2.1 Política histórica de formatos, sin ampliar ni igualar listas

| Activo | Hecho comprobado en el baseline | Regla documental |
|---|---|---|
| Mix | WAV; frecuencia exacta 44 100 Hz; 1–2 canales; mono produce advertencia; subtipos aceptados `PCM_16`, `PCM_24`, `PCM_32`, `FLOAT`. | Aplicar la lista propia del Mix. La admisión de Mix mono a un flujo estéreo no queda decidida por la whitelist histórica. |
| Guías V/I | WAV o FLAC; frecuencia exacta 44 100 Hz; 1–2 canales; mono permitido con advertencia histórica; el validador no impone la whitelist de subtipos del Mix. | No heredar a guías la whitelist del Mix por inferencia. No remuestrear ni convertir silenciosamente. |

La aceptación histórica de uno o dos canales es un hecho de lectura estática, **no** una política aprobada para la variante estéreo. En modo de cálculo estéreo, cada activo requerido debe aportar dos columnas observables; el tratamiento de los activos mono fuera de ese modo se mantiene `OWNER_DECISION_REQUIRED` en §2.2. No se fuerza el segundo canal.

### 2.2 Mono: controles de integridad, límites de evidencia y decisión pendiente (H072-02)

**`HECHO COMPROBADO` (límite lógico):** un archivo mono puede someterse a controles de su propio archivo: lectura/decodificación, frecuencia, cantidad de canales, longitud, formato/subtipo cuando corresponda, finitud de muestras, SHA-256 declarado frente a observado y cotejo con los campos del manifiesto. Un hash coincidente identifica los bytes cotejados. La cabecera de un canal y esos controles no demuestran que existan datos L y R independientes, no acreditan orientación estéreo y no demuestran cómo habría sonado un segundo canal.

**`RIESGO`:** duplicar la columna mono para simular `[L,R]` fabrica dos canales idénticos y puede crear una falsa apariencia de identidad, correlación o independencia. Un downmix reduce información de canales y puede ocultar diferencias o cancelaciones. Ninguna de esas operaciones satisface `PER_CHANNEL_ONLY`; en 0.7.3 no se permiten como sustituto.

Políticas posibles, todavía sin seleccionar:

| Política | Efecto | Límite |
|---|---|---|
| A — `REJECT_MONO` | Rechazar cualquier manifiesto con un activo mono antes de admitir una corrida MQR. | Máxima simplicidad para la puerta de entrada; no añade evidencia L/R ni autoriza duplicación. |
| B — `INTEGRITY_CHECK_ONLY` (propuesta técnica) | Permitir verificar hash, cabecera, longitud y demás integridad propia del activo mono, y reportar explícitamente `MONO_NOT_STEREO`; impedir alineación MQR, STFT de separación, máscaras, consenso, reconstrucción y certificación estéreo con ese activo. | Aporta trazabilidad sin atribuirle un canal inexistente; no permite una salida estéreo MQR. |

`PROPUESTA`: preferir la política B para poder conservar evidencia de integridad sin confundirla con prueba estéreo. **La elección y el alcance final de admisión siguen `OWNER_DECISION_REQUIRED`; no se declara seleccionada ninguna política.** Una futura exploración mono tendría que tener un contrato mono independiente, fuera del cálculo de máscaras MQR estéreo descrito aquí.

Los modos documentales no se confunden:

- `INTEGRITY_CHECK_ONLY`: cotejo de manifiesto, bytes, hash, cabeceras y, cuando se solicita un control completo, lectura para verificar finitud de muestras; admite comprobar un activo mono sin inferir L/R. No ejecuta alineación de contenido, STFT/ISTFT, máscaras, síntesis ni métricas de separación.
- `EXPLORATORY_ONLY`: única clase de modo de procesamiento contemplada en esta revisión; requiere autorización explícita y alcance registrado. Para cualquier operación MQR estéreo conserva `PER_CHANNEL_ONLY`; un activo mono no entra en ella. Todo resultado es no certificable.
- `STEREO_CERTIFICATION`: modo futuro, no habilitado ni ejecutado en 0.7.3. Requeriría, como mínimo, política de mono adjudicada, activos estéreo admisibles, correspondencia L/R acreditada contra hashes, manifiesto/contrato verificados, ausencia de estados bloqueantes, tolerancias aprobadas y ejecución/revisión de las pruebas históricas aplicables. La lista es requisito pendiente, no afirmación de que se haya satisfecho.

## 3. Manifiesto: contrato y cotejo con los archivos reales

El manifiesto es una declaración de entrada; no es evidencia de que sus declaraciones sean verdaderas. Una validación futura compara cada declaración con los bytes, cabeceras y referencias realmente cotejados, antes de cualquier cálculo. Esta especificación no implementa ni ejecuta dicho validador.

### 3.1 Esquema requerido 0.7.3

| Campo | Tipo y condición documental |
|---|---|
| `manifest_id` | Identificador opaco, no vacío y único para la instancia inmutable del manifiesto. Debe asignarse en la corrida real; esta especificación no inventa uno. |
| `manifest_version` | Cadena exacta `0.7.3`, versión del formato de manifiesto definido aquí. Otra versión se rechaza; no se reinterpreta con reglas anteriores. |
| `contract_version` | Cadena exacta `0.7.3`, contrato técnico aplicado. Debe registrarse también en el informe de corrida. |
| `run_id` | Cadena no vacía, única dentro del conjunto de resultados. |
| `engine_name`, `engine_version` | Identidad y versión efectivamente observadas/declaradas del motor; no se sustituyen por la versión del baseline ni implican implementación. |
| `baseline_sha256` | 64 caracteres hexadecimales; para esta referencia debe coincidir exactamente con `5990ebe41177b62c57290a7b95a4a0408774878a7217341c40ab87d53737a479`. |
| `mix` y cada activo de `pairs[]` | `asset_id`, ruta, SHA-256 declarado, `sample_rate`, `channels`, `frames`, `format`, `subtype`, `channel_order_declared`, referencia/procedencia y estado de cotejo. Las parejas contienen exactamente un rol `vocal` y uno `instrumental`; `pair_id` no vacío y único. |
| `asset_id` | Identificador no vacío y único dentro del manifiesto. El vínculo de trazabilidad es `(manifest_id, asset_id, sha256_declared, sha256_observed)`; el hash observado se calcula sobre los bytes efectivamente leídos, no se presume. |
| `source_ref` | Obligatorio, no nulo y no vacío en un manifiesto completo. Debe resolver a un registro de procedencia estable que vincule el activo exacto (hash) y sus declaraciones relevantes. Un nombre de archivo, ruta, etiqueta libre o texto no resoluble es referencia débil y no satisface el requisito. No se crea ni se atribuye aquí ningún registro. |
| `source_ref_sha256` | SHA-256 declarado del registro de procedencia referenciado, 64 hexadecimales; el cotejador registra además el hash observado. Nulo, ausente, no resoluble o discrepante produce `PROVENANCE_INCOMPLETE`/`NOT_VERIFIED`, no un reemplazo por el nombre del archivo. |
| `channel_order_declared` | Para dos canales, declaración explícita en orden de columnas (`["L","R"]` o `["R","L"]`); si no se conoce, `null` y estado `UNKNOWN`. Para mono, `["UNASSIGNED"]`. La declaración no prueba por sí misma la orientación real y no se infiere del nombre de archivo. |
| `orientation_evidence_ref` | Referencia explícita a evidencia de orientación, o `null` si no se presentó. Debe estar vinculada al `asset_id` y al SHA-256 exacto. No se fabrican emisor, atestación, fecha ni contenido. |
| `orientation_verification_state` | `DECLARED`, `NOT_VERIFIED`, `VERIFIED`, `DISCREPANT` o `UNKNOWN`. Solo un cotejo documentado puede producir `VERIFIED`; el valor declarado no lo produce automáticamente. |
| `config` | Parámetros explícitos del perfil: `n_fft=4096`, `hop_length=1024`, `window="hann"`, `window_periodic=true`, `center=true`, `power=2.0`, `epsilon=1e-9`, `chunk_frames=256`, `smoothing=false`, `scale_compensation="none"`, `resampling=false`, `downmix=false`, `halo=false`; `consensus_method` exactamente uno de `weighted_mean`, `median`, `confidence_weighted_mean`. |
| `alignment_policy` | Estimador por canal, convención de signo, parámetros históricos de §6, modo `no_correction`, estados y códigos de causa de este documento. No autoriza desplazar muestras. |
| `numeric_runtime` | En una corrida procesada: formato/precisión numérica, modo de redondeo, runtime y backend/versión FFT efectivamente usados. No se inventan valores; si no pueden verificarse, registrar `NOT_VERIFIED` y no afirmar reproducibilidad entre entornos. |
| `run_mode` | Exactamente `INTEGRITY_CHECK_ONLY` o `EXPLORATORY_ONLY`. `STEREO_CERTIFICATION` no es un modo ejecutable en 0.7.3; cualquier otro valor se rechaza. |
| `authorization` | Obligatoria para `EXPLORATORY_ONLY`; debe identificar alcance y autoridad y señalar `non_certifiable=true`. Solo se registra una referencia realmente suministrada; no se inventan IDs ni atestaciones. |

Las dimensiones y campos de activo se cotejan contra el rol y las reglas históricas de §2.1. `sample_rate`, `channels` y `frames` son enteros; hash y versión son cadenas con forma validada; `frames` debe ser positivo para una entrada de procesamiento. Los parámetros son tipados, explícitos y no se rellenan con defaults silenciosos. `P` debe estar entre 1 y 16; no se permiten parejas/roles duplicados, campos obligatorios ausentes, enums desconocidos ni rutas sustituidas por otros archivos.

`source_ref` no puede ser `null` ni un mero alias descriptivo para presentar procedencia como verificada. Para un control limitado de integridad puede informarse el hash/cabecera aun cuando una referencia esté incompleta, pero el resultado debe indicar esa limitación y no puede producir una atribución verificada ni elegibilidad de certificación. La autoridad o tipo de evidencia suficiente para orientación L/R sigue `OWNER_DECISION_REQUIRED` en §13.

### 3.2 Cotejo determinista: declaración, bytes, procedencia y evidencia

1. Validar primero estructura, tipos, versiones exactas, `manifest_id`, IDs únicos, cardinalidad, roles, config y modo. Una discrepancia de esquema/config se rechaza sin aplicar un default ni reinterpretar el valor.
2. Resolver cada ruta declarada sin sustituirla por otro archivo. Leer los bytes para calcular SHA-256 observado y la cabecera para obtener frecuencia, canales, frames, formato y subtipo observados. Para un control completo, revisar también las muestras decodificadas por finitud. Una lectura o decodificación fallida se registra como `READ_ERROR`.
3. Comparar cada valor declarado con su valor observado y aplicar la regla del rol. Archivo ausente/ilegible, hash/cabecera discrepante, `N=0`, frecuencia/formato/subtipo no permitido o baseline distinto: `INTEGRITY_ERROR`/rechazo del procesamiento. No se corrige el manifiesto automáticamente.
4. Resolver `source_ref`, calcular el hash observado del registro de procedencia y cotejarlo con `source_ref_sha256`. La referencia debe apuntar al mismo `asset_id` y SHA declarado/observado. Nulo, débil, no disponible o discordante: `PROVENANCE_INCOMPLETE` y `NO_VERIFIED_PROVENANCE`; no se convierte en evidencia por estar en el manifiesto.
5. Registrar por separado (a) lo que el manifiesto declara, (b) qué evidencia se presentó, (c) qué contenido y hash se comprobaron, y (d) qué sigue sin verificarse. Un hash válido prueba identidad de bytes cotejados, no orientación L/R. Una evidencia no inspeccionada queda `NOT_VERIFIED`.
6. Solo después de integridad válida, evaluar orientación. Una discrepancia de orientación se registra como `DISCREPANT`; una declaración sin prueba suficiente permanece `DECLARED`/`UNKNOWN`. No se reordena automáticamente, no se asigna orientación por el nombre ni por la cabecera.
7. El informe futuro vincula cada resultado con `manifest_id`, `manifest_version`, `contract_version`, `run_id`, `asset_id`, ruta observada, hash declarado y observado, `source_ref` y su hash declarado/observado, declaración de canal, evidencia revisada, estado de verificación, parámetros efectivos y estado de corrida.

Se distinguen ejes no intercambiables:

| Eje | Estados representativos | Efecto |
|---|---|---|
| Integridad del activo | `PASS`, `INTEGRITY_ERROR`, `READ_ERROR` | Solo integridad válida permite la etapa siguiente; un fallo bloquea el procesamiento del activo. |
| Procedencia | `VERIFIED`, `PROVENANCE_INCOMPLETE`, `NOT_VERIFIED`, `DISCREPANT` | Vincula o no una referencia con el hash exacto; no equivale a orientación. |
| Orientación L/R | `DECLARED`, `VERIFIED`, `UNKNOWN`, `DISCREPANT` | No se deduce de cantidad de canales, nombre, ruta o hash. `UNKNOWN`/`DISCREPANT` bloquean certificación por defecto. |
| Alineación temporal | `ALIGNED`, `WARNING`, `MISALIGNED`, `UNKNOWN`, `ERROR` y código de causa | Se calcula por `pareja × rol × canal`; no reemplaza los otros ejes. |

### 3.3 Orden de columnas y límites de atribución

Para dos canales, el manifiesto registra en qué orden aparecen las columnas y qué evidencia vincula esos índices con L/R. La verificación debe referirse al mismo activo y hash. Si no hay mapeo verificable, se conservan `column_0`/`column_1` como observaciones no atribuidas; no se etiquetan como L/R para certificar. Para mono se registra una columna `UNASSIGNED`, sin asignación automática a L o R. El nombre del archivo, orden de archivos, cabecera de dos canales y declaración del propio manifiesto no demuestran orientación efectiva.

## 4. Máscaras, cobertura, consenso y guardas numéricas

### 4.1 Fórmula histórica fijada y cobertura D1

Para cada pareja `p`, canal `c`, bin `f` y frame cubierto `k`, se conserva exactamente la fórmula histórica:

`Mv[p,c,f,k] = V[p,c,f,k]^power / (V[p,c,f,k]^power + I[p,c,f,k]^power + epsilon)`

`Mi[p,c,f,k] = 1 - Mv[p,c,f,k]`

En esta revisión los únicos valores contractuales son `power=2.0` y `epsilon=1e-9`. La validación del manifiesto exige que los valores numéricos tipados, al parsearse a la precisión del perfil (`float64`), sean exactamente iguales a esos valores; no se usa `isclose`, tolerancia, coerción de texto, valor de reserva ni reinterpretación. La representación canónica de manifiesto es `2.0` y `1e-9`. Valor ausente, no numérico, booleano, nulo, no finito o distinto se rechaza como `CONFIG_ERROR`. Un perfil alternativo requiere aprobación expresa y otra revisión; no se habilita por esta especificación.

Para cada activo no vacío, `pad=floor(n_fft/2)` y `K(N)=1+floor((pad+N-1)/hop_length)`. Para cada pareja: `K_pair=min(K(N[p,V]),K(N[p,I]))`; la salida conserva `K_mix=K(N_mix)`. Si `0≤k<K_pair`, se calcula la máscara normal, incluso con padding parcial de ventana. Si `K_pair≤k<K_mix`, se fija `Mv=0.5` y `Mi=0.5`; la pareja permanece en P y participa en estadísticas/consensos. Guías largas no amplían la rejilla. En cobertura, `V=I=0` da el resultado histórico `Mv=0`, `Mi=1`; no se confunde con la neutralización D1 fuera de cobertura.

### 4.2 Consenso por canal y complemento

Se conservan los tres métodos históricos, sin ganador declarado y separados por canal/bin: `weighted_mean: Mv_consensus=(1/P)Σ_p Mv[p]`; `median: median_p(Mv[p])`; `confidence_weighted_mean: Σ_p w_p Mv[p]`. En el método ponderado, para `P≥2`, `c_k=1-mean_{j≠k}(|Mv_k-Mv_j|)`, `w_k=max(c_k,floor)^beta/Σ_j(max(c_j,floor)^beta)`, con `beta=1.0`, `floor=1e-6`; sumas y normalización por bin y canal. El desacuerdo histórico es `std(Mv, axis=P, ddof=0)`; la confianza diagnóstica es `clip(1-2*disagreement,0,1)` y no se confunde con pesos ni calidad perceptual.

Primero se calcula `Mv_consensus[c]` con el método declarado; luego, obligatoriamente, `Mi_consensus[c]=1-Mv_consensus[c]`. No se calcula un segundo consenso instrumental independiente. Para `P=1`, los tres métodos conservan la máscara individual; desacuerdo y confianza empírica entre parejas son `NOT_APPLICABLE`, no evidencia de consenso. `P=0` y `P>16` se rechazan. El conjunto P se congela antes del cálculo, es idéntico para L/R y no se reduce por D1.

### 4.3 Guardas numéricas de las máscaras

Las guardas validan; no alteran la fórmula, no hacen clamping, no sustituyen por cero/neutralidad ni convierten `NaN`/`Inf` en valores finitos. Se verifican entradas e intermedios antes y después de cada operación con `float64`/`complex128`. Cualquier no finito, overflow o denominador inválido produce `ERROR` localizado y detiene el cálculo afectado.

| Etapa | Comprobación obligatoria |
|---|---|
| Entradas transformadas/parámetros | `V,I` finitos y no negativos; `power=2.0`, `epsilon=1e-9` válidos y exactos; descartar `NaN`, `+Inf`, `-Inf` antes de calcular. |
| Potencias | Validar operandos y cada `V**2.0`, `I**2.0` inmediatamente; overflow o resultado no finito es error aunque una operación posterior pareciera finita. Registrar subdesbordamiento si el entorno lo expone. |
| Suma/denominador | Validar términos, sumas parciales y `D=V**2+I**2+epsilon`; `D` debe ser finito y estrictamente positivo. No admitir un cociente finito derivado de una suma desbordada. |
| División/máscara | Dividir solo con numerador finito y `D` positivo finito; validar el resultado y exigir que pertenezca a `[0,1]`. No recortarlo para sanar un fallo. |
| Consensos/pesos | Validar elementos, diferencias, absolutos, productos, potencias, acumuladores, denominadores y resultados; suma de pesos finita y positiva. Para desviación/confianza, comprobar cuadrados y acumulaciones antes de cualquier `clip`; `clip` no sanea `NaN`/`Inf`. |
| Complemento | Exigir `Mv_consensus` finita en `[0,1]` antes de `1-Mv`; comprobar `Mi_consensus` finita en `[0,1]` después. Criterio histórico T8 se conserva sin reinterpretarlo. |
| Exportación de máscara | Antes/después de conversión a `float32`, verificar finitud/rango y lectura del mapa; registrar conversión. El mapa persistido no sustituye la máscara `float64` usada por OLA. |

### 4.4 Aplicación al espectro complejo y fase

Por canal, `SDV_STFT[c]=X[c]*Mv_consensus[c]` y `SDI_STFT[c]=X[c]*Mi_consensus[c]`, usando el espectro complejo del **mismo** canal. La afirmación histórica de conservación de fase es estrictamente: `arg(X*M)=arg(X)` solo si `X[c,f,k]≠0` y la máscara real aplicada `M[c,f,k]>0`. Si X o M es cero, la fase de salida no está definida. No se infiere IPD, coherencia intercanal, espacialidad perceptual ni calidad tras OLA/WAV.

Estas son reglas documentales futuras; no acreditan que un motor actual las cumpla ni que se hayan probado casos extremos.

## 5. Configuración inicial STFT/OLA, precisión y salvaguardas de extremo a extremo

El perfil inicial es una sola combinación; toda corrida futura registra valores efectivos. No se infiere COLA universal ni se amplían opciones por su presencia en código histórico.

| Parámetro/constante | Valor fijado en esta especificación | Límite |
|---|---|---|
| `REQUIRED_SAMPLE_RATE` | `44100` Hz, exacta, sin resampling | Requerida para Mix y guías. |
| `n_fft`, `hop_length` | `4096`, `1024` | `window="hann"`, periódica, centrada, padding `n_fft//2`. |
| `POWER_DEFAULT`, `EPSILON_DEFAULT` | `2.0`, `1e-9` | Valores exactos obligatorios; §§3.1 y 4.1. |
| `NEUTRAL_MASK_VALUE` | `0.5` | Solo fuera de cobertura D1. |
| `SMOOTHING_DEFAULT`, `SMOOTHING_KERNEL` | `False`, `(3,3)` | Suavizado desactivado; activar/modificar requiere aprobación. |
| `MASK_SAVE_DTYPE`, `MASK_PRECISION` | `float32`, `float64` | La máscara `float64` en memoria alimenta OLA; persistencia float32 es posterior. |
| `SOURCE_PRECISION` | `float64` | Lectura/cálculo de muestras. Espectro complejo de referencia `complex128`. |
| `ALIGNED_TOL_SAMPLES`, `MISALIGNED_TOL_MS` | `1`, `10.0` | Clases históricas de §6.1; no se reajustan aquí. |
| `GUIDE_SCALE_COMPENSATION` | `none` | Sin compensación automática de escala. |
| `OUTPUT_SUBTYPE` | `FLOAT` | WAV; verificar cabecera, canales, mapping, longitud y lectura posterior. |
| `chunk_frames`, halo | `256`, sin halo | Conservar el chunking histórico/configurado; no introducir halo. |
| OLA | Por canal; longitud emitida `N_mix`; normalización por suma de ventanas al cuadrado donde corresponda | Verificar cada denominador; no se declara COLA universal. |

Los mapas `float32` son artefactos persistidos, no la fuente numérica del OLA de referencia. La máscara en memoria (`float64`) se usa para el producto complejo y la síntesis; conversión/exportación posterior se registra. No se introduce interpolación de máscaras, dither, limitación ni redondeo correctivo.

### 5.1 Criterios históricos T8 conservados

Se preservan, sin recalcular ni declarar satisfechos, los criterios del plan 0.3: error de complementariedad preguardado `≤1e-12`; diferencia asociada al mapa float32 `≤1e-7`; error OLA `≤1e-12`; WAV contrastado con la cuantización float32 esperada y errores informados por L/R. Son criterios futuros de T8 únicamente. No se extienden como tolerancias generales a otros pasos. `T8=NOT_EXECUTED`; no hay `PASS` ni tolerancias nuevas fijadas por esta revisión.

### 5.2 Salvaguardas etapa por etapa, interrupción y validez de salidas (H072-05)

`PROPUESTA` de cierre seguro: un valor no finito, overflow, denominador inválido o subdesbordamiento observado detiene la etapa afectada y bloquea la promoción de la corrida. No se sanea ni se continúa con ceros, clamping, epsilon extra, neutralidad u omisión de muestras. El informe debe identificar `manifest_id`/`run_id`, `asset_id` y hash, pareja/rol/canal, etapa, operación, índice (muestra/frame/bin), tipo de fallo y artefactos parciales. El primer fallo se determina por el orden de ejecución declarado; una pareja/canal fallido invalida la salida estéreo completa.

| Etapa | Comprobaciones antes/después | Acción y diagnóstico ante fallo |
|---|---|---|
| Mix y cada guía, al abrir/decodificar | Cotejar hash/cabecera; frecuencia, canales, frames y rol; revisar muestras decodificadas por `NaN`, `+Inf`, `-Inf`; comprobar finitud de bloques y del valor leído. | `INTEGRITY_ERROR`, `READ_ERROR` o `NONFINITE_INPUT`, con activo/hash/canal/frame. Detener antes de STFT; nunca sustituir ni enmascarar muestras. |
| Ventana y plan de frames | Verificar tamaño, índices, coeficientes y pesos de ventana finitos; comprobar cada frame/corte, padding y mapping de canal; observar overflow/underflow en su generación/aplicación. | `WINDOW_OR_FRAME_ERROR`; no corregir geometrías ni rellenar salida con valores inventados. |
| STFT compleja | Comprobar finitud de entradas de cada frame, ventana multiplicada, componentes real/imaginaria de cada resultado complejo y buffers/acumuladores de FFT. | `NONFINITE_STFT`/`OVERFLOW`/`UNDERFLOW_OBSERVED` con canal/frame/bin. Interrumpir antes de magnitud/máscara. |
| Magnitudes y potencias | Magnitud finita/no negativa; comprobar operaciones de módulo y `V**2`, `I**2` antes/después; registrar subdesbordamiento observable. | `NONFINITE_MAGNITUDE`, `OVERFLOW` o `UNDERFLOW_OBSERVED`; no reemplazar por cero ni por `epsilon`. |
| Denominador y máscara | Comprobar términos, sumas parciales, `D`, división y salida dentro de `[0,1]`; `D` finito y `>0`. | `INVALID_DENOMINATOR`/`NONFINITE_MASK`; no continuar con máscara neutral ni recortada. |
| Consenso y productos complejos | Validar cada entrada, peso, producto, suma parcial, `Mv_consensus`, complemento y componentes de `X*M` para ambos roles y L/R. | Detener el cálculo estéreo; el consenso/producto parcial no puede exportarse como resultado válido. |
| Acumuladores OLA | Antes y después de cada producto ventana×frame y de cada actualización del acumulador, validar operandos, acumulador parcial y resultado finitos; vigilar overflow/underflow. | `OLA_ACCUMULATOR_ERROR`; conservar diagnóstico, no emitir el canal como completo. |
| Ventanas y denominadores OLA | Comprobar cada término `window²`, acumulación del denominador por muestra y denominador final. Debe ser finito y estrictamente positivo en toda muestra que se normaliza; cero, negativo, `NaN` o infinito es inválido. | `OLA_DENOMINATOR_ERROR`; no dividir, no sustituir por uno ni saltar la muestra. No se establece umbral para denominadores positivos pequeños. |
| Reconstrucción/normalización | Comprobar numerador y divisor antes de dividir, muestras reconstruidas después, longitud exacta `N_mix`, y correspondencia L/R. | `RECONSTRUCTION_ERROR`; detener y marcar salida incompleta. Sin recorte, alineación automática o padding correctivo. |
| Escritura y archivos de salida | Escribir WAV `FLOAT` en ubicación temporal/no final; comprobar errores de escritura/cierre, volver a abrir, cotejar frecuencia/canales/frames/subtipo/mapping, leer y validar muestras finitas, calcular hash observado. | Cualquier discrepancia deja estado `ABORTED`/`INVALID`, artefacto parcial no promovible; no se emite manifiesto de salida que lo presente como válido ni se certifica. |

**Subdesbordamiento y tolerancias:** si el runtime expone una bandera de underflow, registrar etapa/índice y aplicar el bloqueo conservador propuesto; si no puede observarse, declarar `UNDERFLOW_DETECTION_NOT_VERIFIED`, no afirmar ausencia ni promover ese resultado como válido/certificable. La aceptación de subdesbordamientos, el umbral para denominadores positivos pequeños y cualquier tolerancia nueva de magnitud, reconstrucción o lectura WAV siguen `OWNER_DECISION_REQUIRED` y `NOT_DEFINED`. No se inventan umbrales. Solo se mantienen los cuatro criterios históricos T8 de §5.1 en su ámbito original. El comportamiento de guardas/cleanup/salidas no se ha ejecutado ni validado.

## 6. Alineación por canal, UNKNOWN determinista y admisión

### 6.1 Estimador por canal y clasificación histórica preservada

La referencia temporal es el Mix. Se diagnostica cada combinación `pareja p × rol V/I × canal L/R` independientemente bajo `PER_CHANNEL_ONLY`; no hay downmix decisorio, promedio entre canales, desplazamiento de muestras ni corrección automática. Una señal mono no se convierte en L/R ni entra en la alineación estéreo MQR.

Se preserva la configuración histórica: envolvente RMS móvil de 50 ms (`int(0.05×44100)` muestras), decimación gruesa por media de bloques de factor 8, búsqueda gruesa ±30 s, NCC local por solape, refinamiento Pearson en ±`max(12, 8+2)=12` muestras alrededor del lag grueso y un solape refinable de al menos 4096 muestras. Convención: `mix[t] ≈ guide[t-offset]`; offset positivo significa contenido de la guía después en el Mix. El lag grueso no refinado es diagnóstico y nunca se usa como offset final.

Tras una estimación refinada válida, se conserva interpolación parabólica histórica cuando el máximo está dentro del rango y sus dos vecinos son evaluables: `denom=y0-2*y1+y2`; si `abs(denom)>1e-12`, `frac=0.5*(y0-y2)/denom` limitado a `[-1,1]`; de lo contrario `frac=0`. Si falta un vecino evaluable, se usa `frac=0`. El umbral `1e-12` y el clamp son parte de la regla histórica de interpolación, no un umbral nuevo de confianza.

`sub` es el offset refinado sin redondear; `offset_samples=int(round(sub))`, conservando el redondeo de Python a entero par en empates; milisegundos se calculan desde `sub`. A 44 100 Hz la clase histórica usa el entero redondeado: `ALIGNED` si `|offset_samples|≤1`; `WARNING` si `2≤|offset_samples|≤441`; `MISALIGNED` si `|offset_samples|≥442` (10 ms = 441 muestras). Esta revisión preserva estas fronteras. No introduce un umbral mínimo de NCC/prominencia ni cambia la señal.

### 6.2 Procedimiento reproducible para `UNKNOWN` frente a `MISALIGNED`/`ERROR` (H072-04)

El procedimiento se ejecuta en orden fijo y conserva por separado los candidatos evaluables, los no evaluables y el motivo. Un candidato no evaluable nunca se convierte en correlación cero ni en máximo artificial. Solo una estimación refinada con máximo positivo único puede alimentar la clasificación histórica de §6.1. Para reproducibilidad se registran el motor/runtime, precisión `float64`, redondeo y backend/versión FFT efectivos; la igualdad de resultados se atribuye al mismo perfil registrado, no se presume entre backends/versiones distintos. Si ese perfil falta, la reproducibilidad queda `NOT_VERIFIED` y no es evidencia de certificación.

**Búsqueda gruesa sobre envolventes.** Sean `A=len(env_mix)`, `B=len(env_guide)`, `decim=8`. El conjunto entero de retardos candidatos es `k∈[-Kmax,+Kmax]`, con `Kmax=min(int(30.0×44100/8), min(A,B)-1)`. Para cada `k`:

- `lo_mix=max(0,k)`, `hi_mix=min(A,B+k)`; `lo_guide=max(0,-k)`, `hi_guide=min(B,A-k)`; el soporte es `max(0, hi_mix-lo_mix)`. El mínimo histórico es `min_overlap=max(64,int(0.5×min(A,B)))`.
- Si el soporte es menor que `min_overlap`, el candidato es `NOT_EVALUABLE/INSUFFICIENT_OVERLAP` y no participa en el máximo.
- En otro caso, obtener `Ea=Σ env_mix²`, `Eb=Σ env_guide²` sobre sus solapes y `corr=Σ(env_mix×env_guide)` (equivalente a la correlación FFT histórica), `NCC=corr/sqrt(Ea×Eb)`. `Ea` y `Eb` deben ser positivas y el denominador finito/positivo. Energía exactamente nula o denominador no positivo por señal constante/silenciosa produce `NOT_EVALUABLE/INSUFFICIENT_SIGNAL`; si el cero proviene de underflow observado, es `ERROR/UNDERFLOW_OBSERVED`, no una señal silenciosa. No se corrige la señal ni se reemplaza el denominador.
- Cualquier entrada o intermedio `NaN`, `+Inf`, `-Inf`, overflow o excepción aritmética es `ERROR/NONFINITE_INTERMEDIATE` o `ERROR/CALCULATION_EXCEPTION`; no se descarta como candidato débil.

Si ningún candidato cumple el soporte, devolver `UNKNOWN/INSUFFICIENT_OVERLAP`. Si hay candidatos con soporte, pero ninguno con energía/denominador evaluable, devolver `UNKNOWN/INSUFFICIENT_SIGNAL`. Entre los candidatos evaluables, seleccionar un máximo **positivo**. Si el máximo es `≤0`, devolver `UNKNOWN/NO_POSITIVE_CORRELATION`; si dos o más retardos distintos empatan exactamente en el valor máximo binary64 calculado, devolver `UNKNOWN/TIED_COARSE_MAXIMUM`. No se fija tolerancia de empate, prominencia o correlación: un empate significa igualdad numérica exacta; cualquier umbral nuevo requiere decisión y revisión separadas. Solo el máximo positivo único fija `coarse_samples=lag_env×8`.

**Refinamiento a nivel de muestra.** Evaluar cada entero `lag∈[coarse_samples-12, coarse_samples+12]` bajo `mix[t]≈guide[t-lag]`. Su solape se obtiene con `t0=max(0,lag)`, `t1=min(N_mix,N_guide+lag)`; solo es candidato si `t1-t0≥4096`. Con soporte suficiente, calcular Pearson centrado histórico. Varianza exactamente nula, constante o denominador no positivo lo marca `NOT_EVALUABLE/INSUFFICIENT_SIGNAL`; si el cero proviene de underflow observado, es `ERROR/UNDERFLOW_OBSERVED`. Soporte menor es `NOT_EVALUABLE/INSUFFICIENT_OVERLAP`. Intermedios no finitos/overflow son `ERROR`, no valores cero. Si no queda ningún candidato con soporte, `UNKNOWN/INSUFFICIENT_OVERLAP`; si hay soporte pero ninguno con Pearson evaluable, `UNKNOWN/INSUFFICIENT_SIGNAL`. Sobre los evaluables se aplica la misma regla: máximo positivo único; máximo `≤0` → `UNKNOWN/NO_POSITIVE_CORRELATION`; empate exacto entre retardos distintos → `UNKNOWN/TIED_REFINED_MAXIMUM`.

Una vez obtenido un máximo refinado positivo y único, aplicar la interpolación histórica de §6.1 si sus vecinos son evaluables; si no, `sub=best_lag` sin interpolación. Validar finitud de `sub` y calcular la clasificación histórica. Solo esta ruta produce `ALIGNED`, `WARNING` o `MISALIGNED`.

| Causa final | Estado/código | Distinción |
|---|---|---|
| Ningún retardo con soporte suficiente | `UNKNOWN / INSUFFICIENT_OVERLAP` | Falta de evidencia de solape; no es una excepción. |
| Hay soporte pero no hay energía/varianza/denominador evaluable | `UNKNOWN / INSUFFICIENT_SIGNAL` | Datos legibles pero sin señal útil para la correlación. |
| No hay máximo positivo | `UNKNOWN / NO_POSITIVE_CORRELATION` | No se fabrica un pico a partir de candidatos no evaluables. |
| Empate exacto en el máximo positivo | `UNKNOWN / TIED_COARSE_MAXIMUM` o `TIED_REFINED_MAXIMUM` | No se elige por orden de recorrido. |
| Archivo ilegible, datos inválidos/no finitos, overflow, índice imposible o excepción real | `ERROR / READ_ERROR`, `INVALID_DATA`, `NONFINITE_INTERMEDIATE` o `CALCULATION_EXCEPTION` | Fallo técnico; no se recodifica como UNKNOWN ni se usa el lag grueso. |
| Máximo refinado positivo, único y válido | `ALIGNED`, `WARNING` o `MISALIGNED` | Se usan exclusivamente las fronteras históricas de §6.1. |

El tratamiento más explícito de candidatos no evaluables y empates es un requisito documental futuro; no afirma que la implementación histórica ya lo haga. No se alteran las clases ni se desplaza, recorta o resincroniza guía alguna.

### 6.3 Precedencia, resumen y bloqueo por defecto

Para resumir sin ocultar estados individuales, la precedencia de severidad es `INTEGRITY_ERROR/ERROR > MISALIGNED > UNKNOWN > WARNING > ALIGNED`. Se preservan siempre los diagnósticos de `V-L`, `V-R`, `I-L`, `I-R`; el resumen de pareja es el peor de esos cuatro y el de corrida es el peor entre parejas declaradas. No se promedian offsets, no se usa mayoría de canales y no se descarta una pareja silenciosamente.

**Bloqueo predeterminado:** cualquier `MISALIGNED` o `UNKNOWN` en un rol/canal bloquea la etapa de procesamiento MQR normal y toda elegibilidad de certificación. `INTEGRITY_CHECK_ONLY` puede limitarse a registrar integridad/diagnóstico sin procesar audio. Pasar a `EXPLORATORY_ONLY` exige autorización explícita que incluya el estado/alcance; nunca convierte el resultado en certificable. `ERROR`/`INTEGRITY_ERROR` detiene el flujo afectado y no se rebaja con autorización exploratoria. `WARNING` no se degrada a `ALIGNED`; su política final de admisión/certificación permanece pendiente. Esta precedencia es para el informe y no altera la clasificación histórica.

### 6.4 Efectos por etapa y modos

| Estado/condición | Preflight e integridad | Alineación/admisión/procesamiento | Consenso y salida | Elegibilidad futura |
|---|---|---|---|---|
| `ALIGNED`, integridad válida y mapeo acreditado | Registrar declaraciones, cotejos y cuatro diagnósticos por pareja. | Puede ser candidato a `EXPLORATORY_ONLY` autorizado; `ALIGNED` no concede autorización. | Si hay autorización, fijar P antes del cálculo e idéntico para L/R; máscaras siempre independientes. | Requisito necesario, nunca suficiente para certificar. |
| `WARNING` | Conservar clase y offset; no reclasificar. | No inferir permiso por el warning; efecto operacional exacto sigue `OWNER_DECISION_REQUIRED`. | No filtrar parejas/canales silenciosamente; cualquier exploración debe declarar el conjunto P. | No certificable por esta especificación sin política aprobada. |
| `MISALIGNED` en cualquier rol/canal | Conservar estado y causa individual. | **Bloqueado por defecto.** Solo una autorización expresa, con alcance registrado, permite diagnóstico/procesamiento `EXPLORATORY_ONLY`; no se desplaza la guía. | Sin autorización no hay máscaras/consenso. Con ella, resultado exploratorio no certificable; P congelado y común a L/R. | **Bloqueada por defecto; nunca se convierte en certificable por autorización exploratoria.** |
| `UNKNOWN` en cualquier rol/canal o correspondencia L/R desconocida | Preservar código de causa y evidencia faltante; no inferir alineación/orientación. | **Bloqueado por defecto.** Una autorización explícita que mencione la incertidumbre puede permitir únicamente `EXPLORATORY_ONLY`; no es permiso implícito. | Igual que MISALIGNED; no sustituir ausencia por máscara neutra ni eliminar P en silencio. | **Bloqueada por defecto; exploración siempre no certificable.** |
| `ERROR`/`INTEGRITY_ERROR` | Detener la admisión afectada; conservar detalle primario. | No continuar el cálculo afectado ni reinterpretar el error como UNKNOWN. | No presentar parciales como salida válida. | No elegible ni certificable. |
| Activo mono | Se puede cotejar integridad de sus propios bytes/cabecera si el modo y la política pendiente lo permiten. | No hay alineación L/R, máscara estéreo ni duplicación/downmix sustitutos. | No participa en consenso estéreo. | No demuestra independencia L/R ni puede certificar. |

`INTEGRITY_CHECK_ONLY` no ejecuta STFT, máscaras, consenso, reconstrucción ni métricas de separación. `EXPLORATORY_ONLY` exige autorización manifiesta, permanece `non_certifiable=true` y no habilita una omisión silenciosa de estado/pareja. La futura certificación estéreo requiere una decisión aprobada separada y nunca se desprende de una salida exploratoria.

## 7. Métricas, SNR estable y verificación post-WAV

### 7.1 Fórmulas por columna/canal y acumulación estable

Para cada etiqueta semántica `c`, primero se define su columna observada mediante el mapping de §3. Para muestras releídas de Mix, SDV y SDI:

- `sum_c[n]=SDV_c[n]+SDI_c[n]`; `e_c[n]=Mix_c[n]-sum_c[n]`. Validar operandos, suma y residual por muestra antes de acumular.
- `E_ref,c=Σ_n Mix_c[n]^2`; `E_err,c=Σ_n e_c[n]^2`; `SNR_c=10*log10(E_ref,c/E_err,c)` cuando las energías son positivas, finitas y el resultado es calculable.
- `RMS_x,c=sqrt(E_x,c/N)` para `N>0`, evaluado de modo escalado como `scale_x*sqrt(ssq_x/N)`; `peak_abs_e,c=max_n|e_c[n]|` para `N>0`.

**Acumulación estable:** no calcular una energía grande mediante una suma ingenua de cuadrados. Para cada canal y para referencia/error, recorrer valores finitos en orden de muestra y acumular un par escalado `(scale, ssq)` (algoritmo tipo scaled sum-of-squares): iniciar `(0,0)`; para `a=abs(x)>0`, si `a>scale`, actualizar `ssq=1+ssq*(scale/a)^2`, `scale=a`; en otro caso `ssq=ssq+(a/scale)^2`. Comprobar los cocientes, cuadrados, acumulador y flags de underflow/overflow en cada actualización. Representa `E=scale²×ssq` sin formar necesariamente el cuadrado o la energía en bruto. Para `scale>0`, `ln(E)=2 ln(scale)+ln(ssq)`; `scale=0` significa energía exactamente cero solo si no hubo pérdida por underflow. Si la energía en bruto no cabe en `float64`, conservar `(scale,ssq,ln(E))` y reportar `ENERGY_UNREPRESENTABLE`, no `Inf` como medición.

Para energías positivas, obtener `ln(Q)=ln(E_ref)-ln(E_err)` y `SNR=(10/ln(10))×ln(Q)` en dominio logarítmico; no formar `Q` si su cociente directo desborda o subdesborda. Si `Q=E_ref/E_err` no es representable como `float64`, registrar `ratio_state=UNREPRESENTABLE`; el SNR aún puede ser `VALID_LOG_DOMAIN` si `ln(Q)` y el SNR son finitos/representables. Si tampoco el SNR puede representarse, usar `NOT_CALCULABLE/SNR_NOT_REPRESENTABLE`; no escribir un valor ficticio. Cuando Q sea representable se puede registrarlo como dato derivado, junto con el método estable usado.

El método debe usar la misma definición de energía, orden y mapping por canal; cualquier underflow detectado en el residual o acumulación se informa y bloquea un resultado presentado como válido conforme a §5.2. Para el agregado estéreo, combinar energías L/R en representación escalada o log-domain y calcular `SNR_stereo` desde esa relación; no promediar `SNR_L` y `SNR_R` ni hacer downmix. Con dos canales de longitud N: `RMS_stereo(x)=sqrt((E_x,L+E_x,R)/(2*N))` cuando ambas energías están calculables; evaluar la suma en representación escalada/log-domain, no mediante una suma que desborde.

### 7.2 Ceros, cocientes, ausencias y estados

Los estados se asignan por métrica/canal además del agregado; ningún canal desaparece por ser silencioso.

| Caso | Estado/representación |
|---|---|
| Datos completos y finitos; energías positivas; `ln(Q)` y SNR representables | `VALID` (método `LOG_DOMAIN` si el cociente no se formó directamente). |
| `N=0` o denominador RMS inexistente | `NOT_CALCULABLE`; no dividir. `N=0` en activo requerido también es rechazo de integridad. |
| `E_ref>0`, `E_err=0` exactamente y sin underflow observado | `BOUNDARY/ZERO_ERROR_ENERGY`, límite matemático `+∞`; informar residual exactamente cero como dato separado. No equivale a PASS. |
| `E_ref=0`, `E_err>0` | `BOUNDARY/ZERO_REFERENCE_ENERGY`, límite matemático `−∞`; no interpretarlo como calidad. |
| `E_ref=0`, `E_err=0` | `NOT_CALCULABLE/ZERO_OVER_ZERO`; no confundir con residual cero y Mix no silencioso. |
| Energías positivas, cociente `Q` fuera del rango representable | `ratio_state=UNREPRESENTABLE`; calcular SNR en log-domain si sigue representable, si no `NOT_CALCULABLE/SNR_NOT_REPRESENTABLE`. No emitir cero/infinito como si fuera Q finito. |
| Muestra residual subdesbordada o estado de underflow observado que impide saber si energía es exactamente cero | `ERROR/UNDERFLOW_OBSERVED` o `NOT_VERIFIED` según capacidad de observación; no convertirlo en `ZERO_ERROR_ENERGY` ni en una frontera válida. |
| Archivo/canal/métrica no disponible o no medido | `UNKNOWN`/`NOT_VERIFIED`, con campo nulo y causa; nunca sustituir por energía cero. Si falta una columna, no producir agregado estéreo. |
| Lectura fallida, `NaN`, `+Inf`, `-Inf`, overflow o cálculo inválido | `ERROR`, localizado por activo, canal y etapa; no sanitizar. |
| Longitudes, sample rate, canales o mapping incompatibles | `ERROR` de validación post-WAV; no recortar, rellenar, resincronizar ni agregar longitudes incompatibles. |

Si ambas columnas existen, el agregado estéreo se calcula desde las energías L/R aunque una métrica de un canal sea `BOUNDARY`; se conservan ambos estados. Si falta una energía requerida, agregado `UNKNOWN`, no suma parcial presentada como estéreo. Los límites matemáticos `±∞` son estados/etiquetas, nunca números JSON no estándar ni `PASS`. No se reportan aquí valores SNR, resultados experimentales ni validación funcional.

### 7.3 Comprobación después de escribir WAV

Una ejecución futura reabre los tres archivos (Mix original, SDV, SDI), coteja cabeceras y usa el mapping observado de columnas, nunca una reducción mono ni el orden supuesto. Para cada rótulo acreditado `L/R`, usar `mix[:,mix_col[label]]`, `sdv[:,sdv_col[label]]` y `sdi[:,sdi_col[label]]`. Comprobar sample rate, canales, frames y mapping antes del residual. Si la orientación semántica no está verificada, conservar un diagnóstico `column_0`/`column_1`, sin etiquetarlo L/R ni certificarlo. Registrar hashes WAV, conversiones/precisión y estados por canal. Una cabecera de dos canales no demuestra orientación.

Los criterios T8/T9 y tolerancias históricas siguen siendo futuros. `Mix≈SDV+SDI` no demuestra calidad perceptual; las métricas no afirman superioridad acústica.

## 8. Memoria, alineación y ciclo de vida de recursos

### 8.1 Estrategia concreta para la alineación

El alineador histórico lee bloques de `1<<20` muestras y materializa series para correlación. Para la extensión por canal se especifica, sin cambiar estimador ni sus parámetros, una ejecución secuencial por canal y comparación:

1. Procesar L y después R. Para cada canal, cargar/materializar la serie `Mix_c` una sola vez para ese ciclo; recorrer cada `pair_id` y rol V/I de uno en uno.
2. Mantener como máximo una serie guía `Guide[p,r,c]` activa junto a `Mix_c`; calcular envolventes, decimación, NCC gruesa, refinamiento y registro de resultado solo para esa combinación. No conservar en RAM historias de todas las P parejas, roles y canales simultáneamente.
3. Mantener únicamente el registro pequeño de estados/offsets por combinación después de liberar arrays, vistas y temporales de esa comparación. Al terminar el canal, liberar `Mix_c` y pasar al otro. La caché no se comparte entre canales ni transforma datos.
4. El bloque histórico de lectura y los parámetros/fórmulas del estimador se conservan; no se convierte la estrategia de alineación en cambio de chunking STFT. El uso de buffers completos por comparación implica memoria dependiente de la duración: la cota es de cardinalidad simultánea (un Mix y una guía, más temporales de esa correlación), no una garantía de RSS constante ni independiente de N.

El coste lógico/temporal de una comparación activa se documenta separadamente de RSS medido. No se fija máximo RSS universal, no se promete rendimiento móvil y no se declara validación dinámica. Si una futura implementación usa otra estrategia equivalente, debe demostrar que conserva el estimador/resultado contractual y obtener aprobación antes de cambiarlo.

### 8.2 Propiedad y fallos de recursos

Contrato futuro de ciclo de vida, aún no implementado ni probado:

- Cada lector, escritor, mapa temporal, vista y búfer tiene un propietario explícito; registrar inmediatamente cada recurso adquirido y el momento de adquisición.
- Adquirir lectores/escritores de forma controlada; si la adquisición falla a mitad, cerrar en orden inverso todos los recursos ya abiertos. No asumir que la construcción parcial deja cero handles.
- Liberar vistas antes del mapa subyacente; vaciar buffers/mapas según corresponda, cerrar escritores/lectores y luego liberar mappings y referencias. No inferir que `close()` de un wrapper o `del` por sí solo demuestra liberación nativa.
- Ante error de procesamiento, conservar el error primario, intentar cleanup de todos los recursos y añadir cada error de cleanup al reporte sin ocultarlo ni reemplazar el error primario. El cierre fallido invalida la corrida como completa/certificable.
- Cualquier artefacto parcial se marca `ABORTED`/incompleto y no se promueve como salida final; su conservación/eliminación seguirá la política aprobada de evidencias. Una terminación forzada no ofrece garantía de cleanup dentro del proceso.
- Registrar para T12 ciclo de vida separado en éxito, error e interrupción controlada, tamaños/payload estimados, disco y RSS realmente medido en el entorno informado. Esta especificación no ejecuta ni valida esa estrategia.

## 9. Inventario estático de llamadas históricas `mono_downmix()`

Inventario de 11 llamadas directas en el baseline fijado (la definición de la función no cuenta). Es una referencia de lectura estática, no un cambio de código. En MQR Stereo 0.7.3 ninguna llamada mono se acepta como sustituto de estimación/máscara independiente L/R.

| N.º | Función y línea del baseline | Uso histórico | Tratamiento documental 0.7.3 |
|---:|---|---|---|
| 1 | `analyze_alignment`, 885 | Mix mono para alineación histórica | No usar como estimador MQR estéreo; alineación por canal según §6. |
| 2 | `analyze_alignment`, 887 | Guía mono para correlación histórica | No usar como evidencia L/R ni como sustituto de la alineación por canal. |
| 3 | `stream_level_stats`, 952 | Nivel/estadísticas; alimenta `rms_match` en el camino histórico | `GUIDE_SCALE_COMPENSATION=none`; cualquier nivel descriptivo no modifica máscaras. |
| 4 | `CandidateMetrics.update_time`, 1805 | Mix mono para métricas históricas | Métricas 0.7.3 por columna/canal y agregado desde energías. |
| 5 | `CandidateMetrics.update_time`, 1806 | SDV mono para métricas históricas | Métricas por columna/canal; sin downmix sustituto. |
| 6 | `CandidateMetrics.update_time`, 1807 | SDI mono para métricas históricas | Métricas por columna/canal; sin downmix sustituto. |
| 7 | `_run_core`, 2325 | Guía vocal antes de máscara histórica | Acceso independiente V/L, V/R; nunca una máscara mono compartida. |
| 8 | `_run_core`, 2326 | Guía instrumental antes de máscara histórica | Acceso independiente I/L, I/R; nunca una máscara mono compartida. |
| 9 | `post_wav_identity`, 2556 | Mix releído para identidad histórica | Verificar mapping real por columna/canal. |
| 10 | `post_wav_identity`, 2557 | SDV releída para identidad histórica | Verificar la columna correspondiente. |
| 11 | `post_wav_identity`, 2558 | SDI releída para identidad histórica | Verificar la columna correspondiente. |

El downmix puede ocultar diferencias por canal, incluida cancelación en contrafase; no demuestra independencia ni correspondencia L/R. Esta observación es estática y no proviene de audio procesado.

## 10. Matriz de hallazgos Arena/CodeRabbit

Los estados de origen son los que publicaron las auditorías históricas; la columna de tratamiento describe la respuesta documental de 0.7.3. No afirma implementación, verificación empírica ni PASS.

### 10.1 Arena 0.7 (H01–H11)

| Hallazgo | Estado informado al cierre Arena 0.7.1 | Tratamiento en 0.7.3 |
|---|---|---|
| H01 — Dimensiones, roles y longitudes independientes | `RESOLVED` | §2 declara V/I y longitudes por activo/rol, canales separados, rejilla Mix y reducción solo sobre P. |
| H02 — Cobertura de pareja D1 | `RESOLVED` | §4.1 fija `K_pair=min(K_v,K_i)`, neutralización 0.5 antes del consenso, permanencia en P y distinción del silencio cubierto. |
| H03 — Estimador, redondeo y admisión | `PARTIALLY_RESOLVED` | §§6.1–6.4 precisan signo, redondeo, límites, candidatos/causas y efectos; `ERROR` detiene, `MISALIGNED`/`UNKNOWN` bloquean por defecto y `EXPLORATORY_ONLY` requiere autorización. La política final de `WARNING` y subconjuntos sigue pendiente. |
| H04 — Procedencia de decisión propietaria | `PARTIALLY_RESOLVED` | §§1.1, 6 y 13 distinguen contrato escrito y decisiones aún reservadas; no se inventan fecha, acta, ID ni artefacto de procedencia. |
| H05 — Contrato manifiesto/T13 | `PARTIALLY_RESOLVED` | §§3 y 12–13 fijan campos, cardinalidad, cotejo contra bytes/cabeceras, estados separados de integridad/orientación y trazabilidad T13. El criterio externo suficiente para acreditar orientación sigue pendiente. |
| H06 — Matriz T1–T13 | `RESOLVED` | §12 restituye los títulos/objetivos históricos y enlaza por fila procedimientos/criterios de §16 del plan 0.3; todos permanecen `NOT_EXECUTED`. |
| H07 — Inventario de `mono_downmix()` | `RESOLVED` | §9 enumera las once llamadas con función/línea y rol. |
| H08 — Métricas, agregados y desacuerdo | `RESOLVED` | §§4.2 y 7 definen diagnósticos y métricas por canal, agregación energética, SNR y estados; no hay cálculo mono sustitutivo. |
| H09 — No finitos y overflow | `RESOLVED` | §4.3 exige guardas antes/después de potencias, sumas, divisiones, consenso y complemento, incluyendo desbordamiento intermedio. |
| H10 — Condición de fase | `RESOLVED` | §4.4 conserva `X!=0` y máscara positiva como condiciones conjuntas; no generaliza a espacialidad tras OLA. |
| H11 — Memoria del estimador por canal | `PARTIALLY_RESOLVED` | §8.1 concreta el ciclo secuencial de un Mix y una guía por comparación y su cota de cardinalidad. RSS/cleanup dinámicos siguen `NOT_VERIFIED` y T12 `NOT_EXECUTED`. |

### 10.2 CodeRabbit 0.7 (H01–H11)

| Hallazgo | Estado de cierre publicado por CodeRabbit 0.7.1 | Tratamiento en 0.7.3 |
|---|---|---|
| H01 — Identidad del baseline | `RESOLVED` | §1 fija el blob protegido y SHA-256 válido de 64 hexadecimales. |
| H02 — Independencia L/R y dimensiones | `RESOLVED` | §2 separa `G[p,V]`, `G[p,I]`, sus longitudes y el eje P de los canales. |
| H03 — Fórmula y complemento; finitud en potencia/suma | `PARTIALLY_RESOLVED` | §§4.1–4.4 preservan fórmula y complemento posconsenso, con guardas; no afirman implementación. |
| H04 — D1 | `RESOLVED` | §4.1 conserva cobertura/neutralización histórica por pareja y participación en P. |
| H05 — Consenso, desacuerdo y P=1 | `RESOLVED` | §4.2 fija métodos y diagnóstico; P=1 es `NOT_APPLICABLE` para evidencia entre parejas. |
| H06 — Alineación y admisión | `PARTIALLY_RESOLVED` | §6 distingue causas sin evidencia, clases válidas y errores, fija precedencia y bloqueo predeterminado para `MISALIGNED`/`UNKNOWN`; `WARNING` conserva adjudicación pendiente. |
| H07 — Manifiesto | `PARTIALLY_RESOLVED` | §3 fija versiones, vínculos de activo/hash/manifiesto y cotejo; separa integridad, procedencia, declaración y orientación. La autoridad de evidencia L/R y política mono quedan pendientes. |
| H08 — STFT/OLA y precisión | `PARTIALLY_RESOLVED` | §5 fija perfil inicial 4096/1024, precisión y papel de mapas float32; T8 conserva umbrales y no se declara PASS. |
| H09 — Métricas y fase | `PARTIALLY_RESOLVED` | §§4.4 y 7 completan fórmulas/estados T9, agregación desde energías y mapping de columnas post-WAV. |
| H10 — Memoria y recursos | `PARTIALLY_RESOLVED` | §8 aporta una estrategia secuencial concreta y responsabilidades de cleanup; no impone RSS universal ni alega validación dinámica. |
| H11 — Inventario, trazabilidad y suavizado | `PARTIALLY_RESOLVED` | §§2, 9 y 12–13 preservan límites, inventario y matriz histórica, incluidos T12/T13 completos; estados de ejecución no cambian. |

### 10.3 Precisiones adicionales de CodeRabbit 0.7.1

| Precisión de cierre | Tratamiento documental en 0.7.3 |
|---|---|
| Distinguir falta de solapamiento/refinamiento, señal sin información, pico no informativo y excepción técnica. | §6.2 usa estados y códigos separados; un lag grueso sin refinamiento válido no se clasifica. No añade umbral de correlación o prominencia. |
| Precedencia por capas y combinaciones L/R/parejas, incluida `WARNING` y `ERROR`. | §§6.3–6.4 fijan precedencia y bloqueo por defecto para `MISALIGNED`/`UNKNOWN`; el efecto final de `WARNING` sigue pendiente. |
| Cotejar manifiesto con bytes/cabeceras reales; separar mismatch de integridad y orientación L/R desconocida. | §§3.1–3.3 definen comparación declarada/observada y dos ejes independientes. El hash no acredita orientación. |
| Preservar whitelist distinta de Mix y guías; no decidir canales obligatorios ni evidencia externa de L/R. | §2.1 conserva las reglas históricas específicas. §§2.2, 3.3 y 13 dejan las decisiones de admisión/evidencia al propietario con opciones y consecuencias. |
| Fijar STFT/OLA inicial, papel float32 y criterios históricos T8. | §5 fija 4096/1024 para el perfil inicial, describe mapas como artefactos persistidos y mantiene literalmente los límites T8 sin convertirlos en resultados. |
| Completar SNR desde energías, casos cero, ausencias, errores, longitudes y mapping post-WAV. | §7 define las fórmulas, estados, fronteras `±∞`/`0/0`, agregación energética y uso de columnas observadas. |
| Concretar memoria de alineación y ciclo de recursos sin exigir límite RSS universal. | §8 limita comparaciones simultáneas a una combinación y prescribe responsabilidades de recursos/fallos; declara que depende de la duración y no se ha medido. |
| Conservar trazabilidad T1–T13 y criterios históricos; no introducir algoritmo o complejidad injustificados. | §§2, 5.1, 9 y 12 preservan baseline, no ejecución y alcance. El historial T1–T13 está enlazado al commit 0.3; no se redefine un PASS. |

## 11. Comparación incremental y procedimientos históricos

La finalidad comparativa T2 se conserva sin modificar el baseline ni asumir ganador: en una futura ejecución autorizada, ejecutar el baseline protegido y MQR Stereo 0.3 en directorios separados, con el mismo Mix y pares sintéticos/hash cuando la configuración sea aplicable, y comparar máscaras, candidatos y métricas descriptivas. Una diferencia documenta comportamiento distinto, no superioridad acústica. T12 conserva el objetivo de coste incremental **de MQR Stereo** y el contraste histórico `0.3-baseline` en el entorno informado; una estimación lógica no se declara medición.

Los procedimientos y criterios históricos completos (entradas sintéticas, pasos, resultado esperado, PASS y fallo) se preservan en las secciones T1–T13 del plan 0.3 enlazadas individualmente en §12. No se sustituyen por criterios nuevos ni se ejecutan en esta revisión.

## 12. Matriz histórica T1–T13

Los títulos y objetivos se reproducen conforme al plan 0.3, §16. Cada enlace conduce a la sección histórica completa del test, incluidos procedimiento y criterios PASS/fallo. La columna de 0.7.3 es trazabilidad/evidencia futura; el estado de todos continúa `NOT_EXECUTED`.

| ID y título histórico exacto | Objetivo histórico exacto | Trazabilidad 0.7.3 / evidencia futura | Procedimiento y criterios históricos | Estado |
|---|---|---|---|---|
| **T1. Integridad del baseline y aislamiento** | “demostrar protección del archivo histórico y separación de archivos de implementación.” | §1, §§10–11; futura comprobación de hash antes/después y diff de rutas. | [Plan 0.3, §16, T1](https://github.com/arielwilliam1986-source/SDV-SDI_SGM/blob/b288fc3ed1d10a23692e203ba7af2b260464c5a5/Proyecto%20SDV-SDI_SGM/experimental_design/MQR_STEREO_EXPERIMENTAL_0_3_ESPECIFICACION_TECNICA.md#t1-integridad-del-baseline-y-aislamiento) | `NOT_EXECUTED` |
| **T2. Comparación con MQR histórico** | “comparar comportamiento sin modificar artificialmente el baseline ni asumir ganador.” | §11; contraste aislado baseline/0.3, misma configuración cuando aplique, sin atribuir calidad no medida. | [Plan 0.3, §16, T2](https://github.com/arielwilliam1986-source/SDV-SDI_SGM/blob/b288fc3ed1d10a23692e203ba7af2b260464c5a5/Proyecto%20SDV-SDI_SGM/experimental_design/MQR_STEREO_EXPERIMENTAL_0_3_ESPECIFICACION_TECNICA.md#t2-comparaci%C3%B3n-con-mqr-hist%C3%B3rico) | `NOT_EXECUTED` |
| **T3. Independencia efectiva L/R** | “verificar que distintos datos guía por canal generan decisiones distintas.” | §§2, 4; futura inspección de magnitudes, máscaras, pesos, desacuerdo y consenso por canal. | [Plan 0.3, §16, T3](https://github.com/arielwilliam1986-source/SDV-SDI_SGM/blob/b288fc3ed1d10a23692e203ba7af2b260464c5a5/Proyecto%20SDV-SDI_SGM/experimental_design/MQR_STEREO_EXPERIMENTAL_0_3_ESPECIFICACION_TECNICA.md#t3-independencia-efectiva-lr) | `NOT_EXECUTED` |
| **T4. Correspondencia de máscaras y Mix** | “probar el mapeo L→L y R→R extremo a extremo.” | §§2–3, 4.4, 7.3; seguir índices hasta WAV re-leído. | [Plan 0.3, §16, T4](https://github.com/arielwilliam1986-source/SDV-SDI_SGM/blob/b288fc3ed1d10a23692e203ba7af2b260464c5a5/Proyecto%20SDV-SDI_SGM/experimental_design/MQR_STEREO_EXPERIMENTAL_0_3_ESPECIFICACION_TECNICA.md#t4-correspondencia-de-m%C3%A1scaras-y-mix) | `NOT_EXECUTED` |
| **T5. Conservación de geometría estéreo** | “auditar fase individual, relación intercanal y correspondencia espacial.” | §4.4, §7; fase solo en bins con X no nulo y máscara positiva, sin promesa perceptual. | [Plan 0.3, §16, T5](https://github.com/arielwilliam1986-source/SDV-SDI_SGM/blob/b288fc3ed1d10a23692e203ba7af2b260464c5a5/Proyecto%20SDV-SDI_SGM/experimental_design/MQR_STEREO_EXPERIMENTAL_0_3_ESPECIFICACION_TECNICA.md#t5-conservaci%C3%B3n-de-geometr%C3%ADa-est%C3%A9reo) | `NOT_EXECUTED` |
| **T6. Validación de los tres consensos** | “preservar semántica y cálculo separado por canal.” | §4.2; oráculos por bin, pares discordantes y caso P=1. | [Plan 0.3, §16, T6](https://github.com/arielwilliam1986-source/SDV-SDI_SGM/blob/b288fc3ed1d10a23692e203ba7af2b260464c5a5/Proyecto%20SDV-SDI_SGM/experimental_design/MQR_STEREO_EXPERIMENTAL_0_3_ESPECIFICACION_TECNICA.md#t6-validaci%C3%B3n-de-los-tres-consensos) | `NOT_EXECUTED` |
| **T7. Alineación y D1** | “preservar una referencia temporal común y validar regiones de guía incompletas.” | §§4.1, 6; offsets, causas, precedencia y cobertura sin corregir la señal. | [Plan 0.3, §16, T7](https://github.com/arielwilliam1986-source/SDV-SDI_SGM/blob/b288fc3ed1d10a23692e203ba7af2b260464c5a5/Proyecto%20SDV-SDI_SGM/experimental_design/MQR_STEREO_EXPERIMENTAL_0_3_ESPECIFICACION_TECNICA.md#t7-alineaci%C3%B3n-y-d1) | `NOT_EXECUTED` |
| **T8. Complementariedad y precisión** | “comprobar rango, finitud, redondeo y contrato numérico en todos los pasos.” | §§4.3, 5.1; criterios `≤1e-12`, `≤1e-7`, `≤1e-12` y WAV contrastado con float32, no verificados aquí. | [Plan 0.3, §16, T8](https://github.com/arielwilliam1986-source/SDV-SDI_SGM/blob/b288fc3ed1d10a23692e203ba7af2b260464c5a5/Proyecto%20SDV-SDI_SGM/experimental_design/MQR_STEREO_EXPERIMENTAL_0_3_ESPECIFICACION_TECNICA.md#t8-complementariedad-y-precisi%C3%B3n) | `NOT_EXECUTED` |
| **T9. Métricas L/R y agregadas** | “evitar cancelación mono y validar resultados agregados.” | §7; métricas de canal y agregado desde energías, estados de ceros/errores y mapping post-WAV. | [Plan 0.3, §16, T9](https://github.com/arielwilliam1986-source/SDV-SDI_SGM/blob/b288fc3ed1d10a23692e203ba7af2b260464c5a5/Proyecto%20SDV-SDI_SGM/experimental_design/MQR_STEREO_EXPERIMENTAL_0_3_ESPECIFICACION_TECNICA.md#t9-m%C3%A9tricas-lr-y-agregadas) | `NOT_EXECUTED` |
| **T10. Silencios y casos límite** | “hacer explícito el comportamiento de silencios, epsilon, valores inválidos y máscaras límite.” | §§3–4, 6–7; cero cubierto, D1, N=0, NaN/Inf y estados distintos. | [Plan 0.3, §16, T10](https://github.com/arielwilliam1986-source/SDV-SDI_SGM/blob/b288fc3ed1d10a23692e203ba7af2b260464c5a5/Proyecto%20SDV-SDI_SGM/experimental_design/MQR_STEREO_EXPERIMENTAL_0_3_ESPECIFICACION_TECNICA.md#t10-silencios-y-casos-l%C3%ADmite) | `NOT_EXECUTED` |
| **T11. Procesamiento por bloques** | “comprobar continuidad y consistencia del flujo L/R sin añadir halo/interpolación/smoothing.” | §§2, 5, 8; chunking histórico, bordes, carry/flush, sin tecnologías para ocultar seams. | [Plan 0.3, §16, T11](https://github.com/arielwilliam1986-source/SDV-SDI_SGM/blob/b288fc3ed1d10a23692e203ba7af2b260464c5a5/Proyecto%20SDV-SDI_SGM/experimental_design/MQR_STEREO_EXPERIMENTAL_0_3_ESPECIFICACION_TECNICA.md#t11-procesamiento-por-bloques) | `NOT_EXECUTED` |
| **T12. Memoria, disco y liberación** | “medir coste incremental de MQR Stereo y comprobar recursos en el entorno informado.” | §8; futura medición en Poco X6 Pro/Termux si está disponible y contraste de delta 0.3-baseline, con mismo runtime cuando aplique. No imponer RSS universal. | [Plan 0.3, §16, T12 — objetivo/procedimiento/criterios completos](https://github.com/arielwilliam1986-source/SDV-SDI_SGM/blob/b288fc3ed1d10a23692e203ba7af2b260464c5a5/Proyecto%20SDV-SDI_SGM/experimental_design/MQR_STEREO_EXPERIMENTAL_0_3_ESPECIFICACION_TECNICA.md#t12-memoria-disco-y-liberaci%C3%B3n) | `NOT_EXECUTED` |
| **T13. Procedencia y trazabilidad** | “reproducir e identificar inequívocamente la ejecución.” | §§1, 3, 7; identidad/hashes, parámetros efectivos, orientación, autorización, metadatos observados y estado. | [Plan 0.3, §16, T13 — sección completa](https://github.com/arielwilliam1986-source/SDV-SDI_SGM/blob/b288fc3ed1d10a23692e203ba7af2b260464c5a5/Proyecto%20SDV-SDI_SGM/experimental_design/MQR_STEREO_EXPERIMENTAL_0_3_ESPECIFICACION_TECNICA.md#t13-procedencia-y-trazabilidad) | `NOT_EXECUTED` |

## 13. Decisiones pendientes del propietario

Las filas con `OWNER_DECISION_REQUIRED` no son adjudicadas por la propuesta técnica de esta revisión. La regla `PER_CHANNEL_ONLY`, los valores fijos `power=2.0`/`epsilon=1e-9` y el bloqueo predeterminado de `MISALIGNED`/`UNKNOWN` se escriben como restricciones de 0.7.3; la selección de políticas y criterios aún no aprobados continúa pendiente.

| Decisión pendiente | Opciones/efecto | Recomendación técnica (no seleccionada) |
|---|---|---|
| Admisión de activos mono (H072-02) | A) `REJECT_MONO` en toda admisión MQR. B) Permitir solo `INTEGRITY_CHECK_ONLY`, reportando `MONO_NOT_STEREO`; ningún cálculo, máscara ni salida estéreo con mono. Un eventual motor/diagnóstico mono separado requiere otro contrato. | Preferir B por trazabilidad sin fingir L/R. **`OWNER_DECISION_REQUIRED`: no se selecciona ninguna.** |
| Evidencia de orientación L/R (H072-06) | Declaración sola no acredita contenido. Una referencia debe ser estable, verificable y vinculada al hash exacto; un nombre/ruta o `source_ref` débil no basta. Debe decidirse qué emisor/tipo de evidencia resulta suficiente para certificación. | Exigir registro verificable ligado a activo/hash y conservar aparte declaración, evidencia presentada y verificación. La autoridad suficiente queda pendiente; no se inventa atestación. |
| Underflow, denominador positivo pequeño y tolerancias numéricas adicionales (H072-05) | La regla segura provisional detiene ante underflow observado y denominador nulo/negativo/no finito. No existe aquí umbral de aceptación para subdesbordamiento, denominadores positivos pequeños, reconstrucción o lectura WAV fuera de T8. | Fail-closed hasta decisión. Aprobar cualquier criterio cuantitativo antes de usarlo; no inferir tolerancia de T8 para otras etapas. `OWNER_DECISION_REQUIRED`. |
| Efecto final de `WARNING` | A) Permitir exploración visible, no certificar automáticamente. B) Bloquear hasta decisión. Las clases históricas no cambian. | Mantener el warning visible y no certificarlo automáticamente; efecto de admisión final pendiente. |
| Corrida completa frente a subconjunto de parejas | A) Rechazar corrida si alguna pareja declarada no cumple. B) Permitir subconjunto solo si se identifica antes del cálculo, con razones/IDs, y se aplica igual a L/R. Filtrar distinto por canal altera P. | No eliminar parejas en silencio; congelar P antes del cálculo y compartirlo entre canales. La política final sigue pendiente. |
| Evidencia de empate/correlación y otras reglas de `UNKNOWN` | El presente contrato usa soporte histórico, máximo positivo único y empate exacto; añadir prominencia o tolerancia de empate modificaría T7 y la especificación. | No añadir umbrales nuevos sin fundamento, aprobación y revisión separada. |
| Cambios a formatos/subtipos históricos | Mantener las listas diferentes de Mix y guías o proponer un cambio por separado. | Mantener §2.1; no igualar reglas por conveniencia. |
| Perfiles alternativos de potencia/epsilon, FFT, consenso o suavizado | El perfil 0.7.3 fija `power=2.0`, `epsilon=1e-9`, FFT/hop y opciones documentadas. Otra combinación alteraría el contrato. | Excluir perfiles alternativos hasta aprobación expresa y revisión/versionado; no reinterpreta valores inválidos como defaults. |

No se designa un consenso ganador; cada corrida futura declara y reporta el método. No se impone RSS universal. No se inventan resultados SNR, atestaciones, datos L/R, tolerancias ni validación experimental.

## 14. Estado y límites de autorización

- Esta especificación es documental para revisión/adjudicación; **no** declara implementación ni aprobación de implementación.
- El documento 0.7.2, baseline, EVO, v3, `main` y auditorías históricas permanecen sin modificación. El alcance de cambio previsto es únicamente el nuevo archivo 0.7.3.
- No se modificaron motores ni código ejecutable; no se ejecutaron motores, self-tests, oráculos, harnesses, T1–T13, pruebas, benchmarks ni procesamiento de audio. No se accedió, cambió ni regeneró audio.
- `T1–T13=NOT_EXECUTED`; no se declara `PASS` ni equivalente. Los estados de la matriz H072 son documentales, no resultados de pruebas.
- No hay mediciones SNR, evidencia verificada de orientación, atestaciones, resultados funcionales, RSS ni validación de liberación de recursos en esta revisión.
- No se hizo resampling, downmix, alteración de señal, cambio arquitectónico ni corrección de alineación. Una aprobación documental futura no autoriza por sí sola implementar, probar, ejecutar o certificar.

## 15. Matriz de trazabilidad de hallazgos H072-01…H072-07

Los estados siguientes califican el cierre **documental** del hallazgo. `RESOLVED` no quiere decir que exista código corregido, que T1–T13 se hayan ejecutado ni que haya evidencia experimental; `PARTIALLY_RESOLVED` mantiene pendientes explícitos; `OWNER_DECISION_REQUIRED` indica una decisión que no se toma en esta revisión.

| Hallazgo | Sección(es) | Cambio documental | Evidencia documental en esta revisión | Estado |
|---|---|---|---|---|
| H072-01 — Independencia L/R | §§2, 3.3, 4, 6, 9 | Declara `PER_CHANNEL_ONLY`; estima, calcula máscara y métrica independientemente por canal; prohíbe máscara mono compartida, broadcasting y downmix sustitutivo. | Invariante y formas por canal (§2); declaración/mapping con estados (§3.3); fórmula/consenso por canal (§4); inventario histórico de downmix sin uso sustitutivo (§9). | `RESOLVED` |
| H072-02 — Mono, integridad y certificación | §§2.1–2.2, 3, 6.4, 13 | Distingue integridad mono de independencia L/R; ofrece `REJECT_MONO` e `INTEGRITY_CHECK_ONLY`, recomienda expresamente B sin seleccionarla; separa `INTEGRITY_CHECK_ONLY`, `EXPLORATORY_ONLY` y requisitos futuros de certificación estéreo. | Controles de bytes/hash/cabecera y límite probatorio (§2.2); modos y puertas (§6.4); alternativas y recomendación pendiente (§13). | `OWNER_DECISION_REQUIRED` |
| H072-03 — `power`/`epsilon` | §§3.1, 4.1, 5 | Fija `power=2.0`, `epsilon=1e-9`; define validación tipada, exacta y sin tolerancia/default; rechaza otros valores y conserva fórmula histórica. | Campos de manifiesto (§3.1); fórmula, comparador exacto y `CONFIG_ERROR` (§4.1); constantes del perfil (§5). | `RESOLVED` |
| H072-04 — `UNKNOWN` y alineación | §§6.1–6.4 | Define retardos, soporte, candidatos no evaluables, máximo positivo único/empates exactos y causas de `UNKNOWN`; separa `ERROR`/`MISALIGNED`; preserva clases, signo y no corrección; declara precedencia/bloqueo predeterminado. | Ecuaciones y reglas por candidato (§6.2); fronteras históricas (§6.1); tabla de precedencia y efectos (§§6.3–6.4). | `RESOLVED` |
| H072-05 — Salvaguardas numéricas | §§4.3, 5.1–5.2, 7, 8 | Añade controles por etapa desde entrada/STFT hasta OLA, reconstrucción y archivo; diagnostica/interrumpe y evita promover parciales como válidos; no inventa tolerancias. | Tabla de etapas y fallo cerrado (§5.2); guardas de máscara (§4.3); suma estable de SNR (§7); umbrales nuevos/underflow marcados pendientes (§§5.2, 13). | `PARTIALLY_RESOLVED` |
| H072-06 — Procedencia y orientación | §§3.1–3.3, 13 | Vincula activo/hash/manifiesto/versions/reference; prohíbe `source_ref` nulo/débil en manifiesto completo; separa declaración, evidencia presentada, cotejo y no verificado. | Campos y relación `(manifest_id, asset_id, hashes)` (§3.1); procedimiento de cotejo (§3.2); estados de orientación y límites L/R (§3.3); autoridad de evidencia pendiente (§13). | `PARTIALLY_RESOLVED` |
| H072-07 — SNR estable | §§7.1–7.3, 5.2 | Define SNR desde relación de energías con acumulación escalada/log-domain; trata energía cero, entradas no finitas, ratio no representable y no calculable. | Fórmulas y algoritmo escalado (§7.1); estados/límites (§7.2); verificación post-WAV (§7.3); no se registran resultados experimentales. | `RESOLVED` |
