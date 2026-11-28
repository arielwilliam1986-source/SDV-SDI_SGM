# FASE 6G.1 — ESPECIFICACIÓN UNIFICADA DE VALIDACIÓN DINÁMICA DEL HALLAZGO F

- **Destinatario y autoridad de adjudicación técnica:** CRIS (ChatGPT)
- **Proyecto / Fase:** `SDV-SDI_SGM` — Fase `6G.1` (Consolidación documental previa a cualquier instrumento ejecutable)
- **Naturaleza del documento:** `ESPECIFICACIÓN UNIFICADA NORMATIVA — SOLO DOCUMENTACIÓN — CERO EJECUCIÓN`
- **Estado actual de la validación dinámica y de la Serie S:** `NOT_EXECUTED` (`validacion_dinamica = "PENDIENTE"`)
- **Estado de revisión:** `PENDIENTE_REVISION_CRIS`
- **Repositorio:** `https://github.com/arielwilliam1986-source/SDV-SDI_SGM`
- **Rama de sesión:** `arena/745dadaf-sdv-sdi-sgm`
- **Commit base obligatorio (padre exacto):** `8eb1843e2777d96e7da8c4bdbf37f2c65824bed9` (`16_corrigendum_atribucion_H5_y_grafo_S8/`, cuyo padre documental es `0eabc76227582a7b48f858e191caec54030c2e20`)
- **Fecha:** 2026-11-28 (UTC)

> **DECLARACIÓN DE CONSOLIDACIÓN Y NO AUTORIZACIÓN:** Este documento constituye la fuente documental única y consolidada del diseño de validación dinámica del Hallazgo F. Integra y resuelve en un solo cuerpo normativo la Revisión 10 (`13_revision_10/`), la preparación inicial (`14_preparacion_validacion_dinamica_F/`) y los tres corrigenda sucesivos (`15_corrigendum_protocolo_dinamico_F/`, `15_corrigendum_tecnico_F/` y `16_corrigendum_atribucion_H5_y_grafo_S8/`), cuyos archivos originales permanecen intactos como registro histórico. **Esta especificación no representa una validación aprobada del sistema, no crea ningún runner y no autoriza implementar ni ejecutar la Serie S.**

---

## 1. Marco epistemológico y separación estricta de planos (Trazabilidad §9)

Para impedir cualquier confusión entre análisis estático, evidencia histórica, reglas de diseño y ejecución futura, esta especificación mantiene rigurosamente separados cinco planos:

| Plano | Contenido exacto consolidado | Estado / Valor actual |
|---|---|---|
| **1. Hechos estáticos confirmados** | (a) En `R10` (`de20e52d3c099d6c3a5e6c14bc7d04ecf4198953`, `13_revision_10/`), el analizador AST endurecido (tras retirar `'dtype'` de `_ATRIBUTOS_METADATO` y bloquear escrituras/borrados de atributo sobre alias de `memmap`) arroja `CONCLUYENTE_TRUE` intraprocedural sobre `Hardened`, `EVO` y `MQR`, verificando presencia de `arr = None` antes de `del mm` (y `.pop("memmaps", None)` en `MQR`). (b) En el código fuente C/Python de `NumPy 1.26.4`, `PyArray_Descr` posee `metadata` y `fields` capaces de retener `PyObject*` (`ndarraytypes.h:625`, `descriptor.c:2479-2535`), `PyArray_SetBaseObject` (`arrayobject.c:182-212`) conserva `slice.base == m3` sobre un `numpy.memmap`, y `np.memmap.__new__` (`memmap.py:259-287`) cierra el archivo Python de apertura al salir de `with f_ctx as fid:`. (c) En `lectura_segura_6g1.py:1289-1300` (`cerrar_recursos_corrida_6g1`) existe una llamada explícita a `m.close()` en rutas de aborto previas a `del mm` condicionada sólo a `sys.getrefcount(arr) - 2 == 0`. | Confirmado estática y documentalmente (sin ejecutar motores ni instalar `NumPy` en Arena). |
| **2. Resultados históricos previos** | (a) El `FAIL` histórico `D18-R1 C5` permanece intacto e inalterado en el registro histórico de auditoría. (b) El estudio previo `D18-R2` (`arnes_feasibility_d18_r2_numpy_6g1.py`, `R6-R1..R6-R3`) documentó la carrera `ENOENT` causada por `os.listdir("/proc/self/fd")` y la persistencia legítima de descriptores externos cuando se mapea un `fileobj` preexistente (`R2-C-A`). (c) Ni Arena ni CRIS han ejecutado pruebas dinámicas de la Serie S. | Registro histórico inmutable; no sustituye la validación dinámica pendiente del Hallazgo F. |
| **3. Decisiones normativas de diseño (`D1`–`D6`)** | Alcance aislado de la Serie S (`D1`), protección íntegra del código existente y prohibición de `mmap.close()` manual (`D2`), plataforma primaria `Termux/Android + NumPy 1.26.4` sin extrapolación desde Linux (`D3`), observabilidad externa independiente `H4`/`H5` (`D4`), tricotomía `H1c-controlado` / `H1c-observado` / `H1c-global = NO_OBSERVABLE` (`D5`), y barrera quiescente con sellado por el supervisor en `S8` sin `gc.collect()` (`D6`). | Adoptadas documentalmente en esta especificación unificada. |
| **4. Hipótesis dinámicas pendientes de ejecución** | El comportamiento empírico en tiempo de ejecución de los `12` casos canónicos (`S1a`, `S1b`, `S2`, `S3`, `S4`, `S5`, `S6a`, `S6b`, `S6c`, `S7a`, `S7b`, `S8`) sobre la plataforma objetivo principal (`Termux/Android` con `NumPy 1.26.4`). | **`NOT_EXECUTED`** (`0 / 12` ejecutados; implementación y ejecución no autorizadas). |
| **5. Limitaciones estructurales de observabilidad** | (a) Imposibilidad de demostrar ausencia global de ciclos en todo el heap con instrumentación pasiva (`H1c-global = NO_OBSERVABLE`). (b) Coincidencia de `(st_dev, st_ino)` o aparición post-línea-base en `/proc/<pid_objetivo>/fd` prueba relación con el archivo, pero no propiedad automática por un objeto Python concreto. (c) Un resultado en Linux jamás demuestra el comportamiento de Bionic/kernel/SELinux en Android/Termux. | Límites permanentes e irreductibles del método experimental. |

---

## 2. Decisiones técnicas obligatorias consolidadas (`D1`–`D6`) y su procedencia

