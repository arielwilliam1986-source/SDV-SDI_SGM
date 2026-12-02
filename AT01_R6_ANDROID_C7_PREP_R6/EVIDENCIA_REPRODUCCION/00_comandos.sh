#!/bin/sh
# Comandos exactos de la reproducción de R6 (ejecución real, no simulada).
# Entorno: Linux, sin Android, sin /storage/emulated/0, sin sonda R6.
#
# Corrección documental R6.1 (AT-01-R6.1, 2026-12-02), sin cambios técnicos:
#   - R6 citaba EVIDENCIA_REPRODUCCION/03_sha256sum_c.txt en un comentario, pero el fichero
#     no llegó a publicarse. La línea del manifiesto indica ahora el comando exacto que lo
#     produce: resultado de cada entrada y código de retorno de sha256sum -c.
#   - Ese fichero de evidencia queda EXCLUIDO de SHA256SUMS.txt, junto con el propio
#     manifiesto e INFORME_CORRECCION_DOCUMENTAL_R6_1.md: su contenido depende de la
#     ejecución de la verificación que el manifiesto ampara (regla contra la autorreferencia).
#   - La comprobación debe ejecutarse ANTES de regenerar RESULTADOS_PRUEBAS_C7.json: el
#     ejecutor actualiza generado_utc y el fichero dejaría de coincidir con el manifiesto.
#   - El estado R6.1 del paquete (con 03_sha256sum_c.txt publicado) está en el commit
#     correctivo de la rama arena/d1cde440-sdv-sdi-sgm, hijo directo de f5fb1a5f82faa56c0a633d872ee2ec09885d7819.
#     Los comandos de clonación que siguen son los de la reproducción R6 original (rama
#     arena/745dadaf-sdv-sdi-sgm), conservados como registro. Detalle en INFORME_CORRECCION_DOCUMENTAL_R6_1.md.
set -x
git clone --branch arena/745dadaf-sdv-sdi-sgm https://github.com/arielwilliam1986-source/SDV-SDI_SGM
cd SDV-SDI_SGM
git rev-parse HEAD                       # commit base: 5410b6ab360d6954c03d2f7e9d8923f3d9d0ebf1
cd AT01_R6_ANDROID_C7_PREP_R6
{ echo "# sha256sum -c SHA256SUMS.txt | Fecha UTC: $(date -u +%Y-%m-%dT%H:%M:%SZ) | Commit base: f5fb1a5f82faa56c0a633d872ee2ec09885d7819 (AT-01-R6.1: corrección documental R6.1)"; sha256sum -c SHA256SUMS.txt; echo "rc=$?"; } > EVIDENCIA_REPRODUCCION/03_sha256sum_c.txt 2>&1   # manifiesto: cada entrada + código de retorno
cat EVIDENCIA_REPRODUCCION/03_sha256sum_c.txt
python3 PRUEBAS_REPRODUCIBLES_C7.py --sintaxis
python3 PRUEBAS_REPRODUCIBLES_C7.py --json RESULTADOS_PRUEBAS_C7.json   # salida completa en 02_salida_banco_completo.txt
python3 -c "import json;d=json.load(open('RESULTADOS_PRUEBAS_C7.json'));print(d['revision'],d['base_documental'],d['resumen'])"
