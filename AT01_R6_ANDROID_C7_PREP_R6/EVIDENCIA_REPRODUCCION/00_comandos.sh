#!/bin/sh
# Comandos exactos de la reproducción de R6 (ejecución real, no simulada).
# Entorno: Linux, sin Android, sin /storage/emulated/0, sin sonda R6.
set -x
git clone --branch arena/745dadaf-sdv-sdi-sgm https://github.com/arielwilliam1986-source/SDV-SDI_SGM
cd SDV-SDI_SGM
git rev-parse HEAD                       # commit base: 5410b6ab360d6954c03d2f7e9d8923f3d9d0ebf1
cd AT01_R6_ANDROID_C7_PREP_R6
sha256sum -c SHA256SUMS.txt              # manifiesto (salida en 03_sha256sum_c.txt)
python3 PRUEBAS_REPRODUCIBLES_C7.py --sintaxis
python3 PRUEBAS_REPRODUCIBLES_C7.py --json RESULTADOS_PRUEBAS_C7.json   # salida completa en 02_salida_banco_completo.txt
python3 -c "import json;d=json.load(open('RESULTADOS_PRUEBAS_C7.json'));print(d['revision'],d['base_documental'],d['resumen'])"
