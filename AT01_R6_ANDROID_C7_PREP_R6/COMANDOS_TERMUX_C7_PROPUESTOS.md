# Comandos Termux propuestos — PC-02 R6 / C7 (almacenamiento compartido) — R7.1

**Estado: propuesta documental. Nada de este fichero se ha ejecutado.** No se ha lanzado ningún
comando en Termux ni en Android; no se ha creado ningún WAV ni FLAC; no se ha accedido a
`/storage/emulated/0`. Este documento se revisa **leyéndolo**, no ejecutándolo.

**B7 es la ejecución de la sonda y está bloqueado.** B0–B6 son preparación y preflight (sólo lectura,
salvo crear la sesión privada y, en B5, el directorio dedicado en el compartido). B8–B9 son auditoría
de sólo lectura y clasificación.

**Orden obligatorio:** B0.0 → B0 → B1 → B2 → B3 → B4 → B5 → B6 → *(auditoría de Cris + autorización
expresa)* → B7 → B8 → B9. No se salta ni se reordena ningún bloque.

**Requisitos de uso:**

- Pegar los bloques **en la misma shell** de Termux: B0 define funciones (`abortar`, `escribir_nuevo`,
  `crear_vacio`, `hash_f`, `sellar_bloque`) que los bloques siguientes usan; cada bloque comprueba que
  existen antes de continuar.
- `bash` (el de Termux), `LC_ALL=C` para comparaciones estables.
- **Ningún bloque activa `set -e`.** No hay modo de aborto automático que pueda cambiar en silencio el
  comportamiento de los bloques posteriores: cada paso comprueba su código de salida de forma
  explícita y aborta con su condición de aborto. Las invocaciones de python van **encapsuladas en una
  subshell** (`( … )`), de modo que ningún cambio de opciones de shell sobrevive al bloque.
- **Ningún bloque borra, mueve, renombra ni vacía nada.** No se usa redirección `>` sobre un fichero
  que pueda existir: los ficheros se crean con `O_CREAT|O_EXCL` (`escribir_nuevo`, `crear_vacio`) o
  con `noclobber`; si el destino ya existe, el bloque **aborta** y lo registra.
- **Ninguna invocación de la sonda usa tuberías**: se redirige a ficheros y se captura `$?` de
  inmediato. No se usa `PIPESTATUS` en ningún punto del paquete.
- Sólo `--dir-compartido`. El dominio privado no se repite (C6 ya lo cubrió).

## Cambios de R7 (AT-01-R6-C7-PREP-R7: C1 y C2; sin ejecutar nada)

R7 corrige los dos bloqueos que la auditoría estática del protocolo encontró en los bloques de shell/Python
de este fichero. No cambia el orden de los bloques, ni los códigos de aborto, ni la barrera de B7, ni el
contrato de la sonda. **C7 sigue `NOT_EXECUTED`**: las pruebas de R7 son sintéticas, sobre directorios
temporales aislados y con los bloques extraídos de este fichero (`PRUEBAS_SINTETICAS_C1_C2_C3_R7.py`);
no se ha ejecutado nada en Termux ni en Android ni se ha tocado `/storage/emulated/0`.

| Bloque | Defecto | Qué cambia en este fichero |
| --- | --- | --- |
| **C1** B0 → B7 | B0 asignaba `PY` y cargaba `CAND` de la configuración sin exportarlas; B7 las lee con `os.environ.get()` en el proceso hijo Python, así que en un shell limpio B7 no recibía sus valores (y dependía de lo que accidentalmente hubiera exportado una sesión anterior) | B0 hace `unset CAND PY` antes de fijarlas (sólo valen las que fija el bloque), las **exporta** tras validarlas y comprueba desde un proceso hijo (mismo intérprete que B7) que el entorno las propaga; si no, aborta `A-C7-01`. Validaciones de rutas, configuración y autorización sin cambios |
| **C2** B5 | `lstat(raiz)` registraba `raiz_es_enlace` pero no abortaba; `stat`, `scandir` y los dos `mkdir` seguían enlaces en la raíz o en sus antecesores y podían crear directorios a través de ellos antes de que H3 (B8) lo detectara | La ruta compartida se valida **antes de crear nada**, componente a componente desde `/`, con `fstatat(AT_SYMLINK_NOFOLLOW)` y apertura con `O_RDONLY\|O_DIRECTORY\|O_NOFOLLOW` relativa al descriptor del padre; enlace o no-directorio en la raíz o en un antecesor ⇒ `A-C7-12`, sin crear nada. Las creaciones y comprobaciones se hacen **relativas a los descriptores abiertos**, nunca por ruta; lo creado se reabre con `O_NOFOLLOW` y se reacredita por `(st_dev, st_ino)`. Si falta alguna capacidad (`O_DIRECTORY`, `O_NOFOLLOW`, `dir_fd` en `open`/`stat`/`mkdir`), aborta `A-C7-24`. Garantías y limitaciones reales (TOCTOU) en la prosa de B5 |

**Lo que R7 no hace:** no crea códigos nuevos ni renumera condiciones (`A-C7-00`…`A-C7-32`), no cambia el
significado de los códigos, no toca B1–B4, B6–B9 ni la barrera de B7, no modifica la candidata, fixtures ni
resultados, y no demuestra exclusividad frente a terceros ni la ausencia total de condiciones TOCTOU.

## Cambios de R7.1 (AT-01-R6-C7-PREP-R7.1: capacidad `scandir_fd`; sin ejecutar nada)

R7.1 corrige el defecto residual que la auditoría independiente de R7 encontró en B5: la comprobación
`("scandir_fd", hasattr(os, "scandir"))` sólo confirmaba que la función existe, no que el intérprete admita
un **descriptor de directorio** como argumento, y B5 enumeraba la raíz y el destino con
`os.scandir(<descriptor>)` sin comprobarlo antes de crear nada. Cambia únicamente ese punto de B5 (y su
prosa); el resto del diseño de R7 (operaciones relativas a descriptores, `O_NOFOLLOW`, `A-C7-12` para
enlaces, códigos y su significado) queda intacto. **C7 sigue `NOT_EXECUTED`**: las pruebas de R7.1 son
sintéticas, en Linux y sobre directorios temporales aislados (`PRUEBAS_SINTETICAS_C1_C2_C3_R7.py --r71`);
nada se ha ejecutado en Termux ni en Android, no se ha tocado `/storage/emulated/0` y **no se afirma
compatibilidad con Android/Termux** (queda pendiente de comprobación real en el dispositivo).

| Punto de B5 | Qué cambia |
| --- | --- |
| Comprobación preventiva (paso 0, antes de abrir la raíz y **antes de crear nada**) | `scandir_admite_descriptor()` sólo da por disponible la capacidad si `os.supports_fd` existe, es consultable y contiene `os.scandir`. Si `os.supports_fd` no existe, no es consultable (`TypeError` al consultarla), `os.scandir` no existe o no está declarada en él, la capacidad consta como `AUSENTE`, el motivo queda en `capacidad_b5_scandir_fd_detalle` y B5 aborta con **`A-C7-24`**. Que `os.scandir` exista no se confunde con que admita descriptores. No hay alternativa con `scandir` por ruta. |
| Uso real en la operación (`os.scandir(fd_raiz)` antes de crear; `os.scandir(fd_destino)` después) | Si, pese a la declaración, el intérprete lanza `TypeError` o `NotImplementedError` al recibir el descriptor, se registra `raiz_scandir`/`destino_scandir` = `CAPACIDAD_NO_UTILIZABLE` y B5 aborta con **`A-C7-24`** (capacidad no utilizable), nunca con un `scandir` por ruta. Los `OSError` de la enumeración siguen clasificándose como antes (`A-C7-25` raíz, `A-C7-27` destino): no se convierten en abortos de capacidad. |

**Lo que R7.1 no hace:** no toca B0–B4, B6–B9 ni la barrera de B7, no cambia otros puntos de B5, no crea
códigos ni renumera, no modifica la matriz, la candidata, fixtures ni resultados, y no verifica nada en
Android/Termux: si en el dispositivo `os.scandir` no está declarada en `os.supports_fd` (o falla al recibir
un descriptor), B5 abortará con `A-C7-24` y cómo continuar será decisión del protocolo, no del bloque.

## Cambios de R5 (clasificación por tipo en el check 14)

R5 cierra el mismo tipo de defecto que R4 corrigió en los checks 7 y 16, esta vez en `validar_cierres()`
y `validar_fases()`, que alimentan el **check 14**. R4 comparaba cada cierre y cada fase directamente
contra su valor esperado: un `int`, un `bool`, una lista, un objeto, `null`, una cadena vacía o un valor
ausente acababan en `FAIL` (y con lista u objeto, `valor not in CIERRES_OK` lanzaba `TypeError`, porque
una lista no es *hashable*). Ninguno de esos valores es un estado interpretable.

| Defecto | Qué cambia en este fichero |
| --- | --- |
| **D1** `validar_cierres()`: `elif valor not in CIERRES_OK` clasificaba `FAIL` una cadena vacía, una de espacios, un `int`, un `bool`, una lista o un objeto; con lista u objeto además **lanzaba `TypeError`** por usar `in` sobre un `set`; el ancla se comprobaba dos veces (`ancla is not None and ancla != "CLOSED_CONFIRMED"`), de modo que un tipo incorrecto del ancla podía generar `FAIL` a la vez que `UNKNOWN` | helper `clasificar_estado_textual` con las seis ramas: ausente ⇒ `UNKNOWN`; `null` ⇒ `UNKNOWN`; cadena vacía o de espacios ⇒ `UNKNOWN`; otro tipo ⇒ `UNKNOWN` (nunca contradicción por inferencia, sin excepciones); cadena no vacía admitida ⇒ conforme; cadena no vacía fuera del contrato ⇒ `FAIL`. El ancla se valida **una sola vez** con `admitidos={"CLOSED_CONFIRMED"}`, así que `NOT_ENTERED` es `FAIL` (texto interpretable, contra el contrato) y `5` es `UNKNOWN` (tipo incorrecto), sin doble clasificación |
| **D2** `validar_fases()`: `elif valor != esperado` clasificaba `FAIL` los mismos valores no textuales | mismo helper, con `admitidos={esperado}` leído de `FASES_B1`/`FASES_B2`; no se inventa ningún estado alternativo |
| **D3** el contenedor (`close_states`, `phases`) ausente y el de tipo incorrecto se anotaban igual, y una clave obligatoria ausente se clasificaba `FAIL` por comparación de conjuntos | mensaje diferenciado para ausente / `null` / tipo incorrecto, los tres con resultado `UNKNOWN`; **clave obligatoria ausente ⇒ `UNKNOWN`** (dato ausente, no contradicción demostrada); **clave ajena al contrato de la alternativa ⇒ `FAIL`** (contradicción estructural: el informe trae un cierre o una fase que no pertenece a esa alternativa) |

**Efecto sobre R4:** un caso de la herencia cambia de expectativa de forma **explícita y justificada**:
`H02_b1_sin_rt_trunc` esperaba `FAIL` y ahora espera `UNKNOWN`, porque el contrato de R5 clasifica una
clave obligatoria ausente como dato ausente. El caso **no se elimina ni se debilita**: sigue en el banco,
con la misma mutación y el mismo identificador, y ahora demuestra la clasificación vigente. Las claves
ajenas siguen siendo `FAIL` (`H01`, `CE14_B1_extra_q1`, `CE14_B2_extra_r1`).

**Lo que R5 no hace:** no cambia el contrato de cierres (B1 `{r1, r2, rt_trunc, anchor}`, B2
`{q1, q2, anchor}`), no cambia `CIERRES_OK`, no toca `FASES_B1`/`FASES_B2` ni `CONTRATO`, no añade
estados, no convierte `UNKNOWN` en `PASS` y no relaja B8 ni B9.

## Cambios de R4 (clasificación por tipo en los checks 7 y 16)

R4 corrige **sólo** la clasificación por tipo de dos campos que R3 seguía comparando con una prueba de
nulidad (`valor is not None`). Esa prueba mezclaba dos cosas distintas: un valor de tipo incorrecto
(que no se puede interpretar ⇒ `UNKNOWN`) y un valor de tipo válido que contradice el estado exigido
(⇒ `FAIL`). El diagnóstico, con los mismos 20 casos, está en
`INFORME_VALIDACION_ESTATICA_C7.md` §4.

| Defecto | Qué cambia en este fichero |
| --- | --- |
| **D1** check 7 (`h3_destination_validation.reason`): `if motivo_h3 is not None` convertía en `FAIL` una cadena vacía, una cadena de espacios, un entero, un booleano, una lista o un objeto | el campo se clasifica con la regla de tipo `null \| str` derivada de la candidata R6 (`reason` nace `None`, recibe un texto en cada rechazo y vuelve a `None` en el camino PASS): clave ausente ⇒ `UNKNOWN`; `null` ⇒ **conforme** (contribuye a `PASS` si se cumplen las demás condiciones); cadena vacía o de sólo espacios ⇒ `UNKNOWN`; cualquier otro tipo ⇒ `UNKNOWN`; cadena no vacía ⇒ `FAIL` |
| **D2** check 16 (`winner_declared`): `elif comp["winner_declared"] is not None` producía el mismo efecto, y el campo no tenía contrato de tipo documentado | mismo tratamiento: la candidata R6 escribe **siempre** `null` (`"winner_declared": None`, la sonda no elige ganador), así que `null` es el único estado conforme; ausencia, cadena vacía o de espacios y tipos incorrectos ⇒ `UNKNOWN` (nunca `FAIL` por inferencia); texto no vacío ⇒ `FAIL`, sea cual sea su contenido (no se inventan valores permitidos: `"B1"`, `"B2"` o `"B1_PreadVirtualIO"` contradicen igual el estado «sin ganador declarado») |

Los dos campos se clasifican con la **misma** función (`clasificar_nulo_o_texto`), que documenta en el
propio código las seis ramas. El banco de pruebas incorpora **20 casos nuevos** (10 por campo: ausente,
nulo, cadena vacía, sólo espacios, entero, booleano, lista, objeto, texto contradictorio y texto
conforme) y conserva íntegros los 52 de R3; los 12 casos de tipo incorrecto o cadena vacía fallan
contra el B8 de R3 y pasan contra el de R4, lo que demuestra que la corrección es observable.

**Lo que R4 no hace:** no cambia el significado de ningún check, no añade valores permitidos, no
convierte `UNKNOWN` en `PASS`, no relaja B8 ni B9 y no toca las precondiciones ni los códigos de
aborto. El check 7 sigue exigiendo los mismos campos críticos de H3 y el check 16 sigue exigiendo los
mismos contadores y la misma coherencia con `h3.status`.

## Cambios de R3 (defectos residuales de R2)

| Defecto | Qué cambia en este fichero |
| --- | --- |
| **D1** B8 podía omitir la validación del destino compartido (`if shared and os.path.isdir(shared)` saltaba la enumeración en silencio, y `os.path.isdir` ocultaba errores de acceso y no demostraba identidad) | B8 relee `control/compartido_pre.txt`, exige `ruta` textual no vacía y absoluta, `estado=PASS`, `sesion` propia, `destino_st_dev`/`destino_st_ino` numéricos, y contrasta tipo, `lstat` y **identidad** contra el disco; la enumeración es obligatoria. Sin evidencia o sin posibilidad de comprobar ⇒ `UNKNOWN`; ruta inexistente, enlace, no directorio o identidad discordante ⇒ `FAIL` |
| **D2** B8 no demostraba la relación entre el destino acreditado por B5 y `run_dir_path` | B8 exige que `run_dir_path` sea **hijo directo** del destino acreditado (no basta prefijo textual), que el destino contenga **exactamente** ese nombre, y que la identidad del directorio de ejecución coincida con la declarada en `generated_artifacts`; los artefactos deben pertenecer a esa ejecución |
| **D3** checks 7 y 8 clasificaban igual una ausencia y una contradicción | regla uniforme `ausente/nulo/vacío/tipo incorrecto ⇒ UNKNOWN`, `presente y contradictorio ⇒ FAIL`, aplicada a los checks 7, 8, 9, 15 y 16 (los tres últimos por coherencia), con la **excepción de tipo documentada** de los campos numéricos de diferencia PCM |
| **D4** las pruebas no eran reproducibles por terceros | el banco `PRUEBAS_REPRODUCIBLES_C7.py` extrae estos bloques del propio documento, construye fixtures sintéticos desde `FIXTURES_C7/` y publica el resultado por caso en `RESULTADOS_PRUEBAS_C7.json` |

El check 11 pasa a llamarse `artefactos_y_destino_exactos`: además de los artefactos, acredita el
destino compartido y la relación con `run_dir_path`. Siguen siendo **dieciséis** comprobaciones.

## Cambios de R2 (defectos adjudicados sobre R1)

| Defecto | Qué cambia en este fichero |
| --- | --- |
| **D1** B0.0 ocultaba el código y leía la configuración tras un fallo | B0.0 captura `rc=$?` en la línea **inmediatamente** posterior al heredoc y ejecuta `exit "$rc"` sin transformarlo; ninguna lectura (`cat`, `read`, `source`) se ejecuta antes de ese `exit`, y el `cat` de revisión sólo se alcanza si la creación fue correcta |
| **D2** B8 imponía un `close_states` único a B1 y B2 | B8 declara `CONTRATO` con el conjunto de cierres de **cada** alternativa (`B1 {r1,r2,rt_trunc,anchor}`, `B2 {q1,q2,anchor}`), leído de la candidata, y exige el conjunto exacto |
| **D3** B8 no verificaba PCM, fases ni `teardown_errors` | `max_abs_diff_reader1/2` exactamente `0.0` (check 10); fases y cierres por alternativa, `partial_read_reassembly_exercised` sólo en B1, `teardown_errors` lista vacía y `by_alternative` coherente (check 14) |
| **D4** B9 aceptaba `checks_fail` ausente como cero | B9 lee los cuatro contadores como enteros estrictos: ausente, vacío, `null` o no numérico ⇒ `UNKNOWN`; `checks_fail ≠ 0` ⇒ `FAIL`; coherencia obligatoria con `AUDITORIA` |
| **D5** faltaba un fixture positivo | el banco de pruebas del informe construye B1 y B2 correctos y comprueba que superan B8 (16/16) y B9 sin relajar ninguna regla |

**B0.0 y B8 comparten el criterio de «ausente ≠ favorable»**: un campo que falta es `UNKNOWN`, nunca
`PASS`, y `None` nunca equivale a `0`.

## Códigos de salida

El código de salida de un bloque es el número de su condición de aborto para `A-C7-08`…`A-C7-32`.
`A-C7-00` sale con `90`. Las condiciones heredadas de R0 conservan su código: `A-C7-01`→2,
`A-C7-02`→2, `A-C7-03`→7, `A-C7-04`→3, `A-C7-05`→5, `A-C7-06`→2, `A-C7-07`→3.

| Código | Significado |
| --- | --- |
| `0` | bloque OK |
| `1` | auditoría (B8) con fallo confirmado |
| `2` | uso incorrecto: falta una variable, ruta no absoluta, helpers ausentes |
| `3` | `NOT_READY`: entorno o dependencia no satisfecha |
| `4` | auditoría (B8) no concluyente (`UNKNOWN`) / clasificación (B9) no concluyente |
| `5` | colisión de evidencia: el fichero ya existe y no se sobrescribe |
| `7` | acreditación de la candidata fallida (SHA-256, blob o versión) |
| `8` | dependencia obligatoria ausente o no importable |
| `9` | raíz compartida ausente (`ENOENT`) |
| `90` | B7 invocado sin la barrera `C7_AUTORIZADO=SI` |

---

## B0.0 — Fichero de rutas: creación **no destructiva** (acción manual, una sola vez)

Objetivo: que la ruta de la candidata la aporte el usuario, en un fichero privado, **sin poder
sobrescribir nada**. La creación es **exclusiva** (`O_CREAT|O_EXCL|O_NOFOLLOW`, modo `0600`, `umask
077`): si el fichero ya existe, el bloque **aborta sin leerlo, sin sobrescribirlo y sin modificarlo**.

