# FASE 6G.1 — MATRIZ DE AUTORIZACIÓN DE LIMPIEZA POR RECURSO (`CORRECCIÓN A`)

- **Destinatario técnico:** CRIS (ChatGPT)
- **Naturaleza del documento:** `MATRIZ NORMATIVA DE COMPUERTA DE LIMPIEZA POR RANURA — SOLO DOCUMENTACIÓN — CERO EJECUCIÓN`
- **Estado actual de la Serie S (`S1a`–`S8`):** `NOT_EXECUTED`
- **Estado de revisión:** `PENDIENTE_REVISION_CRIS`
- **Commit base obligatorio:** `7acb26f53c1077db124697fe5247816744b52dfe`

> **REGLA CENTRAL:** Ningún archivo temporal `m_k` (`k ∈ {0, 1, 2, 3}`) se evalúa mediante un booleano global del caso ni mediante `H4`/`H5` aislados. La autorización de `os.unlink(ruta_m_k)` en el proceso objetivo es un vector de cuatro decisiones independientes `[auth(m0), auth(m1), auth(m2), auth(m3)]` donde cada ranura exige cumplir **conjuntamente las 9 condiciones obligatorias (`C1..C9`)**, sin inferir jamás `H2` ni `H3` a partir de `H4`/`H5` y sin borrar jamás un recurso afectado por `UNKNOWN`.

---

## 1. Las nueve condiciones conjuntas por ranura individual `m_k` (`C1`–`C9`)

Para cada ranura `m_k` (`k ∈ {0, 1, 2, 3}`), `auth_objetivo(m_k) == AUTORIZADO_UNLINK` **sí y sólo sí** las nueve condiciones siguientes valen simultáneamente `CUMPLIDA`:

| Código | Condición individual evaluada sobre la ranura `m_k` | Fase / momento en que queda acreditada | Quién la verifica | Efecto inmediato si NO se cumple en `m_k` |
|---|---|---|---|---|
| **`C1`** | **Liberación esperada en `F4`:** la especificación canónica del caso espera que `m_k` esté libre en `F4_NATURAL_RELEASE` (`expected_free_in_F4[k] == True`). | Definición estática del caso (`F4`) | Supervisor | `m_k` queda excluida de `mascara_provisional` y de `mascara_definitiva` (caso exacto de `m3` en `S8`). |
| **`C2`** | **`H1a` y `H1b` limpios sobre `m_k`:** no subsisten referencias locales del caso (`H1a`) ni contenedores externos controlados (`H1b`) que retengan a `m_k`. | `F4_NATURAL_RELEASE` (Paso 2) | Proceso objetivo + Supervisor | Si persiste retención controlada indebida -> `FAIL`; si no puede acreditarse -> `UNKNOWN`; **prohibido `unlink(m_k)`**. |
| **`C3`** | **`H2 == PASS` sobre `m_k` (nunca inferido de `H4`/`H5`):** la sonda débil `weakref.ref(arr_k)()` acredita explícitamente la desaparición del objeto `numpy.memmap` (`arr_alive[k] == False`). | `F4_NATURAL_RELEASE` (Paso 1/2) | Proceso objetivo -> Supervisor | **Prohibido `unlink(m_k)`** aunque `vma_count[k] == 0` y `0` fds. |
| **`C4`** | **`H3 == PASS` sobre `m_k` (nunca inferido de `H4`/`H5`):** la sonda débil `weakref.ref(mmap_k)()` acredita explícitamente la desaparición natural del objeto `mmap.mmap` (`mmap_alive[k] == False`, sin `close()` manual). | `F4_NATURAL_RELEASE` (Paso 1/2) | Proceso objetivo -> Supervisor | **Prohibido `unlink(m_k)`** aunque `H2`, `H4` o `H5` fuesen `PASS`. |
| **`C5`** | **`H4 == PASS` sobre `m_k`:** lectura `COMPLETE` de `/proc/<pid_objetivo>/maps` con `0` entradas VMA cuyo `(dev_major, dev_minor, st_ino)` coincida con `inode_key[k]`. | `F4_NATURAL_RELEASE` (Paso 2) | Supervisor externo | Si `vma_count[k] >= 1` -> `FAIL`; si lectura incompleta -> `UNKNOWN`; **prohibido `unlink(m_k)`**. |
| **`C6`** | **`H5 == PASS` sobre `m_k`:** lectura `COMPLETE` de `/proc/<pid_objetivo>/fd` y `fdinfo` aplicable sin ningún descriptor abierto coincidente con `inode_key[k]` y sin carreras `ENOENT`. | `F4_NATURAL_RELEASE` (Paso 2) | Supervisor externo | Si persiste fd -> `FAIL`/`UNKNOWN`; si lectura incompleta o carrera -> `UNKNOWN`; **prohibido `unlink(m_k)`**. |
| **`C7`** | **Cero `UNKNOWN` en dimensiones obligatorias de `m_k`:** ninguna dimensión obligatoria aplicable a `m_k` (`H1a`, `H1b`, `H1c-controlado`, `H1c-observado`, `H2`, `H3`, `H4`, `H5`, `gc_collections_delta == 0` ni `F5`) está en `UNKNOWN` (`H1c-global` permanece siempre `NO_OBSERVABLE`). | `F4` (para máscara provisional) y `F5` (para máscara definitiva) | Supervisor | **`UNKNOWN` bloquea incondicionalmente el borrado de `m_k`** (`DEFERRED_DUE_TO_UNKNOWN`). |
| **`C8`** | **`F5_DISK_INTEGRITY == PASS` sobre `m_k`:** sobre el archivo aún existente, `os.lstat` acredita `S_ISREG`, mismo `inode_key[k]`, `st_uid == os.getuid()` y `st_size` esperado, y doble lectura secuencial confirma el `SHA-256` determinista de `m_k`. | `F5_DISK_INTEGRITY` (Paso 3 de Corrección B) | Proceso objetivo -> Supervisor | Si falla identidad o `SHA-256` -> `FAIL`; si lectura interrumpida -> `UNKNOWN`; **prohibido `unlink(m_k)`** (conservación forense). |
| **`C9`** | **Persistencia confirmada del anexo `F5` (`F5_REGISTRADO_OK`):** el supervisor persistió atómicamente el anexo `F5` independiente (`fsync` archivo + renombrado atómico + `fsync` directorio) y devolvió `F5_REGISTRADO_OK` incluyendo a `m_k` en `mascara_definitiva`. | Paso 6 de Corrección B (antes de `unlink`) | Supervisor -> Proceso objetivo | Sin `F5_REGISTRADO_OK` recibido dentro del timeout de `30 s`, el proceso objetivo ejecuta **`0` llamadas a `unlink`**. |

