# Informe de validación estática — PC-02 R6 / C7 — R5

**Estado: preparación documental. C7 NO se ha ejecutado.** Este informe no contiene resultados de
ejecución en Android: no hay JSON de la sonda, ni WAV ni FLAC de audio, ni acceso a
`/storage/emulated/0`. Lo que se publica es (a) la comprobación estática de los documentos, (b) el
diagnóstico de los defectos de clasificación por tipo del **check 14** y (c) el resultado del **banco de
pruebas reproducible** con fixtures sintéticos, ejecutado en Linux.

| Dato | Valor |
| --- | --- |
| Objeto validado | los ficheros de `AT01_R6_ANDROID_C7_PREP_R5/` |
| Base documental | commit `c780273bf99aeb89e6cc68fc3538f2d6471a004e` (R4) |
| Revisión anterior | `AT01_R6_ANDROID_C7_PREP_R4/` (commit `c780273`) |
| Fuente de los contratos | `AT01_R6/candidata/sonda_pc02_soundfile_io_at01r6.py` `1.5.2-at01r6` (`cef96275…709f`) y las tablas `CIERRES_OK`, `CONTRATO`, `FASES_B1`/`FASES_B2` de R4 |
| Alcance de la corrección | **sólo** check 14: `validar_cierres()` y `validar_fases()` |
| Entorno del banco | Linux, Python 3.11.2, plataforma `linux`, uid 1001 |
| Casos ejecutados | **342**, todos en el valor esperado, 0 fuera |
| PASS indebidos | **0** |
| Sintaxis | **14 bloques bash, 10 cuerpos python, 0 fallos** |
| `android_compartido` | **NOT_EXECUTED** |

---

## 1. Comprobaciones estáticas

