# FASE 6G.1 — TERCER CORRIGENDUM TÉCNICO DOCUMENTAL DEL PROTOCOLO F (`H5`, `H1c` Y ORDEN `F4`/`F5` EN `S8`)

- **Naturaleza del documento:** `CORRIGENDUM TÉCNICO ADITIVO — SOLO DOCUMENTACIÓN — CERO EJECUCIÓN`
- **Destinatario técnico:** CRIS (ChatGPT)
- **Estado de ejecución dinámica:** `NOT_EXECUTED` (`validacion_dinamica = "PENDIENTE"`)
- **Estado de revisión:** `PENDIENTE_REVISION_CRIS`
- **Commit padre exacto (segundo corrigendum, intacto):** `ef230069504d3a1c23bf049797132330cbd1d7d1` (`15_corrigendum_protocolo_dinamico_F/`)
- **Commit documental previo (intacto):** `4e78e848f9f771123d68db8e489d2f778a8dfa73` (`14_preparacion_validacion_dinamica_F/`)
- **Base R10 inmutable (intacta):** `de20e52d3c099d6c3a5e6c14bc7d04ecf4198953` (`13_revision_10/`)
- **Fecha:** 2026-11-28 (UTC)

> **ALCANCE ESTRICTO Y NO AUTORIZACIÓN:** Este tercer corrigendum resuelve exclusivamente los tres bloqueos técnicos señalados por CRIS sobre el commit `ef230069504d3a1c23bf049797132330cbd1d7d1`: (1) separación entre `H5` (descriptores abiertos) y `H4` (persistencia de VMA/mapping), (2) alcance observable real de `H1c` y (3) secuencia segura `F4` -> `F5` -> sellado -> limpieza en `S8`. **No reescribe ni renumera la matriz canónica (`S1a`–`S8`), no modifica las decisiones `D1`–`D6` y no autoriza ni declara lista la Serie S para creación de runner ni ejecución.**

---

## 1. Mapa exacto de documentos y apartados anteriores afectados

Ningún archivo previo de `13_revision_10/`, `14_preparacion_validacion_dinamica_F/` ni `15_corrigendum_protocolo_dinamico_F/` ha sido modificado ni eliminado. Las disposiciones puntuales siguientes rectifican normativamente únicamente los pasajes indicados a continuación, permaneciendo vigente todo el resto:

| Entrega y archivo anterior (intacto) | Sección / líneas afectadas | Formulación anterior que se rectifica | Regla vigente establecida por este tercer corrigendum |
|---|---|---|---|
| `14_preparacion_validacion_dinamica_F/PROTOCOLO_VALIDACION_DINAMICA_F.md` | `A.2` (`H5`, L41), `A.3.3` (L53), `C.2` (`F1` L113, `F4` L116), `C.3` (`S2` L127) | Suponía que mientras el mapping está vivo `fds_matched[i]` contiene `1` descriptor (`O_RDWR`) y acoplaba en `A.3.3` la retención de `mm` con `H5` activo. | `H4` mide persistencia de VMA en `/proc/<pid>/maps`; `H5` registra los descriptores realmente abiertos en `/proc/<pid>/fd` atribuibles al sujeto observado sin exigir `1` descriptor abierto durante la vida del mapping ni inferir desmapeo por ausencia de descriptor (Sección 2). |
| `14_preparacion_validacion_dinamica_F/ESPECIFICACION_INSTRUMENTACION_F.md` | `2.3` (L87) y `3` tabla de estados (`L123–127`) | Exigía `matched_fds == [fd_dup]` en los estados vivos (`L125–126`) y fusionaba `H4` y `H5` en una sola fila de veredicto. | Queda suprimida toda exigencia `matched_fds[k] == [fd_dup_k]`. `H4` y `H5` se evalúan y adjudican de forma independiente; cualquier descriptor auxiliar del observador se etiqueta `observer-owned` y se excluye de `H5` (Sección 2 y `MATRIZ_ADJUDICACION_H4_H5_H1C.md`). |
| `15_corrigendum_protocolo_dinamico_F/CORRIGENDUM_CRIS_PROTOCOLO_F.md` | `2.C` (`S7a` L93, `S7b` L102) y `2.D.2` (`S8` L113) | Incluía `matched_fds[3] == [fd_dup_3]` y `matched_fds[2] == [fd_dup_2]` como condición de estado retenido vivo. | En fases con mapping vivo o retenido (`m3` en `S7a`/`S8`, `m2` en `S7b`), la persistencia del mapping se acredita por `H4` (`vma_count >= 1`); `H5` registra los descriptores realmente abiertos (`0` o más) sin exigir `[fd_dup_k]` (Sección 2). |
| `15_corrigendum_protocolo_dinamico_F/MATRIZ_CANONICA_SERIE_S.md` | `1.3` (`VIVO(m_k)` L20, `SOLO_MMAP_VIVO(m_k)` L21) y filas `S5` (L35), `S7a` (L39), `S7b` (L40), `S8` (L41) | Definía `VIVO(m_k)` y `SOLO_MMAP_VIVO(m_k)` con `matched_fds[k] == [fd_dup_k]`, y anotaba `H1c=True` en `S1a`–`S7b`. | Sin alterar el conteo ni los IDs `S1a`–`S8`: (a) en `VIVO(m_k)` y `SOLO_MMAP_VIVO(m_k)` se elimina `matched_fds[k] == [fd_dup_k]`; (b) `H1c` se desglosa en `H1c-controlado`, `H1c-observado` y `H1c-global = NO_OBSERVABLE`; (c) en `S8` rige el orden explícito `F4` -> `F5` -> sellado -> limpieza parcial (Secciones 2, 3 y 4). |
| `15_corrigendum_protocolo_dinamico_F/CORRIGENDUM_CRIS_PROTOCOLO_F.md` | `2.A.1` (`F5_DISK_INTEGRITY`, L58), `2.B` (`H1c`, L67–75) y `2.D.2`–`2.D.3` (`S8`, L111–118) | Definía `H1c` como ausencia de ciclos en el heap completo y no explicitaba el orden estricto `F4` -> `F5` (antes de `unlink`) -> sellado -> limpieza parcial en `S8`. | `H1c-global` queda fijado en `NO_OBSERVABLE` (nunca `TRUE`/`PASS`), y en `S8` se establece la barrera secuencial de 7 pasos de `SECUENCIA_SEGURA_S8.md` (Secciones 3 y 4). |

