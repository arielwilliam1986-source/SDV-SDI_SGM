# PC-02-ANDROID-PREP-01 — Comandos de Termux propuestos (revisión PC-02-ANDROID-PREP-05)

> **Aviso obligatorio.** Estos comandos son **propuestas**. **No han sido ejecutados ni probados en
> Android, ni en Termux, ni en el Poco X6 Pro.** Su corrección se ha razonado sobre POSIX, sobre el
> código de la candidata y sobre la semántica documentada de `O_CREAT|O_EXCL`; sólo se validó su
> **sintaxis** (`bash -n`) y la **compilación** de los scripts Python embebidos (§E). Ningún bloque de
> este documento se ejecutó en las misiones PREP-01, PREP-02, PREP-03, PREP-04 ni PREP-05.

**Correcciones de PREP-05 (auditoría de Cris sobre PREP-04):**

| Hallazgo | Defecto real | Corrección |
| --- | --- | --- |
| **H-02** | C6 registraba `resultado_sonda=NO_PASS` pero terminaba en `0`: éxito falso cuando la sonda devolvía código ≠ 0 | etiquetas `resultado_sonda`/`resultado_global` escritas en `logs/run_rc.txt` junto a los códigos **originales**, y `exit "$rcsonda"` —C6 termina no-cero con el **mismo** código de la sonda—; fallo de la evidencia obligatoria ⇒ A-19 sin PASS (§C6) |
| **H-03** | el inventario no registraba directorios: los directorios vacíos eran invisibles y su creación/borrado/renombrado no se detectaba | inventario con **tipo explícito** (`file`/`dir`), directorios registrados en el congelado **y en ambas pasadas** (`directorios_1/2.txt`), comparación por tipo con `mtime_ns`/`mode` y `size` sólo en ficheros; nuevos `FAIL_INESTABLE_DIRECTORIOS` y `FAIL_LSTAT` (§C7) |

**Correcciones de PREP-04 (auditoría de Cris sobre PREP-03) — vigentes, no revisadas aquí:**

| Hallazgo | Defecto real | Corrección |
| --- | --- | --- |
| **H-01** | C7 escribía en `registro/control/` sin que nadie creara el directorio | C7 valida la sesión, comprueba que `control/` no existe (incluido **enlace roto**), lo crea con `mkdir` **exclusivo**, confirma que es un directorio real y que se resuelve dentro de la sesión, y **sólo entonces** congela y hashea (§C7 pasos 1–4) |
| **H-02** | C6 leía `PIPESTATUS` dos veces con asignaciones sucesivas: la segunda lectura devolvía el estado de la asignación (siempre 0) | C6 ejecuta el pipeline con `set +e`, copia **el arreglo completo** `pipeline_status=("${PIPESTATUS[@]}")` en una sola orden y extrae `[0]`/`[1]` después; restaura `errexit` según `$-`; registra ambos códigos y aborta si `rc_helper≠0` (§C6, §B.2) |
| **H-03** | un fichero creado o borrado **después** de congelar el inventario pasaba desapercibido | C7 añade un **inventario final** con las mismas reglas y exclusiones, comparado con el congelado: nuevos, eliminados/renombrados, metadatos cambiados, cambios de tipo y enlaces → `FAIL_INVENTARIO*`; `OK` sólo si es idéntico (§C7 pasos 9–10 y tabla H-03) |
| **H-04** | no había barrera que impidiera ejecutar fuera de Termux o como root | nueva **barrera de entorno obligatoria** (§A.5), ejecutada **antes de leer configuración o crear nada** en los diez bloques: `PREFIX` con forma `*/com.termux/files/usr`, directorio real, `PREFIX/bin`, `HOME == dirname(PREFIX)/home`, y `id -u` numérico distinto de 0; aborta con **A-22**/**A-23** |

Reglas que cumplen todos los bloques:

- **Sin `sudo`, sin `su`, sin root**; ningún comando modifica el sistema ni la configuración de Termux.
- **Sin instalar ni actualizar nada** (`pkg`, `apt`, `pip` no aparecen en ningún bloque ejecutable).
- **Sin sobrescritura, sin truncado y sin borrado:** ninguna evidencia se toca; toda creación es
  exclusiva y todo `mv`/`rm` está ausente.
- **`set -euo pipefail`** salvo C6 (`set -uo pipefail`, §B.4) y **`cd` verificado** en cada bloque.
- **Rutas sólo del usuario:** `PC02_CAND`, `PC02_BASE`, `PC02_CONGELADA` (opcional) y la sesión.
- **C6 es la única ejecución real** y sigue marcada **NO EJECUTAR**; C5 (modo planificación) también
  está bloqueado en esta misión.

---

## A. Convenciones

### A.1. Códigos de salida de los bloques

| Código | Significado |
| --- | --- |
| `0` | bloque completado; puede continuarse |
| `1` | **aborto técnico** (A-xx) o fallo de integridad |
| `2` | uso incorrecto / configuración inválida |
| `3` | **`NOT_READY`**: falta la candidata, la configuración o un requisito previo |

Los códigos de la **sonda** son distintos y se documentan en C6 (`0/1/2`). **C6 propaga el código
de la sonda**: si `rc_run` ≠ 0, C6 termina con ese mismo código (`exit "$rcsonda"`), y sólo usa `1`
para los abortos técnicos propios (A-19/A-24) y `3` para `NOT_READY`.

### A.2. Fichero de rutas aportado por el usuario

| Variable | Obligatoria | Contenido |
| --- | --- | --- |
| `PC02_CAND` | sí | ruta **absoluta** del fichero de la candidata R4 (`sonda_pc02_soundfile_io_at01r4.py`) |
| `PC02_BASE` | sí | raíz de la sesión: exactamente `$HOME` o `/storage/emulated/0` |
| `PC02_CONGELADA` | no | ruta absoluta de `sonda_pc02_soundfile_io.py` (fuente congelada), si está disponible |
| `PC02_CONF` | no | ruta del propio fichero de rutas (por defecto `$HOME/.pc02_rutas.env`) |
| `PC02_SESION` | no | fija la sesión cuando existe más de una |

**La carpeta de documentación** registrada por el usuario
(`/storage/emulated/0/Download/GitHub Store/lab_sgm/Proyecto SDV-SDI_SGM Diciembre/SDV-SDI_SGM_DOCUMENTACION`)
**no se presume** raíz de un repositorio Git, ni clon, ni contenedora de la candidata R4.

### A.3. Prólogo común (idéntico en C2–C8)

```sh
CONF="${PC02_CONF:-$HOME/.pc02_rutas.env}"
{ [ -f "$CONF" ] && [ ! -L "$CONF" ]; } || { echo "NOT_READY: falta el fichero de rutas $CONF (ver C0-PREP)"; exit 3; }
set -a
. "$CONF"
set +a
[ -n "${PC02_CAND:-}" ] || { echo "NOT_READY: PC02_CAND vacío en $CONF"; exit 3; }
[ -n "${PC02_BASE:-}" ] || { echo "NOT_READY: PC02_BASE vacío en $CONF"; exit 3; }
if [ -n "${PC02_SESION:-}" ]; then
  SESION="$PC02_SESION"
else
  set -- "$PC02_BASE"/fase0_pc02_*
  [ "$#" -eq 1 ] && [ -d "$1" ] && [ ! -L "$1" ] || { echo "ABORTO A-15: no hay una única sesión bajo $PC02_BASE"; exit 1; }
  SESION="$1"
fi
[ -d "$SESION" ] && [ ! -L "$SESION" ] || { echo "ABORTO A-15: sesión inexistente o es enlace: $SESION"; exit 1; }
```

### A.4. Tabla canónica de evidencias (nombres fijos, sin sufijos temporales)

Todos los nombres son **relativos a la raíz de sesión** y **únicos**. No existen variantes con
`<ts>`, `<pid>` ni sufijos: la unicidad entre ejecuciones la aporta la raíz
`fase0_pc02_<UTCYYYYMMDDTHHMMSSZ>`. Ningún bloque escribe un nombre que ya exista.

| Evidencia | Productor | Consumidores | Contenido |
| --- | --- | --- | --- |
| `registro/sesion.txt` | C1 | C6 (precondición), C7 | sesión, base, hora UTC de creación |
| `registro/entrada.txt` | C2 | C6, C7, matriz §5 | rutas y SHA-256 de candidata y congelada |
| `logs/preflight.txt` | C3 | matriz §5 | `getprop`, `uname`, `python -VV`, espacio |
| `logs/dependencias.txt` | C4 | decisión de P1, matriz §5 | versiones y capacidades POSIX |
| `logs/plan.txt` | C5 | C5 (verificación), C6, C7 | salida del modo planificación |
| `logs/plan_rc.txt` | C5 | C6 | `rc_plan=<n>` |
| `logs/run.txt` | C6 | matriz §5, C7 | stdout+stderr de la sonda |
| `logs/run_rc.txt` | C6 | matriz §5 | `rc_run=<n>`, `rc_helper=<n>`, `resultado_sonda=…`, `resultado_global=…` (etiquetas derivadas) |
| `json/resultado.json` | sonda (C6) | matriz §1–§2, C7 | informe de resultados |
| `privado/pc02_run_<UTC>_<pid>/sintetico_pc02.wav` | sonda | C7 | fixture WAV float32 |
| `privado/pc02_run_<UTC>_<pid>/sintetico_pc02.flac` | sonda | C7 | fixture FLAC PCM_16 |
| `registro/control/sellado_lista.txt` | C7 | auditoría | universo congelado del sellado |
| `registro/control/listado.txt` | C7 | auditoría | listado tipado (`file`/`dir`) con metadatos y ruta |
| `registro/control/sellado_metadatos.txt` | C7 | auditoría | inventario congelado con tipo: ficheros (`size`, `mtime_ns`, modo) y directorios (`mtime_ns`, modo) |
| `registro/control/inventario_final.txt` | C7 | auditoría | inventario final de ficheros y directorios (mismas reglas) |
| `registro/control/hashes_1.txt` | C7 | auditoría | manifiesto, pasada 1 |
| `registro/control/hashes_2.txt` | C7 | auditoría | manifiesto, pasada 2 |
| `registro/control/hashes.diff` | C7 (sólo si inestable) | auditoría | diferencia entre pasadas |
| `registro/control/directorios_1.txt` | C7 | auditoría | directorios registrados en la pasada 1 |
| `registro/control/directorios_2.txt` | C7 | auditoría | directorios registrados en la pasada 2 |
| `registro/control/directorios.diff` | C7 (sólo si inestable) | auditoría | diferencia de directorios entre pasadas |
| `registro/control/discrepancias.txt` | C7 (sólo si difiere el inventario) | auditoría | nuevos / eliminados / cambiados |
| `registro/control/raiz_inesperada.txt` | C7 (sólo si hay entradas extra) | auditoría | entradas no contempladas |
| `registro/control/errores.txt` | C7 (sólo si hay fallo) | auditoría | detalle del fallo |
| `registro/control/sellado_estado.txt` | C7 | matriz §5, auditoría | `sellado=OK` o `FAIL_*` |

Los artefactos de `registro/control/` son **el aparato de sellado**: quedan fuera del universo que se
hashea (ver C7) y se conservan para auditoría. No hay dos productores para el mismo nombre.

**Única excepción justificada:** el subdirectorio `privado/pc02_run_<UTC>_<pid>/` lo nombra **la
propia sonda** (su contrato interno, `DOCUMENTED_FACT` del código), no el protocolo. Su forma es la
misma en todos los documentos y se cita siempre como `pc02_run_<UTC>_<pid>`; el protocolo no lo
renombra ni lo replica.

### A.5. Barrera de entorno obligatoria (H-04)

Esta barrera se ejecuta **antes de cualquier lectura de configuración, creación de ficheros,
directorios o registros**, en **todos** los bloques (C0-PREP, C0–C8) y en cualquier ruta de entrada
alternativa. No es informativa ni opcional: si falla, **aborta** y no se crea ninguna evidencia.

```sh
barrera_entorno() {
  # 1) Termux: PREFIX no vacío, absoluto, con la disposición documentada y coherente con HOME.
  [ -n "${PREFIX:-}" ] || { echo "ABORTO A-22: PREFIX ausente: el entorno no es Termux"; exit 1; }
  case "$PREFIX" in
    /*/com.termux/files/usr) : ;;
    *) echo "ABORTO A-22: PREFIX no tiene la forma de Termux (*/com.termux/files/usr): $PREFIX"; exit 1 ;;
  esac
  { [ -d "$PREFIX" ] && [ ! -L "$PREFIX" ]; } || { echo "ABORTO A-22: PREFIX no es un directorio real"; exit 1; }
  [ -d "$PREFIX/bin" ] || { echo "ABORTO A-22: no existe PREFIX/bin"; exit 1; }
  [ -n "${HOME:-}" ] || { echo "ABORTO A-22: HOME ausente"; exit 1; }
  [ "$HOME" = "$(dirname "$PREFIX")/home" ] \
    || { echo "ABORTO A-22: HOME no corresponde a la raiz de Termux derivada de PREFIX"; exit 1; }
  # 2) Usuario no-root: UID efectivo determinable y distinto de 0.
  uid_actual="$(id -u 2>/dev/null)" || { echo "ABORTO A-23: no se pudo determinar el UID"; exit 1; }
  case "$uid_actual" in
    ''|*[!0-9]*) echo "ABORTO A-23: UID no numerico: [$uid_actual]"; exit 1 ;;
  esac
  [ "$uid_actual" != "0" ] || { echo "ABORTO A-23: ejecucion como root prohibida"; exit 1; }
  BARRERA_PREFIX="$PREFIX"
  BARRERA_UID="$uid_actual"
  echo "barrera=OK prefix=$BARRERA_PREFIX uid=$BARRERA_UID"
}

