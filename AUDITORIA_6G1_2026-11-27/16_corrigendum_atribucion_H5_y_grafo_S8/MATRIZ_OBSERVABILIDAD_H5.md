# FASE 6G.1 — MATRIZ DE OBSERVABILIDAD Y ATRIBUCIÓN DE `H5` (SEPARACIÓN SUPERVISOR / PROCESO OBJETIVO)

- **Naturaleza del documento:** `ESPECIFICACIÓN DE OBSERVABILIDAD — SOLO DOCUMENTACIÓN — CERO EJECUCIÓN`
- **Destinatario técnico:** CRIS (ChatGPT)
- **Estado de ejecución actual:** `NOT_EXECUTED`
- **Estado de revisión:** `PENDIENTE_REVISION_CRIS`
- **Commit base obligatorio:** `0eabc76227582a7b48f858e191caec54030c2e20`

> **PROPÓSITO:** Definir sin ambigüedad cómo observar `/proc/<pid_objetivo>/fd` desde un proceso supervisor externo sin contaminar la tabla de descriptores del proceso objetivo, qué datos primitivos componen el inventario `H5`, cómo tratar líneas base y carreras de inspección, por qué coincidencia de inodo no equivale automáticamente a propiedad de un objeto Python, y cómo se interpretan todas las combinaciones posibles entre `H4` y `H5`.

---

## 1. Arquitectura de separación entre proceso supervisor y proceso objetivo

| Aspecto | Proceso objetivo (`pid_objetivo`) | Proceso supervisor observador (`pid_supervisor`) | Efecto sobre la validez de `H5` |
|---|---|---|---|
| **Rol funcional** | Aloja los objetos `numpy.memmap` (`m0..m3`) y ejecuta las etapas controladas del caso únicamente si en el futuro se autoriza su ejecución. | Proceso externo independiente que inspecciona desde fuera `/proc/<pid_objetivo>/fd`, `/proc/<pid_objetivo>/fdinfo` y `/proc/<pid_objetivo>/maps` en cada barrera de fase (`F0_PRE`..`F5_DISK_INTEGRITY`). | Separa físicamente en el kernel las estructuras `files_struct` del observador y del sujeto observado. |
| **Descriptores abiertos para inspeccionar `/proc`** | **Ninguno** en el diseño preferido: `pid_objetivo` no abre `/proc/self/fd` ni mantiene descriptores auxiliares de observación sobre `m0..m3`. | Abre temporalmente `/proc/<pid_objetivo>/fd` y `/proc/<pid_objetivo>/fdinfo/<n>` en su propia tabla `/proc/<pid_supervisor>/fd` y los cierra al concluir cada lectura. | El descriptor temporal empleado por el supervisor para enumerar `/proc/<pid_objetivo>/fd` **no existe en `/proc/<pid_objetivo>/fd`** y jamás forma parte del inventario de `pid_objetivo`. |
| **Canal de sincronización de fases (si llegara a implementarse)** | Pausa en barrera quiescente antes de continuar a la fase siguiente, emitiendo sólo primitivos (`phase_id`, booleanos `weakref`, contador `gc_collections_delta`). | Mientras `pid_objetivo` está quiescente en la barrera, toma la instantánea externa de `/proc/<pid_objetivo>/*` y sólo después autoriza continuar. Los extremos de tubería existen ya en `F0_PRE` (`pipe:[ino]`) y nunca apuntan a archivos `.npy`. | Evita mutaciones voluntarias del caso durante el escaneo y distingue cualquier cambio inesperado como actividad ajena o carrera. |
| **Prohibiciones estrictas** | Prohibido usar `os.dup()` como supuesto descriptor retenido por `memmap`; prohibido mantener un archivo/descriptor auxiliar abierto para simular persistencia del sujeto; prohibido `_mmap.close()`. | Prohibido atribuir jamás al `memmap` un descriptor perteneciente al supervisor; prohibido inferir ausencia de descriptores cuando falla la lectura de `/proc/<pid_objetivo>/fd` o `fdinfo`. | Elimina falsos positivos y falsos negativos inducidos por el propio instrumento. |

