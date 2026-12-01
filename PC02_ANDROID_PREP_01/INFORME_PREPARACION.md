# PC-02-ANDROID-PREP-01 — Informe de preparación

**Misión:** PC-02-ANDROID-PREP-01 — preparación documental y revisión estática de la candidata
PC-02 para su validación **futura** en Poco X6 Pro (Android 16 / HyperOS 3, Termux ARM64, `aarch64`).
**Naturaleza:** preparación. **No** se ejecutó la sonda, **no** se ejecutaron pruebas, **no** se
accedió al teléfono, **no** se instaló nada.
**Estado global de los ocho entregables:** `NOT_RUN` en lo dinámico (salvo M-13, `UNKNOWN` por
limitación de plataforma); `COMPLETADO` en lo documental.
**Revisión vigente:** PC-02-ANDROID-PREP-05 — corrige los dos puntos pendientes de PREP-04
(propagación del código de la sonda en C6 e inventario de directorios en C7), commit base `b1c8cf8…`.
Siguen vigentes las correcciones H-01…H-04 de PREP-04.

---

## 1. Resumen ejecutivo

1. La candidata `1.5.0-at01r4` (SHA-256 `a340b099…b266`) es **estáticamente portable** a Termux:
   sólo usa biblioteca estándar, no requiere privilegios, no usa APIs exclusivas de glibc y su
   sintaxis es compatible con CPython ≥ 3.6 (el entorno objetivo declara 3.14.x).
2. El riesgo real **no está en la sonda, sino en la pila de dependencias**: Termux empaqueta
   `python` (3.14.10), `python-numpy` (2.5.5) y `libsndfile` (1.2.2 con FLAC), pero **no**
   `cffi` ni `soundfile`. `soundfile` llega por rueda pura de PyPI; `cffi` exige compilación local
   (no hay rueda Android) y el toolchain disponible en el dispositivo es `UNKNOWN`.
3. El **descubrimiento de `libsndfile`** por parte de `soundfile` (ruta empaquetada →
   `find_library` → `dlopen("libsndfile.so")`) es el punto más frágil; se resuelve o se diagnostica
   en el preflight con pruebas de carga no destructivas.
4. El **almacenamiento compartido** (`/storage/emulated/0`, FUSE) es la segunda fuente de
   incertidumbre: identidad de inodos y `fsync` pueden no ser acreditables. Por eso el protocolo
   hace del **almacenamiento privado de Termux** la ejecución primaria y del compartido un bloque
   **opcional y separado**.
5. La **ausencia de fugas** no es demostrable en Android con los medios actuales (`mallinfo2` no
   existe en Bionic): ese criterio queda `UNKNOWN` por diseño, no por fallo de la prueba.
6. La candidata **aisla B1 y B2** con límites de excepción independientes: un fallo de B1 no impide
   el resultado de B2. No existe opción para ejecutar sólo una alternativa (propuesta P-01, **no
   implementada**).
7. **No se declara PC-02 validado. No se declara ganador entre B1 y B2. No se autoriza Fase 0.**
   La adjudicación corresponde a Cris y al usuario.

---

## 2. Entregables

| # | Fichero | Contenido | Estado |
| --- | --- | --- | --- |
| 1 | `INFORME_PREPARACION.md` | este documento: alcance, hallazgos, trazabilidad, límites | completado |
| 2 | `PROTOCOLO_TERMUX.md` | bloques P0–P5, estructura de sesión, paradas, evidencia | completado |
| 3 | `MATRIZ_PASS_FAIL_UNKNOWN.md` | criterios objetivos M-01…M-18, agregación, inferencias prohibidas | completado |
| 4 | `COMANDOS_TERMUX_PROPUESTOS.md` | bloques C0–C9, con `set -e`, guardas y prohibiciones | completado (no probado en Android) |
| 5 | `ANALISIS_COMPATIBILIDAD_ANDROID.md` | dependencias, APIs, almacenamiento, revisión estática de R4 | completado |
| 6 | `RIESGOS_Y_CONDICIONES_ABORTO.md` | riesgos R-01…R-20, abortos A-01…A-14, `UNKNOWN` U-01…U-08 | completado |
| 7 | `RESULTADOS.json` | resultados legibles por máquina, con estado `NOT_EXECUTED` | completado |
| 8 | `SHA256SUMS.txt` | hashes de los siete documentos anteriores | completado |

