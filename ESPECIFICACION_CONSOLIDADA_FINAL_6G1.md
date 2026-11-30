# Especificación Consolidada Final — Etapa 6G.1

- **Repositorio:** `arielwilliam1986-source/SDV-SDI_SGM`
- **Commit base de código verificado:** `8a9c4c52373b7e31a1909f0df11cab4eadab7fad` (documento base previo: `dfc56d13615b61f9851455af20eaea221e715b90`)
- **Rama documental de sesión:** `arena/745dadaf-sdv-sdi-sgm` (separada de `main`)
- **Estado normativo:** Especificación documental consolidada final (con las cinco correcciones puntuales de Cris incorporadas). Cero cambios en archivos `.py`, cero cambios DSP o de comportamiento de motores, cero ejecución de motores, pruebas o sondas.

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
| **ADJ-05** | Máscaras `.npy` en `MQR` | **Proponer no persistir máscaras `.npy` por defecto** en `MQR` a partir de la evidencia estática de §4.3, **sujeto obligatoriamente a validación dinámica comparativa (`UNK-06` / `PC-04`) que demuestre que no se altera el procesamiento, las métricas ni el audio `SDV.wav`/`SDI.wav`** (la inspección estática no demuestra equivalencia bit a bit del audio). |
| **ADJ-06** | Opción `--keep-masks` | Se conserva en `Hardened`/`EVO` y se incorpora en `MQR` como bandera explícita de diagnóstico bajo demanda, **desactivada por defecto (`False`) y desacoplada de `--png`** (`--png` nunca activa `--keep-masks`). |
| **ADJ-07** | Fallo de visualización (`--png`) | Se distinguen expresamente ausencia de Matplotlib, error de generación/escritura PNG, PNG parcial/incompleto y fallo de audio/integridad (§5.3). Cuando el audio y todas sus verificaciones son correctos, el fallo visual se registra antes de escribir los informes como **advertencia estructurada no destructiva**, impidiendo publicar PNG parciales y permitiendo publicar el audio válido. **El código de retorno exacto queda pendiente de revisión contra los llamadores externos** (§8). |
| **ADJ-08** | Hashes en compuertas | En `gate-1` y `gate-2` se verifica el `SHA-256` (bajo ventana estable) de **todos los artefactos regulares obligatorios definidos para cada modo efectivo** (§3.5), sustituyendo el alcance parcial histórico de sólo dos archivos. |
| **ADJ-09** | `renameat2(RENAME_NOREPLACE)` | Obligatorio relativo a `fd_padre` acreditado. **Fallo cerrado si no está disponible o devuelve error (`ENOSYS`, `EINVAL`, `EPERM`, etc.); prohibido cualquier fallback silencioso a `os.rename()`.** |

---

## 3. Contratos técnicos corregidos