---

## 2. Evaluación en dos etapas: máscara provisional (`SELLADO_OK`) vs máscara definitiva (`F5_REGISTRADO_OK`)

| Etapa | Condiciones verificadas por ranura `m_k` | Mensaje emitido por el supervisor | Qué habilita exactamente en el proceso objetivo |
|---|---|---|---|
| **Compuerta 1 (`mascara_provisional`)** | `C1 ∧ C2 ∧ C3 ∧ C4 ∧ C5 ∧ C6 ∧ C7(hasta F4)` + registro `H1`–`H5` sellado atómicamente (Paso 1 de Corrección B). | `SELLADO_OK(mascara_provisional)` | Habilita únicamente **ejecutar `F5_DISK_INTEGRITY`** sobre los archivos aún existentes. **No autoriza ningún `unlink`.** |
| **Compuerta 2 (`mascara_definitiva`)** | `m_k ∈ mascara_provisional` **y** `C8(m_k) == CUMPLIDA` **y** `C7(incluyendo F5)` **y** anexo `F5` independiente sellado atómicamente (Pasos 5–6 de Corrección B). | `F5_REGISTRADO_OK(mascara_definitiva)` | Habilita ejecutar `os.unlink(ruta_m_k)` **sólo para cada `m_k ∈ mascara_definitiva`** (previa comprobación `os.lstat` inmediata de `inode_key[k]` y `S_ISREG`). |

---

## 3. Matriz por ranura individual (`m0`, `m1`, `m2`, `m3`) para los 12 casos canónicos (`S1a`–`S8`)

Nota: en los 12 casos el estado actual de ejecución es **`NOT_EXECUTED`** y `H1c-global` permanece siempre como **`NO_OBSERVABLE`**. La tabla muestra la decisión esperada **por ranura individual** cuando todas las observaciones son íntegras y conformes, frente al efecto aislado de un fallo o `UNKNOWN` en una ranura concreta:

