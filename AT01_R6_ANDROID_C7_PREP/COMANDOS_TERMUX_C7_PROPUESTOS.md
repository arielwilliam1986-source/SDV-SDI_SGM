# Comandos Termux propuestos — PC-02 R6 / C7 (almacenamiento compartido)

**NO EJECUTAR B7 SIN AUTORIZACIÓN.** Los bloques B0–B6 son de preparación y preflight (sólo lectura
salvo la creación de la sesión privada y del directorio dedicado). **B7 es la ejecución de la sonda y
está bloqueado por un cerrojo explícito.** B8–B9 son auditoría de sólo lectura y clasificación.

**Orden obligatorio:** B0 → B1 → B2 → B3 → B4 → B5 → B6 → *(auditoría de Cris + autorización)* → B7 → B8 → B9.
No se salta ni se reordena ningún bloque.

**Requisitos de uso:**

- Pegar los bloques **en la misma shell** de Termux (las variables viven en ella).
- `bash` (Termux lo trae), `LC_ALL=C` para comparaciones estables.
- No hay órdenes de borrado, vaciado ni renombrado, ni redirección sobre ficheros existentes, en
  **ningún** bloque. Si algo falla, se conserva y se documenta.
- Ningún bloque usa tuberías para invocar la sonda: **no se usa `PIPESTATUS`**.

Códigos de salida de los bloques:

| Código | Significado |
| --- | --- |
| `0` | bloque OK |
| `2` | uso incorrecto (falta una variable, ruta no absoluta) |
| `3` | `NOT_READY`: precondición de entorno no satisfecha |
| `5` | colisión de nombres o fallo al crear el árbol de sesión |
| `7` | acreditación de la candidata fallida (SHA-256 o versión) |
| `9` | fallo de acceso/estructura en el almacenamiento compartido |
| `90` | ejecución de B7 sin autorización expresa |

---

## B0.0 — Fichero de rutas (acción manual del usuario, una sola vez)

La ruta de la candidata **no se inventa**: la aporta el usuario. Se escribe en un fichero privado y
se revisa antes de continuar.

```sh
# Rellenar con la ruta REAL de la candidata en el dispositivo (absoluta)
printf 'CAND=%s\n' "$HOME/ruta/real/a/sonda_pc02_soundfile_io_at01r6.py" > "$HOME/.pc02_c7_rutas.env"
chmod 600 "$HOME/.pc02_c7_rutas.env"
cat "$HOME/.pc02_c7_rutas.env"
```

> Si el fichero ya existe, **no se sobrescribe**: se edita a mano o se usa otro nombre. Este bloque
> es el único que crea algo fuera de la sesión, y es del usuario, no del protocolo.

---

## B0 — Barrera de entorno (sólo lectura)

```bash
set -u
export LC_ALL=C
abortar() { printf 'ABORTO %s: %s\n' "$1" "$2" >&2; exit "$3"; }

[ -f "$HOME/.pc02_c7_rutas.env" ] || abortar A-C7-01 "falta $HOME/.pc02_c7_rutas.env" 2
. "$HOME/.pc02_c7_rutas.env"

[ -n "${CAND:-}" ]              || abortar A-C7-01 "CAND sin definir" 2
case "$CAND" in /*) : ;; *) abortar A-C7-01 "CAND no es absoluta: $CAND" 2 ;; esac
[ -f "$CAND" ]                  || abortar A-C7-02 "CAND no es un fichero: $CAND" 2
[ -L "$CAND" ]                  && abortar A-C7-02 "CAND es un enlace: $CAND" 2

PY="${PREFIX:-}/bin/python3"
[ -x "$PY" ]                    || abortar A-C7-04 "no hay python3 en \$PREFIX/bin" 3
[ -n "${HOME:-}" ]              || abortar A-C7-01 "HOME vacío" 2
case "$HOME" in /*) : ;; *) abortar A-C7-01 "HOME no absoluta" 2 ;; esac
[ -n "${PREFIX:-}" ]            || abortar A-C7-01 "PREFIX vacío" 2

printf 'HOME=%s\nPREFIX=%s\nPY=%s\nCAND=%s\n' "$HOME" "$PREFIX" "$PY" "$CAND"
printf 'uid=%s\n' "$(id -u)"
printf 'B0=OK\n'
```

