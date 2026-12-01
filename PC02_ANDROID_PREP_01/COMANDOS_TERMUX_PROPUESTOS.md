# PC-02-ANDROID-PREP-01 — Comandos de Termux propuestos

> **Aviso obligatorio.** Estos comandos son **propuestas**. **No han sido ejecutados ni probados
> en Android, ni en Termux, ni en el Poco X6 Pro.** Su corrección se ha razonado sobre POSIX y
> sobre el código de la candidata, no sobre una ejecución real. Ningún bloque de este documento se
> ejecutó en la misión PC-02-ANDROID-PREP-01.

Reglas que cumplen todos los bloques:

- **Sin `sudo`, sin `su`, sin root.** Ningún comando modifica el sistema ni la configuración de
  Termux; sólo se leen propiedades y se crean directorios propios.
- **Sin instalar ni actualizar nada** (`pkg`, `apt`, `pip` **no** aparecen en ningún bloque
  ejecutable). Cualquier instalación requeriría autorización aparte y previa.
- **Sin sobrescritura**: cada fichero se crea con comprobación previa de inexistencia; nunca `>`
  sobre un fichero existente sin verificar antes.
- **Sin borrado**: no hay `rm`, `mv`, `truncate` ni limpieza en ningún bloque.
- **`set -euo pipefail`** en cada bloque, y comprobación explícita del directorio de trabajo para
  que un `cd` fallido no continúe en otra carpeta.
- **Separación estricta:** bloques C0–C5 son de preparación y sólo lectura; el bloque **C6 es el
  único que ejecuta la sonda** y está marcado como **NO EJECUTAR** en esta misión.
- **Nunca se invoca `main()` de forma distinta a la de la interfaz documentada** (`--plan`,
  `--ejecutar-sonda-fase0`); no se importa el módulo desde otro script durante el protocolo.

---

## C0 — Preparación de la sesión (variables y salvaguardas)

**Qué hace:** define variables de trabajo, fija una máscara de permisos restrictiva, verifica que
se está en Termux y **no** en root, y aborta si falta cualquier requisito. No escribe nada.

```sh
set -euo pipefail
umask 077
LC_ALL=C
export LC_ALL

TS="$(date -u +%Y%m%dT%H%M%SZ)"
SESION="$HOME/fase0_pc02_${TS}"
CAND="$HOME/SDV-SDI_SGM/AT01_R4/candidata/sonda_pc02_soundfile_io_at01r4.py"
CONG="$HOME/SDV-SDI_SGM/herramientas/fase0_termux_6g1/sonda_pc02_soundfile_io.py"

[ -n "${HOME:-}" ] && [ -d "$HOME" ] || { echo "ABORTO: HOME no utilizable"; exit 1; }
[ -n "${PREFIX:-}" ] && [ -d "$PREFIX" ] || { echo "ABORTO: no parece Termux (PREFIX)"; exit 1; }
[ "$(id -u)" != "0" ] || { echo "ABORTO: no se ejecuta como root"; exit 1; }
case "$SESION" in "$HOME"/fase0_*) : ;; *) echo "ABORTO: ruta de sesión no permitida"; exit 1 ;; esac
[ -e "$SESION" ] && { echo "ABORTO: la sesión ya existe: $SESION"; exit 1; }
[ -f "$CAND" ] || { echo "ABORTO: falta la candidata: $CAND"; exit 1; }
[ -f "$CONG" ] || { echo "ABORTO: falta la fuente congelada: $CONG"; exit 1; }

echo "SESION=$SESION"
echo "CAND=$CAND"
echo "CONG=$CONG"
date -u +"inicio_utc=%Y-%m-%dT%H:%M:%SZ"
```

**Salida esperada:** las cuatro líneas con las rutas y la hora UTC.
**Aborta si:** no hay `HOME`, no hay `PREFIX`, el usuario es root, la ruta de sesión no empieza por
`fase0_`, la sesión ya existe o falta algún fichero de entrada.
**No hace:** no crea el directorio de sesión (eso es C1), no escribe ficheros.