---

## 2bis. Correcciones de esta revisión (C-01…C-05)

| Hallazgo de Cris | Defecto | Corrección aplicada | Documentos |
| --- | --- | --- | --- |
| **C-01** | el protocolo usaba una ruta local no acreditada (`~/SDV-SDI_SGM`) | se elimina toda ruta inventada; C0-PREP crea un fichero de rutas que **el usuario** rellena (`PC02_CAND`, `PC02_BASE`, `PC02_CONGELADA` opcional); C0 valida tipo, ausencia de enlaces, versión `1.5.0-at01r4`, SHA-256 y blob de la candidata, y SHA-256 + blob de la congelada si está; candidata ausente ⇒ **`NOT_READY`** sin descargar nada; la carpeta de documentación **no** se presume repositorio | `COMANDOS_TERMUX_PROPUESTOS.md` (A.2, C0-PREP, C0), `PROTOCOLO_TERMUX.md` §1–§3, `ANALISIS_COMPATIBILIDAD_ANDROID.md` §2, `RIESGOS_Y_CONDICIONES_ABORTO.md` (R-21, A-15, U-09) |
| **C-02** | C7 sólo sellaba `privado/` y `json/` | C7 pasa a sellar `privado/ json/ logs/ registro/`, detecta entradas inesperadas y **aborta**, prohíbe `\|\| true` y no sobrescribe (**superado por PREP-03**, que sustituye `diff` por comparación byte a byte y traslada el estado a `registro/control/sellado_estado.txt`, §2ter) | `COMANDOS_TERMUX_PROPUESTOS.md` C7, `PROTOCOLO_TERMUX.md` §2/§3/§7, `RIESGOS_Y_CONDICIONES_ABORTO.md` (R-22, A-17, A-18) |
| **C-03** | la matriz decía «todas `NOT_RUN`» pero el JSON daba `UNKNOWN` en M-12/M-13 | semántica explícita `UNKNOWN` (evaluado, sin evidencia suficiente o limitación acreditada) frente a `NOT_RUN` (no intentado); M-12 pasa a `NOT_RUN` (medible, no intentado) y M-13 queda `UNKNOWN` con clase `LIMITACION_CONOCIDA_DE_PLATAFORMA`; nueva §2bis como espejo exacto del JSON | `MATRIZ_PASS_FAIL_UNKNOWN.md` §0/§2/§2bis/§6, `RESULTADOS.json` |
| **C-04** | se afirmaba que ningún bloque invoca `main()`, pero C5 ejecuta `--plan` | §B distingue importación, CLI, `--plan` y ejecución real; C5 declara que **entra en `main()`** por su primera rama, con acreditación estática y comprobaciones posteriores (`privado/`/`json/` vacíos, versión y estado); si no se acredita, C5 queda `NOT_RUN` | `COMANDOS_TERMUX_PROPUESTOS.md` §B y C5, `PROTOCOLO_TERMUX.md` §3/§8, `ANALISIS_COMPATIBILIDAD_ANDROID.md` §6.2, `RIESGOS_Y_CONDICIONES_ABORTO.md` (R-23) |
| **C-05** | C6 no verificaba precondiciones de forma explícita | C6 comprueba nombre de sesión, resolución sin enlaces, existencia y tipo de `privado/ json/ logs/ registro/`, resolución interna de `privado/` y `json/`, presencia/SHA-256/versión de la candidata y ausencia de `resultado.json`/`run.txt`; **no crea ni corrige nada**; si falta algo, aborta antes de invocar | `COMANDOS_TERMUX_PROPUESTOS.md` C6, `RIESGOS_Y_CONDICIONES_ABORTO.md` (A-16) |

