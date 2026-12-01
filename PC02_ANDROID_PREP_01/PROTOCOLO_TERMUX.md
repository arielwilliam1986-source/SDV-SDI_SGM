# PC-02-ANDROID-PREP-01 — Protocolo de validación en Android 16 / Termux ARM64

**Estado:** protocolo **propuesto**. No ejecutado. Ninguna parte de este documento ha sido
probada en Android ni en Termux; los comandos están en `COMANDOS_TERMUX_PROPUESTOS.md`.
**Estado de ejecución:** `NOT_EXECUTED` — ningún bloque P0–P5 ni los bloques C0–C8 se han ejecutado;
todos los criterios dinámicos siguen en `NOT_RUN` (salvo M-13, `UNKNOWN`).
**Candidata:** `AT01_R4/candidata/sonda_pc02_soundfile_io_at01r4.py`, versión `1.5.0-at01r4`,
SHA-256 `a340b099630ebb5ba6884a698a934d2040b666e4dac1effb14cb545e6dd7b266`.
**Base:** commit `359bc06a591b4c142f4ea54c0979778f093817c5` (AT-01-R4);
preparación revisada en `d60babe51a962fd019c98b860ed3701750f1e4f7` (PC-02-ANDROID-PREP-01).
**Revisión vigente:** PC-02-ANDROID-PREP-05 (correcciones de la auditoría sobre PREP-04: propagación
del código de la sonda en C6 —sin éxito falso cuando la sonda falla— e inventario de **directorios**,
incluidos los vacíos, en las dos pasadas y en el inventario final de C7). Siguen vigentes las
correcciones H-01…H-04 de PREP-04.
**Prohibido en esta misión:** ejecutar la sonda, su `main()`, pruebas, instalaciones o cualquier
acción sobre el teléfono. Este documento describe **lo que se hará después**, con autorización.

---

## 0. Principios del protocolo

1. **Un directorio de sesión por ejecución**, creado para la prueba, vacío y bajo `$HOME` o bajo
   `/storage/emulated/0`, con prefijo `fase0_`.
2. **Nada se sobrescribe.** Todos los ficheros se crean con `O_CREAT|O_EXCL`; el JSON se escribe
   con `O_EXCL` en un directorio vacío.
3. **Nada se borra.** No hay limpieza automática ni manual destructiva dentro del protocolo; los
   artefactos se conservan para inspección (`MANUAL_ONLY_CONSERVED_FOR_INSPECTION`).
4. **Sin privilegios elevados.** Nunca `sudo`, `su` ni root; nunca cambios de configuración de
   Android o de Termux.
5. **Sin instalaciones durante la ejecución.** Cualquier dependencia se instala **antes**, en una
   sesión autorizada aparte, y sus versiones quedan registradas.
6. **Paradas explícitas entre bloques.** Cada bloque es un comando independiente; el operador
   decide si continúa.
7. **Una ejecución, un registro.** La salida estándar del proceso se guarda íntegra en un log;
   el JSON se conserva aparte.
8. **Ante la duda, se detiene y se conserva.** Ningún estado incierto se “arregla” con limpieza.

---

## 1. Roles y autorizaciones

| Rol | Responsabilidad |
| --- | --- |
| Usuario (dueño del Poco X6 Pro) | declara las **rutas reales** en `$HOME/.pc02_rutas.env` (candidata y raíz), ejecuta los comandos en Termux, decide continuar o detener, custodia los artefactos |
| Cris | adjudica el resultado final; autoriza ejecución real, instalaciones y cualquier repetición |
| Arena | prepara y documenta; no ejecuta nada en el dispositivo |

**Autorización mínima para ejecutar:** aprobación explícita de Cris para (a) ejecutar la sonda y
(b) instalar dependencias, si hicieran falta. Sin (a) el protocolo se detiene tras el preflight.

**Rutas:** el protocolo **no asume ninguna ruta local**. La ubicación de la candidata, de la fuente
congelada (opcional) y la raíz de la sesión las declara el usuario en `$HOME/.pc02_rutas.env`
(`PC02_CAND`, `PC02_CONGELADA`, `PC02_BASE`). La carpeta de documentación registrada por el usuario
**no** se presume repositorio Git ni contenedora de la candidata. Si la candidata no está disponible
en Termux, el protocolo se detiene con **`NOT_READY`** y **no** la descarga ni la instala.