| Decisión | Regla normativa consolidada y vinculante | Procedencia documental integrada |
|---|---|---|
| **`D1` — Alcance de la primera validación** | Cuando en el futuro llegue a autorizarse una primera ejecución dinámica, se limitará **exclusivamente a la Serie S aislada (`S1a`–`S8`)**. Quedan fuera los motores `Hardened`, `EVO` y `MQR`, todo procesamiento de audio, inyectores, la batería histórica `A1–E1`, `main()`, cualquier runner histórico y toda integración en producción. **Esta especificación no autoriza ejecutar la Serie S ni crear el runner.** | `14_.../REVISION_CRIS_PENDIENTE.md` (`D1`), `15_corrigendum_protocolo_dinamico_F/DECISIONES_D1_D6_CRIS.md` (`D1`). |
| **`D2` — Protección de la implementación existente** | Prohibido modificar `lectura_segura_6g1.py`, motores (`Hardened`, `EVO`, `MQR`), código de producción, pruebas históricas y documentos de revisiones anteriores (`R1–R10`, carpetas `13`–`16`). Prohibido llamar manualmente a `_mmap.close()` o `mmap.close()` mientras existan referencias vivas (y en toda la Serie S). Prohibido ejecutar el runner histórico original. El hallazgo sobre `m.close()` en `lectura_segura_6g1.py:1289-1300` permanece registrado por separado y bloquea cualquier futura integración con motores hasta revisión expresa. | `14_.../PROTOCOLO_VALIDACION_DINAMICA_F.md` (`D.3`), `15_corrigendum_protocolo_dinamico_F/DECISIONES_D1_D6_CRIS.md` (`D2`). |
| **`D3` — Plataforma y dependencias** | Plataforma primaria futura: **Termux / Android con `NumPy 1.26.4`**. Prohibido instalar, actualizar o sustituir dependencias en el entorno. Toda ejecución eventual en otra versión de `NumPy` o en otra plataforma se clasificará por separado (`UNKNOWN` respecto del cierre primario salvo autorización puntual de CRIS); **prohibido extrapolar automáticamente resultados de Linux a Android/Termux**. | `14_.../PROTOCOLO_VALIDACION_DINAMICA_F.md` (`E.2`, `F.1`), `15_corrigendum_protocolo_dinamico_F/DECISIONES_D1_D6_CRIS.md` (`D3`). |
| **`D4` — Observabilidad `H4`/`H5` independiente por supervisor externo** | `H4` observa existencia/desaparición natural de la VMA en `/proc/<pid_objetivo>/maps`; `H5` observa descriptores abiertos en `/proc/<pid_objetivo>/fd` y `fdinfo` desde un **proceso supervisor externo** distinto del proceso objetivo. No se asume que VMA implique descriptor abierto, ni que descriptor abierto pertenezca al `memmap`, ni que ausencia de descriptor pruebe ausencia de VMA, ni que coincidencia de inodo pruebe propiedad Python/NumPy. El supervisor no usa `os.dup()` ni descriptores auxiliares para sostener archivos, excluye por arquitectura sus propios descriptores del inventario de `pid_objetivo`, distingue descriptor observado / descriptor no observado / observación no disponible, y clasifica toda lectura incompleta, denegada, ambigua o con carrera como **`UNKNOWN`**, nunca como ausencia demostrada. | `14_.../REVISION_CRIS_PENDIENTE.md` (`D4`), `15_corrigendum_tecnico_F/CORRIGENDUM_CRIS_H5_H1C_F4_F5.md` (`§2`), `16_.../CORRIGENDUM_CRIS_ATRIBUCION_H5_GRAFO_S8.md` (`§2`) y `MATRIZ_OBSERVABILIDAD_H5.md`. |
| **`D5` — Alcance tripartito de `H1c`** | Separación obligatoria entre: (1) **`H1c-controlado`** (evaluación sobre el subgrafo de referencias construido y controlado por el caso), (2) **`H1c-observado`** (compatibilidad empírica con la retención deliberada de un objeto por un ciclo conocido bajo `gc.disable()`, o caída del objeto objetivo en casos acíclicos) y (3) **`H1c-global`** (ausencia de ciclos en todo el heap del proceso, que **se clasifica invariablemente como `NO_OBSERVABLE`** con la instrumentación prevista y jamás como `TRUE` ni `PASS`). `S8` sólo demuestra el comportamiento del ciclo construido para ese caso. | `15_corrigendum_protocolo_dinamico_F/CORRIGENDUM_CRIS_PROTOCOLO_F.md` (`§2.B`), `15_corrigendum_tecnico_F/CORRIGENDUM_CRIS_H5_H1C_F4_F5.md` (`§3`), `16_.../GRAFO_REFERENCIAS_CONTROL_S8.md` (`§5`). |
| **`D6` — `S8`, barrera quiescente y sellado por el supervisor** | Prohibido `gc.collect()` y prohibido forzar `_mmap.close()`/`mmap.close()`. En `S8` (y como arquitectura uniforme supervisor-objetivo), el proceso objetivo se detiene en barrera de quiescencia en `F4_NATURAL_RELEASE` enviando sólo primitivos por canal preexistente; el **supervisor** ejecuta las observaciones `H4`/`H5`, consolida resultados, realiza el **sellado atómico de la evidencia** y sólo entonces confirma y autoriza continuar a `F5_DISK_INTEGRITY` y a la limpieza selectiva respaldada por evidencia suficiente; el objetivo no escribe archivos de evidencia ni abre archivos nuevos durante la ventana crítica `H4`/`H5`, termina naturalmente, y el supervisor tras `waitpid` ejecuta cualquier limpieza diferida verificando propiedad e identidad, sin borrar jamás recursos en estado `UNKNOWN`. | `15_corrigendum_protocolo_dinamico_F/DECISIONES_D1_D6_CRIS.md` (`D5`, `D6`), `15_corrigendum_tecnico_F/SECUENCIA_SEGURA_S8.md`, `16_.../GRAFO_REFERENCIAS_CONTROL_S8.md` y `REVISION_CRIS_PENDIENTE.md` (`§3.1`). |

---

## 3. Las seis propiedades distintas del ciclo de vida (no colapsables)

El protocolo prohíbe colapsar el ciclo de vida en un único indicador booleano. Se definen y evalúan por separado seis propiedades distintas; un resultado satisfactorio en cualquiera de ellas **no demuestra automáticamente ninguna de las demás**:

1. **Propiedad 1 — Liberación de referencias Python (`H1`):**
   - `H1a` (*referencias locales*): desaparición de los nombres locales del marco del caso (`arr`, alias `b`, vistas `v1`/`v2`/`mv`, generador `g`, función `fn`, descriptor `saved_dt`, nombres locales `mm` y del contenedor cíclico).
   - `H1b` (*contenedores externos y capturas*): ausencia verificada de referencias fuertes hacia el objeto objetivo en estructuras externas: listas de trabajo, diccionarios de trabajo/resultados (`mm`, `ctx["_recursos_6g1"]["memmaps"]`), registros o snapshots, variables de instrumentación, cierres/callbacks (`__closure__`, `__defaults__`, `gi_frame`, `tb_frame` de excepciones) y estructuras auxiliares.
   - `H1c` (*ciclos de referencias*): desglosado obligatoriamente en `H1c-controlado` (ausencia/presencia de ciclo en el grafo construido por el caso), `H1c-observado` (compatibilidad de la retención/liberación bajo `gc.disable()` con `0` colecciones) y **`H1c-global = NO_OBSERVABLE`**.
