# Informe de validación de reproducibilidad — PC-02 R6 / C7 — R6

> **Corrección documental R6.1 (AT-01-R6.1, 2026-12-02):** corregidas las referencias al manifiesto
> SHA-256 y a `EVIDENCIA_REPRODUCCION/03_sha256sum_c.txt` (§2, §3 y §8.4), que R6 citaba sin haberlo
> publicado. El banco, sus 342 casos, sus resultados y sus fixtures no cambian. Detalle en
> `INFORME_CORRECCION_DOCUMENTAL_R6_1.md`.
>
> **Corrección de trazabilidad R6.2 (AT-01-R6.2, 2026-12-02):** §3 separa la procedencia histórica de la
> ejecución R6 (clon de la rama `arena/745dadaf-sdv-sdi-sgm` cuando su tip era `5410b6ab`, paquete montado en
> `/tmp/repro_r6`) del **procedimiento A** de reproducción desde el commit R6 publicado (`f5fb1a5f`) y del
> **procedimiento B** de verificación documental (R6.1 `d8f9e89b` / R6.2). La procedencia de los 342 casos no
> cambia y no se encontró inconsistencia en ella. El banco, sus resultados y sus fixtures no cambian. Detalle en
> `INFORME_TRAZABILIDAD_R6_2.md`.
>
> **Corrección del procedimiento B R6.2a (AT-01-R6.2a, 2026-12-02):** el clon del procedimiento B pasa de
> `--depth 1` a `--depth 3`, porque en un clon superficial de profundidad 1 el padre no está disponible y
> `git rev-parse HEAD^` falla; con profundidad 3 resuelven `HEAD^` (= R6.2 `8ad2427`) y `HEAD~2` (= R6.1
> `d8f9e89b`). Sin cambios técnicos. Detalle en `INFORME_CORRECCION_R6_2A.md`.

**Estado: misión documental y de reproducibilidad. C7 sigue `NOT_EXECUTED`.** No se ha ejecutado nada
en Android ni en Termux; no se ha invocado la sonda R6; no se ha accedido a `/storage/emulated/0`; no se
ha creado ningún WAV ni FLAC. Lo que se publica es (a) la corrección de trazabilidad del banco de
pruebas, (b) la **reproducción íntegra** de sus 342 casos en un clon limpio y (c) la evidencia de esa
ejecución.

| Dato | Valor |
| --- | --- |
| Paquete publicado | `AT01_R6_ANDROID_C7_PREP_R6/` |
| Revisión validada | **R5** (`AT01_R6_ANDROID_C7_PREP_R5/`, commit `5410b6ab360d6954c03d2f7e9d8923f3d9d0ebf1`) |
| Base documental de la revisión validada | commit `c780273bf99aeb89e6cc68fc3538f2d6471a004e` (R4) |
| Commit base de R6 | `5410b6ab360d6954c03d2f7e9d8923f3d9d0ebf1` (R5; tip de la rama en el momento de la ejecución) |
| Commit de publicación R6 (este paquete) | `f5fb1a5f82faa56c0a633d872ee2ec09885d7819`, rama histórica `arena/745dadaf-sdv-sdi-sgm` (19 ficheros, sin `03_sha256sum_c.txt`) |
| Publicación R6.1 | `d8f9e89b3b40501e6ba672fd3b4dceb282fdaabb`, rama `arena/d1cde440-sdv-sdi-sgm`, hijo directo de `f5fb1a5f` (21 ficheros, con `03`) |
| Publicación R6.2 | `8ad2427965ce57d4e7211e3c1d802eb5e58957ec`, hijo directo de `d8f9e89b` en `arena/d1cde440-sdv-sdi-sgm`; 22 ficheros |
| Publicación R6.2a | commit hijo directo de `8ad2427` en `arena/d1cde440-sdv-sdi-sgm` (hash: `git log -1` en la rama; ver `INFORME_CORRECCION_R6_2A.md`); 23 ficheros |
| Candidata congelada | `1.5.2-at01r6`, SHA-256 `cef96275…709f` (no modificada) |
| Entorno de la ejecución | Linux, Python 3.11.2, plataforma `linux`, uid 1001 |
| Casos ejecutados | **342** (todos) |
| En el valor esperado | **342** de 342 |
| Discrepancias | **0** |
| `pass_indebidos` | **0** |
| Sintaxis | **14 bloques bash, 10 cuerpos python, 0 fallos** |
| `revision` declarada en el JSON | **`R5`** |
| `base_documental` declarada en el JSON | **`c780273bf99aeb89e6cc68fc3538f2d6471a004e`** |
| `android_compartido` | **NOT_EXECUTED** |

