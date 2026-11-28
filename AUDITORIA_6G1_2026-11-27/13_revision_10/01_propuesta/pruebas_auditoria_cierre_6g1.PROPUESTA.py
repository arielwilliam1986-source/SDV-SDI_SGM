#!/usr/bin/env python3
"""Batería 6G.1 / AI: auditoría integral — cierre real de wrappers y retención
de abortos (instrucción de Cris sobre 6a93e4e).

Escenarios (inyector: scripts/inyeccion_auditoria_6g1/ejecutar_motor_auditoria.py),
cada uno sobre Hardened, EVO y MQR:
  A1/A2  fallo real del cierre de un escritor WAV en la finalización normal
         (A1: antes del cierre físico; A2: después, como soundfile cuando
         sf_close devuelve error) -> aborto, completo=False, sin traslado.
  B1/B2  fallo del cierre interno del lector del Mix (MixHandle) en la
         guarda final -> aborto, completo=False, sin traslado.
  C1/C2  fallo de Tee.close() en el camino normal (antes / después del
         cierre físico) -> aborto, completo=False, log_cerrado=False, error en
         el informe y en el motivo de conservación, sin traslado.
  D1     fallo al abrir el segundo escritor de un CandidateRunner después de
         abrir el primero -> el primer escritor se conoce, se cierra y se
         invalida; con todo cerrado y acreditado el aborto se traslada.
  D2     D1 + fallo del cierre de ese primer escritor -> completo=False, sin
         traslado.
  E1     fallo de la guarda final de integridad del Mix después de generar
         masks/ -> aborto sin traslado y masks/ CONSERVADA.

Todas las corridas usan una COPIA del Mix en la carpeta de trabajo (E1 la
altera; los fixtures no se tocan) y `--mode full_processing`
(+ `--keep-masks` en Hardened/EVO sólo en E1, para que exista masks/; MQR la
crea siempre).

Comprobaciones por caso: código (nunca EXIT_OK); inyección realizada;
protocolo de aborto ejecutado; `completo` y `log_cerrado` esperados; error
inyectado en el informe de cierre y (sin traslado) en el motivo de
conservación; ABORT_6G1.json schema /3, motivo, resultados_validos=[];
traslado sólo si cierre e integridad están acreditados; provisional
conservado; ningún archivo eliminado; ninguna publicación como éxito; en la
ENTRADA del registro ningún descriptor ni mapeo bajo la salida ni sobre las
entradas, escritores y lectores cerrados y memmaps liberados (/proc); ningún
cierre después del registro; SHA estable tras el registro (y tras terminar el
proceso); recolector cíclico deshabilitado en todo el proceso
(gc.disable(); 0 colecciones posteriores, vía gc.callbacks).

`--base DIR --etiqueta-base X` repite la batería sobre otra copia de los
motores (diagnóstico; no cambia el veredicto).
Evidencia: evidence/pruebas_auditoria_cierre_6g1.json,
           evidence/matriz_auditoria_cierre_6g1.csv,
           evidence/inyecciones_auditoria_6g1/<motor>_<esc>.json (estado
           completo de cada inyección sobre los motores corregidos).
Salida 0 sólo si todos los casos sobre los motores corregidos dan PASS.

ADAPTACIÓN SEGURA (esta propuesta, PENDIENTE_REVISION_CRIS)
--------------------------------------------------------------------------
Parte exclusivamente de este mismo archivo original (31f724b3...). Cambios,
todos documentados en el informe:

  1. Se eliminan las rutas globales EV, EV_INY y TRABAJO. Las tres llegan por
     argumento obligatorio: --evidence-dir y --work-root.
  2. Se anade --raiz-oficial obligatorio. NO se infiere con RAIZ.parent: se
     verifica por contenido (.git) y por dev/ino.
  3. Se eliminan los dos shutil.rmtree (el del arbol de trabajo por escenario
     y el de EV_INY). No se introduce ninguna otra eliminacion recursiva.
  4. Toda escritura pasa a ser exclusiva: no se sobrescribe nada.
  5. ejecutar() y bateria() reciben las rutas como parametro.
  6. Se anade el detector estatico del hallazgo F con estado no concluyente.
  7. ESCENARIOS, CHECKS_F, atribucion_f, args_motor, verificar y el orden de las
     comprobaciones NO cambian. Los motores y el inyector no se tocan.
"""
import argparse
import ast
import csv
import io
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

sys.dont_write_bytecode = True
RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ / 'scripts'))
from comun_6g1 import FIX, MOT, MOTORES, escribir_manifest, sha_file, entorno  # noqa: E402
from pruebas_cierre_recursos_6g1 import riff, inventario, ident, leer_abort  # noqa: E402

# Rutas de datos: NINGUNA global. EV/EV_INY/TRABAJO se han eliminado.
# Llegan por argumento obligatorio y se validan antes de escribir nada.
EJECUTOR = RAIZ / 'scripts' / 'inyeccion_auditoria_6g1' / 'ejecutar_motor_auditoria.py'
# ---------------------------------------------------------------------------
# AISLAMIENTO. Nada de este bloque escribe: solo inspecciona el sistema de archivos.
# La raíz oficial NO se infiere nunca de este archivo; llega por argumento
# obligatorio y se verifica antes de usarse.
# ---------------------------------------------------------------------------
EXIT_OK, EXIT_PROCESSING, EXIT_RECHAZO = 0, 2, 2
EXC = 'EXCEPCION_DURANTE_EL_PROCESAMIENTO'
MIXC = 'MIX_CAMBIADO_DURANTE_EL_PROCESAMIENTO'
HISTORICO = ('/', 'tmp', 'f6g1ai')


class RechazoRutas(Exception):
    """Ruta rechazada. Siempre se traduce a EXIT_RECHAZO sin haber escrito."""


def _abs_sin_puntos(valor, etiqueta):
    """Absoluta y sin '..'. Un '..' textual es ambiguo frente a enlaces:
    abspath lo colapsa en texto y realpath lo resuelve de verdad. Se rechaza."""
    s = str(valor)
    if not s:
        raise RechazoRutas('%s: ruta vacia' % etiqueta)
    p = Path(s)
    if '..' in p.parts:
        raise RechazoRutas('%s: contiene ".." (%s)' % (etiqueta, s))
    if not p.is_absolute():
        raise RechazoRutas('%s: no es absoluta (%s)' % (etiqueta, s))
    return Path(os.path.abspath(s))


def _partes_resueltas(p):
    """Componentes de p resolviendo enlaces SOLO en la parte que ya existe.

    Path.resolve() con strict=False devuelve la cola sin resolver y hace pasar
    por limpia una comparacion que no lo es. Aqui se resuelve el ancestro
    existente mas profundo y se le anaden los componentes pendientes tal cual.
    """
    actual, pendiente = Path(p), []
    while True:
        if os.path.lexists(str(actual)):
            real = Path(os.path.realpath(str(actual)))
            return tuple(real.parts) + tuple(reversed(pendiente))
        if actual.parent == actual:
            return tuple(Path(p).parts)
        pendiente.append(actual.name)
        actual = actual.parent


def _solapan(a, b):
    """True si a y b son iguales o uno esta contenido en el otro, comparando
    COMPONENTES. '/a/bc' no cuelga de '/a/b': con texto daria falso positivo."""
    n = min(len(a), len(b))
    return a[:n] == b[:n]


def _censo(p):
    """(st_dev, st_ino) o None. Identidad estable frente a renombrados."""
    try:
        st = os.stat(str(p))
        return (st.st_dev, st.st_ino)
    except OSError:
        return None


def _inodo_en_ancestros(p, objetivo):
    """True si algun ancestro existente de p tiene el inodo de `objetivo`.
    Detecta 'el padre es un enlace al protegido' sin que p exista aun."""
    if objetivo is None:
        return False
    actual = Path(p)
    while True:
        if _censo(actual) == objetivo:
            return True
        if actual.parent == actual:
            return False
        actual = actual.parent


def validar_rutas(oficial, copia, work, ev, base=None):
    """Valida las rutas de la corrida. NO escribe nada y NO borra nada.

    Devuelve dict(ok, motivo, oficial, oficial_id, copia, work, ev, base).
    Cierra de forma segura: cualquier duda deja ok=False y motivo explicito.
    """
    r = dict(ok=False, motivo='', oficial=None, oficial_id=None, copia=None,
             work=None, ev=None, base=None)

    def fallo(msg):
        r['motivo'] = msg
        return r

    # 1. Raiz oficial: explicita, existente, y verificada por contenido (.git).
    try:
        of = _abs_sin_puntos(oficial, 'raiz-oficial')
    except RechazoRutas as exc:
        return fallo(str(exc))
    of_real = Path(os.path.realpath(str(of)))
    if not of_real.is_dir():
        return fallo('raiz-oficial: no es un directorio (%s)' % of_real)
    if not os.path.lexists(str(of_real / '.git')):
        return fallo('raiz-oficial: no es un repositorio, falta .git (%s)' % of_real)
    of_id = _censo(of_real)
    if of_id is None:
        return fallo('raiz-oficial: no se pudo leer dev/ino (%s)' % of_real)
    of_p = tuple(of_real.parts)

    # 2. Copia desechable = la carpeta que contiene este script.
    try:
        cp = _abs_sin_puntos(copia, 'copia')
    except RechazoRutas as exc:
        return fallo(str(exc))
    cp_real = Path(os.path.realpath(str(cp)))
    cp_p = tuple(cp_real.parts)
    cp_id = _censo(cp_real)
    if of_p == cp_p:
        return fallo('copia: la copia ES la raiz oficial (%s)' % cp_real)
    if _solapan(of_p, cp_p):
        return fallo('copia: la copia esta dentro de la raiz oficial (%s)' % cp_real)

    # 3. Destinos: absolutos, sin '..', inexistentes (incluye symlink roto).
    for etiqueta, clave in (('work-root', 'work'), ('evidence-dir', 'ev')):
        try:
            p = _abs_sin_puntos(dict(work=work, ev=ev)[clave], etiqueta)
        except RechazoRutas as exc:
            return fallo(str(exc))
        if os.path.lexists(str(p)):
            que = 'enlace simbolico' if os.path.islink(str(p)) else 'preexistente'
            return fallo('%s: el destino ya existe y es %s (%s)' % (etiqueta, que, p))
        partes = _partes_resueltas(p)
        if _solapan(partes, of_p):
            return fallo('%s: destino dentro de la raiz oficial (%s)' % (etiqueta, p))
        if _solapan(partes, cp_p):
            return fallo('%s: destino dentro de la copia desechable (%s)' % (etiqueta, p))
        if _solapan(partes, HISTORICO):
            return fallo('%s: destino historico prohibido /tmp/f6g1ai (%s)' % (etiqueta, p))
        if _inodo_en_ancestros(p, of_id):
            return fallo('%s: un ancestro resuelve al repositorio oficial (%s)' % (etiqueta, p))
        if _inodo_en_ancestros(p, cp_id):
            return fallo('%s: un ancestro resuelve a la copia desechable (%s)' % (etiqueta, p))
        r[clave] = p

    # 4. Trabajo y evidencias: ni iguales ni anidados.
    if _solapan(_partes_resueltas(r['work']), _partes_resueltas(r['ev'])):
        return fallo('work-root y evidence-dir se solapan (%s / %s)' % (r['work'], r['ev']))
    if _censo(r['work']) is not None or _censo(r['ev']) is not None:
        return fallo('work-root o evidence-dir aparecieron durante la validacion')

    # 5. --base: tampoco puede caer en zona protegida.
    if base is not None:
        try:
            b = _abs_sin_puntos(base, 'base')
        except RechazoRutas as exc:
            return fallo(str(exc))
        if not b.is_dir():
            return fallo('base: no es un directorio (%s)' % b)
        b_p = tuple(Path(os.path.realpath(str(b))).parts)
        if _solapan(b_p, of_p):
            return fallo('base: dentro de la raiz oficial (%s)' % b)
        if _solapan(b_p, cp_p):
            return fallo('base: dentro de la copia desechable (%s)' % b)
        r['base'] = b

    r.update(ok=True, motivo='', oficial=of_real, oficial_id=of_id, copia=cp_real)
    return r


def crear_dir_exclusivo(p, protegidos):
    """Crea p con mkdir atomico (falla si algo aparecio entretanto) y re-verifica
    la cadena de ancestros por dev/ino. Reduce la ventana TOCTOU; no la elimina
    por completo (ver limitaciones). No borra ni sobrescribe nada."""
    p = Path(p)
    if not p.parent.is_dir():
        raise RechazoRutas('%s: el padre no existe (%s)' % (p, p.parent))
    try:
        os.mkdir(str(p), 0o700)
    except FileExistsError:
        raise RechazoRutas('%s: aparecio durante la validacion' % p)
    fd = os.open(str(p), os.O_RDONLY | getattr(os, 'O_DIRECTORY', 0)
                 | getattr(os, 'O_NOFOLLOW', 0))
    try:
        st = os.fstat(fd)
        for nombre, objetivo in protegidos:
            if _inodo_en_ancestros(p, objetivo):
                raise RechazoRutas('%s: acabo dentro de %s tras crearse' % (p, nombre))
        return (st.st_dev, st.st_ino)
    finally:
        os.close(fd)


def asegurar_dirs(p, raiz):
    """Crea la cadena de p colgando de raiz, componente a componente. Nunca borra.

    raiz debe EXISTIR y ser directorio. Si p es igual a raiz no hay nada que
    crear y se devuelve sin error (comportamiento idempotente). El caso p == raiz
    solo era un no-op silencioso cuando raiz tampoco existia; aqui se exige.

    Contencion: la ruta se normaliza ANTES de comparar. Path.parents compara la
    forma textual, de modo que 'raiz/../otro' pasaba el filtro y luego se creaba
    fuera de la raiz. Se rechaza cualquier '..' textual y se resuelve la ruta.
    """
    crudo = Path(p)
    if '..' in crudo.parts:
        raise RechazoRutas('%s contiene "..": no se admite' % crudo)
    p = crudo.resolve()
    raiz = Path(raiz).resolve()
    if not raiz.is_dir():
        raise RechazoRutas('%s: la raiz no existe o no es un directorio' % raiz)
    if p == raiz:
        return
    if raiz not in p.parents:
        raise RechazoRutas('%s no cuelga de %s' % (p, raiz))
    actual = raiz
    for parte in p.relative_to(raiz).parts:
        actual = actual / parte
        try:
            os.mkdir(str(actual), 0o700)
        except FileExistsError:
            if os.path.islink(str(actual)) or not actual.is_dir():
                raise RechazoRutas('%s existe y no es un directorio normal' % actual)


def escribir_nuevo(destino, texto):
    """Escribe en exclusiva ('x'): falla si el destino ya existe. Sin sobrescrituras."""
    destino = Path(destino)
    if os.path.lexists(str(destino)):
        raise RechazoRutas('no se sobrescribe: %s ya existe' % destino)
    with open(str(destino), 'x', encoding='utf-8', newline='') as fh:
        fh.write(texto)


def copiar_nuevo(origen, destino):
    """Copia binaria en exclusiva ('xb'): falla si el destino ya existe."""
    destino = Path(destino)
    if os.path.lexists(str(destino)):
        raise RechazoRutas('no se sobrescribe: %s ya existe' % destino)
    with open(str(origen), 'rb') as fi, open(str(destino), 'xb') as fo:
        shutil.copyfileobj(fi, fo)

