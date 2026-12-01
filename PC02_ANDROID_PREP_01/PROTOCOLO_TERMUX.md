# PC-02-ANDROID-PREP-01 — Protocolo de validación en Android 16 / Termux ARM64

**Estado:** protocolo **propuesto**. No ejecutado. Ninguna parte de este documento ha sido
probada en Android ni en Termux; los comandos están en `COMANDOS_TERMUX_PROPUESTOS.md`.
**Candidata:** `AT01_R4/candidata/sonda_pc02_soundfile_io_at01r4.py`, versión `1.5.0-at01r4`,
SHA-256 `a340b099630ebb5ba6884a698a934d2040b666e4dac1effb14cb545e6dd7b266`.
**Base:** commit `359bc06a591b4c142f4ea54c0979778f093817c5`.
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
| Usuario (dueño del Poco X6 Pro) | ejecuta los comandos en Termux, decide continuar o detener, custodia los artefactos |
| Cris | adjudica el resultado final; autoriza ejecución real, instalaciones y cualquier repetición |
| Arena | prepara y documenta; no ejecuta nada en el dispositivo |

**Autorización mínima para ejecutar:** aprobación explícita de Cris para (a) ejecutar la sonda y
(b) instalar dependencias, si hicieran falta. Sin (a) el protocolo se detiene tras el preflight.

---

## 2. Estructura de directorios de una sesión

```
$HOME/fase0_pc02_<UTCYYYYMMDDTHHMMSSZ>/        # raíz de sesión (creada por el operador)
├── privado/                                   # --dir-privado: DEBE estar VACÍO al ejecutar
├── json/                                      # --json-out: DEBE estar VACÍO al ejecutar
├── logs/                                      # stdout/stderr del preflight y de la ejecución
├── registro/                                  # hashes de entrada, versiones, listados
└── entrega/                                   # (opcional) copia de artefactos para revisión

/storage/emulated/0/fase0_pc02_<UTC>/          # SÓLO si se autoriza el bloque compartido
├── compartido/                                # --dir-compartido: DEBE estar VACÍO
└── ...
```

Reglas:

- El nombre de la raíz **debe** empezar por `fase0_` (lo exige la candidata para el primer
  componente bajo `$HOME` y bajo `/storage/emulated/0`).
- `privado/`, `json/` y `compartido/` deben existir y estar **vacíos** antes de la ejecución; la
  sonda rechaza el destino si no lo están (comportamiento esperado, no un fallo de la prueba).
- `logs/` y `registro/` **no** son validados por la sonda y pueden contener ficheros antes de
  ejecutar. Nunca se pasan como `--dir-*` ni como padre de `--json-out`.
- Cada repetición usa una **raíz nueva** con timestamp distinto. No se reutiliza una raíz usada.

---

## 3. Bloques del protocolo

Cada bloque es un comando del documento de comandos, con su descripción previa, control de errores
y criterio de parada.

### Bloque P0 — Verificación estática de artefactos (sin ejecutar nada)

- Comprobar que la candidata y la fuente congelada tienen los SHA-256 esperados.
- Comprobar que se está en Termux y **no** en root (`id -u` distinto de 0).
- **No** importa módulos de audio ni crea directorios.
- **Parada:** cualquier hash distinto ⇒ **ABORTO** (no se continúa).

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

- `--plan` primero (no importa audio, no toca disco) y se guarda su salida.
- Ejecución real: `--ejecutar-sonda-fase0 --dir-privado <…>/privado --json-out <…>/json/resultado.json`.
- La salida estándar y de error se guarda en `logs/`.
- Código de salida registrado explícitamente (0 = PASS agregado; 1 = no PASS o dependencia
  ausente; 2 = falta `--dir-*`).
- **Parada:** al terminar (éxito o no). **No** se borra nada; **no** se reintenta en la misma raíz.

### Bloque P3 — Ejecución compartida (opcional, requiere autorización específica)

- Sólo si P1 acreditó acceso a `/storage/emulated/0` y Cris lo autoriza.
- Raíz propia con timestamp nuevo; `--dir-compartido` apunta a su subdirectorio vacío.
- **Parada:** un fallo aquí **no** invalida P2; se registra como `UNKNOWN` o `FAIL` del bloque.

### Bloque P4 — Recolección y sellado de evidencia (sólo lectura)

- Listado recursivo con tamaños e inodos; `sha256sum` de **todos** los ficheros del árbol de
  ejecución (fixtures incluidos) y del JSON; segunda pasada de hashes para comprobar estabilidad.
- Comparación de los tamaños observados con `generated_artifacts[].size_bytes` del JSON.
- Guardado del listado y de los hashes en `registro/`.
- **Parada:** al terminar. **No** se mueve, renombra ni elimina nada.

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

**Fallo de B1 y B2 en la misma ejecución:** la candidata ejecuta B1 y B2 con límites de excepción
independientes; un `FAIL` de B1 no impide evaluar B2 y ambos quedan registrados
(`DOCUMENTED_FACT` del código). La limitación es que **no existe** una opción para ejecutar sólo
B1 o sólo B2: si el proceso muere a mitad, no hay resultado parcial en el JSON (sólo el log de
stdout). Propuesta P-01 en `ANALISIS_COMPATIBILIDAD_ANDROID.md` §6.1, **no implementada**.

---

## 7. Evidencia mínima a conservar por sesión

1. `logs/preflight_<ts>.log` — salida del bloque P1 (versiones, `getprop`, capacidades).
2. `logs/plan_<ts>.log` — salida de `--plan`.
3. `logs/run_<ts>.log` — stdout+stderr de la ejecución, con código de salida anotado aparte.
4. `json/resultado.json` — informe de la sonda.
5. `registro/hashes_<ts>.txt` — `sha256sum` de todos los ficheros del árbol de ejecución.
6. `registro/listado_<ts>.txt` — `ls -laR` o `find -ls` del árbol.
7. `registro/entrada_<ts>.txt` — hashes de la candidata y de la fuente congelada antes de ejecutar.
8. Árbol `privado/pc02_run_…/` **intacto**.

Todo ello se conserva; el protocolo no incluye ningún borrado.

---

## 8. Qué **no** hace este protocolo

- No instala ni actualiza paquetes.
- No ejecuta `main()` de PC-02 en esta misión.
- No ejecuta PC-01 ni PC-03.
- No usa audio real: sólo WAV/FLAC sintéticos generados por la propia sonda.
- No ejecuta motores SDV/SDI.
- No modifica la fuente congelada, ni `main`, ni los artefactos AT01_R2/R3/R4.
- No modifica variables globales de Android ni la configuración de Termux.
- No declara PC-02 validado ni autoriza Fase 0.
- No mide fugas de memoria: en Android no existe `mallinfo2` (glibc); ese criterio queda `UNKNOWN`
  salvo que se autorice una herramienta alternativa.