---

## 1. Corrección de trazabilidad

El banco de R5 se identificaba como R4 en su interfaz y en su resultado, y usaba prefijos temporales de
R3. R6 corrige esa identificación sin tocar ningún resultado.

| # | Antes (R5, publicado) | Después (R6) | Comprobación |
| --- | --- | --- | --- |
| 1 | `argparse`: «Banco de pruebas reproducible C7 (R4)» | «…C7 (paquete R5, ejecutor R6)» | `python3 PRUEBAS_REPRODUCIBLES_C7.py --help` |
| 2 | JSON: `"revision": "R4"` | `"revision": "R5"` | `EVIDENCIA_REPRODUCCION/04_verificacion_json.txt` §1 |
| 3 | JSON: `"base_documental": "c780273…"` | **sin cambios**: `"c780273…"` (la base documental de R5 es R4) | idem |
| 4 | Directorios temporales `c7r3-…` / `c7r3bash-…` | `c7r5-…` / `c7r5bash-…` | `EVIDENCIA_REPRODUCCION/05_comparacion_json_R5_R6.txt` |
| 5 | `RESULTADOS_PRUEBAS_C7.json` de una ejecución anterior | **regenerado** por el ejecutor corregido (no editado a mano) | `EVIDENCIA_REPRODUCCION/02_salida_banco_completo.txt` |

**Revisión ≠ base documental.** El ejecutor es de R6, el paquete validado es R5 y la base documental de
ese paquete es R4 (`c780273`). El JSON declara `revision: "R5"` y `base_documental: "c780273…"`, que son
datos distintos; así queda documentado dentro del propio código.

Los documentos auditados (protocolo, comandos, matriz, plantilla, fixtures e informe estático) son
**byte a byte** los de R5: sus SHA-256 coinciden con el manifiesto de R5, de modo que la reproducción se
hizo sobre el texto exactamente publicado.

---

## 2. Qué es reproducido, qué es estático, qué es heredado y qué no se ejecutó

| Elemento | Naturaleza | Dónde está la evidencia |
| --- | --- | --- |
| 342 casos del banco (B8 + B9, con rc) | **reproducido** por el agente en clon limpio | `02_salida_banco_completo.txt`, `RESULTADOS_PRUEBAS_C7.json`, §4–§5 |
| Corrección de trazabilidad | **verificado** (ejecución del CLI y del JSON) | `04_verificacion_json.txt`, §1 |
| Comparación con la ejecución de R5 | **reproducido** (misma ejecución, dos versiones del ejecutor) | `05_comparacion_json_R5_R6.txt`, §6 |
| Sintaxis bash/Python, JSON válidos, manifiesto | **estático** (no ejecuta C7) | `--sintaxis`, `sha256sum -c`, `EVIDENCIA_REPRODUCCION/03_sha256sum_c.txt` |
| Contratos de cierres, fases y checks 7/16, fixtures, 97 precondiciones, 33 abortos | **heredado de R5** (no se modifica ni se revalida aquí) | `INFORME_VALIDACION_ESTATICA_C7.md` de R5, conservado sin cambios |
| C7 en Android/Termux, sonda R6, B1/B2 en dispositivo, audio real, `/storage/emulated/0` | **NO EJECUTADO** | §7 |

Ningún caso de este informe se presenta como ejecutado si sólo fue inspeccionado.

---

## 3. Reproducción: procedencia, procedimientos y entorno

**Procedencia histórica de la ejecución R6** (2026-12-02T01:11Z; VERIFICADO en R6.2 por marcas de tiempo y por
las evidencias del paquete): se ejecutó en un clon de la rama `arena/745dadaf-sdv-sdi-sgm` **cuando su tip era
`5410b6ab`** (R5, publicado a las 00:48Z; R6 se publicó a las 01:13Z, dos minutos después de la ejecución). En ese
commit `AT01_R6_ANDROID_C7_PREP_R6/` no existía: el paquete se montó en el directorio de trabajo del clon
(`/tmp/repro_r6/AT01_R6_ANDROID_C7_PREP_R6`; `01_entorno.txt`: `commit_base 5410b6ab`, `cwd`) con los documentos
de R5 copiados sin cambios —sus SHA-256 coinciden con el manifiesto de R5, §1— y el ejecutor corregido. Por eso
`01_entorno.txt` y `02_salida_banco_completo.txt` registran `5410b6ab` como commit base: es un dato histórico
correcto. El registro literal de aquellos comandos está en `EVIDENCIA_REPRODUCCION/00_comandos.sh` §0 (comentado)
y **no es reproducible tal cual**, porque hoy la misma rama devuelve `f5fb1a5f` (R6 publicado). Entorno de la
ejecución original en `01_entorno.txt` (Linux 6.1.158+ x86_64, Python 3.11.2, bash 5.2.15, GNU coreutils 9.1,
uid 1001).

