# Informe técnico consolidado — Hallazgo F (F-A/F-B)

**Corte:** 2026-12-05
**Proyecto:** SDV-SDI_SGM
**Conclusión global:** `UNKNOWN`
**Estado de esta consolidación:** revisión documental, hashes estáticos y registro de evidencia de ejecución examinada en conversaciones de auditoría previas. No se ejecutaron motores ni pruebas nuevas; no se reprodujo ninguna corrida.

## 1. Conclusión ejecutiva

Se conservan los resultados `PASS_LIMITED` F-A/F-B de Base, v3, Hardened, EVO y MQR, distinguiendo el nivel de evidencia disponible para cada uno. Para v3, la auditoría reporta que el contenido de `harness_report.json` de `FA_FB_V3_20261205_03` se extrajo y examinó durante la conversación: se revisaron los datos comunicados de entorno, dos pasadas, cobertura, excepciones, cadenas, cierres SoundFile y veredictos F-A/F-B. El JSON original no está archivado en el repositorio consultado. El SHA-256 del reporte fue comunicado por el usuario desde Termux y figura en la adenda/anexo; al no estar el JSON primario en este checkout, no se recalculó ni verificó independientemente aquí. La corrida no se reprodujo independientemente. El commit de código asociado, `030451cac69bd5a941ab7d55db6fb6924c15af77`, no contiene ese artefacto.

Para Base, Hardened, EVO y MQR se conservan los resultados reportados y el hecho de que sus resúmenes técnicos fueron examinados previamente; eso no sustituye sus informes originales ni demuestra una reproducción independiente. No se localizaron en el checkout los JSON primarios de Base, Hardened, EVO y MQR. Sus SHA-256 fueron reportados externamente por el usuario desde Termux y se conservan en la adenda/anexo; no se recalcularon ni verificaron independientemente aquí. Esta limitación de archivo no afirma que esas pruebas no ocurrieron. Ningún `PASS_LIMITED` se eleva a `PASS`; el Hallazgo F global permanece `UNKNOWN` por alcance y trazabilidad incompletos, incluidos recursos nativos, descriptores y mappings del kernel.

## 2. Base de evidencia y método documental

Se consultaron el snapshot fuente `b64f15ae8b28e46eef3c024dc62c85fe27c69494`, el manifiesto de hashes de fuentes de Fase 1B, los documentos existentes de análisis/validación y el commit v3 `030451cac69bd5a941ab7d55db6fb6924c15af77` en la rama de trabajo.

Los SHA-256 de los cinco archivos baseline se calcularon por lectura estática del checkout y coinciden con `SDV-SDI_FASE_1B_ENTREGA/hashes/FUENTES_SHA256.txt`. Una comparación estática de rutas confirma que los cinco archivos no difieren entre el snapshot `b64f15a` y el commit v3 `030451c`. Esto establece identidad de archivo para esos snapshots; no valida la procedencia de una ejecución ni el estado de recursos tras ella. Los informes de Fase 1B encontrados tratan principalmente consenso, alineación, coherencia y resultados sintéticos del proyecto; no constituyen por sí mismos informes dinámicos de vida de objetos F-A/F-B.

El commit v3 citado corresponde a documentación y pruebas aisladas del harness. Incluye un informe de diseño/limitaciones y la guía prevista para Termux, pero no contiene el ID de ejecución indicado, el archivo original `harness_report.json`, stdout/stderr ni un manifiesto SHA-256 de los resultados de Termux. Por separado, la auditoría independiente reporta que extrajo y examinó el contenido de ese JSON durante la conversación: entorno, dos pasadas, cobertura, excepciones, cadenas, cierres SoundFile y veredictos F-A/F-B. Por tanto, **la evidencia de ejecución fue examinada en conversación**, aunque el JSON primario no esté archivado en el checkout; el SHA-256 reportado externamente consta en la adenda/anexo y no se recalculó ni verificó independientemente aquí. La reproducción independiente de esa corrida no se realizó..

El informe técnico del commit está marcado `NO APROBADO` para auditoría independiente y declara `NOT_EXECUTED` para su sesión de desarrollo: describe trece pruebas aisladas con objetos falsos, no una ejecución del motor, harness o audio real en esa sesión. También menciona como antecedente no verificado/no reproducido un reporte de dos llamadas en Android 16/API 36 con `StopIteration` y retorno normal; sin un vínculo primario, no se equipara ese antecedente con `FA_FB_V3_20261205_03`. El informe deja explícito que recursos nativos, descriptores y mappings no fueron inspeccionados. Estas declaraciones sobre la sesión de desarrollo no niegan la corrida externa reportada.

