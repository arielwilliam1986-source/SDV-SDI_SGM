# FASE 6G.1 — CUARTO CORRIGENDUM DOCUMENTAL DEL PROTOCOLO F: ATRIBUCIÓN DE DESCRIPTORES EN `H5` Y GRAFO DE REFERENCIAS DE `S8`

- **Naturaleza del documento:** `CORRIGENDUM DOCUMENTAL ADITIVO — SOLO DOCUMENTACIÓN — CERO EJECUCIÓN`
- **Destinatario técnico:** CRIS (ChatGPT)
- **Proyecto / Fase:** `SDV-SDI_SGM` — Fase `6G.1` (Auditoría estática y preparación documental de validación dinámica F)
- **Estado de validación dinámica:** `NOT_EXECUTED` (`validacion_dinamica = "PENDIENTE"`)
- **Estado de revisión:** `PENDIENTE_REVISION_CRIS`
- **Commit base obligatorio (padre exacto, intacto):** `0eabc76227582a7b48f858e191caec54030c2e20` (`15_corrigendum_tecnico_F/`)
- **Linaje previo intacto:** `ef230069504d3a1c23bf049797132330cbd1d7d1` (`15_corrigendum_protocolo_dinamico_F/`) -> `4e78e848f9f771123d68db8e489d2f778a8dfa73` (`14_preparacion_validacion_dinamica_F/`) -> `de20e52d3c099d6c3a5e6c14bc7d04ecf4198953` (`13_revision_10/`)
- **Fecha:** 2026-11-28 (UTC)

> **CARÁCTER COMPLEMENTARIO Y NO AUTORIZACIÓN:** Este cuarto corrigendum complementa —sin reemplazar ni reabrir— el tercer corrigendum (`0eabc76227582a7b48f858e191caec54030c2e20`). Conserva íntegramente la matriz canónica `S1a`–`S8`, las decisiones `D1`–`D6`, la separación `H4`/`H5`, las definiciones `H1c-controlado` / `H1c-observado` / `H1c-global`, el orden `F4`/`F5` de `S8` y las reglas de `UNKNOWN` y limpieza diferida. **No autoriza la implementación de ningún runner ni la ejecución de la Serie S.**

---

## 1. Mapa preciso de documentos y apartados anteriores precisados por esta entrega

Ningún documento de `13_revision_10/`, `14_preparacion_validacion_dinamica_F/`, `15_corrigendum_protocolo_dinamico_F/` ni `15_corrigendum_tecnico_F/` ha sido modificado o eliminado. Este documento introduce únicamente las dos precisiones siguientes sobre los pasajes referenciados:

