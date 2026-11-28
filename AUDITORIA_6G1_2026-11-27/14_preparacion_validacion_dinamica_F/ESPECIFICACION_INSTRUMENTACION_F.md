# FASE 6G.1 — ESPECIFICACIÓN DE INSTRUMENTACIÓN Y EVIDENCIA (HALLAZGO F)

- **Estado del documento:** `ESPECIFICACIÓN PROPUESTA — NO EJECUTADA — PENDIENTE_REVISION_CRIS`
- **Destinatario técnico:** CRIS (ChatGPT)
- **Punto de partida inmutable (R10):** `de20e52d3c099d6c3a5e6c14bc7d04ecf4198953`
- **Fecha:** 2026-11-28 (UTC)

> **NOTA EXPRESA:** Esta especificación define las estructuras de captura, identificadores y algoritmos de correlación que utilizaría el futuro validador dinámico únicamente si CRIS aprueba el diseño. No existe todavía ningún runner ejecutable ni se ha generado evidencia dinámica alguna (`estado = "NOT_EXECUTED"`).

---

## 1. Identificadores únicos de ejecución, caso, fase y recurso

Para impedir colisiones entre ejecuciones, mezclar evidencias de plataformas distintas o confundir archivos temporales homónimos, toda futura ejecución autorizada generará cuatro niveles jerárquicos de identificadores inmutables:

| Identificador | Formato exacto propuesto | Alcance | Propósito de trazabilidad |
|---|---|---|---|
| **`protocol_run_id`** | `f6g1_dynf_<YYYYMMDDTHHMMSSZ>_<plat>_p<sup_pid>_<rand8hex>` (p. ej. `f6g1_dynf_20261128T210000Z_termux_p18420_9f31c2a4`) | Batería completa en una plataforma | Identifica de forma única el directorio temporal raíz de la corrida y el archivo JSON consolidado de evidencia. |
| **`case_run_id`** | `<protocol_run_id>__<case_id>_p<child_pid>` (p. ej. `...__S1_p18437`) | Subproceso aislado de un caso (`S1`..`S8`) | Vincula el PID exacto del proceso hijo cuyos `/proc/<pid>/maps` y `/proc/<pid>/fd` se inspeccionan (`os.getpid() == child_pid`). |
| **`phase_id`** | `F0_PRE`, `F1_OPEN_ALIVE`, `F2_POST_FLUSH_ARR_ALIVE`, `F3_INTERMEDIATE`, `F4_NATURAL_RELEASE`, `F5_DISK_INTEGRITY` | Instantánea puntual dentro de un caso | Ordena monotónicamente (`seq_no = 0..N`) cada fotografía tomada junto con `time.monotonic_ns()`. |
| **`resource_uid` + `inode_key`** | `slot_key` (`"m0".."m3"`), `probe_id` (`0..3`) e `inode_key = "<major>:<minor>:<st_ino>"` (p. ej. `"259:4:1384921"`) | Cada archivo `.npy` creado en `mm` | Clave primaria canónica para cruzar `weakref`, `lstat`, `/proc/<pid>/fd` y `/proc/<pid>/maps` sin depender de cadenas de ruta. |

---

## 2. Datos obligatorios capturados por nivel

### 2.1. Cabecera de entorno y plataforma (`environment_header`)

Se captura una sola vez al iniciar cada subproceso antes de `F1`:

- **Proceso y credenciales:** `pid` (`os.getpid()`), `ppid` (`os.getppid()`), `uid`/`euid` (`os.getuid()`, `os.geteuid()`), `gid`/`egid`, `cwd` (`os.getcwd()`).
- **Intérprete Python:** `sys.version`, `sys.version_info` (`major, minor, micro, releaselevel`), `sys.implementation.name` (debe ser `"cpython"` para acreditar determinismo por `ob_refcnt`), `platform.python_compiler()`, `sys.executable`.
- **NumPy:** disponibilidad (`importlib.util.find_spec("numpy") is not None`), `numpy.__version__` (objetivo del proyecto: `"1.26.4"`), ruta real del paquete cargado (`numpy.__file__`).
- **Sistema operativo, arquitectura y memoria virtual:** `os.uname()` (`sysname`, `nodename`, `release`, `version`, `machine`), `platform.platform()`, `mmap.PAGESIZE`, `mmap.ALLOCATIONGRANULARITY`.
- **Clasificación de plataforma (`platform_class`):**
  - `"termux_android"` si se verifica presencia de entorno Termux/Android (`TERMUX_VERSION` o `PREFIX` bajo `/data/data/com.termux/files/usr` + kernel Android / Bionic libc);
  - `"linux_auxiliary"` en Linux estándar glibc/musl;
  - `"other_unsupported"` en cualquier otro sistema.