## 2ter. Correcciones PREP-03 (C-01…C-05 de la auditoría sobre PREP-02)

| Hallazgo | Defecto real | Corrección | Documentos |
| --- | --- | --- | --- |
| **C-01** | C7 ejecutaba `find` dos veces: el universo podía diferir entre pasadas (los `.err` de la pasada 1 aparecían después) y `listado.txt`/`hashes.diff` se referenciaban antes de existir | C7 reescrito: **lista congelada** del universo antes de las pasadas; **todo el aparato de sellado en `registro/control/`**, excluido por construcción; dos pasadas sobre la misma lista en memoria; comparación byte a byte; `FAIL_ENUMERACION` vía `onerror` (que por defecto silencia); `FAIL_VACIO` si el universo está vacío; sin `find`, sin `rm`, sin `mv` | `COMANDOS_TERMUX_PROPUESTOS.md` C7, `PROTOCOLO_TERMUX.md` §2/§3/§7, `ANALISIS_COMPATIBILIDAD_ANDROID.md` §6.3 |
| **C-02** | `[ ! -e ]` no detecta enlaces simbólicos **rotos** | todas las evidencias se crean con `crear_exclusivo` (`O_CREAT\|O_EXCL\|O_NOFOLLOW`); la comprobación previa pasa a ser informativa; se documenta qué garantiza `O_EXCL` y qué **no** es atómico; no se usa `set -C` | idem §A.6 y bloques C0-PREP, C1–C8 |
| **C-03** | precondiciones de C6 incompletas | C6 exige base permitida, sesión **hija directa** con prefijo `fase0_pc02_`, los cuatro directorios con tipo/enlace/resolución física, destinos vacíos, **evidencia previa legible** (6 ficheros) y **ausencia** de `resultado.json`, `run.txt`, `run_rc.txt` y `registro/control/` | `COMANDOS_TERMUX_PROPUESTOS.md` C6, `RIESGOS_Y_CONDICIONES_ABORTO.md` A-19/A-20 |
| **C-04** | C0 decía verificar el blob Git pero sólo comparaba SHA-256 | `ids_de` calcula `sha256`, `git_blob` (`sha1("blob <n>\0"+datos)`) y `bytes`; `verificar` compara **ambos** para la candidata (`e62f5530…0c51`) y para la congelada (`6a07dbdc…8618`); si no se puede calcular, **aborta** (A-21) | `COMANDOS_TERMUX_PROPUESTOS.md` C0, `MATRIZ_PASS_FAIL_UNKNOWN.md` §5 |
| **C-05** | nombres de evidencia con y sin sufijo temporal | tabla canónica única (§A.4) con **nombres fijos**; `logs/plan_rc.txt` y `logs/run_rc.txt` separan códigos de salida; PROTOCOLO §7 y MATRIZ §5 usan los mismos nombres | `COMANDOS_TERMUX_PROPUESTOS.md`, `PROTOCOLO_TERMUX.md`, `MATRIZ_PASS_FAIL_UNKNOWN.md` |

**Estado de estas correcciones:** documental y sintáctico. C7 y los helpers **no se han ejecutado**:
su comportamiento en ejecución es `NOT_RUN` (y su portabilidad a bionic, `UNKNOWN`).

## 2quater. Correcciones PREP-04 (H-01…H-04 de la auditoría sobre PREP-03)