2. **Propiedad 2 — Desaparición del objeto `numpy.memmap` (`H2`):**
   - Medida en el proceso objetivo mediante sonda débil `weakref.ref(arr)()` evaluada a booleano primitivo (`arr_alive == False`), sin crear referencias fuertes. En `S5` (`memoryview(arr._mmap)`), `H2` se cumple mientras `H3` y `H4` continúan activos.
3. **Propiedad 3 — Liberación natural del objeto `mmap.mmap` subyacente (`H3`):**
   - Medida en el proceso objetivo mediante sonda débil `weakref.ref(arr._mmap)()` evaluada a booleano primitivo (`mmap_alive == False`), alcanzada únicamente por caída natural de `ob_refcnt` a `0` sin invocar jamás `_mmap.close()` ni `mmap.close()`.
4. **Propiedad 4 — Desaparición natural de la región mapeada VMA (`H4`):**
   - Medida externamente por el supervisor leyendo de forma íntegra `/proc/<pid_objetivo>/maps` (`maps_status == "COMPLETE"`) y contando las entradas VMA cuyo `(dev_major, dev_minor, st_ino)` coincide con el `inode_key` del archivo (`vma_count == 0`).
5. **Propiedad 5 — Estado y desaparición de descriptores abiertos en el proceso objetivo (`H5`):**
   - Medida externamente por el supervisor recorriendo `/proc/<pid_objetivo>/fd` y `/proc/<pid_objetivo>/fdinfo/<n>` sobre `pid_objetivo`, contrastando contra la línea base `F0_PRE` y distinguiendo **descriptor observado**, **descriptor no observado** (`0` entradas hacia ese inodo con lectura `COMPLETE`) y **observación no disponible** (`UNKNOWN`). Un VMA activo puede coexistir legítimamente con `0` descriptores abiertos, y la ausencia de descriptor jamás demuestra ausencia de VMA.
6. **Propiedad 6 — Identidad e integridad del archivo en disco (`F5_DISK_INTEGRITY`):**
   - Verificación sobre ruta existente en disco antes de cualquier desvinculación (`unlink`): comprobación `os.lstat` (`S_ISREG`, coincidencia exacta de `(dev_major, dev_minor, st_ino)` con el archivo creado en `F1_OPEN_ALIVE` y tamaño `st_size` esperado) y resumen `SHA-256` idéntico al patrón determinista escrito y vaciado en `F2_POST_FLUSH_ARR_ALIVE` en dos lecturas secuenciales ordinarias sin `mmap`.

---

## 4. Las seis fases canónicas (`F0_PRE` a `F5_DISK_INTEGRITY`)

Se conservan exactamente los seis nombres y su orden estricto, sin introducir `F6` ni renumerar fases. La ventana crítica de observación `H4`/`H5` abarca desde `F0_PRE` hasta el sellado atómico posterior a `F4_NATURAL_RELEASE`; durante toda esa ventana el proceso objetivo tiene **prohibido abrir archivos nuevos** (salvo la creación inicial de `m0..m3` en `F1_OPEN_ALIVE`) y **prohibido escribir archivos de evidencia**.

| Orden | Fase canónica | Qué se permite hacer en el proceso objetivo | Qué se observa (objetivo + supervisor externo en barrera quiescente) |
|---|---|---|---|
| **1** | **`F0_PRE`** | Activar `gc.disable()`, instalar contador primitivo en `gc.callbacks`, verificar que ningún archivo `m0..m3` existe aún y detenerse en barrera quiescente enviando estado inicial primitivo por la tubería preexistente. Prohibido abrir archivos o escribir evidencia. | **Objetivo:** `gc_enabled == False`, `gc_collections_delta == 0`. **Supervisor:** verifica directorio temporal exclusivo `0700`, toma la **línea base** completa de `/proc/<pid_objetivo>/maps` (`0` VMAs de `m0..m3`) y `/proc/<pid_objetivo>/fd` + `fdinfo`. Si algo es ilegible/incompleto -> abortar con `UNKNOWN`. |
| **2** | **`F1_OPEN_ALIVE`** | Crear y abrir exclusivamente los `4` archivos propios `m0`, `m1`, `m2`, `m3` (`shape=(64, 64)`, `dtype=np.float32`, modo `"w+"` vía `np.lib.format.open_memmap`) dentro del diccionario `mm`, escribir por tajadas un patrón determinista distinto por archivo sin dejar variables sobrantes, obtener `(dev_major, dev_minor, st_ino, st_size)` por `os.lstat`, registrar sondas `weakref` sobre cada `arr` y `arr._mmap`, y pausar en barrera enviando esos primitivos. | **Objetivo:** `arr_alive[0..3] == True`, `mmap_alive[0..3] == True`, `gc_collections_delta == 0`. **Supervisor:** `H4` acredita `vma_count[k] >= 1` para `k in 0..3`; `H5` inventaría `/proc/<pid_objetivo>/fd` + `fdinfo` (registrando descriptores observados o no observados sin exigir `1` fd fijo). |
| **3** | **`F2_POST_FLUSH_ARR_ALIVE`** | Ejecutar `for arr in mm.values(): arr.flush()` (quedando `arr` apuntando a `m3`), construir únicamente la referencia o estructura de retención prevista por el caso (`S1b`, `S3`–`S8`; ninguna extra en `S1a`/`S2`), y pausar en barrera enviando primitivos. Prohibido abrir archivos nuevos o cerrar `_mmap`. | **Objetivo:** `arr_alive[0..3] == True`, `mmap_alive[0..3] == True`, `gc_collections_delta == 0`. **Supervisor:** `H4` acredita `vma_count[k] >= 1` en `m0..m3`; `H5` registra inventario completo de `pid_objetivo` en `F2`. |
| **4** | **`F3_RETENTION_CHECK`** | Ejecutar la limpieza parcial definida para el caso (conservando activa la causa de retención bajo prueba en `S1b`..`S8`, o `mm` en `S1a`/`S6a`) y pausar en barrera enviando primitivos. Prohibido `unlink`, `gc.collect()` o abrir archivos. | **Objetivo y Supervisor:** verifican qué ranuras pasan ya a liberadas (`arr_alive == False`, `mmap_alive == False`, `vma_count == 0`, `0` fds hacia su inodo) y cuáles permanecen retenidas (`vma_count >= 1`, y `arr_alive`/`mmap_alive` según el caso). |
| **5** | **`F4_NATURAL_RELEASE`** | En `S1a`–`S7b`: retirar la última referencia acíclica controlada; en `S8`: mantener intacto el ciclo deliberado sin `gc.collect()` ni `_mmap.close()` tras haber limpiado nombres locales y contenedores externos. El proceso objetivo **permanece detenido en barrera de quiescencia** tras enviar sólo primitivos. | **Supervisor (Pasos 2–4 de `D6`):** realiza las observaciones finales `H4` y `H5` sobre `pid_objetivo` quiescente, consolida resultados `H1`–`H5`, ejecuta el **sellado atómico de la evidencia de memoria/descriptores** en disco y envía al objetivo confirmación de sellado + máscara explícita de recursos autorizados para limpieza selectiva. |
| **6** | **`F5_DISK_INTEGRITY`** | Sólo tras recibir confirmación de sellado del supervisor (cerrada ya la ventana crítica `H4`/`H5`): **antes de cualquier `unlink`**, comprobar/acreditar identidad `lstat` (`S_ISREG`, `(dev_major, dev_minor, st_ino)` original, `st_size`) e integridad `SHA-256` en dos lecturas secuenciales mientras las rutas siguen disponibles, y acto seguido ejecutar `os.unlink` **únicamente** sobre los archivos autorizados con liberación (`H4=PASS`, `H5=PASS`) e identidad/integridad (`F5=PASS`) demostradas. Luego el objetivo termina naturalmente (`exit(0)`), y el supervisor tras `waitpid` realiza la verificación y limpieza diferida restante. | **Propiedad 6 (`F5`):** persistencia íntegra de bytes e identidad inmutable de cada archivo antes de borrarlo; prohibido verificar por ruta un archivo ya eliminado y prohibido borrar cualquier recurso cuyo estado de liberación o identidad sea `UNKNOWN` o siga mapeado en el hijo (`m3` en `S8`). |

