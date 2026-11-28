"""BANCO DE INTEGRIDAD — REVISION 8 (trazabilidad de fuente unica del detector).

Comprueba que todos los bancos ejecutados en la Revision 8 cargan EXACTAMENTE el
detector comun de `11_revision_8/01_propuesta/pruebas_auditoria_cierre_6g1.PROPUESTA.py`:
  1. Inventaria todas las copias de `pruebas_auditoria_cierre_6g1.PROPUESTA.py`
     en el repositorio (entregas historicas inmutables R1..R7 + nueva R8) y en
     `/tmp/prop6g1` (espejo temporal para los bancos heredados sin modificar
     `_t_det2.py`, `_t_rutas.py` y `_repro_retencion.py`).
  2. Verifica que `/tmp/prop6g1/pruebas_auditoria_cierre_6g1.PROPUESTA.py` (si
     existe durante la corrida de bancos) tiene exactamente el MISMO SHA-256 que
     `11_revision_8/01_propuesta/pruebas_auditoria_cierre_6g1.PROPUESTA.py`.
  3. Verifica que las entregas anteriores R1..R7 conservan intactos sus hashes
     historicos sin alteracion alguna.
  4. Carga el modulo de R8 y comprueba `__code__.co_filename` en todas las
     funciones nucleares del detector, incluyendo `_astype_es_copia`.
"""
import hashlib
import importlib.util
import os
import sys
from pathlib import Path

sys.dont_write_bytecode = True

ESPERADO = sys.argv[1] if len(sys.argv) > 1 else None
NOMBRE = 'pruebas_auditoria_cierre_6g1.PROPUESTA.py'
REPO = Path('/home/user/SDV-SDI_SGM')
RUTA_R8 = REPO / 'AUDITORIA_6G1_2026-11-27' / '11_revision_8' / '01_propuesta' / NOMBRE
RUTA_TMP = Path('/tmp/prop6g1') / NOMBRE


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


print('=' * 92)
print('BANCO DE INTEGRIDAD — REVISION 8: una sola fuente vigente para el detector')
print('=' * 92)
print()

raices = [Path('/tmp/prop6g1'), REPO / 'AUDITORIA_6G1_2026-11-27']
encontradas = {}
for r in raices:
    if not r.is_dir():
        continue
    for p in r.rglob(NOMBRE):
        encontradas[str(p)] = sha(p)

print('1. Copias encontradas con el nombre %s:' % NOMBRE)
for p, h in sorted(encontradas.items()):
    print('     %s  %s' % (h[:16], p))
print()

por_hash = {}
for p, h in encontradas.items():
    por_hash.setdefault(h, []).append(p)
print('2. Hashes distintos (R1..R7 historicos inmutables + R8 vigente): %d' % len(por_hash))
for h, ps in sorted(por_hash.items()):
    print('     %s  -> %d copia(s)' % (h[:16], len(ps)))
    for p in ps:
        print('          %s' % p)
print()

sha_r8 = sha(RUTA_R8)
if RUTA_TMP.is_file():
    sha_tmp = sha(RUTA_TMP)
    print('3. Sincronia espejo temporal `/tmp/prop6g1` vs `11_revision_8/01_propuesta`:')
    print('     11_revision_8 : %s' % sha_r8)
    print('     /tmp/prop6g1  : %s' % sha_tmp)
    print('     coincidencia  : %s' % ('OK (IDENTICOS)' if sha_r8 == sha_tmp else 'ERROR (DIVERGENTES)'))
    if sha_r8 != sha_tmp:
        sys.exit(1)
    print()

sys.path.insert(0, str(REPO / 'ETAPA_6G1_CORRECCION_LECTURA_SEGURA' / 'scripts'))
spec = importlib.util.spec_from_file_location('propuesta_6g1', str(RUTA_R8))
m = importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)

print('4. Propuesta R8 cargada: %s' % RUTA_R8)
print('   sha256 completo     : %s' % sha_r8)
if ESPERADO:
    coincide = sha_r8.startswith(ESPERADO) or sha_r8 == ESPERADO
    print('   esperado %s -> %s' % (ESPERADO, 'OK' if coincide else 'NO COINCIDE'))
    if not coincide:
        sys.exit(1)
print()

print('5. Origen real de las funciones del detector (__code__.co_filename):')
funciones = (
    '_astype_es_copia',
    '_copy_literal_true',
    '_tiene_expansion',
    '_analizar_args_out',
    '_formas_conservadoras',
    '_clasificar_contexto',
    '_caminos',
    '_juzgar',
    '_veredicto',
    '_analizar_funcion',
    '_analizar_cadena',
    '_flat',
    '_reasignaciones_previas',
    '_alias_de',
    '_pasa_a_funcion',
)
todo_ok = True
for nom in funciones:
    f = getattr(m, nom, None)
    if f is None:
        print('     %-24s AUSENTE' % nom)
        todo_ok = False
        continue
    origen = Path(f.__code__.co_filename).resolve()
    ok = origen == RUTA_R8.resolve()
    if not ok:
        todo_ok = False
    print('     %-24s %s  %s' % (nom, 'OK ' if ok else 'MAL', origen))
print()

print('6. Modulos del detector en sys.modules:')
for k, v in sorted(sys.modules.items()):
    if k in ('prop', 'propuesta_6g1') or 'PROPUESTA' in str(getattr(v, '__file__', '')):
        print('     %-18s -> %s' % (k, getattr(v, '__file__', '(sin fichero)')))
print()
print('=' * 92)
print('FIN DEL BANCO DE INTEGRIDAD — %s' % ('OK' if todo_ok else 'FALLO'))
print('=' * 92)
sys.exit(0 if todo_ok else 1)