| Carpeta y documento previo (intacto) | Apartado / líneas de referencia | Aspecto que requería precisión adicional | Precisión normativa establecida en `16_corrigendum_atribucion_H5_y_grafo_S8/` |
|---|---|---|---|
| `14_preparacion_validacion_dinamica_F/PROTOCOLO_VALIDACION_DINAMICA_F.md` | `A.2` (`H5`, L41), `B.2` (`/proc/<pid>/fd`, L94), `C.2` (`F0` L112) | Aludía a lecturas en `/proc/self/fd` desde el propio proceso medido y asociaba coincidencia de `(major, minor, ino)` con pertenencia directa al `memmap`. | El diseño preferido sitúa la inspección de `/proc/<pid_objetivo>/fd` (y `fdinfo`) en el **proceso supervisor externo**, eliminando del inventario del proceso objetivo los descriptores de inspección del observador, y separa coincidencia de archivo frente a atribución de propiedad Python (Sección 2 y `MATRIZ_OBSERVABILIDAD_H5.md`). |
| `14_preparacion_validacion_dinamica_F/ESPECIFICACION_INSTRUMENTACION_F.md` | `1` (`case_run_id`, L19) y `2.3` (`fd_observation`, L81–88) | Describía `os.open("/proc/self/fd", ...)` dentro del subproceso y listaba `matched_fds` sin estados individuales de carrera ni límite de atribuibilidad. | La observación preferida recorre `/proc/<pid_objetivo>/fd` desde el supervisor externo; `H5` registra todos los campos observables por descriptor, su estado (`LEGIBLE`, `DESAPARECIDO_EN_CARRERA`, `PERMISO_DENEGADO`, `OTRO_ERROR`), comparación contra línea base y límite `NO_ATRIBUIBLE` / `UNKNOWN` cuando no pueda probarse propiedad (Sección 2 y `MATRIZ_OBSERVABILIDAD_H5.md`). |
| `15_corrigendum_tecnico_F/CORRIGENDUM_CRIS_H5_H1C_F4_F5.md` y `MATRIZ_ADJUDICACION_H4_H5_H1C.md` | `2.1`–`2.2` (L33–60) y `Sección 2` (`observed_subject_fds[k]`, L28–57) | Permitía descriptores `observer-owned` filtrados en banda y denominaba `observed_subject_fds[k]` a los descriptores con inodo coincidente. | Se eleva a diseño preferido la separación física de procesos (los descriptores del supervisor viven en `/proc/<pid_supervisor>/fd`, nunca en `/proc/<pid_objetivo>/fd`), prohibiendo simular persistencia con descriptores auxiliares en el objetivo y precisando que la coincidencia de inodo acredita relación con el archivo, no propiedad automática de un objeto Python concreto (Sección 2). |
| `15_corrigendum_protocolo_dinamico_F/CORRIGENDUM_CRIS_PROTOCOLO_F.md` y `MATRIZ_CANONICA_SERIE_S.md` | `2.B` (L69–75), `2.D.2` (L112–114) y fila `S8` (L41) | Abreviaba la preparación de `S8` mediante la expresión compacta `arr = None; del mm; del ciclo`, sin desglosar por separado los contenedores externos frente al contenedor cíclico deliberado. | Se formaliza el grafo de `S8` en **tres niveles explícitos** (referencias locales, contenedores externos que deben quedar libres de `m3`, y contenedor cíclico deliberado), prohibiendo afirmar que `del nombre_local` destruye el contenedor cíclico y exigiendo `UNKNOWN` si no puede acreditarse la liberación de algún contenedor externo (Sección 3 y `GRAFO_REFERENCIAS_CONTROL_S8.md`). |
| `15_corrigendum_tecnico_F/SECUENCIA_SEGURA_S8.md` | Preámbulo de secuencia (L16) y `Paso 1` (`F4_NATURAL_RELEASE`, L18–31) | Mencionaba `arr = None; del mm; del ciclo` como antecedente directo de `F4` sin detallar todas las categorías de contenedores externos que deben carecer de aristas hacia `m3` antes de atribuir la retención al ciclo. | Sin alterar el orden obligatorio de los `Pasos 1..7` (`F4` -> `F5` -> sellado -> limpieza parcial -> salida natural -> limpieza diferida -> bloqueo `UNKNOWN`), se incorpora la condición previa de ausencia acreditada de retención en contenedores externos antes de atribuir la persistencia de `m3` al ciclo deliberado (Sección 3 y `GRAFO_REFERENCIAS_CONTROL_S8.md`). |

---

## 2. Precisión 1 — Atribución fiable de descriptores en `H5` y separación de procesos

### 2.1. Separación entre proceso objetivo y proceso supervisor observador (diseño preferido)

1. **Roles estrictamente separados:**
   - **Proceso objetivo (`pid_objetivo`):** es el proceso aislado que, únicamente si en el futuro CRIS autorizase la ejecución, contendría los objetos `numpy.memmap` y ejecutaría las transiciones del caso de la Serie S.
   - **Proceso supervisor externo (`pid_supervisor != pid_objetivo`):** es el observador externo encargado de inspeccionar `/proc/<pid_objetivo>/fd` y `/proc/<pid_objetivo>/fdinfo` (así como `/proc/<pid_objetivo>/maps` en los puntos de observación sincronizados).
2. **Aislamiento de las tablas de descriptores del kernel:**
   - Todo descriptor utilizado por el supervisor para abrir o recorrer `/proc/<pid_objetivo>/fd` (incluido el descriptor temporal de directorio empleado durante la enumeración y cualquier descriptor usado para leer `fdinfo` o escribir artefactos) reside en la tabla `/proc/<pid_supervisor>/fd` del **supervisor**, **no** en `/proc/<pid_objetivo>/fd`.
   - En consecuencia, el descriptor temporal de enumeración del supervisor **no forma parte jamás del inventario de descriptores del proceso objetivo** ni contamina la medición de `H5`.
3. **Prohibiciones expresas de atribución y simulación:**
   - Nunca atribuir al `memmap` ningún descriptor abierto por el supervisor para inspeccionarlo.
   - No utilizar `os.dup()` como supuesto descriptor conservado por el `memmap`.
   - No mantener ningún descriptor auxiliar abierto dentro del proceso objetivo para simular la persistencia de un descriptor perteneciente al sujeto observado.

### 2.2. Definición observacional de `H5` y campos obligatorios de registro

`H5` se define estrictamente como el **inventario observado de los descriptores realmente abiertos en el proceso objetivo (`pid_objetivo`) durante cada instante de medición**. Para cada instantánea y para cada entrada detectada en `/proc/<pid_objetivo>/fd`, cuando el sistema permita obtenerlos, el registro debe consignar:

