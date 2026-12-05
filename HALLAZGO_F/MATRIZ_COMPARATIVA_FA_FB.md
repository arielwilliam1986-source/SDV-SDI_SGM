# Matriz comparativa F-A/F-B — cinco motores baseline

**Corte documental:** 2026-12-05
**Estado del Hallazgo F global:** `UNKNOWN`
**Uso de los resultados:** se conservan los cinco pares `PASS_LIMITED` sin elevarlos a `PASS` global. En el checkout no se localizaron los archivos originales de las ejecuciones. Para v3, el contenido del `harness_report.json` fue extraído y examinado en la conversación de auditoría; para los otros cuatro motores, se conserva el resultado reportado y el resumen técnico previamente examinado. La falta del archivo primario aquí no afirma que no se ejecutó la prueba. No se hizo reproducción independiente.

## Resultados solicitados

| Motor | Fuente baseline (ruta) | SHA-256 estático de la fuente | F-A reportado | F-B reportado | Referencia de ejecución / código | Estado de verificación dinámica |
|---|---|---|---|---|---|---|
| Base | `Proyecto SDV-SDI_SGM/MOTOR_SEP_SDV-SDI.py` | `896d3b32446ad8a8fab95506acc38a5ef60ec828162e88fe097b912b8d1bf9e0` | `PASS_LIMITED`¹ | `PASS_LIMITED`¹ | ID y commit de corrida: `NOT_PROVIDED` | Resumen técnico previamente examinado; informe original/hash no localizados en checkout; reproducción independiente `NOT_PERFORMED` |
| v3 | `Proyecto SDV-SDI_SGM/MOTOR_SEP_SDV-SDI_v3.py` | `a0550a01cefb1095a0086824e1accfe1d7909b717ff1804920ae6c24d8d8487e` | `PASS_LIMITED`¹ | `PASS_LIMITED`¹ | ID: `FA_FB_V3_20261205_03`; commit asociado comunicado: [`030451cac69bd5a941ab7d55db6fb6924c15af77`](https://github.com/arielwilliam1986-source/SDV-SDI_SGM/commit/030451cac69bd5a941ab7d55db6fb6924c15af77) | Contenido del JSON examinado en conversación; original/hash no localizados en checkout; reproducción independiente `NOT_PERFORMED` |
| Hardened v3.1.1 | `Proyecto SDV-SDI_SGM/MOTOR_SEP_SDV-SDI_v3.1.1_Hardened_Final.py` | `5141fb5005656db1f6b2ede6165dbc77e6f74375a77e9db2570e69d8c6409dbd` | `PASS_LIMITED`¹ | `PASS_LIMITED`¹ | ID y commit de corrida: `NOT_PROVIDED` | Resumen técnico previamente examinado; informe original/hash no localizados en checkout; reproducción independiente `NOT_PERFORMED` |
| EVO | `Proyecto SDV-SDI_SGM/MOTOR_SEP_SDV-SDI_EVO.py` | `003e698e187b6d6286c39a4f461e924420544ee4bf59c0b66a72258efc35774f` | `PASS_LIMITED`¹ | `PASS_LIMITED`¹ | ID y commit de corrida: `NOT_PROVIDED` | Resumen técnico previamente examinado; informe original/hash no localizados en checkout; reproducción independiente `NOT_PERFORMED` |
| MQR | `Proyecto SDV-SDI_SGM/sdv_sdi_mqr_engine.py` | `5990ebe41177b62c57290a7b95a4a0408774878a7217341c40ab87d53737a479` | `PASS_LIMITED`¹ | `PASS_LIMITED`¹ | ID y commit de corrida: `NOT_PROVIDED` | Resumen técnico previamente examinado; informe original/hash no localizados en checkout; reproducción independiente `NOT_PERFORMED` |

¹ `PASS_LIMITED` se conserva como veredicto reportado. Para v3, el contenido del informe que contiene ese veredicto fue examinado en la conversación de auditoría; para los otros cuatro, se examinaron resúmenes técnicos previos. Ninguno se reprodujo independientemente en esta consolidación. `PASS_LIMITED` no equivale a `PASS`, no prueba ausencia global de fugas y no resuelve el Hallazgo F.

## Identidad de fuentes y procedencia

- Las cinco fuentes aparecen en el snapshot baseline `b64f15ae8b28e46eef3c024dc62c85fe27c69494`.
- Sus SHA-256 se calcularon por lectura estática en el checkout y coinciden con `SDV-SDI_FASE_1B_ENTREGA/hashes/FUENTES_SHA256.txt`. Esto verifica identidad de archivos, no una ejecución F-A/F-B.
- El commit v3 citado arriba es un commit de código/documentación/prueba del harness. Su árbol no contiene el identificador `FA_FB_V3_20261205_03`, el `harness_report.json` original ni un log Termux correspondiente. Esto describe el archivo del repositorio consultado; no niega la ejecución ni que el contenido del JSON haya sido examinado en la conversación de auditoría.
- Para v3, la evidencia de contenido revisada en conversación comprende los datos comunicados de entorno, dos pasadas, cobertura, excepciones, cadenas, cierres SoundFile y veredictos separados F-A/F-B. El JSON original no está archivado aquí, su SHA-256 no está disponible y no se hizo reproducción independiente.
- Para Base, Hardened, EVO y MQR, se conserva `PASS_LIMITED` como resultado reportado y se señala por separado el resumen técnico previamente examinado. Los informes originales y hashes no se localizaron en el checkout consultado; la ausencia del artefacto aquí no demuestra que la prueba no se haya ejecutado. No se hizo reproducción independiente.

## Estado de evidencia por aspecto

| Aspecto | Estado documental |
|---|---|
| Identidad estática de las cinco fuentes | Verificada por SHA-256 contra el manifiesto de fuentes del paquete Fase 1B |
| Base, Hardened, EVO y MQR | `PASS_LIMITED` reportado; resumen técnico previamente examinado en la conversación; informe original/hash no localizados en el checkout; reproducción independiente `NOT_PERFORMED` |
| v3 — `FA_FB_V3_20261205_03` | `PASS_LIMITED` F-A/F-B; contenido del `harness_report.json` examinado en la conversación (entorno, dos pasadas, cobertura, excepciones, cadenas, cierres SoundFile y veredictos); original/hash no archivados en checkout; reproducción independiente `NOT_PERFORMED` |
| Recursos nativos, descriptores y mappings para v3 | `UNKNOWN_NOT_INSPECTED` según el informe técnico del harness v3 |
| Recursos nativos, descriptores y mappings para los otros cuatro motores | `NOT_VERIFIED`; no se localizó en el checkout un informe original que documente si esos aspectos se midieron; esto no afirma ausencia de ejecución |
| Hallazgo F global | `UNKNOWN` |
