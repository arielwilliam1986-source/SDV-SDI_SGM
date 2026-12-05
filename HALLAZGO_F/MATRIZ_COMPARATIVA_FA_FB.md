# Matriz comparativa F-A/F-B — cinco motores baseline

> **Continuidad histórica:** esta matriz conserva los resultados dinámicos y las adendas de siete JSON tal como están documentados; no los recalcula ni los reemplaza por estados estáticos. La auditoría estática formal corregida —con definiciones históricas, subcategorías y `NOT_APPLICABLE`— está en [PROPUESTA_MATRIZ_COBERTURA_F_AB.md](PROPUESTA_MATRIZ_COBERTURA_F_AB.md) y el informe comparativo en [AUDITORIA_ESTATICA_COMPARATIVA_CINCO_MOTORES.md](AUDITORIA_ESTATICA_COMPARATIVA_CINCO_MOTORES.md). Los `PASS_LIMITED...` que siguen pertenecen a evidencia dinámica histórica, no a la cobertura estática.

**Corte documental:** 2026-12-05
**Estado del Hallazgo F global:** `UNKNOWN`
**Uso de los resultados:** se conservan los cinco pares `PASS_LIMITED` sin elevarlos a `PASS` global. Los JSON primarios no están localizados en este checkout. Los siete SHA-256 listados en la adenda/anexo fueron comunicados externamente por el usuario desde Termux; en esta reconciliación no se recalcularon ni verificaron independientemente porque los JSON no están presentes. Para v3, el contenido del `harness_report.json` fue examinado en la conversación de auditoría; para los otros cuatro motores, se conservan los resultados reportados y los resúmenes técnicos previamente examinados. La falta del archivo primario aquí no afirma que no se ejecutó la prueba. No se hizo reproducción independiente.

## Resultados solicitados