---

## 2. Esquema documental de campos observables en cada instantánea `H5`

Para cada medición en `F0_PRE`, `F1_OPEN_ALIVE`, `F2_POST_FLUSH_ARR_ALIVE`, `F3_RETENTION_CHECK`, `F4_NATURAL_RELEASE` y `F5_DISK_INTEGRITY`, el inventario `H5` del proceso objetivo registra:

| Campo | Nivel | Contenido documental exacto | Comportamiento si no está disponible |
|---|---|---|---|
| `target_pid` | Instantánea | Entero `pid_objetivo` inspeccionado (distinto de `supervisor_pid`). | Obligatorio; sin `target_pid` válido la observación es `UNKNOWN`. |
| `phase_id` / `seq_no` / `observed_at_ns` | Instantánea | Fase canónica (`F0_PRE`..`F5_DISK_INTEGRITY`), orden monotónico e instante monotónico del supervisor. | Obligatorio en toda instantánea. |
| `directory_scan_status` | Instantánea | Estado global del recorrido de `/proc/<pid_objetivo>/fd`: `COMPLETE`, `PERMISSION_DENIED` o `INCOMPLETE_ERROR` (con `errno`). | Si `!= COMPLETE`, queda prohibido afirmar ausencia de descriptores (`H5 = UNKNOWN`). |
| `fd_num` | Por descriptor | Número entero `n` observado en `/proc/<pid_objetivo>/fd/<n>`. | Registrado tal como apareció en la enumeración del directorio. |
| `link_target` | Por descriptor | Cadena destino leída de `/proc/<pid_objetivo>/fd/<n>`, cuando sea accesible. | `None` + estado de error o carrera correspondiente. |
| `file_identity_stat` | Por descriptor | Tipo de objeto del sistema de archivos (`regular`, `pipe`, `socket`, `chr`, `anon_inode`, etc.) y tamaño si `stat`/`fstat` prospera. | `None` si desapareció en carrera o hubo error de permisos/sistema. |
| `dev_inode` | Por descriptor | Tupla `(dev_major, dev_minor, st_ino)` derivada de `st_dev` y `st_ino` cuando `stat`/`fstat` prospera. | `None` si `stat`/`fstat` no pudo completarse. |
| `fdinfo_record` | Por descriptor | Lectura de `/proc/<pid_objetivo>/fdinfo/<n>`: `flags` octales, modo de acceso (`O_RDONLY`, `O_WRONLY`, `O_RDWR`), `pos` y `mnt_id`, más estado `READABLE` / `UNREADABLE`. | Si para un descriptor relacionado con un archivo `.npy` monitorizado en fase viva `fdinfo` es ilegible, rige `Decisión D4` -> `UNKNOWN`. |
| `entry_observation_state` | Por descriptor | Uno de: **`LEGIBLE`**, **`DESAPARECIDO_EN_CARRERA`**, **`PERMISO_DENEGADO`**, **`OTRO_ERROR`**. | Nunca se omiten entradas fallidas: toda entrada vista en el directorio queda trazada con su estado. |
| `relation_and_attribution` | Por descriptor | Separación explícita en dos subcampos: (1) `file_relation`: `MATCHES_CASE_INODE(m_k)` / `NO_MATCH` / `INDETERMINATE`; (2) `python_attribution`: `NO_ATRIBUIBLE` o `UNKNOWN` cuando la evidencia no baste para probar propiedad por un objeto Python específico, o relación controlada acotada sin afirmar retención exclusiva por `memmap`. | Evita confundir coincidencia de archivo con prueba de propiedad de objeto Python. |

---

## 3. Línea base, carreras y matriz de límites de atribución en `H5`

### 3.1. Reglas de línea base (`F0_PRE`) y comparación posterior (`F1`..`F5`)