---

## 2. Estructura de directorios de una sesión

```
$PC02_BASE/fase0_pc02_<UTCYYYYMMDDTHHMMSSZ>/   # raíz de sesión (creada por C1)
├── privado/                                   # --dir-privado: DEBE estar VACÍO al ejecutar
├── json/                                      # --json-out: DEBE estar VACÍO al ejecutar
├── logs/                                      # preflight, plan, ejecución, dependencias
└── registro/                                  # sesión, entrada, listado, hashes, estado del sellado

/storage/emulated/0/fase0_pc02_<UTC>/          # SÓLO si se autoriza el bloque compartido
├── compartido/                                # --dir-compartido: DEBE estar VACÍO
├── json/  logs/  registro/
```

`$PC02_BASE` es exactamente `$HOME` (Termux privado) o `/storage/emulated/0` (compartido): la sonda
exige que la sesión sea un **hijo directo** de una de esas raíces y que su nombre empiece por
`fase0_`. No se contemplan otros niveles ni otras raíces.

**Sellado:** C7 sella `privado/`, `json/`, `logs/` y `registro/`, y **aborta** si aparece cualquier
otro directorio en la raíz de sesión. El universo se **congela** en una lista de rutas antes de las
dos pasadas, y todos los artefactos del sellado viven en `registro/control/`, que queda **fuera del
universo por construcción** (así no hay autorreferencia ni contaminación entre pasadas).

Reglas:

- El nombre de la raíz **debe** empezar por `fase0_` (lo exige la candidata para el primer
  componente bajo `$HOME` y bajo `/storage/emulated/0`).
- `privado/`, `json/` y `compartido/` deben existir y estar **vacíos** antes de la ejecución; la
  sonda rechaza el destino si no lo están (comportamiento esperado, no un fallo de la prueba).
- `logs/` y `registro/` **no** son validados por la sonda y pueden contener ficheros antes de
  ejecutar. Nunca se pasan como `--dir-*` ni como padre de `--json-out`, pero **sí** se sellan en C7.
- `registro/control/` lo crea **C7** (y sólo C7), en modo exclusivo; su existencia previa es un
  aborto (A-19). Contiene el aparato de sellado y no forma parte del universo hasheado.
- No se crean directorios adicionales (ni `entrega/`): si el operador añade alguno, C7 lo detecta y
  se niega a declarar el sellado hasta que se incorpore explícitamente.
- Cada repetición usa una **raíz nueva** con timestamp distinto. No se reutiliza una raíz usada.

---

## 3. Bloques del protocolo

Cada bloque es un comando del documento de comandos, con su descripción previa, control de errores
y criterio de parada.

### Bloque P0 — Barrera de entorno y verificación estática de artefactos (sin ejecutar nada)

- **Barrera obligatoria** (§A.5 de los comandos), ejecutada **antes** de leer la configuración o
  crear cualquier fichero, directorio o registro: `PREFIX` con forma `*/com.termux/files/usr`,
  directorio real, `PREFIX/bin` presente, `HOME == dirname(PREFIX)/home`, y `id -u` numérico distinto
  de 0. Si el entorno es ambiguo o contradictorio ⇒ **aborto A-22/A-23**, sin crear evidencias.
- Toda creación de ficheros usa creación **exclusiva** (`O_CREAT|O_EXCL|O_NOFOLLOW`), de modo que un
  nombre existente —incluido un **enlace simbólico roto**— hace fallar el bloque en vez de
  sobrescribirse.

- C0-PREP (una vez, manual): el usuario crea `$HOME/.pc02_rutas.env` y escribe **su** ruta real de
  la candidata (y, si procede, de la fuente congelada) y la raíz de sesión.
- C0: valida rutas absolutas, tipos, ausencia de enlaces simbólicos, versión `1.5.0-at01r4`,
  SHA-256 de la candidata (`a340b099…b266`) y blob Git (`e62f5530…0c51`); si `PC02_CONGELADA` está
  definida, verifica su SHA-256 (`428f43e6…5081f`) y su blob (`6a07dbdc…8618`).
