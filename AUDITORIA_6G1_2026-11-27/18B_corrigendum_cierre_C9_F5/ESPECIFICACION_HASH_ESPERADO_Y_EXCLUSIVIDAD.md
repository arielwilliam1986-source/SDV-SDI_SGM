# FASE 6G.1 — ESPECIFICACIÓN DE `SHA256_esperado_F2` Y DEL SUPUESTO DE EXCLUSIVIDAD / TOCTOU (`CORRECCIONES B Y C`)

- **Destinatario técnico:** CRIS (ChatGPT)
- **Naturaleza del documento:** `ESPECIFICACIÓN TÉCNICA DE INTEGRIDAD Y EXCLUSIVIDAD — SOLO DOCUMENTACIÓN — CERO EJECUCIÓN`
- **Estado actual de la Serie S y del runner:** `NOT_EXECUTED` / `NO AUTORIZADOS` (`PENDIENTE_REVISION_CRIS`)
- **Commit padre obligatorio:** `6d5c1b3f8c54cfc936948fab1295a6f6da907a19`

---

## 1. Especificación de integridad real en `F5` mediante `SHA256_esperado_F2` (`Corrección B`)

### 1.1. Límite epistemológico de la doble lectura aislada

En `F5_DISK_INTEGRITY`, leer dos veces seguidas un archivo y comprobar `SHA256_lectura_1 == SHA256_lectura_2` sólo demuestra **estabilidad interna entre ambas lecturas en `F5`**. Si un archivo nunca llegó a recibir en `F2` los bytes esperados, o sufrió truncamiento, relleno con ceros o corrupción silenciosa entre `F2` y `F5`, ambas lecturas de `F5` coincidirían entre sí sobre un contenido inválido. Por tanto, `F5` sólo acredita integridad real cuando contrasta ambas lecturas contra una **referencia independiente e inmutable `SHA256_esperado_F2[k]`** fijada en `F2` tras completar `flush`.

### 1.2. Definición exacta de `SHA256_esperado_F2[k]` y preservación estricta de `/proc/<pid_objetivo>/fd`

Para cada ranura `m_k` (`k ∈ {0, 1, 2, 3}`), `SHA256_esperado_F2[k]` queda gobernado por las seis reglas siguientes:

1. **Cobertura byte a byte completa del archivo `.npy`:**
   - `SHA256_esperado_F2[k]` corresponde exactamente a **todos los bytes del archivo `.npy` completo en disco**, es decir, la concatenación exacta de:
     * el **encabezado `.npy` íntegro** (`\x93NUMPY`, bytes de versión, longitud `HEADER_LEN`, diccionario literal de cabecera `{'descr': ..., 'fortran_order': False, 'shape': (64, 64), }` y relleno de alineación hasta el `offset` de datos escrito por `numpy.lib.format.open_memmap` en `NumPy 1.26.4`); y
     * el **cuerpo íntegro de datos** (`64 * 64 * 4 = 16384` bytes contiguos en orden C `float32`) producidos por la función determinista pura `patron_determinista(case_id, slot=k)` escrita sobre `m_k` en `F1` y vaciada mediante `arr.flush()` en `F2`.
