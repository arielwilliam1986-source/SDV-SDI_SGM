"""REPRODUCCION ESTATICA R8 vs R9 — AMBITOS INTERNOS DEL DETECTOR F (puntos 1 y 2).

Compara el comportamiento del detector estatico de la Revision 8 (inmutable) y
el de la Revision 9 sobre los casos de ambito interno senalados por Cris y las
variantes adicionales descubiertas durante la auditoria, SIN importar ni
ejecutar ningun motor, SIN importar NumPy y SIN tocar el arbol de trabajo.

Incluye ademas una verificacion en memoria con un objeto testigo puro de Python
(`weakref.ref` bajo `gc.disable()`) que demuestra empiricamente que:
  - `(arr for arr in arr)` evalua el iterable exterior al crear el generador y
    mantiene vivo el objeto tras `arr = None; del mm`;
  - `lambda arr=arr: None` y `def holder(arr=arr): return None` evaluan el
    valor por defecto en el ambito exterior y lo retienen en `__defaults__`;
  - `class C: x = arr` evalua `arr` mediante `LOAD_CLASSDEREF` y lo retiene en
    `C.x`;
  - las variantes con sombreado genuino sin captura externa (`lambda arr: ...`,
    `def f(arr): ...`, `[arr.shape for _ in z]`) liberan el objeto en el acto.
"""
import ast
import gc
import importlib.util
import sys
import textwrap
import weakref
from pathlib import Path

sys.dont_write_bytecode = True

REPO = Path('/home/user/SDV-SDI_SGM')
sys.path.insert(0, str(REPO / 'ETAPA_6G1_CORRECCION_LECTURA_SEGURA' / 'scripts'))

RUTA_R8 = REPO / 'AUDITORIA_6G1_2026-11-27/11_revision_8/01_propuesta/pruebas_auditoria_cierre_6g1.PROPUESTA.py'
RUTA_R9 = REPO / 'AUDITORIA_6G1_2026-11-27/12_revision_9/01_propuesta/pruebas_auditoria_cierre_6g1.PROPUESTA.py'


def _cargar(nombre, ruta):
    spec = importlib.util.spec_from_file_location(nombre, str(ruta))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


m_r8 = _cargar('prop_r8', RUTA_R8)
m_r9 = _cargar('prop_r9', RUTA_R9)


PLANTILLA = """\
def f(p, v_regs, z):
    mm = {{}}
    mm['k'] = _open_memmap(p)
    for arr in mm.values():
        arr.flush()
{extra}
    arr = None
    del mm
    return {ret}
"""