**Procedimiento A — reproducción histórica desde el commit R6 publicado** (`f5fb1a5f82faa56c0a633d872ee2ec09885d7819`,
rama `arena/745dadaf-sdv-sdi-sgm`, 19 ficheros, **sin** `03_sha256sum_c.txt`). Ese commit contiene el ejecutor
corregido, los documentos idénticos a R5 y los resultados regenerados; comandos exactos en `00_comandos.sh` §A:

```sh
git clone --depth 1 --branch arena/745dadaf-sdv-sdi-sgm https://github.com/arielwilliam1986-source/SDV-SDI_SGM SDV-SDI_SGM_R6
git -C SDV-SDI_SGM_R6 checkout --detach f5fb1a5f82faa56c0a633d872ee2ec09885d7819   # HEAD: f5fb1a5f, no 5410b6ab
cd SDV-SDI_SGM_R6/AT01_R6_ANDROID_C7_PREP_R6
sha256sum -c SHA256SUMS.txt                                  # manifiesto R6: 18/18 OK
python3 PRUEBAS_REPRODUCIBLES_C7.py --sintaxis
python3 PRUEBAS_REPRODUCIBLES_C7.py --json /tmp/r6.json      # fuera del paquete: generado_utc cambiaría
```

**Procedimiento B — verificación documental** (R6.1 `d8f9e89b3b40501e6ba672fd3b4dceb282fdaabb`; R6.2
`8ad2427965ce57d4e7211e3c1d802eb5e58957ec`; R6.2a: hijo directo de `8ad2427` en `arena/d1cde440-sdv-sdi-sgm`;
23 ficheros en R6.2a, con `03_sha256sum_c.txt`): `00_comandos.sh` §B e `INFORME_CORRECCION_R6_2A.md` (§5 de
`INFORME_TRAZABILIDAD_R6_2.md`, corregido en R6.2a). El clon se hace con **`--depth 3`** para que resuelvan
`HEAD^` (= R6.2) y `HEAD~2` (= R6.1); con `--depth 1`, `git rev-parse HEAD^` falla en un clon superficial.
La rama histórica `arena/745dadaf-sdv-sdi-sgm` **no contiene** las correcciones R6.1/R6.2/R6.2a ni la evidencia
`03_sha256sum_c.txt`: el procedimiento B parte del commit R6.2a.

Salida del banco completo (extracto literal de `02_salida_banco_completo.txt`, 355 líneas):

```
Total: 342 | en el valor esperado: 342 | fuera: 0
PASS indebidos: 0
Sintaxis: OK
rc=0
```

Código de salida del banco: **0** (0 = todos los casos en el valor esperado, sin PASS indebidos y sin
fallos de sintaxis).

**Verificación del manifiesto.** Tres estados publicados, tres manifiestos (detalle y evidencia en
`INFORME_CORRECCION_DOCUMENTAL_R6_1.md` e `INFORME_TRAZABILIDAD_R6_2.md`):

- **R6 (`f5fb1a5f`)**: 18 entradas = los 19 ficheros del paquete salvo el propio `SHA256SUMS.txt`; verifica
  **18/18 `OK`**, rc 0 (VERIFICADO en R6.1 y de nuevo en R6.2, en ambos casos sobre un clon fresco de la rama
  histórica; R6 no publicó la salida).
- **R6.1 (`d8f9e89b`)**: 18 entradas (13 ficheros de contenido + 5 de evidencia de la reproducción `00`, `01`,
  `02`, `04`, `05`) y 3 excluidos (el manifiesto, `03_sha256sum_c.txt` e `INFORME_CORRECCION_DOCUMENTAL_R6_1.md`);
  21 = 18 + 3; verifica 18/18, salida publicada en `03_sha256sum_c.txt` (versión R6.1 en `d8f9e89b`).
- **R6.2 (`8ad2427`)**: 19 entradas (las 18 anteriores + `INFORME_CORRECCION_DOCUMENTAL_R6_1.md`, que pasa a ser un
  documento histórico congelado) y 3 excluidos (el manifiesto, `03_sha256sum_c.txt` e
  `INFORME_TRAZABILIDAD_R6_2.md`, que registra el resultado de la verificación); 22 = 19 + 3; verifica
  **19/19 `OK`**, rc 0, salida real en `03_sha256sum_c.txt` (versión R6.2 en `8ad2427`).