```bash
# ---------------------------------------------------------------
# B0.0  configuración de rutas: creación EXCLUSIVA, sin sobrescritura
# ---------------------------------------------------------------
set +e
umask 077
PY="${PREFIX:-}/bin/python3"
[ -x "$PY" ] || PY="$(command -v python3)"
[ -n "$PY" ] || { printf 'ABORTO A-C7-04: no hay python3 disponible\n' >&2; exit 3; }

"$PY" - <<'PY'
import errno, os, sys

destino = os.path.join(os.environ.get("HOME", ""), ".pc02_c7_rutas.env")
if not destino.startswith("/"):
    sys.stderr.write("ABORTO A-C7-01: HOME ausente o no absoluta; no se crea nada\n")
    sys.exit(2)

# EDITAR A MANO: ruta REAL y absoluta de la candidata en este dispositivo.
# Se escribe como literal entre comillas simples para que la shell no la expanda.
candidata = r'/ruta/real/a/sonda_pc02_soundfile_io_at01r6.py'
if not candidata.startswith("/") or candidata.endswith("/") or candidata.strip() != candidata:
    sys.stderr.write("ABORTO A-C7-01: la ruta de la candidata debe ser absoluta y apuntar a un fichero\n")
    sys.exit(2)

datos = ("CAND=%s\n" % candidata).encode("utf-8")
flags = os.O_WRONLY | os.O_CREAT | os.O_EXCL | getattr(os, "O_NOFOLLOW", 0)
try:
    fd = os.open(destino, flags, 0o600)
except FileExistsError:
    sys.stderr.write(
        "ABORTO A-C7-30: %s ya existe; no se lee, no se sobrescribe, no se modifica\n" % destino
    )
    sys.exit(30)
except OSError as exc:
    sys.stderr.write(
        "ABORTO A-C7-01: no se pudo crear %s errno=%s (%s)\n"
        % (destino, exc.errno, errno.errorcode.get(exc.errno, "?"))
    )
    sys.exit(2)

try:
    with os.fdopen(fd, "wb") as fh:
        fh.write(datos)
        fh.flush()
        os.fsync(fh.fileno())
except OSError as exc:
    sys.stderr.write(
        "ABORTO A-C7-01: escritura incompleta en %s errno=%s (%s); el fichero NO se borra: "
        "revise a mano y no continúe\n"
        % (destino, exc.errno, errno.errorcode.get(exc.errno, "?"))
    )
    sys.exit(2)

# Verificación por relectura: la configuración sólo vale si el contenido es exactamente el previsto.
try:
    with open(destino, "rb") as fh:
        leido = fh.read()
except OSError as exc:
    sys.stderr.write("ABORTO A-C7-01: no se pudo releer %s (errno=%s)\n" % (destino, exc.errno))
    sys.exit(2)
if leido != datos:
    sys.stderr.write(
        "ABORTO A-C7-01: relectura distinta de lo escrito en %s (%d bytes != %d); "
        "configuración NO utilizable, revísela a mano sin continuar\n" % (destino, len(leido), len(datos))
    )
    sys.exit(2)

st = os.lstat(destino)
print("creado=%s" % destino)
print("modo=%s" % oct(st.st_mode & 0o777))
print("bytes=%d" % st.st_size)
print("sha256_contenido_verificado=True")
PY
rc=$?

# D1: el código se captura en la línea inmediatamente posterior y se propaga TAL CUAL.
# Ningún comando intermedio puede ocultarlo, y no se ejecuta ni `cat`, ni `read`, ni `source`:
# tras un fallo de creación no se lee la configuración y el bloque se detiene.
if [ "$rc" -ne 0 ]; then
  printf 'ABORTO: B0.0 detenido con código %s (configuración no creada por este bloque; no se lee, no se modifica)\n' "$rc" >&2
  exit "$rc"
fi

printf 'B0.0=OK (configuración creada en exclusiva; no se ha leído ninguna configuración previa)\n'
cat "$HOME/.pc02_c7_rutas.env"
```

**Reglas de este bloque:**

1. Si el fichero ya existe: el intérprete sale con **30** (`A-C7-30`) y el bloque de shell **sale con
   30** en la línea siguiente. No se lee, no se modifica, no se reemplaza y **no se ejecuta ningún
   bloque posterior**.
2. El código de salida de Python se captura en la línea inmediatamente posterior (`rc=$?`) y se
   propaga sin normalizar: no hay `|| true`, ni `cat` que lo tape, ni ningún comando entre la
   invocación y la captura.
3. Tras cualquier código distinto de cero **no se ejecuta `cat`, `read` ni `source`** sobre la
   configuración: el `cat` de revisión queda **después** del `exit` y sólo se alcanza en el camino
   correcto.
4. No se continúa con una configuración parcialmente creada: se relee y se compara byte a byte; si no
   coincide, se aborta y **no se borra** el fichero (queda para revisión manual).
5. Ninguna redirección `>` escribe sobre la ruta de configuración.
6. `O_NOFOLLOW` impide crear a través de un enlace simbólico preexistente.

---

## B0 — Barrera de entorno y funciones comunes (sólo lectura, **no crea nada**)

```bash
# ---------------------------------------------------------------
# B0  barrera de entorno + funciones comunes (no escribe en disco)
# ---------------------------------------------------------------
set +e
set -u
umask 077
export LC_ALL=C

abortar() { printf 'ABORTO %s: %s\n' "$1" "$2" >&2; exit "$3"; }

# Crea un fichero NUEVO con el contenido de STDIN. Nunca sobrescribe: si existe, falla con 5.
escribir_nuevo() {
  local f="$1"
  [ -e "$f" ] && { printf 'COLISION %s\n' "$f" >&2; return 5; }
  [ -L "$f" ] && { printf 'COLISION_ENLACE %s\n' "$f" >&2; return 5; }
  ( set -C; umask 077; cat > "$f" )
}

# Crea un fichero vacío NUEVO (para redirigir después la salida de la sonda). Falla con 5 si existe.
crear_vacio() {
  local f="$1"
  [ -e "$f" ] && { printf 'COLISION %s\n' "$f" >&2; return 5; }
  [ -L "$f" ] && { printf 'COLISION_ENLACE %s\n' "$f" >&2; return 5; }
  ( set -C; umask 077; : > "$f" ) || return 6
  [ -f "$f" ] || return 6
}

hash_f() {
  "$PY" - "$1" <<'PY'
import hashlib, sys
try:
    h = hashlib.sha256()
    with open(sys.argv[1], "rb") as fh:
        for bloque in iter(lambda: fh.read(65536), b""):
            h.update(bloque)
except OSError as exc:
    sys.stderr.write("errno=%s\n" % exc.errno)
    sys.exit(1)
print(h.hexdigest())
PY
}

# Registro de bloque: exclusivo, con la sesión, la hora y el hash de cada evidencia.
sellar_bloque() {           # $1=bloque  $2=PASS|FAIL|UNKNOWN  $3..=evidencias relativas
  local b="$1" e="$2" f="$SESION/control/bloques/$1.txt" r h contenido
  shift 2
  [ -d "$SESION/control/bloques" ] || return 5
  contenido="bloque=$b
estado=$e
sesion=$SESION
utc=$(date -u +%Y-%m-%dT%H:%M:%SZ)
registrado_por=$b"
  for r in "$@"; do
    h="$(hash_f "$SESION/$r")" || return 6
    [ -n "$h" ] || return 6
    contenido="$contenido
evidencia=$r:$h"
  done
  escribir_nuevo "$f" <<< "$contenido" || return 5
  [ -s "$f" ] || return 5
  return 0
}

# C1 (R7): CAND y PY no se heredan del entorno (p. ej. de una sesión anterior): sólo valen las que
# fija este bloque — PY resuelta aquí mismo y CAND leída de la configuración, más abajo.
unset CAND PY
PY="${PREFIX:-}/bin/python3"
[ -x "$PY" ]                     || abortar A-C7-04 "no hay python3 ejecutable en \$PREFIX/bin" 3
[ -n "${HOME:-}" ]               || abortar A-C7-01 "HOME vacío" 2
case "${HOME:-}" in /*) : ;; *) abortar A-C7-01 "HOME no absoluta" 2 ;; esac
[ -n "${PREFIX:-}" ]             || abortar A-C7-01 "PREFIX vacío" 2
case "${PREFIX:-}" in /*) : ;; *) abortar A-C7-01 "PREFIX no absoluta" 2 ;; esac

[ -f "$HOME/.pc02_c7_rutas.env" ] || abortar A-C7-01 "falta $HOME/.pc02_c7_rutas.env (ejecutar B0.0)" 2
. "$HOME/.pc02_c7_rutas.env"

[ -n "${CAND:-}" ]               || abortar A-C7-01 "CAND sin definir en la configuración" 2
case "$CAND" in /*) : ;; *) abortar A-C7-01 "CAND no es absoluta: $CAND" 2 ;; esac
[ -f "$CAND" ]                   || abortar A-C7-02 "CAND no es un fichero regular: $CAND" 2
[ -L "$CAND" ]                   && abortar A-C7-02 "CAND es un enlace simbólico: $CAND" 2

# C1 (R7): exportación explícita. La barrera de B7 lee CAND y PY del entorno del proceso hijo Python
# (os.environ.get); sin export, en un shell limpio no se propagan y B7 abortaría con A-C7-02/A-C7-04.
# Se exportan sólo después de validarlas, con los valores fijados por este bloque.
export CAND PY
# Comprobación desde un proceso hijo con el mismo intérprete que usará B7: si el entorno no las
# propaga, B0 aborta aquí en lugar de dejar que B1–B6 corran sobre valores que B7 no verá.
"$PY" -c 'import os, sys; sys.exit(0 if os.environ.get("CAND", "").startswith("/") and os.environ.get("PY", "") else 1)' \
  || abortar A-C7-01 "CAND/PY no propagadas al entorno de los procesos hijos" 2

printf 'HOME=%s\nPREFIX=%s\nPY=%s\nCAND=%s\nuid=%s\n' "$HOME" "$PREFIX" "$PY" "$CAND" "$(id -u)"
printf 'CAND_PY_exportadas=SI (entorno de los procesos hijos; B7 las lee con os.environ)\n'
printf 'B0=OK (sólo lectura; no se ha creado nada)\n'
```

**Qué NO hace:** no escribe en disco, no importa la candidata, no crea directorios, no toca el
compartido. Las precondiciones de B0 se **re-verifican en vivo** en la barrera de B7 (ver P-58/P-61),
porque B0 se ejecuta antes de que exista la sesión y no puede dejar registro propio.

**Propagación de `CAND` y `PY` (R7, C1):** B0 descarta cualquier `CAND`/`PY` heredada (`unset`), fija
`PY` con la resolución de arriba y `CAND` desde la configuración, las valida y **sólo entonces las
exporta**; a continuación comprueba, lanzando un proceso hijo con el mismo intérprete que usará B7, que
`os.environ` contiene exactamente esos valores. Un shell limpio (sin `CAND` ni `PY` heredadas) es el
escenario previsto; una sesión anterior que las hubiera exportado no puede colar valores distintos,
porque el `unset` previo y la relectura de la configuración los descartan.

---

## B1 — Sesión privada nueva y exclusiva

```bash
# ---------------------------------------------------------------
# B1  sesión privada (lo único que se crea aquí está bajo $HOME)
# ---------------------------------------------------------------
set +e
set -u
umask 077
type -t sellar_bloque >/dev/null 2>&1 || { printf 'ABORTO A-C7-01: pegar B0 en esta misma shell antes de B1\n' >&2; exit 2; }
[ -n "${SESION:-}" ] && abortar A-C7-06 "SESION ya está definida en esta shell: $SESION" 2

UTC="$(date -u +%Y%m%dT%H%M%SZ)"
SESION="$HOME/fase0_pc02_c7_${UTC}"

if [ -e "$SESION" ] || [ -L "$SESION" ]; then
  abortar A-C7-05 "la sesión ya existe: $SESION" 5
fi

mkdir -m 700 "$SESION"              || abortar A-C7-05 "no se pudo crear la sesión: $SESION" 5
mkdir -m 700 "$SESION/registro"     || abortar A-C7-05 "no se pudo crear registro/" 5
mkdir -m 700 "$SESION/logs"         || abortar A-C7-05 "no se pudo crear logs/" 5
mkdir -m 700 "$SESION/control"      || abortar A-C7-05 "no se pudo crear control/" 5
mkdir -m 700 "$SESION/control/bloques" || abortar A-C7-05 "no se pudo crear control/bloques/" 5
mkdir -m 700 "$SESION/json"         || abortar A-C7-05 "no se pudo crear json/" 5

"$PY" - "$SESION" <<'PY' || abortar A-C7-05 "estructura de la sesión inválida" 5
import os, stat, sys
base = sys.argv[1]
for nombre in ("registro", "logs", "control", "control/bloques", "json"):
    p = os.path.join(base, nombre)
    st = os.lstat(p)
    if stat.S_ISLNK(st.st_mode) or not stat.S_ISDIR(st.st_mode):
        sys.stderr.write("componente inválido: %s\n" % p)
        sys.exit(1)
    if stat.S_IMODE(st.st_mode) & 0o077:
        sys.stderr.write("permisos demasiado abiertos: %s\n" % p)
        sys.exit(1)
with os.scandir(os.path.join(base, "json")) as it:
    if next(it, None) is not None:
        sys.stderr.write("json/ debe quedar VACÍO para --json-out\n")
        sys.exit(1)
print("estructura=OK")
PY

escribir_nuevo "$SESION/registro/sesion.txt" <<EOF || abortar A-C7-05 "no se pudo escribir registro/sesion.txt" 5
sesion=$SESION
creada_utc=$(date -u +%Y-%m-%dT%H:%M:%SZ)
home=$HOME
prefix=$PREFIX
python=$PY
uid=$(id -u)
paquete_documental=AT01_R6_ANDROID_C7_PREP_R5
dominio_evaluado=android_compartido
dominio_privado=NO_REPETIDO
EOF

sellar_bloque B1 PASS registro/sesion.txt || abortar A-C7-30 "no se pudo registrar B1" 30
printf 'SESION=%s\nB1=OK\n' "$SESION"
```

---

## B2 — Acreditación de la candidata (sólo lectura del fuente)

```bash
# ---------------------------------------------------------------
# B2  SHA-256, git blob y versión de la candidata (sin ejecutarla)
# ---------------------------------------------------------------
set +e
set -u
type -t sellar_bloque >/dev/null 2>&1 || { printf 'ABORTO A-C7-01: pegar B0 en esta misma shell antes de B2\n' >&2; exit 2; }
[ -n "${SESION:-}" ] || abortar A-C7-06 "SESION sin definir (ejecutar B1)" 2
[ -n "${CAND:-}" ]   || abortar A-C7-01 "CAND sin definir (ejecutar B0)" 2

"$PY" - "$CAND" "$SESION/registro/entrada.txt" <<'PY'
import errno, hashlib, os, re, sys

cand, salida = sys.argv[1], sys.argv[2]
esperado_sha = "cef96275a0f644549cb7412169e3986c699c034f5b4acfaf62f54b856044709f"
esperado_blob = "b986cf3d8c04349bd1128c85fd68ef16e2df0a56"
esperado_ver = "1.5.2-at01r6"

try:
    with open(cand, "rb") as fh:
        datos = fh.read()
except OSError as exc:
    sys.stderr.write("ABORTO A-C7-02: no se pudo leer la candidata errno=%s\n" % exc.errno)
    sys.exit(2)

sha = hashlib.sha256(datos).hexdigest()
blob = hashlib.sha1(("blob %d\0" % len(datos)).encode()).hexdigest()
texto = datos.decode("utf-8", "replace")
m = re.search(r'^PROBE_VERSION\s*=\s*"([^"]+)"', texto, re.M)
ver = m.group(1) if m else "(no encontrada)"

lineas = [
    "bloque=B2",
    "candidata=%s" % cand,
    "bytes=%d" % len(datos),
    "sha256=%s" % sha,
    "sha256_esperado=%s" % esperado_sha,
    "sha256_match=%s" % (sha == esperado_sha),
    "git_blob=%s" % blob,
    "git_blob_esperado=%s" % esperado_blob,
    "git_blob_match=%s" % (blob == esperado_blob),
    "probe_version=%s" % ver,
    "probe_version_esperada=%s" % esperado_ver,
    "probe_version_match=%s" % (ver == esperado_ver),
    "sonda_ejecutada=False",
]
try:
    with open(salida, "x", encoding="utf-8") as fh:
        fh.write("\n".join(lineas) + "\n")
except FileExistsError:
    sys.stderr.write("ABORTO A-C7-30: %s ya existe\n" % salida)
    sys.exit(30)

print("\n".join(lineas))
ok = (sha == esperado_sha) and (blob == esperado_blob) and (ver == esperado_ver)
sys.exit(0 if ok else 7)
PY
rc=$?
[ "$rc" -eq 0 ] || abortar A-C7-03 "candidata no acreditada (rc=$rc); no se corrige ni se busca otra copia" "$rc"

sellar_bloque B2 PASS registro/entrada.txt || abortar A-C7-30 "no se pudo registrar B2" 30
printf 'B2=OK\n'
```

---

## B3 — Identificación del dispositivo (sólo lectura)

Tres estados distintos, con su propio código: **`getprop` inutilizable** (`A-C7-21`), **propiedad
ausente o valor inválido** (`A-C7-22`), **arquitectura no ARM64** (`A-C7-23`). Una línea
`android_sdk=` con valor vacío, `NO_DISPONIBLE`, `null` o no numérico **no** es identificación: es
fallo.

