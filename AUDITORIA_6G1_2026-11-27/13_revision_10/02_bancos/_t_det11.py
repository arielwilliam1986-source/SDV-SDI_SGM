"""BANCO ADVERSARIAL INDEPENDIENTE — REVISION 10 (`_t_det11.py`, punto 3 de Cris).

Verifica la retirada de `'dtype'` de `_ATRIBUTOS_METADATO` y el endurecimiento de
la rama `ast.Attribute` en `_clasificar_contexto` (Revision 10 sobre R9 intacta):

  1. Casos minimos obligatorios de Cris sobre `dtype`:
       - `saved = arr.dtype`                  -> `NO_CONCLUYENTE`
       - `saved = arr.dtype.metadata`         -> `NO_CONCLUYENTE`
       - `saved = arr.dtype.fields`           -> `NO_CONCLUYENTE`
       - `arr.dtype = external_dtype`         -> `NO_CONCLUYENTE`
       - `[arr.dtype for _ in spans]`         -> `NO_CONCLUYENTE`
       - `arr.dtype.type` y demas cadenas que partan de `arr.dtype` -> `NO_CONCLUYENTE`
  2. Variantes con alias (`b = arr`), comprensiones, cierres, `astype(arr.dtype,
     copy=True)`, subindices `arr[lo:hi].dtype`, `del arr.dtype`, `arr.dtype()`,
     y escrituras/invocaciones sobre atributos escalares (`arr.shape = ...`,
     `del arr.shape`, `arr.shape()`, `arr.ndim += 1`) -> `NO_CONCLUYENTE`.
  3. Caso adversarial estructural AST que documenta como un `dtype` con
     `metadata` (o `fields`) puede conservar una referencia fuerte al memmap
     incluso tras `arr = None; del mm` y con `gc.disable()`, sin asumir ninguna
     excepcion basada en que el identificador externo no se llame `arr`.
     NOTA DE ENTORNO (punto 3 y punto 5 de Cris): en este sandbox
     `importlib.util.find_spec('numpy')` es `None`; cumpliendo la prohibicion de
     instalar dependencias, este banco ejecuta exclusivamente la prueba
     estructural AST y remite la demostracion a nivel de C-API de NumPy 1.26.4 a
     `_justifica_dtype_r10.py` y `PAQUETE_FASE_6G1_REVISION_10.txt`.
  4. Controles positivos individuales y combinados para `shape`, `strides`,
     `ndim`, `size`, `nbytes` e `itemsize` siempre que el resultado no conserve
     el memmap (`CONCLUYENTE_TRUE`), mas sus contrapartes negativas cuando una
     clausura diferida o contenedor vivo si conserva `arr` (`NO_CONCLUYENTE`).
"""
import ast
import importlib.util
import os
import sys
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
spec = importlib.util.spec_from_file_location('propuesta_6g1_r10', str(RUTA_PROP))
m = importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)


BASE = """\
def f(p, external_dtype, spans):
    mm = {{}}
    mm['k'] = _open_memmap(p)
    for arr in mm.values():
        arr.flush()
{cuerpo}
    arr = None
    del mm
"""