Permanecen **íntegramente vigentes sin cambio alguno** las decisiones `D1`–`D6` (`15_corrigendum_protocolo_dinamico_F/DECISIONES_D1_D6_CRIS.md`), la numeración canónica de 6 fases (`F0_PRE`..`F5_DISK_INTEGRITY`) y 12 casos (`S1a`, `S1b`, `S2`, `S3`, `S4`, `S5`, `S6a`, `S6b`, `S6c`, `S7a`, `S7b`, `S8`), la captura primitiva de errores (`2.E`) y el bloqueo de limpieza ante `UNKNOWN` (`2.F`).

---

## 2. Corrección técnica 1 — Separación estricta entre `H5` (descriptores abiertos) y `H4` (persistencia de mappings/VMA)

### 2.1. Principios físicos y normativos de `H4` frente a `H5`

1. **Objeto de `H4`:** `H4` observa exclusivamente la presencia o desaparición de regiones de memoria mapeadas (`vm_area_struct` / VMA) asociadas a la identidad `(dev_major, dev_minor, st_ino)` del archivo objetivo dentro de `/proc/<pid>/maps` (`vma_count[k]`), exigiendo lectura íntegra (`maps_observation.status == "complete"`).
2. **Objeto de `H5`:** `H5` observa exclusivamente los descriptores de archivo **realmente abiertos y visibles** en `/proc/<pid>/fd` durante el instante de medición que apuntan a esa misma identidad `(dev_major, dev_minor, st_ino)` y son atribuibles al sujeto bajo prueba (`observed_subject_fds[k]`), exigiendo inventario íntegro (`fd_observation.complete == True`).
3. **No implicación `VMA -> fd`:** en POSIX, Linux y Android, el kernel sostiene la referencia al archivo subyacente a través de `vma->vm_file` aunque el proceso haya cerrado todos sus descriptores. En particular, `numpy.memmap` cierra el archivo Python abierto al salir del bloque `with f_ctx as fid:` utilizado para crear el `mmap`, y la vigencia del mapping en memoria **no depende lógicamente de que permanezca abierto ningún descriptor duplicado** en la tabla de descriptores del proceso.
4. **Abolición total de `matched_fds[k] == [fd_dup_k]`:** queda suprimida en toda la documentación del protocolo cualquier exigencia de que exista un descriptor predeterminado `[fd_dup_k]` (o cardinalidad `1`) mientras un mapping está vivo (`F1_OPEN_ALIVE`, `F2_POST_FLUSH_ARR_ALIVE`, `F3_RETENTION_CHECK` o `m3` en `F4_NATURAL_RELEASE` de `S8`). Durante la vida de un mapping, `observed_subject_fds[k]` registra fielmente los descriptores realmente observados (`[]` o `[fd, ...]`, junto con su `fdinfo` cuando existan descriptores abiertos conforme a `D4`).
5. **Prohibición de inferir desmapeo desde `H5`:** la ausencia de descriptores abiertos (`observed_subject_fds[k] == []`) **jamás se interpreta como evidencia de que el mapping desapareció**. Un recurso con `observed_subject_fds[k] == []` y `vma_count[k] >= 1` continúa mapeado (`H4` activo). Inversamente, un recurso con `vma_count[k] == 0` y `observed_subject_fds[k] != []` carece de VMA (`H4` liberado) pero presenta retención/fuga de descriptor (`H5` no liberado).

