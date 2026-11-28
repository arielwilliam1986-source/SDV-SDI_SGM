"""TABLA FORMAL DE SEMANTICA DE AMBITOS LEXICOS — REVISION 9 (puntos 2 y 3 de Cris).

Documenta y verifica sobre CPython 3.11 (`ast` + `dis` / `symtable`) la regla
exacta de evaluacion por subarbol AST implementada en `_ambito_info` de la
Revision 9 frente a la simplificacion defectuosa de `_ambito` en R5..R8.
"""
import ast
import dis
import io
import importlib.util
import symtable
import sys
from pathlib import Path

sys.dont_write_bytecode = True

REPO = Path('/home/user/SDV-SDI_SGM')
sys.path.insert(0, str(REPO / 'ETAPA_6G1_CORRECCION_LECTURA_SEGURA' / 'scripts'))
RUTA_R9 = REPO / 'AUDITORIA_6G1_2026-11-27/12_revision_9/01_propuesta/pruebas_auditoria_cierre_6g1.PROPUESTA.py'

spec = importlib.util.spec_from_file_location('propuesta_6g1_r9', str(RUTA_R9))
m = importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)

FILAS = [
    ('GeneratorExp', 'generators[0].iter',
     'Exterior inmediato (`GET_ITER` al crear generador)',
     'NUNCA sombreado por targets propios; retiene iterador vivo',
     'Falso `False` si target homonimo (`(arr for arr in arr)`)',
     '`(True, False)` -> `comprehension` -> `NO_CONCLUYENTE`'),
    ('GeneratorExp', 'generators[j].iter (j>=1)',
     'Diferido dentro del generador; solo ve targets `0..j-1`',
     'Sombreado solo si `0..j-1` liga el nombre; si no, captura diferida',
     'Falso `False` si `j` o posterior ligaba el nombre',
     '`(False, False)` si `0..j-1` liga; si no `(True, True)` -> `NO_CONCLUYENTE`'),
    ('GeneratorExp', 'elt / ifs[j]',
     'Diferido en cada `next()`; ve `0..N-1` (o `0..j`)',
     'Si no esta sombreado, cierra celda sobre `arr` hasta consumir generador',
     'Dejaba pasar `g = (arr.shape for _ in z)` como `C_TRUE`',
     '`(False, False)` si sombreado; si no `(True, True)` -> `NO_CONCLUYENTE`'),
    ('ListComp/SetComp/DictComp', 'generators[0].iter',
     'Exterior inmediato antes de entrar al comprehension',
     'NUNCA sombreado por targets propios (`[arr for arr in arr]`)',
     'Falso `False` si target homonimo',
     '`(True, False)` -> `comprehension` -> `NO_CONCLUYENTE`'),
    ('ListComp/SetComp/DictComp', 'elt / key / value / ifs',
     'Inmediato durante la sentencia actual (termina antes de la siguiente)',
     'Seguro si sombreado o si la expresion solo produce escalar/copia sin retener',
     'Correcto en lectura simple, pero fallaba con `:=`',
     'Sombreado -> `(False, False)`; lectura inmediata se valida en `_clasificar_contexto`'),
    ('Lambda', 'args.defaults / kw_defaults',
     'Exterior inmediato al construir el objeto funcion (`MAKE_FUNCTION`)',
     'Se almacena en `fn.__defaults__` / `__kwdefaults__`; NUNCA sombreado por params',
     'Falso `False` en `lambda arr=arr: None`',
     '`(True, False)` -> `default_funcion` -> `NO_CONCLUYENTE`'),
    ('Lambda', 'body',
     'Diferido hasta invocar la lambda',
     'Parametros propios sombrean; referencia libre queda en `__closure__`',
     'Dejaba pasar `lambda: arr.shape` como `C_TRUE`',
     'Parametro local -> `(False, False)` (`C_TRUE`); libre -> `(True, True)` (`NO_CONCLUYENTE`)'),
    ('FunctionDef / AsyncFunctionDef', 'defaults / kw_defaults / decorator_list / annotations',
     'Exterior inmediato al ejecutar la sentencia `def`',
     'Guardado en `__defaults__`, `__kwdefaults__`, `__annotations__` o pasado al decorador',
     'Falso `False` en `def holder(arr=arr): ...`, `@arr`, `-> arr`',
     '`(True, False)` -> `default_funcion`/`decorador`/`anotacion_funcion` -> `NO_CONCLUYENTE`'),
    ('FunctionDef / AsyncFunctionDef', 'body',
     'Diferido; ambito lexico propio (parametros + locales - global/nonlocal)',
     'Sin captura externa es inocuo; con captura externa retiene celda/frame',
     'Falso `C_TRUE` en `def h(): x = arr; yield 1`; falso `NO_CONCLUYENTE` en `def h(arr): b = arr`',
     'Local puro -> `(False, False)` (`C_TRUE`); captura -> `(True, True)` (`NO_CONCLUYENTE`)'),
    ('ClassDef', 'decorator_list / bases / keywords / body',
     'Cabecera exterior; cuerpo ejecutado con `LOAD_CLASSDEREF` / `LOAD_NAME`',
     '`class C: x = arr` liga `C.x` al memmap vivo sin sombrear el ambito exterior',
     'Falso `C_TRUE` en `class C: x = arr`',
     'Cabecera -> `(True, False)`; cuerpo -> `(True, True)` -> `NO_CONCLUYENTE`'),
    ('NamedExpr (`:=`)', 'target dentro de comprehension o funcion',
     'PEP 572: liga en el ambito de la funcion contenedora',
     'Re-liga el alias externo incluso dentro de `[... if (arr := x)]`',
     'Ignoraba `Store` de `NamedExpr.target`',
     'Detectado en `_formas_conservadoras` y `_reasignaciones_previas` -> `NO_CONCLUYENTE`'),
]