### 3.1 Adquisición de entradas y contratos candidatos B1 / B2 (cursores independientes)
1. **Prohibición de `os.dup(fd)` para cursores independientes:** `os.dup(fd)` comparte la `struct file` del kernel y su offset `f_pos` (corrigiendo `LS L91–99`, `W6F L282–294`, `A6G L69–80`). Toda lectura interna en Python (hashing `sha_fd_estable_pread`, RIFF/WAVE en `W6F`, bloques `fLaC`/`STREAMINFO` en `A6G`, relecturas y compuertas) utiliza exclusivamente `os.pread(fd, size, offset)` con offset local en espacio de usuario.
2. **Ancla de entrada (`InputAnchor`):** Al iniciar la corrida, cada entrada única (Mix, cada guía vocal/instrumental, `__file__`, `manifest_path`, `spec_json`) se abre con `fd_anchor = os.open(path, O_RDONLY | O_NONBLOCK | O_CLOEXEC)` (permitiendo symlink condicional según `ADJ-03`), verifica `stat.S_ISREG(fstat(fd_anchor).st_mode)`, registra `fd_anchor` en estado `OPEN_OWNED(owner=InputAnchor)`, valida el contenedor (`WAV` o `WAV/FLAC` según §4) y sella `Stamp_0` (§3.2). Los `InputAnchor` de Mix y Guías permanecen abiertos hasta completar la verificación final (§3.2.4).
3. **Contrato Candidato B1 — `PreadVirtualIO` (`SF_VIRTUAL_IO` de `libsndfile`, pendiente de prueba controlada `PC-02`):**
   - **Aislamiento de cursor:** Cada lector instancia `PreadSoundFileView(fd_anchor, locked_size=Stamp_0.st_size)` con estado propio `self._pos: int = 0`, `self._closed: bool = False`, `self._faulted: bool = False`, `self.sticky_error = None` y `self.interrupted: bool = False`. Múltiples vistas concurrentes sobre el mismo `fd_anchor` mantienen cursores independientes en espacio de usuario y leen mediante `os.pread(fd_anchor, n, offset)` sin tocar el `f_pos` del kernel.
   - **Operaciones requeridas por `SF_VIRTUAL_IO` (`libsndfile`):**
     - *Longitud del archivo (`sf_vio_get_filelen`):* devuelve `sf_count_t(locked_size)` fijo e igual a `Stamp_0.st_size` ($\ge 0$), sin consultar tamaño mutable del inodo; si `self._closed` o `self._faulted` es `True`, retorna `-1`. *(Si el binding usa `seek(0, SEEK_END)` para inferir longitud, dicha llamada devuelve igualmente `locked_size` de forma determinista).*
     - *Posicionamiento (`sf_vio_seek(offset, whence)`):* calcula `target` desde `0` (`SEEK_SET`), `self._pos` (`SEEK_CUR`) o `locked_size` (`SEEK_END`). Si `self._closed` o `self._faulted`, si `whence` es inválido o si `target < 0` o `target > locked_size`, no altera `self._pos`, registra `sticky_error` y retorna `-1`. En caso válido asigna `self._pos = target` y retorna `sf_count_t(self._pos)`.
     - *Consulta de posición (`sf_vio_tell`):* retorna `sf_count_t(self._pos)` en `[0, locked_size]`, o `-1` si `self._closed` o `self._faulted`.
     - *Lectura y lecturas parciales (`sf_vio_read(ptr, count)`):* si `count <= 0` o `self._pos >= locked_size` (y no hay fallo previo), retorna `0` (EOF legítimo en `locked_size`). En otro caso calcula `want = min(count, locked_size - self._pos)` e itera en bucle sobre `os.pread(fd_anchor, want - done, self._pos + done)` acumulando lecturas parciales (`0 < len(chunk) < want - done`, reintentando `EINTR`) hasta completar `want`.
     - *Tratamiento diferenciado de EOF y errores:* alcanzar `self._pos == locked_size` produce retorno normal de `0..want` bytes (EOF válido). En cambio, si `os.pread` devuelve `b""` (`0` bytes) cuando `self._pos + done < locked_size` (truncado concurrente respecto de `Stamp_0.st_size`) o lanza `OSError`, se activa `self._faulted = True`, se registra `sticky_error` y el callback retorna `0` sin avanzar más allá de lo leído válidamente.
     - *Escritura (`sf_vio_write`):* prohibida en `B1` (vista de sólo lectura); registra `sticky_error = ("WRITE_FORBIDDEN",)` y retorna `0`.
   - **Frontera segura CFFI (prohibición de cruzar excepciones Python hacia C):** Ninguna excepción Python puede atravesar sin captura el retorno de un callback CFFI hacia `libsndfile` (lo que provocaría *unraisable* en CFFI y que `libsndfile` confunda `0` con EOF limpio). Todo callback envuelve su cuerpo completo en `try ... except BaseException as exc:`: captura `KeyboardInterrupt` en `self.interrupted = True` y cualquier otra excepción en `self.sticky_error` (conservando la primera causa raíz), marca `self._faulted = True` y retorna un entero C válido (`-1` en `get_filelen`/`seek`/`tell`, `0` en `read`/`write`). Al regresar cada llamada de `libsndfile` (`open`, `read`, `seek`, `close`) a Python, el wrapper verifica obligatoriamente `if view.interrupted: raise KeyboardInterrupt` y `if view.sticky_error is not None: raise LecturaVirtualFallida6G1(view.sticky_error)`, aun cuando `libsndfile` no hubiese reportado error.
   - **Ciclo de vida de la vista y de `fd_anchor`:** El `ReaderRecord` retiene referencia fuerte tanto a `view` como al handle `ffi` mientras `SNDFILE*` esté abierto (impidiendo recolección prematura). Su cierre ejecuta en orden: (1) único despacho `sf_obj.close()` (`OPEN_OWNED -> CLOSE_DISPATCHED`); (2) inspección de `view.interrupted` y `view.sticky_error`; (3) `view.close()` (`self._closed = True`, liberación del handle CFFI y borrado de la referencia numérica local sin invocar jamás `os.close(fd_anchor)`). `fd_anchor` permanece bajo propiedad exclusiva de `InputAnchor` hasta superar la Verificación Final (§3.2.4) con todos los lectores hijos cerrados. **Ni la compatibilidad ni el rendimiento de `B1` en Termux están demostrados (`UNK-01`); `B1` y `B2` continúan pendientes de `PC-02`.**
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

### 3.4 Observabilidad `/proc` separada, partición de descriptores y protocolo de aborto
Se reemplazan los barridos actuales (`LS L1063–1127, L1405`) por tres inspecciones separadas cruzadas contra dos conjuntos de identidad mantenidos por la corrida:
- `RunScopeInodes`: unión de (a) todos los `(st_dev, st_ino)` de archivos y directorios propios registrados en el ledger o enumerados por `lstat(..., dir_fd=...)` bajo `run_dir` (y bajo el directorio temporal externo de staging PNG si se usó), y (b) todos los `(st_dev, st_ino)` de entradas registradas en `InputAnchor` (Mix, Guías, `manifest_path`, `__file__`, `spec_json`).
- `ExpectedAnchors[fase]`: mapa exacto `fd_num -> (rol, st_dev, st_ino)` de los únicos descriptores de directorio que el protocolo **exige** mantener abiertos en esa fase:
  - En **`gate-1`**: `fd_padre` (`out_base`), `fd_run` (`run_dir` provisional), más únicamente las subanclas activas según `L_acept` (`fd_masks` si `--keep-masks`; `fd_png` si `--png` $\land$ `vis_status=="OK"`; `fd_candidates` y cada `fd_cand_<grupo>` si `full_processing` $\land$ `--write-all-candidates`).
  - En **`gate-2`**: el conjunto exacto de `gate-1` **más** `fd_pub` (descriptor `O_RDONLY | O_DIRECTORY | O_NOFOLLOW` abierto sobre `nombre_final` en `fd_padre`).
  - En **aborto (previo a traslado opcional)**: únicamente `fd_padre` y `fd_run` (toda subancla se cierra antes).
