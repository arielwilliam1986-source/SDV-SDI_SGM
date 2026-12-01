# PC-02-ANDROID-PREP-01 — Comandos de Termux propuestos (revisión PC-02-ANDROID-PREP-03)

> **Aviso obligatorio.** Estos comandos son **propuestas**. **No han sido ejecutados ni probados en
> Android, ni en Termux, ni en el Poco X6 Pro.** Su corrección se ha razonado sobre POSIX, sobre el
> código de la candidata y sobre la semántica documentada de `O_CREAT|O_EXCL`; sólo se validó su
> **sintaxis** (`bash -n`) y la **compilación** de los scripts Python embebidos (§E). Ningún bloque de
> este documento se ejecutó en las misiones PREP-01, PREP-02 ni PREP-03.

**Correcciones de esta revisión (auditoría de Cris sobre PREP-02):**

| Hallazgo | Corrección aplicada |
| --- | --- |
| **C-01** el sellado C7 podía comparar universos distintos y referenciar `hashes.diff` antes de existir | C7 se reescribe: **lista congelada** del universo antes de las pasadas, **artefactos de control en `registro/control/`** (fuera del universo por construcción), dos pasadas sobre **las mismas rutas** en orden determinista, comparación byte a byte, estado `OK` sólo si son idénticas, errores nunca ocultos |
| **C-02** `[ ! -e ]` no detecta enlaces simbólicos rotos | todos los ficheros se crean con `O_CREAT\|O_EXCL\|O_NOFOLLOW` mediante el helper `crear_exclusivo`; la comprobación previa pasa a ser **informativa**; se documenta qué garantiza `O_EXCL` y qué **no** es atómico |
| **C-03** precondiciones de C6 incompletas | C6 verifica base permitida, sesión **hija directa** con prefijo `fase0_pc02_`, los cuatro directorios (tipo, enlace, resolución física), destinos vacíos, **evidencia previa presente y legible** y **ausencia** de sus propias salidas y de `registro/control` |
| **C-04** C0 declaraba verificar el blob Git pero sólo comparaba SHA-256 | C0 calcula y **compara** `sha256` **y** `git_blob` de la candidata (`e62f5530…0c51`) y, si está configurada, de la fuente congelada (`428f43e6…5081f` / `6a07dbdc…8618`); si no puede calcularse, **aborta** |
| **C-05** nombres de evidencia con y sin sufijo temporal | tabla canónica única (§A.4): nombres **fijos**, sin sufijos; la unicidad la aporta la raíz de sesión `fase0_pc02_<UTC>` |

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

Los códigos de la **sonda** son distintos y se documentan en C6 (`0/1/2`).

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
| `logs/run_rc.txt` | C6 | matriz §5 | `rc_run=<n>`, `rc_helper=<n>` |
| `json/resultado.json` | sonda (C6) | matriz §1–§2, C7 | informe de resultados |
| `privado/pc02_run_<UTC>_<pid>/sintetico_pc02.wav` | sonda | C7 | fixture WAV float32 |
| `privado/pc02_run_<UTC>_<pid>/sintetico_pc02.flac` | sonda | C7 | fixture FLAC PCM_16 |
| `registro/control/sellado_lista.txt` | C7 | auditoría | universo congelado del sellado |
| `registro/control/listado.txt` | C7 | auditoría | tamaño/inodo/modo por fichero |
| `registro/control/hashes_1.txt` | C7 | auditoría | manifiesto, pasada 1 |
| `registro/control/hashes_2.txt` | C7 | auditoría | manifiesto, pasada 2 |
| `registro/control/hashes.diff` | C7 (sólo si inestable) | auditoría | diferencia entre pasadas |
| `registro/control/raiz_inesperada.txt` | C7 (sólo si hay entradas extra) | auditoría | entradas no contempladas |
| `registro/control/errores.txt` | C7 (sólo si hay fallo) | auditoría | detalle del fallo |
| `registro/control/sellado_estado.txt` | C7 | matriz §5, auditoría | `sellado=OK` o `FAIL_*` |

Los artefactos de `registro/control/` son **el aparato de sellado**: quedan fuera del universo que se
hashea (ver C7) y se conservan para auditoría. No hay dos productores para el mismo nombre.