- **R6.2a (HEAD)**: 20 entradas (las 19 anteriores + `INFORME_CORRECCION_R6_2A.md`) y los mismos 3 excluidos
  (el manifiesto, `03_sha256sum_c.txt` e `INFORME_TRAZABILIDAD_R6_2.md`); 23 = 20 + 3; verifica
  **20/20 `OK`**, rc 0, salida real en `EVIDENCIA_REPRODUCCION/03_sha256sum_c.txt`.

En todos los estados la comprobación debe ejecutarse **antes** de regenerar `RESULTADOS_PRUEBAS_C7.json`, porque
el ejecutor actualiza `generado_utc` y el fichero dejaría de coincidir con el manifiesto.

---

## 4. Resultados de la reproducción

| Métrica | Valor |
| --- | --- |
| Casos ejecutados | **342** |
| En el valor esperado | **342** |
| Fuera del valor esperado | **0** |
| PASS indebidos | **0** |
| Casos que terminan en `PASS` | **28** (el positivo combinado, los dos de valor conforme de los checks 7 y 16 y los 25 de valor admitido del check 14) |
| Casos heredados de R4 | **72** |
| Casos de check 14 añadidos en R5 | **270** (82 de cierres, 188 de fases) |
| Casos negativos (B8 `FAIL` esperado) | **56** |
| Abortos observados | `A-C7-17` en `B9_06_estado_c7_preexistente` (código 17) |

Composición por grupo: B9 6, D1 12, D2 10, D3 11, check14 270, check16 10, check7 10, heredado 7, json 3, positivo 3.

**Positivos y negativos.** `P01_positivo_combinado` da `OK`/`PASS` con rc 0/0; `P02` y `P03` (una
alternativa ausente) dan `UNKNOWN`/`UNKNOWN` con rc 4/4. Los 56 casos con `FAIL` esperado en B8
lo dan también en B9, y los casos de JSON ausente/corrupto/incompleto y los de contadores de B9
demuestran que un dato ausente o nulo no produce `PASS`.

**Único cambio de expectativa respecto a R4:** `H02_b1_sin_rt_trunc`, de `FAIL` a `UNKNOWN` (clave
obligatoria ausente = dato ausente), heredado de R5. Observado en esta reproducción:
`b8=UNKNOWN rc=4`, `b9=UNKNOWN rc=4`.

---

## 5. Matriz por caso

### 5.1 Los 72 casos heredados (tabla completa, con esperado, observado y código de salida)

