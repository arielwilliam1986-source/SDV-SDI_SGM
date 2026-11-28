# FASE 6G.1 — SECUENCIA OPERATIVA ENTRE SUPERVISOR EXTERNO Y PROCESO OBJETIVO

- **Destinatario técnico:** CRIS (ChatGPT)
- **Naturaleza del documento:** `ESPECIFICACIÓN DE PROTOCOLO ENTRE PROCESOS — SOLO DOCUMENTACIÓN — CERO EJECUCIÓN`
- **Estado actual:** `NOT_EXECUTED` (`PENDIENTE_REVISION_CRIS`)
- **Commit base obligatorio:** `8eb1843e2777d96e7da8c4bdbf37f2c65824bed9`

> **ADVERTENCIA EXPRESA:** Este documento especifica el protocolo de coordinación, barreras de quiescencia, sellado atómico de evidencia y recuperación ante fallos entre el proceso supervisor externo y el proceso objetivo aislado. Todo esquema incluido está rotulado como **`PSEUDOCÓDIGO CONCEPTUAL — NO EJECUTABLE`** y emplea notación declarativa abstracta que no puede ejecutarse directamente. **No autoriza implementar el runner ni ejecutar pruebas.**

---

## 1. Principios de separación y canales preexistentes

1. **Dos procesos con responsabilidades disjuntas:**
   - **Proceso objetivo (`pid_objetivo`):** contiene en su espacio de direcciones los cuatro objetos `numpy.memmap` (`m0..m3`) del caso aislado (`S1a`–`S8`), sus sondas `weakref` y el contador entero de `gc.callbacks`. **No lee `/proc`, no abre archivos de evidencia y no crea nuevos archivos durante toda la ventana crítica `H4`/`H5` (`F0_PRE`..`F4_NATURAL_RELEASE` inclusive).**
   - **Proceso supervisor externo (`pid_supervisor != pid_objetivo`):** crea el directorio temporal único de la corrida, lanza un subproceso objetivo nuevo por cada caso, inspecciona desde fuera `/proc/<pid_objetivo>/maps` (`H4`) y `/proc/<pid_objetivo>/fd` + `/proc/<pid_objetivo>/fdinfo/<n>` (`H5`) mientras `pid_objetivo` permanece detenido en barrera de quiescencia, **realiza el sellado atómico de la evidencia**, autoriza o deniega selectivamente la limpieza del Paso 5 y ejecuta tras `waitpid` cualquier limpieza diferida verificada.
2. **Canal de control preexistente y exclusivamente primitivo:**
   - Antes de entrar en `F0_PRE`, existen exactamente dos tuberías unidireccionales anónimas preabiertas entre ambos procesos: `canal_obj_a_sup` (reporte de barrera) y `canal_sup_a_obj` (confirmación/autorización).
   - Sus dos descriptores en `pid_objetivo` quedan registrados ya en la **línea base `F0_PRE`** como `pipe:[ino]` (`file_relation = NO_MATCH` respecto de `m0..m3`) y permanecen constantes durante toda la vida del proceso objetivo.
   - Por dichas tuberías viajan **únicamente valores primitivos acotados** (identificador de fase, enteros, booleanos y sumas hexadecimales), jamás objetos serializados arbitrarios ni referencias a estructuras del caso.
   - Los descriptores temporales que abre el supervisor para leer `/proc/<pid_objetivo>/fd`, `fdinfo` o `maps` y para escribir/sincronizar archivos JSON de evidencia residen exclusivamente en `/proc/<pid_supervisor>/fd` y **nunca aparecen en `/proc/<pid_objetivo>/fd`**.

---

## 2. Protocolo general de barrera quiescente en `F0_PRE`..`F3_RETENTION_CHECK`

En cada una de las cuatro primeras fases canónicas (`F0_PRE`, `F1_OPEN_ALIVE`, `F2_POST_FLUSH_ARR_ALIVE`, `F3_RETENTION_CHECK`):

1. `pid_objetivo` completa las operaciones en memoria permitidas para la fase, evalúa en primitivos booleanos sus sondas `weakref` (`arr_alive[0..3]`, `mmap_alive[0..3]`) y el entero `gc_collections_delta` (más las tuplas enteras `(dev_major, dev_minor, st_ino, st_size)` obtenidas por `os.lstat` en `F1_OPEN_ALIVE`), emite una única línea primitiva por `canal_obj_a_sup` y **queda bloqueado en lectura sobre `canal_sup_a_obj`** (estado de quiescencia total: cero mutaciones de referencias, cero llamadas al sistema sobre archivos).
2. Con `pid_objetivo` detenido en esa barrera quiescente, `pid_supervisor`:
   - lee de forma completa `/proc/<pid_objetivo>/maps` para evaluar `H4`;
   - recorre `/proc/<pid_objetivo>/fd` y lee `/proc/<pid_objetivo>/fdinfo/<n>` para evaluar `H5` (registrando `target_pid`, fase, secuencia, instante, estado de lectura global, `fd_num`, destino de enlace, `stat`, `(dev_major, dev_minor, st_ino)`, `fdinfo` y estado por entrada: `LEGIBLE`, `DESAPARECIDO_EN_CARRERA`, `PERMISO_DENEGADO` u `OTRO_ERROR`).