- **Recursos que deben estar cerrados (`CLOSED_CONFIRMED`) antes de `gate-1` y durante `gate-2`:** el **100 %** de descriptores de escritura (writers WAV, `Tee`/`engine_log.txt`, JSON/TXT, PNG, memmaps) y el **100 %** de descriptores de lectura de archivos regulares (todos los `InputAnchor`, lectores `SoundFile`, lecturas de atribución y descriptores efímeros `fd_h` usados para `SHA-256` antes de evaluar el estado final de la compuerta), así como **0** regiones VMA en `/proc/self/maps` sobre `RunScopeInodes`.

**Inspección de las tres fuentes y clasificación exhaustiva de cada descriptor:**
1. **`/proc/self/fd` y `/proc/self/fdinfo/<fd>`:** se abre `fd_scan = os.open("/proc/self/fd", O_RDONLY | O_DIRECTORY | O_CLOEXEC)` (excluyendo el propio escáner sólo si `fd_num == fd_scan` **y** coincide con `fstat(fd_scan)`). Un `ENOENT` puntual sólo se descarta si `os.lstat(name, dir_fd=fd_scan)` confirma que la entrada ya se cerró. Todo otro descriptor vivo se clasifica en una de cuatro clases disjuntas:
   - **`AUTHORIZED_ANCHOR` (excluido de pendientes):** requiere cumplir **simultáneamente**: (i) `fd_num in ExpectedAnchors[fase]` en estado `OPEN_OWNED`; (ii) `st = os.stat(name, dir_fd=fd_scan)` acredita `S_ISDIR(st.st_mode)` y `(st.st_dev, st.st_ino) == ExpectedAnchors[fase][fd_num]`; (iii) `/proc/self/fdinfo/<fd_num>` es legible y acredita modo `O_RDONLY` (`(flags & O_ACCMODE) == O_RDONLY`); y (iv) al concluir el barrido, **todas** las entradas de `ExpectedAnchors[fase]` fueron halladas y validadas (si falta alguna ancla esperada → fallo cerrado).
   - **`OWNED_PENDING` (recurso propio aún abierto → `PENDING_RESOURCES`):** no es `AUTHORIZED_ANCHOR`, y bien `(st.st_dev, st.st_ino) in RunScopeInodes`, o bien `fd_num` figura en el ledger propio sin estar `CLOSED_CONFIRMED` (cubre cualquier lector o escritor propio residual, con su modo real extraído de `fdinfo`: `WRITE_OPEN`, `READ_OPEN` o `MODE_UNKNOWN`).
   - **`FOREIGN_FD` (descriptor ajeno al ámbito de la corrida → permitido):** `os.stat(name, dir_fd=fd_scan)` concluyó **sin error**, `(st.st_dev, st.st_ino) not in RunScopeInodes`, y `fd_num` no pertenece al ledger propio (p. ej. `0/1/2` de consola, pipes/sockets heredados del intérprete o entorno).
   - **`UNIDENTIFIED_FD` (no verificable → fuerza `UNKNOWN`):** la entrada existe en `lstat` pero `os.stat` falla (`EACCES`, `EPERM`, `EIO`, symlink roto vivo), o pertenece a `RunScopeInodes`/`ExpectedAnchors` y su `/proc/self/fdinfo/<fd_num>` no puede leerse o parsearse (`MODE_UNKNOWN`). **Un descriptor no identificado jamás se asume `FOREIGN_FD`: fuerza `UNKNOWN`.**
2. **`/proc/self/maps`:** parsea `dev` (`major:minor` hex → `os.makedev`) e `inode` (decimal) en cada línea y cruza `(dev_map, ino_map) in RunScopeInodes` (más cruce textual secundario sólo aditivo para FUSE/Android). Cualquier VMA coincidente cuenta como `LIVE_RUN_VMA` (`PENDING_RESOURCES`); cualquier error de apertura, lectura o formato produce `UNKNOWN`.
3. **Tres veredictos mutuamente excluyentes (prohibido `None` o `or []`):**
   - `OBSERVED_CLEAN`: las 3 fuentes fueron verificadas íntegramente sin errores parciales, **no significa cero descriptores absolutos en el proceso**, sino exactamente: inventario completo de `ExpectedAnchors[fase]` verificado + `0` `OWNED_PENDING` + `0` `LIVE_RUN_VMA` + `0` `UNIDENTIFIED_FD`.
   - `PENDING_RESOURCES`: $\ge 1$ `OWNED_PENDING` o $\ge 1$ `LIVE_RUN_VMA`.
   - `UNKNOWN`: `/proc` inaccesible o incompleto, fallo parcial de enumeración/`fdinfo`/`maps`, `UNIDENTIFIED_FD >= 1` o cualquier condición que impida demostrar el estado completo. **Ante `UNKNOWN` (igual que ante `PENDING_RESOURCES`), se bloquea conservadoramente toda publicación y todo traslado del provisional.**
- **Aborto conservador y anclaje (`D1`):** `fd_padre` (`out_base`) y `fd_run` (`run_dir`) se retienen abiertos desde `create_run_dir` (`fd_padre` ancla sólo el componente final en `out_base`, no la cadena desde `/`; `[CDC-6G.1 §3.6]`). En aborto, `ABORT_6G1.json` se crea directamente con `os.open("ABORT_6G1.json", O_WRONLY | O_CREAT | O_EXCL | O_NOFOLLOW, 0o600, dir_fd=fd_run)` tras verificar `fstat(fd_run) == identidad_provisional`, sin reabrir rutas y con `0` llamadas a `unlink`/`rmdir`. El renombrado a `*_aborted` sólo se permite si todos los cierres no-ancla están en `CLOSED_CONFIRMED` y `/proc == OBSERVED_CLEAN` con `ExpectedAnchors["abort"] = {fd_padre, fd_run}`.