- Comprobar que se está en Termux y **no** en root.
- **No** importa módulos de audio ni crea directorios.
- **Parada:** hash o versión distinta ⇒ **ABORTO**; candidata ausente ⇒ **`NOT_READY`** (no se
  descarga ni se instala nada).

### Bloque P1 — Preflight del entorno (sólo lectura)

- `getprop` de modelo, versión de Android, SDK y ABI; `uname -a`; `python -VV`; `$PREFIX`;
  `id -u`; espacio libre en `$HOME`.
- Diagnóstico de dependencias: versiones de `numpy`, `soundfile`, `cffi`, `libsndfile`,
  presencia de `soundfile._ffi`/`_snd`, ruta del módulo, presencia de `_soundfile_data`, y prueba
  de carga de `libsndfile.so` por nombre y por ruta absoluta.
- Diagnóstico de capacidades: `os.pread`, `os.scandir` con descriptor, `os.O_DIRECTORY`,
  `os.O_NOFOLLOW`, `os.O_CLOEXEC`, soporte de `dir_fd`.
- Verificación del destino: existe, está vacío, es canónico, no contiene enlaces simbólicos en sus
  componentes y no está dentro de carpetas de música, proyectos ni repositorios.
- **Parada:** si `soundfile` no importa, si falta `libsndfile` o si el destino no cumple, el
  protocolo se detiene y el resultado es `UNKNOWN` (dependencia) o `ABORTADO` (destino), según la
  tabla de `RIESGOS_Y_CONDICIONES_ABORTO.md`. **No se instala nada aquí.**

### Bloque P2 — Ejecución privada (requiere autorización de Cris)

- `--plan` primero. **Precisión (C-04):** este modo **entra en `main()`** y ejecuta su primera rama
  (`build_plan_description()` + `return 0`); no importa `numpy`/`soundfile`, no abre audio y no
  escribe en disco. C5 lo acredita estáticamente y comprueba a posteriori que `privado/` y `json/`
  siguen vacíos. Si esa acreditación no se cumple, C5 queda **PENDIENTE (`NOT_RUN`)** y no se ejecuta.
- Ejecución real: `--ejecutar-sonda-fase0 --dir-privado <…>/privado --json-out <…>/json/resultado.json`.
- La salida estándar y de error se guarda en `logs/`.
- Código de salida registrado explícitamente en `logs/run_rc.txt` (`rc_run`, `rc_helper`) con las
  etiquetas derivadas `resultado_sonda`/`resultado_global`; **C6 termina con el código original de la
  sonda** cuando éste no es 0 (0 = PASS agregado; 1 = no PASS o dependencia ausente; 2 = falta
  `--dir-*`), y sólo usa 1 para sus propios abortos técnicos.
- **Parada:** al terminar (éxito o no). **No** se borra nada; **no** se reintenta en la misma raíz.

### Bloque P3 — Ejecución compartida (opcional, requiere autorización específica)

- Sólo si P1 acreditó acceso a `/storage/emulated/0` y Cris lo autoriza.
- Raíz propia con timestamp nuevo; `--dir-compartido` apunta a su subdirectorio vacío.
- **Parada:** un fallo aquí **no** invalida P2; se registra como `UNKNOWN` o `FAIL` del bloque.

### Bloque P4 — Recolección y sellado de toda la evidencia (sólo lectura + registro)

- Detección de entradas inesperadas en la raíz de sesión (si las hay ⇒ **aborto**, nada queda fuera
  del manifiesto por descuido).
- **Creación exclusiva** de `registro/control/` (`mkdir`), con confirmación de que es un directorio
  real y de que se resuelve dentro de la sesión.
- **Congelación del universo**: lista única de rutas relativas ordenada, más los metadatos de los
  ficheros (`size`, `mtime_ns`, modo) y de los **directorios** (`mtime_ns`, modo; **no** su `size`,
  que depende del sistema de archivos y no identifica su contenido) antes de cualquier pasada.
- Dos pasadas de SHA-256 **sobre esa misma lista** y, en cada pasada, registro de los directorios
  (`directorios_1.txt`, `directorios_2.txt`), con comparación byte a byte entre manifiestos y entre
  registros de directorios.