# esc: (condición, motivo, completo, trasladado, fallo de cierre, log_cerrado,
#       tipo de inyección esperado)
ESCENARIOS = {
    'A1': ('Cierre WAV fallido en la finalización normal (antes del cierre físico)',
           EXC, False, False, True, True, 'cierre_escritor_fallido'),
    'A2': ('Cierre WAV fallido en la finalización normal (después del cierre físico)',
           EXC, False, False, True, True, 'cierre_escritor_fallido'),
    'B1': ('Cierre interno de MixHandle fallido en la guarda final (antes del cierre físico)',
           EXC, False, False, True, True, 'cierre_lector_fallido'),
    'B2': ('Cierre interno de MixHandle fallido en la guarda final (después del cierre físico)',
           EXC, False, False, True, True, 'cierre_lector_fallido'),
    'C1': ('Tee.close() fallido en el camino normal (antes del cierre físico)',
           EXC, False, False, True, False, 'cierre_log_fallido'),
    'C2': ('Tee.close() fallido en el camino normal (después del cierre físico)',
           EXC, False, False, True, False, 'cierre_log_fallido'),
    'D1': ('Construcción de CandidateRunner fallida tras abrir el primer escritor',
           EXC, True, True, False, True, 'apertura_segundo_escritor_fallida'),
    'D2': ('D1 + cierre fallido del primer escritor',
           EXC, False, False, True, True, 'apertura_segundo_escritor_fallida'),
    'E1': ('Guarda final de integridad del Mix fallida tras generar masks/',
           MIXC, True, False, False, True, 'mix_alterado_tras_masks'),
}
ENTRADAS_GUIAS = [FIX / 'vocal_mix.wav', FIX / 'instrumental_mix.wav']
# Hallazgo F (preexistente en 6a93e4e, fuera de A-E, NO corregido): tras
# `for arr in mm.values(): arr.flush()` + `del mm`, la variable de bucle `arr`
# conserva el ÚLTIMO memmap (masks/model_disagreement_map.npy) mapeado y con
# escritura hasta que la función retorna. Comprobaciones que ese recurso afecta:
CHECKS_F = {'completo_esperado', 'informe_sin_errores_de_cierre', 'log_cerrado_esperado',
            'sin_descriptores_ni_mapeos_al_registrar', 'memmaps_liberados_al_registrar',
            'sin_escritura_al_terminar'}
RECURSO_F = 'masks/model_disagreement_map.npy'


def atribucion_f(r, fallos):
    """True si TODOS los fallos están en CHECKS_F y el único recurso con
    escritura abierto al registrar (fd y mapeo) es RECURSO_F."""
    if not fallos:
        return None
    fe = (r['estado'].get('fotos') or {}).get('entrada_abortar') or {}
    abiertos = {os.path.relpath(d['destino'], (r['estado'].get('inyeccion') or {})
                                .get('provisional') or '/')
                for d in fe.get('descriptores_salida_o_entradas', []) if d.get('escritura')}
    abiertos |= {os.path.relpath(m, (r['estado'].get('inyeccion') or {}).get('provisional')
                                 or '/') for m in fe.get('mapeos_bajo_salida', [])}
    vivos = {os.path.basename(m['ruta']) for m in fe.get('memmaps', []) if m['vivo']}
    return (set(fallos) <= CHECKS_F and abiertos == {RECURSO_F}
            and vivos == {os.path.basename(RECURSO_F)})


def args_motor(motor, esc, man, out):
    # masks/ sólo donde el escenario lo exige (E1): en Hardened/EVO se escriben
    # con --keep-masks; MQR las escribe siempre. A-D prueban su objetivo sin
    # el hallazgo F (memmap retenido por la variable de bucle `arr`).
    a = ['--manifest', str(man), '--out', str(out), '--mode', 'full_processing']
    if motor in ('Hardened', 'EVO') and esc == 'E1':
        a.append('--keep-masks')
    return a

# ---------------------------------------------------------------------------
# Detector estatico del hallazgo F.
#
# Analiza la FORMA del codigo. NO ejecuta el motor y NO demuestra nada en
# tiempo de ejecucion. Sigue dos nombres a la vez, que es el punto del hallazgo:
#   cont = diccionario de memmaps (mm)   |   var = variable del bucle y alias
# `del mm` libera el diccionario, pero `arr` retiene el ultimo memmap hasta que
# la funcion retorna. El detector exige la tres cosas y desconfia si duda.
#
# Regla de oro: PASS (CONCLUYENTE_TRUE) solo si TODOS los caminos prueban la
# secuencia. Cualquier camino dudoso impide PASS; nunca se convierte duda en OK.
# ---------------------------------------------------------------------------
F_OK, F_NO, F_DUDOSO = 'CONCLUYENTE_TRUE', 'CONCLUYENTE_FALSE', 'NO_CONCLUYENTE'
_RUIDO, _MUTA, _DEL, _LIB = 'ruido', 'mutacion', 'del', 'liberacion'
_FUGA, _PASA, _COND, _TRY, _INCOMP = 'fuga', 'pasa', 'condicional', 'try', 'incompleto'


def _es_none(nodo):
    return isinstance(nodo, ast.Constant) and nodo.value is None


def _nombres_del(nodo):
    out = set()
    for t in nodo.targets:
        if isinstance(t, ast.Name):
            out.add(t.id)
        elif isinstance(t, ast.Subscript) and isinstance(t.value, ast.Name):
            out.add(t.value.id)
        elif isinstance(t, (ast.Tuple, ast.List)):
            for e in t.elts:
                if isinstance(e, ast.Name):
                    out.add(e.id)
    return out


def _raiz(nodo):
    while isinstance(nodo, (ast.Subscript, ast.Attribute)):
        nodo = nodo.value
    return nodo.id if isinstance(nodo, ast.Name) else None


_TRY_TIPOS = (ast.Try, getattr(ast, 'TryStar', ast.Try))
_COMP_TIPOS = (ast.ListComp, ast.SetComp, ast.GeneratorExp, ast.DictComp)
_FUNC_TIPOS = (ast.FunctionDef, ast.AsyncFunctionDef)


def _nombres_store_target(target):
    """Identificadores ligados (Store) por un target de asignacion/comprehension."""
    return {n.id for n in ast.walk(target)
            if isinstance(n, ast.Name) and isinstance(n.ctx, ast.Store)}


def _locales_de_funcion(fn_nodo):
    """Conjunto exacto de nombres resueltos como locales en el cuerpo de
    `fn_nodo` (Lambda, FunctionDef o AsyncFunctionDef), conforme a las reglas
    lexicas de Python (PEP 227 / PEP 572).

    Incluye parametros, asignaciones locales, definiciones anidadas, imports,
    manejadores `except ... as e`, patrones `match` y expresiones `:=` (incluso
    dentro de comprehensions contenidos en `fn_nodo`, que ligan en el ambito de
    la funcion contenedora salvo `global`/`nonlocal`), sin descender al cuerpo
    de funciones, lambdas ni clases mas internas.
    """
    locales = set()
    forzados_ext = set()

    a = fn_nodo.args
    for arg in list(a.posonlyargs) + list(a.args) + list(a.kwonlyargs):
        locales.add(arg.arg)
    if a.vararg:
        locales.add(a.vararg.arg)
    if a.kwarg:
        locales.add(a.kwarg.arg)

    raices = [fn_nodo.body] if isinstance(fn_nodo, ast.Lambda) else list(fn_nodo.body)

    def recorrer(nodo, en_comp=False):
        if isinstance(nodo, (ast.Global, ast.Nonlocal)):
            if not en_comp:
                forzados_ext.update(nodo.names)
            return
        if isinstance(nodo, ast.NamedExpr):
            if isinstance(nodo.target, ast.Name):
                locales.add(nodo.target.id)
            recorrer(nodo.value, en_comp)
            return
        if isinstance(nodo, _FUNC_TIPOS):
            if not en_comp:
                locales.add(nodo.name)
            for d in nodo.decorator_list:
                recorrer(d, en_comp)
            for df in list(nodo.args.defaults) + [x for x in nodo.args.kw_defaults if x is not None]:
                recorrer(df, en_comp)
            for ag in (list(nodo.args.posonlyargs) + list(nodo.args.args)
                       + list(nodo.args.kwonlyargs)
                       + ([nodo.args.vararg] if nodo.args.vararg else [])
                       + ([nodo.args.kwarg] if nodo.args.kwarg else [])):
                if ag.annotation is not None:
                    recorrer(ag.annotation, en_comp)
            if nodo.returns is not None:
                recorrer(nodo.returns, en_comp)
            return
        if isinstance(nodo, ast.Lambda):
            for df in list(nodo.args.defaults) + [x for x in nodo.args.kw_defaults if x is not None]:
                recorrer(df, en_comp)
            return
        if isinstance(nodo, ast.ClassDef):
            if not en_comp:
                locales.add(nodo.name)
            for d in nodo.decorator_list:
                recorrer(d, en_comp)
            for b in nodo.bases:
                recorrer(b, en_comp)
            for kw in nodo.keywords:
                recorrer(kw.value, en_comp)
            return
        if isinstance(nodo, _COMP_TIPOS):
            for sub in ast.iter_child_nodes(nodo):
                recorrer(sub, True)
            return
        if not en_comp:
            if isinstance(nodo, ast.Name) and isinstance(nodo.ctx, (ast.Store, ast.Del)):
                locales.add(nodo.id)
            elif isinstance(nodo, ast.AnnAssign) and isinstance(nodo.target, ast.Name):
                locales.add(nodo.target.id)
            elif isinstance(nodo, ast.ExceptHandler) and nodo.name:
                locales.add(nodo.name)
            elif isinstance(nodo, (ast.Import, ast.ImportFrom)):
                for al in nodo.names:
                    if al.name != '*':
                        locales.add(al.asname or al.name.split('.')[0])
            elif isinstance(nodo, (ast.MatchAs, ast.MatchStar)) and nodo.name:
                locales.add(nodo.name)
            elif isinstance(nodo, ast.MatchMapping) and nodo.rest:
                locales.add(nodo.rest)
        for sub in ast.iter_child_nodes(nodo):
            recorrer(sub, en_comp)

    for r in raices:
        recorrer(r, False)
    return locales - forzados_ext


def _ligaduras_locales(nodo):
    """Nombres que un comprehension, lambda o def INTERNA ligan en su propio
    ambito. Un `arr` ligado ahi NO es el alias del cuerpo de la funcion."""
    if isinstance(nodo, _COMP_TIPOS):
        fuera = set()
        for gen in nodo.generators:
            fuera.update(_nombres_store_target(gen.target))
        return fuera
    if isinstance(nodo, (ast.Lambda, ast.FunctionDef, ast.AsyncFunctionDef)):
        return _locales_de_funcion(nodo)
    return set()


def _mapa_padres(raiz):
    cam = {}
    for padre in ast.walk(raiz):
        for hijo in ast.iter_child_nodes(padre):
            cam[hijo] = padre
    return cam


def _ambito_info(fn, nodo, nombre, cam=None):
    """Revision 9: resolucion lexica exacta por subarbol respecto al ambito de `fn`.

    Corrige los defectos estructurales de `_ambito` en R5..R8:
      1. En comprehensions y expresiones generadoras (`(arr for arr in arr)`,
         `[arr for arr in arr]`, `{k: arr for k, arr in arr.items()}`),
         `generators[0].iter` se evalua SIEMPRE en el ambito exterior (en
         `GeneratorExp` se invoca `GET_ITER` al crear el generador, reteniendo
         el iterador vivo). Para `idx >= 1`, `generators[idx].iter` solo ve los
         targets de `generators[0..idx-1]`, nunca el propio `generators[idx]`
         ni posteriores; `ifs` de `idx` ve `0..idx`; `elt`/`key`/`value` ve
         todos los `generators`. Un target `:=` (`NamedExpr`) liga en el ambito
         de la funcion contenedora (PEP 572), no en el comprehension.
      2. En `Lambda`, `FunctionDef` y `AsyncFunctionDef`, `defaults`,
         `kw_defaults`, `decorator_list`, `returns`, `arg.annotation` y
         `type_params` se evaluan en el ambito EXTERIOR (`lambda arr=arr: None`,
         `def holder(arr=arr): ...`, `@arr def holder(arr): ...`,
         `def holder(arr: arr) -> arr: ...`), nunca sombreados por los
         parametros propios de esa funcion/lambda. Solo `body` pertenece al
         ambito interno.
      3. En `ClassDef`, `decorator_list`, `bases` y `keywords` se evaluan en el
         ambito exterior y `body` NO constituye un ambito lexico que sombree
         variables externas (`LOAD_CLASSDEREF` / `LOAD_NAME`).
      4. Cualquier referencia no sombreada evaluada dentro de un ambito
         diferido (`Lambda.body`, `FunctionDef.body`, `AsyncFunctionDef.body`,
         `GeneratorExp` fuera de `generators[0].iter`) o cuerpo de `ClassDef`
         se marca con `diferido=True` para fallo cerrado (`NO_CONCLUYENTE`).

    Devuelve `(es_de_fn, diferido, detalle_diferido)`.
    """
    if cam is None:
        cam = _mapa_padres(fn)

    nieto = None
    hijo = nodo
    act = cam.get(nodo)
    diferido = False
    detalle = ''

    while act is not None and act is not fn:
        if isinstance(act, _COMP_TIPOS):
            if hijo in act.generators:
                idx = act.generators.index(hijo)
                if nieto is hijo.iter:
                    if idx == 0:
                        # `generators[0].iter` se evalua en el ambito exterior.
                        pass
                    else:
                        ligados_prev = set()
                        for g_prev in act.generators[:idx]:
                            ligados_prev.update(_nombres_store_target(g_prev.target))
                        if nombre in ligados_prev:
                            return (False, False, '')
                        if isinstance(act, ast.GeneratorExp) and not diferido:
                            diferido = True
                            detalle = 'captura en iterable interno de GeneratorExp'
                elif nieto is hijo.target:
                    if isinstance(nodo.ctx, ast.Store) and nodo.id == nombre:
                        return (False, False, '')
                    ligados_prev = set()
                    for g_prev in act.generators[:idx]:
                        ligados_prev.update(_nombres_store_target(g_prev.target))
                    if nombre in ligados_prev:
                        return (False, False, '')
                    if isinstance(act, ast.GeneratorExp) and not diferido:
                        diferido = True
                        detalle = 'captura en target compuesto de GeneratorExp'
                else:
                    es_walrus_tgt = (isinstance(cam.get(nodo), ast.NamedExpr)
                                     and cam[nodo].target is nodo)
                    if not es_walrus_tgt:
                        ligados_hasta = set()
                        for g_prev in act.generators[:idx + 1]:
                            ligados_hasta.update(_nombres_store_target(g_prev.target))
                        if nombre in ligados_hasta:
                            return (False, False, '')
                    if isinstance(act, ast.GeneratorExp) and not diferido:
                        diferido = True
                        detalle = 'captura en filtro `if` de GeneratorExp'
            else:
                es_walrus_tgt = (isinstance(cam.get(nodo), ast.NamedExpr)
                                 and cam[nodo].target is nodo)
                if not es_walrus_tgt:
                    ligados_todos = set()
                    for g in act.generators:
                        ligados_todos.update(_nombres_store_target(g.target))
                    if nombre in ligados_todos:
                        return (False, False, '')
                if isinstance(act, ast.GeneratorExp) and not diferido:
                    diferido = True
                    detalle = 'captura en cuerpo de GeneratorExp'

        elif isinstance(act, ast.Lambda):
            if hijo is act.body:
                if nombre in _locales_de_funcion(act):
                    return (False, False, '')
                if not diferido:
                    diferido = True
                    detalle = 'captura en cuerpo de lambda'

        elif isinstance(act, _FUNC_TIPOS):
            if hijo in act.body:
                if nombre in _locales_de_funcion(act):
                    return (False, False, '')
                if not diferido:
                    diferido = True
                    detalle = 'captura en funcion anidada `%s`' % act.name

        elif isinstance(act, ast.ClassDef):
            if hijo in act.body and not diferido:
                diferido = True
                detalle = 'referencia en cuerpo de clase `%s`' % act.name

        nieto = hijo
        hijo = act
        act = cam.get(act)

    return (True, diferido, detalle)