### 3.5 Compuertas de publicación (`gate-1` / `gate-2`) y `renameat2` por motor y por modo
En todo modo que publica directorio:
1. **`gate-1` (sobre `ExpectedAnchors["gate-1"]`, tras cerrar todos los recursos no-ancla incluidos `InputAnchor` y `Tee`):** recorre `fd_run` y subanclas con `lstat(..., dir_fd=...)` rechazando symlinks (`S_ISLNK`), tipos no regulares o entradas fuera de `L_acept(motor, modo, flags)`; verifica identidad `(st_dev, st_ino)` contra el ledger y calcula `SHA-256` bajo ventana estable (`S0 == S1`) de **todos los regulares obligatorios del modo** (`ADJ-08`), cerrando cada descriptor temporal `fd_h` de hash **antes** de ejecutar la observación final `/proc`, la cual debe devolver `OBSERVED_CLEAN` exactamente con `ExpectedAnchors["gate-1"]`.
2. **Publicación (`ADJ-09`):** `renameat2(fd_padre, nombre_prov, fd_padre, nombre_final, RENAME_NOREPLACE)` (reintentando sufijos `_r001.._r064` sólo ante `EEXIST`). Si no está disponible o falla con cualquier otro `errno`, aborto cerrado sin llamar jamás a `os.rename()`. Cero borrados posteriores (`5bis` suprimido; `0` `unlink`/`rmdir`/`rmtree`).
3. **`gate-2` (sobre `ExpectedAnchors["gate-2"] = ExpectedAnchors["gate-1"] ∪ {fd_pub}`):** verifica `fstat(fd_pub) == identidad(fd_run)`, inventario exacto `L_acept` sin symlinks, `sha256_gate2 == sha256_gate1` en todos los regulares obligatorios (cerrando cada `fd_h` tras leer) y `/proc == OBSERVED_CLEAN` con `ExpectedAnchors["gate-2"]`; finalmente cierra subanclas → `fd_pub` → `fd_run` → `fd_padre` antes de retornar el código de salida final.

**Matriz determinista `L_acept` y distinción estricta `full_processing` / `analysis_only` / `dry_run`:**

| Motor | Modo | Estado de alcance (`ADJ-01`) | Directorio / Publicación | Regulares obligatorios en raíz (todos con identidad + `SHA-256` en `gate-1`/`gate-2`) | Subárboles condicionales obligatorios (todos con identidad + `SHA-256` cuando su condición es verdadera; ausentes en caso contrario) |
|---|---|---|---|---|---|
| `Hardened` / `EVO` | `full_processing` | **Activo (inicial)** | Sí (`gate-1` → `renameat2` → `gate-2`) | `6`: `analysis.json`, `analysis.txt`, `engine_log.txt`, `input_integrity_6g.json`, `<track_base> SDV.wav`, `<track_base> SDI.wav` | • `--write-all-candidates`: `candidates/individual_<pid>/{<track_base> SDV.wav, <track_base> SDI.wav}` ($\forall$ par) + `candidates/consensus_<m>/{<m> SDV.wav, <m> SDI.wav}` ($\forall m \ne \text{default}$ emitido; en `magnitudes_first` no hay consensos adicionales)<br>• `--keep-masks`: `masks/` con $2N_{\text{pairs}} + 2N_{\text{cons}} + 2$ archivos `.npy`<br>• `--png` $\land$ `vis_status=="OK"`: `png/` con `2` PNG (§5.2) |
| `Hardened` / `EVO` | `analysis_only` | Diferido tras fase inicial | Sí (`gate-1` → `renameat2` → `gate-2`) | `4`: `analysis.json`, `analysis.txt`, `engine_log.txt`, `input_integrity_6g.json` *(cómputo STFT/consenso sin PCM; prohibidos WAV y `candidates/`)* | • `--keep-masks`: `masks/*.npy` (igual fórmula)<br>• `--png` $\land$ `vis_status=="OK"`: `png/` con `2` PNG |
| `Hardened` / `EVO` | `dry_run` | Diferido tras fase inicial | **No** (`H L1550–1556`, `E L1620–1626`: validación + plan en consola) | Ninguno (exige `CLOSED_CONFIRMED` de todos los `InputAnchor` y `/proc == OBSERVED_CLEAN`) | Ninguno |
| `Hardened` / `EVO` | `single_pair` | **Bloqueado inicialmente** | Rechazo CLI (`EXIT_VALIDATION=1`) | — | — |
| `MQR` | `full_processing` | **Activo (inicial)** | Sí: `mqr_run_<stamp>` (`gate-1` → `renameat2` → `gate-2`; cómputo completo + separación OLA + `post_wav_identity`) | `6`: `SDV.wav`, `SDI.wav`, `analysis.json`, `analysis.txt`, `engine_log.txt`, `input_integrity_6g.json` | • `--write-all-candidates`: `candidates/individual_<pid>/{SDV.wav, SDI.wav}` ($\forall$ par) + `candidates/consensus_<m>/{SDV.wav, SDI.wav}` (los 2 métodos $m \ne \text{default}$)<br>• `--keep-masks`: `masks/` con $2N_{\text{pairs}} + 8$ archivos `.npy`<br>• `--png` $\land$ `vis_status=="OK"`: `png/` con `5` PNG (§5.2) |
| `MQR` | `analysis_only` | Diferido tras fase inicial | Sí: `mqr_run_<stamp>` (`gate-1` → `renameat2` → `gate-2`; cómputo completo de máscaras, consenso y métricas MQR **sin escribir PCM WAV**, `M L2457`) | `4`: `analysis.json`, `analysis.txt`, `engine_log.txt`, `input_integrity_6g.json` *(prohibidos `SDV.wav`, `SDI.wav` y `candidates/`)* | • `--keep-masks`: `masks/` con $2N_{\text{pairs}} + 8$ archivos `.npy`<br>• `--png` $\land$ `vis_status=="OK"`: `png/` con `5` PNG |
| `MQR` | `dry_run` | Diferido tras fase inicial (preservación estricta sin alterar comportamiento) | Sí según contrato documental histórico de `dry_run` (`mqr_run_<stamp>` bajo `gate-1` → `renameat2` → `gate-2`, validación + plan **sin cómputo DSP de máscaras ni separación**) *(véase nota de verificación de código en §4.3 y bloqueo `B-05`)* | Informes de plan correspondientes a `dry_run`: `analysis.json`, `analysis.txt`, `engine_log.txt` (y `input_integrity_6g.json` cuando se ejecute guarda de entrada) *(prohibidos `SDV.wav`, `SDI.wav` y `candidates/`)* | **Ninguno** *(al no haber cómputo STFT/máscaras en `dry_run`, quedan prohibidos `masks/` y `png/`)* |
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

