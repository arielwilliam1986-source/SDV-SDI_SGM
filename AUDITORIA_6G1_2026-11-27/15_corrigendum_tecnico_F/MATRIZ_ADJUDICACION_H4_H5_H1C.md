# FASE 6G.1 — MATRIZ DE ADJUDICACIÓN DE `H4`, `H5` Y `H1c`

- **Naturaleza del documento:** `MATRIZ NORMATIVA COMPLEMENTARIA — SOLO DOCUMENTACIÓN — CERO EJECUCIÓN`
- **Destinatario técnico:** CRIS (ChatGPT)
- **Estado de ejecución actual:** `NOT_EXECUTED`
- **Estado de revisión:** `PENDIENTE_REVISION_CRIS`
- **Commit padre exacto:** `ef230069504d3a1c23bf049797132330cbd1d7d1`

> **CONSERVACIÓN DE LA MATRIZ CANÓNICA:** Este documento complementa a `15_corrigendum_protocolo_dinamico_F/MATRIZ_CANONICA_SERIE_S.md` sin reescribirla, sin renumerar ningún caso (`S1a`, `S1b`, `S2`, `S3`, `S4`, `S5`, `S6a`, `S6b`, `S6c`, `S7a`, `S7b`, `S8`) y sin alterar las decisiones `D1`–`D6`. Define los dominios exactos de resultados permitidos (`PASS`, `FAIL`, `UNKNOWN`, `NOT_EXECUTED`, `NO_OBSERVABLE`) y las reglas independientes de adjudicación de `H4`, `H5` y `H1c`.

---

## 1. Dominios de valores permitidos por dimensión

| Dimensión / indicador | Qué representa exactamente | Conjunto cerrado de resultados permitidos | Valor actual (sin ejecución) | Prohibiciones expresas |
|---|---|---|---|---|
| **`H4` (persistencia / desaparición de VMA)** | Presencia (`vma_count[k] >= 1`) o ausencia (`vma_count[k] == 0`) de regiones mapeadas en `/proc/<pid>/maps` para `(dev_major, dev_minor, st_ino)` frente a la expectativa de la fase/caso. | `PASS`, `FAIL`, `UNKNOWN`, `NOT_EXECUTED` | `NOT_EXECUTED` | Prohibido inferir `H4 = PASS` a partir de `observed_subject_fds == []` (`H5`); prohibido alterar `H4` por un `UNKNOWN` ocurrido en `H5`. |
| **`H5` (descriptores abiertos atribuibles al sujeto)** | Inventario de descriptores realmente abiertos en `/proc/<pid>/fd` hacia `(dev_major, dev_minor, st_ino)` excluyendo descriptores acreditados como `observer-owned`. | `PASS`, `FAIL`, `UNKNOWN`, `NOT_EXECUTED` | `NOT_EXECUTED` | Prohibido exigir `matched_fds[k] == [fd_dup_k]` mientras el mapping vive; prohibido usar un `os.dup()` del observador como evidencia de descriptor del `memmap`; prohibido inferir desmapeo por `observed_subject_fds == []`. |
| **`H1c-controlado`** | Ausencia (en `S1a`–`S7b`) o presencia deliberada (en `S8`) de un ciclo de referencias dentro del subgrafo explícitamente construido y controlado por el caso. | `PASS`, `FAIL`, `UNKNOWN`, `NOT_EXECUTED` | `NOT_EXECUTED` | Prohibido extrapolar `H1c-controlado = PASS` al heap completo del proceso. |
| **`H1c-observado`** | Compatibilidad de la retención o caída observada del objeto objetivo bajo `gc.disable()` (`0` colecciones GC) con la hipótesis cíclica del grafo controlado (especialmente el control negativo `S8`). | `PASS`, `FAIL`, `UNKNOWN`, `NOT_EXECUTED` | `NOT_EXECUTED` | Prohibido interpretar la liberación de `m0..m3` como prueba de que el instrumento detecta todos los ciclos posibles del proceso. |
| **`H1c-global`** | Ausencia de cualquier ciclo de referencias en la totalidad del heap del proceso. | **`NO_OBSERVABLE`** (único valor válido con la instrumentación pasiva definida) | **`NO_OBSERVABLE`** | **Prohibido adjudicar `TRUE` o `PASS` en ninguna circunstancia.** |
| **Veredicto agregado del caso (`S1a`–`S8`)** | Síntesis conservadora de `H2`, `H3`, `H4`, `H5`, `H1c-controlado`, `H1c-observado`, `gc_collections_delta == 0` y `F5_DISK_INTEGRITY` (sin convertir `H1c-global = NO_OBSERVABLE` en fallo ni en `PASS` global de heap). | `PASS`, `FAIL`, `UNKNOWN`, `NOT_EXECUTED` | `NOT_EXECUTED` | Precedencia estricta `FAIL > UNKNOWN > PASS`; prohibido convertir `UNKNOWN` o `NOT_EXECUTED` en `PASS`. |