def _ambito(fn, nodo, nombre, cam=None):
    """True si `nombre` en `nodo` se resuelve en el ambito de `fn` (no sombreado
    por una ligadura local interna legitimamente en vigor en ese subarbol)."""
    return _ambito_info(fn, nodo, nombre, cam)[0]


def _es_descendiente(nodo, raiz):
    for n in ast.walk(raiz):
        if n is nodo:
            return True
    return False


def _iter_nodos_ejecucion_propia(raices):
    """Recorre sentencias y expresiones evaluadas durante la ejecucion directa
    de una lista de sentencias, SIN descender a cuerpos de funciones anidadas,
    lambdas ni cuerpos de clases (sus cabeceras exteriores SI se recorren)."""
    pila = list(reversed(list(raices)))
    while pila:
        nodo = pila.pop()
        yield nodo
        if isinstance(nodo, _FUNC_TIPOS):
            hijos = list(nodo.decorator_list)
            hijos.extend(nodo.args.defaults)
            hijos.extend(x for x in nodo.args.kw_defaults if x is not None)
            for ag in (list(nodo.args.posonlyargs) + list(nodo.args.args)
                       + list(nodo.args.kwonlyargs)
                       + ([nodo.args.vararg] if nodo.args.vararg else [])
                       + ([nodo.args.kwarg] if nodo.args.kwarg else [])):
                if ag.annotation is not None:
                    hijos.append(ag.annotation)
            if nodo.returns is not None:
                hijos.append(nodo.returns)
            for tp in getattr(nodo, 'type_params', ()) or ():
                hijos.append(tp)
            pila.extend(reversed(hijos))
            continue
        if isinstance(nodo, ast.Lambda):
            hijos = list(nodo.args.defaults)
            hijos.extend(x for x in nodo.args.kw_defaults if x is not None)
            pila.extend(reversed(hijos))
            continue
        if isinstance(nodo, ast.ClassDef):
            hijos = list(nodo.decorator_list) + list(nodo.bases)
            hijos.extend(kw.value for kw in nodo.keywords)
            for tp in getattr(nodo, 'type_params', ()) or ():
                hijos.append(tp)
            pila.extend(reversed(hijos))
            continue
        pila.extend(reversed(list(ast.iter_child_nodes(nodo))))


def _fn_sintetica(cuerpo):
    return ast.FunctionDef(
        name='_ambito_raiz',
        args=ast.arguments(posonlyargs=[], args=[], vararg=None,
                           kwonlyargs=[], kw_defaults=[], kwarg=None, defaults=[]),
        body=list(cuerpo),
        decorator_list=[],
        returns=None,
        lineno=0,
        col_offset=0,
    )


def _alias_de(cuerpo, var, fn=None):
    """Variables del propio ambito de `fn` que referencian el mismo objeto que
    `var` (`b = arr`). No contamina el conjunto de alias con variables locales
    homonimas declaradas dentro de `def` internas."""
    fn_ref = _fn_sintetica(cuerpo) if fn is None else fn
    cam = _mapa_padres(fn_ref)
    alias, cambio = {var}, True
    while cambio:
        cambio = False
        for s in _iter_nodos_ejecucion_propia(cuerpo):
            if isinstance(s, ast.Assign) and len(s.targets) == 1 \
                    and isinstance(s.targets[0], ast.Name) and isinstance(s.value, ast.Name) \
                    and s.value.id in alias and s.targets[0].id not in alias \
                    and _ambito(fn_ref, s.value, s.value.id, cam) \
                    and _ambito(fn_ref, s.targets[0], s.targets[0].id, cam):
                alias.add(s.targets[0].id)
                cambio = True
    return alias


def _pasa_a_funcion(nodo, alias, puras=None, fn=None, cam=None):
    """True si `nodo` pasa en el ambito de `fn` alguna referencia seguida a una
    llamada (salvo funciones de lectura pura de `puras`)."""
    puras = _LLAMADAS_PURAS if puras is None else puras
    fn_ref = _fn_sintetica([nodo]) if fn is None else fn
    cam_ref = _mapa_padres(fn_ref) if cam is None else cam
    for sub in _iter_nodos_ejecucion_propia([nodo]):
        if isinstance(sub, ast.Call):
            if isinstance(sub.func, ast.Name) and sub.func.id in puras \
                    and not sub.keywords:
                continue
            for arg in list(sub.args) + [k.value for k in sub.keywords]:
                if isinstance(arg, ast.Name) and arg.id in alias \
                        and _ambito(fn_ref, arg, arg.id, cam_ref):
                    return True
    return False


def _simple(s, cont, alias, fn=None, cam=None):
    """Eventos de una sentencia simple."""
    ev = []
    if isinstance(s, ast.Delete) and cont in _nombres_del(s):
        ev.append((_DEL, s.lineno, ''))
    if isinstance(s, ast.Assign):
        t = s.targets[0] if len(s.targets) == 1 else None
        if isinstance(t, ast.Name):
            if _es_none(s.value) and t.id in alias:
                ev.append((_LIB, s.lineno, t.id))
            elif t.id in alias and not isinstance(s.value, ast.Name):
                # Se reasigna con una expresion que puede no ser el memmap.
                ev.append((_MUTA, s.lineno, '%s = expresion' % t.id))
        if _raiz(t) == cont and isinstance(t, (ast.Subscript, ast.Attribute)):
            ev.append((_RUIDO, s.lineno, 'contenido de %s modificado' % cont))
    # Un nombre NUEVO que referencia el mismo objeto retiene el memmap.
    if isinstance(s, ast.Assign) and len(s.targets) == 1 \
            and isinstance(s.targets[0], ast.Name) and isinstance(s.value, ast.Name) \
            and s.value.id in alias and s.targets[0].id in alias \
            and s.targets[0].id != s.value.id:
        ev.append((_FUGA, s.lineno, '%s = %s conserva la referencia'
                   % (s.targets[0].id, s.value.id)))
    if _pasa_a_funcion(s, alias, fn=fn, cam=cam):
        ev.append((_PASA, s.lineno, 'referencia pasada a una funcion'))
    return ev


def alias_base(alias):
    """Conjunto de nombres originales; el primero es la variable de bucle."""
    return set(alias)


def _recorre_iter(nodo, var, cont):
    """True si el bucle itera sobre `cont` con destino `var` (for arr in mm.values)."""
    if not isinstance(nodo, (ast.For, ast.AsyncFor)):
        return False
    if not (isinstance(nodo.target, ast.Name) and nodo.target.id == var):
        return False
    return any(isinstance(x, ast.Name) and x.id == cont for x in ast.walk(nodo.iter))


def _solo_usa(cuerpo, nombre):
    """True si el bucle solo LEE `nombre` (p.ej. solo llama a metodos suyos)."""
    for s in cuerpo:
        for n in ast.walk(s):
            if isinstance(n, ast.Name) and n.id == nombre \
                    and isinstance(n.ctx, (ast.Store, ast.Del)):
                return False
            if isinstance(n, ast.Call) and isinstance(n.func, ast.Name) \
                    and n.func.id in ('del', 'setattr'):
                return False
    return True


def _tiene(evs, tipo):
    return any(e[0] == tipo for e in evs)


def _flat(cuerpo, cont, alias, avisos, fn=None, cam=None):
    """Aplana un bloque en una lista de eventos, marcando la incertidumbre.
    Se usa para bloques que NO contienen el `del`."""
    ev = []
    for s in cuerpo:
        if isinstance(s, ast.Delete) and cont in _nombres_del(s):
            ev.append((_DEL, s.lineno, ''))
            continue
        if isinstance(s, ast.If):
            b = _flat(s.body, cont, alias, avisos, fn, cam)
            o = _flat(s.orelse, cont, alias, avisos, fn, cam)
            rb, ro = _tiene(b, _LIB), _tiene(o, _LIB)
            if s.orelse:
                if rb and ro:
                    ev.extend(b)
                elif rb != ro:
                    ev.append((_INCOMP, s.lineno, 'una rama no libera'))
                    ev.extend(b if rb else o)
                else:
                    ev.extend(b)
                    ev.extend(o)
            elif rb:
                ev.append((_COND, s.lineno, ast.dump(s.test)))
                ev.extend(b)
            else:
                ev.extend(b)
                ev.extend(o)
            continue
        if isinstance(s, _TRY_TIPOS):
            b = _flat(s.body, cont, alias, avisos, fn, cam)
            if _tiene(b, _LIB):
                avisos.append('la linea %d libera dentro de try: si el cuerpo falla '
                              'antes, la liberacion no se completa' % s.lineno)
                ev.append((_TRY, s.lineno, 'liberacion dentro de try'))
            ev.extend(b)
            for h in s.handlers:
                ev.extend(_flat(h.body, cont, alias, avisos, fn, cam))
            ev.extend(_flat(s.finalbody, cont, alias, avisos, fn, cam))
            continue
        if isinstance(s, (ast.For, ast.AsyncFor, ast.While)):
            if isinstance(s, (ast.For, ast.AsyncFor)) and isinstance(s.target, ast.Name) \
                    and s.target.id in alias:
                # Un bucle con destino `arr` SIEMPRE reasigna arr en cada vuelta.
                # Es lo que hace el flush, pero tambien lo que revive la referencia
                # si ocurre despues de liberarla.
                ev.append((_MUTA, s.lineno, 'el bucle reasigna %s' % s.target.id))
            ev.extend(_flat(s.body, cont, alias, avisos, fn, cam))
            ev.extend(_flat(s.orelse, cont, alias, avisos, fn, cam))
            continue
        if isinstance(s, (ast.With, ast.AsyncWith)):
            # Revision 4: el cuerpo de un `with` es un bloque de sentencias
            # que el detector NO recorria. Un alias creado dentro se perdia y
            # el resultado salia CONCLUYENTE_TRUE. Se evalua cada item como
            # una rama (el __enter__ puede lanzar) y el cuerpo como bloque.
            for it in s.items:
                ev.extend(_flat([ast.Expr(value=it.context_expr)], cont, alias, avisos, fn, cam))
                if it.optional_vars is not None:
                    ev.append((_MUTA, s.lineno,
                               'with ... as liga %s' % ast.unparse(it.optional_vars)))
            ev.extend(_flat(s.body, cont, alias, avisos, fn, cam))
            continue
        if isinstance(s, ast.Match):
            # Revision 4: igual que `with`. Cada `case` es una rama; si alguna
            # no libera, es camino invalido. El sujeto se evalua como ruido.
            ev.extend(_flat([ast.Expr(value=s.subject)], cont, alias, avisos, fn, cam))
            ramas = [_flat(c.body, cont, alias, avisos, fn, cam) for c in s.cases]
            liberan = [_tiene(r, _LIB) for r in ramas]
            if any(liberan) and not all(liberan):
                ev.append((_INCOMP, s.lineno, 'un case no libera'))
            for r in ramas:
                ev.extend(r)
            continue
        ev.extend(_simple(s, cont, alias, fn, cam))
    return ev


def _caminos(cuerpo, cont, alias, avisos, acc=None, fn=None, cam=None):
    """Caminos completos hasta `del cont`.

    Regla unica: cada sentencia aporta eventos al camino, sea simple o compuesta.
    Las ramas que pueden contener el `del` se EXPLOTAN (un camino por rama).
    Las que no, se aplanan con _flat y sus eventos se acumulan. Asi el `if
    write_masks:` aporta su `arr = None` al camino que luego ve el `del mm`.
    """
    acc = [] if acc is None else list(acc)
    out = []
    for s in cuerpo:
        if isinstance(s, ast.Delete) and cont in _nombres_del(s):
            out.append(acc + [(_DEL, s.lineno, '')])
            acc = []
            continue
        if isinstance(s, (ast.If,) + _TRY_TIPOS):
            ramas = [('body', s.body), ('orelse', getattr(s, 'orelse', []))]
            if isinstance(s, _TRY_TIPOS):
                ramas += [('except', h.body) for h in s.handlers]
                ramas.append(('finally', s.finalbody))
            con_del = [(n, b) for n, b in ramas if b and _contiene_del(b, cont)]
            if not con_del:
                ev = _flat([s], cont, alias, avisos, fn, cam)
                if isinstance(s, _TRY_TIPOS) and _tiene(ev, _LIB):
                    # Solo importa el try si DENTRO se libera: si el cuerpo falla
                    # antes, la liberacion no se completa.
                    avisos.append('try en la linea %d: la rama de exito no prueba '
                                  'que se complete' % s.lineno)
                    acc.append((_TRY, s.lineno, 'body'))
                acc.extend(ev)
                continue
            if isinstance(s, _TRY_TIPOS):
                avisos.append('la linea %d decide dentro de try: el cuerpo puede '
                              'no completarse' % s.lineno)
            for n, b in con_del:
                base = list(acc)
                if isinstance(s, _TRY_TIPOS):
                    if n != 'body':
                        # El `del` esta en except/finally: el cuerpo del try
                        # aporta su liberacion, si la hay, antes de llegar ahi.
                        base.extend(_flat(s.body, cont, alias, avisos, fn, cam))
                        base.append((_TRY, s.lineno, n))
                out.extend(_caminos(b, cont, alias, avisos, base, fn, cam))
            # Las ramas que NO contienen el `del` son caminos validos que
            # terminan SIN borrar `mm`. Si la referencia sigue viva ahi, el
            # `del` no esta garantizado y no se puede concluir nada.
            sin_del = [(n, b) for n, b in ramas if n not in [x[0] for x in con_del]]
            for n, b in sin_del:
                ev = _flat(b, cont, alias, avisos, fn, cam) if b else []
                # Esa rama NO borra `mm`. Si la referencia pudo quedar viva en
                # ella (porque ya se libero antes, o porque hay un alias), es un
                # camino completo que termina SIN `del`: no se puede concluir.
                # Y aunque la rama este vacia (`else: pass`), el camino existe.
                con_finally = isinstance(s, _TRY_TIPOS) and s.finalbody
                if not con_finally and (
                        _tiene(acc, _LIB) or _tiene(ev, _LIB)
                        or _tiene(acc, _FUGA) or _tiene(ev, _FUGA)):
                    out.append(list(acc) + ev
                               + [(_INCOMP, s.lineno, 'rama sin `del` con la referencia viva')])
                    continue
                # Con `finally`, el cuerpo del try no termina el camino: el
                # finally se ejecuta siempre y alli puede estar el `del`.
                # Si no toca la referencia (o solo la crea), su efecto se acumula
                # y el camino sigue hacia el `del` que venga despues.
                if isinstance(s, _TRY_TIPOS):
                    acc = list(acc) + ev + [(_TRY, s.lineno, n)]
                else:
                    acc = list(acc) + ev
            acc = []
            continue
        if isinstance(s, (ast.For, ast.AsyncFor, ast.While)):
            if _contiene_del(s.body, cont) or _contiene_del(s.orelse, cont):
                out.extend(_caminos(s.body, cont, alias, avisos, list(acc), fn, cam))
                out.extend(_caminos(s.orelse, cont, alias, avisos, list(acc), fn, cam))
                acc = []
                continue
            acc.extend(_flat([s], cont, alias, avisos, fn, cam))
            continue
        if isinstance(s, (ast.With, ast.AsyncWith)):
            # Revision 4: el cuerpo de un `with` NO se recorria; sus eventos se
            # perdian y el resultado salia CONCLUYENTE_TRUE aunque dentro se
            # creara un alias. Si el cuerpo contiene el `del`, se explota.
            if _contiene_del(s.body, cont):
                if any(it.optional_vars is not None for it in s.items):
                    acc.append((_MUTA, s.lineno, 'with ... as dentro del bloque'))
                out.extend(_caminos(s.body, cont, alias, avisos, list(acc), fn, cam))
                acc = []
                continue
            acc.extend(_flat([s], cont, alias, avisos, fn, cam))
            continue
        if isinstance(s, ast.Match):
            # Revision 4: idem con `match`. Cada `case` es una rama; la que no
            # borra y deja viva la referencia es un camino valido sin `del`.
            ramas = [c.body for c in s.cases]
            con_del = [b for b in ramas if b and _contiene_del(b, cont)]
            sin_del = [b for b in ramas if b not in con_del]
            for b in con_del:
                # El `del` de un `case` SOLO se ejecuta si ese case coincide.
                # El camino que lo alcanza es condicional: se marca para que
                # _juzgar no lo de por seguro.
                out.extend(_caminos(b, cont, alias, avisos,
                                    list(acc) + [(_COND, s.lineno,
                                                  'match/case %d' % len(con_del))],
                                    fn, cam))
            for b in sin_del:
                ev = _flat(b, cont, alias, avisos, fn, cam) if b else []
                if _tiene(acc, _LIB) or _tiene(ev, _LIB) \
                        or _tiene(acc, _FUGA) or _tiene(ev, _FUGA):
                    out.append(list(acc) + ev + [(_INCOMP, s.lineno,
                               'case sin `del` con la referencia viva')])
                else:
                    acc.extend(ev)
            if con_del:
                acc = []
            continue
        acc.extend([x for x in _simple(s, cont, alias, fn, cam) if x[0] != _DEL])
    return out