barrera_entorno
```

**Qué se comprueba y por qué (justificación explícita):**

| Comprobación | Por qué identifica Termux | Alternativa **rechazada** como prueba |
| --- | --- | --- |
| `PREFIX` presente y no vacío | Termux define `PREFIX`; sin él no hay raíz de instalación | — |
| `PREFIX` termina en `/com.termux/files/usr` | es la disposición documentada de Termux | que `python` esté en `PATH` |
| `$PREFIX` es directorio **real** (no enlace) | descarta prefijos simulados por enlace | que `uname` diga `Android` |
| `$PREFIX/bin` existe | estructura mínima de la instalación de Termux | que exista `/system/build.prop` |
| `HOME == dirname(PREFIX)/home` | relación estructural de Termux; delata entornos mixtos | `$TERMUX_VERSION` (puede faltar) |
| `id -u` numérico | el UID efectivo debe ser determinable | el nombre del usuario |
| `id -u != 0` | no-root obligatorio | «no soy root» declarado |

Si dos comprobaciones se contradicen (por ejemplo `PREFIX` con forma de Termux pero `HOME`
incoherente) ⇒ **aborto**. La barrera no crea ni modifica nada: sólo lee variables y ejecuta `id -u`.

Códigos: **A-22** entorno no-Termux / contradictorio; **A-23** root o UID indeterminable.

### A.6. Creación segura de archivos (C-02 de PREP-03)

**Problema:** `[ ! -e "$archivo" ]` es **insuficiente**: un enlace simbólico **roto** no satisface
`-e`, de modo que `> archivo` seguiría el enlace y escribiría en su destino (o fallaría a medias).

**Mecanismo adoptado:** creación exclusiva con `O_CREAT|O_EXCL|O_NOFOLLOW` desde Python.

```sh
# Uso: crear_exclusivo "<ruta>"   (el contenido llega por la entrada estándar)
# Garantía: O_CREAT|O_EXCL hace fallar la creación si el NOMBRE existe ya, incluso si es un
# enlace simbólico roto (EEXIST). O_NOFOLLOW y O_CLOEXEC se añaden si la plataforma los expone.
# La comprobación previa con [ -e ] / [ -L ] es sólo informativa (mensaje claro y fallo rápido).
crear_exclusivo() {
  python -B -c '
import os, sys
ruta = sys.argv[1]
flags = os.O_WRONLY | os.O_CREAT | os.O_EXCL
flags |= getattr(os, "O_NOFOLLOW", 0) | getattr(os, "O_CLOEXEC", 0)
fd = os.open(ruta, flags, 0o600)
try:
    datos = sys.stdin.buffer.read()
    mv = memoryview(datos)
    off = 0
    while off < len(mv):
        off += os.write(fd, mv[off:])
    os.fsync(fd)
finally:
    os.close(fd)
' "$1"
}

# Comprobación informativa previa (NO sustituye a O_EXCL):
no_existe() {
  if [ -e "$1" ] || [ -L "$1" ]; then
    echo "ABORTO C-02: ya existe $1 (o es un enlace, posiblemente roto); no se sobrescribe"
    return 1
  fi
  return 0
}
```

**Semántica, con precisión (lo que se garantiza y lo que no):**

| Aspecto | Estado |
| --- | --- |
| Existencia del **nombre** en el momento de crear | garantizada por `O_EXCL`: si existe (fichero, enlace válido o **enlace roto**), `os.open` falla con `EEXIST` y **no** se escribe nada |
| Seguir un enlace final | impedido: `O_EXCL` + `O_NOFOLLOW` no abren el destino de un enlace |
| Truncado de un fichero existente | imposible: no se usa `>`, `>>`, `tee`, `cat >`, `cp` ni `mv` sobre evidencia |
| Atomicidad entre la comprobación previa (`no_existe`) y la creación | **NO** se garantiza ni se afirma: entre ambas podría aparecer el nombre; en ese caso `O_EXCL` falla y el bloque aborta (fallo cerrado) |
| Componentes **intermedios** de la ruta que sean enlaces | **no** se resuelven ni se comprueban aquí: lo cubren las precondiciones de sesión (C1, C6, C7), que exigen directorios reales resueltos con `pwd -P` |
| Durabilidad del contenido | `os.fsync(fd)` antes de cerrar |
| Permisos | `0600` y `umask 077` |

**Dónde se aplica:**

| Bloque | Evidencia creada | Mecanismo |
| --- | --- | --- |
| C0-PREP | `$HOME/.pc02_rutas.env` | `no_existe` + `crear_exclusivo` con heredoc |
| C1 | `registro/sesion.txt` | `crear_exclusivo` |
| C2 | `registro/entrada.txt` | `crear_exclusivo` |
| C3 | `logs/preflight.txt` | `{ …; } 2>&1 \| crear_exclusivo` |
| C4 | `logs/dependencias.txt` | `python … 2>&1 \| crear_exclusivo` |
| C5 | `logs/plan.txt`, `logs/plan_rc.txt` | `crear_exclusivo` |
| C6 | `logs/run.txt`, `logs/run_rc.txt` | `crear_exclusivo` (+ `PIPESTATUS`) |
| C7 | todo `registro/control/*` | un único script Python con `O_EXCL` (aquí sí caben comprobaciones complejas) |
| C8 | árbol de la sesión compartida | `mkdir` exclusivo + `crear_exclusivo` |

`set -C` (noclobber) **no** se usa: su comportamiento con enlaces simbólicos rotos depende del shell y
de la implementación, y no puede justificarse aquí; `O_EXCL` sí tiene semántica POSIX inequívoca.

---

## C0-PREP — Crear el fichero de rutas (acción manual del usuario, una sola vez)

**Qué hace:** crea `$HOME/.pc02_rutas.env` desde una plantilla **sólo si el nombre no existe**
(incluido el caso de enlace roto). No ejecuta nada más.

```sh
set -euo pipefail
umask 077
export LC_ALL=C

barrera_entorno() {
  # 1) Termux: PREFIX no vacío, absoluto, con la disposición documentada y coherente con HOME.
  [ -n "${PREFIX:-}" ] || { echo "ABORTO A-22: PREFIX ausente: el entorno no es Termux"; exit 1; }
  case "$PREFIX" in
    /*/com.termux/files/usr) : ;;
    *) echo "ABORTO A-22: PREFIX no tiene la forma de Termux (*/com.termux/files/usr): $PREFIX"; exit 1 ;;
  esac
  { [ -d "$PREFIX" ] && [ ! -L "$PREFIX" ]; } || { echo "ABORTO A-22: PREFIX no es un directorio real"; exit 1; }
  [ -d "$PREFIX/bin" ] || { echo "ABORTO A-22: no existe PREFIX/bin"; exit 1; }
  [ -n "${HOME:-}" ] || { echo "ABORTO A-22: HOME ausente"; exit 1; }
  [ "$HOME" = "$(dirname "$PREFIX")/home" ] \
    || { echo "ABORTO A-22: HOME no corresponde a la raiz de Termux derivada de PREFIX"; exit 1; }
  # 2) Usuario no-root: UID efectivo determinable y distinto de 0.
  uid_actual="$(id -u 2>/dev/null)" || { echo "ABORTO A-23: no se pudo determinar el UID"; exit 1; }
  case "$uid_actual" in
    ''|*[!0-9]*) echo "ABORTO A-23: UID no numerico: [$uid_actual]"; exit 1 ;;
  esac
  [ "$uid_actual" != "0" ] || { echo "ABORTO A-23: ejecucion como root prohibida"; exit 1; }
  BARRERA_PREFIX="$PREFIX"
  BARRERA_UID="$uid_actual"
  echo "barrera=OK prefix=$BARRERA_PREFIX uid=$BARRERA_UID"
}

barrera_entorno

crear_exclusivo() {
  python -B -c '
import os, sys
ruta = sys.argv[1]
flags = os.O_WRONLY | os.O_CREAT | os.O_EXCL
flags |= getattr(os, "O_NOFOLLOW", 0) | getattr(os, "O_CLOEXEC", 0)
fd = os.open(ruta, flags, 0o600)
try:
    datos = sys.stdin.buffer.read()
    mv = memoryview(datos)
    off = 0
    while off < len(mv):
        off += os.write(fd, mv[off:])
    os.fsync(fd)
finally:
    os.close(fd)
' "$1"
}

CONF="${PC02_CONF:-$HOME/.pc02_rutas.env}"
if [ -e "$CONF" ] || [ -L "$CONF" ]; then
  echo "ABORTO C-02: $CONF ya existe (o es un enlace); edítelo a mano, no lo regenere"
  exit 1
fi

crear_exclusivo "$CONF" <<'EOF'
# PC-02 — rutas reales del dispositivo. Editar a mano. Se lee con `set -a; . fichero`.
# PC02_CAND: ruta ABSOLUTA del fichero de la candidata R4 (obligatoria).
PC02_CAND=
# PC02_BASE: raíz de la sesión. Exactamente $HOME (privado) o /storage/emulated/0 (compartido).
PC02_BASE=$HOME
# PC02_CONGELADA: ruta absoluta de la fuente congelada, si está disponible (opcional).
PC02_CONGELADA=
EOF

chmod 600 "$CONF"
echo "Creado $CONF — edítelo y rellene PC02_CAND (y PC02_CONGELADA si procede)."
```

**Salida esperada:** un mensaje con la ruta del fichero creado.
**Aborta:** el nombre ya existe (fichero, enlace válido o enlace roto).
**No hace:** no crea la sesión, no valida la candidata (eso es C0), no toca el repositorio.

---

## C0 — Configuración y acreditación de rutas y artefactos (sólo lectura)

**Qué hace:** carga el fichero de rutas, valida tipos y enlaces, y **acredita la identidad exacta**
de la candidata —versión, `sha256` **y Git blob SHA**— y, si está configurada, de la fuente congelada.
**No escribe nada.** Si falta la candidata ⇒ `NOT_READY` (3), sin descargarla.

```sh
set -euo pipefail
umask 077
export LC_ALL=C

barrera_entorno() {
  # 1) Termux: PREFIX no vacío, absoluto, con la disposición documentada y coherente con HOME.
  [ -n "${PREFIX:-}" ] || { echo "ABORTO A-22: PREFIX ausente: el entorno no es Termux"; exit 1; }
  case "$PREFIX" in
    /*/com.termux/files/usr) : ;;
    *) echo "ABORTO A-22: PREFIX no tiene la forma de Termux (*/com.termux/files/usr): $PREFIX"; exit 1 ;;
  esac
  { [ -d "$PREFIX" ] && [ ! -L "$PREFIX" ]; } || { echo "ABORTO A-22: PREFIX no es un directorio real"; exit 1; }
  [ -d "$PREFIX/bin" ] || { echo "ABORTO A-22: no existe PREFIX/bin"; exit 1; }
  [ -n "${HOME:-}" ] || { echo "ABORTO A-22: HOME ausente"; exit 1; }
  [ "$HOME" = "$(dirname "$PREFIX")/home" ] \
    || { echo "ABORTO A-22: HOME no corresponde a la raiz de Termux derivada de PREFIX"; exit 1; }
  # 2) Usuario no-root: UID efectivo determinable y distinto de 0.
  uid_actual="$(id -u 2>/dev/null)" || { echo "ABORTO A-23: no se pudo determinar el UID"; exit 1; }
  case "$uid_actual" in
    ''|*[!0-9]*) echo "ABORTO A-23: UID no numerico: [$uid_actual]"; exit 1 ;;
  esac
  [ "$uid_actual" != "0" ] || { echo "ABORTO A-23: ejecucion como root prohibida"; exit 1; }
  BARRERA_PREFIX="$PREFIX"
  BARRERA_UID="$uid_actual"
  echo "barrera=OK prefix=$BARRERA_PREFIX uid=$BARRERA_UID"
}

barrera_entorno

CONF="${PC02_CONF:-$HOME/.pc02_rutas.env}"
{ [ -f "$CONF" ] && [ ! -L "$CONF" ]; } || { echo "NOT_READY: falta el fichero de rutas $CONF (ejecutar C0-PREP)"; exit 3; }
set -a
. "$CONF"
set +a

[ -n "${PC02_CAND:-}" ] || { echo "NOT_READY: PC02_CAND vacío en $CONF"; exit 3; }
[ -n "${PC02_BASE:-}" ] || { echo "NOT_READY: PC02_BASE vacío en $CONF"; exit 3; }