```bash
# ---------------------------------------------------------------
# B3  dispositivo: getprop real, valor válido, arquitectura, UID
# ---------------------------------------------------------------
set +e
set -u
type -t sellar_bloque >/dev/null 2>&1 || { printf 'ABORTO A-C7-01: pegar B0 en esta misma shell antes de B3\n' >&2; exit 2; }
[ -n "${SESION:-}" ] || abortar A-C7-06 "SESION sin definir (ejecutar B1)" 2

"$PY" - "$SESION" <<'PY'
import errno, os, re, shutil, subprocess, sys, time

ses = sys.argv[1]
salida = os.path.join(ses, "logs", "preflight.txt")
lineas = []
fallos = []
aborto = []

def emit(clave, valor):
    lineas.append("%s=%s" % (clave, valor))

def fallo(codigo, motivo):
    fallos.append("%s %s" % (codigo, motivo))
    aborto.append(codigo)

emit("bloque", "B3")
emit("utc", time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()))

getprop = shutil.which("getprop")
emit("getprop_ruta", getprop if getprop else "NO_DISPONIBLE")

def leer_prop(nombre):
    """Devuelve (estado, valor). estados: AUSENTE_COMANDO, ERROR_COMANDO, VACIO, INVALIDO, OK."""
    if not getprop:
        return "AUSENTE_COMANDO", None
    try:
        proc = subprocess.run(
            [getprop, nombre],
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            timeout=30,
        )
    except OSError as exc:
        return "ERROR_COMANDO", "OSError errno=%s" % exc.errno
    except subprocess.TimeoutExpired:
        return "ERROR_COMANDO", "timeout"
    if proc.returncode != 0:
        return "ERROR_COMANDO", "rc=%d" % proc.returncode
    valor = proc.stdout.decode("utf-8", "replace").strip()
    if valor == "":
        return "VACIO", ""
    if valor.upper() in ("NO_DISPONIBLE", "NULL", "UNKNOWN", "N/A", "?", "NONE"):
        return "INVALIDO", valor
    return "OK", valor

propiedades = [
    ("android_sdk", "ro.build.version.sdk", r"^\d{2,3}$"),
    ("android_release", "ro.build.version.release", r"^\d+(\.\d+){0,2}$"),
    ("dispositivo", "ro.product.model", r"^[^\s].{1,40}$"),
]

for clave, nombre, patron in propiedades:
    estado, valor = leer_prop(nombre)
    emit("prop_%s_nombre" % clave, nombre)
    emit("prop_%s_estado" % clave, estado)
    emit("prop_%s_valor" % clave, "(no disponible)" if valor is None else valor)
    if estado in ("AUSENTE_COMANDO", "ERROR_COMANDO"):
        fallo("A-C7-21", "getprop no utilizable para %s (%s %s)" % (nombre, estado, valor))
    elif estado in ("VACIO", "INVALIDO"):
        fallo("A-C7-22", "propiedad %s sin valor utilizable (%s)" % (nombre, estado))
    elif not re.match(patron, valor):
        emit("prop_%s_formato" % clave, "INVALIDO")
        fallo("A-C7-22", "propiedad %s con formato inválido: %r" % (nombre, valor))
    else:
        emit("prop_%s_formato" % clave, "OK")

uname = os.uname()
emit("uname_s", uname.sysname)
emit("uname_m", uname.machine)
if uname.machine.lower() in ("aarch64", "arm64", "armv8l", "armv8b"):
    emit("arquitectura", "ARM64")
else:
    emit("arquitectura", "NO_ARM64")
    fallo("A-C7-23", "arquitectura no ARM64: %s" % uname.machine)

uid = os.getuid()
emit("uid", str(uid))
emit("euid", str(os.geteuid()))
emit("gid", str(os.getgid()))
emit("uid_numerico", "True" if isinstance(uid, int) else "False")
emit("home", os.environ.get("HOME", "(sin definir)"))
emit("prefix", os.environ.get("PREFIX", "(sin definir)"))
emit("termux_version", os.environ.get("TERMUX_VERSION", "NO_DEFINIDA"))
emit("python", sys.version.split()[0])
emit("python_executable", sys.executable)
emit("sys_platform", sys.platform)
emit("has_termux_prefix", str(bool("com.termux" in os.environ.get("PREFIX", ""))))

for nombre in ("HOME", "PREFIX"):
    valor = os.environ.get(nombre, "")
    if not valor.startswith("/") or valor.strip() != valor:
        fallo("A-C7-07", "%s ausente, con espacios o no absoluta" % nombre)

if not isinstance(uid, int) or uid <= 0:
    fallo("A-C7-07", "uid no numérico o no positivo: %r" % (uid,))

estado = "PASS" if not fallos else "FAIL"
emit("estado", estado)
for f in fallos:
    emit("fallo", f)
emit("aborto", aborto[0] if aborto else "NINGUNO")

try:
    with open(salida, "x", encoding="utf-8") as fh:
        fh.write("\n".join(lineas) + "\n")
except FileExistsError:
    sys.stderr.write("ABORTO A-C7-30: %s ya existe\n" % salida)
    sys.exit(30)
except OSError as exc:
    sys.stderr.write("ABORTO A-C7-07: no se pudo escribir %s errno=%s\n" % (salida, exc.errno))
    sys.exit(7)

print("\n".join(lineas))
SALIDA = {"A-C7-07": 3, "A-C7-21": 21, "A-C7-22": 22, "A-C7-23": 23}
sys.exit(0 if not fallos else SALIDA[aborto[0]])
PY
rc=$?
if [ "$rc" -ne 0 ]; then
  cod="$(awk -F= '/^aborto=A-C7-/{print $2; exit}' "$SESION/logs/preflight.txt")"
  [ -n "$cod" ] || cod="A-C7-07"
  abortar "$cod" "identificación del dispositivo insuficiente; ver logs/preflight.txt" "$rc"
fi

sellar_bloque B3 PASS logs/preflight.txt || abortar A-C7-30 "no se pudo registrar B3" 30
printf 'B3=OK\n'
```

> Este bloque **no** supone que exista `/storage/emulated/0`: eso es B5. Aquí sólo se identifica el
> entorno y se registra cada propiedad con su estado.

---

## B4 — Dependencias obligatorias y capacidades

Cada dependencia obligatoria ausente o no importable **aborta** (`A-C7-08`). `O_DIRECTORY` y
`O_NOFOLLOW` son **obligatorias** (`A-C7-24`); `O_PATH` es informativa. **No se imprime `B4=OK`
después de registrar un error**: el bloque sólo llega al final si no hubo ningún fallo. La
importación correcta **no** se interpreta como compatibilidad de B1/B2: eso lo decide la ejecución
autorizada, no una importación.

```bash
# ---------------------------------------------------------------
# B4  dependencias obligatorias + capacidades exigidas por la sonda R6
# ---------------------------------------------------------------
set +e
set -u
type -t sellar_bloque >/dev/null 2>&1 || { printf 'ABORTO A-C7-01: pegar B0 en esta misma shell antes de B4\n' >&2; exit 2; }
[ -n "${SESION:-}" ] || abortar A-C7-06 "SESION sin definir (ejecutar B1)" 2

"$PY" - "$SESION" <<'PY'
import os, platform, sys, time

ses = sys.argv[1]
salida = os.path.join(ses, "logs", "dependencias.txt")
lineas = []
fallos = []
aborto = []

def emit(clave, valor):
    lineas.append("%s=%s" % (clave, valor))

def fallo(codigo, motivo):
    fallos.append("%s %s" % (codigo, motivo))
    aborto.append(codigo)

emit("bloque", "B4")
emit("utc", time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()))
emit("python", sys.version.split()[0])
emit("python_executable", sys.executable)
emit("plataforma", platform.platform())
emit("sonda_ejecutada", "False")
emit("b1_b2_inferido_de_la_importacion", "False")

# --- dependencias OBLIGATORIAS (las tres que la sonda R6 importa de verdad) ---
try:
    import numpy
    emit("numpy", numpy.__version__)
    emit("numpy_import", "OK")
except Exception as exc:
    emit("numpy", "ERROR")
    emit("numpy_import", "%s: %s" % (type(exc).__name__, exc))
    fallo("A-C7-08", "numpy obligatoria no importable")

try:
    import cffi
    emit("cffi", cffi.__version__)
    emit("cffi_import", "OK")
except Exception as exc:
    emit("cffi", "ERROR")
    emit("cffi_import", "%s: %s" % (type(exc).__name__, exc))
    fallo("A-C7-08", "cffi obligatoria no importable")

try:
    import soundfile
    emit("soundfile", getattr(soundfile, "__version__", "(sin atributo)"))
    emit("soundfile_import", "OK")
    if not hasattr(soundfile, "__libsndfile_version__"):
        emit("libsndfile", "(sin atributo)")
        fallo("A-C7-08", "soundfile sin __libsndfile_version__: no se puede acreditar libsndfile")
    else:
        emit("libsndfile", soundfile.__libsndfile_version__)
except Exception as exc:
    emit("soundfile", "ERROR")
    emit("soundfile_import", "%s: %s" % (type(exc).__name__, exc))
    emit("libsndfile", "NO_VERIFICABLE")
    fallo("A-C7-08", "soundfile obligatoria no importable")

# --- capacidades OBLIGATORIAS que la sonda usa con dir_fd ---
for nombre, obligatoria in (("O_DIRECTORY", True), ("O_NOFOLLOW", True), ("O_PATH", False)):
    valor = getattr(os, nombre, None)
    emit("capacidad_%s" % nombre, "presente" if valor is not None else "AUSENTE")
    if obligatoria and valor is None:
        fallo("A-C7-24", "capacidad obligatoria ausente: %s" % nombre)
    if obligatoria:
        emit("capacidad_%s_obligatoria" % nombre, "True")
    else:
        emit("capacidad_%s_obligatoria" % nombre, "False")

for nombre in ("scandir", "pread", "fstat"):
    emit("capacidad_%s" % nombre, "presente" if hasattr(os, nombre) else "AUSENTE")

estado = "PASS" if not fallos else "FAIL"
emit("estado", estado)
for f in fallos:
    emit("fallo", f)
emit("aborto", aborto[0] if aborto else "NINGUNO")

try:
    with open(salida, "x", encoding="utf-8") as fh:
        fh.write("\n".join(lineas) + "\n")
except FileExistsError:
    sys.stderr.write("ABORTO A-C7-30: %s ya existe\n" % salida)
    sys.exit(30)
except OSError as exc:
    sys.stderr.write("ABORTO A-C7-08: no se pudo escribir %s errno=%s\n" % (salida, exc.errno))
    sys.exit(8)

print("\n".join(lineas))
sys.exit(0 if not fallos else int(aborto[0].split("-")[-1]))
PY
rc=$?
if [ "$rc" -ne 0 ]; then
  cod="$(awk -F= '/^aborto=A-C7-/{print $2; exit}' "$SESION/logs/dependencias.txt")"
  [ -n "$cod" ] || cod="A-C7-08"
  abortar "$cod" "dependencias o capacidades obligatorias no satisfechas; ver logs/dependencias.txt" "$rc"
fi

sellar_bloque B4 PASS logs/dependencias.txt || abortar A-C7-30 "no se pudo registrar B4" 30
printf 'B4=OK\n'
```

---

## B5 — Directorio dedicado en el almacenamiento compartido

Regla central: **cada operación se clasifica por su `errno`**, y un fallo de acceso **nunca** se
escribe como ausencia. Se distinguen por separado: raíz ausente, raíz inaccesible, permiso
insuficiente al crear, creación fallida por otro motivo, enumeración fallida, destino no vacío e
identidad no verificable. Si una comprobación no puede concluirse, el resultado es `UNKNOWN` o
aborto: **nunca PASS**.

No se crean ficheros de prueba dentro de `compartido/` (debe quedar vacío para la sonda): la prueba
de escritura efectiva es el `mkdir` exitoso, y la de lectura efectiva es `scandir`.

**Validación de la ruta antes de crear (R7, C2):** antes de crear nada, B5 recorre la ruta de la raíz
compartida componente a componente desde `/`. Cada componente debe ser un **directorio real** —se
comprueba con `fstatat(AT_SYMLINK_NOFOLLOW)` y se abre con `O_RDONLY|O_DIRECTORY|O_NOFOLLOW` relativo
al descriptor del padre—; un enlace simbólico en la raíz o en cualquier antecesor, o un componente que
no sea directorio, aborta con **`A-C7-12`** (`FAIL_ENLACE`/`FAIL_TIPO`) **sin haber creado nada y sin
seguir el enlace**; raíz ausente ⇒ `A-C7-09`; inaccesible ⇒ `A-C7-25`; otro `errno` ⇒ `A-C7-26`. Si falta
alguna capacidad necesaria (`O_DIRECTORY`, `O_NOFOLLOW`, `dir_fd` en `open`/`stat`/`mkdir`, y —R7.1—
`os.scandir` **declarada en `os.supports_fd`**, es decir, que admita un descriptor de directorio abierto:
que la función exista no basta), aborta con `A-C7-24` en lugar de continuar con una alternativa insegura.
Si, pese a la declaración, `os.scandir(<descriptor>)` falla con `TypeError`/`NotImplementedError`, B5
aborta también con `A-C7-24` (capacidad no utilizable), sin recurrir a un `scandir` por ruta; los
`OSError` de la raíz o del destino siguen clasificándose como `A-C7-25`/`A-C7-27`. Las creaciones (`mkdir`)
y todas las
comprobaciones posteriores se hacen **relativas a los descriptores ya abiertos, nunca por ruta**; cada
directorio creado se reabre con `O_NOFOLLOW` y se reacredita por `(st_dev, st_ino)` contra su descriptor.
Si en un dispositivo la ruta `/storage/emulated/0` o alguno de sus antecesores fuese un enlace, B5
aborta por diseño: elegir otra raíz exigiría una decisión explícita del protocolo, no una excepción en
el bloque.

