# FASE 6G.1 — CORRIGENDUM DE CIERRE DE `C9`, INTEGRIDAD REAL EN `F5` Y EXCLUSIVIDAD DE RECURSOS

- **Destinatario y responsable de revisión y adjudicación técnica:** CRIS (ChatGPT)
- **Proyecto / Fase:** `SDV-SDI_SGM` — Fase `6G.1`
- **Naturaleza del documento:** `CORRIGENDUM NORMATIVO ADITIVO — SOLO DOCUMENTACIÓN — CERO EJECUCIÓN`
- **Estado del runner y de la Serie S:** `NO AUTORIZADOS` — Serie S permanece en estado **`NOT_EXECUTED`** (`validacion_dinamica = "PENDIENTE"`)
- **Estado de revisión:** `PENDIENTE_REVISION_CRIS`
- **Repositorio / Rama:** `https://github.com/arielwilliam1986-source/SDV-SDI_SGM` (`arena/745dadaf-sdv-sdi-sgm`)
- **Commit padre obligatorio (padre exacto):** `6d5c1b3f8c54cfc936948fab1295a6f6da907a19` (`18_corrigendum_especificacion_unificada_F/`)
- **Fecha:** 2026-11-28 (UTC)

> **ALCANCE VINCULANTE Y NO AUTORIZACIÓN:** Este corrigendum (`18B_corrigendum_cierre_C9_F5/`) resuelve de forma aditiva tres precisiones técnicas finales sobre `18_corrigendum_especificacion_unificada_F/` y `17_especificacion_unificada_implementacion_F/` —eliminación de la circularidad lógica de `C9`, integridad real contra referencia independiente `SHA256_esperado_F2` en `F5`, y supuesto explícito de exclusividad frente a la ventana TOCTOU entre `lstat` y `unlink`— sin modificar ni reescribir ningún archivo previo de las carpetas `13` a `18`. En todo punto regulado por esta carpeta `18B_corrigendum_cierre_C9_F5/`, prevalece su formulación. **Esta entrega no crea la carpeta `19_runner_serie_S/` ni autoriza implementar ni ejecutar código alguno.**

---

## 1. Mapa exacto de apartados previos precisados aditivamente por `18B_corrigendum_cierre_C9_F5/`