def _contiene_del(cuerpo, cont):
    for n in _iter_nodos_ejecucion_propia(cuerpo):
        if isinstance(n, ast.Delete) and cont in _nombres_del(n):
            return True
    return False


def _guarda_de(evento):
    return evento[2] if evento[0] == _COND else None


def _juzgar(camino, guardas_creacion=()):
    """(veredicto, motivo). 'malo' es definitivo; 'dudoso' impide PASS.

    El indice de referencia es la ULTIMA LIBERACION. Todo lo que ocurre DESPUES
    de liberar y ANTES de borrar importa: si la referencia vuelve a quedar viva
    (un bucle que reasigna la variable, un alias que se la queda, una
    reasignacion), el memmap sigue retenido y no se puede concluir.

    No hay excepcion para ningun ejemplo concreto: la regla es "nada puede
    reavivar la referencia entre la liberacion y el borrado".
    """
    tipos = [e[0] for e in camino]
    if _INCOMP in tipos:
        return 'malo', 'hay un camino que termina sin borrar `mm`'
    if _DEL not in tipos:
        return 'malo', 'camino sin `del`'
    if _LIB not in tipos:
        return 'malo', 'no hay liberacion antes de `del`'
    idx_lib = len(tipos) - 1 - tipos[::-1].index(_LIB)
    idx_del = tipos.index(_DEL)
    if idx_lib > idx_del:
        return 'malo', 'la liberacion ocurre despues de `del`'
    posteriores = camino[idx_lib + 1:idx_del + 1]
    reviven = [e for e in posteriores if e[0] in (_FUGA, _MUTA)]
    if reviven:
        cual = 'el bucle' if 'bucle' in reviven[0][2] else reviven[0][2]
        return 'dudoso', ('la referencia puede quedar viva tras liberarla: %s '
                          '(linea %d)' % (cual, reviven[0][1]))
    # Un alias creado antes de la ultima liberacion sigue apuntando al memmap
    # salvo que se libere a si mismo ANTES del `del`. Se sigue nombre a nombre.
    vivas = {}
    for e in camino[:idx_del + 1]:
        if e[0] == _FUGA or (e[0] == _MUTA and ' = ' in e[2]):
            nombre = e[2].split()[0]
            vivas[nombre] = True
        elif e[0] == _LIB and e[2]:
            vivas[e[2]] = False
    quedan = [n for n, v in vivas.items() if v]
    if quedan:
        return 'malo', 'alias vivos al borrar: %s' % ', '.join(sorted(quedan))
    condicionales = [e for e in camino if e[0] == _COND]
    eximidas = [e for e in condicionales if _guarda_de(e) in set(guardas_creacion)]
    if len(eximidas) < len(condicionales):
        return 'dudoso', 'la liberacion depende de una guarda distinta de la creacion'
    if _TRY in tipos:
        return 'dudoso', 'la liberacion esta dentro de try'
    if any(e[0] == _PASA for e in camino):
        return 'dudoso', 'la referencia se pasa a una funcion que puede retenerla'
    if eximidas:
        return 'bueno', 'libera antes de `del` bajo la misma guarda que la creacion'
    return 'bueno', 'libera antes de `del`'


def _veredicto(caminos, aperturas, guardas_creacion=()):
    if not caminos:
        return F_DUDOSO, 'no hay ningun camino que llegue a `del`'
    juicios = [_juzgar(c, guardas_creacion) for c in caminos]
    if all(j[0] == 'bueno' for j in juicios):
        return F_OK, 'todos los caminos (%d) liberan antes de `del`' % len(caminos)
    malos = [j for j in juicios if j[0] == 'malo']
    if malos:
        return F_NO, malos[0][1]
    if aperturas == 0:
        return F_DUDOSO, 'cero aperturas de memmap: exencion vacia'
    return F_DUDOSO, [j for j in juicios if j[0] == 'dudoso'][0][1]


def _es_apertura(nodo):
    """Apertura de memmap: np.load(..., mmap_mode=...) o *_open_memmap(...)."""
    if not isinstance(nodo, ast.Call):
        return False
    if isinstance(nodo.func, ast.Attribute):
        if nodo.func.attr == 'load' and any(k.arg == 'mmap_mode' for k in nodo.keywords):
            return True
        if 'memmap' in nodo.func.attr:
            return True
    if isinstance(nodo.func, ast.Name) and 'memmap' in nodo.func.id:
        return True
    return False


def _guardas_de_creacion(fn):
    """Dumps de las condiciones `if` que encierran alguna apertura de memmap.
    Si la liberacion esta bajo la MISMA guarda, no es una liberacion dudosa:
    se crea y se libera bajo la misma condicion."""
    out = set()

    def es_apertura(nodo):
        return _es_apertura(nodo)

    def recorrer(nodos, guardas, prof=0):
        for n in nodos:
            if prof > 12:
                continue
            nuevas = list(guardas)
            if isinstance(n, ast.If):
                # TODAS las guardas que encierran una apertura cuentan, no solo
                # la inmediata: `if w: ... if w2: mm[...] = _open_memmap(...)`.
                nuevas.append(ast.dump(n.test))
                if any(es_apertura(x) for x in _iter_nodos_ejecucion_propia([n])):
                    for g in nuevas:
                        out.add(g)
            for campo in ('body', 'orelse', 'finalbody'):
                sub = getattr(n, campo, None)
                if sub:
                    recorrer(sub, nuevas, prof + 1)
            for h in getattr(n, 'handlers', []) or []:
                recorrer(h.body, nuevas, prof + 1)

    recorrer(fn.body, [])
    return sorted(out)


def _contar_aperturas(fn):
    return sum(1 for nodo in _iter_nodos_ejecucion_propia(fn.body) if _es_apertura(nodo))


def _recorre(fn, var, cont):
    cam = _mapa_padres(fn)
    for n in _iter_nodos_ejecucion_propia(fn.body):
        if isinstance(n, (ast.For, ast.AsyncFor)) and isinstance(n.target, ast.Name) \
                and n.target.id == var and _ambito(fn, n.target, var, cam):
            for x in ast.walk(n.iter):
                if isinstance(x, ast.Name) and x.id == cont \
                        and _ambito(fn, x, cont, cam):
                    return True
    return False


def _reasignaciones_previas(fn, cont):
    """Rebindings del contenedor o de sus variables de bucle en el ambito de `fn`.

    Un nombre queda "vivo" desde su definicion hasta su `del`. Una asignacion a un
    nombre vivo es un rebinding, salvo que sea `= None` (liberacion). Un nombre
    borrado que se vuelve a asignar comienza una vida nueva: eso NO es rebinding
    (es el patron mm = {}; del mm; mm = {}; del mm).

    Revision 9: solo considera asignaciones y borrados que afectan al ambito de
    `fn` (sin contaminarse con variables locales homonimas de `def` internas).
    """
    cam = _mapa_padres(fn)
    de_bucle = {n.target.id for n in _iter_nodos_ejecucion_propia(fn.body)
                if isinstance(n, (ast.For, ast.AsyncFor))
                and isinstance(n.target, ast.Name)
                and _ambito(fn, n.target, n.target.id, cam)}
    nombres = {cont} | de_bucle
    eventos = []
    for n in _iter_nodos_ejecucion_propia(fn.body):
        if isinstance(n, ast.Assign) and len(n.targets) == 1 \
                and isinstance(n.targets[0], ast.Name) and n.targets[0].id in nombres \
                and _ambito(fn, n.targets[0], n.targets[0].id, cam):
            eventos.append((n.lineno, 1, n.targets[0].id, n.value))
        elif isinstance(n, ast.NamedExpr) and isinstance(n.target, ast.Name) \
                and n.target.id in nombres \
                and _ambito(fn, n.target, n.target.id, cam):
            eventos.append((getattr(n, 'lineno', 0), 1, n.target.id, n.value))
        elif isinstance(n, ast.Delete):
            for t in n.targets:
                if isinstance(t, ast.Name) and t.id in nombres \
                        and _ambito(fn, t, t.id, cam):
                    eventos.append((n.lineno, 0, t.id, None))
    eventos.sort(key=lambda e: (e[0], e[1]))
    vivos, fuera = set(de_bucle), []
    for _lineno, es_asig, nombre, valor in eventos:
        if not es_asig:
            vivos.discard(nombre)
            continue
        if nombre not in vivos:
            vivos.add(nombre)
            continue
        if _es_none(valor):
            continue
        fuera.append((nombre, _lineno))
    return fuera


# ---------------------------------------------------------------------------
# Revision 4: contexto de cada REFERENCIA al alias.
#
# El fallo de la revision 3 era que _formas_conservadoras() era una lista
# CERRADA de patrones: lo que no estaba en la lista se ignoraba EN SILENCIO.
# Aqui se invierte la carga de la prueba: para cada aparicion del alias se
# examina su nodo PADRE. Solo se considera INOCUO un conjunto cerrado y
# pequeno de contextos demostrablemente incapaces de retener la referencia.
# Cualquier otro contexto -> construccion no soportada -> NO_CONCLUYENTE.
# ---------------------------------------------------------------------------

# Usos que NO entregan la referencia a nadie:
#   - lectura del objeto para un atributo seguro: arr.flush() / arr.shape
#   - lectura del objeto para un subindice:       arr[lo:hi]  / arr[i]
#   - lecturas escalares puras:                   len(arr), id(arr), ...
# El objeto sigue vivo, pero su referencia NO se ha copiado a otro sitio; el
# detector ya modela la liberacion con `arr = None`. Si un atributo se ESCRIBE
# o ELIMINA (`arr.attr = x`, `del arr.attr`), `padre` es un `ast.Attribute`
# con `ctx` `Store`/`Del` y `_clasificar_contexto` lo rechaza explicitamente.
# Funciones que LEEN el objeto y no guardan su referencia. Lista cerrada y
# conservadora: solo las que no pueden almacenar el argumento.
# Revision 5: se RETIRAN getattr, vars, hasattr, dir, iter.
#   getattr(arr, 'x') puede devolver arr.data o arr[...]: una referencia.
#   vars(arr)         devuelve el __dict__ del objeto (referencias).
#   hasattr / dir     no devuelven la referencia, pero tampoco aportan nada
#                     demostrable: se tratan como no concluyentes por prudencia.
#   iter(arr)         devuelve un iterador que apunta al objeto.
# Solo quedan funciones cuyo contrato garantiza un valor escalar nuevo.
_LLAMADAS_PURAS = frozenset({'len', 'id', 'hash', 'repr', 'str', 'type', 'bool',
                             'int', 'float', 'abs', 'hex', 'oct', 'bin',
                             'format', 'ascii', 'sizeof'})

# Metodos REALES del alias cuyo resultado no es el objeto ni una vista suya.
#
# Revision 6: se CORRIGE una clasificacion erronea de la revision 5. Aqui
# estaban tambien shape, dtype, ndim, strides, size, nbytes e itemsize. En
# NumPy esos NO son metodos, son ATRIBUTOS: `arr.shape()` no existe y lanzaria
# TypeError. Tenerlos aqui no hacia dano (nadie los llama), pero dejaba una
# lista enganosa y, sobre todo, no admitia el uso REAL `n = arr.nbytes`.
#
#   flush()  -> escribe a disco. Devuelve None. Cierra el objeto a cambios.
#   close()  -> suelta el mmap. Devuelve None.
#
# Ambos devuelven None y no guardan una referencia al objeto. El metodo LIGADO
# vive solo mientras dura la llamada.
_METODOS_SEGUROS = frozenset({'flush', 'close'})

# ATRIBUTOS de solo lectura que devuelven exclusivamente enteros o tuplas de
# enteros Python nuevos, sin ninguna referencia al memmap ni diccionario de
# metadatos adjunto (`numpy/core/src/multiarray/getset.c`, v1.26.4):
#
#   shape    -> PyArray_IntTupleFromIntp: tupla nueva de int Python.
#   strides  -> PyArray_IntTupleFromIntp: tupla nueva de int Python.
#   ndim     -> PyLong_FromLong:          int Python nuevo.
#   size     -> PyArray_PyIntFromIntp:    int Python nuevo.
#   nbytes   -> PyArray_PyIntFromIntp:    int Python nuevo.
#   itemsize -> PyLong_FromLong:          int Python nuevo.
#
# NINGUNO puede conservar referencias a objetos Python arbitrarios ni compartir
# almacenamiento con el memmap: son escalares `int` o `tuple[int, ...]` recien
# construidos. Solo se admiten en contexto de lectura (`ast.Load`) y nunca como
# destino de asignacion/borrado ni como invocacion `arr.attr()`.
#
# NO se incluyen a proposito, y por eso siguen siendo NO_CONCLUYENTE:
#   dtype (RETIRADO en Revision 10)   -> `array_descr_get` devuelve el
#       `PyArray_Descr` adjunto al array (`ndarraytypes.h:625`), el cual admite
#       `metadata` (`dict`/`mappingproxy`, `descriptor.c:2239-2245, 2479-2535`)
#       y `fields` (`descriptor.c:2230-2236`) capaces de retener referencias
#       fuertes `PyObject*` arbitrarias (incluido el propio memmap o vistas
#       suyas); ademas `arr.dtype = ...` muta el descriptor in situ
#       (`array_descr_set`, `getset.c:451-515`). Todo uso de `<alias>.dtype`
#       (lectura directa, cadenas `.dtype.metadata`/`.fields`/`.type`/...,
#       comprensiones o asignacion a `.dtype`) es NO_CONCLUYENTE.
#   data, base, __array_interface__   -> devuelven el BUFFER o su descriptor.
#   T, real, imag, flat, ctypes       -> devuelven VISTAS o wrappers con ref.
#   flags                             -> `PyArrayFlagsObject` retiene `arr`.
#   resize, setflags, ...             -> no son metadatos.
_ATRIBUTOS_METADATO = frozenset({'shape', 'strides', 'ndim', 'size', 'nbytes',
                                 'itemsize'})

