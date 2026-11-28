"""TABLA DE JUSTIFICACION TECNICA DE METODOS Y ATRIBUTOS — REVISION 8.

Documenta cada metodo y atributo admitido (y los retirados) con su firma y
comportamiento verificados en el codigo fuente primario de NumPy 1.26.4
(`numpy/core/src/multiarray/methods.c`, `conversion_utils.c`, `descriptor.c` y
`numpy/core/memmap.py` en la etiqueta oficial `v1.26.4`, coincidente con la
version fijada en la evidencia del repositorio: `numpy == 1.26.4`).

Ejecucion puramente documental (solo biblioteca estandar de Python; sin
importar ni instalar NumPy).
"""
import platform
import sys

sys.dont_write_bytecode = True

print('=' * 98)
print('TABLA DE JUSTIFICACION TECNICA — REVISION 8 (REFERENCIA PRIMARIA: NumPy 1.26.4)')
print('Python del entorno de verificacion estatica: %s (%s)'
      % (sys.version.split()[0], platform.platform()))
print('=' * 98)
print()

METODOS_COPIA = [
    ('copy',    "a.copy(order='C')",
     'Sin `out`. `PyArray_NewCopy` reserva siempre un buffer propio (`.base is None`); sobre '
     '`np.memmap`, `memmap.__array_finalize__` ve `may_share_memory == False` y fija `_mmap = None`.',
     'Sin *args/**kwargs; a lo sumo 1 argumento (`order`, posicional o keyword).'),
    ('tobytes', "a.tobytes(order='C')",
     'Sin `out`. Construye un objeto `bytes` inmutable de Python copiando el contenido.',
     'Sin *args/**kwargs; a lo sumo 1 argumento (`order`, posicional o keyword).'),
    ('tolist',  'a.tolist()',
     'Sin argumentos ni `out`. Construye recursivamente listas y escalares nativos de Python.',
     '0 argumentos, 0 keywords, sin *args/**kwargs.'),
    ('item',    'a.item(*args)',
     'Sin `out`. Extrae un escalar Python (`PyArray_Scalar` -> `.item()`).',
     '0 keywords, sin *args/**kwargs; 0, 1 o N indices enteros.'),
    ('astype',  "a.astype(dtype, order='K', casting='unsafe', subok=True, copy=True)",
     'Sin `out`. En `methods.c` (`array_astype`, L853-935, `METH_FASTCALL | METH_KEYWORDS`), '
     '`npy_parse_arguments` enlaza 5 parametros posicionales-o-keyword: '
     '0=`dtype` (obligatorio), 1=`order`, 2=`casting`, 3=`subok`, 4=`copy`. '
     'Cuando `copy=True` (`NPY_COPY_ALWAYS`), nunca toma el atajo `Py_INCREF(self)` y reserva '
     'siempre memoria nueva (`.base is None`); incluso con `subok=True` sobre `np.memmap`, '
     '`memmap.__array_finalize__` (`numpy/core/memmap.py` L289-300) comprueba '
     '`np.may_share_memory(self, obj)` (False) y asigna `self._mmap = None`.',
     'R8: sin *args/**kwargs; <=5 posicionales; sin keywords fuera de `(dtype, order, casting, '
     'subok, copy)`; sin argumentos duplicados (pos+kw o kw repetido); `dtype` obligatorio '
     'presente; `copy` presente en pos 4 o `copy=` con literal AST `True` (NO se acepta el '
     'default implicito); rechazo de literales incompatibles (p. ej. `casting=True` en pos 2 o kw).'),
]

METODOS_REDUCCION = [
    ('sum',    'a.sum(axis=None, dtype=None, out=None, keepdims=False, initial=0, where=True)',       2),
    ('mean',   'a.mean(axis=None, dtype=None, out=None, keepdims=False, *, where=True)',              2),
    ('std',    'a.std(axis=None, dtype=None, out=None, ddof=0, keepdims=False, *, where=True)',       2),
    ('var',    'a.var(axis=None, dtype=None, out=None, ddof=0, keepdims=False, *, where=True)',       2),
    ('prod',   'a.prod(axis=None, dtype=None, out=None, keepdims=False, initial=1, where=True)',      2),
    ('min',    'a.min(axis=None, out=None, keepdims=False, initial=<no value>, where=True)',          1),
    ('max',    'a.max(axis=None, out=None, keepdims=False, initial=<no value>, where=True)',          1),
    ('argmin', 'a.argmin(axis=None, out=None, *, keepdims=False)',                                    1),
    ('argmax', 'a.argmax(axis=None, out=None, *, keepdims=False)',                                    1),
    ('any',    'a.any(axis=None, out=None, keepdims=False, *, where=True)',                           1),
    ('all',    'a.all(axis=None, out=None, keepdims=False, *, where=True)',                           1),
]

print('1. METODOS SIN `out` QUE PRODUCEN COPIA / OBJETO PYTHON INDEPENDIENTE:')
print('-' * 98)
for nom, firma, razon, cond in METODOS_COPIA:
    print('  * %-8s : %s' % (nom, firma))
    print('      Independencia : %s' % razon)
    print('      Condicion AST : %s' % cond)
print()

print('2. METODOS DE REDUCCION CON PARAMETRO `out` (CRITERIO CONSERVADOR R7 INTACTO EN R8):')
print('-' * 98)
print('  Regla: se admiten UNICAMENTE cuando NO hay `*args`/`**kwargs`, NO aparece `out=`')
print('  por keyword (ni siquiera `out=None`) y `len(args) <= indice_out`. Cualquier presencia')
print('  posicional o por keyword de `out` degrada a NO_CONCLUYENTE.')
print()
for nom, firma, idx_out in METODOS_REDUCCION:
    print('  * %-8s (out en pos %d, %da pos) : %s' % (nom, idx_out, idx_out + 1, firma))
print()

print('3. METODOS DE EFECTO LATERAL PURO SOBRE EL ALIAS DIRECTO (`_METODOS_SEGUROS`):')
print('-' * 98)
print('  * flush    : `memmap.flush()` sincroniza paginas al disco y devuelve `None`.')
print('               Solo se clasifica como INOCUO si es llamada directa sin `*args`/`**kwargs`')
print('               y su valor de retorno (`None`) no retiene ninguna vista.')
print()

print('4. ATRIBUTOS DE METADATO PURO (`_ATRIBUTOS_METADATO`, SIN `.base` NI `.__array_interface__`):')
print('-' * 98)
print('  * shape, ndim, size, itemsize, nbytes -> int o tupla de int de Python (sin referencia al buffer).')
print('  * dtype -> `numpy.dtype` descriptor inmutable del tipo elemental (no referencia al ndarray/memmap).')
print('  * Excluidos expresamente: `.base`, `.data`, `.ctypes`, `.__array_interface__`, `.T`, `.flat`, `.real`, `.imag`.')
print()

print('5. METODOS RETIRADOS DE LA LISTA BLANCA DESDE R6 (`_METODOS_VISTA_RETIRADOS` -> NO_CONCLUYENTE):')
print('-' * 98)
print('  * reshape, ravel, squeeze, transpose, swapaxes, view, flatten -> devuelven vistas (o dependen')
print('    del tipo real del receptor en ejecucion, p. ej. `matrix` o subclases) y retienen `.base`.')
print('=' * 98)