**Qué NO hace:** no escribe en disco, no importa la candidata, no crea directorios.

---

## B1 — Sesión privada nueva y exclusiva

```bash
set -u
abortar() { printf 'ABORTO %s: %s\n' "$1" "$2" >&2; exit "$3"; }

UTC="$(date -u +%Y%m%dT%H%M%SZ)"
SESION="$HOME/fase0_pc02_c7_${UTC}"

[ -e "$SESION" ] && abortar A-C7-05 "la sesión ya existe: $SESION" 5
[ -L "$SESION" ] && abortar A-C7-05 "hay un enlace con el nombre de la sesión: $SESION" 5

mkdir -m 700 "$SESION"                 || abortar A-C7-05 "no se pudo crear la sesión" 5
mkdir -m 700 "$SESION/registro"        || abortar A-C7-05 "no se pudo crear registro/" 5
mkdir -m 700 "$SESION/logs"            || abortar A-C7-05 "no se pudo crear logs/" 5
mkdir -m 700 "$SESION/control"         || abortar A-C7-05 "no se pudo crear control/" 5
mkdir -m 700 "$SESION/json"            || abortar A-C7-05 "no se pudo crear json/" 5

# Verificación de tipos y de que json/ queda VACÍO (la sonda lo exige para --json-out)
"$PY" - "$SESION" <<'PY' || exit 5
import os, stat, sys
base = sys.argv[1]
for n in ("registro", "logs", "control", "json"):
    p = os.path.join(base, n)
    st = os.lstat(p)
    assert stat.S_ISDIR(st.st_mode) and not stat.S_ISLNK(st.st_mode), p
with os.scandir(os.path.join(base, "json")) as it:
    assert next(it, None) is None, "json/ debe estar vacío"
print("estructura=OK")
PY

printf 'sesion=%s\nbase_documental=b9c5b9e43320b39a1fb129c7d59e21df647976b7\ncreada_utc=%s\n' \
       "$SESION" "$(date -u +%Y-%m-%dT%H:%M:%SZ)" > "$SESION/registro/sesion.txt"
printf 'SESION=%s\nB1=OK\n' "$SESION"
```

---

## B2 — Acreditación de la candidata (sólo lectura)

```bash
set -u
abortar() { printf 'ABORTO %s: %s\n' "$1" "$2" >&2; exit "$3"; }
[ -n "${SESION:-}" ] || abortar A-C7-06 "SESION sin definir (ejecutar B1)" 2

ENTRADA="$SESION/registro/entrada.txt"
[ -e "$ENTRADA" ] && abortar A-C7-06 "entrada.txt ya existe" 5

"$PY" - "$CAND" "$ENTRADA" <<'PY' || exit 7
import hashlib, os, re, sys
cand, salida = sys.argv[1], sys.argv[2]
data = open(cand, "rb").read()
sha = hashlib.sha256(data).hexdigest()
blob = hashlib.sha1(("blob %d\0" % len(data)).encode()).hexdigest()
src = data.decode("utf-8", "replace")
m = re.search(r'^PROBE_VERSION = "([^"]+)"', src, re.M)
ver = m.group(1) if m else "(no encontrada)"
esperado_sha = "cef96275a0f644549cb7412169e3986c699c034f5b4acfaf62f54b856044709f"
esperado_blob = "b986cf3d8c04349bd1128c85fd68ef16e2df0a56"
esperado_ver = "1.5.2-at01r6"
lineas = [
    f"candidata={cand}",
    f"bytes={len(data)}",
    f"sha256={sha}",
    f"sha256_esperado={esperado_sha}",
    f"sha256_match={sha == esperado_sha}",
    f"git_blob={blob}",
    f"git_blob_esperado={esperado_blob}",
    f"git_blob_match={blob == esperado_blob}",
    f"probe_version={ver}",
    f"probe_version_esperada={esperado_ver}",
    f"probe_version_match={ver == esperado_ver}",
]
open(salida, "x", encoding="utf-8").write("\n".join(lineas) + "\n")
print("\n".join(lineas))
ok = sha == esperado_sha and blob == esperado_blob and ver == esperado_ver
sys.exit(0 if ok else 7)
PY

printf 'B2=OK\n'
```

> Si el SHA-256 o la versión no coinciden: **detenerse** (A-C7-03). No se corrige, no se descarga otra
> copia, no se sigue.