---

## 5. Especificación canónica completa de los 12 casos atómicos (`S1a`–`S8`)

**Invariantes comunes a los 12 casos:**
- **Recursos creados por caso:** exactamente `4` archivos `.npy` nuevos (`m0`, `m1`, `m2`, `m3`, `shape=(64, 64)`, `dtype=float32`, modo `"w+"`) dentro de un subdirectorio exclusivo del caso `dir_caso` (`0700`) bajo el directorio único de la corrida. En `F2_POST_FLUSH_ARR_ALIVE`, `for arr in mm.values(): arr.flush()` deja `arr` apuntando siempre a `m3`.
- **Estado actual de los 12 casos:** **`NOT_EXECUTED`**.
- **Reglas comunes de `UNKNOWN`, `NO_OBSERVABLE` y límites de inferencia:** en los `12` casos: (a) `H1c-global` es siempre **`NO_OBSERVABLE`**; (b) el caso recibe **`UNKNOWN`** (salvo `FAIL` ya probado con lectura íntegra) si `maps` o `fd`/`fdinfo` aplicable es incompleto/denegado/con carrera, si `gc_collections_delta > 0`, si la atribución de un descriptor o la limpieza de un contenedor externo no puede establecerse, o si el entorno no corresponde a la plataforma/versión bajo evaluación; (c) ningún `PASS` aislado autoriza extrapolar de Linux a Termux/Android (`D3`) ni afirma inexistencia global de ciclos en el heap (`D5`).

### 5.1. Caso `S1a` — Secuencia positiva base (`Hardened` / `EVO`: `arr = None; del mm`)
- **Objetivo:** verificar liberación natural determinista de `m0..m3` bajo `gc.disable()` mediante la secuencia exacta `arr = None; del mm`.
- **Grafo de referencias previsto:** en `F2`, `mm` (Nivel 2) referencia `m0..m3` y `arr` (Nivel 1) referencia `m3`; sin ciclos (`H1c-controlado` acíclico).
- **Referencias vivas vs liberadas:** en `F3` se libera `arr` (`arr = None`) y permanece vivo `mm` (sosteniendo `m0..m3`); en `F4` se libera `mm` (`del mm`), quedando `0` referencias fuertes hacia `m0..m3`.
- **Observaciones `H4`/`H5` y resultado por fase:** `F1` y `F2`: `4/4` con `arr_alive=True`, `mmap_alive=True`, `H4: vma_count>=1`, `H5` inventariado; `F3`: `4/4` siguen vivos por `mm` (`vma_count>=1`); `F4`: `m0..m3` pasan a `arr_alive=False`, `mmap_alive=False`, `H4: vma_count==0`, `H5: 0` descriptores observados hacia `m0..m3`; `F5`: identidad `lstat` y `SHA-256` válidos en `m0..m3` antes de `unlink` selectivo de `m0..m3`.
- **`PASS` / `FAIL`:** `PASS` ssi `F3` mantiene `4/4` activos y `F4` acredita liberación completa (`H2..H5 = PASS`) + `F5 = PASS` con `0` colecciones GC; `FAIL` si algún `m_k` cae prematuramente en `F3`, persiste en `F4` (`weakref`, VMA o fd retenido) o falla `F5`.
- **Límite de conclusión:** demuestra liberación por conteo de referencias en el patrón base aislado sin contenedores auxiliares ni ciclos.

### 5.2. Caso `S1b` — Secuencia positiva con registro auxiliar (`MQR`: `ctx["_recursos_6g1"]["memmaps"]`)
- **Objetivo:** demostrar que un segundo enlace al diccionario `mm` en `ctx["_recursos_6g1"]["memmaps"]` retiene `m0..m3` tras `arr = None; del mm`, y que retirarlo con `.pop("memmaps", None)` produce liberación natural completa.
- **Grafo de referencias previsto:** `mm` y `ctx["_recursos_6g1"]["memmaps"]` apuntan al mismo `dict` contenedor de `m0..m3` (DAG acíclico).
- **Referencias vivas vs liberadas:** en `F3` se liberan `arr` y el nombre local `mm`, permaneciendo viva la entrada `"memmaps"` en `ctx["_recursos_6g1"]`; en `F4` se elimina dicha entrada con `.pop("memmaps", None)`.
- **Observaciones `H4`/`H5` y resultado por fase:** `F1`–`F3`: `m0..m3` permanecen vivos (`arr_alive=True`, `mmap_alive=True`, `H4: vma_count>=1`); `F4`: `m0..m3` pasan a libres (`H2..H5 = PASS`); `F5`: `lstat` y `SHA-256` válidos en `m0..m3` antes de `unlink`.
- **`PASS` / `FAIL`:** `PASS` ssi `4/4` siguen retenidos en `F3` tras `del mm` y `4/4` se liberan en `F4` tras `.pop(...)` + `F5 = PASS`; `FAIL` en caso contrario.
- **Límite de conclusión:** acredita el efecto del alias de contenedor de `MQR` en condiciones normales sin aborto; no evalúa la ruta de aborto de `lectura_segura_6g1.py` (`D2`).

