# Especificación Consolidada Final — Etapa 6G.1

- **Repositorio:** `arielwilliam1986-source/SDV-SDI_SGM`
- **Commit base verificado:** `8a9c4c52373b7e31a1909f0df11cab4eadab7fad`
- **Rama documental de sesión:** `arena/745dadaf-sdv-sdi-sgm` (separada de `main`, hija directa del commit de referencia)
- **Estado normativo:** Especificación documental consolidada de tercera pasada con adjudicaciones de Cris incorporadas. Cero cambios en archivos `.py`, cero cambios DSP, cero ejecución de motores, pruebas o sondas.

---

## 1. Alcance y base documental verificada

### 1.1 Alcance normativo
Esta especificación consolida las correcciones técnicas de la segunda revisión estática y las nueve adjudicaciones de Cris para el endurecimiento de adquisición, ciclo de vida de descriptores/mapeos, observabilidad `/proc`, compuertas de conjunto, publicación atómica y política de visualización/máscaras sobre los tres motores de `ETAPA_6G1_CORRECCION_LECTURA_SEGURA/motores/`.

- **Alcance operativo inicial:** modo `full_processing` (con contratos de compuerta tipados también para `analysis_only` y `dry_run`, y bloqueo inicial fail-closed de `single_pair` / `single_file`).
- **Invariante acústico:** quedan intactos los algoritmos STFT/iSTFT/OLA, exponentes Wiener, órdenes de consenso, kernels de suavizado, factores de escala, métricas MQR y salidas PCM `float32`/`FLOAT`.

### 1.2 Base documental y de código verificada en `8a9c4c52373b7e31a1909f0df11cab4eadab7fad`
Se verificó coincidencia exacta byte a byte sobre el árbol de `8a9c4c52373b7e31a1909f0df11cab4eadab7fad`:

| Alias | Ruta relativa | Líneas (`wc -l`) | SHA-256 |
|---|---|---:|---|
| `W6F` | `ETAPA_6G1_CORRECCION_LECTURA_SEGURA/motores/wav_integridad_6f.py` | 377 | `3e03930e083fccbd1bfddc88195aa4bc228058ae6827a74011d56606ae1012d1` |
| `A6F` | `ETAPA_6G1_CORRECCION_LECTURA_SEGURA/motores/atribucion_6f.py` | 564 | `dcc251e35d3c222218694444e640d7ffab3fb963d3e7e7f774434ae5f1b8ca48` |
| `A6G` | `ETAPA_6G1_CORRECCION_LECTURA_SEGURA/motores/audio_integridad_6g.py` | 351 | `7d97d4545d8f67c099b1d59a38e76199ca658c4a600470afccb5cac545401f76` |
| `LS` | `ETAPA_6G1_CORRECCION_LECTURA_SEGURA/motores/lectura_segura_6g1.py` | 1 422 | `b6f7d7eb2646c37fac0a912b777a83369d9e31d8e50d756f36db213a93690caf` |
| `H` | `ETAPA_6G1_CORRECCION_LECTURA_SEGURA/motores/MOTOR_SEP_SDV-SDI_v3.1.1_Hardened_Final.py` | 2 312 | `a4c157e7607f52a229cb35506ca9c5a57b86d30a6da179fec59ad7df445c416a` |
| `E` | `ETAPA_6G1_CORRECCION_LECTURA_SEGURA/motores/MOTOR_SEP_SDV-SDI_EVO.py` | 2 440 | `25ababfa4a177e46ce93460d937045795f8f2b0c75241d9b7ba71a8889f0e1e1` |
| `M` | `ETAPA_6G1_CORRECCION_LECTURA_SEGURA/motores/sdv_sdi_mqr_engine.py` | 3 840 | `0c6a6d32b3702d87c2e5be52edb16a58b9c2fa56aa2dbd39a7c37c2fe789d372` |

*(Los 5 motores históricos bajo `Proyecto SDV-SDI_SGM/` permanecen igualmente verificados e inmutables; véase inventario de base en [`RECTIFICACION_ADITIVA_SEGUNDA_PASADA_6G1.md`](./RECTIFICACION_ADITIVA_SEGUNDA_PASADA_6G1.md) §2).*

**Referencias internas vinculadas (sin duplicar contenido):**
- Reglas consolidadas `[CDC-6G.1 §3.1–§4]`: [`RECTIFICACION_ADITIVA_SEGUNDA_PASADA_6G1.md`](./RECTIFICACION_ADITIVA_SEGUNDA_PASADA_6G1.md).
- Diseño preintegración `Hardened` (`SR-EI-1`, `mmap`, 5 estados): [`DISENO_TECNICO_COMPLEMENTARIO_PREINTEGRACION_HARDENED_6G1_CONSOLIDADO_CDC_v6.md`](./DISENO_TECNICO_COMPLEMENTARIO_PREINTEGRACION_HARDENED_6G1_CONSOLIDADO_CDC_v6.md).
- Flujos `FLOW-1..4` y riesgos `R-23..R-40`: [`PLAN_INTEGRACION_HARDENED_FLOW1_4_6G1_CONSOLIDADO_CDC_v2_4.md`](./PLAN_INTEGRACION_HARDENED_FLOW1_4_6G1_CONSOLIDADO_CDC_v2_4.md).
- Límite de exclusividad bajo mismo UID (`18D`): [`AUDITORIA_6G1_2026-11-27/18D_aclaracion_exclusividad_observada_vs_garantizada/ACLARACION_CRIS_EXCLUSIVIDAD_OBSERVADA_VS_GARANTIZADA.md`](./AUDITORIA_6G1_2026-11-27/18D_aclaracion_exclusividad_observada_vs_garantizada/ACLARACION_CRIS_EXCLUSIVIDAD_OBSERVADA_VS_GARANTIZADA.md).

---

## 2. Decisiones adjudicadas

