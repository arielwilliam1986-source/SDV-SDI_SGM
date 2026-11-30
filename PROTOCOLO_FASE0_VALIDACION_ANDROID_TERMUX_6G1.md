# PROTOCOLO DOCUMENTAL DE FASE 0 — VALIDACIÓN TÉCNICA ANDROID 16 / HYPEROS / TERMUX (`6G.1`)

- **Proyecto:** `SDV-SDI_SGM`
- **Rama de preparación:** `arena/745dadaf-sdv-sdi-sgm`
- **Commit base normativo:** `a2542d4f4466d66342d1ca13964365c12e7717bf` (`ESPECIFICACION_CONSOLIDADA_FINAL_6G1.md`)
- **Estado actual de ejecución de todas las sondas:** **`NOT_EXECUTED`** *(preparación documental y de herramientas únicamente; ninguna sonda ha sido ejecutada).*

---

## 1. Objetivos y alcance

### 1.1 Objetivo
Disponer de un protocolo técnico auditable y de un arnés de sondas pequeñas, independientes y no destructivas (`herramientas/fase0_termux_6g1/`) para validar empíricamente en el entorno real de trabajo (**Android 16 / HyperOS + Termux `aarch64`**) las tres incógnitas de plataforma que gobiernan el paso a la Fase 1 de la Etapa `6G.1` (`ESPECIFICACION_CONSOLIDADA_FINAL_6G1.md §7.1–§7.2`):

1. **`PC-01` — `renameat2(..., RENAME_NOREPLACE)`:** disponibilidad del símbolo/syscall en Bionic ARM64, publicación atómica cuando el destino no existe, rechazo `EEXIST` cuando el destino existe, ausencia total de sobrescritura, adjunción entre dos `dir_fd` y diferencias entre almacenamiento privado de Termux y almacenamiento compartido `/storage/emulated/0/` (sin fallback silencioso a `os.rename()`).
2. **`PC-02` — Lectura controlada de audio WAV / FLAC (`B1` vs `B2`):** evaluación comparativa e imparcial —usando únicamente micro-señales matemáticas sintéticas— entre **`B1` (`PreadVirtualIO` sobre `SF_VIRTUAL_IO` + `os.pread`)** y **`B2` (`ReopenVerifiedFD` sobre `os.open` independiente + verificación `fstat` + `sf_open_fd(..., closefd=False)`)**, sin declarar de antemano válida ninguna de las dos alternativas en Termux.
3. **`PC-03` — Observabilidad real de recursos en `/proc`:** capacidad efectiva de enumerar, leer y correlacionar por `(st_dev, st_ino)` y modo de apertura `/proc/self/fd`, `/proc/self/fdinfo/<fd>` y `/proc/self/maps` en ambos dominios de almacenamiento, exigiendo **control positivo previo** antes de admitir la ausencia de entradas como evidencia de cierre.

### 1.2 Exclusiones expresas de alcance
- **`PC-04` queda expresamente fuera de alcance / diferida:** no se prepara ni ejecuta ninguna modificación sobre `MQR`, ni se afirma equivalencia bit a bit ni perceptual respecto a `numpy.memmap`.
- No se modifica ningún motor ni módulo existente (`Hardened`, `EVO`, `MQR`, `LS`, `W6F`, `A6G`, `A6F`), ni fórmulas SDV/SDI, algoritmos DSP o máscaras.
- No se utilizan canciones originales ni archivos reales del proyecto.
- No se instalan, actualizan ni eliminan paquetes en Termux ni se altera la configuración de Android.

---

## 2. Entorno objetivo y dependencias

