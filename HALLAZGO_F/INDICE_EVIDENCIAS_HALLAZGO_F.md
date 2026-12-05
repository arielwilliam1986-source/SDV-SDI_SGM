# Índice de informes, hashes, commits y ejecuciones — Hallazgo F

**Corte:** 2026-12-05
**Estado global:** `UNKNOWN`
**Regla de lectura:** un enlace o hash de fuente acredita localización/identidad del archivo; no acredita una ejecución dinámica.

## 1. Entregables de esta consolidación

| Archivo | Propósito | Estado |
|---|---|---|
| [Matriz comparativa F-A/F-B](MATRIZ_COMPARATIVA_FA_FB.md) | Conserva los resultados dinámicos históricos y el registro de hashes reportados de siete informes JSON; no sustituye la matriz estática | Resultados históricos preservados; sin reproducción nueva |
| [Anexo de trazabilidad JSON y fixtures](ANEXO_TRAZABILIDAD_JSON_Y_FIXTURES_20261205.md) | Rutas/workdirs, hashes de informes y grupos de fixtures; fuente exacta recuperada desde `e406f57647d0f6bd1000468ba949ca7ce27269c6` | Bytes originales preservados; hash SHA-256 verificado contra el valor reportado |
| [Auditoría estática comparativa corregida](AUDITORIA_ESTATICA_COMPARATIVA_CINCO_MOTORES.md) | Comparación estática de cinco fuentes en `e406...`, correcciones A–D, diferencias y brechas | Estática; Hallazgo F `UNKNOWN`; no se ejecutaron pruebas |
| [Matriz formal de cobertura F-A/F-B](PROPUESTA_MATRIZ_COBERTURA_F_AB.md) | Definiciones históricas, subcategorías, matriz de rutas y estados `COVERED`/`PARTIAL`/`NOT_COVERED`/`UNKNOWN`/`NOT_APPLICABLE` | Estados estáticos solamente; no reemplaza resultados dinámicos |
| [Informe consolidado del Hallazgo F](INFORME_CONSOLIDADO_HALLAZGO_F.md) | Evidencia disponible, limitaciones, recursos no inspeccionados, brechas y continuidad de resultados | Documento actualizado; dictamen global `UNKNOWN` |
| [Este índice](INDICE_EVIDENCIAS_HALLAZGO_F.md) | Rutas a informes, hashes y commits; ubicación de originales y estatus de reproducción | Índice actualizado |

## 2. Snapshot y fuentes baseline