```bash
# ---------------------------------------------------------------
# B5  directorio dedicado en /storage/emulated/0 (crear y leer)
# ---------------------------------------------------------------
set +e
set -u
umask 077
type -t sellar_bloque >/dev/null 2>&1 || { printf 'ABORTO A-C7-01: pegar B0 en esta misma shell antes de B5\n' >&2; exit 2; }
[ -n "${SESION:-}" ] || abortar A-C7-06 "SESION sin definir (ejecutar B1)" 2
[ -n "${UTC:-}" ]    || abortar A-C7-06 "UTC sin definir (el bloque B1 lo fija)" 2

"$PY" - "$SESION" "$UTC" <<'PY'
import errno, os, stat, sys, time

ses, utc = sys.argv[1], sys.argv[2]
salida = os.path.join(ses, "control", "compartido_pre.txt")
raiz = "/storage/emulated/0"
nombre_nodo = "fase0_pc02_c7_%s" % utc
nombre_destino = "compartido"
nodo = os.path.join(raiz, nombre_nodo)
destino = os.path.join(nodo, nombre_destino)

lineas = []
fallos = []
aborto = []
descriptores = []      # abiertos con O_DIRECTORY|O_NOFOLLOW; se cierran en terminar()
nodo_creado = False
destino_creado = False

def emit(clave, valor):
    lineas.append("%s=%s" % (clave, valor))

def fallo(codigo, motivo):
    fallos.append("%s %s" % (codigo, motivo))
    aborto.append(codigo)

def err_txt(exc):
    return "errno=%s(%s) %s" % (
        exc.errno,
        errno.errorcode.get(exc.errno, "?"),
        exc.strerror,
    )

def clasificar(exc):
    if exc.errno == errno.ENOENT:
        return "FAIL_AUSENTE"
    if exc.errno in (errno.EACCES, errno.EPERM):
        return "FAIL_ACCESO"
    if exc.errno == errno.ELOOP:
        return "FAIL_ENLACE"
    if exc.errno in (errno.ENOTDIR, errno.EISDIR):
        return "FAIL_TIPO"
    return "UNKNOWN"

def codigo_raiz(exc):
    # Condición de aborto para un fallo de la ruta compartida (raíz o componente antecesor):
    # A-C7-09 ausente, A-C7-25 inaccesible, A-C7-12 enlace o no directorio, A-C7-26 otro errno.
    if exc.errno == errno.ENOENT:
        return "A-C7-09"
    if exc.errno in (errno.EACCES, errno.EPERM):
        return "A-C7-25"
    if exc.errno in (errno.ELOOP, errno.ENOTDIR):
        return "A-C7-12"
    return "A-C7-26"

def scandir_admite_descriptor():
    # R7.1: que os.scandir exista NO implica que acepte un descriptor de directorio abierto. La
    # capacidad scandir_fd sólo se da por disponible si os.supports_fd (el conjunto del módulo que
    # declara qué funciones aceptan un descriptor en lugar de una ruta) existe, es consultable y
    # contiene os.scandir. Cualquier otro caso es "no disponible": B5 aborta con A-C7-24 antes de
    # crear nada y no hay alternativa basada en rutas. Devuelve (disponible, motivo).
    declaradas = getattr(os, "supports_fd", None)
    if declaradas is None:
        return False, "os.supports_fd ausente"
    scandir = getattr(os, "scandir", None)
    if scandir is None:
        return False, "os.scandir ausente"
    try:
        declarada = bool(scandir in declaradas)
    except TypeError:
        return False, "os.supports_fd no consultable"
    if not declarada:
        return False, "os.scandir no declarada en os.supports_fd"
    return True, "os.scandir declarada en os.supports_fd"

def terminar():
    for fd in descriptores:
        try:
            os.close(fd)
        except OSError:
            pass
    emit("nodo_creado", str(nodo_creado))
    emit("destino_creado", str(destino_creado))
    emit("estado", "FAIL" if fallos else "PASS")
    for f in fallos:
        emit("fallo", f)
    emit("aborto", aborto[0] if aborto else "NINGUNO")
    try:
        with open(salida, "x", encoding="utf-8") as fh:
            fh.write("\n".join(lineas) + "\n")
    except FileExistsError:
        sys.stderr.write("ABORTO A-C7-30: %s ya existe\n" % salida)
        sys.exit(30)
    except OSError as exc:
        sys.stderr.write("ABORTO A-C7-26: no se pudo escribir %s errno=%s\n" % (salida, exc.errno))
        sys.exit(26)
    print("\n".join(lineas))
    sys.exit(0 if not fallos else int(aborto[0].split("-")[-1]))

def abrir_sin_seguir(ruta):
    """Abre `ruta` (absoluta) componente a componente, desde `/`: cada componente se comprueba
    con fstatat(AT_SYMLINK_NOFOLLOW) y se abre con O_RDONLY|O_DIRECTORY|O_NOFOLLOW relativo al
    descriptor del padre. Devuelve (fd, None) —fd de `ruta`, abierto sin seguir enlaces— o
    (None, (codigo, clasificacion, motivo, componente)) sin dejar descriptores abiertos.
    Ningún paso sigue un enlace: uno que aparezca entre la comprobación y la apertura hace
    fallar la apertura (ELOOP/ENOTDIR) y se rechaza."""
    componentes = [c for c in ruta.split("/") if c]
    if not ruta.startswith("/") or not componentes:
        return None, ("A-C7-01", "FAIL_TIPO", "la raíz debe ser una ruta absoluta", ruta)
    try:
        fd = os.open("/", marcas)
    except OSError as exc:
        return None, (codigo_raiz(exc), clasificar(exc), err_txt(exc), "/")
    visto = ""
    for c in componentes:
        visto = visto + "/" + c
        try:
            st = os.stat(c, dir_fd=fd, follow_symlinks=False)
        except OSError as exc:
            os.close(fd)
            return None, (codigo_raiz(exc), clasificar(exc), err_txt(exc), visto)
        if stat.S_ISLNK(st.st_mode):
            os.close(fd)
            return None, ("A-C7-12", "FAIL_ENLACE",
                          "componente de la ruta compartida es un enlace simbólico", visto)
        if not stat.S_ISDIR(st.st_mode):
            os.close(fd)
            return None, ("A-C7-12", "FAIL_TIPO",
                          "componente de la ruta compartida no es un directorio", visto)
        try:
            nfd = os.open(c, marcas, dir_fd=fd)
        except OSError as exc:
            # Sustituido entre la comprobación y la apertura, o tipo incorrecto: no se sigue.
            os.close(fd)
            return None, (codigo_raiz(exc), clasificar(exc),
                          err_txt(exc) + " al abrir sin seguir enlaces", visto)
        os.close(fd)
        fd = nfd
    return fd, None

emit("bloque", "B5")
emit("utc", time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()))
emit("raiz", raiz)
emit("ruta", destino)
emit("sesion", ses)

# 0) capacidades necesarias para validar y crear SIN seguir enlaces; si falta alguna, no se
#    continúa con una alternativa insegura: aborto A-C7-24 (capacidad obligatoria ausente).
#    R7.1: scandir_fd exige que os.scandir esté declarada en os.supports_fd (que admita un
#    descriptor de directorio); que la función exista no basta, y no hay alternativa por ruta.
O_DIRECTORY = getattr(os, "O_DIRECTORY", None)
O_NOFOLLOW = getattr(os, "O_NOFOLLOW", None)
scandir_fd_ok, scandir_fd_detalle = scandir_admite_descriptor()
emit("capacidad_b5_scandir_fd_detalle", scandir_fd_detalle)
for nombre_cap, presente in (
    ("O_DIRECTORY", O_DIRECTORY is not None),
    ("O_NOFOLLOW", O_NOFOLLOW is not None),
    ("open_dir_fd", os.open in os.supports_dir_fd),
    ("stat_dir_fd_nofollow", os.stat in os.supports_dir_fd and os.stat in os.supports_follow_symlinks),
    ("mkdir_dir_fd", os.mkdir in os.supports_dir_fd),
    ("scandir_fd", scandir_fd_ok),
    ("fstat", hasattr(os, "fstat")),
):
    emit("capacidad_b5_%s" % nombre_cap, "presente" if presente else "AUSENTE")
    if not presente:
        fallo("A-C7-24", "capacidad obligatoria ausente para validar la raíz sin seguir enlaces: %s" % nombre_cap)
if aborto:
    terminar()
marcas = os.O_RDONLY | O_DIRECTORY | O_NOFOLLOW

# 1) raíz: validación completa de la ruta ANTES de crear nada. Desde `/` hasta la raíz, cada
#    componente debe ser un directorio real; un enlace en la raíz o en cualquier antecesor
#    aborta aquí, sin crear nada y sin seguirlo. La raíz queda abierta como descriptor y
#    toda operación posterior se hace relativa a él, nunca por ruta.
fd_raiz, rechazo = abrir_sin_seguir(raiz)
if rechazo is not None:
    codigo, clase, motivo, componente = rechazo
    emit("raiz_validacion", "RECHAZADA")
    emit("raiz_validacion_componente", componente)
    emit("raiz_validacion_motivo", motivo)
    emit("raiz_validacion_clasificacion", clase)
    emit("raiz_lstat", "OK" if (componente == raiz and clase == "FAIL_ENLACE")
         else (motivo if motivo.startswith("errno=") else "NO_COMPROBADA"))
    emit("raiz_es_enlace", "True" if clase == "FAIL_ENLACE" else "NO_COMPROBADO")
    emit("raiz_clasificacion", clase)
    fallo(codigo, "ruta compartida rechazada antes de crear nada: %s (%s)" % (motivo, componente))
    terminar()
descriptores.append(fd_raiz)
emit("raiz_validacion", "OK")
emit("raiz_validacion_componentes", str(len([c for c in raiz.split("/") if c])))
emit("raiz_lstat", "OK")
emit("raiz_es_enlace", "False")        # por construcción: O_DIRECTORY|O_NOFOLLOW no abre enlaces
emit("raiz_abierta_sin_seguir", "True")

st_r = os.fstat(fd_raiz)
emit("raiz_isdir", str(stat.S_ISDIR(st_r.st_mode)))
if not stat.S_ISDIR(st_r.st_mode):
    fallo("A-C7-26", "la raíz compartida no es un directorio")
emit("raiz_st_dev", str(st_r.st_dev))
emit("raiz_st_ino", str(st_r.st_ino))
emit("raiz_modo", oct(stat.S_IMODE(st_r.st_mode)))

# acceso efectivo de lectura: enumerar la raíz a través del descriptor
try:
    with os.scandir(fd_raiz) as it:
        primeras = [e.name for _, e in zip(range(3), it)]
    emit("raiz_scandir", "OK")
    emit("raiz_primeras_entradas", ",".join(primeras) if primeras else "(vacía)")
except OSError as exc:
    emit("raiz_scandir", err_txt(exc))
    emit("raiz_scandir_clasificacion", clasificar(exc))
    fallo("A-C7-25", "no se pudo enumerar la raíz compartida: %s" % err_txt(exc))
except (TypeError, NotImplementedError) as exc:
    # R7.1: la capacidad estaba declarada pero el intérprete no la aplica a descriptores. Sólo
    # TypeError/NotImplementedError de scandir(<descriptor>) indican eso (el argumento es un entero
    # válido); los OSError de la raíz siguen siendo A-C7-25. Aborto A-C7-24, sin alternativa por ruta.
    emit("raiz_scandir", "CAPACIDAD_NO_UTILIZABLE")
    emit("raiz_scandir_excepcion", "%s: %s" % (type(exc).__name__, exc))
    fallo("A-C7-24", "os.scandir no admite un descriptor de directorio en este intérprete (%s); capacidad scandir_fd no utilizable" % type(exc).__name__)

# espacio disponible (informativo; su errno se registra pero no aborta)
try:
    sv = os.statvfs(fd_raiz)
    emit("raiz_statvfs", "OK")
    emit("raiz_libre_bytes", str(sv.f_bavail * sv.f_frsize))
except OSError as exc:
    emit("raiz_statvfs", err_txt(exc))
except (TypeError, ValueError):
    emit("raiz_statvfs", "NO_DISPONIBLE_CON_DESCRIPTOR")

if aborto:
    terminar()

# 2) el nombre dedicado no debe existir (ENOENT es el resultado esperado, no un fallo);
#    comprobado con fstatat sin seguir enlaces relativo al descriptor de la raíz
try:
    st_n = os.stat(nombre_nodo, dir_fd=fd_raiz, follow_symlinks=False)
    emit("nodo_lstat", "EXISTE")
    emit("nodo_es_enlace", str(stat.S_ISLNK(st_n.st_mode)))
    emit("nodo_st_dev", str(st_n.st_dev))
    emit("nodo_st_ino", str(st_n.st_ino))
    fallo("A-C7-10", "ya existe %s; se elige otra marca UTC" % nodo)
except OSError as exc:
    emit("nodo_lstat", err_txt(exc))
    if exc.errno != errno.ENOENT:
        emit("nodo_clasificacion", clasificar(exc))
        fallo("A-C7-25", "no se pudo comprobar la inexistencia de %s: %s" % (nodo, err_txt(exc)))

if aborto:
    terminar()

# 3) crear nodo y destino, SIEMPRE relativos al descriptor del padre ya abierto (nunca por
#    ruta), clasificando el errno exacto de cada mkdir. Lo creado se reabre con O_NOFOLLOW:
#    acredita que el nombre sigue designando un directorio real y ancla a ese objeto las
#    operaciones siguientes.
def clasificar_mkdir(exc, ruta):
    emit("%s_clasificacion" % etiqueta, clasificar(exc))
    if exc.errno in (errno.EACCES, errno.EPERM):
        fallo("A-C7-11", "permiso insuficiente en %s (EACCES/EPERM)" % ruta)
    elif exc.errno == errno.EEXIST:
        fallo("A-C7-10", "ya existe %s" % ruta)
    elif exc.errno in (errno.ENOTDIR, errno.ENOENT):
        fallo("A-C7-26", "componente inexistente o no directorio en %s" % ruta)
    else:
        fallo("A-C7-26", "mkdir de %s falló: %s" % (ruta, err_txt(exc)))

etiqueta = "mkdir_raiz_dedicada"
try:
    os.mkdir(nombre_nodo, 0o700, dir_fd=fd_raiz)
    nodo_creado = True
    emit(etiqueta, "OK")
    emit("%s_errno" % etiqueta, "0")
except OSError as exc:
    emit(etiqueta, "FALLO")
    emit("%s_errno" % etiqueta, str(exc.errno))
    emit("%s_errno_nombre" % etiqueta, errno.errorcode.get(exc.errno, "?"))
    clasificar_mkdir(exc, nodo)

fd_nodo = None
if not aborto:
    try:
        fd_nodo = os.open(nombre_nodo, marcas, dir_fd=fd_raiz)
        descriptores.append(fd_nodo)
        emit("nodo_open_sin_seguir", "OK")
    except OSError as exc:
        emit("nodo_open_sin_seguir", err_txt(exc))
        emit("nodo_open_clasificacion", clasificar(exc))
        fallo("A-C7-28", "no se pudo reabrir sin seguir enlaces el nodo recién creado: %s" % err_txt(exc))

fd_destino = None
if not aborto:
    etiqueta = "mkdir_destino"
    try:
        os.mkdir(nombre_destino, 0o700, dir_fd=fd_nodo)
        destino_creado = True
        emit(etiqueta, "OK")
        emit("%s_errno" % etiqueta, "0")
    except OSError as exc:
        emit(etiqueta, "FALLO")
        emit("%s_errno" % etiqueta, str(exc.errno))
        emit("%s_errno_nombre" % etiqueta, errno.errorcode.get(exc.errno, "?"))
        clasificar_mkdir(exc, destino)
    if not aborto:
        try:
            fd_destino = os.open(nombre_destino, marcas, dir_fd=fd_nodo)
            descriptores.append(fd_destino)
            emit("destino_open_sin_seguir", "OK")
        except OSError as exc:
            emit("destino_open_sin_seguir", err_txt(exc))
            emit("destino_open_clasificacion", clasificar(exc))
            fallo("A-C7-28", "no se pudo reabrir sin seguir enlaces el destino recién creado: %s" % err_txt(exc))

if aborto:
    terminar()      # lo que llegara a crearse queda registrado (nodo_creado/destino_creado); nada se borra

# 4) tipo del destino y enumeración (vacío obligatorio para la sonda), sobre el descriptor abierto
try:
    st_d = os.fstat(fd_destino)
    emit("destino_es_enlace", str(stat.S_ISLNK(st_d.st_mode)))
    emit("destino_isdir", str(stat.S_ISDIR(st_d.st_mode)))
    emit("destino_st_dev", str(st_d.st_dev))
    emit("destino_st_ino", str(st_d.st_ino))
    emit("destino_modo", oct(stat.S_IMODE(st_d.st_mode)))
    if stat.S_ISLNK(st_d.st_mode) or not stat.S_ISDIR(st_d.st_mode):
        fallo("A-C7-12", "el destino no es un directorio real sin enlace")
except OSError as exc:
    emit("destino_lstat", err_txt(exc))
    fallo("A-C7-28", "fstat del destino falló: no se puede acreditar identidad (%s)" % err_txt(exc))

entradas = None
try:
    with os.scandir(fd_destino) as it:
        entradas = [e.name for e in it]
    emit("destino_scandir", "OK")
    emit("destino_n_entradas", str(len(entradas)))
    emit("destino_vacio", str(len(entradas) == 0))
    if entradas:
        emit("destino_entradas", ",".join(entradas))
        fallo("A-C7-12", "el destino no está vacío (%d entradas)" % len(entradas))
except OSError as exc:
    emit("destino_scandir", err_txt(exc))
    emit("destino_scandir_clasificacion", clasificar(exc))
    fallo("A-C7-27", "no se pudo enumerar el destino: %s" % err_txt(exc))
except (TypeError, NotImplementedError) as exc:
    # R7.1: igual que en la raíz: capacidad scandir_fd no utilizable -> A-C7-24 (no A-C7-27).
    # Lo ya creado queda registrado en nodo_creado/destino_creado; nada se borra.
    emit("destino_scandir", "CAPACIDAD_NO_UTILIZABLE")
    emit("destino_scandir_excepcion", "%s: %s" % (type(exc).__name__, exc))
    fallo("A-C7-24", "os.scandir no admite un descriptor de directorio al enumerar el destino (%s); capacidad scandir_fd no utilizable" % type(exc).__name__)

# 5) identidad verificable: cada nombre (nodo dentro de la raíz, destino dentro del nodo),
#    consultado sin seguir enlaces y relativo al descriptor del padre, designa el mismo objeto
#    (st_dev, st_ino) que el descriptor abierto. Reconocimiento del objeto, no exclusividad.
try:
    a = os.stat(nombre_destino, dir_fd=fd_nodo, follow_symlinks=False)
    b = os.fstat(fd_destino)
    igual = (int(a.st_dev), int(a.st_ino)) == (int(b.st_dev), int(b.st_ino))
    emit("destino_identidad_estable", str(igual))
    if not igual:
        fallo("A-C7-28", "identidad (st_dev, st_ino) discordante entre el nombre y el descriptor del destino")
except OSError as exc:
    emit("destino_identidad_estable", "False")
    fallo("A-C7-28", "no se pudo revalidar la identidad del destino: %s" % err_txt(exc))
try:
    a = os.stat(nombre_nodo, dir_fd=fd_raiz, follow_symlinks=False)
    b = os.fstat(fd_nodo)
    igual = (int(a.st_dev), int(a.st_ino)) == (int(b.st_dev), int(b.st_ino))
    emit("nodo_identidad_estable", str(igual))
    if not igual:
        fallo("A-C7-28", "identidad (st_dev, st_ino) discordante entre el nombre y el descriptor del nodo")
except OSError as exc:
    emit("nodo_identidad_estable", "False")
    fallo("A-C7-28", "no se pudo revalidar la identidad del nodo: %s" % err_txt(exc))

# permisos efectivos orientativos: NO sustituyen a mkdir ni a scandir
for nombre, modo in (("r", os.R_OK), ("w", os.W_OK), ("x", os.X_OK)):
    try:
        emit("destino_access_%s" % nombre,
             str(os.access(nombre_destino, modo, dir_fd=fd_nodo, follow_symlinks=False)))
    except (OSError, NotImplementedError):
        emit("destino_access_%s" % nombre, "NO_COMPROBADO")
emit("destino_access_nota", "orientativo: los permisos efectivos del FUSE no se deducen de los bits")

# 6) invariantes que este bloque NO demuestra (quedan escritas en la evidencia) y garantías reales
emit("prueba_escritura", "mkdir_del_directorio_dedicado")
emit("ficheros_de_prueba_creados", "0")
emit("exclusividad_frente_a_terceros", "NO_DEMOSTRADA")
emit("identidad_inode_es_exclusividad", "False")
emit("garantia_ruta", "validada_componente_a_componente_y_abierta_con_O_NOFOLLOW")
emit("garantia_creacion", "relativa_a_descriptores_abiertos_nunca_por_ruta")
emit("garantia_enlaces", "ninguno_seguido_enlace_entre_comprobacion_y_apertura_rechazado")
emit("limitacion_toctou", "NO_DEMOSTRADA: sustitucion o renombre de un antecesor DESPUES de abrirlo; H3 revalida por ruta en B8")

terminar()
PY
rc=$?
if [ "$rc" -ne 0 ]; then
  cod="$(awk -F= '/^aborto=A-C7-/{print $2; exit}' "$SESION/control/compartido_pre.txt")"
  [ -n "$cod" ] || cod="A-C7-26"
  abortar "$cod" "almacenamiento compartido no utilizable; ver control/compartido_pre.txt" "$rc"
fi

SHARED_DIR="$(awk -F= '/^ruta=/{print $2; exit}' "$SESION/control/compartido_pre.txt")"
[ -n "$SHARED_DIR" ] || abortar A-C7-27 "el destino no quedó registrado en compartido_pre.txt" 27
printf 'SHARED_DIR=%s\n' "$SHARED_DIR"

sellar_bloque B5 PASS control/compartido_pre.txt || abortar A-C7-30 "no se pudo registrar B5" 30
printf 'B5=OK\n'
```

**Garantías y limitaciones reales de B5 (TOCTOU):** lo que el bloque garantiza es (1) que ningún
componente de la ruta validada es un enlace en el momento de validarlo, y que si se sustituye por un
enlace entre la comprobación y la apertura, la apertura con `O_NOFOLLOW` falla (`ELOOP`/`ENOTDIR`) y el
bloque aborta; (2) que las creaciones no pueden ser redirigidas por una sustitución posterior de la ruta,
porque se hacen relativas al descriptor del directorio ya abierto; (3) que los nombres creados se
reacreditan contra sus descriptores (`st_dev`, `st_ino`) antes de dar `PASS`. **No** se demuestra que un
antecesor ya abierto no haya sido renombrado o movido después de abrirse (el descriptor seguiría
designando al objeto original, no a su nueva posición en la ruta): esa condición queda fuera de lo que
B5 puede probar, se registra como `limitacion_toctou` en la evidencia y es **H3 (B8)** quien revalida la
ruta registrada contra el disco tras la ejecución. Tampoco se demuestra exclusividad frente a terceros.
Las primitivas (`dir_fd`, `O_NOFOLLOW`, `fstatat`) están verificadas en Linux con las pruebas sintéticas
de R7; en Android/Termux no se han ejecutado (`NOT_EXECUTED`). La capacidad `scandir_fd` (R7.1) se
comprueba contra `os.supports_fd` antes de crear nada y, si el intérprete no la declara o no la aplica
(`TypeError`/`NotImplementedError` al pasarle el descriptor), B5 aborta con `A-C7-24` sin usar un
`scandir` por ruta; tampoco está verificada en Android/Termux.

---

## B6 — Planificación (`--plan`): no ejecuta la sonda

Correcciones frente a R0: no se conmuta `set -e`/`set +e` en la shell del bloque (la invocación va en
**subshell**), los tres ficheros auxiliares se crean en exclusiva y el bloque verifica rc, JSON,
versión, estado `NOT_EXECUTED` y que el plan **no** escribió en el destino. Si algo falla, aborta de
inmediato y la evidencia se conserva.

```bash
# ---------------------------------------------------------------
# B6  --plan : describe la ejecución, NO la ejecuta
# ---------------------------------------------------------------
set +e
set -u
umask 077
type -t sellar_bloque >/dev/null 2>&1 || { printf 'ABORTO A-C7-01: pegar B0 en esta misma shell antes de B6\n' >&2; exit 2; }
[ -n "${SESION:-}" ]     || abortar A-C7-06 "SESION sin definir (ejecutar B1)" 2
[ -n "${SHARED_DIR:-}" ] || abortar A-C7-06 "SHARED_DIR sin definir (ejecutar B5)" 2

PLAN="$SESION/logs/plan.txt"
PLAN_ERR="$SESION/logs/plan_err.txt"
PLAN_RC="$SESION/logs/plan_rc.txt"
for f in "$PLAN" "$PLAN_ERR" "$PLAN_RC"; do
  if [ -e "$f" ] || [ -L "$f" ]; then
    abortar A-C7-30 "ya existe $f; no se sobrescribe" 30
  fi
done

# Ficheros de salida creados en exclusiva ANTES de invocar: `>` escribe después sobre
# ficheros que este mismo bloque acaba de crear vacíos, nunca sobre evidencia anterior.
crear_vacio "$PLAN"     || abortar A-C7-30 "no se pudo crear plan.txt" 30
crear_vacio "$PLAN_ERR" || abortar A-C7-30 "no se pudo crear plan_err.txt" 30
crear_vacio "$PLAN_RC"  || abortar A-C7-30 "no se pudo crear plan_rc.txt" 30

# Subshell: cualquier cambio de opciones de shell muere con ella.
( set +e
  "$PY" "$CAND" --plan > "$PLAN" 2> "$PLAN_ERR"
  exit $?
)
rc_plan=$?

escribir_nuevo "$PLAN_RC" <<EOF || abortar A-C7-30 "no se pudo escribir plan_rc.txt" 30
rc_plan=$rc_plan
rc_plan_origen=valor_devuelto_por_python_inmediatamente_despues_de_la_invocacion
comando=$PY \$CAND --plan
utc=$(date -u +%Y-%m-%dT%H:%M:%SZ)
EOF

"$PY" - "$SESION" "$rc_plan" <<'PY'
import errno, json, os, sys

ses = sys.argv[1]
rc_plan = int(sys.argv[2])
lineas = []
fallos = []
aborto = []

def emit(clave, valor):
    lineas.append("%s=%s" % (clave, valor))

def fallo(codigo, motivo):
    fallos.append("%s %s" % (codigo, motivo))
    aborto.append(codigo)

plan_path = os.path.join(ses, "logs", "plan.txt")

emit("bloque", "B6")
emit("rc_plan", str(rc_plan))

if rc_plan != 0:
    fallo("A-C7-13", "rc_plan distinto de cero (%d)" % rc_plan)

datos = None
try:
    with open(plan_path, "rb") as fh:
        datos = fh.read()
    emit("plan_bytes", str(len(datos)))
except OSError as exc:
    emit("plan_lectura", "errno=%s" % exc.errno)
    fallo("A-C7-13", "no se pudo leer el plan: errno=%s" % exc.errno)

plan = None
if datos is not None:
    try:
        plan = json.loads(datos.decode("utf-8"))
        emit("plan_json", "OK")
    except Exception as exc:
        emit("plan_json", "%s: %s" % (type(exc).__name__, exc))
        fallo("A-C7-13", "el plan no es JSON parseable")

if isinstance(plan, dict):
    requeridas = ("probe_id", "probe_name", "probe_version", "status", "operations_if_authorized", "h3_anchor")
    for clave in requeridas:
        if clave not in plan:
            fallo("A-C7-13", "el plan no contiene la clave %s" % clave)
    emit("plan_status", str(plan.get("status")))
    if plan.get("status") != "NOT_EXECUTED":
        fallo("A-C7-13", "el plan no declara NOT_EXECUTED")
    emit("plan_probe_version", str(plan.get("probe_version")))
    if plan.get("probe_version") != "1.5.2-at01r6":
        fallo("A-C7-13", "versión del plan distinta de 1.5.2-at01r6")

    ancla = plan.get("h3_anchor")
    if not isinstance(ancla, dict):
        fallo("A-C7-13", "h3_anchor ausente o no es objeto")
    else:
        emit("plan_h3_root_slash_used", str(ancla.get("root_slash_used")))
        if ancla.get("root_slash_used") is not False:
            fallo("A-C7-13", "el plan no acredita root_slash_used=False")
        emit("plan_h3_strategy", str(ancla.get("strategy")))

    ops = plan.get("operations_if_authorized")
    if not isinstance(ops, list) or not ops:
        fallo("A-C7-13", "operations_if_authorized ausente o vacía")
    else:
        texto = " ".join(str(o).lower() for o in ops)
        emit("plan_operations_n", str(len(ops)))
        if "abrir '/'" in texto or "abrir / " in texto or "usar '/' como ancla" in texto:
            fallo("A-C7-13", "el plan describe abrir '/' como ancla")
else:
    fallo("A-C7-13", "el plan no es un objeto JSON")

# El modo --plan no debe haber creado nada en el destino dedicado.
destino = None
try:
    with open(os.path.join(ses, "control", "compartido_pre.txt"), encoding="utf-8") as fh:
        for ln in fh:
            if ln.startswith("ruta="):
                destino = ln.split("=", 1)[1].strip()
                break
except OSError as exc:
    emit("destino_lectura", "errno=%s" % exc.errno)
    fallo("A-C7-29", "no se pudo leer la ruta del destino: errno=%s" % exc.errno)

if destino:
    emit("destino", destino)
    try:
        with os.scandir(destino) as it:
            sobrantes = [e.name for e in it]
        emit("destino_entradas_tras_plan", str(len(sobrantes)))
        if sobrantes:
            emit("destino_sobrantes", ",".join(sobrantes))
            fallo("A-C7-29", "el modo plan dejó %d entradas en el destino" % len(sobrantes))
    except OSError as exc:
        emit("destino_scandir", "errno=%s" % exc.errno)
        fallo("A-C7-29", "no se pudo enumerar el destino tras el plan: errno=%s" % exc.errno)

emit("sonda_ejecutada", "False")
estado = "PASS" if not fallos else "FAIL"
emit("estado", estado)
for f in fallos:
    emit("fallo", f)
emit("aborto", aborto[0] if aborto else "NINGUNO")

salida = os.path.join(ses, "logs", "plan_verificacion.txt")
if fallos:
    try:
        with open(salida, "x", encoding="utf-8") as fh:
            fh.write("\n".join(lineas) + "\n")
    except OSError:
        pass
    sys.stderr.write("\n".join(lineas) + "\n")
    sys.exit(int(aborto[0].split("-")[-1]))

try:
    with open(salida, "x", encoding="utf-8") as fh:
        fh.write("\n".join(lineas) + "\n")
except FileExistsError:
    sys.stderr.write("ABORTO A-C7-30: %s ya existe\n" % salida)
    sys.exit(30)

print("\n".join(lineas))
sys.exit(0)
PY
rc=$?
if [ "$rc" -ne 0 ]; then
  cod="A-C7-$rc"
  case "$rc" in
    13|29) : ;;
    *) cod="A-C7-13" ;;
  esac
  abortar "$cod" "verificación del plan fallida (rc=$rc); la evidencia se conserva" "$rc"
fi

sellar_bloque B6 PASS logs/plan.txt logs/plan_rc.txt logs/plan_verificacion.txt \
  || abortar A-C7-30 "no se pudo registrar B6" 30
printf 'B6=OK (plan verificado; la sonda NO se ha ejecutado)\n'
```