| Documento previo (intacto en `17` / `18`) | Apartado / líneas de referencia | Formulación previa que requería precisión | Regla vigente establecida en `18B_corrigendum_cierre_C9_F5/` |
|---|---|---|---|
| `18/CORRIGENDUM_CRIS_ADJUDICACION_ESPECIFICACION_F.md`, `18/MATRIZ_AUTORIZACION_LIMPIEZA_POR_RECURSO.md` y `18/ANEXO_SELLADO_F5_Y_TIMEOUTS.md` | `§2` (L35–45), `§3` (Pasos 5–7, L68–70); Matriz `§1` fila `C9` (L27) y `§2` (L35–36); Anexo `§1` (L24–26) y `§2` Pasos 5–7 (L43–45) | Calculaba en el supervisor una `"mascara_definitiva"` exigiendo conjuntamente `C1..C9`, cuando `C9` requería haber emitido/recibido `F5_REGISTRADO_OK` con esa misma máscara (circularidad entre cálculo de máscara y satisfacción de `C9`). | **Corrección A (`§2` y `MATRIZ_ESTADOS_CANDIDATURA_Y_AUTORIZACION.md`):** protocolo no circular en dos etapas (12 pasos): el supervisor evalúa únicamente **`C1–C8`**, persiste `"anexo_F5.json"` con **`"mascara_candidata"`** sin dar `C9` por cumplida, y envía `"F5_REGISTRADO_OK(mascara_candidata)"`; **`C9` sólo queda satisfecha en el proceso objetivo** tras recibir y validar íntegramente dicho mensaje, formando entonces **`"mascara_autorizada_objetivo"`**. |
| `18/CORRIGENDUM_CRIS_ADJUDICACION_ESPECIFICACION_F.md`, `18/MATRIZ_AUTORIZACION_LIMPIEZA_POR_RECURSO.md` y `17/ESPECIFICACION_UNIFICADA_VALIDACION_DINAMICA_F.md` | `18` `§2` punto 8 (L43), Matriz `§1` fila `C8` (L26); `17` `§3` Propiedad 6 (L64) y `§4` `F2`/`F5` (L72–76) | Exigía doble lectura secuencial `SHA-256` estable en `F5`, sin formalizar el proceso, momento e independencia de la referencia esperada de `F2` sin abrir descriptores en `pid_objetivo`. | **Corrección B (`§3` y `ESPECIFICACION_HASH_ESPERADO_Y_EXCLUSIVIDAD.md` §1):** fijación determinista e inmutable de **`SHA256_esperado_F2[k]`** (bytes exactos del `.npy` incluido su encabezado, asociado a `inode_key[k]`, tamaño y ranura) por el **supervisor** en `F2` tras `flush`, sin abrir descriptores en `/proc/<pid_objetivo>/fd`, y exigencia en `F5` de **`SHA256_lectura_1 == SHA256_lectura_2 == SHA256_esperado_F2`**. |
| `18/CORRIGENDUM_CRIS_ADJUDICACION_ESPECIFICACION_F.md` y `18/ANEXO_SELLADO_F5_Y_TIMEOUTS.md` | `18` `§3` punto 7 (L70), `§6.2` (L111–127); Anexo `§2` Pasos 7 y 9 (L45, L47) | Exigía `os.lstat` inmediato antes de `os.unlink` y directorios `0700`, sin documentar expresamente la no atomicidad POSIX entre `lstat` y `unlink` ni el alcance real de `0700` frente a procesos del mismo `UID`. | **Corrección C (`§4` y `ESPECIFICACION_HASH_ESPERADO_Y_EXCLUSIVIDAD.md` §2):** reconocimiento expreso de que `lstat` + `unlink` **no es atómico** y de que `0700` **no bloquea procesos del mismo `UID`**; definición de las 9 invariantes obligatorias de exclusividad y clasificación como **`UNKNOWN` con prohibición de `unlink`** si la exclusividad no puede garantizarse. |

---

## 2. Corrección obligatoria A — Eliminación de la circularidad de `C9` (Protocolo en dos etapas y 12 pasos)

### 2.1. Causa exacta de la circularidad eliminada

En `18_corrigendum_especificacion_unificada_F/`, el supervisor parecía calcular una máscara final exigiendo `C1–C9` antes de enviar `F5_REGISTRADO_OK`, mientras `C9` dependía de que el propio mensaje `F5_REGISTRADO_OK` hubiese sido recibido con esa máscara. Queda eliminada toda circularidad separando estrictamente:
- las condiciones **`C1–C8`**, que son evaluables íntegramente por el **supervisor** antes de sellar `"anexo_F5.json"` y antes de transmitir `"F5_REGISTRADO_OK"`; y
- la condición **`C9`**, que **jamás es declarada satisfecha por el supervisor antes del envío**, sino que queda satisfecha **únicamente en el proceso objetivo** en el instante en que recibe y valida íntegramente el mensaje `"F5_REGISTRADO_OK(mascara_candidata)"`.

Se mantiene sin cambios el nombre del mensaje **`"F5_REGISTRADO_OK"`**, dado que expresa con exactitud el hecho ya consumado y sincronizado en el supervisor (que `"anexo_F5.json"` ha quedado registrado duraderamente en disco) y no existe ninguna razón técnica demostrable para renombrarlo; lo que se precisa es que su carga útil transporta **`"mascara_candidata"`** (`C1–C8` cumplidas), nunca una máscara que afirme haber superado ya `C9`.

### 2.2. Protocolo normativo obligatorio (Pasos 1 a 12) — ESQUEMA CONCEPTUAL NO EJECUTABLE

#### Etapa 1 — Supervisor (`pid_supervisor`)