print('=' * 124)
print('JUSTIFICACION FORMAL DE REGLAS DE AMBITO — REVISION 9 (CPython %s)' % sys.version.split()[0])
print('=' * 124)
for idx, (nodo, sub, eval_sem, ret_sem, r8_bug, r9_fix) in enumerate(FILAS, 1):
    print(f'[{idx:02d}] Nodo AST : {nodo}  |  Subarbol : {sub}')
    print(f'     Evaluacion Python : {eval_sem}')
    print(f'     Efecto retencion  : {ret_sem}')
    print(f'     Defecto en R8     : {r8_bug}')
    print(f'     Resolucion en R9  : {r9_fix}')
    print('-' * 124)

# Verificacion con `symtable` y `dis` sobre los tres casos nucleares (A, B, C)
DEMO = {
    'Caso_A_genexp': 'def f(arr):\n    g = (arr for arr in arr)\n    return g\n',
    'Caso_B_lambda': 'def f(arr):\n    h = lambda arr=arr: None\n    return h\n',
    'Caso_C_def':    'def f(arr):\n    def h(arr=arr):\n        return None\n    return h\n',
}
print()
print('VERIFICACION DIRECTA CONTRA `symtable` Y BYTECODE DE CPYTHON:')
print('=' * 124)
for nombre, cod in DEMO.items():
    st = symtable.symtable(cod, '<demo>', 'exec')
    f_st = st.get_children()[0]
    inner_st = f_st.get_children()[0]
    buf = io.StringIO()
    dis.dis(compile(cod, '<demo>', 'exec').co_consts[0], file=buf, depth=0)
    lineas_bc = [ln.strip() for ln in buf.getvalue().splitlines() if 'arr' in ln or 'GET_ITER' in ln or 'MAKE_FUNCTION' in ln]
    print(f'  * {nombre}:')
    print(f'      symtable `{f_st.get_name()}`: arr local={f_st.lookup("arr").is_local()}, referenced={f_st.lookup("arr").is_referenced()}')
    sym_names = {s.get_name(): (s.is_parameter(), s.is_local(), s.is_free()) for s in inner_st.get_symbols()}
    print(f'      symtable interno `{inner_st.get_name()}`: simbolos={sym_names}')
    for lb in lineas_bc:
        print(f'      bytecode exterior: {lb}')
print('=' * 124)