### 2.2. Régimen estricto para descriptores auxiliares propiedad del observador (`observer-owned`)

El método preferente de identificación de inodo es `os.lstat(ruta)` sobre el directorio temporal aislado `0700`, que no mantiene ningún descriptor abierto. Si en cualquier componente auxiliar del observador llegara a necesitarse abrir temporalmente un descriptor para anclar identidad (por ejemplo, el descriptor de directorio `dirfd` usado por `os.scandir("/proc/self/fd")` o un descriptor de anclaje puntual):

1. **Etiquetado expreso:** debe registrarse explícitamente como **`observer-owned`** (`owner = "observer"`), nunca confundido con descriptores del sujeto bajo estudio.
2. **Trazabilidad documental completa:** el artefacto de evidencia debe consignar su número exacto de `fd`, el componente propietario del observador que lo creó, la fase/instante de apertura, la finalidad y la fase/instante de su `os.close(fd)` verificado.
3. **Exclusión de la adjudicación de `H5`:** todo descriptor acreditado como `observer-owned` se **excluye** del conjunto `observed_subject_fds[k]` empleado para adjudicar descriptores atribuibles al `memmap` observado (registrándose por separado en `observer_owned_fds`).
4. **Neutralidad de medición y prohibición de `os.dup()` artificioso:** ningún descriptor `observer-owned` puede mantenerse abierto de forma que altere el ciclo de vida medido por `H5`. **Queda terminantemente prohibido ejecutar `os.dup()` (o mantener abierto un archivo auxiliar) y presentar después ese descriptor como evidencia de que `numpy.memmap` conserva su descriptor.**

### 2.3. Independencia de veredictos entre `H4` y `H5`

`H4` y `H5` producen campos de resultado separados e independientes (`H4_result` y `H5_result`, cada uno en `{PASS, FAIL, UNKNOWN, NOT_EXECUTED}`). Un resultado `UNKNOWN` en `H5` (por ejemplo, inventario `/proc/self/fd` incompleto o `fdinfo` ilegible bajo `D4`) **no convierte automáticamente a `H4` en `PASS` ni en `FAIL`**: `H4` conserva su propio resultado derivado exclusivamente de `/proc/<pid>/maps`. Del mismo modo, un `UNKNOWN` en `H4` **no convierte a `H5` en `PASS` ni en `FAIL`**. En la agregación global del caso rige la precedencia conservadora `FAIL > UNKNOWN > PASS` sin reescribir los veredictos individuales de `H4` ni de `H5`.

---

## 3. Corrección técnica 2 — Alcance observable real de `H1c` y límites de observabilidad del heap

### 3.1. Sustitución de afirmaciones globales sobre el heap por la tricotomía `H1c-controlado` / `H1c-observado` / `H1c-global`

Queda sustituida cualquier afirmación previa según la cual la instrumentación del protocolo demostraría ausencia global de ciclos de referencias en el heap del proceso. En su lugar se definen formalmente tres conceptos distintos:

1. **`H1c-controlado` (propiedad estructural del grafo controlado del caso):** acredita únicamente si las operaciones y estructuras explícitamente construidas e instrumentadas por el caso introdujeron o no un ciclo de referencias sobre el objeto objetivo o su `_mmap`.
   - En `S1a`–`S7b`: `PASS` (cuando se ejecute) respecto del diseño controlado acíclico del caso (`NOT_EXECUTED` actualmente).
   - En `S8`: ciclo deliberadamente introducido en el grafo controlado (`ciclo = [arr]; ciclo.append(ciclo)`).
2. **`H1c-observado` (compatibilidad empírica de la retención observada bajo `gc.disable()`):** describe si el comportamiento observado en `weakref` y `/proc/<pid>/maps` tras retirar las referencias acíclicas controladas es compatible con la presencia o ausencia de retención cíclica **sobre el objeto objetivo monitorizado**.
   - En `S8`: cuando tras eliminar referencias locales y de registros alcanzables `m3` permanece vivo (`arr_alive[3] == True`, `mmap_alive[3] == True`, `vma_count[3] >= 1` con `gc_collections_delta == 0`), `H1c-observado` confirma que la retención observada es compatible con el ciclo deliberadamente construido.
   - En `S1a`–`S7b`: cuando `m0..m3` caen a `0` tras retirar la última referencia acíclica controlada bajo `gc.disable()`, `H1c-observado` acredita únicamente que **ningún ciclo mantuvo retenido ese objeto objetivo concreto**; **no** demuestra ausencia de ciclos en el resto del heap.