case "$PC02_CAND" in /*) : ;; *) echo "ABORTO C-01: PC02_CAND debe ser una ruta absoluta"; exit 1 ;; esac
[ -f "$PC02_CAND" ] || { echo "NOT_READY: no existe la candidata en $PC02_CAND"; exit 3; }
[ ! -L "$PC02_CAND" ] || { echo "ABORTO C-01: la candidata es un enlace simbólico"; exit 1; }
[ -r "$PC02_CAND" ] || { echo "ABORTO C-01: la candidata no es legible"; exit 1; }

case "$PC02_BASE" in
  "$HOME"|"/storage/emulated/0") : ;;
  *) echo "ABORTO C-01: PC02_BASE debe ser exactamente \$HOME o /storage/emulated/0"; exit 1 ;;
esac
[ -d "$PC02_BASE" ] && [ ! -L "$PC02_BASE" ] || { echo "ABORTO C-01: PC02_BASE no es un directorio real"; exit 1; }
[ -w "$PC02_BASE" ] || { echo "ABORTO C-01: PC02_BASE no es escribible"; exit 1; }

if [ -n "${PC02_CONGELADA:-}" ]; then
  case "$PC02_CONGELADA" in /*) : ;; *) echo "ABORTO C-01: PC02_CONGELADA debe ser absoluta"; exit 1 ;; esac
  { [ -f "$PC02_CONGELADA" ] && [ ! -L "$PC02_CONGELADA" ] && [ -r "$PC02_CONGELADA" ]; } \
    || { echo "ABORTO C-01: PC02_CONGELADA no es un fichero regular legible"; exit 1; }
fi

# Identidad: SHA-256 y Git blob SHA (blob "<bytes>\0" + contenido, luego SHA-1).
ids_de() {
  python -B -c '
import hashlib, sys
ruta = sys.argv[1]
with open(ruta, "rb") as fh:
    datos = fh.read()
print("sha256=%s" % hashlib.sha256(datos).hexdigest())
print("git_blob=%s" % hashlib.sha1(b"blob %d\0" % len(datos) + datos).hexdigest())
print("bytes=%d" % len(datos))
' "$1"
}

verificar() {   # uso: verificar "<etiqueta>" "<ruta>" "<sha256>" "<git_blob>"
  etiqueta="$1"; ruta="$2"; sha_ok="$3"; blob_ok="$4"
  ids="$(ids_de "$ruta")" || { echo "ABORTO C-04: no se pudo calcular la identidad de $etiqueta"; exit 1; }
  [ -n "$ids" ] || { echo "ABORTO C-04: identidad vacía para $etiqueta"; exit 1; }
  printf '%s\n' "$ids"
  printf '%s\n' "$ids" | grep -qx "sha256=$sha_ok" \
    || { echo "ABORTO C-04: SHA-256 de $etiqueta distinto del esperado"; exit 1; }
  printf '%s\n' "$ids" | grep -qx "git_blob=$blob_ok" \
    || { echo "ABORTO C-04: Git blob SHA de $etiqueta distinto del esperado"; exit 1; }
}

echo "== candidata =="
echo "cand=$PC02_CAND"
grep -q '^PROBE_VERSION = "1.5.0-at01r4"$' "$PC02_CAND" \
  || { echo "ABORTO C-01: la candidata no declara PROBE_VERSION = 1.5.0-at01r4"; exit 1; }
verificar "la candidata" "$PC02_CAND" \
  "a340b099630ebb5ba6884a698a934d2040b666e4dac1effb14cb545e6dd7b266" \
  "e62f5530cd1a6b5238120c52e00e9125029d0c51"

echo "== fuente congelada =="
if [ -n "${PC02_CONGELADA:-}" ]; then
  verificar "la fuente congelada" "$PC02_CONGELADA" \
    "428f43e669471504a7e53d2ca57869c300f23659e113fc3f5f49479c7105081f" \
    "6a07bdbc208aaf14ad5ba78c9c9ad7df08f08618"
else
  echo "congelada=NO_CONFIGURADA (se registrará como UNKNOWN en la sesión; no se silencia como advertencia)"
fi

echo "== base =="
echo "base=$PC02_BASE"
echo "conf=$CONF"
echo "OK: rutas y artefactos acreditados"
```

**Salida esperada:** `sha256=…`, `git_blob=e62f5530…0c51`, `bytes=…` de la candidata; idem de la
congelada si está configurada; `OK: rutas y artefactos acreditados`.
**Aborta (3/`NOT_READY`):** falta el fichero de rutas, `PC02_CAND` vacío o inexistente.
**Aborta (1):** ruta relativa, enlace, base no permitida, versión distinta, `sha256` distinto,
**Git blob distinto**, o imposibilidad de calcular la identidad (nunca se degrada a advertencia).
**No hace:** no crea la sesión, no importa la candidata, no escribe ficheros.

---

## C1 — Creación del árbol de sesión

**Qué hace:** crea `$PC02_BASE/fase0_pc02_<UTC>/` con `privado/`, `json/`, `logs/` y `registro/`,
valida que los directorios son reales, vacíos los que la sonda exige, y registra `registro/sesion.txt`.

```sh
set -euo pipefail
umask 077
export LC_ALL=C

barrera_entorno() {
  # 1) Termux: PREFIX no vacío, absoluto, con la disposición documentada y coherente con HOME.
  [ -n "${PREFIX:-}" ] || { echo "ABORTO A-22: PREFIX ausente: el entorno no es Termux"; exit 1; }
  case "$PREFIX" in
    /*/com.termux/files/usr) : ;;
    *) echo "ABORTO A-22: PREFIX no tiene la forma de Termux (*/com.termux/files/usr): $PREFIX"; exit 1 ;;
  esac
  { [ -d "$PREFIX" ] && [ ! -L "$PREFIX" ]; } || { echo "ABORTO A-22: PREFIX no es un directorio real"; exit 1; }
  [ -d "$PREFIX/bin" ] || { echo "ABORTO A-22: no existe PREFIX/bin"; exit 1; }
  [ -n "${HOME:-}" ] || { echo "ABORTO A-22: HOME ausente"; exit 1; }
  [ "$HOME" = "$(dirname "$PREFIX")/home" ] \
    || { echo "ABORTO A-22: HOME no corresponde a la raiz de Termux derivada de PREFIX"; exit 1; }
  # 2) Usuario no-root: UID efectivo determinable y distinto de 0.
  uid_actual="$(id -u 2>/dev/null)" || { echo "ABORTO A-23: no se pudo determinar el UID"; exit 1; }
  case "$uid_actual" in
    ''|*[!0-9]*) echo "ABORTO A-23: UID no numerico: [$uid_actual]"; exit 1 ;;
  esac
  [ "$uid_actual" != "0" ] || { echo "ABORTO A-23: ejecucion como root prohibida"; exit 1; }
  BARRERA_PREFIX="$PREFIX"
  BARRERA_UID="$uid_actual"
  echo "barrera=OK prefix=$BARRERA_PREFIX uid=$BARRERA_UID"
}

barrera_entorno

crear_exclusivo() {
  python -B -c '
import os, sys
ruta = sys.argv[1]
flags = os.O_WRONLY | os.O_CREAT | os.O_EXCL
flags |= getattr(os, "O_NOFOLLOW", 0) | getattr(os, "O_CLOEXEC", 0)
fd = os.open(ruta, flags, 0o600)
try:
    datos = sys.stdin.buffer.read()
    mv = memoryview(datos)
    off = 0
    while off < len(mv):
        off += os.write(fd, mv[off:])
    os.fsync(fd)
finally:
    os.close(fd)
' "$1"
}

CONF="${PC02_CONF:-$HOME/.pc02_rutas.env}"
{ [ -f "$CONF" ] && [ ! -L "$CONF" ]; } || { echo "NOT_READY: falta $CONF (ver C0-PREP)"; exit 3; }
set -a
. "$CONF"
set +a
[ -n "${PC02_BASE:-}" ] || { echo "NOT_READY: PC02_BASE vacío"; exit 3; }
case "$PC02_BASE" in
  "$HOME"|"/storage/emulated/0") : ;;
  *) echo "ABORTO C-01: PC02_BASE no permitida"; exit 1 ;;
esac
[ -d "$PC02_BASE" ] && [ ! -L "$PC02_BASE" ] || { echo "ABORTO: PC02_BASE no es un directorio real"; exit 1; }

TS="$(date -u +%Y%m%dT%H%M%SZ)"
SESION="$PC02_BASE/fase0_pc02_${TS}"
{ [ -e "$SESION" ] || [ -L "$SESION" ]; } && { echo "ABORTO A-05: la sesión ya existe: $SESION"; exit 1; }

mkdir -m 700 "$SESION"
cd "$SESION" || { echo "ABORTO: no se pudo entrar en la sesión"; exit 1; }
[ "$PWD" = "$SESION" ] || { echo "ABORTO: directorio de trabajo inesperado"; exit 1; }

mkdir -m 700 privado json logs registro
for d in privado json logs registro; do
  { [ -d "$SESION/$d" ] && [ ! -L "$SESION/$d" ]; } || { echo "ABORTO A-16: $d no quedó como directorio real"; exit 1; }
done
[ -z "$(ls -A privado)" ] || { echo "ABORTO A-06: privado/ no está vacío"; exit 1; }
[ -z "$(ls -A json)" ]    || { echo "ABORTO A-06: json/ no está vacío"; exit 1; }

crear_exclusivo registro/sesion.txt <<EOF
sesion=$SESION
base=$PC02_BASE
creada_utc=$TS
EOF

ls -la "$SESION"
echo "SESION=$SESION"
```

**Salida esperada:** listado con cuatro subdirectorios y `SESION=…` como última línea.
**Aborta:** base inválida, sesión existente (o enlace), directorios no reales, destinos no vacíos.
**No hace:** no copia la candidata, no ejecuta la sonda.

---

## C2 — Acreditación de los artefactos de entrada (sólo lectura + registro)

```sh
set -euo pipefail
umask 077
export LC_ALL=C

barrera_entorno() {
  # 1) Termux: PREFIX no vacío, absoluto, con la disposición documentada y coherente con HOME.
  [ -n "${PREFIX:-}" ] || { echo "ABORTO A-22: PREFIX ausente: el entorno no es Termux"; exit 1; }
  case "$PREFIX" in
    /*/com.termux/files/usr) : ;;
    *) echo "ABORTO A-22: PREFIX no tiene la forma de Termux (*/com.termux/files/usr): $PREFIX"; exit 1 ;;
  esac
  { [ -d "$PREFIX" ] && [ ! -L "$PREFIX" ]; } || { echo "ABORTO A-22: PREFIX no es un directorio real"; exit 1; }
  [ -d "$PREFIX/bin" ] || { echo "ABORTO A-22: no existe PREFIX/bin"; exit 1; }
  [ -n "${HOME:-}" ] || { echo "ABORTO A-22: HOME ausente"; exit 1; }
  [ "$HOME" = "$(dirname "$PREFIX")/home" ] \
    || { echo "ABORTO A-22: HOME no corresponde a la raiz de Termux derivada de PREFIX"; exit 1; }
  # 2) Usuario no-root: UID efectivo determinable y distinto de 0.
  uid_actual="$(id -u 2>/dev/null)" || { echo "ABORTO A-23: no se pudo determinar el UID"; exit 1; }
  case "$uid_actual" in
    ''|*[!0-9]*) echo "ABORTO A-23: UID no numerico: [$uid_actual]"; exit 1 ;;
  esac
  [ "$uid_actual" != "0" ] || { echo "ABORTO A-23: ejecucion como root prohibida"; exit 1; }
  BARRERA_PREFIX="$PREFIX"
  BARRERA_UID="$uid_actual"
  echo "barrera=OK prefix=$BARRERA_PREFIX uid=$BARRERA_UID"
}

barrera_entorno

crear_exclusivo() {
  python -B -c '
import os, sys
ruta = sys.argv[1]
flags = os.O_WRONLY | os.O_CREAT | os.O_EXCL
flags |= getattr(os, "O_NOFOLLOW", 0) | getattr(os, "O_CLOEXEC", 0)
fd = os.open(ruta, flags, 0o600)
try:
    datos = sys.stdin.buffer.read()
    mv = memoryview(datos)
    off = 0
    while off < len(mv):
        off += os.write(fd, mv[off:])
    os.fsync(fd)
finally:
    os.close(fd)
' "$1"
}

# --- prólogo común (ver §A.3) ---
CONF="${PC02_CONF:-$HOME/.pc02_rutas.env}"
{ [ -f "$CONF" ] && [ ! -L "$CONF" ]; } || { echo "NOT_READY: falta el fichero de rutas $CONF (ver C0-PREP)"; exit 3; }
set -a
. "$CONF"
set +a
[ -n "${PC02_CAND:-}" ] || { echo "NOT_READY: PC02_CAND vacío en $CONF"; exit 3; }
[ -n "${PC02_BASE:-}" ] || { echo "NOT_READY: PC02_BASE vacío en $CONF"; exit 3; }
if [ -n "${PC02_SESION:-}" ]; then
  SESION="$PC02_SESION"
else
  set -- "$PC02_BASE"/fase0_pc02_*
  [ "$#" -eq 1 ] && [ -d "$1" ] && [ ! -L "$1" ] || { echo "ABORTO A-15: no hay una única sesión bajo $PC02_BASE"; exit 1; }
  SESION="$1"
fi
[ -d "$SESION" ] && [ ! -L "$SESION" ] || { echo "ABORTO A-15: sesión inexistente o es enlace: $SESION"; exit 1; }
# --- fin prólogo ---

cd "$SESION" || { echo "ABORTO: no se pudo entrar en la sesión"; exit 1; }
[ "$PWD" = "$SESION" ] || { echo "ABORTO: directorio de trabajo inesperado"; exit 1; }
if [ -e registro/entrada.txt ] || [ -L registro/entrada.txt ]; then
  echo "ABORTO C-02: registro/entrada.txt ya existe (o es un enlace)"; exit 1
fi

{
  echo "# acreditación de entrada"
  date -u +"fecha_utc=%Y-%m-%dT%H:%M:%SZ"
  echo "sesion=$SESION"
  echo "base=$PC02_BASE"
  echo "cand=$PC02_CAND"
  ( cd "$(dirname "$PC02_CAND")" && pwd -P ) | sed 's/^/cand_dir_real=/'
  sha256sum "$PC02_CAND"
  if [ -n "${PC02_CONGELADA:-}" ]; then
    echo "congelada=$PC02_CONGELADA"
    sha256sum "$PC02_CONGELADA"
  else
    echo "congelada=NO_CONFIGURADA"
  fi
} | crear_exclusivo registro/entrada.txt

grep -q '^a340b099630ebb5ba6884a698a934d2040b666e4dac1effb14cb545e6dd7b266 ' registro/entrada.txt \
  || { echo "ABORTO A-01: hash de la candidata distinto del esperado"; cat registro/entrada.txt; exit 1; }
if [ -n "${PC02_CONGELADA:-}" ]; then
  grep -q '^428f43e669471504a7e53d2ca57869c300f23659e113fc3f5f49479c7105081f ' registro/entrada.txt \
    || { echo "ABORTO A-02: hash de la fuente congelada distinto del esperado"; cat registro/entrada.txt; exit 1; }
fi

cat registro/entrada.txt
```

**Salida esperada:** `registro/entrada.txt` con rutas y hashes.
**Aborta:** hash distinto o registro preexistente (incluido enlace roto).
**No hace:** no importa la candidata, no abre audio.

---

## C3 — Preflight del dispositivo (sólo lectura)

```sh
set -euo pipefail
umask 077
export LC_ALL=C

barrera_entorno() {
  # 1) Termux: PREFIX no vacío, absoluto, con la disposición documentada y coherente con HOME.
  [ -n "${PREFIX:-}" ] || { echo "ABORTO A-22: PREFIX ausente: el entorno no es Termux"; exit 1; }
  case "$PREFIX" in
    /*/com.termux/files/usr) : ;;
    *) echo "ABORTO A-22: PREFIX no tiene la forma de Termux (*/com.termux/files/usr): $PREFIX"; exit 1 ;;
  esac
  { [ -d "$PREFIX" ] && [ ! -L "$PREFIX" ]; } || { echo "ABORTO A-22: PREFIX no es un directorio real"; exit 1; }
  [ -d "$PREFIX/bin" ] || { echo "ABORTO A-22: no existe PREFIX/bin"; exit 1; }
  [ -n "${HOME:-}" ] || { echo "ABORTO A-22: HOME ausente"; exit 1; }
  [ "$HOME" = "$(dirname "$PREFIX")/home" ] \
    || { echo "ABORTO A-22: HOME no corresponde a la raiz de Termux derivada de PREFIX"; exit 1; }
  # 2) Usuario no-root: UID efectivo determinable y distinto de 0.
  uid_actual="$(id -u 2>/dev/null)" || { echo "ABORTO A-23: no se pudo determinar el UID"; exit 1; }
  case "$uid_actual" in
    ''|*[!0-9]*) echo "ABORTO A-23: UID no numerico: [$uid_actual]"; exit 1 ;;
  esac
  [ "$uid_actual" != "0" ] || { echo "ABORTO A-23: ejecucion como root prohibida"; exit 1; }
  BARRERA_PREFIX="$PREFIX"
  BARRERA_UID="$uid_actual"
  echo "barrera=OK prefix=$BARRERA_PREFIX uid=$BARRERA_UID"
}