1. **Evaluar `C1–C7` por ranura (`m0..m3`) en la barrera `F4_NATURAL_RELEASE`:** tras completar las lecturas externas íntegras de `H4` (`/proc/<pid_objetivo>/maps`) y `H5` (`/proc/<pid_objetivo>/fd` y `fdinfo`) con `pid_objetivo` detenido en quiescencia, evaluar individualmente `C1..C6` y ausencia de `UNKNOWN` hasta `F4` (`C7` parcial, incluyendo la disponibilidad válida de `SHA256_esperado_F2[k]` fijado en `F2`).
2. **Sellar atómicamente `"registro_H1_H5.json"`:** escribir archivo temporal exclusivo -> `fsync` del archivo -> renombrado atómico a `"registro_H1_H5.json"` -> `fsync` del directorio contenedor, dejando inmutablemente registrada `"mascara_provisional"` y los valores `SHA256_esperado_F2[0..3]`.
3. **Enviar `"SELLADO_OK(mascara_provisional)"`:** transmitir el mensaje por `canal_sup_a_obj` sólo después de completar el Paso 2. Habilita ejecutar `F5_DISK_INTEGRITY`, pero **no autoriza ningún `unlink`**.
4. **Recibir resultados `F5` primitivos:** leer desde `canal_obj_a_sup` (bajo timeout monotónico de `30 s`) exclusivamente los valores primitivos de `F5` emitidos por el proceso objetivo para cada archivo existente (`lstat`, tamaños, `SHA256_lectura_1`, `SHA256_lectura_2`, códigos `errno`).
5. **Evaluar `C8` y verificar ausencia total de `UNKNOWN` (`C7` completo):** comprobar por cada ranura `m_k` la identidad e invariantes de exclusividad observadas (`os.lstat`: `S_ISREG`, `not S_ISLNK`, `st_uid == os.getuid()`, `inode_key[k]`, `expected_size_bytes[k]`), la triple igualdad estricta `SHA256_lectura_1[k] == SHA256_lectura_2[k] == SHA256_esperado_F2[k]`, y que ninguna dimensión obligatoria aplicable a `m_k` en `F0..F5` tenga estado `UNKNOWN`.
6. **Calcular `"mascara_candidata"` basada únicamente en `C1–C8` (sin exigir todavía `C9`):** incluir en `"mascara_candidata"` exclusivamente aquellas ranuras `m_k` que pertenecen a `"mascara_provisional"` y satisfacen conjuntamente `C1–C8` sin ningún `UNKNOWN` (en `S8`, como máximo un subconjunto de `{m0, m1, m2}`; `m3` queda siempre excluida). En el estado del supervisor, `C9` permanece explícitamente como `"PENDIENTE_RECEPCION_OBJETIVO"`.
7. **Crear y sellar atómicamente `"anexo_F5.json"` incluyendo `"mascara_candidata"`:** escribir en un archivo temporal nuevo (sin abrir ni modificar jamás `"registro_H1_H5.json"`) el detalle por ranura de `F5`, los veredictos `C1–C8`, `estado_C9_en_supervisor = "PENDIENTE_RECEPCION_OBJETIVO"` y `"mascara_candidata"`, seguido de `fsync` del archivo, renombrado atómico a `"anexo_F5.json"` y `fsync` del directorio.
8. **Enviar `"F5_REGISTRADO_OK(mascara_candidata)"`:** transmitir este mensaje al proceso objetivo por `canal_sup_a_obj` **única y exclusivamente después** de haber completado con éxito tanto el `fsync` del archivo `"anexo_F5.json"` como el `fsync` de su directorio contenedor.

#### Etapa 2 — Proceso objetivo (`pid_objetivo`)

9. **Recibir y validar íntegramente `"F5_REGISTRADO_OK"`:** leer la respuesta de `canal_sup_a_obj` dentro del plazo monotónico de `30 s` y verificar que el mensaje está completo y bien formado.
10. **Comprobar identidad y consistencia del mensaje:** verificar simultáneamente:
    - coincidencia exacta del identificador de corrida y caso (`run_id`, `case_id`);
    - orden exacto en la secuencia del protocolo (recepción inmediatamente posterior al envío del reporte primitivo `F5`, habiendo recibido antes `SELLADO_OK`);
    - integridad sintáctica y delimitador completo del mensaje; y
    - validez de la `"mascara_candidata"` recibida: subconjunto bien formado de `"mascara_provisional"`, sin contener jamás `m3` en `S8`, y enteramente coherente con el estado local medido por el propio objetivo (`H1a` limpio, `arr_alive[k] == False`, `mmap_alive[k] == False`, `gc_collections_delta == 0` y lecturas locales completas sin error en `F5`).