3. Si la observación en la barrera es íntegra y consistente con las precondiciones de continuidad, `pid_supervisor` envía `CONTINUAR_FASE` por `canal_sup_a_obj`. Si ocurre lectura incompleta, denegada, carrera o violación crítica de precondición (`gc_collections_delta > 0`), `pid_supervisor` marca el estado correspondiente (`UNKNOWN` o `FAIL`), sella el registro de incidente y envía `ABORTAR_SIN_LIMPIEZA` (ante lo cual `pid_objetivo` sale inmediatamente sin desvincular ningún archivo).

---

## 3. Secuencia obligatoria de 7 pasos en `F4_NATURAL_RELEASE` -> Sellado -> `F5_DISK_INTEGRITY` -> Salida (`Decisión D6`)

Esta secuencia rige obligatoriamente el cierre de `S8` y se aplica de manera uniforme a todos los casos `S1a`–`S8` (variando únicamente qué ranuras quedan libres en `F4`: `m0..m2` libres y `m3` retenido por el ciclo controlado en `S8`; `m0..m3` libres en `S1a`–`S7b`):

1. **Paso 1 — Entrada quiescente en `F4_NATURAL_RELEASE` y envío de primitivos:**
   - El proceso objetivo alcanza `F4_NATURAL_RELEASE` (en `S8`, tras haber eliminado los nombres locales del Nivel 1 y vaciado/liberado los contenedores externos del Nivel 2 manteniendo intacto el contenedor cíclico deliberado del Nivel 3 sobre `m3`, sin `gc.collect()` y sin `_mmap.close()`).
   - El proceso objetivo envía al supervisor únicamente sus datos primitivos (`phase_id = "F4_NATURAL_RELEASE"`, `arr_alive[0..3]`, `mmap_alive[0..3]`, `gc_enabled`, `gc_collections_delta`) por `canal_obj_a_sup` y **permanece detenido en la barrera de quiescencia** esperando orden en `canal_sup_a_obj`.
2. **Paso 2 — Observaciones finales `H4`/`H5` y consolidación por el supervisor:**
   - Mientras `pid_objetivo` permanece inmóvil en la barrera `F4_NATURAL_RELEASE`, el supervisor externo realiza las lecturas finales de `/proc/<pid_objetivo>/maps` (`H4`) y `/proc/<pid_objetivo>/fd` + `fdinfo` (`H5`), verifica también desde el exterior la disponibilidad e identidad `os.lstat` de `m0..m3` en disco sin tocar el proceso objetivo, y consolida los resultados independientes de `H1` (`H1a`, `H1b`, `H1c-controlado`, `H1c-observado`, `H1c-global = NO_OBSERVABLE`), `H2`, `H3`, `H4` y `H5`.
3. **Paso 3 — Sellado atómico de la evidencia por el supervisor:**
   - El **supervisor** escribe el artefacto de evidencia consolidada en un archivo temporal dentro del directorio de evidencias del supervisor, ejecuta `fsync` del archivo, lo renombra atómicamente a su nombre definitivo y ejecuta `fsync` del directorio contenedor.
   - Una vez completado este Paso 3, la evidencia de la ventana crítica `H4`/`H5` queda inmutablemente sellada en disco sin que el proceso objetivo haya abierto ni escrito ningún archivo de evidencia.
4. **Paso 4 — Confirmación del sellado y autorización explícita de continuación:**
   - Sólo después de que el Paso 3 haya concluido con éxito, el supervisor envía por `canal_sup_a_obj` el mensaje explícito `SELLADO_OK` junto con el subconjunto exacto de ranuras cuya liberación completa (`H4 == PASS` y `H5 == PASS`) quedó demostrada en `F4_NATURAL_RELEASE`:
     * En `S8` (cuando no hay `UNKNOWN`): únicamente `m0`, `m1`, `m2` (**`m3` jamás se autoriza**, pues su VMA sigue activa).
     * En `S1a`–`S7b` (cuando `4/4` tienen `H4 == PASS` y `H5 == PASS`): `m0`, `m1`, `m2`, `m3`.
     * Ante cualquier lectura `UNKNOWN` o fallo del sellado: conjunto autorizado vacío (`NINGUNO`).