barrera_entorno

crear_exclusivo() {
  python -B -c '
import os, sys
ruta = sys.argv[1]
flags = os.O_WRONLY | os.O_CREAT | os.O_EXCL
flags |= getattr(os, "O_NOFOLLOW", 0) | getattr(os, "O_CLOEXEC", 0)
fd = os.open(ruta, flags, 0o600)
try:
    datos = sys.stdin.buffer.read()
    mv = memoryview(datos)
    off = 0
    while off < len(mv):
        off += os.write(fd, mv[off:])
    os.fsync(fd)
finally:
    os.close(fd)
' "$1"
}

CONF="${PC02_CONF:-$HOME/.pc02_rutas.env}"
{ [ -f "$CONF" ] && [ ! -L "$CONF" ]; } || { echo "NOT_READY: falta el fichero de rutas $CONF (ver C0-PREP)"; exit 3; }
set -a
. "$CONF"
set +a
[ -n "${PC02_CAND:-}" ] || { echo "NOT_READY: PC02_CAND vacío en $CONF"; exit 3; }
[ -n "${PC02_BASE:-}" ] || { echo "NOT_READY: PC02_BASE vacío en $CONF"; exit 3; }
if [ -n "${PC02_SESION:-}" ]; then
  SESION="$PC02_SESION"
else
  set -- "$PC02_BASE"/fase0_pc02_*
  [ "$#" -eq 1 ] && [ -d "$1" ] && [ ! -L "$1" ] || { echo "ABORTO A-15: no hay una única sesión bajo $PC02_BASE"; exit 1; }
  SESION="$1"
fi
[ -d "$SESION" ] && [ ! -L "$SESION" ] || { echo "ABORTO A-15: sesión inexistente o es enlace: $SESION"; exit 1; }

cd "$SESION" || { echo "ABORTO: no se pudo entrar en la sesión"; exit 1; }
[ "$PWD" = "$SESION" ] || { echo "ABORTO: directorio de trabajo inesperado"; exit 1; }
if [ -e logs/preflight.txt ] || [ -L logs/preflight.txt ]; then
  echo "ABORTO C-02: logs/preflight.txt ya existe (o es un enlace)"; exit 1
fi

{
  date -u +"fecha_utc=%Y-%m-%dT%H:%M:%SZ"
  echo "--- dispositivo ---"
  getprop ro.product.model            || echo "getprop_model=NO_DISPONIBLE"
  getprop ro.product.manufacturer     || echo "getprop_manufacturer=NO_DISPONIBLE"
  getprop ro.build.version.release    || echo "getprop_release=NO_DISPONIBLE"
  getprop ro.build.version.sdk        || echo "getprop_sdk=NO_DISPONIBLE"
  getprop ro.product.cpu.abi          || echo "getprop_abi=NO_DISPONIBLE"
  getprop ro.product.cpu.abilist      || echo "getprop_abilist=NO_DISPONIBLE"
  echo "--- termux ---"
  echo "TERMUX_VERSION=${TERMUX_VERSION:-NO_DEFINIDA}"
  echo "PREFIX=$PREFIX"
  echo "HOME=$HOME"
  echo "PC02_BASE=$PC02_BASE"
  echo "uid=$(id -u)"
  echo "--- sistema ---"
  uname -a
  python -VV
  command -v python3 || echo "python3=NO_DISPONIBLE"
  echo "--- espacio ---"
  df -h "$PC02_BASE" || echo "df_h=NO_DISPONIBLE"
  df -i "$PC02_BASE" || echo "df_i=NO_DISPONIBLE"
} 2>&1 | crear_exclusivo logs/preflight.txt

cat logs/preflight.txt
```

**Salida esperada:** bloque de texto con modelo, release, SDK, ABI, versión de Python y espacio.
**Aborta:** el destino ya existe (o es enlace), o la creación exclusiva falla.
**No hace:** no instala, no modifica propiedades, no escribe fuera de `logs/`.

---

## C4 — Preflight de dependencias y capacidades (sólo lectura)

```sh
set -euo pipefail
umask 077
export LC_ALL=C

barrera_entorno() {
  # 1) Termux: PREFIX no vacío, absoluto, con la disposición documentada y coherente con HOME.
  [ -n "${PREFIX:-}" ] || { echo "ABORTO A-22: PREFIX ausente: el entorno no es Termux"; exit 1; }
  case "$PREFIX" in
    /*/com.termux/files/usr) : ;;
    *) echo "ABORTO A-22: PREFIX no tiene la forma de Termux (*/com.termux/files/usr): $PREFIX"; exit 1 ;;
  esac
  { [ -d "$PREFIX" ] && [ ! -L "$PREFIX" ]; } || { echo "ABORTO A-22: PREFIX no es un directorio real"; exit 1; }
  [ -d "$PREFIX/bin" ] || { echo "ABORTO A-22: no existe PREFIX/bin"; exit 1; }
  [ -n "${HOME:-}" ] || { echo "ABORTO A-22: HOME ausente"; exit 1; }
  [ "$HOME" = "$(dirname "$PREFIX")/home" ] \
    || { echo "ABORTO A-22: HOME no corresponde a la raiz de Termux derivada de PREFIX"; exit 1; }
  # 2) Usuario no-root: UID efectivo determinable y distinto de 0.
  uid_actual="$(id -u 2>/dev/null)" || { echo "ABORTO A-23: no se pudo determinar el UID"; exit 1; }
  case "$uid_actual" in
    ''|*[!0-9]*) echo "ABORTO A-23: UID no numerico: [$uid_actual]"; exit 1 ;;
  esac
  [ "$uid_actual" != "0" ] || { echo "ABORTO A-23: ejecucion como root prohibida"; exit 1; }
  BARRERA_PREFIX="$PREFIX"
  BARRERA_UID="$uid_actual"
  echo "barrera=OK prefix=$BARRERA_PREFIX uid=$BARRERA_UID"
}

barrera_entorno

crear_exclusivo() {
  python -B -c '
import os, sys
ruta = sys.argv[1]
flags = os.O_WRONLY | os.O_CREAT | os.O_EXCL
flags |= getattr(os, "O_NOFOLLOW", 0) | getattr(os, "O_CLOEXEC", 0)
fd = os.open(ruta, flags, 0o600)
try:
    datos = sys.stdin.buffer.read()
    mv = memoryview(datos)
    off = 0
    while off < len(mv):
        off += os.write(fd, mv[off:])
    os.fsync(fd)
finally:
    os.close(fd)
' "$1"
}

CONF="${PC02_CONF:-$HOME/.pc02_rutas.env}"
{ [ -f "$CONF" ] && [ ! -L "$CONF" ]; } || { echo "NOT_READY: falta el fichero de rutas $CONF (ver C0-PREP)"; exit 3; }
set -a
. "$CONF"
set +a
[ -n "${PC02_CAND:-}" ] || { echo "NOT_READY: PC02_CAND vacío en $CONF"; exit 3; }
[ -n "${PC02_BASE:-}" ] || { echo "NOT_READY: PC02_BASE vacío en $CONF"; exit 3; }
if [ -n "${PC02_SESION:-}" ]; then
  SESION="$PC02_SESION"
else
  set -- "$PC02_BASE"/fase0_pc02_*
  [ "$#" -eq 1 ] && [ -d "$1" ] && [ ! -L "$1" ] || { echo "ABORTO A-15: no hay una única sesión bajo $PC02_BASE"; exit 1; }
  SESION="$1"
fi
[ -d "$SESION" ] && [ ! -L "$SESION" ] || { echo "ABORTO A-15: sesión inexistente o es enlace: $SESION"; exit 1; }

cd "$SESION" || { echo "ABORTO: no se pudo entrar en la sesión"; exit 1; }
[ "$PWD" = "$SESION" ] || { echo "ABORTO: directorio de trabajo inesperado"; exit 1; }
if [ -e logs/dependencias.txt ] || [ -L logs/dependencias.txt ]; then
  echo "ABORTO C-02: logs/dependencias.txt ya existe (o es un enlace)"; exit 1
fi

python -B - 2>&1 <<'PY' | crear_exclusivo logs/dependencias.txt
import json, os, platform, sys

def linea(clave, valor):
    print(f"{clave}={valor}")

linea("python_version", platform.python_version())
linea("python_executable", sys.executable)
linea("implementation", platform.python_implementation())
linea("machine", platform.machine())
linea("sys_platform", sys.platform)

for nombre in ("numpy", "cffi", "soundfile"):
    try:
        mod = __import__(nombre)
        linea(f"{nombre}_version", getattr(mod, "__version__", "SIN_VERSION"))
        linea(f"{nombre}_archivo", getattr(mod, "__file__", "SIN_ARCHIVO"))
    except Exception as exc:
        linea(f"{nombre}_import", f"FALLO: {type(exc).__name__}: {exc}")

try:
    import soundfile as sf
    linea("soundfile_lib", getattr(sf, "__libsndfile_version__", "NO_EXPUESTO"))
    linea("soundfile_ffi", hasattr(sf, "_ffi"))
    linea("soundfile_snd", hasattr(sf, "_snd"))
    try:
        import _soundfile_data
        linea("soundfile_data_empaquetada", getattr(_soundfile_data, "__file__", "SI"))
    except Exception:
        linea("soundfile_data_empaquetada", "NO")
except Exception as exc:
    linea("soundfile_detalle", f"FALLO: {type(exc).__name__}: {exc}")

import ctypes, ctypes.util
for etiqueta, ruta in (
    ("dlopen_nombre", "libsndfile.so"),
    ("dlopen_prefijo", os.path.join(os.environ.get("PREFIX", "/nonexistent"), "lib", "libsndfile.so")),
):
    try:
        ctypes.CDLL(ruta)
        linea(etiqueta, "OK")
    except Exception as exc:
        linea(etiqueta, f"FALLO: {type(exc).__name__}: {exc}")

linea("find_library_sndfile", repr(ctypes.util.find_library("sndfile")))

linea("supports_dir_fd_open", os.open in os.supports_dir_fd)
linea("supports_dir_fd_stat", os.stat in os.supports_dir_fd)
linea("supports_dir_fd_mkdir", os.mkdir in os.supports_dir_fd)
linea("supports_fd_scandir", os.scandir in os.supports_fd)
for attr in ("pread", "fstat", "lstat", "fsync", "O_DIRECTORY", "O_NOFOLLOW", "O_CLOEXEC", "O_NONBLOCK"):
    linea(f"attr_{attr}", hasattr(os, attr))

try:
    fd = os.open(".", os.O_RDONLY | getattr(os, "O_DIRECTORY", 0))
    try:
        n = len(list(os.scandir(fd)))
        linea("scandir_fd", f"OK entradas={n}")
    finally:
        os.close(fd)
except Exception as exc:
    linea("scandir_fd", f"FALLO: {type(exc).__name__}: {exc}")
PY

cat logs/dependencias.txt
```

**Salida esperada:** pares `clave=valor` con versiones y `OK`/`FALLO` por capacidad.
**Decisión tras leer la salida** (no automática): si `numpy`/`soundfile` no importan o `dlopen_*`
fallan ambos ⇒ detener (`UNKNOWN` de dependencia); si `supports_dir_fd_*`/`scandir_fd` fallan ⇒
detener por incompatibilidad de plataforma.
**No hace:** no importa la candidata, no escribe fuera del log (`-B` evita `__pycache__`).

---

## C5 — Modo planificación (`--plan`) — **no ejecutado en esta misión**

**Qué hace:** no abre audio, pero **no** es «no ejecutar el programa»: invoca el intérprete sobre la
candidata, **entra en `main()`**, toma su primera rama (`build_plan_description()` + `return 0`) y
escribe su salida en `logs/plan.txt`. Ver §B para el contrato y la acreditación estática.

```sh
set -euo pipefail
umask 077
export LC_ALL=C

barrera_entorno() {
  # 1) Termux: PREFIX no vacío, absoluto, con la disposición documentada y coherente con HOME.
  [ -n "${PREFIX:-}" ] || { echo "ABORTO A-22: PREFIX ausente: el entorno no es Termux"; exit 1; }
  case "$PREFIX" in
    /*/com.termux/files/usr) : ;;
    *) echo "ABORTO A-22: PREFIX no tiene la forma de Termux (*/com.termux/files/usr): $PREFIX"; exit 1 ;;
  esac
  { [ -d "$PREFIX" ] && [ ! -L "$PREFIX" ]; } || { echo "ABORTO A-22: PREFIX no es un directorio real"; exit 1; }
  [ -d "$PREFIX/bin" ] || { echo "ABORTO A-22: no existe PREFIX/bin"; exit 1; }
  [ -n "${HOME:-}" ] || { echo "ABORTO A-22: HOME ausente"; exit 1; }
  [ "$HOME" = "$(dirname "$PREFIX")/home" ] \
    || { echo "ABORTO A-22: HOME no corresponde a la raiz de Termux derivada de PREFIX"; exit 1; }
  # 2) Usuario no-root: UID efectivo determinable y distinto de 0.
  uid_actual="$(id -u 2>/dev/null)" || { echo "ABORTO A-23: no se pudo determinar el UID"; exit 1; }
  case "$uid_actual" in
    ''|*[!0-9]*) echo "ABORTO A-23: UID no numerico: [$uid_actual]"; exit 1 ;;
  esac
  [ "$uid_actual" != "0" ] || { echo "ABORTO A-23: ejecucion como root prohibida"; exit 1; }
  BARRERA_PREFIX="$PREFIX"
  BARRERA_UID="$uid_actual"
  echo "barrera=OK prefix=$BARRERA_PREFIX uid=$BARRERA_UID"
}