---

## B7 — Única invocación de la sonda (BLOQUEADO)

> **NO EJECUTAR** sin auditoría de Cris y autorización expresa del usuario.

`C7_AUTORIZADO=SI` es una **barrera accidental**: impide que un copiar-y-pegar, un script o una
repetición de historial lancen la sonda por descuido. **No es una autorización humana verificable**:
la shell no puede demostrar quién escribió esa variable ni con qué consentimiento. La autorización
real es externa a este paquete (auditoría + adjudicación + autorización expresa documentadas).

Antes de invocar nada, la barrera comprueba: los seis registros `B1`–`B6` existen, son **ficheros
regulares** (no enlaces), pertenecen a **esta** sesión y están en `PASS`; cada evidencia declarada
existe y su **SHA-256** coincide con el registrado; las precondiciones de B0 se **re-verifican en
vivo**; `json/` sigue vacío; no hay salida de una ejecución previa; y el destino sigue **vacío** y es
el mismo que se registró en B5. Cualquier falta, `UNKNOWN`, `FAIL` o incoherencia ⇒ **no se invoca**.

```bash
# ---------------------------------------------------------------
# B7  ejecución de la sonda (ÚNICA invocación del paquete)
# ---------------------------------------------------------------
set +e
set -u
umask 077
type -t sellar_bloque >/dev/null 2>&1 || { printf 'ABORTO A-C7-01: pegar B0 en esta misma shell antes de B7\n' >&2; exit 2; }

# Barrera accidental, NO autorización verificable.
[ "${C7_AUTORIZADO:-}" = "SI" ] || abortar A-C7-00 "barrera accidental: export C7_AUTORIZADO=SI (no es una autorización verificable)" 90

"$PY" - "$SESION" "${SHARED_DIR:-}" <<'PY'
import errno, hashlib, json, os, stat, sys

ses = sys.argv[1]
shared_env = sys.argv[2] if len(sys.argv) > 2 else ""
salida = os.path.join(ses, "control", "barrera_b7.txt")
lineas = []
fallos = []
aborto = []

def emit(clave, valor):
    lineas.append("%s=%s" % (clave, valor))

def fallo(codigo, motivo):
    fallos.append("%s %s" % (codigo, motivo))
    aborto.append(codigo)

def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as fh:
        for bloque in iter(lambda: fh.read(65536), b""):
            h.update(bloque)
    return h.hexdigest()

def regular(p):
    try:
        st = os.lstat(p)
    except OSError as exc:
        return False, "lstat errno=%s(%s)" % (exc.errno, errno.errorcode.get(exc.errno, "?")), exc.errno
    if stat.S_ISLNK(st.st_mode):
        return False, "es un enlace simbólico", None
    if not stat.S_ISREG(st.st_mode):
        return False, "no es un fichero regular", None
    if st.st_size == 0:
        return False, "fichero vacío", None
    return True, "OK", None

emit("bloque", "B7")
emit("barrera", "C7_AUTORIZADO=SI (accidental, no verificable)")
emit("sesion", ses)

# --- precondiciones de B0, re-verificadas en vivo ---
rutas = os.path.join(os.environ.get("HOME", ""), ".pc02_c7_rutas.env")
ok, motivo, _ = regular(rutas)
emit("precondicion=P-01", "PASS" if ok else "FAIL")
if not ok:
    fallo("A-C7-01", "configuración de rutas no utilizable: %s" % motivo)

cand = os.environ.get("CAND", "")
if not cand.startswith("/"):
    emit("precondicion=P-02", "FAIL")
    fallo("A-C7-02", "CAND ausente o no absoluta en el entorno")
else:
    emit("precondicion=P-02", "PASS")

ok, motivo, _ = regular(cand) if cand else (False, "CAND vacía", None)
emit("precondicion=P-03", "PASS" if ok else "FAIL")
if not ok:
    fallo("A-C7-02", "CAND no acreditada como fichero regular: %s" % motivo)

# P-38: la candidata se reacredita AQUÍ, no se confía en lo que dijo B2 hace minutos.
SHA_ESPERADO = "cef96275a0f644549cb7412169e3986c699c034f5b4acfaf62f54b856044709f"
if ok:
    sha_cand = sha(cand)
    emit("precondicion=P-38", "PASS" if sha_cand == SHA_ESPERADO else "FAIL")
    emit("sha256_recalculado", sha_cand)
    if sha_cand != SHA_ESPERADO:
        fallo("A-C7-03", "la candidata cambió desde B2: SHA-256 distinto del acreditado")
else:
    emit("precondicion=P-38", "FAIL")

py = os.environ.get("PY", "")
emit("precondicion=P-04", "PASS" if (py and os.access(py, os.X_OK)) else "FAIL")
if not (py and os.access(py, os.X_OK)):
    fallo("A-C7-04", "el intérprete no es ejecutable")

# --- registros B1..B6 y sus evidencias ---
for bloque in ("B1", "B2", "B3", "B4", "B5", "B6"):
    ruta = os.path.join(ses, "control", "bloques", "%s.txt" % bloque)
    ok, motivo, _ = regular(ruta)
    if not ok:
        emit("registro_%s" % bloque, "AUSENTE_O_INVALIDO")
        fallo("A-C7-31", "registro %s no utilizable: %s" % (bloque, motivo))
        continue
    datos = {}
    evidencias = []
    with open(ruta, encoding="utf-8") as fh:
        for ln in fh:
            ln = ln.rstrip("\n")
            if ln.startswith("evidencia="):
                evidencias.append(ln.split("=", 1)[1])
            elif "=" in ln:
                k, v = ln.split("=", 1)
                datos[k] = v
    problemas = []
    if datos.get("bloque") != bloque:
        problemas.append("bloque=%r" % datos.get("bloque"))
    if datos.get("estado") != "PASS":
        problemas.append("estado=%r" % datos.get("estado"))
    if datos.get("sesion") != ses:
        problemas.append("sesion distinta")
    if not evidencias:
        problemas.append("sin evidencia declarada")
    if problemas:
        emit("registro_%s" % bloque, "INCOHERENTE")
        fallo("A-C7-31", "registro %s incoherente (%s)" % (bloque, "; ".join(problemas)))
        continue
    emit("registro_%s" % bloque, "PASS")
    for item in evidencias:
        if ":" not in item:
            fallo("A-C7-32", "entrada de evidencia mal formada en %s" % bloque)
            continue
        rel, esperado = item.rsplit(":", 1)
        ruta_ev = os.path.join(ses, rel)
        ok, motivo, _ = regular(ruta_ev)
        if not ok:
            emit("evidencia_%s" % rel.replace("/", "_"), "INUTILIZABLE")
            fallo("A-C7-32", "evidencia %s no utilizable: %s" % (rel, motivo))
            continue
        obtenido = sha(ruta_ev)
        if obtenido != esperado:
            emit("evidencia_%s" % rel.replace("/", "_"), "SHA256_DISTINTO")
            fallo("A-C7-32", "evidencia %s con SHA-256 distinto del registrado" % rel)
        else:
            emit("evidencia_%s" % rel.replace("/", "_"), "SHA256_OK")

# --- evidencias obligatorias de B1..B6 ---
obligatorias = (
    "registro/sesion.txt",
    "registro/entrada.txt",
    "logs/preflight.txt",
    "logs/dependencias.txt",
    "control/compartido_pre.txt",
    "logs/plan.txt",
    "logs/plan_rc.txt",
)
for rel in obligatorias:
    ok, motivo, codigo = regular(os.path.join(ses, rel))
    emit("obligatoria_%s" % rel.replace("/", "_"), "OK" if ok else "FALTA")
    if not ok:
        fallo("A-C7-32", "evidencia obligatoria %s: %s" % (rel, motivo))

# --- json/ vacío y sin salidas previas ---
try:
    with os.scandir(os.path.join(ses, "json")) as it:
        restos = [e.name for e in it]
    emit("json_entradas", str(len(restos)))
    if restos:
        fallo("A-C7-15", "json/ no está vacío antes de ejecutar: %s" % ",".join(restos))
except OSError as exc:
    emit("json_scandir", "errno=%s" % exc.errno)
    fallo("A-C7-15", "no se pudo enumerar json/: errno=%s" % exc.errno)

for rel in ("logs/run.txt", "logs/run_err.txt", "logs/run_rc.txt", "json/resultado.json"):
    p = os.path.join(ses, rel)
    try:
        os.lstat(p)
        emit("previo_%s" % rel.replace("/", "_"), "EXISTE")
        fallo("A-C7-15", "ya existe %s: se conserva y no se sobrescribe" % rel)
    except OSError as exc:
        if exc.errno == errno.ENOENT:
            emit("previo_%s" % rel.replace("/", "_"), "AUSENTE_OK")
        else:
            emit("previo_%s" % rel.replace("/", "_"), "errno=%s" % exc.errno)
            fallo("A-C7-15", "no se pudo comprobar %s: errno=%s" % (rel, exc.errno))

# --- rc_plan y coherencia del plan ---
rc_plan = None
try:
    with open(os.path.join(ses, "logs", "plan_rc.txt"), encoding="utf-8") as fh:
        for ln in fh:
            if ln.startswith("rc_plan="):
                rc_plan = int(ln.split("=", 1)[1].strip())
                break
except OSError as exc:
    emit("rc_plan_lectura", "errno=%s" % exc.errno)
except ValueError:
    emit("rc_plan_lectura", "NO_NUMERICO")
if rc_plan != 0:
    emit("rc_plan", str(rc_plan))
    fallo("A-C7-13", "rc_plan ausente o distinto de cero")
else:
    emit("rc_plan", "0")

try:
    with open(os.path.join(ses, "logs", "plan.txt"), "rb") as fh:
        plan = json.loads(fh.read().decode("utf-8"))
    emit("plan_status", str(plan.get("status")))
    if plan.get("status") != "NOT_EXECUTED" or plan.get("probe_version") != "1.5.2-at01r6":
        fallo("A-C7-13", "el plan no acredita NOT_EXECUTED / 1.5.2-at01r6")
except Exception as exc:
    emit("plan_lectura", "%s" % type(exc).__name__)
    fallo("A-C7-13", "plan.txt no parseable: %s" % type(exc).__name__)

# --- destino: misma ruta que en B5, vacío, sin enlaces ---
destino = None
try:
    with open(os.path.join(ses, "control", "compartido_pre.txt"), encoding="utf-8") as fh:
        for ln in fh:
            if ln.startswith("ruta="):
                destino = ln.split("=", 1)[1].strip()
                break
except OSError as exc:
    fallo("A-C7-27", "no se pudo leer la ruta registrada: errno=%s" % exc.errno)

emit("destino_registrado", destino or "(sin registrar)")
if shared_env and destino and shared_env != destino:
    fallo("A-C7-31", "SHARED_DIR del entorno distinto del registrado en B5")

if destino:
    try:
        st = os.lstat(destino)
        emit("destino_isdir", str(stat.S_ISDIR(st.st_mode)))
        emit("destino_es_enlace", str(stat.S_ISLNK(st.st_mode)))
        if stat.S_ISLNK(st.st_mode) or not stat.S_ISDIR(st.st_mode):
            fallo("A-C7-12", "el destino ya no es un directorio real")
        with os.scandir(destino) as it:
            sobrantes = [e.name for e in it]
        emit("destino_vacio", str(len(sobrantes) == 0))
        if sobrantes:
            fallo("A-C7-12", "el destino no está vacío: %s" % ",".join(sobrantes))
    except OSError as exc:
        emit("destino_error", "errno=%s(%s)" % (exc.errno, errno.errorcode.get(exc.errno, "?")))
        if exc.errno in (errno.EACCES, errno.EPERM):
            fallo("A-C7-25", "destino inaccesible antes de ejecutar (EACCES/EPERM)")
        else:
            fallo("A-C7-27", "no se pudo comprobar el destino: errno=%s" % exc.errno)

estado = "PASS" if not fallos else "FAIL"
emit("barrera_estado", estado)
for f in fallos:
    emit("fallo", f)
emit("aborto", aborto[0] if aborto else "NINGUNO")

try:
    with open(salida, "x", encoding="utf-8") as fh:
        fh.write("\n".join(lineas) + "\n")
except FileExistsError:
    sys.stderr.write("ABORTO A-C7-30: %s ya existe\n" % salida)
    sys.exit(30)
except OSError as exc:
    sys.stderr.write("ABORTO A-C7-31: no se pudo escribir la barrera errno=%s\n" % exc.errno)
    sys.exit(31)

print("\n".join(lineas))
sys.exit(0 if not fallos else int(aborto[0].split("-")[-1]))
PY
rc_barrera=$?
if [ "$rc_barrera" -ne 0 ]; then
  cod="$(awk -F= '/^aborto=A-C7-/{print $2; exit}' "$SESION/control/barrera_b7.txt")"
  [ -n "$cod" ] || cod="A-C7-31"
  abortar "$cod" "barrera B7 NO satisfecha: no se invoca la sonda (ver control/barrera_b7.txt)" "$rc_barrera"
fi

# Salidas creadas en exclusiva antes de invocar; `>` escribe después sobre esos ficheros vacíos.
JSON="$SESION/json/resultado.json"
crear_vacio "$SESION/logs/run.txt"     || abortar A-C7-15 "no se pudo crear logs/run.txt" 15
crear_vacio "$SESION/logs/run_err.txt" || abortar A-C7-15 "no se pudo crear logs/run_err.txt" 15

( set +e
  "$PY" "$CAND" --ejecutar-sonda-fase0 --dir-compartido "$SHARED_DIR" --json-out "$JSON" \
        > "$SESION/logs/run.txt" 2> "$SESION/logs/run_err.txt"
  exit $?
)
rc_run=$?

# El código se guarda de inmediato, tal cual, sin normalizar y sin tuberías.
escribir_nuevo "$SESION/logs/run_rc.txt" <<EOF || abortar A-C7-30 "no se pudo escribir run_rc.txt" 30
rc_run=$rc_run
rc_run_origen=valor_devuelto_por_python_inmediatamente_despues_de_la_invocacion
rc_plan=$(awk -F= '/^rc_plan=/{print $2; exit}' "$SESION/logs/plan_rc.txt")
dir_compartido=$SHARED_DIR
json_out=$JSON
dominio_privado=NO_PASADO
utc_fin=$(date -u +%Y-%m-%dT%H:%M:%SZ)
EOF

if [ "$rc_run" -eq 0 ]; then estado_b7="PASS"; else estado_b7="FAIL"; fi
sellar_bloque B7 "$estado_b7" logs/run_rc.txt logs/run.txt logs/run_err.txt \
  || abortar A-C7-30 "no se pudo registrar B7" 30

printf 'B7 terminado: rc_run=%s (stdout en logs/run.txt, stderr en logs/run_err.txt)\n' "$rc_run"
```

**Propiedades del bloque:**

- **una sola invocación de la sonda en todo el paquete**, y está aquí;
- **sin tuberías**: no hay `PIPESTATUS`, no se usa `|| true`, `$?` se captura inmediatamente y se
  escribe sin normalizar;
- `stdout` y `stderr` en ficheros distintos, creados en exclusiva;
- la invocación va en subshell: ningún cambio de opciones de shell sale de ahí;
- si el proceso se interrumpe, lo ya creado se conserva;
- ninguna decisión de este bloque depende de `C7_AUTORIZADO` más allá de la barrera accidental: las
  precondiciones se comprueban de verdad, contra la sesión y contra el disco.

---

## B8 — Auditoría posterior estricta (sólo lectura)

Dieciséis comprobaciones. **Un campo ausente no es un PASS**: se registra como `UNKNOWN` y la
auditoría no puede ser `OK`. `null`, `None`, listas vacías y claves inexistentes **no** se convierten
en resultados favorables. `grep` no se usa como validación de estructura ni de integridad: el JSON se
parsea, se tipa y se contrasta contra el disco.

**Regla uniforme de clasificación (R3, refinada en R4 y R5).** Un campo obligatorio **ausente**, nulo, vacío o de **tipo
incorrecto** impide concluir: `UNKNOWN`. Un campo **presente**, con el tipo esperado y valor contrario
al contrato, es una contradicción demostrada: `FAIL`. La única excepción de tipo, documentada, es la de
los campos numéricos de diferencia PCM (`max_abs_diff_reader1/2`, `cross_check_max_abs_diff`): un valor
presente que no sea un número JSON (por ejemplo `"0.0"` en texto) es `FAIL`, porque el contrato exige un
número y el texto no se convierte a cero ni se degrada a «desconocido».

Los cierres y las fases del **check 14** se clasifican con `clasificar_estado_textual` (R5): ausente,
`null`, cadena vacía o de espacios y tipo incorrecto son `UNKNOWN`; el texto admitido es conforme y el
texto no vacío fuera del contrato es `FAIL` (ancla: sólo `CLOSED_CONFIRMED`).

Los campos `h3_destination_validation.reason` (check 7) y `winner_declared` (check 16) tienen además un
**contrato de tipo propio** (`null | str`) con las seis ramas de la tabla de §«Cambios de R4»: en ellos
`null` es el valor conforme y cualquier texto no vacío es `FAIL`; la ausencia, la cadena vacía o de
espacios y los tipos incorrectos son `UNKNOWN`. No se usa `valor is not None` como criterio de
contradicción.

**El destino compartido no se da por bueno (R3).** B8 no confía en la evidencia de B5 ni la salta: la
relee, la contrasta con el disco y exige que `run_dir_path` sea un hijo **directo** de ese destino, con
la misma identidad que declara el informe. Si no hay evidencia o no se puede comprobar, el resultado es
`UNKNOWN`; nunca `PASS` por omisión. Este bloque **no** usa `os.path.isdir` como criterio: usa `lstat`,
`stat` y `scandir` con su `errno`, porque `isdir` oculta `EACCES` y no aporta identidad.

