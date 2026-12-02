#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
PRUEBAS_SINTETICAS_C1_C2_C3_R7.py — pruebas sintéticas de AT-01-R6-C7-PREP-R7 (C1, C2, C3).

Qué hace y qué NO hace
----------------------
C1 — Propagación de CAND y PY desde B0 hasta B7.
     Ejecuta los bloques de shell B0.0 y B0 extraídos de COMANDOS_TERMUX_C7_PROPUESTOS.md en un
     shell limpio (entorno mínimo: sin CAND ni PY heredadas; HOME y PREFIX temporales, con
     $PREFIX/bin/python3 apuntando al intérprete de esta prueba) y comprueba qué ve un proceso hijo
     Python mediante las MISMAS líneas de la barrera de B7 que leen el entorno (helpers y
     P-01…P-04, extraídas del documento). NO ejecuta el bloque bash de B7, NO invoca la sonda,
     NO crea la sesión, NO escribe en /storage/emulated/0.
     Escenarios: entorno limpio; B0 ANTERIOR (git show <base>, defecto reproducido); B0 corregido
     desde shell limpio; sin configuración; configuración con CAND inexistente; valores heredados
     accidentalmente con configuración válida; configuración sin CAND con valores heredados
     (el B0 anterior los aceptaba); y la guardia de B7 («pegar B0 en esta misma shell»).
C2 — Raíz compartida validada antes de crear nada.
     Ejecuta el cuerpo Python de B5 extraído del documento, con la única línea `raiz = ...`
     sustituida por un directorio temporal aislado (se comprueba que el cuerpo resultante ya no
     contiene la ruta real). Escenarios: cuerpo ANTERIOR sobre una raíz-enlace (defecto
     reproducido: crea a través del enlace); raíz válida; raíz enlace; antecesor enlace;
     sustitución durante el recorrido (primitiva O_NOFOLLOW; carrera simulada dentro del recorrido;
     creación anclada al descriptor); nodo existente como enlace; raíz inexistente. En cada rechazo
     se compara una instantánea del árbol temporal antes/después (ninguna escritura).
C3 — Comprobación documental del intervalo de códigos en MATRIZ_PRECONDICIONES_Y_ABORTO_C7.md.
SINTAXIS — bash -n de los bloques B0 y B5 extraídos y ast.parse de los cuerpos Python embebidos
     (B5 y hash_f de B0) y del segmento de B7 usado por C1. No se ejecuta el protocolo operativo.

