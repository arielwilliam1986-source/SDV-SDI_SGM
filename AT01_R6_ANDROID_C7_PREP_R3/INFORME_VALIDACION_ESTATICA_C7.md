# Informe de validación estática — PC-02 R6 / C7 — R3

**Estado: preparación documental. C7 NO se ha ejecutado.** Este informe no contiene resultados de
ejecución en Android: no hay JSON de la sonda, ni WAV ni FLAC de audio, ni acceso a
`/storage/emulated/0`. Lo que se publica es (a) la comprobación estática de los documentos y (b) el
resultado del **banco de pruebas reproducible** sobre fixtures sintéticos, ejecutado en Linux.

| Dato | Valor |
| --- | --- |
| Objeto validado | los ficheros de `AT01_R6_ANDROID_C7_PREP_R3/` |
| Base documental | commit `3879c12dcd5a7572ae698e1a91e6487b18a6a94d` |
| Fuente del contrato B1/B2 | `AT01_R6/candidata/sonda_pc02_soundfile_io_at01r6.py`, `1.5.2-at01r6`, SHA-256 `cef96275…709f` |
| Entorno del banco | Linux, Python 3.11.2, plataforma `linux`, uid 1001 |
| Casos ejecutados | **52**, todos en el valor esperado |
| PASS indebidos | **0** |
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
| 6 | Los 16 nombres de comprobación de B8 coinciden con la plantilla | `check(`/`cmp_exacto(` frente a `auditoria.checks` | **16/16**, mismo id, nombre y orden (`artefactos_y_destino_exactos` incluido) |
| 7 | Invocación única de la sonda | búsqueda de `--ejecutar-sonda-fase0` | **1**, en B7 |
| 8 | Ningún bloque previo a B7 invoca la sonda; el banco tampoco | revisión de usos de `$CAND` y del script | **ninguno** |
| 9 | Cero órdenes destructivas | `rm -r/-f`, `mv /`, `truncate`, `dd if=`, `shred` | **0** |
| 10 | Recuentos coherentes entre documentos | comandos, matriz y protocolo | **93 precondiciones**, **33 abortos**, **16 comprobaciones**, **25 evidencias** (23 obligatorias) |
| 11 | B8 no omite el destino compartido | inspección del código + casos `D1_*` | **no hay ninguna rama que lo salte**: sin evidencia o sin poder comprobar ⇒ `UNKNOWN` |
| 12 | B8 no usa `os.path.isdir` como criterio | búsqueda en el bloque B8 | **0 usos en B8**; se emplean `lstat`, `stat` y `scandir` con su `errno`. (`os.path.isdir` sí aparece una vez en B5, en una rama que ya abortó, para anotar `destino_creado`: es informativo y no decide la clasificación) |

---

## 2. Trazabilidad de los defectos

`Defecto → corrección → precondición → check → condición de aborto → prueba → evidencia`

| Defecto | Corrección | Precondición | Check | Aborto | Prueba | Evidencia |
| --- | --- | --- | --- | --- | --- | --- |
| **D1** B8 omitía el destino compartido | relectura y contraste de la evidencia de B5 con `lstat`/`scandir` e identidad; enumeración obligatoria | P-86, P-87, P-88, P-89 | 11 | — (el check clasifica; `A-C7-16`/`A-C7-30` siguen siendo los del bloque) | `D1_01`…`D1_12` | `control/auditoria.txt`, claves `compartido_*` |
| **D2** relación destino ↔ `run_dir_path` no demostrada | hijo directo, nombre único en la enumeración, identidad declarada e artefactos dentro de la ejecución | P-90, P-91 | 11 y 13 | — | `D2_01`…`D2_10` | `run_dir_*`, `disco_nivel1/2`, `*_st_dev/st_ino` |
| **D3** ausencias y contradicciones se clasificaban igual | regla uniforme y excepción de tipo documentada | P-92 | 7, 8, 9, 15, 16 | — | `D3_01`…`D3_11` | `h3_*`, `*_status`, `check=7/8/9/15/16` |
| **D4** pruebas no reproducibles | banco publicado que extrae los bloques del documento | P-93 | los 16 | — | los 52 casos | este informe y `RESULTADOS_PRUEBAS_C7.json` |

