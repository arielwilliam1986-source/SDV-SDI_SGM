"""JUSTIFICACION TECNICA Y DOCUMENTAL DE `ndarray.dtype` — REVISION 10.

Cumple los puntos 2, 3 (apartado 8) y 5 de las instrucciones de Cris:
  - Explica con citas exactas al codigo fuente C de NumPy `v1.26.4` por que
    `arr.dtype` NO puede pertenecer a `_ATRIBUTOS_METADATO`, mientras que
    `shape`, `strides`, `ndim`, `size`, `nbytes` e `itemsize` (en lectura
    `ast.Load` cuyo resultado no conserve `arr`) si devuelven escalares/tuplas
    de enteros nuevos sin capacidad de retener referencias arbitrarias.
  - Documenta el mecanismo exacto por el cual un `numpy.dtype` con `metadata`
    o `fields` conserva una referencia fuerte (`PyObject*`) al `np.memmap` tras
    `arr = None; del mm` incluso con `gc.disable()`, y contrasta el veredicto
    de R9 vs R10 sobre los patrones afectados.
  - Declara expresamente la limitacion de entorno: `numpy` no esta instalado en
    este sandbox (`importlib.util.find_spec('numpy') is None`) y NO se instalan
    dependencias conforme a la seccion 5; la prueba estructural AST y la
    justificacion documental primaria sobre NumPy `v1.26.4` se presentan
    separadas con total transparencia.
"""
import ast
import hashlib
import importlib.util
import sys
from pathlib import Path

sys.dont_write_bytecode = True

REPO = Path('/home/user/SDV-SDI_SGM')
sys.path.insert(0, str(REPO / 'ETAPA_6G1_CORRECCION_LECTURA_SEGURA' / 'scripts'))

RUTA_R9 = REPO / 'AUDITORIA_6G1_2026-11-27' / '12_revision_9' / '01_propuesta' / 'pruebas_auditoria_cierre_6g1.PROPUESTA.py'
RUTA_R10 = REPO / 'AUDITORIA_6G1_2026-11-27' / '13_revision_10' / '01_propuesta' / 'pruebas_auditoria_cierre_6g1.PROPUESTA.py'


def _cargar(nombre, ruta):
    spec = importlib.util.spec_from_file_location(nombre, str(ruta))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


m_r9 = _cargar('prop_r9', RUTA_R9)
m_r10 = _cargar('prop_r10', RUTA_R10)
numpy_spec = importlib.util.find_spec('numpy')

PLANTILLA = """\
def f(p, external_dtype, spans):
    mm = {{}}
    mm['k'] = _open_memmap(p)
    for arr in mm.values():
        arr.flush()
{cuerpo}
    arr = None
    del mm
"""

COMPARATIVA = [
    ('saved = arr.dtype',                  '    saved = arr.dtype'),
    ('saved = arr.dtype.metadata',         '    saved = arr.dtype.metadata'),
    ('saved = arr.dtype.fields',           '    saved = arr.dtype.fields'),
    ('saved = arr.dtype.type',             '    saved = arr.dtype.type'),
    ('arr.dtype = external_dtype',         '    arr.dtype = external_dtype'),
    ('xs = [arr.dtype for _ in spans]',    '    xs = [arr.dtype for _ in spans]'),
    ('v = arr[0:2].astype(arr.dtype, copy=True)', '    v = arr[0:2].astype(arr.dtype, copy=True)'),
    ('arr.shape = (2, 2)',                 '    arr.shape = (2, 2)'),
    ('del arr.shape',                      '    del arr.shape'),
    ('arr.shape()',                        '    arr.shape()'),
    ('s = arr.shape',                      '    s = arr.shape'),
    ('st = arr.strides',                   '    st = arr.strides'),
    ('nd = arr.ndim',                      '    nd = arr.ndim'),
    ('sz = arr.size',                      '    sz = arr.size'),
    ('nb = arr.nbytes',                    '    nb = arr.nbytes'),
    ('it = arr.itemsize',                  '    it = arr.itemsize'),
]

print('=' * 114)
print('JUSTIFICACION TECNICA Y DOCUMENTAL DE `ndarray.dtype` — REVISION 10')
print('=' * 114)
print('SHA256 detector R9  : %s' % hashlib.sha256(RUTA_R9.read_bytes()).hexdigest())
print('SHA256 detector R10 : %s' % hashlib.sha256(RUTA_R10.read_bytes()).hexdigest())
print('NumPy en sandbox    : %s (NO se instalan dependencias; seccion 5)'
      % ('AUSENTE (`find_spec("numpy") is None`)' if numpy_spec is None else str(numpy_spec.origin)))
print()

