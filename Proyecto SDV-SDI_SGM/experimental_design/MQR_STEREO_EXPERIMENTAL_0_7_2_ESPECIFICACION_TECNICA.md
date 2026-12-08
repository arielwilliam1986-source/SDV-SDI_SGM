# MQR Stereo 0.7.2 — Especificación técnica consolidada

**Estado documental:** `DOCUMENTARY_CONSOLIDATION_COMPLETE_FOR_OWNER_REVIEW`

**Implementación:** `NOT_AUTHORIZED` · **Pruebas T1–T13:** `NOT_EXECUTED` · **Audio:** `NOT_PROCESSED` · **Certificación:** `NOT_GRANTED`
**Documento de origen:** adjunto `MQR STEREO EXPERIMENTAL v7-2.md`, cuyo contenido se identifica como MQR Stereo 0.7.1; SHA-256 verificado: `2b3dd8b583372e2ff1597c1f30b39ac0157de0eaf583f95b3fd9206176561322`.

Esta revisión consolida documentalmente la especificación 0.7.1 y las auditorías enumeradas abajo. No acredita comportamiento implementado ni resultados experimentales. Las etiquetas de hallazgos `RESOLVED` de las auditorías de origen describen el cierre documental de esas revisiones; no significan `PASS` de T1–T13.

## 1. Fuentes, identidad y trazabilidad

