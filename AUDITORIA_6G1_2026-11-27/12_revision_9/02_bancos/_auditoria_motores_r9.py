"""AUDITORIA ESTATICA DE LOS TRES MOTORES — REVISION 9 (punto 5 de Cris).

Aplica el detector comun corregido de la Revision 9 (cargado desde
`01_propuesta/pruebas_auditoria_cierre_6g1.PROPUESTA.py`) sobre el texto fuente
de los tres motores (`Hardened`, `EVO`, `MQR`) mediante analisis AST puro
(`git show` + `ast.parse`), SIN modificar, importar ni ejecutar ningun motor.

Verifica especificamente:
  1. Inmutabilidad exacta de los tres motores (R8 == R7 == PR#4 == arbol).
  2. Funcion analizada con `del mm`, aperturas en su ambito propio y en modulo.
  3. Todas las apariciones de `arr`, con nodo padre/campo, resultado exacto de
     `_ambito_info(fn, nodo, var)` (`(es_de_fn, diferido, detalle)`), iterable
     exterior de los comprehensions presentes y veredicto de `_clasificar_contexto`.
  4. Estado global estatico honesto (`adjudicacion_hallazgo_f`), manteniendo
     `validacion_dinamica = 'PENDIENTE'`.
"""
import ast
import hashlib
import importlib.util
import os
import subprocess
import sys
from pathlib import Path

sys.dont_write_bytecode = True

REPO = Path('/home/user/SDV-SDI_SGM')
COMMIT_R8 = '04fbe5d98cba06ec4f27e18fc5b91fcd0de76bc5'
COMMIT_R7 = '294780185617469304df2bee79ee34659638f630'
COMMIT_PR4 = 'fcc27923fd41d5fd708543306a0d54ad685bc1b8'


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
sys.path.insert(0, str(REPO / 'ETAPA_6G1_CORRECCION_LECTURA_SEGURA' / 'scripts'))
spec = importlib.util.spec_from_file_location('propuesta_6g1_r9', str(RUTA_PROP))
m = importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)

MOTORES = [
    ('Hardened', 'ETAPA_6G1_CORRECCION_LECTURA_SEGURA/motores/MOTOR_SEP_SDV-SDI_v3.1.1_Hardened_Final.py'),
    ('EVO',      'ETAPA_6G1_CORRECCION_LECTURA_SEGURA/motores/MOTOR_SEP_SDV-SDI_EVO.py'),
    ('MQR',      'ETAPA_6G1_CORRECCION_LECTURA_SEGURA/motores/sdv_sdi_mqr_engine.py'),
]


def git_show(rev, relpath):
    return subprocess.check_output(
        ['git', '-C', str(REPO), 'show', f'{rev}:{relpath}'],
    ).decode('utf-8')


def sha_hex(texto):
    return hashlib.sha256(texto.encode('utf-8')).hexdigest()


def _mapa_padres_campos(fn):
    padres = {}
    for p in ast.walk(fn):
        for campo, val in ast.iter_fields(p):
            if isinstance(val, ast.AST):
                padres[id(val)] = (p, campo)
            elif isinstance(val, list):
                for item in val:
                    if isinstance(item, ast.AST):
                        padres[id(item)] = (p, campo)
    return padres


def funciones_con_del_mm(t):
    out = []
    for fn in ast.walk(t):
        if not isinstance(fn, (ast.FunctionDef, ast.AsyncFunctionDef)):
            continue
        if any(isinstance(n, ast.Delete) and 'mm' in m._nombres_del(n)
               for n in m._iter_nodos_ejecucion_propia(fn.body)):
            out.append(fn)
    return out


print('=' * 108)
print('AUDITORIA ESTATICA DE LOS TRES MOTORES — REVISION 9 (SOLO AST, SIN IMPORTAR NI EJECUTAR MOTORES)')
print('Detector comun cargado : %s' % RUTA_PROP)
print('SHA256 detector R9     : %s' % hashlib.sha256(RUTA_PROP.read_bytes()).hexdigest())
print('Commit padre R8        : %s' % COMMIT_R8)
print('Commit abuelo R7       : %s' % COMMIT_R7)
print('Commit PR #4 ref       : %s' % COMMIT_PR4)
print('=' * 108)
print()