Para Base, Hardened, EVO y MQR, la información previa incluye resúmenes técnicos examinados durante la conversación. Se conservan como evidencia secundaria revisada, separada de los resultados reportados, pero los SHA-256 constan en la adenda/anexo como valores reportados externamente, no recalculados independientemente en este checkout; tampoco se presentan esos resúmenes como informes originales archivados o reproducciones independientes.

## 3. Estado por motor

| Motor | Resultado comunicado | Evidencia técnica examinada en conversación | JSON primario en el checkout | SHA-256 reportado externamente | Reproducción independiente |
|---|---|---|---|---|---|
| Base | F-A/F-B `PASS_LIMITED` | Resumen técnico previamente examinado; no se equipara con el informe primario | JSON primario no localizado en el checkout | Reportado desde Termux; no re-verificado aquí | `NOT_PERFORMED` |
| v3 | F-A/F-B `PASS_LIMITED` | Contenido del `harness_report.json` extraído y examinado: datos de entorno, dos pasadas, cobertura, excepciones, cadenas, cierres SoundFile y veredictos F-A/F-B | JSON primario no localizado en el checkout | Reportado desde Termux; no re-verificado aquí | `NOT_PERFORMED` |
| Hardened v3.1.1 | F-A/F-B `PASS_LIMITED` | Resumen técnico previamente examinado; no se equipara con el informe primario | JSON primario no localizado en el checkout | Reportado desde Termux; no re-verificado aquí | `NOT_PERFORMED` |
| EVO | F-A/F-B `PASS_LIMITED` | Resumen técnico previamente examinado; no se equipara con el informe primario | JSON primario no localizado en el checkout | Reportado desde Termux; no re-verificado aquí | `NOT_PERFORMED` |
| MQR | F-A/F-B `PASS_LIMITED` | Resumen técnico previamente examinado; no se equipara con el informe primario | JSON primario no localizado en el checkout | Reportado desde Termux; no re-verificado aquí | `NOT_PERFORMED` |

La falta de los JSON primarios en el checkout es una brecha de archivo y trazabilidad; no demuestra que la prueba no se ejecutó. Los hashes reportados externamente constan por separado en la adenda/anexo y no se verificaron independientemente aquí. Los resúmenes conversacionales son evidencia secundaria, no sustitutos de los originales ni de una reproducción independiente.

### Base

- **Resultado comunicado:** F-A `PASS_LIMITED`, F-B `PASS_LIMITED`.
- **Fuente:** `MOTOR_SEP_SDV-SDI.py`; SHA-256 estático `896d3b32446ad8a8fab95506acc38a5ef60ec828162e88fe097b912b8d1bf9e0`.
- **Resumen técnico previamente examinado:** se conserva como evidencia secundaria revisada en la conversación; no se trata como JSON/log original ni se recrean detalles que no están archivados aquí.
- **JSON primario:** no localizado en el checkout. **SHA-256:** reportado desde Termux y listado en la adenda/anexo; no recalculado ni verificado independientemente aquí.
- **ID/commit de corrida:** no consignados en los artefactos consultados. Esto no afirma que la prueba no se haya ejecutado.
- **Reproducción independiente:** `NOT_PERFORMED`; alcance/limitaciones de la corrida no ampliados más allá del resumen revisado.

### v3

