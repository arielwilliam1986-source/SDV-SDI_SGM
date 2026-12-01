# PC-02-ANDROID-PREP-01 — Comandos de Termux propuestos (revisión PC-02-ANDROID-PREP-02)

> **Aviso obligatorio.** Estos comandos son **propuestas**. **No han sido ejecutados ni probados en
> Android, ni en Termux, ni en el Poco X6 Pro.** Su corrección se ha razonado sobre POSIX y sobre el
> código de la candidata; sólo se validó su **sintaxis** (`bash -n`, §E). Ningún bloque de este
> documento se ejecutó en las misiones PC-02-ANDROID-PREP-01 ni PC-02-ANDROID-PREP-02.

**Cambios de esta revisión (C-01…C-05 de la revisión de Cris):**

| Hallazgo | Corrección aplicada |
| --- | --- |
| C-01 ruta local no acreditada | se elimina toda ruta inventada; C0 exige un fichero de rutas **aportado por el usuario** y verifica existencia, tipo, versión `1.5.0-at01r4`, SHA-256 y blob; si falta la candidata ⇒ **`NOT_READY`** |
| C-02 C7 no sellaba toda la evidencia | C7 sella `privado/ json/ logs/ registro/`, detecta directorios inesperados, no usa `\|\| true`, no sobrescribe y excluye sólo los artefactos de sellado (autorreferencia) |
| C-03 estados incoherentes | estados y semántica alineados con `MATRIZ_PASS_FAIL_UNKNOWN.md` §2bis (espejo exacto de `RESULTADOS.json`) |
| C-04 `main()` y `--plan` | §B distingue importación, interfaz CLI, modo `--plan` y ejecución real; C5 declara que **entra en `main()`** y ejecuta sólo la rama de planificación, con acreditación estática y comprobaciones posteriores |
| C-05 precondiciones de C6 | C6 verifica sesión, directorios, tipos, ausencia de enlaces y hash de la candidata **antes** de invocar; no crea ni corrige nada |

Reglas que cumplen todos los bloques:

- **Sin `sudo`, sin `su`, sin root**; ningún comando modifica el sistema ni la configuración de Termux.
- **Sin instalar ni actualizar nada** (`pkg`, `apt`, `pip` **no** aparecen en ningún bloque ejecutable).
- **Sin sobrescritura**: cada fichero se crea con comprobación previa de inexistencia.
- **Sin borrado ni movimiento**: no hay `rm`, `mv` ni `truncate` en ningún bloque.
- **`set -euo pipefail`** en todos los bloques salvo C6 (ver §B.4), y comprobación explícita del
  directorio de trabajo para que un `cd` fallido no continúe en otra carpeta.
- **Rutas sólo del usuario:** ninguna ruta del protocolo se inventa; todas derivan de
  `$PC02_CAND`, `$PC02_BASE`, `$PC02_CONGELADA` (opcional) y del directorio de sesión.
- **Separación de fases:** C0–C5 son preparación/lectura; **C6 es la única ejecución real** y sigue
  marcada **NO EJECUTAR** en esta misión; C8 es un bloque compartido opcional, también bloqueado.

---

## A. Convenciones

### A.1. Códigos de salida de los bloques

| Código | Significado |
| --- | --- |
| `0` | bloque completado; puede continuarse |
| `1` | **aborto técnico** (condición A-xx) o fallo de integridad |
| `2` | uso incorrecto / configuración inválida |
| `3` | **`NOT_READY`**: falta la candidata, la configuración o un requisito previo |

Los códigos de la **sonda** son distintos y están documentados en el bloque C6 (`0/1/2`).

### A.2. Fichero de rutas aportado por el usuario

Las rutas reales del dispositivo **no se conocen** y no se asumen. El usuario las declara una vez
en un fichero de texto, que después se lee (nunca se modifica desde los bloques):

| Variable | Obligatoria | Contenido |
| --- | --- | --- |
| `PC02_CAND` | sí | ruta **absoluta** del fichero de la candidata R4 (`sonda_pc02_soundfile_io_at01r4.py`) |
| `PC02_BASE` | sí | raíz donde se creará la sesión: exactamente `$HOME` (Termux privado) o `/storage/emulated/0` (compartido) |
| `PC02_CONGELADA` | no | ruta absoluta de `sonda_pc02_soundfile_io.py` (fuente congelada), si está disponible en el dispositivo |
| `PC02_CONF` | no | ruta del propio fichero de rutas (por defecto `$HOME/.pc02_rutas.env`) |
| `PC02_SESION` | no | permite fijar la sesión cuando existe más de una |

**La carpeta de documentación** registrada por el usuario
(`/storage/emulated/0/Download/GitHub Store/lab_sgm/Proyecto SDV-SDI_SGM Diciembre/SDV-SDI_SGM_DOCUMENTACION`)
**no se presume** raíz de un repositorio Git, ni clon, ni contenedora de la candidata R4. Sólo es una
referencia de dónde vive la documentación; si allí estuviera la candidata, el usuario lo indicará
explícitamente en `PC02_CAND`.

### A.3. Prólogo común (idéntico en C2–C8)

Cada bloque repite estas líneas para ser autosuficiente:

```sh
CONF="${PC02_CONF:-$HOME/.pc02_rutas.env}"
[ -f "$CONF" ] && [ ! -L "$CONF" ] || { echo "NOT_READY: falta el fichero de rutas $CONF (ver C0-PREP)"; exit 3; }
set -a
. "$CONF"
set +a
[ -n "${PC02_CAND:-}" ] || { echo "NOT_READY: PC02_CAND vacío en $CONF"; exit 3; }
[ -n "${PC02_BASE:-}" ] || { echo "NOT_READY: PC02_BASE vacío en $CONF"; exit 3; }
if [ -n "${PC02_SESION:-}" ]; then
  SESION="$PC02_SESION"
else
  set -- "$PC02_BASE"/fase0_pc02_*
  [ "$#" -eq 1 ] && [ -d "$1" ] || { echo "ABORTO A-15: no hay una única sesión bajo $PC02_BASE"; exit 1; }
  SESION="$1"
fi
[ -d "$SESION" ] && [ ! -L "$SESION" ] || { echo "ABORTO A-15: sesión inexistente o es enlace: $SESION"; exit 1; }
```