Requisitos: Linux (o POSIX con dir_fd, O_NOFOLLOW y fstatat), bash, python3 >= 3.6. `git` es
opcional: sólo sirve para reproducir el comportamiento ANTERIOR (base bf14d894…); sin git esos
escenarios constan como NO_VERIFICADO y no cuentan como fallo.
Salida: una línea por comprobación (estado | id | esperado | observado), evidencias abreviadas y un
resumen. Código de salida 0 sólo si todas las comprobaciones pasan. C7: NOT_EXECUTED.
"""

import ast
import errno
import os
import platform
import re
import shutil
import stat
import subprocess
import sys
import tempfile

PAQUETE = os.path.dirname(os.path.abspath(__file__))
DOC = os.path.join(PAQUETE, "COMANDOS_TERMUX_C7_PROPUESTOS.md")
MATRIZ = os.path.join(PAQUETE, "MATRIZ_PRECONDICIONES_Y_ABORTO_C7.md")
REPO = os.path.dirname(PAQUETE)
RUTA_DOC = "AT01_R6_ANDROID_C7_PREP_R6/COMANDOS_TERMUX_C7_PROPUESTOS.md"
BASE_R7 = "bf14d894a4cff2cecb611d9a85b8ffa44d1f7e49"   # commit base de la misión R7 (estado ANTERIOR)
RUTA_REAL = "/storage/emulated/0"                        # sólo como patrón a sustituir; nunca se toca
UTC = "20261202T000000Z"
NODO = "fase0_pc02_c7_%s" % UTC
BASH = "bash"
SYS_PY = sys.executable

RESULTADOS = []
TMP = None


# ----------------------------------------------------------------------------------------------
# utilidades
# ----------------------------------------------------------------------------------------------
def registrar(id_, esperado, observado, ok):
    RESULTADOS.append((id_, bool(ok)))
    print("[%s] %s\n       esperado:  %s\n       observado: %s" % ("PASS" if ok else "FAIL", id_, esperado, observado))


def bloque_bash(texto, prefijo_encabezado):
    """Bloque ```bash … ``` que sigue al encabezado que empieza por `prefijo_encabezado`."""
    L = texto.split("\n")
    idx = [i for i, ln in enumerate(L) if ln.startswith(prefijo_encabezado)]
    if len(idx) != 1:
        raise SystemExit("encabezado %r: %d apariciones" % (prefijo_encabezado, len(idx)))
    fb = next(j for j in range(idx[0], len(L)) if L[j] == "```bash")
    fe = next(j for j in range(fb + 1, len(L)) if L[j] == "```")
    return "\n".join(L[fb + 1:fe])


def cuerpo_python(bloque):
    """Primer heredoc <<'PY' … PY del bloque."""
    L = bloque.split("\n")
    ini = next(j for j, ln in enumerate(L) if ln.endswith("<<'PY'"))
    fin = next(j for j in range(ini + 1, len(L)) if L[j] == "PY")
    return "\n".join(L[ini + 1:fin])


def sustituir_una(texto, viejo, nuevo, etiqueta):
    n = texto.count(viejo)
    if n != 1:
        raise SystemExit("%s: esperaba 1 aparición de %r y hay %d" % (etiqueta, viejo, n))
    return texto.replace(viejo, nuevo)


def doc_anterior():
    """Contenido del documento en el commit base (para reproducir el comportamiento ANTERIOR)."""
    try:
        r = subprocess.run(["git", "show", "%s:%s" % (BASE_R7, RUTA_DOC)], cwd=REPO,
                           capture_output=True, text=True, encoding="utf-8")
    except (OSError, ValueError):
        return None
    if r.returncode != 0:
        return None
    return r.stdout


def shell(env, script, cwd=None):
    return subprocess.run([BASH, "--noprofile", "--norc", "-c", script], env=env, cwd=cwd or TMP,
                          capture_output=True, text=True, encoding="utf-8")


def entorno_limpio(home, prefix, extra=None):
    env = {"HOME": home, "PREFIX": prefix, "PATH": os.environ.get("PATH", "/usr/bin:/bin"), "LC_ALL": "C"}
    if extra:
        env.update(extra)
    return env


def preparar_prefix(prefix):
    os.makedirs(os.path.join(prefix, "bin"))
    enlace = os.path.join(prefix, "bin", "python3")
    if not os.path.exists(enlace):
        os.symlink(SYS_PY, enlace)


def parse_kv(texto):
    d = {}
    for ln in texto.splitlines():
        if "=" in ln:
            k, v = ln.split("=", 1)
            d.setdefault(k, v)
    return d


def instantanea(raiz):
    """Conjunto de (ruta_relativa, tipo) de todo el árbol bajo `raiz`, sin seguir enlaces."""
    out = set()
    for base, dirs, files in os.walk(raiz, followlinks=False):
        for n in dirs + files:
            p = os.path.join(base, n)
            st = os.lstat(p)
            tipo = "enlace" if stat.S_ISLNK(st.st_mode) else ("dir" if stat.S_ISDIR(st.st_mode) else "fichero")
            out.add((os.path.relpath(p, raiz), tipo))
    return out


# ----------------------------------------------------------------------------------------------
# C1 — CAND y PY: B0 → B7
# ----------------------------------------------------------------------------------------------
def segmento_b7_entorno(cuerpo_b7):
    """Helpers (emit/fallo/sha/regular) + líneas P-01…P-04 de la barrera de B7, tal cual en el documento,
    con un mínimo envoltorio para imprimirlas. No incluye nada de la invocación de la sonda."""
    L = cuerpo_b7.split("\n")
    a = next(j for j, ln in enumerate(L) if ln.startswith("def emit("))
    b = next(j for j, ln in enumerate(L) if ln.startswith('emit("bloque", "B7")'))
    c = next(j for j, ln in enumerate(L) if ln.startswith("# --- precondiciones de B0, re-verificadas en vivo ---"))
    d = next(j for j, ln in enumerate(L) if ln.startswith("# --- registros B1..B6 y sus evidencias ---"))
    pre = ["import errno, hashlib, os, stat, sys", "lineas = []", "fallos = []", "aborto = []"]
    post = ['print("\\n".join(lineas))',
            'print("\\n".join(ln.split("=", 1)[1] for ln in lineas if ln.startswith("precondicion=")))',
            'print("FALLOS=" + "; ".join(fallos))',
            'print("CAND_entorno=" + os.environ.get("CAND", "<AUSENTE>"))',
            'print("PY_entorno=" + os.environ.get("PY", "<AUSENTE>"))',
            'sys.exit(0 if not fallos else int(aborto[0].split("-")[-1]))']
    return "\n".join(pre + L[a:b] + L[c:d] + post)


HIFO_HIJO = "PYEOF_HIJO_C1"


def ejecutar_b0_y_hijo(doc_texto, home, prefix, extra_env=None, b0_block=None):
    """Ejecuta B0 (del documento o `b0_block`) en un shell limpio y, en la MISMA shell, un proceso hijo
    con el segmento de entorno de B7. Devuelve (rc, stdout, stderr)."""
    b0 = b0_block if b0_block is not None else bloque_bash(doc_texto, "## B0 — Barrera de entorno")
    seg = segmento_b7_entorno(cuerpo_python(bloque_bash(doc_texto, "## B7 — Única invocación")))
    script = b0 + "\n" + '"$PY" - <<\'%s\'\n%s\n%s\nprintf "rc_hijo=%%s\\n" "$?"\n' % (HIFO_HIJO, seg, HIFO_HIJO)
    return shell(entorno_limpio(home, prefix, extra_env), script)


def ejecutar_b0_0(doc_texto, home, prefix, candidata):
    b00 = bloque_bash(doc_texto, "## B0.0 — Fichero de rutas")
    b00 = sustituir_una(b00, "candidata = r'/ruta/real/a/sonda_pc02_soundfile_io_at01r6.py'",
                        "candidata = r'%s'" % candidata, "B0.0 candidata")
    return shell(entorno_limpio(home, prefix), b00)


def c1(doc, doc_old, candidata, candidata_real):
    print("\n== C1 — propagación de CAND y PY (B0 → B7), en shell limpio ==")
    print("   intérprete de la prueba: %s | bash: %s | candidata de prueba: %s (%s)"
          % (SYS_PY, shell({"PATH": os.environ["PATH"]}, "bash --version | head -1").stdout.strip(),
             candidata, "copia de la candidata real" if candidata_real else "fichero de relleno"))

    # C1-0 entorno limpio: sin CAND ni PY heredadas
    home = os.path.join(TMP, "c1_0_home"); prefix = os.path.join(TMP, "c1_0_prefix")
    os.makedirs(home); preparar_prefix(prefix)
    r = shell(entorno_limpio(home, prefix), 'env | grep -E "^(CAND|PY)=" || echo ENTORNO_SIN_CAND_PY')
    registrar("C1-0 entorno limpio sin CAND/PY heredadas", "ENTORNO_SIN_CAND_PY", r.stdout.strip(),
              "ENTORNO_SIN_CAND_PY" in r.stdout)

    # C1-1 ANTES: B0 del commit base no exporta → el proceso hijo (líneas de B7) no ve CAND ni PY
    if doc_old is not None:
        home = os.path.join(TMP, "c1_1_home"); prefix = os.path.join(TMP, "c1_1_prefix")
        os.makedirs(home); preparar_prefix(prefix)
        r0 = ejecutar_b0_0(doc_old, home, prefix, candidata)
        r = ejecutar_b0_y_hijo(doc_old, home, prefix, b0_block=bloque_bash(doc_old, "## B0 — Barrera de entorno"))
        kv = parse_kv(r.stdout)
        obs = "B0 rc=%d B0=OK:%s | hijo rc=%s P-02=%s P-04=%s %s %s FALLOS=%s" % (
            r.returncode, "B0=OK" in r.stdout, kv.get("rc_hijo"),
            kv.get("P-02"), kv.get("P-04"), kv.get("CAND_entorno"),
            kv.get("PY_entorno"), kv.get("FALLOS", "")[:90])
        registrar("C1-1 ANTES (B0 de bf14d894): B7 no recibe CAND/PY en shell limpio",
                 "B0=OK pero P-02=FAIL y P-04=FAIL (A-C7-02/A-C7-04) en el hijo", obs,
                 r0.returncode == 0 and "B0=OK" in r.stdout and kv.get("P-02") == "FAIL"
                 and kv.get("P-04") == "FAIL" and "A-C7-02" in kv.get("FALLOS", "")
                 and "A-C7-04" in kv.get("FALLOS", ""))
    else:
        print("[NO_VERIFICADO] C1-1 ANTES: git no disponible")

    # C1-2 DESPUÉS: shell limpio, B0.0 → B0 corregido → el hijo ve exactamente los valores de B0
    home = os.path.join(TMP, "c1_2_home"); prefix = os.path.join(TMP, "c1_2_prefix")
    os.makedirs(home); preparar_prefix(prefix)
    r0 = ejecutar_b0_0(doc, home, prefix, candidata)
    cfg = os.path.join(home, ".pc02_c7_rutas.env")
    modo = oct(stat.S_IMODE(os.lstat(cfg).st_mode)) if os.path.exists(cfg) else "AUSENTE"
    r = ejecutar_b0_y_hijo(doc, home, prefix)
    kv = parse_kv(r.stdout)
    kv0 = parse_kv(r0.stdout)
    py_b0 = kv.get("PY")
    esperado_rc_hijo = "0" if candidata_real else "7"   # sin la candidata real, P-38 (SHA) falla: ajeno a C1
    obs = "B0.0 rc=%d creado=%s modo=%s | B0 rc=%d %s | hijo rc=%s P-01=%s P-02=%s P-03=%s P-04=%s | CAND_entorno=%s | PY_entorno=%s" % (
        r0.returncode, kv0.get("creado", "NO").split("/")[-1], modo,
        r.returncode, "B0=OK" in r.stdout, kv.get("rc_hijo"), kv.get("P-01"),
        kv.get("P-02"), kv.get("P-03"), kv.get("P-04"),
        kv.get("CAND_entorno"), kv.get("PY_entorno"))
    ok = (r0.returncode == 0 and os.path.exists(cfg) and modo == "0o600"
          and open(cfg, encoding="utf-8").read() == "CAND=%s\n" % candidata
          and r.returncode == 0 and "B0=OK" in r.stdout and kv.get("rc_hijo") == esperado_rc_hijo
          and kv.get("P-01") == "PASS" and kv.get("P-02") == "PASS"
          and kv.get("P-03") == "PASS" and kv.get("P-04") == "PASS"
          and kv.get("CAND_entorno") == candidata and kv.get("PY_entorno") == py_b0
          and py_b0 == os.path.join(prefix, "bin", "python3"))
    registrar("C1-2 DESPUÉS, shell limpio: B7 recibe exactamente CAND y PY fijadas por B0",
              "config 0600 con CAND=<candidata>; B0=OK; hijo: P-01..P-04 PASS, rc=%s, CAND_entorno=<candidata>, PY_entorno=PY de B0" % esperado_rc_hijo,
              obs, ok)
    print("   evidencia B0 (stdout, primeras líneas): %s" % " | ".join(r.stdout.splitlines()[:7]))

    # C1-3 sin configuración (ni B0.0), con CAND/PY heredadas por accidente → A-C7-01, nada aceptado
    home = os.path.join(TMP, "c1_3_home"); prefix = os.path.join(TMP, "c1_3_prefix")
    os.makedirs(home); preparar_prefix(prefix)
    stale = os.path.join(TMP, "candidata_heredada.py"); shutil.copyfile(candidata, stale)
    r = ejecutar_b0_y_hijo(doc, home, prefix, extra_env={"CAND": stale, "PY": "/bin/true"})
    registrar("C1-3 sin configuración + CAND/PY heredadas: rechazo A-C7-01",
              "rc=2 y stderr con A-C7-01 y «falta …pc02_c7_rutas.env»; el hijo no se ejecuta",
              "rc=%d stderr=%s" % (r.returncode, r.stderr.strip()[:120]),
              r.returncode == 2 and "A-C7-01" in r.stderr and "falta" in r.stderr and "rc_hijo" not in r.stdout)

    # C1-4 configuración con CAND inexistente → A-C7-02
    home = os.path.join(TMP, "c1_4_home"); prefix = os.path.join(TMP, "c1_4_prefix")
    os.makedirs(home); preparar_prefix(prefix)
    r0 = ejecutar_b0_0(doc, home, prefix, os.path.join(TMP, "no_existe", "sonda.py"))
    r = ejecutar_b0_y_hijo(doc, home, prefix)
    registrar("C1-4 configuración con CAND inexistente: rechazo A-C7-02",
              "B0.0 rc=0 (sólo exige ruta absoluta); B0 rc=2 con A-C7-02 «CAND no es un fichero regular»",
              "B0.0 rc=%d | B0 rc=%d stderr=%s" % (r0.returncode, r.returncode, r.stderr.strip()[:120]),
              r0.returncode == 0 and r.returncode == 2 and "A-C7-02" in r.stderr
              and "no es un fichero regular" in r.stderr and "rc_hijo" not in r.stdout)

    # C1-5 heredadas accidentalmente + configuración válida → valen las de B0, no las heredadas
    home = os.path.join(TMP, "c1_5_home"); prefix = os.path.join(TMP, "c1_5_prefix")
    os.makedirs(home); preparar_prefix(prefix)
    r0 = ejecutar_b0_0(doc, home, prefix, candidata)
    r = ejecutar_b0_y_hijo(doc, home, prefix, extra_env={"CAND": stale, "PY": "/bin/true"})
    kv = parse_kv(r.stdout)
    registrar("C1-5 CAND/PY heredadas + configuración válida: B0 descarta las heredadas",
              "hijo: CAND_entorno=<candidata de la config>, PY_entorno=<PY de B0>, P-02/P-03/P-04 PASS",
              "rc=%d CAND_entorno=%s PY_entorno=%s P-02=%s P-03=%s P-04=%s" % (
                  r.returncode, kv.get("CAND_entorno"), kv.get("PY_entorno"), kv.get("P-02"),
                  kv.get("P-03"), kv.get("P-04")),
              r0.returncode == 0 and r.returncode == 0 and kv.get("CAND_entorno") == candidata
              and kv.get("PY_entorno") == os.path.join(prefix, "bin", "python3")
              and kv.get("P-02") == "PASS" and kv.get("P-03") == "PASS"
              and kv.get("P-04") == "PASS")

    # C1-6 configuración sin línea CAND + CAND heredada: B0 corrige → A-C7-01; B0 ANTERIOR la aceptaba
    home = os.path.join(TMP, "c1_6_home"); prefix = os.path.join(TMP, "c1_6_prefix")
    os.makedirs(home); preparar_prefix(prefix)
    cfg = os.path.join(home, ".pc02_c7_rutas.env")
    with open(cfg, "w", encoding="utf-8") as fh:
        fh.write("# configuración sin CAND (simulación de fichero mal editado)\n")
    os.chmod(cfg, 0o600)
    r = ejecutar_b0_y_hijo(doc, home, prefix, extra_env={"CAND": stale, "PY": "/bin/true"})
    registrar("C1-6 configuración sin CAND + CAND heredada: rechazo A-C7-01 (unset previo)",
              "rc=2, stderr A-C7-01 «CAND sin definir en la configuración»; el hijo no se ejecuta",
              "rc=%d stderr=%s" % (r.returncode, r.stderr.strip()[:120]),
              r.returncode == 2 and "A-C7-01" in r.stderr and "CAND sin definir" in r.stderr
              and "rc_hijo" not in r.stdout)
    if doc_old is not None:
        home = os.path.join(TMP, "c1_6b_home"); prefix = os.path.join(TMP, "c1_6b_prefix")
        os.makedirs(home); preparar_prefix(prefix)
        cfg = os.path.join(home, ".pc02_c7_rutas.env")
        with open(cfg, "w", encoding="utf-8") as fh:
            fh.write("# configuración sin CAND\n")
        os.chmod(cfg, 0o600)
        r = ejecutar_b0_y_hijo(doc_old, home, prefix, extra_env={"CAND": stale, "PY": "/bin/true"},
                               b0_block=bloque_bash(doc_old, "## B0 — Barrera de entorno"))
        kv = parse_kv(r.stdout)
        registrar("C1-6b ANTES (B0 de bf14d894) misma situación: acepta la CAND heredada (defecto)",
                  "B0=OK y el hijo ve CAND_entorno=<heredada> (aceptación accidental)",
                  "rc=%d B0=OK:%s CAND_entorno=%s P-02=%s P-03=%s" % (
                      r.returncode, "B0=OK" in r.stdout, kv.get("CAND_entorno"),
                      kv.get("P-02"), kv.get("P-03")),
                  r.returncode == 0 and "B0=OK" in r.stdout and kv.get("CAND_entorno") == stale)
    else:
        print("[NO_VERIFICADO] C1-6b ANTES: git no disponible")

    # C1-7 sin B0 en la shell: la guardia de B7 aborta antes de leer nada
    b7 = bloque_bash(doc, "## B7 — Única invocación")
    guardia = next(ln for ln in b7.split("\n") if ln.startswith("type -t sellar_bloque"))
    r = shell(entorno_limpio(home, prefix, {"CAND": stale, "PY": "/bin/true"}), guardia)
    registrar("C1-7 sin B0 en la shell (CAND/PY presentes en el entorno): guardia de B7 → A-C7-01",
              "rc=2 y stderr «ABORTO A-C7-01: pegar B0 en esta misma shell antes de B7»",
              "rc=%d stderr=%s" % (r.returncode, r.stderr.strip()[:100]),
              r.returncode == 2 and "A-C7-01" in r.stderr and "pegar B0 en esta misma shell antes de B7" in r.stderr)


# ----------------------------------------------------------------------------------------------
# C2 — raíz compartida validada antes de crear
# ----------------------------------------------------------------------------------------------
def cuerpo_b5(doc_texto, raiz_temp):
    cuerpo = cuerpo_python(bloque_bash(doc_texto, "## B5 — Directorio dedicado"))
    cuerpo = sustituir_una(cuerpo, 'raiz = "%s"' % RUTA_REAL, 'raiz = "%s"' % raiz_temp, "B5 raiz")
    if RUTA_REAL in cuerpo:
        raise SystemExit("el cuerpo de B5 sigue conteniendo la ruta real; abortando por seguridad")
    return cuerpo


def ejecutar_b5(cuerpo, ses):
    os.makedirs(os.path.join(ses, "control"))
    return subprocess.run([SYS_PY, "-", ses, UTC], input=cuerpo, capture_output=True, text=True,
                          encoding="utf-8", cwd=TMP)


def evidencia(ses):
    p = os.path.join(ses, "control", "compartido_pre.txt")
    return parse_kv(open(p, encoding="utf-8").read()) if os.path.exists(p) else {}


def resumen_b5(rc, kv):
    return "rc=%d estado=%s aborto=%s validacion=%s/%s comp=%s nodo=%s destino=%s vacio=%s" % (
        rc, kv.get("estado"), kv.get("aborto"), kv.get("raiz_validacion"),
        kv.get("raiz_validacion_clasificacion"), kv.get("raiz_validacion_componente"),
        kv.get("nodo_creado"), kv.get("destino_creado"), kv.get("destino_vacio"))


def c2(doc, doc_old):
    print("\n== C2 — raíz compartida validada antes de crear (cuerpo Python de B5, raíz sustituida por directorio temporal) ==")
    area = os.path.join(TMP, "c2_area")
    os.makedirs(area)

    # C2-0 ANTES: el cuerpo de B5 del commit base crea a través de un enlace en la raíz
    if doc_old is not None:
        real = os.path.join(area, "real0"); os.makedirs(real)
        enlace_raiz = os.path.join(area, "enlace_raiz0"); os.symlink(real, enlace_raiz)
        antes = instantanea(area)
        r = ejecutar_b5(cuerpo_b5(doc_old, enlace_raiz), os.path.join(area, "ses0"))
        kv = evidencia(os.path.join(area, "ses0"))
        atraves = os.path.isdir(os.path.join(real, NODO, "compartido"))
        registrar("C2-0 ANTES (B5 de bf14d894) con la raíz como enlace: crea a través del enlace (defecto)",
                  "estado=PASS, rc=0 y <objetivo del enlace>/fase0_pc02_c7_<UTC>/compartido creados",
                  "%s | raiz_es_enlace=%s | destino creado bajo el objetivo del enlace: %s" % (
                      resumen_b5(r.returncode, kv), kv.get("raiz_es_enlace"), atraves),
                  r.returncode == 0 and kv.get("estado") == "PASS" and atraves)
        shutil.rmtree(os.path.join(real, NODO))
    else:
        print("[NO_VERIFICADO] C2-0 ANTES: git no disponible")

    # C2-1 raíz válida (sin enlaces en toda la ruta): PASS y creación correcta
    raiz = os.path.join(area, "raiz_valida"); os.makedirs(raiz)
    ses = os.path.join(area, "ses1")
    r = ejecutar_b5(cuerpo_b5(doc, raiz), ses)
    kv = evidencia(ses)
    destino = os.path.join(raiz, NODO, "compartido")
    ok = (r.returncode == 0 and kv.get("estado") == "PASS" and kv.get("aborto") == "NINGUNO"
          and kv.get("raiz_validacion") == "OK" and kv.get("raiz_es_enlace") == "False"
          and kv.get("destino_creado") == "True" and os.path.isdir(destino) and not os.path.islink(destino)
          and kv.get("destino_vacio") == "True" and kv.get("destino_es_enlace") == "False"
          and kv.get("destino_identidad_estable") == "True" and kv.get("nodo_identidad_estable") == "True"
          and re.fullmatch(r"[0-9]+", kv.get("destino_st_dev", "")) and re.fullmatch(r"[0-9]+", kv.get("destino_st_ino", ""))
          and kv.get("ruta") == destino
          and int(kv["destino_st_ino"]) == os.lstat(destino).st_ino)
    registrar("C2-1 raíz válida sin enlaces: PASS, crea nodo/destino bajo la raíz, identidad acreditada",
              "rc=0 estado=PASS, destino real y vacío, ruta=<raiz>/fase0…/compartido, st_dev/st_ino numéricos",
              resumen_b5(r.returncode, kv) + " | existe_destino=%s inode_igual=%s" % (
                  os.path.isdir(destino), kv.get("destino_st_ino") == str(os.lstat(destino).st_ino) if os.path.isdir(destino) else False), ok)
    print("   claves de la evidencia (C2-1): %s" % ", ".join(sorted(kv)[:40]) + (", …" if len(kv) > 40 else ""))

    # C2-2 raíz representada por un enlace: rechazo sin escrituras
    real = os.path.join(area, "real2"); os.makedirs(real)
    enlace_raiz = os.path.join(area, "enlace_raiz2"); os.symlink(real, enlace_raiz)
    antes = instantanea(area)
    ses = os.path.join(area, "ses2")
    r = ejecutar_b5(cuerpo_b5(doc, enlace_raiz), ses)
    kv = evidencia(ses)
    despues = instantanea(area)
    # la única diferencia admisible es el fichero de evidencia dentro de la sesión de prueba
    diff = {d for d in (despues ^ antes) if not d[0].startswith(os.path.relpath(ses, area))}
    registrar("C2-2 raíz es un enlace simbólico: rechazo A-C7-12 antes de crear nada",
              "rc=12 estado=FAIL aborto=A-C7-12 clasificación FAIL_ENLACE, componente=<raiz enlace>, destino_creado=False; sin cambios fuera de la sesión de prueba",
              resumen_b5(r.returncode, kv) + " | cambios fuera de la sesión: %s | entradas en el objetivo del enlace: %s" % (
                  sorted(diff) or "ninguno", os.listdir(real)),
              r.returncode == 12 and kv.get("aborto") == "A-C7-12" and kv.get("raiz_validacion_clasificacion") == "FAIL_ENLACE"
              and kv.get("raiz_validacion_componente") == enlace_raiz and kv.get("raiz_es_enlace") == "True"
              and kv.get("destino_creado") == "False" and not diff and os.listdir(real) == [])

    # C2-3 componente antecesor es un enlace: rechazo sin escrituras
    padre_real = os.path.join(area, "padre3"); os.makedirs(os.path.join(padre_real, "root"))
    enlace_padre = os.path.join(area, "enlace_padre3"); os.symlink(padre_real, enlace_padre)
    raiz3 = os.path.join(enlace_padre, "root")
    antes = instantanea(area)
    ses = os.path.join(area, "ses3")
    r = ejecutar_b5(cuerpo_b5(doc, raiz3), ses)
    kv = evidencia(ses)
    diff = {d for d in (instantanea(area) ^ antes) if not d[0].startswith(os.path.relpath(ses, area))}
    registrar("C2-3 antecesor de la raíz es un enlace: rechazo A-C7-12 en el antecesor, sin escrituras",
              "rc=12 aborto=A-C7-12 FAIL_ENLACE, componente=<enlace del antecesor> (no la raíz); sin cambios fuera de la sesión",
              resumen_b5(r.returncode, kv) + " | cambios fuera de la sesión: %s | entradas en padre_real/root: %s" % (
                  sorted(diff) or "ninguno", os.listdir(os.path.join(padre_real, "root"))),
              r.returncode == 12 and kv.get("aborto") == "A-C7-12"
              and kv.get("raiz_validacion_componente") == enlace_padre and not diff
              and os.listdir(os.path.join(padre_real, "root")) == [])

    # C2-4 sustitución durante el recorrido (mecanismos del diseño)
    # 4a: primitiva — abrir un enlace con O_RDONLY|O_DIRECTORY|O_NOFOLLOW falla (ELOOP o ENOTDIR)
    d4 = os.path.join(area, "m4"); os.makedirs(os.path.join(d4, "real")); os.symlink("real", os.path.join(d4, "enlace"))
    pfd = os.open(d4, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW)
    try:
        os.open("enlace", os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW, dir_fd=pfd)
        fallo4a = None
    except OSError as exc:
        fallo4a = errno.errorcode.get(exc.errno, str(exc.errno))
    finally:
        os.close(pfd)
    registrar("C2-4a primitiva: O_DIRECTORY|O_NOFOLLOW no abre un enlace (cierra la ventana comprobación→apertura)",
              "OSError ELOOP o ENOTDIR", "OSError %s" % fallo4a, fallo4a in ("ELOOP", "ENOTDIR"))

    # definiciones del cuerpo actual (funciones, sin ejecutar el flujo) para 4b/4c
    cuerpo = cuerpo_b5(doc, "/x")
    corte = cuerpo.index('emit("bloque", "B5")')
    ns = {"__name__": "b5_defs", "marcas": os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW}
    argv_guardado = sys.argv
    sys.argv = ["b5", os.path.join(area, "sesx"), UTC]
    try:
        exec(compile(cuerpo[:corte], "<b5_defs>", "exec"), ns)
    finally:
        sys.argv = argv_guardado

    # 4b: carrera simulada DENTRO del recorrido: el componente raíz pasa la comprobación (directorio real)
    # y es sustituido por un enlace antes de la apertura con O_NOFOLLOW → rechazo, sin escrituras
    d4b = os.path.join(area, "m4b"); objetivo = os.path.join(d4b, "raiz"); otro = os.path.join(d4b, "otro")
    os.makedirs(objetivo); os.makedirs(otro)
    antes = instantanea(area)
    stat_real = os.stat
    conmutado = []

    def stat_con_carrera(path, *a, **k):
        res = stat_real(path, *a, **k)
        if (not conmutado and path == "raiz" and k.get("dir_fd") is not None
                and k.get("follow_symlinks") is False):
            conmutado.append(1)
            os.rename(objetivo, objetivo + "_movida")
            os.symlink(otro, objetivo)
        return res

    os.stat = stat_con_carrera
    try:
        fd, rech = ns["abrir_sin_seguir"](objetivo)
    finally:
        os.stat = stat_real
    if fd is not None:
        os.close(fd)
    cambios = {d for d in (instantanea(area) ^ antes)}
    # los únicos cambios son los de la propia simulación de la carrera (renombrar + enlace), no creaciones de B5
    esperados_sim = {("m4b/raiz", "enlace"), ("m4b/raiz", "dir"), ("m4b/raiz_movida", "dir")}
    registrar("C2-4b carrera simulada en el recorrido (directorio → enlace entre stat y open): rechazo, sin creaciones",
              "abrir_sin_seguir devuelve (None, A-C7-12 …); ninguna entrada nueva bajo el área salvo las de la propia simulación",
              "fd=%s rechazo=%s | entradas de otro: %s | cambios no debidos a la simulación: %s" % (
                  fd, rech, os.listdir(otro), sorted(cambios - esperados_sim) or "ninguno"),
              fd is None and rech is not None and rech[0] == "A-C7-12" and os.listdir(otro) == []
              and not (cambios - esperados_sim))

    # 4c: creación anclada al descriptor: sustituir la ruta por un enlace DESPUÉS de abrirla no redirige el mkdir
    d4c = os.path.join(area, "m4c"); raizc = os.path.join(d4c, "raiz"); otroc = os.path.join(d4c, "otro")
    os.makedirs(raizc); os.makedirs(otroc)
    fd, rech = ns["abrir_sin_seguir"](raizc)
    os.rename(raizc, raizc + "_movida"); os.symlink(otroc, raizc)
    try:
        os.mkdir("prueba_dirfd", 0o700, dir_fd=fd)
    finally:
        os.close(fd)
    registrar("C2-4c creación relativa al descriptor: la ruta sustituida por un enlace tras abrirse no redirige el mkdir",
              "prueba_dirfd aparece en el directorio abierto original (movido), no en el objetivo del enlace",
              "en original: %s | en objetivo del enlace: %s" % (
                  os.path.isdir(os.path.join(raizc + "_movida", "prueba_dirfd")),
                  os.path.isdir(os.path.join(otroc, "prueba_dirfd"))),
              os.path.isdir(os.path.join(raizc + "_movida", "prueba_dirfd"))
              and not os.path.exists(os.path.join(otroc, "prueba_dirfd")))

    # C2-5 validación previa conservada: el nodo dedicado ya existe como enlace → A-C7-10, sin escrituras
    raiz5 = os.path.join(area, "raiz5"); os.makedirs(raiz5); os.symlink(otroc, os.path.join(raiz5, NODO))
    antes = instantanea(area)
    ses = os.path.join(area, "ses5")
    r = ejecutar_b5(cuerpo_b5(doc, raiz5), ses)
    kv = evidencia(ses)
    diff = {d for d in (instantanea(area) ^ antes) if not d[0].startswith(os.path.relpath(ses, area))}
    registrar("C2-5 nodo dedicado preexistente como enlace: A-C7-10 (validación anterior conservada), sin escrituras",
              "rc=10 aborto=A-C7-10 nodo_lstat=EXISTE nodo_es_enlace=True; sin cambios fuera de la sesión",
              resumen_b5(r.returncode, kv) + " | nodo_lstat=%s nodo_es_enlace=%s | cambios: %s | entradas en otroc: %s" % (
                  kv.get("nodo_lstat"), kv.get("nodo_es_enlace"), sorted(diff) or "ninguno", os.listdir(otroc)),
              r.returncode == 10 and kv.get("aborto") == "A-C7-10" and kv.get("nodo_es_enlace") == "True"
              and kv.get("destino_creado") == "False" and not diff and os.listdir(otroc) == [])

    # C2-6 raíz inexistente: A-C7-09
    ses = os.path.join(area, "ses6")
    r = ejecutar_b5(cuerpo_b5(doc, os.path.join(area, "no_existe")), ses)
    kv = evidencia(ses)
    registrar("C2-6 raíz inexistente: A-C7-09 (clasificación por errno conservada)",
              "rc=9 aborto=A-C7-09 FAIL_AUSENTE", resumen_b5(r.returncode, kv) + " raiz_lstat=%s" % kv.get("raiz_lstat"),
              r.returncode == 9 and kv.get("aborto") == "A-C7-09" and kv.get("raiz_validacion_clasificacion") == "FAIL_AUSENTE")

    # claves repetidas en la evidencia de PASS (B8 marca las repetidas como UNKNOWN)
    claves = [ln.split("=", 1)[0] for ln in open(os.path.join(area, "ses1", "control", "compartido_pre.txt"), encoding="utf-8").read().splitlines() if "=" in ln]
    repetidas = sorted({c for c in claves if claves.count(c) > 1})
    registrar("C2-7 evidencia de B5 sin claves repetidas (B8/H3 la leen por clave)", "ninguna clave repetida",
              "repetidas=%s | total claves=%d" % (repetidas or "ninguna", len(claves)), not repetidas)


# ----------------------------------------------------------------------------------------------
# C3 — referencia documental
# ----------------------------------------------------------------------------------------------
def c3():
    print("\n== C3 — referencia documental del intervalo de códigos de aborto ==")
    m = open(MATRIZ, encoding="utf-8").read()
    refs = re.findall(r"`A-C7-08`…`A-C7-(\d\d)`", m)
    definidos = sorted(set(re.findall(r"^\| \*\*A-C7-(\d\d)\*\* \|", m, re.M)))
    malas = []
    for base, _, files in os.walk(PAQUETE):
        for f in files:
            if f.endswith((".md", ".sh", ".py", ".json", ".txt")):
                with open(os.path.join(base, f), encoding="utf-8", errors="replace") as fh:
                    if re.search(r"A-C7-3[3-9]", fh.read()):
                        malas.append(f)
    registrar("C3-1 referencia del intervalo corregida a `A-C7-08`…`A-C7-32`", "una referencia, con fin 32",
              "referencias=%s" % refs, refs == ["32"])
    registrar("C3-2 matriz define exactamente A-C7-00…A-C7-32 (33 códigos, sin nuevos ni renumeración)",
              "00..32", "%s..%s (%d códigos)" % (definidos[0], definidos[-1], len(definidos)) if definidos else "ninguno",
              definidos == ["%02d" % i for i in range(33)])
    registrar("C3-3 ninguna referencia a códigos A-C7- posteriores a A-C7-32 en el paquete", "ninguna", "ficheros: %s" % (malas or "ninguna"), not malas)


# ----------------------------------------------------------------------------------------------
# SINTAXIS
# ----------------------------------------------------------------------------------------------
def sintaxis(doc):
    print("\n== SINTAXIS de los bloques modificados (sin ejecutar el protocolo) ==")
    for nombre, prefijo in (("B0", "## B0 — Barrera de entorno"), ("B5", "## B5 — Directorio dedicado")):
        bloque = bloque_bash(doc, prefijo)
        p = os.path.join(TMP, "bloque_%s.sh" % nombre)
        with open(p, "w", encoding="utf-8") as fh:
            fh.write(bloque + "\n")
        r = subprocess.run([BASH, "-n", p], capture_output=True, text=True)
        registrar("SINTAXIS-%s bash -n del bloque extraído del documento" % nombre, "sin errores", r.stderr.strip() or "sin errores", r.returncode == 0)
    cuerpos = [("B5", cuerpo_python(bloque_bash(doc, "## B5 — Directorio dedicado"))),
               ("B0.hash_f", cuerpo_python(bloque_bash(doc, "## B0 — Barrera de entorno"))),
               ("B7.segmento_entorno", segmento_b7_entorno(cuerpo_python(bloque_bash(doc, "## B7 — Única invocación"))))]
    for nombre, cuerpo in cuerpos:
        try:
            ast.parse(cuerpo)
            err = "ast.parse OK"
        except SyntaxError as exc:
            err = "SyntaxError: %s" % exc
        registrar("SINTAXIS-%s ast.parse del cuerpo Python embebido" % nombre, "sin errores", err, err == "ast.parse OK")
    # la línea de comprobación de entorno añadida a B0 (python -c) también se parsea
    linea = next(ln for ln in bloque_bash(doc, "## B0 — Barrera de entorno").split("\n") if '"$PY" -c ' in ln)
    codigo = re.search(r"-c '(.*)' \\$", linea).group(1)
    try:
        ast.parse(codigo); err = "ast.parse OK"
    except SyntaxError as exc:
        err = "SyntaxError: %s" % exc
    registrar("SINTAXIS-B0.check ast.parse del python -c añadido en B0", "sin errores", err, err == "ast.parse OK")


# ----------------------------------------------------------------------------------------------
def main():
    global TMP
    TMP = os.path.realpath(tempfile.mkdtemp(prefix="r7_sinteticas_"))
    try:
        doc = open(DOC, encoding="utf-8").read()
        doc_old = doc_anterior()
        print("PRUEBAS_SINTETICAS_C1_C2_C3_R7 — %s | Python %s | %s | TMP=%s" % (
            platform.platform(), platform.python_version(), platform.python_implementation(), TMP))
        print("documento: %s (SHA-256 %s)" % (os.path.basename(DOC), __import__("hashlib").sha256(doc.encode("utf-8")).hexdigest()[:16]))
        print("documento ANTERIOR (%s): %s" % (BASE_R7[:7], "disponible" if doc_old else "NO disponible (escenarios ANTES no verificados)"))
        # candidata de prueba: copia de la candidata real si está en el repositorio (sólo lectura; nunca se ejecuta)
        real = os.path.join(REPO, "AT01_R6", "candidata", "sonda_pc02_soundfile_io_at01r6.py")
        candidata = os.path.join(TMP, "candidata_prueba", "sonda_pc02_soundfile_io_at01r6.py")
        os.makedirs(os.path.dirname(candidata))
        if os.path.isfile(real):
            shutil.copyfile(real, candidata); candidata_real = True
        else:
            with open(candidata, "w", encoding="utf-8") as fh:
                fh.write("# fichero de relleno para las pruebas sintéticas R7 (no es la candidata)\n")
            candidata_real = False
        c1(doc, doc_old, candidata, candidata_real)
        c2(doc, doc_old)
        c3()
        sintaxis(doc)
    finally:
        shutil.rmtree(TMP, ignore_errors=True)
    n_ok = sum(1 for _, ok in RESULTADOS if ok)
    print("\nRESUMEN: %d/%d comprobaciones PASS" % (n_ok, len(RESULTADOS)))
    for id_, ok in RESULTADOS:
        if not ok:
            print("  FAIL: %s" % id_)
    print("C7: NOT_EXECUTED (nada de esto se ha ejecutado en Android/Termux; /storage/emulated/0 no se ha tocado)")
    sys.exit(0 if n_ok == len(RESULTADOS) else 1)


if __name__ == "__main__":
    main()