5. **Paso 5 — Paso a `F5_DISK_INTEGRITY` y limpieza selectiva respaldada por evidencia suficiente:**
   - Cerrada ya la ventana crítica `H4`/`H5`, el proceso objetivo pasa a `F5_DISK_INTEGRITY`:
     * **Antes de desvincular ningún archivo**, mientras todas las rutas y contenidos siguen disponibles, se comprueba para cada archivo la identidad `os.lstat` (`S_ISREG`, coincidencia exacta con el `inode_key` original y `st_size` esperado) y la integridad `SHA-256` en dos lecturas secuenciales ordinarias (enviando los resultados primitivos de `F5_DISK_INTEGRITY` al supervisor para su registro anexo sin alterar el archivo ya sellado en el Paso 3).
     * Acto seguido, se ejecuta `os.unlink` **únicamente** sobre aquellas ranuras que cumplen a la vez: (a) figurar en el conjunto explícitamente autorizado por el supervisor en el Paso 4 (`H4 == PASS` y `H5 == PASS`), y (b) haber superado identidad `lstat` e integridad `SHA-256` en `F5_DISK_INTEGRITY`. Ningún recurso en estado `UNKNOWN` ni retenido (`m3` en `S8`) es desvinculado.
6. **Paso 6 — Terminación natural del proceso objetivo:**
   - El proceso objetivo finaliza de manera natural (`exit(0)`), sin invocar `gc.collect()` y sin forzar el cierre de ningún `mmap`. La reclamación del espacio de direcciones por el kernel al terminar el hijo no altera el veredicto ya sellado.
7. **Paso 7 — Espera `waitpid` y limpieza diferida verificada por el supervisor:**
   - El supervisor espera la terminación efectiva del proceso objetivo mediante `waitpid(pid_objetivo)` y registra su código de salida o señal (`WEXITSTATUS` / `WTERMSIG`).
   - Confirmada la extinción de `pid_objetivo` (`/proc/<pid_objetivo>` ya no existe), para todo recurso propio pendiente cuya liberación/retención previa fue observada sin estado `UNKNOWN` (como `m3` en `S8`), el supervisor verifica mediante `os.lstat` que sigue siendo archivo regular (`S_ISREG`) y que su `(dev_major, dev_minor, st_ino)` coincide exactamente con el `inode_key` inscrito en la tabla de propiedad del caso (comprobando asimismo su `SHA-256` post-salida antes de borrar), ejecuta `os.unlink` sobre dicho archivo y finalmente `os.rmdir` sobre el subdirectorio vacío propio verificando también el `inode_key` del directorio.
   - Si sobre cualquier recurso pesa un estado `UNKNOWN` (o discrepancia de `inode_key`, o caída por `SIGSEGV`/`SIGBUS`), **el supervisor NO lo elimina** y sella en su bitácora separada `cleanup_status = "DEFERRED_DUE_TO_UNKNOWN"` o `"RETAINED_FOR_FORENSICS"`.

---

## 4. Diagrama declarativo de coordinación y barreras

### PSEUDOCÓDIGO CONCEPTUAL — NO EJECUTABLE

- **FASE PRE-LANZAMIENTO (SUPERVISOR):**
  - Crear directorio único nuevo `0700` de corrida y subdirectorio `0700` del caso (fallar sin borrar si ya existía).
  - Abrir tuberías anónimas `canal_obj_a_sup` y `canal_sup_a_obj`.
  - Iniciar `pid_objetivo` aislado para el caso `S_x`.

- **CICLO DE BARRERAS F0_PRE -> F3_RETENTION_CHECK (VENTANA CRÍTICA H4/H5 ACTIVA):**
  - `PROCESO_OBJETIVO`: ejecutar paso controlado en memoria -> evaluar `weakref` y `gc_delta` a primitivos -> emitir mensaje primitivo por `canal_obj_a_sup` -> **BLOQUEAR EN BARRERA** leyendo `canal_sup_a_obj`.
  - `SUPERVISOR`: recibir primitivos -> inspeccionar `/proc/<pid_objetivo>/maps` (`H4`) y `/proc/<pid_objetivo>/fd` + `fdinfo` (`H5`) -> si lectura íntegra enviar `CONTINUAR_FASE`; si `UNKNOWN` o `FAIL` crítico sellar evidencia y enviar `ABORTAR_SIN_LIMPIEZA`.