- **Capacidades POSIX de inspección anclada:** `supports_scandir_fd = (os.scandir in os.supports_fd)`, `supports_stat_dir_fd = (os.stat in os.supports_dir_fd)`.
- **Estado del recolector cíclico (`gc_baseline`):**
  - `gc_enabled_at_boot`: booleano previo a `gc.disable()`;
  - `gc_enabled_after_disable`: debe ser `False`;
  - `boot_collections_by_gen`: `[g["collections"] for g in gc.get_stats()]` tomado **inmediatamente después** de `gc.disable()`;
  - `gc_callback_installed`: `True`.
- **Aislamiento del directorio temporal (`sandbox_verification`):**
  - `sandbox_dir_realpath`, `sandbox_dev_major`, `sandbox_dev_minor`, `sandbox_ino`, `free_bytes_statvfs`, `disjoint_from_repo` (`True` obligatorio).

### 2.2. Registro inicial por recurso `.npy` al abrirse en `F1` (`registered_targets[slot_key]`)

En el momento de crear `mm[slot_key] = open_memmap(path, ...)`:

1. **Identidad en sistema de archivos (`os.lstat(path)` — nunca `os.stat` que seguiría symlinks):**
   - `created_path`: ruta absoluta creada exclusivamente;
   - `is_regular_no_symlink`: `stat.S_ISREG(st.st_mode) and not stat.S_ISLNK(st.st_mode)` (`True` obligatorio);
   - `st_dev`, `dev_major` (`os.major(st.st_dev)`), `dev_minor` (`os.minor(st.st_dev)`), `st_ino`, `st_size`;
   - `inode_key`: `f"{dev_major}:{dev_minor}:{st_ino}"`.
2. **Sonda débil no intrusiva (`probe_id`):**
   - Función hoja efímera `_register_weak_probe(arr)` que extrae:
     * `wr_arr = weakref.ref(arr)` (sin callback);
     * `raw_m = getattr(arr, "_mmap", None)`;
     * `wr_mmap = weakref.ref(raw_m)` si `raw_m is not None` (sin callback);
     * `del raw_m, arr` al retornar la función hoja, guardando en la tabla interna únicamente `(wr_arr, wr_mmap)` indexados por `probe_id` y devolviendo sólo `probe_id: int`.
   - Si `weakref.ref(...)` lanzara `TypeError` en alguna implementación no estándar, no se aborta a ciegas: se registra `weakref_supported = False` y el caso se clasifica conservadoramente como `UNKNOWN`.

### 2.3. Instantánea por fase (`phase_snapshots[seq_no]`)

En cada fase `F0..F5`, una función de muestreo que **no recibe referencias a `arr` ni a `mm`** (recibe únicamente la tabla estática de `registered_targets`) captura atómicamente:

1. **Estado GC en el instante de la toma:**
   - `gc_enabled`: `gc.isenabled()` (debe ser `False`);
   - `collections_by_gen`: `[g["collections"] for g in gc.get_stats()]`;
   - `gc_callback_events_count`: longitud de la lista de eventos capturados por `gc.callbacks` desde `F0` (debe ser `0`).
2. **Lectura completa de `/proc/self/maps` (`maps_observation`):**
   - `status`: `"complete"` | `"incomplete"` | `"unreadable"`;
   - `total_vma_lines`: total de líneas leídas en `/proc/self/maps`;
   - `unparseable_lines`: lista de `{line_no, raw_text}` (debe ser `[]` para `status == "complete"`);
   - `io_error`: `None` o detalle `{exception_type, errno, message}`;
   - Por cada `slot_key` registrado:
     * `vma_count`: número de entradas con `(entry.major, entry.minor, entry.ino) == (dev_major, dev_minor, st_ino)`;
     * `vma_matches`: lista de `{addr_range, perms, offset_hex, dev_str, ino, pathname_raw}` (permite auditar permisos `rw-s` / `r--s` y detectar si hubiera sufijo ` (deleted)`).