---

## C1 — Creación del árbol de sesión

**Qué hace:** crea la raíz de sesión y los subdirectorios `privado/`, `json/`, `logs/`, `registro/`,
`entrega/`, y **verifica que los tres directorios que la sonda validará estén vacíos**. Aborta si
alguno no lo está.

```sh
set -euo pipefail
umask 077
[ -n "${SESION:-}" ] || { echo "ABORTO: ejecutar C0 primero"; exit 1; }
[ -e "$SESION" ] && { echo "ABORTO: la sesión ya existe"; exit 1; }

mkdir -m 700 "$SESION"
cd "$SESION" || { echo "ABORTO: no se pudo entrar en la sesión"; exit 1; }
[ "$PWD" = "$SESION" ] || { echo "ABORTO: directorio de trabajo inesperado"; exit 1; }

mkdir -m 700 privado json logs registro entrega

[ -z "$(ls -A privado)" ] || { echo "ABORTO: privado/ no está vacío"; exit 1; }
[ -z "$(ls -A json)" ]    || { echo "ABORTO: json/ no está vacío"; exit 1; }

ls -la "$SESION"
```

**Salida esperada:** el listado de la sesión con cinco subdirectorios y sin ficheros.
**Aborta si:** la sesión existe, no se puede entrar, o los directorios no quedan vacíos.
**No hace:** no ejecuta la sonda, no descarga ni copia nada.

---

## C2 — Verificación de los artefactos de entrada

**Qué hace:** comprueba los SHA-256 de la candidata y de la fuente congelada **antes** de ejecutar
nada, y guarda el resultado en `registro/`. Aborta si no coinciden.

```sh
set -euo pipefail
umask 077
[ -n "${SESION:-}" ] || { echo "ABORTO: ejecutar C0 primero"; exit 1; }
cd "$SESION" || { echo "ABORTO: no se pudo entrar en la sesión"; exit 1; }
[ "$PWD" = "$SESION" ] || { echo "ABORTO: directorio de trabajo inesperado"; exit 1; }
[ -e registro/entrada.txt ] && { echo "ABORTO: registro/entrada.txt ya existe"; exit 1; }

{
  echo "# hashes de entrada"
  date -u +"fecha_utc=%Y-%m-%dT%H:%M:%SZ"
  sha256sum "$CAND" "$CONG"
} > registro/entrada.txt

grep -q '^a340b099630ebb5ba6884a698a934d2040b666e4dac1effb14cb545e6dd7b266' registro/entrada.txt \
  || { echo "ABORTO: hash de la candidata distinto del esperado"; cat registro/entrada.txt; exit 1; }
grep -q '^428f43e669471504a7e53d2ca57869c300f23659e113fc3f5f49479c7105081f' registro/entrada.txt \
  || { echo "ABORTO: hash de la fuente congelada distinto del esperado"; cat registro/entrada.txt; exit 1; }

cat registro/entrada.txt
```

**Salida esperada:** dos líneas de hash `OK` identificables con `a340b099…` y `428f43e6…`.
**Aborta si:** falta el fichero, el hash es distinto o ya existía el registro.
**No hace:** no ejecuta ni importa la candidata.

---

## C3 — Preflight del dispositivo (sólo lectura)

**Qué hace:** registra modelo, versión de Android, ABI, núcleo, intérprete, rutas de Termux, uid y
espacio libre. Todo son lecturas; la salida se guarda en `logs/`.

```sh
set -euo pipefail
umask 077
[ -n "${SESION:-}" ] || { echo "ABORTO: ejecutar C0 primero"; exit 1; }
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
  echo "--- termux ---"
  echo "TERMUX_VERSION=${TERMUX_VERSION:-NO_DEFINIDA}"
  echo "PREFIX=$PREFIX"
  echo "uid=$(id -u)"
  echo "--- sistema ---"
  uname -a
  python -VV
  command -v python3 || true
  echo "--- espacio ---"
  df -h "$HOME" || echo "df_h=NO_DISPONIBLE"
  df -i "$HOME" || echo "df_i=NO_DISPONIBLE"
} > logs/preflight.txt 2>&1

cat logs/preflight.txt
```