---

## B3 — Preflight del dispositivo (sólo lectura + registro)

```bash
set -u
abortar() { printf 'ABORTO %s: %s\n' "$1" "$2" >&2; exit "$3"; }
[ -n "${SESION:-}" ] || abortar A-C7-06 "SESION sin definir" 2

PRE="$SESION/logs/preflight.txt"
[ -e "$PRE" ] && abortar A-C7-07 "preflight.txt ya existe" 5

{
  printf 'utc=%s\n' "$(date -u +%Y-%m-%dT%H:%M:%SZ)"
  printf 'uname_s=%s\n' "$(uname -s 2>/dev/null || echo NO_DISPONIBLE)"
  printf 'uname_m=%s\n' "$(uname -m 2>/dev/null || echo NO_DISPONIBLE)"
  printf 'android_release=%s\n' "$(getprop ro.build.version.release 2>/dev/null || echo NO_DISPONIBLE)"
  printf 'android_sdk=%s\n' "$(getprop ro.build.version.sdk 2>/dev/null || echo NO_DISPONIBLE)"
  printf 'dispositivo=%s\n' "$(getprop ro.product.model 2>/dev/null || echo NO_DISPONIBLE)"
  printf 'termux_version=%s\n' "${TERMUX_VERSION:-NO_DEFINIDA}"
  printf 'uid=%s\n' "$(id -u)"
  printf 'home=%s\n' "$HOME"
  printf 'prefix=%s\n' "$PREFIX"
  printf 'python=%s\n' "$("$PY" -c 'import sys;print(sys.version.split()[0])')"
  printf 'espacio_compartido=%s\n' "$(df -h /storage/emulated/0 2>/dev/null | tail -1 || echo NO_DISPONIBLE)"
  printf 'punto_montaje_compartido=%s\n' "$(mount 2>/dev/null | grep ' /storage/emulated ' | head -1 || echo NO_DISPONIBLE)"
} > "$PRE" 2>&1

# Comprobación de coherencia mínima (no se asume nada del compartido aquí)
grep -q '^android_sdk=' "$PRE" || abortar A-C7-07 "sin datos de Android en preflight" 3
printf 'B3=OK (%s)\n' "$PRE"
```

---

## B4 — Preflight de dependencias y capacidades (sólo lectura)

```bash
set -u
abortar() { printf 'ABORTO %s: %s\n' "$1" "$2" >&2; exit "$3"; }
[ -n "${SESION:-}" ] || abortar A-C7-06 "SESION sin definir" 2

DEP="$SESION/logs/dependencias.txt"
[ -e "$DEP" ] && abortar A-C7-08 "dependencias.txt ya existe" 5

"$PY" - "$DEP" <<'PY' || exit 3
import os, sys
salida = sys.argv[1]
lineas = []
lineas.append("python=%s" % sys.version.split()[0])
try:
    import numpy
    lineas.append("numpy=%s" % numpy.__version__)
except Exception as exc:
    lineas.append("numpy=ERROR:%s" % exc)
try:
    import soundfile
    lineas.append("soundfile=%s" % soundfile.__version__)
    lineas.append("libsndfile=%s" % soundfile.__libsndfile_version__)
except Exception as exc:
    lineas.append("soundfile=ERROR:%s" % exc)
try:
    import cffi
    lineas.append("cffi=%s" % cffi.__version__)
except Exception as exc:
    lineas.append("cffi=ERROR:%s" % exc)
lineas.append("isfifo_soportado=%s" % hasattr(os, "mkfifo"))
lineas.append("O_DIRECTORY=%s" % hasattr(os, "O_DIRECTORY"))
lineas.append("O_NOFOLLOW=%s" % hasattr(os, "O_NOFOLLOW"))
lineas.append("O_PATH=%s" % hasattr(os, "O_PATH"))
texto = "\n".join(lineas) + "\n"
open(salida, "x", encoding="utf-8").write(texto)
print(texto, end="")
PY

# Nada de audio: sólo versiones y capacidades de flags.
printf 'B4=OK (%s)\n' "$DEP"
```

> Este bloque **importa** `numpy`, `soundfile` y `cffi` para leer versiones. No abre ningún fichero de
> audio, no sintetiza nada y no ejecuta la sonda.

