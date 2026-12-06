# Auditoría documental de cierre independiente — MQR Stereo 0.7.1

## 1. Identidad y control de fuentes

- **Repositorio:** `arielwilliam1986-source/SDV-SDI_SGM`.
- **Fecha de revisión:** `2026-12-05` (UTC).
- **Rama de trabajo:** `arena/4da09b39-sdv-sdi-sgm`.
- **HEAD al comenzar esta auditoría:** `a51505b848227412753b8ed56b07e3d1b303eb66`; padre `1d953cdec96c225c5ec32f223a4a6a879bf01fd5`.
- **`main` observado:** `b64f15ae8b28e46eef3c024dc62c85fe27c69494`.
- **Fuente auditada:** `/tmp/arena-coding-uploads/MQR STEREO EXPERIMENTAL v7-2.md`.
- **Identidad declarada:** `MQR STEREO 0.7.1 — ESPECIFICACIÓN TÉCNICA CORREGIDA` (S, líneas 1–8).
- **SHA-256 de la fuente:** `2b3dd8b583372e2ff1597c1f30b39ac0157de0eaf583f95b3fd9206176561322`.
- **Límite de lectura:** las secciones técnicas 1–19 ocupan las líneas 1–804. El bloque `ENCARGO — REVISIÓN DE CIERRE` de las líneas 806–860 se trató como instrucciones de esta revisión, no como un requisito técnico de la especificación.
- **Auditoría Arena 0.7 contrastada:** commit `a51505b848227412753b8ed56b07e3d1b303eb66`; informe `Proyecto SDV-SDI_SGM/experimental_design/MQR_STEREO_EXPERIMENTAL_0_7_AUDITORIA_INDEPENDIENTE.md`, SHA-256 `6361eacd886217c5c9a8cccf4182b629723fda2d5f5e2b1be40f002b26ade97d`.
- **Referencia CodeRabbit 0.7 indicada por el encargo:** `290f36dd9ff48c0856fe13577ee4bcf9fced22f4`. **No verificada:** no está en los objetos ni referencias locales; no aparece en `git ls-remote`; la consulta del endpoint de commits de GitHub para ese SHA respondió `No commit found` (HTTP 422), y no se encontró una PR MQR/CodeRabbit asociada en las referencias consultadas. Esto no demuestra que el commit no exista en otro repositorio o contexto; significa que aquí no fue posible inspeccionar su contenido. No se le atribuyen conclusiones.
- **Baseline protegido:** `Proyecto SDV-SDI_SGM/sdv_sdi_mqr_engine.py`. SHA-256 real `5990ebe41177b62c57290a7b95a4a0408774878a7217341c40ab87d53737a479`. Coincide en las tres apariciones del adjunto (S, líneas 6, 585 y 812) y con el archivo del checkout.
- **Plan histórico T1–T13:** `Proyecto SDV-SDI_SGM/experimental_design/MQR_STEREO_EXPERIMENTAL_0_3_ESPECIFICACION_TECNICA.md`, SHA-256 `3d30df67afb4737ae7c3732c709d8c92c64590262b330fb9777edb26b72b061f`.
- **Estados de esta revisión:** `REVIEW_COMPLETE — IMPLEMENTATION_NOT_EXECUTED`; T1–T13, pruebas, motores y oráculos `NOT_EXECUTED`; audio `AUDIO_NOT_PROCESSED`; certificación `NOT_GRANTED`.

## 2. Dictamen

# `NOT_READY_FOR_DOCUMENTARY_APPROVAL`

0.7.1 resuelve de forma sustancial varios defectos de 0.7: separa los roles Vocal/Instrumental y sus longitudes, cierra D1 con `K_pair=min(K_v,K_i)` y máscara neutral que permanece en el consenso, especifica el complemento después del consenso, el caso `P=1`, la cardinalidad de parejas, la convención y redondeo de alineación, los estados de métricas, el inventario individual de las once llamadas `mono_downmix()` y una matriz por T1–T13. También incorpora la condición correcta para afirmar conservación de fase y distingue estimación lógica de RSS.