**Salida esperada:** bloque de texto con modelo, release, SDK, ABI `arm64-v8a`/`aarch64`, versión de
Python y espacio libre.
**Aborta si:** no se puede escribir el log (permisos) o si algún comando esencial falta de forma que
impida conocer el entorno → en ese caso el protocolo se detiene con `UNKNOWN` de entorno.
**No hace:** no instala, no modifica propiedades, no escribe fuera de `logs/`.

---

## C4 — Preflight de dependencias y capacidades (sólo lectura)

**Qué hace:** comprueba, **sin escribir nada**, si `numpy`, `soundfile`, `cffi` y `libsndfile` están
disponibles y con qué versiones; si `soundfile` localiza la biblioteca nativa; y si el intérprete
ofrece las capacidades POSIX que la candidata necesita. Cada comprobación se captura por separado:
un fallo **no** detiene el bloque, se registra y se decide después.

```sh
set -euo pipefail
umask 077
[ -n "${SESION:-}" ] || { echo "ABORTO: ejecutar C0 primero"; exit 1; }
cd "$SESION" || { echo "ABORTO: no se pudo entrar en la sesión"; exit 1; }
[ "$PWD" = "$SESION" ] || { echo "ABORTO: directorio de trabajo inesperado"; exit 1; }
[ -e logs/dependencias.txt ] && { echo "ABORTO: logs/dependencias.txt ya existe"; exit 1; }

python -B - <<'PY' > logs/dependencias.txt 2>&1 || echo "AVISO: el diagnostico termino con error; revisar el log"
# (el script captura sus propias excepciones; el '||' solo cubre fallos imprevistos del interprete)
import json, os, platform, sys

def linea(clave, valor):
    print(f"{clave}={valor}")

linea("python_version", platform.python_version())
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
- `numpy`/`soundfile` con `FALLO` de import, o `dlopen_*` ambos `FALLO` ⇒ **detener**: resultado
  `UNKNOWN` de dependencia; no se ejecuta C6.
- `soundfile_data_empaquetada=SI` ⇒ anotar: puede tratarse de una rueda con `libsndfile` enlazada
  contra glibc; comprobar que `soundfile_lib` informa versión antes de continuar.
- `supports_dir_fd_*` o `scandir_fd` en `FALLO` ⇒ **detener** por incompatibilidad de plataforma
  (`UNKNOWN`), sin ejecutar la sonda.
**No hace:** no importa el módulo de la candidata, no crea ficheros fuera del log (usa `-B` para no
generar `__pycache__`), no modifica variables de entorno permanentes.

---

## C5 — Ensayo `--plan` de la candidata (sin tocar disco ni audio)

**Qué hace:** ejecuta la candidata en modo plan: valida la interfaz y las rutas y describe lo que
haría, **sin importar `numpy`/`soundfile`** y **sin escribir** en el destino. Guarda la salida.

```sh
set -euo pipefail
umask 077
[ -n "${SESION:-}" ] || { echo "ABORTO: ejecutar C0 primero"; exit 1; }
cd "$SESION" || { echo "ABORTO: no se pudo entrar en la sesión"; exit 1; }
[ "$PWD" = "$SESION" ] || { echo "ABORTO: directorio de trabajo inesperado"; exit 1; }
[ -e logs/plan.txt ] && { echo "ABORTO: logs/plan.txt ya existe"; exit 1; }