for etiqueta, relpath in MOTORES:
    src_r8 = git_show(COMMIT_R8, relpath)
    src_r7 = git_show(COMMIT_R7, relpath)
    src_pr4 = git_show(COMMIT_PR4, relpath)
    src_wt = (REPO / relpath).read_text(encoding='utf-8')
    intacto = (src_r8 == src_r7 == src_pr4 == src_wt)
    assert intacto, f'Motor {etiqueta} difiere entre R8, R7, PR#4 y arbol de trabajo'

    lineas = src_r8.splitlines()
    arbol = ast.parse(src_r8, filename=relpath)
    cad = m._analizar_cadena(arbol)
    fns_del = funciones_con_del_mm(arbol)

    print('=' * 108)
    print('MOTOR: %s' % etiqueta)
    print('  Fichero                         : %s (%d lineas)' % (relpath, len(lineas)))
    print('  SHA256 fuente                   : %s' % sha_hex(src_r8))
    print('  Intacto (R8 == R7 == PR#4 == WT): SI')
    print('-' * 108)

    for fn in fns_del:
        r_fn = m._analizar_funcion(fn)
        vars_bucle = sorted({
            n.target.id for n in m._iter_nodos_ejecucion_propia(fn.body)
            if isinstance(n, (ast.For, ast.AsyncFor)) and isinstance(n.target, ast.Name)
            and m._recorre(fn, n.target.id, 'mm')
        })
        print('  1. Funcion analizada            : `%s` (lineas %d-%d)' % (fn.name, fn.lineno, fn.end_lineno))
        print('     funciones_aplicables mod     : %d | con `del mm`: %s | con secuencia completa: %s'
              % (cad['funciones_aplicables'], cad['con_del'], cad['con_secuencia']))
        print('  2. Numero de aperturas          : %d en `%s` (total en el modulo: %d)'
              % (r_fn['aperturas'], fn.name, cad['aperturas_total']))
        print('     caminos analizados           : %d | lineas `del mm`: %s | alias seguidos: %s'
              % (r_fn['caminos'], r_fn['lineas_del'],
                 {v: sorted(m._alias_de(fn.body, v, fn)) for v in vars_bucle}))

        padres = _mapa_padres_campos(fn)
        cam_r9 = m._mapa_padres(fn)
        for var in vars_bucle:
            refs = [n for n in ast.walk(fn) if isinstance(n, ast.Name) and n.id == var]
            refs.sort(key=lambda x: (x.lineno, x.col_offset))
            print('  3. Referencias a `%s` (%d apariciones en `%s`) bajo `_ambito_info` R9:'
                  % (var, len(refs), fn.name))
            print('       linea  col  ctx    padre.campo          _ambito_info        veredicto         sentencia')
            print('       -----  ---  -----  -------------------  ------------------  ----------------  ----------------------------------------')
            for r in refs:
                padre, campo = padres.get(id(r), (None, ''))
                abuelo, campo_ab = padres.get(id(padre), (None, '')) if padre else (None, '')
                bisabuelo, _ = padres.get(id(abuelo), (None, '')) if abuelo else (None, '')
                ctx_s = type(r.ctx).__name__
                pc_s = f'{type(padre).__name__}.{campo}'
                es_fn, dif, det_d = m._ambito_info(fn, r, var, cam_r9)
                info_s = f'({es_fn},{dif})'
                if not es_fn:
                    ver = 'SOMBREADO_LOCAL'
                elif isinstance(r.ctx, (ast.Store, ast.Del)):
                    ver = 'DIFERIDO_RECHAZO' if dif else 'Store/Del propio'
                elif dif:
                    ver = f'CAPTURA:{det_d}'
                else:
                    tipo, desc = m._clasificar_contexto(
                        padre, campo, {var}, abuelo, campo_ab, bisabuelo,
                    )
                    ver = 'INOCUO' if tipo is None else f'{tipo}'
                cod = lineas[r.lineno - 1].strip()
                print('       L%-4d  %-3d  %-5s  %-19s  %-18s  %-16s  %s'
                      % (r.lineno, r.col_offset, ctx_s, pc_s[:19], info_s, ver[:16], cod))

            # Inspeccion explicita de cualquier comprehension que ligue `var` en `fn`
            comps = [
                n for n in ast.walk(fn)
                if isinstance(n, (ast.ListComp, ast.SetComp, ast.GeneratorExp, ast.DictComp))
                and any(var in m._nombres_store_target(g.target) for g in n.generators)
            ]
            print('  4. Inspeccion de ambitos internos con nombre `%s` en `%s`:' % (var, fn.name))
            if comps:
                for cp in comps:
                    it0 = ast.unparse(cp.generators[0].iter)
                    usa_alias_en_it0 = any(
                        isinstance(x, ast.Name) and x.id in m._alias_de(fn.body, var, fn)
                        and m._ambito(fn, x, x.id, cam_r9)
                        for x in ast.walk(cp.generators[0].iter)
                    )
                    print('       L%-4d %s: generators[0].iter = `%s` | referencia a `%s` externo en iter0: %s'
                          % (cp.lineno, type(cp).__name__, it0, var, 'SI' if usa_alias_en_it0 else 'NO'))
            else:
                print('       (ningun comprehension ni funcion interna usa el identificador `%s`)' % var)

        print('  5. Estado global estatico del motor (Revision 9):')
        print('       _analizar_funcion(`%s`) : %s (%s)' % (fn.name, r_fn['estado'], r_fn['motivo']))
        print('       _analizar_cadena        : %s (%s)' % (cad['estado_global'], cad['motivo']))

    print('  6. Limitaciones que impiden presentar el veredicto estatico como cierre dinamico de F:')
    print('       - Alcance intraprocedural sobre el AST: no importa ni ejecuta el motor.')
    print('       - No observa `/proc/<pid>/maps`, `/proc/<pid>/fd`, `gc.get_referrers` ni fallos A1..E1.')
    print('       - `validacion_dinamica` permanece estrictamente en `PENDIENTE`.')
    print()

rutas_motores = {etq: str(REPO / rel) for etq, rel in MOTORES}
adj = m.adjudicacion_hallazgo_f(rutas_motores)
print('=' * 108)
print('ADJUDICACION ESTATICA CONJUNTA (`adjudicacion_hallazgo_f` — REVISION 9)')
print('=' * 108)
print('  es_analisis_estatico : %r' % adj['es_analisis_estatico'])
print('  estados por motor    : %s' % adj['estados'])
print('  estado_global        : %s' % adj['estado_global'])
print('  motivo               : %s' % adj['motivo'])
print('  validacion_dinamica  : %r' % adj['validacion_dinamica'])
print('  nota                 : %s' % adj['nota'])
print('  ADVERTENCIA EXPRESA  : El analisis estatico NO constituye cierre dinamico del hallazgo F.')
print('=' * 108)