barrera_entorno

crear_exclusivo() {
  python -B -c '
import os, sys
ruta = sys.argv[1]
flags = os.O_WRONLY | os.O_CREAT | os.O_EXCL
flags |= getattr(os, "O_NOFOLLOW", 0) | getattr(os, "O_CLOEXEC", 0)
fd = os.open(ruta, flags, 0o600)
try:
    datos = sys.stdin.buffer.read()
    mv = memoryview(datos)
    off = 0
    while off < len(mv):
        off += os.write(fd, mv[off:])
    os.fsync(fd)
finally:
    os.close(fd)
' "$1"
}

CONF="${PC02_CONF:-$HOME/.pc02_rutas.env}"
{ [ -f "$CONF" ] && [ ! -L "$CONF" ]; } || { echo "NOT_READY: falta el fichero de rutas $CONF (ver C0-PREP)"; exit 3; }
set -a
. "$CONF"
set +a
[ -n "${PC02_CAND:-}" ] || { echo "NOT_READY: PC02_CAND vacío en $CONF"; exit 3; }
[ -n "${PC02_BASE:-}" ] || { echo "NOT_READY: PC02_BASE vacío en $CONF"; exit 3; }
if [ -n "${PC02_SESION:-}" ]; then
  SESION="$PC02_SESION"
else
  set -- "$PC02_BASE"/fase0_pc02_*
  [ "$#" -eq 1 ] && [ -d "$1" ] && [ ! -L "$1" ] || { echo "ABORTO A-15: no hay una única sesión bajo $PC02_BASE"; exit 1; }
  SESION="$1"
fi
[ -d "$SESION" ] && [ ! -L "$SESION" ] || { echo "ABORTO A-15: sesión inexistente o es enlace: $SESION"; exit 1; }

cd "$SESION" || { echo "ABORTO: no se pudo entrar en la sesión"; exit 1; }
[ "$PWD" = "$SESION" ] || { echo "ABORTO: directorio de trabajo inesperado"; exit 1; }
for f in logs/plan.txt logs/plan_rc.txt; do
  if [ -e "$f" ] || [ -L "$f" ]; then echo "ABORTO C-02: $f ya existe (o es un enlace)"; exit 1; fi
done

H_CAND="$(sha256sum "$PC02_CAND" | awk '{print $1}')"
[ "$H_CAND" = "a340b099630ebb5ba6884a698a934d2040b666e4dac1effb14cb545e6dd7b266" ] \
  || { echo "ABORTO C-04: la candidata no es la acreditada; C5 queda PENDIENTE (NOT_RUN)"; exit 1; }

rc=0
python -B "$PC02_CAND" --plan 2>&1 | crear_exclusivo logs/plan.txt || rc=$?
printf 'rc_plan=%s\n' "$rc" | crear_exclusivo logs/plan_rc.txt
[ "$rc" -eq 0 ] || { echo "ABORTO C-04: --plan devolvió $rc"; cat logs/plan.txt; exit 1; }

grep -q '"probe_version": "1.5.0-at01r4"' logs/plan.txt \
  || { echo "ABORTO C-04: el plan no declara la versión esperada"; exit 1; }
grep -q '"status": "NOT_EXECUTED"' logs/plan.txt \
  || { echo "ABORTO C-04: el plan no declara status NOT_EXECUTED"; exit 1; }
[ -z "$(ls -A privado)" ] || { echo "ABORTO C-04: --plan escribió en privado/"; exit 1; }
[ -z "$(ls -A json)" ]    || { echo "ABORTO C-04: --plan escribió en json/"; exit 1; }

cat logs/plan_rc.txt
cat logs/plan.txt
```

**Salida esperada:** `rc_plan=0`, JSON del plan con la versión y `"status": "NOT_EXECUTED"`,
`privado/`/`json/` vacíos.
**Aborta:** `rc` ≠ 0, versión/estado inesperados, o cualquier fichero creado en `privado/`/`json/`.
**Si no puede acreditarse el contrato de §B:** C5 queda **PENDIENTE** (`NOT_RUN`).
**No hace:** no abre audio, no importa `numpy`/`soundfile`, no ejecuta la sonda.

---

## C6 — Ejecución real de PC-02 — **NO EJECUTAR en esta misión**

> **Bloque prohibido.** Requiere autorización explícita de Cris, C0–C5 completados y **todas** las
> precondiciones verificadas. **No se ha ejecutado ni parcialmente.** C6 **no crea, corrige, limpia
> ni reemplaza** directorios ni archivos: si algo falta, aborta.

**Precondiciones (verificadas antes de invocar):**

| # | Precondición | Comprobación | Aborto |
| --- | --- | --- | --- |
| 0 | entorno Termux y usuario no-root | `barrera_entorno` (§A.5) | A-22 / A-23 |
| 1 | `PC02_BASE` exactamente `$HOME` o `/storage/emulated/0`, directorio real | `case` + `-d` + `! -L` | A-15 |
| 2 | la sesión es **hija directa** de `PC02_BASE` | `dirname "$SESION"` = `$PC02_BASE` | A-15 |
| 3 | nombre de sesión con prefijo `fase0_pc02_` | `case` sobre `basename` | A-15 |
| 4 | sesión resuelta físicamente = ruta declarada | `pwd -P` | A-15 |
| 5 | `privado/ json/ logs/ registro/` existen, directorios **reales** | `-d` + `! -L` | A-16 |
| 6 | los cuatro se resuelven físicamente dentro de la sesión | `pwd -P` de cada uno | A-16 |
| 7 | `privado/` y `json/` vacíos | `ls -A` | A-06 |
| 8 | evidencia previa presente y legible (6 ficheros) | `-f` + `! -L` + `-r` | A-20 |
| 9 | `json/resultado.json`, `logs/run.txt`, `logs/run_rc.txt` ausentes (ni enlace) | `[ ! -e ]` + `[ ! -L ]` | A-10 |
| 10 | `registro/control/` ausente (el sellado va después) | `[ ! -e ]` + `[ ! -L ]` | A-19 |
| 11 | candidata regular, no enlace, `sha256` y `PROBE_VERSION` esperados | `-f` + `! -L` + `sha256sum` + `grep` | A-01 / `NOT_READY` |
| 12 | `python` disponible para el helper de creación | `command -v python` | A-19 |

```sh
set -uo pipefail          # sin -e: C6 debe capturar códigos en lugar de abortar
umask 077
export LC_ALL=C

barrera_entorno() {
  # 1) Termux: PREFIX no vacío, absoluto, con la disposición documentada y coherente con HOME.
  [ -n "${PREFIX:-}" ] || { echo "ABORTO A-22: PREFIX ausente: el entorno no es Termux"; exit 1; }
  case "$PREFIX" in
    /*/com.termux/files/usr) : ;;
    *) echo "ABORTO A-22: PREFIX no tiene la forma de Termux (*/com.termux/files/usr): $PREFIX"; exit 1 ;;
  esac
  { [ -d "$PREFIX" ] && [ ! -L "$PREFIX" ]; } || { echo "ABORTO A-22: PREFIX no es un directorio real"; exit 1; }
  [ -d "$PREFIX/bin" ] || { echo "ABORTO A-22: no existe PREFIX/bin"; exit 1; }
  [ -n "${HOME:-}" ] || { echo "ABORTO A-22: HOME ausente"; exit 1; }
  [ "$HOME" = "$(dirname "$PREFIX")/home" ] \
    || { echo "ABORTO A-22: HOME no corresponde a la raiz de Termux derivada de PREFIX"; exit 1; }
  # 2) Usuario no-root: UID efectivo determinable y distinto de 0.
  uid_actual="$(id -u 2>/dev/null)" || { echo "ABORTO A-23: no se pudo determinar el UID"; exit 1; }
  case "$uid_actual" in
    ''|*[!0-9]*) echo "ABORTO A-23: UID no numerico: [$uid_actual]"; exit 1 ;;
  esac
  [ "$uid_actual" != "0" ] || { echo "ABORTO A-23: ejecucion como root prohibida"; exit 1; }
  BARRERA_PREFIX="$PREFIX"
  BARRERA_UID="$uid_actual"
  echo "barrera=OK prefix=$BARRERA_PREFIX uid=$BARRERA_UID"
}

barrera_entorno

crear_exclusivo() {
  python -B -c '
import os, sys
ruta = sys.argv[1]
flags = os.O_WRONLY | os.O_CREAT | os.O_EXCL
flags |= getattr(os, "O_NOFOLLOW", 0) | getattr(os, "O_CLOEXEC", 0)
fd = os.open(ruta, flags, 0o600)
try:
    datos = sys.stdin.buffer.read()
    mv = memoryview(datos)
    off = 0
    while off < len(mv):
        off += os.write(fd, mv[off:])
    os.fsync(fd)
finally:
    os.close(fd)
' "$1"
}

# --- prólogo común (ver §A.3) ---
CONF="${PC02_CONF:-$HOME/.pc02_rutas.env}"
{ [ -f "$CONF" ] && [ ! -L "$CONF" ]; } || { echo "NOT_READY: falta el fichero de rutas $CONF (ver C0-PREP)"; exit 3; }
set -a
. "$CONF"
set +a
[ -n "${PC02_CAND:-}" ] || { echo "NOT_READY: PC02_CAND vacío en $CONF"; exit 3; }
[ -n "${PC02_BASE:-}" ] || { echo "NOT_READY: PC02_BASE vacío en $CONF"; exit 3; }
if [ -n "${PC02_SESION:-}" ]; then
  SESION="$PC02_SESION"
else
  set -- "$PC02_BASE"/fase0_pc02_*
  [ "$#" -eq 1 ] && [ -d "$1" ] && [ ! -L "$1" ] || { echo "ABORTO A-15: no hay una única sesión bajo $PC02_BASE"; exit 1; }
  SESION="$1"
fi
[ -d "$SESION" ] && [ ! -L "$SESION" ] || { echo "ABORTO A-15: sesión inexistente o es enlace: $SESION"; exit 1; }

# 1-4) base y forma de la sesión
case "$PC02_BASE" in
  "$HOME"|"/storage/emulated/0") : ;;
  *) echo "ABORTO A-15: PC02_BASE no permitida"; exit 1 ;;
esac
{ [ -d "$PC02_BASE" ] && [ ! -L "$PC02_BASE" ]; } || { echo "ABORTO A-15: PC02_BASE no es un directorio real"; exit 1; }
[ "$(dirname "$SESION")" = "$PC02_BASE" ] || { echo "ABORTO A-15: la sesión no es hija directa de PC02_BASE"; exit 1; }
case "$(basename "$SESION")" in
  fase0_pc02_*) : ;;
  *) echo "ABORTO A-15: la sesión no tiene el prefijo requerido fase0_pc02_"; exit 1 ;;
esac
[ "$(cd "$SESION" && pwd -P)" = "$SESION" ] || { echo "ABORTO A-15: la ruta de sesión atraviesa enlaces"; exit 1; }

# 5-7) los cuatro directorios: tipo, enlace y resolución física; destinos vacíos
for d in privado json logs registro; do
  { [ -d "$SESION/$d" ] && [ ! -L "$SESION/$d" ]; } \
    || { echo "ABORTO A-16: falta o no es un directorio real: $d (no se crea automáticamente)"; exit 1; }
  [ "$(cd "$SESION/$d" && pwd -P)" = "$SESION/$d" ] \
    || { echo "ABORTO A-16: $d se resuelve fuera de la sesión"; exit 1; }
done
[ -z "$(ls -A "$SESION/privado")" ] || { echo "ABORTO A-06: privado/ no está vacío"; exit 1; }
[ -z "$(ls -A "$SESION/json")" ]    || { echo "ABORTO A-06: json/ no está vacío"; exit 1; }

# 8) evidencia previa presente y legible, sin modificarla
for f in registro/sesion.txt registro/entrada.txt logs/preflight.txt logs/dependencias.txt logs/plan.txt logs/plan_rc.txt; do
  { [ -f "$SESION/$f" ] && [ ! -L "$SESION/$f" ] && [ -r "$SESION/$f" ]; } \
    || { echo "ABORTO A-20: falta evidencia previa o no es legible: $f (secuencia incompleta)"; exit 1; }
done

# 9) las salidas de C6 no deben existir, ni como enlace
for f in json/resultado.json logs/run.txt logs/run_rc.txt; do
  if [ -e "$SESION/$f" ] || [ -L "$SESION/$f" ]; then
    echo "ABORTO A-10: ya existe $f (no se sobrescribe)"; exit 1
  fi
done

# 10) el sellado aún no ha corrido
if [ -e "$SESION/registro/control" ] || [ -L "$SESION/registro/control" ]; then
  echo "ABORTO A-19: registro/control ya existe (secuencia incompleta o repetida)"; exit 1
fi

# 11) candidata
{ [ -f "$PC02_CAND" ] && [ ! -L "$PC02_CAND" ]; } \
  || { echo "NOT_READY: la candidata no está disponible o es un enlace: $PC02_CAND"; exit 3; }
H_CAND="$(sha256sum "$PC02_CAND" | awk '{print $1}')"
[ "$H_CAND" = "a340b099630ebb5ba6884a698a934d2040b666e4dac1effb14cb545e6dd7b266" ] \
  || { echo "ABORTO A-01: la candidata no es la acreditada"; exit 1; }
grep -q '^PROBE_VERSION = "1.5.0-at01r4"$' "$PC02_CAND" \
  || { echo "ABORTO A-01: la candidata no declara la versión esperada"; exit 1; }

# 12) helper
command -v python >/dev/null 2>&1 || { echo "ABORTO A-19: no hay python para crear evidencia"; exit 3; }

cd "$SESION" || { echo "ABORTO: no se pudo entrar en la sesión"; exit 1; }
[ "$PWD" = "$SESION" ] || { echo "ABORTO: directorio de trabajo inesperado"; exit 1; }