| Fuente | Identidad fijada | Uso y límite |
|---|---|---|
| Baseline protegido | Repositorio oficial `arielwilliam1986-source/SDV-SDI_SGM`, commit `b64f15ae8b28e46eef3c024dc62c85fe27c69494`, archivo `Proyecto SDV-SDI_SGM/sdv_sdi_mqr_engine.py`; SHA-256 `5990ebe41177b62c57290a7b95a4a0408774878a7217341c40ab87d53737a479`. | Referencia histórica de lectura estática. No se modifica. [Archivo fijado por commit](https://github.com/arielwilliam1986-source/SDV-SDI_SGM/blob/b64f15ae8b28e46eef3c024dc62c85fe27c69494/Proyecto%20SDV-SDI_SGM/sdv_sdi_mqr_engine.py). |
| Plan histórico T1–T13 | Commit `b288fc3ed1d10a23692e203ba7af2b260464c5a5`, `Proyecto SDV-SDI_SGM/experimental_design/MQR_STEREO_EXPERIMENTAL_0_3_ESPECIFICACION_TECNICA.md`; SHA-256 verificado: `3d30df67afb4737ae7c3732c709d8c92c64590262b330fb9777edb26b72b061f`. | Fuente obligatoria de los títulos, objetivos, procedimientos y criterios históricos. Los enlaces de la matriz apuntan a ese commit. Ese archivo no forma parte del árbol fijado en el commit del baseline indicado; el plan se cita en su propio commit histórico. [Plan 0.3, §16](https://github.com/arielwilliam1986-source/SDV-SDI_SGM/blob/b288fc3ed1d10a23692e203ba7af2b260464c5a5/Proyecto%20SDV-SDI_SGM/experimental_design/MQR_STEREO_EXPERIMENTAL_0_3_ESPECIFICACION_TECNICA.md#l403-l523). |
| Especificación auditada 0.7.1 | Adjunto descrito arriba; SHA-256 `2b3dd8b583372e2ff1597c1f30b39ac0157de0eaf583f95b3fd9206176561322`. | Texto de partida; sus decisiones no se confunden con código implementado. |
| Auditoría Arena 0.7 | Commit `a51505b848227412753b8ed56b07e3d1b303eb66`; `MQR_STEREO_EXPERIMENTAL_0_7_AUDITORIA_INDEPENDIENTE.md`; SHA-256 `6361eacd886217c5c9a8cccf4182b629723fda2d5f5e2b1be40f002b26ade97d`. | Hallazgos Arena H01–H11. [Informe](MQR_STEREO_EXPERIMENTAL_0_7_AUDITORIA_INDEPENDIENTE.md). |
| Cierre Arena 0.7.1 | Commit `646736d31d3dd08414dd5c34dab9201fc8de28c8`; `MQR_STEREO_EXPERIMENTAL_0_7_1_AUDITORIA_CIERRE_INDEPENDIENTE.md`; SHA-256 `8181c1002015a7a6c001ef8b884ec718fcd07e61692c543d4e616cf344aaa4ef`. | Evaluación de cierre de Arena 0.7 y asuntos aún abiertos en el adjunto 0.7.1. [Informe](MQR_STEREO_EXPERIMENTAL_0_7_1_AUDITORIA_CIERRE_INDEPENDIENTE.md). |
| CodeRabbit 0.7 | Repositorio independiente `arielwilliam1986-source/SDV-SDI_SGM_CODERABBIT_LAB`, commit `290f36dd9ff48c0856fe13577ee4bcf9fced22f4`, `diseno_mqr_stereo/AUDITORIA_MQR_STEREO_0_7.md`. SHA-256 recalculado localmente sobre el contenido obtenido desde GitHub Contents API: `5b294f9a364b8ce5c92b703082af70556495efed24ceb3f4d637aaa912d2dba6` (30 481 bytes). | Hallazgos CodeRabbit H01–H11. [Informe fijado por commit](https://github.com/arielwilliam1986-source/SDV-SDI_SGM_CODERABBIT_LAB/blob/290f36dd9ff48c0856fe13577ee4bcf9fced22f4/diseno_mqr_stereo/AUDITORIA_MQR_STEREO_0_7.md). |
| CodeRabbit 0.7.1 | Repositorio independiente `arielwilliam1986-source/SDV-SDI_SGM_CODERABBIT_LAB`, commit `b9cd4dc0e29ff779ae547d558766aaa8b6bdd76a`, `diseno_mqr_stereo/AUDITORIA_MQR_STEREO_0_7_1.md`. SHA-256 recalculado localmente sobre el contenido obtenido desde GitHub Contents API: `f58adfaca59dd92eb22f9aae0beb7b507da6eac8729d3b4c7e6504d821845db2` (16 966 bytes). | Tabla de cierre de los once hallazgos CodeRabbit 0.7, cotejo con Arena 0.7 y precisiones adicionales. [Informe fijado por commit](https://github.com/arielwilliam1986-source/SDV-SDI_SGM_CODERABBIT_LAB/blob/b9cd4dc0e29ff779ae547d558766aaa8b6bdd76a/diseno_mqr_stereo/AUDITORIA_MQR_STEREO_0_7_1.md). |

Los dos informes CodeRabbit se recuperaron del **repositorio CodeRabbit indicado en la fila**, no del repositorio oficial. Se verificaron los commits, la ruta de cada archivo y sus contenidos; los SHA-256 indicados se calcularon sobre los bytes descargados en esta revisión. No se afirma haber recalculado otros SHA salvo donde se identifica expresamente.

### 1.1 Hechos, propuestas y decisiones

- `HECHO COMPROBADO`: respaldado por un archivo, commit, fórmula histórica o metadato observado y citado.
- `DECISIÓN COMUNICADA POR EL PROPIETARIO`: instrucción explícita recibida para esta misión; no se le inventa fecha, acta, ID ni artefacto externo.
- `PROPUESTA PENDIENTE`: contrato recomendado para hacer reproducible el diseño, sujeto a las adjudicaciones reservadas al propietario.
- `PENDIENTE DEL PROPIETARIO`: no se decide unilateralmente en esta especificación.
- `UNKNOWN`, `NOT_VERIFIED`, `NOT_EXECUTED` y `NOT_APPLICABLE` conservan significados distintos; ninguno se transforma en `PASS`.

## 2. Objetivo, límites y geometría

MQR Stereo especifica el cálculo independiente de máscaras para L/R; mantiene separados los roles Vocal (V) e Instrumental (I); aplica cada máscara al espectro complejo del mismo canal del Mix; y reduce el consenso exclusivamente sobre el conjunto fijo de parejas P. El diagnóstico de alineación no desplaza ni corrige señales.

Quedan fuera de alcance: cambios en el baseline, EVO, v3, `main`, fórmulas de máscara, `power`, `epsilon`, consensos históricos, STFT/ISTFT, FFT/hop, chunking, halo, suavizado predeterminado, compensación de escala, separación por canal o las arquitecturas SDV/SDI. No se añaden normalización, EQ, limitación, dither, resampling, downmix, duplicación de mono, corrección automática de alineación, ganancia ni cambio de polaridad.

Formas lógicas, sin exigir materialización simultánea de tensores:

| Dato | Forma lógica |
|---|---|
| Mix | `Mix: [N_mix, C_mix]` |
| Guía vocal de pareja p | `G[p,V]: [N[p,V], C[p,V]]` |
| Guía instrumental de pareja p | `G[p,I]: [N[p,I], C[p,I]]` |
| Magnitudes proyectadas a la rejilla del Mix | `V[p,c,f,k]`, `I[p,c,f,k]`, con `k` en `K_mix` y cobertura D1 conservada |
| Máscara vocal individual | `Mv[p,c,f,k]` |
| Máscaras vocal e instrumental consensuadas | `Mv_consensus[c,f,k]`, `Mi_consensus[c,f,k]` |
| Espectros de salida | `SDV_STFT[c,f,k]`, `SDI_STFT[c,f,k]` |

`p` identifica parejas; `c` canales; `r∈{V,I}` roles; `f` bins; `k` frames. Cada activo conserva su longitud propia. No se representa V/I mediante una dimensión implícita ni se fuerza padding de señales completas para igualar longitudes. Solo los datos transformados se proyectan a la rejilla del Mix. La política de admisión puede considerar los dos canales, pero no puede eliminar parejas silenciosamente ni usar muestras, magnitudes, pesos o máscaras de R para calcular valores de L, o viceversa.

### 2.1 Política histórica de formatos, sin ampliar ni igualar listas

| Activo | Hecho comprobado en el baseline | Regla de cotejo documental |
|---|---|---|
| Mix | WAV; frecuencia exacta 44 100 Hz; 1–2 canales; mono produce advertencia; subtipos aceptados `PCM_16`, `PCM_24`, `PCM_32`, `FLOAT`. | Aplicar la lista propia del Mix. Un cambio de formato/subtipo requiere adjudicación separada. |
| Guías V/I | WAV o FLAC; frecuencia exacta 44 100 Hz; 1–2 canales; mono permitido con advertencia histórica; el validador no impone la whitelist de subtipos del Mix. | No heredar a guías la whitelist del Mix por inferencia. No remuestrear ni convertir silenciosamente. |

El baseline y la fuente 0.7.1 contienen una propuesta más estricta de dos canales para todos los activos. **Que el estéreo sea obligatorio para esta variante permanece `PENDIENTE DEL PROPIETARIO`; esta especificación no lo ratifica.** La validación histórica de mono no define cómo asignar una señal mono a L/R; aquí no se duplica, mezcla, enruta ni certifica automáticamente. Hasta que exista una regla aprobada, un activo mono puede ser íntegro según su propia cabecera, pero su correspondencia con L/R queda `UNKNOWN` y no aporta evidencia de independencia estéreo.

## 3. Manifiesto: contrato y cotejo con los archivos reales

El manifiesto es una declaración de entrada; no es evidencia de que las declaraciones sean verdaderas. Una validación determinista compara esas declaraciones con los bytes y cabeceras de **cada archivo real**, antes de admisión. La comprobación documental de este contrato no equivale a implementar un validador.

### 3.1 Esquema mínimo

| Campo | Tipo/condición documental |
|---|---|
| `schema_version` | Cadena exacta `0.7.2` para este contrato; cualquier otra versión se rechaza como estructuralmente desconocida, sin reinterpretación. |
| `run_id` | Cadena no vacía, única dentro del conjunto de resultados. |
| `engine_name`, `engine_version` | Cadenas explícitas de identidad/versionado real; no se sustituyen por la versión del baseline ni se infiere que el motor esté implementado. |
| `baseline_sha256` | 64 caracteres hexadecimales; debe coincidir exactamente con `5990ebe41177b62c57290a7b95a4a0408774878a7217341c40ab87d53737a479` para esta referencia protegida. |
| `mix` | Un registro de activo con `path`, `sha256`, `sample_rate`, `channels`, `frames`, `format`, `subtype`, `channel_order` declarado y `orientation_evidence`. |
| `pairs[]` | De 1 a 16 registros; `pair_id` no vacío y único; cada pareja contiene exactamente un activo `vocal` y uno `instrumental`, ambos con los campos de activo anteriores. No se admite P=0 ni P>16. |
| `config` | Valores tipados y explícitos del perfil inicial: `n_fft=4096`, `hop_length=1024`, `window="hann"`, `window_periodic=true`, `center=true`, `power` finito y positivo (referencia `2.0`), `epsilon` finito y positivo (referencia `1e-9`), `chunk_frames=256`, `smoothing=false`, `scale_compensation="none"`, `resampling=false`, `downmix=false`, `halo=false`; `consensus_method` debe ser exactamente uno de `weighted_mean`, `median`, `confidence_weighted_mean`. Un valor distinto se rechaza para este perfil, no se cambia silenciosamente. |
| `alignment_policy` | Objeto con el estimador histórico por canal, convención de signo, parámetros de §§6.1–6.2, modo `no_correction` y estados/códigos de razón de este documento. No autoriza corrección temporal. |
| `orientation_evidence` | Por activo: `state` en `DECLARED`, `ATTESTED`, `UNKNOWN`, `DISCREPANT`; `source_ref` y `issuer` cadenas o nulos. `channel_order` es `["L","R"]` cuando se declaran dos canales y nulo para mono; nunca prueba por sí mismo orientación efectiva. |
| `run_mode` | Enum `STANDARD` o `EXPLORATORY`. Exploración solo si está expresamente autorizada conforme a §6.4 y nunca certificable. |
| `authorization` | Obligatorio en modo `EXPLORATORY`: autoridad y alcance explícitos, condición `non_certifiable=true` y referencia solo si realmente fue suministrada. No se crean fechas, actas o IDs. |

`path` es una cadena no vacía resuelta respecto al directorio del manifiesto; el informe puede registrar la ruta observada sin usarla como identidad del contenido. Cada activo declara `sha256` (64 caracteres hexadecimales), `sample_rate`/`channels`/`frames` como enteros, y `format`/`subtype` como cadenas. `channel_order` no es una conversión ni una asignación automática. Cada longitud debe ser positiva. El esquema no permite pares duplicados, roles omitidos, valores fuera del perfil, enums desconocidos ni campos obligatorios ausentes. La especificación no inventa un enum de evidencia L/R aceptable: esa autoridad permanece pendiente (sección 17).

### 3.2 Procedimiento de cotejo (declarado frente a observado)

1. Validar sintaxis, tipos, versión de esquema, cardinalidad, IDs únicos, exactamente dos roles por pareja y presencia de todos los campos.
2. Resolver y abrir cada ruta declarada sin reemplazarla por otro archivo. Leer los bytes para calcular el SHA-256 observado; leer la cabecera con el decodificador de audio para obtener frecuencia, canales, frames, formato y subtipo observados.
3. Comparar campo por campo declarado/observado, además de la regla aplicable al rol. Hash incorrecto, archivo ausente/ilegible, discrepancia de cabecera, N=0, frecuencia/formato/subtipo no permitido o baseline diferente: `INTEGRITY_ERROR`/rechazo de admisión; no se corrige el manifiesto automáticamente y no se registra la discrepancia como simple incertidumbre L/R.
4. Solo después de pasar integridad, evaluar por separado la atribución del orden L/R. Un hash coincidente autentica los bytes cotejados, no demuestra que su contenido esté orientado a la izquierda o a la derecha. `channels=2` y el texto `["L","R"]` tampoco prueban orientación efectiva.
5. Guardar en el informe ambos valores, declarados y observados, y el resultado de cada cotejo. Un desacuerdo de integridad no se convierte en `UNKNOWN` para poder continuar; una orientación no acreditada con bytes válidos no se presenta como archivo corrupto.

Se distinguen al menos estos ejes de resultado:

| Eje | Estados representativos | Efecto |
|---|---|---|
| Integridad de archivo | `PASS`, `INTEGRITY_ERROR`, `READ_ERROR` | Solo `PASS` permite seguir a la evaluación de orientación/alineación. Hash o cabecera discrepante bloquea la admisión de ese activo. |
| Orientación L/R | `DECLARED`, `ATTESTED`, `UNKNOWN`, `DISCREPANT` | Es independiente de integridad. La suficiencia de una fuente para certificación la adjudica el propietario; `UNKNOWN`/`DISCREPANT` no se oculta ni se repara mediante permuta automática. |
| Alineación temporal | `ALIGNED`, `WARNING`, `MISALIGNED`, `UNKNOWN`, `ERROR` con código de razón | Se calcula por `pareja × rol × canal`; no reemplaza los estados de integridad u orientación. |

### 3.3 Orden de canales y formatos

Para un activo de dos canales, registrar la declaración `["L","R"]` y el vínculo entre rótulos semánticos y columnas observadas. Para mono, registrar que existe una sola columna y no asignarla automáticamente a L o R. La cabecera puede confirmar cantidad y formato, no la orientación semántica. Las opciones de evidencia y sus consecuencias se presentan en §17; hasta su adjudicación, no certificar una correspondencia L/R basada únicamente en la declaración del manifiesto.

## 4. Máscaras, cobertura, consenso y guardas numéricas

### 4.1 Fórmula preservada y D1

Para una pareja `p`, canal `c`, bin `f` y frame cubierto `k`:

`Mv[p,c,f,k] = V[p,c,f,k]^power / (V[p,c,f,k]^power + I[p,c,f,k]^power + epsilon)`

`Mi[p,c,f,k] = 1 - Mv[p,c,f,k]`

Se conservan la fórmula histórica y sus valores de referencia `power=2.0` y `epsilon=1e-9`. Para cada activo no vacío, `pad=floor(n_fft/2)` y `K(N)=1+floor((pad+N-1)/hop_length)`. Para cada pareja: `K_pair=min(K(N[p,V]),K(N[p,I]))`; la salida conserva `K_mix=K(N_mix)`. Si `0≤k<K_pair`, se calcula la máscara normal, incluso con padding parcial de ventana. Si `K_pair≤k<K_mix`, se fuerza `Mv=0.5` y `Mi=0.5`; esa pareja permanece en P y participa en las estadísticas y consensos. Las guías largas no amplían la rejilla. En cobertura, V=I=0 da `Mv=0`, `Mi=1`; no es la neutralización D1.

La regla reproduce la referencia histórica: cobertura por rol y pareja, neutralización si falta cualquiera de V/I y consenso previo a cualquier exclusión por frame. No se descarta una pareja silenciosamente para cambiar el conjunto P.

### 4.2 Consenso y complemento

Se preservan sin ganador declarado los tres métodos históricos, por canal y bin: `weighted_mean: Mv_consensus=(1/P)Σ_p Mv[p]`; `median: median_p(Mv[p])`; `confidence_weighted_mean: Σ_p w_p Mv[p]`. En el método ponderado, para `P≥2`, `c_k=1-mean_{j≠k}(|Mv_k-Mv_j|)`, `w_k = max(c_k,floor)^beta / Σ_j(max(c_j,floor)^beta)`, con `beta=1.0`, `floor=1e-6`; la suma y normalización se ejecutan por bin y canal. El desacuerdo diagnóstico histórico es `std(Mv, axis=P, ddof=0)`; la confianza diagnóstica es `clip(1-2*disagreement,0,1)` y no se confunde con los pesos ni con calidad perceptual.

Primero se calcula `Mv_consensus[c]` para el método solicitado; luego, obligatoriamente, `Mi_consensus[c]=1-Mv_consensus[c]`. No se calcula un segundo consenso instrumental independiente. Para `P=1`, los tres métodos conservan la máscara individual; desacuerdo y confianza empírica **entre parejas** son `NOT_APPLICABLE`, no cero y uno como supuesta evidencia. `P=0` y `P>16` se rechazan. El conjunto P usado se fija antes del cálculo y es el mismo para L/R; D1 no reduce P.

### 4.3 Guardas de finitud y overflow sin cambiar fórmulas

Una guarda solo valida el cálculo; no introduce clamping, normalización, una fórmula alternativa ni tolerancias nuevas. Toda falla numérica se informa en la etapa y canal/bin/pareja donde se detecta. No se sustituye por `0.5`, cero, una máscara neutral ni otro valor.

| Etapa | Comprobación anterior y posterior obligatoria |
|---|---|
| Entradas y parámetros | `V` e `I` no negativos y finitos; `power` y `epsilon` finitos y positivos. Valor no finito/negativo o parámetro inválido: error localizado. |
| Potencias | Verificar finitud de cada operando y del resultado de `V**power` e `I**power` inmediatamente después de cada potencia. Un overflow intermedio es error aunque una operación posterior pudiera producir un valor finito. |
| Suma/denominador | Antes de sumar, validar cada término; después, validar la suma parcial y `D=V**power+I**power+epsilon`. Rechazar overflow, no finito o `D≤0`. No se acepta como válido un cociente cero obtenido de un denominador que desbordó. |
| División | Solo con numerador finito y denominador finito positivo; validar el cociente inmediatamente después. Debe ser finito y pertenecer a `[0,1]`; no se corrige recortándolo. |
| Estadísticas y pesos | Antes y después de restas, valores absolutos, productos, potencias de pesos, sumas, medias y divisiones: validar operandos, acumuladores parciales, denominadores y resultados. La suma de pesos debe ser finita y estrictamente positiva. En la mediana se validan todos los elementos y el resultado. En desacuerdo/confianza se validan cuadrados, acumulaciones, desviación y resultado antes de `clip`; `clip` no sirve para sanar `NaN`/`Inf`. |
| Consenso | Validar todas las máscaras antes de agregarlas; comprobar cada suma/producto intermedio y la máscara consensuada final. Cualquier overflow intermedio invalida el bin/cálculo, aunque una división posterior o una agregación de canales pareciera finita. |
| Complemento | Antes de `1-Mv_consensus`, exigir entrada finita en `[0,1]`; después validar `Mi_consensus` finita y dentro de `[0,1]`. Verificar `Mv+Mi` según el criterio histórico T8, sin modificar su tolerancia. |
| Persistencia float32 | Validar antes de convertir y después de convertir/leer el mapa. El redondeo float32 se registra y se comprueba contra el criterio T8 histórico; no se usa conversión para ocultar errores. |

Estas guardas describen requisitos de la especificación, no una validación ya implementada ni resultados de casos extremos.

### 4.4 Aplicación y fase

Por canal, `SDV_STFT[c]=X[c]*Mv_consensus[c]` y `SDI_STFT[c]=X[c]*Mi_consensus[c]`, usando el espectro complejo del **mismo** canal. La afirmación histórica de conservación de fase es estrictamente: `arg(X*M)=arg(X)` solo cuando el coeficiente complejo original `X[c,f,k]≠0` y la máscara real aplicada `M[c,f,k]>0`. Si X es cero o M es cero, la fase de salida no está definida. Esto no garantiza IPD, coherencia intercanal, espacialidad perceptual ni calidad de separación tras OLA/WAV.

## 5. Configuración inicial STFT/OLA y precisión

La configuración inicial documental de esta variante es una sola combinación explícita; registrar siempre los valores efectivos por corrida. No se infiere COLA universal ni se amplía el conjunto por la existencia de otras opciones en el código histórico.

| Parámetro | Perfil inicial documentado | Hecho histórico relacionado |
|---|---|---|
| Frecuencia | `44 100 Hz`, exacta, sin resampling | Requerida por el baseline para Mix y guías. |
| `n_fft` | `4096` | Default histórico; el baseline también enumera 2048 y 8192, pero eso no prueba que cada combinación FFT/hop sea adecuada para este perfil. |
| `hop_length` | `1024` | Default histórico, `n_fft/4` en el perfil elegido. |
| Ventana/centrado | Hann periódica; centrado; padding `n_fft//2` | Geometría histórica de `FramePlan`/STFT. |
| OLA | ISTFT/OLA por canal, índices de muestra/frame conservados, normalización histórica por suma de ventanas al cuadrado donde corresponde; longitud emitida `N_mix`. | El baseline verifica su denominador en la ruta de OLA; esto no constituye prueba universal COLA ni PASS medido aquí. |
| Lectura/cálculo | Muestras leídas para cálculo en `float64`; magnitudes/máscaras en `float64`; espectro complejo de referencia `complex128`. | Coherente con las constantes y operaciones del baseline. |
| Mapas de máscaras | Persistencia/intercambio/inspección de artefactos `float32`; la máscara `float64` en memoria alimenta OLA. Los mapas guardados no se vuelven a leer como entrada de síntesis en la ruta histórica inspeccionada. | Evita introducir una conversión float32 adicional antes de OLA; cualquier cambio a leer los mapas para sintetizar sería un cambio de precisión que requeriría autorización y T8. |
| Salida | WAV `FLOAT` en la ruta histórica; verificar frecuencia, canales, longitud, mapping y lectura posterior. | No se afirma ausencia de cuantización/conversión en otros formatos. |
| Bloques | Conservar el chunking histórico/configurado, documentando el valor efectivo; no introducir halo ni smoothing. | `CHUNK_FRAMES_DEFAULT=256` en el baseline. No se cambia aquí. |

Los mapas `float32` son artefactos persistidos, no la fuente numérica del OLA en el flujo de referencia. Mantener explícita esa frontera: cálculo y producto complejos usan la máscara en memoria; el mapa exportado registra una conversión posterior. El criterio T8 de mapa float32 sigue siendo comprobación futura y no autoriza leerlo como sustituto de la máscara float64.

### 5.1 Criterios históricos T8 conservados

Se conservan los criterios propuestos en el plan 0.3, sin recalcularlos ni declararlos satisfechos: error de complementariedad preguardado `≤1e-12`; diferencia asociada al mapa float32 `≤1e-7`; error OLA `≤1e-12`; WAV contrastado con la cuantización float32 esperada y errores informados por L/R. Son criterios futuros para el oráculo/prueba en el alcance histórico indicado. `T8=NOT_EXECUTED`; esta especificación no reporta `PASS`, no cambia tolerancias ni modifica fórmulas.

## 6. Alineación por canal y admisión

### 6.1 Estimador, signo y clases históricas

La referencia temporal es el Mix; se diagnostica cada combinación `pareja p × rol V/I × canal L/R`. En la variante se conserva el estimador histórico y se aplica separadamente a cada canal, sin downmix en la decisión, sin desplazar muestras y sin corregir offsets. El diagnóstico mono histórico, si se conserva, es auxiliar y no tiene voto.

Se registran la configuración histórica y los datos suficientes para reproducir el diagnóstico: envolvente RMS de 50 ms, decimación gruesa ×8, búsqueda gruesa ±30 s, refinamiento ±12 muestras en torno al lag grueso, convención `mix[t] ≈ guide[t-offset]`; `sub`/offset refinado sin redondear, `offset_samples=int(round(sub))`, y milisegundos calculados desde `sub` sin redondear. A 44 100 Hz la clase se obtiene del entero redondeado: `ALIGNED` si `|offset_samples|≤1`; `WARNING` si `2≤|offset_samples|≤441`; `MISALIGNED` si `|offset_samples|≥442`. Se conserva el redondeo de Python a entero par en empates (por ejemplo 1.5→2, 441.5→442). No se cambia el estimador ni se agrega un umbral arbitrario de correlación/prominencia.

### 6.2 UNKNOWN reproducible frente a ERROR real

No todo resultado sin clasificación es una excepción. Se guarda tanto el estado como un código de causa; nunca se usa un lag grueso inválido como si fuera una estimación refinada.

| Causa | Estado y código | Regla documental |
|---|---|---|
| Solapamiento insuficiente | `UNKNOWN / INSUFFICIENT_OVERLAP` | No hay solapamiento que satisfaga la regla histórica de correlación (envolvente: al menos `max(64, int(0.5*min(A,B)))`) o ningún segmento refinable alcanza las 4096 muestras requeridas por `_refine_alignment`. El lag grueso que el comparador pueda conservar por falta de refinamiento es solo diagnóstico; no se clasifica como offset válido. No se cambia la fórmula ni el mínimo histórico. |
| Señal insuficiente | `UNKNOWN / INSUFFICIENT_SIGNAL` | Hay datos legibles pero todos los segmentos candidatos tienen energía centrada/denominador no positivo para Pearson/NCC, por ejemplo señal constante o silenciosa. No se inventa un offset ni se cambia la señal. |
| Pico no informativo | `UNKNOWN / UNINFORMATIVE_PEAK` | Tras obtener valores finitos en candidatos con soporte válido, no existe un máximo positivo único (máximo no positivo o empate exacto entre lags distintos). No se crea un corte mínimo de NCC ni una tolerancia de prominencia. Un pico débil pero único no se declara fiable por esta regla; si se desea un umbral nuevo, debe adjudicarse y cambiarse explícitamente en una revisión futura, con criterio T7 separado. |
| Lectura/cálculo inválido o excepción efectiva | `ERROR / READ_ERROR`, `INVALID_DATA`, `NONFINITE_INTERMEDIATE` o `CALCULATION_EXCEPTION` | Error de lectura/decodificación, datos no finitos, overflow/intermedio no finito o excepción técnica real. Se conserva el detalle; no se recodifica como `UNKNOWN`, no se usa el lag grueso como sustituto y no se produce un resultado certificable. |
| Entrada íntegra, evidencia interpretable | `ALIGNED`, `WARNING` o `MISALIGNED` | Solo después de disponer de un pico refinado finito, único y válido; se aplican los umbrales enteros históricos de §6.1. |

La falta de información por solapamiento, señal o pico tiene clase `UNKNOWN`, con causa diferenciada; un fallo técnico real tiene clase `ERROR`. Un archivo corrupto o una cabecera/hash discrepante se rechaza por integridad (§3), no se disfraza de fallo de correlación. La incertidumbre de orientación se guarda en su eje separado (§3.2), aunque también impida certificar el mapeo L/R.

### 6.3 Precedencia y resumen entre canales y parejas

Para resumir sin ocultar estados individuales se propone la precedencia conservadora `ERROR > MISALIGNED > UNKNOWN > WARNING > ALIGNED`. Se calcula el resumen de pareja como el peor de sus cuatro diagnósticos `V-L, V-R, I-L, I-R`; el resumen de corrida es el peor entre las parejas declaradas. No se promedian offsets ni estados, no se usa mayoría de canales y se conservan siempre los cuatro valores originales y su motivo.

Esta precedencia da una agregación determinista de informe, **no amplía por sí sola la decisión del propietario sobre inicio, admisión o certificación**. La consecuencia final de `ERROR`, `WARNING`, estados mixtos y exclusiones queda propuesta para adjudicación en §17. La decisión ya comunicada sobre `MISALIGNED`/`UNKNOWN` y certificación es vinculante y no se reabre.

### 6.4 Efectos por etapa: estado confirmado y política conservadora propuesta

`Preflight` significa validar manifiesto, archivos y producir diagnósticos; `inicio de procesamiento` significa iniciar separación. El permiso de preflight no es permiso de implementación/ejecución en esta misión. La tabla separa la decisión comunicada de las acciones que aún requieren adjudicación.

| Estado resumen / condición | Efectos por etapa (preflight → inicio/admisión → consenso → elegibilidad/certificación) |
|---|---|
| `ALIGNED` en los cuatro roles/canales, integridad válida y mapping acreditado según regla que se apruebe | **Preflight:** continuar y conservar evidencia.<br>**Inicio/admisión:** propuesta: admitir la pareja en corrida normal.<br>**Consenso:** incluir una vez en el P fijado, por separado en cada canal; no cambia pesos de otro canal.<br>**Elegibilidad/certificación:** elegible para evaluación; no es certificación ni `PASS` por sí sola. |
| `WARNING` en cualquier rol/canal, sin estado más severo | **Preflight:** registrar el warning; no degradarlo a `ALIGNED`.<br>**Inicio/admisión:** propuesta conservadora: se puede procesar con warning visible; el permiso final de inicio/admisión está pendiente.<br>**Consenso:** si la pareja se admite, incluirla en el mismo P para L/R; no filtrarla por canal.<br>**Elegibilidad/certificación:** no certificar automáticamente. Si puede ser elegible bajo una regla aprobada queda pendiente. |
| `MISALIGNED` en cualquier rol/canal | **Preflight:** conservar el diagnóstico.<br>**Inicio/admisión:** la decisión comunicada no declara que el motor de separación deba iniciarse normalmente; cualquier exploración excepcional requiere autorización expresa, limitada y registrada. Sin autorización, no iniciar procesamiento exploratorio.<br>**Consenso:** sin autorización, no llega a consenso; con autorización, el conjunto exploratorio se congela antes del cálculo y se usa igual para L/R; no se corrige el offset.<br>**Elegibilidad/certificación: BLOQUEADA POR DEFECTO** (decisión comunicada). La exploración autorizada es siempre `EXPLORATORY_NOT_CERTIFIABLE`; no existe autorización que la convierta en certificable. |
| `UNKNOWN` en cualquier rol/canal, por alineación o mapping L/R no acreditado | **Preflight:** registrar causa exacta y preservar el estado original.<br>**Inicio/admisión:** igual que `MISALIGNED`; la exploración excepcional necesita autorización expresa, sin inferir admisión ordinaria de una falta de evidencia.<br>**Consenso:** no hay consenso en preflight bloqueado; en exploración autorizada, solo sobre P fijado/registrado e idéntico para L/R.<br>**Elegibilidad/certificación: BLOQUEADA POR DEFECTO** (decisión comunicada). La exploración autorizada nunca certifica. |
| `ERROR` o `INTEGRITY_ERROR` | **Preflight:** detener la admisión afectada y conservar detalle del fallo.<br>**Inicio/admisión:** propuesta conservadora: abortar antes de separación; no considerar un fallo técnico como `UNKNOWN`. Si el propietario autoriza en el futuro un diagnóstico exploratorio, debe quedar limitado y nunca certificable.<br>**Consenso:** no incluir el activo/par como si tuviera máscara válida ni continuar con un P reducido en silencio.<br>**Elegibilidad/certificación:** no elegible ni certificable; error se registra como error, no como dato faltante. La política de reintento/continuación diagnóstica queda pendiente. |

El estado de una pareja con L alineado y R no alineado es el más desfavorable según la precedencia propuesta; el canal alineado no oculta al otro. Para todas las parejas declaradas, no hay descarte silencioso. Si el propietario aprueba admitir un subconjunto, debe identificarse antes de consenso, constar en el manifiesto/reporte y ser el mismo conjunto para ambos canales. La participación de D1 neutralizada por frame es independiente: las parejas cubiertas parcialmente permanecen en consenso conforme a §4.1.

## 7. Métricas, T8/T9 y verificación post-WAV

### 7.1 Fórmulas por columna/canal

Para cada etiqueta semántica `c`, primero se define la columna observada mediante el mapping de §3. No se presume que la columna 0 sea L sin esa correspondencia. Sobre muestras releídas del Mix, SDV y SDI:

- `e_c[n] = Mix_c[n] - (SDV_c[n] + SDI_c[n])`.
- `E_x,c = Σ_n x_c[n]^2` para `x∈{Mix, SDV, SDI, e}`.
- `RMS_x,c = sqrt(E_x,c/N)` cuando `N>0`.
- `peak_abs_e,c = max_n |e_c[n]|` cuando `N>0`.
- `SNR_c = 10*log10(E_Mix,c/E_e,c)` cuando ambas energías son positivas y finitas.

La agregación usa energías, nunca downmix ni promedio simple de dB:

- `E_Mix,stereo=E_Mix,L+E_Mix,R`; `E_e,stereo=E_e,L+E_e,R`.
- `RMS_stereo(x)=sqrt((E_x,L+E_x,R)/(2*N))` si existen ambas columnas y sus longitudes son el mismo N.
- `SNR_stereo=10*log10(E_Mix,stereo/E_e,stereo)` cuando ambas energías agregadas son positivas y finitas. No se promedian `SNR_L` y `SNR_R`.

Antes y después de elevar muestras al cuadrado, acumular energías, sumar canales, dividir y aplicar `log10`, se comprueba finitud de cada operando, acumulador parcial y resultado. Un overflow/no finito es `ERROR`; `BOUNDARY` se reserva exclusivamente para ceros exactos y no para una energía que desbordó. No se omite una muestra para conservar un resultado finito.

### 7.2 Ceros, silencios, ausencias y errores

Los estados se asignan por métrica/canal, además del estado agregado; un canal no desaparece por ser silencioso.

| Caso | Estado/representación |
|---|---|
| Datos observados, longitud compatible, operaciones finitas y denominadores aplicables | `VALID`, con valor calculado. |
| `N=0` o denominador RMS inexistente | `NOT_CALCULABLE`; no se divide. N=0 en un archivo requerido también es rechazo de admisión según §3. |
| `E_Mix>0` y `E_e>0` | `VALID`, fórmula logarítmica finita. |
| `E_Mix>0` y `E_e=0` | Límite matemático `+∞`; registrar estado `BOUNDARY`, causa `ZERO_RESIDUAL`, y el residual exactamente cero por separado. No usarlo como PASS ni escribir un número no estándar como si fuera una medición finita. |
| `E_Mix=0` y `E_e>0` | Límite matemático `−∞`; registrar `BOUNDARY / SILENT_MIX_WITH_RESIDUAL`. Energías/RMS y residual continúan visibles; no se interpreta como SNR de calidad. |
| `E_Mix=0` y `E_e=0` | Cociente `0/0`: `NOT_CALCULABLE / ZERO_OVER_ZERO`. No confundirlo con el caso de residual exactamente cero con señal Mix no silenciosa. |
| Un archivo/canal/valor requerido no está disponible o un dato de reporte no fue medido | `UNKNOWN`/`NOT_VERIFIED`, con campo nulo y causa; no se sustituye por energía cero. Si falta una columna requerida, no producir agregado estéreo. |
| Error de lectura, valor no finito o cálculo que falla | `ERROR`, localizado por archivo, canal y métrica; no sanitizar ni continuar como si el dato estuviera en cero. |
| Longitudes, sample rate o geometría incompatibles entre Mix/SDV/SDI o entre columnas requeridas | `ERROR` de validación post-WAV; no recortar, rellenar, resincronizar ni agregar longitudes incompatibles. |

Con datos completos y dos canales, el agregado se calcula desde las sumas de energía aunque la SNR de un canal sea `BOUNDARY` o `NOT_CALCULABLE`; conserva ambos estados por canal y los estados de las energías usadas. Si falta la energía observada de una columna, el agregado es `UNKNOWN`, no una suma parcial presentada como estéreo. Los límites `±∞` se representan como estado/etiqueta de frontera, no como un PASS ni como un número JSON no estándar.

### 7.3 Comprobación real después de escribir WAV

La verificación reabre los tres archivos (Mix original, SDV y SDI), coteja sus cabeceras y usa el mapping observado de columnas, no una reducción mono ni el orden supuesto. Para cada rótulo aceptado `L/R`, la fórmula usa explícitamente `mix[:, mix_col[label]]`, `sdv[:, sdv_col[label]]` e `sdi[:, sdi_col[label]]`. Comprueba sample rate, cantidad de canales, frames y mapping antes de calcular residual. Si el mapping semántico no está acreditado, puede conservarse un diagnóstico por `column_0`/`column_1`, pero no etiquetarlo L/R ni certificarlo. Se registran hashes de los WAV, conversiones/precisión y estados de cada canal. Una etiqueta de cabecera de dos canales no demuestra orientación.

Los criterios T8/T9 y cualquier tolerancia histórica se conservan para ejecución futura. La identidad `Mix≈SDV+SDI` no demuestra calidad perceptual; las métricas no son una afirmación de superioridad acústica.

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

Inventario de 11 llamadas directas en el baseline fijado (la definición de la función no cuenta). Esta tabla identifica el flujo histórico; no edita ni elimina llamadas.

| N.º | Función y línea del baseline | Uso histórico | Tratamiento documental de la variante |
|---:|---|---|---|
| 1 | `analyze_alignment`, 885 | Mix mono para alineación | Auxiliar sin voto; diagnóstico principal propuesto por canal. |
| 2 | `analyze_alignment`, 887 | Guía mono de correlación | Diagnóstico principal propuesto por canal, sin downmix. |
| 3 | `stream_level_stats`, 952 | Nivel/estadísticas; alimenta `rms_match` en el camino histórico | Escala automática fuera de alcance; conservar solo diagnóstico si se autoriza. |
| 4 | `CandidateMetrics.update_time`, 1805 | Mix mono para métricas | Métricas primarias por columna/canal y agregado energético. |
| 5 | `CandidateMetrics.update_time`, 1806 | SDV mono para métricas | Métricas primarias por columna/canal. |
| 6 | `CandidateMetrics.update_time`, 1807 | SDI mono para métricas | Métricas primarias por columna/canal. |
| 7 | `_run_core`, 2325 | Guía vocal antes de máscara | Sustituir conceptualmente por acceso independiente a canal, sin que esta especificación modifique el código. |
| 8 | `_run_core`, 2326 | Guía instrumental antes de máscara | Igual: acceso independiente V/I y canal. |
| 9 | `post_wav_identity`, 2556 | Mix releído para identidad | Verificar mapping real por columna/canal. |
| 10 | `post_wav_identity`, 2557 | SDV releída para identidad | Verificar la columna correspondiente. |
| 11 | `post_wav_identity`, 2558 | SDI releída para identidad | Verificar la columna correspondiente. |

La reducción mono puede ocultar diferencias por canal, incluida cancelación en contrafase; no se usa como sustituto de comprobación L/R. Estas observaciones son estáticas, no resultados de audio.

## 10. Matriz de hallazgos Arena/CodeRabbit

Los estados de la columna de origen son los que publicó cada auditoría. El tratamiento 0.7.2 indica si el contrato documental quedó explicitado o si la adjudicación sigue reservada; no afirma implementación, verificación empírica ni PASS.

### 10.1 Arena 0.7 (H01–H11)

| Hallazgo | Estado informado al cierre Arena 0.7.1 | Tratamiento en 0.7.2 |
|---|---|---|
| H01 — Dimensiones, roles y longitudes independientes | `RESOLVED` | §2 declara V/I y longitudes por activo/rol, canales separados, rejilla Mix y reducción solo sobre P. |
| H02 — Cobertura de pareja D1 | `RESOLVED` | §4.1 fija `K_pair=min(K_v,K_i)`, neutralización 0.5 antes del consenso, permanencia en P y distinción del silencio cubierto. |
| H03 — Estimador, redondeo y admisión | `PARTIALLY_RESOLVED` | §§6.1–6.4 precisan parámetros históricos, signo, redondeo, límites, causas `UNKNOWN`/`ERROR` y efectos por etapa. La decisión final sobre `ERROR`, `WARNING`, excepciones y admisión entre parejas sigue pendiente, salvo el bloqueo de certificación comunicado para `MISALIGNED`/`UNKNOWN`. |
| H04 — Procedencia de decisión propietaria | `PARTIALLY_RESOLVED` | §1.1 y §6.4 registran explícitamente la decisión comunicada por el propietario para esta misión; no se inventan fecha, acta ni ID y no se reabre su contenido. |
| H05 — Contrato manifiesto/T13 | `PARTIALLY_RESOLVED` | §§3 y 12–13 fijan campos, cardinalidad, cotejo contra bytes/cabeceras, estados separados de integridad/orientación y trazabilidad T13. El criterio externo suficiente para acreditar orientación sigue pendiente. |
| H06 — Matriz T1–T13 | `RESOLVED` | §12 restituye los títulos/objetivos históricos y enlaza por fila procedimientos/criterios de §16 del plan 0.3; todos permanecen `NOT_EXECUTED`. |
| H07 — Inventario de `mono_downmix()` | `RESOLVED` | §9 enumera las once llamadas con función/línea y rol. |
| H08 — Métricas, agregados y desacuerdo | `RESOLVED` | §§4.2 y 7 definen diagnósticos y métricas por canal, agregación energética, SNR y estados; no hay cálculo mono sustitutivo. |
| H09 — No finitos y overflow | `RESOLVED` | §4.3 exige guardas antes/después de potencias, sumas, divisiones, consenso y complemento, incluyendo desbordamiento intermedio. |
| H10 — Condición de fase | `RESOLVED` | §4.4 conserva `X!=0` y máscara positiva como condiciones conjuntas; no generaliza a espacialidad tras OLA. |
| H11 — Memoria del estimador por canal | `PARTIALLY_RESOLVED` | §8.1 concreta el ciclo secuencial de un Mix y una guía por comparación y su cota de cardinalidad. RSS/cleanup dinámicos siguen `NOT_VERIFIED` y T12 `NOT_EXECUTED`. |

### 10.2 CodeRabbit 0.7 (H01–H11)

| Hallazgo | Estado de cierre publicado por CodeRabbit 0.7.1 | Tratamiento en 0.7.2 |
|---|---|---|
| H01 — Identidad del baseline | `RESOLVED` | §1 fija el blob protegido y SHA-256 válido de 64 hexadecimales. |
| H02 — Independencia L/R y dimensiones | `RESOLVED` | §2 separa `G[p,V]`, `G[p,I]`, sus longitudes y el eje P de los canales. |
| H03 — Fórmula y complemento; finitud en potencia/suma | `PARTIALLY_RESOLVED` | §§4.2–4.4 establecen complemento posconsenso y guardas de intermedios; no cambian la fórmula. |
| H04 — D1 | `RESOLVED` | §4.1 conserva cobertura/neutralización histórica por pareja y participación en P. |
| H05 — Consenso, desacuerdo y P=1 | `RESOLVED` | §4.2 fija métodos y diagnóstico; P=1 es `NOT_APPLICABLE` para evidencia entre parejas. |
| H06 — Alineación y admisión | `PARTIALLY_RESOLVED` | §6 distingue causas sin evidencia, clasificaciones válidas y errores; la precedencia operativa está visible como propuesta, con adjudicaciones pendientes sin reabrir la decisión propietaria. |
| H07 — Manifiesto | `PARTIALLY_RESOLVED` | §3 completa tipos/cardinalidades y cotejo de hashes/cabeceras. Se separa integridad de orientación; evidencia externa suficiente y obligatoriedad de estéreo no se adjudican aquí. |
| H08 — STFT/OLA y precisión | `PARTIALLY_RESOLVED` | §5 fija perfil inicial 4096/1024, precisión y papel de mapas float32; T8 conserva umbrales y no se declara PASS. |
| H09 — Métricas y fase | `PARTIALLY_RESOLVED` | §§4.4 y 7 completan fórmulas/estados T9, agregación desde energías y mapping de columnas post-WAV. |
| H10 — Memoria y recursos | `PARTIALLY_RESOLVED` | §8 aporta una estrategia secuencial concreta y responsabilidades de cleanup; no impone RSS universal ni alega validación dinámica. |
| H11 — Inventario, trazabilidad y suavizado | `PARTIALLY_RESOLVED` | §§2, 9 y 12–13 preservan límites, inventario y matriz histórica, incluidos T12/T13 completos; estados de ejecución no cambian. |

### 10.3 Precisiones adicionales de CodeRabbit 0.7.1

| Precisión de cierre | Resolución documental en 0.7.2 |
|---|---|
| Distinguir falta de solapamiento/refinamiento, señal sin información, pico no informativo y excepción técnica. | §6.2 usa estados y códigos separados; un lag grueso sin refinamiento válido no se clasifica. No añade umbral de correlación o prominencia. |
| Precedencia por capas y combinaciones L/R/parejas, incluida `WARNING` y `ERROR`. | §§6.3–6.4 muestran resumen conservador y efectos por preflight, inicio, admisión, consenso, elegibilidad y certificación. Lo no comunicado por el propietario queda como propuesta pendiente. |
| Cotejar manifiesto con bytes/cabeceras reales; separar mismatch de integridad y orientación L/R desconocida. | §§3.1–3.3 definen comparación declarada/observada y dos ejes independientes. El hash no acredita orientación. |
| Preservar whitelist distinta de Mix y guías; no decidir canales obligatorios ni evidencia externa de L/R. | §2.1 conserva las reglas históricas específicas. §§2.1 y 3.3/§17 dejan las dos decisiones al propietario con opciones y consecuencias. |
| Fijar STFT/OLA inicial, papel float32 y criterios históricos T8. | §5 fija 4096/1024 para el perfil inicial, describe mapas como artefactos persistidos y mantiene literalmente los límites T8 sin convertirlos en resultados. |
| Completar SNR desde energías, casos cero, ausencias, errores, longitudes y mapping post-WAV. | §7 define las fórmulas, estados, fronteras `±∞`/`0/0`, agregación energética y uso de columnas observadas. |
| Concretar memoria de alineación y ciclo de recursos sin exigir límite RSS universal. | §8 limita comparaciones simultáneas a una combinación y prescribe responsabilidades de recursos/fallos; declara que depende de la duración y no se ha medido. |
| Conservar trazabilidad T1–T13 y criterios históricos; no introducir algoritmo o complejidad injustificados. | §§2, 5.1, 9 y 12 preservan baseline, no ejecución y alcance. El historial T1–T13 está enlazado al commit 0.3; no se redefine un PASS. |

## 11. Comparación incremental y procedimientos históricos

La finalidad comparativa T2 se conserva sin modificar el baseline ni asumir ganador: en una futura ejecución autorizada, ejecutar el baseline protegido y MQR Stereo 0.3 en directorios separados, con el mismo Mix y pares sintéticos/hash cuando la configuración sea aplicable, y comparar máscaras, candidatos y métricas descriptivas. Una diferencia documenta comportamiento distinto, no superioridad acústica. T12 conserva el objetivo de coste incremental **de MQR Stereo** y el contraste histórico `0.3-baseline` en el entorno informado; una estimación lógica no se declara medición.

Los procedimientos y criterios históricos completos (entradas sintéticas, pasos, resultado esperado, PASS y fallo) se preservan en las secciones T1–T13 del plan 0.3 enlazadas individualmente en §12. No se sustituyen por criterios nuevos ni se ejecutan en esta revisión.

## 12. Matriz histórica T1–T13

Los títulos y objetivos se reproducen conforme al plan 0.3, §16. Cada enlace conduce a la sección histórica completa del test, incluidos procedimiento y criterios PASS/fallo. La columna de 0.7.2 es trazabilidad/evidencia futura; el estado de todos continúa `NOT_EXECUTED`.

| ID y título histórico exacto | Objetivo histórico exacto | Trazabilidad 0.7.2 / evidencia futura | Procedimiento y criterios históricos | Estado |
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

La decisión de certificación indicada primero en esta tabla está **comunicada por el propietario y no se reabre**. Las filas siguientes son otras decisiones reservadas; se expresan como opciones con consecuencias, no como elecciones ya hechas.

| Decisión | Opciones y consecuencias | Recomendación técnica para adjudicación |
|---|---|---|
| `MISALIGNED`/`UNKNOWN` y exploración | Decisión comunicada: ambos bloquean certificación por defecto. Una exploración excepcional requiere autorización expresa, alcance identificable y siempre es no certificable. No se atribuyen fecha, acta ni ID que no fueron proporcionados. | Mantener exactamente esta regla; no reabrirla ni ampliarla por inferencia. |
| ¿Dos canales obligatorios en Mix y cada guía? | A) Exigir dos canales en todos los activos: encaja con cálculo L/R independiente, pero es más restrictivo que la admisión histórica de mono. B) Permitir mono conforme a la historia: requiere adjudicar expresamente su relación con L/R; sin una asignación aprobada no hay certificación estéreo. Ninguna opción autoriza duplicar o downmixear automáticamente. | Para una variante cuya afirmación central es independencia L/R, recomendar el requisito estricto de dos canales; queda pendiente de aceptación del propietario y no se adopta aquí como regla aprobada. |
| ¿Qué acredita orientación L/R? | A) Declaración del manifiesto: fácil de producir, no acredita contenido. B) Atestación de fuente/autor vinculada al hash exacto: aporta procedencia, pero su autoridad debe aceptarse. C) Evidencia externa de sesión/exportación/inventario vinculada al activo: más trazable, puede faltar o discrepar y requiere una política de confianza. | Exigir registro reproducible de la fuente, emisor y hash al que se refiere; no seleccionar unilateralmente una fuente externa como suficiente. Si falta una fuente que el propietario acepte, conservar `UNKNOWN`. |
| Efecto final de `ERROR` y `WARNING` | A) `ERROR` aborta preflight/admisión; `WARNING` permite procesar, pero no certifica automáticamente. B) Definir otra política, con ejemplos de combinaciones L/R y autorización. Aceptar errores o warnings para certificación sin regla explícita puede ocultar problemas; abortar todo reduce disponibilidad. | Fail-closed para error real; mantener cualquier warning visible y no certificar automáticamente hasta que se apruebe su efecto. La precedencia §6.3 es propuesta de resumen, no aprobación de todas las acciones. |
| Corrida completa frente a subconjunto de parejas | A) Rechazar corrida normal si alguna pareja declarada no cumple. B) Permitir un subconjunto, pero congelarlo antes de consenso y aplicarlo igual a L/R; registrar IDs excluidos y causa. El filtrado distinto por canal cambia el conjunto del consenso y puede modificar el lado intacto. | No eliminar parejas silenciosamente; preferir todas las parejas declaradas elegibles o un subconjunto explícito/fijo para ambos canales antes del cálculo. La opción final queda pendiente. |
| Umbral futuro para pico débil pero único | A) Conservar el criterio estructural de §6.2 sin umbral nuevo. B) Adoptar un criterio de correlación/prominencia con tolerancia, lo cual cambia T7 y necesita fundamento y aprobación. | No añadir un umbral nuevo en 0.7.2; mantener como pendiente cualquier cambio futuro. |
| Cambios a formatos/subtipos históricos | A) Mantener listas distintas del baseline. B) Ampliar/restringir con aprobación y evidencia separadas. | Mantener las listas históricas documentadas en §2.1; no igualar reglas por conveniencia. |

No se designa un consenso ganador ni un método predeterminado experimental: cada corrida futura declarará y reportará el método seleccionado. No se impone un RSS universal. No se adjudican aquí tolerancias nuevas ni se modifica el criterio histórico T8.

## 14. Estado y límites de autorización

- Esta especificación es una consolidación documental para revisión/adjudicación del propietario; **no** declara implementación ni aprobación de implementación.
- Baseline, EVO, v3, `main` y documentos históricos permanecen sin modificación. El cambio de publicación previsto es únicamente este archivo nuevo.
- No se ejecutaron código del proyecto, motores, self-tests, oráculos, T1–T13, pruebas, benchmarks ni procesamiento de audio. No se midieron RSS, calidad perceptual ni liberación real de recursos.
- `T1–T13=NOT_EXECUTED`; `UNKNOWN` y `NOT_VERIFIED` se mantienen donde corresponden; no se declara ningún `PASS`.
- No se realizó resampling, downmix, alteración de señal ni cambio arquitectónico. La aprobación documental futura, si ocurre, no autoriza por sí sola implementar, probar, ejecutar ni certificar.