1. **PID objetivo (`target_pid`):** identificador numérico exacto del proceso objetivo inspeccionado.
2. **Momento o fase de observación:** `phase_id` canónico (`F0_PRE`..`F5_DISK_INTEGRITY`), número de secuencia monotónico y marca temporal monotónica.
3. **Número de descriptor (`fd_num`):** entero `n` de la entrada `/proc/<pid_objetivo>/fd/<n>`.
4. **Destino simbólico observado:** cadena devuelta al resolver el enlace `/proc/<pid_objetivo>/fd/<n>`, cuando sea legible.
5. **Identidad del archivo mediante `stat`/`fstat`:** tipo de archivo y metadatos de identidad obtenidos sobre `/proc/<pid_objetivo>/fd/<n>`, cuando sea posible.
6. **Dispositivo e inode:** par `(st_dev, st_ino)` desglosado en `(dev_major, dev_minor, st_ino)`.
7. **Resultado de lectura de `fdinfo`:** contenido relevante de `/proc/<pid_objetivo>/fdinfo/<n>` (`flags`, modo de acceso, `pos`, `mnt_id`), cuando esté disponible.
8. **Estado individual de cada observación de descriptor:** clasificado explícitamente en una de las cuatro categorías siguientes:
   - `LEGIBLE`: tanto la identidad como los metadatos requeridos pudieron leerse sin error;
   - `DESAPARECIDO_EN_CARRERA`: la entrada `<n>` apareció al enumerar `/proc/<pid_objetivo>/fd`, pero desapareció (`ENOENT`) antes de completar la lectura de destino, `stat` o `fdinfo`;
   - `PERMISO_DENEGADO`: el kernel rechazó la lectura (`EACCES` o `EPERM`);
   - `OTRO_ERROR`: cualquier otro fallo del sistema operativo (registrando su código `errno` primitivo).

**Límite epistemológico obligatorio:** no se afirmará jamás que un descriptor pertenece a una instancia `numpy.memmap` concreta por el mero hecho de coincidir su ruta o su par `(st_dev, st_ino)`. La coincidencia de identidad constituye **evidencia de relación con el mismo archivo subyacente**, pero **no prueba suficiente por sí sola de propiedad o retención por un objeto Python determinado**.

### 2.3. Línea base previa, comparación temporal y límites de atribución

1. **Línea base en `F0_PRE`:** antes de crear o abrir cualquiera de los recursos `m0..m3` en el proceso objetivo, el supervisor registra el inventario completo de descriptores abiertos de `pid_objetivo` como línea base inicial, seguido de las observaciones en `F1_OPEN_ALIVE`..`F5_DISK_INTEGRITY`.
2. **Alcance real de la comparación antes/después:** contrastar una fase posterior frente a `F0_PRE` ayuda a detectar descriptores nuevos o desaparecidos, pero **no demuestra por sí sola la propiedad** de un descriptor, dado que en un proceso pueden ocurrir aperturas ajenas (bibliotecas, runtime), cierres intermedios y **reutilización inmediata de números enteros de descriptor** por el kernel.
3. **Reglas obligatorias de clasificación y prudencia:**
   - No clasificar automáticamente todo descriptor nuevo respecto de `F0_PRE` como perteneciente al `memmap`.
   - No clasificar automáticamente todo descriptor con `(st_dev, st_ino)` coincidente como perteneciente al `memmap`.
   - Si la atribución de un descriptor observado no puede establecerse con certeza dentro del contorno controlado, su atribución debe reportarse expresamente como **`NO_ATRIBUIBLE`** o **`UNKNOWN`**.
   - Si un descriptor desaparece entre la enumeración del directorio y su inspección individual (`DESAPARECIDO_EN_CARRERA`), se registra obligatoriamente la carrera y **nunca se convierte esa desaparición en evidencia de liberación del mapping (`H4`)**.
   - Si el supervisor no puede leer `/proc/<pid_objetivo>/fd` o no puede leer `fdinfo` cuando resulta exigible (`Decisión D4`), **queda prohibido afirmar ausencia de descriptores**: el estado de `H5` es **`UNKNOWN`**.

### 2.4. Conservación íntegra de la independencia entre `H4` y `H5`

Se mantienen sin alteración las seis reglas estructurales siguientes (desarrolladas con su tabla completa de combinaciones en `MATRIZ_OBSERVABILIDAD_H5.md`):
1. `H4` observa exclusivamente la persistencia o desaparición del VMA en `/proc/<pid_objetivo>/maps`.
2. `H5` observa exclusivamente los descriptores abiertos en `/proc/<pid_objetivo>/fd`.
3. **Mapping activo (`H4` presente) con cero descriptores observados (`H5` vacío)** es una combinación físicamente válida y esperada cuando el descriptor original de apertura ya fue cerrado.
4. **Descriptor ausente no implica mapping ausente.**
5. **Descriptor presente no demuestra por sí solo que el `memmap` conserve una referencia Python viva.**
6. **`H4` y `H5` mantienen resultados independientes** (`PASS`, `FAIL`, `UNKNOWN`, `NOT_EXECUTED`).

