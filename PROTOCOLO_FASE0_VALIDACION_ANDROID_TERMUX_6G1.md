# PROTOCOLO DOCUMENTAL DE FASE 0 — VALIDACIÓN TÉCNICA ANDROID 16 / HYPEROS / TERMUX (`6G.1`)

- **Proyecto:** `SDV-SDI_SGM`
- **Rama de preparación:** `arena/745dadaf-sdv-sdi-sgm`
- **Commit base normativo de especificación:** `a2542d4f4466d66342d1ca13964365c12e7717bf` (`ESPECIFICACION_CONSOLIDADA_FINAL_6G1.md`)
- **Estado actual de ejecución de todas las sondas e inventario:** **`NOT_EXECUTED`** *(preparación documental y de herramientas únicamente; ninguna sonda ni el inventario han sido ejecutados).*

---

## 1. Objetivos y alcance

### 1.1 Objetivo
Disponer de un protocolo técnico auditable y de un arnés de sondas pequeñas, independientes y sin operaciones destructivas (`herramientas/fase0_termux_6g1/`) para validar empíricamente en el entorno real de trabajo (**Android 16 / HyperOS + Termux `aarch64`**) las tres incógnitas de plataforma que gobiernan el paso a la Fase 1 de la Etapa `6G.1` (`ESPECIFICACION_CONSOLIDADA_FINAL_6G1.md §7.1–§7.2`):

1. **`PC-01` — `renameat2(..., RENAME_NOREPLACE)`:** disponibilidad del símbolo/syscall en Bionic ARM64, publicación atómica cuando el destino no existe, rechazo `EEXIST` cuando el destino existe, ausencia total de sobrescritura, adjunción entre dos `dir_fd` y diferencias entre almacenamiento privado de Termux y almacenamiento compartido `/storage/emulated/0/` (sin fallback silencioso a `os.rename()`).
2. **`PC-02` — Lectura controlada e independiente de audio WAV / FLAC (`B1` vs `B2`):** evaluación metodológicamente independiente —usando únicamente micro-señales matemáticas sintéticas y una referencia PCM independiente de ambas alternativas— de **`B1` (`PreadVirtualIO` sobre `SF_VIRTUAL_IO` + `os.pread`)** y **`B2` (`ReopenVerifiedFD` sobre `os.open` independiente + verificación `fstat` + `sf_open_fd(..., closefd=False)`)**, sin declarar ganador por anticipado.
3. **`PC-03` — Observabilidad real de recursos en `/proc`:** capacidad efectiva de enumerar, leer y correlacionar por `(st_dev, st_ino)` y modo de apertura `/proc/self/fd`, `/proc/self/fdinfo/<fd>` y `/proc/self/maps` en ambos dominios de almacenamiento, exigiendo **control positivo previo** antes de admitir la ausencia de entradas como evidencia de cierre.

### 1.2 Exclusiones expresas de alcance
- **`PC-04` queda expresamente fuera de alcance / diferida:** no se prepara ni ejecuta ninguna modificación sobre `MQR`, ni se afirma equivalencia bit a bit ni perceptual respecto a `numpy.memmap`.
- No se modifica ningún motor ni módulo existente (`Hardened`, `EVO`, `MQR`, `LS`, `W6F`, `A6G`, `A6F`), ni fórmulas SDV/SDI, algoritmos DSP o máscaras.
- No se implementa infraestructura compartida de producción ni el futuro mecanismo de limpieza de temporales del procesamiento real.
- No se utilizan canciones originales ni archivos reales del proyecto.
- No se instalan, actualizan ni eliminan paquetes en Termux ni se altera la configuración de Android.

---

## 2. Entorno objetivo y consulta ligera de dependencias

