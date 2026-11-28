# FASE 6G.1 — CORRIGENDUM DOCUMENTAL DEL PROTOCOLO DE VALIDACIÓN DINÁMICA DEL HALLAZGO F

- **Naturaleza de la entrega:** `SOLO DOCUMENTACIÓN — CERO EJECUCIÓN — SIN RUNNER`
- **Estado de ejecución dinámica:** `NOT_EXECUTED` (`validacion_dinamica = "PENDIENTE"`)
- **Estado de revisión:** `PENDIENTE_REVISION_CRIS`
- **Destinatario técnico:** CRIS (ChatGPT)
- **Repositorio:** `https://github.com/arielwilliam1986-source/SDV-SDI_SGM`
- **Commit documental revisado (intacto):** `4e78e848f9f771123d68db8e489d2f778a8dfa73` (`14_preparacion_validacion_dinamica_F/`)
- **Base R10 inmutable (intacta):** `de20e52d3c099d6c3a5e6c14bc7d04ecf4198953` (`13_revision_10/`)
- **Fecha:** 2026-11-28 (UTC)

> **ADVERTENCIA NORMATIVA:** Este corrigendum actualiza y precisa de forma aditiva la especificación documental publicada en `AUDITORIA_6G1_2026-11-27/14_preparacion_validacion_dinamica_F/` sin modificar ni eliminar ninguno de sus cinco archivos originales. Ninguna disposición de este documento autoriza implícita ni explícitamente crear un runner ejecutable ni iniciar pruebas de ningún tipo.

---

## 1. Mapa exacto de vigencia y rectificación respecto de `14_preparacion_validacion_dinamica_F/`

Los cinco archivos del commit `4e78e848f9f771123d68db8e489d2f778a8dfa73` se conservan intactos como registro histórico. En caso de divergencia entre `14_preparacion_validacion_dinamica_F/` y `15_corrigendum_protocolo_dinamico_F/`, prevalece íntegramente lo establecido en esta carpeta `15_corrigendum_protocolo_dinamico_F/`.

### 1.1. Apartados de la entrega anterior que quedan CORREGIDOS y SUSTITUIDOS normativamente