---

## B5 — Directorio dedicado en el almacenamiento compartido

Crea **sólo** lo necesario: la carpeta `fase0_pc02_c7_<UTC>/` y dentro `compartido/`, que debe quedar
**vacía** para la sonda. No se crean ficheros de prueba dentro (contaminarían el destino) y **no se
borra nada**: la creación exitosa es la propia prueba de escritura.

```bash
set -u
abortar() { printf 'ABORTO %s: %s\n' "$1" "$2" >&2; exit "$3"; }
[ -n "${SESION:-}" ] || abortar A-C7-06 "SESION sin definir" 2
[ -d /storage/emulated/0 ] || abortar A-C7-09 "no existe /storage/emulated/0" 9

SHARED_ROOT="/storage/emulated/0/fase0_pc02_c7_${UTC}"
SHARED_DIR="$SHARED_ROOT/compartido"

[ -e "$SHARED_ROOT" ] && abortar A-C7-10 "ya existe $SHARED_ROOT" 9
[ -L "$SHARED_ROOT" ] && abortar A-C7-10 "enlace con nombre de sesión compartida" 9

mkdir "$SHARED_ROOT"   || abortar A-C7-11 "mkdir rechazado en la raíz compartida (posible EACCES)" 9
mkdir "$SHARED_DIR"    || abortar A-C7-11 "mkdir rechazado en compartido/ (posible EACCES)" 9

"$PY" - "$SHARED_DIR" "$SESION/control/compartido_pre.txt" <<'PY' || exit 9
import errno, hashlib, os, stat, sys
ruta, salida = sys.argv[1], sys.argv[2]
lineas = [f"ruta={ruta}"]
try:
    st = os.lstat(ruta)
except OSError as exc:
    lineas.append(f"lstat_errno={exc.errno} ({errno.errorcode.get(exc.errno, '?')})")
    lineas.append("lstat_error=%s" % exc.strerror)
    open(salida, "x", encoding="utf-8").write("\n".join(lineas) + "\n")
    print("\n".join(lineas))
    sys.exit(9)
lineas.append(f"islink={stat.S_ISLNK(st.st_mode)}")
lineas.append(f"isdir={stat.S_ISDIR(st.st_mode)}")
lineas.append(f"st_dev={st.st_dev}")
lineas.append(f"st_ino={st.st_ino}")
lineas.append(f"mode={oct(stat.S_IMODE(st.st_mode))}")
try:
    with os.scandir(ruta) as it:
        entradas = [e.name for e in it]
    lineas.append(f"n_entradas={len(entradas)}")
    lineas.append(f"vacio={len(entradas) == 0}")
except OSError as exc:
    lineas.append(f"scandir_errno={exc.errno} ({errno.errorcode.get(exc.errno, '?')})")
lineas.append(f"access_r={os.access(ruta, os.R_OK)}")
lineas.append(f"access_w={os.access(ruta, os.W_OK)}")
lineas.append(f"access_x={os.access(ruta, os.X_OK)}")
open(salida, "x", encoding="utf-8").write("\n".join(lineas) + "\n")
print("\n".join(lineas))
PY

grep -q '^vacio=True' "$SESION/control/compartido_pre.txt" || abortar A-C7-12 "compartido/ no está vacío" 9
grep -q '^islink=False' "$SESION/control/compartido_pre.txt" || abortar A-C7-12 "compartido/ es un enlace" 9
grep -q '^isdir=True'   "$SESION/control/compartido_pre.txt" || abortar A-C7-12 "compartido/ no es directorio" 9

printf 'SHARED_ROOT=%s\nSHARED_DIR=%s\nB5=OK\n' "$SHARED_ROOT" "$SHARED_DIR"
```

> `os.access` es **orientativo**: los permisos efectivos del FUSE no se deducen de los bits. La prueba
> real es que `mkdir` de `fase0_pc02_c7_<UTC>` y de `compartido/` haya funcionado y que `scandir`
> enumere. Un `EACCES` en cualquiera de estos pasos es **FAIL_ACCESO**, nunca «no existe».

---

## B6 — Modo planificación (`--plan`): NO ejecuta la sonda