El documento todavía no satisface todos sus propios criterios de aceptación: el tratamiento de `UNKNOWN` y la matriz final de admisión no son completamente reproducibles; se conserva como aprobada una decisión propietaria sin referencia auditable; el manifiesto no contiene aún tipos/listas admisibles suficientes para validación determinista; y la estrategia concreta de memoria de la nueva alineación por canal queda como recomendación para la implementación. Por separado, no se pudo verificar el commit CodeRabbit citado. Estos límites son documentales; no son resultados experimentales ni implican que una prueba haya fallado.

## 3. Método y alcance

Se compararon estáticamente los bytes del adjunto 0.7.1, el informe Arena 0.7 publicado en el commit indicado, el baseline identificado por SHA-256 y el plan histórico 0.3. Se revisaron también las referencias de continuidad versionadas 0.4–0.6 en el checkout. Las citas `S` se refieren a las líneas del adjunto original; su SHA-256 identifica exactamente el material revisado. `A7` refiere al informe Arena 0.7; `B` al baseline; `P03` al plan histórico.

No se ejecutó código del proyecto, motores, self-tests, T1–T13, pruebas, benchmarks ni oráculos. No se procesó audio. No se modificaron el baseline, EVO, v3, `main` ni documentos históricos. El contraste del motor fue lectura estática de fuente y hashes; no es evidencia dinámica de comportamiento, memoria, calidad o liberación de recursos.

Las etiquetas `RESOLVED` y `PARTIALLY_RESOLVED` describen el cierre documental de los hallazgos de A7, no aprobación del propietario ni PASS de pruebas. Las decisiones que el borrador deja pendientes se conservan como pendientes.

### Referencias de línea

| Ref. | Fuente | Uso |
|---|---|---|
| S | Adjunto `MQR STEREO EXPERIMENTAL v7-2.md`, SHA `2b3dd8b5…76561322` | Secciones técnicas 1–19; líneas del archivo original. |
| A7 | Informe Arena 0.7, commit `a51505b848227412753b8ed56b07e3d1b303eb66`, SHA `6361eacd…6ade97d` | Hallazgos H01–H11 y sus correcciones mínimas. |
| B1 | `sdv_sdi_mqr_engine.py`, líneas 218–242, 249–263 y 445 | Formatos, STFT, precisión, máscara, cardinalidad y definición de downmix. |
| B2 | Baseline, líneas 1015–1037 y 1075–1144 | Geometría STFT y normalización/ciclo OLA documentados en el código. |
| B3 | Baseline, líneas 1166–1175 y 1350–1412 | Máscara individual, confianza/desacuerdo y consenso históricos. |
| B4 | Baseline, líneas 2148–2159 y 2320–2393 | K por guía, neutralización D1 y participación de todas las máscaras en consenso. |
| B5 | Baseline, líneas 853–931 | Estimador mono histórico, convención, redondeo y umbrales. |
| B6 | Baseline, llamadas directas en líneas 885, 887, 952, 1805–1807, 2325–2326 y 2556–2558 | Verificación del inventario de once sitios. |
| P03 | Especificación 0.3, §16, líneas 403–523 | Títulos, objetivos y estados históricos T1–T13. |

## 4. Estado de los once hallazgos de Arena 0.7