| Componente | Especificación objetivo a registrar | Observación técnica relevante en Android 16 / HyperOS |
|---|---|---|
| Sistema operativo | Android 16 / Xiaomi HyperOS (kernel Linux `aarch64`) | Filtro `seccomp` de proceso de aplicación Android y políticas SELinux `untrusted_app` |
| Entorno de usuario | Termux (`com.termux`, arquitectura `aarch64` / `arm64`) | `libc.so` Bionic; rutas privadas bajo `$PREFIX` y `$HOME` |
| Almacenamiento privado | Directorio dedicado bajo `$HOME/...` (`/data/data/com.termux/files/home/...`) | Sistema de archivos nativo (`f2fs`/`ext4`), UID propio del usuario Termux y permisos POSIX reales (`0o700`/`0o600`) |
| Almacenamiento compartido | Directorio dedicado bajo `/storage/emulated/0/...` | Capa FUSE / `MediaProvider`: suele fijar `gid` compartido, bits `S_IWGRP` (`mode & 0o022 != 0`), posible traducción de `st_dev` respecto al FS inferior en `mmap` y soporte propio de `RENAME_NOREPLACE` |
| Python y bibliotecas | `python3` de Termux + `numpy` + `soundfile` (`libsndfile` + `cffi`) | `PC-01` y `PC-03` usan exclusivamente biblioteca estándar; `PC-02` importa `numpy` y `soundfile` sólo cuando se autoriza su ejecución |

> **Regla de no extrapolación:** un resultado `PASS` obtenido en almacenamiento privado de Termux **no acredita** el comportamiento sobre `/storage/emulated/0/`, ni viceversa. Ambos dominios se registran por separado en el JSON de cada sonda.

---

## 3. Preparación previa (para la futura sesión autorizada en Termux)

Antes de ejecutar cualquier sonda, el usuario deberá realizar únicamente estas comprobaciones pasivas en su terminal Termux:

1. **Verificar estado limpio del repositorio y commit esperado** (sin tocar motores ni datos):
   ```sh
   git branch --show-current
   git rev-parse HEAD
   git status -s
   ```
2. **Crear manualmente carpetas vacías y aisladas fuera del repositorio y fuera de carpetas personales** (`Music`, `DCIM`, `Download`, `Documents`, etc.):
   ```sh
   mkdir -p "$HOME/fase0_validacion_6g1/privado"
   mkdir -p "$HOME/fase0_validacion_6g1/evidencias"
   ```
   Si y sólo si Termux ya dispone de acceso concedido a almacenamiento compartido (`/storage/emulated/0` accesible sin modificar permisos del sistema):
   ```sh
   mkdir -p "/storage/emulated/0/fase0_validacion_6g1/compartido"
   ```
   *(Si `/storage/emulated/0` no está accesible en esa sesión, omitir `--dir-compartido`: la ubicación quedará registrada honestamente como `NOT_EXECUTED`, nunca como `PASS`.)*
3. **Inspeccionar primero el modo `--plan` (`NOT_EXECUTED`)** de cada herramienta para confirmar de antemano qué operaciones realizaría sin tocar disco ni `/proc`.

---

## 4. Ubicaciones de prueba permitidas y rutas bloqueadas por código

Todas las sondas incorporan `_validate_isolated_target_dir()`, que **aborta antes de crear cualquier archivo o directorio** si la ruta suministrada incumple cualquiera de estas reglas:

| Categoría | Política aplicada en código |
|---|---|
| Árbol del repositorio (`SDV-SDI_SGM`, `.git`, `Proyecto SDV-SDI_SGM`, `ETAPA_6G1_CORRECCION_LECTURA_SEGURA`) | **PROHIBIDO** (bloqueo duro por `realpath`) |
| Raíces directas (`/`, `$HOME`, `$PREFIX`, `/sdcard`, `/storage`, `/storage/emulated`, `/storage/emulated/0`) | **PROHIBIDO** (exige subcarpeta dedicada creada previamente) |
| Carpetas personales o de medios (`DCIM`, `Music`, `Download`, `Downloads`, `Documents`, `Pictures`, `Movies`, `WhatsApp`, `Telegram`) | **PROHIBIDO** (bloqueo duro por segmento de ruta) |
| Enlaces simbólicos o rutas relativas ambiguas | **PROHIBIDO** (`os.path.isabs` obligatorio + `os.lstat` rechaza `S_ISLNK`) |
| Subcarpetas vacías dedicadas (ej. `$HOME/fase0_validacion_6g1/privado` y `/storage/emulated/0/fase0_validacion_6g1/compartido`) | **PERMITIDO** (únicas ubicaciones válidas de prueba) |