| Hallazgo | Defecto real | Corrección | Documentos |
| --- | --- | --- | --- |
| **H-01** | C7 escribía en `registro/control/` sin crear el directorio: el primer `os.open` habría fallado con `ENOENT` | C7 hace explícito el orden: validar sesión y cuatro directorios → comprobar que `control/` no existe **ni como enlace roto** → `mkdir` **exclusivo** → confirmar directorio real y resolución física → sólo entonces congela, hashea e inventaría. Si `mkdir` falla, aborta **sin** intentar escribir control | `COMANDOS_TERMUX_PROPUESTOS.md` C7 (pasos 1–4 y tabla) |
| **H-02** | `rcsonda=${PIPESTATUS[0]}; rchelper=${PIPESTATUS[1]}`: la primera asignación ya reemplaza el arreglo, así que `rc_helper` valía siempre 0 | captura del **arreglo completo** en una sola orden, `set +e` alrededor del pipeline, restauración de `errexit` según `$-`, extracción posterior de `[0]`/`[1]`, registro de ambos códigos y aborto si `rc_helper≠0` (A-24 si no se pueden capturar) | `COMANDOS_TERMUX_PROPUESTOS.md` C6 + §B.2 |
| **H-03** | un fichero creado o borrado tras congelar el inventario no se detectaba | **inventario final** con las mismas reglas y exclusión `registro/control/**`: nuevos, eliminados/renombrados, cambios de `(size, mtime_ns, mode)`, cambios de tipo y enlaces ⇒ `FAIL_INVENTARIO*`; `OK` sólo si es idéntico; comprobación lo más tarde posible; concurrencia declarada como limitación | `COMANDOS_TERMUX_PROPUESTOS.md` C7 (H-03 y limitaciones), `PROTOCOLO_TERMUX.md` §3/§6 |
| **H-04** | ninguna barrera impedía ejecutar el protocolo fuera de Termux o como root | **barrera obligatoria** (§A.5) en los diez bloques, antes de leer configuración o crear nada: `PREFIX` con forma `*/com.termux/files/usr`, directorio real, `PREFIX/bin`, `HOME == dirname(PREFIX)/home`, `id -u` numérico ≠ 0; aborta con A-22/A-23 y no deja evidencia | `COMANDOS_TERMUX_PROPUESTOS.md` §A.5, `PROTOCOLO_TERMUX.md` P0, `RIESGOS_Y_CONDICIONES_ABORTO.md` R-26 |

**Estado de estas correcciones:** sintáctico y de revisión estática. Ni la barrera, ni C6, ni C7 se
han ejecutado: su comportamiento real es `NOT_RUN` (y su portabilidad a bionic, `UNKNOWN`).

## 2quinquies. Correcciones PREP-05 (auditoría de Cris sobre PREP-04)

| Hallazgo | Defecto real | Corrección | Documentos |
| --- | --- | --- | --- |
| **H-02** | C6 registraba `resultado_sonda=NO_PASS` pero **terminaba en `0`**: éxito falso con sonda fallida | se escriben los códigos **originales** y las etiquetas `resultado_sonda`/`resultado_global` en `logs/run_rc.txt`; si `rc_run≠0`, C6 hace `exit "$rcsonda"` (mismo código, sin normalizar) y no queda sentencia ejecutable después; fallo de la evidencia obligatoria ⇒ A-19, nunca PASS | `COMANDOS_TERMUX_PROPUESTOS.md` §C6 y §B.2; `PROTOCOLO_TERMUX.md` P2; `MATRIZ_PASS_FAIL_UNKNOWN.md` §5 |
| **H-03** | el inventario no registraba directorios: los **vacíos** eran invisibles y su creación/borrado/renombrado no se detectaba | inventario con **tipo explícito** (`file`/`dir`) y orden determinista; directorios registrados en el congelado y en **ambas** pasadas (`directorios_1.txt`, `directorios_2.txt`); comparación de existencia y de `mtime_ns`/`mode` (sin `st_size`, que depende del FS); nuevos `FAIL_INESTABLE_DIRECTORIOS` y `FAIL_LSTAT`; enlaces siguen sin seguirse | `COMANDOS_TERMUX_PROPUESTOS.md` §C7; `PROTOCOLO_TERMUX.md` P4 y §7; `MATRIZ_PASS_FAIL_UNKNOWN.md` §5; `RIESGOS_Y_CONDICIONES_ABORTO.md` R-28 |

**Estado de estas correcciones:** revisión estática y sintáctica. Ni C6 ni C7 se han ejecutado: su
comportamiento sigue siendo `NOT_RUN`, y la ejecución en el dispositivo sigue sin autorización.

