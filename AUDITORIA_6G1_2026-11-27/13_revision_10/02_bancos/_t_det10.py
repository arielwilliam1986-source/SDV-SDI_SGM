"""BANCO ADVERSARIAL INDEPENDIENTE — REVISION 9 (`_t_det10.py`, punto 4 de Cris).

Cubre de forma sistematica las 12 familias de casos exigidas en la Revision 9
para el analisis de ambitos internos (`_ambito_info`, `_ambito`, `_alias_de`,
`_reasignaciones_previas`, `_formas_conservadoras`, `_clasificar_contexto` y
`_analizar_cadena`):

  1. `(arr for arr in arr)` (iterable exterior evaluado al crear el generador).
  2. `(x for x in arr)` (iterable exterior sin colision de nombre).
  3. `lambda arr=arr: None` y `lambda *, arr=arr: None` (defaults exteriores).
  4. `def f(arr=arr): ...`, `def f(*, arr=arr): ...`, `async def f(arr=arr): ...`.
  5. `lambda` con parametro local y sin captura externa (`CONCLUYENTE_TRUE`).
  6. `def` anidada con parametro/variable local y sin captura externa (`CONCLUYENTE_TRUE`).
  7. Comprehensions que ligan `arr` y usan `arr` en el iterable exterior.
  8. Generadores y comprehensions anidados / multiclausula (positivos y negativos).
  9. Referencias capturadas en expresiones de comprehensions, generadores y cierres.
  10. Referencias que NO sobreviven a la evaluacion de una comprehension inmediata
      y sombreado genuino de motor (`CONCLUYENTE_TRUE`).
  11. Alias explicitos `b = arr` combinados con ambitos internos y liberacion.
  12. Decoradores, anotaciones, clases internas, `NamedExpr` (`:=`), funciones
      homonimas anidadas, `try/except*`, `match` y casos negativos de sintaxis
      invalida (`SyntaxError`).

Regla estricta:
  - Ningun caso negativo o incierto puede devolver jamas `CONCLUYENTE_TRUE`.
  - Los controles positivos legitimos sin captura externa ni supervivencia de
    referencia deben seguir dando `CONCLUYENTE_TRUE`.
  - Ejecucion 100 % estatica (solo `ast` / `tempfile` para prueba de `SyntaxError`
    en `adjudicacion_hallazgo_f`), sin importar NumPy ni ejecutar ningun motor.
"""
import ast
import importlib.util
import os
import sys
import tempfile
from pathlib import Path

sys.dont_write_bytecode = True

REPO = Path('/home/user/SDV-SDI_SGM')
sys.path.insert(0, str(REPO / 'ETAPA_6G1_CORRECCION_LECTURA_SEGURA' / 'scripts'))


def _localizar_propuesta():
    env = os.environ.get('PROPUESTA_6G1')
    if env:
        return Path(env)
    aqui = Path(__file__).resolve()
    cand = aqui.parent.parent / '01_propuesta' / 'pruebas_auditoria_cierre_6g1.PROPUESTA.py'
    if cand.is_file():
        return cand
    return Path('/tmp/prop6g1/pruebas_auditoria_cierre_6g1.PROPUESTA.py')


RUTA_PROP = _localizar_propuesta()
spec = importlib.util.spec_from_file_location('propuesta_6g1_r9', str(RUTA_PROP))
m = importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)


BASE = """\
def f(p, v_regs, spans):
    mm = {{}}
    mm['k'] = _open_memmap(p)
    for arr in mm.values():
        arr.flush()
{cuerpo}
    arr = None
    del mm
"""