---

## 5. Procedimiento detallado paso a paso (futura ejecución autorizada)

> **Requisito de acción explícita:** ninguna herramienta ejecuta sondas al importarse ni al invocarse sin bandera explícita. El modo por defecto es siempre `--plan` (`status = "NOT_EXECUTED"`).

### Paso 0 — Inventario pasivo de plataforma y versiones (sin ejecutar sondas)
1. Inspección previa del plan:
   ```sh
   python3 herramientas/fase0_termux_6g1/inventario_entorno_fase0.py --plan
   ```
2. Recolección pasiva de versiones:
   ```sh
   python3 herramientas/fase0_termux_6g1/inventario_entorno_fase0.py \
     --recolectar-inventario \
     > "$HOME/fase0_validacion_6g1/evidencias/00_inventario_entorno.json"
   ```

### Paso 1 — Sonda `PC-01`: `renameat2(RENAME_NOREPLACE)`
1. Inspección previa del plan (`NOT_EXECUTED`):
   ```sh
   python3 herramientas/fase0_termux_6g1/sonda_pc01_renameat2.py --plan
   ```
2. Ejecución autorizada (con privada y, si procede, compartida):
   ```sh
   python3 herramientas/fase0_termux_6g1/sonda_pc01_renameat2.py \
     --ejecutar-sonda-fase0 \
     --dir-privado "$HOME/fase0_validacion_6g1/privado" \
     --dir-compartido "/storage/emulated/0/fase0_validacion_6g1/compartido" \
     --json-out "$HOME/fase0_validacion_6g1/evidencias/01_pc01_renameat2.json"
   ```
   **Subpruebas ejecutadas por ubicación:**
   - `parent_fstat_observation`: registra `st_dev`, `st_ino`, `mode_oct`, `uid_matches_geteuid` y `group_or_other_writable` (`st_mode & 0o022`).
   - `publish_nonexistent_dest`: publica `prov_dir -> final_dir` con `RENAME_NOREPLACE` cuando `final_dir` no existe; comprueba desaparición de `prov_dir`, conservación de `(st_dev, st_ino)` tras el renombrado y `SHA-256` estable bajo lectura `pread` de `marcador.txt`.
   - `reject_existing_dest_no_overwrite`: intenta `rival_dir -> final_dir` cuando `final_dir` ya existe; exige retorno `-1` con `errno == EEXIST` y verifica que `final_dir/marcador.txt` conserva intactos su `(st_dev, st_ino)` y su `SHA-256` original.
   - `cross_dirfd_atomic_attach`: adjunta `stage_sub -> final_dir/sub_anclado` operando entre dos descriptores `dir_fd` abiertos (`fd_run` y `fd_final`).

### Paso 2 — Sonda `PC-02`: Lectura controlada WAV / FLAC (`B1` vs `B2`)
1. Inspección previa del plan (`NOT_EXECUTED`):
   ```sh
   python3 herramientas/fase0_termux_6g1/sonda_pc02_soundfile_io.py --plan
   ```
