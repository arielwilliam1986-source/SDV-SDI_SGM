# FASE 6G.1 — REVISIÓN PENDIENTE DE CRIS (`18B_corrigendum_cierre_C9_F5/`)

- **Destinatario exclusivo:** CRIS (ChatGPT), responsable de revisión y adjudicación técnica
- **Proyecto / Fase:** `SDV-SDI_SGM` — Fase `6G.1`
- **Carpeta de entrega:** `AUDITORIA_6G1_2026-11-27/18B_corrigendum_cierre_C9_F5/`
- **Commit padre obligatorio (padre exacto):** `6d5c1b3f8c54cfc936948fab1295a6f6da907a19` (`18_corrigendum_especificacion_unificada_F/`)
- **Naturaleza de la entrega:** `SOLO DOCUMENTACIÓN — CERO EJECUCIÓN`
- **Estado del runner y de la Serie S:** `NO AUTORIZADOS` — Serie S permanece en **`NOT_EXECUTED`** (`validacion_dinamica = "PENDIENTE"`)
- **Estado final:** `PENDIENTE_REVISION_CRIS`

---

## 1. Declaración expresa de cero ejecución e inmutabilidad estricta

1. **Cero ejecución absoluta:** durante toda esta tarea no se ha creado ningún runner ni script ejecutable y no se ha ejecutado ningún código ni prueba:
   - NO se ejecutó la Serie S (`S1a`–`S8`), cuyo estado sigue siendo íntegramente **`NOT_EXECUTED`**.
   - NO se ejecutaron los motores `Hardened`, `EVO` ni `MQR`, ni `main()`, ni la batería histórica `A1–E1`.
   - NO se ejecutaron pruebas de `memmap`, ni pruebas de audio, ni instalaciones o actualizaciones de dependencias.
   - NO se invocaron `gc.collect()`, `_mmap.close()` ni `mmap.close()`.
   - NO se creó la carpeta `"AUDITORIA_6G1_2026-11-27/19_runner_serie_S/"`.
2. **Inmutabilidad íntegra del repositorio previo (`5 A / 0 M / 0 D`):**
   - Permanecen intactos byte a byte `lectura_segura_6g1.py`, los motores `Hardened`, `EVO` y `MQR`, todas las pruebas históricas y la totalidad de las carpetas documentales previas (`13_revision_10/`, `14_preparacion_validacion_dinamica_F/`, `15_corrigendum_protocolo_dinamico_F/`, `15_corrigendum_tecnico_F/`, `16_corrigendum_atribucion_H5_y_grafo_S8/`, `17_especificacion_unificada_implementacion_F/` y `18_corrigendum_especificacion_unificada_F/`).
   - La rama `main` permanece intacta y el `PR #4` sigue abierto (`OPEN`) y sin fusionar, sin haberse abierto ni fusionado ningún PR.

---

## 2. Síntesis de verificación de los puntos cerrados en `18B_corrigendum_cierre_C9_F5/`

1. **Corrección A — Eliminación completa de la circularidad de `C9` (`CORRIGENDUM_CRIS_CIERRE_C9_F5.md` §2 y `MATRIZ_ESTADOS_CANDIDATURA_Y_AUTORIZACION.md`):**
   - Establecido el protocolo lineal de 12 pasos dividido en **Etapa 1 — Supervisor (Pasos 1–8)** y **Etapa 2 — Proceso objetivo (Pasos 9–12)**.
   - El supervisor evalúa únicamente `C1–C8`, calcula `"mascara_candidata"` sin exigir ni declarar satisfecha `C9`, sella atómicamente `"anexo_F5.json"` (`fsync` de archivo + renombrado atómico + `fsync` de directorio) y sólo después envía `"F5_REGISTRADO_OK(mascara_candidata)"` (conservando el nombre `"F5_REGISTRADO_OK"`).
   - `C9` queda satisfecha **únicamente en el proceso objetivo** al recibir y validar íntegramente `"F5_REGISTRADO_OK(mascara_candidata)"` (corrida, secuencia, integridad del mensaje y máscara coherente), dando lugar a `"mascara_autorizada_objetivo"`. Ante ausencia de mensaje, discrepancia, error, `EOF` o timeout (`30 s`), `C9` no se cumple, se ejecutan `0` llamadas a `unlink`, se conservan los archivos y se clasifica `UNKNOWN` cuando corresponda.

2. **Corrección B — Integridad real en `F5` contra `SHA256_esperado_F2` (`CORRIGENDUM_CRIS_CIERRE_C9_F5.md` §3 y `ESPECIFICACION_HASH_ESPERADO_Y_EXCLUSIVIDAD.md` §1):**
   - Definido `SHA256_esperado_F2[k]` sobre la totalidad de los bytes exactos del archivo `.npy` (incluido su encabezado), derivado de forma determinista e independiente en memoria por el **supervisor** y contrastado tras `flush()` durante la barrera quiescente de `F2` sin abrir descriptores en `pid_objetivo` ni contaminar `/proc/<pid_objetivo>/fd`, quedando fijado como valor primitivo inmutable antes de `F3`/`F4` y asociado unívocamente a `(slot, inode_key[k], expected_size_bytes[k])`.
   - En `F5` se exige `SHA256_lectura_1 == SHA256_lectura_2 == SHA256_esperado_F2`, clasificando como `FAIL` toda discrepancia determinista con lectura completa, como `UNKNOWN` cualquier lectura incompleta/error de E/S o ausencia de fuente independiente reproducible de `SHA256_esperado_F2`, y bloqueando el borrado en ambos supuestos.

3. **Corrección C — Exclusividad de recursos y acotación de TOCTOU (`CORRIGENDUM_CRIS_CIERRE_C9_F5.md` §4 y `ESPECIFICACION_HASH_ESPERADO_Y_EXCLUSIVIDAD.md` §2):**
   - Documentado expresamente que `lstat` seguido de `unlink` **no es una operación atómica** y que el modo `0700` **no impide modificaciones por otros procesos del mismo `UID`** (especialmente relevante bajo el `UID` único de aplicación en Termux/Android).
   - Fijados los 9 requisitos conjuntos de exclusividad del entorno controlado, la revalidación `lstat` inmediata antes de cada `unlink`, la clasificación obligatoria como `UNKNOWN` con prohibición de `unlink` si no puede garantizarse exclusividad, y el análisis de compatibilidad Android/Termux sin depender de extensiones exclusivas de Linux (`openat2`, `renameat2`, `CLONE_NEWNS`, `FS_IOC_SETFLAGS`).

4. **Matriz normativa y preservación íntegra de la regla especial de `S8` (`MATRIZ_ESTADOS_CANDIDATURA_Y_AUTORIZACION.md` §2–§4):**
   - Separadas sin posibilidad de sustitución mutua `"mascara_provisional"`, `"mascara_candidata"` y `"mascara_autorizada_objetivo"`.
   - Mantenido para `S8`: `m0–m2` evaluadas individualmente según `C1–C9`, `m3` jamás autorizada en el proceso objetivo, `m3` sólo elegible por el supervisor después de `"waitpid"` con terminación natural confirmada, propiedad/exclusividad/identidad verificadas y cero `UNKNOWN`, y `"H1c-global = NO_OBSERVABLE"`.

---

## 3. Solicitud de revisión a CRIS

Se somete esta carpeta documental `18B_corrigendum_cierre_C9_F5/` a la revisión y adjudicación técnica de CRIS. **Esta entrega no autoriza implementación ni ejecución posterior.**

---

**ESTADO FINAL:** `PENDIENTE_REVISION_CRIS`