```bash
set -u
abortar() { printf 'ABORTO %s: %s\n' "$1" "$2" >&2; exit "$3"; }
[ -n "${SESION:-}" ] || abortar A-C7-06 "SESION sin definir" 2
[ -e "$SESION/logs/plan.txt" ] && abortar A-C7-13 "plan.txt ya existe" 5

set +e
"$PY" "$CAND" --plan > "$SESION/logs/plan.txt" 2> "$SESION/logs/plan_err.txt"
rc_plan=$?
set -e
printf 'rc_plan=%s\n' "$rc_plan" > "$SESION/logs/plan_rc.txt"

"$PY" - "$SESION/logs/plan.txt" "$rc_plan" <<'PY' || exit 3
import json, sys
texto = open(sys.argv[1], encoding="utf-8").read()
rc = int(sys.argv[2])
d = json.loads(texto)
assert rc == 0, "rc_plan != 0"
assert d["status"] == "NOT_EXECUTED", d["status"]
assert d["probe_version"] == "1.5.2-at01r6", d["probe_version"]
a = d["h3_anchor"]
assert a["root_slash_used"] is False
ops = " ".join(d["operations_if_authorized"]).lower()
assert "abrir '/'" not in ops
print("plan=OK status=NOT_EXECUTED version=%s" % d["probe_version"])
PY

printf 'B6=OK\n'
```

---

## B7 — Ejecución futura de C7 (BLOQUEADO: requiere autorización)

> **NO EJECUTAR sin auditoría de Cris y autorización expresa del usuario.**
> Se invoca la sonda **sólo** con `--dir-compartido`. **No** se pasa `--dir-privado`: el dominio
> privado ya fue evaluado en C6 y no se repite.

```bash
set -u
abortar() { printf 'ABORTO %s: %s\n' "$1" "$2" >&2; exit "$3"; }

: "${C7_AUTORIZADO:-}" || abortar A-C7-00 "falta autorización: export C7_AUTORIZADO=SI" 90
[ "$C7_AUTORIZADO" = "SI" ] || abortar A-C7-00 "valor no válido en C7_AUTORIZADO" 90

[ -n "${SESION:-}" ] && [ -n "${SHARED_DIR:-}" ] || abortar A-C7-06 "faltan SESION/SHARED_DIR" 2
for f in registro/sesion.txt registro/entrada.txt logs/preflight.txt \
         logs/dependencias.txt logs/plan.txt logs/plan_rc.txt; do
  [ -f "$SESION/$f" ] || abortar A-C7-14 "falta evidencia previa: $f" 3
done
grep -q '^sha256_match=True'    "$SESION/registro/entrada.txt" || abortar A-C7-03 "candidata no acreditada" 7
grep -q '^vacio=True'           "$SESION/control/compartido_pre.txt" || abortar A-C7-12 "compartido no vacío" 9
[ -e "$SESION/json/resultado.json" ] && abortar A-C7-15 "ya existe json/resultado.json" 5
[ -e "$SESION/logs/run.txt" ]        && abortar A-C7-15 "ya existe logs/run.txt" 5

JSON="$SESION/json/resultado.json"

set +e
"$PY" "$CAND" --ejecutar-sonda-fase0 --dir-compartido "$SHARED_DIR" --json-out "$JSON" \
      > "$SESION/logs/run.txt" 2> "$SESION/logs/run_err.txt"
rc_run=$?
set -e

printf 'rc_run=%s\nrc_plan=%s\ndir_compartido=%s\njson_out=%s\n' \
       "$rc_run" "$(sed -n 's/^rc_plan=//p' "$SESION/logs/plan_rc.txt")" \
       "$SHARED_DIR" "$JSON" > "$SESION/logs/run_rc.txt"

printf 'B7 terminado rc_run=%s (stdout en logs/run.txt, stderr en logs/run_err.txt)\n' "$rc_run"
```

**Propiedades de este bloque:**

- **sin tuberías** ⇒ no hay `PIPESTATUS`, no se pierde ningún código y no se usa `|| true`;
- `$?` se captura **inmediatamente** y se escribe **sin normalizar**;
- `stdout` y `stderr` quedan en ficheros distintos;
- si el proceso se interrumpe, los ficheros ya creados **se conservan**.

---

## B8 — Auditoría posterior (sólo lectura)