| Caso | Grupo | Esp. B8 | Obs. B8 | Esp. B9 | Obs. B9 | rc B8 | rc B9 | Resultado |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `P01_positivo_combinado` | positivo | OK | **OK** | PASS | **PASS** | 0 | 0 | OK |
| `P02_positivo_solo_b1` | positivo | UNKNOWN | **UNKNOWN** | UNKNOWN | **UNKNOWN** | 4 | 4 | OK |
| `P03_positivo_solo_b2` | positivo | UNKNOWN | **UNKNOWN** | UNKNOWN | **UNKNOWN** | 4 | 4 | OK |
| `D1_01_evidencia_b5_ausente` | D1 | UNKNOWN | **UNKNOWN** | UNKNOWN | **UNKNOWN** | 4 | 4 | OK |
| `D1_02_ruta_vacia` | D1 | UNKNOWN | **UNKNOWN** | UNKNOWN | **UNKNOWN** | 4 | 4 | OK |
| `D1_03_ruta_nula` | D1 | UNKNOWN | **UNKNOWN** | UNKNOWN | **UNKNOWN** | 4 | 4 | OK |
| `D1_04_ruta_inexistente` | D1 | FAIL | **FAIL** | FAIL | **FAIL** | 1 | 1 | OK |
| `D1_05_ruta_no_directorio` | D1 | FAIL | **FAIL** | FAIL | **FAIL** | 1 | 1 | OK |
| `D1_06_ruta_enlace` | D1 | FAIL | **FAIL** | FAIL | **FAIL** | 1 | 1 | OK |
| `D1_07_identidad_b5_discrepante` | D1 | FAIL | **FAIL** | FAIL | **FAIL** | 1 | 1 | OK |
| `D1_08_estado_b5_fail` | D1 | FAIL | **FAIL** | FAIL | **FAIL** | 1 | 1 | OK |
| `D1_09_b5_otra_sesion` | D1 | UNKNOWN | **UNKNOWN** | UNKNOWN | **UNKNOWN** | 4 | 4 | OK |
| `D1_10_b5_sin_identidad` | D1 | UNKNOWN | **UNKNOWN** | UNKNOWN | **UNKNOWN** | 4 | 4 | OK |
| `D1_11_b5_clave_repetida` | D1 | UNKNOWN | **UNKNOWN** | UNKNOWN | **UNKNOWN** | 4 | 4 | OK |
| `D1_12_destino_no_enumerable` | D1 | UNKNOWN | **UNKNOWN** | UNKNOWN | **UNKNOWN** | 4 | 4 | OK |
| `D2_01_run_dir_ausente` | D2 | UNKNOWN | **UNKNOWN** | UNKNOWN | **UNKNOWN** | 4 | 4 | OK |
| `D2_02_run_dir_no_absoluto` | D2 | UNKNOWN | **UNKNOWN** | UNKNOWN | **UNKNOWN** | 4 | 4 | OK |
| `D2_03_run_dir_fuera` | D2 | FAIL | **FAIL** | FAIL | **FAIL** | 1 | 1 | OK |
| `D2_04_run_dir_anidado` | D2 | FAIL | **FAIL** | FAIL | **FAIL** | 1 | 1 | OK |
| `D2_05_run_dir_otro_nombre` | D2 | FAIL | **FAIL** | FAIL | **FAIL** | 1 | 1 | OK |
| `D2_06_identidad_run_dir_discrepante` | D2 | FAIL | **FAIL** | FAIL | **FAIL** | 1 | 1 | OK |
| `D2_07_artefacto_fuera_de_run_dir` | D2 | FAIL | **FAIL** | FAIL | **FAIL** | 1 | 1 | OK |
| `D2_08_artefacto_extra` | D2 | FAIL | **FAIL** | FAIL | **FAIL** | 1 | 1 | OK |
| `D2_09_fichero_extra_en_disco` | D2 | FAIL | **FAIL** | FAIL | **FAIL** | 1 | 1 | OK |
| `D2_10_run_dir_inexistente` | D2 | FAIL | **FAIL** | FAIL | **FAIL** | 1 | 1 | OK |
| `D3_01_h3_status_ausente` | D3 | UNKNOWN | **UNKNOWN** | UNKNOWN | **UNKNOWN** | 4 | 4 | OK |
| `D3_02_h3_status_contradictorio` | D3 | FAIL | **FAIL** | FAIL | **FAIL** | 1 | 1 | OK |
| `D3_03_h3_limits_vacio` | D3 | FAIL | **FAIL** | FAIL | **FAIL** | 1 | 1 | OK |
| `D3_04_h3_limits_ausente` | D3 | UNKNOWN | **UNKNOWN** | UNKNOWN | **UNKNOWN** | 4 | 4 | OK |
| `D3_05_h3_tipo_incorrecto` | D3 | UNKNOWN | **UNKNOWN** | UNKNOWN | **UNKNOWN** | 4 | 4 | OK |
| `D3_06_h3_reason_no_nulo` | D3 | FAIL | **FAIL** | FAIL | **FAIL** | 1 | 1 | OK |
| `D3_07_check8_status_ausente` | D3 | UNKNOWN | **UNKNOWN** | UNKNOWN | **UNKNOWN** | 4 | 4 | OK |
| `D3_08_check8_status_contradictorio` | D3 | FAIL | **FAIL** | FAIL | **FAIL** | 1 | 1 | OK |
| `D3_09_check8_container_no_textual` | D3 | UNKNOWN | **UNKNOWN** | UNKNOWN | **UNKNOWN** | 4 | 4 | OK |
| `D3_10_check8_by_format_ausente` | D3 | UNKNOWN | **UNKNOWN** | UNKNOWN | **UNKNOWN** | 4 | 4 | OK |
| `D3_11_check8_b2_nulo` | D3 | UNKNOWN | **UNKNOWN** | UNKNOWN | **UNKNOWN** | 4 | 4 | OK |
| `CH7_01_ausente` | check7 | UNKNOWN | **UNKNOWN** | UNKNOWN | **UNKNOWN** | 4 | 4 | OK |
| `CH7_02_nulo` | check7 | OK | **OK** | PASS | **PASS** | 0 | 0 | OK |
| `CH7_03_cadena_vacia` | check7 | UNKNOWN | **UNKNOWN** | UNKNOWN | **UNKNOWN** | 4 | 4 | OK |
| `CH7_04_cadena_espacios` | check7 | UNKNOWN | **UNKNOWN** | UNKNOWN | **UNKNOWN** | 4 | 4 | OK |
| `CH7_05_entero` | check7 | UNKNOWN | **UNKNOWN** | UNKNOWN | **UNKNOWN** | 4 | 4 | OK |
| `CH7_06_booleano` | check7 | UNKNOWN | **UNKNOWN** | UNKNOWN | **UNKNOWN** | 4 | 4 | OK |
| `CH7_07_lista` | check7 | UNKNOWN | **UNKNOWN** | UNKNOWN | **UNKNOWN** | 4 | 4 | OK |
| `CH7_08_objeto` | check7 | UNKNOWN | **UNKNOWN** | UNKNOWN | **UNKNOWN** | 4 | 4 | OK |
| `CH7_09_texto_contradictorio` | check7 | FAIL | **FAIL** | FAIL | **FAIL** | 1 | 1 | OK |
| `CH7_10_texto_alternativo` | check7 | FAIL | **FAIL** | FAIL | **FAIL** | 1 | 1 | OK |
| `CH16_01_ausente` | check16 | UNKNOWN | **UNKNOWN** | UNKNOWN | **UNKNOWN** | 4 | 4 | OK |
| `CH16_02_nulo` | check16 | OK | **OK** | PASS | **PASS** | 0 | 0 | OK |
| `CH16_03_cadena_vacia` | check16 | UNKNOWN | **UNKNOWN** | UNKNOWN | **UNKNOWN** | 4 | 4 | OK |
| `CH16_04_cadena_espacios` | check16 | UNKNOWN | **UNKNOWN** | UNKNOWN | **UNKNOWN** | 4 | 4 | OK |
| `CH16_05_entero` | check16 | UNKNOWN | **UNKNOWN** | UNKNOWN | **UNKNOWN** | 4 | 4 | OK |
| `CH16_06_booleano` | check16 | UNKNOWN | **UNKNOWN** | UNKNOWN | **UNKNOWN** | 4 | 4 | OK |
| `CH16_07_lista` | check16 | UNKNOWN | **UNKNOWN** | UNKNOWN | **UNKNOWN** | 4 | 4 | OK |
| `CH16_08_objeto` | check16 | UNKNOWN | **UNKNOWN** | UNKNOWN | **UNKNOWN** | 4 | 4 | OK |
| `CH16_09_texto_contradictorio` | check16 | FAIL | **FAIL** | FAIL | **FAIL** | 1 | 1 | OK |
| `CH16_10_texto_alternativa` | check16 | FAIL | **FAIL** | FAIL | **FAIL** | 1 | 1 | OK |
| `H01_b2_con_cierres_b1` | heredado | FAIL | **FAIL** | FAIL | **FAIL** | 1 | 1 | OK |
| `H02_b1_sin_rt_trunc` | heredado | UNKNOWN | **UNKNOWN** | UNKNOWN | **UNKNOWN** | 4 | 4 | OK |
| `H03_reader_no_cero` | heredado | FAIL | **FAIL** | FAIL | **FAIL** | 1 | 1 | OK |
| `H04_teardown_con_errores` | heredado | FAIL | **FAIL** | FAIL | **FAIL** | 1 | 1 | OK |
| `H05_b1_recomposicion_false` | heredado | FAIL | **FAIL** | FAIL | **FAIL** | 1 | 1 | OK |
| `H06_b2_truncacion_ok` | heredado | FAIL | **FAIL** | FAIL | **FAIL** | 1 | 1 | OK |
| `H07_ganador_declarado` | heredado | FAIL | **FAIL** | FAIL | **FAIL** | 1 | 1 | OK |
| `J01_json_ausente` | json | UNKNOWN | **UNKNOWN** | UNKNOWN | **UNKNOWN** | 4 | 4 | OK |
| `J02_json_corrupto` | json | UNKNOWN | **UNKNOWN** | UNKNOWN | **UNKNOWN** | 4 | 4 | OK |
| `J03_json_incompleto` | json | UNKNOWN | **UNKNOWN** | UNKNOWN | **UNKNOWN** | 4 | 4 | OK |
| `B9_01_checks_fail_ausente` | B9 | OK | **OK** | UNKNOWN | **UNKNOWN** | 0 | 4 | OK |
| `B9_02_checks_fail_nulo` | B9 | OK | **OK** | UNKNOWN | **UNKNOWN** | 0 | 4 | OK |
| `B9_03_checks_fail_tres` | B9 | OK | **OK** | FAIL | **FAIL** | 0 | 1 | OK |
| `B9_04_checks_ok_quince` | B9 | OK | **OK** | UNKNOWN | **UNKNOWN** | 0 | 4 | OK |
| `B9_05_evidencia_ausente` | B9 | OK | **OK** | UNKNOWN | **UNKNOWN** | 0 | 4 | OK |
| `B9_06_estado_c7_preexistente` | B9 | OK | **OK** | ABORTO_17 | **ABORTO_17** | 0 | 17 | OK |