## 3. Hallazgos

Clase: `DOCUMENTED_FACT` (D), `EXPERIMENTAL_RESULT` (E), `THEORETICAL_DEDUCTION` (T),
`HYPOTHESIS` (H), `UNKNOWN` (U). Gravedad: C/A/M/B.

| ID | Hallazgo | Clase | Grav. | Dónde se trata |
| --- | --- | --- | --- | --- |
| F-01 | `cffi` no está empaquetado en Termux y PyPI no publica ruedas Android: instalarlo implica compilación local | D (ausencia) / H (viabilidad) | C | Análisis §3.1–3.2 |
| F-02 | `soundfile` tampoco está empaquetado; la rueda `py2.py3-none-any` es pura y delega en la libsndfile del sistema | D | A | Análisis §3.2 |
| F-03 | Si se instala la rueda `manylinux` de `soundfile`, su `libsndfile_arm64.so` está enlazada a glibc y fallará (o será insegura) en Bionic | D (contenido de la rueda) / T (consecuencia) | C | Análisis §3.2, R-02 |
| F-04 | El orden de carga de libsndfile es `_soundfile_data` → `find_library` → `dlopen("libsndfile.so")`; en Termux los dos primeros pueden fallar | D (código) / T | M | Análisis §3.3 |
| F-05 | `libsndfile` de Termux incluye FLAC (`libflac`, `libogg`, `libvorbis`, `libopus`) ⇒ el formato FLAC sería soportado | D | B | Análisis §3.1 |
| F-06 | `numpy` sólo puede venir de `python-numpy` (2.5.5) del repositorio de Termux: no hay rueda Android | D | A | Análisis §3.2 |
| F-07 | `mallinfo2` no existe en Bionic: la medición de fugas usada en AT-01-R4 no es aplicable en el dispositivo | D (glibc) / T | A | Matriz M-13, R-12 |
| F-08 | `fsync` sobre FUSE y la estabilidad de `(st_dev, st_ino)` en `/storage/emulated/0` son inciertos | H / U | M | Análisis §5, R-04/R-05 |
| F-09 | La instrumentación de `flush` en R4 actúa sobre la instancia y degrada con seguridad si la versión de `soundfile` no la admite (nunca produce `PASS` falso) | D (código) | B | Análisis §6, R-20 |
| F-10 | B1 y B2 están aislados por `_run_isolated_alternative_boundary`, que captura sólo `Exception`: `KeyboardInterrupt`/`SystemExit` se propagan | D | B | Protocolo §6, Matriz M-07..M-09 |
| F-11 | No hay opción para ejecutar sólo B1 o sólo B2; si el proceso muere, no hay JSON parcial | D | M | Análisis §6.1 (P-01) |
| F-12 | `--json-out` exige directorio vacío y usa `O_EXCL`: re-ejecutar en el mismo árbol es imposible por diseño (protege la evidencia) | D | B | Protocolo §2, R-08 |
| F-13 | La ejecución exige ruta canónica, sin symlinks, vacía y bajo `fase0_`, con protección de inodos (`_protected_inodes_nofollow`) | D | B | Protocolo §2, A-07..A-10 |
| F-14 | El entorno objetivo (versiones reales de Python, `soundfile`, `cffi`, `libsndfile`, ABI) es `UNKNOWN` hasta que el usuario lo registre | U | A | Análisis §1, Preflight C3/C4 |
| F-15 | El almacenamiento compartido requiere `termux-setup-storage` (acción del usuario) y es opcional en el protocolo | D / U | B | Análisis §5, C8 |

---

## 4. Qué haría falta para poder declarar PC-02 validado

1. **Entorno acreditado:** ejecución de C3 y C4 en el dispositivo, con versiones reales registradas
   (Python, `numpy`, `soundfile`, `cffi`, `libsndfile`, ABI) y carga de libsndfile demostrada.
2. **Ejecución autorizada** de la sonda sobre un directorio privado vacío, con `--plan` previo y
   log completo.