# (id, categoria, descripcion, cuerpo_extra, esperado_exacto)
CASOS = [
    # =========================================================================
    # 1. CONTROLES MINIMOS OBLIGATORIOS DE CRIS (SECCION 3, PUNTOS 1..6)
    # =========================================================================
    ('D01', 'min-r10',
     'Lectura directa `saved = arr.dtype` -> NO_CONCLUYENTE',
     '    saved = arr.dtype',
     'NO_CONCLUYENTE'),
    ('D02', 'min-r10',
     'Cadena `saved = arr.dtype.metadata` -> NO_CONCLUYENTE',
     '    saved = arr.dtype.metadata',
     'NO_CONCLUYENTE'),
    ('D03', 'min-r10',
     'Cadena `saved = arr.dtype.fields` -> NO_CONCLUYENTE',
     '    saved = arr.dtype.fields',
     'NO_CONCLUYENTE'),
    ('D04', 'min-r10',
     'Asignacion a atributo `arr.dtype = external_dtype` -> NO_CONCLUYENTE',
     '    arr.dtype = external_dtype',
     'NO_CONCLUYENTE'),
    ('D05', 'min-r10',
     'Comprension inmediata `[arr.dtype for _ in spans]` -> NO_CONCLUYENTE',
     '    xs = [arr.dtype for _ in spans]',
     'NO_CONCLUYENTE'),
    ('D06', 'min-r10',
     'Cadena `saved = arr.dtype.type` -> NO_CONCLUYENTE',
     '    saved = arr.dtype.type',
     'NO_CONCLUYENTE'),

    # =========================================================================
    # 2. OTRAS CADENAS Y EXPRESIONES QUE PARTEN DE `arr.dtype`
    # =========================================================================
    ('D07', 'cadena-dt',
     'Cadena `saved = arr.dtype.names` -> NO_CONCLUYENTE',
     '    saved = arr.dtype.names',
     'NO_CONCLUYENTE'),
    ('D08', 'cadena-dt',
     'Cadena `saved = arr.dtype.subdtype` -> NO_CONCLUYENTE',
     '    saved = arr.dtype.subdtype',
     'NO_CONCLUYENTE'),
    ('D09', 'cadena-dt',
     'Cadena `saved = arr.dtype.base` -> NO_CONCLUYENTE',
     '    saved = arr.dtype.base',
     'NO_CONCLUYENTE'),
    ('D10', 'cadena-dt',
     'Cadena `saved = arr.dtype.descr` -> NO_CONCLUYENTE',
     '    saved = arr.dtype.descr',
     'NO_CONCLUYENTE'),
    ('D11', 'cadena-dt',
     'Cadena `saved = arr.dtype.str` -> NO_CONCLUYENTE',
     '    saved = arr.dtype.str',
     'NO_CONCLUYENTE'),
    ('D12', 'cadena-dt',
     'Cadena `saved = arr.dtype.char` -> NO_CONCLUYENTE',
     '    saved = arr.dtype.char',
     'NO_CONCLUYENTE'),
    ('D13', 'cadena-dt',
     'Cadena `saved = arr.dtype.kind` -> NO_CONCLUYENTE',
     '    saved = arr.dtype.kind',
     'NO_CONCLUYENTE'),
    ('D14', 'cadena-dt',
     'Cadena `saved = arr.dtype.itemsize` (parte de arr.dtype) -> NO_CONCLUYENTE',
     '    saved = arr.dtype.itemsize',
     'NO_CONCLUYENTE'),
    ('D15', 'cadena-dt',
     'Subindice sobre dtype `saved = arr.dtype[0]` -> NO_CONCLUYENTE',
     '    saved = arr.dtype[0]',
     'NO_CONCLUYENTE'),
    ('D16', 'cadena-dt',
     'Metodo sobre dtype `saved = arr.dtype.newbyteorder("<")` -> NO_CONCLUYENTE',
     '    saved = arr.dtype.newbyteorder("<")',
     'NO_CONCLUYENTE'),
    ('D17', 'cadena-dt',
     'Comparacion `ok = (arr.dtype == external_dtype)` -> NO_CONCLUYENTE',
     '    ok = (arr.dtype == external_dtype)',
     'NO_CONCLUYENTE'),
    ('D18', 'cadena-dt',
     'Funcion pura aplicada a dtype `s = str(arr.dtype)` -> NO_CONCLUYENTE',
     '    s = str(arr.dtype)',
     'NO_CONCLUYENTE'),
    ('D19', 'cadena-dt',
     'Expresion suelta descartada `arr.dtype` -> NO_CONCLUYENTE',
     '    arr.dtype',
     'NO_CONCLUYENTE'),

    # =========================================================================
    # 3. ALIAS, COMPRENSIONES, VISTAS Y `astype` CON `arr.dtype`
    # =========================================================================
    ('D20', 'alias-dt',
     'Alias `b = arr; saved = b.dtype; b = None` -> NO_CONCLUYENTE',
     '    b = arr\n    saved = b.dtype\n    b = None',
     'NO_CONCLUYENTE'),
    ('D21', 'alias-dt',
     'Alias `b = arr; saved = b.dtype.metadata; b = None` -> NO_CONCLUYENTE',
     '    b = arr\n    saved = b.dtype.metadata\n    b = None',
     'NO_CONCLUYENTE'),
    ('D22', 'alias-dt',
     'Alias `b = arr; b.dtype = external_dtype; b = None` -> NO_CONCLUYENTE',
     '    b = arr\n    b.dtype = external_dtype\n    b = None',
     'NO_CONCLUYENTE'),
    ('D23', 'comp-dt',
     'SetComp `{arr.dtype for _ in spans}` -> NO_CONCLUYENTE',
     '    st = {arr.dtype for _ in spans}',
     'NO_CONCLUYENTE'),
    ('D24', 'comp-dt',
     'DictComp `{i: arr.dtype for i in spans}` -> NO_CONCLUYENTE',
     '    dc = {i: arr.dtype for i in spans}',
     'NO_CONCLUYENTE'),
    ('D25', 'comp-dt',
     'GeneratorExp `(arr.dtype for _ in spans)` -> NO_CONCLUYENTE',
     '    g = (arr.dtype for _ in spans)',
     'NO_CONCLUYENTE'),
    ('D26', 'cierre-dt',
     'Lambda con default `fn = lambda d=arr.dtype: d` -> NO_CONCLUYENTE',
     '    fn = lambda d=arr.dtype: d',
     'NO_CONCLUYENTE'),
    ('D27', 'vista-dt',
     'Atributo dtype sobre rebanada `saved = arr[0:2].dtype` -> NO_CONCLUYENTE',
     '    saved = arr[0:2].dtype',
     'NO_CONCLUYENTE'),
    ('D28', 'vista-dt',
     '`astype(arr.dtype, copy=True)` propaga descriptor de `arr` -> NO_CONCLUYENTE',
     '    v = arr[0:2].astype(arr.dtype, copy=True)',
     'NO_CONCLUYENTE'),

    # =========================================================================
    # 4. CASOS ADVERSARIALES DE RETENCION VIA `dtype.metadata` / `dtype.fields`
    #    (PRUEBA ESTRUCTURAL AST; JUSTIFICACION C-API NUMPY 1.26.4 SEPARADA)
    # =========================================================================
    ('D29', 'adv-meta',
     'Adversarial 1: `arr.dtype = np.dtype("f4", metadata={"ref": arr}); saved = arr.dtype`',
     '    arr.dtype = np.dtype("f4", metadata={"ref": arr})\n    saved = arr.dtype',
     'NO_CONCLUYENTE'),
    ('D30', 'adv-meta',
     'Adversarial 2: memmap ya abierto con metadata autorreferente; `saved = arr.dtype` (sin id externo `arr`)',
     '    saved = arr.dtype',
     'NO_CONCLUYENTE'),
    ('D31', 'adv-meta',
     'Adversarial 3: `external_dtype` preconstruido con ref a `mm`; `arr.dtype = external_dtype; saved = arr.dtype`',
     '    arr.dtype = external_dtype\n    saved = arr.dtype',
     'NO_CONCLUYENTE'),
    ('D32', 'adv-meta',
     'Adversarial 4: extraccion de proxy `meta = arr.dtype.metadata` que retiene dict->memmap',
     '    meta = arr.dtype.metadata',
     'NO_CONCLUYENTE'),
    ('D33', 'adv-meta',
     'Adversarial 5: extraccion de `flds = arr.dtype.fields` con sub-dtype/title referenciando memmap',
     '    flds = arr.dtype.fields',
     'NO_CONCLUYENTE'),

    # =========================================================================
    # 5. ESCRITURAS, BORRADOS E INVOCACIONES DE ATRIBUTOS (`ctx != Load` / `Call`)
    # =========================================================================
    ('D34', 'attr-mut',
     'Borrado `del arr.dtype` (`Attribute` con `ctx=Del`) -> NO_CONCLUYENTE',
     '    del arr.dtype',
     'NO_CONCLUYENTE'),
    ('D35', 'attr-mut',
     'Invocacion `arr.dtype()` -> NO_CONCLUYENTE',
     '    arr.dtype()',
     'NO_CONCLUYENTE'),
    ('D36', 'attr-mut',
     'Asignacion `arr.shape = (2, 2)` (`Attribute` con `ctx=Store`) -> NO_CONCLUYENTE',
     '    arr.shape = (2, 2)',
     'NO_CONCLUYENTE'),
    ('D37', 'attr-mut',
     'Asignacion `arr.strides = (8, 4)` (`Attribute` con `ctx=Store`) -> NO_CONCLUYENTE',
     '    arr.strides = (8, 4)',
     'NO_CONCLUYENTE'),
    ('D38', 'attr-mut',
     'Borrado `del arr.shape` (`Attribute` con `ctx=Del`) -> NO_CONCLUYENTE',
     '    del arr.shape',
     'NO_CONCLUYENTE'),
    ('D39', 'attr-mut',
     'Asignacion aumentada `arr.ndim += 1` (`ctx=Store`) -> NO_CONCLUYENTE',
     '    arr.ndim += 1',
     'NO_CONCLUYENTE'),
    ('D40', 'attr-mut',
     'Invocacion invalida `arr.shape()` -> NO_CONCLUYENTE',
     '    arr.shape()',
     'NO_CONCLUYENTE'),

    # =========================================================================
    # 6. CONTROLES NEGATIVOS SOBRE METADATOS ESCALARES CUANDO EL CONTEXTO SI
    #    CONSERVA `arr` (SECCION 3 PUNTO 7: "SIEMPRE QUE NO CONSERVE EL MEMMAP")
    # =========================================================================
    ('D41', 'meta-ret',
     'GeneratorExp perezoso `(arr.strides for _ in spans)` captura `arr` -> NO_CONCLUYENTE',
     '    g = (arr.strides for _ in spans)',
     'NO_CONCLUYENTE'),
    ('D42', 'meta-ret',
     'Lambda `fn = lambda: (arr.shape, arr.ndim, arr.nbytes)` captura `arr` -> NO_CONCLUYENTE',
     '    fn = lambda: (arr.shape, arr.ndim, arr.nbytes)',
     'NO_CONCLUYENTE'),
    ('D43', 'meta-ret',
     'Tupla mixta `par = (arr.shape, arr)` conserva `arr` -> NO_CONCLUYENTE',
     '    par = (arr.shape, arr)',
     'NO_CONCLUYENTE'),

    # =========================================================================
    # 7. CONTROLES POSITIVOS PARA `shape`, `strides`, `ndim`, `size`, `nbytes`,
    #    `itemsize` CUANDO EL RESULTADO NO CONSERVA EL MEMMAP (SECCION 3 PUNTO 7)
    # =========================================================================
    ('D44', 'pos-meta',
     'CONTROL POSITIVO individual: `s = arr.shape` -> CONCLUYENTE_TRUE',
     '    s = arr.shape',
     'CONCLUYENTE_TRUE'),
    ('D45', 'pos-meta',
     'CONTROL POSITIVO individual: `st = arr.strides` -> CONCLUYENTE_TRUE',
     '    st = arr.strides',
     'CONCLUYENTE_TRUE'),
    ('D46', 'pos-meta',
     'CONTROL POSITIVO individual: `nd = arr.ndim` -> CONCLUYENTE_TRUE',
     '    nd = arr.ndim',
     'CONCLUYENTE_TRUE'),
    ('D47', 'pos-meta',
     'CONTROL POSITIVO individual: `sz = arr.size` -> CONCLUYENTE_TRUE',
     '    sz = arr.size',
     'CONCLUYENTE_TRUE'),
    ('D48', 'pos-meta',
     'CONTROL POSITIVO individual: `nb = arr.nbytes` -> CONCLUYENTE_TRUE',
     '    nb = arr.nbytes',
     'CONCLUYENTE_TRUE'),
    ('D49', 'pos-meta',
     'CONTROL POSITIVO individual: `it = arr.itemsize` -> CONCLUYENTE_TRUE',
     '    it = arr.itemsize',
     'CONCLUYENTE_TRUE'),
    ('D50', 'pos-meta',
     'CONTROL POSITIVO combinado: los 6 metadatos escalares/tupla juntos -> CONCLUYENTE_TRUE',
     '    meta6 = (arr.shape, arr.strides, arr.ndim, arr.size, arr.nbytes, arr.itemsize)',
     'CONCLUYENTE_TRUE'),
    ('D51', 'pos-meta',
     'CONTROL POSITIVO: indexado y aritmetica sobre los 6 metadatos -> CONCLUYENTE_TRUE',
     '    n0 = arr.shape[0]\n    s0 = arr.strides[0]\n    ok = (arr.ndim >= 1 and arr.size * arr.itemsize == arr.nbytes)',
     'CONCLUYENTE_TRUE'),
    ('D52', 'pos-meta',
     'CONTROL POSITIVO: ListComp inmediato `[(arr.shape, arr.nbytes) for _ in spans]` -> CONCLUYENTE_TRUE',
     '    xs = [(arr.shape, arr.nbytes) for _ in spans]',
     'CONCLUYENTE_TRUE'),
    ('D53', 'pos-meta',
     'CONTROL POSITIVO: alias liberado `b = arr; m6 = (b.shape, b.strides, b.ndim, b.size, b.nbytes, b.itemsize); b = None`',
     '    b = arr\n    m6 = (b.shape, b.strides, b.ndim, b.size, b.nbytes, b.itemsize)\n    b = None',
     'CONCLUYENTE_TRUE'),
    ('D54', 'pos-meta',
     'CONTROL POSITIVO: `astype(np.float32, copy=True)` con dtype explicito independiente -> CONCLUYENTE_TRUE',
     '    v = arr[0:2].astype(np.float32, copy=True)',
     'CONCLUYENTE_TRUE'),
]