3. **`H1c-global` (ausencia de cualquier ciclo en todo el heap del proceso):** la ausencia de todo ciclo de referencias en la totalidad del heap **no es demostrable** mediante la instrumentación pasiva del protocolo (`weakref`, `/proc/<pid>/maps`, `/proc/<pid>/fd`, `gc.callbacks`). En consecuencia, **`H1c-global` permanece invariablemente clasificado como `NO_OBSERVABLE` en todos los casos (`S1a`–`S8`), y jamás puede reportarse como `TRUE` ni como `PASS`.**

### 3.2. Distinción obligatoria de los cinco planos de referencias y observabilidad

El protocolo distingue sin solapamiento cinco categorías:

1. **Referencias locales (`H1a`):** variables léxicas del marco activo (`arr`, alias `b`, vistas `v1`/`v2`/`mv`, descriptor `saved_dt`, generador `g`, función `fn`, nombres locales `mm` o `ciclo`).
2. **Referencias contenidas en estructuras de datos (`H1b-estructuras`):** entradas vivas en diccionarios, listas, tuplas, registros de contexto (`mm`, `ctx["_recursos_6g1"]["memmaps"]`) o diccionarios internos de descriptores NumPy (`dtype.metadata`, `dtype.fields`).
3. **Cierres y objetos capturadores (`H1b-capturas`):** celdas de clausura (`__closure__`), valores por defecto de funciones (`__defaults__`, `__kwdefaults__`), marcos suspendidos de generadores/corrutinas (`gi_frame`) y marcos retenidos por tracebacks (`tb_frame`).
4. **Ciclos deliberados o accidentales (`H1c-controlado` / `H1c-observado`):** lazos de referencias mutuas o autorreferentes que impiden que `ob_refcnt` descienda a `0` bajo `gc.disable()`, separando el ciclo deliberado de `S8` (que actúa como control negativo puntual sobre `m3`) frente a hipotéticos ciclos accidentales sobre el objeto medido o en estructuras ajenas del proceso.
5. **Límites de observabilidad del heap completo (`H1c-global = NO_OBSERVABLE`):** `S8` demuestra únicamente que **ese ciclo concreto construido deliberadamente** mantiene vivo el objeto objetivo `m3` después de eliminar nombres locales y contenedores alcanzables; **no demuestra que el instrumento detecte todos los ciclos posibles del proceso**, y queda prohibido convertir una ausencia de retención observada sobre `m0..m3` en una afirmación de ausencia global de ciclos.

---

## 4. Corrección técnica 3 — Orden explícito y seguro `F4` -> `F5` -> sellado -> limpieza en `S8`

La secuencia completa de `S8` queda regida obligatoriamente por el orden estricto detallado en `SECUENCIA_SEGURA_S8.md`:

1. **`F4` (`F4_NATURAL_RELEASE`):** observar con `gc.disable()` (`0` colecciones) la liberación natural de `m0`, `m1` y `m2` y la retención activa de `m3` por el ciclo deliberado (`H4` y `H5` evaluados por separado, sin exigir `[fd_dup_3]`).
2. **`F5` (`F5_DISK_INTEGRITY`) previo a todo `unlink`:** comprobar identidad `(st_dev, st_ino)` e integridad de contenido de los archivos **mientras sus rutas y contenidos siguen disponibles en disco** (antes de eliminar ningún archivo). Jamás se intenta verificar integridad de un archivo por ruta después de haberlo desvinculado.
3. **Sellado independiente antes de limpiar:** grabar y sincronizar en disco el registro cerrado de observación y adjudicación **antes** de ejecutar cualquier `unlink`, de modo que la limpieza posterior no interfiera con la medición ni pueda transformar un `UNKNOWN` en `PASS`.
4. **Desvinculación selectiva en el hijo:** ejecutar `os.unlink` únicamente sobre aquellos archivos (`m0`, `m1`, `m2`) cuya liberación completa (`H4` y `H5`) haya quedado demostrada con lecturas íntegras en `F4` **y** cuya identidad/propiedad e integridad hayan quedado verificadas en `F5`; **`m3` jamás se desvincula en el hijo**.
5. **Salida natural del hijo:** terminar el subproceso naturalmente sin `gc.collect()` y sin forzar el cierre del mapping (`_mmap.close()` prohibido).
6. **Limpieza diferida en el supervisor tras la salida del hijo:** sólo después de confirmada la terminación del hijo (`waitpid`), el supervisor verifica propiedad e identidad `(st_dev, st_ino)` de `m3` antes de ejecutar `os.unlink(ruta_m3)` y `os.rmdir(dir_S8)`.
7. **Bloqueo ante `UNKNOWN`:** si la liberación o la identidad de cualquier recurso resulta `UNKNOWN`, queda prohibido desvincularlo o eliminarlo tanto en el hijo como en el supervisor.