| # | Comprobación | Cómo se hizo | Resultado |
| --- | --- | --- | --- |
| 1 | Sintaxis de **todos** los bloques de shell | `bash -n` sobre cada bloque ` ```bash ` | **14/14 sin error** |
| 2 | Compilación de **todos** los cuerpos Python | `compile()` sobre cada heredoc `<<'PY'` | **10/10 compilan** |
| 3 | Compilación del banco | `py_compile` | **OK** |
| 4 | JSON válidos | `json.load` de la plantilla, los tres fixtures y el resultado | **5/5 parsean** |
| 5 | Plantilla sin resultados anticipados | recorrido de todas las hojas | **0 valores `PASS`/`FAIL`/`OK`**; estado `PENDIENTE` |
| 6 | Los 16 nombres de comprobación coinciden con la plantilla | `check(`/`cmp_exacto(` frente a `auditoria.checks` | **16/16**, mismo id, nombre y orden |
| 7 | Una sola implementación de la regla de estado textual | `clasificar_estado_textual` | **1 definición, 2 usos** (cierres y fases) |
| 8 | Ni una comparación directa contra el conjunto en los dos validadores | lectura de `validar_cierres`/`validar_fases` | **0** apariciones de `not in CIERRES_OK`; toda la clasificación pasa por el helper |
| 9 | El ancla se valida una sola vez | lectura del bloque | **1** comprobación, con `admitidos={"CLOSED_CONFIRMED"}` |
| 10 | Los contratos no se han tocado | `diff` de `CIERRES_OK`, `CONTRATO`, `FASES_B1`, `FASES_B2` frente a R4 | **idénticos** |
| 11 | Cero órdenes destructivas | `rm -r/-f`, `mv /`, `truncate`, `dd if=`, `shred` | **0** |
| 12 | Recuentos coherentes entre documentos | comandos, matriz y protocolo | **97 precondiciones**, **33 abortos**, **16 comprobaciones**, **25 evidencias** (23 obligatorias) |
| 13 | Invocación única de la sonda | búsqueda de `--ejecutar-sonda-fase0` | **1**, en B7 |

---

## 2. Contratos aplicados (derivados, no inventados)

| Campo | Contrato | Valores admitidos | Fuente |
| --- | --- | --- | --- |
| cierre ordinario de B1 | `close_states.r1`, `.r2`, `.rt_trunc` | `CLOSED_CONFIRMED`, `NOT_ENTERED` | `CIERRES_OK` (R4) |
| cierre ordinario de B2 | `close_states.q1`, `.q2` | `CLOSED_CONFIRMED`, `NOT_ENTERED` | `CIERRES_OK` (R4) |
| ancla | `close_states.anchor` en B1 y B2 | sólo `CLOSED_CONFIRMED` | contrato R2/R3 |
| fases de B1 | 9 claves de `FASES_B1` | el valor esperado de cada una (`OK`, y `truncation_detection=OK`) | `FASES_B1` (R4) |
| fases de B2 | las mismas 9 claves | `OK` salvo `truncation_detection=VALIDATED_BY_ANCHOR_STAMP_WINDOW` | `FASES_B2` (R4) |

Clasificación común (`clasificar_estado_textual`), con seis ramas:

| Situación | Clasificación |
| --- | --- |
| clave ausente | `UNKNOWN` |
| `null` | `UNKNOWN` |
| cadena vacía o de sólo espacios | `UNKNOWN` |
| otro tipo (entero, booleano, lista, objeto, …) | `UNKNOWN` |
| texto admitido | conforme (contribuye a `PASS`) |
| texto no vacío fuera del contrato (incluido `NOT_ENTERED` en el ancla) | `FAIL` |

Además: contenedor `close_states`/`phases` ausente, `null` o de tipo incorrecto ⇒ `UNKNOWN`; **clave
ajena** al contrato de la alternativa (`rt_trunc` en B2, `r1` en B1, fase inexistente) ⇒ `FAIL`, porque
el informe afirma un cierre o una fase que esa alternativa no tiene.

---

## 3. Trazabilidad de los defectos

| Defecto | Corrección | Precondición | Check | Condición de aborto | Prueba | Evidencia |
| --- | --- | --- | --- | --- | --- | --- |
| **D1** `validar_cierres`: tipos incorrectos ⇒ `FAIL`; lista/objeto ⇒ `TypeError`; ancla comprobada dos veces | `clasificar_estado_textual`; ancla en una sola comprobación con `{CLOSED_CONFIRMED}` | `P-96` | `check=14` (`flujo_por_alternativa`) | ninguna nueva (se expresa en el check) | 82 casos `CE14_*` | §5.1, §5.3 y `RESULTADOS_PRUEBAS_C7.json` |
| **D2** `validar_fases`: tipos incorrectos ⇒ `FAIL` | mismo helper con `admitidos={esperado}` | `P-97` | `check=14` | ninguna nueva | 188 casos `FA14_*` | §5.2, §5.3 |
| **D3** clave obligatoria ausente y contenedor de tipo incorrecto tratados como contradicción | clave ausente ⇒ `UNKNOWN`; contenedor ausente/`null`/tipo incorrecto ⇒ `UNKNOWN`; clave ajena ⇒ `FAIL` | `P-96`, `P-97` | `check=14` | ninguna nueva | `*_ausente`, `*_close_states_*`, `*_phases_*`, `CE14_*_extra_*` | §5.1–§5.3 |

---

## 4. Demostración de que la corrección es observable

Los casos nuevos se ejecutaron también contra el **B8 de R4** (`c780273`), copiando el paquete a un
directorio temporal y sustituyendo sólo `COMANDOS_TERMUX_C7_PROPUESTOS.md` por el de R4.

| Conjunto | Con el B8 de R4 | Con el B8 de R5 |
| --- | --- | --- |
| `CE14` (cierres, 82) | **49 fuera** | **0 fuera** |
| `FA14` (fases, 188) | **128 fuera** | **0 fuera** |
| `H02_b1_sin_rt_trunc` | `FAIL` (esperado nuevo: `UNKNOWN`) | `UNKNOWN` |

Desglose de las 49 divergencias de cierres: `""` 7, `"   "` 7, entero 7, booleano 7, lista 7, objeto 7 y
7 claves obligatorias ausentes. **14 de ellas no eran `FAIL` sino una excepción**: `valor not in
CIERRES_OK` con una lista o un objeto lanza `TypeError: unhashable type`, de modo que B8 no llegaba a
clasificar (el banco lo registró como observación vacía). En fases, las 128 divergencias se reparten en
`""` 18, `"   "` 18, entero 18, booleano 18, lista 18, objeto 18, 18 claves ausentes y 2 contenedores con
valores anidados no textuales.

Es decir: no se cambia ninguna expectativa de valor *contrario*; lo que cambia es que un tipo incorrecto
deja de contarse como contradicción y que el validador deja de romperse.

---

## 5. Banco de pruebas

Ejecutado con `python3 PRUEBAS_REPRODUCIBLES_C7.py --json RESULTADOS_PRUEBAS_C7.json`. B8 y B9 se
**extraen del documento publicado**. SHA-256 del documento auditado: `124dab0b3f27195ab2f0c693e2f0e3f2269533ccf965c2bd61b1dfabeaf8911c`.

**Composición (342 casos):** 72 heredados de R3/R4 (positivos, D1, D2, D3, checks 7 y 16,
JSON y B9) y 270 nuevos del check 14 (82 de cierres, 188 de fases).

**Fixtures** (idénticas a R4; SHA-256 en `FIXTURES_C7/HASHES.txt` y en el JSON):

| Fixture | SHA-256 |
| --- | --- |
| `FIXTURES_C7/positivo_b1.json` | `819d222956d9032dcef2c2b61809609b7a0ffdf8212507a8979425111d0a1323` |
| `FIXTURES_C7/positivo_b2.json` | `df171cd1adb1708460e12be447694128e68694cb16c669e778b4e9b2b289dff3` |
| `FIXTURES_C7/positivo_combinado.json` | `e91ae7daea575f14f83e32261afccdd429fbf4d71a66a9e86f44ded9376640d2` |

### 5.1 Matriz de cierres (`CE14`, 82 casos)

Cada celda es **observado / código de salida** de B8: `OK/0` conforme, `F/1` contradicción, `U/4`
desconocido. En todos los casos el resultado es el esperado. El identificador de cada celda es
`CE14_<alt>_<campo>_<columna>`; la fila `admitido` de un cierre ordinario usa `CLOSED_CONFIRMED` y la de
un ancla también, y la columna `NOT_ENT` (sólo aplica al ancla) es el caso `NOT_ENTERED`.

| Campo | admitido | contr. | NOT_ENT | CLOSED_CONF | null | «» | «  » | int | bool | lista | obj | ausente |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `B1.r1` | OK/0 | F/1 | — | — | U/4 | U/4 | U/4 | U/4 | U/4 | U/4 | U/4 | U/4 |
| `B1.r2` | OK/0 | F/1 | — | — | U/4 | U/4 | U/4 | U/4 | U/4 | U/4 | U/4 | U/4 |
| `B1.rt_trunc` | OK/0 | F/1 | — | — | U/4 | U/4 | U/4 | U/4 | U/4 | U/4 | U/4 | U/4 |
| `B1.anchor` | — | F/1 | F/1 | OK/0 | U/4 | U/4 | U/4 | U/4 | U/4 | U/4 | U/4 | U/4 |
| `B2.q1` | OK/0 | F/1 | — | — | U/4 | U/4 | U/4 | U/4 | U/4 | U/4 | U/4 | U/4 |
| `B2.q2` | OK/0 | F/1 | — | — | U/4 | U/4 | U/4 | U/4 | U/4 | U/4 | U/4 | U/4 |
| `B2.anchor` | — | F/1 | F/1 | OK/0 | U/4 | U/4 | U/4 | U/4 | U/4 | U/4 | U/4 | U/4 |

Contenedores y claves ajenas:

| Contenedor | ausente | null | lista | otro |
| --- | --- | --- | --- | --- |
| `B1.close_states` | U/4 | U/4 | U/4 | U/4 |
| `B2.close_states` | U/4 | U/4 | U/4 | U/4 |
| `B1.phases` | U/4 | U/4 | U/4 | U/4 |
| `B2.phases` | U/4 | U/4 | U/4 | U/4 |

| Clave ajena | Caso | Resultado |
| --- | --- | --- |
| B1 con `q1` (de B2) | `CE14_B1_extra_q1` | F/1 |
| B2 con `r1` (de B1) | `CE14_B2_extra_r1` | F/1 |
| B2 con el juego completo de B1 (heredado) | `H01_b2_con_cierres_b1` | F/1 |

### 5.2 Matriz de fases (`FA14`, 188 casos)

Misma notación. El identificador de cada celda es `FA14_<alt>_<fase>_<columna>`.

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

### 5.3 Resultado por caso de los 72 heredados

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

**Regresión.** Los 72 casos heredados se conservan con su mutación y su identificador. **Una**
expectativa cambia, de forma explícita y justificada: `H02_b1_sin_rt_trunc` pasa de `FAIL` a `UNKNOWN`
porque el contrato de esta misión clasifica una clave obligatoria ausente como dato ausente (`§3.1`).
No se elimina, no se renombra y no se debilita la mutación; el `FAIL` estructural se conserva en los tres
casos de clave ajena. Los controles de D1, D2, D3, checks 7 y 16, JSON y B9 siguen en el banco con sus
expectativas originales.

**PASS indebidos: 0.** El conjunto `PERMITEN_PASS` (28
casos) se calcula del propio banco y se audita con `verificar_permiten_pass()`: todo caso `CE14_*`/`FA14_*`
que espere `PASS` debe terminar en `_conforme`, `_esperado` o `_closed_confirmed`. La comprobación
devuelve **cero** sospechosos: ningún caso de ausencia, nulidad, cadena vacía o tipo incorrecto figura
como `PASS` esperado.

---

## 6. Defectos que la validación de R5 encontró en el propio borrador

| # | Defecto detectado | Cómo se detectó | Corrección |
| --- | --- | --- | --- |
| 1 | R4 lanzaba `TypeError` (no `FAIL`) al comparar una lista o un objeto con `CIERRES_OK`, porque `in` sobre un `set` exige *hashable* | los 14 casos `CE14_*_lista`/`_objeto` devolvían observación vacía al ejecutarse contra el B8 de R4 | el helper comprueba el tipo **antes** de cualquier comparación de conjunto; ningún caso nuevo lanza excepción |
| 2 | La primera versión del banco calculaba `PERMITEN_PASS` antes de definir `casos()` y fallaba con `NameError` | ejecución de importación del módulo | el conjunto se rellena después de construir la lista de casos |
| 3 | Quedó una función auxiliar (`valores_de_tipo`) que no se usaba y construía rutas de mutación incorrectas | revisión del bloque antes de ejecutar | eliminada; los 270 casos se generan con bucles explícitos sobre los contratos |

**Observación fuera de alcance, no corregida.** `cero_exacto()` (checks 10 y 14) mantiene la excepción
de tipo **documentada desde R3**: un valor presente que no sea número JSON (`"0.0"` en texto) es `FAIL`,
porque el contrato exige un número y el texto no se convierte a cero ni se degrada a «desconocido». No se
toca en R5 porque la misión corrige exclusivamente `validar_cierres()` y `validar_fases()`, y porque esa
excepción está adjudicada y documentada en protocolo y matriz.

---

## 7. Qué demuestra y qué **no** demuestra

**Demuestra**

- Que los documentos son sintácticamente válidos y coherentes entre sí
  (14/14 bloques bash,
  10/10 cuerpos Python, 5/5 JSON).
- Que el check 14 clasifica por tipo con seis ramas explícitas, sin comparar contra `None` ni contra el
  conjunto de estados antes de comprobar el tipo.
- Que los 342 casos están en el valor esperado, con su código de salida, y que los 178 casos
  que R4 clasificaba mal (o con excepción) cambian de resultado con la corrección.
- Que ningún caso incompleto produce `PASS` (**0 PASS indebidos**).

**No demuestra**

- Que C7 se haya ejecutado: **no se ha ejecutado**.
- Que la sonda R6 funcione en Android o Termux: no se ha invocado.
- Que el almacenamiento compartido de Android se comporte como se espera: sin dispositivo no hay
  evidencia; las pruebas de destino son sintéticas (sistema de ficheros de Linux).
- Que la auditoría de Cris esté hecha: **está pendiente**.

---

## 8. Registro `NOT_RUN` / `UNKNOWN`

| Elemento | Estado | Motivo |
| --- | --- | --- |
| Ejecución de C7 (B1–B9) en Android/Termux | `NOT_RUN` | prohibido en esta misión |
| Invocación de la sonda R6 (`--ejecutar-sonda-fase0`) | `NOT_RUN` | prohibido |
| B1/B2 en dispositivo, audio real, WAV/FLAC | `NOT_RUN` | prohibido; los fixtures son bytes fijos |
| `/storage/emulated/0` | `NOT_RUN` | sin acceso y sin dispositivo |
| Comportamiento de `O_NOFOLLOW`, `scandir`, `fstat` y `O_PATH` en Android 16 | `UNKNOWN` | no verificable fuera del dispositivo |
| Exclusividad del destino frente a terceros | `UNKNOWN` | `NO_DEMOSTRADA` por diseño (B5) |
| Validez de los metadatos de audio en dispositivo | `UNKNOWN` | no hay audio real |
| Auditoría independiente de Cris y autorización expresa | `PENDIENTE` | condición de cierre |

---

## 9. Reproducción

```bash
cd AT01_R6_ANDROID_C7_PREP_R5
sha256sum -c SHA256SUMS.txt
python3 PRUEBAS_REPRODUCIBLES_C7.py --sintaxis
python3 PRUEBAS_REPRODUCIBLES_C7.py --caso CE14       # 82 casos de cierres
python3 PRUEBAS_REPRODUCIBLES_C7.py --caso FA14       # 188 casos de fases
python3 PRUEBAS_REPRODUCIBLES_C7.py --json /tmp/r5.json
```

Códigos de salida del banco: `0` si los 342 casos están en el valor esperado y no hay PASS
indebidos ni fallos de sintaxis; `1` en caso contrario.

---

## 10. Conclusión

R5 corrige **sólo** los defectos de clasificación por tipo del check 14: `validar_cierres()` y
`validar_fases()` distinguen las seis situaciones de cada cierre y de cada fase, con los valores
esperados que ya fijaban `CIERRES_OK`, `CONTRATO`, `FASES_B1` y `FASES_B2`, sin inventar estados, sin
convertir `UNKNOWN` en `PASS` y sin relajar B8/B9. Los 342 casos del banco están en el valor
esperado (0 PASS indebidos) y el paquete conserva las 97 precondiciones, las 33
condiciones de aborto, las 16 comprobaciones y las 25 evidencias.

**C7 sigue `NOT_EXECUTED`.** Este informe no acredita ninguna ejecución en Android, no declara ganador
entre B1 y B2, no cierra PC-02 y no sustituye la auditoría de Cris.
