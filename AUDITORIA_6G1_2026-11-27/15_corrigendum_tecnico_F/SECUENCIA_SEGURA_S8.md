# FASE 6G.1 — SECUENCIA SEGURA Y EXPLÍCITA `F4` / `F5` Y LIMPIEZA DIFERIDA EN `S8`

- **Naturaleza del documento:** `ESPECIFICACIÓN DE ORDEN OPERATIVO SEGURO — SOLO DOCUMENTACIÓN — CERO EJECUCIÓN`
- **Caso regulado:** `S8` (control negativo de ciclo deliberado bajo `gc.disable()`, conforme a Decisión `D5` de CRIS)
- **Destinatario técnico:** CRIS (ChatGPT)
- **Estado de ejecución actual:** `NOT_EXECUTED`
- **Estado de revisión:** `PENDIENTE_REVISION_CRIS`
- **Commit padre exacto:** `ef230069504d3a1c23bf049797132330cbd1d7d1`

> **PROPÓSITO DE SEGURIDAD:** Evitar dos defectos críticos de ordenamiento en el caso `S8`: (1) intentar comprobar la identidad o integridad de un archivo en `F5_DISK_INTEGRITY` después de haber eliminado su ruta con `unlink`, y (2) mezclar las operaciones de limpieza con la medición o permitir que la limpieza/terminación del proceso altere un resultado `UNKNOWN` o fabrique un `PASS` espurio.

---

## 1. Secuencia obligatoria de 7 pasos en `S8` (sin ambigüedades)

Tras las fases previas `F0_PRE` (`gc.disable()` activo y `gc.callbacks` registrados), `F1_OPEN_ALIVE` (creación de `m0`, `m1`, `m2`, `m3` con registro de ruta e `inode_key = "major:minor:st_ino"` obtenido por `os.lstat`), `F2_POST_FLUSH_ARR_ALIVE` (`for arr in mm.values(): arr.flush()` seguido de `ciclo = [arr]; ciclo.append(ciclo)` sobre `m3`) y `F3_RETENTION_CHECK` (ejecución de `arr = None; del mm; del ciclo`), los pasos finales de `S8` se ejecutan **estrictamente en el orden numerado `1 -> 7` siguiente**:

### Paso 1 — `F4` (`F4_NATURAL_RELEASE`): observación de liberación de `m0..m2` y retención cíclica de `m3`

Con `gc.disable()` vigente y sin haber ejecutado jamás `gc.collect()` ni `_mmap.close()`:
1. Verificar `gc_collections_delta == 0`.
2. Para `m0`, `m1` y `m2`, medir la liberación natural completa:
   - `arr_alive[k] == False` (`H2`) y `mmap_alive[k] == False` (`H3`);
   - `H4` independiente: lectura `/proc/self/maps` con `status == "complete"` y `vma_count[k] == 0`;
   - `H5` independiente: inventario `/proc/self/fd` con `complete == True` y `observed_subject_fds[k] == []`.
3. Para `m3` (objeto objetivo del ciclo deliberado), medir su persistencia activa:
   - `arr_alive[3] == True` (`H2` retenido) y `mmap_alive[3] == True` (`H3` retenido);
   - `H4` independiente: lectura `/proc/self/maps` con `status == "complete"` y `vma_count[3] >= 1`;
   - `H5` independiente: inventario `/proc/self/fd` con `complete == True`, registrando en `observed_subject_fds[3]` los descriptores realmente abiertos (`0` o más, sin exigir `[fd_dup_3]`, y con `fdinfo` legible si existiera alguno conforme a `D4`).
4. En este Paso 1 **no se elimina ni modifica ningún archivo en disco**: las cuatro rutas `ruta_m0..ruta_m3` permanecen intactas.

### Paso 2 — `F5` (`F5_DISK_INTEGRITY`): verificación de identidad e integridad mientras rutas y contenidos siguen disponibles

**Antes de ejecutar cualquier `unlink`**, mientras `ruta_m0`, `ruta_m1`, `ruta_m2` y `ruta_m3` y sus contenidos siguen plenamente disponibles en el directorio temporal exclusivo:
1. Para cada archivo `m0`, `m1`, `m2` y `m3`, ejecutar `os.lstat(ruta_m_k)` y comprobar que:
   - existe y es un archivo regular (`S_ISREG`, nunca enlace simbólico);
   - su `(major(st_dev), minor(st_dev), st_ino)` coincide exactamente con el `inode_key` registrado en `F1_OPEN_ALIVE`;
   - su tamaño `st_size` coincide con el tamaño `.npy` esperado.