### 5.3. Caso `S2` — Control de sensibilidad del Hallazgo F original (omisión de `arr = None`)
- **Objetivo:** reproducir la fuga exacta del último elemento iterado (`m3`) cuando se ejecuta `del mm` sin limpiar antes la variable de bucle `arr`, y comprobar su liberación al hacer después `arr = None`.
- **Grafo de referencias previsto:** tras `del mm`, la única arista entrante sobreviviente es `arr -> m3 -> mmap_3` (Nivel 1 local).
- **Referencias vivas vs liberadas:** en `F3` se libera `mm` (`del mm`, liberando `m0..m2`) mientras `arr` permanece viva apuntando a `m3`; en `F4` se libera `arr` (`arr = None`).
- **Observaciones `H4`/`H5` y resultado por fase:** `F3`: `m0, m1, m2` libres (`arr_alive=False`, `mmap_alive=False`, `H4: vma_count==0`, `H5: 0` fds) y **`m3` retenido** (`arr_alive[3]=True`, `mmap_alive[3]=True`, `H4: vma_count[3]>=1`, `H5` inventariado sin exigir fd abierto); `F4`: `m3` pasa también a libre (`4/4` libres); `F5`: `lstat` y `SHA-256` válidos en `m0..m3` antes de `unlink`.
- **`PASS` / `FAIL`:** `PASS` ssi en `F3` se observa liberación de `m0..m2` junto con retención activa de `m3`, y en `F4` liberación de `m3` + `F5 = PASS`; `FAIL` si el instrumento no detecta `m3` retenido en `F3` o si `m3` no cae en `F4`.
- **Límite de conclusión:** calibra la sensibilidad del observador frente a una única referencia local residual sobre el último `memmap`.

### 5.4. Caso `S3` — Control de retención por alias local explícito (`b = arr`)
- **Objetivo:** comprobar que un alias explícito `b = arr` mantiene retenido `m3` aunque se ejecute `arr = None; del mm`, hasta limpiar `b = None`.
- **Grafo de referencias previsto:** en `F2`, `b -> m3 -> mmap_3` además de `arr` y `mm` (DAG acíclico).
- **Referencias vivas vs liberadas:** en `F3` se liberan `arr` y `mm`, permaneciendo vivo `b`; en `F4` se ejecuta `b = None`.
- **Observaciones `H4`/`H5` y resultado por fase:** `F3`: `m0..m2` libres (`vma_count==0`, `0` fds) y `m3` retenido (`arr_alive[3]=True`, `mmap_alive[3]=True`, `vma_count[3]>=1`); `F4`: `m0..m3` libres; `F5`: `lstat` + `SHA-256` válidos en `m0..m3`.
- **`PASS` / `FAIL`:** `PASS` ssi `F3` retiene exclusivamente `m3` y `F4` libera `m3` + `F5 = PASS`; `FAIL` en caso contrario.
- **Límite de conclusión:** confirma que limpiar sólo la variable de bucle `arr` es insuficiente cuando sobrevive otro alias local.

### 5.5. Caso `S4` — Control de retención por vistas encadenadas (`v1 = arr[4:16]`; `v2 = v1[2:6]`)
- **Objetivo:** demostrar que una subvista derivada `v2` mantiene retenidos `m3` y su VMA aunque se eliminen `arr`, `mm` y la vista intermedia `v1`.
- **Grafo de referencias previsto:** en `NumPy 1.26.4`, `PyArray_SetBaseObject` colapsa `v2.base` directamente hacia la raíz `m3` (`v2 -> m3 -> mmap_3` y `v2._mmap -> mmap_3`, DAG acíclico).
- **Referencias vivas vs liberadas:** en `F3` se ejecutan `arr = None; del mm; v1 = None`, permaneciendo viva sólo `v2`; en `F4` se ejecuta `v2 = None`.
- **Observaciones `H4`/`H5` y resultado por fase:** `F3`: `m0..m2` libres y `m3` retenido (`arr_alive[3]=True`, `mmap_alive[3]=True`, `H4: vma_count[3]>=1`, `H5` inventariado); `F4`: `m0..m3` libres (`H2..H5 = PASS`); `F5`: `lstat` + `SHA-256` válidos.
- **`PASS` / `FAIL`:** `PASS` ssi `m3` permanece vivo en `F3` con sólo `v2` viva y cae en `F4` al anular `v2` + `F5 = PASS`; `FAIL` en caso contrario.
- **Límite de conclusión:** acredita propagación transitiva de retención en cadenas de rebanadas `ndarray`/`memmap`.

### 5.6. Caso `S5` — Control de disociación entre `H2` (`memmap`) y `H3`/`H4` (`mmap` y VMA vía `memoryview(arr._mmap)`)
- **Objetivo:** demostrar empíricamente que el objeto `numpy.memmap` (`H2`) puede desaparecer mientras el objeto `mmap.mmap` (`H3`) y la VMA (`H4`) siguen vivos por un consumidor directo del buffer.
- **Grafo de referencias previsto:** `mv = memoryview(arr._mmap)` crea la arista directa `mv -> mmap_3` sin apuntar a `m3` (DAG acíclico).
- **Referencias vivas vs liberadas:** en `F3` se ejecutan `arr = None; del mm` (destruyendo `m0..m3`, incluido el propio `np.memmap` `m3`), mientras permanece vivo `mv` sosteniendo `mmap_3`; en `F4` se ejecuta `mv.release(); del mv`.
- **Observaciones `H4`/`H5` y resultado por fase:** `F3`: `m0..m2` libres, y en `m3` se observa **`arr_alive[3] == False` (`H2` cumplido)** simultáneamente con **`mmap_alive[3] == True` (`H3` activo) y `H4: vma_count[3] >= 1` (`H4` activo)** (`H5` inventariado independientemente); `F4`: `mmap_alive[3] == False`, `vma_count[3] == 0` y `0` fds (`4/4` libres); `F5`: `lstat` + `SHA-256` válidos.
- **`PASS` / `FAIL`:** `PASS` ssi en `F3` ocurre exactamente la disociación `arr_alive[3]==False` con `mmap_alive[3]==True` y `vma_count[3]>=1`, y en `F4` queda completamente libre + `F5 = PASS`; `FAIL` en caso contrario.
- **Límite de conclusión:** demuestra por qué observar únicamente `weakref(arr)` (`H2`) daría falso positivo ante retenciones directas de `_mmap`.