---

## 3. Precisión 2 — Grafo inequívoco de referencias del control negativo `S8`

### 3.1. Separación obligatoria en tres niveles estructurales

En el caso `S8` (y en toda lectura conjunta con `SECUENCIA_SEGURA_S8.md` y `MATRIZ_CANONICA_SERIE_S.md`), la representación del estado de memoria distingue tres niveles que no pueden confundirse:

1. **Nivel 1 — Referencias locales del caso:** identificadores léxicos del marco de ejecución del caso en el proceso objetivo (`arr`, el nombre local `mm`, el nombre local `ciclo` y cualquier variable local auxiliar).
2. **Nivel 2 — Contenedores y estructuras externas al ciclo deliberado:** estructuras capaces de retener directa o indirectamente referencias al objeto objetivo `m3` fuera del ciclo deliberado: (a) listas de trabajo, (b) diccionarios de trabajo o resultados (incluido el diccionario `mm` que alojaba `m0..m3`), (c) registros o snapshots de observación, (d) variables de instrumentación, (e) cierres o callbacks, y (f) estructuras auxiliares del supervisor si existieran.
3. **Nivel 3 — Contenedor cíclico deliberado (`S8`):** el único contenedor autorreferente construido expresamente como control negativo, que se apunta a sí mismo y mantiene una referencia fuerte al objeto objetivo `m3` (`arr`), sin apuntar a `m0`, `m1` ni `m2`.

### 3.2. Semántica exacta del grafo deliberado y de la limpieza de contenedores externos

1. **Efecto real de eliminar nombres locales (`Nivel 1`):** desvincular el nombre local del contenedor cíclico (`del nombre_local` o reasignación a `None`) **NO destruye el contenedor cíclico**; únicamente retira la arista desde las variables locales del marco hacia dicho contenedor. El contenedor cíclico queda privado de raíz local ordinaria, pero continúa reteniéndose a sí mismo (`ob_refcnt >= 1`) y, con ello, conserva viva su arista hacia `m3` mientras `gc.disable()` permanece activo.
2. **Condición previa sobre contenedores externos (`Nivel 2`):** antes de atribuir al ciclo deliberado la retención observada de `m3` en `F4_NATURAL_RELEASE`, todas las estructuras externas del Nivel 2 deben haber dejado demostrablemente de contener referencias al objeto objetivo `m3` (y a `m0..m2`, cuya caída efectiva a cero corrobora el vaciado/liberación del diccionario `mm`). **Si no puede demostrarse que una estructura externa dejó de retener al objeto objetivo, el resultado de esa parte es obligatoriamente `UNKNOWN` (nunca `PASS`).**
3. **Distinción explícita de cuatro fenómenos distintos:**
   - **Liberación de nombres locales:** desaparición de los enlaces desde variables locales del marco hacia los objetos.
   - **Vaciado o liberación de contenedores externos:** eliminación verificada de referencias al objeto objetivo en listas de trabajo, diccionarios (`mm`, resultados), registros/snapshots, instrumentación, cierres/callbacks y estructuras auxiliares.
   - **Persistencia del ciclo deliberado:** supervivencia en memoria del contenedor autorreferente aislado y del objeto `m3` retenido por él bajo `gc.disable()`, demostrando únicamente retención por **ese ciclo concreto construido**, no detección exhaustiva de ciclos del heap.
   - **Liberación natural posterior de un ciclo cuando se elimina la última referencia controlada que lo sostiene:** en un régimen sin recolector cíclico, un subgrafo cíclico sólo se libera naturalmente por conteo de referencias si se rompe primero la autorreferencia cíclica interna mientras aún se posee una referencia controlada y acto seguido se elimina esa última referencia controlada (dejando `ob_refcnt == 0`); en `S8`, por diseño de control negativo y conforme a `Decisión D5`, **esa autorreferencia interna NO se rompe, NO se llama `gc.collect()` y NO se fuerza `_mmap.close()`**, por lo que `m3` permanece retenido durante `F4` y `F5` hasta la terminación natural del proceso hijo.
4. **Invariancia de `H1c`:** se conservan sin alteración conceptual `H1c-controlado` (evaluación acotada al grafo controlado del caso), `H1c-observado` (retención observada compatible con el ciclo deliberado de `S8`) y **`H1c-global = NO_OBSERVABLE`** (`S8` jamás puede producir `PASS` para ausencia global de ciclos en el heap).