- **Inventario final** con las mismas reglas para ficheros **y directorios**, incluidos los vacíos:
  nuevos, eliminados/renombrados, cambios de metadatos, cambios de tipo y enlaces ⇒
  `FAIL_INVENTARIO*`; `OK` sólo si es idéntico al congelado.
- Listado tipado (`file`/`dir`) por ruta y estado final escrito lo más tarde posible.
- Comparación de los tamaños observados con `generated_artifacts[].size_bytes` del JSON.
- Registro del resultado en `registro/control/sellado_estado.txt` (`OK` o motivo del fallo).
- **Parada:** al terminar. **No** se mueve, renombra ni elimina nada; un fallo de listado o de
  hashing **no** se declara integridad `PASS`.

### Bloque P5 — Cierre documental

- Informe de sesión: versiones, hashes, estado por criterio (matriz), incidencias.
- Declaración explícita de lo que queda `UNKNOWN`/`NOT_RUN`.
- Custodia de los artefactos hasta la revisión de Cris.

---

## 4. Qué produce la ejecución (esperado, según el código)

En una ejecución correcta, dentro de `privado/` la sonda crea:

```
pc02_run_<UTCYYYYMMDDTHHMMSSZ>_<pid>/
├── sintetico_pc02.wav     # 44100 Hz, 2 canales, 4096 frames, FLOAT (float32)
└── sintetico_pc02.flac    # 44100 Hz, 2 canales, 4096 frames, PCM_16
```

y el JSON de resultados en `json/resultado.json`, con esta estructura de primer nivel:
`probe_id`, `probe_name`, `probe_version`, `timestamp_utc`, `platform`, `dependencies`,
`cleanup_policy`, `locations.{termux_privado,android_compartido}`, `status`.
Cada localización contiene `by_format.{WAV,FLAC}.{B1,B2}` con `status`, `phases`, `close_states`,
`max_abs_diff_reader1/2`, `teardown_errors`; y `generated_artifacts` con `st_dev`, `st_ino`,
`size_bytes` e `identity_confirmed`.

`DOCUMENTED_FACT`: nombres, formatos y estructura proceden del código de la candidata; no de una
ejecución en el dispositivo.

---

## 5. Reglas de interpretación (resumen; detalle en la matriz)

- **PASS** sólo si los campos objetivos de la matriz lo respaldan (diferencias PCM exactamente 0,
  fases `OK`, cierres confirmados, artefactos con identidad acreditada).
- **FAIL** si hay evidencia de incumplimiento (diferencia ≠ 0, fase `ERROR`, cierre no confirmado,
  excepción ordinaria escapada).
- **UNKNOWN** si el entorno no permite verificar (dependencia ausente, identidad no acreditable,
  medición de fugas no disponible, interrupción externa).
- **NOT_RUN** si el criterio no se ejecutó.
- La ausencia de error visible **no** demuestra ausencia de fugas.
- **No** se declara ganador entre B1 y B2: la sonda devuelve `winner_declared: null` y la
  adjudicación es de Cris/usuario.

---

## 6. Puntos de parada y reanudación

| Punto | Se puede detener | Reanudación |
| --- | --- | --- |
| tras P0 | sí | repetir P0 en la misma raíz (sólo lectura) |
| tras P1 | sí | P1 es sólo lectura: repetir sin efectos |
| tras P2 | sí | **no** se repite P2 en la misma raíz; nueva raíz con nuevo timestamp |
| tras P3 | sí | igual que P2, con su propia raíz |
| tras P4 | sí | P4 es sólo lectura: repetible |

**Concurrencia (declarado):** dos recorridos y dos pasadas **no** son un *snapshot* atómico; el
protocolo no bloquea el sistema de archivos ni garantiza inmunidad a escrituras de terceros. Por eso
la comprobación final se hace lo más tarde posible y `sellado=OK` significa «pasadas idénticas **e**
inventario final idéntico», no «nada cambió nunca».