- **Rama de trabajo:** [`arena/4da09b39-sdv-sdi-sgm`](https://github.com/arielwilliam1986-source/SDV-SDI_SGM/tree/arena/4da09b39-sdv-sdi-sgm) (sin integrar cambios a `main`).
- **Snapshot fuente de este checkout:** commit `b64f15ae8b28e46eef3c024dc62c85fe27c69494`.
- **PR asociado encontrado en la consulta:** ninguno; no se creó ni modificó ningún PR.
- **Auditoría estática de fuentes:** [`SDV-SDI_FASE_1B_ENTREGA/SOURCE_AUDIT.md`](../SDV-SDI_FASE_1B_ENTREGA/SOURCE_AUDIT.md) — [permalink](https://github.com/arielwilliam1986-source/SDV-SDI_SGM/blob/b64f15ae8b28e46eef3c024dc62c85fe27c69494/SDV-SDI_FASE_1B_ENTREGA/SOURCE_AUDIT.md).
- **Manifiesto SHA-256 original de fuentes:** [`SDV-SDI_FASE_1B_ENTREGA/hashes/FUENTES_SHA256.txt`](../SDV-SDI_FASE_1B_ENTREGA/hashes/FUENTES_SHA256.txt) — [permalink](https://github.com/arielwilliam1986-source/SDV-SDI_SGM/blob/b64f15ae8b28e46eef3c024dc62c85fe27c69494/SDV-SDI_FASE_1B_ENTREGA/hashes/FUENTES_SHA256.txt).

Los siguientes hashes completos se obtuvieron leyendo las cinco fuentes del checkout y coinciden con ese manifiesto. Son hashes de código, no hashes de resultados F-A/F-B.

| Motor | Ruta | SHA-256 |
|---|---|---|
| Base | `Proyecto SDV-SDI_SGM/MOTOR_SEP_SDV-SDI.py` | `896d3b32446ad8a8fab95506acc38a5ef60ec828162e88fe097b912b8d1bf9e0` |
| v3 | `Proyecto SDV-SDI_SGM/MOTOR_SEP_SDV-SDI_v3.py` | `a0550a01cefb1095a0086824e1accfe1d7909b717ff1804920ae6c24d8d8487e` |
| Hardened v3.1.1 | `Proyecto SDV-SDI_SGM/MOTOR_SEP_SDV-SDI_v3.1.1_Hardened_Final.py` | `5141fb5005656db1f6b2ede6165dbc77e6f74375a77e9db2570e69d8c6409dbd` |
| EVO | `Proyecto SDV-SDI_SGM/MOTOR_SEP_SDV-SDI_EVO.py` | `003e698e187b6d6286c39a4f461e924420544ee4bf59c0b66a72258efc35774f` |
| MQR | `Proyecto SDV-SDI_SGM/sdv_sdi_mqr_engine.py` | `5990ebe41177b62c57290a7b95a4a0408774878a7217341c40ab87d53737a479` |

## 3. v3 harness, reportes y commits relacionados

### Referencias de archivo

Los siguientes archivos existen en el commit v3 `030451cac69bd5a941ab7d55db6fb6924c15af77`:

- [`HARNESS_F_AB_V3/INFORME_TECNICO.md`](../HARNESS_F_AB_V3/INFORME_TECNICO.md) — [permalink](https://github.com/arielwilliam1986-source/SDV-SDI_SGM/blob/030451cac69bd5a941ab7d55db6fb6924c15af77/HARNESS_F_AB_V3/INFORME_TECNICO.md). Describe alcance y límites; la sesión de desarrollo indicada en el propio informe es `NOT_EXECUTED`.
- [`HARNESS_F_AB_V3/MATRIZ_COBERTURA_FAB.md`](../HARNESS_F_AB_V3/MATRIZ_COBERTURA_FAB.md) — [permalink](https://github.com/arielwilliam1986-source/SDV-SDI_SGM/blob/030451cac69bd5a941ab7d55db6fb6924c15af77/HARNESS_F_AB_V3/MATRIZ_COBERTURA_FAB.md).
- [`HARNESS_F_AB_V3/INVENTARIO_RECURSOS.md`](../HARNESS_F_AB_V3/INVENTARIO_RECURSOS.md) — [permalink](https://github.com/arielwilliam1986-source/SDV-SDI_SGM/blob/030451cac69bd5a941ab7d55db6fb6924c15af77/HARNESS_F_AB_V3/INVENTARIO_RECURSOS.md).
- [`HARNESS_F_AB_V3/ANALISIS_RIESGOS.md`](../HARNESS_F_AB_V3/ANALISIS_RIESGOS.md) — [permalink](https://github.com/arielwilliam1986-source/SDV-SDI_SGM/blob/030451cac69bd5a941ab7d55db6fb6924c15af77/HARNESS_F_AB_V3/ANALISIS_RIESGOS.md).
- [`HARNESS_F_AB_V3/EJECUCION_TERMUX.md`](../HARNESS_F_AB_V3/EJECUCION_TERMUX.md) — [permalink](https://github.com/arielwilliam1986-source/SDV-SDI_SGM/blob/030451cac69bd5a941ab7d55db6fb6924c15af77/HARNESS_F_AB_V3/EJECUCION_TERMUX.md). Es una guía prevista de ejecución, no el registro de una corrida completada.
- [`HARNESS_F_AB_V3/SHA256SUMS.txt`](../HARNESS_F_AB_V3/SHA256SUMS.txt) — [permalink](https://github.com/arielwilliam1986-source/SDV-SDI_SGM/blob/030451cac69bd5a941ab7d55db6fb6924c15af77/HARNESS_F_AB_V3/SHA256SUMS.txt).

Hashes reportados por ese manifiesto para componentes relevantes:

| Archivo | SHA-256 |
|---|---|
| `HARNESS_F_AB_V3/harness_f_ab_v3.py` | `95c08b41d6f6f6dba46b68c7d36c460511c45a56b84ae1d64023ac28325349cf` |
| `HARNESS_F_AB_V3/INFORME_TECNICO.md` | `4abe0aff65749668040f4beb6973ffff5d29ea280b561a8f795ff4b3909ec3a6` |
| `HARNESS_F_AB_V3/tests/test_exception_classification.py` | `6540fa4db2c4e1ee5e5a845431d5aacaff04e3e0b85872a2b4c0d748bb47604d` |
| Motor baseline v3 | `a0550a01cefb1095a0086824e1accfe1d7909b717ff1804920ae6c24d8d8487e` |

### Historial de commits del harness en la rama

Todos los commits siguientes son referencias de código/documentación. No se interpretan como commits de ejecución:

| Commit | Asunto |
|---|---|
| `e994cfe5a4fbf758e573d51c3cca92fdda1d24c1` | Add v3 F-A/F-B resource harness |
| `47e65f573ce351755c27502d4406b6c5bef7445f` | Polish F-A/F-B report formatting |
| `7ef5c5b6dd49e067fa16953d90c3fbb193b6678a` | Allow authorized F-A/F-B evidence path |
| `1284072862414c2f8cc2878a82967b84ddadb4d8` | Read Android API level via getprop |
| `d4129a201a6be610dbb9620ea95b1e1614afe456` | Use system getprop for Android API probe |
| `af09a0060d2185f1a862dc2b042335bc4fcc4c1b` | Classify captured trace exceptions in F-A/F-B |
| [`030451cac69bd5a941ab7d55db6fb6924c15af77`](https://github.com/arielwilliam1986-source/SDV-SDI_SGM/commit/030451cac69bd5a941ab7d55db6fb6924c15af77) | Test SoundFile close exception blocks F-B |

El diff de `030451` actualiza la prueba, el informe y el manifiesto; no añade el artefacto de una corrida Termux.

## 4. Ejecuciones F-A/F-B originales

| Motor | ID de ejecución | Resultado comunicado | Evidencia/resumen examinado en conversación | JSON primario en el checkout | SHA-256 reportado externamente | Reproducción independiente |
|---|---|---|---|---|---|---|
| Base | `NOT_PROVIDED` | F-A/F-B `PASS_LIMITED` | Resumen técnico previamente examinado; evidencia secundaria, no informe primario | JSON primario no localizado en el checkout | Reportado desde Termux; no re-verificado aquí | `NOT_PERFORMED` |
| v3 | `FA_FB_V3_20261205_03` | F-A/F-B `PASS_LIMITED` | Contenido del `harness_report.json` extraído y examinado: entorno, dos pasadas, cobertura, excepciones, cadenas, cierres SoundFile y veredictos F-A/F-B | JSON primario no localizado en el checkout ni en el árbol del commit asociado | Reportado desde Termux; no re-verificado aquí | `NOT_PERFORMED` |
| Hardened | `NOT_PROVIDED` | F-A/F-B `PASS_LIMITED` | Resumen técnico previamente examinado; evidencia secundaria, no informe primario | JSON primario no localizado en el checkout | Reportado desde Termux; no re-verificado aquí | `NOT_PERFORMED` |
| EVO | `NOT_PROVIDED` | F-A/F-B `PASS_LIMITED` | Resumen técnico previamente examinado; evidencia secundaria, no informe primario | JSON primario no localizado en el checkout | Reportado desde Termux; no re-verificado aquí | `NOT_PERFORMED` |
| MQR | `NOT_PROVIDED` | F-A/F-B `PASS_LIMITED` | Resumen técnico previamente examinado; evidencia secundaria, no informe primario | JSON primario no localizado en el checkout | Reportado desde Termux; no re-verificado aquí | `NOT_PERFORMED` |

El commit de código asociado a v3 es [`030451cac69bd5a941ab7d55db6fb6924c15af77`](https://github.com/arielwilliam1986-source/SDV-SDI_SGM/commit/030451cac69bd5a941ab7d55db6fb6924c15af77); su existencia no prueba por sí sola la corrida ni incluye el JSON original. Los hashes reportados desde Termux se conservan por separado; la falta de los JSON primarios en el checkout es una brecha de archivo y trazabilidad, no una verificación negativa de que la prueba ocurriera. Los resúmenes revisados se distinguen de los originales y de una reproducción independiente.

## 5. Informes Fase 1B no equivalentes a evidencia de vida de recursos

- [`SDV-SDI_FASE_1B_ENTREGA/REPORT.md`](../SDV-SDI_FASE_1B_ENTREGA/REPORT.md) — [permalink](https://github.com/arielwilliam1986-source/SDV-SDI_SGM/blob/b64f15ae8b28e46eef3c024dc62c85fe27c69494/SDV-SDI_FASE_1B_ENTREGA/REPORT.md).
- [`SDV-SDI_FASE_1B_ENTREGA/ALIGNMENT_DIAGNOSTICS.md`](../SDV-SDI_FASE_1B_ENTREGA/ALIGNMENT_DIAGNOSTICS.md) — [permalink](https://github.com/arielwilliam1986-source/SDV-SDI_SGM/blob/b64f15ae8b28e46eef3c024dc62c85fe27c69494/SDV-SDI_FASE_1B_ENTREGA/ALIGNMENT_DIAGNOSTICS.md).
- [`SDV-SDI_FASE_1B_ENTREGA/CONSENSUS_VALIDATION.md`](../SDV-SDI_FASE_1B_ENTREGA/CONSENSUS_VALIDATION.md) — [permalink](https://github.com/arielwilliam1986-source/SDV-SDI_SGM/blob/b64f15ae8b28e46eef3c024dc62c85fe27c69494/SDV-SDI_FASE_1B_ENTREGA/CONSENSUS_VALIDATION.md).
- [`SDV-SDI_FASE_1B_ENTREGA/results/`](../SDV-SDI_FASE_1B_ENTREGA/results/) contiene resultados de los bloques descritos en la entrega Fase 1B. No se indexan como ejecuciones F-A/F-B porque sus nombres/alcance no acreditan esas pruebas de vida de recursos.

## 6. Evidencia primaria pendiente

Para completar la trazabilidad archivística faltan en el checkout los JSON primarios de las cinco ejecuciones, en particular el `harness_report.json` de `FA_FB_V3_20261205_03`. Los siete SHA-256 se comunicaron desde Termux y se conservan en la adenda/anexo como valores reportados; al no disponer aquí de los archivos primarios, no se recalcularon ni verificaron independientemente. En v3, el contenido del JSON ya fue examinado en la conversación de auditoría; la ausencia del archivo primario no invalida ese examen ni demuestra que la corrida no ocurrió. Para los otros cuatro motores se conservan los resultados reportados y resúmenes técnicos, diferenciados de los informes originales que no están localizados aquí. La reproducción independiente de las cinco corridas queda `NOT_PERFORMED`. Si se incorporan artefactos en una actualización futura, preservar sus archivos originales, hashes recalculados y procedencia sin modificarlos.


## Actualización aditiva: registro de metadatos reportados de siete informes JSON (05-12-2026)
Se incorpora el índice complementario de rutas, tamaños y SHA-256 comunicados por el usuario desde Termux. Los JSON primarios no están presentes en este checkout; los valores se conservan como hashes reportados externamente, sin recalcularlos ni verificarlos independientemente aquí.

1. Informe Base
   - Ruta Relativa: SGM_FA_FB_BASE_SINTETICO/FA_FB_BASE_20261205T115920Z/FA_FB_BASE_RESULT.json
   - Tamano: 7,661 bytes
   - SHA-256 reportado desde Termux (no re-verificado aquí): 1090fac517ca1c257b3fdf48915332464e795e0ad85e4f9abc307fd6d2407e14

2. Informe Hardened
   - Ruta Relativa: SGM_FA_FB_HARDENED_SINTETICO/FA_FB_HARDENED_20261205T121259Z/FA_FB_HARDENED_RESULT.json
   - Tamano: 7,052 bytes
   - SHA-256 reportado desde Termux (no re-verificado aquí): abde65cde96b962ca1c921d2f4897663f7e13b31ea46a50490febb68087de19d

3. Informe EVO
   - Ruta Relativa: FA_FB_EVO_SINTETICO/FA_FB_EVO_20261205T122842Z/FA_FB_EVO_RESULT.json
   - Tamano: 7,530 bytes
   - SHA-256 reportado desde Termux (no re-verificado aquí): 3cde63e35651a3f99d0b90b2241a869b674e1404fabf7a97e1e89d799bab92e1

4. Informe MQR
   - Ruta Relativa: FA_FB_MQR_SINTETICO/FA_FB_MQR_20261205T123707Z/FA_FB_MQR_RESULT.json
   - Tamano: 11,881 bytes
   - SHA-256 reportado desde Termux (no re-verificado aquí): d872ce7e92de6f392438c6cbabb83b17e127a7eca5b8f58f1e3f72546717de62

5. Informe v3-01
   - Ruta Relativa: FA_FB_V3_20261205_01/harness_report.json
   - Tamano: 3,064 bytes
   - SHA-256 reportado desde Termux (no re-verificado aquí): eb48cbd2c2f341008d5e2c45105bf08fcb7f399616507f712272890f41493253

6. Informe v3-02
   - Ruta Relativa: FA_FB_V3_20261205_02/harness_report.json
   - Tamano: 385,087 bytes
   - SHA-256 reportado desde Termux (no re-verificado aquí): 757dbe4462b03984ddf7b0895b590e598bba711576fe486b3292f35c5c8c23d9

7. Informe v3-03
   - Ruta Relativa: FA_FB_V3_20261205_03/harness_report.json
   - Tamano: 388,384 bytes
   - SHA-256 reportado desde Termux (no re-verificado aquí): 32efb480f6a5a6a626916c406274d32665da6832494399b210b8bc0d7487794c

## 7. Corrección documental estática F-A/F-B

- **Commit fuente auditado:** `e406f57647d0f6bd1000468ba949ca7ce27269c6`.
- **Informe corregido:** [AUDITORIA_ESTATICA_COMPARATIVA_CINCO_MOTORES.md](AUDITORIA_ESTATICA_COMPARATIVA_CINCO_MOTORES.md).
- **Matriz formal por subcategoría:** [PROPUESTA_MATRIZ_COBERTURA_F_AB.md](PROPUESTA_MATRIZ_COBERTURA_F_AB.md).
- **Definición histórica conservada:** F-A = liberación de objetos instrumentados; F-B = liberación de cadenas de recursos capturadas. Las nuevas F-A1–F-A3/F-B1–F-B3 son subcategorías, no redefiniciones.
- **Estados estáticos:** `COVERED`, `PARTIAL`, `NOT_COVERED`, `UNKNOWN`, `NOT_APPLICABLE`; no equivalen a veredictos dinámicos.
- **Continuidad:** no se modificaron las entradas documentales de los siete informes JSON, sus hashes reportados ni sus resultados históricos; los archivos primarios no están presentes en este checkout. La matriz formal estática es independiente de esos resultados. Estado global: `UNKNOWN`.
- **Actividad:** no se modificaron motores ni harnesses; no se ejecutaron pruebas ni se procesó audio.

## 8. Anexo remoto de trazabilidad recuperado

- **Archivo exacto en el árbol de `e406f57647d0f6bd1000468ba949ca7ce27269c6`:** [ANEXO_TRAZABILIDAD_JSON_Y_FIXTURES_20261205.md](ANEXO_TRAZABILIDAD_JSON_Y_FIXTURES_20261205.md).
- **Git blob:** `9c653e827969e37ddbf22cb0ab23a405c47028bd`; **tamaño:** 5.738 bytes.
- **SHA-256 de los bytes recuperados:** `aab75b4b60baa6728be742dfb4eadc5522d3fca2b444d8c50c3c2ddd86120880`; coincide con el SHA-256 reportado para el anexo.
- **Nombre exacto:** el árbol remoto escribe `FIXTURES` (no `FIXTURAS`). Se conserva el nombre remoto exacto; no se crea alias ni copia duplicada.
- **Alcance probatorio:** el anexo consigna hashes reportados por el usuario desde Termux. Los JSON primarios no se incorporan al checkout; por ello la recuperación del anexo no equivale a recalcular esos hashes ni a verificar independientemente el contenido de los JSON.