3. **JSON conforme a la matriz**, con B1 y B2 evaluados por separado en WAV y FLAC, diferencias PCM
   exactamente `0.0`, `close_states` confirmados y artefactos con identidad acreditada.
4. **Evidencia sellada:** hashes estables en dos pasadas, listado del árbol, árbol intacto.
5. **Criterios `UNKNOWN` enumerados** con la evidencia que falta (fugas, idempotencia,
   interrupciones), sin convertirlos en aprobados.
6. **Sellado completo** (C7) sin entradas inesperadas ni inestabilidad de hashes.
7. **Adjudicación de Cris** con el usuario.

Sin los seis puntos, el estado máximo es `UNKNOWN`.

---

## 5. Trazabilidad

### 5.1. Referencias

| Referencia | Identidad |
| --- | --- |
| Repositorio | `arielwilliam1986-source/SDV-SDI_SGM` |
| Rama | `arena/745dadaf-sdv-sdi-sgm` |
| Commit base (AT-01-R4) | `359bc06a591b4c142f4ea54c0979778f093817c5` |
| Commit base de esta revisión | `b1c8cf871b2874c0752abc09b3ce96ee11c7ea1b` (PC-02-ANDROID-PREP-04) |
| Candidata revisada | `AT01_R4/candidata/sonda_pc02_soundfile_io_at01r4.py`, `1.5.0-at01r4`, SHA-256 `a340b099630ebb5ba6884a698a934d2040b666e4dac1effb14cb545e6dd7b266` |
| Fuente congelada | `herramientas/fase0_termux_6g1/sonda_pc02_soundfile_io.py`, SHA-256 `428f43e669471504a7e53d2ca57869c300f23659e113fc3f5f49479c7105081f`, blob `6a07dbdc…8618` — **intacta** |
| Artefactos históricos | `AT01_R2/`, `AT01_R3/`, `AT01_R4/` — **no modificados** |

### 5.2. Ficheros consultados (sólo lectura)

- `AT01_R4/candidata/sonda_pc02_soundfile_io_at01r4.py` (lectura completa por secciones:
  validación de rutas, ancla de entrada, B1, B2, escritura de fixtures, referencia PCM,
  evaluación independiente, `--plan`, `main`).
- `AT01_R4/tests/common_at01_r4.py`, `AT01_R4/tests/leak_probe_h3a.py` (para determinar que
  `mallinfo2` y `/proc/self/fd` son herramientas de la suite, no de la sonda).
- `AT01_R4/RESULTADOS.json`, `AT01_R4/INFORME_AT01_R4.md`, `AT01_R4/ANALISIS_*.md` (contexto de
  estados y políticas de cierre ya demostradas en Linux).
- Código instalado de `soundfile` 0.12.1 y 0.14.0 (lógica de carga de libsndfile, `close()`,
  `flush()`, `__setattr__`).

### 5.3. Fuentes externas (2026-12-01, reloj del contenedor de preparación)

- `https://api.github.com/repos/termux/termux-packages/contents/packages/python/build.sh?ref=master`
- `https://api.github.com/repos/termux/termux-packages/contents/packages/python-numpy/build.sh?ref=master`
- `https://api.github.com/repos/termux/termux-packages/contents/packages/libsndfile/build.sh?ref=master`
- `https://api.github.com/repos/termux/termux-packages/git/trees/master?recursive=1`
- `https://pypi.org/pypi/soundfile/json`, `https://pypi.org/pypi/cffi/json`,
  `https://pypi.org/pypi/numpy/json`

### 5.4. Entorno de preparación

| Elemento | Valor |
| --- | --- |
| Contenedor | Linux x86_64, núcleo 6.1.158+, glibc 2.36 |
| Python de trabajo | 3.11.2 (tres entornos: `cffi` 2.0.0/2.1.0/2.1.1, `soundfile` 0.12.1/0.14.0, `libsndfile` 1.2.0/1.2.2) |
| Fecha (reloj del contenedor) | 2026-12-01, UTC |
| Uso de este entorno | lectura de código y de metadatos; **nada** de él se extrapola como evidencia Android |