### 4.3 `MQR` (`sdv_sdi_mqr_engine.py`), contrato de modos y nivel de evidencia sobre memmaps
- **Contenedores admitidos (asimetría normativa del spec):** Mix **exclusivamente `WAV`** (`ALLOWED_MIX_EXTENSIONS = (".wav",)` en `M L220`, `validate_mix` `M L617`); Guías **`WAV` y `FLAC`** (`ALLOWED_GUIDE_EXTENSIONS = (".wav", ".flac")` en `M L221`). `InputAnchor` aplicará `allowed=("WAV",)` al Mix y `allowed=("WAV", "FLAC")` a las Guías.
- **Estructura y distinción de modos preservada:** doble nivel `run_experiment()` (`M L2205–2442`) + `_run_core()` (`M L2445–2847`), registro de recursos `_new_run_resources()` (`M L1173`), nombres fijos `SDV.wav`/`SDI.wav`, 24 secciones de `analysis.json` (`M L3159–3188`) y `--self-test` (`M L3419–3617`). Se distinguen expresamente:
  - `full_processing`: validación + alineación + escala + cómputo STFT/consenso/métricas MQR + escritura de `SDV.wav`/`SDI.wav` (y `candidates/` opcional) + `post_wav_identity` + informes en `mqr_run_<stamp>`.
  - `analysis_only`: validación + alineación + escala + cómputo completo STFT/consenso/métricas MQR **sin escribir PCM WAV** + informes en `mqr_run_<stamp>`.
  - `dry_run`: validación + plan de ejecución **sin cómputo DSP de máscaras ni separación**. La matriz de §3.5 preserva sin modificación el contrato histórico documentado de `MQR`: creación de `mqr_run_<stamp>` y generación de los informes correspondientes a `dry_run` (sin WAV, `candidates/`, `masks/` ni `png/`). *(Nota de trazabilidad sobre el código en `8a9c4c52…`: en `M L2258–2274` e `INFORME_VALIDACION_6G1.md L211` la rama `MODE_DRY_RUN` retorna antes de `create_run_dir`, habiéndose citado por error `M L2412–2439` en la 2.ª revisión; conforme a la prohibición de introducir cambios de comportamiento sin adjudicación expresa, `dry_run` permanece fuera del alcance inicial `full_processing` y bloqueado por `B-05` frente a cualquier cambio).*
- **Correcciones estructurales exclusivas de `MQR`:**
  1. Eliminar la ventana sin registro de `hmix` (`M L2549–2557`) registrando el `InputAnchor` del Mix antes de abrir.
  2. Prohibir `ctx["_recursos_6g1"].pop("memmaps", None)` (`M L2719`) previo a `runner.close()` (`M L2724`): los recursos permanecen en el registro con su estado canónico.
  3. Mantener `close_tee()` estrictamente **antes** de `gate-1` y de `publicar_dir_6g1` (eliminando cierres redundantes posteriores en `M L2436` y asegurando que ninguna escritura en `engine_log.txt` ocurra tras `gate-1`).
- **Nivel de evidencia sobre la retirada de memmaps `.npy` por defecto en `MQR` (`ADJ-05`):**
  1. *Evidencia estática (sustenta proponer su retirada por defecto sin cambiar fórmulas, cálculos ni DSP):* En `M L1–3840`, `mm` se abre en `M L2468–2485`, recibe asignaciones de escritura `mm[...][:, f0:f1] = tensor.astype(MASK_SAVE_DTYPE)` en `M L2613–2616` y `M L2641–2647` (mientras los cálculos del chunk operan sobre tensores `float64` en RAM: `M L2612, L2620, L2630–L2639, L2672–L2683`), se vacía en `M L2715–2719` y sólo es releído posteriormente por `write_pngs` (`M L3629, L3645`), sin lecturas en `post_wav_identity` (`M L2729–2732`), `write_reports` (`M L3098–3196`) ni `run_self_test` `T7` (`M L3574–3601`).
  2. *Límite de evidencia (prohibido afirmar equivalencia bit a bit estáticamente):* **La inspección estática NO permite afirmar equivalencia bit a bit del audio `SDV.wav`/`SDI.wav` ni de las salidas numéricas.** Esa equivalencia queda clasificada como **`UNKNOWN` (`UNK-06`) y pendiente de validación dinámica comparativa (`PC-04`)** entre corridas con y sin persistencia de `.npy` antes de considerar demostrada `ADJ-05`.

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