- **Resultado examinado:** F-A `PASS_LIMITED`, F-B `PASS_LIMITED` en el contenido del reporte de la corrida revisado durante la conversación de auditoría; no se eleva a `PASS` global.
- **Ejecución:** `FA_FB_V3_20261205_03`.
- **Commit de código asociado comunicado:** `030451cac69bd5a941ab7d55db6fb6924c15af77`. El commit existe, pero no contiene el JSON original ni el log Termux de la corrida.
- **Fuente baseline:** `MOTOR_SEP_SDV-SDI_v3.py`; SHA-256 estático `a0550a01cefb1095a0086824e1accfe1d7909b717ff1804920ae6c24d8d8487e`.
- **Evidencia de ejecución examinada:** el contenido de `harness_report.json` fue extraído y revisado durante la conversación de auditoría. Se verificaron los datos comunicados de entorno, las dos pasadas, la cobertura, las excepciones, las cadenas, los cierres SoundFile y los veredictos F-A/F-B. Esta evidencia conversacional está disponible como antecedente de revisión, aunque el archivo original no esté archivado aquí.
- **JSON primario:** `harness_report.json` no localizado en el repositorio/checkout consultado. **SHA-256:** reportado desde Termux y listado en la adenda/anexo; no recalculado ni verificado independientemente aquí. No se afirma que el JSON o la corrida no existan fuera del checkout.
- **Reproducción independiente:** `NOT_PERFORMED`.
- **Limitaciones documentadas del harness v3:** las conclusiones se limitan a objetos weakrefables, owners y cadenas de buffers seleccionados, al comportamiento Python expuesto por SoundFile y a los code objects instrumentados. El informe indica que el recurso nativo de libsndfile es `UNKNOWN_NOT_INSPECTED`; no se inspeccionan descriptores (`/proc/self/fd`) ni mappings del kernel (`/proc/self/maps`). No se abarca el grafo completo de referencias, todos los temporales ni funciones no instrumentadas. `global_engine_status` está fijado a `UNKNOWN`.
- **Entorno de la corrida:** los datos de entorno fueron examinados en la conversación de auditoría; no se hizo nueva comprobación ni reproducción en esta consolidación. Los requisitos escritos en la guía (Android API 36, Termux/aarch64 y versiones de Python, NumPy y SoundFile) son las precondiciones del diseño y no sustituyen ese contenido examinado.

### Hardened v3.1.1

- **Resultado comunicado:** F-A `PASS_LIMITED`, F-B `PASS_LIMITED`.
- **Fuente:** `MOTOR_SEP_SDV-SDI_v3.1.1_Hardened_Final.py`; SHA-256 estático `5141fb5005656db1f6b2ede6165dbc77e6f74375a77e9db2570e69d8c6409dbd`.
- **Resumen técnico previamente examinado:** se conserva como evidencia secundaria revisada en la conversación; no se presenta como el informe primario ni se inventan valores que no estén archivados aquí.
- **JSON primario:** no localizado en el checkout. **SHA-256:** reportado desde Termux y listado en la adenda/anexo; no recalculado ni verificado independientemente aquí.
- **ID/commit de corrida:** no consignados en los artefactos consultados; esto no afirma que la prueba no se ejecutara.
- **Reproducción independiente:** `NOT_PERFORMED`; las limitaciones documentales de la corrida no se amplían más allá del resumen revisado.

### EVO

- **Resultado comunicado:** F-A `PASS_LIMITED`, F-B `PASS_LIMITED`.
- **Fuente:** `MOTOR_SEP_SDV-SDI_EVO.py`; SHA-256 estático `003e698e187b6d6286c39a4f461e924420544ee4bf59c0b66a72258efc35774f`.
- **Resumen técnico previamente examinado:** se conserva como evidencia secundaria revisada en la conversación; no se presenta como el informe primario ni se inventan valores que no estén archivados aquí.
- **JSON primario:** no localizado en el checkout. **SHA-256:** reportado desde Termux y listado en la adenda/anexo; no recalculado ni verificado independientemente aquí.
- **ID/commit de corrida:** no consignados en los artefactos consultados; esto no afirma que la prueba no se ejecutara.
- **Reproducción independiente:** `NOT_PERFORMED`; las limitaciones documentales de la corrida no se amplían más allá del resumen revisado.

### MQR

- **Resultado comunicado:** F-A `PASS_LIMITED`, F-B `PASS_LIMITED`.
- **Fuente:** `sdv_sdi_mqr_engine.py`; SHA-256 estático `5990ebe41177b62c57290a7b95a4a0408774878a7217341c40ab87d53737a479`.
- **Resumen técnico previamente examinado:** se conserva como evidencia secundaria revisada en la conversación; no se presenta como el informe primario ni se inventan valores que no estén archivados aquí.
- **JSON primario:** no localizado en el checkout. **SHA-256:** reportado desde Termux y listado en la adenda/anexo; no recalculado ni verificado independientemente aquí.
- **ID/commit de corrida:** no consignados en los artefactos consultados; esto no afirma que la prueba no se ejecutara.
- **Reproducción independiente:** `NOT_PERFORMED`; las limitaciones documentales de la corrida no se amplían más allá del resumen revisado.

La tabla legible de los cinco resultados está en [MATRIZ_COMPARATIVA_FA_FB.md](MATRIZ_COMPARATIVA_FA_FB.md). Las referencias y los hashes se enumeran en [INDICE_EVIDENCIAS_HALLAZGO_F.md](INDICE_EVIDENCIAS_HALLAZGO_F.md).