| ID | Tema | Adjudicación vigente de Cris |
|---|---|---|
| **ADJ-01** | Alcance de modos iniciales | `single_pair` (`H L140`, `E L140`) —y su homólogo `single_file` en `MQR` (`M L2457, L3801`)— quedan **bloqueados inicialmente** (rechazo fail-closed en validación CLI con `EXIT_VALIDATION = 1` sin crear directorios). El alcance inicial de integración se limita a `full_processing`. |
| **ADJ-02** | Backend de lectores `SoundFile` | Los candidatos **B1** (`PreadVirtualIO` / `sf_open_virtual`) y **B2** (`ReopenVerifiedFD` / `sf_open_fd(..., closefd=False)`) quedan especificados contractualmente (§3.1), **sin declarar elegido ninguno** hasta ejecutar las pruebas dinámicas controladas (§7). |
| **ADJ-03** | Enlaces simbólicos | **Entradas** (`mix`, guías, `manifest`, `spec_json`): permitidos condicionalmente; apertura sin `O_NOFOLLOW` con `O_RDONLY \| O_NONBLOCK`, exigiendo `S_ISREG(fstat(fd).st_mode)` sobre el destino resuelto y comprobación final de identidad/estabilidad tanto en `fd_anchor` como en `os.stat(ruta)`. **Salidas** (`out_base`, `run_dir`, subdirectorios, archivos): **rechazados** en toda circunstancia (`O_NOFOLLOW` + rechazo de `S_ISLNK` en `lstat`). |
| **ADJ-04** | Señal `SIGTERM` | Permanece **fuera de la garantía documentada** de limpieza y registro de aborto (junto con `SIGKILL`, `SIGSEGV`, `SIGBUS` y pérdida de energía; `[CDC-6G.1 §3.7]`). |
| **ADJ-05** | Máscaras `.npy` en `MQR` | **No persistir máscaras `.npy` por defecto** en `MQR`, respaldado por la demostración estática de §4.3 de que ello no altera cálculos, métricas ni generación de `SDV.wav`/`SDI.wav`. |
| **ADJ-06** | Opción `--keep-masks` | Se conserva en `Hardened`/`EVO` y se incorpora en `MQR` como bandera explícita de diagnóstico bajo demanda, **desactivada por defecto (`False`) y desacoplada de `--png`** (`--png` nunca activa `--keep-masks`). |
| **ADJ-07** | Fallo de visualización (`--png`) | Cuando el procesamiento de audio y todas sus verificaciones de integridad/compuerta son correctos, el fallo de `--png` (incluida ausencia de `matplotlib`) se registra como **advertencia estructurada no destructiva** en `analysis.json` y log, publicando igualmente el audio válido. **El código de retorno específico queda pendiente de revisión contra los llamadores** (§8). |
| **ADJ-08** | Hashes en compuertas | En `gate-1` y `gate-2` se verifica el `SHA-256` (bajo ventana estable) de **todos los artefactos regulares obligatorios definidos para cada modo efectivo** (§3.5), sustituyendo el alcance parcial histórico de sólo dos archivos. |
| **ADJ-09** | `renameat2(RENAME_NOREPLACE)` | Obligatorio relativo a `fd_padre` acreditado. **Fallo cerrado si no está disponible o devuelve error (`ENOSYS`, `EINVAL`, `EPERM`, etc.); prohibido cualquier fallback silencioso a `os.rename()`.** |

---

## 3. Contratos técnicos corregidos

### 3.1 Adquisición de entradas y contratos candidatos B1 / B2 (cursores independientes)
1. **Prohibición de `os.dup(fd)` para cursores independientes:** `os.dup(fd)` comparte la `struct file` del kernel y su offset `f_pos` (corrigiendo `LS L91–99`, `W6F L282–294`, `A6G L69–80`). Toda lectura interna en Python (hashing `sha_fd_estable_pread`, RIFF/WAVE en `W6F`, bloques `fLaC`/`STREAMINFO` en `A6G`, relecturas y compuertas) utiliza exclusivamente `os.pread(fd, size, offset)` con offset local en espacio de usuario.
2. **Ancla de entrada (`InputAnchor`):** Al iniciar la corrida, cada entrada única (Mix, cada guía vocal/instrumental, `__file__`, `manifest_path`, `spec_json`) se abre con `fd_anchor = os.open(path, O_RDONLY | O_NONBLOCK | O_CLOEXEC)` (permitiendo symlink condicional según `ADJ-03`), verifica `stat.S_ISREG(fstat(fd_anchor).st_mode)`, registra `fd_anchor` en estado `OPEN_OWNED(owner=InputAnchor)`, valida el contenedor (`WAV` o `WAV/FLAC` según §4) y sella `Stamp_0` (§3.2). Los `InputAnchor` de Mix y Guías permanecen abiertos hasta completar la verificación final (§3.2.4).
3. **Contrato Candidato B1 — `PreadVirtualIO` (`sf_open_virtual`, pendiente de sonda):**
   - **Aislamiento de cursor:** Cada consumidor instancia `PreadSoundFileView(fd_anchor, locked_size=Stamp_0.st_size)` con atributo local `self._pos = 0`. Múltiples vistas simultáneas sobre el mismo `fd_anchor` (p. ej. guías compartidas entre pares) poseen offsets independientes y ejecutan `os.pread(fd_anchor, to_read, self._pos)` sin mutar estado compartido.
   - **Callbacks requeridos por `soundfile` (`SF_VIRTUAL_IO`):**
     - `seek(offset, whence=SEEK_SET) -> int`: actualiza `self._pos` respecto de `0`, `self._pos` o `locked_size`; si `new_pos < 0` lanza `OSError(errno.EINVAL)`.
     - `tell() -> int`: retorna `self._pos`.
     - `readinto(buf) -> int` / `read(n) -> bytes`: acota `to_read = max(0, min(n, locked_size - self._pos))`; bucle `os.pread` hasta completar `to_read` o EOF prematuro; incrementa `self._pos` en los bytes leídos.
   - **Captura de errores en callbacks:** Cualquier `OSError` en `pread`/`seek` o EOF antes de `locked_size` esperado se almacena en `view.sticky_error = (type(exc), errno, str(exc))` antes de re-elevar la excepción hacia CFFI. Tras cada operación `SoundFile` (`__init__`, `read`, `close`), el motor verifica `view.sticky_error is None` además del código de `libsndfile`, impidiendo que CFFI convierta una excepción de callback en truncado silencioso.
   - **Propiedad y cierre:** `libsndfile` nunca recibe el entero `fd_anchor`. El `ReaderRecord` posee únicamente `sf_obj` y `view`: su cierre despacha `sf_obj.close()` una sola vez y marca `view._closed = True`, dejando `fd_anchor` bajo propiedad exclusiva de `InputAnchor`.