# (id, categoria, descripcion, cuerpo_extra, esperado_exacto)
CASOS_FUNCION = [
    # --- 1 & 2. Expresiones generadoras simples sobre `arr` ---
    ('R01', 'genexp-iter',
     'Caso A: g = (arr for arr in arr) evalua iter exterior y retiene',
     '    g = (arr for arr in arr)',
     'NO_CONCLUYENTE'),
    ('R02', 'genexp-iter',
     'Control: g = (x for x in arr) evalua iter exterior y retiene',
     '    g = (x for x in arr)',
     'NO_CONCLUYENTE'),

    # --- 3. Lambdas con defaults evaluados en ambito exterior ---
    ('R03', 'lambda-def',
     'Caso B: holder = lambda arr=arr: None retiene en __defaults__',
     '    holder = lambda arr=arr: None',
     'NO_CONCLUYENTE'),
    ('R04', 'lambda-def',
     'Lambda con kw_defaults exterior: holder = lambda *, arr=arr: None',
     '    holder = lambda *, arr=arr: None',
     'NO_CONCLUYENTE'),
    ('R05', 'lambda-def',
     'Lambda cuyo default envuelve vista: holder = lambda x=arr[0:2]: x',
     '    holder = lambda x=arr[0:2]: x',
     'NO_CONCLUYENTE'),

    # --- 4. Funciones anidadas con defaults evaluados en ambito exterior ---
    ('R06', 'def-default',
     'Caso C: def holder(arr=arr): return None retiene en __defaults__',
     '    def holder(arr=arr):\n        return None',
     'NO_CONCLUYENTE'),
    ('R07', 'def-default',
     'def anidada con kw_defaults exterior: def holder(*, arr=arr): return None',
     '    def holder(*, arr=arr):\n        return None',
     'NO_CONCLUYENTE'),
    ('R08', 'def-default',
     'async def anidada con default exterior: async def holder(arr=arr): ...',
     '    async def holder(arr=arr):\n        return None',
     'NO_CONCLUYENTE'),
    ('R09', 'def-default',
     'def posonly con default exterior: def holder(arr=arr, /): return None',
     '    def holder(arr=arr, /):\n        return None',
     'NO_CONCLUYENTE'),

    # --- 5. Lambdas con parametro local y SIN captura externa (POSITIVOS) ---
    ('R10', 'lambda-pos',
     'CONTROL POSITIVO: lambda arr: arr[0] (parametro local, sin captura)',
     '    h = lambda arr: arr[0]',
     'CONCLUYENTE_TRUE'),
    ('R11', 'lambda-pos',
     'CONTROL POSITIVO: lambda arr, lo, hi: arr[lo:hi].sum() (sin captura)',
     '    h = lambda arr, lo, hi: arr[lo:hi].sum()',
     'CONCLUYENTE_TRUE'),
    ('R12', 'lambda-pos',
     'CONTROL POSITIVO: lambda *arr, **kw: len(arr) (vararg local)',
     '    h = lambda *arr, **kw: len(arr)',
     'CONCLUYENTE_TRUE'),
    ('R13', 'lambda-pos',
     'CONTROL POSITIVO: lambda arr=None: arr (default literal inocuo)',
     '    h = lambda arr=None: arr',
     'CONCLUYENTE_TRUE'),

    # --- 6. `def` anidada con parametro/local y SIN captura externa (POSITIVOS) ---
    ('R14', 'def-pos',
     'CONTROL POSITIVO: def f_loc(arr): return arr[0] (parametro local)',
     '    def f_loc(arr):\n        return arr[0]',
     'CONCLUYENTE_TRUE'),
    ('R15', 'def-pos',
     'CONTROL POSITIVO: def f_loc(arr): b = arr; return b (alias local interno)',
     '    def f_loc(arr):\n        b = arr\n        return b',
     'CONCLUYENTE_TRUE'),
    ('R16', 'def-pos',
     'CONTROL POSITIVO: def f_loc(): arr = [1, 2]; return arr[0] (local puro)',
     '    def f_loc():\n        arr = [1, 2]\n        return arr[0]',
     'CONCLUYENTE_TRUE'),
    ('R17', 'def-pos',
     'CONTROL POSITIVO: def f_loc(arr): otra(arr); return arr (llamada sobre param local)',
     '    def f_loc(arr):\n        otra(arr)\n        return arr',
     'CONCLUYENTE_TRUE'),
    ('R18', 'def-pos',
     'CONTROL POSITIVO: async def f_loc(arr): return arr[0] (async local)',
     '    async def f_loc(arr):\n        return arr[0]',
     'CONCLUYENTE_TRUE'),
    ('R19', 'def-pos',
     'CONTROL POSITIVO: doble anidamiento def ext(arr): def int_(): return arr',
     '    def ext(arr):\n        def int_():\n            return arr\n        return int_',
     'CONCLUYENTE_TRUE'),

    # --- 7. Comprehensions que ligan `arr` y usan `arr` en iterable exterior ---
    ('R20', 'comp-iter',
     'ListComp con iter exterior homonimo: xs = [arr for arr in arr]',
     '    xs = [arr for arr in arr]',
     'NO_CONCLUYENTE'),
    ('R21', 'comp-iter',
     'SetComp con iter exterior homonimo: s = {arr for arr in arr}',
     '    s = {arr for arr in arr}',
     'NO_CONCLUYENTE'),
    ('R22', 'comp-iter',
     'DictComp con iter exterior homonimo: d = {k: arr for k, arr in arr.items()}',
     '    d = {k: arr for k, arr in arr.items()}',
     'NO_CONCLUYENTE'),
    ('R23', 'comp-iter',
     'DictComp directa: d = {i: arr for i, arr in enumerate(arr)}',
     '    d = {i: arr for i, arr in enumerate(arr)}',
     'NO_CONCLUYENTE'),

    # --- 8. Generadores y comprehensions anidados / multiclausula ---
    ('R24', 'gen-anid',
     'GeneratorExp 2 clausulas: (arr for x in v_regs for arr in arr) captura en iter[1]',
     '    g = (arr for x in v_regs for arr in arr)',
     'NO_CONCLUYENTE'),
    ('R25', 'gen-anid',
     'ListComp 2 clausulas: [arr for x in v_regs for arr in arr] usa arr externo en iter[1]',
     '    xs = [arr for x in v_regs for arr in arr]',
     'NO_CONCLUYENTE'),
    ('R26', 'gen-anid',
     'GeneratorExp 2 clausulas: (x for _ in v_regs for x in arr) captura diferida en iter[1]',
     '    g = (x for _ in v_regs for x in arr)',
     'NO_CONCLUYENTE'),
    ('R27', 'gen-anid',
     'Generador anidado: ((arr for arr in arr) for _ in v_regs) captura arr externo',
     '    g = ((arr for arr in arr) for _ in v_regs)',
     'NO_CONCLUYENTE'),
    ('R28', 'gen-anid',
     'ListComp dentro de GeneratorExp perezoso: ([arr.shape for _ in y] for y in v_regs)',
     '    g = ([arr.shape for _ in y] for y in v_regs)',
     'NO_CONCLUYENTE'),
    ('R29', 'gen-anid',
     'CONTROL POSITIVO multiclausula: (y for arr in v_regs for y in arr) sombrea antes de iter[1]',
     '    g = (y for arr in v_regs for y in arr)',
     'CONCLUYENTE_TRUE'),
    ('R30', 'gen-anid',
     'CONTROL POSITIVO generador anidado: ((arr for arr in y) for y in v_regs)',
     '    g = ((arr for arr in y) for y in v_regs)',
     'CONCLUYENTE_TRUE'),
    ('R31', 'gen-anid',
     'CONTROL POSITIVO ListComp multiclausula: [y for arr in v_regs for y in arr]',
     '    xs = [y for arr in v_regs for y in arr]',
     'CONCLUYENTE_TRUE'),

    # --- 9. Referencias capturadas en expresiones de comprehensions y cierres ---
    ('R32', 'comp-cap',
     'ListComp captura objeto en elt: xs = [arr for _ in v_regs]',
     '    xs = [arr for _ in v_regs]',
     'NO_CONCLUYENTE'),
    ('R33', 'comp-cap',
     'ListComp captura vista en elt: xs = [arr[lo:hi] for lo, hi in spans]',
     '    xs = [arr[lo:hi] for lo, hi in spans]',
     'NO_CONCLUYENTE'),
    ('R34', 'comp-cap',
     'DictComp captura objeto en value: d = {k: arr for k in v_regs}',
     '    d = {k: arr for k in v_regs}',
     'NO_CONCLUYENTE'),
    ('R35', 'comp-cap',
     'SetComp captura objeto en elt: s = {arr for _ in v_regs}',
     '    s = {arr for _ in v_regs}',
     'NO_CONCLUYENTE'),
    ('R36', 'comp-cap',
     'ListComp captura tupla con arr: xs = [(arr, x) for x in v_regs]',
     '    xs = [(arr, x) for x in v_regs]',
     'NO_CONCLUYENTE'),
    ('R37', 'comp-cap',
     'ListComp usa arr en filtro `if`: xs = [x for x in v_regs if arr]',
     '    xs = [x for x in v_regs if arr]',
     'NO_CONCLUYENTE'),
    ('R38', 'comp-cap',
     'GeneratorExp perezoso captura `arr` incluso para `.shape`: g = (arr.shape for _ in v_regs)',
     '    g = (arr.shape for _ in v_regs)',
     'NO_CONCLUYENTE'),
    ('R39', 'cierre-cap',
     'Lambda captura `arr` externo: h = lambda: arr',
     '    h = lambda: arr',
     'NO_CONCLUYENTE'),
    ('R40', 'cierre-cap',
     'Lambda captura `arr` externo para metadato diferido: h = lambda: arr.shape',
     '    h = lambda: arr.shape',
     'NO_CONCLUYENTE'),
    ('R41', 'cierre-cap',
     'def anidada captura `arr` en asignacion local: def h(): x = arr',
     '    def h():\n        x = arr\n        return x',
     'NO_CONCLUYENTE'),
    ('R42', 'cierre-cap',
     'Generador anidado suspendido captura `arr`: def h(): x = arr; yield 1',
     '    def h():\n        x = arr\n        yield 1\n    g = h()',
     'NO_CONCLUYENTE'),

    # --- 10. Referencias que NO sobreviven a comprehension inmediata (POSITIVOS) ---
    ('R43', 'comp-inmed',
     'CONTROL POSITIVO: [arr.shape for _ in v_regs] lee metadato inmutable y termina',
     '    xs = [arr.shape for _ in v_regs]',
     'CONCLUYENTE_TRUE'),
    ('R44', 'comp-inmed',
     'CONTROL POSITIVO: [len(arr) for _ in v_regs] llamada pura inmediata',
     '    xs = [len(arr) for _ in v_regs]',
     'CONCLUYENTE_TRUE'),
    ('R45', 'comp-inmed',
     'CONTROL POSITIVO: [arr[lo:hi].sum() for lo, hi in spans] reduccion escalar inmediata',
     '    xs = [arr[lo:hi].sum() for lo, hi in spans]',
     'CONCLUYENTE_TRUE'),
    ('R46', 'comp-inmed',
     'CONTROL POSITIVO: [arr[lo:hi].copy() for lo, hi in spans] copia independiente inmediata',
     '    xs = [arr[lo:hi].copy() for lo, hi in spans]',
     'CONCLUYENTE_TRUE'),
    ('R47', 'comp-inmed',
     'CONTROL POSITIVO: [arr[lo:hi].astype(np.float64, copy=True) for lo, hi in spans]',
     '    xs = [arr[lo:hi].astype(np.float64, copy=True) for lo, hi in spans]',
     'CONCLUYENTE_TRUE'),
    ('R48', 'comp-inmed',
     'CONTROL POSITIVO patron motor: {pid: arr[lo:hi] for pid, arr in v_regs.items()}',
     '    d = {pid: arr[lo:hi] for pid, arr in v_regs.items()}',
     'CONCLUYENTE_TRUE'),

    # --- 11. Alias explicitos `b = arr` ---
    ('R49', 'alias-b',
     'Alias explicito sin liberar `b = arr` -> fuga demostrada (CONCLUYENTE_FALSE)',
     '    b = arr',
     'CONCLUYENTE_FALSE'),
    ('R50', 'alias-b',
     'CONTROL POSITIVO: `b = arr; b = None` libera ambos antes de `del mm`',
     '    b = arr\n    b = None',
     'CONCLUYENTE_TRUE'),
    ('R51', 'alias-b',
     'Alias `b = arr` retenido en `g = (b for b in b)` pese a `b = None`',
     '    b = arr\n    g = (b for b in b)\n    b = None',
     'NO_CONCLUYENTE'),
    ('R52', 'alias-b',
     'Alias `b = arr` retenido en `h = lambda b=b: None` pese a `b = None`',
     '    b = arr\n    h = lambda b=b: None\n    b = None',
     'NO_CONCLUYENTE'),
    ('R53', 'alias-b',
     'Alias `b = arr` retenido en `def h(b=b): ...` pese a `b = None`',
     '    b = arr\n    def h(b=b):\n        return None\n    b = None',
     'NO_CONCLUYENTE'),
    ('R54', 'alias-b',
     'CONTROL POSITIVO: `b = arr; xs = [b.shape for _ in v_regs]; b = None`',
     '    b = arr\n    xs = [b.shape for _ in v_regs]\n    b = None',
     'CONCLUYENTE_TRUE'),

    # --- 12. Decoradores, anotaciones, clases, `:=` y estructuras no soportadas ---
    ('R55', 'cabeceras',
     'Decorador evaluado en ambito exterior: @arr sobre def holder(arr)',
     '    @arr\n    def holder(arr):\n        return None',
     'NO_CONCLUYENTE'),
    ('R56', 'cabeceras',
     'Anotaciones de parametro y retorno evaluadas en ambito exterior: def h(arr: arr) -> arr',
     '    def holder(arr: arr) -> arr:\n        return None',
     'NO_CONCLUYENTE'),
    ('R57', 'clase-int',
     'Cuerpo de clase interna `class C: x = arr` (LOAD_CLASSDEREF retiene en C.x)',
     '    class C:\n        x = arr',
     'NO_CONCLUYENTE'),
    ('R58', 'clase-int',
     'Base de clase en ambito exterior `class C(arr): pass`',
     '    class C(arr):\n        pass',
     'NO_CONCLUYENTE'),
    ('R59', 'walrus',
     'PEP 572 `:=` en comprehension re-liga `arr` en el ambito de `f`',
     '    xs = [0 for x in v_regs if (arr := x) is not None]',
     'NO_CONCLUYENTE'),
    ('R60', 'no-soport',
     'Estructura `match arr: case x: pass` no soportada -> fallo cerrado',
     '    match arr:\n        case x:\n            pass',
     'NO_CONCLUYENTE'),
    ('R61', 'no-soport',
     'Estructura Python 3.11 `try ... except*` con liberacion incierta -> NO_CONCLUYENTE',
     '    try:\n        arr = None\n    except* ValueError:\n        pass',
     'NO_CONCLUYENTE'),
]