| Documento de `14_preparacion_validacion_dinamica_F/` | Apartado / líneas afectadas | Defecto o ambigüedad detectada en revisión | Rectificación normativa aplicada en esta entrega |
|---|---|---|---|
| `PROTOCOLO_VALIDACION_DINAMICA_F.md` | `B.1` (L76), `C.1` (L96), `C.2` (L99–106), `C.3` (L109–121), `D.1.2` (L160), `F.1.4` (L223) | Coexistían menciones a `F0–F7`, `F3a`, `S1–S9`, `S1`/`S1b` y una «sonda diagnóstica en `S9`», frente a tablas que listaban `F0..F5` y `S1..S8`. | Se fija una única taxonomía cerrada de **6 fases canónicas** (`F0_PRE` a `F5_DISK_INTEGRITY`) y **12 casos atómicos canónicos** (`S1a`, `S1b`, `S2`, `S3`, `S4`, `S5`, `S6a`, `S6b`, `S6c`, `S7a`, `S7b`, `S8`). Quedan abolidos los identificadores `S9`, `F3a`, `F6`, `F6_DIAG_GC` y `F7` (Sección 2.A y `MATRIZ_CANONICA_SERIE_S.md`). |
| `PROTOCOLO_VALIDACION_DINAMICA_F.md` | `A.2` (tabla `H1`, L36) y `A.3.1` (L46–49) | `H1` aparecía como un bloque único y en `S8` se hablaba de «`H1` léxico cumplido» pese a subsistir un ciclo retenedor. | `H1` se descompone formalmente en **`H1a` (referencias locales explícitas)**, **`H1b` (contenedores, cierres y registros alcanzables)** y **`H1c` (ausencia de ciclos retenedores)**. `H1` completo exige `H1a ∧ H1b ∧ H1c`; nunca se declara `H1` completo si persiste un ciclo (Sección 2.B). |
| `PROTOCOLO_VALIDACION_DINAMICA_F.md` | `C.3` fila `S7` y nota al pie (L119, L123) | `S7` mezclaba en una misma fila la retención de una vista del propio `m3` con la retención cruzada sobre `m2`, sin separar indicadores ni prevenir el ciclo `m3 -> descr -> slice_m3 -> m3`. | `S7` se divide en dos casos atómicos disjuntos: **`S7a`** (metadata acíclico que retiene una vista del propio `m3`) y **`S7b`** (metadata de `m3` que retiene una vista de `m2` mientras `m3` se libera), especificando por separado cada `weakref`, VMA y descriptor en cada fase (Sección 2.C y `MATRIZ_CANONICA_SERIE_S.md`). |
| `PROTOCOLO_VALIDACION_DINAMICA_F.md` y `REVISION_CRIS_PENDIENTE.md` | `C.3` fila `S8` (L120) y `Decisión D5` (L59–62) | Se proponía una llamada diagnóstica final a `gc.collect()` en `S8` (`F6_DIAG_GC` / `S9`) antes de terminar el subproceso. | Por decisión vinculante `D5` de CRIS, **queda prohibido llamar `gc.collect()` dentro de `S8` y en toda la Serie S**. `S8` demuestra retención activa bajo `gc.disable()`, sella su veredicto antes de salir, no desvincula `m3` en el hijo y termina naturalmente; sólo el supervisor limpia tras extinguirse el hijo (Sección 2.D). |
| `PROTOCOLO_VALIDACION_DINAMICA_F.md` y `ESPECIFICACION_INSTRUMENTACION_F.md` | `B.1.3` (L77) y `2.3` (L88–112) | Se prohibía conservar tracebacks vivos, pero faltaba definir el mecanismo exacto para capturar fallos sin mantener instancias `Exception`, `__traceback__` ni marcos con `arr`/`mm`. | Se especifica el protocolo de **captura primitiva aislada por funciones hoja**, sin bloques `try/except` alrededor de marcos con `arr`/`mm`, extrayendo sólo `(str, int | None, str)` y anulando `__traceback__` antes de abandonar el manejador (Sección 2.E). |
| `PROTOCOLO_VALIDACION_DINAMICA_F.md` y `MATRIZ_SEGURIDAD_Y_RIESGOS_F.md` | `D.2.3`–`D.2.4` (L167–173) y `R-FS-02` (L35) | Necesitaba formularse como regla categórica que una lectura incompleta de `/proc` jamás autoriza inferir ausencia de recursos ni ejecutar `unlink`. | Se establece la regla inequívoca de **bloqueo de limpieza ante `UNKNOWN`**: si `maps_observation.status != "complete"` o `fd_observation.complete != True`, queda prohibido inferir liberación y prohibido ejecutar `unlink` o `rmdir`; se registra ruta e `inode_key` y se difiere la limpieza (Sección 2.F). |
| `REVISION_CRIS_PENDIENTE.md` | Sección `2` (`Decisiones D1–D6`, L26–70) | Formuladas como preguntas abiertas previas a la revisión de CRIS. | Quedan consolidadas como **decisiones adoptadas `D1`–`D6`** en `DECISIONES_D1_D6_CRIS.md`, manteniendo el estado `NOT_EXECUTED` y sin habilitar todavía la creación del runner. |

### 1.2. Apartados de la entrega anterior que PERMANECEN VIGENTES sin alteración conceptual