### 5.2 Los 270 casos de check 14

Cada celda es **observado / rc B8** (`OK/0` conforme, `F/1` contradicción, `U/4` desconocido); el
identificador de cada celda es `CE14_<alt>_<campo>_<columna>` o `FA14_<alt>_<fase>_<columna>`. Las 342
filas completas, con esperado, observado y rc, están en `RESULTADOS_PRUEBAS_C7.json`.

Cierres:

| Campo | admitido | contr. | NOT_ENT | CLOSED_CONF | null | «» | «  » | int | bool | lista | obj | ausente |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `B1.r1` | OK/0 | F/1 | — | — | U/4 | U/4 | U/4 | U/4 | U/4 | U/4 | U/4 | U/4 |
| `B1.r2` | OK/0 | F/1 | — | — | U/4 | U/4 | U/4 | U/4 | U/4 | U/4 | U/4 | U/4 |
| `B1.rt_trunc` | OK/0 | F/1 | — | — | U/4 | U/4 | U/4 | U/4 | U/4 | U/4 | U/4 | U/4 |
| `B1.anchor` | — | F/1 | F/1 | OK/0 | U/4 | U/4 | U/4 | U/4 | U/4 | U/4 | U/4 | U/4 |
| `B2.q1` | OK/0 | F/1 | — | — | U/4 | U/4 | U/4 | U/4 | U/4 | U/4 | U/4 | U/4 |
| `B2.q2` | OK/0 | F/1 | — | — | U/4 | U/4 | U/4 | U/4 | U/4 | U/4 | U/4 | U/4 |
| `B2.anchor` | — | F/1 | F/1 | OK/0 | U/4 | U/4 | U/4 | U/4 | U/4 | U/4 | U/4 | U/4 |