| ID de A7 | Estado | Evidencia 0.7.1 y evaluación de cierre |
|---|---|---|
| **H01 — Dimensiones, roles y longitudes** | `RESOLVED` | S §§2.2–3 (líneas 49–106) separa V/I, declara `N[p,V]` y `N[p,I]`, mantiene canales y parejas como ejes distintos y limita el consenso a P. Las formas se presentan como contratos lógicos, no como una matriz densa que exija longitudes iguales. |
| **H02 — Cobertura de pareja D1** | `RESOLVED` | S §5 (líneas 212–254) define `K(N)`, `K_v`, `K_i`, `K_pair=min(K_v,K_i)`, rechazo `N=0`, neutralización vocal/instrumental a 0.5 fuera de cobertura y permanencia de cada pareja neutralizada en P. Coincide con la regla estática observada en B4. |
| **H03 — Alineación, redondeo y admisión** | `PARTIALLY_RESOLVED` | S §§7.1–7.4 (líneas 315–409) ya especifica eje pareja×rol×canal, estimador histórico aplicado por canal, convención de signo, `int(round(sub))`, empate a par y umbrales 1/441/442; conserva los cuatro estados sin permitir que un canal oculte al otro. Sigue pendiente una regla operativa reproducible para distinguir `UNKNOWN` (p. ej. “correlación no discriminante/evidencia ambigua”) de una clasificación válida; además la precedencia y sus efectos por etapa siguen expresamente como propuesta pendiente del propietario. |
| **H04 — Procedencia de decisión propietaria** | `PARTIALLY_RESOLVED` | S §7.4 (línea 386) delimita mejor la decisión alegada —bloqueo de certificación por defecto para `MISALIGNED`/`UNKNOWN`; excepción solo exploratoria— y separa la precedencia futura pendiente (líneas 388–409). Sin embargo, no identifica fecha, autoridad, acta, versión ni artefacto de aprobación, y §17 (línea 773) dice que no se reabre. La referencia CodeRabbit indicada no fue recuperable y no puede corroborarla. |
| **H05 — Manifiesto/T13** | `PARTIALLY_RESOLVED` | S §§8 y 15 (líneas 411–522 y 721–744) añade hashes SHA-256 de activos y salidas, P, roles, parámetros, orden/procedencia L/R, estados y validaciones. Aun así, §8.5 deja el JSON Schema para el artefacto de implementación; la especificación no fija tipos JSON y listas/enums completos —incluidos subtipos admitidos y versiones válidas de `schema_version`— aunque §8.2 exige pertenecer a una lista definida por la especificación. La validación determinista que promete §8 (línea 413) no queda completamente reproducible desde el texto actual. |
| **H06 — Matriz individual T1–T13** | `RESOLVED` | S §14 (líneas 700–719) incorpora una fila por test, conserva títulos/objetivos históricos y relaciona cada ID con secciones, evidencia futura y `NOT_EXECUTED`. No reemplaza los procedimientos y criterios completos que siguen en P03; no los presenta como ejecutados ni como PASS. |
| **H07 — Inventario de `mono_downmix()`** | `RESOLVED` | S §10 (líneas 583–604) enumera los once sitios, función, línea, propósito y tratamiento. Las ubicaciones concuerdan con B6: 885, 887, 952, 1805–1807, 2325–2326 y 2556–2558. La definición en 445 no se cuenta como llamada. |
| **H08 — Fórmulas/estados de métricas y desacuerdo** | `RESOLVED` | S §§6.1–6.3 y 11 (líneas 266–313 y 606–661) especifica `c_k`, pesos, desviación poblacional, confianza diagnóstica, residuo por canal, energías/RMS estéreo, SNR agregado desde energías y estados `VALID`/`NOT_CALCULABLE`/`ERROR`/`UNKNOWN`; prohíbe promediar SNR en dB. No presenta esas métricas como calidad perceptual ni como resultados medidos. |
| **H09 — No finitos/overflow** | `RESOLVED` | S §4.3 (líneas 140–164) exige magnitudes, parámetros y resultados finitos, rango `[0,1]`, error localizado y prohíbe convertir valores no finitos en máscaras neutrales. Un resultado no finito —incluido el producido por overflow— no queda autorizado como dato válido. |
| **H10 — Condición de fase** | `RESOLVED` | S §4.6 (líneas 188–197) limita correctamente la igualdad de fase a `X != 0` y máscara positiva; niega que eso garantice por sí solo coherencia intercanal, espacialidad perceptual o calidad. |
| **H11 — Memoria de alineación L/R** | `PARTIALLY_RESOLVED` | S §§9.2–9.4 (líneas 550–581) reconoce que el estimador histórico concatena bloques y exige documentar la extensión L/R, añade una recomendación de procesar una combinación a la vez y distingue payload lógico de RSS. No selecciona, sin embargo, si la alineación nueva materializa señales completas o usa buffers acotados/streaming; “se recomienda” y “se podrá” no son una estrategia obligatoria. |