4. **Contrato Candidato B2 — `ReopenVerifiedFD` (`sf_open_fd(..., closefd=False)`, pendiente de sonda):**
   - **Aislamiento de cursor:** Con `fd_anchor` vivo en `InputAnchor` (lo que impide en el VFS el reciclaje de `(st_dev, st_ino)`), cada lector ejecuta `fd_r = os.open(path, O_RDONLY | O_NONBLOCK | O_CLOEXEC)` creando una **nueva `struct file` en el kernel con `f_pos = 0` independiente**. Verifica inmediatamente `st_r = os.fstat(fd_r)` exigiendo `S_ISREG(st_r.st_mode)` y `(st_r.st_dev, st_r.st_ino) == (Stamp_0.st_dev, Stamp_0.st_ino)`; si difiere, cierra `fd_r` y aborta fail-closed.
   - **Errores, propiedad y cierre:** Se invoca `sf.SoundFile(fd_r, mode="r", closefd=False)` para no transferir jamás propiedad del `fd_r` a `libsndfile`. Si `SoundFile(...)` falla al construir, `ReaderRecord` cierra `fd_r` con un único `os.close(fd_r)`. Al cerrar normalmente: (1) único despacho `sf_obj.close()` (prohibido reintentar); (2) sólo si `sf_obj.close()` retornó sin excepción, único `os.close(fd_r)` → `CLOSED_CONFIRMED`. Si `sf_obj.close()` lanza excepción, el registro pasa a `CLOSE_ATTEMPTED_UNCONFIRMED` sin invocar `os.close(fd_r)` mientras la conducta de `libsndfile` ante error en Termux sea `UNKNOWN`.

### 3.2 Separación formal de identidad, estabilidad, integridad, verificación final y cierre confirmado
Se unifica el sello canónico `ObjectStamp6G1 = (st_dev, st_ino, st_mode, st_size, st_mtime_ns, st_ctime_ns, sha256)` (`st_mode` como `int` crudo), separando cinco conceptos disjuntos:

1. **Identidad del objeto (`Object Identity`):** Igualdad de `(st_dev, st_ino, stat.S_IFMT(st_mode))` mientras al menos un descriptor sobre el objeto permanece abierto. Aplica a directorios anclados y archivos propios aún en escritura (`estable=False`), donde `size`/`mtime_ns`/`ctime_ns` crecen legítimamente.
2. **Estabilidad de metadatos (`Metadata Stability`):** Igualdad exacta de los 6 enteros `(st_dev, st_ino, st_mode, st_size, st_mtime_ns, st_ctime_ns)`. **`st_ctime_ns` es obligatorio en toda comprobación de estabilidad:** impide ocultar una reescritura del mismo tamaño seguida de restauración de `st_mtime_ns` con `utimensat(2)`, y detecta mutaciones de permisos (`st_mode`) o enlaces duros.
3. **Integridad de bytes (`Byte Integrity`):** Igualdad `sha256_actual == sha256_esperado`, donde cada `sha256` sólo es acreditable si cumple **estabilidad durante la ventana de lectura**: `S0 = fstat(fd)` antes de `pread(offset=0)`, lectura completa hasta EOF y `S1 = fstat(fd)` inmediatamente posterior con igualdad de los 6 metadatos `S1 == S0` y `bytes_leidos == S0.st_size`. En caso contrario, el digest se descarta (`None`).
4. **Verificación final (`Final Verification`):**
   - **Sobre entradas (Mix y todas las Guías, antes de publicar):** (a) sobre cada `fd_anchor` retenido, relectura `pread` completa exigiendo Estabilidad de los 6 metadatos respecto de `Stamp_0` + Integridad de bytes (`sha256_final == Stamp_0.sha256`); y (b) sobre cada ruta de entrada original, `st_path = os.stat(path)` exigiendo igualdad de los 6 metadatos respecto de `Stamp_0` (acredita que la ruta —incluido symlink condicional de `ADJ-03`— sigue resolviendo al mismo objeto inalterado).
   - **Sobre salidas (`gate-1` y `gate-2`):** reapertura por `dir_fd` (`O_RDONLY | O_NOFOLLOW | O_NONBLOCK`) de **todos** los regulares obligatorios del modo (§3.5), verificando `S_ISREG`, identidad `(st_dev, st_ino)` idéntica al pre-registro de creación exclusiva y `SHA-256` bajo ventana estable `(S0 == S1)` (exigiendo además `sha256_gate2 == sha256_gate1`).
5. **Cierre confirmado (`Confirmed Close`):** Propiedad exclusiva de la máquina de estados del manejador/descriptor (`CLOSED_CONFIRMED`, §3.3), **independiente de `stat` y de la integridad post-cierre**: acredita que este proceso liberó limpiamente su descriptor o VMA, pero bajo `18D` no garantiza ausencia de escritores externos del mismo UID (`EXCLUSIVIDAD_OBSERVADA`, nunca `EXCLUSIVIDAD_GARANTIZADA`).

### 3.3 Propiedad de recursos y máquina de 5 estados canónicos
Todo recurso (`InputAnchor`, `DirAnchor`, `ReaderRecord`, `WavWriterRecord`, `MemmapSlot`, `TextReportRecord`, `TeeRecord`, `PngFileRecord`) se inscribe en el ledger **antes** de operar y transita exclusivamente por los **cinco estados aprobados** (`[CDC-6G.1 §3.3]`):

1. `NOT_ENTERED`: slot reservado en el ledger antes de ejecutar la syscall/constructor de apertura.
2. `OPEN_OWNED`: recurso abierto con **un único `owner` activo**. **La transferencia de propiedad NO es un sexto estado**, sino una transición atómica dentro de `OPEN_OWNED` (`owner: RawFD -> Wrapper` en el instante exacto en que `os.fdopen` retorna sin excepción, anulando `raw.fd = None`; si el constructor falla antes de adoptar, `RawFD` conserva propiedad y ejecuta su cierre único).
3. `CLOSE_DISPATCHED`: marca irreversible previa al único intento de cierre; bloquea cualquier segundo `close()`.
4. `CLOSED_CONFIRMED`: el único despacho de cierre concluyó sin excepción cumpliendo sus poscondiciones:
   - Writers WAV (`CandidateRunner`): `sf_writer = sf.SoundFile(fd_w, mode="w", ..., closefd=False)` sobre `fd_w` creado con `O_WRONLY | O_CREAT | O_EXCL | O_NOFOLLOW` vía `dir_fd`; requiere `sf_writer.close()` sin excepción seguido de `os.close(fd_w)` sin excepción.
   - Textos/JSON/`Tee`: `wrapper.flush()` + `wrapper.close()` sin excepción (`Tee` debe alcanzar `CLOSED_CONFIRMED` **antes** de `gate-1`).
   - Memmaps `.npy` (sólo bajo `--keep-masks`): **prohibido invocar `mm._mmap.close()` o `m.close()`** (`SIGSEGV` si subsisten vistas; se retira `LS L1283–1306`) y **prohibido considerar la caída de referencias Python (`arr = None`, `del mm`) o `gc.collect()` como `CLOSED_CONFIRMED`**. Tras `flush()`, invalidación de referencias propias y cierre único del `fd` base, el `MemmapSlot` sólo transita a `CLOSED_CONFIRMED` cuando la inspección de `/proc/self/maps` por `(st_dev, st_ino)` devuelve `OBSERVED_CLEAN`; en caso contrario transita a `CLOSE_ATTEMPTED_UNCONFIRMED`.
