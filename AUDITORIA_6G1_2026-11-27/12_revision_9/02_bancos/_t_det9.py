"""BANCO DE LA REVISION 8 (_t_det9.py): firma real de `ndarray.astype` en NumPy 1.26.4 y no regresion de `out=`.

Solo parsea texto con `ast.parse`. No ejecuta motores, ni `main()`, ni `bateria()`, ni NumPy.

Firma verificada en codigo fuente primario de NumPy 1.26.4
(`numpy/core/src/multiarray/methods.c`, `array_astype`, `npy_parse_arguments`,
lineas 853-877; `conversion_utils.c` y `numpy/core/memmap.py` lineas 289-300):

    ndarray.astype(dtype, order='K', casting='unsafe', subok=True, copy=True)

Indices posicionales base 0 en AST:
  0: dtype   (obligatorio)
  1: order   (opcional: None o {'C','F','A','K'}, insensible a mayusculas)
  2: casting (opcional: {'no','equiv','safe','same_kind','unsafe'}; rechaza None y bool)
  3: subok   (opcional: bool)
  4: copy    (opcional: bool; debe ser literal AST True para demostrar copia)

Cubre todos los controles exigidos por Cris en la Revision 8:
  1. Controles minimos obligatorios sobre `astype` (Q01..Q10).
  2. Combinaciones posicional + keyword validas segun firma 1.26.4 (Q11..Q15).
  3. Ausencia de `copy` explicito o de `dtype` obligatorio (Q16..Q19).
  4. Exceso de posicionales, keywords desconocidos y colisiones/duplicados (Q20..Q28).
  5. Literales incompatibles con `dtype`, `order`, `casting`, `subok`, `copy` (Q29..Q38).
  6. Preservacion intacta del criterio conservador R7 para `out=` (Q39..Q41) y
     defensa AST frente a keywords repetidos sinteticos (Q42).
"""
import ast
import hashlib
import importlib.util
import os
import sys
import textwrap
from pathlib import Path

sys.dont_write_bytecode = True


def _localizar_propuesta():
    cand = []
    if os.environ.get('PROPUESTA_6G1'):
        cand.append(Path(os.environ['PROPUESTA_6G1']))
    aqui = Path(__file__).resolve().parent
    cand += [
        aqui / 'pruebas_auditoria_cierre_6g1.PROPUESTA.py',
        aqui.parent / '01_propuesta' / 'pruebas_auditoria_cierre_6g1.PROPUESTA.py',
        aqui.parent.parent / '01_propuesta' / 'pruebas_auditoria_cierre_6g1.PROPUESTA.py',
        Path('/tmp/prop6g1/pruebas_auditoria_cierre_6g1.PROPUESTA.py'),
    ]
    for c in cand:
        if c.is_file():
            return c
    raise SystemExit('No encuentro la PROPUESTA; define PROPUESTA_6G1=<ruta>')


def _asegurar_dependencias():
    aqui = Path(__file__).resolve().parent
    for cand in (aqui, Path('/home/user/SDV-SDI_SGM/ETAPA_6G1_CORRECCION_LECTURA_SEGURA/scripts')):
        if (cand / 'comun_6g1.py').is_file():
            if str(cand) not in sys.path:
                sys.path.insert(0, str(cand))
            return cand
    return None


_asegurar_dependencias()
RUTA = _localizar_propuesta()
_spec = importlib.util.spec_from_file_location('propuesta_6g1', str(RUTA))
m = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(m)

OK, NO, DUD = m.F_OK, m.F_NO, m.F_DUDOSO
SHA = hashlib.sha256(RUTA.read_bytes()).hexdigest()

CARGA = 'np.load(p / "m.npy", mmap_mode="r")'
CAB = ('''def f():
    mm = {}
    for i in r:
        mm[i] = ''' + CARGA + '''
    for arr in mm.values():
%s
        arr.flush()
''')

CASOS = []


def pos(cid, familia, desc, expr_cuerpo):
    cuerpo = f'''
    view = {expr_cuerpo}
    arr = None
    del mm
'''
    CASOS.append((cid, familia, desc, OK, CAB % textwrap.indent(textwrap.dedent(cuerpo).strip(), '        ')))