2. Ejecución autorizada:
   ```sh
   python3 herramientas/fase0_termux_6g1/sonda_pc02_soundfile_io.py \
     --ejecutar-sonda-fase0 \
     --dir-privado "$HOME/fase0_validacion_6g1/privado" \
     --dir-compartido "/storage/emulated/0/fase0_validacion_6g1/compartido" \
     --json-out "$HOME/fase0_validacion_6g1/evidencias/02_pc02_soundfile_io.json"
   ```
   **Subpruebas ejecutadas por contenedor (`WAV` `FLOAT` y `FLAC` `PCM_16`, `4096` frames estéreo sintéticos):**
   - Sello inicial `InputAnchorProbe` (`ObjectStamp6G1` de 7 campos incluyendo `st_ctime_ns` + `SHA-256` vía `os.pread`).
   - **Alternativa `B1` (`B1PreadVirtualReader` / `SF_VIRTUAL_IO`):** callbacks CFFI `get_filelen`, `seek`, `read`, `write`, `tell` blindados con `try ... except BaseException`; dos lectores simultáneos intercalando tramos sobre el mismo `fd_anchor` con `max_pread_slice` reducido (`512` y `1024` bytes) para ejercitar de forma determinista el bucle de reensamblado de lecturas parciales; verificación no destructiva de distinción entre EOF legítimo y lectura corta antes de `locked_size` (`declared_locked_size = st_size + 64` sin tocar el archivo físico -> captura limpia de `TRUNCATED_BEFORE_LOCKED_SIZE` sin cruzar la frontera CFFI); cierre único en 5 estados canónicos.
   - **Alternativa `B2` (`B2ReopenVerifiedReader` / `sf_open_fd`):** dos descriptores independientes `os.open(O_RDONLY|O_NONBLOCK|O_CLOEXEC)` verificados por `S_ISREG` y `(st_dev, st_ino)` contra `InputAnchorProbe` vivo, abiertos con `sf.SoundFile(fd_r, mode="r", closefd=False)`, lectura concurrente intercalada con `max_abs_diff == 0.0` frente a referencia y cierre de despacho único (`sf_obj.close()` una vez -> `os.close(fd_r)` una vez).
   - Re-verificación final del `InputAnchorProbe` (`Stamp_fin == Stamp_0` + coincidencia de ruta nominal) antes de cerrar `fd_anchor`.

### Paso 3 — Sonda `PC-03`: Observabilidad en `/proc/self/fd`, `/proc/self/fdinfo` y `/proc/self/maps`
1. Inspección previa del plan (`NOT_EXECUTED`):
   ```sh
   python3 herramientas/fase0_termux_6g1/sonda_pc03_proc_observabilidad.py --plan
   ```
2. Ejecución autorizada:
   ```sh
   python3 herramientas/fase0_termux_6g1/sonda_pc03_proc_observabilidad.py \
     --ejecutar-sonda-fase0 \
     --dir-privado "$HOME/fase0_validacion_6g1/privado" \
     --dir-compartido "/storage/emulated/0/fase0_validacion_6g1/compartido" \
     --json-out "$HOME/fase0_validacion_6g1/evidencias/03_pc03_proc_observabilidad.json"
   ```
   **Subpruebas ejecutadas por ubicación:**
   - **Etapa A (`stage_a_positive_control`):** mantiene simultáneamente abiertos `fd_run` (directorio `O_RDONLY`), `fd_rd` (archivo regular `O_RDONLY` + `mmap` de sólo lectura materializado en página) y `fd_wr` (archivo regular `O_WRONLY`), comprobando si `/proc/self/fd` ve los tres con `(st_dev, st_ino)` idéntico a `os.fstat()`, si `/proc/self/fdinfo` distingue `O_RDONLY` vs `O_WRONLY`, y si `/proc/self/maps` muestra el VMA con `(dev, ino)` idéntico a `fstat(fd_rd)` (detectando explícitamente el caso FUSE Android donde el nombre aparece pero `(dev, ino)` corresponde al FS inferior).
   - **Etapa B (`stage_b_post_close_gate`):** tras soltar únicamente la referencia Python del mapeo (`mm_obj = None`, sin `mmap.close()` manual ni `gc.collect()` conforme a `[CDC-6G.1 §3.1]`) y cerrar `fd_wr` y `fd_rd` dejando únicamente `fd_run` como `AUTHORIZED_ANCHOR`, verifica `0` `UNIDENTIFIED_FD`, `0` `OWNED_PENDING`, `0` `LIVE_RUN_VMA` y `fd_run` acreditado como `AUTHORIZED_ANCHOR` (`S_ISDIR` + `O_RDONLY`), aplicando la regla de que **si la Etapa A no fue `PASS`, la ausencia en Etapa B produce obligatoriamente `UNKNOWN`**.