# Comprobacion estructural directa sobre la constante del detector R10
ATRIBUTOS_ESPERADOS_R10 = frozenset({'shape', 'strides', 'ndim', 'size', 'nbytes', 'itemsize'})
numpy_spec = importlib.util.find_spec('numpy')

print('=' * 132)
print('BANCO ADVERSARIAL INDEPENDIENTE — REVISION 10 (`_t_det11.py`): LISTA BLANCA `_ATRIBUTOS_METADATO` Y `dtype`')
print('Propuesta evaluada     : %s' % RUTA_PROP)
print('_ATRIBUTOS_METADATO R10: %s' % sorted(m._ATRIBUTOS_METADATO))
print('`dtype` en lista blanca: %r (esperado: False)' % ('dtype' in m._ATRIBUTOS_METADATO))
print('NumPy en este entorno  : %s (NO se instalan dependencias; prueba AST separada de justificacion C-API 1.26.4)'
      % ('AUSENTE (find_spec=None)' if numpy_spec is None else str(numpy_spec.origin)))
print('=' * 132)

fallos = 0
if m._ATRIBUTOS_METADATO != ATRIBUTOS_ESPERADOS_R10 or ('dtype' in m._ATRIBUTOS_METADATO):
    print('FALLO ESTRUCTURAL: `_ATRIBUTOS_METADATO` no coincide exactamente con %s'
          % sorted(ATRIBUTOS_ESPERADOS_R10))
    fallos += 1