def neg(cid, familia, desc, expr_cuerpo, pre=''):
    pre_str = (pre + '\n    ') if pre else ''
    cuerpo = f'''
    {pre_str}view = {expr_cuerpo}
    arr = None
    del mm
'''
    CASOS.append((cid, familia, desc, DUD, CAB % textwrap.indent(textwrap.dedent(cuerpo).strip(), '        ')))


# =========================================================================
# 1. CONTROLES MINIMOS OBLIGATORIOS DE CRIS (R8)
# =========================================================================
pos('Q01', 'min-r8', 'astype(dtype, copy=True) [control positivo valido]',
    'arr[lo:hi].astype(np.float32, copy=True)')
neg('Q02', 'min-r8', 'astype(dtype, copy=False) [control negativo]',
    'arr[lo:hi].astype(np.float32, copy=False)')
neg('Q03', 'min-r8', 'astype(dtype, copy=variable) [control negativo]',
    'arr[lo:hi].astype(np.float32, copy=variable)', pre='variable = True')
pos('Q04', 'min-r8', 'astype(dtype, "C", "unsafe", True, True) [pos 4 = copy=True]',
    'arr[lo:hi].astype(np.float32, "C", "unsafe", True, True)')
neg('Q05', 'min-r8', 'astype(dtype, "C", "unsafe", True, False) [pos 4 = copy=False]',
    'arr[lo:hi].astype(np.float32, "C", "unsafe", True, False)')
neg('Q06', 'min-r8', 'astype(dtype, "C", True) [pos 2 es casting, NO copy; corrige P19]',
    'arr[lo:hi].astype(np.float32, "C", True)')
neg('Q07', 'min-r8', 'astype(dtype, *args) [expansion posicional]',
    'arr[lo:hi].astype(np.float32, *args)', pre='args = ("C", "unsafe", True, True)')
neg('Q08', 'min-r8', 'astype(dtype, **kwargs) [expansion keyword]',
    'arr[lo:hi].astype(np.float32, **kwargs)', pre='kwargs = {"copy": True}')
pos('Q09', 'min-r8', 'astype(dtype, casting="unsafe", copy=True) [control positivo valido]',
    'arr[lo:hi].astype(np.float32, casting="unsafe", copy=True)')
neg('Q10', 'min-r8', 'astype(dtype, casting="unsafe", copy=variable) [control negativo]',
    'arr[lo:hi].astype(np.float32, casting="unsafe", copy=variable)', pre='variable = True')

# =========================================================================
# 2. COMBINACIONES POSICIONAL + KEYWORD VALIDAS EN NUMPY 1.26.4 (POSITIVOS)
# =========================================================================
pos('Q11', 'pos-val', 'astype(np.float64, order="K", subok=False, copy=True) [keywords mixtos]',
    'arr[lo:hi].astype(np.float64, order="K", subok=False, copy=True)')
pos('Q12', 'pos-val', 'astype(np.float64, "K", "unsafe", False, True) [subok=False, pos 4=True]',
    'arr[lo:hi].astype(np.float64, "K", "unsafe", False, True)')
pos('Q13', 'pos-val', 'astype(dtype=np.float32, copy=True) [dtype obligatorio por keyword]',
    'arr[lo:hi].astype(dtype=np.float32, copy=True)')
pos('Q14', 'pos-val', 'astype("<f4", "F", casting="same_kind", subok=False, copy=True)',
    'arr[lo:hi].astype("<f4", "F", casting="same_kind", subok=False, copy=True)')
pos('Q15', 'pos-val', 'astype(np.int16, None, "safe", True, copy=True) [order=None valido]',
    'arr[lo:hi].astype(np.int16, None, "safe", True, copy=True)')

# =========================================================================
# 3. AUSENCIA DE `copy` EXPLICITO O DE `dtype` OBLIGATORIO (NEGATIVOS)
# =========================================================================
neg('Q16', 'omision', 'astype(np.float32) sin copy explicito [default no admitido]',
    'arr[lo:hi].astype(np.float32)')