```bash
# ---------------------------------------------------------------
# B8  auditoría del JSON y de los artefactos (no modifica nada)
# ---------------------------------------------------------------
set +e
set -u
type -t sellar_bloque >/dev/null 2>&1 || { printf 'ABORTO A-C7-01: pegar B0 en esta misma shell antes de B8\n' >&2; exit 2; }
[ -n "${SESION:-}" ] || abortar A-C7-06 "SESION sin definir" 2
[ -f "$SESION/json/resultado.json" ] || abortar A-C7-16 "no hay JSON que auditar" 16

"$PY" - "$SESION" <<'PY'
import errno, hashlib, json, math, os, re, stat, sys, time

ses = sys.argv[1]
salida = os.path.join(ses, "control", "auditoria.txt")
VERSION = "1.5.2-at01r6"
POLITICA = "MANUAL_ONLY_CONSERVED_FOR_INSPECTION"
CIERRES_OK = {"CLOSED_CONFIRMED", "NOT_ENTERED"}
AUSENTE = object()

lineas, fallos, desconocidos, checks = [], [], [], []
cache_sha = {}

def emit(clave, valor=None):
    lineas.append(clave if valor is None else "%s=%s" % (clave, valor))

def check(numero, nombre, resultado, detalle=""):
    checks.append((numero, nombre, resultado))
    emit("check=%02d %s %s%s" % (numero, nombre, resultado, (" detalle=" + detalle) if detalle else ""))
    if resultado == "FAIL":
        fallos.append("%02d %s (%s)" % (numero, nombre, detalle))
    elif resultado == "UNKNOWN":
        desconocidos.append("%02d %s (%s)" % (numero, nombre, detalle))

def campo(cont, ruta):
    cur = cont
    for k in ruta:
        if not isinstance(cur, dict) or k not in cur:
            return AUSENTE
        cur = cur[k]
    return cur

def sha(p):
    if p not in cache_sha:
        h = hashlib.sha256()
        with open(p, "rb") as fh:
            for bloque in iter(lambda: fh.read(65536), b""):
                h.update(bloque)
        cache_sha[p] = h.hexdigest()
    return cache_sha[p]

def regular(p):
    try:
        st = os.lstat(p)
    except OSError as exc:
        return False, "errno=%s(%s)" % (exc.errno, errno.errorcode.get(exc.errno, "?")), exc.errno
    if stat.S_ISLNK(st.st_mode):
        return False, "es un enlace", None
    if not stat.S_ISREG(st.st_mode):
        return False, "no es un fichero regular", None
    if st.st_size == 0:
        return False, "fichero vacío", None
    return True, "OK", None

emit("bloque", "B8")
emit("utc", time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()))
emit("sesion", ses)
emit("version_esperada", VERSION)

# ---------- comprobación 1: rc_run ----------
rc_run = None
rc_path = os.path.join(ses, "logs", "run_rc.txt")
ok, motivo, _ = regular(rc_path)
if not ok:
    emit("run_rc", "INUTILIZABLE %s" % motivo)
else:
    with open(rc_path, encoding="utf-8") as fh:
        for ln in fh:
            if ln.startswith("rc_run="):
                try:
                    rc_run = int(ln.split("=", 1)[1].strip())
                except ValueError:
                    rc_run = None
                break
check(1, "rc_run_cero",
      "PASS" if rc_run == 0 else ("UNKNOWN" if rc_run is None else "FAIL"),
      "rc_run=%r" % (rc_run,))

# ---------- comprobación 2: JSON parseable y estructura ----------
json_path = os.path.join(ses, "json", "resultado.json")
ok, motivo, _ = regular(json_path)
emit("json_estado", "OK" if ok else "INUTILIZABLE")
emit("json_motivo", motivo)
d = None
if ok:
    emit("json_bytes", str(os.lstat(json_path).st_size))
    emit("json_sha256", sha(json_path))
    try:
        with open(json_path, "rb") as fh:
            crudo = fh.read()

        def sin_duplicados(pares):
            obj = {}
            for k, v in pares:
                if k in obj:
                    raise ValueError("clave duplicada: %s" % k)
                obj[k] = v
            return obj

        d = json.loads(crudo.decode("utf-8"), object_pairs_hook=sin_duplicados)
    except Exception as exc:
        check(2, "json_parseable_y_estructura", "UNKNOWN", "%s: %s" % (type(exc).__name__, exc))
        d = None

if ok and d is not None:
    problemas = []
    esperadas = {
        "probe_id": str, "probe_name": str, "probe_version": str, "timestamp_utc": str,
        "platform": dict, "dependencies": dict, "cleanup_policy": str,
        "locations": dict, "status": str, "json_out": dict,
    }
    if not isinstance(d, dict):
        problemas.append("la raíz no es un objeto")
    else:
        for clave, tipo in esperadas.items():
            if clave not in d:
                problemas.append("falta %s" % clave)
            elif isinstance(d[clave], bool) or not isinstance(d[clave], tipo):
                problemas.append("%s con tipo inesperado" % clave)
        jout = d.get("json_out")
        if isinstance(jout, dict):
            emit("json_out_written", repr(jout.get("written")))
            if jout.get("written") is not True:
                problemas.append("json_out.written no es True")
        deps = d.get("dependencies")
        if isinstance(deps, dict):
            for clave in ("numpy_version", "soundfile_version", "libsndfile_version"):
                valor = deps.get(clave)
                emit("dependencia_%s" % clave, repr(valor))
                if not isinstance(valor, str) or not valor:
                    problemas.append("dependencies.%s no acreditada" % clave)
    check(2, "json_parseable_y_estructura",
          "UNKNOWN" if problemas else "PASS", "; ".join(problemas))
elif ok:
    pass  # ya registrado como UNKNOWN arriba
else:
    check(2, "json_parseable_y_estructura", "UNKNOWN", "json inutilizable: %s" % motivo)

# Si el JSON no es utilizable, ninguna comprobación posterior puede concluir: es UNKNOWN, no FAIL.
# Un FAIL exige un valor PRESENTE y contrario a lo exigido; la ausencia nunca se convierte en PASS.
json_utilizable = ok and d is not None

def clasificar(fallos, desconocidos=()):
    if not json_utilizable:
        return "UNKNOWN"
    if fallos:
        return "FAIL"
    if desconocidos:
        return "UNKNOWN"
    return "PASS"

def muestra(valor):
    return "AUSENTE" if valor is AUSENTE else repr(valor)

def clasificar_nulo_o_texto(valor, etiqueta, nulo_conforme, fallos, desconocidos):
    """Contrato de tipo `null | str` para un campo concreto (R4).

    - ausente                      -> UNKNOWN (no hay dato que interpretar)
    - null                         -> conforme sólo si el contrato lo admite; si no, UNKNOWN
    - cadena vacía o de espacios   -> UNKNOWN (no es un valor interpretable)
    - otro tipo (int, bool, list, dict, ...) -> UNKNOWN (tipo incorrecto, no contradicción)
    - cadena no vacía              -> FAIL: el tipo es válido y el valor contradice el estado
                                      exigido, sea cual sea el texto.

    No se usa `valor is not None` como criterio de contradicción: eso convertía un tipo
    incorrecto en FAIL por inferencia.
    """
    emit(etiqueta.replace(".", "_"), muestra(valor))
    if valor is AUSENTE:
        desconocidos.append("%s ausente" % etiqueta)
        return
    if valor is None:
        if not nulo_conforme:
            desconocidos.append("%s nulo no admitido por el contrato" % etiqueta)
        return
    if isinstance(valor, bool) or not isinstance(valor, str):
        desconocidos.append("%s de tipo incorrecto (%s)" % (etiqueta, type(valor).__name__))
        return
    if not valor.strip():
        desconocidos.append("%s vacío o solo espacios" % etiqueta)
        return
    fallos.append("%s=%r (se exige null)" % (etiqueta, valor))


def clasificar_estado_textual(valor, etiqueta, admitidos, fallos, desconocidos):
    """Estado textual de un cierre o de una fase (R5).

    - ausente o `null`                -> UNKNOWN (no hay estado que interpretar)
    - cadena vacía o de sólo espacios -> UNKNOWN (no es un estado interpretable)
    - tipo incorrecto (int, bool, list, dict, ...) -> UNKNOWN: un tipo equivocado NUNCA es una
      contradicción demostrada
    - cadena no vacía fuera del contrato -> FAIL (contradicción demostrada)
    - cadena no vacía admitida        -> conforme: no añade nada a ninguna lista

    `admitidos` es el conjunto exacto de estados que el contrato acepta para ese campo: los
    dos de `CIERRES_OK` para un cierre ordinario, sólo `CLOSED_CONFIRMED` para el ancla y el
    valor esperado de `FASES_B1`/`FASES_B2` para una fase. No se define ningún otro estado.
    """
    if valor is AUSENTE or valor is None:
        desconocidos.append("%s ausente o nula" % etiqueta)
        return
    if isinstance(valor, bool) or not isinstance(valor, str):
        desconocidos.append("%s de tipo incorrecto (%s)" % (etiqueta, type(valor).__name__))
        return
    if not valor.strip():
        desconocidos.append("%s vacía o sólo espacios" % etiqueta)
        return
    if valor not in admitidos:
        fallos.append("%s=%r (admitidos: %s)" % (etiqueta, valor, ", ".join(sorted(admitidos))))


def cmp_exacto(numero, nombre, valor, esperado):
    if valor is AUSENTE:
        check(numero, nombre, "UNKNOWN", "campo ausente")
        return
    if valor is None:
        check(numero, nombre, "UNKNOWN", "campo nulo")
        return
    if isinstance(esperado, bool):
        if valor is not esperado:
            check(numero, nombre, "FAIL", repr(valor))
            return
    elif valor != esperado:
        check(numero, nombre, "FAIL", repr(valor))
        return
    check(numero, nombre, "PASS", valor if isinstance(valor, str) else repr(valor))

lo = d if isinstance(d, dict) else AUSENTE
loc = campo(lo, ["locations"])
comp = campo(lo, ["locations", "android_compartido"]) if loc is not AUSENTE else AUSENTE
priv = campo(lo, ["locations", "termux_privado"]) if loc is not AUSENTE else AUSENTE

# ---------- comprobaciones 3 a 6 ----------
cmp_exacto(3, "probe_version_exacta", campo(lo, ["probe_version"]), VERSION)
cmp_exacto(4, "status_global_pass", campo(lo, ["status"]), "PASS")
cmp_exacto(5, "termux_privado_no_ejecutado", campo(priv, ["status"]), "NOT_EXECUTED")
if isinstance(priv, dict) and set(priv.keys()) != {"status"}:
    emit("aviso_privado_claves", ",".join(sorted(priv.keys())))
cmp_exacto(6, "android_compartido_pass", campo(comp, ["status"]), "PASS")

# ---------- comprobación 7: H3 ----------
# Regla uniforme de clasificación (D3): un campo obligatorio AUSENTE, nulo, vacío o de tipo
# incorrecto impide concluir y da UNKNOWN; un campo PRESENTE con el tipo correcto y valor contrario
# al contrato es una contradicción demostrada y da FAIL. Nunca al revés.
h3 = campo(comp, ["h3_destination_validation"]) if comp is not AUSENTE else AUSENTE
p_h3_f, p_h3_u = [], []
if h3 is AUSENTE:
    p_h3_u.append("h3_destination_validation ausente")
elif not isinstance(h3, dict):
    p_h3_u.append("h3_destination_validation no es objeto (%s)" % type(h3).__name__)
else:
    criticos = [
        ("status", "PASS"),
        ("strategy", "anclaje_privado_descenso_relativo"),
        ("root_slash_used", False),
        ("symlinks_followed", False),
        ("anchor_identity_confirmed", True),
        ("anchor_realpath_matches", True),
        ("destination_identity_confirmed", True),
        ("empty_dir_confirmed", True),
        ("opath_used_for_traversal", False),
        ("descriptors_closed", True),
        ("probe_version", VERSION),
    ]
    for clave, esperado in criticos:
        if clave not in h3:
            p_h3_u.append("%s ausente" % clave)
            continue
        valor = h3[clave]
        emit("h3_%s" % clave, muestra(valor))
        if valor is None:
            p_h3_u.append("%s nulo" % clave)
            continue
        if isinstance(esperado, bool):
            if not isinstance(valor, bool):
                p_h3_u.append("%s no booleano (%r)" % (clave, valor))
                continue
        else:
            if not isinstance(valor, str):
                p_h3_u.append("%s no textual (%r)" % (clave, valor))
                continue
            if not valor.strip():
                p_h3_u.append("%s vacío" % clave)
                continue
        if valor != esperado:
            p_h3_f.append("%s=%r (esperado %r)" % (clave, valor, esperado))

    # reason: contrato `null | str` (verificado en la candidata R6: se inicializa a None,
    # se rellena con un texto en cada rechazo y se vuelve a None en el camino PASS).
    # null es el ÚNICO valor conforme en un PASS; cualquier texto no vacío es FAIL; el resto
    # de tipos y la ausencia son UNKNOWN.
    clasificar_nulo_o_texto(h3["reason"] if "reason" in h3 else AUSENTE,
                            "h3.reason", True, p_h3_f, p_h3_u)

    # anchor_path: obligatorio, textual, no vacío y absoluto.
    if "anchor_path" not in h3:
        p_h3_u.append("anchor_path ausente")
    else:
        ancla = h3["anchor_path"]
        emit("h3_anchor_path", muestra(ancla))
        if not isinstance(ancla, str):
            p_h3_u.append("anchor_path no textual (%r)" % (ancla,))
        elif not ancla.strip():
            p_h3_u.append("anchor_path vacío")
        elif not ancla.startswith("/"):
            p_h3_f.append("anchor_path no absoluto: %r" % (ancla,))

    # anchor_flags: obligatorio, textual y no vacío.
    if "anchor_flags" not in h3:
        p_h3_u.append("anchor_flags ausente")
    else:
        flags = h3["anchor_flags"]
        emit("h3_anchor_flags", muestra(flags))
        if not isinstance(flags, str):
            p_h3_u.append("anchor_flags no textual (%r)" % (flags,))
        elif not flags.strip():
            p_h3_u.append("anchor_flags vacío")

    # components: obligatorio, lista no vacía de objetos.
    if "components" not in h3:
        p_h3_u.append("components ausente")
    else:
        comps = h3["components"]
        emit("h3_components_n", str(len(comps)) if isinstance(comps, list) else muestra(comps))
        if not isinstance(comps, list):
            p_h3_u.append("components no es lista (%r)" % (comps,))
        elif not comps:
            p_h3_f.append("components vacío")
        elif not all(isinstance(x, dict) for x in comps):
            p_h3_u.append("components con elementos que no son objetos")

    # limits: obligatorio, lista no vacía de textos no vacíos.
    if "limits" not in h3:
        p_h3_u.append("limits ausente")
    else:
        limites = h3["limits"]
        emit("h3_limits_n", str(len(limites)) if isinstance(limites, list) else muestra(limites))
        if not isinstance(limites, list):
            p_h3_u.append("limits no es lista (%r)" % (limites,))
        elif not limites:
            p_h3_f.append("limits vacío")
        elif not all(isinstance(x, str) and x.strip() for x in limites):
            p_h3_u.append("limits con elementos no textuales o vacíos")

check(7, "h3_pass_campos_criticos", clasificar(p_h3_f, p_h3_u), "; ".join(p_h3_f + p_h3_u))

# ---------- contrato auténtico de la candidata congelada R6, por alternativa ----------
# Verificado leyendo sonda_pc02_soundfile_io_at01r6.py (SHA-256 cef96275...709f):
#   B1: close_states {r1, r2, rt_trunc, anchor}; B2: close_states {q1, q2, anchor}
#   B1 fija truncation_detection="OK"; B2 lo deja en "VALIDATED_BY_ANCHOR_STAMP_WINDOW"
#   partial_read_reassembly_exercised sólo existe en B1
FASES_B1 = {
    "reference_preparation": "OK",
    "open": "OK",
    "seek": "OK",
    "read": "OK",
    "eof_handling": "OK",
    "truncation_detection": "OK",
    "integrity": "OK",
    "final_verification": "OK",
    "close": "OK",
}
FASES_B2 = dict(FASES_B1)
FASES_B2["truncation_detection"] = "VALIDATED_BY_ANCHOR_STAMP_WINDOW"
CONTRATO = {
    "B1": {"cierres": ("r1", "r2", "rt_trunc", "anchor"), "fases": FASES_B1, "recomposicion": True},
    "B2": {"cierres": ("q1", "q2", "anchor"), "fases": FASES_B2, "recomposicion": False},
}

def cero_exacto(valor, etiqueta, fallos, desconocidos):
    """0.0 exacto, numérico y finito. Ausente/nulo no es PASS; no numérico, NaN, inf o != 0 es FAIL."""
    emit(etiqueta.replace(".", "_"), repr(valor))
    if valor is AUSENTE:
        desconocidos.append("%s ausente" % etiqueta)
        return
    if valor is None:
        desconocidos.append("%s nulo" % etiqueta)
        return
    if isinstance(valor, bool) or not isinstance(valor, (int, float)):
        fallos.append("%s no numérico (%r)" % (etiqueta, valor))
        return
    try:
        finito = math.isfinite(float(valor))
    except (OverflowError, ValueError):
        finito = False
    if not finito:
        fallos.append("%s no finito (%r)" % (etiqueta, valor))
        return
    if float(valor) != 0.0:
        fallos.append("%s=%r" % (etiqueta, valor))

def validar_cierres(nodo, alt, fallos, desconocidos, etiqueta):
    """`close_states` con el contrato de SU alternativa (R2) y clasificación por tipo (R5).

    R5 separa lo que R4 mezclaba: la ausencia de una clave obligatoria, el valor `null`, la cadena
    vacía o de espacios y cualquier tipo no textual son UNKNOWN; sólo una cadena no vacía fuera del
    contrato es FAIL. Las claves ajenas al contrato de la alternativa siguen siendo FAIL: ahí sí hay
    una contradicción demostrada (el informe trae un cierre que no pertenece a esa alternativa).
    El ancla se valida con su contrato propio (`CLOSED_CONFIRMED`) en una sola comprobación, para que
    no pueda convertir en FAIL un UNKNOWN de tipo incorrecto por partida doble.
    """
    cierres = campo(nodo, ["close_states"])
    esperadas = CONTRATO[alt]["cierres"]
    if cierres is AUSENTE:
        desconocidos.append("%s close_states ausente" % etiqueta)
        return
    if cierres is None:
        desconocidos.append("%s close_states nula" % etiqueta)
        return
    if not isinstance(cierres, dict):
        desconocidos.append("%s close_states de tipo incorrecto (%s)" % (
            etiqueta, type(cierres).__name__))
        return
    emit("%s_cierres" % etiqueta.replace(".", "_"), ",".join(sorted(cierres.keys())))
    ajenas = [clave for clave in sorted(cierres.keys()) if clave not in esperadas]
    if ajenas:
        fallos.append("%s close_states con claves ajenas al contrato: %s" % (
            etiqueta, ",".join(ajenas)))
    for clave in esperadas:
        if clave not in cierres:
            desconocidos.append("%s close_states sin la clave obligatoria %s" % (etiqueta, clave))
            continue
        valor = cierres[clave]
        emit("%s_cierre_%s" % (etiqueta.replace(".", "_"), clave), repr(valor))
        admitidos = {"CLOSED_CONFIRMED"} if clave == "anchor" else CIERRES_OK
        clasificar_estado_textual(valor, "%s cierre %s" % (etiqueta, clave), admitidos,
                                  fallos, desconocidos)


def validar_fases(nodo, alt, fallos, desconocidos, etiqueta):
    """`phases` con los valores esperados de `FASES_B1`/`FASES_B2` (R5).

    Cada fase se compara con su valor esperado, sin inventar alternativas: ausente, `null`, cadena
    vacía o de espacios y tipo incorrecto son UNKNOWN; una cadena no vacía distinta del esperado es
    FAIL. Una clave de más sigue siendo FAIL (contradicción estructural), una clave de menos es
    UNKNOWN (dato ausente).
    """
    fases = campo(nodo, ["phases"])
    esperadas = CONTRATO[alt]["fases"]
    if fases is AUSENTE:
        desconocidos.append("%s phases ausente" % etiqueta)
        return
    if fases is None:
        desconocidos.append("%s phases nula" % etiqueta)
        return
    if not isinstance(fases, dict):
        desconocidos.append("%s phases de tipo incorrecto (%s)" % (
            etiqueta, type(fases).__name__))
        return
    emit("%s_fases_n" % etiqueta.replace(".", "_"), str(len(fases)))
    ajenas = [clave for clave in sorted(fases.keys()) if clave not in esperadas]
    if ajenas:
        fallos.append("%s phases con claves ajenas al contrato: %s" % (
            etiqueta, ",".join(ajenas)))
    for clave, esperado in esperadas.items():
        if clave not in fases:
            desconocidos.append("%s phases sin la clave obligatoria %s" % (etiqueta, clave))
            continue
        valor = fases[clave]
        emit("%s_fase_%s" % (etiqueta.replace(".", "_"), clave), repr(valor))
        clasificar_estado_textual(valor, "%s fase %s" % (etiqueta, clave), {esperado},
                                  fallos, desconocidos)


# ---------- comprobaciones 8, 9, 10 y 14 ----------
p_b_f, p_b_u, p_ref_f, p_ref_u = [], [], [], []
p_dif_f, p_dif_u = [], []
p_cie_f, p_cie_u = [], []
for fmt in ("WAV", "FLAC"):
    bf = campo(comp, ["by_format", fmt]) if comp is not AUSENTE else AUSENTE
    if not isinstance(bf, dict):
        p_b_u.append("%s by_format ausente o no objeto" % fmt)
        p_ref_u.append("%s by_format ausente o no objeto" % fmt)
        p_dif_u.append("%s ausente" % fmt)
        p_cie_u.append("%s ausente" % fmt)
        continue
    estado_contenedor = campo(bf, ["container_status"])
    emit("%s_container_status" % fmt, muestra(estado_contenedor))
    if estado_contenedor is AUSENTE:
        p_b_u.append("%s container_status ausente" % fmt)
    elif not isinstance(estado_contenedor, str):
        p_b_u.append("%s container_status no textual (%r)" % (fmt, estado_contenedor))
    elif not estado_contenedor.strip():
        p_b_u.append("%s container_status vacío" % fmt)
    elif estado_contenedor != "PASS":
        p_b_f.append("%s container_status=%r" % (fmt, estado_contenedor))
    for alt in ("B1", "B2"):
        etiqueta = "%s.%s" % (fmt, alt)
        nodo = campo(bf, [alt])
        if not isinstance(nodo, dict):
            p_b_u.append("%s ausente o no objeto" % etiqueta)
            p_dif_u.append("%s ausente" % etiqueta)
            p_cie_u.append("%s ausente" % etiqueta)
            continue
        estado_alt = campo(nodo, ["status"])
        emit("%s_status" % etiqueta.replace(".", "_"), muestra(estado_alt))
        if estado_alt is AUSENTE:
            p_b_u.append("%s status ausente" % etiqueta)
        elif not isinstance(estado_alt, str):
            p_b_u.append("%s status no textual (%r)" % (etiqueta, estado_alt))
        elif not estado_alt.strip():
            p_b_u.append("%s status vacío" % etiqueta)
        elif estado_alt != "PASS":
            p_b_f.append("%s status=%r" % (etiqueta, estado_alt))
        # teardown: colección presente y vacía
        teardown = campo(nodo, ["teardown_errors"])
        if teardown is AUSENTE or not isinstance(teardown, list):
            p_cie_u.append("%s teardown_errors ausente" % etiqueta)
        elif teardown:
            p_cie_f.append("%s teardown_errors=%d" % (etiqueta, len(teardown)))
        # cierres y fases con el contrato de SU alternativa
        validar_cierres(nodo, alt, p_cie_f, p_cie_u, etiqueta)
        validar_fases(nodo, alt, p_cie_f, p_cie_u, etiqueta)
        # recomposición de lectura parcial: obligatoria en B1, ajena al contrato de B2
        recomposicion = campo(nodo, ["partial_read_reassembly_exercised"])
        emit("%s_partial_read" % etiqueta.replace(".", "_"), repr(recomposicion))
        if CONTRATO[alt]["recomposicion"]:
            if recomposicion is AUSENTE:
                p_cie_u.append("%s partial_read_reassembly_exercised ausente" % etiqueta)
            elif recomposicion is not True:
                p_cie_f.append("%s partial_read_reassembly_exercised=%r" % (etiqueta, recomposicion))
        elif recomposicion is not AUSENTE:
            p_cie_f.append("%s trae partial_read_reassembly_exercised, que no pertenece a su contrato" % etiqueta)
        # diferencias PCM por lector: presentes, numéricas, finitas y exactamente 0.0
        cero_exacto(campo(nodo, ["max_abs_diff_reader1"]), "%s max_abs_diff_reader1" % etiqueta,
                    p_dif_f, p_dif_u)
        cero_exacto(campo(nodo, ["max_abs_diff_reader2"]), "%s max_abs_diff_reader2" % etiqueta,
                    p_dif_f, p_dif_u)
    ref = campo(bf, ["independent_reference"])
    if not isinstance(ref, dict):
        p_ref_u.append("%s independent_reference ausente o no objeto" % fmt)
        p_dif_u.append("%s cross_check ausente" % fmt)
        continue
    estado_ref = campo(ref, ["status"])
    emit("%s_ref_status" % fmt, muestra(estado_ref))
    if estado_ref is AUSENTE:
        p_ref_u.append("%s ref.status ausente" % fmt)
    elif not isinstance(estado_ref, str):
        p_ref_u.append("%s ref.status no textual (%r)" % (fmt, estado_ref))
    elif not estado_ref.strip():
        p_ref_u.append("%s ref.status vacío" % fmt)
    elif estado_ref != "OK":
        p_ref_f.append("%s ref.status=%r" % (fmt, estado_ref))
    metodo = campo(ref, ["method"])
    emit("%s_ref_method" % fmt, muestra(metodo))
    if metodo is AUSENTE:
        p_ref_u.append("%s ref.method ausente" % fmt)
    elif not isinstance(metodo, str):
        p_ref_u.append("%s ref.method no textual (%r)" % (fmt, metodo))
    elif not metodo.strip():
        p_ref_u.append("%s ref.method vacío" % fmt)
    sello = campo(ref, ["sealed_sha256"])
    emit("%s_ref_sealed_sha256" % fmt, muestra(sello))
    if sello is AUSENTE:
        p_ref_u.append("%s ref.sealed_sha256 ausente" % fmt)
    elif not isinstance(sello, str):
        p_ref_u.append("%s ref.sealed_sha256 no textual (%r)" % (fmt, sello))
    elif not re.match(r"^[0-9a-f]{64}$", sello):
        p_ref_f.append("%s ref.sealed_sha256 no es SHA-256" % fmt)
    cero_exacto(campo(ref, ["cross_check_max_abs_diff"]), "%s cross_check_max_abs_diff" % fmt,
                p_dif_f, p_dif_u)

# Agregado por alternativa: cada celda declarada se contrasta con el detalle por formato.
by_alt = campo(comp, ["by_alternative"]) if comp is not AUSENTE else AUSENTE
if not isinstance(by_alt, dict):
    p_cie_u.append("by_alternative ausente o no objeto")
else:
    for alt in ("B1", "B2"):
        nodo_alt = campo(by_alt, [alt])
        if not isinstance(nodo_alt, dict):
            p_cie_u.append("by_alternative.%s ausente" % alt)
            continue
        for fmt in ("WAV", "FLAC"):
            declarado = campo(nodo_alt, [fmt])
            real = campo(comp, ["by_format", fmt, alt, "status"])
            emit("agregado_%s_%s" % (alt, fmt), "%r detalle=%r" % (declarado, real))
            if not isinstance(declarado, str):
                p_cie_u.append("by_alternative.%s.%s ausente o no textual" % (alt, fmt))
            elif declarado != "PASS":
                p_cie_f.append("by_alternative.%s.%s=%r" % (alt, fmt, declarado))
            elif real is AUSENTE or real is None:
                # El agregado afirma PASS y el detalle no está: no se puede concluir (UNKNOWN),
                # no es una contradicción demostrada.
                p_cie_u.append("by_alternative.%s.%s declara PASS sin detalle" % (alt, fmt))
            elif real != "PASS":
                p_cie_f.append("by_alternative.%s.%s declara PASS y el detalle es %r" % (alt, fmt, real))
        total = campo(nodo_alt, ["overall_status"])
        if not isinstance(total, str):
            p_cie_u.append("by_alternative.%s.overall_status ausente" % alt)
        elif total != "PASS":
            p_cie_f.append("by_alternative.%s.overall_status=%r" % (alt, total))

check(8, "b1_b2_pass_wav_flac", clasificar(p_b_f, p_b_u), "; ".join(p_b_f + p_b_u))
check(9, "referencias_independientes", clasificar(p_ref_f, p_ref_u), "; ".join(p_ref_f + p_ref_u))
check(10, "diferencias_pcm_nulas",
      clasificar(p_dif_f, p_dif_u),
      "; ".join(p_dif_f + p_dif_u))
check(14, "flujo_por_alternativa",
      clasificar(p_cie_f, p_cie_u),
      "; ".join(p_cie_f + p_cie_u))

# ---------- comprobaciones 11 a 13: destino compartido, ejecución y artefactos ----------
# D1: la evidencia de B5 no se cree ni se salta. Se relee, se valida contra el disco y se exige
# identidad. Si no se puede comprobar, la comprobación es UNKNOWN; nunca PASS por omisión.
# D2: run_dir_path debe ser hijo DIRECTO del destino acreditado, y su nombre debe ser el único
# contenido de ese destino. La identidad del objeto se contrasta en el bucle de artefactos.
p_sh_f, p_sh_u = [], []
compartido = None
identidad_pre = {"destino_st_dev": None, "destino_st_ino": None}
pre_path = os.path.join(ses, "control", "compartido_pre.txt")
pre, repetidas = {}, set()
ok_pre, motivo_pre, _ = regular(pre_path)
emit("compartido_pre_estado", "OK" if ok_pre else "INUTILIZABLE %s" % motivo_pre)
if not ok_pre:
    p_sh_u.append("evidencia de B5 inutilizable: %s" % motivo_pre)
else:
    with open(pre_path, encoding="utf-8") as fh:
        for ln in fh:
            ln = ln.rstrip("\n")
            if "=" not in ln:
                continue
            k, v = ln.split("=", 1)
            if k in pre:
                repetidas.add(k)
            pre[k] = v
    for k in sorted(repetidas):
        p_sh_u.append("clave %s repetida en la evidencia de B5" % k)

    def pre_leer(clave):
        if clave not in pre:
            return AUSENTE
        return pre[clave]

    sesion_pre = pre_leer("sesion")
    if sesion_pre is AUSENTE:
        p_sh_u.append("sesion ausente en la evidencia de B5")
    elif sesion_pre.strip() != ses:
        p_sh_u.append("la evidencia de B5 pertenece a otra sesión")

    estado_pre = pre_leer("estado")
    emit("compartido_pre_estado_b5", muestra(estado_pre))
    if estado_pre is AUSENTE:
        p_sh_u.append("estado de B5 ausente")
    elif estado_pre.strip() != "PASS":
        p_sh_f.append("B5 no acreditó el destino: estado=%r" % (estado_pre,))

    ruta_pre = pre_leer("ruta")
    emit("compartido_ruta_b5", muestra(ruta_pre))
    if ruta_pre is AUSENTE:
        p_sh_u.append("ruta del destino compartido ausente en la evidencia de B5")
    elif not isinstance(ruta_pre, str) or not ruta_pre.strip():
        p_sh_u.append("ruta del destino compartido vacía o no textual: %r" % (ruta_pre,))
    elif ruta_pre != ruta_pre.strip() or ruta_pre.endswith("/"):
        p_sh_u.append("ruta del destino con espacios o barra final: %r" % (ruta_pre,))
    elif not ruta_pre.startswith("/"):
        p_sh_u.append("ruta del destino no absoluta: %r" % (ruta_pre,))
    else:
        compartido = ruta_pre

    for clave in ("destino_st_dev", "destino_st_ino"):
        bruto = pre_leer(clave)
        emit("compartido_%s_b5" % clave, muestra(bruto))
        if bruto is AUSENTE or not re.fullmatch(r"[0-9]+", (bruto or "").strip()):
            p_sh_u.append("%s ausente o no numérico en la evidencia de B5" % clave)
            identidad_pre[clave] = None
        else:
            identidad_pre[clave] = int(bruto.strip())

    if compartido is not None:
        st_sh = None
        try:
            st_sh = os.lstat(compartido)
            emit("compartido_lstat", "OK")
        except OSError as exc:
            etiqueta = "errno=%s(%s)" % (exc.errno, errno.errorcode.get(exc.errno, "?"))
            emit("compartido_lstat", etiqueta)
            if exc.errno == errno.ENOENT:
                p_sh_f.append("la ruta registrada por B5 no existe (%s)" % etiqueta)
            elif exc.errno in (errno.EACCES, errno.EPERM):
                emit("compartido_clasificacion", "FAIL_ACCESO")
                p_sh_u.append("no se pudo identificar el destino (%s)" % etiqueta)
            else:
                p_sh_u.append("lstat del destino falló (%s)" % etiqueta)
        if st_sh is not None:
            emit("compartido_es_enlace", str(stat.S_ISLNK(st_sh.st_mode)))
            emit("compartido_isdir", str(stat.S_ISDIR(st_sh.st_mode)))
            if stat.S_ISLNK(st_sh.st_mode):
                p_sh_f.append("el destino compartido es un enlace simbólico")
            elif not stat.S_ISDIR(st_sh.st_mode):
                p_sh_f.append("el destino compartido no es un directorio")
            else:
                emit("compartido_st_dev", str(int(st_sh.st_dev)))
                emit("compartido_st_ino", str(int(st_sh.st_ino)))
                if identidad_pre["destino_st_dev"] is not None and \
                        identidad_pre["destino_st_dev"] != int(st_sh.st_dev):
                    p_sh_f.append("st_dev del destino distinto del acreditado por B5")
                if identidad_pre["destino_st_ino"] is not None and \
                        identidad_pre["destino_st_ino"] != int(st_sh.st_ino):
                    p_sh_f.append("st_ino del destino distinto del acreditado por B5")

# Enumeración obligatoria del destino: sin ella no se puede demostrar nada sobre run_dir_path.
nivel1 = None
if compartido is not None and not p_sh_f:
    try:
        with os.scandir(compartido) as it:
            nivel1 = sorted(e.name for e in it)
        emit("compartido_n_entradas", str(len(nivel1)))
        emit("disco_nivel1", ",".join(nivel1))
    except OSError as exc:
        etiqueta = "errno=%s(%s)" % (exc.errno, errno.errorcode.get(exc.errno, "?"))
        emit("compartido_scandir", etiqueta)
        if exc.errno in (errno.EACCES, errno.EPERM):
            emit("compartido_scandir_clasificacion", "FAIL_ACCESO")
        p_sh_u.append("no se pudo enumerar el destino (%s)" % etiqueta)

arts = campo(comp, ["generated_artifacts"]) if comp is not AUSENTE else AUSENTE
run_dir = campo(comp, ["run_dir_path"]) if comp is not AUSENTE else AUSENTE
emit("run_dir_path", muestra(run_dir))

nombre_run = None
run_dir_rel_ok = False
if run_dir is AUSENTE:
    p_sh_u.append("run_dir_path ausente")
elif not isinstance(run_dir, str) or not run_dir.strip():
    p_sh_u.append("run_dir_path vacío o no textual: %r" % (run_dir,))
elif run_dir != run_dir.strip() or run_dir.endswith("/"):
    p_sh_u.append("run_dir_path con espacios o barra final: %r" % (run_dir,))
elif not run_dir.startswith("/"):
    p_sh_u.append("run_dir_path no absoluto: %r" % (run_dir,))
else:
    padre_run = os.path.dirname(run_dir)
    nombre_run = os.path.basename(run_dir)
    emit("run_dir_padre", padre_run)
    emit("run_dir_nombre", nombre_run)
    if compartido is None:
        p_sh_u.append("no se puede relacionar run_dir_path: destino compartido sin acreditar")
    elif not run_dir.startswith(compartido.rstrip("/") + "/"):
        p_sh_f.append("run_dir_path está fuera del destino acreditado")
    elif padre_run != compartido:
        p_sh_f.append("run_dir_path no es hijo directo del destino acreditado (padre=%r)" % (padre_run,))
    elif not nombre_run:
        p_sh_f.append("run_dir_path sin nombre de directorio")
    else:
        run_dir_rel_ok = True
        emit("run_dir_hijo_directo", "True")
        if nivel1 is not None and nivel1 != [nombre_run]:
            p_sh_f.append("el destino no contiene exactamente el directorio de ejecución (%r)" % (nivel1,))

p_art_f, p_art_u, p_campos, p_hash = [], [], [], []
if not isinstance(arts, list):
    p_art_u.append("generated_artifacts ausente o no lista")
elif nombre_run is None:
    p_art_u.append("sin run_dir_path acreditable no se puede comprobar la pertenencia de los artefactos")
else:
    esperados = {
        run_dir: ("directory", None),
        os.path.join(run_dir, "sintetico_pc02.wav"): ("file", "WAV"),
        os.path.join(run_dir, "sintetico_pc02.flac"): ("file", "FLAC"),
    }
    vistos = {}
    for art in arts:
        if not isinstance(art, dict):
            p_art_u.append("artefacto no es objeto")
            continue
        ruta = art.get("path")
        if not isinstance(ruta, str):
            p_art_u.append("artefacto sin path textual")
            continue
        if ruta not in esperados:
            p_art_f.append("artefacto no esperado o fuera de la ejecución: %r" % (ruta,))
            continue
        if ruta in vistos:
            p_art_f.append("artefacto duplicado: %r" % (ruta,))
            continue
        vistos[ruta] = art
    for r in esperados:
        if r not in vistos:
            p_art_u.append("sin registro del artefacto %s" % os.path.basename(r))

    # Enumeración real del directorio de ejecución: sin omisiones y sin extras.
    if run_dir_rel_ok:
        try:
            with os.scandir(run_dir) as it:
                nivel2 = sorted(e.name for e in it)
            emit("disco_nivel2", ",".join(nivel2))
            if nivel2 != ["sintetico_pc02.flac", "sintetico_pc02.wav"]:
                p_art_f.append("el directorio de ejecución no contiene exactamente los dos ficheros")
        except OSError as exc:
            etiqueta = "errno=%s(%s)" % (exc.errno, errno.errorcode.get(exc.errno, "?"))
            emit("disco_nivel2", etiqueta)
            if exc.errno in (errno.EACCES, errno.EPERM):
                emit("run_dir_scandir_clasificacion", "FAIL_ACCESO")
            p_art_u.append("no se pudo enumerar el directorio de ejecución (%s)" % etiqueta)

    for ruta, (tipo_esperado, fmt_esperado) in esperados.items():
        art = vistos.get(ruta)
        if art is None:
            continue  # ya registrado como ausencia arriba
        nombre = os.path.basename(ruta)
        # 12: campos presentes y del tipo correcto; 11: contradicciones de valor.
        clase = art.get("kind")
        if "kind" not in art or not isinstance(clase, str):
            p_campos.append("%s kind ausente o no textual" % nombre)
        elif clase != tipo_esperado:
            p_art_f.append("%s kind=%r (esperado %r)" % (nombre, clase, tipo_esperado))
        if fmt_esperado is not None:
            fmt = art.get("format")
            if "format" not in art or not isinstance(fmt, str):
                p_campos.append("%s format ausente o no textual" % nombre)
            elif fmt != fmt_esperado:
                p_art_f.append("%s format=%r (esperado %r)" % (nombre, fmt, fmt_esperado))
        ident = art.get("identity_confirmed")
        if "identity_confirmed" not in art or not isinstance(ident, bool):
            p_campos.append("%s identity_confirmed ausente o no booleano" % nombre)
        elif ident is not True:
            p_art_f.append("%s identity_confirmed=False" % nombre)
        for clave in ("st_dev", "st_ino"):
            valor = art.get(clave)
            if clave not in art or not isinstance(valor, int) or isinstance(valor, bool):
                p_campos.append("%s %s ausente o no entero" % (nombre, clave))
        try:
            st = os.lstat(ruta)
        except OSError as exc:
            etiqueta = "errno=%s(%s)" % (exc.errno, errno.errorcode.get(exc.errno, "?"))
            emit("acceso_%s" % nombre, etiqueta)
            if exc.errno == errno.ENOENT:
                p_art_f.append("%s declarado y no existe en disco (%s)" % (nombre, etiqueta))
            elif exc.errno in (errno.EACCES, errno.EPERM):
                emit("clasificacion_%s" % nombre, "FAIL_ACCESO")
                p_art_u.append("%s inaccesible (%s)" % (nombre, etiqueta))
            else:
                p_art_u.append("%s no identificable (%s)" % (nombre, etiqueta))
            continue
        emit("%s_tipo_disco" % nombre, "dir" if stat.S_ISDIR(st.st_mode) else (
            "file" if stat.S_ISREG(st.st_mode) else "otro"))
        if tipo_esperado == "directory":
            if not stat.S_ISDIR(st.st_mode) or stat.S_ISLNK(st.st_mode):
                p_hash.append("%s no es directorio real en disco" % nombre)
        else:
            if not stat.S_ISREG(st.st_mode) or stat.S_ISLNK(st.st_mode):
                p_hash.append("%s no es fichero regular en disco" % nombre)
            tam_json = art.get("size_bytes")
            emit("%s_size_json" % nombre, muestra(tam_json))
            emit("%s_size_disco" % nombre, str(st.st_size))
            if "size_bytes" not in art or not isinstance(tam_json, int) or isinstance(tam_json, bool):
                p_campos.append("%s size_bytes ausente o no entero" % nombre)
            elif tam_json != int(st.st_size):
                p_hash.append("%s tamaño distinto (%d != %d)" % (nombre, tam_json, st.st_size))
            elif tam_json <= 0:
                p_hash.append("%s tamaño no positivo" % nombre)
            completo = art.get("write_complete")
            if "write_complete" not in art or not isinstance(completo, bool):
                p_campos.append("%s write_complete ausente o no booleano" % nombre)
            elif completo is not True:
                p_art_f.append("%s write_complete=False" % nombre)
            # El esquema de la sonda NO incluye sha256 en generated_artifacts: se mide aquí.
            emit("%s_sha256_medido" % nombre, sha(ruta))
            if "sha256" in art and art["sha256"] != cache_sha[ruta]:
                p_hash.append("%s sha256 del JSON distinto del medido" % nombre)
        for clave, valor_disco in (("st_dev", int(st.st_dev)), ("st_ino", int(st.st_ino))):
            valor_json = art.get(clave)
            if isinstance(valor_json, int) and not isinstance(valor_json, bool):
                if int(valor_json) != valor_disco:
                    p_hash.append("%s %s distinto (%d != %d)" % (nombre, clave, valor_json, valor_disco))

check(11, "artefactos_y_destino_exactos",
      clasificar(p_sh_f + p_art_f, p_sh_u + p_art_u),
      "; ".join(p_sh_f + p_art_f + p_sh_u + p_art_u))
check(12, "artefactos_campos_completos", clasificar((), p_campos), "; ".join(p_campos))
check(13, "hashes_tamanos_e_identidades", clasificar(p_hash), "; ".join(p_hash))

# ---------- comprobaciones 15 y 16 ----------
politica_top = campo(lo, ["cleanup_policy"])
politica_loc = campo(comp, ["cleanup_policy"]) if comp is not AUSENTE else AUSENTE
emit("cleanup_policy_global", muestra(politica_top))
emit("cleanup_policy_ubicacion", muestra(politica_loc))
p_pol_f, p_pol_u = [], []
for etiqueta, valor in (("global", politica_top), ("ubicacion", politica_loc)):
    if valor is AUSENTE:
        p_pol_u.append("%s ausente" % etiqueta)
    elif not isinstance(valor, str):
        p_pol_u.append("%s no textual (%r)" % (etiqueta, valor))
    elif not valor.strip():
        p_pol_u.append("%s vacío" % etiqueta)
    elif valor != POLITICA:
        p_pol_f.append("%s=%r (esperado %r)" % (etiqueta, valor, POLITICA))
check(15, "conservacion_manual_sin_limpieza",
      clasificar(p_pol_f, p_pol_u), "; ".join(p_pol_f + p_pol_u))

p_win_f, p_win_u = [], []
# winner_declared: la candidata R6 lo escribe SIEMPRE como null (no elige ganador).
# Contrato de tipo `null | str`: null es conforme; un texto no vacío contradice el estado
# "sin ganador predeclarado" y es FAIL; ausencia, tipo incorrecto o cadena vacía son UNKNOWN.
if comp is AUSENTE or not isinstance(comp, dict) or "winner_declared" not in comp:
    p_win_u.append("winner_declared ausente")
else:
    clasificar_nulo_o_texto(comp["winner_declared"], "winner_declared", True, p_win_f, p_win_u)
balt = campo(comp, ["by_alternative"]) if comp is not AUSENTE else AUSENTE
if not isinstance(balt, dict):
    p_win_u.append("by_alternative ausente o no objeto")
else:
    for alt in ("B1", "B2"):
        estado = campo(balt, [alt, "overall_status"])
        emit("by_alternative_%s" % alt, muestra(estado))
        if estado is AUSENTE:
            p_win_u.append("by_alternative.%s.overall_status ausente" % alt)
        elif not isinstance(estado, str):
            p_win_u.append("by_alternative.%s.overall_status no textual (%r)" % (alt, estado))
        elif estado != "PASS":
            p_win_f.append("by_alternative.%s=%r" % (alt, estado))
check(16, "winner_declared_null", clasificar(p_win_f, p_win_u), "; ".join(p_win_f + p_win_u))

# ---------- clasificación de la auditoría ----------
oks = sum(1 for _, _, r in checks if r == "PASS")
if fallos:
    auditoria = "FAIL"
elif desconocidos or oks != 16:
    auditoria = "UNKNOWN"
else:
    auditoria = "OK"

emit("checks_total", "16")
emit("checks_ok", str(oks))
emit("checks_fail", str(len(fallos)))
emit("checks_unknown", str(len(desconocidos)))
for f in fallos:
    emit("fallo", f)
for u in desconocidos:
    emit("desconocido", u)
emit("AUDITORIA", auditoria)

texto = "\n".join(lineas) + "\n"
try:
    with open(salida, "x", encoding="utf-8") as fh:
        fh.write(texto)
except FileExistsError:
    sys.stderr.write("ABORTO A-C7-30: %s ya existe\n" % salida)
    sys.exit(30)
except OSError as exc:
    sys.stderr.write("ABORTO A-C7-16: no se pudo escribir la auditoría errno=%s\n" % exc.errno)
    sys.exit(16)

print(texto, end="")
sys.exit(0 if auditoria == "OK" else (1 if auditoria == "FAIL" else 4))
PY
rc_aud=$?
case "$rc_aud" in
  0) estado_b8="PASS" ;;
  1) estado_b8="FAIL" ;;
  4) estado_b8="UNKNOWN" ;;
  *) abortar A-C7-16 "la auditoría no pudo completarse (rc=$rc_aud)" "$rc_aud" ;;
esac

sellar_bloque B8 "$estado_b8" control/auditoria.txt \
  || abortar A-C7-30 "no se pudo registrar B8" 30

printf 'AUDITORIA=%s (rc=%s; detalle en control/auditoria.txt)\n' \
  "$(awk -F= '/^AUDITORIA=/{print $2; exit}' "$SESION/control/auditoria.txt")" "$rc_aud"
```

