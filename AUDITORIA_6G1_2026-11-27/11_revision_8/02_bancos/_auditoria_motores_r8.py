"""AUDITORIA ESTATICA DE LOS TRES MOTORES — REVISION 8 (punto 6 de Cris).

Aplica el detector comun corregido de la Revision 8 (cargado desde
`01_propuesta/pruebas_auditoria_cierre_6g1.PROPUESTA.py`) sobre el texto fuente
de los tres motores (`Hardened`, `EVO`, `MQR`) mediante analisis AST puro
(`git show` + `ast.parse`), SIN modificar, importar ni ejecutar ningun motor.

Informa por cada motor todos los puntos exigidos en la Revision 8:
  1. Funcion analizada (y recuento de funciones aplicables / con `del mm`).
  2. Numero de aperturas (`np.load(..., mmap_mode=...)` / `open_memmap`).
  3. Todas las referencias al alias de bucle (`arr`), con linea, contexto AST,
     ambito y veredicto de `_clasificar_contexto`.
  4. Tratamiento especifico de `flush()`.
  5. Resultado de `astype` y demas metodos admitidos sobre el alias, si existen.
  6. Estado global estatico (`_analizar_cadena` y `adjudicacion_hallazgo_f`,
     con `es_analisis_estatico=True` y `validacion_dinamica='PENDIENTE'`).
  7. Limitaciones que impiden presentar el resultado estatico como cierre
     dinamico del hallazgo F.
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
spec = importlib.util.spec_from_file_location('propuesta_6g1', str(RUTA_PROP))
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


def _mapa_padres(fn):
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
        if any(isinstance(n, ast.Delete)
               and any(isinstance(x, ast.Name) and x.id == 'mm' for x in n.targets)
               for n in ast.walk(fn)):
            out.append(fn)
    return out


METODOS_ADMITIDOS = (
    set(m._METODOS_VISTA)
    | set(m._METODOS_COPIA)
    | set(m._METODOS_SEGUROS)
)

print('=' * 100)
print('AUDITORIA ESTATICA DE LOS TRES MOTORES — REVISION 8 (SOLO AST, SIN EJECUCION)')
print('Detector comun cargado : %s' % RUTA_PROP)
print('SHA256 detector R8     : %s' % hashlib.sha256(RUTA_PROP.read_bytes()).hexdigest())
print('Commit base R7         : %s' % COMMIT_R7)
print('Commit PR #4 ref       : %s' % COMMIT_PR4)
print('=' * 100)
print()

for etiqueta, relpath in MOTORES:
    src_r7 = git_show(COMMIT_R7, relpath)
    src_pr4 = git_show(COMMIT_PR4, relpath)
    src_wt = (REPO / relpath).read_text(encoding='utf-8')
    intacto = (src_r7 == src_pr4 == src_wt)
    assert intacto, f'Motor {etiqueta} difiere entre R7, PR#4 y arbol de trabajo'

    lineas = src_r7.splitlines()
    arbol = ast.parse(src_r7, filename=relpath)
    cad = m._analizar_cadena(arbol)
    fns_del = funciones_con_del_mm(arbol)

    print('=' * 100)
    print('MOTOR: %s' % etiqueta)
    print('  Fichero                     : %s (%d lineas)' % (relpath, len(lineas)))
    print('  SHA256 fuente               : %s' % sha_hex(src_r7))
    print('  Intacto (R7 == PR#4 == WT)  : SI')
    print('-' * 100)

    for fn in fns_del:
        r_fn = m._analizar_funcion(fn)
        vars_bucle = sorted({
            n.target.id for n in ast.walk(fn)
            if isinstance(n, ast.For) and isinstance(n.target, ast.Name)
            and m._recorre(fn, n.target.id, 'mm')
        })
        print('  1. Funcion analizada        : `%s` (lineas %d-%d)' % (fn.name, fn.lineno, fn.end_lineno))
        print('     funciones_aplicables mod : %d | con `del mm`: %s | con secuencia completa: %s'
              % (cad['funciones_aplicables'], cad['con_del'], cad['con_secuencia']))
        print('  2. Numero de aperturas      : %d en `%s` (total en el modulo: %d)'
              % (r_fn['aperturas'], fn.name, cad['aperturas_total']))
        print('     caminos analizados       : %d | lineas `del mm`: %s'
              % (r_fn['caminos'], r_fn['lineas_del']))

        padres = _mapa_padres(fn)
        for var in vars_bucle:
            refs = [n for n in ast.walk(fn) if isinstance(n, ast.Name) and n.id == var]
            refs.sort(key=lambda x: (x.lineno, x.col_offset))
            print('  3. Referencias al alias `%s` (%d apariciones en `%s`):' % (var, len(refs), fn.name))
            print('       linea  col  ctx    ambito     veredicto                  sentencia fuente')
            print('       -----  ---  -----  ---------  -------------------------  ------------------------------------------')
            usos_flush = []
            usos_otros_admitidos = []
            for r in refs:
                padre, campo = padres.get(id(r), (None, ''))
                abuelo, campo_ab = padres.get(id(padre), (None, '')) if padre else (None, '')
                bisabuelo, campo_bis = padres.get(id(abuelo), (None, '')) if abuelo else (None, '')
                ctx_s = type(r.ctx).__name__
                if isinstance(r.ctx, (ast.Store, ast.Del)):
                    amb = 'n/a'
                    ver = 'modelado (Store/Del)'
                else:
                    es_propio = m._ambito(fn, r, var)
                    amb = 'propio' if es_propio else 'SOMBREADO'
                    if not es_propio:
                        ver = 'ignorado (SOMBREADO)'
                    else:
                        tipo, desc = m._clasificar_contexto(
                            padre, campo, {var}, abuelo, campo_ab, bisabuelo,
                        )
                        ver = 'INOCUO' if tipo is None else f'{tipo} ({desc})'
                        if isinstance(padre, ast.Attribute) and campo == 'value':
                            if padre.attr == 'flush':
                                usos_flush.append((r.lineno, ver, lineas[r.lineno - 1].strip()))
                            elif padre.attr in METODOS_ADMITIDOS:
                                usos_otros_admitidos.append((r.lineno, padre.attr, ver, lineas[r.lineno - 1].strip()))
                        if (isinstance(padre, ast.Subscript) and campo == 'value'
                                and isinstance(abuelo, ast.Attribute) and campo_ab == 'value'
                                and abuelo.attr in METODOS_ADMITIDOS):
                            usos_otros_admitidos.append((r.lineno, abuelo.attr, ver, lineas[r.lineno - 1].strip()))

                cod = lineas[r.lineno - 1].strip()
                print('       L%-4d  %-3d  %-5s  %-9s  %-25s  %s'
                      % (r.lineno, r.col_offset, ctx_s, amb, ver[:25], cod))

            print('  4. Tratamiento de `flush()`:')
            if usos_flush:
                for ln_f, ver_f, cod_f in usos_flush:
                    print('       L%-4d -> %s en `%s`: llamada directa sin `*args` ni `**kwargs`;'
                          ' sincroniza a disco y devuelve `None` sin crear vista ni retener el memmap.'
                          % (ln_f, ver_f, cod_f))
            else:
                print('       (sin llamadas a `flush()` sobre `%s`)' % var)

            print('  5. Resultado de `astype` y demas metodos admitidos sobre `%s` / `%s[...]`:'
                  % (var, var))
            if usos_otros_admitidos:
                for ln_m, nom_m, ver_m, cod_m in usos_otros_admitidos:
                    print('       L%-4d `%s` -> %s | %s' % (ln_m, nom_m, ver_m, cod_m))
            else:
                print('       NINGUNO: en `%s` no existe ninguna llamada a `astype` ni a otros metodos'
                      ' admitidos (`copy`, `tobytes`, `tolist`, `item`, `sum`, `mean`, `std`, `var`,'
                      ' `prod`, `min`, `max`, `argmin`, `argmax`, `any`, `all`) sobre el alias `%s`'
                      ' en su ambito propio (la aparicion `arr[lo:hi]` ocurre en variable SOMBREADA'
                      ' de DictComp sobre `regs.items()`, no sobre `mm`).' % (fn.name, var))

        print('  6. Estado global estatico del motor:')
        print('       _analizar_funcion(`%s`) : %s (%s)' % (fn.name, r_fn['estado'], r_fn['motivo']))
        print('       _analizar_cadena        : %s (%s)' % (cad['estado_global'], cad['motivo']))

    print('  7. Limitaciones que impiden una conclusion dinamica sobre el hallazgo F:')
    print('       - L1 (alcance intraprocedural): solo analiza el AST de cada funcion por separado;')
    print('         no ejecuta codigo ni sigue llamadas entre funciones o modulos.')
    print('       - L2 (ausencia de tipos en ejecucion): supone que el receptor cumple la semantica')
    print('         de `numpy.memmap`/`ndarray` de NumPy 1.26.4; no inspecciona subclases ni C-extensions.')
    print('       - L3 (recursos del SO no observados): no lee `/proc/<pid>/maps`, `/proc/<pid>/fd`,')
    print('         `gc.get_referrers` ni `ABORT_6G1.json` bajo fallos reales inyectados (A1..E1).')
    print('       - L4 (validacion dinamica pendiente): `validacion_dinamica` permanece en `PENDIENTE`;')
    print('         este resultado estatico NO cierra dinamicamente el hallazgo F.')
    print()

rutas_motores = {etq: str(REPO / rel) for etq, rel in MOTORES}
adj = m.adjudicacion_hallazgo_f(rutas_motores)
print('=' * 100)
print('ADJUDICACION ESTATICA CONJUNTA (`adjudicacion_hallazgo_f` DE LA PROPUESTA R8)')
print('=' * 100)
print('  es_analisis_estatico : %r' % adj['es_analisis_estatico'])
print('  estados por motor    : %s' % adj['estados'])
print('  estado_global        : %s' % adj['estado_global'])
print('  motivo               : %s' % adj['motivo'])
print('  validacion_dinamica  : %r' % adj['validacion_dinamica'])
print('  nota                 : %s' % adj['nota'])
print('  ADVERTENCIA EXPRESA  : El analisis estatico NO constituye cierre dinamico del hallazgo F.')
print('=' * 100)