3. **Inventario anclado completo de `/proc/self/fd` + `/proc/self/fdinfo` (`fd_observation`):**
   - `complete`: `True` | `False`;
   - `enum_mode`: `"dirfd"` (anclado con `os.open("/proc/self/fd", O_RDONLY | O_DIRECTORY)` + `with os.scandir(dirfd) as it:` + `os.stat(entry.name, dir_fd=dirfd)`) o `"path"` (fallback explícito no anclado si el sistema no soportara `dirfd`);
   - `total_fds_inspected`: entero;
   - `errors`: lista de errores clasificados `{entry_name, phase, classification, exception_type, errno, message, note}` donde `phase in {"enumeracion", "inspeccion", "cierre"}` y `classification in {"DESCRIPTOR_DESAPARECIDO", "DESCRIPTOR_INACCESIBLE", "ERROR_PROCFS", "UNKNOWN_CAUSE"}` (heredando íntegramente las salvaguardas `R1-B`, `R2-B`, `R3-D`, `R4-A`, `R4-B`, `R5-A` y `R6-R3` de `D18-R2`);
   - Por cada `slot_key` registrado:
     * `matched_fds`: lista ordenada de números `fd` cuyo `stat` coincide con `(dev_major, dev_minor, st_ino)`;
     * `fdinfo_details`: para cada `fd` coincidente, lectura de `/proc/self/fdinfo/<fd>` extrayendo `flags_octal`, `accmode` (`"O_RDONLY"` | `"O_WRONLY"` | `"O_RDWR"` | `"UNKNOWN"`), `writable` (`bool | None`) y `mnt_id` (si falla la lectura de `fdinfo` de un `fd` coincidente, se marca `fdinfo_complete = False` -> `UNKNOWN`).
4. **Estado de sondas Python (`python_probes`):**
   - Por cada `slot_key` registrado:
     * `arr_alive`: `bool(wr_arr() is not None)` (evaluado como expresión booleana inmediata `wr_arr() is not None`, **sin ligar jamás el resultado de `wr_arr()` a ninguna variable local** para no revivir ni incrementar temporalmente `ob_refcnt` más allá de la expresión C!);
     * `mmap_alive`: `bool(wr_mmap() is not None)` (misma regla: expresión booleana directa sin asignación a variable local!).

> **Detalle crítico sobre `wr_arr() is not None`:** evaluar directamente `bool(wr() is not None)` evita que una variable local `obj = wr()` mantenga vivo el referente hasta el final del marco de muestreo. CPython evalúa `wr()`, compara identidad contra `None` con `is not` y ejecuta `Py_XDECREF` inmediatamente en el mismo *bytecode* `COMPARE_OP` / `POP_TOP` antes de continuar con la siguiente línea.

---

## 3. Regla exacta de correlación cruzada entre las tres capas

La correlación entre objetos Python, descriptores de archivo y regiones de memoria virtual NO se apoya en nombres de archivo ni rutas de texto, sino en la llave canónica de inodo `inode_key = "<major>:<minor>:<st_ino>"`:

```text
  [Creación exclusiva del archivo temporal m_k.npy]
          |
          +--> os.lstat(path_k)  ========================> inode_key_k = "MAJ:MIN:INO"
          |                                                       |
          +--> open_memmap(path_k) -> arr_k                       | (clave exacta de cruce)
                    |                   |                         |
                    v                   v                         v
            wr_arr_k (H2)       wr_mmap_k (H3)        +-----------+-----------+
                                                      |                       |
                                                      v                       v
                                           /proc/<pid>/maps (H4)    /proc/<pid>/fd (H5)
                                           parseo de col 4 ("MM:mm" os.scandir(dirfd) +
                                           en hex -> int(..., 16))  os.stat(name, dir_fd)
                                           y col 5 (inode decimal)  -> (major, minor, ino)
```

- ** Atención al formato hexadecimal de `dev` en `/proc/<pid>/maps`:** el kernel imprime la cuarta columna de `/proc/<pid>/maps` en **hexadecimal** `MM:mm` (p. ej. `103:04` equivale a `major = 0x103 = 259`, `minor = 0x04 = 4`), mientras que la quinta columna (`inode`) se imprime en **decimal** (`int(inode, 10)`). Confundir base 10 con base 16 en `major:minor` provocaría falsos `0` deterministas en dispositivos NVMe/UFS (`major = 259 = 0x103`) habituales tanto en servidores Linux como en almacenamiento UFS de teléfonos Android/Termux. El parser convierte siempre `major = int(maj_hex, 16)` y `minor = int(min_hex, 16)` y los compara contra `os.major(st.st_dev)` y `os.minor(st.st_dev)`.

### Tabla de coherencia entre capas y diagnóstico automático de anomalías

