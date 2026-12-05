# Informe técnico consolidado — Hallazgo F (F-A/F-B)

**Corte:** 2026-12-05
**Proyecto:** SDV-SDI_SGM
**Conclusión global:** `UNKNOWN`
**Estado de esta consolidación:** revisión documental y verificación estática de hashes solamente. No se ejecutaron motores ni pruebas.

## 1. Conclusión ejecutiva

El solicitante comunicó `PASS_LIMITED` en F-A y F-B para Base, v3, Hardened, EVO y MQR. Se incorporan esos valores en la matriz como **resultados reportados**, sin presentarlos como verificados: no se localizaron los informes JSON/logs originales de las cinco ejecuciones ni las referencias de ejecución/commit para cuatro motores. Para v3 se recibió el ID `FA_FB_V3_20261205_03` y el commit asociado `030451cac69bd5a941ab7d55db6fb6924c15af77`; el commit remoto es verificable, pero el árbol de ese commit no contiene el JSON o log Termux del ID.

Por las restricciones de trazabilidad y alcance, los estados dinámicos quedan `NOT_VERIFIED` en esta consolidación. Ningún `PASS_LIMITED` se convierte en `PASS`. El Hallazgo F global permanece `UNKNOWN`: la información disponible no demuestra cobertura uniforme de los cinco motores ni observa recursos nativos, descriptores de archivo o mappings del kernel.

## 2. Base de evidencia y método documental

Se consultaron el snapshot fuente `b64f15ae8b28e46eef3c024dc62c85fe27c69494`, el manifiesto de hashes de fuentes de Fase 1B, los documentos existentes de análisis/validación y el commit v3 `030451cac69bd5a941ab7d55db6fb6924c15af77` en la rama de trabajo.

Los SHA-256 de los cinco archivos baseline se calcularon por lectura estática del checkout y coinciden con `SDV-SDI_FASE_1B_ENTREGA/hashes/FUENTES_SHA256.txt`. Una comparación estática de rutas confirma que los cinco archivos no difieren entre el snapshot `b64f15a` y el commit v3 `030451c`. Esto establece identidad de archivo para esos snapshots; no valida la procedencia de una ejecución ni el estado de recursos tras ella. Los informes de Fase 1B encontrados tratan principalmente consenso, alineación, coherencia y resultados sintéticos del proyecto; no constituyen por sí mismos informes dinámicos de vida de objetos F-A/F-B.

El commit v3 citado corresponde a documentación y pruebas aisladas del harness. Incluye un informe de diseño/limitaciones y la guía prevista para Termux, pero no contiene el ID de ejecución indicado, `harness_report.json`, stdout/stderr ni un manifiesto SHA-256 de los resultados de Termux. El informe técnico de ese commit está marcado `NO APROBADO` para auditoría independiente y declara `NOT_EXECUTED` para su sesión de desarrollo: describe únicamente trece pruebas aisladas con objetos falsos, no una ejecución del motor, harness o audio real. También menciona como antecedente no verificado/no reproducido un reporte de dos llamadas en Android 16/API 36 con `StopIteration` y retorno normal; sin el artefacto primario no puede vincularse ese antecedente a `FA_FB_V3_20261205_03`. El informe deja explícito que recursos nativos, descriptores y mappings no fueron inspeccionados. Estas declaraciones describen la sesión de desarrollo documentada; no se usan para negar una ejecución externa posterior que el solicitante reporta.

## 3. Estado por motor

### Base

- **Resultado recibido:** F-A `PASS_LIMITED`, F-B `PASS_LIMITED`.
- **Fuente:** `MOTOR_SEP_SDV-SDI.py`; SHA-256 estático `896d3b32446ad8a8fab95506acc38a5ef60ec828162e88fe097b912b8d1bf9e0`.
- **Evidencia dinámica localizada:** no se encontró ID de ejecución, commit de corrida, informe F-A/F-B o log original.
- **Verificación del resultado:** `NOT_VERIFIED`.
- **Limitaciones F-A/F-B de la corrida:** `NOT_VERIFIED`; no se infieren a partir de inspecciones funcionales del motor.

### v3

- **Resultado recibido:** F-A `PASS_LIMITED`, F-B `PASS_LIMITED`.
- **Ejecución reportada:** `FA_FB_V3_20261205_03`.
- **Commit asociado reportado y verificado como existente en GitHub:** `030451cac69bd5a941ab7d55db6fb6924c15af77`.
- **Fuente baseline:** `MOTOR_SEP_SDV-SDI_v3.py`; SHA-256 estático `a0550a01cefb1095a0086824e1accfe1d7909b717ff1804920ae6c24d8d8487e`.
- **Evidencia primaria Termux:** `NOT_FOUND_IN_CHECKOUT`; no se proporcionó ruta, JSON, stdout/stderr ni hash del artefacto de esa corrida. Por eso el resultado se registra como reportado y `NOT_VERIFIED`.
- **Limitaciones documentadas del harness v3:** las conclusiones se limitan a objetos weakrefables, owners y cadenas de buffers seleccionados, al comportamiento Python expuesto por SoundFile y a los code objects instrumentados. El informe indica que el recurso nativo de libsndfile es `UNKNOWN_NOT_INSPECTED`; no se inspeccionan descriptores (`/proc/self/fd`) ni mappings del kernel (`/proc/self/maps`). No se abarca el grafo completo de referencias, todos los temporales ni funciones no instrumentadas. `global_engine_status` está fijado a `UNKNOWN`.
- **Entorno real de la ejecución reportada:** `NOT_VERIFIED` sin el reporte Termux. Los requisitos escritos en la guía (Android API 36, Termux/aarch64 y versiones de Python, NumPy y SoundFile) son precondiciones previstas, no prueba de que la corrida indicada las cumpliera.