1. **`PROTOCOLO_VALIDACION_DINAMICA_F.md`:**
   - `A.1` (contexto del Hallazgo F en `Hardened`, `EVO` y `MQR` y carácter intraprocedural del veredicto estático R10);
   - Definiciones de `H2`, `H3`, `H4` y `H5` en `A.2` y demostraciones de ortogonalidad `H2 != H3`, `H3 != H4` y `H4 != H5` en `A.3.2`–`A.3.4`;
   - Catálogo y limitaciones individuales de instrumentos en `B.2`;
   - Aislamiento del directorio temporal fuera del repositorio y prohibición de `/sdcard` (FUSE), `mmap.close()`, `truncate()` y `shutil.rmtree()` en `D.1` y `D.3`;
   - Tabla de precedencia `FAIL > UNKNOWN > PASS` con estado actual `NOT_EXECUTED` y separación entre **Termux/Android (objetivo principal)** y **Linux (auxiliar)** en `E.1`–`E.2` (con la lista de casos actualizada a los 12 casos canónicos);
   - Análisis de diferencias Bionic/glibc, páginas de `4 KiB` vs `16 KiB` en ARM64, particularidades de `/proc` y tabla de falsos positivos/negativos en `F.1`–`F.4` (sustituyendo la mención textual `S1..S9` de `F.1.4` por los 12 casos canónicos).
2. **`MATRIZ_SEGURIDAD_Y_RIESGOS_F.md`:**
   - Principios rectores `1..4` y filas de riesgo `R-MEM-01`, `R-MEM-02`, `R-MEM-03`, `R-OBS-01`, `R-OBS-02`, `R-PROC-01`, `R-PROC-02`, `R-PROC-03`, `R-FS-01`, `R-FS-02`, `R-AND-01`, `R-AND-02` y `R-ENV-01`, reforzadas con las reglas precisadas en las Secciones 2.D, 2.E y 2.F del presente corrigendum.
3. **`ESPECIFICACION_INSTRUMENTACION_F.md`:**
   - Jerarquía de identificadores (`protocol_run_id`, `case_run_id`, `phase_id`, `inode_key = "<major>:<minor>:<st_ino>"`), cabecera de entorno (`2.1`), sondas débiles efímeras (`2.2`), enumeración en línea con `os.scandir(dirfd)` + `os.stat(name, dir_fd=dirfd)` y conversión hexadecimal `MM:mm` de `/proc/self/maps` (`2.3` y `3`), actualizando únicamente la lista de `phase_id` a las 6 fases canónicas (`F0_PRE`..`F5_DISK_INTEGRITY`) y `case_id` a los 12 casos canónicos.

---

## 2. Desarrollo de las seis correcciones técnicas obligatorias

### 2.A. Numeración canónica única de fases y casos (abolición de `S9` y `F6`/`F7`)

1. **Conjunto único y cerrado de 6 fases canónicas por caso (`phase_id`):**
   - `F0_PRE`: verificación previa de aislamiento del directorio temporal, activación de `gc.disable()`, registro de `gc.callbacks` y toma de lecturas base completas de `/proc/self/maps` y `/proc/self/fd`.
   - `F1_OPEN_ALIVE`: apertura de los `4` archivos propios (`m0`, `m1`, `m2`, `m3`) mediante `np.lib.format.open_memmap`, registro de `inode_key` por `os.lstat` y alta de sondas débiles efímeras (`4/4` activos en `H2`–`H5`).
   - `F2_POST_FLUSH_ARR_ALIVE`: ejecución de `for arr in mm.values(): arr.flush()` (quedando `arr` ligada a `m3`) y construcción de la estructura de retención específica del caso cuando corresponda (`4/4` activos).
   - `F3_RETENTION_CHECK`: ejecución de la limpieza parcial o de la secuencia bajo prueba mientras **permanece activa la causa de retención deliberada** (o, en los controles sin retención adicional `S1a` y `S6a`, tras `arr = None` con `mm` aún vivo), verificando qué elementos se liberan y cuáles permanecen retenidos.
   - `F4_NATURAL_RELEASE`: retirada natural de la última referencia acíclica retenedora (`del mm`, `.pop("memmaps")`, `b = None`, `v2 = None`, `mv.release(); del mv`, `g = None`, `fn = None`, `saved_dt = None`), o —en el control negativo cíclico `S8`— punto de verificación y sellado bajo `gc.disable()` tras haber eliminado todas las referencias locales y de contenedores alcanzables **sin invocar `gc.collect()`**.
   - `F5_DISK_INTEGRITY`: comprobación post-liberación de persistencia, identidad `(st_dev, st_ino)` invariable y `SHA-256` estable en dos lecturas sobre los archivos cuyos mapeos y descriptores hayan quedado acreditados en `0` en `F4_NATURAL_RELEASE` (en `S8`, aplicable únicamente a `m0..m2` antes de cerrar el subproceso, dado que `m3` permanece retenido por diseño hasta la terminación natural del hijo).