Fases:

| Campo | esperado | contr. | null | «» | «  » | int | bool | lista | obj | ausente |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `B1.reference_preparation` | OK/0 | F/1 | U/4 | U/4 | U/4 | U/4 | U/4 | U/4 | U/4 | U/4 |
| `B1.open` | OK/0 | F/1 | U/4 | U/4 | U/4 | U/4 | U/4 | U/4 | U/4 | U/4 |
| `B1.seek` | OK/0 | F/1 | U/4 | U/4 | U/4 | U/4 | U/4 | U/4 | U/4 | U/4 |
| `B1.read` | OK/0 | F/1 | U/4 | U/4 | U/4 | U/4 | U/4 | U/4 | U/4 | U/4 |
| `B1.eof_handling` | OK/0 | F/1 | U/4 | U/4 | U/4 | U/4 | U/4 | U/4 | U/4 | U/4 |
| `B1.truncation_detection` | OK/0 | F/1 | U/4 | U/4 | U/4 | U/4 | U/4 | U/4 | U/4 | U/4 |
| `B1.integrity` | OK/0 | F/1 | U/4 | U/4 | U/4 | U/4 | U/4 | U/4 | U/4 | U/4 |
| `B1.final_verification` | OK/0 | F/1 | U/4 | U/4 | U/4 | U/4 | U/4 | U/4 | U/4 | U/4 |
| `B1.close` | OK/0 | F/1 | U/4 | U/4 | U/4 | U/4 | U/4 | U/4 | U/4 | U/4 |
| `B2.reference_preparation` | OK/0 | F/1 | U/4 | U/4 | U/4 | U/4 | U/4 | U/4 | U/4 | U/4 |
| `B2.open` | OK/0 | F/1 | U/4 | U/4 | U/4 | U/4 | U/4 | U/4 | U/4 | U/4 |
| `B2.seek` | OK/0 | F/1 | U/4 | U/4 | U/4 | U/4 | U/4 | U/4 | U/4 | U/4 |
| `B2.read` | OK/0 | F/1 | U/4 | U/4 | U/4 | U/4 | U/4 | U/4 | U/4 | U/4 |
| `B2.eof_handling` | OK/0 | F/1 | U/4 | U/4 | U/4 | U/4 | U/4 | U/4 | U/4 | U/4 |
| `B2.truncation_detection` | OK/0 | F/1 | U/4 | U/4 | U/4 | U/4 | U/4 | U/4 | U/4 | U/4 |
| `B2.integrity` | OK/0 | F/1 | U/4 | U/4 | U/4 | U/4 | U/4 | U/4 | U/4 | U/4 |
| `B2.final_verification` | OK/0 | F/1 | U/4 | U/4 | U/4 | U/4 | U/4 | U/4 | U/4 | U/4 |
| `B2.close` | OK/0 | F/1 | U/4 | U/4 | U/4 | U/4 | U/4 | U/4 | U/4 | U/4 |