# Pruebas de modulo / cadena y sintaxis invalida (R62..R65)
def _pruebas_cadena_y_sintaxis():
    resultados = []

    # R62: funcion interna homonima `def f(arr=arr): return None` dentro de `def f(...)`
    src_homonima = """\
def f(p):
    mm = {}
    mm['k'] = _open_memmap(p)
    for arr in mm.values():
        arr.flush()
    def f(arr=arr):
        return None
    arr = None
    del mm
"""
    cad = m._analizar_cadena(ast.parse(src_homonima))
    resultados.append((
        'R62', 'homonima',
        'def anidada homonima `def f(arr=arr)` no sobrescribe veredicto en _analizar_cadena',
        'NO_CONCLUYENTE', cad['estado_global'], cad['motivo'],
    ))

    # R63: sintaxis invalida directa sobre `_analizar_cadena(str)` -> NO_CONCLUYENTE
    src_invalido_1 = "def f(p):\n    mm = {}\n    g = (arr for arr in )\n"
    cad_inv1 = m._analizar_cadena(src_invalido_1)
    resultados.append((
        'R63', 'sintaxis',
        'Sintaxis invalida `g = (arr for arr in )` en _analizar_cadena -> NO_CONCLUYENTE',
        'NO_CONCLUYENTE', cad_inv1['estado_global'], cad_inv1['motivo'],
    ))

    # R64: PEP 572 ilegal `[0 for arr in v_regs if (arr := 1)]` (SyntaxError de Python)
    src_invalido_2 = (
        "def f(p, v_regs):\n"
        "    mm = {}\n"
        "    xs = [0 for arr in v_regs if (arr := 1)]\n"
        "    del mm\n"
    )
    cad_inv2 = m._analizar_cadena(src_invalido_2)
    resultados.append((
        'R64', 'sintaxis',
        'PEP 572 ilegal `[0 for arr in v_regs if (arr := 1)]` -> NO_CONCLUYENTE',
        'NO_CONCLUYENTE', cad_inv2['estado_global'], cad_inv2['motivo'],
    ))

    # R65: `adjudicacion_hallazgo_f` ante fichero con SyntaxError -> NO_CONCLUYENTE
    with tempfile.NamedTemporaryFile('w', suffix='.py', delete=False, encoding='utf-8') as tf:
        tf.write("def roto(arr=):\n    pass\n")
        ruta_tmp = Path(tf.name)
    try:
        adj = m.adjudicacion_hallazgo_f({'MotorRoto': ruta_tmp})
        est = adj['estado_global']
        mot = adj['motores']['MotorRoto']['motivo']
    finally:
        ruta_tmp.unlink(missing_ok=True)
    resultados.append((
        'R65', 'sintaxis',
        'adjudicacion_hallazgo_f sobre fichero con SyntaxError -> NO_CONCLUYENTE',
        'NO_CONCLUYENTE', est, mot,
    ))

    return resultados