### 5.3 Taxonomía de fallos de visualización (`ADJ-07` / `DJ-07`), no publicación de PNG parciales y orden previo a informes/compuertas
Se distinguen de forma estricta cuatro escenarios y su efecto sobre la publicación:

1. **Taxonomía obligatoria de fallos:**
   - **Caso V1 — Ausencia de Matplotlib cuando se solicita `--png` (`MATPLOTLIB_UNAVAILABLE`):** `opt.png == True` y `MATPLOTLIB_OK == False`. No se renderiza ni escribe ningún PNG; el audio verificado permanece válido y publicable (`visualization_status = {"requested": True, "status": "FAILED", "category": "MATPLOTLIB_UNAVAILABLE", "audio_valid": True}`).
   - **Caso V2 — Error de generación o escritura de PNG (`PNG_RENDER_OR_WRITE_ERROR`):** excepción durante `fig.savefig(...)`, fallo al crear el staging de PNG o error `OSError` (`ENOSPC`, `EIO`, etc.) durante `os.open` / `os.write` de cualquier PNG. Si todos los descriptores abiertos del intento visual alcanzan `CLOSED_CONFIRMED`, el fallo no invalida el audio ya verificado (`category = "PNG_RENDER_OR_WRITE_ERROR"`, `audio_valid = True`). *(Única excepción de seguridad de proceso: si el propio `close()` de un descriptor PNG lanza excepción quedando en `CLOSE_ATTEMPTED_UNCONFIRMED` o dejando `OWNED_PENDING`/`UNKNOWN` en `/proc`, aplica bloqueo fail-closed de proceso de §3.3–§3.4).*
   - **Caso V3 — Archivo PNG parcial, truncado o incompleto (`PARTIAL_OR_INCOMPLETE_PNG`):** escritura corta, cabecera `\x89PNG\r\n\x1a\n` o chunk terminal `IEND` ausentes, o discrepancia de longitud/`SHA-256` en disco respecto del buffer renderizado en memoria. **Queda prohibido publicar cualquier PNG parcial dentro de `run_dir_final`**, pero con sus descriptores cerrados (`CLOSED_CONFIRMED`) **no invalida el audio válido** (`category = "PARTIAL_OR_INCOMPLETE_PNG"`, `audio_valid = True`).
   - **Caso V4 — Fallo de procesamiento o integridad del audio (`AUDIO_OR_INTEGRITY_FAILURE`):** cualquier error en validación de entradas, bucle DSP/OLA, cierre de writers WAV, `post_wav_identity`, verificación final de Mix/Guías (§3.2.4), escritura/cierre de informes obligatorios o compuertas `gate-1`/`gate-2`. **Siempre es fatal y bloqueante**: activa aborto conservador (`ABORT_6G1.json`, sin publicar `run_dir_final`, `EXIT_PROCESSING = 2`), con independencia del estado de `--png`.