11. **Satisfacción no circular de `C9` por ranura:** únicamente a partir del instante en que los Pasos 9 y 10 resultan válidos, el proceso objetivo considera **`C9(m_k) = CUMPLIDA`** para cada ranura `m_k ∈ mascara_candidata`, quedando así constituido en el proceso objetivo el conjunto **`"mascara_autorizada_objetivo"`**.
12. **Autorización y ejecución selectiva de `unlink`:** el proceso objetivo autoriza y ejecuta `os.unlink(ruta_m_k)` (previa revalidación inmediata `os.lstat` exigida por la Corrección C) **única y exclusivamente** para cada ranura donde `C1–C8` ya estaban satisfechas y `C9` acaba de quedar satisfecha (`m_k ∈ mascara_autorizada_objetivo`).

### 2.3. Comportamiento obligatorio ante cualquier fallo en la recepción o validación de `"F5_REGISTRADO_OK"`

Si el mensaje `"F5_REGISTRADO_OK"` no llega al proceso objetivo, o se produce error de canal, mensaje truncado/malformado, discrepancia de `run_id`/secuencia/máscara (por ejemplo, una ranura en `"mascara_candidata"` que no figuraba en `"mascara_provisional"` o que contradice el estado local del objetivo), `ABORTAR_SIN_LIMPIEZA`, `EOF` o vencimiento del timeout monotónico de `30 s`:
- **`C9` no se cumple** para ninguna ranura (`mascara_autorizada_objetivo = ∅`).
- El proceso objetivo ejecuta **cero llamadas a `os.unlink`**.
- Todos los archivos `.npy` y el directorio del caso se **conservan intactos**.
- La operación y el caso se clasifican como **`UNKNOWN`** cuando corresponda (salvo que ya existiera un `FAIL` determinista acreditado con lecturas completas previas).

---

## 3. Corrección obligatoria B — Integridad real del contenido `F5` mediante `SHA256_esperado_F2`

1. **Insuficiencia de la doble lectura sin referencia previa:** comprobar únicamente `SHA256_lectura_1 == SHA256_lectura_2` en `F5` demuestra que el archivo no cambió entre ambas lecturas en `F5`, pero no demuestra que esos bytes coincidan con el archivo `.npy` originalmente generado y vaciado en `F2`.
2. **Fijación determinista e inmutable de `SHA256_esperado_F2[k]` en `F2` sin contaminar `/proc/<pid_objetivo>/fd`:**
   - Corresponde a los **bytes exactos e íntegros del archivo `.npy` de la ranura `k`, incluido su encabezado `.npy`** y los bytes completos de su matriz (`shape=(64, 64)`, `dtype=float32`).
   - Se calcula y verifica de manera determinista en **`F2_POST_FLUSH_ARR_ALIVE`, después de que `pid_objetivo` completó `arr.flush()`** y quedó detenido en la barrera quiescente de `F2`.
   - Para no introducir ninguna apertura de archivo en `pid_objetivo` durante la ventana crítica `H4`/`H5` (`F0_PRE..F4_NATURAL_RELEASE`), **el cálculo y la verificación los ejecuta exclusivamente el supervisor externo (`pid_supervisor != pid_objetivo`)**: el supervisor deriva en memoria (`io.BytesIO`, cero descriptores abiertos) la secuencia exacta de bytes `.npy` del patrón determinista de la ranura `k` y la contrasta en `F2` (tras completar su lectura de `/proc/<pid_objetivo>/{maps,fd,fdinfo}`) mediante una lectura secuencial `O_RDONLY | O_NOFOLLOW` propia en `pid_supervisor` cerrada antes de salir de `F2` (cuyo descriptor jamás existe en `/proc/<pid_objetivo>/fd`).
   - Queda registrado en el estado inmutable del supervisor **antes de iniciar `F3_RETENTION_CHECK` y `F4_NATURAL_RELEASE`**, asociado inequívocamente a `(slot=k, inode_key[k], expected_size_bytes[k])`, y **jamás puede sustituirse por un hash calculado después de la liberación**.