print('=' * 130)
print('BANCO ADVERSARIAL INDEPENDIENTE — REVISION 9 (`_t_det10.py`): AMBITOS INTERNOS DEL DETECTOR F')
print('Propuesta evaluada : %s' % RUTA_PROP)
print('=' * 130)
print(f"{'ID':5s} {'Cat':11s} {'Descripcion':68s} {'Esperado':18s} {'Obtenido':18s} {'Resultado'}")
print('-' * 130)

fallos = 0
n_pos = 0
n_neg = 0

for cid, cat, desc, extra, esperado in CASOS_FUNCION:
    if cid == 'R61':
        # En R61 la liberacion ocurre solo dentro del `try` (sin `arr = None` posterior)
        src = (
            "def f(p, v_regs, spans):\n"
            "    mm = {}\n"
            "    mm['k'] = _open_memmap(p)\n"
            "    for arr in mm.values():\n"
            "        arr.flush()\n"
            "    try:\n"
            "        arr = None\n"
            "    except* ValueError:\n"
            "        pass\n"
            "    del mm\n"
        )
    else:
        src = BASE.format(cuerpo=extra)
    fn = ast.parse(src).body[0]
    res = m._analizar_funcion(fn)
    obtenido = res['estado']
    ok = (obtenido == esperado)
    if esperado == 'CONCLUYENTE_TRUE':
        n_pos += 1
    else:
        n_neg += 1
        # Garantia adicional de fallo cerrado: jamas CONCLUYENTE_TRUE en negativos
        if obtenido == 'CONCLUYENTE_TRUE':
            ok = False
    if not ok:
        fallos += 1
    etiqueta = 'PASS' if ok else 'FAIL'
    print(f"{cid:5s} {cat:11s} {desc[:68]:68s} {esperado:18s} {obtenido:18s} {etiqueta}")
    if not ok:
        print(f"        motivo: {res.get('motivo')}")

for cid, cat, desc, esperado, obtenido, mot in _pruebas_cadena_y_sintaxis():
    n_neg += 1
    ok = (obtenido == esperado) and (obtenido != 'CONCLUYENTE_TRUE')
    if not ok:
        fallos += 1
    etiqueta = 'PASS' if ok else 'FAIL'
    print(f"{cid:5s} {cat:11s} {desc[:68]:68s} {esperado:18s} {obtenido:18s} {etiqueta}")
    if not ok:
        print(f"        motivo: {mot}")

total = len(CASOS_FUNCION) + 4
print('-' * 130)
print(f"  TOTAL REVISION 9 (`_t_det10.py`): {total - fallos}/{total} PASS"
      f"   |   negativos/adversariales (nunca C_TRUE): {n_neg}"
      f"   |   positivos legitimos (C_TRUE): {n_pos}")
print('=' * 130)

sys.exit(0 if fallos == 0 else 1)