## 4. Recursos y estados aún no inspeccionados

| Categoría | v3 según informe del harness | Base / Hardened / EVO / MQR según evidencia localizada | Estado para el Hallazgo F |
|---|---|---|---|
| Recursos nativos de bibliotecas, incluido libsndfile | `UNKNOWN_NOT_INSPECTED` | `NOT_VERIFIED`; no se localizó en el checkout un informe original que documente si se inspeccionaron | `UNKNOWN` |
| Descriptores de archivo del proceso / kernel | No inspeccionados; `/proc/self/fd` no sondeado | `NOT_VERIFIED` | `UNKNOWN` |
| Mappings del kernel / `/proc/self/maps` | No inspeccionados | `NOT_VERIFIED` | `UNKNOWN` |
| Grafo completo de referencias y temporales internos de bibliotecas | Fuera del alcance descrito del harness v3 | `NOT_VERIFIED` | `UNKNOWN` |

`NOT_VERIFIED` significa que el conjunto documental disponible no permite confirmar la observación. No significa que el recurso exista, esté liberado o haya sido revisado en la ejecución original.

## 5. Brechas necesarias para resolver el Hallazgo F global

1. **Artefactos primarios por motor:** incorporar los JSON originales que faltan y stdout/stderr íntegros, vinculados a ID, fecha/hora y entorno. Cuando estén disponibles los archivos primarios, recalcular sus SHA-256; los valores reportados externamente no sustituyen esa comprobación. Para v3, localizar y vincular el material de `FA_FB_V3_20261205_03`.
2. **Vinculación inequívoca de fuentes:** registrar el commit/hash de motor exacto que cargó cada ejecución, el hash del harness/instrumento y los parámetros aplicados. Los SHA actuales de las cinco fuentes verifican archivos del snapshot, no el contenido cargado en las corridas reportadas.
3. **Definición comparable de F-A/F-B:** documentar por ejecución los objetos incluidos, cobertura, owners, cadenas, cierres, criterios de clasificación y condiciones de `PASS_LIMITED`. No se debe asumir que un mismo rótulo representa cobertura idéntica entre instrumentos distintos.
4. **Resultados por pase:** preservar observaciones individuales, errores/instrumentación, cierres y excepciones, no sólo el resumen F-A/F-B.
5. **Límites nativos:** determinar si el alcance del Hallazgo F requiere inspección explícita de recursos nativos, descriptores y mappings. Si no se incorporan esas mediciones, la conclusión global deberá permanecer limitada y no afirmar ausencia general de fugas.
6. **Revisión independiente y reproducibilidad:** adjuntar la auditoría correspondiente a cada artefacto y evidencia de que los resultados pertenecen al motor/hash y entorno declarados. No se realizaron pruebas adicionales como parte de esta consolidación.

## 6. Dictamen

Los cinco pares `PASS_LIMITED/PASS_LIMITED` se conservan sin elevarlos a `PASS` global. Para v3, el contenido del informe fue examinado en la conversación de auditoría, pero el JSON primario no está en el checkout; su SHA-256 reportado externamente consta en la adenda/anexo y no se verificó independientemente aquí. Para Base, Hardened, EVO y MQR, se mantienen por separado los resultados comunicados y los resúmenes técnicos previamente examinados; los JSON primarios no están en el checkout y sus hashes reportados externamente constan en la adenda/anexo, sin re-verificación independiente. Estas brechas documentales no demuestran que una prueba no se haya ejecutado. Los límites nativos/descriptores/mappings tampoco están resueltos de forma común para los cinco motores. Por tanto, el dictamen consolidado del Hallazgo F es **`UNKNOWN`**. No se emite `PASS`, aprobación global ni cierre del hallazgo.

## 7. Actividad de esta consolidación

No se modificaron motores ni evidencias originales. No se ejecutaron motores, harnesses, pruebas adicionales ni audio real o sintético; tampoco se reprodujo ninguna corrida. Los JSON primarios no están presentes en este checkout y no se modificaron. El trabajo consistió en lectura documental, registro de resultados y hashes reportados externamente, comparación estática de hashes fuente y actualización de estos documentos de síntesis.


## Adenda histórica: resultados reportados de siete informes JSON (05-12-2026)
Los resultados resumidos de siete informes JSON y sus metadatos asociados fueron comunicados por el usuario desde Termux. Los JSON primarios no están presentes en este checkout; los SHA-256 comunicados se preservan en la matriz y el índice/anexo como valores reportados externamente, sin recalcularlos ni verificarlos independientemente en esta consolidación. Se incorpora este registro complementario preservando el historial previo.