---

## 2. Matriz de adjudicación independiente de `H4` y `H5` por ranura `m_k`

En todas las tablas siguientes, `observed_subject_fds[k]` denota la lista ordenada de descriptores abiertos hacia el inodo de `m_k` **después de excluir** cualquier descriptor debidamente registrado como `observer-owned` (cuya creación, propietario y cierre verificado deben constar por separado y nunca contarse como descriptor del `memmap`).

### 2.1. Cuando la fase/caso exige que el mapping de `m_k` esté **ACTIVO / RETENIDO** (`VIVO(m_k)` o `SOLO_MMAP_VIVO(m_k)`)

Ejemplos: `m0..m3` en `F1_OPEN_ALIVE` y `F2_POST_FLUSH_ARR_ALIVE`; `m0..m3` en `F3_RETENTION_CHECK` de `S1a`, `S1b`, `S6a`; `m3` en `F3_RETENTION_CHECK` de `S2`, `S3`, `S4`, `S5`, `S6b`, `S6c`, `S7a`; `m2` en `F3_RETENTION_CHECK` de `S7b`; y `m3` en `F3_RETENTION_CHECK` y `F4_NATURAL_RELEASE` de `S8`.

| Dimensión | Condición para `PASS` | Condición para `FAIL` | Condición para `UNKNOWN` |
|---|---|---|---|
| **`H4` (independiente)** | `maps_observation.status == "complete"` **y** `vma_count[k] >= 1`. | `maps_observation.status == "complete"` **y** `vma_count[k] == 0` (el mapping desapareció cuando debía persistir). | `maps_observation.status != "complete"` (`"incomplete"` o `"unreadable"`). |
| **`H5` (independiente, sin exigir `[fd_dup_k]`)** | `fd_observation.complete == True` **y**: (a) si `observed_subject_fds[k] == []`, se registra `0` descriptores abiertos (válido: `numpy.memmap` puede mantener el VMA tras cerrarse el descriptor original); o (b) si `observed_subject_fds[k]` es no vacío, todos sus `fdinfo` son legibles y coherentes (`Decisión D4`). | Se detecta violación de aislamiento atribuible al propio diseño (p. ej. descriptor `observer-owned` no cerrado según contrato cuando debía estar cerrado). **Tener `0` descriptores del sujeto con VMA viva NO es `FAIL`.** | `fd_observation.complete != True`, **o** `observed_subject_fds[k]` contiene algún descriptor cuyo `/proc/<pid>/fdinfo/<fd>` resulta ilegible (`Decisión D4`). |

### 2.2. Cuando la fase/caso exige que `m_k` esté **COMPLETAMENTE LIBERADO** (`LIBRE(m_k)`)

Ejemplos: `m0..m2` en `F3_RETENTION_CHECK` de `S2`, `S3`, `S4`, `S5`, `S6b`, `S6c`, `S7a`, `S8`; `m0, m1, m3` en `F3_RETENTION_CHECK` de `S7b`; `m0..m3` en `F4_NATURAL_RELEASE` de `S1a`–`S7b`; y `m0..m2` en `F4_NATURAL_RELEASE` de `S8`.

| Dimensión | Condición para `PASS` | Condición para `FAIL` | Condición para `UNKNOWN` |
|---|---|---|---|
| **`H4` (independiente)** | `maps_observation.status == "complete"` **y** `vma_count[k] == 0`. | `maps_observation.status == "complete"` **y** `vma_count[k] >= 1` (persistencia indebida de VMA). | `maps_observation.status != "complete"`. |
| **`H5` (independiente)** | `fd_observation.complete == True` **y** `observed_subject_fds[k] == []` (`0` descriptores abiertos del sujeto hacia ese inodo). | `fd_observation.complete == True` **y** `observed_subject_fds[k] != []` (fuga o persistencia indebida de descriptor abierto tras la liberación esperada). | `fd_observation.complete != True`. |

### 2.3. Tabla de combinaciones ortogonales `H4` vs `H5` tras una liberación esperada (`LIBRE(m_k)`)

