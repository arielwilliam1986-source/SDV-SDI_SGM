#!/bin/sh
# Comandos del paquete C7: registro de la ejecución R6, reproducción histórica R6 y verificación documental R6.2a.
# Entorno: Linux, sin Android, sin /storage/emulated/0, sin sonda R6.
#
# TRAZABILIDAD (AT-01-R6.2 / R6.2a). Cada procedimiento parte de un commit que contiene los ficheros que utiliza:
#
#   estado  commit                                      rama                            directorio                  ficheros
#   R5      5410b6ab360d6954c03d2f7e9d8923f3d9d0ebf1  arena/745dadaf-sdv-sdi-sgm (1)  AT01_R6_ANDROID_C7_PREP_R5/  13
#   R6      f5fb1a5f82faa56c0a633d872ee2ec09885d7819  arena/745dadaf-sdv-sdi-sgm (2)  AT01_R6_ANDROID_C7_PREP_R6/  19  (sin 03)
#   R6.1    d8f9e89b3b40501e6ba672fd3b4dceb282fdaabb  arena/d1cde440-sdv-sdi-sgm      AT01_R6_ANDROID_C7_PREP_R6/  21  (con 03)
#   R6.2    8ad2427965ce57d4e7211e3c1d802eb5e58957ec  arena/d1cde440-sdv-sdi-sgm      AT01_R6_ANDROID_C7_PREP_R6/  22  (con 03)
#   R6.2a   hijo directo de 8ad2427… (3)              arena/d1cde440-sdv-sdi-sgm      AT01_R6_ANDROID_C7_PREP_R6/  23  (con 03)
#
#   (1) la rama apuntaba a 5410b6ab en el momento de la ejecución R6 (2026-12-02T01:11Z; R5 publicado a las
#       00:48Z, R6 publicado a las 01:13Z). (2) tip actual de la rama histórica. (3) hash: git log -1 en la rama.
#
# ── 0. REGISTRO LITERAL de los comandos publicados en R6 (f5fb1a5f), comentados. NO es reproducible tal cual ──
#    En el momento de la ejecución, "git clone --branch arena/745dadaf-sdv-sdi-sgm" devolvía HEAD = 5410b6ab (R5),
#    y AT01_R6_ANDROID_C7_PREP_R6/ NO existía en el repositorio (API GitHub: 404 en 5410b6ab). El paquete se montó
#    en el directorio de trabajo del clon, /tmp/repro_r6/AT01_R6_ANDROID_C7_PREP_R6 (01_entorno.txt: cwd y
#    commit_base; 02_salida_banco_completo.txt: "Commit base: 5410b6ab"), con los documentos de R5 y el ejecutor
#    corregido. Hoy la misma rama devuelve f5fb1a5f (R6 publicado): el comentario "commit base: 5410b6ab" describe
#    el HEAD del clon aquel día (base de la misión R6 = R5), no lo que devuelve hoy. 03_sha256sum_c.txt se citó
#    en R6 pero no se publicó hasta R6.1. Los comandos reproducibles de hoy son los de las secciones A y B.
#git clone --branch arena/745dadaf-sdv-sdi-sgm https://github.com/arielwilliam1986-source/SDV-SDI_SGM
#cd SDV-SDI_SGM
#git rev-parse HEAD                       # commit base: 5410b6ab360d6954c03d2f7e9d8923f3d9d0ebf1
#cd AT01_R6_ANDROID_C7_PREP_R6
#sha256sum -c SHA256SUMS.txt              # manifiesto (salida en 03_sha256sum_c.txt)
#python3 PRUEBAS_REPRODUCIBLES_C7.py --sintaxis
#python3 PRUEBAS_REPRODUCIBLES_C7.py --json RESULTADOS_PRUEBAS_C7.json   # salida completa en 02_salida_banco_completo.txt
#python3 -c "import json;d=json.load(open('RESULTADOS_PRUEBAS_C7.json'));print(d['revision'],d['base_documental'],d['resumen'])"
#
# ── A. REPRODUCCIÓN HISTÓRICA R6: commit f5fb1a5f, rama arena/745dadaf-sdv-sdi-sgm, 19 ficheros, sin 03 ──
set -x
git clone --depth 1 --branch arena/745dadaf-sdv-sdi-sgm https://github.com/arielwilliam1986-source/SDV-SDI_SGM SDV-SDI_SGM_R6
git -C SDV-SDI_SGM_R6 fetch --depth 1 origin f5fb1a5f82faa56c0a633d872ee2ec09885d7819
git -C SDV-SDI_SGM_R6 checkout --detach f5fb1a5f82faa56c0a633d872ee2ec09885d7819
git -C SDV-SDI_SGM_R6 rev-parse HEAD             # -> f5fb1a5f82faa56c0a633d872ee2ec09885d7819 (no 5410b6ab)
cd SDV-SDI_SGM_R6/AT01_R6_ANDROID_C7_PREP_R6    # 19 ficheros; EVIDENCIA_REPRODUCCION/ sin 03_sha256sum_c.txt
sha256sum -c SHA256SUMS.txt                      # manifiesto R6: 18/18 OK, rc 0
python3 PRUEBAS_REPRODUCIBLES_C7.py --sintaxis
python3 PRUEBAS_REPRODUCIBLES_C7.py --json /tmp/r6.json   # fuera del paquete: generado_utc cambiaría y el manifiesto R6 dejaría de verificar
python3 -c "import json;d=json.load(open('/tmp/r6.json'));print(d['revision'],d['base_documental'],d['resumen'])"   # R5 c780273… total 342, fuera 0, pass_indebidos []
cd ../..
#
# ── B. VERIFICACIÓN DOCUMENTAL R6.2a: rama arena/d1cde440-sdv-sdi-sgm (HEAD = commit R6.2a, hijo directo de 8ad2427), 23 ficheros, con 03 ──
#    Clon --depth 3: incluye el commit R6.2a, su padre (R6.2, 8ad2427) y el padre de éste (R6.1, d8f9e89b), de modo
#    que HEAD^ y HEAD~2 resuelven en el clon. Con --depth 1 (texto publicado en R6.2) el padre no está disponible
#    y "git rev-parse HEAD^" falla: defecto corregido en AT-01-R6.2a.
git clone --depth 3 --branch arena/d1cde440-sdv-sdi-sgm https://github.com/arielwilliam1986-source/SDV-SDI_SGM SDV-SDI_SGM_R6_2
git -C SDV-SDI_SGM_R6_2 rev-parse HEAD           # -> commit R6.2a publicado (hijo directo de 8ad2427…)
git -C SDV-SDI_SGM_R6_2 rev-parse HEAD^          # -> 8ad2427965ce57d4e7211e3c1d802eb5e58957ec (R6.2, padre directo de R6.2a)
git -C SDV-SDI_SGM_R6_2 rev-parse HEAD~2         # -> d8f9e89b3b40501e6ba672fd3b4dceb282fdaabb (R6.1, padre histórico de R6.2)
cd SDV-SDI_SGM_R6_2/AT01_R6_ANDROID_C7_PREP_R6
find . -type f | wc -l                           # -> 23
wc -l SHA256SUMS.txt                             # -> 20 (todo el paquete salvo: el propio manifiesto, 03_sha256sum_c.txt e INFORME_TRAZABILIDAD_R6_2.md)
sha256sum -c SHA256SUMS.txt > /tmp/r6_2_check.txt; echo "rc=$?" >> /tmp/r6_2_check.txt   # -> 20 líneas OK + rc=0
tail -n +2 EVIDENCIA_REPRODUCCION/03_sha256sum_c.txt > /tmp/r6_2_03_sin_cabecera.txt
diff /tmp/r6_2_03_sin_cabecera.txt /tmp/r6_2_check.txt && echo "03 publicado == comprobación actual"   # sin diferencias
# La evidencia publicada en EVIDENCIA_REPRODUCCION/03_sha256sum_c.txt se generó en la misión R6.2a redirigiendo la
# misma comprobación al paquete (comando exacto en INFORME_CORRECCION_R6_2A.md, §5); aquí se escribe fuera del
# paquete para no modificarlo. La rama histórica arena/745dadaf-sdv-sdi-sgm NO contiene 03 ni las correcciones R6.1/R6.2/R6.2a.