2. **Qué proceso lo calcula y por qué NO contamina `/proc/<pid_objetivo>/fd` ni contradice la ventana crítica `H4`/`H5`:**
   - Durante toda la ventana crítica `H4`/`H5` (`F0_PRE` a `F4_NATURAL_RELEASE` inclusive), el **proceso objetivo (`pid_objetivo`) tiene terminantemente prohibido abrir archivos para leer o calcular hashes** (no ejecuta `open()` tras `F1_OPEN_ALIVE`).
   - El cálculo, verificación post-`flush` y registro de `SHA256_esperado_F2[k]` los realiza **exclusivamente el proceso supervisor externo (`pid_supervisor != pid_objetivo`)** durante la **barrera quiescente de `F2_POST_FLUSH_ARR_ALIVE`**, inmediatamente después de que `pid_objetivo` completó `for arr in mm.values(): arr.flush()`, preparó el grafo de referencias de `F2` y quedó detenido leyendo `canal_sup_a_obj`:
     * **Paso `F2-A` (inspección `H4`/`H5` limpia de `F2`):** primero, el supervisor completa sus lecturas externas de `/proc/<pid_objetivo>/maps` y `/proc/<pid_objetivo>/fd` + `fdinfo` con `pid_objetivo` inmóvil.
     * **Paso `F2-B` (derivación determinista independiente en memoria del supervisor, cero descriptores):** dentro del propio espacio de memoria de `pid_supervisor` (usando el mismo intérprete Python y `NumPy 1.26.4` del entorno, sobre un búfer en RAM `io.BytesIO` sin `memmap` y sin abrir ningún archivo en disco), el supervisor construye el `ndarray` determinista puro de `(case_id, slot=k)` (`shape=(64, 64)`, `dtype=np.float32`, orden C) y lo serializa con el escritor canónico `.npy` (`numpy.lib.format.write_array(..., version=None, allow_pickle=False)`), obteniendo de forma **totalmente independiente del archivo en disco** el tamaño exacto esperado `expected_size_bytes[k]` y el resumen criptográfico `sha256_derivado_determinista_F2[k]`.
     * **Paso `F2-C` (comprobación cruzada post-`flush` de solo lectura en `pid_supervisor`):** aún dentro de la barrera quiescente de `F2`, `pid_supervisor` abre `ruta_m_k` en modo estrictamente de solo lectura sin seguir enlaces (`O_RDONLY | O_NOFOLLOW | O_CLOEXEC`), comprueba por `fstat` coincidencia exacta con `(inode_key[k], st_size == expected_size_bytes[k], st_uid == os.getuid(), S_ISREG)`, calcula sobre todos los bytes vaciados `sha256_vaciado_disco_F2[k]` y **cierra de inmediato ese descriptor local en `pid_supervisor`** antes de enviar `CONTINUAR_FASE` hacia `F3`. Dado que `pid_supervisor` posee su propia tabla `/proc/<pid_supervisor>/fd` separada del espacio del hijo, **ningún descriptor aparece jamás en `/proc/<pid_objetivo>/fd`** ni altera `H4`/`H5`.
3. **Condición de fijación en `F2` e inmutabilidad previa a `F3`/`F4`:**
   - Si en `F2` la lectura es completa y se cumple `sha256_derivado_determinista_F2[k] == sha256_vaciado_disco_F2[k]`, ese valor único de 64 caracteres hexadecimales queda registrado como primitivo inmutable **`SHA256_esperado_F2[k]`** en la memoria del supervisor **antes de iniciar `F3_RETENTION_CHECK` y `F4_NATURAL_RELEASE`** (y queda sellado después en `"registro_H1_H5.json"`).
   - Si ambos valores difieren con lectura completa en `F2`, el caso se clasifica de inmediato como **`FAIL` determinista en `F2`** y se aborta sin limpieza.
   - **Prohibición de sustitución retroactiva:** queda estrictamente prohibido sustituir `SHA256_esperado_F2[k]` por cualquier hash calculado en `F3`, en `F4`, en `F5` o después de la liberación del mapeo.
4. **Asociación unívoca por recurso:**
   - Cada `SHA256_esperado_F2[k]` queda ligado de manera biunívoca e inseparable al registro inmutable `(run_id, case_id, slot_id="m" + str(k), inode_key[k]=(dev_major, dev_minor, st_ino), expected_size_bytes[k])`. Un mismo hash sobre un inodo distinto o tamaño distinto jamás satisface `F5`.
5. **Invariancia del archivo `.npy` en `S7b`:**
   - En `S7b`, la asignación en `F2` de un `PyArray_Descr` con `metadata={'pin': slice_m2}` sobre `arr.dtype` (`m3.dtype`) sustituye únicamente el puntero al descriptor en memoria del objeto Python `ndarray`/`memmap`; **no reescribe el encabezado `.npy` en disco** (escrito una sola vez en `F1` por `open_memmap`) ni modifica los bytes de datos vaciados por `arr.flush()`. Por consiguiente, `SHA256_esperado_F2[3]` sigue correspondiendo exactamente al archivo `.npy` en disco durante todo el ciclo `F2..F5`.