---

## C0-PREP — Crear el fichero de rutas (acción manual del usuario, una sola vez)

**Qué hace:** crea `$HOME/.pc02_rutas.env` a partir de una plantilla, **sólo si no existe**. No
ejecuta nada más. El usuario después edita el fichero a mano para poner su ruta real.

```sh
set -euo pipefail
umask 077
CONF="${PC02_CONF:-$HOME/.pc02_rutas.env}"
[ -e "$CONF" ] && { echo "ABORTO: $CONF ya existe; edítelo a mano, no lo regenere"; exit 1; }

cat > "$CONF" <<'EOF'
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
**No hace:** no crea la sesión, no valida la candidata (eso es C0), no toca el repositorio.
**Nota:** `PC02_BASE=$HOME` se expande al leerse porque el fichero se carga con `.`.

---

## C0 — Configuración y acreditación de rutas (sólo lectura)

**Qué hace:** carga el fichero de rutas, valida que las rutas son absolutas, existentes, de tipo
correcto y **no enlaces simbólicos**; verifica que la candidata declara la versión `1.5.0-at01r4` y
que su SHA-256 y su blob Git son los esperados; si la fuente congelada está disponible, verifica sus
dos hashes. **No escribe nada.** Si falta la candidata ⇒ `NOT_READY` (código 3), sin descargarla.

```sh
set -euo pipefail
umask 077
export LC_ALL=C

CONF="${PC02_CONF:-$HOME/.pc02_rutas.env}"
[ -f "$CONF" ] && [ ! -L "$CONF" ] || { echo "NOT_READY: falta el fichero de rutas $CONF (ejecutar C0-PREP)"; exit 3; }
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
  *) echo "ABORTO C-01: PC02_BASE debe ser exactamente \$HOME o /storage/emulated/0 (la sonda exige que la sesión cuelgue de esa raíz)"; exit 1 ;;
esac
[ -d "$PC02_BASE" ] || { echo "ABORTO C-01: PC02_BASE no existe o no es un directorio"; exit 1; }
[ ! -L "$PC02_BASE" ] || { echo "ABORTO C-01: PC02_BASE es un enlace simbólico"; exit 1; }
[ -w "$PC02_BASE" ] || { echo "ABORTO C-01: PC02_BASE no es escribible"; exit 1; }