neg('Q17', 'omision', 'astype(np.float32, "C", "unsafe", True) [4 pos: falta 5o arg copy]',
    'arr[lo:hi].astype(np.float32, "C", "unsafe", True)')
neg('Q18', 'omision', 'astype(copy=True) [falta dtype obligatorio]',
    'arr[lo:hi].astype(copy=True)')
neg('Q19', 'omision', 'astype() [0 argumentos: faltan dtype y copy]',
    'arr[lo:hi].astype()')

# =========================================================================
# 4. EXCESO DE POSICIONALES, KEYWORDS AJENOS Y ARGUMENTOS DUPLICADOS
# =========================================================================
neg('Q20', 'exceso', 'astype con 6 posicionales (>5 de la firma)',
    'arr[lo:hi].astype(np.float32, "C", "unsafe", True, True, True)')
neg('Q21', 'kw-ajeno', 'astype(np.float32, copy=True, out=buf) [keyword out inexistente]',
    'arr[lo:hi].astype(np.float32, copy=True, out=buf)')
neg('Q22', 'kw-ajeno', 'astype(np.float32, copy=True, foo=1) [keyword desconocido]',
    'arr[lo:hi].astype(np.float32, copy=True, foo=1)')
neg('Q23', 'duplic', 'astype(np.float32, dtype=np.float64, copy=True) [dtype duplicado]',
    'arr[lo:hi].astype(np.float32, dtype=np.float64, copy=True)')
neg('Q24', 'duplic', 'astype(np.float32, "C", order="F", copy=True) [order duplicado]',
    'arr[lo:hi].astype(np.float32, "C", order="F", copy=True)')
neg('Q25', 'duplic', 'astype(np.float32, "C", "unsafe", casting="safe", copy=True) [casting dup]',
    'arr[lo:hi].astype(np.float32, "C", "unsafe", casting="safe", copy=True)')
neg('Q26', 'duplic', 'astype(np.float32, "C", "unsafe", True, subok=False, copy=True) [subok dup]',
    'arr[lo:hi].astype(np.float32, "C", "unsafe", True, subok=False, copy=True)')
neg('Q27', 'duplic', 'astype(np.float32, "C", "unsafe", True, True, copy=True) [copy duplicado]',
    'arr[lo:hi].astype(np.float32, "C", "unsafe", True, True, copy=True)')
neg('Q28', 'duplic', 'astype(np.float32, "C", "unsafe", True, False, copy=True) [copy dup contrad]',
    'arr[lo:hi].astype(np.float32, "C", "unsafe", True, False, copy=True)')

# =========================================================================
# 5. ARGUMENTOS INCOMPATIBLES CON LA FIRMA DOCUMENTADA (NEGATIVOS)
# =========================================================================
neg('Q29', 'incomp', 'astype(np.float32, casting=True, copy=True) [casting=True invalido]',
    'arr[lo:hi].astype(np.float32, casting=True, copy=True)')
neg('Q30', 'incomp', 'astype(np.float32, "C", True, True, True) [pos 2 casting=True invalido]',
    'arr[lo:hi].astype(np.float32, "C", True, True, True)')
neg('Q31', 'incomp', 'astype(np.float32, casting="invalid", copy=True) [casting fuera dominio]',
    'arr[lo:hi].astype(np.float32, casting="invalid", copy=True)')
neg('Q32', 'incomp', 'astype(np.float32, casting=None, copy=True) [casting=None rechazado]',
    'arr[lo:hi].astype(np.float32, casting=None, copy=True)')
neg('Q33', 'incomp', 'astype(np.float32, order="Z", copy=True) [order fuera {"C","F","A","K"}]',
    'arr[lo:hi].astype(np.float32, order="Z", copy=True)')
neg('Q34', 'incomp', 'astype(np.float32, order=1, copy=True) [order entero incompatible]',
    'arr[lo:hi].astype(np.float32, order=1, copy=True)')