**Si la auditoría sale `FAIL` o `UNKNOWN` no se detiene aquí**: B8 no clasifica, sólo audita. La
clasificación se registra en B9, que es quien decide `C7=…` y la deja escrita. Detenerse antes
dejaría la ejecución sin clasificación, que es peor que una clasificación negativa.

---

## B9 — Clasificación y cierre (no borra nada)

`C7=PASS` **sólo** si la auditoría produjo `AUDITORIA=OK`, con `checks_ok=16`, `checks_fail=0`,
`checks_unknown=0`, `rc_run=0` y **todas** las evidencias obligatorias presentes y regulares. Si hay
un fallo confirmado: `FAIL`. Si falta evidencia, hay ambigüedad o incoherencia: `UNKNOWN`. Nunca se
clasifica por el mero hecho de que exista un JSON.

```bash
# ---------------------------------------------------------------
# B9  clasificación final (registro exclusivo, sin sobrescritura)
# ---------------------------------------------------------------
set +e
set -u
type -t sellar_bloque >/dev/null 2>&1 || { printf 'ABORTO A-C7-01: pegar B0 en esta misma shell antes de B9\n' >&2; exit 2; }
[ -n "${SESION:-}" ] || abortar A-C7-06 "SESION sin definir" 2

"$PY" - "$SESION" <<'PY'
import errno, json, os, re, stat, sys, time

ses = sys.argv[1]
salida = os.path.join(ses, "registro", "estado_c7.txt")
aud_path = os.path.join(ses, "control", "auditoria.txt")

lineas, motivos, fallo_confirmado = [], [], []

def emit(clave, valor):
    lineas.append("%s=%s" % (clave, valor))

def regular(p, permite_vacio=False):
    try:
        st = os.lstat(p)
    except OSError as exc:
        return False, "errno=%s(%s)" % (exc.errno, errno.errorcode.get(exc.errno, "?")), exc.errno
    if stat.S_ISLNK(st.st_mode) or not stat.S_ISREG(st.st_mode):
        return False, "no es fichero regular sin enlace", None
    if st.st_size == 0 and not permite_vacio:
        return False, "fichero vacío", None
    return True, "OK", None

emit("bloque", "B9")
emit("utc", time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()))
emit("sesion", ses)

# 1) auditoría: existencia, legibilidad y coherencia interna (sin grep)
auditoria = None
ok, motivo, codigo = regular(aud_path)
if not ok:
    emit("auditoria_estado", "INUTILIZABLE %s" % motivo)
    motivos.append("auditoría no utilizable: %s" % motivo)
else:
    datos = {}
    with open(aud_path, encoding="utf-8") as fh:
        for ln in fh:
            ln = ln.rstrip("\n")
            if "=" in ln and not ln.startswith("check="):
                k, v = ln.split("=", 1)
                datos[k] = v
    auditoria = datos.get("AUDITORIA")
    emit("auditoria_valor", str(auditoria))
    if auditoria not in ("OK", "FAIL", "UNKNOWN"):
        motivos.append("AUDITORIA sin valor reconocible: %r" % (auditoria,))
    if datos.get("sesion") != ses:
        motivos.append("la auditoría pertenece a otra sesión")

    # D4: los cuatro contadores son OBLIGATORIOS y se leen como enteros estrictos.
    # No se admite `None` como cero: ausente, nulo, vacío o no numérico -> UNKNOWN.
    def entero_estricto(clave):
        bruto = datos.get(clave)
        if bruto is None or bruto.strip() == "":
            return None, "AUSENTE"
        bruto = bruto.strip()
        if bruto.lower() in ("none", "null", "nulo"):
            return None, "NULO"
        if not re.fullmatch(r"[0-9]+", bruto):
            return None, "NO_NUMERICO"
        return int(bruto), "OK"

    contadores = {}
    for clave in ("checks_total", "checks_ok", "checks_fail", "checks_unknown"):
        valor, estado = entero_estricto(clave)
        contadores[clave] = valor
        emit("auditoria_%s" % clave, "%r (%s)" % (valor, estado))
        if estado != "OK":
            motivos.append("%s no utilizable (%s)" % (clave, estado.lower()))

    total, ok_n, fail_n, unk_n = (
        contadores["checks_total"],
        contadores["checks_ok"],
        contadores["checks_fail"],
        contadores["checks_unknown"],
    )
    if total is not None and total != 16:
        motivos.append("checks_total=%d (se exigen 16)" % total)
    if ok_n is not None and ok_n != 16:
        motivos.append("checks_ok=%d (se exigen 16)" % ok_n)
    if unk_n is not None and unk_n != 0:
        motivos.append("checks_unknown=%d (se exige 0)" % unk_n)
    if fail_n is not None and fail_n != 0:
        fallo_confirmado.append("checks_fail=%d (se exige 0)" % fail_n)

    # Coherencia entre el valor declarado y los contadores.
    if auditoria == "OK" and (total != 16 or ok_n != 16 or fail_n != 0 or unk_n != 0):
        motivos.append("AUDITORIA=OK incoherente con los contadores")
    if auditoria == "FAIL" and fail_n is not None and fail_n == 0:
        motivos.append("AUDITORIA=FAIL con checks_fail=0: incoherente")
    if auditoria == "UNKNOWN" and unk_n is not None and unk_n == 0:
        motivos.append("AUDITORIA=UNKNOWN con checks_unknown=0: incoherente")

# 2) rc_run, leído sin normalizar
rc_run = None
rc_path = os.path.join(ses, "logs", "run_rc.txt")
ok, motivo, _ = regular(rc_path)
if ok:
    with open(rc_path, encoding="utf-8") as fh:
        for ln in fh:
            if ln.startswith("rc_run="):
                try:
                    rc_run = int(ln.split("=", 1)[1].strip())
                except ValueError:
                    rc_run = None
                break
emit("rc_run", repr(rc_run))

# 3) evidencias obligatorias
# Un stderr vacío es un resultado legítimo: se exige el fichero, no que tenga contenido.
VACIOS_PERMITIDOS = {"logs/run_err.txt", "logs/plan_err.txt"}

obligatorias = [
    "registro/sesion.txt",
    "registro/entrada.txt",
    "logs/preflight.txt",
    "logs/dependencias.txt",
    "control/compartido_pre.txt",
    "logs/plan.txt",
    "logs/plan_rc.txt",
    "logs/plan_err.txt",
    "logs/plan_verificacion.txt",
    "control/barrera_b7.txt",
    "logs/run.txt",
    "logs/run_err.txt",
    "logs/run_rc.txt",
    "json/resultado.json",
    "control/auditoria.txt",
    "control/bloques/B1.txt",
    "control/bloques/B2.txt",
    "control/bloques/B3.txt",
    "control/bloques/B4.txt",
    "control/bloques/B5.txt",
    "control/bloques/B6.txt",
    "control/bloques/B7.txt",
    "control/bloques/B8.txt",
]
faltan = []
for rel in obligatorias:
    ok, motivo, _ = regular(os.path.join(ses, rel), permite_vacio=rel in VACIOS_PERMITIDOS)
    if not ok:
        faltan.append("%s (%s)" % (rel, motivo))
emit("evidencias_obligatorias", str(len(obligatorias)))
emit("evidencias_ausentes", str(len(faltan)))
for f in faltan:
    emit("falta", f)

# 4) clasificación
motivos_evidencia = [] if not faltan else ["faltan %d evidencias obligatorias" % len(faltan)]
for f in fallo_confirmado:
    emit("fallo_confirmado", f)

if fallo_confirmado:
    # Un contador de fallos distinto de cero es un fallo CONFIRMADO, no una duda.
    clasificacion = "FAIL"
    motivos.extend(motivos_evidencia)
elif auditoria == "FAIL":
    clasificacion = "FAIL"
    motivos.extend(motivos_evidencia)
elif auditoria == "UNKNOWN":
    clasificacion = "UNKNOWN"
    motivos.extend(motivos_evidencia)
elif auditoria == "OK":
    if motivos_evidencia or motivos:
        clasificacion = "UNKNOWN"
        motivos.extend(motivos_evidencia)
    elif rc_run != 0:
        clasificacion = "UNKNOWN"
        motivos.append("AUDITORIA=OK con rc_run=%r: incoherencia" % (rc_run,))
    else:
        clasificacion = "PASS"
else:
    clasificacion = "UNKNOWN"
    motivos.extend(motivos_evidencia)

emit("clasificacion", clasificacion)
emit("criterio", "MATRIZ_PRECONDICIONES_Y_ABORTO_C7.md seccion 3")
emit("dominio_evaluado", "android_compartido")
emit("dominio_privado", "NO_REPETIDO")
emit("conservacion", "MANUAL_ONLY_CONSERVED_FOR_INSPECTION")
emit("limpieza_automatica", "False")
emit("ganador_declarado", "None")
for m in motivos:
    emit("motivo", m)

texto = "\n".join(lineas) + "\n"
try:
    with open(salida, "x", encoding="utf-8") as fh:
        fh.write(texto)
except FileExistsError:
    sys.stderr.write("ABORTO A-C7-17: %s ya existe; no se reescribe\n" % salida)
    sys.exit(17)
except OSError as exc:
    sys.stderr.write("ABORTO A-C7-17: no se pudo escribir la clasificación errno=%s\n" % exc.errno)
    sys.exit(17)

print(texto, end="")
sys.exit({"PASS": 0, "FAIL": 1}.get(clasificacion, 4))
PY
rc_c7=$?

# Registro del propio bloque B9. Si el estado_c7.txt ya existía, el python anterior abortó y no
# se llega aquí; nunca se reescribe una clasificación previa.
case "$rc_c7" in
  0) estado_b9="PASS" ;;
  1) estado_b9="FAIL" ;;
  4) estado_b9="UNKNOWN" ;;
  *) exit "$rc_c7" ;;
esac
sellar_bloque B9 "$estado_b9" registro/estado_c7.txt \
  || abortar A-C7-30 "no se pudo registrar B9" 30

printf 'C7=%s (registro: %s)\n' \
  "$(awk -F= '/^clasificacion=/{print $2; exit}' "$SESION/registro/estado_c7.txt")" \
  "$SESION/registro/estado_c7.txt"
exit "$rc_c7"
```