| Componente | Especificación objetivo a registrar | Observación técnica relevante en Android 16 / HyperOS |
|---|---|---|
| Sistema operativo | Android 16 / Xiaomi HyperOS (kernel Linux `aarch64`) | Filtro `seccomp` de proceso de aplicación Android y políticas SELinux `untrusted_app` |
| Entorno de usuario | Termux (`com.termux`, arquitectura `aarch64` / `arm64`) | `libc.so` Bionic; rutas privadas bajo `$PREFIX` y `$HOME` |
| Almacenamiento privado | Subdirectorio vacío bajo `$HOME/fase0_<...>` (`/data/data/com.termux/files/home/fase0_<...>`) | Sistema de archivos nativo (`f2fs`/`ext4`), UID propio del usuario Termux y permisos POSIX reales (`0o700`/`0o600`) |
| Almacenamiento compartido | Subdirectorio vacío bajo `/storage/emulated/0/fase0_<...>` | Capa FUSE / `MediaProvider`: suele fijar `gid` compartido, bits `S_IWGRP` (`mode & 0o022 != 0`), posible traducción de `st_dev` respecto al FS inferior en `mmap` y soporte propio de `RENAME_NOREPLACE` |
| Inventario ligero (`H4`) | `importlib.metadata` + `importlib.util.find_spec` | **No importa** `numpy`, `scipy`, `matplotlib` ni `soundfile` en el inventario; no carga `matplotlib`; clasifica por separado paquetes con versión (`METADATA_FOUND`), paquetes ausentes (`PACKAGE_ABSENT`), versiones no disponibles (`VERSION_UNAVAILABLE`) y errores de consulta (`QUERY_ERROR`). Emite estado `DESCRIPTIVE_ONLY` (nunca `PASS` sobre capacidades no probadas). La carga real de `soundfile` y `numpy` queda reservada exclusivamente para `PC-02`. |

> **Regla de no extrapolación:** un resultado `PASS` obtenido en almacenamiento privado de Termux **no acredita** el comportamiento sobre `/storage/emulated/0/`, ni viceversa. Ambos dominios se registran por separado en el JSON de cada sonda.

---

## 3. Preparación previa (para la futura sesión autorizada en Termux)

Dado que cada sonda exige un **directorio destino vacío** antes de crear archivos (`H3`) y **conserva todos sus artefactos sin borrado automático** (`H1`), cada sonda dispondrá de su propia subcarpeta vacía dedicada bajo la raíz de validación `fase0_validacion_6g1`:

1. **Verificar estado limpio del repositorio y commit esperado** (sin tocar motores ni datos):
   ```sh
   git branch --show-current
   git rev-parse HEAD
   git status -s
   ```
2. **Crear manualmente subcarpetas vacías por sonda y por evidencia bajo `$HOME/fase0_validacion_6g1/`:**
   ```sh
   mkdir -p \
     "$HOME/fase0_validacion_6g1/privado/pc01" \
     "$HOME/fase0_validacion_6g1/privado/pc02" \
     "$HOME/fase0_validacion_6g1/privado/pc03" \
     "$HOME/fase0_validacion_6g1/evidencias/inv" \
     "$HOME/fase0_validacion_6g1/evidencias/pc01" \
     "$HOME/fase0_validacion_6g1/evidencias/pc02" \
     "$HOME/fase0_validacion_6g1/evidencias/pc03"
   ```
   Si y sólo si Termux ya dispone de acceso concedido a almacenamiento compartido (`/storage/emulated/0` accesible sin modificar permisos del sistema):
   ```sh
   mkdir -p \
     "/storage/emulated/0/fase0_validacion_6g1/compartido/pc01" \
     "/storage/emulated/0/fase0_validacion_6g1/compartido/pc02" \
     "/storage/emulated/0/fase0_validacion_6g1/compartido/pc03"
   ```
   *(Si `/storage/emulated/0` no está accesible en esa sesión, omitir `--dir-compartido`: la ubicación quedará registrada honestamente como `NOT_EXECUTED`, nunca como `PASS`.)*
3. **Inspeccionar primero el modo `--plan` (`NOT_EXECUTED`)** de cada herramienta antes de autorizar cualquier ejecución.

---

## 4. Validación estricta de directorios aislados (`H3`)

Antes de crear cualquier archivo o subdirectorio (incluyendo `--json-out`), `_validate_and_open_isolated_empty_dir()` aplica las siguientes verificaciones obligatorias sin modificar ni borrar jamás contenido preexistente:

| Condición obligatoria (`H3`) | Mecanismo aplicado en código |
|---|---|
| **1. Ruta absoluta y canónica** | Exige inicio en `/`, `os.path.normpath(p) == p`, ausencia de `.`, `..` y `//`. |
| **2. Recorrido completo desde `/` con `dir_fd`, cero seguimiento de symlinks** | Prohibido `os.path.realpath()`. Abre `'/'` como descriptor de directorio (`os.lstat('/')` + `os.open('/', O_RDONLY \| O_DIRECTORY \| O_NOFOLLOW \| O_CLOEXEC)` + comprobación `lstat == fstat`) y recorre **cada componente** tanto de la raíz permitida (`$HOME` o `/storage/emulated/0`) como de la subruta destino `fase0_...` mediante `os.lstat(comp, dir_fd=cur_fd)` + `os.open(comp, O_RDONLY \| O_DIRECTORY \| O_NOFOLLOW \| O_CLOEXEC, dir_fd=cur_fd)`, comparando `(st_dev, st_ino)` de `lstat` contra el `fstat` posterior a cada apertura y rechazando enlaces simbólicos, componentes inexistentes, tipos no directorio, errores de acceso e inconsistencias de identidad. |
| **3. Ubicación expresamente permitida** | Sólo admite subárboles cuyo primer segmento bajo la raíz permitida comience por `fase0_`: `$HOME/fase0_<...>` para `termux_privado` y `/storage/emulated/0/fase0_<...>` para `android_compartido`. Rechaza cualquier segmento reservado o personal (`DCIM`, `Music`, `Download`, `Downloads`, `Documents`, `Pictures`, `Movies`, `WhatsApp`, `Telegram`, `SDV-SDI_SGM`, `.git`, etc.) y cualquier inodo coincidente con el entorno de trabajo del repositorio. |
| **4. Directorio demostrado vacío** | Abre un descriptor independiente `os.open(".", O_RDONLY \| O_DIRECTORY \| O_NOFOLLOW, dir_fd=cur_fd)` y recorre `os.scandir(fd_scan)`: si existe al menos una entrada o si ocurre cualquier error que impida demostrar que está vacío, cierra los descriptores y **aborta sin crear archivos**. |

### 4.1 Límites remanentes reconocidos en `H3`
- **Ausencia de inmunidad absoluta frente a modificaciones concurrentes externas:** el recorrido componente a componente desde `'/'` con `dir_fd`, `O_DIRECTORY | O_NOFOLLOW` y cotejo `lstat`/`fstat` elimina el atajo de abrir directamente la raíz permitida por ruta completa y detecta sustituciones entre `lstat` y `open` de cada paso, pero **no otorga inmunidad absoluta frente a mutaciones concurrentes del entorno** (p. ej. renombrados externos de directorios ancestros una vez superado un paso o inserción externa de archivos tras la comprobación `scandir`). Por ello, la futura ejecución de Fase 0 debe realizarse sobre carpetas dedicadas sin procesos externos operando simultáneamente sobre el mismo árbol.
- **Restricciones DAC o enlaces simbólicos en rutas intermedias de Android:** en determinados entornos Android/HyperOS, algún directorio intermedio del sistema (p. ej. `/data` o `/data/data` con permisos `0771`/`0711` sin bit de lectura `+r` para procesos de aplicación, o un `$HOME` expuesto a través de un symlink como `/data/data/com.termux -> /data/user/0/com.termux`) puede impedir `os.open(..., O_RDONLY | O_DIRECTORY | O_NOFOLLOW)` con `EACCES` o por rechazo de symlink. Ante cualquier incertidumbre o error de acceso en cualquier componente, la validación opera en modo **fail-closed**: aborta antes de crear archivos y reporta explícitamente el componente y la causa, sin degradar la comprobación ni recurrir a `realpath()`.

---

## 5. Procedimiento detallado paso a paso (futura ejecución autorizada)

> **Requisito de acción explícita:** ninguna herramienta ejecuta sondas al importarse ni al invocarse sin bandera explícita. El modo por defecto es siempre `--plan` (`status = "NOT_EXECUTED"`).

### Paso 0 — Inventario ligero y descriptivo de entorno (`H4`, sin ejecutar sondas ni importar bibliotecas pesadas)
1. Inspección previa del plan:
   ```sh
   python3 herramientas/fase0_termux_6g1/inventario_entorno_fase0.py --plan
   ```
2. Recolección descriptiva de metadatos:
   ```sh
   python3 herramientas/fase0_termux_6g1/inventario_entorno_fase0.py \
     --recolectar-inventario \
     > "$HOME/fase0_validacion_6g1/evidencias/inv/00_inventario_entorno.json"
   ```