# --- H-02: captura íntegra de PIPESTATUS en una sola operación ---
# Se preserva el estado de `errexit` (aquí está desactivado), se ejecuta el pipeline y se copia el
# arreglo COMPLETO de PIPESTATUS inmediatamente después, antes de cualquier otra orden. Copiar el
# arreglo en una asignación de arreglo no ejecuta ningún proceso externo y no altera PIPESTATUS;
# por eso ${pipeline_status[0]} y ${pipeline_status[1]} son los códigos REALES de la sonda y del
# helper. Consultar PIPESTATUS dos veces con asignaciones sucesivas sí los perdería (la primera
# asignación reemplaza el arreglo), y ése era el defecto corregido.
case "$-" in *e*) _tenia_errexit=1 ;; *) _tenia_errexit=0 ;; esac
set +e
python -B "$PC02_CAND" \
  --ejecutar-sonda-fase0 \
  --dir-privado "$SESION/privado" \
  --json-out "$SESION/json/resultado.json" \
  2>&1 | crear_exclusivo "$SESION/logs/run.txt"
pipeline_status=("${PIPESTATUS[@]}")
[ "$_tenia_errexit" -eq 1 ] && set -e
unset _tenia_errexit

rcsonda="${pipeline_status[0]:-}"
rchelper="${pipeline_status[1]:-}"
[ -n "$rcsonda" ] && [ -n "$rchelper" ] \
  || { echo "ABORTO A-24: no se pudieron capturar los dos códigos del pipeline"; exit 1; }
echo "rc_run=$rcsonda rc_helper=$rchelper"

# --- H-02 (PREP-05): los códigos deciden el resultado y el código de salida de C6 ---
case "$rcsonda$rchelper" in
  *[!0-9]*) echo "ABORTO A-24: códigos no numéricos: rc_run=[$rcsonda] rc_helper=[$rchelper]"; exit 1 ;;
esac

resultado_sonda="NO_PASS"
[ "$rcsonda" -eq 0 ] && resultado_sonda="PASS"
resultado_global="NO_PASS"
[ "$rcsonda" -eq 0 ] && [ "$rchelper" -eq 0 ] && resultado_global="PASS"

# Los dos códigos se registran SIEMPRE y SIN normalizar, junto a la interpretación derivada.
printf 'rc_run=%s\nrc_helper=%s\nresultado_sonda=%s\nresultado_global=%s\n' \
  "$rcsonda" "$rchelper" "$resultado_sonda" "$resultado_global" \
  | crear_exclusivo "$SESION/logs/run_rc.txt"
rc_escritura=$?
[ "$rc_escritura" -eq 0 ] \
  || { echo "ABORTO A-19: no se pudo escribir logs/run_rc.txt (rc=$rc_escritura); códigos originales: rc_run=$rcsonda rc_helper=$rchelper"; exit 1; }

echo "rc_run=$rcsonda rc_helper=$rchelper resultado_sonda=$resultado_sonda resultado_global=$resultado_global"

# El helper que escribe logs/run.txt falló: la evidencia puede estar incompleta.
if [ "$rchelper" -ne 0 ]; then
  echo "ABORTO A-19: el helper de escritura falló (rc_helper=$rchelper); logs/run.txt puede estar incompleto"
  echo "resultado_sonda=$resultado_sonda resultado_global=$resultado_global"
  exit 1
fi

# La sonda devolvió un código distinto de 0: C6 termina NO_PASS con ese MISMO código.
if [ "$rcsonda" -ne 0 ]; then
  echo "resultado_sonda=NO_PASS"
  echo "resultado_global=NO_PASS"
  echo "c6_salida=$rcsonda (código original de la sonda, sin normalizar)"
  exit "$rcsonda"
fi

echo "resultado_sonda=PASS"
echo "resultado_global=PASS"
echo "c6_salida=0"
exit 0
```

**Por qué la captura conserva los valores originales (`H-02`, explicación estática):**

| Hecho | Consecuencia |
| --- | --- |
| `set +e` antes del pipeline | un código distinto de 0 en la sonda o en el helper **no** termina el shell antes de la captura |
| `pipeline_status=("${PIPESTATUS[@]}")` es **la primera** orden tras el pipeline | `PIPESTATUS` describe todavía ese pipeline; la asignación de un arreglo no lanza procesos ni lo reescribe |
| las lecturas `${pipeline_status[0]}` y `${pipeline_status[1]}` vienen **después** | ya no dependen del `PIPESTATUS` vivo: los dos códigos están preservados en variables |
| dos asignaciones sucesivas a `PIPESTATUS` (patrón anterior) | **defecto**: la primera asignación ya reemplaza el arreglo y el segundo código se perdía (siempre 0) |
| `set -e` se restaura según `$-` | no se cambian las opciones del bloque más allá del pipeline |
| ambos códigos se escriben en `logs/run_rc.txt` | evidencia aunque uno de los dos falle |

**H-02 (PREP-05) — el resultado de la sonda decide la salida de C6:**

| Situación | `logs/run_rc.txt` | Etiquetas derivadas | Salida de C6 |
| --- | --- | --- | --- |
| sonda y helper en `0` | `rc_run=0`, `rc_helper=0` | `resultado_sonda=PASS`, `resultado_global=PASS` | **0** |
| sonda ≠ 0 (helper `0`) | códigos **originales**, sin normalizar | `resultado_sonda=NO_PASS`, `resultado_global=NO_PASS` | **`rc_run` original** (≠ 0) |
| helper ≠ 0 | códigos **originales** si se pudieron escribir | `NO_PASS` | 1 (A-19) |
| evidencia obligatoria no escribible | sin registro; los dos códigos van a `stderr` | — | 1 (A-19) |
| códigos no capturables o no numéricos | — | — | 1 (A-24) |

`resultado_sonda` y `resultado_global` son **etiquetas de interpretación derivadas**, no códigos. El
código de salida de C6 es el **de la sonda** cuando ésta falla —nunca se normaliza a `1`— y `0` sólo
si sonda y helper terminaron en `0`. Después de `exit "$rcsonda"` no hay ninguna sentencia, de modo
que **no existe ruta** por la que C6 termine en `0` con una sonda fallida.

**Aborta:** cualquier precondición fallida (sin crear ni corregir nada), `rc_helper≠0` (A-19),
evidencia obligatoria no escribible (A-19) o captura imposible/no numérica (A-24).
**No hace:** no usa `--dir-compartido`, no borra, no repite si falló, no emplea `|| true`, no
desactiva `pipefail`, **no declara PASS** cuando `rc_run≠0` ni cuando `rc_helper≠0`.

---

## C7 — Sellado de la evidencia (sólo lectura + registro) — **rediseñado (H-01, H-03 de PREP-04 y PREP-05)**

**Orden inequívoco** (cada paso verificado antes del siguiente):

| # | Paso | Si falla |
| --- | --- | --- |
| 0 | **barrera de entorno** Termux + no-root (§A.5) | A-22 / A-23 |
| 1 | validar sesión y los cuatro directorios (tipo, enlace, resolución) | A-15 / A-16 |
| 2 | comprobar que `registro/control/` **no** existe, incluido **enlace roto** | A-19 |
| 3 | crear `registro/control/` con `mkdir` (**exclusivo**, no sigue enlaces finales) | A-19 |
| 4 | confirmar que es un directorio real y que se resuelve donde debe | A-19 |
| 5 | **congelar** inventario inicial (ficheros regulares **y directorios**, con metadatos) | `FAIL_*` |
| 6 | pasada 1: hash de los ficheros congelados **y** registro de directorios | `FAIL_LECTURA` |
| 7 | pasada 2: lo mismo sobre **la misma** lista congelada | `FAIL_LECTURA` |
| 8 | comparar hashes entre pasadas **y** directorios entre pasadas | `FAIL_INESTABLE` / `FAIL_INESTABLE_DIRECTORIOS` |
| 9 | **inventario final** con las mismas reglas y comparación con el congelado (ficheros **y** directorios) | `FAIL_INVENTARIO*` |
| 10 | escribir `listado.txt` y, **lo más tarde posible**, el estado | — |

> **H-01.** En PREP-03 el script escribía en `registro/control/` sin que nadie hubiera creado el
> directorio. Ahora se crea con `mkdir` (que falla con `EEXIST` si el nombre existe, incluso como
> enlace roto) y se confirma antes de invocar nada.
>
> **Alcance real de estas garantías (no se afirma más de lo que se cumple):** `mkdir` es exclusivo
> respecto del **último** componente del nombre y no sigue un enlace final; `O_EXCL` hace lo propio
> para los ficheros. **Ninguno de los dos protege los componentes intermedios de la ruta**: si un
> componente previo fuese un enlace simbólico, el núcleo lo resolvería. Eso lo cubren las
> validaciones de sesión (paso 1, con `pwd -P` y `! -L` sobre `privado/ json/ logs/ registro/` y
> sobre la propia sesión), que se ejecutan **antes**; queda como ventana teórica únicamente la
> sustitución de un componente entre la comprobación y el `mkdir`, no cubierta y declarada como
> limitación de concurrencia.

```sh
set -euo pipefail
umask 077
export LC_ALL=C

barrera_entorno() {
  # 1) Termux: PREFIX no vacío, absoluto, con la disposición documentada y coherente con HOME.
  [ -n "${PREFIX:-}" ] || { echo "ABORTO A-22: PREFIX ausente: el entorno no es Termux"; exit 1; }
  case "$PREFIX" in
    /*/com.termux/files/usr) : ;;
    *) echo "ABORTO A-22: PREFIX no tiene la forma de Termux (*/com.termux/files/usr): $PREFIX"; exit 1 ;;
  esac
  { [ -d "$PREFIX" ] && [ ! -L "$PREFIX" ]; } || { echo "ABORTO A-22: PREFIX no es un directorio real"; exit 1; }
  [ -d "$PREFIX/bin" ] || { echo "ABORTO A-22: no existe PREFIX/bin"; exit 1; }
  [ -n "${HOME:-}" ] || { echo "ABORTO A-22: HOME ausente"; exit 1; }
  [ "$HOME" = "$(dirname "$PREFIX")/home" ] \
    || { echo "ABORTO A-22: HOME no corresponde a la raiz de Termux derivada de PREFIX"; exit 1; }
  # 2) Usuario no-root: UID efectivo determinable y distinto de 0.
  uid_actual="$(id -u 2>/dev/null)" || { echo "ABORTO A-23: no se pudo determinar el UID"; exit 1; }
  case "$uid_actual" in
    ''|*[!0-9]*) echo "ABORTO A-23: UID no numerico: [$uid_actual]"; exit 1 ;;
  esac
  [ "$uid_actual" != "0" ] || { echo "ABORTO A-23: ejecucion como root prohibida"; exit 1; }
  BARRERA_PREFIX="$PREFIX"
  BARRERA_UID="$uid_actual"
  echo "barrera=OK prefix=$BARRERA_PREFIX uid=$BARRERA_UID"
}

barrera_entorno

# --- prólogo común (ver §A.3) ---
CONF="${PC02_CONF:-$HOME/.pc02_rutas.env}"
{ [ -f "$CONF" ] && [ ! -L "$CONF" ]; } || { echo "NOT_READY: falta el fichero de rutas $CONF (ver C0-PREP)"; exit 3; }
set -a
. "$CONF"
set +a
[ -n "${PC02_CAND:-}" ] || { echo "NOT_READY: PC02_CAND vacío en $CONF"; exit 3; }
[ -n "${PC02_BASE:-}" ] || { echo "NOT_READY: PC02_BASE vacío en $CONF"; exit 3; }
if [ -n "${PC02_SESION:-}" ]; then
  SESION="$PC02_SESION"
else
  set -- "$PC02_BASE"/fase0_pc02_*
  [ "$#" -eq 1 ] && [ -d "$1" ] && [ ! -L "$1" ] || { echo "ABORTO A-15: no hay una única sesión bajo $PC02_BASE"; exit 1; }
  SESION="$1"
fi
[ -d "$SESION" ] && [ ! -L "$SESION" ] || { echo "ABORTO A-15: sesión inexistente o es enlace: $SESION"; exit 1; }

cd "$SESION" || { echo "ABORTO: no se pudo entrar en la sesión"; exit 1; }
[ "$PWD" = "$SESION" ] || { echo "ABORTO: directorio de trabajo inesperado"; exit 1; }

# 1) sesión y cuatro directorios
[ "$(cd "$SESION" && pwd -P)" = "$SESION" ] || { echo "ABORTO A-15: la sesión atraviesa enlaces"; exit 1; }
for d in privado json logs registro; do
  { [ -d "$SESION/$d" ] && [ ! -L "$SESION/$d" ]; } \
    || { echo "ABORTO A-16: $d no es un directorio real"; exit 1; }
  [ "$(cd "$SESION/$d" && pwd -P)" = "$SESION/$d" ] \
    || { echo "ABORTO A-16: $d se resuelve fuera de la sesión"; exit 1; }
done

# 2) el control no puede existir (ni como enlace roto)
if [ -e registro/control ] || [ -L registro/control ]; then
  echo "ABORTO A-19: registro/control ya existe; el sellado no se repite ni se sobrescribe"
  exit 1
fi

# 3) creación EXCLUSIVA del directorio de control (mkdir falla si el nombre existe)
mkdir -m 700 registro/control || { echo "ABORTO A-19: no se pudo crear registro/control"; exit 1; }

# 4) confirmación: directorio real y resuelto donde debe
{ [ -d registro/control ] && [ ! -L registro/control ]; } \
  || { echo "ABORTO A-19: registro/control no quedó como directorio real"; exit 1; }
[ "$(cd registro/control && pwd -P)" = "$SESION/registro/control" ] \
  || { echo "ABORTO A-19: registro/control se resuelve fuera de la sesión"; exit 1; }

# 5-10) inventario congelado (ficheros y directorios), dos pasadas, inventario final y estado
rc=0
python -B - <<'PY' || rc=$?
import difflib, hashlib, os, stat, sys

SESION = os.getcwd()
EVID = ("privado", "json", "logs", "registro")
CONTROL = "registro/control"
RAIZ_ESPERADA = sorted(EVID)
FLAGS = os.O_WRONLY | os.O_CREAT | os.O_EXCL
FLAGS |= getattr(os, "O_NOFOLLOW", 0) | getattr(os, "O_CLOEXEC", 0)


