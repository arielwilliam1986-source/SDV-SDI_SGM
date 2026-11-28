"""BANCO DE INTEGRIDAD E INMUTABILIDAD R1..R8 — REVISION 9.

Comprueba:
  1. Inventario de todas las copias de `pruebas_auditoria_cierre_6g1.PROPUESTA.py`
     (entregas historicas inmutables R1..R8 + nueva R9) y sincronia de `/tmp/prop6g1`.
  2. Verificacion criptografica SHA-256 de las 169 entradas historicas registradas
     en `11_revision_8/SHA256SUMS.txt` (prueba objetiva de que R1..R8 permanecen
     100 % intactas byte a byte).
  3. Verificacion `git status --porcelain` fuera de `12_revision_9/` (cero archivos
     modificados o eliminados fuera de la carpeta aditiva de la Revision 9).
  4. Origen real (`__code__.co_filename`) de todas las funciones nucleares del
     detector R9, incluidas las nuevas funciones de analisis lexico de ambitos.
"""
import hashlib
import importlib.util
import subprocess
import sys
from pathlib import Path

sys.dont_write_bytecode = True

ESPERADO = sys.argv[1] if len(sys.argv) > 1 else None
NOMBRE = 'pruebas_auditoria_cierre_6g1.PROPUESTA.py'
REPO = Path('/home/user/SDV-SDI_SGM')
RUTA_R9 = REPO / 'AUDITORIA_6G1_2026-11-27' / '12_revision_9' / '01_propuesta' / NOMBRE
MANIFIESTO_R8 = REPO / 'AUDITORIA_6G1_2026-11-27' / '11_revision_8' / 'SHA256SUMS.txt'
RUTA_TMP = Path('/tmp/prop6g1') / NOMBRE


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


print('=' * 98)
print('BANCO DE INTEGRIDAD E INMUTABILIDAD R1..R8 — REVISION 9')
print('=' * 98)
print()

todo_ok = True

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

sha_r9 = sha(RUTA_R9)
if RUTA_TMP.exists():
    sha_tmp = sha(RUTA_TMP)
    print('2. Sincronia espejo temporal `/tmp/prop6g1` vs `12_revision_9/01_propuesta`:')
    print('     12_revision_9 : %s' % sha_r9)
    print('     /tmp/prop6g1  : %s' % sha_tmp)
    ok_tmp = (sha_r9 == sha_tmp)
    print('     coincidencia  : %s' % ('OK (IDENTICOS)' if ok_tmp else 'ERROR (DIVERGENTES)'))
    if not ok_tmp:
        todo_ok = False
    print()

# 3. Verificacion integra de las 169 entradas de R1..R8 + el propio 11_revision_8/SHA256SUMS.txt (170 ficheros)
SHA_MANIFIESTO_R8_ESPERADO = '50e8316e9de746c75abc74837346aac686ecda4da28a412fc1bb5a50df82ab20'
lineas_m8 = [
    ln.strip() for ln in MANIFIESTO_R8.read_text(encoding='utf-8').splitlines()
    if ln.strip() and not ln.lstrip().startswith('#')
]
intactos = 0
alterados = []
for ln in lineas_m8:
    h_esp, rel = ln.split(None, 1)
    rel = rel.lstrip('*')
    fp = REPO / rel
    if not fp.is_file() or sha(fp) != h_esp:
        alterados.append(rel)
    else:
        intactos += 1
if sha(MANIFIESTO_R8) == SHA_MANIFIESTO_R8_ESPERADO:
    intactos += 1
else:
    alterados.append(str(MANIFIESTO_R8.relative_to(REPO)))
total_r1_r8 = len(lineas_m8) + 1

print('3. Inmutabilidad criptografica de R1..R8 contra `11_revision_8/SHA256SUMS.txt`:')
print('     entradas verificadas : %d / %d (incluye `11_revision_8/SHA256SUMS.txt`)' % (intactos, total_r1_r8))
print('     alteradas o ausentes : %d' % len(alterados))
if alterados:
    todo_ok = False
    for a in alterados:
        print('       ALTERADO: %s' % a)
print('     veredicto R1..R8     : %s' % ('INTACTAS (100%% IDENTICAS)' if not alterados else 'FALLO'))
print()

# 4. Verificacion git status fuera de 12_revision_9/
st = subprocess.check_output(['git', '-C', str(REPO), 'status', '--porcelain'], text=True).splitlines()
fuera_r9 = [
    ln for ln in st
    if not ln[3:].startswith('AUDITORIA_6G1_2026-11-27/12_revision_9')
]
print('4. Estado del arbol git fuera de `AUDITORIA_6G1_2026-11-27/12_revision_9/`:')
print('     cambios fuera de R9  : %d' % len(fuera_r9))
if fuera_r9:
    todo_ok = False
    for ln in fuera_r9:
        print('       CAMBIO NO AUTORIZADO: %s' % ln)
else:
    print('     veredicto arbol git  : LIMPIO FUERA DE `12_revision_9/`')
print()

# 5. Origen real de las funciones del detector R9
sys.path.insert(0, str(REPO / 'ETAPA_6G1_CORRECCION_LECTURA_SEGURA' / 'scripts'))
spec = importlib.util.spec_from_file_location('propuesta_6g1_r9', str(RUTA_R9))
m = importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)

print('5. Propuesta R9 cargada: %s' % RUTA_R9)
print('   sha256 completo     : %s' % sha_r9)
if ESPERADO:
    coincide = sha_r9.startswith(ESPERADO) or sha_r9 == ESPERADO
    print('   esperado %s -> %s' % (ESPERADO, 'OK' if coincide else 'NO COINCIDE'))
    if not coincide:
        todo_ok = False
print()

print('6. Origen real de las funciones del detector (__code__.co_filename):')
funciones = (
    '_ambito_info',
    '_ambito',
    '_locales_de_funcion',
    '_ligaduras_locales',
    '_iter_nodos_ejecucion_propia',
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
for nom in funciones:
    f = getattr(m, nom, None)
    if f is None:
        print('     %-30s AUSENTE' % nom)
        todo_ok = False
        continue
    origen = Path(f.__code__.co_filename).resolve()
    ok = (origen == RUTA_R9.resolve())
    if not ok:
        todo_ok = False
    print('     %-30s %s  %s' % (nom, 'OK ' if ok else 'MAL', origen))
print()
print('=' * 98)
print('FIN DEL BANCO DE INTEGRIDAD — %s' % ('OK' if todo_ok else 'FALLO'))
print('=' * 98)
sys.exit(0 if todo_ok else 1)