2. **Mecanismo en dos fases para impedir publicar PNG parciales sin usar `unlink`/`rmdir` (`18D`):**
   - *Fase A (en RAM):* cada gráfico esperado (`2` en `H`/`E`, `5` en `M`) se renderiza primero a `io.BytesIO` verificando firma PNG completa (`\x89PNG\r\n\x1a\n` ... `IEND`) y se calcula su `sha256_mem`. Si ocurre **V1** o falla en RAM (**V2**/**V3**), se descartan los `BytesIO` sin tocar el disco (`png/` nunca se crea).
   - *Fase B (staging aislado fuera de `fd_run` + adjunción atómica):* sólo si el 100 % de los `BytesIO` son válidos, se crea un directorio hermano temporal anclado en `fd_padre` (`nombre_stage_png = f"{nombre_prov}.png_stage"`, `mkdir(..., 0o700, dir_fd=fd_padre)` → `fd_png_stage`, **fuera** de `fd_run`). Cada PNG se crea con `O_WRONLY | O_CREAT | O_EXCL | O_NOFOLLOW` en `fd_png_stage`, se escribe completo, se cierra (`CLOSED_CONFIRMED`) y se reabre con `O_RDONLY | O_NOFOLLOW` verificando `st_size` y `sha256_disk == sha256_mem`.
   - *Decisión atómica:* **únicamente si todos los PNG en `fd_png_stage` están completos, verificados y cerrados**, el directorio completo se incorpora atómicamente a `fd_run` mediante `renameat2(fd_padre, nombre_stage_png, fd_run, "png", RENAME_NOREPLACE)` (`visualization_status["status"] = "OK"`). Si falla cualquier escritura o verificación en `fd_png_stage` (**V2** o **V3**), **`fd_png_stage` jamás se mueve dentro de `fd_run`** (se cierra `fd_png_stage` conservándolo aislado fuera de `run_dir_final`, con `0` llamadas a `unlink`/`rmdir`), dejando `fd_run` completamente libre de `png/` y de archivos parciales.

3. **Orden estricto respecto de informes, compuertas y código de retorno:**
   - Secuencia obligatoria: **(1)** cierre confirmado de writers WAV + `post_wav_identity` + verificación final de entradas (`C5`) → **(2)** ejecución completa de la fase visual anterior produciendo `visualization_status` definitivo (`NOT_REQUESTED` | `OK` | `FAILED:{V1|V2|V3}`) → **(3)** escritura y cierre confirmado de `input_integrity_6g.json`, `analysis.json` (que incluye `visualization_status`) y `analysis.txt`, seguido de `close_tee()` → **(4)** `gate-1` (donde `L_acept` exige `png/` completo si `status == "OK"` y exige ausencia de `png/` si `status in {"NOT_REQUESTED", "FAILED"}`) → **(5)** publicación `renameat2` de `run_dir_final` → **(6)** `gate-2`.
   - **Código de retorno:** el valor exacto a devolver cuando el audio publicado es válido pero `visualization_status["status"] == "FAILED"` permanece **explícitamente pendiente de revisar contra los llamadores externos (`ADJ-07` / `B-03`)**.

---

## 6. Orden de implementación futura

*(Secuencia estrictamente bloqueada hasta autorización expresa de ejecución e implementación).*

1. **Etapa 0 — Pruebas dinámicas controladas de plataforma (§7.2):** ejecutar únicamente cuando se autorice el protocolo de sondas en Linux `x86_64` y Android/Termux `aarch64` para adjudicar entre **B1** y **B2** (`ADJ-02`), caracterizar `renameat2(RENAME_NOREPLACE)` en almacenamiento interno vs FUSE y verificar `/proc/self/{fd,fdinfo,maps}`.
2. **Etapa 1 — Revisión de contrato de código de retorno ante fallo de visualización (`ADJ-07`):** verificar contra scripts/arneses llamadores si el estado `visualization_status == "FAILED"` con audio válido debe retornar `EXIT_OK (0)` o un código dedicado no destructivo.
3. **Etapa 2 — Infraestructura común sin tocar DSP (`W6F`, `A6G`, `A6F`, `LS v2`):**
   - Helpers `os.pread` sin `os.dup` y sello `ObjectStamp6G1` (7 campos con `st_ctime_ns`) en `W6F`, `A6G` y `LS`.
   - Punto de entrada `A6F.analyze_handles(...)` sobre lectores independientes del backend adjudicado.
   - Máquina de 5 estados canónicos, retiro de `m.close()` (`LS L1283–1306`), observabilidad `/proc` separada (`OBSERVED_CLEAN` / `PENDING_RESOURCES` / `UNKNOWN`), compuertas `gate-1`/`gate-2` con `SHA-256` de todos los obligatorios, aborto sobre `fd_run` retenido y `renameat2` sobre `fd_padre` sin fallback a `os.rename()`.
   - Acumulador en memoria acotada y staging en dos fases (`BytesIO` + `png_stage` aislado) para `--png`.
4. **Etapa 3 — Integración en `Hardened` (`full_processing`, `single_pair` bloqueado) + validación dinámica `FLOW-1..4`.**
5. **Etapa 4 — Integración diferenciada en `EVO` (`full_processing`, `single_pair` bloqueado, preservando `[INJERTO 1]`, `[PATCH 1]`, `hybrid_asymmetric` y chequeo de polaridad).**
6. **Etapa 5 — Integración diferenciada en `MQR` (`full_processing`, `single_file` bloqueado, Mix sólo WAV / Guías WAV+FLAC, corrección de orden `hmix`/`memmaps`/`close_tee`, propuesta de retiro de `.npy` por defecto validada mediante `PC-04` y `--keep-masks` opcional).**

---

## 7. `UNKNOWN` y pruebas todavía pendientes

### 7.1 Registro de `UNKNOWN` vigentes (prohibido tratarlos como `PASS`)

| ID | Condición `UNKNOWN` | Consecuencia fail-closed mientras no se resuelva |
|---|---|---|
| **`UNK-01`** | Equivalencia numérica PCM `float64`, propagación de errores de callback y rendimiento de **B1 (`sf_open_virtual`)** con WAV y FLAC en `soundfile`/`libsndfile` sobre Android/Termux `aarch64`. | Impide declarar elegido **B1** (`ADJ-02`). |
| **`UNK-02`** | Comportamiento interno de `libsndfile` en Android/Termux cuando `sf_close` falla sobre un descriptor abierto con **B2 (`sf_open_fd(..., closefd=False)`)** (`R-34`). | Cualquier excepción en `sf_obj.close()` fija `CLOSE_ATTEMPTED_UNCONFIRMED` y fuerza aborto conservador. |
| **`UNK-03`** | Disponibilidad de `renameat2(..., RENAME_NOREPLACE)` vía Bionic/`syscall(276)` bajo `seccomp` de Android y soporte de `RENAME_NOREPLACE` en montajes FUSE/`sdcardfs` (`/storage/emulated/0`). | Cualquier `ENOSYS`/`EINVAL`/`EPERM` aborta cerrado sin publicar (`ADJ-09`, cero fallback a `os.rename()`). |
| **`UNK-04`** | Accesibilidad completa sin `EACCES` de `/proc/self/fd`, `/proc/self/fdinfo/<fd>` y `/proc/self/maps` bajo políticas SELinux de Android 12–16, y coincidencia de `st_dev` entre `fstat()` y `/proc/self/maps` sobre montajes FUSE/passthrough. | Cualquier fallo parcial, `UNIDENTIFIED_FD` o divergencia no resoluble produce veredicto `UNKNOWN` en `/proc`, bloqueando publicación y traslado. |
| **`UNK-05`** | Validación empírica del descenso anclado de 2 niveles en `candidates/<grupo>/` (`R-13`) y de la cadena completa `gate-1` → `renameat2` → `gate-2` tras integrar código. | Bloquea declarar cerrada la etapa `6G.1` en producción. |
| **`UNK-06`** | Equivalencia dinámica comparativa (audio `SDV.wav`/`SDI.wav` y métricas de `analysis.json`) en `MQR` al omitir por defecto los memmaps `masks/*.npy` frente a corrida con `--keep-masks` (`ADJ-05`). | Impide afirmar equivalencia bit a bit del audio sin ejecutar `PC-04` (§4.3). |

### 7.2 Clasificación normativa de las sondas de plataforma y validaciones pendientes (pruebas dinámicas controladas)
Se corrige expresamente la terminología previa: las sondas de plataforma **NO son operaciones estrictamente read-only**, sino **Pruebas Dinámicas Controladas de Plataforma**, dado que ejecutan procesos en tiempo de ejecución, reservan descriptores y realizan mutaciones efímeras controladas (`mkdir`, `open(O_CREAT|O_EXCL)`, `renameat2`, `mmap`) dentro de un directorio temporal aislado:

1. **Prueba Controlada `PC-01` (Publicación y FS):** verificar `renameat2(fd_padre, ..., RENAME_NOREPLACE)` ante éxito y colisión `EEXIST` en `$HOME` de Termux (`ext4`/`f2fs`) frente a almacenamiento compartido Android (`/storage/emulated/0` FUSE), incluyendo la adjunción atómica `png_stage -> png`.
2. **Prueba Controlada `PC-02` (Lectores `SoundFile` B1 vs B2):** verificar en Linux `x86_64` y Termux `aarch64` aislamiento de cursores concurrentes, identidad PCM (WAV y FLAC), contención segura de errores en la frontera CFFI e inyección controlada de fallo de lectura/cierre y rendimiento para **B1** y **B2**.
3. **Prueba Controlada `PC-03` (Observabilidad `/proc`):** verificar lectura completa de `/proc/self/{fd,fdinfo,maps}`, partición `AUTHORIZED_ANCHOR` / `OWNED_PENDING` / `FOREIGN_FD` / `UNIDENTIFIED_FD` y correspondencia de `(st_dev, st_ino)` en cada entorno objetivo.
4. **Prueba Controlada `PC-04` (Validación dinámica comparativa de `MQR` sin memmaps por defecto, `ADJ-05`):** tras integrar en fase autorizada, comparar dinámicamente sobre las mismas entradas las salidas `SDV.wav`, `SDI.wav` y `analysis.json` de `MQR` entre ejecución por defecto (sin `masks/*.npy`) y ejecución con `--keep-masks`.

*(Ninguna de las pruebas `PC-01..PC-04` ha sido ejecutada).*

---

## 8. Condiciones de parada y bloqueos restantes

### 8.1 Bloqueos previos antes de escribir código de producción (`.py`)
1. **Bloqueo `B-01` (`ADJ-02` + `PC-02`):** autorización y ejecución de la prueba controlada `PC-02` para adjudicar el backend definitivo de lectores independientes (**B1** vs **B2**).
2. **Bloqueo `B-02` (`PC-01` + `PC-03` en Termux/Android):** autorización y ejecución de `PC-01` y `PC-03` si se requiere habilitar soporte verificado en Termux/Android antes de integrar, o confirmación expresa de ejecutar primero en Linux `x86_64` manteniendo Termux en `UNKNOWN`.
3. **Bloqueo `B-03` (`ADJ-07`):** definición final del código de salida ante `visualization_status == "FAILED"` con audio válido (`EXIT_OK = 0` vs código dedicado no destructivo) tras auditar compatibilidad con scripts/arneses llamadores.
4. **Bloqueo `B-04` (Autorización de fase de código y validación `PC-04`):** orden expresa de Cris / Usuario habilitando la modificación de archivos `.py` conforme al orden de §6 y la validación comparativa `PC-04` para `MQR`.
5. **Bloqueo `B-05` (Contrato de `dry_run` en `MQR` fuera de `full_processing`):** prohibido alterar el comportamiento de `dry_run` en `sdv_sdi_mqr_engine.py` sin adjudicación expresa de Cris que concilie la discrepancia entre la especificación histórica de informes `dry_run` y el retorno anticipado actual en `M L2258–2274`.

### 8.2 Condiciones de parada inmediata durante futuras fases
El trabajo deberá detenerse de inmediato e informar sin aplicar workarounds ni fallbacks si en fases posteriores autorizadas ocurre cualquiera de los siguientes eventos:
- discrepancia de SHA-256 en cualquiera de los archivos base de §1.2 antes de iniciar edición;
- cualquier diferencia numérica en salidas de audio `SDV.wav`/`SDI.wav` o métricas DSP atribuible a la capa de lectura/publicación o a la política de visualización;
- indisponibilidad de `renameat2(RENAME_NOREPLACE)` o veredicto `UNKNOWN` de `/proc` en el directorio de salida objetivo;
- necesidad de tocar un modo fuera de `full_processing` sin adjudicación previa.