**Ninguna precondición retirada; ninguna condición de aborto nueva.** Las comprobaciones 11, 13 y 7–9,
15–16 no abortan: clasifican, y su `FAIL`/`UNKNOWN` se propaga a `AUDITORIA` y a la clasificación de B9
(`A-C7-17` si el registro ya existe).

---

## 3. Banco de pruebas

Ejecutado con `python3 PRUEBAS_REPRODUCIBLES_C7.py --json RESULTADOS_PRUEBAS_C7.json`. Los bloques B8 y
B9 se **extraen del documento publicado**, de modo que la prueba no puede divergir del texto entregado.

**Composición:** 3 casos positivos, 12 de destino compartido (D1), 10 de relación con
`run_dir_path` (D2), 11 de clasificación de ausencias (D3), 7 heredados del contrato B1/B2, 3
de JSON y 6 de contadores de B9.

**Fixtures** (SHA-256 registrados en el propio JSON de resultados y en `FIXTURES_C7/HASHES.txt`):

| Fixture | SHA-256 |
| --- | --- |
| `FIXTURES_C7/positivo_b1.json` | `819d222956d9032dcef2c2b61809609b7a0ffdf8212507a8979425111d0a1323` |
| `FIXTURES_C7/positivo_b2.json` | `df171cd1adb1708460e12be447694128e68694cb16c669e778b4e9b2b289dff3` |
| `FIXTURES_C7/positivo_combinado.json` | `e91ae7daea575f14f83e32261afccdd429fbf4d71a66a9e86f44ded9376640d2` |

### 3.1 Resultado por caso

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

### 3.2 Lectura de los resultados

- **Positivo combinado** (`P01`): B1 y B2 conformes en WAV y FLAC, fases, cierres, PCM a `0.0`,
  referencias, artefactos, destino acreditado y evidencias completas ⇒ `AUDITORIA=OK` (16/16) y B9
  `PASS` con código 0. Es el único caso que puede producir `PASS`.
- **Positivos parciales** (`P02`, `P03`): con una alternativa ausente, el resultado es `UNKNOWN`, no
  `PASS`: la ausencia no se convierte en éxito.
- **Destino (D1)**: evidencia ausente, `ruta` vacía o `null`, sesión ajena, identidad ausente o clave
  repetida ⇒ `UNKNOWN`; ruta inexistente, no directorio, enlace, identidad discordante o `estado≠PASS`
  ⇒ `FAIL`; directorio no enumerable ⇒ `UNKNOWN` con `FAIL_ACCESO` registrado.
- **Relación (D2)**: `run_dir_path` ausente o relativo ⇒ `UNKNOWN`; fuera del destino, anidado, con otro
  nombre, con identidad distinta, con artefactos ajenos o con contenido de más en disco ⇒ `FAIL`.
- **Clasificación (D3)**: campo ausente, nulo, vacío o de tipo incorrecto ⇒ `UNKNOWN`; presente y
  contrario ⇒ `FAIL` (por ejemplo `h3.status = "FAIL"`, `limits = []`, `reason` no nulo).
- **Heredados**: cierres de B1 en B2, `rt_trunc` ausente, diferencia PCM distinta de cero,
  `teardown_errors` con elementos, recomposición `false` en B1, `truncation_detection` de B1 en B2 y
  ganador declarado siguen dando `FAIL`.
- **JSON**: ausente, corrupto o incompleto ⇒ `UNKNOWN`.
- **B9**: `checks_fail` ausente o `None` ⇒ `UNKNOWN`; `checks_fail=3` ⇒ `FAIL`; `checks_ok=15` ⇒
  `UNKNOWN`; evidencia ausente ⇒ `UNKNOWN`; `registro/estado_c7.txt` preexistente ⇒ aborto `A-C7-17`
  (código 17) sin reescribir.

**Ningún caso incompleto produce `PASS`.** La comprobación es explícita: el banco cuenta como «PASS
indebido» toda clasificación final `PASS` fuera del positivo combinado y toda auditoría `OK` en un caso
que no sea ese positivo. Resultado: **0**.