def escribir(ruta, texto):
    """Creación exclusiva: falla si el nombre existe (aunque sea un enlace roto)."""
    fd = os.open(ruta, FLAGS, 0o600)
    try:
        datos = texto.encode("utf-8")
        mv = memoryview(datos)
        off = 0
        while off < len(mv):
            off += os.write(fd, mv[off:])
        os.fsync(fd)
    finally:
        os.close(fd)


def estado(nombre, detalle, extra=""):
    """Se escribe lo mas tarde posible: es la conclusion del sellado."""
    escribir(f"{CONTROL}/sellado_estado.txt", f"sellado={nombre}\ndetalle={detalle}\n{extra}")
    print(f"sellado={nombre}")
    print(f"detalle={detalle}")


def abortar(nombre, detalle, archivo=None, contenido=None):
    if archivo and contenido is not None:
        escribir(f"{CONTROL}/{archivo}", contenido)
    estado(nombre, detalle)
    sys.exit(1)


def fallo_walk(exc):
    """os.walk silencia errores por defecto: aqui se convierten en fallo explicito."""
    abortar("FAIL_ENUMERACION", "no se pudo enumerar una parte del arbol",
            "errores.txt", f"enumeracion_fallida: {exc!r}\n")


def lstat(ruta):
    """Un fallo de inspeccion es un FAIL explicito, nunca 'no hay nada'."""
    try:
        return os.lstat(ruta)
    except OSError as exc:
        abortar("FAIL_LSTAT", f"no se pudo inspeccionar {ruta}",
                "errores.txt", f"lstat_fallido: {ruta}: {exc!r}\n")


def linea_fichero(t):
    p, s, m, k = t
    return f"file\t{s}\t{m}\t{oct(k)}\t{p}"


def linea_directorio(t):
    # El tamano NO se registra para directorios: st_size de un directorio depende del sistema de
    # archivos (multiplos de bloque en ext4, valores arbitrarios en f2fs/FUSE) y no identifica su
    # contenido. Se registran modo y mtime_ns, y la identidad la da la ruta relativa.
    p, m, k = t
    return f"dir\t-\t{m}\t{oct(k)}\t{p}"


def manifiesto(ficheros, dirs):
    """Orden determinista por ruta relativa; el tipo va como primer campo."""
    pares = [(t[0], linea_fichero(t)) for t in ficheros]
    pares += [(t[0], linea_directorio(t)) for t in dirs]
    pares.sort(key=lambda par: par[0])
    return "".join(linea + "\n" for _, linea in pares)


def recorrer():
    """Un unico recorrido con las mismas reglas para ficheros y directorios.

    No sigue enlaces simbolicos ni desciende por ellos; registro/control queda excluido.
    Devuelve listas ordenadas por ruta relativa:
      ficheros [(ruta, size, mtime_ns, mode)], dirs [(ruta, mtime_ns, mode)],
      enlaces [ruta], otros [ruta]
    """
    ficheros, dirs, enlaces, otros = [], [], [], []
    for base in EVID:
        st = lstat(base)
        if stat.S_ISLNK(st.st_mode):
            enlaces.append(base)
            continue
        if not stat.S_ISDIR(st.st_mode):
            otros.append(base)
            continue
        dirs.append((base, int(st.st_mtime_ns), stat.S_IMODE(st.st_mode)))
        for raiz, subdirs, nombres in os.walk(base, followlinks=False, onerror=fallo_walk):
            for nombre in sorted(subdirs):
                p = os.path.join(raiz, nombre)
                if p == CONTROL:
                    continue
                if os.path.islink(p):
                    enlaces.append(p)
                    continue
                st = lstat(p)
                if stat.S_ISDIR(st.st_mode):
                    dirs.append((p, int(st.st_mtime_ns), stat.S_IMODE(st.st_mode)))
                else:
                    otros.append(p)
            subdirs[:] = [
                d for d in sorted(subdirs)
                if os.path.join(raiz, d) != CONTROL
                and not os.path.islink(os.path.join(raiz, d))
            ]
            for nombre in sorted(nombres):
                p = os.path.join(raiz, nombre)
                if p == CONTROL or p.startswith(CONTROL + os.sep):
                    continue
                if os.path.islink(p):
                    enlaces.append(p)
                    continue
                st = lstat(p)
                if stat.S_ISREG(st.st_mode):
                    ficheros.append((p, st.st_size, int(st.st_mtime_ns), stat.S_IMODE(st.st_mode)))
                else:
                    otros.append(p)
    ficheros.sort(key=lambda t: t[0])
    dirs.sort(key=lambda t: t[0])
    return ficheros, dirs, sorted(enlaces), sorted(otros)


# 1) la raiz de la sesion solo admite los cuatro directorios previstos
try:
    entradas = sorted(os.listdir(SESION))
except OSError as exc:
    abortar("FAIL_LISTADO_RAIZ", "no se pudo listar la raiz de la sesion",
            "errores.txt", f"listado_raiz_fallido: {exc!r}\n")
if entradas != RAIZ_ESPERADA:
    abortar("FAIL_ENTRADAS_INESPERADAS", "la raiz de la sesion contiene entradas no previstas",
            "raiz_inesperada.txt", "\n".join(entradas) + "\n")

# 2) inventario inicial congelado: ficheros regulares Y directorios (incluidos los vacios)
f1, d1, enl1, otr1 = recorrer()
if enl1:
    abortar("FAIL_ENLACE", "hay enlaces simbolicos dentro de la evidencia",
            "errores.txt", "enlaces_simbolicos:\n" + "\n".join(enl1) + "\n")
if otr1:
    abortar("FAIL_TIPO", "hay entradas que no son ficheros regulares ni directorios",
            "errores.txt", "tipos_no_regulares:\n" + "\n".join(otr1) + "\n")
if not f1:
    abortar("FAIL_VACIO", "el universo de sellado no contiene ficheros regulares")

rutas = [t[0] for t in f1]
escribir(f"{CONTROL}/sellado_lista.txt", "\n".join(rutas) + "\n")
escribir(f"{CONTROL}/sellado_metadatos.txt", manifiesto(f1, d1))


# 3) dos pasadas sobre la lista congelada; los directorios se registran en AMBAS
def hashear(lista):
    salida = []
    for p in lista:
        try:
            with open(p, "rb") as fh:
                h = hashlib.sha256(fh.read()).hexdigest()
        except OSError as exc:
            abortar("FAIL_LECTURA", f"no se pudo leer {p}",
                    "errores.txt", f"lectura_fallida: {p}: {exc!r}\n")
        salida.append(f"{h}  {p}")
    return "\n".join(salida) + ("\n" if salida else "")


def pasada(n):
    h = hashear(rutas)
    escribir(f"{CONTROL}/hashes_{n}.txt", h)
    fc, dc, enlc, otc = recorrer()
    if enlc or otc:
        abortar("FAIL_INVENTARIO_ENLACE",
                "aparecieron enlaces o tipos no previstos durante el sellado",
                "errores.txt",
                "enlaces:\n" + "\n".join(enlc) + "\ntipos:\n" + "\n".join(otc) + "\n")
    d = manifiesto([], dc)
    escribir(f"{CONTROL}/directorios_{n}.txt", d)
    return h, d


h1, dl1 = pasada(1)
h2, dl2 = pasada(2)

if h1 != h2:
    diff = "".join(difflib.unified_diff(h1.splitlines(True), h2.splitlines(True),
                                        "hashes_1.txt", "hashes_2.txt"))
    abortar("FAIL_INESTABLE", "los hashes difieren entre dos pasadas consecutivas",
            "hashes.diff", diff)

if dl1 != dl2:
    diff = "".join(difflib.unified_diff(dl1.splitlines(True), dl2.splitlines(True),
                                        "directorios_1.txt", "directorios_2.txt"))
    abortar("FAIL_INESTABLE_DIRECTORIOS",
            "el conjunto de directorios cambio entre las dos pasadas",
            "directorios.diff", diff)

# 4) inventario FINAL: mismo recorrido y mismas reglas, al final de todo
f2, d2, enl2, otr2 = recorrer()
if enl2 or otr2:
    abortar("FAIL_INVENTARIO_ENLACE",
            "aparecieron enlaces o tipos no previstos al final del sellado",
            "errores.txt",
            "enlaces:\n" + "\n".join(enl2) + "\ntipos:\n" + "\n".join(otr2) + "\n")

escribir(f"{CONTROL}/inventario_final.txt", manifiesto(f2, d2))

mf1 = {t[0]: t[1:] for t in f1}
mf2 = {t[0]: t[1:] for t in f2}
md1 = {t[0]: t[1:] for t in d1}
md2 = {t[0]: t[1:] for t in d2}


def diferencias(antes, despues):
    nuevos = sorted(set(despues) - set(antes))
    faltan = sorted(set(antes) - set(despues))
    cambian = sorted(p for p in set(antes) & set(despues) if antes[p] != despues[p])
    return nuevos, faltan, cambian


nf, ff, cf = diferencias(mf1, mf2)
nd, fd, cd = diferencias(md1, md2)

if nf or ff or cf or nd or fd or cd:
    detalle = (["ficheros_nuevos:"] + nf
               + ["ficheros_eliminados_o_renombrados:"] + ff
               + ["ficheros_metadatos_cambiados:"] + cf
               + ["directorios_nuevos:"] + nd
               + ["directorios_eliminados_o_renombrados:"] + fd
               + ["directorios_metadatos_cambiados:"] + cd)
    abortar("FAIL_INVENTARIO", "el inventario final difiere del inventario congelado",
            "discrepancias.txt", "\n".join(detalle) + "\n")

# 5) listado tipado de metadatos y, por ultimo, el estado
lineas = [linea_fichero(t) for t in f1] + [linea_directorio(t) for t in d1]
lineas.sort(key=lambda linea: linea.rsplit("\t", 1)[-1])
escribir(f"{CONTROL}/listado.txt", "".join(linea + "\n" for linea in lineas))

estado("OK", "dos pasadas identicas (hashes y directorios) e inventario final identico al congelado",
       f"ficheros={len(rutas)}\ndirectorios={len(d1)}\ncontrol_excluido={CONTROL}\n"
       "metadatos_directorio=mtime_ns,mode\n"
       "metadatos_directorio_size=no_registrado\n"
       "snapshot_atomico=false\nexclusividad_frente_a_terceros=false\n")
print(f"ficheros={len(rutas)} directorios={len(d1)}")
PY

echo "--- estado del sellado ---"
if [ -f registro/control/sellado_estado.txt ] && [ ! -L registro/control/sellado_estado.txt ]; then
  cat registro/control/sellado_estado.txt