if [ -n "${PC02_CONGELADA:-}" ]; then
  case "$PC02_CONGELADA" in /*) : ;; *) echo "ABORTO C-01: PC02_CONGELADA debe ser absoluta"; exit 1 ;; esac
  [ -f "$PC02_CONGELADA" ] && [ ! -L "$PC02_CONGELADA" ] || { echo "ABORTO C-01: PC02_CONGELADA no es un fichero regular"; exit 1; }
fi

ids_de() {
  python -B - "$1" <<'PY'
import hashlib, sys
p = sys.argv[1]
with open(p, "rb") as fh:
    data = fh.read()
print("sha256=%s" % hashlib.sha256(data).hexdigest())
print("git_blob=%s" % hashlib.sha1(b"blob %d\0" % len(data) + data).hexdigest())
print("bytes=%d" % len(data))
PY
}

echo "== candidata =="
echo "cand=$PC02_CAND"
ids_de "$PC02_CAND"
grep -q '^PROBE_VERSION = "1.5.0-at01r4"$' "$PC02_CAND" \
  || { echo "ABORTO C-01: la candidata no declara PROBE_VERSION = 1.5.0-at01r4"; exit 1; }
H_CAND="$(sha256sum "$PC02_CAND" | awk '{print $1}')"
[ "$H_CAND" = "a340b099630ebb5ba6884a698a934d2040b666e4dac1effb14cb545e6dd7b266" ] \
  || { echo "ABORTO C-01: SHA-256 de la candidata distinto del esperado ($H_CAND)"; exit 1; }

echo "== fuente congelada =="
if [ -n "${PC02_CONGELADA:-}" ]; then
  ids_de "$PC02_CONGELADA"
  H_CONG="$(sha256sum "$PC02_CONGELADA" | awk '{print $1}')"
  [ "$H_CONG" = "428f43e669471504a7e53d2ca57869c300f23659e113fc3f5f49479c7105081f" ] \
    || { echo "ABORTO C-01: SHA-256 de la fuente congelada distinto del esperado"; exit 1; }
  grep -q '^git_blob=6a07bdbc208aaf14ad5ba78c9c9ad7df08f08618$' <(ids_de "$PC02_CONGELADA") \
    || { echo "ABORTO C-01: blob Git de la fuente congelada distinto del esperado"; exit 1; }
else
  echo "congelada=NO_DISPONIBLE (no se acredita blob; se registrará como UNKNOWN)"
fi

echo "== base =="
echo "base=$PC02_BASE"
echo "conf=$CONF"
echo "OK: rutas y artefactos acreditados"
```

**Salida esperada:** bloques `== candidata ==` con `sha256`, `git_blob` y `bytes`; línea
`git_blob=e62f5530cd1a6b5238120c52e00e9125029d0c51` para la candidata; `== fuente congelada ==` con
`6a07dbdc…8618` si está disponible; `OK: rutas y artefactos acreditados`.
**Aborta (`3`/`NOT_READY`):** no hay fichero de rutas, `PC02_CAND` vacío o el fichero no existe
(**no se descarga ni se instala nada automáticamente**).
**Aborta (`1`):** ruta relativa, enlace simbólico, base no permitida, versión distinta o hash distinto.
**No hace:** no crea la sesión, no importa la candidata, no escribe ficheros.

---

## C1 — Creación del árbol de sesión

**Qué hace:** crea `$PC02_BASE/fase0_pc02_<UTC>/` con `privado/`, `json/`, `logs/` y `registro/`, y
verifica que los directorios que la sonda validará estén vacíos. Aborta si algo existe.

```sh
set -euo pipefail
umask 077
export LC_ALL=C

CONF="${PC02_CONF:-$HOME/.pc02_rutas.env}"
[ -f "$CONF" ] && [ ! -L "$CONF" ] || { echo "NOT_READY: falta $CONF (ver C0-PREP)"; exit 3; }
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
[ -e "$SESION" ] && { echo "ABORTO A-05: la sesión ya existe: $SESION"; exit 1; }

mkdir -m 700 "$SESION"
cd "$SESION" || { echo "ABORTO: no se pudo entrar en la sesión"; exit 1; }
[ "$PWD" = "$SESION" ] || { echo "ABORTO: directorio de trabajo inesperado"; exit 1; }

mkdir -m 700 privado json logs registro
for d in privado json logs registro; do
  [ -d "$SESION/$d" ] && [ ! -L "$SESION/$d" ] || { echo "ABORTO: $d no quedó como directorio real"; exit 1; }
done
[ -z "$(ls -A privado)" ] || { echo "ABORTO A-06: privado/ no está vacío"; exit 1; }
[ -z "$(ls -A json)" ]    || { echo "ABORTO A-06: json/ no está vacío"; exit 1; }

printf 'SESION=%s\nBASE=%s\ncreada_utc=%s\n' "$SESION" "$PC02_BASE" "$TS" > registro/sesion.txt
ls -la "$SESION"
echo "SESION=$SESION"
```

**Salida esperada:** listado con cuatro subdirectorios y `SESION=…` como última línea (se usará en
los bloques siguientes, o se resolverá automáticamente por ser la única sesión bajo `PC02_BASE`).
**Aborta:** la base no es válida, la sesión ya existe, no se puede entrar, o los directorios no
quedan vacíos.
**No hace:** no copia la candidata, no ejecuta la sonda.

---

## C2 — Acreditación de los artefactos de entrada (sólo lectura + registro)

**Qué hace:** recalcula los hashes de la candidata (y de la fuente congelada si está disponible)
**dentro de la sesión**, y los guarda en `registro/entrada.txt`. Aborta si algo no coincide.

```sh
set -euo pipefail
umask 077
export LC_ALL=C

# --- prólogo común (ver §A.3) ---
CONF="${PC02_CONF:-$HOME/.pc02_rutas.env}"
[ -f "$CONF" ] && [ ! -L "$CONF" ] || { echo "NOT_READY: falta el fichero de rutas $CONF (ver C0-PREP)"; exit 3; }
set -a
. "$CONF"
set +a
[ -n "${PC02_CAND:-}" ] || { echo "NOT_READY: PC02_CAND vacío en $CONF"; exit 3; }
[ -n "${PC02_BASE:-}" ] || { echo "NOT_READY: PC02_BASE vacío en $CONF"; exit 3; }
if [ -n "${PC02_SESION:-}" ]; then SESION="$PC02_SESION"; else
  set -- "$PC02_BASE"/fase0_pc02_*
  [ "$#" -eq 1 ] && [ -d "$1" ] || { echo "ABORTO A-15: no hay una única sesión bajo $PC02_BASE"; exit 1; }
  SESION="$1"
fi
[ -d "$SESION" ] && [ ! -L "$SESION" ] || { echo "ABORTO A-15: sesión inexistente o es enlace: $SESION"; exit 1; }
# --- fin prólogo ---

cd "$SESION" || { echo "ABORTO: no se pudo entrar en la sesión"; exit 1; }
[ "$PWD" = "$SESION" ] || { echo "ABORTO: directorio de trabajo inesperado"; exit 1; }
[ -e registro/entrada.txt ] && { echo "ABORTO: registro/entrada.txt ya existe"; exit 1; }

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
    echo "congelada=NO_DISPONIBLE"
  fi
} > registro/entrada.txt

grep -q '^a340b099630ebb5ba6884a698a934d2040b666e4dac1effb14cb545e6dd7b266 ' registro/entrada.txt \
  || { echo "ABORTO A-01: hash de la candidata distinto del esperado"; cat registro/entrada.txt; exit 1; }
if [ -n "${PC02_CONGELADA:-}" ]; then
  grep -q '^428f43e669471504a7e53d2ca57869c300f23659e113fc3f5f49479c7105081f ' registro/entrada.txt \
    || { echo "ABORTO A-02: hash de la fuente congelada distinto del esperado"; cat registro/entrada.txt; exit 1; }
fi

cat registro/entrada.txt
```

**Salida esperada:** `registro/entrada.txt` con rutas, SHA-256 de la candidata y de la congelada
(ésta última sólo si `PC02_CONGELADA` está definida).
**Aborta:** hash distinto, o el registro ya existía.
**No hace:** no importa la candidata, no abre audio.

---

## C3 — Preflight del dispositivo (sólo lectura)

**Qué hace:** registra modelo, versión de Android, ABI, núcleo, intérprete, uid y espacio libre.

```sh
set -euo pipefail
umask 077
export LC_ALL=C

# --- prólogo común (ver §A.3) ---
CONF="${PC02_CONF:-$HOME/.pc02_rutas.env}"
[ -f "$CONF" ] && [ ! -L "$CONF" ] || { echo "NOT_READY: falta el fichero de rutas $CONF (ver C0-PREP)"; exit 3; }
set -a
. "$CONF"
set +a
[ -n "${PC02_CAND:-}" ] || { echo "NOT_READY: PC02_CAND vacío en $CONF"; exit 3; }
[ -n "${PC02_BASE:-}" ] || { echo "NOT_READY: PC02_BASE vacío en $CONF"; exit 3; }
if [ -n "${PC02_SESION:-}" ]; then SESION="$PC02_SESION"; else
  set -- "$PC02_BASE"/fase0_pc02_*
  [ "$#" -eq 1 ] && [ -d "$1" ] || { echo "ABORTO A-15: no hay una única sesión bajo $PC02_BASE"; exit 1; }
  SESION="$1"
fi
[ -d "$SESION" ] && [ ! -L "$SESION" ] || { echo "ABORTO A-15: sesión inexistente o es enlace: $SESION"; exit 1; }
# --- fin prólogo ---

cd "$SESION" || { echo "ABORTO: no se pudo entrar en la sesión"; exit 1; }
[ "$PWD" = "$SESION" ] || { echo "ABORTO: directorio de trabajo inesperado"; exit 1; }
[ -e logs/preflight.txt ] && { echo "ABORTO: logs/preflight.txt ya existe"; exit 1; }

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
} > logs/preflight.txt 2>&1

cat logs/preflight.txt
```

**Salida esperada:** bloque de texto con modelo, release, SDK, ABI (`arm64-v8a`/`aarch64`), versión de
Python y espacio libre.
**Aborta:** no se puede escribir el log. Si el entorno no puede conocerse, el protocolo se detiene
con `UNKNOWN` de entorno.
**No hace:** no instala, no modifica propiedades, no escribe fuera de `logs/`.

---

## C4 — Preflight de dependencias y capacidades (sólo lectura)

**Qué hace:** comprueba, sin escribir nada, si `numpy`, `soundfile`, `cffi` y `libsndfile` están
disponibles y con qué versiones; si `soundfile` localiza la biblioteca nativa; y si el intérprete
ofrece las capacidades POSIX necesarias. Cada comprobación se captura por separado.

```sh
set -euo pipefail
umask 077
export LC_ALL=C

# --- prólogo común (ver §A.3) ---
CONF="${PC02_CONF:-$HOME/.pc02_rutas.env}"
[ -f "$CONF" ] && [ ! -L "$CONF" ] || { echo "NOT_READY: falta el fichero de rutas $CONF (ver C0-PREP)"; exit 3; }
set -a
. "$CONF"
set +a
[ -n "${PC02_CAND:-}" ] || { echo "NOT_READY: PC02_CAND vacío en $CONF"; exit 3; }
[ -n "${PC02_BASE:-}" ] || { echo "NOT_READY: PC02_BASE vacío en $CONF"; exit 3; }
if [ -n "${PC02_SESION:-}" ]; then SESION="$PC02_SESION"; else
  set -- "$PC02_BASE"/fase0_pc02_*
  [ "$#" -eq 1 ] && [ -d "$1" ] || { echo "ABORTO A-15: no hay una única sesión bajo $PC02_BASE"; exit 1; }
  SESION="$1"
fi
[ -d "$SESION" ] && [ ! -L "$SESION" ] || { echo "ABORTO A-15: sesión inexistente o es enlace: $SESION"; exit 1; }
# --- fin prólogo ---

cd "$SESION" || { echo "ABORTO: no se pudo entrar en la sesión"; exit 1; }
[ "$PWD" = "$SESION" ] || { echo "ABORTO: directorio de trabajo inesperado"; exit 1; }
[ -e logs/dependencias.txt ] && { echo "ABORTO: logs/dependencias.txt ya existe"; exit 1; }

python -B - <<'PY' > logs/dependencias.txt 2>&1 || echo "AVISO: el diagnostico termino con error; revisar el log"
# (el script captura sus propias excepciones; el '||' solo cubre fallos imprevistos del interprete)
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
        import _soundfile_data  # rueda con libsndfile empaquetada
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
**Decisión tras leer la salida** (no automática):
- `numpy`/`soundfile` con `FALLO` de import, o `dlopen_*` ambos `FALLO` ⇒ **detener**: `UNKNOWN` de
  dependencia; no se ejecuta C5 ni C6.
- `soundfile_data_empaquetada=SI` ⇒ anotar: posible rueda con `libsndfile` enlazada a glibc;
  comprobar que `soundfile_lib` informa versión antes de continuar.
- `supports_dir_fd_*` o `scandir_fd` en `FALLO` ⇒ **detener** por incompatibilidad de plataforma.
**No hace:** no importa la candidata, no crea ficheros fuera del log (`-B` evita `__pycache__`), no
modifica variables de entorno permanentes.

---

## C5 — Modo planificación de la candidata (`--plan`), **no ejecutado en esta misión**

**Qué hace:** no abre archivos de audio, pero **no** es un «no ejecutar el programa»: invoca el
intérprete sobre la candidata, y por tanto **entra en `main()`**, toma la rama
`if not args.ejecutar_sonda_fase0:` y ejecuta `build_plan_description()`, que sólo construye un
diccionario (incluye `_platform_metadata()`, que lee `platform`/`os.environ`) y lo imprime por
`stdout`; después `return 0`. Ver §B para el contrato completo y la acreditación estática.

```sh
set -euo pipefail
umask 077
export LC_ALL=C

# --- prólogo común (ver §A.3) ---
CONF="${PC02_CONF:-$HOME/.pc02_rutas.env}"
[ -f "$CONF" ] && [ ! -L "$CONF" ] || { echo "NOT_READY: falta el fichero de rutas $CONF (ver C0-PREP)"; exit 3; }
set -a
. "$CONF"
set +a
[ -n "${PC02_CAND:-}" ] || { echo "NOT_READY: PC02_CAND vacío en $CONF"; exit 3; }
[ -n "${PC02_BASE:-}" ] || { echo "NOT_READY: PC02_BASE vacío en $CONF"; exit 3; }
if [ -n "${PC02_SESION:-}" ]; then SESION="$PC02_SESION"; else
  set -- "$PC02_BASE"/fase0_pc02_*
  [ "$#" -eq 1 ] && [ -d "$1" ] || { echo "ABORTO A-15: no hay una única sesión bajo $PC02_BASE"; exit 1; }
  SESION="$1"
fi
[ -d "$SESION" ] && [ ! -L "$SESION" ] || { echo "ABORTO A-15: sesión inexistente o es enlace: $SESION"; exit 1; }
# --- fin prólogo ---

cd "$SESION" || { echo "ABORTO: no se pudo entrar en la sesión"; exit 1; }
[ "$PWD" = "$SESION" ] || { echo "ABORTO: directorio de trabajo inesperado"; exit 1; }
[ ! -e logs/plan.txt ] || { echo "ABORTO A-05: logs/plan.txt ya existe"; exit 1; }

# Condición previa de C5: la candidata debe ser exactamente la acreditada en C0/C2.
H_CAND="$(sha256sum "$PC02_CAND" | awk '{print $1}')"
[ "$H_CAND" = "a340b099630ebb5ba6884a698a934d2040b666e4dac1effb14cb545e6dd7b266" ] \
  || { echo "ABORTO C-04: la candidata no es la acreditada; C5 queda PENDIENTE (NOT_RUN)"; exit 1; }

rc=0
python -B "$PC02_CAND" --plan > logs/plan.txt 2>&1 || rc=$?
echo "rc_plan=$rc" >> logs/plan.txt
[ "$rc" -eq 0 ] || { echo "ABORTO C-04: --plan devolvió $rc"; cat logs/plan.txt; exit 1; }

# Comprobaciones posteriores: el modo planificación no debe producir efectos en el destino.
grep -q '"probe_version": "1.5.0-at01r4"' logs/plan.txt \
  || { echo "ABORTO C-04: el plan no declara la versión esperada"; exit 1; }
grep -q '"status": "NOT_EXECUTED"' logs/plan.txt \
  || { echo "ABORTO C-04: el plan no declara status NOT_EXECUTED"; exit 1; }
[ -z "$(ls -A privado)" ] || { echo "ABORTO C-04: --plan escribió en privado/"; exit 1; }
[ -z "$(ls -A json)" ]    || { echo "ABORTO C-04: --plan escribió en json/"; exit 1; }

cat logs/plan.txt
```

**Salida esperada:** `rc_plan=0`, el JSON del plan con `"probe_version": "1.5.0-at01r4"` y
`"status": "NOT_EXECUTED"`, y `privado/`/`json/` vacíos.
**Aborta:** `rc_plan` ≠ 0, versión o estado inesperados, o **cualquier** fichero creado en
`privado/`/`json/`.
**Si no puede acreditarse el contrato de §B** (p. ej. la candidata no es la acreditada, o el código
no coincide con el inspeccionado): C5 queda **PENDIENTE** (`NOT_RUN`) y **no se ejecuta**.
**No hace:** no abre audio, no importa `numpy`/`soundfile` (la rama del plan precede a los imports),
no ejecuta la sonda.

---

## C6 — Ejecución real de PC-02 — **NO EJECUTAR en esta misión**

> **Bloque prohibido en PC-02-ANDROID-PREP-01/02.** Se documenta para una autorización futura.
> Requiere autorización explícita de Cris, C0–C5 completados y **todas** las precondiciones de abajo
> verificadas. **No se ha ejecutado ni parcialmente.**

**Qué hace:** verifica las precondiciones, ejecuta la sonda sobre el directorio privado vacío,
escribe el JSON en `json/` y guarda toda la salida en `logs/run.txt`. Captura el código de salida
**sin** abortar el bloque.

```sh
set -uo pipefail          # sin -e: hay que capturar el código de salida de la sonda
umask 077
export LC_ALL=C

# --- prólogo común (ver §A.3) ---
CONF="${PC02_CONF:-$HOME/.pc02_rutas.env}"
[ -f "$CONF" ] && [ ! -L "$CONF" ] || { echo "NOT_READY: falta el fichero de rutas $CONF (ver C0-PREP)"; exit 3; }
set -a
. "$CONF"
set +a
[ -n "${PC02_CAND:-}" ] || { echo "NOT_READY: PC02_CAND vacío en $CONF"; exit 3; }
[ -n "${PC02_BASE:-}" ] || { echo "NOT_READY: PC02_BASE vacío en $CONF"; exit 3; }
if [ -n "${PC02_SESION:-}" ]; then SESION="$PC02_SESION"; else
  set -- "$PC02_BASE"/fase0_pc02_*
  [ "$#" -eq 1 ] && [ -d "$1" ] || { echo "ABORTO A-15: no hay una única sesión bajo $PC02_BASE"; exit 1; }
  SESION="$1"
fi
[ -d "$SESION" ] && [ ! -L "$SESION" ] || { echo "ABORTO A-15: sesión inexistente o es enlace: $SESION"; exit 1; }
# --- fin prólogo ---

# --- precondiciones C-05: ninguna crea ni corrige nada ---
case "$(basename "$SESION")" in
  fase0_pc02_*) : ;;
  *) echo "ABORTO A-15: la sesión no tiene el nombre esperado (fase0_pc02_*)"; exit 1 ;;
esac
SESION_REAL="$(cd "$SESION" && pwd -P)" || { echo "ABORTO A-15: no se puede resolver la sesión"; exit 1; }
[ "$SESION_REAL" = "$SESION" ] || { echo "ABORTO A-15: la ruta de sesión atraviesa enlaces simbólicos"; exit 1; }
for d in privado json logs registro; do
  [ -d "$SESION/$d" ] && [ ! -L "$SESION/$d" ] \
    || { echo "ABORTO A-16: falta o no es un directorio real: $d (no se crea automáticamente)"; exit 1; }
done
[ "$(cd "$SESION/privado" && pwd -P)" = "$SESION/privado" ] \
  || { echo "ABORTO A-16: privado/ se resuelve fuera de la sesión"; exit 1; }
[ "$(cd "$SESION/json" && pwd -P)" = "$SESION/json" ] \
  || { echo "ABORTO A-16: json/ se resuelve fuera de la sesión"; exit 1; }
[ -f "$PC02_CAND" ] && [ ! -L "$PC02_CAND" ] \
  || { echo "NOT_READY: la candidata no está disponible o es un enlace: $PC02_CAND"; exit 3; }
H_CAND="$(sha256sum "$PC02_CAND" | awk '{print $1}')"
[ "$H_CAND" = "a340b099630ebb5ba6884a698a934d2040b666e4dac1effb14cb545e6dd7b266" ] \
  || { echo "ABORTO A-01: la candidata no es la acreditada"; exit 1; }
grep -q '^PROBE_VERSION = "1.5.0-at01r4"$' "$PC02_CAND" \
  || { echo "ABORTO A-01: la candidata no declara la versión esperada"; exit 1; }
[ -z "$(ls -A "$SESION/privado")" ] || { echo "ABORTO A-06: privado/ no está vacío"; exit 1; }
[ -z "$(ls -A "$SESION/json")" ]    || { echo "ABORTO A-06: json/ no está vacío"; exit 1; }
[ ! -e "$SESION/json/resultado.json" ] || { echo "ABORTO A-10: ya existe json/resultado.json"; exit 1; }
[ ! -e "$SESION/logs/run.txt" ]        || { echo "ABORTO A-05: ya existe logs/run.txt"; exit 1; }
[ -d "$SESION" ] || { echo "ABORTO A-15: sesión inexistente"; exit 1; }

cd "$SESION" || { echo "ABORTO: no se pudo entrar en la sesión"; exit 1; }
[ "$PWD" = "$SESION" ] || { echo "ABORTO: directorio de trabajo inesperado"; exit 1; }

python -B "$PC02_CAND" \
  --ejecutar-sonda-fase0 \
  --dir-privado "$SESION/privado" \
  --json-out "$SESION/json/resultado.json" \
  > "$SESION/logs/run.txt" 2>&1
rc=$?
echo "rc_run=$rc" >> "$SESION/logs/run.txt"
echo "rc_run=$rc"
echo "interpretacion_segun_rc: 0=PASS_agregado 1=no_PASS_o_dependencia 2=uso_incorrecto"
```

**Precondiciones verificadas antes de invocar** (todas obligatorias):

| # | Precondición | Comprobación |
| --- | --- | --- |
| 1 | sesión existente, con nombre `fase0_pc02_*` | `basename` + `-d` |
| 2 | sesión sin enlaces en su ruta | `pwd -P` == `$SESION` |
| 3 | `privado/ json/ logs/ registro/` existen y son directorios reales | `-d` + `! -L` |
| 4 | `privado/` y `json/` se resuelven dentro de la sesión | `pwd -P` de cada uno |
| 5 | candidata presente, regular, no enlace | `-f` + `! -L` |
| 6 | candidata con SHA-256 y versión esperados | `sha256sum` + `grep PROBE_VERSION` |
| 7 | `privado/` y `json/` vacíos | `ls -A` |
| 8 | `json/resultado.json` y `logs/run.txt` inexistentes | `[ ! -e ]` |

**Salida esperada:** `rc_run` ∈ {0, 1}. Con `0` sólo si todas las alternativas aplicables dieron
`PASS`. Con `1` se conserva todo y se aplica la matriz. (Si faltara `--dir-*`, la sonda devuelve `2`;
con `ImportError` devuelve `1` y **escribe** un JSON con `status: UNKNOWN` si se pasó `--json-out`.)
**Aborta:** cualquier precondición fallida, **sin crear ni corregir directorios**.
**No hace:** no usa `--dir-compartido`, no borra nada, no repite si falló.

---

## C7 — Sellado de toda la evidencia (sólo lectura + registro)

**Qué hace:** sella **todo** el árbol de sesión: `privado/`, `json/`, `logs/` y `registro/`. Detecta
directorios inesperados en la raíz de sesión, genera listado y hashes en dos pasadas y declara el
estado del sellado. No borra, no mueve y no sobrescribe nada.

```sh
set -euo pipefail
umask 077
export LC_ALL=C

# --- prólogo común (ver §A.3) ---
CONF="${PC02_CONF:-$HOME/.pc02_rutas.env}"
[ -f "$CONF" ] && [ ! -L "$CONF" ] || { echo "NOT_READY: falta el fichero de rutas $CONF (ver C0-PREP)"; exit 3; }
set -a
. "$CONF"
set +a
[ -n "${PC02_CAND:-}" ] || { echo "NOT_READY: PC02_CAND vacío en $CONF"; exit 3; }
[ -n "${PC02_BASE:-}" ] || { echo "NOT_READY: PC02_BASE vacío en $CONF"; exit 3; }
if [ -n "${PC02_SESION:-}" ]; then SESION="$PC02_SESION"; else
  set -- "$PC02_BASE"/fase0_pc02_*
  [ "$#" -eq 1 ] && [ -d "$1" ] || { echo "ABORTO A-15: no hay una única sesión bajo $PC02_BASE"; exit 1; }
  SESION="$1"
fi
[ -d "$SESION" ] && [ ! -L "$SESION" ] || { echo "ABORTO A-15: sesión inexistente o es enlace: $SESION"; exit 1; }
# --- fin prólogo ---

cd "$SESION" || { echo "ABORTO: no se pudo entrar en la sesión"; exit 1; }
[ "$PWD" = "$SESION" ] || { echo "ABORTO: directorio de trabajo inesperado"; exit 1; }

for f in registro/listado.txt registro/hashes_1.txt registro/hashes_2.txt registro/sellado_estado.txt; do
  [ ! -e "$f" ] || { echo "ABORTO A-05: ya existe $f (el sellado no sobrescribe)"; exit 1; }
done

EVID="privado json logs registro"
# Artefactos del propio sellado: se excluyen del manifiesto para evitar autorreferencia.
EXC1="registro/listado.txt"
EXC2="registro/hashes_1.txt"
EXC3="registro/hashes_2.txt"
EXC4="registro/sellado_estado.txt"

estado() {
  printf 'sellado=%s\n%s\n' "$1" "$2" > registro/sellado_estado.txt
}

# 1) Entradas inesperadas en la raíz de sesión (no se contemplan directorios no previstos).
if ! find . -mindepth 1 -maxdepth 1 \
      ! -name privado ! -name json ! -name logs ! -name registro \
      > registro/raiz_inesperada.txt 2> registro/raiz_inesperada.err; then
  estado "FAIL_LISTADO_RAIZ" "no se pudo listar la raíz de la sesión"
  echo "ABORTO A-17: fallo al listar la raíz de la sesión; NO se declara integridad PASS"
  exit 1
fi
if [ -s registro/raiz_inesperada.txt ]; then
  cat registro/raiz_inesperada.txt
  estado "FAIL_ENTRADAS_INESPERADAS" "hay entradas no contempladas en la raíz de la sesión"
  echo "ABORTO A-17: hay entradas no contempladas; añádalas a EVID o retírelas a mano, y vuelva a sellar"
  exit 1
fi

# 2) Listado de toda la evidencia (antes de generar los hashes).
if ! find $EVID -ls > registro/listado.txt 2> registro/listado.err; then
  estado "FAIL_LISTADO" "find falló al listar la evidencia"
  echo "ABORTO A-18: fallo al listar la evidencia; NO se declara integridad PASS"
  exit 1
fi

# 3) Hash de todo fichero regular de la evidencia, excluyendo los artefactos del sellado.
hashear() {
  find $EVID -type f \
    ! -path "$EXC1" ! -path "$EXC2" ! -path "$EXC3" ! -path "$EXC4" \
    ! -path 'registro/hashes_1.txt' ! -path 'registro/hashes_2.txt' \
    -exec sha256sum {} + | sort -k2
}
if ! hashear > registro/hashes_1.txt 2> registro/hashes_1.err; then
  estado "FAIL_HASH_1" "sha256sum falló en la primera pasada"
  echo "ABORTO A-18: fallo de hashing (pasada 1); NO se declara integridad PASS"
  exit 1
fi
if ! hashear > registro/hashes_2.txt 2> registro/hashes_2.err; then
  estado "FAIL_HASH_2" "sha256sum falló en la segunda pasada"
  echo "ABORTO A-18: fallo de hashing (pasada 2); NO se declara integridad PASS"
  exit 1
fi

# 4) Estabilidad en dos pasadas.
if ! diff registro/hashes_1.txt registro/hashes_2.txt > registro/hashes.diff 2>&1; then
  estado "FAIL_INESTABLE" "los hashes difieren entre dos pasadas consecutivas"
  echo "ABORTO A-11: hashes inestables; NO se declara integridad PASS"
  exit 1
fi

N="$(wc -l < registro/hashes_1.txt)"
estado "OK" "ficheros_sellados=$N exclusiones=listado.txt,hashes_1.txt,hashes_2.txt,sellado_estado.txt"
echo "sellado=OK ficheros=$N"
cat registro/sellado_estado.txt
cat registro/hashes_1.txt
```

**Alcance del manifiesto:**

| Incluido en el manifiesto | Fuera, y por qué |
| --- | --- |
| todos los ficheros regulares de `privado/` (fixtures), `json/` (`resultado.json`), `logs/` (preflight, plan, run, dependencias) y `registro/` (`sesion.txt`, `entrada.txt`, `raiz_inesperada.txt`, `listado.txt`, `hashes.diff`) | `registro/hashes_1.txt` y `registro/hashes_2.txt`: **son el manifiesto**; incluirlos crearía autorreferencia y lo haría inverificable |
| — | `registro/sellado_estado.txt`: es la **conclusión** del sellado (se escribe después de hashear) |
| — | `registro/hashes_1.err`, `hashes_2.err`, `listado.err`, `raiz_inesperada.err`: se incluyen **si existen** en el momento del hash (se crean antes de la pasada 1); en ejecución limpia no existen |

**Salida esperada:** `sellado=OK ficheros=<n>` y el listado de hashes.
**Aborta (código 1) sin declarar integridad:** fallo de `find`, fallo de `sha256sum`, entradas
inesperadas o hashes inestables. En todos esos casos se escribe `registro/sellado_estado.txt` con el
motivo y **no se borra nada**.
**No hace:** no sobrescribe registros previos, no mueve ni elimina evidencia, no toca la sonda.

---

## C8 — Ejecución en almacenamiento compartido (opcional) — **NO EJECUTAR**

**Qué hace:** repite la ejecución sobre `/storage/emulated/0` con su **propia** sesión, su propio
JSON y su propio sellado, sin tocar la sesión privada. Requiere acceso concedido y autorización.

```sh
set -uo pipefail
umask 077
export LC_ALL=C
CONF="${PC02_CONF:-$HOME/.pc02_rutas.env}"
[ -f "$CONF" ] && [ ! -L "$CONF" ] || { echo "NOT_READY: falta $CONF"; exit 3; }
set -a
. "$CONF"
set +a
[ -n "${PC02_CAND:-}" ] || { echo "NOT_READY: PC02_CAND vacío"; exit 3; }
BASE_C="/storage/emulated/0"
[ -d "$BASE_C" ] && [ ! -L "$BASE_C" ] || { echo "ABORTO A-15: sin acceso a almacenamiento compartido"; exit 1; }
TS2="$(date -u +%Y%m%dT%H%M%SZ)"
SESION2="$BASE_C/fase0_pc02_${TS2}"
[ -e "$SESION2" ] && { echo "ABORTO A-05: ya existe $SESION2"; exit 1; }

mkdir -m 700 "$SESION2"
mkdir -m 700 "$SESION2/compartido" "$SESION2/json" "$SESION2/logs" "$SESION2/registro"
cd "$SESION2" || { echo "ABORTO: no se pudo entrar en la sesión compartida"; exit 1; }
[ "$PWD" = "$SESION2" ] || { echo "ABORTO: directorio de trabajo inesperado"; exit 1; }
[ -z "$(ls -A compartido)" ] || { echo "ABORTO A-06: compartido/ no está vacío"; exit 1; }
[ -z "$(ls -A json)" ] || { echo "ABORTO A-06: json/ no está vacío"; exit 1; }

# NO EJECUTAR sin autorización explícita:
# python -B "$PC02_CAND" --ejecutar-sonda-fase0 \
#   --dir-compartido "$SESION2/compartido" \
#   --json-out "$SESION2/json/resultado.json" > logs/run.txt 2>&1
# echo "rc_run=$?" >> logs/run.txt
# Después: sellar esta sesión con C7 usando PC02_SESION="$SESION2" y PC02_BASE=/storage/emulated/0.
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

## B. Contrato de invocación de la candidata (C-04)

Cuatro cosas distintas que **no** deben confundirse:

| Modo | Cómo se produce | Qué ejecuta | Efectos | Estado |
| --- | --- | --- | --- | --- |
| **Importación del módulo** | `import sonda_pc02_...` desde otro programa | cuerpo del módulo (constantes y funciones) | ninguno en disco; **no** se usa en ningún bloque | prohibida en esta misión |
| **Interfaz CLI** | `python -B "$PC02_CAND" [args]` | `main(argv)` | depende de los argumentos | — |
| **Modo planificación** | CLI **sin** `--ejecutar-sonda-fase0` (con `--plan` o sin nada) | entra en `main()`, imprime `build_plan_description()`, `return 0` | **stdout**; no importa `numpy`/`soundfile`, no abre audio, no escribe en disco | C5; **no ejecutado** |
| **Ejecución real PC-02** | CLI con `--ejecutar-sonda-fase0` y `--dir-*` | importa dependencias, crea fixtures, ejecuta B1/B2, escribe JSON | escritura en el destino | C6; **prohibida** |

### B.1. Acreditación estática del modo planificación (candidata `1.5.0-at01r4`)

| Hecho verificado en el código | Consecuencia |
| --- | --- |
| `main()` hace `parser.parse_args()`, y **antes** de cualquier otra cosa evalúa `if not args.ejecutar_sonda_fase0:` → `print(json.dumps(build_plan_description(), …)); return 0` | el modo planificación **entra en `main()`** y termina en la primera rama |
| `import numpy` / `import soundfile` aparecen **después** de esa rama (tras la comprobación de `--dir-*`) | el modo planificación no importa dependencias de audio |
| `build_plan_description()` sólo construye un diccionario con constantes y `_platform_metadata()` | sin escritura en disco |
| `_platform_metadata()` lee `platform`, `sys`, `os.environ` | lectura de entorno únicamente |
| no hay apertura de ficheros ni `os.open`/`os.mkdir` en esa ruta | sin efectos sobre el destino |

**Conclusión:** el modo planificación es apto para C5 **en tanto** la candidata sea exactamente la
acreditada por SHA-256 (C0/C2) y su código no difiera del inspeccionado. C5 verifica además, a
posteriori, que `privado/` y `json/` siguen vacíos. Si cualquiera de esas condiciones falla, **C5
queda PENDIENTE (`NOT_RUN`) y no se ejecuta**.

### B.2. Lo que C5 **no** hace

No ejecuta la sonda, no abre archivos de audio, no importa `numpy`/`soundfile`, no escribe en el
destino, no valida PCM ni cierres. **No** produce evidencia de B1/B2.

### B.3. Prohibición vigente

En esta misión **no se ejecuta C5**: aunque sin efectos en disco, invoca el intérprete sobre la
candidata y entra en su función principal. Sólo se ha acreditado estáticamente.

### B.4. `set -euo pipefail` y C6

C6 usa `set -uo pipefail` (sin `-e`) porque necesita **capturar** el código de salida de la sonda en
lugar de abortar; todas las precondiciones se comprueban con `exit` explícito antes de invocarla.

---

## D. Comprobaciones de seguridad aplicadas a todos los bloques

| Comprobación | Dónde se aplica |
| --- | --- |
| `set -euo pipefail` | C0–C5, C7 (C6: `set -uno pipefail`, ver §B.4) |
| `cd` seguido de verificación de `$PWD` | C1, C2, C3, C4, C5, C6, C7, C8 |
| rutas exclusivamente del fichero del usuario | C0–C8 |
| aborto si el directorio de sesión ya existe | C1, C6, C8 |
| aborto si el fichero de log/registro ya existe | C2–C7 |
| aborto si `privado/` o `json/` no están vacíos | C1, C5 (post), C6, C8 |
| aborto si falta un directorio requerido (no se crea) | C6 |
| aborto si hay enlaces simbólicos en la sesión | C0, C2–C7 |
| comprobación de que no se ejecuta como root | C0 (recomendado repetir en C6) |
| `umask 077` | C0-PREP, C0–C8 |
| `python -B` (sin `__pycache__`) | C0, C4, C5, C6 |
| importación del módulo de la candidata: **ninguna** | todos |
| invocación de `main()`: **sólo** C5 (rama de planificación, acreditada) y C6 (prohibida aquí) | C5, C6 |
| ningún `rm`/`mv`/`truncate`/limpieza | todos |
| ninguna instalación ni actualización | todos |

---

## E. Verificación realizada sobre los comandos

- Los bloques `sh` de este documento pasan `bash -n` (comprobación **sintáctica**) en el contenedor de
  preparación; el script Python de C4 compila (`compile()`, sin ejecutarse) y el de C0 se revisa por
  lectura.
- Esa comprobación **no** es prueba de ejecución ni de comportamiento: no se ejecutó ningún bloque,
  no se ejecutó la sonda y no se probó nada en Android.