6. **Ausencia de fuente independiente reproducible -> `UNKNOWN` y bloqueo de borrado:**
   - Si por cualquier circunstancia no pudiera definirse o ejecutarse de manera independiente, completa y reproducible el cálculo de `SHA256_esperado_F2[k]` en `F2`, **queda prohibido afirmar que `F5` demuestra integridad**: la dimensión de integridad del recurso se clasifica obligatoriamente como **`UNKNOWN`** y se **bloquea incondicionalmente el borrado** de `m_k`.

### 1.3. Regla de decisión en `F5_DISK_INTEGRITY` (`C8`)

En `F5_DISK_INTEGRITY` (cerrada ya la ventana `H4`/`H5` tras `SELLADO_OK`), el proceso objetivo realiza dos lecturas secuenciales ordinarias completas sin `mmap` sobre cada archivo existente, obteniendo `SHA256_lectura_1[k]` y `SHA256_lectura_2[k]`, y el supervisor evalúa en el Paso 5 de la Etapa 1:

`SHA256_lectura_1[k] == SHA256_lectura_2[k] == SHA256_esperado_F2[k]`

| Resultado observado sobre la ranura `m_k` en `F5` | Clasificación normativa de `F5` / `C8(m_k)` | Efecto sobre limpieza |
|---|---|---|
| Identidad `lstat` intacta (`S_ISREG`, `not S_ISLNK`, `st_uid == getuid()`, `inode_key[k]`, `st_size == expected_size_bytes[k]`), lecturas 1 y 2 completas (`bytes == expected_size_bytes[k]`) y **`SHA256_lectura_1[k] == SHA256_lectura_2[k] == SHA256_esperado_F2[k]`** | **`PASS` (`C8 = CUMPLIDA`)** | `m_k` puede pasar a `"mascara_candidata"` sólo si además cumple `C1–C7` sin `UNKNOWN`. |
| Lecturas 1 y 2 completas sin error de E/S y `SHA256_esperado_F2[k]` válido, pero **cualquiera de los tres hashes difiere** (p. ej. `lectura_1 == lectura_2 != esperado_F2` o `lectura_1 != lectura_2` con ambos conteos de bytes completos) | **`FAIL` determinista (`C8 = NO_CUMPLIDA`)** | **`m_k` excluida de `"mascara_candidata"` y prohibido `unlink`** (conservación forense obligatoria). |
| Lectura 1 o 2 incompleta (`EOF` prematuro o conteo de bytes distinto por interrupción), `OSError`/`errno` de E/S, `SHA256_esperado_F2[k]` no disponible/`UNKNOWN`, o imposibilidad de determinar el estado | **`UNKNOWN` (`C7` y `C8` NO cumplidas)** | **Prohibido afirmar integridad; `m_k` excluida de `"mascara_candidata"` y prohibido `unlink`**. |

---

## 2. Supuesto normativo de exclusividad de recursos y ventana TOCTOU (`Corrección C`)

### 2.1. Carácter no atómico de `lstat` seguido de `unlink`

En POSIX, Linux y Android (Bionic), comprobar la identidad de una ruta mediante `os.lstat(ruta)` e invocar acto seguido `os.unlink(ruta)` **no constituye una operación atómica de comparación-y-borrado (*compare-and-unlink*)**:
- El kernel ejecuta dos resoluciones separadas sobre la entrada de directorio: una en `lstat` y otra en `unlink`.
- Entre el retorno de `lstat` al espacio de usuario y la adquisición del bloqueo de inodo del directorio por `unlink` en el VFS existe siempre una ventana temporal finita (*Time-Of-Check to Time-Of-Use*, TOCTOU). Si durante esa ventana otro agente con capacidad de escritura sobre el directorio renombrase o sustituyese la entrada `m_k.npy`, `unlink` desvincularía la nueva entrada sustituida.

### 2.2. Alcance real y límite estricto de los permisos `0700`