**Única excepción justificada:** el subdirectorio `privado/pc02_run_<UTC>_<pid>/` lo nombra **la
propia sonda** (su contrato interno, `DOCUMENTED_FACT` del código), no el protocolo. Su forma es la
misma en todos los documentos y se cita siempre como `pc02_run_<UTC>_<pid>`; el protocolo no lo
renombra ni lo replica.

### A.5. Creación segura de archivos (C-02)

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

**Precondiciones (verificadas en el propio bloque, antes de invocar):**

| # | Precondición | Comprobación | Aborto |
| --- | --- | --- | --- |
| 1 | `PC02_BASE` es exactamente `$HOME` o `/storage/emulated/0`, directorio real | `case` + `-d` + `! -L` | A-15 |
| 2 | la sesión es **hija directa** de `PC02_BASE` | `dirname "$SESION"` = `$PC02_BASE` | A-15 |
| 3 | nombre de sesión con prefijo `fase0_pc02_` | `case` sobre `basename` | A-15 |
| 4 | sesión resuelta físicamente = ruta declarada | `pwd -P` | A-15 |
| 5 | `privado/ json/ logs/ registro/` existen, son directorios **reales** (no enlaces) | `-d` + `! -L` | A-16 |
| 6 | los cuatro se resuelven físicamente dentro de la sesión | `pwd -P` de cada uno | A-16 |
| 7 | `privado/` y `json/` vacíos | `ls -A` | A-06 |
| 8 | evidencia previa presente y legible: `registro/sesion.txt`, `registro/entrada.txt`, `logs/preflight.txt`, `logs/dependencias.txt`, `logs/plan.txt`, `logs/plan_rc.txt` | `-f` + `! -L` + `-r` | A-20 |
| 9 | `json/resultado.json`, `logs/run.txt`, `logs/run_rc.txt` **no** existen (ni como enlace) | `[ ! -e ]` + `[ ! -L ]` | A-10 |
| 10 | `registro/control/` **no** existe (el sellado va después) | `[ ! -e ]` + `[ ! -L ]` | A-19 |
| 11 | candidata regular, no enlace, `sha256` y `PROBE_VERSION` esperados | `-f` + `! -L` + `sha256sum` + `grep` | A-01 / `NOT_READY` |
| 12 | `python` disponible para el helper de creación | `command -v python` | A-19 |

```sh
set -uo pipefail          # sin -e: hay que capturar el código de salida de la sonda
umask 077
export LC_ALL=C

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

python -B "$PC02_CAND" \
  --ejecutar-sonda-fase0 \
  --dir-privado "$SESION/privado" \
  --json-out "$SESION/json/resultado.json" \
  2>&1 | crear_exclusivo "$SESION/logs/run.txt"
rcsonda=${PIPESTATUS[0]}; rchelper=${PIPESTATUS[1]}

printf 'rc_run=%s\nrc_helper=%s\n' "$rcsonda" "$rchelper" | crear_exclusivo "$SESION/logs/run_rc.txt"
[ "$rchelper" -eq 0 ] || { echo "ABORTO A-19: no se pudo escribir logs/run.txt (rc_helper=$rchelper)"; exit 1; }

echo "rc_run=$rcsonda"
echo "interpretacion_segun_rc: 0=PASS_agregado 1=no_PASS_o_dependencia 2=uso_incorrecto"
```

**Salida esperada:** `rc_run` ∈ {0, 1} (2 = uso incorrecto; con `ImportError` la sonda devuelve 1 y
**escribe** un JSON `UNKNOWN` si se pasó `--json-out`).
**Aborta:** cualquier precondición fallida, sin crear ni corregir nada.
**No hace:** no usa `--dir-compartido`, no borra, no repite si falló.

---

## C7 — Sellado de toda la evidencia (sólo lectura + registro) — **rediseñado (C-01)**

**Qué hace:** sella el árbol completo en **dos pasadas sobre la misma lista congelada de rutas**.
Todos los artefactos del sellado viven en `registro/control/`, que **no forma parte del universo**;
por eso no pueden contaminar la comparación ni autorreferenciarse, y no hace falta una lista de
exclusiones por nombre.

**Orden exacto de operaciones (resuelve los dos defectos señalados):**