---

## 6. Inventario exacto de archivos temporales que se crearían en una futura ejecución

Por cada ubicación suministrada (`privado` / `compartido`), cada sonda crea exclusivamente los siguientes objetos sintéticos bajo un subdirectorio único con marca UTC y PID:

| Sonda | Ruta relativa dentro de la carpeta dedicada | Tipo | Tamaño exacto / aproximado | Creación |
|---|---|---|---|---|
| `PC-01` | `pc01_run_<UTC>_<PID>/` | Directorio | metadatos | `mkdir(..., 0o700, dir_fd=fd_base)` |
| `PC-01` | `.../prov_dir/` → renombrado a `.../final_dir/` | Directorio | metadatos | `mkdir` + `renameat2(RENAME_NOREPLACE)` |
| `PC-01` | `.../final_dir/marcador.txt` | Archivo regular | `22` bytes (`PC01_ORIGINAL_PAYLOAD\n`) | `O_WRONLY\|O_CREAT\|O_EXCL\|O_NOFOLLOW` |
| `PC-01` | `.../rival_dir/` y `.../rival_dir/marcador.txt` | Dir + archivo | `28` bytes (`PC01_RIVAL_DO_NOT_OVERWRITE\n`) | `mkdir` + `O_CREAT\|O_EXCL` |
| `PC-01` | `.../stage_sub/` → renombrado a `.../final_dir/sub_anclado/` | Directorio | metadatos | `mkdir` + `renameat2` cruzado entre `dir_fd` |
| `PC-01` | `.../final_dir/sub_anclado/item.bin` | Archivo regular | `19` bytes | `O_CREAT\|O_EXCL` |
| `PC-02` | `pc02_run_<UTC>_<PID>/` | Directorio | metadatos | `mkdir(..., 0o700, dir_fd=fd_base)` |
| `PC-02` | `.../sintetico_pc02.wav` | WAV sintético (`FLOAT`, 4096 frames, 2 ch) | `~32.8 KiB` | `O_CREAT\|O_EXCL` + `SoundFile(closefd=False)` |
| `PC-02` | `.../sintetico_pc02.flac` | FLAC sintético (`PCM_16`, 4096 frames, 2 ch) | `~8–16 KiB` | `O_CREAT\|O_EXCL` + `SoundFile(closefd=False)` |
| `PC-03` | `pc03_run_<UTC>_<PID>/` | Directorio | metadatos | `mkdir(..., 0o700, dir_fd=fd_base)` |
| `PC-03` | `.../lectura_pc03_<PID>.bin` | Binario sintético (`0x5A`) | `8192` bytes (`8 KiB`) | `O_CREAT\|O_EXCL` |
| `PC-03` | `.../escritura_pc03_<PID>.bin` | Binario sintético (`0xA5`) | `4096` bytes (`4 KiB`) | `O_CREAT\|O_EXCL` |

Volumen total combinado por ubicación en caso de ejecutar las tres sondas: **`< 64 KiB`**.

---

## 7. Resultados esperados y puntos de atención en Android 16 / HyperOS