# ---------------------------------------------------------------------------
# REDUCCIONES: metodos que devuelven un ESCALAR NUEVO.
#
# Justificacion INDIVIDUAL (revision 6). Cada uno esta aqui porque su resultado
# documentado en NumPy es un escalar o un array NUEVO de rango 0, sin memoria
# compartida con el `ndarray` de partida:
#
#   sum/mean/std/var/prod/min/max  -> reduccion a escalar (np.float64, etc.).
#       `ndarray` no tiene `.reduce` sobre si mismo: el resultado es un objeto
#       Python/NumPy nuevo; no hay atributo `.base` que apunte a la vista.
#   argmin/argmax                  -> indice entero (np.intp).
#   any/all                        -> bool de NumPy.
#   item                           -> escalar Python nativo.
#   tolist                         -> list de escalares Python; copia explicita.
#   tobytes                        -> bytes; copia explicita.
#   count                          -> EN REALIDAD NO EXISTE EN ndarray Y ADEMAS
#       NO ES UNA REDUCCION: proviene de numpy.ma (MaskedArray.count devuelve
#       un entero) y en listas cuenta ocurrencias. Se MANTIENE porque, si
#       existiera, devolveria un entero; aun asi se rebaja a no concluyente en
#       la revision 6 por no poder demostrar la independencia. Ver _METODOS_VISTA_RETIRADOS.
#   index                          -> idem: ndarray no lo tiene; se retira.
#
# OJO: ninguno de estos es seguro si el resultado se GUARDA y luego se sigue
# usando... salvo que el resultado sea un escalar, que no comparte memoria.
# Por eso la lista es solo de reducciones a escalar.
# ---------------------------------------------------------------------------
_METODOS_VISTA = frozenset({'sum', 'mean', 'std', 'var', 'min', 'max', 'argmin',
                            'argmax', 'prod', 'any', 'all', 'item', 'tolist',
                            'tobytes'})

# Metodos RETIRADOS de la lista blanca en la revision 6, con su motivo. Se
# conservan aqui para trazabilidad: un caso que los use debe dar
# NO_CONCLUYENTE, y el mensaje debe explicar POR QUE no se admite.
#   ravel          -> PUEDE DEVOLVER UNA VISTA. `arr[lo:hi].ravel()` sobre un
#                     array contiguo devuelve una vista del mismo buffer; no
#                     hay ningun argumento (ni order='K') que lo garantice.
#   astype         -> `astype(copy=False)` devuelve el MISMO array cuando el
#                     dtype coincide; y aunque copie, la decision depende del
#                     dtype que se pase, que es un valor de ejecucion.
#   copy           -> copy() SI es independiente, pero "copia" no demuestra que
#                     el resultado no comparta memoria en todos los casos sin
#                     analizar el metodo: se admite solo por analisis del
#                     resultado, no por nombre. Se retira de la lista de
#                     VISTA y se readmite aparte como COPIA INDEPENDIENTE.
#   flatten        -> igual que copy: devuelve una copia. Se readmite aparte.
#   round          -> ndarray.round devuelve un array NUEVO, pero `round` puede
#                     recibir `out=` (aunque ndarray no lo expone) y su
#                     independencia no es tan clara: se retira por prudencia.
#   reshape        -> PUEDE DEVOLVER UNA VISTA (siempre que sea posible).
#   count/index    -> no existen en ndarray (ver arriba).
_METODOS_VISTA_RETIRADOS = frozenset({'ravel', 'astype', 'copy', 'flatten',
                                      'round', 'reshape', 'count', 'index',
                                      'ravel', 'clip', 'take', 'repeat',
                                      'transpose', 'swapaxes'})

# Metodos que devuelven una COPIA INDEPENDIENTE, DEMOSTRABLE POR SU CONTRATO
# documentado: el resultado no comparte memoria con el objeto de partida.
#   copy()      -> "Return a copy of the array." .base is None.
#   flatten()   -> "Return a copy of the array collapsed into one dimension."
#   numpy.ascontiguousarray / np.array(..., copy=True) no son metodos: van aparte.
# Solo se admite la llamada SIN argumentos que puedan cambiar la semantica
# (se comprueba en _es_copia_independiente).
_METODOS_COPIA = frozenset({'copy', 'flatten'})

_CONTEXTO_INOCUO = (
    # NADA por defecto. La revision 4 declaraba inocuos Attribute y Subscript
    # "por ser lecturas". Es falso:
    #   arr[lo:hi]  devuelve una VISTA que comparte el almacenamiento del
    #               memmap; si se guarda o se pasa, el recurso sigue vivo.
    #   arr.data    devuelve la referencia al buffer subyacente.
    #   arr.flush   devuelve el METODO ligado, que retiene el objeto.
    # El unico acceso que se admite como inocuo es el Attribute que es
    # CALLEE de una llamada, y solo para metodos de la lista cerrada de abajo.
)

# ---------------------------------------------------------------------------
# ANALISIS DE ARGUMENTOS: astype (corregido en Revision 8)
#
# Firma real en NumPy 1.26.4 (`numpy/core/src/multiarray/methods.c`,
# `array_astype`, `npy_parse_arguments`, lineas 853-877; y documentacion
# oficial 1.26 de `numpy.ndarray.astype`):
#
#   astype(dtype, order='K', casting='unsafe', subok=True, copy=True)
#
# Los cinco parametros admiten paso posicional o por keyword (`METH_FASTCALL |
# METH_KEYWORDS`, sin `$` keyword-only en `npy_parse_arguments`):
#   indice AST 0 (1o, obligatorio): dtype
#   indice AST 1 (2o, opcional)   : order    ({'C','F','A','K'} o None)
#   indice AST 2 (3o, opcional)   : casting  ({'no','equiv','safe','same_kind','unsafe'})
#   indice AST 3 (4o, opcional)   : subok    (bool)
#   indice AST 4 (5o, opcional)   : copy     (bool)
#
# Correccion respecto a la Revision 7 (hallazgo de Cris):
#   - En la Revision 7 se interpreto erroneamente el 3er argumento posicional
#     (indice AST 2, que en realidad es `casting`) como si fuese `copy`, y se
#     limitaban los posicionales a <=3. Eso hacia que `astype(x, "C", True)`
#     (caso P19 de `_t_det8.py`) se aceptase falsamente como `copy=True` y que
#     la llamada posicional valida de 5 argumentos `astype(x, "C", "unsafe",
#     True, True)` se rechazase.
#   - Tambien se corrigen los comentarios y el docstring heredados de la
#     Revision 6 que aun afirmaban que `astype(float)` sin `copy` explicito se
#     admitia por default, asi como la cita cruzada entre M18 (`_t_det7.py`,
#     `astype(x, order='C', casting='unsafe')` sin `copy`) y M19 (`_t_det8.py`,
#     `astype(np.float32)` sin `copy`). Desde la Revision 7 NO se admite el
#     default documental `copy=True`: `copy=True` debe constar explicitamente.
#   - Con `copy=True` demostrado y `dtype` presente, `PyArray_NewLikeArray`
#     reserva un buffer nuevo (`.base is None`), e incluso sobre `np.memmap`
#     con `subok=True` `memmap.__array_finalize__` (`numpy/core/memmap.py`
#     L289-300) comprueba `np.may_share_memory(self, obj)` (falso) y deja
#     `self._mmap = None`, sin retener el descriptor ni el mapeo.
#
# Ejemplos bajo el criterio vigente (Revision 8):
#   astype(float)                             -> NO_CONCLUYENTE (sin copy=True explicito; M19 en _t_det8)
#   astype(float, order="C", casting="unsafe")-> NO_CONCLUYENTE (sin copy=True explicito; M18 en _t_det7)
#   astype(float, "C", True)                  -> NO_CONCLUYENTE (pos 2 es casting, no copy; corrige P19 de _t_det8)
#   astype(float, copy=True)                  -> CONCLUYENTE_TRUE
#   astype(float, "C", "unsafe", True, True)  -> CONCLUYENTE_TRUE (pos 4 = copy=True, firma valida)
#   astype(float, "C", "unsafe", True, False) -> NO_CONCLUYENTE (pos 4 = copy=False)
#   astype(float, copy=copy_q)                -> NO_CONCLUYENTE (valor dinamico)
#   astype(arr.dtype, copy=False)             -> NO_CONCLUYENTE
#   astype(copy=True)                         -> NO_CONCLUYENTE (falta dtype obligatorio)
#   astype(float, dtype=int, copy=True)       -> NO_CONCLUYENTE (dtype duplicado pos+kw)
# ---------------------------------------------------------------------------
_ASTYPE_PARAMS = ('dtype', 'order', 'casting', 'subok', 'copy')
_ASTYPE_ORDERS = frozenset({'C', 'F', 'A', 'K', 'c', 'f', 'a', 'k'})
_ASTYPE_CASTINGS = frozenset({'no', 'equiv', 'safe', 'same_kind', 'unsafe'})


def _copy_literal_true(nodo):
    """True si `nodo` es el literal booleano True (y nada mas)."""
    return isinstance(nodo, ast.Constant) and nodo.value is True


def _astype_es_copia(llamada):
    """Decide si `arr[...].astype(...)` devuelve un array INDEPENDIENTE.

    Exige simultaneamente:
      1. Llamada sin `*args` ni `**kwargs` y con a lo sumo 5 posicionales
         (`dtype, order, casting, subok, copy` en NumPy 1.26.4).
      2. Enlace de argumentos valido: ningun keyword fuera de la firma y
         ningun parametro ligado dos veces (ni colision posicional+keyword ni
         keyword repetido).
      3. `dtype` obligatorio presente (indice posicional 0 o `dtype=...`).
      4. `copy` presente de forma explicita (indice posicional 4 o `copy=...`)
         y cuyo valor AST sea el literal booleano `True`. NO se acepta el
         default implicito por documentacion, ni `copy=False`, ni variables.
      5. Ausencia de literales incompatibles con el dominio documentado de
         `dtype`, `order`, `casting` y `subok` (en particular, `casting=True`
         jamás se acepta ni como `casting` valido ni como `copy=True`).
    """
    if not isinstance(llamada, ast.Call):
        return False
    if _tiene_expansion(llamada):
        return False
    if len(llamada.args) > len(_ASTYPE_PARAMS):
        return False

    ligados = {}
    for idx, valor in enumerate(llamada.args):
        ligados[_ASTYPE_PARAMS[idx]] = valor

    for kw in llamada.keywords:
        if kw.arg is None or kw.arg not in _ASTYPE_PARAMS:
            return False
        if kw.arg in ligados:
            return False
        ligados[kw.arg] = kw.value

    if 'dtype' not in ligados:
        return False
    if 'copy' not in ligados or not _copy_literal_true(ligados['copy']):
        return False

    dt = ligados['dtype']
    if isinstance(dt, (ast.Set, ast.Lambda)):
        return False
    if isinstance(dt, ast.Constant) and isinstance(dt.value, (bool, int, float, complex)):
        return False

    if 'order' in ligados:
        ord_n = ligados['order']
        if isinstance(ord_n, (ast.List, ast.Tuple, ast.Set, ast.Dict, ast.Lambda)):
            return False
        if isinstance(ord_n, ast.Constant):
            if not (ord_n.value is None
                    or (isinstance(ord_n.value, str) and ord_n.value in _ASTYPE_ORDERS)):
                return False

    if 'casting' in ligados:
        cast_n = ligados['casting']
        if isinstance(cast_n, (ast.List, ast.Tuple, ast.Set, ast.Dict, ast.Lambda)):
            return False
        if isinstance(cast_n, ast.Constant):
            if not (isinstance(cast_n.value, str) and cast_n.value in _ASTYPE_CASTINGS):
                return False

    if 'subok' in ligados:
        sub_n = ligados['subok']
        if isinstance(sub_n, (ast.List, ast.Tuple, ast.Set, ast.Dict, ast.Lambda)):
            return False
        if isinstance(sub_n, ast.Constant):
            if not isinstance(sub_n.value, bool):
                return False

    return True


# ---------------------------------------------------------------------------
# ANALISIS DE ARGUMENTOS: `out`, `*args` y `**kwargs`
#
# La revision 6 admitia los metodos de reduccion por su NOMBRE, dando por hecho
# que "devuelven un escalar". Eso es cierto SOLO cuando no se pasa `out`. La
# documentacion de NumPy dice que, si se pasa `out`, el resultado escribe en ese
# array y el metodo DEVUELVE UNA REFERENCIA a el:
#
#     arr[lo:hi].sum(out=arr)
#
# escribe la suma dentro del propio memmap y devuelve `arr`. Es un caso
# patologico, pero precisamente por eso hay que tratarlo: el detector no puede
# suponer que el codigo es sensato.
#
# REGLA (conservadora, la del encargo): CUALQUIER forma de pasar `out` produce
# NO_CONCLUYENTE, salvo que se demuestre que el objeto de `out` NO PUEDE ser el
# alias. Y "no ser el alias" no se demuestra comprobando que no se llama "arr":
# puede haber otro alias (b = arr).
#
# Por eso el criterio es DELIBERADAMENTE ASIMETRICO:
#   - si el objeto de `out` ES el alias (o una vista suya) -> NO_CONCLUYENTE
#     (no CONCLUYENTE_FALSE: el detector lo demuestra, pero la decision de
#     adjudicacion del hallazgo F se mantiene en "dudoso" para no declarar
#     fuga sin ejecucion; ver limitacion L-12);
#   - si el objeto de `out` NO es el alias -> NO_CONCLUYENTE tambien, porque el
#     detector NO tiene un analisis de tipos que pruebe que ese otro objeto no
#     acaba apuntando al memmap por otra via.
#
# Es decir: `out=` presente => NO_CONCLUYENTE, sin excepciones. La unica forma
# de admitir el metodo es que `out` NO aparezca. Esto cumple el punto 3 del
# encargo sin necesidad de un analisis de tipos que el detector no tiene.
#
# SOBRE `*args` / `**kwargs`: si la llamada expande argumentos, no se puede
# saber si entre ellos va `out`, ni en que posicion. Se rechaza la llamada.
# ---------------------------------------------------------------------------

# Posicion (indice base 0) del parametro `out` en la firma documentada de cada
# metodo de reduccion de ndarray. Se usa para RECHAZAR el argumento posicional
# que corresponde a `out`; no para admitir nada:
#   sum/mean/std/var/prod : (axis, dtype, out, keepdims, ...) -> out en 3a pos (indice 2)
#   min/max               : (axis, out, keepdims, initial, where) -> out en 2a pos (indice 1)
#   argmin/argmax         : (axis, out, *, keepdims)              -> out en 2a pos (indice 1)
#   any/all               : (axis, out, keepdims, *, where)       -> out en 2a pos (indice 1)
_POSICION_OUT = {
    'sum': 2, 'mean': 2, 'std': 2, 'var': 2, 'prod': 2,
    'min': 1, 'max': 1, 'argmin': 1, 'argmax': 1, 'any': 1, 'all': 1,
}


def _tiene_expansion(llamada):
    """True si la llamada usa *args o **kwargs: no se puede resolver."""
    if not isinstance(llamada, ast.Call):
        return False
    for a in llamada.args:
        if isinstance(a, ast.Starred):
            return True
    for kw in llamada.keywords:
        if kw.arg is None:            # **kwargs
            return True
    return False