### Paso 1 — Sonda `PC-01`: `renameat2(RENAME_NOREPLACE)`
1. Inspección previa del plan (`NOT_EXECUTED`):
   ```sh
   python3 herramientas/fase0_termux_6g1/sonda_pc01_renameat2.py --plan
   ```
2. Ejecución autorizada:
   ```sh
   python3 herramientas/fase0_termux_6g1/sonda_pc01_renameat2.py \
     --ejecutar-sonda-fase0 \
     --dir-privado "$HOME/fase0_validacion_6g1/privado/pc01" \
     --dir-compartido "/storage/emulated/0/fase0_validacion_6g1/compartido/pc01" \
     --json-out "$HOME/fase0_validacion_6g1/evidencias/pc01/01_pc01_renameat2.json"
   ```
   **Subpruebas ejecutadas por ubicación:**
   - `parent_fstat_observation`: registra `st_dev`, `st_ino`, `mode_oct`, `uid_matches_geteuid` y `group_or_other_writable` (`st_mode & 0o022`).
   - `publish_nonexistent_dest`: publica `prov_dir -> final_dir` con `RENAME_NOREPLACE` cuando `final_dir` no existe; comprueba desaparición de `prov_dir`, conservación de `(st_dev, st_ino)` tras el renombrado y `SHA-256` estable bajo lectura `pread` de `marcador.txt`.
   - `reject_existing_dest_no_overwrite`: intenta `rival_dir -> final_dir` cuando `final_dir` ya existe; exige retorno `-1` con `errno == EEXIST` y verifica que `final_dir/marcador.txt` conserva intactos su `(st_dev, st_ino)` y su `SHA-256` original.
   - `cross_dirfd_atomic_attach`: adjunta `stage_sub -> final_dir/sub_anclado` operando entre dos descriptores `dir_fd` abiertos (`fd_run` y `fd_final`).
   - `generated_artifacts`: registra **inmediatamente** cada directorio y archivo nada más crearse y consultar `fstat`/`lstat` (conservando el registro en fallos parciales, actualizando rutas tras `renameat2` y marcando `identity_confirmed = false` con `st_dev = null, st_ino = null` y `limitation` si la identidad no pudiera confirmarse, sin inventar jamás `(st_dev, st_ino)`).

### Paso 2 — Sonda `PC-02`: Evaluación independiente de lectura WAV / FLAC (`B1` y `B2`, `H2`)
1. Inspección previa del plan (`NOT_EXECUTED`):
   ```sh
   python3 herramientas/fase0_termux_6g1/sonda_pc02_soundfile_io.py --plan
   ```
