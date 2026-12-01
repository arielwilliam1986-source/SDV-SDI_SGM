# PC-02-ANDROID-PREP-01 — Informe de preparación

**Misión:** PC-02-ANDROID-PREP-01 — preparación documental y revisión estática de la candidata
PC-02 para su validación **futura** en Poco X6 Pro (Android 16 / HyperOS 3, Termux ARM64, `aarch64`).
**Naturaleza:** preparación. **No** se ejecutó la sonda, **no** se ejecutaron pruebas, **no** se
accedió al teléfono, **no** se instaló nada.
**Estado global de los ocho entregables:** `NOT_RUN` en lo dinámico; `COMPLETADO` en lo documental.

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
6. **Adjudicación de Cris** con el usuario.

Sin los seis puntos, el estado máximo es `UNKNOWN`.

---

## 5. Trazabilidad

### 5.1. Referencias

| Referencia | Identidad |
| --- | --- |
| Repositorio | `arielwilliam1986-source/SDV-SDI_SGM` |
| Rama | `arena/745dadaf-sdv-sdi-sgm` |
| Commit base | `359bc06a591b4c142f4ea54c0979778f093817c5` |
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
   `leak_probe`. Los bloques C0–C8 son propuestas no probadas.
2. **Sin dispositivo:** modelo, sistema, ABI y versiones reales son `UNKNOWN`.
3. **Sin instalaciones:** no se verificó que `cffi` compile en Termux ni que la rueda pura de
   `soundfile` localice libsndfile.
4. **Sin medición de fugas:** el criterio queda `UNKNOWN` por ausencia de `mallinfo2` en Bionic.
5. **Sin pruebas de interrupción en el dispositivo:** `KeyboardInterrupt`/`SystemExit` quedan
   `NOT_RUN` hasta una prueba autorizada.
6. **Los comandos de `COMANDOS_TERMUX_PROPUESTOS.md` no se han ejecutado en Android.** Sólo se
   verificó su sintaxis con `bash -n` (y la compilación del script Python del bloque C4), lo que no
   demuestra comportamiento.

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