3. **Condición obligatoria en `F5`:**
   - Se exige la triple igualdad exacta: `SHA256_lectura_1[k] == SHA256_lectura_2[k] == SHA256_esperado_F2[k]`.
   - Si cualquiera difiere con lecturas completas sin error de E/S -> **`FAIL`** determinista (y bloqueo de `unlink`).
   - Si alguna lectura fue incompleta, hubo error de E/S, o no pudo establecerse una fuente independiente y reproducible de `SHA256_esperado_F2[k]` -> **`UNKNOWN`** (prohibido afirmar que `F5` demuestra integridad y bloqueo absoluto de `unlink`).
   - La especificación detallada figura en `ESPECIFICACION_HASH_ESPERADO_Y_EXCLUSIVIDAD.md` (`§1`).

---

## 4. Corrección obligatoria C — Exclusividad de recursos y ventana TOCTOU (`lstat` -> `unlink`)

1. **No atomicidad estructural:** en POSIX, Linux y Android/Termux, ejecutar `os.lstat(ruta)` seguido de `os.unlink(ruta)` **no constituye una operación atómica de comparación y borrado**; media siempre una ventana TOCTOU entre ambas llamadas al sistema.
2. **Alcance real del modo `0700`:** el modo `0700` sobre el directorio raíz de la corrida y sobre cada `dir_caso` impide el acceso de otros `UID`s distintos, pero **no impide por sí solo que otro proceso ejecutándose con el mismo `UID`** (por ejemplo, otro proceso del usuario en la misma instancia de Termux) modifique, renombre o reemplace entradas dentro del directorio.
3. **Validez condicionada al supuesto de exclusividad:** el patrón `lstat` inmediato seguido de `unlink` sólo es aceptable bajo cumplimiento conjunto de las **9 invariantes de exclusividad del entorno controlado** definidas en `ESPECIFICACION_HASH_ESPERADO_Y_EXCLUSIVIDAD.md` (`§2`: raíz `0700`, `dir_caso` `0700`, ejecución única por directorio, un único escritor autorizado por recurso en `F1`/`F2`, cero procesos auxiliares que reemplacen/renombren/escriban en `F0–F5`, prohibición absoluta de que el supervisor modifique los `.npy`, rechazo total de enlaces simbólicos, verificación de `st_uid`, `(dev_major, dev_minor, st_ino)` y tamaño, y revalidación inmediata `lstat` antes de cada `unlink`).
4. **Regla de bloqueo ante pérdida o incertidumbre de exclusividad:** si no puede garantizarse la exclusividad del directorio y la ausencia de escritores o mutadores concurrentes del mismo `UID`, la protección de identidad se clasifica obligatoriamente como **`UNKNOWN`** y queda **prohibido ejecutar `unlink` (y `rmdir`)**, sin recurrir a extensiones específicas de Linux no portables a Android/Termux sin documentar su compatibilidad y alternativas (`ESPECIFICACION_HASH_ESPERADO_Y_EXCLUSIVIDAD.md` `§2.5`).

---

## 5. Vigencia del resto de la especificación (`carpetas 17 y 18`)

Permanecen íntegramente vigentes y sin alteración todas las demás reglas de `17_especificacion_unificada_implementacion_F/` y `18_corrigendum_especificacion_unificada_F/`: las decisiones `D1`–`D6`, las 6 propiedades no colapsables, la prohibición de inferir `H2`/`H3` desde `H4`/`H5`, la regla especial de `S8` (`m0–m2` evaluadas individualmente según `C1–C9`, `m3` jamás autorizada en el objetivo y sólo elegible en el supervisor tras `waitpid` con salida natural confirmada, identidad/propiedad verificadas y cero `UNKNOWN`, y `H1c-global = NO_OBSERVABLE`), el timeout monotónico de `30 s` sin limpieza automática ni `SIGKILL` automático, el grafo exacto de `S7b` (`dtype_descriptor` compartido), la reserva documental no creada `"AUDITORIA_6G1_2026-11-27/19_runner_serie_S/"` y la validación dinámica de `"$TMPDIR"` dentro del espacio privado de `"$PREFIX"` en Termux.