def _analizar_args_out(llamada, metodo):
    """Decide si `vista.metodo(...)` puede retener el memmap por `out`.

    Devuelve (None, None) si NO hay `out` de ninguna forma y no hay expansion.
    Devuelve ('vista', motivo) en cualquier otro caso.

    No intenta demostrar que un `out` ajeno es seguro: el detector no tiene
    analisis de tipos y preferir NO_CONCLUYENTE a una suposicion.
    """
    if not isinstance(llamada, ast.Call):
        return ('vista', '%s(): llamada no resuelta' % metodo)
    # 1) *args / **kwargs: no se puede saber si esconden `out`.
    if _tiene_expansion(llamada):
        return ('vista', '%s() con *args/**kwargs: no se puede resolver si '
                         'llevan out=' % metodo)
    # 2) `out=` explicito por keyword.
    for kw in llamada.keywords:
        if kw.arg == 'out':
            return ('vista', '%s(out=...) escribe en un array externo y '
                             'devuelve una referencia a el' % metodo)
    # 3) `out` pasado por POSICION. Cualquier posicional en o mas alla de la
    #    posicion de `out` puede serlo (y los posicionales pueden desplazarlo).
    #    Se rechaza por prudencia: es mas seguro rechazar de mas que de menos.
    pos_out = _POSICION_OUT.get(metodo)
    if pos_out is not None and len(llamada.args) > pos_out:
        return ('vista', '%s(): argumento posicional en la posicion de out '
                         '(pos %d)' % (metodo, pos_out + 1))
    return (None, None)


# Contextos que se modelan aparte y se informan con su propio nombre.
def _clasificar_contexto(padre, campo, alias, abuelo=None, campo_abuelo=None,
                         bisabuelo=None):
    """Devuelve (tipo, descripcion) para una referencia al alias en `padre`."""
    # --- formas que RETIENEN la referencia: no soportadas, dudoso ---
    if isinstance(padre, ast.AnnAssign) and campo == 'value':
        return ('anotada', '%s: T = ...' % ast.unparse(padre.target))
    if isinstance(padre, ast.Assign):
        if campo == 'value':
            if len(padre.targets) > 1:
                return ('encadenada', '%s = ...' % ' = '.join(
                    ast.unparse(t) for t in padre.targets))
            t = padre.targets[0]
            if isinstance(t, (ast.Tuple, ast.List)):
                return ('desempaquetado', '%s = ...' % ast.unparse(t))
            if isinstance(t, (ast.Attribute, ast.Subscript)):
                return ('atributo/contenedor', '%s = ...' % ast.unparse(t))
            # `b = arr` (Name simple) NO es una construccion no soportada: es
            # exactamente la fuga que el detector modela con _FUGA. Marcarla
            # aqui la degradaria a "no soportada" y perderia la distincion
            # entre fuga demostrable (CONCLUYENTE_FALSE) y no demostrable.
            return (None, None)
        return ('alias_ensanchado', '... = ... %s ...' % ast.unparse(padre)[:40])
    if isinstance(padre, ast.AugAssign) and campo == 'value':
        return ('augassign', '%s %s= ...' % (ast.unparse(padre.target),
                                             type(padre.op).__name__))
    if isinstance(padre, (ast.FunctionDef, ast.AsyncFunctionDef, ast.Lambda)) \
            and campo == 'body':
        return ('retorno', 'return ... %s' % ast.unparse(padre)[:40])
    if isinstance(padre, ast.Return) and campo == 'value':
        return ('retorno', 'return ...')
    if isinstance(padre, ast.Yield) and campo == 'value':
        return ('yield', 'yield ...')
    if isinstance(padre, ast.YieldFrom) and campo == 'value':
        return ('yield_from', 'yield from ...')
    if isinstance(padre, ast.NamedExpr) and campo == 'value':
        return ('namedexpr', '%s := ...' % ast.unparse(padre.target))
    if isinstance(padre, ast.Call):
        if campo == 'func':
            # arr.metodo() : el Attribute ES el callee. El metodo ligado
            # retiene el objeto mientras dura la llamada, pero NO se guarda.
            # Se admite solo para los metodos de _METODOS_SEGUROS, que no
            # devuelven ni almacenan el objeto ni una vista.
            if isinstance(padre.func, ast.Attribute):
                if padre.func.attr in _METODOS_SEGUROS:
                    # Revision 7: flush()/close() no llevan argumentos, pero si
                    # la llamada expande *args/**kwargs no se puede demostrar
                    # que la firma se respeta. Se rechaza.
                    if _tiene_expansion(padre):
                        return ('metodo_no_seguro',
                                '%s() con *args/**kwargs'
                                % ast.unparse(padre.func)[:30])
                    return (None, None)
                return ('metodo_no_seguro', '%s()' % ast.unparse(padre.func)[:40])
            return ('llamada_callee', '%s(...)' % ast.unparse(padre.func)[:40])
        if campo in ('args', 'keywords'):
            # Funciones PURAS conocidas sobre el objeto: leen, no retienen.
            if isinstance(padre.func, ast.Name) and padre.func.id in _LLAMADAS_PURAS \
                    and campo == 'args' and len(padre.args) == 1 \
                    and not padre.keywords:
                return (None, None)
            return ('paso_a_llamada', '%s(...)' % ast.unparse(padre.func))
        return ('llamada_callee', '%s(...)' % ast.unparse(padre.func))
    if isinstance(padre, (ast.List, ast.Tuple, ast.Set)):
        return ('contenedor_literal', '[...] / (...) / {...}')
    if isinstance(padre, ast.Dict):
        return ('dict_literal', '{...}')
    if isinstance(padre, (ast.ListComp, ast.SetComp, ast.GeneratorExp, ast.DictComp)):
        return ('comprehension', type(padre).__name__)
    if isinstance(padre, ast.comprehension):
        return ('comprehension', 'for ... in ...')
    if isinstance(padre, ast.arguments) and campo in ('defaults', 'kw_defaults'):
        return ('default_funcion', 'valor por defecto evaluado en ambito exterior')
    if isinstance(padre, ast.arg) and campo == 'annotation':
        return ('anotacion_funcion', 'anotacion de parametro en ambito exterior')
    if isinstance(padre, (ast.FunctionDef, ast.AsyncFunctionDef)) and campo == 'returns':
        return ('anotacion_funcion', 'anotacion de retorno en ambito exterior')
    if isinstance(padre, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)) \
            and campo == 'decorator_list':
        return ('decorador', 'decorador evaluado en ambito exterior')
    if isinstance(padre, ast.ClassDef) and campo == 'bases':
        return ('clase_base', 'base de clase evaluada en ambito exterior')
    if isinstance(padre, ast.Compare) or isinstance(padre, ast.BoolOp) \
            or isinstance(padre, ast.UnaryOp) or isinstance(padre, ast.IfExp):
        return ('expresion_derivada', ast.unparse(padre)[:38])
    if isinstance(padre, ast.BinOp):
        return ('expresion_derivada', ast.unparse(padre)[:38])
    if isinstance(padre, (ast.Global, ast.Nonlocal)):
        return ('global_nonlocal', ast.unparse(padre))
    if isinstance(padre, ast.With) and campo == 'items':
        return ('with_as', 'with ... as ...')
    if isinstance(padre, ast.keyword):
        return ('paso_a_llamada', '%s=...' % padre.arg)
    # --- Subscript: una vista comparte el almacenamiento ---
    if isinstance(padre, ast.Subscript) and campo == 'value':
        # Una vista retiene el memmap: mientras la vista viva, el recurso no se
        # libera aunque se haga `arr = None` y `del mm`.
        #
        # CADENA REAL de `arr[a:b].metodo()`:
        #     Name --Subscript(value)--> Subscript --Attribute(value)--> Attribute
        #          --Call(func)--> Call
        # El Name cuelga del Subscript, NO del Attribute. Por eso la decision
        # tiene que tomarse AQUI: es el unico punto donde se ve el Name.
        #
        # DEFECTO CORREGIDO EN LA REVISION 6: la revision 5 devolvia aqui
        # (None, None) "delegando en la rama del Attribute". Esa rama solo se
        # ejecuta cuando el Name es el `value` del Attribute, cosa que NUNCA
        # ocurre en esta cadena. La delegacion no se resolvia jamas y el
        # resultado era que CUALQUIER metodo sobre una vista pasaba como
        # inocuo, estuviera o no en _METODOS_VISTA (incluso arr[a:b].zzz()).
        if isinstance(abuelo, ast.Attribute) and campo_abuelo == 'value':
            attr = abuelo.attr
            if not (isinstance(bisabuelo, ast.Call) and bisabuelo.func is abuelo):
                # arr[a:b].attr  sin llamada: se GUARDA el atributo (o el
                # metodo ligado, que retiene la vista). No es inocuo.
                return ('vista', '%s (atributo, sin llamada)' % ast.unparse(abuelo)[:40])
            if attr in _METODOS_VISTA:
                # Reduccion a ESCALAR nuevo: no comparte memoria... SALVO que se
                # pase `out=`. La revision 7 exige analizar los argumentos ANTES
                # de admitir el metodo.
                tipo, desc = _analizar_args_out(bisabuelo, attr)
                if tipo is None:
                    return (None, None)
                return ('vista', desc)
            if attr in _METODOS_COPIA:
                # Copia independiente por contrato documentado.
                if _tiene_expansion(bisabuelo):
                    return ('vista', '%s() con *args/**kwargs: no demostrable'
                            % attr)
                return (None, None)
            if attr in _METODOS_SEGUROS:
                # flush()/close() devuelven None. *args/**kwargs se rechazan.
                if _tiene_expansion(bisabuelo):
                    return ('vista', '%s() con *args/**kwargs: no demostrable'
                            % attr)
                return (None, None)
            if attr == 'astype':
                # Solo si los ARGUMENTOS demuestran copia (copy=True literal).
                if _astype_es_copia(bisabuelo):
                    return (None, None)
                return ('vista', 'astype sin copy=True demostrable: %s'
                        % ast.unparse(abuelo)[:34])
            if attr in _METODOS_VISTA_RETIRADOS:
                return ('vista', "'%s' puede devolver una vista o compartir "
                                 "almacenamiento" % attr)
            return ('vista', '%s (metodo no demostrado)' % ast.unparse(abuelo)[:38])
        return ('vista', ast.unparse(padre)[:44])

    # --- Attribute: el valor NO es inocuo por ser un Attribute ---
    if isinstance(padre, ast.Attribute) and campo == 'value':
        # a0) Revision 10: escritura o borrado de atributo sobre el alias
        #     (`arr.dtype = external_dtype`, `arr.shape = ...`, `del arr.dtype`).
        #     En el AST de Python, `Name('arr')` lleva `ctx=Load()` y es el
        #     `ast.Attribute` padre quien lleva `ctx=Store()` o `ctx=Del()`.
        #     Nunca es una lectura inocua de metadato.
        if not isinstance(padre.ctx, ast.Load):
            return ('escritura_atributo', ast.unparse(padre)[:44])
        # a) arr.metodo(): el metodo ligado solo es inocuo si pertenece a
        #    `_METODOS_SEGUROS` (`flush`, `close`) y carece de `*args/**kwargs`.
        #    Cualquier otra invocacion `arr.attr(...)` (incluida `arr.shape()` o
        #    `arr.dtype()`) se rechaza de inmediato.
        #
        #    Revision 7: aqui entra `arr.flush()` porque el Name es el `value`
        #    del Attribute y el Attribute es el `func` del Call. (La otra rama,
        #    la de `padre` Call, NO se ejecuta para este caso: el padre del Name
        #    es el Attribute, no el Call.) Por eso el control de expansion tiene
        #    que estar TAMBIEN aqui, no solo alli.
        if isinstance(abuelo, ast.Call) and campo_abuelo == 'func':
            if padre.attr in _METODOS_SEGUROS:
                if _tiene_expansion(abuelo):
                    return ('metodo_no_seguro',
                            '%s() con *args/**kwargs' % ast.unparse(padre)[:30])
                return (None, None)
            return ('metodo_no_seguro', '%s()' % ast.unparse(padre)[:40])
        # b) ELIMINADO EN LA REVISION 6. Aqui estaba el caso "vista consumida
        #    en el acto: arr[a:b].sum()", que era CODIGO MUERTO: para llegar
        #    aqui el Name tendria que ser el `value` del Attribute, y en
        #    `arr[a:b].sum()` el Name es el `value` del Subscript. El caso se
        #    resuelve ahora en la rama del Subscript, que es donde se ve el Name.
        # c) metadatos escalares/tupla de enteros SIN referencia al memmap
        #    (`shape`, `strides`, `ndim`, `size`, `nbytes`, `itemsize`; Revision
        #    10 retira `dtype` porque `PyArray_Descr.metadata`/`fields` puede
        #    retener referencias arbitrarias).
        if padre.attr in _ATRIBUTOS_METADATO:
            return (None, None)
        # d) cualquier otro atributo: NO es inocuo por ser Attribute. `arr.dtype`
        #    (y toda cadena `arr.dtype.metadata`, `arr.dtype.fields`,
        #    `arr.dtype.type`, ...) puede portar `metadata`/`fields` con
        #    referencias Python; `arr.data` devuelve el buffer; `arr.flush` sin
        #    llamar devuelve el metodo ligado, que retiene el objeto; `arr.base`,
        #    `arr.__array_interface__`, `arr.T`, `arr.real`, `arr.flat` devuelven
        #    vistas o descriptores del buffer.
        return ('atributo_valor', ast.unparse(padre)[:44])

    # --- lecturas modeladas: no retienen ---
    for tipo, campito in _CONTEXTO_INOCUO:
        if isinstance(padre, tipo) and campo == campito:
            return (None, None)
    # --- cualquier otra cosa: no soportada (fallo cerrado) ---
    return ('contexto_desconocido', '%s.%s' % (type(padre).__name__, campo))