Contenedores y claves ajenas: `B1/B2.close_states` y `B1/B2.phases` ausentes, `null`, lista u objeto ⇒
`U/4`; claves ajenas (`CE14_B1_extra_q1`, `CE14_B2_extra_r1`, `H01_b2_con_cierres_b1`) ⇒ `F/1`.

---

## 6. Comparación con la ejecución publicada en R5

Mismos casos, mismo documento, ejecutor corregido (`EVIDENCIA_REPRODUCCION/05_comparacion_json_R5_R6.txt`):

| Comprobación | Resultado |
| --- | --- |
| Ids de caso | idénticos (342/342) |
| `esperado_b8`/`esperado_b9` | idénticos en 342/342 |
| `observado_b8` / `observado_b9` | idénticos en 342/342 |
| `rc_b8` / `rc_b9` | idénticos en 342/342 |
| `resultado` por caso | idéntico en 342/342 |
| `resumen`, `sintaxis`, `fixtures`, `comandos` | idénticos |
| `revision` | R4 → **R5** (corrección buscada) |
| `paquete`, `generado_utc` | actualizados |
| Textos de detalle | 5 de 342 en `detalle_b8` y 1 en `detalle_b9`: sólo citan rutas temporales (`/tmp/c7r3-…` → `/tmp/c7r5-…`) o el número de inodo del directorio temporal |

Es decir: la corrección **no cambia ninguna clasificación**; sólo arregla la identificación.

---

## 7. No ejecutado / `UNKNOWN`

| Elemento | Estado | Motivo |
| --- | --- | --- |
| C7 (B1–B9) en Android/Termux | `NOT_RUN` | prohibido en esta misión |
| Sonda R6 (`--ejecutar-sonda-fase0`) | `NOT_RUN` | prohibido |
| B1/B2 en dispositivo, audio real, WAV/FLAC | `NOT_RUN` | prohibido; los fixtures son bytes fijos |
| `/storage/emulated/0` | `NOT_RUN` | sin acceso y sin dispositivo |
| Comportamiento de `O_NOFOLLOW`, `scandir`, `fstat`, `O_PATH` en Android 16 | `UNKNOWN` | no verificable fuera del dispositivo |
| Exclusividad del destino compartido | `UNKNOWN` | `NO_DEMOSTRADA` por diseño (B5) |
| Validez de los metadatos de audio reales | `UNKNOWN` | no hay audio real |
| Auditoría independiente de Cris y autorización expresa | `PENDIENTE` | condición de cierre |

**Limitación de la reproducción:** se ejecutó sobre sistema de ficheros Linux, no sobre el almacenamiento
compartido de Android. Reproduce la lógica de auditoría y clasificación (B8/B9), no el comportamiento del
dispositivo.

---

## 8. Conclusión

1. La corrección de trazabilidad está publicada: el banco se identifica como **R5** (paquete validado) y
   conserva `base_documental = c780273…` (R4).
2. El banco completo de **342 casos** fue **ejecutado** en clon limpio: **342/342**
   en el valor esperado, **0** discrepancias, **0** PASS indebidos, rc 0.
3. Los resultados regenerados son coherentes con la revisión declarada y no se han editado a mano.
4. El manifiesto SHA-256 del estado R6 publicado (`f5fb1a5f`) cubre 18 ficheros (todo el paquete salvo él mismo) y
   verifica **18/18 OK**; el de R6.2 (`8ad2427`) cubre 19 y verifica 19/19; el del estado actual (R6.2a) cubre
   20 ficheros —todo el paquete salvo el propio manifiesto, `03_sha256sum_c.txt` e
   `INFORME_TRAZABILIDAD_R6_2.md`— y verifica **20/20 OK** (salida real:
   `EVIDENCIA_REPRODUCCION/03_sha256sum_c.txt`; §3).
5. SHA-256 del documento auditado (`COMANDOS_TERMUX_C7_PROPUESTOS.md`): `124dab0b3f27195ab2f0c693e2f0e3f2269533ccf965c2bd61b1dfabeaf8911c` (idéntico al de R5).

**C7 sigue `NOT_EXECUTED`.** Este informe no acredita ninguna ejecución en Android, no declara ganador
entre B1 y B2, no cierra PC-02 y no sustituye la auditoría de Cris.