1. comprobar que la sesión está bien formada y que `registro/control/` **no** existe;
2. crear `registro/control/` en modo exclusivo (`mkdir` falla si existe);
3. comprobar que en la raíz de sesión sólo hay `privado/ json/ logs/ registro/` (si hay algo más,
   listarlo en `control/raiz_inesperada.txt` y fallar);
4. **congelar el universo**: recorrer los cuatro directorios sin seguir enlaces, rechazar enlaces y
   tipos no regulares, y escribir `control/sellado_lista.txt` (rutas relativas, orden determinista);
5. **pasada 1**: hashear **exactamente** las rutas de la lista → `control/hashes_1.txt`;
6. **pasada 2**: hashear **la misma lista** → `control/hashes_2.txt`;
7. comparar ambos ficheros **byte a byte**; si difieren, escribir `control/hashes.diff` y fallar;
8. escribir `control/listado.txt` (tamaño, modo, inodo, dispositivo por ruta) y, al final,
   `control/sellado_estado.txt` con `OK` o el `FAIL_*` correspondiente.

```sh
set -euo pipefail
umask 077
export LC_ALL=C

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

for d in privado json logs registro; do
  { [ -d "$d" ] && [ ! -L "$d" ]; } || { echo "ABORTO A-16: $d no es un directorio real"; exit 1; }
done
if [ -e registro/control ] || [ -L registro/control ]; then
  echo "ABORTO A-19: registro/control ya existe; el sellado no se repite ni se sobrescribe"
  exit 1
fi

rc=0
python -B - <<'PY' || rc=$?
import difflib, hashlib, os, stat, sys

SESION = os.getcwd()
EVID = ("privado", "json", "logs", "registro")
CONTROL = "registro/control"
ESPERADAS_EN_RAIZ = sorted(EVID)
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
    escribir(f"{CONTROL}/sellado_estado.txt",
             f"sellado={nombre}\ndetalle={detalle}\n{extra}")
    print(f"sellado={nombre}")
    print(f"detalle={detalle}")


def fallo_walk(exc):
    """os.walk silencia errores por defecto: aquí se convierten en FAIL_* y aborto."""
    try:
        escribir(f"{CONTROL}/errores.txt", f"enumeracion_fallida: {exc!r}\n")
    finally:
        estado("FAIL_ENUMERACION", "no se pudo enumerar una parte del arbol", "")
    sys.exit(1)


# 1) la raíz de la sesión sólo admite los cuatro directorios previstos
try:
    entradas = sorted(os.listdir(SESION))
except OSError as exc:
    escribir(f"{CONTROL}/errores.txt", f"listado_raiz_fallido: {exc!r}\n")
    estado("FAIL_LISTADO_RAIZ", "no se pudo listar la raiz de la sesion", "")
    sys.exit(1)
if entradas != ESPERADAS_EN_RAIZ:
    escribir(f"{CONTROL}/raiz_inesperada.txt", "\n".join(entradas) + "\n")
    estado("FAIL_ENTRADAS_INESPERADAS",
           "la raiz de la sesion contiene entradas no previstas",
           "entradas=" + ",".join(entradas) + "\n")
    sys.exit(1)

# 2) universo congelado: rutas relativas ordenadas, sin seguir enlaces
rutas = []
enlaces = []
otros = []
for base in EVID:
    for raiz, dirs, ficheros in os.walk(base, followlinks=False, onerror=fallo_walk):
        for nombre in sorted(dirs):
            p = os.path.join(raiz, nombre)
            if os.path.islink(p):
                enlaces.append(p)
        dirs[:] = [
            d for d in sorted(dirs)
            if not os.path.islink(os.path.join(raiz, d))
            and os.path.join(raiz, d) != CONTROL
        ]
        for nombre in sorted(ficheros):
            p = os.path.join(raiz, nombre)
            if p == CONTROL or p.startswith(CONTROL + os.sep):
                continue
            if os.path.islink(p):
                enlaces.append(p)
                continue
            modo = os.lstat(p).st_mode
            if stat.S_ISREG(modo):
                rutas.append(p)
            else:
                otros.append(p)

if enlaces:
    escribir(f"{CONTROL}/errores.txt", "enlaces_simbolicos:\n" + "\n".join(enlaces) + "\n")
    estado("FAIL_ENLACE", "hay enlaces simbolicos dentro de la evidencia", f"n={len(enlaces)}\n")
    sys.exit(1)
if otros:
    escribir(f"{CONTROL}/errores.txt", "tipos_no_regulares:\n" + "\n".join(otros) + "\n")
    estado("FAIL_TIPO", "hay ficheros que no son regulares", f"n={len(otros)}\n")
    sys.exit(1)

rutas.sort()
if not rutas:
    estado("FAIL_VACIO", "el universo de sellado esta vacio: no hay evidencia que sellar", "")
    sys.exit(1)
escribir(f"{CONTROL}/sellado_lista.txt", "\n".join(rutas) + ("\n" if rutas else ""))


def hashear(lista):
    salida = []
    for p in lista:
        try:
            with open(p, "rb") as fh:
                h = hashlib.sha256(fh.read()).hexdigest()
        except OSError as exc:
            escribir(f"{CONTROL}/errores.txt", f"lectura_fallida: {p}: {exc}\n")
            estado("FAIL_LECTURA", f"no se pudo leer {p}", "")
            sys.exit(1)
        salida.append(f"{h}  {p}")
    return "\n".join(salida) + ("\n" if salida else "")


t1 = hashear(rutas)
escribir(f"{CONTROL}/hashes_1.txt", t1)
t2 = hashear(rutas)
escribir(f"{CONTROL}/hashes_2.txt", t2)

if t1 != t2:
    diff = "".join(difflib.unified_diff(t1.splitlines(True), t2.splitlines(True),
                                        "hashes_1.txt", "hashes_2.txt"))
    escribir(f"{CONTROL}/hashes.diff", diff)
    estado("FAIL_INESTABLE", "los hashes difieren entre dos pasadas consecutivas")
    sys.exit(1)

# 3) listado con metadatos (sólo lectura)
lineas = []
for p in rutas:
    try:
        st = os.lstat(p)
    except OSError as exc:
        escribir(f"{CONTROL}/errores.txt", f"lstat_fallido: {p}: {exc}\n")
        estado("FAIL_LSTAT", f"no se pudo leer metadatos de {p}", "")
        sys.exit(1)
    lineas.append(f"{st.st_size}\t{oct(st.st_mode & 0o777)}\t{st.st_dev}\t{st.st_ino}\t{p}")
escribir(f"{CONTROL}/listado.txt", "\n".join(lineas) + ("\n" if lineas else ""))

estado("OK", "dos pasadas identicas sobre la lista congelada",
       f"ficheros={len(rutas)}\ncontrol_excluido={CONTROL}\nrepetible=false\n")
print(f"ficheros={len(rutas)}")
PY

echo "--- estado del sellado ---"
if [ -f registro/control/sellado_estado.txt ] && [ ! -L registro/control/sellado_estado.txt ]; then
  cat registro/control/sellado_estado.txt
fi
[ "$rc" -eq 0 ] || { echo "ABORTO A-18: sellado NO satisfactorio (rc=$rc); la evidencia se conserva"; exit 1; }
echo "sellado=OK"
```