5. `CLOSE_ATTEMPTED_UNCONFIRMED`: el despacho único de cierre lanzó excepción o la VMA sigue viva / `/proc` devolvió `UNKNOWN`. Prohibido reintentar `SoundFile.close()` o cerrar el `fd` por vía lateral; fuerza aborto conservador sin publicar ni trasladar el directorio provisional.

### 3.4 Observabilidad `/proc` separada y protocolo de aborto
Se reemplazan los barridos actuales (`LS L1063–1127, L1405`) por tres inspecciones separadas cruzadas contra `TargetInodes` (todos los `(st_dev, st_ino)` registrados en el ledger de corrida más los observados por `lstat(..., dir_fd=...)` en el árbol provisional):

- **`/proc/self/fd`:** apertura con `fd_scan = os.open("/proc/self/fd", O_RDONLY | O_DIRECTORY | O_CLOEXEC)` (excluyendo `fd_num == fd_scan`); para cada entrada, `os.stat(name, dir_fd=fd_scan)` obtiene `(st_dev, st_ino)` reales. Un `ENOENT` sólo se ignora si `os.lstat(name, dir_fd=fd_scan)` confirma que el descriptor ya desapareció; cualquier otro `OSError` (`EACCES`, `EPERM`, etc.) produce `UNKNOWN`.
- **`/proc/self/fdinfo/<fd>`:** obligatorio para todo descriptor en `TargetInodes`. Extrae `flags:` octal (`WRITE_OPEN` vs `READ_OPEN`); si falla la lectura o el parseo estando el FD presente, marca `MODE_UNKNOWN` (tratado como bloqueo equivalente a recurso pendiente / `UNKNOWN`).
- **`/proc/self/maps`:** parsea `dev` (`major:minor` hex → `os.makedev`) e `inode` (decimal) en cada línea y cruza `(dev_map, ino_map) in TargetInodes` (con cruce textual secundario sólo aditivo para montajes FUSE/Android). Cualquier fallo de apertura/lectura/formato produce `UNKNOWN`.
- **Tres veredictos mutuamente excluyentes (prohibido `None` o `or []`):**
  1. `OBSERVED_CLEAN`: lectura íntegra de las 3 fuentes sin errores parciales, `0` descriptores no-ancla abiertos y `0` VMAs vivas en `TargetInodes`.
  2. `PENDING_RESOURCES`: $\ge 1$ descriptor abierto no autorizado o VMA viva en `TargetInodes`.
  3. `UNKNOWN`: cualquier error de acceso, enumeración parcial, `MODE_UNKNOWN` o divergencia no resoluble de `st_dev`.
- **Aborto conservador y anclaje (`D1`):** `fd_padre` (`out_base`) y `fd_run` (`run_dir`) se retienen abiertos desde `create_run_dir` (`fd_padre` ancla sólo el componente final en `out_base`, no la cadena desde `/`; `[CDC-6G.1 §3.6]`). En aborto, `ABORT_6G1.json` se crea directamente con `os.open("ABORT_6G1.json", O_WRONLY | O_CREAT | O_EXCL | O_NOFOLLOW, 0o600, dir_fd=fd_run)` tras verificar `fstat(fd_run) == identidad_provisional`, sin reabrir rutas y con `0` llamadas a `unlink`/`rmdir`. El renombrado a `*_aborted` sólo se permite si todos los cierres están en `CLOSED_CONFIRMED` y `/proc == OBSERVED_CLEAN`.

### 3.5 Compuertas de publicación (`gate-1` / `gate-2`) y `renameat2` por motor y por modo
En todo modo que publica directorio:
1. **`gate-1` (sobre `fd_run` y subanclas retenidas, tras cerrar todos los recursos no-ancla incluida `Tee`):** exige todos los registros no-ancla en `CLOSED_CONFIRMED`, `/proc == OBSERVED_CLEAN`, ausencia total de symlinks (`S_ISLNK`), tipos no regulares o entradas ajenas a `L_acept(motor, modo, flags)`, coincidencia exacta de `(st_dev, st_ino)` contra el ledger y cálculo de `SHA-256` bajo ventana estable (`S0 == S1`) de **todos los regulares obligatorios del modo** (`ADJ-08`).
2. **Publicación (`ADJ-09`):** `renameat2(fd_padre, nombre_prov, fd_padre, nombre_final, RENAME_NOREPLACE)` (reintentando sufijos `_r001.._r064` sólo ante `EEXIST`). Si no está disponible o falla con cualquier otro `errno`, aborto cerrado sin llamar jamás a `os.rename()`. Cero borrados posteriores (`5bis` suprimido; `0` `unlink`/`rmdir`/`rmtree`).
3. **`gate-2` (sobre `fd_pub = os.open(nombre_final_efectivo, O_RDONLY | O_DIRECTORY | O_NOFOLLOW, dir_fd=fd_padre)`):** verifica `fstat(fd_pub) == identidad(fd_run)`, `/proc == OBSERVED_CLEAN`, inventario exacto `L_acept` sin symlinks y `sha256_gate2 == sha256_gate1` en todos los regulares obligatorios; finalmente cierra subanclas → `fd_pub` → `fd_run` → `fd_padre` antes de retornar `EXIT_OK`.

**Matriz determinista `L_acept` y compuertas por motor y modo:**