2. Ejecución autorizada:
   ```sh
   python3 herramientas/fase0_termux_6g1/sonda_pc02_soundfile_io.py \
     --ejecutar-sonda-fase0 \
     --dir-privado "$HOME/fase0_validacion_6g1/privado/pc02" \
     --dir-compartido "/storage/emulated/0/fase0_validacion_6g1/compartido/pc02" \
     --json-out "$HOME/fase0_validacion_6g1/evidencias/pc02/02_pc02_soundfile_io.json"
   ```
   **Metodología independiente por contenedor (`WAV` `FLOAT` y `FLAC` `PCM_16`, `4096` frames estéreo sintéticos):**
   - **Preparación de referencia PCM independiente de `B1` y `B2` (`_prepare_independent_pcm_reference`):**
     * Para `WAV` (`FLOAT`): lee los bytes sellados con `os.pread` sobre una instancia propia de `InputAnchorProbe`, decodifica los chunks RIFF/IEEE-754 en Python puro (sin `libsndfile`, `B1` ni `B2`) y verifica coincidencia exacta (`max_abs_diff == 0.0`) contra la verdad matemática cuantizada `float32 -> float64`.
     * Para `FLAC` (`PCM_16`): lee los bytes sellados con `os.pread`, verifica la cabecera RFC 9639 `fLaC`/`STREAMINFO` en Python puro, decodifica en memoria mediante `io.BytesIO` (sin `B1` ni `B2`) y verifica coincidencia exacta (`max_abs_diff == 0.0`) contra los enteros cuantizados exactos `int16 / 32768.0`.
     * Si la referencia independiente falla, las comparaciones de integridad dependientes se declaran **`UNKNOWN`** sin favorecer a ninguna alternativa.
   - **Límites de excepción independientes en el coordinador (`_run_isolated_alternative_boundary`):**
     * El coordinador invoca `_evaluate_b1_independent` y `_evaluate_b2_independent` bajo **límites de excepción `Exception` independientes** (capturando únicamente `Exception`, sin absorber `BaseException`, de modo que `KeyboardInterrupt` y `SystemExit` siguen siendo interrumpibles), entregando copias desacopladas de `ref_pcm` y `ref_diag` sin compartir anclas, descriptores ni estado mutable.
     * Cualquier `Exception` ordinaria inesperada que escapara de una alternativa produce un resultado explícito `status = "UNKNOWN"`, `error_state = "ERROR"` con fase (`phase`) y detalle (`detail`) identificables —nunca `PASS`— sin impedir intentar la otra alternativa.
   - **Evaluación aislada de `B1` (`_evaluate_b1_independent`):** abre su propio `InputAnchorProbe`; ejercita los 5 callbacks `SF_VIRTUAL_IO` (`get_filelen`, `seek`, `read`, `write`, `tell`) blindados en la frontera CFFI; valida `open`, `seek`, `read` concurrente con reensamblado de lecturas parciales (`max_pread_slice` = `512`/`1024`), `eof_handling` (lectura atravesando el frame `4096` y en EOF exacto), `truncation_detection` no destructiva (`locked_size = st_size + 64` -> `TRUNCATED_BEFORE_LOCKED_SIZE`), `integrity` contra la referencia independiente, `final_verification` (`anchor.verify_final()`) y `close` en 5 estados (cada `close` y `verify_final` protegido individualmente con `try ... except Exception` para que ningún error de cierre en `B1` impida evaluar `B2`).
   - **Evaluación aislada de `B2` (`_evaluate_b2_independent`):** abre su propio `InputAnchorProbe` independiente del de `B1`; valida dos descriptores `os.open(..., O_RDONLY|O_NONBLOCK|O_NOFOLLOW, dir_fd=fd_run)` verificados por `(st_dev, st_ino)` con `sf.SoundFile(fd_r, mode="r", closefd=False)`, registrando separadamente `open`, `seek`, `read` concurrente, `eof_handling`, `integrity` contra la referencia independiente, `final_verification` y `close` de despacho único (igualmente encapsulados paso a paso en `try ... except Exception` para que ningún error de cierre o verificación final en `B2` afecte a `B1`).
   - Registra resultados independientes por formato (`by_format`) y por alternativa (`by_alternative`), con `winner_declared = null`, y registra inmediatamente cada archivo creado en `generated_artifacts` (incluyendo fallos parciales y `identity_confirmed = false` sin inventar `(st_dev, st_ino)` si fallara `fstat`/`lstat`).

### Paso 3 — Sonda `PC-03`: Observabilidad en `/proc/self/fd`, `/proc/self/fdinfo` y `/proc/self/maps`
1. Inspección previa del plan (`NOT_EXECUTED`):
   ```sh
   python3 herramientas/fase0_termux_6g1/sonda_pc03_proc_observabilidad.py --plan
   ```
2. Ejecución autorizada:
   ```sh
   python3 herramientas/fase0_termux_6g1/sonda_pc03_proc_observabilidad.py \
     --ejecutar-sonda-fase0 \
     --dir-privado "$HOME/fase0_validacion_6g1/privado/pc03" \
     --dir-compartido "/storage/emulated/0/fase0_validacion_6g1/compartido/pc03" \
     --json-out "$HOME/fase0_validacion_6g1/evidencias/pc03/03_pc03_proc_observabilidad.json"
   ```
   **Subpruebas ejecutadas por ubicación:**
   - **Etapa A (`stage_a_positive_control`):** mantiene simultáneamente abiertos `fd_run` (directorio `O_RDONLY`), `fd_rd` (archivo regular `O_RDONLY` + `mmap` de sólo lectura materializado en página) y `fd_wr` (archivo regular `O_WRONLY`), comprobando visibilidad por `(st_dev, st_ino)` y modos en `/proc/self/fd`, `/proc/self/fdinfo` y `/proc/self/maps`.
   - **Etapa B (`stage_b_post_close_gate`):** tras soltar únicamente la referencia Python del mapeo (`mm_obj = None`, sin `mmap.close()` manual ni `gc.collect()`) y cerrar `fd_wr` y `fd_rd` conservando `fd_run` como `AUTHORIZED_ANCHOR`, verifica `0` `UNIDENTIFIED_FD`, `0` `OWNED_PENDING` y `0` `LIVE_RUN_VMA`, produciendo obligatoriamente **`UNKNOWN`** si la Etapa A no demostró visibilidad positiva previa.
   - `generated_artifacts`: registra inmediatamente cada directorio y archivo creado (preservando registros parciales y declarando `identity_confirmed = false` con `st_dev = null, st_ino = null` si la identidad no pudiera acreditarse).

