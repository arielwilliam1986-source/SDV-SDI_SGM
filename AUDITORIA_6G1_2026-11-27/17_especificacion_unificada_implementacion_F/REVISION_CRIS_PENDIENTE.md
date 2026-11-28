# FASE 6G.1 — REVISIÓN Y ADJUDICACIÓN PENDIENTE DE CRIS (ESPECIFICACIÓN UNIFICADA F)

- **Destinatario exclusivo:** CRIS (ChatGPT)
- **Carpeta de entrega:** `AUDITORIA_6G1_2026-11-27/17_especificacion_unificada_implementacion_F/`
- **Commit base obligatorio (padre exacto):** `8eb1843e2777d96e7da8c4bdbf37f2c65824bed9` (padre documental previo: `0eabc76227582a7b48f858e191caec54030c2e20`)
- **Estado de validación dinámica y de la Serie S:** `NOT_EXECUTED` (`validacion_dinamica = "PENDIENTE"`)
- **Estado final:** `PENDIENTE_REVISION_CRIS`

---

## 1. Declaraciones obligatorias de alcance y cero ejecución

1. **Cero ejecución realizada:** durante la elaboración de esta especificación unificada no se creó ni ejecutó ningún runner, script ejecutable, prueba, motor (`Hardened`, `EVO`, `MQR`), función `main()`, runner histórico, módulo `lectura_segura_6g1.py`, procesamiento de audio ni caso experimental con `memmap`, descriptores o mappings. Tampoco se instaló, actualizó ni sustituyó dependencia alguna.
2. **La Serie S sigue íntegramente en `NOT_EXECUTED`:** ninguno de los `12` casos canónicos (`S1a`, `S1b`, `S2`, `S3`, `S4`, `S5`, `S6a`, `S6b`, `S6c`, `S7a`, `S7b`, `S8`) ha sido implementado ni ejecutado por Arena ni por CRIS.
3. **No aprobación ni autorización implícita:** esta entrega constituye únicamente el documento consolidado de diseño técnico previo. **No representa validación aprobada del sistema y no autoriza crear el runner ni ejecutar la Serie S**; cualquier paso posterior requerirá autorización independiente y expresa de CRIS.
4. **Intangibilidad preservada:** todos los documentos de las carpetas `13_revision_10/`, `14_preparacion_validacion_dinamica_F/`, `15_corrigendum_protocolo_dinamico_F/`, `15_corrigendum_tecnico_F/` y `16_corrigendum_atribucion_H5_y_grafo_S8/`, así como el código de producción, las pruebas históricas, `main` y `PR #4`, permanecen sin modificación ni eliminación alguna (`0 M / 0 D`).

---

## 2. Síntesis de consolidación lograda en `17_especificacion_unificada_implementacion_F/`

1. **Integración completa en documento maestro único (`ESPECIFICACION_UNIFICADA_VALIDACION_DINAMICA_F.md`):**
   - Consolida y resuelve en un único texto normativo la Revisión 10 (`R10`), la preparación inicial (`14`) y los tres corrigenda (`15_protocolo`, `15_tecnico` y `16`), separando hechos estáticos confirmados, resultados históricos, decisiones `D1`–`D6`, hipótesis pendientes (`NOT_EXECUTED`) y límites de observabilidad.
   - Documenta de forma uniforme las 6 fases canónicas (`F0_PRE`..`F5_DISK_INTEGRITY`) y los 12 casos canónicos (`S1a`–`S8`), incluyendo grafo previsto, recursos creados, referencias vivas vs liberadas, lecturas `H4`/`H5`, expectativas por fase, condiciones `PASS`/`FAIL`/`UNKNOWN`/`NOT_EXECUTED`, límites de inferencia y semántica exacta de `S7a`, `S7b` y `S8`.
2. **Cierre del protocolo entre supervisor externo y proceso objetivo (`SECUENCIA_SUPERVISOR_PROCESO_OBJETIVO.md`):**
   - Formaliza el protocolo de barrera quiescente por tuberías anónimas preexistentes desde `F0_PRE` y la secuencia exacta de 7 pasos de `D6` (`F4` con primitivos -> observaciones `H4`/`H5` por el supervisor -> **sellado atómico por el supervisor** -> confirmación y máscara explícita de autorización -> `F5_DISK_INTEGRITY` y limpieza selectiva respaldada por evidencia -> terminación natural sin `gc.collect()` ni `_mmap.close()` -> `waitpid` y limpieza diferida verificada por `lstat`).
   - Garantiza que el proceso objetivo jamás abre archivos nuevos ni escribe archivos de evidencia durante la ventana crítica `H4`/`H5` y que la caída del supervisor impide toda limpieza no autorizada.
3. **Formalización de criterios no colapsables (`MATRIZ_CRITERIOS_Y_RESULTADOS_F.md`):**
   - Define rigurosamente `PASS`, `FAIL`, `UNKNOWN`, `NOT_EXECUTED` y `NO_OBSERVABLE`, separa las 6 propiedades del ciclo de vida sin colapsarlas y detalla la adjudicación independiente de `H4` y `H5` y el alcance `H1c-controlado` / `H1c-observado` / `H1c-global = NO_OBSERVABLE`.

---

## 3. Limitaciones operativas y puntos concretos sometidos a adjudicación de CRIS

1. **Conformidad global de la especificación unificada:** dictaminar si los tres documentos técnicos consolidados (`ESPECIFICACION_UNIFICADA_VALIDACION_DINAMICA_F.md`, `SECUENCIA_SUPERVISOR_PROCESO_OBJETIVO.md` y `MATRIZ_CRITERIOS_Y_RESULTADOS_F.md`) cierran satisfactoriamente todas las ambigüedades de diseño de la Serie S.
2. **Parámetros operativos concretos en caso de futura autorización de implementación por CRIS:**
   - **Ubicación de un eventual runner futuro:** confirmar que, si algún día se autoriza escribir el instrumento de la Serie S, deberá alojarse en una ruta dedicada de auditoría estrictamente fuera de `ETAPA_6G1_CORRECCION_LECTURA_SEGURA/motores/` para preservar intacto el árbol productivo (`D2`).
   - **Umbral máximo de espera en barrera (`timeout` del supervisor sobre `canal_obj_a_sup` y del objetivo sobre `canal_sup_a_obj`):** confirmar si un umbral conservador fijo (p. ej. `10` segundos por fase sobre un caso de `4 x 16 KiB` mapeados) resulta adecuado para dispositivos Android/Termux bajo carga moderada, clasificando cualquier vencimiento como `UNKNOWN` sin limpieza automática.
   - **Directorio base temporal en Termux/Android:** confirmar el uso exclusivo del directorio privado de aplicación de Termux (`$TMPDIR` dentro de `/data/data/com.termux/files/usr/tmp` verificado con `st_uid == os.getuid()` y fuera de `/sdcard` / `/storage`) cuando se ejecute en el entorno primario futuro (`D3`).
3. **Limitación de red saliente en Arena (documentada para verificación remota):** en este entorno las conexiones directas a `raw.githubusercontent.com` están bloqueadas por lista blanca de proxy, mientras que `github.com` y `api.github.com` están habilitados; por ello los bytes remotos crudos de los cinco archivos se verifican directamente desde `api.github.com` con `Accept: application/vnd.github.raw`, comprobando además los enlaces `blob` (`HTTP 200`) y la redirección `302` de los enlaces `raw`.

---

**ESTADO FINAL:** `PENDIENTE_REVISION_CRIS`