### Hardened v3.1.1

- **Resultado recibido:** F-A `PASS_LIMITED`, F-B `PASS_LIMITED`.
- **Fuente:** `MOTOR_SEP_SDV-SDI_v3.1.1_Hardened_Final.py`; SHA-256 estático `5141fb5005656db1f6b2ede6165dbc77e6f74375a77e9db2570e69d8c6409dbd`.
- **Evidencia dinámica localizada:** no se encontró ID de ejecución, commit de corrida, informe F-A/F-B o log original.
- **Verificación del resultado y limitaciones de corrida:** `NOT_VERIFIED`.

### EVO

- **Resultado recibido:** F-A `PASS_LIMITED`, F-B `PASS_LIMITED`.
- **Fuente:** `MOTOR_SEP_SDV-SDI_EVO.py`; SHA-256 estático `003e698e187b6d6286c39a4f461e924420544ee4bf59c0b66a72258efc35774f`.
- **Evidencia dinámica localizada:** no se encontró ID de ejecución, commit de corrida, informe F-A/F-B o log original.
- **Verificación del resultado y limitaciones de corrida:** `NOT_VERIFIED`.

### MQR

- **Resultado recibido:** F-A `PASS_LIMITED`, F-B `PASS_LIMITED`.
- **Fuente:** `sdv_sdi_mqr_engine.py`; SHA-256 estático `5990ebe41177b62c57290a7b95a4a0408774878a7217341c40ab87d53737a479`.
- **Evidencia dinámica localizada:** no se encontró ID de ejecución, commit de corrida, informe F-A/F-B o log original.
- **Verificación del resultado y limitaciones de corrida:** `NOT_VERIFIED`.

La tabla legible de los cinco resultados está en [MATRIZ_COMPARATIVA_FA_FB.md](MATRIZ_COMPARATIVA_FA_FB.md). Las referencias y los hashes se enumeran en [INDICE_EVIDENCIAS_HALLAZGO_F.md](INDICE_EVIDENCIAS_HALLAZGO_F.md).

## 4. Recursos y estados aún no inspeccionados

| Categoría | v3 según informe del harness | Base / Hardened / EVO / MQR según evidencia localizada | Estado para el Hallazgo F |
|---|---|---|---|
| Recursos nativos de bibliotecas, incluido libsndfile | `UNKNOWN_NOT_INSPECTED` | `NOT_VERIFIED`; no se localizaron informes de las ejecuciones que indiquen si se inspeccionaron | `UNKNOWN` |
| Descriptores de archivo del proceso / kernel | No inspeccionados; `/proc/self/fd` no sondeado | `NOT_VERIFIED` | `UNKNOWN` |
| Mappings del kernel / `/proc/self/maps` | No inspeccionados | `NOT_VERIFIED` | `UNKNOWN` |
| Grafo completo de referencias y temporales internos de bibliotecas | Fuera del alcance descrito del harness v3 | `NOT_VERIFIED` | `UNKNOWN` |

`NOT_VERIFIED` significa que el conjunto documental disponible no permite confirmar la observación. No significa que el recurso exista, esté liberado o haya sido revisado en la ejecución original.

## 5. Brechas necesarias para resolver el Hallazgo F global

1. **Artefactos primarios por motor:** incorporar el JSON original de cada corrida, stdout/stderr íntegros, ID, fecha/hora, entorno y SHA-256 de cada artefacto. Para v3, localizar y vincular el material de `FA_FB_V3_20261205_03`.
2. **Vinculación inequívoca de fuentes:** registrar el commit/hash de motor exacto que cargó cada ejecución, el hash del harness/instrumento y los parámetros aplicados. Los SHA actuales de las cinco fuentes verifican archivos del snapshot, no el contenido cargado en las corridas reportadas.
3. **Definición comparable de F-A/F-B:** documentar por ejecución los objetos incluidos, cobertura, owners, cadenas, cierres, criterios de clasificación y condiciones de `PASS_LIMITED`. No se debe asumir que un mismo rótulo representa cobertura idéntica entre instrumentos distintos.
4. **Resultados por pase:** preservar observaciones individuales, errores/instrumentación, cierres y excepciones, no sólo el resumen F-A/F-B.
5. **Límites nativos:** determinar si el alcance del Hallazgo F requiere inspección explícita de recursos nativos, descriptores y mappings. Si no se incorporan esas mediciones, la conclusión global deberá permanecer limitada y no afirmar ausencia general de fugas.
6. **Revisión independiente y reproducibilidad:** adjuntar la auditoría correspondiente a cada artefacto y evidencia de que los resultados pertenecen al motor/hash y entorno declarados. No se realizaron pruebas adicionales como parte de esta consolidación.

## 6. Dictamen

Los cinco pares `PASS_LIMITED/PASS_LIMITED` se conservan como **resultados reportados**. La evidencia dinámica original no está disponible para verificación en el checkout, y los límites nativos/descriptores/mappings no están resueltos de manera común para los cinco motores. Por tanto, el dictamen consolidado del Hallazgo F es **`UNKNOWN`**. No se emite `PASS`, aprobación global, ni cierre del hallazgo.

## 7. Actividad de esta consolidación

No se modificaron motores ni evidencias originales. No se ejecutaron motores, harnesses, pruebas adicionales ni audio real o sintético. El trabajo consistió en lectura documental, comparación de hashes fuente y creación de estos documentos de síntesis.