---

## 6. Inventario exacto de archivos sintéticos generados y conservados en una futura ejecución

Por cada ubicación suministrada (`privado` / `compartido`), cada sonda crea y conserva para inspección manual los siguientes objetos sintéticos (informando su `(st_dev, st_ino)` en `generated_artifacts`):

| Sonda | Ruta relativa dentro del directorio vacío de la sonda | Tipo | Tamaño exacto / aproximado | Creación |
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

Volumen total combinado por dominio en caso de ejecutar las tres sondas: **`< 64 KiB`**.

---

## 7. Resultados esperados y puntos de atención en Android 16 / HyperOS

1. **En almacenamiento privado de Termux (`$HOME/fase0_...`):**
   - `PC-01`: se espera resolución directa de `libc.so:renameat2` en Bionic API $\ge 30$, publicación exitosa, rechazo `EEXIST` sin sobrescritura, conservación de inodo y `group_or_other_writable == False`.
   - `PC-02`: evalúa de forma separada si `soundfile` en Termux expone `_ffi`/`_snd` compatibles con `SF_VIRTUAL_IO` (`B1`) y si `sf.SoundFile(fd_r, closefd=False)` (`B2`) iguala exactamente (`max_abs_diff == 0.0`) la referencia PCM independiente en WAV y FLAC.
   - `PC-03`: comprueba si SELinux `untrusted_app` permite enumerar `/proc/self/fd`, leer `flags:` en `/proc/self/fdinfo/<fd>` y correlacionar `(dev, ino)` en `/proc/self/maps`.
2. **En almacenamiento compartido de Android (`/storage/emulated/0/fase0_...`):**
   - `PC-01`: el demonio FUSE / `MediaProvider` puede rechazar `RENAME_NOREPLACE` con `EINVAL`/`ENOSYS`/`EPERM` (`FAIL`) o cambiar el número de inodo sintetizado tras un rename (`UNKNOWN`), y suele reportar `group_or_other_writable == True` (`0o770`) o `st_uid != geteuid()`, dato crucial para `crear_y_acreditar_dir_6g1`.
   - `PC-03`: en Android 16 con *FUSE passthrough*, `/proc/self/maps` puede mostrar el archivo respaldado por el sistema de archivos inferior (`f2fs`/`ext4`) con un par `(dev, ino)` distinto al `fstat()` de la capa FUSE; `sonda_pc03` detecta explícitamente esta condición (`fuse_dev_ino_mismatch_detected = true`) y clasifica la ubicación como **`UNKNOWN`**, impidiendo falsos `OBSERVED_CLEAN`.

---

## 8. Criterios formales `PASS` / `FAIL` / `UNKNOWN` / `NOT_EXECUTED`

> **Regla invariable:** está terminantemente prohibido convertir `UNKNOWN` o `NOT_EXECUTED` en `PASS`, y el inventario ligero (`DESCRIPTIVE_ONLY`) jamás declara `PASS` sobre capacidades técnicas no ejecutadas.