2. **Conjunto único y cerrado de 12 casos atómicos de la Serie S (`case_id`):**
   `S1a`, `S1b`, `S2`, `S3`, `S4`, `S5`, `S6a`, `S6b`, `S6c`, `S7a`, `S7b` y `S8`. Cada identificador aparece **exactamente una vez** en `MATRIZ_CANONICA_SERIE_S.md`. El identificador `S9` no existe ni como caso ni como fase diagnóstica.

---

### 2.B. Descomposición tripartita de `H1` (`H1a`, `H1b`, `H1c`)

La propiedad `H1` («ausencia total de referencias Python que retengan el `memmap` o su `_mmap`») se define como la conjunción estricta **`H1 = H1a ∧ H1b ∧ H1c`**, separando tres planos distintos:

| Subpropiedad | Definición exacta | Qué la viola | Estado en `S8` tras `arr = None; del mm; del ciclo` |
|---|---|---|---|
| **`H1a`** | **Desaparición de referencias locales explícitas:** todas las variables locales del marco bajo prueba (`arr`, alias `b`, vistas `v1`/`v2`/`mv`, generadores `g`, funciones `fn`, descriptores `saved_dt` y nombres locales de contenedores `mm` o `ciclo`) han sido reasignadas a `None` o eliminadas con `del`. | Dejar viva la variable de bucle `arr` tras `del mm` (`S2`, Hallazgo F original) o dejar vivo un alias local `b` (`S3`) o vista local (`S4`, `S5`). | **Cumplida (`True`)**: ningún nombre local del marco apunta ya a `m3` ni a la lista `ciclo`. |
| **`H1b`** | **Desaparición de referencias en contenedores, cierres y registros alcanzables:** ninguna estructura viva accesible desde el programa (`mm`, `ctx["_recursos_6g1"]["memmaps"]`, listas/diccionarios sobrevivientes, `__defaults__`/`__kwdefaults__`/`__closure__`, `dtype.metadata`/`dtype.fields` de descriptores vivos o `tb_frame.f_locals` de excepciones en vuelo) retiene directa o transitivamente el `memmap` o su `_mmap`. | Mantener vivo `ctx["_recursos_6g1"]["memmaps"]` tras `del mm` (`S1b` en `F3_RETENTION_CHECK`), un generador vivo (`S6b`), un default de lambda (`S6c`) o un `saved_dt` vivo con `metadata` (`S7a`, `S7b`). | **Cumplida (`True`)**: ningún contenedor ni registro alcanzable desde raíces vivas del programa contiene a `m3`. |
| **`H1c`** | **Ausencia de ciclos de referencias que retengan los objetos:** no existe en el heap ninguna componente cíclica (alcanzable o aislada) cuyas aristas internas mantengan `ob_refcnt > 0` sobre `arr`, sobre una vista suya o sobre `arr._mmap`. | Contenedor autorreferente `ciclo = [arr]; ciclo.append(ciclo)` o descriptor autorreferente `arr.dtype = np.dtype(..., metadata={"self": arr})` (`S8`). | **Incumplida (`False`)**: la lista `ciclo` aislada se referencia a sí misma y retiene `m3` con `ob_refcnt > 0`. |

**Regla normativa:** queda prohibido declarar `H1` completo mientras `H1c` sea falso. En `S8`, la limpieza de variables locales (`H1a = True`) y de registros alcanzables (`H1b = True`) **no elimina la referencia cíclica (`H1c = False`)**, por lo que `H1` global es **falso** y, bajo `gc.disable()`, `H2`–`H5` permanecen legítima y previsiblemente no liberados sobre `m3`.

---