CASOS = [
    ('A1_genexp_mismo_nombre',
     'Caso A obligatorio: g = (arr for arr in arr)',
     '    g = (arr for arr in arr)', 'g', True, 'NO_CONCLUYENTE'),
    ('A2_genexp_otro_target',
     'Control R8: g = (x for x in arr)',
     '    g = (x for x in arr)', 'g', True, 'NO_CONCLUYENTE'),
    ('B1_lambda_default_homonimo',
     'Caso B obligatorio: holder = lambda arr=arr: None',
     '    holder = lambda arr=arr: None', 'holder', True, 'NO_CONCLUYENTE'),
    ('B2_def_default_homonimo',
     'Caso C obligatorio: def holder(arr=arr): return None',
     '    def holder(arr=arr):\n        return None', 'holder', True, 'NO_CONCLUYENTE'),
    ('B3_def_kwdefault_homonimo',
     'Variante kw_defaults: def holder(*, arr=arr): return None',
     '    def holder(*, arr=arr):\n        return None', 'holder', True, 'NO_CONCLUYENTE'),
    ('B4_def_decorador_exterior',
     'Decorador evaluado en ambito exterior: @(lambda fn, _x=arr: fn)',
     '    @(lambda fn, _x=arr: fn)\n    def holder(arr):\n        return arr', 'holder', True, 'NO_CONCLUYENTE'),
    ('B5_def_anotaciones_exteriores',
     'Anotaciones de parametro y retorno: def holder(arr: arr) -> arr',
     '    def holder(arr: arr) -> arr:\n        return None', 'holder', True, 'NO_CONCLUYENTE'),
    ('D1_listcomp_iter_homonimo',
     'ListComp con iter exterior homonimo: xs = [arr for arr in arr]',
     '    xs = [arr for arr in arr]', 'xs', True, 'NO_CONCLUYENTE'),
    ('D2_dictcomp_iter_homonimo',
     'DictComp con iter exterior homonimo: d = {k: arr for k, arr in arr.items()}',
     '    d = {k: arr for k, arr in arr.items()}', 'd', True, 'NO_CONCLUYENTE'),
    ('D3_genexp_clausula2_homonima',
     'Generador anidado: g = (arr for _ in [1] for arr in arr)',
     '    g = (arr for _ in [1] for arr in arr)', 'g', False, 'NO_CONCLUYENTE'),
    ('E1_alias_genexp_homonimo',
     'Alias b = arr + g = (b for b in b); b = None',
     '    b = arr\n    g = (b for b in b)\n    b = None', 'g', True, 'NO_CONCLUYENTE'),
    ('E2_alias_lambda_default',
     'Alias b = arr + h = lambda b=b: None; b = None',
     '    b = arr\n    h = lambda b=b: None\n    b = None', 'h', True, 'NO_CONCLUYENTE'),
    ('F1_clase_interna_captura',
     'Clase interna `class C: x = arr` (LOAD_CLASSDEREF)',
     '    class C:\n        x = arr', 'C', True, 'NO_CONCLUYENTE'),
    ('F2_def_interna_asigna_arr',
     'Funcion interna con captura `def h(): x = arr; return x`',
     '    def h():\n        x = arr\n        return x', 'h', False, 'NO_CONCLUYENTE'),
    ('F2b_gen_anidado_suspendido',
     'Generador interno suspendido `def h(): x = arr; yield 1; g = h(); next(g)`',
     '    def h():\n        x = arr\n        yield 1\n    g = h()\n    next(g)', 'g', True, 'NO_CONCLUYENTE'),
    ('F3_genexp_diferido_metadato',
     'GeneratorExp perezoso capturando `arr` para `.shape`: g = (arr.shape for _ in [1])',
     '    g = (arr.shape for _ in [1])', 'g', True, 'NO_CONCLUYENTE'),
    ('P1_lambda_param_local_puro',
     'Positivo legitimo: h = lambda arr: arr[0] (sin captura externa)',
     '    h = lambda arr: arr[0]', 'h', False, 'CONCLUYENTE_TRUE'),
    ('P2_def_param_local_con_alias_interno',
     'Positivo legitimo (falso dudoso en R8): def h(arr): b = arr; return b',
     '    def h(arr):\n        b = arr\n        return b', 'h', False, 'CONCLUYENTE_TRUE'),
    ('P3_def_var_local_homonima',
     'Positivo legitimo (falso dudoso en R8): def h(): arr = 1; return arr',
     '    def h():\n        arr = 1\n        return arr', 'h', False, 'CONCLUYENTE_TRUE'),
    ('P4_listcomp_inmediata_no_sobrevive',
     'Positivo legitimo: xs = [arr.shape for _ in [1]] (no sobrevive)',
     '    xs = [arr.shape for _ in [1]]', 'xs', False, 'CONCLUYENTE_TRUE'),
]


class _TestigoMemmap:
    """Objeto testigo puro (sin NumPy) iterable y con .flush()/.shape/.items()."""
    shape = (4, 2)

    def flush(self):
        return None

    def __iter__(self):
        yield self

    def items(self):
        yield ('k0', self)