### 5.7. Caso `S6a` — Positivo de comprensión evaluada inmediatamente con escalar (`R9`)
- **Objetivo:** verificar que una comprensión de lista evaluada en el acto cuyo cuerpo extrae un escalar Python (`vals = [float(arr[0:4, 0].sum()) for _ in (1,)]`) no retiene `m3` aunque `vals` siga viva.
- **Grafo de referencias previsto:** `vals` contiene sólo un `float` independiente, sin aristas hacia `m3` ni `mmap_3`.
- **Referencias vivas vs liberadas:** en `F3` se ejecuta `arr = None` manteniendo vivos `mm` y `vals`; en `F4` se ejecuta `del mm` **conservando viva `vals`**.
- **Observaciones `H4`/`H5` y resultado por fase:** `F3`: `4/4` vivos por `mm`; `F4`: `m0..m3` completamente libres (`arr_alive=False`, `mmap_alive=False`, `H4: vma_count==0`, `H5: 0` fds) pese a seguir viva `vals`; `F5`: `lstat` + `SHA-256` válidos.
- **`PASS` / `FAIL`:** `PASS` ssi en `F4` con `vals` viva los `4/4` están libres + `F5 = PASS`; `FAIL` si algún recurso queda retenido.
- **Límite de conclusión:** acota que el alcance léxico propio de una comprensión inmediata en Python 3 no fuga el iterable si el resultado almacenado es escalar puro.

### 5.8. Caso `S6b` — Control de expresión generadora perezosa (`g = (x for x in arr)`, `R9`)
- **Objetivo:** demostrar que crear sin consumir una expresión generadora `g = (x for x in arr)` evalúa inmediatamente el iterador externo `iter(arr)` y retiene `m3` mientras `g` viva.
- **Grafo de referencias previsto:** `g -> gi_frame -> iter(m3) -> m3 -> mmap_3` (DAG acíclico).
- **Referencias vivas vs liberadas:** en `F3` se ejecutan `arr = None; del mm` manteniendo vivo `g`; en `F4` se ejecuta `g = None`.
- **Observaciones `H4`/`H5` y resultado por fase:** `F3`: `m0..m2` libres y `m3` retenido (`arr_alive[3]=True`, `mmap_alive[3]=True`, `H4: vma_count[3]>=1`); `F4`: `m0..m3` libres; `F5`: `lstat` + `SHA-256` válidos.
- **`PASS` / `FAIL`:** `PASS` ssi `F3` retiene `m3` con `m0..m2` libres y `F4` libera `m3` al anular `g` + `F5 = PASS`; `FAIL` en caso contrario.
- **Límite de conclusión:** confirma empíricamente la justificación de `R9` para rechazar `ast.GeneratorExp` en el análisis estático.

### 5.9. Caso `S6c` — Control de argumento por defecto en `lambda` (`fn = lambda arr=arr: None`, `R9`)
- **Objetivo:** demostrar que `fn = lambda arr=arr: None` evalúa el valor por defecto en el momento de definir `fn` y retiene `m3` en `fn.__defaults__` aunque el parámetro local oculte el nombre `arr`.
- **Grafo de referencias previsto:** `fn -> fn.__defaults__[0] -> m3 -> mmap_3` (DAG acíclico).
- **Referencias vivas vs liberadas:** en `F3` se ejecutan `arr = None; del mm` manteniendo viva `fn`; en `F4` se ejecuta `fn = None`.
- **Observaciones `H4`/`H5` y resultado por fase:** `F3`: `m0..m2` libres y `m3` retenido (`arr_alive[3]=True`, `mmap_alive[3]=True`, `H4: vma_count[3]>=1`); `F4`: `m0..m3` libres; `F5`: `lstat` + `SHA-256` válidos.
- **`PASS` / `FAIL`:** `PASS` ssi `F3` retiene `m3` y `F4` libera `m3` al anular `fn` + `F5 = PASS`; `FAIL` en caso contrario.
- **Límite de conclusión:** confirma empíricamente la regla de alcance de defaults de `R9`.

### 5.10. Caso `S7a` — Control `dtype.metadata` reteniendo vista/slice vinculada al propio `m3` (`R10`, subcaso 1)
- **Objetivo:** demostrar que un descriptor `saved_dt` cuyos metadatos retienen una vista/slice vinculada a `m3` mantiene `m3` y su VMA retenidos tras `arr = None; del mm` hasta liberar `saved_dt` (sin formar ciclo).
- **Grafo de referencias previsto:** en `F2`, sobre `arr` (`m3`) se construye un `dtype` con `metadata={"holder_m3": arr[0:4]}`, se guarda en `saved_dt = arr.dtype` y se restaura en `arr.dtype` un `np.dtype(np.float32)` limpio antes de `F3` para romper la arista de retorno `m3 -> saved_dt`. Queda el DAG acíclico `saved_dt -> metadata -> slice_m3 -> m3 -> mmap_3` (`slice_m3.base` es `m3` y `slice_m3._mmap` es `mmap_3`).
- **Referencias vivas vs liberadas:** en `F3` se liberan `arr` y `mm` (`arr = None; del mm`), permaneciendo viva `saved_dt`; en `F4` se libera `saved_dt = None`.
- **Observaciones `H4`/`H5` y resultado por fase:** `F3`: `m0, m1, m2` libres (`arr_alive=False`, `mmap_alive=False`, `H4: vma_count==0`, `H5: 0` fds) y **`m3` retenido** (`arr_alive[3]=True`, `mmap_alive[3]=True`, `H4: vma_count[3]>=1`, `H5` inventariado); `F4`: al anular `saved_dt`, **`m3` se libera naturalmente** (`arr_alive[3]=False`, `mmap_alive[3]=False`, `H4: vma_count[3]==0`, `H5: 0` fds); `F5`: `lstat` + `SHA-256` válidos en `m0..m3`.
- **`PASS` / `FAIL`:** `PASS` ssi `F3` mantiene vivo únicamente `m3` y `F4` libera `m3` sin GC + `F5 = PASS`; `FAIL` en caso contrario.
- **Límite de conclusión:** valida dinámicamente el hallazgo de `R10` cuando `dtype.metadata` retiene una vista del mismo `memmap`.