### 2.C. Separación inequívoca de `S7` en `S7a` y `S7b` (fundamento en C-API de NumPy `1.26.4`)

#### Hecho observado en el código fuente C de NumPy `1.26.4` (lectura documental primaria, sin ejecución)

En `numpy/core/src/multiarray/arrayobject.c` (líneas 182–212, `PyArray_SetBaseObject`), al construir una rebanada `v = m3[0:4]` sobre un `numpy.memmap` `m3` cuyo `PyArray_BASE(m3)` es `mmap_3` (`mmap.mmap`), el bucle de colapso de `.base` se detiene en la línea 204 (`if (Py_TYPE(tmp) != Py_TYPE(arr)) break;`) porque `Py_TYPE(mmap_3)` (`mmap.mmap`) difiere de `Py_TYPE(v)` (`numpy.memmap`). Además, `memmap.__array_finalize__` (`numpy/core/memmap.py`, líneas 289–294) copia `v._mmap = m3._mmap`. En consecuencia:
- Toda rebanada `v = m3[0:4]` mantiene **`v.base == m3`** (reteniendo vivo el propio `m3`, es decir, `arr_alive[3] == True`) y **`v._mmap == mmap_3`** (reteniendo vivo `mmap_3`, es decir, `mmap_alive[3] == True`).
- Si se dejara asignado en `m3.dtype` un descriptor `dt` cuyo `dt.metadata` contuviese `m3[0:4]`, se cerraría el ciclo de cuatro nodos `m3 -> dt -> metadata -> m3[0:4] -> m3` (que sería un caso cíclico equivalente a `S8`, no liberable al soltar `saved_dt` bajo `gc.disable()`).

Por ello, los dos subcasos acíclicos de `S7` se definen sin ambigüedad ni mezcla de resultados del modo siguiente:

1. **Caso canónico `S7a` — `dtype.metadata` que retiene acíclicamente una vista del propio `m3`:**
   - **Construcción propuesta en `F2_POST_FLUSH_ARR_ALIVE`:** tras el bucle `flush()` (donde `arr` es `m3`), se asigna `arr.dtype = np.dtype(np.float32, metadata={"holder_m3": arr[0:4]})`, se captura `saved_dt = arr.dtype` y acto seguido se restaura en `arr` un descriptor escalar limpio `arr.dtype = np.dtype(np.float32)` antes de pasar a `F3_RETENTION_CHECK`. Así el grafo es el DAG estricto `saved_dt -> metadata -> slice_m3 -> m3 -> mmap_3` (sin arista de retorno desde `m3` hacia `saved_dt`).
   - **Estado esperado en `F3_RETENTION_CHECK` (tras `arr = None; del mm`, con `saved_dt` viva):**
     * `m0, m1, m2`: **desaparecen** (`arr_alive == False`, `mmap_alive == False`, `vma_count == 0`, `matched_fds == []`).
     * **`m3`**: **permanece vivo** exclusivamente a través de `saved_dt.metadata["holder_m3"]` (`arr_alive[3] == True` porque `slice_m3.base` es `m3`, `mmap_alive[3] == True`, `vma_count[3] >= 1`, `matched_fds[3] == [fd_dup_3]`).
   - **Estado esperado en `F4_NATURAL_RELEASE` (tras retirar `saved_dt = None` bajo `gc.disable()`, `0` colecciones GC):**
     * **`m3` desaparece naturalmente**: `arr_alive[3] == False`, `mmap_alive[3] == False`, `vma_count[3] == 0`, `matched_fds[3] == []` (quedando `m0..m3` los `4/4` completamente liberados).