Crear el directorio raíz de la corrida y cada subdirectorio `dir_caso` con modo octal **`0700`** es una condición necesaria, pero **no suficiente por sí sola** para impedir interferencias concurrentes:
- **Lo que `0700` sí impide:** accesos o modificaciones provenientes de procesos no privilegiados pertenecientes a **otros `UID`s distintos**.
- **Lo que `0700` NO impide (advertencia expresa):** **el simple modo `0700` NO impide que otro proceso ejecutándose bajo el mismo `UID` efectivo (`os.getuid()`) abra, modifique, renombre, reemplace o elimine entradas dentro del directorio.** En particular, en Termux sobre Android todos los procesos lanzados dentro de la misma instalación de la aplicación Termux comparten el mismo `UID` de aplicación asignado por el sistema Android; por tanto, dos sesiones concurrentes de Termux o un proceso auxiliar del propio usuario tendrían plenos permisos DAC sobre cualquier directorio `0700` propio.

### 2.3. Los nueve requisitos conjuntos del supuesto de exclusividad en entorno controlado

En consecuencia, la secuencia de revalidación `lstat` inmediatamente previa a `unlink` sólo se considera técnicamente aceptable cuando el entorno controlado garantiza **conjuntamente los nueve requisitos siguientes**:

1. **Directorio raíz privado y modo `0700`:** creación nueva y exclusiva del directorio raíz de la corrida dentro de `"$TMPDIR"` (contenido canónicamente en el espacio privado de `"$PREFIX"` en Termux, fuera de `/sdcard` y `/storage`), con modo estricto `0700`, abortando sin borrar si el nombre ya existiese.
2. **Subdirectorio privado por caso y modo `0700`:** creación nueva y exclusiva de un subdirectorio `dir_caso` independiente para cada caso (`S1a`..`S8`) con modo estricto `0700`.
3. **Ejecución única por directorio:** una única instancia del supervisor opera sobre el directorio raíz de esa corrida y a lo sumo un único proceso objetivo opera secuencialmente sobre su `dir_caso` exclusivo (cero corridas paralelas compartiendo árbol).
4. **Un solo escritor autorizado por recurso:** para cada archivo `m_k.npy`, **únicamente `pid_objetivo`** está autorizado a crearlo y escribir en él durante `F1_OPEN_ALIVE` y a vaciar sus páginas con `flush()` en `F2_POST_FLUSH_ARR_ALIVE` (sin escrituras posteriores en `F3`–`F5`).
5. **Ausencia de procesos auxiliares mutadores durante `F0`–`F5`:** ningún proceso auxiliar, hilo secundario, tarea programada, limpiador de temporales ni sesión paralela del mismo `UID` puede reemplazar, renombrar, truncar o escribir archivos dentro del árbol de la corrida durante `F0_PRE`..`F5_DISK_INTEGRITY` (ni hasta finalizar la limpieza diferida post-`waitpid`).
6. **Prohibición absoluta de modificación de los `.npy` por el supervisor:** el supervisor tiene prohibido abrir los archivos `.npy` con permisos de escritura, truncarlos, renombrarlos o reemplazarlos en ningún momento (su acceso a `m_k.npy` se limita a `lstat` y a la lectura `O_RDONLY | O_NOFOLLOW` de verificación en `F2`, más el `unlink` diferido post-`waitpid` cuando proceda como en `m3` de `S8`).
7. **Rechazo absoluto de enlaces simbólicos:** no se admiten enlaces simbólicos (`S_ISLNK`) en ningún nivel de la ruta (`$PREFIX`, `$TMPDIR`, directorio raíz de la corrida, `dir_caso` ni entradas `m0..m3`).
8. **Verificación completa de propiedad, identidad e invariantes de tamaño:** comprobación estricta de `st_uid == os.getuid()`, tipo regular `S_ISREG` (o `S_ISDIR` para directorios), coincidencia exacta de `(dev_major, dev_minor, st_ino) == inode_key[k]`, `st_nlink == 1` en archivos regulares y `st_size == expected_size_bytes[k]`.
9. **Revalidación inmediata antes de cada `unlink` (y antes de cada `rmdir`):** justo antes de cada invocación individual a `os.unlink` (Paso 12 en el proceso objetivo para `m_k ∈ mascara_autorizada_objetivo`, o limpieza diferida post-`waitpid` en el supervisor para `m3` de `S8`), se ejecuta sin operaciones intermedias una nueva comprobación `lstat` del directorio `dir_caso` (confirmando su `dir_inode_key`, `S_ISDIR`, `not S_ISLNK`, `st_uid == os.getuid()` y que el conjunto de entradas de `dir_caso` contiene únicamente subconjunto de `{m0.npy, m1.npy, m2.npy, m3.npy}`) y `lstat` del archivo objetivo (confirmando `S_ISREG`, `not S_ISLNK`, `st_uid == os.getuid()`, `st_nlink == 1`, `inode_key[k]` y `expected_size_bytes[k]`).