2. Si y sólo si la comprobación de identidad anterior coincide, calcular por lectura secuencial ordinaria de bytes (sin crear nuevos `mmap`) el resumen `SHA-256` en dos lecturas consecutivas e independientes y verificar que ambas coinciden con el contenido determinista escrito antes de `flush()` en `F2_POST_FLUSH_ARR_ALIVE`:
   - Para `m0`, `m1` y `m2`, esta verificación constituye integridad post-liberación natural demostrada en `F4`.
   - Para `m3`, el registro consigna expresamente que la comprobación de identidad e integridad en disco se realiza con sus datos ya vaciados en `F2` mientras el mapping del hijo continúa retenido por diseño (`mapping_still_retained = True`), sin interpretar dicha lectura como evidencia de desmapeo de `m3`.
3. **Prohibición absoluta:** nunca se intentará verificar identidad ni integridad de un archivo a través de su ruta después de haberlo desvinculado o eliminado.

### Paso 3 — Sellado atómico del resultado de la observación en registro independiente de la limpieza

**Antes de iniciar cualquier desvinculación de archivos:**
1. Calcular el veredicto de observación del caso `S8` exclusivamente a partir de las mediciones de `F0_PRE`..`F5_DISK_INTEGRITY` (`PASS` del control negativo ssi `m0..m2` quedaron liberados en `F4`, `m3` permaneció retenido en `F4`, `F5` acreditó identidad e integridad disponibles, `gc_collections_delta == 0` y no hubo ningún `UNKNOWN` en `H4`, `H5` ni `F5`; `FAIL` o `UNKNOWN` según matriz en caso contrario).
2. Escribir de forma completa y sincronizar (`fsync`) el archivo de evidencia de observación del subproceso en una estructura inmutable separada de cualquier bitácora de limpieza posterior, incluyendo la tabla de propiedad acreditada (`created_path`, `inode_key`, estado de liberación en `F4` y estado de identidad en `F5` de cada `m0..m3`).
3. Una vez sellado este registro, **ninguna operación de limpieza posterior (ni en el hijo ni en el supervisor) puede modificar los campos de observación ni alterar el veredicto del caso.**

### Paso 4 — Desvinculación parcial en el hijo únicamente de archivos con liberación e identidad demostradas

Dentro del subproceso hijo, **después del sellado del Paso 3**:
1. Evaluar individualmente cada candidato `m_k`:
   - **`m3` queda excluido incondicionalmente de `unlink` en el hijo**, porque su VMA sigue activa por el ciclo deliberado (`vma_count[3] >= 1`).
   - Para cada uno de `m0`, `m1` y `m2`, sólo se autoriza `os.unlink(ruta_m_k)` si se cumplen **simultáneamente** todas las condiciones siguientes:
     * en `F4`, `H4_result[k] == PASS` (`vma_count[k] == 0` con lectura completa) **y** `H5_result[k] == PASS` (`observed_subject_fds[k] == []` con inventario completo);
     * en `F5`, la identidad `(st_dev, st_ino)` y el tipo `S_ISREG` coincidieron exactamente con el registro de propiedad del caso (y una re-verificación `os.lstat` inmediata previa al `unlink` confirma el mismo `inode_key`).
2. Si para alguno de `m0`, `m1` o `m2` cualquiera de esas condiciones es `UNKNOWN` o `FAIL`, **no se desvincula ese archivo** y se marca como diferido/retenido. El directorio del caso `dir_S8` tampoco se elimina en el hijo porque al menos `m3` permanece dentro de él.

### Paso 5 — Terminación natural del proceso hijo sin forzar cierre del mapping

1. El subproceso `S8` finaliza su ejecución de manera natural (`exit(0)`), **sin invocar `gc.collect()` y sin invocar `mmap.close()` / `_mmap.close()`**.
2. El kernel del sistema operativo reclama la tabla de páginas y descriptores del proceso hijo al extinguirse éste, pero dicho efecto del sistema operativo **no forma parte de `F4`/`F5` ni otorga `PASS` a `S8`** (cuyo veredicto ya quedó sellado en el Paso 3).