def _formas_conservadoras(fn, alias):
    """Toda referencia al alias debe caer en un contexto INOCUO conocido.

    Devuelve la lista de (tipo, linea, descripcion) de las referencias cuyo
    contexto NO esta modelado como inocuo. Si la lista no esta vacia, no se
    puede emitir CONCLUYENTE_TRUE.

    A diferencia de la revision 3, esto NO es una lista de patrones a buscar:
    es un recorrido de TODAS las apariciones del alias. Lo que no encaje en
    el conjunto cerrado de contextos inocuos, sale aqui. Asi no hay nodo que
    pase inadvertido.

    Revision 9: distingue con exactitud lexica:
      - referencias sombreadas legitimamente en un ambito interno (`not es_fn`),
        que no tocan el alias externo;
      - referencias no sombreadas evaluadas dentro de un ambito diferido o de
        clase (`es_fn and diferido`: cuerpo de lambda, `def` anidada, `class`
        interna o clausulas diferidas de `GeneratorExp`), que se rechazan de
        forma cerrada como `captura_ambito_interno`;
      - expresiones evaluadas de forma inmediata en el ambito de `fn` (incluidas
        cabeceras exteriores `defaults`/`kw_defaults`/decoradores/anotaciones,
        `generators[0].iter` de generadores/comprehensions y comprehensions
        inmediatos `ListComp`/`SetComp`/`DictComp`), que deben demostrar un
        contexto inocuo en `_clasificar_contexto`.
    """
    alias = set(alias)
    fuera = []
    cam = _mapa_padres(fn)

    # global/nonlocal guardan NOMBRES EN TEXTO (campos .names), no nodos Name:
    # un recorrido de nodos Name jamas los veria. Se comprueban aparte.
    for nodo in ast.walk(fn):
        if isinstance(nodo, (ast.Global, ast.Nonlocal)):
            for nom in nodo.names:
                if nom in alias:
                    fuera.append(('global_nonlocal', nodo.lineno,
                                  '%s %s' % (type(nodo).__name__.lower(), nom)))
        # `with ... as <alias>` en el ambito de `fn` re-liga el propio nombre
        # del alias al objeto que devuelve el contexto.
        if isinstance(nodo, (ast.With, ast.AsyncWith)):
            for it in nodo.items:
                if it.optional_vars is not None:
                    objetivos = {n.id for n in ast.walk(it.optional_vars)
                                 if isinstance(n, ast.Name)
                                 and _ambito(fn, n, n.id, cam)}
                    choca = objetivos & alias
                    if choca:
                        fuera.append(('with_as_alias', nodo.lineno,
                                      'with ... as %s' % ', '.join(sorted(choca))))

    for padre in ast.walk(fn):
        for campo, valor in ast.iter_fields(padre):
            hijos = valor if isinstance(valor, list) else [valor]
            for h in hijos:
                if not isinstance(h, ast.Name) or h.id not in alias:
                    continue
                es_fn, diferido, det_dif = _ambito_info(fn, h, h.id, cam)
                if not es_fn:
                    continue
                # PEP 572: `(arr := ...)` re-liga el alias en el ambito de `fn`
                # (incluso dentro de un comprehension) sin pasar por `Assign`.
                if isinstance(padre, ast.NamedExpr) and campo == 'target':
                    fuera.append(('namedexpr', getattr(h, 'lineno', 0),
                                  '%s := ...' % h.id))
                    continue
                # Asignaciones o borrados en un ambito diferido o cuerpo de
                # clase (p. ej. `class C: arr = ...` o `nonlocal`) tampoco son
                # trazados por `_caminos`: fallo cerrado.
                if isinstance(h.ctx, (ast.Store, ast.Del)):
                    if diferido:
                        fuera.append(('captura_ambito_interno',
                                      getattr(h, 'lineno', 0), det_dif))
                    continue
                if not isinstance(h.ctx, ast.Load):
                    continue
                if diferido:
                    fuera.append(('captura_ambito_interno',
                                  getattr(h, 'lineno', 0), det_dif))
                    continue
                abuelo = cam.get(padre)
                campo_abuelo = None
                if abuelo is not None:
                    for _c, _v in ast.iter_fields(abuelo):
                        if _v is padre or (isinstance(_v, list)
                                           and any(_x is padre for _x in _v)):
                            campo_abuelo = _c
                            break
                bisabuelo = cam.get(abuelo) if abuelo is not None else None
                tipo, desc = _clasificar_contexto(padre, campo, alias,
                                                  abuelo, campo_abuelo, bisabuelo)
                if tipo is None:
                    continue          # contexto inocuo demostrado
                fuera.append((tipo, getattr(h, 'lineno', 0), desc))
    return fuera


def _analizar_funcion(fn, cont='mm'):
    cam_fn = _mapa_padres(fn)
    out = dict(funcion=fn.name, contenedor=cont, motivo='', avisos=[], variables=[],
               aperturas=_contar_aperturas(fn), caminos=0, vistas={},
               lineas_del=sorted(n.lineno for n in _iter_nodos_ejecucion_propia(fn.body)
                                 if isinstance(n, ast.Delete) and cont in _nombres_del(n)))
    if not out['lineas_del']:
        # Solo es relevante si la funcion TRATA `mm` como contenedor de memmaps:
        # un diccionario y un bucle sobre sus valores. Una variable local que se
        # llame `mm` no es el contenedor del hallazgo.
        es_dict = any(isinstance(n, ast.Assign) and len(n.targets) == 1
                      and isinstance(n.targets[0], ast.Name) and n.targets[0].id == cont
                      and isinstance(n.value, ast.Dict)
                      and _ambito(fn, n.targets[0], cont, cam_fn)
                      for n in _iter_nodos_ejecucion_propia(fn.body))
        itera = any(isinstance(n, (ast.For, ast.AsyncFor))
                    and any(isinstance(x, ast.Name) and x.id == cont
                            and _ambito(fn, x, cont, cam_fn)
                            for x in ast.walk(n.iter))
                    for n in _iter_nodos_ejecucion_propia(fn.body))
        toca = es_dict and itera
        return dict(out, estado=(F_DUDOSO if toca else 'NO_APLICA'),
                    motivo=('usa `%s` como contenedor y no lo libera' % cont) if toca
                    else 'no usa `%s` como contenedor de memmaps' % cont)
    variables = sorted({n.target.id for n in _iter_nodos_ejecucion_propia(fn.body)
                        if isinstance(n, (ast.For, ast.AsyncFor))
                        and isinstance(n.target, ast.Name) and n.target.id != cont
                        and _ambito(fn, n.target, n.target.id, cam_fn)})
    variables = [v for v in variables if _recorre(fn, v, cont)]
    if not variables:
        return dict(out, estado=F_DUDOSO,
                    motivo='no se identifico variable de bucle que recorra %s' % cont)
    # Formas que pueden retener el memmap y que el detector no sigue.
    # Se evaluan POR variable de bucle, con su conjunto de alias. Desconfiar
    # siempre es preferible a ignorar en silencio una construccion que conserve
    # la referencia y luego declarar CONCLUYENTE_TRUE.
    formas = {}
    for var in variables:
        f = _formas_conservadoras(fn, _alias_de(fn.body, var, fn))
        if f:
            formas[var] = f
    rebind = _reasignaciones_previas(fn, cont)
    if rebind:
        return dict(out, estado=F_DUDOSO,
                    motivo='reasignaciones que impiden seguir la traza: %s'
                           % ', '.join('%s@%d' % (n, l) for n, l in rebind))
    # Se evaluan TODAS las variables antes de decidir: si hay mas de una sobre el
    # contenedor y alguna no cumple, no se puede saber cual retiene la ultima
    # referencia y el resultado es dudoso, nunca TRUE.
    peor = None
    for var in variables:
        alias = _alias_de(fn.body, var, fn)
        avisos = []
        caminos = _caminos(fn.body, cont, alias, avisos, fn=fn, cam=cam_fn)
        estado, motivo = _veredicto(caminos, out['aperturas'],
                                    _guardas_de_creacion(fn))
        out['avisos'].extend(avisos)
        out['vistas'][var] = dict(estado=estado, motivo=motivo, caminos=len(caminos))
        out['caminos'] = max(out['caminos'], len(caminos))
        if estado == F_OK:
            out['variables'].append(var)
        else:
            orden = {F_DUDOSO: 0, F_NO: 1}
            if peor is None or orden[estado] > orden[peor[0]]:
                peor = (estado, motivo, len(caminos))
    if formas:
        detalle = '; '.join('%s: %s@%d' % (v, f[0][0], f[0][1])
                            for v, f in sorted(formas.items()))
        out['formas'] = {v: [(x, l, d) for x, l, d in f] for v, f in formas.items()}
        return dict(out, estado=F_DUDOSO,
                    motivo='formas no seguidas que pueden retener la referencia: %s'
                           % detalle)
    if out['variables'] and len(variables) > 1:
        malas = [v for v in variables if out['vistas'].get(v, {}).get('estado') != F_OK]
        if malas:
            return dict(out, estado=F_DUDOSO,
                        motivo='varias variables de bucle sobre %s y no todas '
                               'cumplen: %s' % (cont, ', '.join(sorted(malas))))
    if out['variables']:
        v = out['variables'][0]
        return dict(out, estado=F_OK, motivo=out['vistas'][v]['motivo'])
    if peor is None:
        return dict(out, estado=F_DUDOSO, motivo='no se pudo evaluar')
    return dict(out, estado=peor[0], motivo=peor[1])


def _analizar_cadena(fuente, cont='mm'):
    if isinstance(fuente, str):
        try:
            fuente = ast.parse(fuente)
        except SyntaxError as exc:
            return dict(funciones={}, con_secuencia=[], con_del=[], dudosas=[],
                        funciones_aplicables=0, aperturas_total=0,
                        estado_global=F_DUDOSO, motivo='no analizable: %r' % exc)
    cadena = {}
    for fn in ast.walk(fuente):
        if isinstance(fn, (ast.FunctionDef, ast.AsyncFunctionDef)):
            clave = fn.name if fn.name not in cadena else '%s@%d' % (fn.name, fn.lineno)
            cadena[clave] = _analizar_funcion(fn, cont)
    con_seq = [n for n, r in cadena.items() if r['estado'] == F_OK]
    con_del = [n for n, r in cadena.items() if r['lineas_del']]
    dudosas = [n for n, r in cadena.items() if r['estado'] == F_DUDOSO]
    aplicables = [n for n, r in cadena.items() if r['estado'] != 'NO_APLICA']
    if dudosas:
        global_, motivo = F_DUDOSO, 'funciones sin decidir: %s' % ', '.join(sorted(dudosas))
    elif con_del and all(n in con_seq for n in con_del):
        global_, motivo = F_OK, 'todas las funciones con `del %s` cumplen' % cont
    elif con_del:
        global_ = F_NO
        motivo = 'no cumplen: %s' % ', '.join(sorted(set(con_del) - set(con_seq)))
    else:
        global_, motivo = F_DUDOSO, 'no se encontro `del %s`' % cont
    return dict(funciones=cadena, con_secuencia=sorted(con_seq), con_del=sorted(con_del),
                dudosas=sorted(dudosas), funciones_aplicables=len(aplicables),
                aperturas_total=sum(r['aperturas'] for r in cadena.values()),
                estado_global=global_, motivo=motivo)


def adjudicacion_hallazgo_f(motores):
    """Adjudica F sobre {nombre: ruta}. Lee y analiza; NO ejecuta.
    La validacion dinamica NO se cierra aqui: queda PENDIENTE."""
    por_motor = {}
    for nombre, ruta in sorted(motores.items()):
        try:
            fuente = ast.parse(Path(ruta).read_text(encoding='utf-8', errors='replace'))
        except (SyntaxError, UnicodeDecodeError, OSError) as exc:
            por_motor[nombre] = dict(estado_global=F_DUDOSO,
                                     motivo='no analizable: %r' % exc)
            continue
        por_motor[nombre] = _analizar_cadena(fuente)
    estados = {n: r['estado_global'] for n, r in por_motor.items()}
    if not estados or any(e != F_OK for e in estados.values()):
        global_ = F_DUDOSO
        motivo = 'no todos los motores son concluyentes'
    else:
        global_, motivo = F_OK, 'los motores analizados muestran la secuencia completa'
    return dict(es_analisis_estatico=True, motores=por_motor, estados=estados,
                estado_global=global_, motivo=motivo, validacion_dinamica='PENDIENTE',
                nota='El analisis estatico NO cierra la validacion dinamica.')
def ejecutar(motores_dir, motor, esc, etiqueta, trabajo, protegidos=()):
    """Ejecuta UN escenario sobre UN motor. Las rutas llegan como parametro:
    no hay destino global implicito. Sustituye el rmtree original por la
    exigencia de un arbol nuevo (verificacion en bateria())."""
    trabajo = Path(trabajo)
    rel = Path(etiqueta) / motor / esc
    work = trabajo / rel
    if os.path.lexists(str(work)):
        raise RechazoRutas('%s ya existe: no se reutiliza, no se borra' % work)
    asegurar_dirs(work, trabajo)
    out = work / 'out'
    os.mkdir(str(out), 0o700)
    mix = work / 'mix_copia.wav'
    copiar_nuevo(FIX / 'mix.wav', mix)
    # escribir_manifest() de comun_6g1 usa Path.write_text(), que SOBRESCRIBE.
    # El manifiesto se compone en memoria con su misma estructura y se publica
    # en exclusiva: el destino no puede existir antes ni quedar sobrescrito.
    # (Misma forma que comun_6g1.escribir_manifest; no se modifica el original.)
    man = work / 'manifest.json'
    escribir_nuevo(man, json.dumps(dict(
        mix_original=str(mix),
        pairs=[dict(pair_id='P01', family='6G1', variant='V01',
                    configuration='synthetic', source='synthetic',
                    vocal_path=str(ENTRADAS_GUIAS[0]),
                    vocal_guide=str(ENTRADAS_GUIAS[0]),
                    instrumental_path=str(ENTRADAS_GUIAS[1]),
                    instrumental_guide=str(ENTRADAS_GUIAS[1]))])) )
    snap = work / 'estado.json'
    entradas = [mix] + ENTRADAS_GUIAS
    env = dict(os.environ, SDVSDI_AI_SNAP=str(snap), SDVSDI_AI_OUT=str(out),
               SDVSDI_AI_MIX=str(mix),
               SDVSDI_AI_ENTRADAS=os.pathsep.join(str(p) for p in entradas),
               OMP_NUM_THREADS='1', OPENBLAS_NUM_THREADS='1', MKL_NUM_THREADS='1')
    env.pop('PYTHONPATH', None)
    cmd = [sys.executable, '-B', str(EJECUTOR), esc,
           str(Path(motores_dir) / MOTORES[motor])] + args_motor(motor, esc, man, out)
    p = subprocess.run(cmd, cwd=str(motores_dir), env=env, capture_output=True,
                       text=True, timeout=600)
    estado = json.loads(snap.read_text()) if snap.exists() else {}
    return dict(work=work, out=out, codigo=p.returncode, stdout=p.stdout or '',
                stderr=p.stderr or '', estado=estado, cmd=cmd[3:], snap=snap)