## 5. Correcciones mínimas que siguen abiertas

### H03 — Criterio de `UNKNOWN` y cierre de admisión

- **Evidencia:** S líneas 346–373 asigna estados y distingue en términos semánticos `UNKNOWN` de `ERROR`, pero no fija cómo se decide que la correlación es “discriminante” o que la evidencia es “ambigua”. Las líneas 388–409 reconocen que la matriz completa y sus efectos aún requieren aprobación.
- **Corrección mínima:** documentar un criterio determinista para producir `UNKNOWN` (sin confundirlo con `ERROR`) y mantener la matriz de cuatro etapas marcada como `PENDIENTE DE APROBACIÓN` hasta que el propietario resuelva su precedencia. No interpretar la propuesta como decisión aprobada ni como autorización de certificación.

### H04 — Registro verificable de la aprobación alegada

- **Evidencia:** S línea 386 usa `DECISIÓN APROBADA POR EL PROPIETARIO`; no incluye referencia de procedencia. La línea 773 indica que no se reabre. A7 H04 pidió citar autoridad, fecha, versión y alcance o degradar la afirmación a no verificada.
- **Corrección mínima:** enlazar un registro identificable de aprobación con autoridad, fecha, versión y alcance exacto; si no existe evidencia disponible, cambiar el estado a `NO VERIFICADO / PENDIENTE DE APROBACIÓN` y añadir su confirmación/ratificación a §17. No se invalida ni se aprueba aquí la decisión alegada.

### H05 — Tipos y listas completas del manifiesto

- **Evidencia:** S líneas 471–485 exige campos “conocidos”, parámetros permitidos y formato/subtipo dentro de una lista, pero no publica todas esas listas o tipos; líneas 506–522 difiere el JSON Schema a la implementación.
- **Corrección mínima:** completar en un artefacto documental versionado —puede ser JSON Schema o una tabla normativa equivalente— los tipos, cardinalidades, enums y rangos de cada campo; enumerar los formatos/subtipos exactos o expresar explícitamente la regla baseline para cada rol; declarar las versiones de esquema admitidas. No es necesario implementar un validador para resolver la ambigüedad documental. Mantener como pendientes las decisiones propietarias sobre la admisión estéreo más estricta y las fuentes suficientes para atestiguar L/R.

### H11 — Estrategia explícita de memoria del estimador por canal

- **Evidencia:** S líneas 563–567 describe el comportamiento mono del baseline y reconoce la necesidad de documentar la variante, pero solo recomienda/permite una estrategia por combinación.
- **Corrección mínima:** elegir y registrar si la estimación por canal conserva señales completas o utiliza buffers acotados/streaming, y declarar qué resultados se retienen por pareja/canal y durante cuánto tiempo. No se requiere fijar un umbral RSS universal ni presentar estimaciones lógicas como mediciones.

## 6. Contradicciones nuevas, consistencia y complejidad