| Motor | Modo | Estado de alcance (`ADJ-01`) | Directorio / Publicación | Regulares obligatorios en raíz (todos con identidad + `SHA-256` en `gate-1`/`gate-2`) | Subárboles condicionales obligatorios (todos con identidad + `SHA-256` cuando su condición es verdadera; ausentes en caso contrario) |
|---|---|---|---|---|---|
| `Hardened` / `EVO` | `full_processing` | **Activo (inicial)** | Sí (`gate-1` → `renameat2` → `gate-2`) | `6`: `analysis.json`, `analysis.txt`, `engine_log.txt`, `input_integrity_6g.json`, `<track_base> SDV.wav`, `<track_base> SDI.wav` | • `--write-all-candidates`: `candidates/individual_<pid>/{<track_base> SDV.wav, <track_base> SDI.wav}` ($\forall$ par) + `candidates/consensus_<m>/{<m> SDV.wav, <m> SDI.wav}` ($\forall m \ne \text{default}$ emitido; en `magnitudes_first` no hay consensos adicionales)<br>• `--keep-masks`: `masks/` con $2N_{\text{pairs}} + 2N_{\text{cons}} + 2$ archivos `.npy`<br>• `--png` $\land$ `vis_status=="OK"`: `png/` con `2` PNG (§5.2) |
| `Hardened` / `EVO` | `analysis_only` | Diferido tras fase inicial | Sí (`gate-1` → `renameat2` → `gate-2`) | `4`: `analysis.json`, `analysis.txt`, `engine_log.txt`, `input_integrity_6g.json` *(prohibidos WAV y `candidates/`)* | • `--keep-masks`: `masks/*.npy` (igual fórmula)<br>• `--png` $\land$ `vis_status=="OK"`: `png/` con `2` PNG |
| `Hardened` / `EVO` | `dry_run` | Activo (sin salida en disco) | **No** (`0` directorios, `0` escrituras) | Ninguno (exige `CLOSED_CONFIRMED` de todos los `InputAnchor` antes de `EXIT_OK`) | Ninguno |
| `Hardened` / `EVO` | `single_pair` | **Bloqueado inicialmente** | Rechazo CLI (`EXIT_VALIDATION=1`) | — | — |
| `MQR` | `full_processing` | **Activo (inicial)** | Sí (`gate-1` → `renameat2` → `gate-2`) | `6`: `SDV.wav`, `SDI.wav`, `analysis.json`, `analysis.txt`, `engine_log.txt`, `input_integrity_6g.json` | • `--write-all-candidates`: `candidates/individual_<pid>/{SDV.wav, SDI.wav}` ($\forall$ par) + `candidates/consensus_<m>/{SDV.wav, SDI.wav}` (los 2 métodos $m \ne \text{default}$)<br>• `--keep-masks`: `masks/` con $2N_{\text{pairs}} + 8$ archivos `.npy`<br>• `--png` $\land$ `vis_status=="OK"`: `png/` con `5` PNG (§5.2) |
| `MQR` | `analysis_only` | Diferido tras fase inicial (contrato definido) | Sí (`gate-1` → `renameat2` → `gate-2`; `M L2457` `full_mode=False`) | `4`: `analysis.json`, `analysis.txt`, `engine_log.txt`, `input_integrity_6g.json` *(prohibidos `SDV.wav`, `SDI.wav` y `candidates/`)* | • `--keep-masks`: `masks/` con $2N_{\text{pairs}} + 8$ archivos `.npy`<br>• `--png` $\land$ `vis_status=="OK"`: `png/` con `5` PNG |
| `MQR` | `dry_run` | Activo (sin salida en disco; `M L2259–2274`) | **No** (`0` directorios, `0` escrituras) | Ninguno (exige `CLOSED_CONFIRMED` de todos los `InputAnchor` abiertos en `probe_file`) | Ninguno |
| `MQR` | `single_file` | **Bloqueado inicialmente** | Rechazo CLI (`EXIT_VALIDATION=1`) | — *(evita además la inconsistencia actual entre `M L2457` `full_mode=False` y el texto de `M L3825`)* | — |

---

## 4. Diferencias específicas `Hardened` / `EVO` / `MQR`

Los tres motores conservan sus arquitecturas DSP y de orquestación separadas, compartiendo únicamente las primitivas de infraestructura de `lectura_segura_6g1`:

### 4.1 `Hardened` (`MOTOR_SEP_SDV-SDI_v3.1.1_Hardened_Final.py`)
- **Contenedores admitidos:** `WAV` y `FLAC` tanto en Mix como en Guías (`H L106`).
- **Alcance de cambios previstos:** migración de las 4 etapas consumidoras de guías (`probe_file` `H L355`, `analyze_alignment` `H L739/L1570`, `analyze_guide_scale` `H L778/L1590`, bucle DSP `H L1695`) y `post_wav_identity` (`H L1461`) a `InputAnchor` + `dir_fd`; fijación de `__file__`/`manifest_path` al arranque (sustituyendo `H L2082–2083`); retiro de `shutil.rmtree` en `H L1994–2000`; bloqueo CLI inicial de `single_pair`.

### 4.2 `EVO` (`MOTOR_SEP_SDV-SDI_EVO.py`)
- **Contenedores admitidos:** `WAV` y `FLAC` en Mix y Guías (`E L106`).
- **Invariantes exclusivos que deben preservarse intactos:**
  1. Suite de validación defensiva `[INJERTO 1]` (`validate_numeric_params`, `validate_cal_params`, `validate_enums`, `validate_pair_uniqueness` en `E L1495–1557`), ejecutada antes de adquirir recursos de salida.
  2. Precedencia `CLI > Manifest > Defaults` (`[PATCH 1]`, `E L2363–2391`).
  3. Tercer orden de consenso `hybrid_asymmetric` (`E L128, L1882–1930`) con `apply_sfumato_smoothing` (`E L936–945`).
  4. Detección de inversión de polaridad (`dot_mg < 0`) en `analyze_guide_scale` (`E L807–817`) al migrar la lectura de guías a `InputAnchor`.

