# Informe de validación estática — PC-02 R6 / C7 — R4

**Estado: preparación documental. C7 NO se ha ejecutado.** Este informe no contiene resultados de
ejecución en Android: no hay JSON de la sonda, ni WAV ni FLAC de audio, ni acceso a
`/storage/emulated/0`. Lo que se publica es (a) la comprobación estática de los documentos, (b) el
diagnóstico de los dos defectos de clasificación por tipo que la auditoría de R3 adjudicó y (c) el
resultado del **banco de pruebas reproducible** sobre fixtures sintéticos, ejecutado en Linux.

| Dato | Valor |
| --- | --- |
| Objeto validado | los ficheros de `AT01_R6_ANDROID_C7_PREP_R4/` |
| Base documental | commit `91284eab3149c56dfeac646730bde9bf3669aaa5` (R3) |
| Revisión anterior | `AT01_R6_ANDROID_C7_PREP_R3/` (commit `91284ea`), base de esta corrección |
| Fuente del contrato de tipo | `AT01_R6/candidata/sonda_pc02_soundfile_io_at01r6.py`, `1.5.2-at01r6`, SHA-256 `cef96275…709f` |
| Alcance de la corrección | **sólo** check 7 (`h3.reason`) y check 16 (`winner_declared`) |
| Entorno del banco | Linux, Python 3.11.2, plataforma `linux`, uid 1001 |
| Casos ejecutados | **72**, todos en el valor esperado (72), 0 fuera |
| PASS indebidos | **0** |
| Sintaxis | **14 bloques bash, 10 cuerpos python, 0 fallos** |
| `android_compartido` | **NOT_EXECUTED** |

---

## 1. Comprobaciones estáticas