### 5.5. Ficheros creados en esta misión

`PC02_ANDROID_PREP_01/{INFORME_PREPARACION.md, PROTOCOLO_TERMUX.md,
MATRIZ_PASS_FAIL_UNKNOWN.md, COMANDOS_TERMUX_PROPUESTOS.md, ANALISIS_COMPATIBILIDAD_ANDROID.md,
RIESGOS_Y_CONDICIONES_ABORTO.md, RESULTADOS.json, SHA256SUMS.txt}`.
Ningún otro fichero del repositorio se modificó; no se generó ZIP; no se modificaron documentos
anteriores.

---

## 6. Límites de la preparación

1. **Sin ejecución:** no se ejecutó la candidata, ni su `main()`, ni `--plan`, ni la suite, ni el
   `leak_probe`. Los bloques C0-PREP–C8 son propuestas no probadas (sólo `bash -n`).
2. **Sin dispositivo:** modelo, sistema, ABI y versiones reales son `UNKNOWN`.
3. **Sin instalaciones:** no se verificó que `cffi` compile en Termux ni que la rueda pura de
   `soundfile` localice libsndfile.
4. **Sin medición de fugas:** el criterio M-13 queda `UNKNOWN` por ausencia de `mallinfo2` en Bionic.
5. **Sin pruebas de interrupción en el dispositivo:** `KeyboardInterrupt`/`SystemExit` quedan
   `NOT_RUN` hasta una prueba autorizada.
6. **Los comandos de `COMANDOS_TERMUX_PROPUESTOS.md` no se han ejecutado en Android.** Sólo se
   verificó su sintaxis con `bash -n` (y la compilación de los scripts Python de C0 y C4), lo que no
   demuestra comportamiento.
7. **Sin rutas acreditadas:** la ruta real de la candidata en el dispositivo la declara el usuario;
   hasta entonces C0 no puede ejecutarse y el protocolo queda en `NOT_READY`.
8. **Sellado no ejercitado:** C7 se ha diseñado y verificado sólo sintácticamente; no se ejecutó
   sobre ninguna sesión, así que su salida `OK` y su comportamiento real son `NOT_RUN`.
9. **Creación exclusiva no ejercitada:** la semántica de `O_EXCL` frente a enlaces es
   `DOCUMENTED_FACT` POSIX, pero no se probó en el sistema de archivos del dispositivo (`UNKNOWN`).
10. **Barrera no ejercitada:** las comprobaciones de Termux (`PREFIX`, `HOME`, `id -u`) son
    estáticas; no se ejecutaron en el dispositivo (`U-12`).
11. **Captura de códigos e inventario final no ejercitados:** las correcciones de PREP-04 y PREP-05
    están razonadas y compiladas, no ejecutadas; su comportamiento es `NOT_RUN`.
12. **Inventario de directorios no ejercitado:** la detección de directorios vacíos creados o
    borrados entre pasadas depende de `mtime_ns`/`mode` observados; no se probó en el sistema de
    archivos del dispositivo (`UNKNOWN`).
13. **Propagación del código de salida no ejercitada:** `exit "$rcsonda"` es correcto por
    construcción, pero no se ha observado una ejecución real con sonda fallida.

---

## 7. Declaraciones explícitas

- **No** se ejecutó PC-02 ni ninguna prueba dinámica, en Linux ni en Android.
- **No** se declara validación dinámica de nada.
- **No** se declara PC-02 validado, ni en Termux ni en el dispositivo.
- **No** se declara vencedor entre B1 y B2.
- **No** se autoriza Fase 0.
- **No** se modificó la fuente congelada, la candidata R4 ni los artefactos AT01_R2/R3/R4.
- **No** se instalaron ni actualizaron dependencias.
- **No** se tocó el teléfono.
- Las propuestas P-01…P-05 son **enunciados**, no cambios implementados.
- La adjudicación final corresponde a **Cris y al usuario**.