```bash
set -u
abortar() { printf 'ABORTO %s: %s\n' "$1" "$2" >&2; exit "$3"; }
[ -f "$SESION/json/resultado.json" ] || abortar A-C7-16 "no hay JSON que auditar" 3

"$PY" - "$SESION" <<'PY'
import errno, hashlib, json, os, stat, sys
sesion = sys.argv[1]
fallos, lineas = [], []

def add(t):
    lineas.append(t)

json_path = os.path.join(sesion, "json", "resultado.json")
rc_run = None
for ln in open(os.path.join(sesion, "logs", "run_rc.txt"), encoding="utf-8"):
    if ln.startswith("rc_run="):
        rc_run = int(ln.split("=", 1)[1].strip())
add(f"rc_run={rc_run}")

try:
    d = json.load(open(json_path, encoding="utf-8"))
except Exception as exc:
    add(f"json_no_parseable={type(exc).__name__}: {exc}")
    open(os.path.join(sesion, "control", "auditoria.txt"), "x", encoding="utf-8").write(
        "\n".join(lineas) + "\nAUDITORIA=UNKNOWN\n")
    print("\n".join(lineas)); print("AUDITORIA=UNKNOWN"); sys.exit(4)

add(f"probe_version={d.get('probe_version')}")
add(f"status_global={d.get('status')}")
add(f"cleanup_policy={d.get('cleanup_policy')}")
add(f"winner_declared={d.get('locations', {}).get('android_compartido', {}).get('winner_declared')}")

if d.get("status") != "PASS":
    fallos.append(f"status_global={d.get('status')}")
if d.get("probe_version") != "1.5.2-at01r6":
    fallos.append("probe_version distinta")
if d.get("cleanup_policy") != "MANUAL_ONLY_CONSERVED_FOR_INSPECTION":
    fallos.append("cleanup_policy distinta")

loc = d.get("locations", {})
priv = loc.get("termux_privado", {})
comp = loc.get("android_compartido", {})
add(f"termux_privado_status={priv.get('status')}")
add(f"android_compartido_status={comp.get('status')}")
if priv.get("status") != "NOT_EXECUTED":
    fallos.append("termux_privado no está NOT_EXECUTED: C7 no debe ejecutar privado")
if comp.get("status") != "PASS":
    fallos.append(f"android_compartido={comp.get('status')}")

h3 = comp.get("h3_destination_validation") or {}
for k, esperado in (("status", "PASS"),
                    ("strategy", "anclaje_privado_descenso_relativo"),
                    ("root_slash_used", False),
                    ("symlinks_followed", False),
                    ("destination_identity_confirmed", True),
                    ("empty_dir_confirmed", True)):
    add(f"h3_{k}={h3.get(k)}")
    if h3.get(k) != esperado:
        fallos.append(f"h3.{k}={h3.get(k)} (esperado {esperado})")

for fmt in ("WAV", "FLAC"):
    bf = (comp.get("by_format") or {}).get(fmt) or {}
    add(f"{fmt}_container_status={bf.get('container_status')}")
    if bf.get("container_status") != "PASS":
        fallos.append(f"{fmt} container_status={bf.get('container_status')}")
    for alt in ("B1", "B2"):
        st = (bf.get(alt) or {}).get("status")
        add(f"{fmt}_{alt}_status={st}")
        if st != "PASS":
            fallos.append(f"{fmt} {alt} status={st}")
    ref = bf.get("independent_reference") or {}
    dif = ref.get("cross_check_max_abs_diff")
    add(f"{fmt}_cross_check_max_abs_diff={dif}")
    if dif != 0.0:
        fallos.append(f"{fmt} cross_check_max_abs_diff={dif}")

def sha256(p):
    h = hashlib.sha256()
    with open(p, "rb") as fh:
        for c in iter(lambda: fh.read(65536), b""):
            h.update(c)
    return h.hexdigest()

for art in comp.get("generated_artifacts") or []:
    p = art.get("path")
    try:
        st = os.lstat(p)
    except OSError as exc:
        fallos.append(f"artefacto inaccesible {p} errno={exc.errno} ({errno.errorcode.get(exc.errno,'?')})")
        continue
    tipo = "dir" if stat.S_ISDIR(st.st_mode) else ("file" if stat.S_ISREG(st.st_mode) else "otro")
    add(f"artefacto={p} tipo={tipo} st_dev={st.st_dev} st_ino={st.st_ino} size={st.st_size}")
    if art.get("st_dev") is not None and int(art["st_dev"]) != int(st.st_dev):
        fallos.append(f"st_dev distinto en {p}")
    if art.get("st_ino") is not None and int(art["st_ino"]) != int(st.st_ino):
        fallos.append(f"st_ino distinto en {p}")
    if tipo == "file":
        h = sha256(p)
        add(f"  sha256={h}")
        if art.get("sha256") and art["sha256"] != h:
            fallos.append(f"sha256 distinto en {p}")
        if art.get("st_size") is not None and int(art["st_size"]) != int(st.st_size):
            fallos.append(f"size distinta en {p}")

add("AUDITORIA=OK" if not fallos else "AUDITORIA=FAIL")
for f in fallos:
    add(f"  fallo: {f}")
texto = "\n".join(lineas) + "\n"
open(os.path.join(sesion, "control", "auditoria.txt"), "x", encoding="utf-8").write(texto)
print(texto, end="")
sys.exit(0 if not fallos else 1)
PY
```