2. **Caso canónico `S7b` — `dtype.metadata` leído de `m3` que retiene una vista de `m2` mientras `m3` se libera:**
   - **Construcción propuesta en `F2_POST_FLUSH_ARR_ALIVE`:** tras el bucle `flush()` (donde `arr` es `m3`), se asigna `arr.dtype = np.dtype(np.float32, metadata={"holder_m2": mm["m2"][0:4]})` y se captura `saved_dt = arr.dtype` (sin necesidad de restaurar `arr.dtype`, porque el grafo `m3 -> saved_dt -> metadata -> slice_m2 -> m2 -> mmap_2` ya es un DAG acíclico: `m2.dtype` es `float32` limpio y no apunta a `m3` ni a `saved_dt`).
   - **Estado esperado en `F3_RETENTION_CHECK` (tras `arr = None; del mm`, con `saved_dt` viva):**
     * `m0, m1`: **desaparecen** (`arr_alive == False`, `mmap_alive == False`, `vma_count == 0`, `matched_fds == []`).
     * **`m3` (portador original del atributo `.dtype`)**: **desaparece en `F3_RETENTION_CHECK`** porque ninguna referencia viva apunta a `m3` (`arr_alive[3] == False`, `mmap_alive[3] == False`, `vma_count[3] == 0`, `matched_fds[3] == []`).
     * **`m2` (referenciado desde `saved_dt.metadata["holder_m2"]`)**: **permanece vivo en `F3_RETENTION_CHECK`** (`arr_alive[2] == True` porque `slice_m2.base` es `m2`, `mmap_alive[2] == True`, `vma_count[2] >= 1`, `matched_fds[2] == [fd_dup_2]`).
   - **Estado esperado en `F4_NATURAL_RELEASE` (tras retirar `saved_dt = None` bajo `gc.disable()`, `0` colecciones GC):**
     * **`m2` desaparece naturalmente**: `arr_alive[2] == False`, `mmap_alive[2] == False`, `vma_count[2] == 0`, `matched_fds[2] == []` (quedando `m0..m3` los `4/4` completamente liberados).

---

### 2.D. Régimen estricto de `S8` y prohibición absoluta de `gc.collect()` (Decisión `D5`)

1. **Cero llamadas a `gc.collect()`:** dentro de `S8` (al igual que en el resto de la Serie S) no se invoca jamás `gc.collect()`, y `gc.callbacks` debe acreditar `gc_collections_delta == 0` durante toda la vida del subproceso.
2. **Secuencia y sellado previo a la terminación del hijo:**
   - En `F2_POST_FLUSH_ARR_ALIVE`, `S8` crea el contenedor autorreferente `ciclo = [arr]; ciclo.append(ciclo)` sobre `m3`.
   - En `F3_RETENTION_CHECK` y `F4_NATURAL_RELEASE`, tras ejecutar `arr = None; del mm; del ciclo` (`H1a = True`, `H1b = True`, `H1c = False`), `S8` comprueba con lecturas completas que `m0, m1, m2` se han liberado (`arr_alive == False`, `mmap_alive == False`, `vma_count == 0`, `matched_fds == []`), mientras que **`m3` permanece retenido** (`arr_alive[3] == True`, `mmap_alive[3] == True`, `vma_count[3] >= 1`, `matched_fds[3] == [fd_dup_3]`).
   - Antes de finalizar el subproceso, `S8` **sella en disco su artefacto JSON de evidencia y su veredicto**.
   - El veredicto de `S8` como control negativo de sensibilidad es `PASS` **única y exclusivamente** si, antes de terminar el hijo y con lecturas completas y `0` colecciones GC, `m3` permaneció retenido en `F4_NATURAL_RELEASE` (y `m0..m2` se liberaron). Si `m3` apareciera liberado antes de salir el hijo, `S8` recibe **`FAIL`** (indicio de recolección encubierta o fallo del control). La ulterior liberación del espacio de direcciones por el kernel cuando el subproceso hace `exit(0)` **no constituye jamás evidencia de liberación del caso ni otorga `PASS`**.