print(f"{'ID':5s} {'Cat':10s} {'Descripcion':72s} {'Esperado':18s} {'Obtenido':18s} {'Resultado'}")
print('-' * 132)

n_pos = 0
n_neg = 0

for cid, cat, desc, extra, esperado in CASOS:
    src = BASE.format(cuerpo=extra)
    fn = ast.parse(src).body[0]
    res = m._analizar_funcion(fn)
    obtenido = res['estado']
    ok = (obtenido == esperado)
    if esperado == 'CONCLUYENTE_TRUE':
        n_pos += 1
    else:
        n_neg += 1
        if obtenido == 'CONCLUYENTE_TRUE':
            ok = False
    if not ok:
        fallos += 1
    etiqueta = 'PASS' if ok else 'FAIL'
    print(f"{cid:5s} {cat:10s} {desc[:72]:72s} {esperado:18s} {obtenido:18s} {etiqueta}")
    if not ok:
        print(f"        motivo: {res.get('motivo')}")

total = len(CASOS)
print('-' * 132)
print(f"  TOTAL REVISION 10 (`_t_det11.py`): {total - fallos}/{total} PASS"
      f"   |   negativos/adversariales (nunca C_TRUE): {n_neg}"
      f"   |   positivos legitimos (C_TRUE): {n_pos}")
print('=' * 132)

sys.exit(0 if fallos == 0 else 1)