### Paso 6 — Verificación de propiedad e identidad por el supervisor y limpieza diferida tras la salida del hijo

En el proceso supervisor padre:
1. Esperar mediante `waitpid` la terminación efectiva y completa del subproceso hijo `S8` y confirmar que el proceso hijo ya no existe.
2. Leer el registro sellado en el Paso 3 sin modificarlo.
3. Para `m3` (y únicamente si en el Paso 1 las observaciones de `/proc` del hijo fueron completas y la identidad de `m3` en el Paso 2 fue `PASS`, es decir, sin estado `UNKNOWN` sobre `m3`):
   - ejecutar `os.lstat(ruta_m3)` y comprobar que sigue siendo `S_ISREG` y que su `(major(st_dev), minor(st_dev), st_ino)` coincide exactamente con el `inode_key` registrado al crear `m3` en `F1_OPEN_ALIVE`;
   - sólo tras esa confirmación positiva de propiedad e identidad, ejecutar `os.unlink(ruta_m3)`.
4. Si y sólo si `m0`, `m1`, `m2` y `m3` fueron desvinculados legítimamente y el directorio temporal exclusivo `dir_S8` quedó vacío y conserva su propio `(st_dev, st_ino)` acreditado por `os.lstat`, ejecutar `os.rmdir(dir_S8)` (**prohibido `shutil.rmtree()` en todos los casos**).
5. Consignar las acciones del supervisor en un registro de limpieza (`supervisor_cleanup_record`) físicamente separado del registro de observación sellado en el Paso 3.

### Paso 7 — Salvaguarda incondicional ante `UNKNOWN`

Si en cualquiera de los pasos anteriores la liberación (`H4` o `H5` cuando corresponde), la lectura de `fdinfo` aplicable (`D4`) o la comprobación de identidad/propiedad (`os.lstat` / `inode_key`) de un recurso arroja **`UNKNOWN`**:
1. **No se desvincula (`unlink`) ni se elimina (`rmdir`) el recurso correspondiente**, ni en el subproceso hijo ni en el supervisor padre (`cleanup_status = "DEFERRED_DUE_TO_UNKNOWN"`).
2. Se conserva intacta la evidencia en disco junto con su ruta e `inode_key` documentados.
3. **En ningún caso una limpieza (ejecutada o diferida) puede convertir una observación `UNKNOWN` en `PASS`.**

---

## 2. Tabla resumen de barreras de orden en `S8`

| Orden | Etapa | ¿Rutas `m0..m3` existen aún en disco? | ¿Se toca el veredicto de observación? | Regla de bloqueo |
|---|---|---|---|---|
| **1** | `F4_NATURAL_RELEASE` | **SÍ (`4/4` existen)** | Se mide `H2`–`H5` (`m0..m2` libres, `m3` retenido) | Prohibido `gc.collect()` y `_mmap.close()`. |
| **2** | `F5_DISK_INTEGRITY` | **SÍ (`4/4` existen)** | Se mide identidad `lstat` + `SHA-256` | Prohibido haber ejecutado `unlink` antes de terminar `F5`. |
| **3** | Sellado de observación | **SÍ (`4/4` existen)** | **Se cierra y sella definitivamente (`fsync`)** | Ningún paso `4..7` puede alterar el veredicto sellado. |
| **4** | `unlink` parcial en hijo | Se borran sólo `m0..m2` acreditados; **`m3` sigue en disco** | **NO** (inmutable) | Prohibido borrar `m3` en hijo; prohibido borrar si `H4`, `H5` o identidad es `UNKNOWN`/`FAIL`. |
| **5** | Salida natural del hijo | `m3` sigue en disco | **NO** (inmutable) | Salida del proceso no acredita liberación ni da `PASS`. |
| **6** | Limpieza diferida del supervisor | Tras `waitpid` + `lstat(m3)` coincidente -> `unlink(m3)` + `rmdir` | **NO** (bitácora separada) | Prohibido `shutil.rmtree()`; exige hijo extinguido e `inode_key` idéntico. |
| **7** | Regla `UNKNOWN` transversal | Todo recurso con `UNKNOWN` permanece sin borrar | **NO** (`UNKNOWN` jamás pasa a `PASS`) | Conservación forense con ruta e `inode_key`. |