---

## Anexo A — Retomar la sesión en otra shell

```bash
# No crea nada: sólo lista y muestra la variable a exportar.
ls -d "$HOME"/fase0_pc02_c7_* 2>/dev/null
printf 'Candidatas de sesión (elegir UNA y verificarla a mano):\n'
for d in "$HOME"/fase0_pc02_c7_*; do [ -d "$d" ] && printf '  %s\n' "$d"; done
```

```bash
# Tras verificar a mano que es la sesión correcta:
export SESION="$HOME/fase0_pc02_c7_REEMPLAZAR_POR_LA_MARCA_UTC"
[ -d "$SESION" ] || printf 'SESION inválida\n'
ls -la "$SESION" "$SESION/control/bloques"
```

> Al retomar, hay que redefinir las funciones de B0 en la nueva shell antes de usar B5–B9, y volver a
> exportar `PY` y `SHARED_DIR` con los valores registrados. El protocolo no reconstruye variables a
> partir de la evidencia sin que el operador las confirme.

## Anexo B — Comprobación final del paquete de evidencias (sólo lectura)

```bash
printf '%s\n' '--- evidencias obligatorias ---'
for f in registro/sesion.txt registro/entrada.txt \
         logs/preflight.txt logs/dependencias.txt \
         control/compartido_pre.txt \
         logs/plan.txt logs/plan_rc.txt logs/plan_verificacion.txt \
         control/barrera_b7.txt \
         logs/run.txt logs/run_err.txt logs/run_rc.txt \
         json/resultado.json \
         control/auditoria.txt \
         registro/estado_c7.txt; do
  if [ -f "$SESION/$f" ]; then printf 'OK      %s\n' "$f"; else printf 'FALTA   %s\n' "$f"; fi
done
printf '%s\n' '--- registros de bloque ---'
for b in B1 B2 B3 B4 B5 B6 B7 B8 B9; do
  if [ -f "$SESION/control/bloques/$b.txt" ]; then printf 'OK      %s\n' "$b"; else printf 'FALTA   %s\n' "$b"; fi
done
```

## Anexo C — Lo que estos comandos NO hacen

- No ejecutan la sonda fuera de B7, y B7 exige la barrera `C7_AUTORIZADO=SI` **y** que la barrera de
  precondiciones pase contra la sesión y contra el disco.
- No pasan el dominio privado: el dominio privado no se repite (C6 ya lo cubrió).
- No crean WAV ni FLAC: si se autoriza, los crea la sonda en B7.
- No crean ficheros de prueba en el destino dedicado.
- No procesan audio, no abren música, no invocan motores SDV/SDI.
- No borran, mueven, renombran ni vacían nada, ni siquiera tras un aborto.
- No usan tuberías para invocar la sonda y no usan `PIPESTATUS` en ningún punto.
- No activan `set -e`: cada paso comprueba su código de forma explícita.