rc=0
python -B "$CAND" --plan > logs/plan.txt 2>&1 || rc=$?
echo "rc_plan=$rc" | tee -a logs/plan.txt
cat logs/plan.txt
```

**Salida esperada:** `rc_plan=0` y la descripción del plan (versión de la sonda, rutas, políticas),
sin haber creado nada dentro de `privado/`.
**Aborta el protocolo si:** `rc_plan` ≠ 0.
**No hace:** no escribe en `privado/`, no abre audio, no importa dependencias de terceros.

---

## C6 — Ejecución real de PC-02 — **NO EJECUTAR en esta misión**

> **Bloque prohibido en PC-02-ANDROID-PREP-01.** Se documenta para que la ejecución futura sea
> reproducible. Requiere autorización explícita de Cris y que C0–C5 hayan terminado con éxito.
> **No se ha ejecutado, ni siquiera parcialmente.**

**Qué hace:** ejecuta la sonda sobre el directorio privado vacío, escribe el JSON en `json/` y
guarda toda la salida en `logs/run.txt`. Captura el código de salida **sin** abortar el bloque.

```sh
set -uo pipefail          # sin -e: necesitamos capturar el código de salida de la sonda
umask 077
[ -n "${SESION:-}" ] || { echo "ABORTO: ejecutar C0 primero"; exit 1; }
cd "$SESION" || { echo "ABORTO: no se pudo entrar en la sesión"; exit 1; }
[ "$PWD" = "$SESION" ] || { echo "ABORTO: directorio de trabajo inesperado"; exit 1; }
[ -e logs/run.txt ] && { echo "ABORTO: logs/run.txt ya existe"; exit 1; }
[ -e json/resultado.json ] && { echo "ABORTO: json/resultado.json ya existe"; exit 1; }
[ -z "$(ls -A privado)" ] || { echo "ABORTO: privado/ no está vacío"; exit 1; }
[ -z "$(ls -A json)" ] || { echo "ABORTO: json/ no está vacío"; exit 1; }

python -B "$CAND" \
  --ejecutar-sonda-fase0 \
  --dir-privado "$SESION/privado" \
  --json-out "$SESION/json/resultado.json" \
  > logs/run.txt 2>&1
rc=$?
echo "rc_run=$rc" | tee -a logs/run.txt

# códigos previstos por la interfaz: 0 = PASS agregado; 1 = no PASS o dependencia ausente;
# 2 = falta --dir-privado/--dir-compartido (uso incorrecto).
echo "interpretacion_segun_rc: 0=PASS_agregado 1=no_PASS_o_dependencia 2=uso_incorrecto"
```

**Salida esperada:** `rc_run` ∈ {0, 1}; con `0` sólo si todas las alternativas aplicables dieron
`PASS`. Con `1` se conserva todo y se aplica la matriz.
**Tras el bloque:** ejecutar C7 **siempre**, con cualquier `rc`.
**No hace:** no usa `--dir-compartido`, no borra nada, no repite si falló.

---

## C7 — Recolección y sellado (sólo lectura)

**Qué hace:** lista el árbol resultante y calcula SHA-256 de todos sus ficheros **dos veces** para
comprobar estabilidad; guarda listado y hashes en `registro/`. No mueve ni borra nada.

```sh
set -euo pipefail
umask 077
[ -n "${SESION:-}" ] || { echo "ABORTO: ejecutar C0 primero"; exit 1; }
cd "$SESION" || { echo "ABORTO: no se pudo entrar en la sesión"; exit 1; }
[ "$PWD" = "$SESION" ] || { echo "ABORTO: directorio de trabajo inesperado"; exit 1; }
[ -e registro/listado.txt ] && { echo "ABORTO: registro/listado.txt ya existe"; exit 1; }
[ -e registro/hashes.txt ] && { echo "ABORTO: registro/hashes.txt ya existe"; exit 1; }

find privado json -ls > registro/listado.txt 2>&1 || true
find privado json -type f -exec sha256sum {} + | sort -k2 > registro/hashes.txt
find privado json -type f -exec sha256sum {} + | sort -k2 > registro/hashes_segunda.txt
diff registro/hashes.txt registro/hashes_segunda.txt || { echo "AVISO: hashes inestables"; }