| Casos canónicos | Ranura | `C1` (`expected_free_in_F4`) | `C2..C7` esperadas en `F4` (sin `UNKNOWN`) | `mascara_provisional` (`SELLADO_OK`) | `C8` + `C9` esperadas en `F5` | `mascara_definitiva` (`F5_REGISTRADO_OK`) en objetivo | Limpieza diferida en supervisor post-`waitpid` |
|---|---|---|---|---|---|---|---|
| **`S1a`, `S1b`, `S2`, `S3`, `S4`, `S5`, `S6a`, `S6b`, `S6c`, `S7a`, `S7b`** | **`m0`** | `True` | `C2..C7 = PASS` | Incluida (`SÍ`) | `F5 = PASS` + anexo persistido | **`AUTORIZADO_UNLINK(m0)`** | No requiere archivo si ya fue desvinculado; si `m0` tuvo `UNKNOWN`/`FAIL` -> **NO borrar** (`CONSERVAR`). |
| *(ídem `S1a`–`S7b`)* | **`m1`** | `True` | `C2..C7 = PASS` | Incluida (`SÍ`) | `F5 = PASS` + anexo persistido | **`AUTORIZADO_UNLINK(m1)`** | Ídem `m0` (evaluación independiente por ranura). |
| *(ídem `S1a`–`S7b`)* | **`m2`** | `True` | `C2..C7 = PASS` | Incluida (`SÍ`) | `F5 = PASS` + anexo persistido | **`AUTORIZADO_UNLINK(m2)`** | Ídem `m0` (evaluación independiente por ranura). |
| *(ídem `S1a`–`S7b`)* | **`m3`** | `True` | `C2..C7 = PASS` | Incluida (`SÍ`) | `F5 = PASS` + anexo persistido | **`AUTORIZADO_UNLINK(m3)`** | Ídem `m0`; sólo si las `4` ranuras fueron desvinculadas legítimamente y `dir_caso` está vacío y verificado por `lstat` -> `os.rmdir(dir_caso)`. |
| **`S8` (control negativo cíclico)** | **`m0`** | `True` | `C2..C7 = PASS` | Incluida (`SÍ`) | `F5 = PASS` + anexo persistido | **`AUTORIZADO_UNLINK(m0)`** (sólo si `m0` cumple `C1..C9`) | Si `m0` tuvo `UNKNOWN`/`FAIL` -> **NO borrar** (`CONSERVAR`). |
| **`S8` (control negativo cíclico)** | **`m1`** | `True` | `C2..C7 = PASS` | Incluida (`SÍ`) | `F5 = PASS` + anexo persistido | **`AUTORIZADO_UNLINK(m1)`** (sólo si `m1` cumple `C1..C9`) | Si `m1` tuvo `UNKNOWN`/`FAIL` -> **NO borrar** (`CONSERVAR`). |
| **`S8` (control negativo cíclico)** | **`m2`** | `True` | `C2..C7 = PASS` | Incluida (`SÍ`) | `F5 = PASS` + anexo persistido | **`AUTORIZADO_UNLINK(m2)`** (sólo si `m2` cumple `C1..C9`) | Si `m2` tuvo `UNKNOWN`/`FAIL` -> **NO borrar** (`CONSERVAR`). |
| **`S8` (control negativo cíclico)** | **`m3`** | **`False`** (retenido por ciclo deliberado) | `H2`, `H3` y `H4` retenidos por diseño (`arr_alive[3]=T`, `mmap_alive[3]=T`, `vma[3]>=1`) | **Excluida siempre (`NO`)** | `F5` verifica identidad e integridad disponibles mientras sigue mapeado | **`PROHIBIDO_SIEMPRE_EN_OBJETIVO`** (`m3` jamás entra en `mascara_definitiva`) | **Únicamente después de `waitpid`** confirmando salida natural del hijo, sin ningún `UNKNOWN` sobre `m3`, y tras verificar propiedad e identidad (`os.lstat`: `S_ISREG`, `st_uid`, mismo `inode_key[3]`) -> `os.unlink(m3)` y luego `os.rmdir(dir_S8)`. |

---

## 4. Casos de rechazo por ranura (ejemplos normativos de no colapso)

| Situación observada en una ranura concreta `m_k` | Evaluación de `auth_objetivo(m_k)` | Razón normativa exacta |
|---|---|---|
| `H4 == PASS` (`vma==0`) y `H5 == PASS` (`0` fds), pero **`H2` o `H3` no es `PASS`** (p. ej. `mmap_alive[k] == True` o sonda no acreditada) | **`DENEGADO`** | Prohibido inferir `H2` o `H3` a partir de `H4`/`H5` (`C3` y `C4` son obligatorias por sí mismas). |
| `C1..C8` cumplidas en `m0, m1, m2`, pero en `m2` la lectura de `fdinfo` o `F5` quedó en **`UNKNOWN`** | `m0, m1` pueden autorizarse si reciben `F5_REGISTRADO_OK([m0, m1])`; **`m2` queda `DENEGADO` (`DEFERRED_DUE_TO_UNKNOWN`)** y `dir_caso` no se borra | La decisión es por ranura individual; un `UNKNOWN` impide borrar el recurso afectado y el directorio que lo contiene. |
| `C1..C8` cumplidas en `m0..m3`, el objetivo envía `F5`, pero **expira el timeout de `30 s` o se cierra el canal antes de recibir `F5_REGISTRADO_OK`** | **`DENEGADO` para `m0, m1, m2, m3` (`0` llamadas a `unlink`)** | Sin confirmación `C9` de que el anexo `F5` quedó persistido por el supervisor, queda prohibida toda limpieza. |
| En `S8`, el proceso objetivo no termina dentro del plazo esperado y no puede confirmarse su salida natural en `waitpid` | **`DENEGADO` también en el supervisor para `m3` y `dir_S8`** | Prohibido usar `SIGKILL` automático y prohibido borrar `m3` sin terminación natural confirmada (`Corrección C`). |