| `H4_result` (`/proc/maps`) | `H5_result` (`/proc/fd`) | Significado físico exacto | Efecto sobre `H4` y `H5` individuales | Contribución al veredicto global del caso y a limpieza |
|---|---|---|---|---|
| `PASS` (`vma_count == 0`) | `PASS` (`observed_subject_fds == []`) | Ni VMA ni descriptores del sujeto siguen abiertos. | Se conservan `H4=PASS`, `H5=PASS`. | Permite `PASS` (si `H2`, `H3`, `F5` y `GC` también cumplen) y habilita `unlink` tras `F5` y sellado. |
| `FAIL` (`vma_count >= 1`) | `PASS` (`observed_subject_fds == []`) | **El mapping sigue vivo sin descriptor abierto** (`H5` jamás implica `H4`). | Se conservan `H4=FAIL`, `H5=PASS`. | Caso = **`FAIL`** por VMA retenida; **prohibido `unlink` en el hijo**. |
| `PASS` (`vma_count == 0`) | `FAIL` (`observed_subject_fds != []`) | El VMA se desmapeó, pero quedó al menos un descriptor abierto hacia el archivo. | Se conservan `H4=PASS`, `H5=FAIL`. | Caso = **`FAIL`** por descriptor retenido; **prohibido `unlink` en el hijo**. |
| `PASS` (`vma_count == 0`) | `UNKNOWN` (inv. `fd` incompleto) | Desmapeo de VMA probado, pero tabla de descriptores incompleta. | **`H4` sigue siendo `PASS`** y **`H5` es `UNKNOWN`** (no se contaminan entre sí). | Caso = **`UNKNOWN`** (salvo `FAIL` en otra condición); **limpieza diferida obligatoria**. |
| `UNKNOWN` (`maps` incompleto) | `PASS` (`observed_subject_fds == []`) | Sin descriptores abiertos visibles, pero estado del VMA desconocido. | **`H4` es `UNKNOWN`** y **`H5` sigue siendo `PASS`** (ausencia de `fd` no prueba ausencia de VMA). | Caso = **`UNKNOWN`** (salvo `FAIL` en otra condición); **limpieza diferida obligatoria**. |

---

## 3. Matriz de alcance y adjudicación de `H1a`, `H1b` y `H1c` sobre `S1a`–`S8`

| Subfamilia de casos canónicos (sin renumerar) | `H1a` (locales) en `F4` | `H1b` (estructuras + cierres/capturas controladas) en `F4` | `H1c-controlado` (grafo construido del caso) | `H1c-observado` (bajo `gc.disable()`, `0` colecciones) | `H1c-global` (heap completo del proceso) | Interpretación metodológica exacta |
|---|---|---|---|---|---|---|
| **`S1a`, `S1b`, `S6a`** (positivos de liberación tras cierre de contenedor/registro) | Limpiadas (`arr = None`, `del mm`) | Limpiadas (`.pop("memmaps")` en `S1b`; `vals` escalar en `S6a`) | Sin ciclo introducido en el grafo controlado (`PASS` al verificarse) | `PASS` ssi `m0..m3` quedan libres en `F4` sin GC (ausencia de retención cíclica sobre `m0..m3`) | **`NO_OBSERVABLE`** | Acredita liberación determinista por `refcount` de `m0..m3`; no afirma inexistencia de ciclos ajenos en el heap. |
| **`S2`, `S3`, `S4`, `S5`, `S6b`, `S6c`, `S7a`, `S7b`** (controles de retención acíclica temporal en `F3` y liberación en `F4`) | En `F3` o `H1b` existe la referencia acíclica deliberada; en `F4` queda retirada | Retirada en `F4` (`arr`, `b`, `v2`, `mv`, `g`, `fn` o `saved_dt` anulados) | Sin ciclo introducido en el grafo controlado (`PASS` al verificarse; en `S7a` se rompe la arista de retorno antes de `F3`) | `PASS` ssi el objeto retenido en `F3` cae inmediatamente en `F4` sin GC al soltar la referencia acíclica | **`NO_OBSERVABLE`** | Distingue retención acíclica reversible (local, estructura, cierre/generador o `dtype.metadata`) frente a retención cíclica; el heap global sigue siendo `NO_OBSERVABLE`. |
| **`S8`** (control negativo de ciclo deliberado bajo `gc.disable()`, sin `gc.collect()`) | Limpiadas (`arr = None; del mm; del ciclo`) | Sin referencias en contenedores ni cierres alcanzables desde raíces vivas | Ciclo deliberado construido sobre `m3` (`ciclo = [arr]; ciclo.append(ciclo)`) | `PASS` (como control negativo) ssi en `F4` **`m3` permanece retenido** (`arr_alive[3]==True`, `mmap_alive[3]==True`, `vma_count[3]>=1`) mientras `m0..m2` se liberan | **`NO_OBSERVABLE`** | Demuestra que un ciclo concreto construido deliberadamente retiene `m3` tras limpiar nombres locales; **no** demuestra detección universal de ciclos en el proceso. |