### Tabla Ejecutiva Actualizada de Dictámenes y Trazabilidad
| Motor | Dictamen F-A | Dictamen F-B | Estado Global | Brecha / Observación |
| :--- | :--- | :--- | :--- | :--- |
| **Base** | \`PASS_LIMITED_TO_INSTRUMENTED_OBJECTS\` | \`PASS_LIMITED_TO_CAPTURED_BASE_CHAINS\` | \`UNKNOWN\` | \`TRACEABILITY_GAP\` (Workdir fuera de ruta y archivos WAV ausentes) |
| **Hardened** | \`PASS_LIMITED_TO_INSTRUMENTED_OBJECTS\` | \`PASS_LIMITED_TO_CAPTURED_BASE_CHAINS\` | \`UNKNOWN\` | \`TRACEABILITY_GAP\` (Workdir fuera de ruta y archivos WAV ausentes) |
| **EVO** | \`PASS_LIMITED_TO_INSTRUMENTED_OBJECTS\` | \`PASS_LIMITED_TO_CAPTURED_BASE_CHAINS\` | \`UNKNOWN\` | Workdir dentro de "Pruebas Diciembre" |
| **MQR** | \`PASS_LIMITED_TO_INSTRUMENTED_OBJECTS\` | \`PASS_LIMITED_TO_CAPTURED_BASE_CHAINS_AND_LAST_SPAN_CTX\` | \`UNKNOWN\` | Workdir dentro de "Pruebas Diciembre" |
| **v3-01** | \`NOT_EXECUTED\` | \`NOT_EXECUTED\` | \`UNKNOWN\` | API observada: 24 (Target API 36 no satisfecho, execution=NOT_EXECUTED) |
| **v3-02** | \`UNKNOWN\` | \`UNKNOWN\` | \`UNKNOWN\` | API 36 satisfecha, execution=COMPLETED (Descriptores/kernel no inspeccionados) |
| **v3-03** | \`PASS_LIMITED\` | \`PASS_LIMITED\` | \`UNKNOWN\` | API 36 satisfecha, 318 grupos completos, cero errores de instrumentación |

### Limitaciones y Especificaciones v3 Complementarias
- **Brecha de Trazabilidad (Base y Hardened):** Los informes declaran workdirs fuera de "Pruebas Diciembre" que no existen localmente y cuyos seis WAV esperados no están disponibles (\`TRACEABILITY_GAP\`).
- **Alcance de los Objetos v3 (v3-02 y v3-03):** Las weakrefs muertas y los cierres observados solo respaldan las capturas y cadenas seleccionadas; no prueban liberación completa de recursos nativos (\`file_descriptor_state\`, \`kernel_mappings\` y \`native_soundfile_resource\` marcados como \`UNKNOWN_NOT_INSPECTED\`).
- **Incomparabilidad de Fixtures:** Los siete informes no corresponden a una única fixture común; no constituyen una comparativa controlada de cinco motores sobre entradas idénticas.
- **Dictamen Global del Hallazgo F:** Se mantiene estrictamente como \`UNKNOWN\`.

## 8. Corrección documental F-A/F-B — sin cambios a los resultados históricos

La auditoría estática corregida está en [AUDITORIA_ESTATICA_COMPARATIVA_CINCO_MOTORES.md](AUDITORIA_ESTATICA_COMPARATIVA_CINCO_MOTORES.md) y su matriz formal en [PROPUESTA_MATRIZ_COBERTURA_F_AB.md](PROPUESTA_MATRIZ_COBERTURA_F_AB.md). Se conserva la definición histórica: F-A es liberación de objetos instrumentados; F-B es liberación de cadenas de recursos capturadas. F-A1–F-A3 y F-B1–F-B3 son subcategorías de evidencia, no redefiniciones.

Esta actualización corrige la ruta de adquisición de v3 ante `KeyboardInterrupt`, registra la referencia local `arr` que puede sobrevivir a `del mm` en Base/Hardened/EVO/MQR y formaliza `NOT_APPLICABLE` para recursos que no se adquieren (en particular, el memmap de escritura en v3). No modifica, elimina ni recalcula los veredictos dinámicos previos, las observaciones de los siete JSON ni sus SHA-256 consignados arriba. El estado estático permanece separado de esos resultados y no prueba liberación dinámica.

**Hallazgo F global: `UNKNOWN`; no cerrado ni aprobado.**