1. **En almacenamiento privado de Termux (`$HOME/...`):**
   - `PC-01`: se espera resolución directa de `libc.so:renameat2` en Bionic API $\ge 30$, publicación exitosa, rechazo `EEXIST` sin sobrescritura, conservación de inodo y `group_or_other_writable == False`.
   - `PC-02`: permite comprobar empíricamente si el paquete `soundfile` instalado en Termux expone `_ffi`/`_snd` compatibles con `SF_VIRTUAL_IO` (`B1`) y si `sf.SoundFile(fd_r, closefd=False)` (`B2`) mantiene cursores independientes exactos (`max_abs_diff == 0.0`) tanto en WAV como en FLAC.
   - `PC-03`: comprueba si SELinux `untrusted_app` en HyperOS/Android 16 permite enumerar `/proc/self/fd`, leer `flags:` en `/proc/self/fdinfo/<fd>` y correlacionar `(dev, ino)` en `/proc/self/maps`.
2. **En almacenamiento compartido de Android (`/storage/emulated/0/...`):**
   - `PC-01`: el demonio FUSE / `MediaProvider` puede rechazar `RENAME_NOREPLACE` con `EINVAL`/`ENOSYS`/`EPERM` (`FAIL`) o cambiar el número de inodo sintetizado tras un rename (`UNKNOWN`), y suele reportar `group_or_other_writable == True` (`0o770`) o `st_uid != geteuid()`, dato crucial para `crear_y_acreditar_dir_6g1`.
   - `PC-03`: en Android 16 con *FUSE passthrough*, `/proc/self/maps` puede mostrar el archivo respaldado por el sistema de archivos inferior (`f2fs`/`ext4`) con un par `(dev, ino)` distinto al `fstat()` de la capa FUSE; `sonda_pc03` detecta explícitamente esta condición (`fuse_dev_ino_mismatch_detected = true`) y clasifica la ubicación como **`UNKNOWN`**, impidiendo falsos `OBSERVED_CLEAN`.

---

## 8. Criterios formales `PASS` / `FAIL` / `UNKNOWN` / `NOT_EXECUTED`

> **Regla invariable:** está terminantemente prohibido convertir `UNKNOWN` o `NOT_EXECUTED` en `PASS`. Los errores de observación nunca se confunden con fallos funcionales demostrados ni con éxitos.

| Estado | Definición normativa | Ejemplos concretos por sonda |
|---|---|---|
| **`PASS`** | Ejecutada con evidencia positiva completa de todos los subcontratos en esa ubicación concreta | `PC-01`: publicación + `EEXIST` sin sobrescritura + conservación de inodo + adjunción entre `dir_fd`.<br>`PC-02` (`B1`/`B2`): `max_abs_diff == 0.0` en WAV y FLAC con cursores concurrentes, detección limpia de truncamiento (`B1`), cierres `CLOSED_CONFIRMED` y `InputAnchor` intacto.<br>`PC-03`: Etapa A positiva al 100 % por `(st_dev, st_ino)` + Etapa B con `0` pendientes y `0` no identificados. |
| **`FAIL`** | Ejecutada y demostrada una violación funcional o incompatibilidad directa del contrato | `PC-01`: `ENOSYS`/`EINVAL`/`EPERM`, `SIGSYS` (código de salida `159`), colisión que no devuelve `EEXIST` o alteración del destino.<br>`PC-02`: diferencia numérica `> 0.0`, corrupción de cursor compartido, fallo de `sf_open_virtual`/`sf_open_fd` o fallo de cierre.<br>`PC-03`: Etapa A positiva seguida en Etapa B de descriptores o VMAs propios aún abiertos tras el cierre. |
| **`UNKNOWN`** | Incapacidad de demostrar positivamente la conclusión por límite de observabilidad, discrepancia de inodos/FUSE, dependencia ausente o excepción ambiental | `PC-01`: cambio de `st_ino` tras rename en FUSE o error ambiental no concluyente.<br>`PC-02`: ausencia de `soundfile`/`numpy` o ausencia de handles privados `_ffi`/`_snd` para `B1`.<br>`PC-03`: `EACCES`/`EPERM` en `/proc/self/{fd,fdinfo,maps}`, entradas `UNIDENTIFIED_FD`, `MODE_UNKNOWN` en `fdinfo` o discrepancia `(dev, ino)` entre `fstat` FUSE y `/proc/self/maps` (Etapa A no demostrada). |
| **`NOT_EXECUTED`** | Sonda o ubicación no ejecutada (modo `--plan`, bandera de autorización omitida o ubicación no suministrada) | Estado actual de `PC-01`, `PC-02` y `PC-03` al cierre de esta preparación, o de `--dir-compartido` si se omite en una corrida. |