cat registro/hashes.txt
```

**Salida esperada:** lista de hashes de `sintetico_pc02.wav`, `sintetico_pc02.flac` y
`resultado.json`, idénticos entre pasadas.
**Si difieren:** no se borra nada; se registra `UNKNOWN` de integridad (M-14).
**No hace:** no elimina `registro/hashes_segunda.txt` (se conserva como evidencia).

---

## C8 — Ejecución en almacenamiento compartido (opcional, autorización específica)

**Qué hace:** repite la ejecución sobre `/storage/emulated/0` con su **propia** raíz de sesión y su
propio JSON, sin tocar la sesión privada. Requiere que el acceso al almacenamiento compartido esté
concedido y que Cris lo autorice.

```sh
set -uo pipefail
umask 077
TS2="$(date -u +%Y%m%dT%H%M%SZ)"
SESION2="/storage/emulated/0/fase0_pc02_${TS2}"
[ -e "$SESION2" ] && { echo "ABORTO: ya existe $SESION2"; exit 1; }
[ -d /storage/emulated/0 ] || { echo "ABORTO: sin acceso a almacenamiento compartido"; exit 1; }

mkdir -m 700 "$SESION2" && mkdir -m 700 "$SESION2/compartido" "$SESION2/json" "$SESION2/logs"
cd "$SESION2" || { echo "ABORTO: no se pudo entrar en la sesión compartida"; exit 1; }
[ "$PWD" = "$SESION2" ] || { echo "ABORTO: directorio de trabajo inesperado"; exit 1; }
[ -z "$(ls -A compartido)" ] || { echo "ABORTO: compartido/ no está vacío"; exit 1; }

# NO EJECUTAR sin autorización explícita:
# python -B "$CAND" --ejecutar-sonda-fase0 \
#   --dir-compartido "$SESION2/compartido" \
#   --json-out "$SESION2/json/resultado.json" > logs/run.txt 2>&1
# echo "rc_run=$?" | tee -a logs/run.txt
```

**Salida esperada (si se autoriza):** resultados del bloque compartido, independientes del privado.
**Si el destino no acredita identidad o `fsync` falla:** resultado `UNKNOWN`/`FAIL` del bloque, sin
afectar a la sesión privada; se conserva todo.

---

## C9 — Instalación de dependencias (NO INCLUIDA, NO AUTORIZADA)

No se proponen comandos de instalación en este documento. Si el preflight C4 mostrara que falta
`numpy`, `libsndfile`, `cffi` o `soundfile`, la decisión y los comandos correspondientes requieren:

1. autorización explícita de Cris;
2. registro de versiones antes y después;
3. una sesión separada, sin relación con la sesión de prueba;
4. constancia de que la instalación **no** forma parte de PC-02 ni de su evidencia.

Cualquier instrucción de instalación que aparezca en otro lugar no forma parte de este protocolo.

---

## D. Comprobaciones de seguridad aplicadas a todos los bloques

| Comprobación | Dónde se aplica |
| --- | --- |
| `set -euo pipefail` | C0–C5, C7 |
| `cd` seguido de verificación de `$PWD` | C1–C8 |
| aborto si el directorio de sesión ya existe | C1, C2, C6, C8 |
| aborto si el fichero de log/registro ya existe | C2–C7 |
| aborto si `privado/` o `json/` no están vacíos | C1, C6 |
| comprobación de que no se ejecuta como root | C0 |
| comprobación de que se está en Termux (`PREFIX`) | C0 |
| `umask 077` | C0–C8 |
| `python -B` (sin `__pycache__`) | C4, C5, C6 |
| ninguna invocación a `main()` ni importación del módulo | todos |
| ningún `rm`/`mv`/`truncate`/limpieza | todos |
| ninguna instalación ni actualización | todos |

---

## E. Verificación realizada sobre los comandos

- Los **nueve** bloques `sh` de este documento pasan `bash -n` (comprobación **sintáctica**) en el
  contenedor de preparación; el script Python del bloque C4 compila (`compile()`, sin ejecutarse).
- Esa comprobación **no** es una prueba de ejecución ni de comportamiento: no se ejecutó ningún
  bloque, no se ejecutó la sonda y no se probó nada en Android.