> Este bloque **no modifica nada** en el compartido: sólo `lstat`, `open(...,'rb')` y `hashlib`.

---

## B9 — Clasificación y cierre (no borra nada)

```bash
set -u
AUD="$SESION/control/auditoria.txt"
ESTADO="$SESION/registro/estado_c7.txt"
[ -e "$ESTADO" ] && { printf 'ABORTO A-C7-17: estado_c7.txt ya existe\n' >&2; exit 5; }

if   grep -q '^AUDITORIA=OK'    "$AUD"; then C7="PASS"
elif grep -q '^AUDITORIA=FAIL'  "$AUD"; then C7="FAIL"
else C7="UNKNOWN"
fi

{
  printf 'clasificacion=%s\n' "$C7"
  printf 'rc_run=%s\n' "$(sed -n 's/^rc_run=//p' "$SESION/logs/run_rc.txt")"
  printf 'json=%s\n' "$SESION/json/resultado.json"
  printf 'auditoria=%s\n' "$AUD"
  printf 'sesion=%s\n' "$SESION"
  printf 'compartido=%s\n' "$SHARED_DIR"
  printf 'conservacion=MANUAL_ONLY_CONSERVED_FOR_INSPECTION\n'
  printf 'utc=%s\n' "$(date -u +%Y-%m-%dT%H:%M:%SZ)"
  printf 'nota=no se ha borrado ni renombrado nada; la limpieza es manual y posterior\n'
} > "$ESTADO"

cat "$ESTADO"
case "$C7" in
  PASS) exit 0 ;;
  FAIL) exit 1 ;;
  *)    exit 4 ;;
esac
```

---

## Anexo A — Retomar la sesión en otra shell

```bash
export SESION="$(ls -d "$HOME"/fase0_pc02_c7_* 2>/dev/null | tail -1)"
printf 'SESION=%s\n' "$SESION"
ls -la "$SESION" "$SESION/logs" "$SESION/control"
```

> Verificar **manualmente** que es la sesión correcta antes de continuar. `ls` no crea nada.

## Anexo B — Comprobación final del paquete (antes de cerrar C7)

```bash
printf '%s\n' '--- evidencias obligatorias ---'
for f in registro/sesion.txt registro/entrada.txt registro/estado_c7.txt \
         logs/preflight.txt logs/dependencias.txt logs/plan.txt logs/plan_rc.txt \
         logs/run.txt logs/run_err.txt logs/run_rc.txt \
         json/resultado.json control/compartido_pre.txt control/auditoria.txt; do
  if [ -f "$SESION/$f" ]; then printf 'OK      %s\n' "$f"; else printf 'FALTA   %s\n' "$f"; fi
done
```

## Anexo C — Lo que estos comandos NO hacen

- No ejecutan la sonda fuera de B7, y B7 exige `C7_AUTORIZADO=SI`.
- No pasan `--dir-privado`: el dominio privado no se repite.
- No crean WAV ni FLAC: los crea la sonda en B7, si se autoriza.
- No procesan audio, no abren música, no invocan motores SDV/SDI.
- No borran, mueven ni renombran nada.
- No escriben en el compartido nada que no sea la carpeta dedicada (B5) y, tras B7, los artefactos de
  la sonda.