---

## 9. Política de limpieza segura y conservadora

1. **Conservación por defecto (`CONSERVED_FOR_AUDIT`):** ninguna sonda borra nada automáticamente al terminar; conserva el subdirectorio `pc0X_run_<UTC>_<PID>/` (< 64 KiB) para permitir inspección manual del usuario.
2. **Prohibición absoluta de limpieza destructiva o indiscriminada:** ninguna herramienta importa ni utiliza `shutil.rmtree`, comodines de shell ni `unlink` sobre rutas no verificadas.
3. **Limpieza opcional verificada por identidad (`--limpiar-propios-verificados`):** sólo si el usuario la solicita expresamente y la corrida resultó `PASS`, la sonda elimina en orden hojas $\to$ raíz únicamente los archivos regulares y subdirectorios vacíos creados en esa misma corrida cuyo `(st_dev, st_ino)` actual (`os.lstat(..., dir_fd=...)`) coincida exactamente con el `(st_dev, st_ino)` registrado al crearlos con `O_CREAT | O_EXCL`. Cualquier entrada ajena o discrepancia de inodo se omite (`SKIP_*_MISMATCH`) sin tocarla.

---

## 10. Condiciones de parada inmediata (`STOP`)

La futura ejecución de Fase 0 deberá **detenerse de inmediato** sin lanzar las sondas siguientes si ocurre cualquiera de las siguientes condiciones:

1. `git status -s` muestra cambios inesperados en el repositorio o el directorio de trabajo apunta dentro del árbol del proyecto o de carpetas personales.
2. Una sonda rechaza la ruta suministrada por guarda de seguridad (`Ruta rechazada por guarda de seguridad`).
3. Terminación anormal de un proceso Python por señal del kernel/sistema (p. ej. `SIGSYS` / código `159` por política `seccomp`, `SIGSEGV` / código `139` o `SIGBUS` / código `135` en `libsndfile`/CFFI).
4. En `PC-01`, un intento con `RENAME_NOREPLACE` devuelve éxito sobre un destino existente o altera el contenido de `final_dir/marcador.txt` (`FAIL` crítico de atomicidad).
5. Cualquier estado de cierre `CLOSE_ATTEMPTED_UNCONFIRMED` o error de E/S del dispositivo (`EIO`, `ENOSPC`, `EROFS`).

---

## 11. Evidencias obligatorias a conservar en el informe final de Fase 0

Cuando el usuario autorice y ejecute Fase 0, el informe de cierre deberá conservar íntegros:

1. `00_inventario_entorno.json` (versiones exactas de Python, kernel `uname`, `TERMUX_VERSION`, `numpy`, `soundfile`, `libsndfile` y `cffi`).
2. `01_pc01_renameat2.json` + código de retorno del proceso en terminal.
3. `02_pc02_soundfile_io.json` + código de retorno del proceso (con métricas separadas de `B1` y `B2` para `WAV` y `FLAC` en cada almacenamiento probado).
4. `03_pc03_proc_observabilidad.json` + código de retorno del proceso (con resultados separados de Etapa A de control positivo y Etapa B post-cierre).
5. Huella `SHA-256` de los cuatro archivos JSON de evidencia y el `HEAD` exacto del repositorio sobre el que se ejecutaron.
6. Tabla resumen de estados finales (`PASS` / `FAIL` / `UNKNOWN` / `NOT_EXECUTED`) por sonda y por tipo de almacenamiento (`termux_privado` vs `android_compartido`), lista para decisión expresa de arquitectura (incluyendo adjudicación humana entre `B1` y `B2`).