**Fallo de B1 y B2 en la misma ejecución:** la candidata ejecuta B1 y B2 con límites de excepción
independientes; un `FAIL` de B1 no impide evaluar B2 y ambos quedan registrados
(`DOCUMENTED_FACT` del código). La limitación es que **no existe** una opción para ejecutar sólo
B1 o sólo B2: si el proceso muere a mitad, no hay resultado parcial en el JSON (sólo el log de
stdout). Propuesta P-01 en `ANALISIS_COMPATIBILIDAD_ANDROID.md` §6.1, **no implementada**.

---

## 7. Evidencia de la sesión (nombres canónicos, sin sufijos temporales)

Los nombres son **fijos y únicos** (tabla canónica en `COMANDOS_TERMUX_PROPUESTOS.md` §A.4). La
unicidad entre ejecuciones la aporta la raíz de sesión `fase0_pc02_<UTC>`; **no** existen variantes
con `<ts>`, y ningún bloque escribe un nombre ya existente.

| Evidencia | Productor | Contenido |
| --- | --- | --- |
| `registro/sesion.txt` | C1 | sesión, base y hora UTC |
| `registro/entrada.txt` | C2 | rutas y SHA-256 de candidata y congelada |
| `logs/preflight.txt` | C3 | dispositivo, Termux, intérprete, espacio |
| `logs/dependencias.txt` | C4 | versiones y capacidades POSIX |
| `logs/plan.txt` | C5 | salida del modo planificación |
| `logs/plan_rc.txt` | C5 | `rc_plan=<n>` |
| `logs/run.txt` | C6 | stdout+stderr de la sonda |
| `logs/run_rc.txt` | C6 | `rc_run=<n>`, `rc_helper=<n>`, `resultado_sonda=…`, `resultado_global=…` |
| `json/resultado.json` | sonda | informe de resultados |
| `registro/control/sellado_lista.txt` | C7 | universo congelado (rutas relativas ordenadas) |
| `registro/control/sellado_metadatos.txt` | C7 | inventario congelado con tipo: ficheros (`size`, `mtime_ns`, modo) y directorios (`mtime_ns`, modo) |
| `registro/control/hashes_1.txt` | C7 | manifiesto de la pasada 1 |
| `registro/control/hashes_2.txt` | C7 | manifiesto de la pasada 2 |
| `registro/control/inventario_final.txt` | C7 | inventario final de ficheros y directorios |
| `registro/control/directorios_1.txt` | C7 | directorios registrados en la pasada 1 |
| `registro/control/directorios_2.txt` | C7 | directorios registrados en la pasada 2 |
| `registro/control/directorios.diff` | C7 (sólo si inestable) | diferencia de directorios entre pasadas |
| `registro/control/discrepancias.txt` | C7 (sólo si difiere) | nuevos / eliminados / cambiados |
| `registro/control/hashes.diff` | C7 (sólo inestable) | diferencia entre pasadas |
| `registro/control/listado.txt` | C7 | listado tipado (`file`/`dir`) con metadatos y ruta |
| `registro/control/raiz_inesperada.txt` | C7 (sólo si hay entradas extra) | entradas no previstas |
| `registro/control/errores.txt` | C7 (sólo si falla) | detalle del fallo |
| `registro/control/sellado_estado.txt` | C7 | `sellado=OK` o `FAIL_*` |
| `privado/pc02_run_<UTC>_<pid>/` | sonda | `sintetico_pc02.wav`, `sintetico_pc02.flac` |

Todo ello se conserva; el protocolo no incluye ningún borrado, ni sobrescritura, ni renombrado.

## 8. Qué **no** hace este protocolo

- No instala ni actualiza paquetes.
- No ejecuta la sonda ni el modo `--plan` en esta misión; C5 sólo está acreditado estáticamente
  (y, cuando se autorice, entra en `main()` por la rama de planificación, sin efectos en disco).
- No ejecuta PC-01 ni PC-03.
- No usa audio real: sólo WAV/FLAC sintéticos generados por la propia sonda.
- No ejecuta motores SDV/SDI.
- No modifica la fuente congelada, ni `main`, ni los artefactos AT01_R2/R3/R4.
- No modifica variables globales de Android ni la configuración de Termux.
- No declara PC-02 validado ni autoriza Fase 0.
- No mide fugas de memoria: en Android no existe `mallinfo2` (glibc); ese criterio queda `UNKNOWN`
  salvo que se autorice una herramienta alternativa.