### 4.3 `MQR` (`sdv_sdi_mqr_engine.py`) y demostración estática sobre el retiro de memmaps por defecto
- **Contenedores admitidos (asimetría normativa del spec):** Mix **exclusivamente `WAV`** (`ALLOWED_MIX_EXTENSIONS = (".wav",)` en `M L220`, `validate_mix` `M L617`); Guías **`WAV` y `FLAC`** (`ALLOWED_GUIDE_EXTENSIONS = (".wav", ".flac")` en `M L221`). `InputAnchor` aplicará `allowed=("WAV",)` al Mix y `allowed=("WAV", "FLAC")` a las Guías.
- **Estructura preservada:** doble nivel `run_experiment()` (`M L2205–2442`) + `_run_core()` (`M L2445–2847`), registro de recursos `_new_run_resources()` (`M L1173`), nombres fijos `SDV.wav`/`SDI.wav`, 24 secciones de `analysis.json` (`M L3159–3188`) y `--self-test` (`M L3419–3617`).
- **Correcciones estructurales exclusivas de `MQR`:**
  1. Eliminar la ventana sin registro de `hmix` (`M L2549–2557`) registrando el `InputAnchor` del Mix antes de abrir.
  2. Prohibir `ctx["_recursos_6g1"].pop("memmaps", None)` (`M L2719`) previo a `runner.close()` (`M L2724`): los recursos permanecen en el registro con su estado canónico.
  3. Mantener `close_tee()` estrictamente **antes** de `gate-1` y de `publicar_dir_6g1` (eliminando cierres redundantes posteriores en `M L2436` y asegurando que ninguna escritura en `engine_log.txt` ocurra tras `gate-1`).
- **Demostración estática verificable (retirada de memmaps `.npy` por defecto en `MQR`, `ADJ-05`):**
  La inspección exhaustiva de todas las referencias a `mm` y `masks_dir` en `M L1–3840` demuestra que `mm` es **estrictamente write-only** durante el procesamiento y las métricas:
  1. *Creación:* `M L2468–2485` abre $2N_{\text{pairs}} + 8$ archivos `np.memmap` en `dtype=float32` (`MASK_SAVE_DTYPE`, `M L242`).
  2. *Escritura sin relectura en el bucle chunked:* `M L2613–2616` y `M L2641–2647` sólo asignan slices `mm[...][:, f0:f1] = tensor.astype(np.float32)`. Todos los cálculos acústicos y estadísticos del chunk se ejecutan sobre los tensores `float64` en RAM (`mv`, `masks_list`, `conf_map`, `dis_map`, `consensus`, `mad_map`): `mask_stats_stream_update` (`M L2612, L2639`), `pairwise.update` (`M L2620`), `consensus_cross_diffs_update` (`M L2630`), `conf_accum`/`dis_accum`/`mad_accum` (`M L2632–L2637`), `sdv_stft = mix_stft * mv_c[None, :, :]` y `sdi_stft = mix_stft * mi_c[None, :, :]` (`M L2672–2673`), `ola_sdv.push`/`ola_sdi.push` (`M L2676–2677`) y `runner.metrics.update_freq`/`update_time` (`M L2674, L2683`).
  3. *Cierre y post-proceso:* `M L2715–2719` hace `flush()` y `del mm`; `post_wav_identity` (`M L2729–2732`) lee Mix, `SDV.wav` y `SDI.wav`; `write_reports` (`M L3098–3196`) construye las 24 secciones de `analysis.json` desde acumuladores en RAM sin tocar `masks_dir` (en `stft_configuration.mask_storage_precision` / `mask_save_dtype` se reportará `"none (in-memory float64)"` cuando `not opt.keep_masks` y `"float32"` cuando `opt.keep_masks` esté activo, sin alterar claves de las 24 secciones).
  4. *Único lector existente y `--self-test`:* El único consumidor de `masks_dir` en todo el archivo es `write_pngs` (`M L3629, L3645`), reemplazado bajo `--png` por los acumuladores en RAM de §5.2; y `run_self_test` `T7` (`M L3574–3601`) valida `SDV.wav`, `SDI.wav`, las 24 secciones de `analysis.json` y `SNR > 80 dB`, sin exigir `masks/*.npy`. Por consiguiente, omitir `mm` cuando `not opt.keep_masks` **produce resultados numéricos y archivos `SDV.wav`/`SDI.wav` idénticos bit a bit**.

---

## 5. Política de visualización y máscaras

### 5.1 Reglas generales (`ADJ-05`, `ADJ-06`, `ADJ-07`)
1. **Corrida normal por defecto (`--png` desactivado y `--keep-masks` desactivado):** no se crea `masks/`, no se crea `png/`, no se abre ningún `np.memmap` ni se requiere `matplotlib`.
2. **Independencia de flags:** `--keep-masks` (default `False` en los 3 motores) controla únicamente la persistencia bajo demanda de `masks/*.npy`; `--png` (default `False`) controla únicamente el renderizado diagnóstico de `png/*.png` a partir de acumuladores diezmados en memoria, **sin crear `masks/` ni `.npy`**.
3. **Ausencia de `matplotlib`:** si `not opt.png`, `MATPLOTLIB_OK == False` es completamente inocuo; si `opt.png` es `True` y `MATPLOTLIB_OK == False`, aplica la regla de fallo de visualización no destructivo (§5.3).

### 5.2 Dimensiones exactas de acumuladores PNG y cotas máximas de memoria
Para reproducir **exactamente** las submatrices `arr[::step_r, ::step_c]` actuales sin almacenar matrices `(bins, K)` completas en disco ni en RAM:

- Sea `bins = n_fft // 2 + 1` (para `N_FFT_ALLOWED = (2048, 4096, 8192)`, `bins` $\in \{1025, 2049, 4097\}$) y `K = plan.K` tramas STFT totales:
  - **`Hardened` y `EVO` (`H L2186–2196`, `E L2297–2307`):**
    - Mapas acumulados cuando `opt.png == True`: **2** (`confidence_map`, `model_disagreement_map`), `dtype = float32` (4 bytes).
    - Pasos de diezmado: `step_r = max(1, bins // 512)`, `step_c = max(1, K // 1024)`.
    - Dimensiones exactas de cada acumulador: $R = \lceil \text{bins} / \text{step\_r} \rceil$ y $C = \lceil K / \text{step\_c} \rceil$.
      - Para `N_FFT_ALLOWED` (`bins` $\in \{1025, 2049, 4097\}$): `step_r` $\in \{2, 4, 8\} \implies R = \mathbf{513}$ filas exactas; y para cualquier $K \ge 1$, $C \le \mathbf{2047}$ columnas (máximo alcanzado en $K = 2047$ con `step_c = 1`; para $K \ge 2048$, $C \le 1536$).
      - Cota superior matemática general ($\forall \text{bins}, K \ge 1$): $R \le 1023,\ C \le 2047$.
    - **Memoria máxima de acumuladores (`Hardened` / `EVO`):**
      - En `N_FFT_ALLOWED`: $2 \times 513 \times 2047 \times 4\text{ B} = 8\,400\,888\text{ B} \approx \mathbf{8.01\text{ MiB}}$.
      - Cota teórica absoluta (cualquier `n_fft` $\le 65536$): $2 \times 1023 \times 2047 \times 4\text{ B} = 16\,752\,648\text{ B} \approx \mathbf{15.98\text{ MiB}}$.
  - **`MQR` (`M L3630–3648`):**
    - Mapas acumulados cuando `opt.png == True`: **4** (`consensus_vocal_<default>`, `consensus_instrumental_<default>`, `confidence_map`, `model_disagreement_map`), `dtype = float32` (el 5.º gráfico `model_comparison.png` usa únicamente escalares de `ctx["per_candidate"]`).
    - Pasos de diezmado: `step_r = max(1, bins // 1024)`, `step_c = max(1, K // 1024)`.
    - Dimensiones exactas de cada acumulador:
      - En `N_FFT_ALLOWED`: `step_r` $\in \{1, 2, 4\} \implies R = \mathbf{1025}$ filas exactas y $C \le \mathbf{2047}$ columnas.
      - Cota general: $R \le 2047,\ C \le 2047$.
    - **Memoria máxima de acumuladores (`MQR`):**
      - En `N_FFT_ALLOWED`: $4 \times 1025 \times 2047 \times 4\text{ B} = 33\,570\,800\text{ B} \approx \mathbf{32.02\text{ MiB}}$ (frente a $\sim 1.69\text{ GiB}$ de `np.memmap` actuales para 4 pares y 5 min).
      - Cota teórica absoluta: $4 \times 2047 \times 2047 \times 4\text{ B} = 67\,043\,344\text{ B} \approx \mathbf{63.94\text{ MiB}}$.
  - **Memoria transitoria de renderizado:** se renderiza **una sola figura a la vez** (`figsize=(10,4)` o `(10,5)` a `120 dpi` $\le 1200 \times 600 \times 4\text{ B} \approx 2.75\text{ MiB}$ de lienzo RGBA) cerrándola en `finally: plt.close(fig)`, y los acumuladores se liberan inmediatamente antes de `write_reports`.
  - **Actualización por ventana:** en el chunk `[f0, f1)`, sea `r_off = (-f0) % step_c`; si `r_off < (f1 - f0)`, las columnas `chunk_map[::step_r, r_off::step_c]` se copian en `acc[:, (f0 + r_off)//step_c : (f0 + r_off)//step_c + n_cols]`.

### 5.3 Tratamiento de archivos PNG parciales y orden de registro (`0` `unlink`/`rmdir`)
Para impedir archivos PNG truncados o huérfanos en disco **sin ejecutar jamás `unlink` ni `rmdir` (`18D`, `[CDC-6G.1 §3.2]`)**:
1. **Orden de ejecución:** La fase de visualización se ejecuta **antes** de escribir `analysis.json` y `analysis.txt` (corrigiendo `M L2814–2816` y `H L1917–1920`), para que `analysis.json` refleje el estado real de visualización y ambos informes queden cubiertos por `gate-1`.
2. **Staging íntegro en memoria antes de tocar el filesystem:**
   - Si `not opt.png`: `visualization_status = {"requested": False, "status": "NOT_REQUESTED"}`; no se crea `png/`.
   - Si `opt.png` es `True`: cada figura se serializa primero a un `io.BytesIO` en RAM (`fig.savefig(buf, format="png", dpi=120)`, típicamente $150\text{–}400\text{ KiB}$ por imagen, $< 2\text{ MiB}$ en total) verificando cabecera PNG `\x89PNG\r\n\x1a\n` y longitud $> 64$ bytes.
   - **Si `not MATPLOTLIB_OK` o falla el renderizado/validación de cualquiera de las imágenes en RAM:** se descartan todos los `BytesIO`, **no se crea el subdirectorio `png/` ni ningún archivo en disco (`0` archivos parciales, `0` `unlink`)**, y se registra `visualization_status = {"requested": True, "status": "FAILED", "reason": ..., "audio_processing_affected": False}`.
   - **Sólo si todos los buffers PNG en RAM están completos y validados:** se crea `png/` vía `os.mkdir("png", 0o700, dir_fd=fd_run)` (`fd_png`), y cada imagen se escribe con `O_WRONLY | O_CREAT | O_EXCL | O_NOFOLLOW` + pre-registro en ledger + bucle completo `os.write` + `close` único confirmado; si un `os.write` o `close` en disco fallara por error de E/S del filesystem (p. ej. `ENOSPC`), ese descriptor queda registrado en fallo de E/S de disco y activa el aborto conservador estándar de corrida por fallo del medio de salida. Si todos los cierres son `CLOSED_CONFIRMED`, `visualization_status["status"] = "OK"` y `L_acept` exige exactamente los `2` (`H`/`E`) o `5` (`M`) PNG en `gate-1` y `gate-2`.

---

## 6. Orden de implementación futura

*(Secuencia estrictamente bloqueada hasta autorización expresa de ejecución e implementación).*

1. **Etapa 0 — Pruebas dinámicas controladas de plataforma (§7.2):** ejecutar únicamente cuando se autorice el protocolo de sondas en Linux `x86_64` y Android/Termux `aarch64` para adjudicar entre **B1** y **B2** (`ADJ-02`), caracterizar `renameat2(RENAME_NOREPLACE)` en almacenamiento interno vs FUSE y verificar `/proc/self/{fd,fdinfo,maps}`.
2. **Etapa 1 — Revisión de contrato de código de retorno ante fallo de visualización (`ADJ-07`):** verificar contra scripts/arneses llamadores si el estado `visualization_status == "FAILED"` con audio válido debe retornar `EXIT_OK (0)` o un código dedicado no destructivo.
3. **Etapa 2 — Infraestructura común sin tocar DSP (`W6F`, `A6G`, `A6F`, `LS v2`):**
   - Helpers `os.pread` sin `os.dup` y sello `ObjectStamp6G1` (7 campos con `st_ctime_ns`) en `W6F`, `A6G` y `LS`.
   - Punto de entrada `A6F.analyze_handles(...)` sobre lectores independientes del backend adjudicado.
   - Máquina de 5 estados canónicos, retiro de `m.close()` (`LS L1283–1306`), observabilidad `/proc` separada (`OBSERVED_CLEAN` / `PENDING_RESOURCES` / `UNKNOWN`), compuertas `gate-1`/`gate-2` con `SHA-256` de todos los obligatorios, aborto sobre `fd_run` retenido y `renameat2` sobre `fd_padre` sin fallback a `os.rename()`.
   - Acumulador en memoria acotada y staging `BytesIO` para `--png`.