| # | Comprobación | Cómo se hizo | Resultado |
| --- | --- | --- | --- |
| 1 | Sintaxis de **todos** los bloques de shell | `bash -n` sobre cada bloque ` ```bash ` del documento de comandos | **14/14 sin error** |
| 2 | Compilación de **todos** los cuerpos Python | `compile()` sobre cada heredoc `<<'PY'` del documento | **10/10 compilan** |
| 3 | Compilación del banco de pruebas | `py_compile` del script | **OK** |
| 4 | JSON válidos | `json.load` de la plantilla, los tres fixtures y el JSON de resultados | **5/5 parsean** |
| 5 | Plantilla sin resultados anticipados | recorrido de todas las hojas | **0 valores `PASS`/`FAIL`/`OK`**; estado `PENDIENTE` |
| 6 | Los 16 nombres de comprobación de B8 coinciden con la plantilla | `check(`/`cmp_exacto(` frente a `auditoria.checks` | **16/16**, mismo id, nombre y orden |
| 7 | Contrato de tipo en el check 7 | lectura del bloque B8 + 10 casos `CH7_*` | **6 ramas explícitas**; `null` conforme; texto no vacío `FAIL`; resto `UNKNOWN` |
| 8 | Contrato de tipo en el check 16 | lectura del bloque B8 + 10 casos `CH16_*` | **6 ramas explícitas**; `null` conforme (estado pendiente); texto no vacío `FAIL`; resto `UNKNOWN` |
| 9 | Ausencia de la prueba de nulidad en esos dos campos | búsqueda de `is not None` en el bloque B8 y revisión de cada aparición | **0 apariciones** en el cuerpo del check 7 y en el del check 16 (los dos campos pasan por el helper). Las 11 apariciones restantes del bloque son control de flujo (`next(it, None)`, `st_l is not None`, …) o pertenecen a `validar_cierres` (check 14), que se documenta en §6 |
| 10 | Una sola implementación de la regla | el helper `clasificar_nulo_o_texto` se usa en los dos checks | **2 usos, 1 definición**; no hay dos versiones de la regla |
| 11 | Invocación única de la sonda | búsqueda de `--ejecutar-sonda-fase0` | **1**, en B7 |
| 12 | Cero órdenes destructivas | `rm -r/-f`, `mv /`, `truncate`, `dd if=`, `shred` | **0** |
| 13 | Recuentos coherentes entre documentos | comandos, matriz y protocolo | **95 precondiciones**, **33 abortos**, **16 comprobaciones**, **25 evidencias** (23 obligatorias) |
| 14 | B8 no omite el destino compartido (R3) | inspección del código + casos `D1_*` | **no hay ninguna rama que lo salte** |
| 15 | B8 no usa `os.path.isdir` como criterio (R3) | búsqueda en el bloque B8 | **0 usos en B8** (1 en B5, informativo) |

---

## 2. Contrato de tipo derivado de la candidata R6

El contrato **no se inventa**: se lee en la sonda congelada.

| Campo | Evidencia en `sonda_pc02_soundfile_io_at01r6.py` | Tipo efectivo | Valor conforme |
| --- | --- | --- | --- |
| `h3_destination_validation.reason` | se inicializa a `None` en la creación del informe H3; `_rechazo(motivo)` lo rellena con un **texto** en cada rechazo; el camino `PASS` lo vuelve a poner a `None` | `null \| str` | `null` |
| `winner_declared` | se escribe literalmente `"winner_declared": None` en el informe de adjudicación: la sonda **no elige ganador** | `null \| str` | `null` |

De ahí se sigue la clasificación que ahora aplican los dos checks:

| Situación | Clasificación | Justificación |
| --- | --- | --- |
| clave ausente | `UNKNOWN` | no hay dato que interpretar |
| `null` | **conforme** | es el único valor que la sonda produce en ese estado |
| cadena vacía o de sólo espacios | `UNKNOWN` | el tipo es correcto pero el valor no es interpretable |
| otro tipo (entero, booleano, lista, objeto, …) | `UNKNOWN` | no se puede interpretar; **nunca `FAIL` por inferencia** |
| cadena no vacía | `FAIL` | tipo válido con valor que contradice el estado exigido |

No se define **ningún** valor textual admitido para `winner_declared`: `"B1"`, `"B2"` o
`"B1_PreadVirtualIO"` contradicen igual el estado «sin ganador declarado». R4 no cambia el significado
del check ni añade estados nuevos; sólo separa «no interpretable» de «contradictorio».

---

## 3. Trazabilidad de los defectos

| Defecto | Corrección | Precondición | Check | Condición de aborto | Prueba | Evidencia |
| --- | --- | --- | --- | --- | --- | --- |
| **D1** check 7: `if motivo_h3 is not None` convertía en `FAIL` una cadena vacía, una de espacios, un entero, un booleano, una lista o un objeto | helper `clasificar_nulo_o_texto` con las seis ramas; `null` conforme; texto no vacío `FAIL` | `P-94` | `check=7` (`h3_pass_campos_criticos`) | ninguna nueva: la clasificación se expresa en el propio check | 10 casos `CH7_*` (ausente, nulo, `""`, `"   "`, entero, booleano, lista, objeto, texto contradictorio, texto conforme) | `RESULTADOS_PRUEBAS_C7.json`, este informe §4 y §5 |
| **D2** check 16: `elif comp["winner_declared"] is not None`, sin contrato de tipo documentado | mismo helper y mismo contrato `null \| str`; `null` es el estado pendiente admitido | `P-95` | `check=16` (`winner_declared_null`) | ninguna nueva | 10 casos `CH16_*` (los mismos diez supuestos) | ídem |

**Regresión conservada.** Los 52 casos de R3 siguen en el banco sin cambios: los tres fixtures
(`positivo_b1`, `positivo_b2`, `combinado`), los 12 de destino compartido, los 10 de `run_dir_path`,
los 11 de clasificación de ausencias, los 7 heredados del contrato B1/B2, los 3 de JSON y los 6 de
contadores de B9. Los casos `D3_06` (`reason` con texto) y `H07` (`winner_declared` con texto) siguen
dando `FAIL`, que es lo que deben dar.

---

## 4. Demostración de que la corrección es observable

Los 20 casos nuevos se ejecutaron también contra el **B8 de R3** (`91284ea`), sin tocar el documento
publicado: se copió el paquete R4 a un directorio temporal, se sustituyó sólo
`COMANDOS_TERMUX_C7_PROPUESTOS.md` por el de R3 y se lanzó el mismo banco.

| Resultado de los 20 casos nuevos | Con el B8 de R3 | Con el B8 de R4 |
| --- | --- | --- |
| en el valor esperado | **8/20** | **20/20** |
| fuera | **12/20** | **0/20** |
| PASS indebidos | 0 | 0 |

Los 12 casos que cambian son exactamente los 6 por check que R3 clasificaba como `FAIL` y debían ser
`UNKNOWN`: cadena vacía, cadena de espacios, entero, booleano, lista y objeto. Los dos casos de valor
conforme (`null`) y los dos de texto contradictorio ya coincidían, lo que confirma que la corrección no
altera el significado del check: sólo deja de inferir `FAIL` de un tipo incorrecto.

---

## 5. Banco de pruebas

Ejecutado con `python3 PRUEBAS_REPRODUCIBLES_C7.py --json RESULTADOS_PRUEBAS_C7.json`. Los bloques B8 y
B9 se **extraen del documento publicado**, de modo que la prueba no puede divergir del texto entregado.
SHA-256 del documento auditado en esta ejecución: `305a90e7757c2a2a9225a02a7af82feefce5dea0d50b04b247e5416e23bd6a35`.

**Composición (72 casos):** 3 positivos, 12 de destino compartido (D1 de R3), 10 de relación
con `run_dir_path` (D2 de R3), 11 de clasificación de ausencias (D3 de R3), 7 heredados del contrato
B1/B2, 3 de JSON, 6 de contadores de B9 y **20 nuevos** (10 del contrato de tipo de `h3.reason`, 10 de
`winner_declared`).

**Fixtures** (SHA-256 en `FIXTURES_C7/HASHES.txt` y en el JSON de resultados):

| Fixture | SHA-256 |
| --- | --- |
| `FIXTURES_C7/positivo_b1.json` | `819d222956d9032dcef2c2b61809609b7a0ffdf8212507a8979425111d0a1323` |
| `FIXTURES_C7/positivo_b2.json` | `df171cd1adb1708460e12be447694128e68694cb16c669e778b4e9b2b289dff3` |
| `FIXTURES_C7/positivo_combinado.json` | `e91ae7daea575f14f83e32261afccdd429fbf4d71a66a9e86f44ded9376640d2` |

### 5.1 Los 20 casos nuevos

| Caso | Qué se muta | Esp. B8 | Obs. B8 | Esp. B9 | Res. |
| --- | --- | --- | --- | --- | --- |
| `CH7_01_ausente` | h3.reason sin la clave (ausencia) | UNKNOWN | **UNKNOWN** | UNKNOWN | OK |
| `CH7_02_nulo` | h3.reason = null (único valor conforme del contrato) | OK | **OK** | PASS | OK |
| `CH7_03_cadena_vacia` | h3.reason = "" (cadena vacía) | UNKNOWN | **UNKNOWN** | UNKNOWN | OK |
| `CH7_04_cadena_espacios` | h3.reason = "   " (sólo espacios) | UNKNOWN | **UNKNOWN** | UNKNOWN | OK |
| `CH7_05_entero` | h3.reason = 7 (tipo incorrecto) | UNKNOWN | **UNKNOWN** | UNKNOWN | OK |
| `CH7_06_booleano` | h3.reason = true (tipo incorrecto) | UNKNOWN | **UNKNOWN** | UNKNOWN | OK |
| `CH7_07_lista` | h3.reason = [] (tipo incorrecto) | UNKNOWN | **UNKNOWN** | UNKNOWN | OK |
| `CH7_08_objeto` | h3.reason = {} (tipo incorrecto) | UNKNOWN | **UNKNOWN** | UNKNOWN | OK |
| `CH7_09_texto_contradictorio` | h3.reason con texto de rechazo (tipo válido, valor contradictorio) | FAIL | **FAIL** | FAIL | OK |
| `CH7_10_texto_alternativo` | h3.reason = "OK" (cualquier texto no vacío contradice el estado exigido) | FAIL | **FAIL** | FAIL | OK |
| `CH16_01_ausente` | winner_declared sin la clave (ausencia) | UNKNOWN | **UNKNOWN** | UNKNOWN | OK |
| `CH16_02_nulo` | winner_declared = null (estado pendiente admitido) | OK | **OK** | PASS | OK |
| `CH16_03_cadena_vacia` | winner_declared = "" (cadena vacía) | UNKNOWN | **UNKNOWN** | UNKNOWN | OK |
| `CH16_04_cadena_espacios` | winner_declared = "   " (sólo espacios) | UNKNOWN | **UNKNOWN** | UNKNOWN | OK |
| `CH16_05_entero` | winner_declared = 1 (tipo incorrecto) | UNKNOWN | **UNKNOWN** | UNKNOWN | OK |
| `CH16_06_booleano` | winner_declared = true (tipo incorrecto) | UNKNOWN | **UNKNOWN** | UNKNOWN | OK |
| `CH16_07_lista` | winner_declared = [] (tipo incorrecto) | UNKNOWN | **UNKNOWN** | UNKNOWN | OK |
| `CH16_08_objeto` | winner_declared = {} (tipo incorrecto) | UNKNOWN | **UNKNOWN** | UNKNOWN | OK |
| `CH16_09_texto_contradictorio` | winner_declared = "B2" (declara ganador: contradice el estado exigido) | FAIL | **FAIL** | FAIL | OK |
| `CH16_10_texto_alternativa` | winner_declared = "B1_PreadVirtualIO" (texto válido, valor contradictorio) | FAIL | **FAIL** | FAIL | OK |

### 5.2 Resultado por caso (los 72)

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
| `H02_b1_sin_rt_trunc` | heredado | FAIL | **FAIL** | FAIL | **FAIL** | 1 | 1 | OK |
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

### 5.3 Lectura de los resultados

- **Positivo combinado** (`P01`): único caso de contrato completo ⇒ `AUDITORIA=OK` (16/16) y B9 `PASS`
  con código 0.
- **Contrato de tipo (nuevo)**: `null` es el único valor que contribuye a `PASS` en los dos campos
  (`CH7_02`, `CH16_02`); ausencia, cadena vacía o de espacios y tipo incorrecto ⇒ `UNKNOWN`; texto no
  vacío ⇒ `FAIL`. Ningún caso de tipo incorrecto produce `FAIL`.
- **Destino (D1 de R3)**: evidencia ausente, `ruta` vacía o `null`, sesión ajena, identidad ausente o
  clave repetida ⇒ `UNKNOWN`; ruta inexistente, no directorio, enlace, identidad discordante o
  `estado≠PASS` ⇒ `FAIL`; directorio no enumerable ⇒ `UNKNOWN` con `FAIL_ACCESO`.
- **Relación (D2 de R3)**: `run_dir_path` ausente o relativo ⇒ `UNKNOWN`; fuera del destino, anidado,
  con otro nombre, con identidad distinta, con artefactos ajenos o con contenido de más ⇒ `FAIL`.
- **Clasificación (D3 de R3)**: campo ausente, nulo, vacío o de tipo incorrecto ⇒ `UNKNOWN`; presente y
  contrario ⇒ `FAIL`.
- **JSON**: ausente, corrupto o incompleto ⇒ `UNKNOWN`.
- **B9**: `checks_fail` ausente o `null` ⇒ `UNKNOWN`; `checks_fail=3` ⇒ `FAIL`; `checks_ok=15` ⇒
  `UNKNOWN`; evidencia ausente ⇒ `UNKNOWN`; `registro/estado_c7.txt` preexistente ⇒ `A-C7-17` (código 17).

**Ningún caso incompleto produce `PASS`.** El banco cuenta como «PASS indebido» toda clasificación
final `PASS` fuera de `PERMITEN_PASS` = {`P01_positivo_combinado`, `CH7_02_nulo`, `CH16_02_nulo`} y toda
auditoría `OK` en un caso que no sea uno de ellos. Resultado: **0**.

---

## 6. Defectos que la validación de R4 encontró en el propio borrador

| # | Defecto detectado | Cómo se detectó | Corrección |
| --- | --- | --- | --- |
| 1 | La regla de «PASS indebido» del banco estaba codificada como `if r["id"] == "P01_positivo_combinado"` y habría marcado como indebidos los dos casos nuevos de valor conforme | al añadir `CH7_02`/`CH16_02`, el resumen los contaba como indebidos | conjunto explícito `PERMITEN_PASS`, publicado en el JSON de resultados |
| 2 | El check 7 quedó escrito con una expresión redundante (`h3.get("reason", AUSENTE) if "reason" in h3 else AUSENTE`) | revisión del bloque tras el parche | simplificada a una sola condición; el comportamiento no cambia (72/72) |

**Observación fuera de alcance, no corregida.** En `validar_cierres` (check 14) el estado del ancla se
compara con `ancla is not None and ancla != "CLOSED_CONFIRMED"`, y cada cierre con
`valor not in CIERRES_OK`: un estado de **tipo incorrecto** (por ejemplo `5`) se clasifica `FAIL` en
lugar de `UNKNOWN`, que es la misma clase de defecto que D1/D2. No se toca porque esta misión corrige
**exclusivamente** los checks 7 y 16, y porque `close_states` ya tenía su propio contrato cerrado en R2.
Queda registrado aquí para que la auditoría decida si merece una revisión posterior.

---

## 7. Qué demuestra y qué **no** demuestra

**Demuestra**

- Que los documentos son coherentes entre sí y sintácticamente válidos
  (14/14 bloques bash,
  10/10 cuerpos Python, 5/5 JSON).
- Que los checks 7 y 16 aplican un contrato de tipo explícito con seis ramas, derivado de la candidata,
  y que **no** usan `valor is not None` como criterio de contradicción.
- Que los 72 casos del banco se comportan como se espera, con el código de salida de cada uno.
- Que los 12 casos que R3 clasificaba mal cambian de resultado con la corrección, y sólo ésos.
- Que ningún caso incompleto produce `PASS` (**0 PASS indebidos**).

**No demuestra**

- Que C7 se haya ejecutado: **no se ha ejecutado**.
- Que la sonda R6 funcione en Android o Termux: no se ha invocado.
- Que el almacenamiento compartido de Android se comporte como se espera: sin dispositivo no hay
  evidencia, y las pruebas de destino son sintéticas (sistema de ficheros de Linux).
- Que la auditoría de Cris esté hecha: **está pendiente** y es condición previa a B7.

---

## 8. Registro `NOT_RUN` / `UNKNOWN`

| Elemento | Estado | Motivo |
| --- | --- | --- |
| Ejecución de C7 (B1–B9) en Android/Termux | `NOT_RUN` | prohibido en esta misión |
| Invocación de la sonda R6 (`--ejecutar-sonda-fase0`) | `NOT_RUN` | prohibido |
| B1/B2 en dispositivo, audio real, WAV/FLAC | `NOT_RUN` | prohibido; los fixtures son bytes fijos |
| `/storage/emulated/0` | `NOT_RUN` | sin acceso y sin dispositivo |
| Comportamiento de `O_NOFOLLOW`, `scandir` y `fstat` en Android 16 | `UNKNOWN` | no verificable fuera del dispositivo |
| Exclusividad del destino frente a terceros | `UNKNOWN` | `NO_DEMOSTRADA` por diseño (B5) |
| Validez de la firma o de los metadatos de audio en dispositivo | `UNKNOWN` | no hay audio real |
| Auditoría independiente de Cris y autorización expresa | `PENDIENTE` | condición de cierre, no de esta revisión |

---

## 9. Reproducción

```bash
cd AT01_R6_ANDROID_C7_PREP_R4
sha256sum -c SHA256SUMS.txt
python3 PRUEBAS_REPRODUCIBLES_C7.py --sintaxis
python3 PRUEBAS_REPRODUCIBLES_C7.py --caso CH        # los 20 casos nuevos
python3 PRUEBAS_REPRODUCIBLES_C7.py --json /tmp/r4.json
```

Códigos de salida del banco: `0` si los 72 casos están en el valor esperado y no hay PASS
indebidos ni fallos de sintaxis; `1` en caso contrario.

---

## 10. Conclusión

R4 corrige **sólo** los dos defectos de clasificación por tipo de la auditoría de R3: el check 7 distingue
las seis situaciones de `h3.reason` y el check 16 las seis de `winner_declared`, con contrato derivado de
la candidata R6 y sin convertir `UNKNOWN` en `PASS` ni relajar B8/B9. Los 72 casos del banco
están en el valor esperado ([] PASS indebidos), y el paquete conserva las 95
precondiciones, las 33 condiciones de aborto, las 16 comprobaciones y las 25 evidencias de R3.

**C7 sigue `NOT_EXECUTED`.** Este informe no acredita ninguna ejecución en Android, no declara ganador
entre B1 y B2, no cierra PC-02 y no sustituye la auditoría de Cris.