| Estado | Definición normativa | Ejemplos concretos por sonda |
|---|---|---|
| **`PASS`** | Sonda ejecutada con evidencia positiva completa de todos sus contratos en esa ubicación (o para esa alternativa en `PC-02`) | `PC-01`: publicación + `EEXIST` sin sobrescritura + conservación de inodo + adjunción entre `dir_fd`.<br>`PC-02` (`B1` o `B2`, evaluados por separado): referencia independiente `OK`, fases `open`/`seek`/`read`/`eof_handling`/`truncation_detection`/`integrity`/`final_verification`/`close` en `OK`, `max_abs_diff == 0.0` en WAV y FLAC, cierres `CLOSED_CONFIRMED` e `InputAnchor` intacto.<br>`PC-03`: Etapa A positiva al 100 % por `(st_dev, st_ino)` + Etapa B con `0` pendientes y `0` no identificados. |
| **`FAIL`** | Sonda ejecutada y demostrada una violación funcional o incompatibilidad directa del contrato | `PC-01`: `ENOSYS`/`EINVAL`/`EPERM`, `SIGSYS` (código `159`), colisión que no devuelve `EEXIST`, alteración del destino o ruta rechazada por `H3`.<br>`PC-02`: fallo funcional en `open`, `seek`, `read`, `eof_handling`, `truncation_detection`, `final_verification`, `close` o diferencia numérica `> 0.0` frente a referencia independiente válida.<br>`PC-03`: Etapa A positiva seguida en Etapa B de descriptores o VMAs propios aún abiertos tras el cierre. |
| **`UNKNOWN`** | Incapacidad de demostrar positivamente la conclusión por límite de observabilidad, fallo de preparación de la referencia independiente, excepción ordinaria escapada, discrepancia FUSE o dependencia ausente | `PC-01`: cambio de `st_ino` tras rename en FUSE, identidad no confirmable (`identity_confirmed == false`) o excepción ambiental.<br>`PC-02`: fallo en `reference_preparation` (declara `UNKNOWN` las comparaciones afectadas sin favorecer a `B1` ni a `B2`), `Exception` ordinaria inesperada capturada por el límite de excepción independiente del coordinador (`error_state = "ERROR"`, fase y detalle explícitos, nunca `PASS`), ausencia de `soundfile`/`numpy` o ausencia de `_ffi`/`_snd` en `B1` (sin impedir evaluar `B2`).<br>`PC-03`: `EACCES`/`EPERM` en `/proc/self/{fd,fdinfo,maps}`, `UNIDENTIFIED_FD`, `MODE_UNKNOWN`, identidad no confirmada de objetos creados o discrepancia `(dev, ino)` en FUSE (Etapa A no demostrada). |
| **`NOT_EXECUTED`** | Sonda o ubicación no ejecutada (modo `--plan`, bandera de autorización omitida o ubicación no suministrada) | Estado actual de `PC-01`, `PC-02`, `PC-03` e inventario al cierre de esta entrega, o de `--dir-compartido` si se omite en una corrida. |

---

## 9. Separación entre limpieza manual de Fase 0 y futura limpieza automática en producción (`H1`)

### 9.1 Política de Fase 0: cero borrado automático, registro inmediato y conservación para inspección
1. **Ausencia total de borrado en las sondas:** `PC-01`, `PC-02` y `PC-03` no contienen opciones de limpieza automática ni ejecutan `unlink()`, `rmdir()` ni `shutil.rmtree()` durante su ejecución (`cleanup_policy = "MANUAL_ONLY_CONSERVED_FOR_INSPECTION"`).
2. **Registro inmediato y ante fallos parciales (`H1`):**
   - Cada sonda registra cada directorio o archivo en `generated_artifacts` **inmediatamente después de crearlo** (`os.mkdir` u `os.open(..., O_CREAT | O_EXCL)`) y consultar su identidad con `fstat` o `lstat`, sin esperar a que termine la función completa de preparación ni la sonda.
   - Si ocurre un fallo a mitad del proceso después de haber creado al menos un objeto, `generated_artifacts` conserva el registro de todos los objetos ya creados.
   - Si un objeto llegó a crearse en disco pero su identidad no pudo confirmarse (`fstat` y `lstat` fallaron o discreparon), se registra explícitamente como creado con identidad no confirmada (`identity_confirmed = false`, `st_dev = null`, `st_ino = null`) junto con la explicación en `limitation`, **sin inventar jamás `(st_dev, st_ino)`**.
3. **Limpieza posterior manual:** una vez finalizada la inspección y resguardadas las evidencias del informe final de Fase 0, cualquier eliminación de las carpetas dedicadas de prueba será realizada de forma **estrictamente manual y bajo decisión expresa del usuario**.