fi
[ "$rc" -eq 0 ] || { echo "ABORTO A-18: sellado NO satisfactorio (rc=$rc); la evidencia se conserva"; exit 1; }
echo "sellado=OK"
```

**Universo sellado y exclusiones (definición única):**

| Conjunto | Contenido | Motivo |
| --- | --- | --- |
| **Universo** | **ficheros regulares y directorios** (también los **vacíos**) bajo `privado/`, `json/`, `logs/` y `registro/`, **excepto** `registro/control/**` | es la evidencia de la sesión |
| **Raíces registradas** | los propios `privado/`, `json/`, `logs/` y `registro/` se registran como directorios | una sustitución de cualquiera de ellos es una modificación observable |
| **No registrado** | la raíz de la sesión (cubierta por el listado de la raíz, paso 1 del script) | no forma parte del universo de evidencia |
| **Excluido** | `registro/control/**`: `sellado_lista.txt`, `sellado_metadatos.txt`, `hashes_1.txt`, `hashes_2.txt`, `hashes.diff`, `directorios_1.txt`, `directorios_2.txt`, `directorios.diff`, `inventario_final.txt`, `discrepancias.txt`, `listado.txt`, `errores.txt`, `raiz_inesperada.txt`, `sellado_estado.txt` | es el **aparato de sellado**: inventariarlo crearía autorreferencia; se conserva para auditoría |
| **Rechazado (falla)** | enlaces simbólicos (incluidos los **rotos**) y cualquier tipo no regular ni directorio | no se siguen enlaces; su presencia es `FAIL_*` |

**Formato del inventario (tipo explícito, orden determinista):**

| Fichero | Líneas |
| --- | --- |
| `sellado_metadatos.txt` (congelado) | `file<TAB><size><TAB><mtime_ns><TAB><modo octal><TAB><ruta>` y `dir<TAB>-<TAB><mtime_ns><TAB><modo octal><TAB><ruta>` |
| `directorios_1.txt` / `directorios_2.txt` | sólo líneas `dir …`, mismas columnas |
| `inventario_final.txt` | mismas líneas `file`/`dir` que el congelado |
| `listado.txt` | las mismas líneas tipadas del inventario congelado, ordenadas por ruta |

El campo de tamaño es `-` para los directorios: **no se registra `st_size`** porque depende del
sistema de archivos (múltiplos de bloque en ext4, valores arbitrarios en f2fs/FUSE) y no identifica
el contenido de un directorio.

**Metadatos registrados y por qué (H-03 de PREP-05):**

| Campo | Ficheros | Directorios | Justificación |
| --- | --- | --- | --- |
| tipo (`file`/`dir`) | sí | sí | distingue tipos sin ambigüedad y permite comparar por tipo |
| ruta relativa | sí | sí | identidad estable y orden determinista |
| `size` | sí | **no** (`-`) | en ficheros es contenido; en directorios depende del FS y no lo identifica |
| `mtime_ns` | sí | sí | en un directorio cambia cuando se crea, borra o renombra una entrada |
| `mode` (permisos) | sí | sí | un cambio de permisos es una modificación observable |
| inodo/dispositivo | no | no | no es portátil entre montajes ni copias; no aporta a la comparación |

**H-03 — detección de cambios tras congelar el inventario (ficheros y directorios):**

| Comprobación | Implementación | Estado si difiere |
| --- | --- | --- |
| **ficheros nuevos** | `set(final) - set(congelado)` sobre rutas relativas | `FAIL_INVENTARIO` |
| **directorios nuevos**, también vacíos | idem sobre el conjunto de directorios | `FAIL_INVENTARIO` |
| **eliminados o renombrados** (ambos tipos) | diferencia inversa; un renombrado aparece como eliminado + nuevo | `FAIL_INVENTARIO` |
| **metadatos cambiados** | `(size, mtime_ns, mode)` en ficheros y `(mtime_ns, mode)` en directorios | `FAIL_INVENTARIO` |
| **cambios de tipo** | mapas separados por tipo: un `file` que pasa a `dir` aparece como eliminado + nuevo | `FAIL_INVENTARIO` |
| **entre las dos pasadas** | `hashes_1` vs `hashes_2` y `directorios_1` vs `directorios_2` | `FAIL_INESTABLE` / `FAIL_INESTABLE_DIRECTORIOS` |
| **enlaces nuevos**, incluidos rotos | `os.path.islink` en cada entrada, también en subdirectorios | `FAIL_INVENTARIO_ENLACE` |
| **error de enumeración o inspección** | `onerror` de `os.walk` y `os.lstat` envuelto | `FAIL_ENUMERACION` / `FAIL_LSTAT` (nunca ausencia silenciosa) |

El inventario final se calcula **después** de la segunda pasada y **antes** de escribir
`listado.txt`/`sellado_estado.txt`, es decir, lo más tarde posible. Si hay discrepancia se escribe
`control/discrepancias.txt` con el detalle por tipo y **no se borra ni se corrige nada**.

**Códigos de fallo de C7:** `FAIL_ENTRADAS_INESPERADAS`, `FAIL_LISTADO_RAIZ`, `FAIL_ENUMERACION`,
`FAIL_ENLACE`, `FAIL_TIPO`, `FAIL_VACIO`, `FAIL_LECTURA`, `FAIL_LSTAT`, `FAIL_INESTABLE`,
`FAIL_INESTABLE_DIRECTORIOS`, `FAIL_INVENTARIO`, `FAIL_INVENTARIO_ENLACE`.

**Limitaciones de concurrencia (declaradas, no simuladas):**

1. Dos recorridos y dos pasadas **no** son un *snapshot* atómico: no existe bloqueo ni congelación
   del sistema de archivos.
2. No se garantiza **exclusividad** frente a otros procesos ni inmunidad a modificaciones
   concurrentes; un cambio posterior a la última comprobación no es detectable dentro de este bloque.
3. `sellado=OK` significa «pasadas idénticas **y** inventario final idéntico al congelado», **no**
   «nada cambió nunca».
4. El inventario de directorios detecta cambios **observables en sus metadatos** (`mtime_ns`, `mode`)
   y en su existencia; no identifica el contenido de un directorio por sí mismo ni sustituye al hash
   de los ficheros, que se calcula aparte.
5. No se usan bloqueos, `chattr`, cambios de permisos, limpieza ni mecanismos destructivos para
   simular exclusividad.
6. `sellado_estado.txt` incluye `snapshot_atomico=false` y `exclusividad_frente_a_terceros=false`
   para que la conclusión viaje con el propio artefacto.

**Salida esperada:** `sellado=OK` con `ficheros=<n> directorios=<m>` y `registro/control/sellado_estado.txt`.
**Aborta (código 1):** entorno no-Termux o root (barrera), sesión o directorios inválidos, control
preexistente, fallo de `mkdir`, entradas inesperadas, fallo de enumeración o de `lstat`, enlaces o
tipos no admitidos, universo sin ficheros regulares, fallo de lectura, hashes o directorios inestables
entre pasadas, o inventario final distinto del congelado.
**No hace:** no modifica la evidencia, no reejecuta el sellado en la misma sesión, no toca la sonda.

---

## C8 — Ejecución en almacenamiento compartido (opcional) — **NO EJECUTAR**

```sh
set -uo pipefail
umask 077
export LC_ALL=C

barrera_entorno() {
  # 1) Termux: PREFIX no vacío, absoluto, con la disposición documentada y coherente con HOME.
  [ -n "${PREFIX:-}" ] || { echo "ABORTO A-22: PREFIX ausente: el entorno no es Termux"; exit 1; }
  case "$PREFIX" in
    /*/com.termux/files/usr) : ;;
    *) echo "ABORTO A-22: PREFIX no tiene la forma de Termux (*/com.termux/files/usr): $PREFIX"; exit 1 ;;
  esac
  { [ -d "$PREFIX" ] && [ ! -L "$PREFIX" ]; } || { echo "ABORTO A-22: PREFIX no es un directorio real"; exit 1; }
  [ -d "$PREFIX/bin" ] || { echo "ABORTO A-22: no existe PREFIX/bin"; exit 1; }
  [ -n "${HOME:-}" ] || { echo "ABORTO A-22: HOME ausente"; exit 1; }
  [ "$HOME" = "$(dirname "$PREFIX")/home" ] \
    || { echo "ABORTO A-22: HOME no corresponde a la raiz de Termux derivada de PREFIX"; exit 1; }
  # 2) Usuario no-root: UID efectivo determinable y distinto de 0.
  uid_actual="$(id -u 2>/dev/null)" || { echo "ABORTO A-23: no se pudo determinar el UID"; exit 1; }
  case "$uid_actual" in
    ''|*[!0-9]*) echo "ABORTO A-23: UID no numerico: [$uid_actual]"; exit 1 ;;
  esac
  [ "$uid_actual" != "0" ] || { echo "ABORTO A-23: ejecucion como root prohibida"; exit 1; }
  BARRERA_PREFIX="$PREFIX"
  BARRERA_UID="$uid_actual"
  echo "barrera=OK prefix=$BARRERA_PREFIX uid=$BARRERA_UID"
}

barrera_entorno

crear_exclusivo() {
  python -B -c '
import os, sys
ruta = sys.argv[1]
flags = os.O_WRONLY | os.O_CREAT | os.O_EXCL
flags |= getattr(os, "O_NOFOLLOW", 0) | getattr(os, "O_CLOEXEC", 0)
fd = os.open(ruta, flags, 0o600)
try:
    datos = sys.stdin.buffer.read()
    mv = memoryview(datos)
    off = 0
    while off < len(mv):
        off += os.write(fd, mv[off:])
    os.fsync(fd)
finally:
    os.close(fd)
' "$1"
}

CONF="${PC02_CONF:-$HOME/.pc02_rutas.env}"
{ [ -f "$CONF" ] && [ ! -L "$CONF" ]; } || { echo "NOT_READY: falta $CONF"; exit 3; }
set -a
. "$CONF"
set +a
[ -n "${PC02_CAND:-}" ] || { echo "NOT_READY: PC02_CAND vacío"; exit 3; }
BASE_C="/storage/emulated/0"
{ [ -d "$BASE_C" ] && [ ! -L "$BASE_C" ]; } || { echo "ABORTO A-15: sin acceso al almacenamiento compartido"; exit 1; }
TS2="$(date -u +%Y%m%dT%H%M%SZ)"
SESION2="$BASE_C/fase0_pc02_${TS2}"
{ [ -e "$SESION2" ] || [ -L "$SESION2" ]; } && { echo "ABORTO A-05: ya existe $SESION2"; exit 1; }

mkdir -m 700 "$SESION2"
mkdir -m 700 "$SESION2/compartido" "$SESION2/json" "$SESION2/logs" "$SESION2/registro"
cd "$SESION2" || { echo "ABORTO: no se pudo entrar en la sesión compartida"; exit 1; }
[ "$PWD" = "$SESION2" ] || { echo "ABORTO: directorio de trabajo inesperado"; exit 1; }
[ -z "$(ls -A compartido)" ] || { echo "ABORTO A-06: compartido/ no está vacío"; exit 1; }
[ -z "$(ls -A json)" ] || { echo "ABORTO A-06: json/ no está vacío"; exit 1; }

# NO EJECUTAR sin autorización explícita:
# python -B "$PC02_CAND" --ejecutar-sonda-fase0 \
#   --dir-compartido "$SESION2/compartido" \
#   --json-out "$SESION2/json/resultado.json" 2>&1 | crear_exclusivo "$SESION2/logs/run.txt"
# printf 'rc_run=%s\nrc_helper=%s\n' "${PIPESTATUS[0]}" "${PIPESTATUS[1]}" \
#   | crear_exclusivo "$SESION2/logs/run_rc.txt"
# Después: sellar con C7 usando PC02_SESION="$SESION2" y PC02_BASE=/storage/emulated/0.
```

**Salida esperada (si se autoriza):** resultados del bloque compartido, independientes del privado.
**Si el destino no acredita identidad o `fsync` falla:** `UNKNOWN`/`FAIL` de ese bloque, sin afectar
a la sesión privada; se conserva todo.

---

## C9 — Instalación de dependencias (NO INCLUIDA, NO AUTORIZADA)

No se proponen comandos de instalación. Si C4 mostrara que falta `numpy`, `libsndfile`, `cffi` o
`soundfile`, la decisión y los comandos requieren autorización explícita de Cris, registro de
versiones antes y después, y una sesión separada, ajena a la evidencia de PC-02.

---

## B. Contrato de invocación de la candidata (C-04 de PREP-02, vigente)

| Modo | Cómo se produce | Qué ejecuta | Efectos | Estado |
| --- | --- | --- | --- | --- |
| **Importación del módulo** | `import sonda_pc02_…` desde otro programa | cuerpo del módulo | ninguno en disco; **no** se usa | prohibida |
| **Interfaz CLI** | `python -B "$PC02_CAND" [args]` | `main(argv)` | depende de los argumentos | — |
| **Modo planificación** | CLI **sin** `--ejecutar-sonda-fase0` | entra en `main()`, imprime `build_plan_description()`, `return 0` | **stdout**; sin imports de audio, sin disco | C5; **no ejecutado** |
| **Ejecución real PC-02** | CLI con `--ejecutar-sonda-fase0` y `--dir-*` | imports, fixtures, B1/B2, JSON | escritura en el destino | C6; **prohibida** |

### B.1. Acreditación estática del modo planificación (`1.5.0-at01r4`)

| Hecho verificado en el código | Consecuencia |
| --- | --- |
| `main()` hace `parse_args()` y evalúa `if not args.ejecutar_sonda_fase0:` → `print(...)`; `return 0` | el plan **entra en `main()`** y termina en su primera rama |
| `import numpy` / `import soundfile` están **después** de esa rama | el plan no importa dependencias de audio |
| `build_plan_description()` sólo construye un diccionario con constantes y `_platform_metadata()` | sin escritura en disco |
| no hay `os.open`/`os.mkdir` en esa ruta | sin efectos sobre el destino |

**Conclusión:** el modo planificación es apto para C5 mientras la candidata sea exactamente la
acreditada por `sha256` **y** blob (C0/C2), y C5 comprueba después que `privado/` y `json/` siguen
vacíos. Si algo de eso falla, C5 queda **PENDIENTE** (`NOT_RUN`).

### B.2. `set -euo pipefail` y C6/C8

C6 y C8 usan `set -uo pipefail` (sin `-e`) porque necesitan **capturar** el código de salida de la
sonda; todas las precondiciones se comprueban con `exit` explícito antes de invocarla.

**Captura de códigos (H-02 de PREP-04):** tras el pipeline se copia el arreglo completo en una sola
orden —`pipeline_status=("${PIPESTATUS[@]}")`— y sólo después se leen `[0]` y `[1]`. Dos asignaciones
sucesivas sobre `PIPESTATUS` perderían el segundo código, porque la primera ya reemplaza el arreglo.
El estado de `errexit` se guarda con `case "$-"` y se restaura después del pipeline.

**Propagación del resultado (H-02 de PREP-05):** los códigos se escriben en `logs/run_rc.txt` **sin
normalizar**, junto a dos etiquetas derivadas (`resultado_sonda`, `resultado_global`). Si `rc_run` ≠ 0,
C6 termina con `exit "$rcsonda"` —el código **original** de la sonda, no un `1` normalizado— y no queda
ninguna sentencia ejecutable después. `1` se reserva para los abortos técnicos (A-19/A-24) y `3` para
`NOT_READY`. `|| true` y la desactivación de `pipefail` están prohibidos en este bloque.

---

## D. Comprobaciones de seguridad aplicadas a todos los bloques

| Comprobación | Dónde |
| --- | --- |
| **barrera de entorno obligatoria** (Termux + no-root) en **todos** los bloques | C0-PREP, C0–C8 |
| `set -euo pipefail` | C0-PREP, C0–C5, C7 (C6/C8: `set -uno pipefail`, §B.2) |
| `cd` + verificación de `$PWD` | C1–C8 |
| rutas exclusivamente del fichero del usuario | C0–C8 |
| creación exclusiva (`O_CREAT\|O_EXCL\|O_NOFOLLOW`) | **todas** las evidencias (§A.6) |
| comprobación informativa `[ -e ] \|\| [ -L ]` antes de crear | C0-PREP, C2–C8 |
| aborto si la sesión o el control existen | C1, C6, C7, C8 |
| aborto si el destino no está vacío | C1, C5 (post), C6, C8 |
| aborto si falta un directorio requerido (no se crea) | C6 |
| aborto si hay enlaces en la evidencia o en la sesión | C6, C7 |
| propagación del código de la sonda en C6 (`exit "$rcsonda"`, sin normalizar) | C6 |
| `umask 077` | todos |
| `python -B` (sin `__pycache__`) | C0-PREP, C0, C1, C3, C4, C5, C6, C7, C8 |
| importación del módulo de la candidata: **ninguna** | todos |
| invocación de `main()`: **sólo** C5 (plan) y C6 (prohibida aquí) | C5, C6 |
| `rm`, `mv`, `truncate`, `tee`, `cat >`, `cp` sobre evidencia: **ninguno** | todos |
| instalación o actualización: **ninguna** | todos |

---

## E. Verificación realizada sobre los comandos

- Los **13** bloques `sh` pasan `bash -n` (comprobación **sintáctica**) en el contenedor de
  preparación; los scripts Python embebidos (helpers `crear_exclusivo` e `ids_de`, diagnóstico de C4,
  barrera y sellado de C7) compilan con `compile()`, sin ejecutarse.
- Los **11** bloques que definen y llaman a `barrera_entorno` se han contado uno a uno (§A.5 + los
  diez bloques del protocolo).
- Revisión estática específica de PREP-05: C6 no tiene sentencias ejecutables después de
  `exit "$rcsonda"`; el inventario de C7 escribe `directorios_1.txt` y `directorios_2.txt` en pasadas
  distintas y compara ambas; no hay `|| true` en ningún bloque.
- Esa comprobación **no** es prueba de ejecución ni de comportamiento: no se ejecutó ningún bloque,
  no se ejecutó la sonda y no se probó nada en Android.