def verificar(motor, esc, r):
    cond, motivo_esp, completo_esp, tras_esp, fallo_cierre, logc_esp, tipo_esp = ESCENARIOS[esc]
    e = r['estado']
    ch = {}

    def c(nombre, ok, detalle=''):
        ch[nombre] = (bool(ok), str(detalle)[:700])

    marca = 'inyeccion AI-%s' % esc
    c('codigo_salida', r['codigo'] == EXIT_PROCESSING, r['codigo'])
    c('nunca_EXIT_OK', r['codigo'] != EXIT_OK, r['codigo'])
    ret = e.get('retorno_run_experiment') or {}
    c('run_experiment_sin_exito', ret.get('codigo') == EXIT_PROCESSING
      and ret.get('ruta_str') is None, ret)
    inj = e.get('inyeccion')
    c('inyeccion_realizada', bool(inj) and inj['detalle'].get('tipo') == tipo_esp,
      inj and inj['detalle'])
    if not inj or not inj.get('provisional'):
        return ch, {}
    prov, final = Path(inj['provisional']), Path(inj['final'])
    pre = e.get('preparar')
    c('protocolo_de_aborto_ejecutado', pre is not None)
    if pre is None:
        return ch, {}
    c('completo_esperado', pre.get('completo') is completo_esp,
      'completo=%s errores=%s' % (pre.get('completo'), pre.get('errores')))
    if fallo_cierre:
        c('error_de_cierre_en_informe', any(marca in str(x) for x in pre.get('errores') or []),
          pre.get('errores'))
    else:
        c('informe_sin_errores_de_cierre', not pre.get('errores'), pre.get('errores'))
    c('log_cerrado_esperado', pre.get('log_cerrado') is logc_esp, pre.get('log_cerrado'))
    ra = e.get('resultado_aborto') or {}
    c('abort_registrado', ra.get('abort_registrado') is True, ra.get('motivo_conservacion'))
    c('traslado_esperado', ra.get('trasladado') is tras_esp,
      (ra.get('trasladado'), ra.get('motivo_conservacion')))
    if not tras_esp and fallo_cierre:
        c('error_en_motivo_de_conservacion', marca in str(ra.get('motivo_conservacion'))
          and 'cierre de recursos incompleto' in str(ra.get('motivo_conservacion')),
          ra.get('motivo_conservacion'))
    if esc == 'E1':
        c('conservacion_por_integridad_sin_traslado',
          ra.get('traslado_solicitado') is False
          and 'traslado no solicitado' in str(ra.get('motivo_conservacion')),
          ra.get('motivo_conservacion'))
    ubic = Path(ra.get('ruta_final') or prov)
    entradas = sorted(os.listdir(r['out']))
    if tras_esp:
        c('trasladado_sin_reemplazo', ubic == Path(str(final) + '_aborted')
          and ubic.is_dir() and not prov.exists() and ident(ubic) == inj['identidad'], ubic.name)
    else:
        c('provisional_conservado_en_su_ubicacion', ubic == prov and prov.is_dir()
          and ident(prov) == inj['identidad'], entradas)
        c('ningun_aborted_creado', not [x for x in entradas if '_aborted' in x], entradas)
    pubs = [x for x in e.get('eventos', []) if x['tipo'] == 'publicar_entrada'
            and not str(x.get('destino', '')).endswith('_aborted')]
    c('sin_publicacion_exitosa', not pubs and final.name not in entradas
      and set(entradas) <= {prov.name, final.name + '_aborted'}, (entradas, pubs))

    ab = leer_abort(ubic) or {}
    c('ABORT_6G1_schema_3', ab.get('schema') == 'abort-6g1/3', ab.get('schema'))
    c('motivo', ab.get('motivo') == motivo_esp, ab.get('motivo'))
    c('resultados_validos_vacio', ab.get('resultados_validos') == [])
    post = inventario(ubic)
    c('ningun_archivo_eliminado', set(inj['archivos']) <= set(post),
      'faltan %s' % sorted(set(inj['archivos']) - set(post)))
    masks = sorted(k for k in inj['archivos'] if k.startswith('masks/'))
    if esc == 'E1':
        c('masks_generadas_y_conservadas', masks and all(k in post for k in masks)
          and all(k in (ab.get('salidas_invalidadas') or []) + (ab.get('conservados') or [])
                  for k in masks), '%d npy: %s' % (len(masks), masks[:4]))

    fe = e.get('fotos', {}).get('entrada_abortar')
    fs = e.get('fotos', {}).get('salida_abortar')
    ff = e.get('fotos', {}).get('fin_proceso')
    c('registro_invocado', fe is not None)
    if fe is None:
        return ch, {}
    c('sin_descriptores_ni_mapeos_al_registrar', fe['descriptores_salida_o_entradas'] == []
      and fe['mapeos_bajo_salida'] == [],
      (fe['descriptores_salida_o_entradas'], fe['mapeos_bajo_salida']))
    c('escritores_cerrados_al_registrar', all(w['cerrado'] for w in fe['escritores']),
      [(os.path.basename(w['ruta']), w['cerrado']) for w in fe['escritores']])
    c('lectores_cerrados_al_registrar', fe['lectores_abiertos'] == [], fe['lectores_abiertos'])
    c('memmaps_liberados_al_registrar', not any(m['vivo'] for m in fe['memmaps']),
      [os.path.basename(m['ruta']) for m in fe['memmaps'] if m['vivo']])
    ev = e.get('eventos', [])
    n_ab = min([x['n'] for x in ev if x['tipo'] == 'abortar_6g1_entrada'] or [10 ** 9])
    n_pre = min([x['n'] for x in ev if x['tipo'] == 'preparar_aborto_entrada'] or [10 ** 9])
    tarde = [x for x in ev if x['n'] > n_ab and x['tipo'] in ('escritor_cerrado', 'lector_cerrado',
                                                              'log_cerrado')]
    c('orden_cierre_antes_del_registro', n_pre < n_ab and not tarde,
      [(x['n'], x['tipo'], os.path.basename(x.get('ruta', '') or '')) for x in ev
       if x['n'] >= inj['n_evento']])
    if ff is not None and fs is not None:
        a_sal = dict(fs['archivos'])
        c('sha_estable_tras_registro', ff['archivos'] == a_sal and post == a_sal,
          sorted(k for k in set(a_sal) | set(post) if a_sal.get(k) != post.get(k)))
        c('sin_escritura_al_terminar', not [d for d in ff['descriptores_salida_o_entradas']
                                            if d['escritura'] is not False]
          and ff['mapeos_bajo_salida'] == [], ff['descriptores_salida_o_entradas'])
    else:
        c('sha_estable_tras_registro', False, 'sin fotos')
    c('sin_gc_en_todo_el_proceso', e.get('gc_deshabilitado_al_inicio') is True
      and e.get('gc_habilitado_al_final') is False
      and all(f.get('gc_habilitado') is False for f in e.get('fotos', {}).values())
      and e.get('gc_colecciones') == e.get('gc_colecciones_al_deshabilitar')
      and e.get('gc_colecciones_posteriores') == [],
      dict(al_deshabilitar=e.get('gc_colecciones_al_deshabilitar'),
           al_final=e.get('gc_colecciones'),
           posteriores=len(e.get('gc_colecciones_posteriores') or [])))

    if esc in ('D1', 'D2'):
        primer = inj['detalle'].get('primer_escritor')
        rel = os.path.relpath(primer, prov) if primer else None
        h = riff(ubic / rel) if rel and (ubic / rel).is_file() else dict(ok=False)
        c('primer_escritor_conocido_cerrado_e_invalidado', rel is not None
          and any(x['tipo'] == 'escritor_cerrado' and x.get('ruta') == primer and x['n'] < n_ab
                  for x in ev)
          and rel in (ab.get('salidas_invalidadas') or [])
          and h.get('ok') and h['riff_size'] == h['tamano'] - 8
          and h['data_offset'] + h['data_size'] == h['tamano'],
          dict(rel=rel, riff=h))
    if esc in ('A1', 'A2'):
        wavs = [k for k in inj['archivos'] if k.endswith('.wav')]
        c('wavs_conservados_e_invalidados', wavs and all(k in post for k in wavs)
          and all(k in (ab.get('salidas_invalidadas') or []) for k in wavs), wavs)
    c('resultado_del_aborto_en_consola', ('trasladado=%s' % tras_esp) in r['stdout'],
      r['stdout'][-300:])
    secuencia = [(x['n'], x['tipo'], os.path.basename(x.get('ruta', '') or ''))
                 for x in ev if x['n'] >= inj['n_evento']]
    extra = dict(inyeccion=inj['detalle'], preparar=dict(completo=pre.get('completo'),
                 log_cerrado=pre.get('log_cerrado'), errores=pre.get('errores')),
                 resultado_aborto=dict(trasladado=ra.get('trasladado'),
                                       ruta_final=ra.get('ruta_final'),
                                       motivo_conservacion=ra.get('motivo_conservacion')),
                 secuencia=secuencia, ubicacion_final=str(ubic),
                 masks_en_inyeccion=len(masks))
    return ch, extra
def bateria(motores_dir, etiqueta, trabajo, ev_iny, guardar_estados=False, ev_raiz=None):
    """Recorre los 27 casos. `trabajo` y `ev_iny` llegan como parametro y se
    propagan: ninguno de los dos es global. Los escenarios, las condiciones y
    `verificar` NO cambian.

    `ev_raiz` es el evidence-dir ya creado. `ev_iny` (inyecciones_auditoria_6g1)
    se crea SIEMPRE bajo `ev_raiz`, nunca pasandose a si misma como raiz: eso
    era un no-op silencioso que dejaba la carpeta sin crear.
    """
    trabajo, ev_iny = Path(trabajo), Path(ev_iny)
    ev_raiz = Path(ev_raiz) if ev_raiz is not None else ev_iny.parent
    filas, detalle = [], {}
    for motor in MOTORES:
        for esc in ESCENARIOS:
            r = ejecutar(motores_dir, motor, esc, etiqueta, trabajo)
            try:
                ch, extra = verificar(motor, esc, r)
            except Exception as exc:
                ch, extra = {'verificador': (False, repr(exc))}, {}
            ok = all(v[0] for v in ch.values())
            fallos = [k for k, v in ch.items() if not v[0]]
            af = atribucion_f(r, fallos)
            detalle['%s/%s' % (motor, esc)] = dict(atribuible_solo_a_hallazgo_F=af,
                condicion=ESCENARIOS[esc][0], codigo=r['codigo'], argumentos=r['cmd'],
                comprobaciones={k: dict(ok=v[0], detalle=v[1]) for k, v in ch.items()},
                veredicto='PASS' if ok else 'FAIL', fallos=fallos, **extra,
                stdout_tail=r['stdout'][-1500:], stderr_tail=r['stderr'][-1500:])
            filas.append(dict(prueba=esc, motor=motor, condicion=ESCENARIOS[esc][0],
                              codigo=r['codigo'],
                              completo=(extra.get('preparar') or {}).get('completo'),
                              log_cerrado=(extra.get('preparar') or {}).get('log_cerrado'),
                              trasladado=(extra.get('resultado_aborto') or {}).get('trasladado'),
                              comprobaciones='%d/%d' % (sum(v[0] for v in ch.values()), len(ch)),
                              fallos=';'.join(fallos), veredicto='PASS' if ok else 'FAIL',
                              atribuible_solo_a_F='' if af is None else af))
            if guardar_estados and r['snap'].exists():
                asegurar_dirs(ev_iny, ev_raiz)
                escribir_nuevo(ev_iny / ('%s_%s.json' % (motor, esc)),
                               r['snap'].read_text(encoding='utf-8'))
            print('%-8s %-3s codigo=%-4s %s %s%s' % (motor, esc, r['codigo'],
                                                     'PASS' if ok else 'FAIL', ','.join(fallos),
                                                     '' if af is None else ' [solo F=%s]' % af),
                  flush=True)
    return filas, detalle


def main(argv=None):
    """Valida las rutas ANTES de tocar nada. Cualquier rechazo sale con codigo 2.
    `--raiz-oficial` es obligatorio: no se infiere de RAIZ.parent."""
    ap = argparse.ArgumentParser()
    ap.add_argument('--raiz-oficial', required=True)
    ap.add_argument('--work-root', required=True)
    ap.add_argument('--evidence-dir', required=True)
    ap.add_argument('--base', default=None)
    ap.add_argument('--etiqueta-base', default='base')
    a = ap.parse_args(argv)
    v = validar_rutas(a.raiz_oficial, RAIZ, a.work_root, a.evidence_dir, a.base)
    if not v['ok']:
        print('RECHAZO de rutas: %s' % v['motivo'], file=sys.stderr)
        return EXIT_RECHAZO
    try:
        crear_dir_exclusivo(v['work'], [('la raiz oficial', v['oficial_id'])])
        crear_dir_exclusivo(v['ev'], [('la raiz oficial', v['oficial_id'])])
        ev_iny = v['ev'] / 'inyecciones_auditoria_6g1'
        asegurar_dirs(ev_iny, v['ev'])   # bajo evidence-dir, ya creado arriba
    except (RechazoRutas, OSError) as exc:
        print('RECHAZO al crear destinos: %s' % exc, file=sys.stderr)
        return EXIT_RECHAZO
    res = dict(schema='pruebas-auditoria-cierre-6g1/2', entorno=entorno(),
               motores_sha256={m: sha_file(MOT / n) for m, n in MOTORES.items()},
               modulo_sha256=sha_file(MOT / 'lectura_segura_6g1.py'),
               escenarios={k: dict(condicion=v_[0], motivo=v_[1], completo=v_[2],
                                   trasladado=v_[3], fallo_de_cierre=v_[4],
                                   log_cerrado=v_[5], inyeccion=v_[6])
                           for k, v_ in ESCENARIOS.items()},
               argumentos_motor='--mode full_processing [+ --keep-masks en Hardened/EVO sólo en E1]; '
                                'Mix = copia en la carpeta de trabajo',
               aislamiento=dict(raiz_oficial=str(v['oficial']), copia=str(v['copia']),
                                work_root=str(v['work']), evidence_dir=str(v['ev']),
                                reglas='rutas obligatorias; sin rmtree; destinos nuevos; '
                                       'componentes, no prefijos; sin solape ni anidamiento; '
                                       'enlaces y ancestros resueltos; sin sobrescrituras'))
    if a.base:
        bdir = v['base']
        print('== diagnóstico sobre %s (%s)' % (bdir, a.etiqueta_base))
        fb, db = bateria(bdir, a.etiqueta_base, v['work'], ev_iny, ev_raiz=v['ev'])
        res['diagnostico_base'] = dict(
            etiqueta=a.etiqueta_base, carpeta=str(bdir),
            motores_sha256={m: sha_file(bdir / n) for m, n in MOTORES.items()},
            filas=fb, detalle=db,
            resumen=dict(pass_=sum(f['veredicto'] == 'PASS' for f in fb), total=len(fb)))
    print('== motores corregidos (%s)' % MOT)
    filas, det = bateria(MOT, 'corregido', v['work'], ev_iny,
                         guardar_estados=True, ev_raiz=v['ev'])
    res.update(filas=filas, detalle=det,
               resumen=dict(pass_=sum(f['veredicto'] == 'PASS' for f in filas), total=len(filas),
                            fail_atribuibles_solo_a_F=sum(f['atribuible_solo_a_F'] is True
                                                          for f in filas),
                            fail_no_atribuibles=sum(f['atribuible_solo_a_F'] is False
                                                    for f in filas)),
               hallazgo_F=dict(recurso=RECURSO_F, comprobaciones_afectadas=sorted(CHECKS_F),
                               causa='variable de bucle `arr` de `for arr in mm.values(): '
                                     'arr.flush()` retiene el último memmap tras `del mm`',
                               detector=_analizar_cadena(ast.parse(
                                   (MOT / 'lectura_segura_6g1.py').read_text(
                                       encoding='utf-8', errors='replace'))),
                               corregido_en_codigo=None,
                               validacion_dinamica='PENDIENTE'))
    escribir_nuevo(v['ev'] / 'pruebas_auditoria_cierre_6g1.json',
                   json.dumps(res, indent=2, ensure_ascii=False, default=str) + '\n')
    bidx = {(f['prueba'], f['motor']): f for f in res.get('diagnostico_base', {}).get('filas', [])}
    cols = ['prueba', 'motor', 'condicion', 'codigo', 'completo', 'log_cerrado', 'trasladado',
            'comprobaciones', 'fallos', 'veredicto', 'atribuible_solo_a_F', 'codigo_base',
            'veredicto_base', 'fallos_base']
    salida = io.StringIO()
    wr = csv.DictWriter(salida, fieldnames=cols)
    wr.writeheader()
    for f in filas:
        b = bidx.get((f['prueba'], f['motor']), {})
        wr.writerow(dict(f, codigo_base=b.get('codigo', ''), veredicto_base=b.get('veredicto', ''),
                         fallos_base=b.get('fallos', '')))
    escribir_nuevo(v['ev'] / 'matriz_auditoria_cierre_6g1.csv', salida.getvalue())
    print('RESUMEN corregido: %d/%d PASS (FAIL sólo-F=%d, FAIL otros=%d)'
          % (res['resumen']['pass_'], res['resumen']['total'],
             res['resumen']['fail_atribuibles_solo_a_F'], res['resumen']['fail_no_atribuibles']))
    if 'diagnostico_base' in res:
        print('RESUMEN base (%s): %d/%d PASS' % (a.etiqueta_base,
                                                 res['diagnostico_base']['resumen']['pass_'],
                                                 res['diagnostico_base']['resumen']['total']))
    return 0 if res['resumen']['pass_'] == res['resumen']['total'] else 1


if __name__ == '__main__':
    sys.exit(main())