| Motor | Fuente baseline (ruta) | SHA-256 estático de la fuente | F-A reportado | F-B reportado | Referencia de ejecución / código | Estado de verificación dinámica |
|---|---|---|---|---|---|---|
| Base | `Proyecto SDV-SDI_SGM/MOTOR_SEP_SDV-SDI.py` | `896d3b32446ad8a8fab95506acc38a5ef60ec828162e88fe097b912b8d1bf9e0` | `PASS_LIMITED`¹ | `PASS_LIMITED`¹ | ID y commit de corrida: `NOT_PROVIDED` | Resumen técnico previamente examinado; JSON primario no localizado; SHA-256 reportado en adenda/anexo, no re-verificado aquí; reproducción independiente `NOT_PERFORMED` |
| v3 | `Proyecto SDV-SDI_SGM/MOTOR_SEP_SDV-SDI_v3.py` | `a0550a01cefb1095a0086824e1accfe1d7909b717ff1804920ae6c24d8d8487e` | `PASS_LIMITED`¹ | `PASS_LIMITED`¹ | ID: `FA_FB_V3_20261205_03`; commit asociado comunicado: [`030451cac69bd5a941ab7d55db6fb6924c15af77`](https://github.com/arielwilliam1986-source/SDV-SDI_SGM/commit/030451cac69bd5a941ab7d55db6fb6924c15af77) | Contenido del JSON examinado en conversación; JSON primario no localizado; SHA-256 reportado en adenda/anexo, no re-verificado aquí; reproducción independiente `NOT_PERFORMED` |
| Hardened v3.1.1 | `Proyecto SDV-SDI_SGM/MOTOR_SEP_SDV-SDI_v3.1.1_Hardened_Final.py` | `5141fb5005656db1f6b2ede6165dbc77e6f74375a77e9db2570e69d8c6409dbd` | `PASS_LIMITED`¹ | `PASS_LIMITED`¹ | ID y commit de corrida: `NOT_PROVIDED` | Resumen técnico previamente examinado; JSON primario no localizado; SHA-256 reportado en adenda/anexo, no re-verificado aquí; reproducción independiente `NOT_PERFORMED` |
| EVO | `Proyecto SDV-SDI_SGM/MOTOR_SEP_SDV-SDI_EVO.py` | `003e698e187b6d6286c39a4f461e924420544ee4bf59c0b66a72258efc35774f` | `PASS_LIMITED`¹ | `PASS_LIMITED`¹ | ID y commit de corrida: `NOT_PROVIDED` | Resumen técnico previamente examinado; JSON primario no localizado; SHA-256 reportado en adenda/anexo, no re-verificado aquí; reproducción independiente `NOT_PERFORMED` |
| MQR | `Proyecto SDV-SDI_SGM/sdv_sdi_mqr_engine.py` | `5990ebe41177b62c57290a7b95a4a0408774878a7217341c40ab87d53737a479` | `PASS_LIMITED`¹ | `PASS_LIMITED`¹ | ID y commit de corrida: `NOT_PROVIDED` | Resumen técnico previamente examinado; JSON primario no localizado; SHA-256 reportado en adenda/anexo, no re-verificado aquí; reproducción independiente `NOT_PERFORMED` |

¹ `PASS_LIMITED` se conserva como veredicto reportado. Para v3, el contenido del informe que contiene ese veredicto fue examinado en la conversación de auditoría; para los otros cuatro, se examinaron resúmenes técnicos previos. Ninguno se reprodujo independientemente en esta consolidación. `PASS_LIMITED` no equivale a `PASS`, no prueba ausencia global de fugas y no resuelve el Hallazgo F.

## Identidad de fuentes y procedencia

- Las cinco fuentes aparecen en el snapshot baseline `b64f15ae8b28e46eef3c024dc62c85fe27c69494`.
- Sus SHA-256 se calcularon por lectura estática en el checkout y coinciden con `SDV-SDI_FASE_1B_ENTREGA/hashes/FUENTES_SHA256.txt`. Esto verifica identidad de archivos, no una ejecución F-A/F-B.
- El commit v3 citado arriba es un commit de código/documentación/prueba del harness. Su árbol no contiene el identificador `FA_FB_V3_20261205_03`, el `harness_report.json` original ni un log Termux correspondiente. Esto describe el archivo del repositorio consultado; no niega la ejecución ni que el contenido del JSON haya sido examinado en la conversación de auditoría.
- Para v3, la evidencia de contenido revisada en conversación comprende los datos comunicados de entorno, dos pasadas, cobertura, excepciones, cadenas, cierres SoundFile y veredictos separados F-A/F-B. El JSON original no está archivado aquí; el SHA-256 reportado para v3-03 figura en la adenda/anexo, pero no se recalculó ni verificó independientemente por no disponer del JSON primario. No se hizo reproducción independiente.
- Para Base, Hardened, EVO y MQR, se conserva `PASS_LIMITED` como resultado reportado y se señala por separado el resumen técnico previamente examinado. Los JSON originales no se localizaron en el checkout; sus hashes reportados externamente constan en la adenda/anexo y no se recalcularon ni verificaron aquí. La ausencia de los artefactos no demuestra que la prueba no se haya ejecutado. No se hizo reproducción independiente.

## Estado de evidencia por aspecto

| Aspecto | Estado documental |
|---|---|
| Identidad estática de las cinco fuentes | Verificada por SHA-256 contra el manifiesto de fuentes del paquete Fase 1B |
| Base, Hardened, EVO y MQR | `PASS_LIMITED` reportado; resumen técnico previamente examinado; JSON primarios ausentes del checkout; hashes reportados en adenda/anexo, no re-verificados; reproducción independiente `NOT_PERFORMED` |
| v3 — `FA_FB_V3_20261205_03` | `PASS_LIMITED` F-A/F-B; contenido del `harness_report.json` examinado en conversación; JSON primario ausente del checkout; hash reportado en adenda/anexo, no re-verificado; reproducción independiente `NOT_PERFORMED` |
| Recursos nativos, descriptores y mappings para v3 | `UNKNOWN_NOT_INSPECTED` según el informe técnico del harness v3 |
| Recursos nativos, descriptores y mappings para los otros cuatro motores | `NOT_VERIFIED`; no se localizó en el checkout un informe original que documente si esos aspectos se midieron; esto no afirma ausencia de ejecución |
| Hallazgo F global | `UNKNOWN` |


## Actualización aditiva: resultados y hashes reportados de siete informes JSON (05-12-2026)
Se incorpora la matriz detallada complementaria preservando la documentación histórica previa. Las rutas, tamaños y SHA-256 se transcriben del registro comunicado por el usuario desde Termux; los JSON primarios no están presentes en este checkout y los hashes no se recalcularon ni verificaron independientemente aquí. La lista no implica que los archivos estén disponibles localmente.

### 1. Motor Base
- Dictamen F-A: PASS_LIMITED_TO_INSTRUMENTED_OBJECTS
- Dictamen F-B: PASS_LIMITED_TO_CAPTURED_BASE_CHAINS
- Estado Global: UNKNOWN
- SHA-256 reportado desde Termux (no re-verificado aquí): 1090fac517ca1c257b3fdf48915332464e795e0ad85e4f9abc307fd6d2407e14
- Observaciones: Presenta TRACEABILITY_GAP. Workdir declarado fuera de ruta aprobada; archivos WAV no disponibles localmente.

### 2. Motor Hardened
- Dictamen F-A: PASS_LIMITED_TO_INSTRUMENTED_OBJECTS
- Dictamen F-B: PASS_LIMITED_TO_CAPTURED_BASE_CHAINS
- Estado Global: UNKNOWN
- SHA-256 reportado desde Termux (no re-verificado aquí): abde65cde96b962ca1c921d2f4897663f7e13b31ea46a50490febb68087de19d
- Observaciones: Presenta TRACEABILITY_GAP idéntico al motor Base.

### 3. Motor EVO
- Dictamen F-A: PASS_LIMITED_TO_INSTRUMENTED_OBJECTS
- Dictamen F-B: PASS_LIMITED_TO_CAPTURED_BASE_CHAINS
- Estado Global: UNKNOWN
- SHA-256 reportado desde Termux (no re-verificado aquí): 3cde63e35651a3f99d0b90b2241a869b674e1404fabf7a97e1e89d799bab92e1
- Observaciones: Workdir localizado dentro de Pruebas Diciembre. Comparte set de fixtures con Hardened y MQR.

### 4. Motor MQR
- Dictamen F-A: PASS_LIMITED_TO_INSTRUMENTED_OBJECTS
- Dictamen F-B: PASS_LIMITED_TO_CAPTURED_BASE_CHAINS_AND_LAST_SPAN_CTX
- Estado Global: UNKNOWN
- SHA-256 reportado desde Termux (no re-verificado aquí): d872ce7e92de6f392438c6cbabb83b17e127a7eca5b8f58f1e3f72546717de62
- Observaciones: Extiende F-B al último contexto de span. Workdir dentro de Pruebas Diciembre.

### 5. Motor v3-01
- Dictamen F-A: NOT_EXECUTED
- Dictamen F-B: NOT_EXECUTED
- Estado Global: UNKNOWN
- SHA-256 reportado desde Termux (no re-verificado aquí): eb48cbd2c2f341008d5e2c45105bf08fcb7f399616507f712272890f41493253
- Observaciones: Schema sdv-sdi-f-ab-v3/2. API Android 24 observada; requisito de API 36 no satisfecho (target_environment_match=false).

### 6. Motor v3-02
- Dictamen F-A: UNKNOWN
- Dictamen F-B: UNKNOWN
- Estado Global: UNKNOWN
- SHA-256 reportado desde Termux (no re-verificado aquí): 757dbe4462b03984ddf7b0895b590e598bba711576fe486b3292f35c5c8c23d9
- Observaciones: Schema sdv-sdi-f-ab-v3/2. API 36 satisfecha (execution=COMPLETED). Dos corridas. File descriptors, mapeos de kernel y recursos nativos marcados como UNKNOWN_NOT_INSPECTED.

### 7. Motor v3-03
- Dictamen F-A: PASS_LIMITED
- Dictamen F-B: PASS_LIMITED
- Estado Global: UNKNOWN
- SHA-256 reportado desde Termux (no re-verificado aquí): 32efb480f6a5a6a626916c406274d32665da6832494399b210b8bc0d7487794c
- Observaciones: Schema sdv-sdi-f-ab-v3/3. 318 grupos completos. Cero errores de instrumentación. Recursos nativos declarados UNKNOWN_NOT_INSPECTED.