| Situación observada respecto de `F0_PRE` | Qué acredita objetivamente | Qué **NO** acredita por sí sola | Clasificación obligatoria |
|---|---|---|---|
| **Descriptor presente en `F0_PRE` hacia tubería/consola estándar (`fd 0, 1, 2`, tubería de barrera) con `NO_MATCH` frente a inodos `m0..m3`** | Descriptor preexistente del entorno del proceso objetivo sin relación con los archivos `.npy` del caso. | No implica anomalía sobre `m0..m3`. | Registrado en inventario completo con `file_relation = NO_MATCH`. |
| **Descriptor nuevo post-`F0_PRE` cuyo `(st_dev, st_ino)` NO coincide con ningún `m0..m3`** | Apertura posterior a `F0_PRE` hacia un recurso distinto de `m0..m3` (p. ej. biblioteca o runtime). | **No pertenece automáticamente al `memmap`** por el solo hecho de ser posterior a `F0_PRE`. | `file_relation = NO_MATCH`; `python_attribution = NO_ATRIBUIBLE` (nunca adjudicado al `memmap`). |
| **Reutilización del mismo número entero `fd = n` con distinto `(st_dev, st_ino)` o distinto `fdinfo` entre dos fases** | El kernel cerró una descripción previa y reasignó el entero `n` a otra apertura. | No demuestra continuidad del mismo recurso ni retención por el mismo objeto. | Comparar siempre por `(dev_major, dev_minor, st_ino)` y `fdinfo`, jamás sólo por igualdad de `fd_num`. |
| **Descriptor abierto en `pid_objetivo` cuyo `(st_dev, st_ino)` coincide con `m_k` (`MATCHES_CASE_INODE(m_k)`)** | Existe en `pid_objetivo` al menos una descripción abierta hacia el mismo archivo subyacente `m_k`. | **No demuestra por sí solo qué objeto Python concreto (una instancia `memmap`, un `mmap.mmap` directo u otra apertura en el proceso) es su propietario.** | En fase viva: registrar relación con el archivo `m_k` sin sobreatribuir propiedad Python exclusiva; tras una liberación esperada (`LIBRE(m_k)`): su persistencia en `pid_objetivo` impide declarar `H5 = PASS` (`FAIL` si es persistencia controlada demostrada del recurso del caso, o `UNKNOWN` / `NO_ATRIBUIBLE` si el origen no puede establecerse). |
| **Entrada vista al abrir `/proc/<pid_objetivo>/fd` que falla con `ENOENT` al leer enlace, `stat` o `fdinfo` (`DESAPARECIDO_EN_CARRERA`)** | Un descriptor se cerró concurrentemente en `pid_objetivo` durante la ventana de inspección. | **Jamás constituye evidencia de que un mapping VMA haya desaparecido (`H4`), ni permite asumir `0` descriptores limpios si su identidad no pudo verificarse.** | Registrar carrera explícita (`DESAPARECIDO_EN_CARRERA`); `H5` de esa instantánea = **`UNKNOWN`** (y nunca convertir en `PASS` de `H4` ni de `H5`). |
| **Fallo de lectura en `/proc/<pid_objetivo>/fd` o en `fdinfo` (`PERMISO_DENEGADO` u `OTRO_ERROR`)** | Imposibilidad de completar la observación desde el supervisor. | **Jamás acredita ausencia de descriptores abiertos.** | `H5 = UNKNOWN` obligatorio y limpieza diferida (`DEFERRED_DUE_TO_UNKNOWN`). |

---

## 4. Tabla completa de combinaciones interpretables `H4` / `H5` (sin inventar resultados de ejecución)

Todos los casos de la Serie S se encuentran actualmente en estado **`NOT_EXECUTED`**. La tabla siguiente define de forma abstracta y normativa cómo debe interpretarse cada combinación posible entre `H4` (`/proc/<pid_objetivo>/maps`) y `H5` (`/proc/<pid_objetivo>/fd`) para un archivo objetivo `m_k`:

| Estado observado en `H4` (VMA en `/proc/<pid_objetivo>/maps`) | Estado observado en `H5` (descriptores hacia el inodo de `m_k` en `/proc/<pid_objetivo>/fd`) | ¿Combinación físicamente posible en POSIX / Linux / Android? | Interpretación técnica estricta | Regla sobre independencia de resultados `H4` y `H5` |
|---|---|---|---|---|
| **VMA presente** (`vma_count >= 1`, lectura completa) | **`0` descriptores observados** (inventario completo, sin carreras) | **SÍ (plenamente válida)** | El archivo continúa mapeado en el espacio de direcciones del proceso objetivo aunque el descriptor usado al crear el mapping ya se haya cerrado. **Ausencia de descriptor NO implica mapping ausente.** | Si la fase espera mapping activo: `H4 = PASS` y `H5 = PASS` (observación consistente con `0` fds). Si la fase esperaba liberación total: `H4 = FAIL` (VMA persistente) y `H5 = PASS` (`0` fds); caso global = `FAIL` y prohibido `unlink`. |
| **VMA presente** (`vma_count >= 1`, lectura completa) | **`>= 1` descriptor observado con `fdinfo` legible** (inventario completo) | **SÍ** | Coexisten una región mapeada activa y al menos un descriptor abierto hacia el mismo archivo en `pid_objetivo`. **La presencia del descriptor prueba relación con el archivo, no por sí sola retención de referencia Python por `np.memmap`.** | Si la fase espera mapping activo: `H4 = PASS` y `H5 = PASS` (registrando descriptivamente los fds y su atribución/límite). Si la fase esperaba liberación total: `H4 = FAIL` y `H5 = FAIL` (o `UNKNOWN` si la atribución del fd fuera indeterminable, manteniéndose el caso global en `FAIL` por `H4 = FAIL`). |
| **VMA ausente** (`vma_count == 0`, lectura completa) | **`0` descriptores observados** (inventario completo, sin carreras) | **SÍ** | No subsiste en `pid_objetivo` ni región mapeada ni descriptor abierto hacia `m_k`. | Si la fase espera liberación total: `H4 = PASS` y `H5 = PASS`. Si la fase esperaba mapping retenido (p. ej. `m3` en `S8`): `H4 = FAIL` (pérdida de retención esperada), con `H5` evaluado aparte. |
| **VMA ausente** (`vma_count == 0`, lectura completa) | **`>= 1` descriptor observado** (inventario completo) | **SÍ** | La región de memoria ya fue desmapeada (`munmap`), pero en `pid_objetivo` permanece abierto al menos un descriptor hacia el mismo archivo. **La presencia de descriptor no implica VMA activo ni por sí sola referencia Python en `memmap`.** | Si la fase espera liberación total: `H4 = PASS` (VMA efectivamente ausente), mientras `H5 = FAIL` si el descriptor es fuga del caso o `UNKNOWN` (`NO_ATRIBUIBLE`) si no puede atribuirse; prohibido `unlink` automático en ambos supuestos. |
| **VMA presente o ausente** (lectura completa) | **Lectura `fd` / `fdinfo` incompleta, permiso denegado o carrera `ENOENT`** | **SÍ (incidencia de observabilidad)** | El estado del VMA es conocido con certeza, pero el inventario de descriptores de `pid_objetivo` no es íntegro. | **`H4` conserva su propio veredicto (`PASS` o `FAIL`)** y **`H5 = UNKNOWN`**. El caso no puede recibir `PASS` global y la limpieza de recursos afectados queda diferida. |
| **Lectura de `maps` incompleta o ilegible** | **`0` o `>= 1` descriptores observados** (inventario `fd` completo) | **SÍ (incidencia de observabilidad)** | El inventario de descriptores es conocido, pero se desconoce si subsiste un VMA activo en `pid_objetivo`. | **`H4 = UNKNOWN`** y **`H5` conserva su propio veredicto**; **jamás se usa `0` descriptores en `H5` para suplir `H4 = UNKNOWN`**, y queda prohibido `unlink`. |
| **Lectura de `maps` incompleta o ilegible** | **Lectura `fd` / `fdinfo` incompleta o ilegible** | **SÍ (incidencia doble)** | Carencia simultánea de observabilidad completa en VMA y descriptores. | `H4 = UNKNOWN`, `H5 = UNKNOWN`, veredicto global `UNKNOWN` y limpieza diferida obligatoria. |