- **No se encontró contradicción algebraica nueva** entre la máscara vocal, el complemento instrumental posterior al consenso, la aplicación al Mix complejo del mismo canal y la regla D1. La forma de `K(N)` coincide con `FramePlan.K` del baseline (B2, líneas 1022–1037); `K_pair` como mínimo de las guías corresponde a la neutralización histórica (B4).
- **Alineación:** signo, `int(round(sub))`, redondeo de empate a par y límites enteros a 44.100 Hz concuerdan con el código histórico (B5). El baseline calcula alineación sobre downmix mono; 0.7.1 lo reconoce y propone la extensión por canal, sin afirmar que ya esté implementada. Lo pendiente de `UNKNOWN`/precedencia es falta de cierre, no una contradicción matemática.
- **STFT/OLA y precisión:** sample rate, FFT permitidas/default, hop default, Hann periódica, centrado/padding, float64/complex128, mapas históricos float32 y WAV FLOAT son coherentes con B1/B2. El texto no proclama COLA universal: exige declarar combinaciones FFT/hop y verificar normalización en las muestras emitidas (S §§4.1, 4.7 y 9.1). La condición de dos canales para todos los activos sí es más estricta que la admisión histórica mono, pero está identificada expresamente como `PENDIENTE DE APROBACIÓN`; no se trata como una decisión aprobada.
- **Fase y métricas:** la condición de fase ahora es correcta y no se infiere preservación espacial. La precisión de §9 distingue float64/complex128, memmaps float32 y WAV FLOAT; la OLA se valida por canal y tras releer WAV, sin afirmar COLA universal. T8/T9 siguen `NOT_EXECUTED`. Los umbrales numéricos históricos de T8 permanecen en P03 (complemento preguardado ≤1e-12, mapas float32 ≤1e-7, OLA ≤1e-12 y comparación WAV con cuantización float32 esperada); 0.7.1 no los sustituye ni declara pruebas. Las métricas son contratos futuros, no resultados ni garantías de calidad. La tabla T1–T13 no altera los IDs de P03.
- **Requisitos y complejidad:** no se añade un algoritmo de separación, suavizado, halo ni compensación de escala. La separación por canal responde al objetivo estéreo; hashes, estados de orientación, métricas por canal y registro de recursos son trazabilidad proporcional. No se impone RSS universal ni se declara liberación de recursos demostrada.
- **Referencia CodeRabbit:** la ausencia del objeto/referencia consultable impide certificar que se contrastó el contenido de esa auditoría. Se deja `NOT_VERIFIED`; no se inventan hallazgos ni se usa la ausencia como evidencia de que CodeRabbit no revisó el documento.

## 7. Decisiones que permanecen reservadas al propietario

1. **Confirmación de la decisión alegada sobre `MISALIGNED`/`UNKNOWN`:** aportar el registro/alcance verificable o ratificarla de forma identificable. Hasta entonces, no tratar la frase “DECISIÓN APROBADA” como evidencia auditada.
2. **Requisito de dos canales para Mix y ambas guías:** aprobar o rechazar expresamente la condición más estricta que la admisión mono histórica.
3. **Precedencia final de estados:** resolver efecto de `ERROR`, `MISALIGNED`, `UNKNOWN`, `WARNING` y `ALIGNED` en inicio, admisión de pareja, elegibilidad de evaluación y certificación, e identificar el criterio reproducible para `UNKNOWN`; conservar el bloqueo de certificación ya declarado solo como afirmación pendiente de corroboración.
4. **Procedencia L/R:** decidir qué fuentes/evidencia bastan para declarar o atestiguar orientación y cómo registrar discrepancias; no inferirla desde el orden escrito solamente.
5. **Formatos/subtipos:** aprobar cualquier ampliación o restricción que se aparte de las capacidades baseline; la especificación aún debe documentar la lista efectiva.
6. **Criterios cuantitativos:** aprobar únicamente si se propone cambiar criterios históricos T8/T9. La auditoría no ejecuta ni cambia esos criterios.

No se solicita elegir un consenso ganador. No hace falta fijar un RSS universal sin entorno objetivo y medición autorizada.

## 8. Cierre y límites

- **Dictamen:** `NOT_READY_FOR_DOCUMENTARY_APPROVAL`.
- **Hallazgos Arena 0.7:** H01, H02, H06–H10 `RESOLVED`; H03–H05 y H11 `PARTIALLY_RESOLVED`.
- **CodeRabbit 0.7:** referencia declarada `NOT_VERIFIED` en el checkout/repo consultado.
- **Baseline:** SHA-256 verificado; sin cambios.
- **T1–T13, pruebas, motores, oráculos y benchmarks:** `NOT_EXECUTED`.
- **Audio:** `AUDIO_NOT_PROCESSED`.
- **Implementación/certificación:** `NOT_GRANTED`.
- **Cambios fuera del informe:** ninguno. Esta auditoría no autoriza ni implementa las correcciones pendientes.