neg('Q35', 'incomp', 'astype(np.float32, subok="yes", copy=True) [subok no booleano]',
    'arr[lo:hi].astype(np.float32, subok="yes", copy=True)')
neg('Q36', 'incomp', 'astype(123, copy=True) [dtype literal entero incompatible]',
    'arr[lo:hi].astype(123, copy=True)')
neg('Q37', 'incomp', 'astype(np.float32, copy=1) [copy=1 entero, no literal bool True]',
    'arr[lo:hi].astype(np.float32, copy=1)')
neg('Q38', 'incomp', 'astype(np.float32, copy="True") [copy="True" str, no literal bool True]',
    'arr[lo:hi].astype(np.float32, copy="True")')

# =========================================================================
# 6. PRESERVACION DEL CRITERIO CONSERVADOR DE R7 PARA `out=` (NO REGRESION)
# =========================================================================
neg('Q39', 'out-r7', '[No regresion R7] arr[lo:hi].sum(out=buf) -> NO_CONCLUYENTE',
    'arr[lo:hi].sum(out=buf)')
neg('Q40', 'out-r7', '[No regresion R7] arr[lo:hi].max(0, buf) -> NO_CONCLUYENTE',
    'arr[lo:hi].max(0, buf)')
pos('Q41', 'out-r7', '[No regresion R7] arr[lo:hi].sum() sin out -> CONCLUYENTE_TRUE',
    'arr[lo:hi].sum()')
neg('Q42', 'dir-arr', '[Conservador R5 A08] arr.astype(np.float64, copy=True) directo -> DUDOSO',
    'arr.astype(np.float64, copy=True)')

FALLOS = 0
print('=' * 130)
print('BANCO REVISION 8 (_t_det9.py) - firma real de ndarray.astype en NumPy 1.26.4 y controles de independencia')
print('Detector cargado desde: %s' % RUTA)
print('sha256 detector: %s' % SHA)
print('=' * 130)
print()
print('  ID    familia   caso                                                                      esperado           obtenido           res')
print('  ----  --------  ------------------------------------------------------------------------  -----------------  -----------------  ----')
for cid, familia, desc, exacto, src in CASOS:
    fn = ast.parse(src).body[0]
    r = m._analizar_funcion(fn)
    obt = r['estado']
    ok = (obt == exacto)
    if not ok:
        FALLOS += 1
    print('  %-4s  %-8s  %-72s  %-17s  %-17s  %s'
          % (cid, familia, desc[:72], exacto, obt, 'PASS' if ok else 'FALLO'))
    if not ok:
        print('        motivo: %s' % (r.get('motivo') or ''))

# Q43: nodo AST sintetico con keyword `copy` repetido dos veces (defensa en profundidad)
nodo_dup_kw = ast.Call(
    func=ast.Attribute(value=ast.Name(id='arr', ctx=ast.Load()), attr='astype', ctx=ast.Load()),
    args=[ast.Name(id='dt', ctx=ast.Load())],
    keywords=[
        ast.keyword(arg='copy', value=ast.Constant(value=True)),
        ast.keyword(arg='copy', value=ast.Constant(value=True)),
    ],
)
res_q43 = m._astype_es_copia(nodo_dup_kw)
ok_q43 = (res_q43 is False)
if not ok_q43:
    FALLOS += 1
print('  %-4s  %-8s  %-72s  %-17s  %-17s  %s'
      % ('Q43', 'ast-dup', '[Defensa AST] Call sintetico con keyword copy repetido -> False',
         'False', str(res_q43), 'PASS' if ok_q43 else 'FALLO'))

total = len(CASOS) + 1
nneg = sum(1 for c in CASOS if c[3] != OK) + 1
npos = sum(1 for c in CASOS if c[3] == OK)
print()
print('  TOTAL REVISION 8: %d/%d PASS   negativos (exacto NO_CONCLUYENTE/False): %d   positivos (CONCLUYENTE_TRUE): %d'
      % (total - FALLOS, total, nneg, npos))
print('=' * 130)
sys.exit(1 if FALLOS else 0)