### 9.2 Requisito arquitectónico pendiente: limpieza automática controlada en producción (procesamiento SDV/SDI)
La conservación total adoptada en las micro-sondas de Fase 0 **no descarta ni prejuzga la necesidad de limpieza automática de archivos temporales durante el procesamiento real SDV/SDI** (donde las corridas reales producen artefactos intermedios de tamaño significativo).

Queda registrado como **requisito arquitectónico pendiente de diseño e implementación futura** (sin implementarse en Fase 0 ni modificar hoy los motores `Hardened`, `EVO` ni `MQR`) que el procesamiento de producción deberá distinguir explícitamente cuatro categorías de artefactos:

1. **Archivos finales `SDV` y `SDI`** (salidas primarias publicadas e inmutables).
2. **Informes, `JSON` y metadatos necesarios** (trazabilidad técnica, integridad y auditoría de la corrida).
3. **Máscaras DSP cuya conservación esté justificada** (p. ej. bajo bandera explícita de retención diagnóstica).
4. **Archivos temporales e intermedios que puedan eliminarse tras una publicación válida.**

Dicha limpieza futura de producción deberá regirse por un **contrato independiente** del de Fase 0, que exija acumulativamente:
- **Propiedad verificable** de cada recurso temporal creado por la corrida;
- **Verificación de identidad de archivos `(st_dev, st_ino)`** anclada a descriptores antes de cualquier eliminación;
- **Estado de publicación válida acreditado** (y cierre/desmapeo confirmado de los recursos asociados); y
- **Condiciones expresas de parada** ante cualquier ambigüedad, `UNKNOWN` o fallo de verificación.

---

## 10. Condiciones de parada inmediata (`STOP`)

La futura ejecución de Fase 0 deberá **detenerse de inmediato** sin lanzar las sondas siguientes si ocurre cualquiera de las siguientes condiciones:

1. `git status -s` muestra cambios inesperados en el repositorio o se intenta apuntar fuera de una ubicación permitida `fase0_*`.
2. Cualquier sonda rechaza un directorio destino por incumplir `H3` (ruta no absoluta/canónica, presencia de enlaces simbólicos, ubicación no permitida o directorio no vacío).
3. Terminación anormal de un proceso Python por señal del kernel/sistema (p. ej. `SIGSYS` / código `159` por política `seccomp`, `SIGSEGV` / código `139` o `SIGBUS` / código `135` en `libsndfile`/CFFI).
4. En `PC-01`, un intento con `RENAME_NOREPLACE` devuelve éxito sobre un destino existente o altera el contenido de `final_dir/marcador.txt` (`FAIL` crítico de atomicidad).
5. Cualquier estado de cierre `CLOSE_ATTEMPTED_UNCONFIRMED` o error de E/S del dispositivo (`EIO`, `ENOSPC`, `EROFS`).

---

## 11. Evidencias obligatorias a conservar en el informe final de Fase 0

Cuando el usuario autorice y ejecute Fase 0, el informe de cierre deberá conservar íntegros:

1. `00_inventario_entorno.json` (`status = "DESCRIPTIVE_ONLY"`, con clasificación separada `metadata_found`, `absent_packages`, `version_unavailable`, `query_errors` y confirmación `modules_loaded_in_sys_modules == false` para las bibliotecas pesadas).
2. `01_pc01_renameat2.json` + código de retorno del proceso + lista `generated_artifacts` con `(st_dev, st_ino)`.
3. `02_pc02_soundfile_io.json` + código de retorno del proceso (con diagnóstico independiente de referencia PCM, resultados desacoplados `by_format` y `by_alternative` para `B1` y `B2`, `winner_declared = null` y `generated_artifacts` con `(st_dev, st_ino)`).
4. `03_pc03_proc_observabilidad.json` + código de retorno del proceso (con resultados separados de Etapa A de control positivo, Etapa B post-cierre y `generated_artifacts` con `(st_dev, st_ino)`).
5. Huella `SHA-256` de los cuatro archivos JSON de evidencia y el `HEAD` exacto del repositorio sobre el que se ejecutaron.
6. Tabla resumen de estados finales (`PASS` / `FAIL` / `UNKNOWN` / `NOT_EXECUTED`) por sonda, por alternativa (`B1` / `B2` en `PC-02`) y por dominio de almacenamiento (`termux_privado` vs `android_compartido`).