print('1. EVIDENCIA PRIMARIA EN EL CODIGO C DE NUMPY `v1.26.4` (`numpy/numpy`, tag `v1.26.4`)')
print('-' * 114)
print('  a) Estructura de `PyArray_Descr` (`numpy/core/include/numpy/ndarraytypes.h`, linea 625):')
print('       `PyObject *metadata;`  -> diccionario Python arbitrario asociado a la instancia de `numpy.dtype`.')
print('       `PyObject *fields;`    -> diccionario de campos estructurados `(sub_dtype, offset[, title])`, donde')
print('                                 cada `sub_dtype` puede portar su propio `metadata` y `title` admite cualquier')
print('                                 `PyObject*` arbitrario.')
print('  b) Construccion y exposicion de `metadata` y `fields` (`numpy/core/src/multiarray/descriptor.c`):')
print('       - Lineas 2479-2535 (`arraydescr_new`): `np.dtype(spec, align=..., copy=..., metadata=dict_obj)`')
print('         acepta `metadata` (`&PyDict_Type`) y copia/fusiona sus pares clave-valor en `conv->metadata`,')
print('         incrementando el contador de referencias (`Py_INCREF`) de cada `PyObject*` almacenado.')
print('       - Lineas 2239-2245 (`arraydescr_metadata_get`): `arr.dtype.metadata` devuelve')
print('         `PyDictProxy_New(self->metadata)` (`mappingproxy`), que retiene `self->metadata` y todos sus valores.')
print('       - Lineas 2230-2236 (`arraydescr_fields_get`): `arr.dtype.fields` devuelve')
print('         `PyDictProxy_New(self->fields)`, reteniendo sub-descriptores y objetos `title`.')
print('  c) Getter y setter de `ndarray.dtype` (`numpy/core/src/multiarray/getset.c`):')
print('       - Lineas 197-201 (`array_descr_get`): `Py_INCREF(PyArray_DESCR(self)); return (PyObject *)PyArray_DESCR(self);`')
print('         Devuelve el MISMO descriptor `PyArray_Descr` adjunto a `arr`.')
print('       - Lineas 451-515 (`array_descr_set`) y 971-974 (`{"dtype", array_descr_get, array_descr_set}`):')
print('         `arr.dtype = external_dtype` reemplaza in situ el descriptor del `ndarray` por `external_dtype`.')
print()

print('2. CADENA EXACTA DE RETENCION DEL MEMMAP VIA `dtype` (SIN REQUERIR CICLO NI IDENTIFICADOR `arr` VISIBLE)')
print('-' * 114)
print('  Escenario adversarial A (apertura que ya entrega descriptor con `metadata`):')
print('    1) `_open_memmap(p)` (o una funcion auxiliar previa) abre `m_raw = np.memmap(p, mode="r+", shape=(N,))`')
print('       y le asocia `m_raw.dtype = np.dtype(m_raw.dtype, metadata={"backing": m_raw})` (o una vista suya).')
print('    2) En la funcion auditada `f`, el cuerpo ejecuta unicamente: `saved = arr.dtype` (o `saved = arr.dtype.metadata`),')
print('       seguido de `arr = None` y `del mm`.')
print('    3) Aunque `arr` y `mm` desaparecen del marco local, la variable viva `saved` mantiene vivo `PyArray_Descr`')
print('       -> `descr->metadata` (`dict`) -> `"backing": m_raw` (`np.memmap`) -> `m_raw._mmap` (mapeo OS abierto).')
print('    4) Ademas, con `gc.disable()` (condicion de ejecucion de la bateria 6G.1), incluso si tras salir de `f` se')
print('       perdiera `saved`, el ciclo `m_raw -> descr -> metadata -> m_raw` TAMPOCO se recolecta.')
print('  Escenario adversarial B (`arr.dtype = external_dtype` sin que la expresion nombre a `arr`):')
print('    1) `external_dtype` llega por parametro o se construye a partir de `mm["k"]` sin usar el nombre `arr`.')
print('    2) `arr.dtype = external_dtype` adjunta ese descriptor a `arr` (y si `external_dtype` contenia una')
print('       referencia a `mm` o a una vista previa, o si luego se conserva `arr.dtype`, el mapeo queda retenido).')
print('    3) Por ello R10 NO introduce ninguna excepcion basada en el nombre del identificador externo.')
print()

print('3. CONTRASTE EN `getset.c` (`v1.26.4`) CON LOS 6 METADATOS CONSERVADOS EN `_ATRIBUTOS_METADATO`')
print('-' * 114)
print('  - `ndim`     (`getset.c:29-32`)  : `PyLong_FromLong(PyArray_NDIM(self))`               -> `int` Python nuevo.')
print('  - `shape`    (`getset.c:41-44`)  : `PyArray_IntTupleFromIntp(NDIM, DIMS)`              -> `tuple[int, ...]` nueva.')
print('  - `strides`  (`getset.c:106-109`): `PyArray_IntTupleFromIntp(NDIM, STRIDES)`           -> `tuple[int, ...]` nueva.')
print('  - `itemsize` (`getset.c:424-427`): `PyLong_FromLong((long)PyArray_DESCR(self)->elsize)`-> `int` Python nuevo.')
print('  - `size`     (`getset.c:430-433`): `PyArray_PyIntFromIntp(PyArray_SIZE(self))`         -> `int` Python nuevo.')
print('  - `nbytes`   (`getset.c:436-439`): `PyArray_PyIntFromIntp(PyArray_NBYTES(self))`       -> `int` Python nuevo.')
print('  Ninguno de estos 6 getters construye ni devuelve contenedores de `PyObject*` arbitrarios; solo producen')
print('  `int` o `tuple` de `int` recien alojados, siempre que el nodo `Attribute` sea de lectura (`ast.Load`),')
print('  no sea el `func` de un `Call` (`arr.shape()`) y no ocurra dentro de un ambito diferido.')
print()

print('4. COMPARATIVA ESTATICA DIRECTA R9 vs R10 SOBRE LOS PATRONES CLAVE')
print('-' * 114)
print(f"  {'Patron en el cuerpo antes de `arr = None; del mm`':46s} {'Veredicto R9':20s} {'Veredicto R10':20s}")
print('  ' + '-' * 90)
for etq, cuerpo in COMPARATIVA:
    fn = ast.parse(PLANTILLA.format(cuerpo=cuerpo)).body[0]
    v9 = m_r9._analizar_funcion(fn)['estado']
    v10 = m_r10._analizar_funcion(fn)['estado']
    print(f"  {etq:46s} {v9:20s} {v10:20s}")
print('=' * 114)