3. **Protocolo de limpieza en dos tiempos para `S8`:**
   - **Dentro del subproceso hijo (`finally` de `S8`):** se desvinculan con `os.unlink` únicamente `m0`, `m1` y `m2` (cuyos `vma_count == 0` y `matched_fds == []` fueron acreditados en `F4_NATURAL_RELEASE`), dejando **`m3` sin desvincular** para no generar un mapeo `(deleted)` mientras el hijo aún vive.
   - **En el supervisor padre (estrictamente después de `waitpid` del hijo `S8`):** una vez extinguido el proceso hijo (`child_pid` ya no existe) y siempre que la lectura previa en `F4_NATURAL_RELEASE` haya sido `complete` (sin estado `UNKNOWN`), el supervisor verifica mediante `os.lstat(ruta_m3)` que `S_ISREG` y `(st_dev, st_ino)` coinciden exactamente con el registro de propiedad `OWNED_RESOURCES` sellado por `S8`, y sólo entonces ejecuta `os.unlink(ruta_m3)` y `os.rmdir(ruta_dir_S8)` (sin usar `shutil.rmtree()`).

---

### 2.E. Mecanismo de captura de errores sin retener `Exception`, `__traceback__`, marcos ni objetos del caso

En CPython 3, capturar una excepción en un marco donde existen variables locales (`arr`, `mm`, vistas) o mantener una excepción activa en el estado del hilo (`exc_info`) conserva `PyTracebackObject -> tb_frame -> f_locals`, impidiendo que `ob_refcnt` caiga a `0`. Para garantizar que el observador almacene **exclusivamente tipos primitivos (`str`, `int`, `bool`, `None`)** con cero retención de objetos del caso, se imponen cuatro reglas estructurales:

1. **Separación léxica estricta de marcos (funciones hoja ciegas a `arr`/`mm`):**
   - Toda operación susceptible de lanzar `OSError` o `ValueError` durante la observación (lectura de `/proc/self/maps`, apertura/iteración `os.scandir` de `/proc/self/fd`, lectura de `/proc/self/fdinfo/<fd>`, `os.lstat`, `os.statvfs`) se encapsula en funciones auxiliares independientes que **sólo reciben enteros y cadenas** (`inode_key`, rutas en `str`).
   - En dichos marcos auxiliares no existe ninguna variable ni parámetro que apunte a `arr`, `mm`, vistas ni `mmap.mmap`; por tanto, incluso en el instante fugaz en que se construye un `OSError` dentro de la función auxiliar, su `tb_frame` sólo contiene primitivos.
2. **Extracción inmediata a tupla plana de primitivos y limpieza explícita del traceback:**
   - Dentro del `except` local de la función auxiliar de observación:
     * se extrae `exc_type: str = str(type(err).__name__)`;
     * se extrae `err_no: int | None = int(err.errno) if isinstance(getattr(err, "errno", None), int) else None`;
     * se extrae `msg_plano: str = str(getattr(err, "strerror", None) or "")[:200]` (evitando `repr(err)` sobre excepciones arbitrarias cuyos `.args` pudieran portar referencias no primitivas);
     * se asigna explícitamente `err.__traceback__ = None` antes de abandonar el bloque `except`;
     * la función auxiliar retorna únicamente un diccionario/tupla de valores primitivos `{ "exception_type": exc_type, "errno": err_no, "message": msg_plano }`.
3. **Prohibición de tomar instantáneas dentro de manejadores `except` activos:**
   - Ninguna llamada de observación (`F0_PRE`..`F5_DISK_INTEGRITY`) se ejecuta jamás desde el interior de un bloque `except` activo ni de un `finally` alcanzado con una excepción pendiente en vuelo, evitando la retención implícita de `tstate->exc_state` en CPython.
4. **Fallo inesperado en el cuerpo experimental:**
   - El cuerpo experimental de cada caso corre sin bloques `try/except` internos alrededor de `mm`/`arr`. Si se produjera una excepción no prevista, un envoltorio externo de tope de subproceso captura en su frontera superior únicamente `(str(type(err).__name__), err_no_int_or_none, int_tb_lineno_or_none)`, ejecuta `err.__traceback__ = None`, borra la referencia local, marca el caso como `FAIL` (o `UNKNOWN` si ocurrió en prechequeo de entorno antes de `F1_OPEN_ALIVE`), **omite todo `unlink` de archivos cuyos mapeos no consten previamente cerrados con lectura completa** y finaliza el subproceso.