### 5.11. Caso `S7b` — Control `dtype.metadata` asociado a `m3` que retiene vista/slice de `m2` liberando `m3` (`R10`, subcaso 2)
- **Objetivo:** demostrar que si `m3.dtype` porta `metadata` con una vista/slice de `m2` y se conserva `saved_dt = arr.dtype`, al limpiar `arr` y `mm` **`m3` se libera inmediatamente mientras `m2` permanece retenido** hasta anular `saved_dt`.
- **Grafo de referencias previsto:** `m3 -> saved_dt -> metadata -> slice_m2 -> m2 -> mmap_2` (DAG acíclico ya sin arista desde `m2` hacia `saved_dt` ni hacia `m3`, pues `m2.dtype` es `float32` limpio).
- **Referencias vivas vs liberadas:** en `F3` se ejecutan `arr = None; del mm` manteniendo viva `saved_dt` (liberando `m0, m1` **y también `m3`**, mientras `saved_dt` retiene `slice_m2 -> m2`); en `F4` se ejecuta `saved_dt = None` (liberando `m2`).
- **Observaciones `H4`/`H5` y resultado por fase:** `F3`: **`m0, m1` y `m3` libres** (`arr_alive[3]=False`, `mmap_alive[3]=False`, `H4: vma_count[3]==0`, `H5: 0` fds hacia `m3`) mientras **`m2` permanece retenido** (`arr_alive[2]=True`, `mmap_alive[2]=True`, `H4: vma_count[2]>=1`, `H5` inventariado); `F4`: **`m2` pasa a libre** (`4/4` libres); `F5`: `lstat` + `SHA-256` válidos en `m0..m3`.
- **`PASS` / `FAIL`:** `PASS` ssi en `F3` `m3` ya desapareció mientras `m2` sigue retenido, y en `F4` `m2` desaparece al soltar `saved_dt` + `F5 = PASS`; `FAIL` en caso contrario.
- **Límite de conclusión:** demuestra retención cruzada entre distintos `memmap` a través de un objeto `numpy.dtype` conservado tras destruir el array portador.

### 5.12. Caso `S8` — Control negativo de ciclo autorreferencial deliberado bajo `gc.disable()` (`Decisión D6`)
- **Objetivo:** demostrar que cuando un contenedor cíclico autorreferente retiene `m3` y `gc.disable()` está activo (`0` colecciones GC, **sin llamar `gc.collect()` ni `_mmap.close()`**), eliminar todas las referencias locales y vaciar/liberar todos los contenedores externos libera `m0, m1, m2` pero **NO libera `m3`**.
- **Grafo de referencias previsto en tres niveles (`16_.../GRAFO_REFERENCIAS_CONTROL_S8.md`):**
  1. *Nivel 1 (referencias locales del caso):* nombres locales `arr`, `mm` y el nombre local temporal del contenedor cíclico; todos se desvinculan (`None` / `del`), sabiendo que `del nombre_local` **no** destruye el contenedor cíclico.
  2. *Nivel 2 (contenedores externos):* diccionario `mm` (vaciado y eliminado), listas de trabajo, diccionarios de resultados, snapshots/registros primitivos, sondas `weakref`, cierres/callbacks y supervisor externo; todos deben quedar acreditadamente sin referencias hacia `m0..m3` (si alguno no pudiera acreditarse limpio -> `UNKNOWN`, nunca `PASS`).
  3. *Nivel 3 (ciclo autorreferencial deliberado):* contenedor `C_ciclo` con `C_ciclo -> C_ciclo` y `C_ciclo -> m3 -> mmap_3`, que permanece vivo sin raíz local ordinaria (`ob_refcnt(C_ciclo) == 1`) sosteniendo `m3`.
- **Referencias vivas vs liberadas:** en `F3` y `F4` quedan eliminadas todas las referencias de los Niveles 1 y 2 (liberando `m0, m1, m2`), mientras permanecen intencionalmente las aristas internas del Nivel 3 (`C_ciclo -> C_ciclo` y `C_ciclo -> m3`). La liberación simultánea de `m0..m2` más el vaciado acreditado de estructuras externas permite atribuir la retención de `m3` al ciclo controlado.
- **Observaciones `H4`/`H5`, secuencia `D6` y resultado por fase:**
  - `F3` y `F4`: `m0, m1, m2` libres (`arr_alive=False`, `mmap_alive=False`, `H4: vma_count==0`, `H5: 0` fds) y **`m3` retenido** (`arr_alive[3]=True`, `mmap_alive[3]=True`, `H4: vma_count[3]>=1`, `H5` inventariado sin exigir fd abierto, `gc_collections_delta == 0`).
  - Al alcanzar `F4` (`Paso 1` de `D6`), el proceso objetivo queda detenido en barrera quiescente enviando sólo primitivos; el supervisor ejecuta `H4`/`H5` (`Paso 2`), realiza el **sellado atómico de la evidencia** (`Paso 3`) y confirma/autoriza continuar (`Paso 4`); el proceso objetivo pasa a `F5_DISK_INTEGRITY` (`Paso 5`), verifica identidad e integridad disponibles antes de borrar y desvincula **únicamente `m0, m1, m2`** (cuya liberación e identidad están respaldadas por evidencia suficiente, dejando **`m3` sin desvincular**); el objetivo termina naturalmente (`Paso 6`), y el supervisor tras `waitpid` verifica propiedad e identidad `(st_dev, st_ino)` de `m3` y realiza la limpieza diferida (`Paso 7`).
- **`PASS` / `FAIL`:** `PASS` (como control negativo evaluado sobre la evidencia sellada en el Paso 3 + integridad `F5`, **jamás** por la terminación posterior del proceso) ssi `m0..m2` quedaron libres, `m3` permaneció retenido con `vma_count[3]>=1`, `0` colecciones GC, contenedores externos acreditados limpios y `F5` válido; `FAIL` si `m3` se liberara antes de terminar el objetivo, si `m0..m2` no se liberaran o si fallara `F5`.
- **Límite de conclusión:** demuestra únicamente que el ciclo deliberado construido para `S8` retiene `m3` bajo `gc.disable()`; `H1c-global` permanece **`NO_OBSERVABLE`** y nunca acredita ausencia ni detección universal de ciclos en todo el heap.

---

## 6. Seguridad, aislamiento de recursos, tolerancia a fallos y recuperación (Sección 8)

1. **Directorio temporal único por ejecución y prevención de borrado de preexistentes:**
   - El supervisor crea un directorio raíz nuevo y exclusivo para cada ejecución con `os.mkdir(ruta_nueva, mode=0o700)` exigiendo creación estrictamente nueva (`FileExistsError` aborta inmediatamente sin tocar el directorio preexistente), fuera del árbol Git del repositorio y fuera de montajes FUSE/compartidos (`/sdcard`, `/storage/emulated`), verificando `st_uid == os.getuid()`, ausencia de enlaces simbólicos (`os.lstat`) y espacio libre suficiente (`os.statvfs`). Cada caso `S_i` usa un subdirectorio nuevo `0700` propio dentro de esa raíz.