> El script usa `sys.exit(1)` tras escribir el `FAIL_*`; el bloque captura ese código en `rc` para
> poder **mostrar** el estado antes de abortar. No hay ningún `|| true` ni supresión de errores.

**Universo sellado y exclusiones (definición única):**

| Conjunto | Contenido | Motivo |
| --- | --- | --- |
| **Universo hasheado** | todos los ficheros **regulares** bajo `privado/`, `json/`, `logs/` y `registro/`, **excepto** `registro/control/**` | es la evidencia de la sesión |
| **Excluido: `registro/control/**`** | `sellado_lista.txt`, `hashes_1.txt`, `hashes_2.txt`, `hashes.diff`, `listado.txt`, `errores.txt`, `raiz_inesperada.txt`, `sellado_estado.txt` | son el **aparato de sellado**: hashearlos crearía autorreferencia y rompería la comparación; se conservan para auditoría |
| **Excluido: directorios** | los propios directorios | no tienen contenido propio que hashear |
| **Rechazado (falla)** | enlaces simbólicos y cualquier tipo no regular | no se siguen enlaces; su presencia es un `FAIL_*` |

**Qué garantiza el diseño (y qué no):**

| Requisito | Cómo se cumple | Límite declarado |
| --- | --- | --- |
| lista definida antes de las pasadas | `sellado_lista.txt` se escribe antes de la pasada 1 | si un fichero **nuevo** aparece después, no entra en el manifiesto (queda fuera por definición, no por error) |
| artefactos de control fuera de la comparación | viven en `registro/control/`, excluido del universo | — |
| mismas rutas en ambas pasadas | ambas iteran `rutas` en memoria, ya congelada | — |
| mismo formato y orden determinista | `"<sha256>  <ruta>"`, `rutas.sort()` con comparación estable | — |
| errores no ocultos | `FAIL_ENTRADAS_INESPERADAS`, `FAIL_ENUMERACION` (`onerror` de `os.walk`, que por defecto **silencia**), `FAIL_LISTADO_RAIZ`, `FAIL_ENLACE`, `FAIL_TIPO`, `FAIL_VACIO`, `FAIL_LECTURA`, `FAIL_LSTAT`, `FAIL_INESTABLE` + `exit 1` | — |
| `OK` sólo si no cambia nada | comparación byte a byte `t1 == t2` | detecta cambios **entre** pasadas, no congela el sistema de archivos |
| no borrar ni sobrescribir | creación exclusiva; `control/` debe no existir; sin `rm`/`mv` | — |
| portabilidad Termux | sólo Python estándar (`os`, `hashlib`, `stat`, `difflib`) | no usa `find -printf`, `xargs -r`, `stat`, `ls -i` ni otras dependencias GNU |