### 2.4. Clasificación `UNKNOWN` y prohibición de `unlink` si falla o no puede garantizarse la exclusividad

Si en cualquier punto antes o durante la corrida **no puede garantizarse la exclusividad del directorio y la ausencia de escritores o mutadores concurrentes del mismo `UID`** (por ejemplo: directorio ya existente al iniciar, aparición de entradas ajenas o temporales extraños en `dir_caso`, `st_nlink != 1`, cambio inesperado de `inode_key` del directorio o del archivo, presencia de enlace simbólico, o detección de procesos concurrentes operando sobre la misma ruta):
- la protección de identidad del recurso se clasifica obligatoriamente como **`UNKNOWN`** (o `FAIL` de integridad de entorno si se constata suplantación efectiva); y
- queda **terminantemente prohibido ejecutar `os.unlink` y `os.rmdir`**, conservándose intacto todo el árbol para inspección manual.

### 2.5. Compatibilidad con Android / Termux y no dependencia de extensiones exclusivas de Linux

Para respetar la `Decisión D3` (plataforma primaria Termux / Android con Bionic y filtros seccomp de aplicación Android), el diseño de exclusividad y verificación **no depende de llamadas exclusivas de kernels Linux recientes**:

| Mecanismo / primitiva del sistema | Estado en Android / Termux (Python 3 estándar sobre Bionic) | Uso permitido en esta especificación |
|---|---|---|
| `os.mkdir(path, 0o700)`, `os.lstat(path)`, `os.unlink(path)`, `os.rmdir(path)`, `os.scandir(path)` | **POSIX estándar — Plenamente disponible** en Android/Termux dentro de `"$TMPDIR"` bajo `"$PREFIX"`. | **Base normativa obligatoria** junto con los 9 requisitos de exclusividad (§2.3). |
| Descriptores de directorio POSIX.1-2008: `dir_fd = os.open(dir_caso, O_RDONLY | O_DIRECTORY | O_NOFOLLOW | O_CLOEXEC)` + `os.fstat(dir_fd)` + `os.stat(nombre, dir_fd=dir_fd, follow_symlinks=False)` + `os.unlink(nombre, dir_fd=dir_fd)` | **POSIX.1-2008 (`openat`/`newfstatat`/`unlinkat`) — Disponible en Android Bionic (API 21+) y Python 3.** | **Endurecimiento portable admisible** para fijar el inodo de `dir_caso` y eliminar carreras sobre directorios padres; **advertencia expresa:** incluso usando `dir_fd`, la pareja `fstatat` + `unlinkat` sobre el nombre final **sigue sin ser atómica** frente a un mutador concurrente del mismo `UID` dentro de `dir_caso`, por lo que **no sustituye** el supuesto de exclusividad (§2.3). *(Nota sobre ventana `H4`/`H5`: en `pid_objetivo` cualquier `dir_fd` temporal sólo podría abrirse en el Paso 12, una vez cerrada ya la ventana crítica `H4`/`H5`).* |
| `openat2(..., RESOLVE_NO_SYMLINKS | RESOLVE_BENEATH)`, `renameat2(..., RENAME_EXCHANGE)`, montajes privados `unshare(CLONE_NEWNS)` o atributos inmutables `chattr +i` / `ioctl(FS_IOC_SETFLAGS)` | **NO portables / bloqueados o ausentes en Android/Termux** (requieren `CAP_SYS_ADMIN`, kernels recientes o son filtrados por la política `seccomp` de procesos de aplicación Android). | **NO exigidos ni asumidos.** Queda prohibido diseñar el protocolo dependiendo de estas extensiones o presuponiendo que estarán disponibles en Termux/Android. |