---

### 2.F. Regla categórica e inequívoca de limpieza ante `UNKNOWN`

Se establece como invariante incondicional de seguridad de archivos:

1. **Imposibilidad de inferir liberación desde lecturas incompletas:** si en la última observación disponible `maps_observation.status != "complete"` (es decir, `"incomplete"` o `"unreadable"`) **o** `fd_observation.complete != True`, el protocolo **prohíbe declarar ausencia de VMA (`vma_count == 0`) y prohíbe declarar ausencia de descriptores (`matched_fds == []`)**, con independencia absoluta de lo que indiquen `weakref_arr` o `weakref_mmap`.
2. **Prohibición absoluta de `unlink` y `rmdir` bajo `UNKNOWN`:** una lectura incompleta o ilegible de `/proc` **no puede utilizarse jamás** para justificar `os.unlink` ni `os.rmdir` (ni en el subproceso hijo ni de forma automática en el supervisor padre).
3. **Registro forense y diferimiento obligatorio:** ante cualquier estado `UNKNOWN` de observación, todo archivo temporal propio cuya liberación completa (`maps == 0` y `fds == []` con lecturas íntegras) no haya sido acreditada antes del incidente **se conserva intacto en el directorio temporal exclusivo**; el registro sellado de evidencia consigna `cleanup_status = "DEFERRED_DUE_TO_UNKNOWN"`, junto con `created_path`, `inode_key` (`major:minor:st_ino`), `st_size` y el detalle primitivo del error de lectura de `/proc`.
4. **Prohibición permanente de `shutil.rmtree()`:** en ningún camino (éxito, `FAIL` o `UNKNOWN`, hijo o supervisor) se emplea `shutil.rmtree()`.

---

## 3. Separación explícita entre hechos observados, condiciones propuestas y estados pendientes

| Categoría epistemológica | Elementos comprendidos en esta entrega |
|---|---|
| **Hechos observados documental/estáticamente (sin ejecución)** | (1) En R10 (`de20e52d3c099d6c3a5e6c14bc7d04ecf4198953`), el detector estático F da `CONCLUYENTE_TRUE` sobre `Hardened`, `EVO` y `MQR`. (2) En `numpy/numpy v1.26.4`, `PyArray_SetBaseObject` (`arrayobject.c:182-212`) conserva `v.base == m3` en rebanadas `m3[lo:hi]` sobre `np.memmap`, y `ndarray.__new__(..., buffer=mm)` libera el `Py_buffer` dejando `mm->exports == 0`. (3) En `lectura_segura_6g1.py:1289-1300` existe llamada a `m.close()` en abortos previos a `del mm` condicionada sólo a `sys.getrefcount(arr) - 2 == 0`. (4) El `FAIL` histórico `D18-R1 C5` permanece intacto. (5) En este entorno de diseño `numpy` no está instalado y no se instaló nada. |
| **Condiciones normativas propuestas (diseño del protocolo)** | Descomposición `H1 = H1a ∧ H1b ∧ H1c` y `H2`–`H5`; secuencia de 6 fases `F0_PRE`–`F5_DISK_INTEGRITY`; matriz canónica de 12 casos `S1a`–`S8` sin `gc.collect()`; captura primitiva de errores sin tracebacks; bloqueo total de `unlink` ante `UNKNOWN`; criterios `PASS / FAIL / UNKNOWN / NOT_EXECUTED` por plataforma. |
| **Estados pendientes (requieren decisión posterior de CRIS)** | Creación de cualquier runner ejecutable de la Serie S (`NO AUTORIZADO AÚN`), ejecución dinámica en Termux/Android objetivo principal (`NOT_EXECUTED`), eventual ejecución auxiliar en Linux con `NumPy 1.26.4` (`NOT_EXECUTED`), revisión futura del hallazgo en `lectura_segura_6g1.py:1289-1300` antes de cualquier integración con motores (`PENDIENTE`), y cierre dinámico global del Hallazgo F (`PENDIENTE_REVISION_CRIS`). |