---

## 4. Defectos que la validación de R3 encontró en el propio borrador

| # | Defecto detectado | Cómo se detectó | Corrección |
| --- | --- | --- | --- |
| 1 | Los checks 15 y 16 seguían clasificando una **ausencia** como `FAIL` (`ubicacion=AUSENTE`, `winner_declared ausente`), contra la regla uniforme de D3 | el caso `J03_json_incompleto` devolvía `FAIL` donde tocaba `UNKNOWN` | listas separadas de contradicciones y de ausencias en los checks 15 y 16 |
| 2 | El check 9 (`referencias_independientes`) hacía lo mismo con `by_format` o `independent_reference` ausentes | el mismo caso `J03` | mismo tratamiento: ausencia ⇒ `UNKNOWN`, valor contrario ⇒ `FAIL` |
| 3 | El agregado `by_alternative` comparaba una celda `PASS` con un detalle **ausente** y lo contaba como contradicción | `P02_positivo_solo_b1` devolvía `FAIL` en lugar de `UNKNOWN` | si el detalle no está, el agregado no puede contradecirlo: `UNKNOWN` |

Los tres casos están en el banco y son reproducibles. Sin ellos, R3 habría publicado una regla uniforme
que el código no cumplía en tres comprobaciones.

---

## 5. Qué demuestra y qué **no** demuestra

**Demuestra**

- Que los documentos son coherentes entre sí y sintácticamente válidos (14/14 bloques bash, 10/10
  cuerpos Python, 16/16 nombres de comprobación, 93 precondiciones y 33 abortos).
- Que B8 **no puede** omitir el destino compartido: sin evidencia o sin posibilidad de comprobar,
  `AUDITORIA` no es `OK`.
- Que B8 exige la relación demostrable entre el destino acreditado y `run_dir_path`, incluida la
  identidad declarada, y que rechaza las diez variantes probadas.
- Que los checks 7, 8, 9, 15 y 16 distinguen ausencia (`UNKNOWN`) de contradicción (`FAIL`).
- Que existe un fixture positivo completo que supera B8 (16/16) y B9 (`PASS`) **con el mismo código**
  que rechaza los 51 casos restantes.

**No demuestra**

- Que C7 se haya ejecutado: **NOT_EXECUTED**. No hay resultados de Android ni de la sonda.
- Que el comportamiento real de Termux/Android coincida con el del sandbox Linux: `errno`, FUSE y
  permisos reales no se han ejercitado.
- Que el fixture positivo sea una salida real de la sonda: reproduce el contrato leído del fuente.
- Que la identidad de ruta demuestre **exclusividad** frente a otro proceso del mismo UID, que elimine
  la ventana **TOCTOU** ni que equivalga a una garantía general de **durabilidad**. La enumeración y el
  `lstat` que hace B8 reconocen objetos; no los aíslan.
- Que exista ganador B1/B2, que PC-02 esté completo o que la Fase 0 esté validada.

---

## 6. Reproducción

```sh
cd AT01_R6_ANDROID_C7_PREP_R3
sha256sum -c SHA256SUMS.txt                     # 6 documentos + banco + fixtures + resultados
python3 PRUEBAS_REPRODUCIBLES_C7.py --sintaxis  # bash -n de 14 bloques y compile de 10 cuerpos
python3 PRUEBAS_REPRODUCIBLES_C7.py             # 52 casos: debe acabar en «Total: 52 | fuera: 0»
```

El banco no necesita red, ni Android, ni la candidata: sólo Python 3.8+ y `bash`. Trabaja en un
directorio temporal que borra al terminar (`--conservar` lo mantiene para inspección).

---

## 7. Conclusión

R3 cierra los cuatro defectos residuales sobre R2, conserva íntegras las 93 precondiciones y las 33
condiciones de aborto, y publica el banco que permite a un tercero reproducir cada afirmación. **C7
sigue `NOT_EXECUTED`**: la aceptación requiere auditoría independiente de Cris y autorización expresa
posterior del usuario.