def _retiene_en_ejecucion(codigo_fn):
    ns = {'_open_memmap': lambda _p: _TestigoMemmap()}
    exec(compile(codigo_fn, '<testigo>', 'exec'), ns)
    fn_obj = ns['f']
    was_enabled = gc.isenabled()
    gc.disable()
    try:
        # interceptar el testigo creado dentro de f
        creados = []
        ns['_open_memmap'] = lambda _p: (creados.append(weakref.ref(t := _TestigoMemmap())) or t)
        ret = fn_obj('dummy', {}, [1])
        vivo = (creados[0]() is not None)
        del ret
        return vivo
    finally:
        if was_enabled:
            gc.enable()


def _mapa_campos(fn):
    out = {}
    for p in ast.walk(fn):
        for campo, val in ast.iter_fields(p):
            if isinstance(val, ast.AST):
                out[val] = (p, campo)
            elif isinstance(val, list):
                for item in val:
                    if isinstance(item, ast.AST):
                        out[item] = (p, campo)
    return out


print('=' * 118)
print('REPRODUCCION ESTATICA Y DIAGNOSTICO DE NODOS AST — REVISION 8 vs REVISION 9')
print('=' * 118)
print(f'Detector R8 (inmutable) : {RUTA_R8.relative_to(REPO)}')
print(f'Detector R9 (corregido) : {RUTA_R9.relative_to(REPO)}')
print('-' * 118)
print(f"{'ID':28s} {'Retiene(gc=0)':14s} {'Veredicto R8':18s} {'Veredicto R9':18s} {'Esperado R9':18s} {'Estado'}")
print('-' * 118)

fallos = 0
detalles_nodos = []

for cid, desc, extra, ret, esp_retiene, esp_r9 in CASOS:
    src = PLANTILLA.format(extra=extra, ret=ret)
    fn = ast.parse(src).body[0]
    r8 = m_r8._analizar_funcion(fn)
    r9 = m_r9._analizar_funcion(fn)
    retiene = _retiene_en_ejecucion(src)
    ok = (r9['estado'] == esp_r9)
    if not ok:
        fallos += 1
    marca = 'PASS' if ok else 'FAIL'
    print(f"{cid:28s} {str(retiene):14s} {r8['estado']:18s} {r9['estado']:18s} {esp_r9:18s} {marca}")

    # Desglose nodo a nodo para todos los Name de alias (`arr` y `b`)
    cam_campos = _mapa_campos(fn)
    cam_r9 = m_r9._mapa_padres(fn)
    alias_r9 = m_r9._alias_de(fn.body, 'arr', fn)
    nodos_txt = []
    for n in ast.walk(fn):
        if isinstance(n, ast.Name) and n.id in (alias_r9 | {'b'}) and n.lineno >= 6 and n.lineno < 6 + len(extra.splitlines()):
            padre, campo = cam_campos[n]
            amb8 = m_r8._ambito(fn, n, n.id)
            amb9 = m_r9._ambito_info(fn, n, n.id, cam_r9)
            nodos_txt.append(
                f"      L{n.lineno}:C{n.col_offset:<2d} Name({n.id!r}, {type(n.ctx).__name__}) "
                f"en {type(padre).__name__}.{campo} -> "
                f"R8 _ambito={amb8} | R9 _ambito_info={amb9}"
            )
    detalles_nodos.append((cid, desc, r8['estado'], r8['motivo'], r9['estado'], r9['motivo'], nodos_txt))

print('-' * 118)
print()
print('DETALLE EXACTO DE NODOS AST MAL CLASIFICADOS EN R8 Y CORREGIDOS EN R9:')
print('=' * 118)
for cid, desc, e8, mot8, e9, mot9, nodos_txt in detalles_nodos:
    print(f'[{cid}] {desc}')
    print(f'    R8 -> {e8} ({mot8})')
    print(f'    R9 -> {e9} ({mot9})')
    for ln in nodos_txt:
        print(ln)
    print()

print('=' * 118)
print(f'RESUMEN REPRODUCCION R8 vs R9: {len(CASOS) - fallos}/{len(CASOS)} casos verificados conforme a especificacion.')
print('=' * 118)
sys.exit(0 if fallos == 0 else 1)