2. **Identidad inequívoca y propiedad explícita de cada recurso:**
   - Cada directorio y cada archivo `.npy` creado por el caso se inscribe en un registro explícito de propiedad del supervisor con `owner_case_id`, `created_by_pid`, `canonical_path`, tipo esperado (`S_ISREG` o `S_ISDIR`), `inode_key = "<dev_major>:<dev_minor>:<st_ino>"` obtenido por `os.lstat` en el momento de creación y tamaño esperado `st_size`.
   - Sólo pueden limpiarse recursos inscritos en dicho registro cuya verificación `os.lstat` inmediatamente previa al borrado confirme tipo exacto (`S_ISREG` para `os.unlink`, `S_ISDIR` para `os.rmdir`, jamás `S_ISLNK`) y coincidencia exacta de `inode_key`.
3. **Prohibición de `rmtree` sobre rutas no acreditadas y política de borrado elemental:**
   - Queda prohibido invocar `shutil.rmtree()` sobre cualquier ruta que no pertenezca inequívocamente a la ejecución y, más aún, el protocolo **prescinde por completo de `shutil.rmtree()` en todos los caminos**, utilizando únicamente `os.unlink` archivo por archivo sobre inodos regulares propios verificados y `os.rmdir` sobre subdirectorios propios verificados y vacíos.
4. **Estructura `try/finally`, señales de interrupción y captura primitiva de errores:**
   - Tanto el proceso objetivo como el supervisor envuelven su ciclo en bloques `try/finally` deterministas. Cualquier excepción se reduce en funciones hoja a primitivos (`str` de tipo, `int | None` de `errno`, mensaje plano truncado) anulando `err.__traceback__ = None` para no retener marcos con `arr`/`mm`.
   - Ante `SIGINT` o `SIGTERM`, no se fuerza cierre manual de `mmap` ni se ejecuta limpieza ciega: todo recurso sin liberación e identidad ya selladas pasa a conservación forense / limpieza diferida post-`waitpid`.
5. **Comportamiento ante fallo del proceso objetivo y tratamiento de `SIGSEGV` / `SIGBUS` / `SIGKILL`:**
   - Si el proceso objetivo termina antes de completar la secuencia o cierra inesperadamente la tubería, el supervisor recoge su estado con `waitpid`:
     * Terminación por señal de fallo de memoria (`SIGSEGV = -11` o `SIGBUS = -7`): se adjudica **`FAIL` crítico inmediato de seguridad de memoria** y se conserva íntegra toda la evidencia sin borrar archivos afectados.
     * Terminación externa abrupta por el sistema (`SIGKILL = -9`, p. ej. *Phantom Process Killer* en Android) o excepción previa a completar observaciones: se adjudica **`UNKNOWN`** (o `FAIL` si ocurrió violación del propio caso) y no se convierte jamás en `PASS`.
6. **Comportamiento ante pérdida o fallo del supervisor (bloqueo de limpieza no autorizada):**
   - El proceso objetivo tiene **prohibido ejecutar ningún `os.unlink`** en `F5_DISK_INTEGRITY` mientras no haya recibido por la tubería de control el mensaje íntegro y bien formado del supervisor confirmando el sellado atómico del Paso 3 y listando explícitamente las ranuras autorizadas.
   - Si el supervisor falla, muere (`EOF` en tubería), devuelve error o excede el tiempo de espera, el proceso objetivo **cancela toda limpieza (`0` llamadas a `unlink`)** y sale limpiamente, garantizando que un fallo del supervisor jamás provoque una limpieza no autorizada.
7. **Observaciones parciales, limpieza diferida tras `waitpid` y conservación forense:**
   - Cualquier lectura parcial, truncada, denegada o afectada por carrera en `/proc/<pid_objetivo>/maps`, `/proc/<pid_objetivo>/fd` o `fdinfo` produce **`UNKNOWN`** e inhabilita el borrado tanto en el proceso objetivo como en el supervisor (`cleanup_status = "DEFERRED_DUE_TO_UNKNOWN"`).
   - La limpieza diferida en el supervisor (como `m3` en `S8`) se ejecuta **únicamente después de que `waitpid` confirme la terminación completa del proceso objetivo** y sólo si tanto la observación previa aplicable como la re-verificación `os.lstat` de propiedad e `inode_key` son seguras; cuando la seguridad de limpieza no pueda demostrarse con certeza, el archivo y su evidencia sellada **se conservan intactos**.

---

## 7. Trazabilidad documental consolidada (`R10` y carpetas `13` a `17`)

| Carpeta / Commit en `arena/745dadaf-sdv-sdi-sgm` | Aporte técnico incorporado y consolidado en `17_especificacion_unificada_implementacion_F/` |
|---|---|
| `13_revision_10/` (`de20e52d3c099d6c3a5e6c14bc7d04ecf4198953`) | Retirada de `'dtype'` de `_ATRIBUTOS_METADATO`, bloqueo AST de mutación/borrado de atributos sobre alias de `memmap`, fundamentación C-API en `NumPy 1.26.4` (`PyArray_Descr.metadata`/`fields`) que origina los casos `S7a` y `S7b`. |
| `14_preparacion_validacion_dinamica_F/` (`4e78e848f9f771123d68db8e489d2f778a8dfa73`) | Ortogonalidad base `H1`–`H5`, catálogo de riesgos Android/Termux vs Linux (`4 KiB`/`16 KiB`, Bionic, SELinux), aislamiento de directorio temporal `0700` fuera de FUSE y precedencia `FAIL > UNKNOWN > PASS`. |
| `15_corrigendum_protocolo_dinamico_F/` (`ef230069504d3a1c23bf049797132330cbd1d7d1`) | Numeración canónica cerrada (`6` fases `F0_PRE..F5_DISK_INTEGRITY` y `12` casos `S1a..S8`, abolición de `S9`/`F6`), división `S7a` vs `S7b`, decisiones `D1`–`D6`, captura primitiva de errores sin `__traceback__` y bloqueo de `unlink` ante `UNKNOWN`. |
| `15_corrigendum_tecnico_F/` (`0eabc76227582a7b48f858e191caec54030c2e20`) | Eliminación de `matched_fds == [fd_dup_k]`, independencia de veredictos `H4` y `H5`, tricotomía `H1c-controlado` / `H1c-observado` / `H1c-global = NO_OBSERVABLE` y orden seguro `F4` -> `F5` antes de `unlink` en `S8`. |
| `16_corrigendum_atribucion_H5_y_grafo_S8/` (`8eb1843e2777d96e7da8c4bdbf37f2c65824bed9`) | Observación externa de `/proc/<pid_objetivo>/fd` por supervisor separado, línea base `F0_PRE`, estados de carrera y límites de atribución (`NO_ATRIBUIBLE`/`UNKNOWN`), y grafo de `S8` en tres niveles (locales, contenedores externos y ciclo deliberado). |
| `17_especificacion_unificada_implementacion_F/` (presente entrega) | Síntesis unificada definitiva que cierra la coordinación por barrera quiescente y sellado atómico en el supervisor (`D6`), las 6 propiedades no colapsables, los 12 casos completos y el protocolo integral de seguridad y recuperación. |