**Salida esperada:** `sellado=OK` con `ficheros=<n>`, y `registro/control/sellado_estado.txt`.
**Aborta (código 1):** entradas inesperadas, fallo de enumeración (`onerror`), enlaces, tipos no
regulares, universo vacío, fallo de lectura o de `lstat`, o hashes inestables. En todos los casos el motivo queda en `control/sellado_estado.txt`
(y en `control/errores.txt` / `control/hashes.diff` cuando aplica) y **no se borra nada**.
**No hace:** no modifica la evidencia, no reejecuta el sellado en la misma sesión, no toca la sonda.

---

## C8 — Ejecución en almacenamiento compartido (opcional) — **NO EJECUTAR**

```sh
set -uo pipefail
umask 077
export LC_ALL=C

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
sonda; todas las precondiciones se comprueban con `exit` explícito antes de invocarla, y
`${PIPESTATUS[0]}` / `${PIPESTATUS[1]}` distinguen el resultado de la sonda y del helper de escritura.

---

## D. Comprobaciones de seguridad aplicadas a todos los bloques

| Comprobación | Dónde |
| --- | --- |
| `set -euo pipefail` | C0-PREP, C0–C5, C7 (C6/C8: `set -uno pipefail`, §B.2) |
| `cd` + verificación de `$PWD` | C1–C8 |
| rutas exclusivamente del fichero del usuario | C0–C8 |
| creación exclusiva (`O_CREAT\|O_EXCL\|O_NOFOLLOW`) | **todas** las evidencias (§A.5) |
| comprobación informativa `[ -e ] \|\| [ -L ]` antes de crear | C0-PREP, C2–C8 |
| aborto si la sesión o el control existen | C1, C6, C7, C8 |
| aborto si el destino no está vacío | C1, C5 (post), C6, C8 |
| aborto si falta un directorio requerido (no se crea) | C6 |
| aborto si hay enlaces en la evidencia o en la sesión | C6, C7 |
| `umask 077` | todos |
| `python -B` (sin `__pycache__`) | C0-PREP, C0, C1, C3, C4, C5, C6, C7, C8 |
| importación del módulo de la candidata: **ninguna** | todos |
| invocación de `main()`: **sólo** C5 (plan) y C6 (prohibida aquí) | C5, C6 |
| `rm`, `mv`, `truncate`, `tee`, `cat >`, `cp` sobre evidencia: **ninguno** | todos |
| instalación o actualización: **ninguna** | todos |

---

## E. Verificación realizada sobre los comandos

- Todos los bloques `sh` pasan `bash -n` (comprobación **sintáctica**) en el contenedor de
  preparación; los scripts Python embebidos (helper `crear_exclusivo`, `ids_de`, diagnóstico de C4 y
  sellado de C7) compilan con `compile()`, sin ejecutarse.
- Esa comprobación **no** es prueba de ejecución ni de comportamiento: no se ejecutó ningún bloque,
  no se ejecutó la sonda y no se probó nada en Android.
