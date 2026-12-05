# Matriz comparativa F-A/F-B — cinco motores baseline

**Corte documental:** 2026-12-05
**Estado del Hallazgo F global:** `UNKNOWN`
**Uso de los resultados:** los valores `PASS_LIMITED` de esta matriz reproducen los resultados proporcionados por el solicitante. En el checkout no se localizaron los informes/logs primarios de las cinco ejecuciones; por tanto, los resultados dinámicos quedan `NOT_VERIFIED` y no se elevan a evidencia verificada ni a `PASS`.

## Resultados solicitados

| Motor | Fuente baseline (ruta) | SHA-256 estático de la fuente | F-A reportado | F-B reportado | Referencia de ejecución / código | Estado de verificación dinámica |
|---|---|---|---|---|---|---|
| Base | `Proyecto SDV-SDI_SGM/MOTOR_SEP_SDV-SDI.py` | `896d3b32446ad8a8fab95506acc38a5ef60ec828162e88fe097b912b8d1bf9e0` | `PASS_LIMITED`¹ | `PASS_LIMITED`¹ | ID, commit y reporte de corrida: `NOT_PROVIDED` | `NOT_VERIFIED` — resultado comunicado, evidencia primaria no localizada |
| v3 | `Proyecto SDV-SDI_SGM/MOTOR_SEP_SDV-SDI_v3.py` | `a0550a01cefb1095a0086824e1accfe1d7909b717ff1804920ae6c24d8d8487e` | `PASS_LIMITED`¹ | `PASS_LIMITED`¹ | ID comunicado: `FA_FB_V3_20261205_03`; commit asociado comunicado: [`030451cac69bd5a941ab7d55db6fb6924c15af77`](https://github.com/arielwilliam1986-source/SDV-SDI_SGM/commit/030451cac69bd5a941ab7d55db6fb6924c15af77) | `NOT_VERIFIED` — el commit existe, pero no contiene el JSON/log Termux de esa ejecución |
| Hardened v3.1.1 | `Proyecto SDV-SDI_SGM/MOTOR_SEP_SDV-SDI_v3.1.1_Hardened_Final.py` | `5141fb5005656db1f6b2ede6165dbc77e6f74375a77e9db2570e69d8c6409dbd` | `PASS_LIMITED`¹ | `PASS_LIMITED`¹ | ID, commit y reporte de corrida: `NOT_PROVIDED` | `NOT_VERIFIED` — resultado comunicado, evidencia primaria no localizada |
| EVO | `Proyecto SDV-SDI_SGM/MOTOR_SEP_SDV-SDI_EVO.py` | `003e698e187b6d6286c39a4f461e924420544ee4bf59c0b66a72258efc35774f` | `PASS_LIMITED`¹ | `PASS_LIMITED`¹ | ID, commit y reporte de corrida: `NOT_PROVIDED` | `NOT_VERIFIED` — resultado comunicado, evidencia primaria no localizada |
| MQR | `Proyecto SDV-SDI_SGM/sdv_sdi_mqr_engine.py` | `5990ebe41177b62c57290a7b95a4a0408774878a7217341c40ab87d53737a479` | `PASS_LIMITED`¹ | `PASS_LIMITED`¹ | ID, commit y reporte de corrida: `NOT_PROVIDED` | `NOT_VERIFIED` — resultado comunicado, evidencia primaria no localizada |

¹ `PASS_LIMITED` es el resultado textual recibido del solicitante, no un resultado reproducido ni corroborado aquí. No equivale a `PASS`, no prueba ausencia global de fugas y no resuelve el Hallazgo F.

## Identidad de fuentes y procedencia

- Las cinco fuentes aparecen en el snapshot baseline `b64f15ae8b28e46eef3c024dc62c85fe27c69494`.
- Sus SHA-256 se calcularon por lectura estática en el checkout y coinciden con `SDV-SDI_FASE_1B_ENTREGA/hashes/FUENTES_SHA256.txt`. Esto verifica identidad de archivos, no una ejecución F-A/F-B.
- El commit v3 citado arriba es un commit de código/documentación/prueba del harness. Su árbol no contiene el identificador `FA_FB_V3_20261205_03` ni un `harness_report.json` o log Termux correspondiente.
- El ID de ejecución v3 y los estados de las cinco filas se conservan como datos comunicados por el solicitante hasta que se adjunte o enlace el artefacto primario.

## Estado de evidencia por aspecto

| Aspecto | Estado documental |
|---|---|
| Identidad estática de las cinco fuentes | Verificada por SHA-256 contra el manifiesto de fuentes del paquete Fase 1B |
| Valores F-A/F-B de Base, Hardened, EVO y MQR | `PASS_LIMITED` reportado; `NOT_VERIFIED` por falta de artefactos primarios localizados |
| Resultado F-A/F-B Termux v3 | `PASS_LIMITED` reportado bajo ID `FA_FB_V3_20261205_03`; `NOT_VERIFIED` sin JSON/log de la corrida |
| Recursos nativos, descriptores y mappings para v3 | `UNKNOWN_NOT_INSPECTED` según el informe técnico del harness v3 |
| Recursos nativos, descriptores y mappings para los otros cuatro motores | `NOT_VERIFIED`; no hay informes F-A/F-B de esas corridas en el conjunto consultado |
| Hallazgo F global | `UNKNOWN` |