- **BARRERA FINAL F4_NATURAL_RELEASE Y SELLADO (DECISIÓN D6, PASOS 1..4):**
  - `Paso 1 (PROCESO_OBJETIVO)`: alcanzar `F4_NATURAL_RELEASE` -> enviar primitivos -> **PERMANECER QUIESCENTE EN BARRERA**.
  - `Paso 2 (SUPERVISOR)`: medir `H4` y `H5` sobre `pid_objetivo` inmóvil -> consolidar `H1..H5`.
  - `Paso 3 (SUPERVISOR)`: escribir temporal + `fsync` + renombrado atómico + `fsync` de directorio (**SELLADO ATÓMICO DE EVIDENCIA**).
  - `Paso 4 (SUPERVISOR)`: si el sellado prosperó, enviar `SELLADO_OK(ranuras_autorizadas)` a `pid_objetivo`; si el supervisor falla o cierra el canal antes de este paso, `pid_objetivo` detecta `EOF`/error y **NO ejecuta ninguna limpieza**.

- **F5_DISK_INTEGRITY, SALIDA NATURAL Y LIMPIEZA DIFERIDA (DECISIÓN D6, PASOS 5..7):**
  - `Paso 5 (PROCESO_OBJETIVO)`: sólo si recibió `SELLADO_OK`, verificar identidad `lstat` + doble lectura `SHA-256` sobre rutas aún existentes -> reportar primitivos `F5` -> ejecutar `unlink` **sólo** en `ranuras_autorizadas` con `F5` válido (nunca `m3` en `S8`; nunca recursos `UNKNOWN`).
  - `Paso 6 (PROCESO_OBJETIVO)`: terminar de forma natural sin `gc.collect()` y sin `_mmap.close()`.
  - `Paso 7 (SUPERVISOR)`: esperar `waitpid(pid_objetivo)` -> verificar código/señal de salida -> si no hubo `UNKNOWN` ni fallo de memoria, verificar `lstat(inode_key)` de recursos diferidos propios (`m3` en `S8`) -> `unlink` individual + `rmdir` de subdirectorio vacío propio -> sellar bitácora separada de limpieza.

---

## 5. Matriz de comportamiento seguro ante fallos e interrupciones

| Incidente o fallo | Comportamiento obligatorio del proceso objetivo | Comportamiento obligatorio del supervisor | Impacto en veredicto y archivos |
|---|---|---|---|
| **Pérdida, caída o cierre de tubería del supervisor antes del Paso 4 (`EOF`, `BrokenPipe`, timeout)** | Detecta ausencia de token `SELLADO_OK`, **omite toda llamada a `unlink`** y termina limpiamente sin forzar `_mmap.close()`. | No aplica si murió; si hubo timeout, registra incidente y espera `waitpid` antes de evaluar estado en disco. | **Cero limpieza no autorizada**; estado `UNKNOWN` y archivos conservados con su identidad. |
| **Fallo o excepción inesperada en el proceso objetivo antes de `F4`** | Captura en frontera superior sólo primitivos `(tipo_str, errno_int, linea_int)`, anula `__traceback__ = None`, **no borra archivos** y sale con código no cero. | Detecta `EOF` en `canal_obj_a_sup`, recoge `waitpid`, sella evidencia parcial e inventario de inodos propios sin ejecutar `unlink` ciego. | Veredicto `FAIL` (o `UNKNOWN` si ocurrió en prechequeo de entorno); evidencia conservada. |
| **Señal `SIGSEGV (-11)` o `SIGBUS (-7)` en el proceso objetivo** | Terminado inmediatamente por el kernel. | Recoge `WTERMSIG` en `waitpid`, clasifica **`FAIL` crítico de seguridad de memoria**, conserva todos los archivos temporales del caso y sella informe forense. | **`FAIL` inmediato**; prohibido borrar evidencia en disco. |
| **Señal externa `SIGKILL (-9)` en Android (*Phantom Process Killer*)** | Terminado externamente por el sistema operativo. | Recoge `WTERMSIG == 9` en `waitpid`, clasifica **`UNKNOWN` por terminación externa** (nunca `PASS`) y difiere limpieza o conserva evidencia. | **`UNKNOWN`**; nunca se confunde con fallo de memoria ni con `PASS`. |
| **Lectura parcial, denegada o carrera `ENOENT` en `/proc/<pid_objetivo>/*`** | Recibe `ABORTAR_SIN_LIMPIEZA` o conjunto autorizado vacío `NINGUNO`; no borra recursos afectados. | Clasifica la dimensión afectada como **`UNKNOWN`**, sella el detalle del error/carrera y **retiene en disco** los recursos cuya liberación segura no esté probada. | **`UNKNOWN`**; prohibido inferir ausencia y prohibido borrar recursos no acreditados. |
| **Discrepancia de `inode_key` o tipo no regular (`S_ISLNK`) en `lstat` previo a `unlink` / `rmdir`** | Aborta inmediatamente el `unlink` sobre esa ruta y reporta anomalía primitiva. | Aborta inmediatamente la limpieza diferida, registra violación de identidad de archivo y conserva el directorio sin tocar. | Caso invalidado (`FAIL`/`UNKNOWN` de integridad de entorno); **cero borrado de rutas ajenas**. |