| `arr_alive` (`H2`) | `mmap_alive` (`H3`) | `vma_count` (`H4`, lectura completa) | `matched_fds` (`H5`, inv. completo, apertura por ruta) | Interpretación técnica inequívoca |
|---|---|---|---|---|
| `True` | `True` | `>= 1` | `[fd_dup]` (`1` fd `O_RDWR`) | Estado **VIVO NORMAL** (`F1`–`F3`, o elemento retenido en `S2`–`S4`, `S6`–`S8`). |
| `False` | `True` | `>= 1` | `[fd_dup]` | **`H2` cumplido pero `H3`–`H5` retenidos:** la raíz `np.memmap` murió, pero una referencia directa al buffer `mmap.mmap` sigue viva (`Caso S5`: `memoryview(arr._mmap)` / `np.frombuffer`). |
| `False` | `False` | **`0`** | **`[]`** | Estado **LIBERADO NATURAL COMPLETO** (`H2` + `H3` + `H4` + `H5` acreditados simultáneamente). Único estado admisible para `PASS` en `F4`–`F5` de `S1`/`S1b`. |
| `False` | `False` | `0` | `[fd_ext]` | Liberación del `mmap` completada (`H2`–`H4`), pero subsiste un descriptor externo abierto fuera de `mmap.mmap` (esperado sólo si el caso abrió explícitamente un `fd` externo; en apertura por ruta `open_memmap(path)` sería anomalía -> **`FAIL`**). |
| `False` | `False` | `>= 1` | Cualquiera | **Contradicción / mapeo residual ajeno a la sonda `wr_mmap`:** otro `mmap` independiente sobre el mismo inodo sigue activo o fallo de desmapeo -> **`FAIL`** (si atribuible al flujo) o **`UNKNOWN`** hasta aislar causa, **nunca `PASS`**. |
| `True` | `False` | Cualquiera | Cualquiera | Estado anómalo (un `np.memmap` vivo cuyo `_mmap` ya murió o era `None`): si `vma_count == 0`, peligro latente de puntero inválido si alguien cerrara `_mmap` externamente -> **`FAIL`**. |

---

## 4. Esquema JSON propuesto para el artefacto de evidencia (NO EJECUTADO)

Cuando CRIS autorice una futura ejecución, los artefactos se escribirían bajo una subcarpeta aditiva nueva con nombres únicos por plataforma, siguiendo este esquema autodocumentado:

```json
{
  "schema": "validacion-dinamica-f-6g1/propuesta-v1",
  "protocol_run_id": "f6g1_dynf_<UTC>_<plat>_p<PID>_<HEX>",
  "authorization_ref": "<commit_o_instruccion_explicita_de_CRIS>",
  "base_commit_r10": "de20e52d3c099d6c3a5e6c14bc7d04ecf4198953",
  "platform_class": "termux_android | linux_auxiliary",
  "global_platform_verdict": "NOT_EXECUTED | PASS | FAIL | UNKNOWN",
  "global_6g1_f_dynamic_status": "PENDIENTE | PASS | FAIL | UNKNOWN",
  "environment_header": {
    "pid": 0,
    "python_version": "...",
    "python_implementation": "cpython",
    "numpy_present": false,
    "numpy_version": null,
    "uname": {},
    "pagesize": 4096,
    "allocation_granularity": 4096,
    "supports_scandir_fd": true,
    "supports_stat_dir_fd": true,
    "gc_baseline": {
      "enabled_after_disable": false,
      "boot_collections_by_gen": [0, 0, 0]
    },
    "sandbox_verification": {
      "sandbox_dir_realpath": "/data/data/com.termux/files/usr/tmp/f6g1_dynf_...",
      "disjoint_from_repo": true,
      "free_bytes_statvfs": 0
    }
  },
  "cases": [
    {
      "case_id": "S1",
      "case_run_id": "...",
      "child_pid": 0,
      "returncode": 0,
      "terminated_by_signal": null,
      "forced_mmap_close_used": false,
      "gc_collections_delta_total": 0,
      "registered_targets": {
        "m0": {
          "probe_id": 0,
          "inode_key": "259:4:100001",
          "dev_major": 259,
          "dev_minor": 4,
          "st_ino": 100001,
          "initial_size": 16512
        }
      },
      "phase_snapshots": [
        {
          "seq_no": 4,
          "phase_id": "F4_NATURAL_RELEASE",
          "t_monotonic_ns": 0,
          "gc_enabled": false,
          "gc_callback_events_count": 0,
          "maps_observation": {
            "status": "complete",
            "total_vma_lines": 0,
            "unparseable_lines": [],
            "io_error": null,
            "by_slot": {
              "m0": { "vma_count": 0, "vma_matches": [] }
            }
          },
          "fd_observation": {
            "complete": true,
            "enum_mode": "dirfd",
            "total_fds_inspected": 0,
            "errors": [],
            "by_slot": {
              "m0": { "matched_fds": [], "fdinfo_details": [] }
            }
          },
          "python_probes": {
            "m0": { "arr_alive": false, "mmap_alive": false }
          }
        }
      ],
      "disk_integrity_f5": {
        "m0": {
          "inode_unchanged": true,
          "sha256_read1": "...",
          "sha256_read2": "...",
          "sha256_stable": true
        }
      },
      "cleanup_summary": {
        "unlinked_owned_files": ["m0", "m1", "m2", "m3"],
        "retained_files_due_to_active_map_or_unknown": [],
        "sandbox_dir_removed": true
      },
      "case_verdict": "NOT_EXECUTED | PASS | FAIL | UNKNOWN",
      "verdict_reason": "..."
    }
  ]
}
```