4. **Etapa 3 — Integración en `Hardened` (`full_processing`, `single_pair` bloqueado) + validación dinámica `FLOW-1..4`.**
5. **Etapa 4 — Integración diferenciada en `EVO` (`full_processing`, `single_pair` bloqueado, preservando `[INJERTO 1]`, `[PATCH 1]`, `hybrid_asymmetric` y chequeo de polaridad).**
6. **Etapa 5 — Integración diferenciada en `MQR` (`full_processing`, `single_file` bloqueado, Mix sólo WAV / Guías WAV+FLAC, corrección de orden `hmix`/`memmaps`/`close_tee`, retiro de `.npy` por defecto y `--keep-masks` opcional).**

---

## 7. `UNKNOWN` y pruebas todavía pendientes

### 7.1 Registro de `UNKNOWN` vigentes (prohibido tratarlos como `PASS`)

| ID | Condición `UNKNOWN` | Consecuencia fail-closed mientras no se resuelva |
|---|---|---|
| **`UNK-01`** | Equivalencia numérica PCM `float64`, propagación de errores de callback y rendimiento de **B1 (`sf_open_virtual`)** con WAV y FLAC en `soundfile`/`libsndfile` sobre Android/Termux `aarch64`. | Impide declarar elegido **B1** (`ADJ-02`). |
| **`UNK-02`** | Comportamiento interno de `libsndfile` en Android/Termux cuando `sf_close` falla sobre un descriptor abierto con **B2 (`sf_open_fd(..., closefd=False)`)** (`R-34`). | Cualquier excepción en `sf_obj.close()` fija `CLOSE_ATTEMPTED_UNCONFIRMED` y fuerza aborto conservador. |
| **`UNK-03`** | Disponibilidad de `renameat2(..., RENAME_NOREPLACE)` vía Bionic/`syscall(276)` bajo `seccomp` de Android y soporte de `RENAME_NOREPLACE` en montajes FUSE/`sdcardfs` (`/storage/emulated/0`). | Cualquier `ENOSYS`/`EINVAL`/`EPERM` aborta cerrado sin publicar (`ADJ-09`, cero fallback a `os.rename()`). |
| **`UNK-04`** | Accesibilidad completa sin `EACCES` de `/proc/self/fd`, `/proc/self/fdinfo/<fd>` y `/proc/self/maps` bajo políticas SELinux de Android 12–16, y coincidencia de `st_dev` entre `fstat()` y `/proc/self/maps` sobre montajes FUSE/passthrough. | Cualquier fallo parcial o divergencia no resoluble produce veredicto `UNKNOWN` en `/proc`, bloqueando publicación y traslado. |
| **`UNK-05`** | Validación empírica del descenso anclado de 2 niveles en `candidates/<grupo>/` (`R-13`) y de la cadena completa `gate-1` → `renameat2` → `gate-2` tras integrar código. | Bloquea declarar cerrada la etapa `6G.1` en producción. |

### 7.2 Clasificación normativa de las sondas de plataforma (pruebas dinámicas controladas)
Se corrige expresamente la terminología previa: las sondas de plataforma **NO son operaciones estrictamente read-only**, sino **Pruebas Dinámicas Controladas de Plataforma**, dado que ejecutan procesos en tiempo de ejecución, reservan descriptores y realizan mutaciones efímeras controladas (`mkdir`, `open(O_CREAT|O_EXCL)`, `renameat2`, `mmap`) dentro de un directorio temporal aislado:

1. **Prueba Controlada `PC-01` (Publicación y FS):** verificar `renameat2(fd_padre, ..., RENAME_NOREPLACE)` ante éxito y colisión `EEXIST` en `$HOME` de Termux (`ext4`/`f2fs`) frente a almacenamiento compartido Android (`/storage/emulated/0` FUSE).
2. **Prueba Controlada `PC-02` (Lectores `SoundFile` B1 vs B2):** verificar en Linux `x86_64` y Termux `aarch64` aislamiento de cursores concurrentes, identidad PCM bit a bit (WAV y FLAC) e inyección controlada de fallo de lectura/cierre para **B1** y **B2**.
3. **Prueba Controlada `PC-03` (Observabilidad `/proc`):** verificar lectura completa de `/proc/self/{fd,fdinfo,maps}` y correspondencia exacta de `(st_dev, st_ino)` en archivos abiertos y mapeados en cada entorno objetivo.

*(Ninguna de las pruebas `PC-01..PC-03` ha sido ejecutada).*

---

## 8. Condiciones de parada y bloqueos restantes

### 8.1 Bloqueos previos antes de escribir código de producción (`.py`)
1. **Bloqueo `B-01` (`ADJ-02` + `PC-02`):** autorización y ejecución de la prueba controlada `PC-02` para adjudicar el backend definitivo de lectores independientes (**B1** vs **B2**).
2. **Bloqueo `B-02` (`PC-01` + `PC-03` en Termux/Android):** autorización y ejecución de `PC-01` y `PC-03` si se requiere habilitar soporte verificado en Termux/Android antes de integrar, o confirmación expresa de ejecutar primero en Linux `x86_64` manteniendo Termux en `UNKNOWN`.
3. **Bloqueo `B-03` (`ADJ-07`):** definición final del código de salida ante `visualization_status == "FAILED"` con audio válido (`EXIT_OK = 0` vs código dedicado no destructivo) tras auditar compatibilidad con scripts/arneses llamadores.
4. **Bloqueo `B-04` (Autorización de fase de código):** orden expresa de Cris / Usuario habilitando la modificación de archivos `.py` conforme al orden de §6.

### 8.2 Condiciones de parada inmediata durante futuras fases
El trabajo deberá detenerse de inmediato e informar sin aplicar workarounds ni fallbacks si en fases posteriores autorizadas ocurre cualquiera de los siguientes eventos:
- discrepancia de SHA-256 en cualquiera de los archivos base de §1.2 antes de iniciar edición;
- cualquier diferencia numérica en salidas de audio `SDV.wav`/`SDI.wav` o métricas DSP atribuible a la capa de lectura/publicación o a la política de visualización;
- indisponibilidad de `renameat2(RENAME_NOREPLACE)` o veredicto `UNKNOWN` de `/proc` en el directorio de salida objetivo;
- necesidad de tocar un modo fuera de `full_processing` sin adjudicación previa.
