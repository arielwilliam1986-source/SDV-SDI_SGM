# Informe de validación estática — PC-02 R6 / C7 — R2

**Estado: preparación documental. C7 NO se ha ejecutado.** Este informe no contiene resultados de
ejecución en Android: no hay `AUDITORIA=OK` de un dispositivo, ni JSON de la sonda, ni WAV ni FLAC. Lo
que se publica son **comprobaciones estáticas** sobre los documentos y **pruebas de comportamiento** de
los bloques B0.0, B8 y B9 ejecutadas contra fixtures sintéticos desechables en un entorno Linux, sin
Termux, sin Android y sin almacenamiento compartido.

| Dato | Valor |
| --- | --- |
| Objeto validado | los siete documentos de `AT01_R6_ANDROID_C7_PREP_R2/` |
| Base documental | commit `60d27668b31aa265833ac9b2b69f9c51961974f6` |
| Fuente del contrato B1/B2 | `AT01_R6/candidata/sonda_pc02_soundfile_io_at01r6.py`, `1.5.2-at01r6`, SHA-256 `cef96275…709f` |
| Entorno de las pruebas | Linux 6.1 (sandbox), Python 3.11.2, usuario sin privilegios (uid 1001) |
| Fixtures | directorios sintéticos creados y destruidos por la propia validación (`/tmp/c7r2/…`) |
| Resultado global | **todas las comprobaciones en el valor exigido; 0 PASS indebidos** |
| `android_compartido` | **NOT_EXECUTED** |

---

## 1. Comprobaciones estáticas sobre los documentos

| # | Comprobación | Cómo se hizo | Resultado |
| --- | --- | --- | --- |
| 1 | Sintaxis de **todos** los bloques de shell | extracción de los 14 bloques ` ```bash ` y `bash -n` sobre cada uno | **14/14 sin error** |
| 2 | Compilación de **todos** los cuerpos Python | extracción de los 10 heredocs `<<'PY'` y `compile()` sobre cada uno | **10/10 compilan** |
| 3 | Una sola invocación de la sonda | búsqueda de `--ejecutar-sonda-fase0` en todo el fichero de comandos | **1 ocurrencia** (línea 1397, dentro de B7) |
| 4 | Ningún bloque previo a B7 invoca la sonda | revisión de todos los usos de `$CAND` | B0 `printf`, B2 lectura del fuente, B6 `--plan`; **ninguno ejecuta la sonda** |
| 5 | Cero órdenes destructivas | búsqueda de `rm -r/-f`, `mv /`, `truncate`, `dd if=`, `shred` | **0** |
| 6 | Los 16 nombres de comprobación de B8 coinciden con la plantilla | `check(`/`cmp_exacto(` frente a `auditoria.checks` | **16/16, mismo id, mismo nombre y mismo orden** |
| 7 | Los 16 nombres canónicos de evidencia aparecen en los cuatro documentos | búsqueda literal en protocolo, comandos, matriz y plantilla | **16/16 en los 4** |
| 8 | 25 evidencias declaradas, 23 obligatorias en B9 | recuento en la plantilla y en B9 | **25 declaradas**; `logs/plan_err.txt` y `logs/run_err.txt` admiten contenido vacío |
| 9 | La plantilla es JSON válido y no anticipa resultados | `json.load` y recorrido de todas las hojas | parsea; **0 valores `PASS`/`FAIL`/`OK`**; `estado = PENDIENTE`, `clasificacion.global = PENDIENTE`, `ganador_declarado = null` |
| 10 | Contrato de cierres y fases leído de la candidata (no de un fixture) | `grep` de `close_states` y lectura de `_evaluate_b1…` y `_evaluate_b2_independent` | B1 `{r1,r2,rt_trunc,anchor}` en 2687/2700/2747; B2 `{q1,q2,anchor}` en 2929/2942/2987 |
| 11 | Coherencia de recuentos entre documentos | matriz frente a comandos frente a protocolo | **85 precondiciones**, **33 condiciones de aborto**, **16 comprobaciones**, **25 evidencias** en los tres |
| 12 | Sin `set -e` persistente y sin tuberías al invocar la sonda | búsqueda de `set -e` y de `|` en las invocaciones | 0 `set -e` en el paquete; invocación por redirección a ficheros con `$?` inmediato |

---

## 2. Trazabilidad defecto → corrección → precondición → aborto → prueba negativa → prueba positiva → evidencia

| Defecto adjudicado | Corrección en R2 | Precondición | Aborto | Prueba negativa | Prueba positiva | Evidencia |
| --- | --- | --- | --- | --- | --- | --- |
| **D1** B0.0 podía ocultar el código de salida y leer la configuración tras un fallo de creación | `rc=$?` en la línea inmediatamente posterior al heredoc; `exit "$rc"` sin transformar; ninguna lectura antes; el `cat` de revisión sólo se alcanza si la creación fue correcta | P-76 | `A-C7-30` (existe) y el propio código propagado | 7 escenarios de §3.1: preexistente, preexistente ilegible, enlace simbólico, `HOME` ausente o relativa | creación limpia con modo `0600` y relectura correcta (escenario 1) | salida de B0.0 y `stderr` del bloque |
| **D2** B8 imponía un `close_states` único a las dos alternativas | contrato por alternativa leído de la candidata; conjunto de claves exacto; `anchor` obligado a `CLOSED_CONFIRMED` | P-77, P-78 (y P-73 reescrita) | — (`check=14` ⇒ FAIL/UNKNOWN) | `d2_01`…`d2_08` | `positivo_16_16_0_0` con B1 y B2 correctos | `control/auditoria.txt` |
| **D3** B8 no verificaba PCM, fases ni `teardown_errors` | `max_abs_diff_reader1/2` exactamente `0.0` y finitos; fases exactas por alternativa; `partial_read_reassembly_exercised` sólo en B1; `teardown_errors` lista vacía presente | P-79, P-80, P-81 | — (checks 10 y 14) | `d3_01`…`d3_19` | `positivo_16_16_0_0` (16/16) | `control/auditoria.txt` |
| **D4** B9 aceptaba `checks_fail` ausente como cero | contadores obligatorios y estrictos; `≠0` ⇒ FAIL; coherencia con `AUDITORIA`; `None` nunca vale `0` | P-82, P-83, P-84 (y P-74 reescrita) | — (clasifica; `A-C7-17` si el registro existe) | `d4_01`…`d4_13` | `positivo_16_16_0_0` con 16/16/0/0 | `registro/estado_c7.txt` |
| **D5** no había fixture positivo derivado del contrato | fixture completo de B1 y B2 (fases, cierres, PCM, referencias, artefactos) que supera B8 y B9 sin relajar reglas | P-85 | — | se comprueba que el fixture positivo **falla** en cuanto se altera un solo campo (§3.2) | PASS de B8 (16/16) y de B9 (0) | §3.2 y §3.3 |

**Ningún aborto nuevo, ninguna precondición retirada.** R2 añade `P-76`…`P-85` y reescribe `P-73`/`P-74`
sin cambiarles el id.

---

## 3. Banco de pruebas

Los tres bancos se ejecutan sobre directorios sintéticos bajo `/tmp`, con `HOME` propio y sin tocar
`/storage`, sin Termux y sin la candidata. Los fixtures se destruyen al repetir la prueba.

### 3.1 B0.0 — comportamiento del fichero de configuración (D1)

Siete escenarios, 22 comprobaciones, **22/22 en el valor exigido**.

| Escenario | Montaje | Esperado | Obtenido |
| --- | --- | --- | --- |
| 1. Creación limpia | `HOME` vacío, `0700` | código `0`, `creado=…`, modo `0600`, contenido `CAND=…`, `stderr` vacío | **OK** (`0600`, contenido exacto) |
| 2. Fichero preexistente con centinela | fichero con `SENTINELA_NO_DEBE_LEERSE=1` | código `30`, `A-C7-30`, **cero lecturas**, sin `creado=`, sin `B0.0=OK`, contenido/inodo/tamaño/modo/mtime intactos | **OK** (centinela nunca aparece en la salida) |
| 3. Preexistente sin permisos | fichero modo `000` | código `30`, **sin** `Permission denied` (no se intentó leer) | **OK** |
| 4. Preexistente como enlace simbólico | symlink a un objetivo con contenido | código `30`, objetivo intacto, enlace no reemplazado | **OK** |
| 5. `HOME` ausente | `env -i` sin `HOME` | código `2`, `A-C7-01`, nada creado | **OK** |
| 6. `HOME` relativa | `HOME=relativa` | código `2` | **OK** |
| 7. Propagación del código | preexistente | código **`30`**, no `1`; mensaje `código 30` | **OK** |

Lo que demuestra el escenario 2 es exactamente el defecto D1: tras el fallo **no se lee** el fichero,
**no se continúa** y el código **se conserva**. La prueba es de comportamiento, no de inspección del
texto: se comprueba que el centinela no aparece y que el inodo, el tamaño, el modo y el `mtime` no
cambian.

### 3.2 B8 — auditoría del JSON (D2, D3 y D5)

**Fixture positivo (D5).** Derivado del contrato de la candidata R6: WAV y FLAC con `container_status`
`PASS`; B1 con `{r1,r2,rt_trunc,anchor}` todos `CLOSED_CONFIRMED`, `partial_read_reassembly_exercised`
`true`, nueve fases con `truncation_detection=OK`; B2 con `{q1,q2,anchor}` `CLOSED_CONFIRMED`, sin
`partial_read_reassembly_exercised`, nueve fases con `truncation_detection=VALIDATED_BY_ANCHOR_STAMP_WINDOW`;
`max_abs_diff_reader1/2` y `cross_check_max_abs_diff` a `0.0`; `teardown_errors` `[]`;
`winner_declared: null`; `termux_privado.status = NOT_EXECUTED`; artefactos reales en disco con tamaños
e identidades tomados con `lstat`.

Resultado: **`checks_ok=16`, `checks_fail=0`, `checks_unknown=0`, `AUDITORIA=OK`**. Es decir, el fixture
positivo supera la auditoría **sin relajar ninguna regla**: es el mismo código que rechaza los negativos.

**Negativos: 44 casos, 33 `FAIL`, 11 `UNKNOWN`, 0 `PASS`.**

| Grupo | Caso | Esperado | Obtenido |
| --- | --- | --- | --- |
| D2 | `d2_01` B2 con los cierres de B1 (`rt_trunc` incluido) | FAIL | FAIL |
| D2 | `d2_02` B1 sin `rt_trunc` | FAIL | FAIL |
| D2 | `d2_03` B2 con `rt_trunc` extra | FAIL | FAIL |
| D2 | `d2_04` B1 `anchor = CLOSE_ATTEMPTED_UNCONFIRMED` | FAIL | FAIL |
| D2 | `d2_05` B1 `anchor = NOT_ENTERED` | FAIL | FAIL |
| D2 | `d2_06` B1 `r1` con estado desconocido | FAIL | FAIL |
| D2 | `d2_07` B2 sin `close_states` | UNKNOWN | UNKNOWN |
| D2 | `d2_08` B2 `q1 = CLOSE_ATTEMPTED_UNCONFIRMED` | FAIL | FAIL |
| D3 | `d3_01` `max_abs_diff_reader1` ausente | UNKNOWN | UNKNOWN |
| D3 | `d3_02` `max_abs_diff_reader2` nulo | UNKNOWN | UNKNOWN |
| D3 | `d3_03` `max_abs_diff_reader1 = "0.0"` (texto) | FAIL | FAIL |
| D3 | `d3_04` `NaN` | FAIL | FAIL |
| D3 | `d3_05` `+inf` | FAIL | FAIL |
| D3 | `d3_06` `1e-12` | FAIL | FAIL |
| D3 | `d3_07` `-1e-12` | FAIL | FAIL |
| D3 | `d3_08` B1 sin `partial_read_reassembly_exercised` | UNKNOWN | UNKNOWN |
| D3 | `d3_09` B1 con `false` | FAIL | FAIL |
| D3 | `d3_10` B2 con `partial_read_reassembly_exercised` | FAIL | FAIL |
| D3 | `d3_11` falta la fase `eof_handling` | FAIL | FAIL |
| D3 | `d3_12` `phases.close = "ERROR"` | FAIL | FAIL |
| D3 | `d3_13` B2 con `truncation_detection = "OK"` | FAIL | FAIL |
| D3 | `d3_14` B1 con `VALIDATED_BY_ANCHOR_STAMP_WINDOW` | FAIL | FAIL |
| D3 | `d3_15` `teardown_errors = ["fd 9 sin cerrar"]` | FAIL | FAIL |
| D3 | `d3_16` `teardown_errors` ausente | UNKNOWN | UNKNOWN |
| D3 | `d3_17` B1 `status = "UNKNOWN"` | FAIL | FAIL |
| D3 | `d3_18` `phases = null` | UNKNOWN | UNKNOWN |
| D3 | `d3_19` fase extra | FAIL | FAIL |
| Base | `r1_01`…`r1_15`: `rc_run=1`, compartido `FAIL`, versión ajena, H3 `UNKNOWN`, H3 `root_slash_used`, privado `PASS`, ganador declarado, agregado incoherente, artefacto extra, artefacto sin `size`, `size` falso, `status` nulo, política automática, `json_out.written=false`, `cross_check ≠ 0` | ninguno PASS | 12 FAIL / 3 UNKNOWN |
| JSON | JSON ausente | UNKNOWN | UNKNOWN (15 desconocidos, 0 fallos) |
| JSON | JSON corrupto / claves duplicadas | UNKNOWN / FAIL | UNKNOWN / FAIL |

**Ningún caso produce `AUDITORIA=OK`.** El fixture positivo y los negativos usan el mismo `b8.py`: la
diferencia es el contenido del JSON, no el rigor de la comprobación.

### 3.3 B9 — clasificación (D4)

18 casos, **1 PASS (el positivo), 14 UNKNOWN, 3 FAIL, 0 PASS indebidos**.

| Caso | Auditoría | Esperado | Obtenido |
| --- | --- | --- | --- |
| `positivo_16_16_0_0` | 16/16/0/0 + 23 evidencias + `rc_run=0` | PASS (0) | PASS (0) |
| `d4_01` `checks_fail` ausente | `OK` 16/16/–/0 | UNKNOWN | UNKNOWN (4) |
| `d4_02` `checks_fail=None` | `OK` 16/16/None/0 | UNKNOWN | UNKNOWN (4) |
| `d4_03` `checks_fail=cero` | `OK` | UNKNOWN | UNKNOWN (4) |
| `d4_04` `checks_fail=3` | `OK` 16/13/3/0 | FAIL | FAIL (1) |
| `d4_05` `checks_fail=-0` | `OK` | UNKNOWN | UNKNOWN (4) |
| `d4_06` `checks_ok=15` | `OK` | UNKNOWN | UNKNOWN (4) |
| `d4_07` `checks_total=15` | `OK` | UNKNOWN | UNKNOWN (4) |
| `d4_08` `checks_unknown=1` | `OK` | UNKNOWN | UNKNOWN (4) |
| `d4_09` los cuatro contadores ausentes | `OK` | UNKNOWN | UNKNOWN (4) |
| `d4_10` `AUDITORIA=FAIL` con `checks_fail=0` | incoherente | FAIL | FAIL (1) |
| `d4_11` `AUDITORIA=UNKNOWN` con `checks_unknown=0` | incoherente | UNKNOWN | UNKNOWN (4) |
| `d4_12` `AUDITORIA=OK` con `checks_fail=2` | incoherente | FAIL | FAIL (1) |
| `d4_13` sin auditoría | — | UNKNOWN | UNKNOWN (4) |
| `reg_rc_run_uno` | `OK` con `rc_run=1` | UNKNOWN | UNKNOWN (4) |
| `reg_falta_flac_disco` | falta una evidencia | UNKNOWN | UNKNOWN (4) |
| `reg_auditoria_vacia` | fichero vacío | UNKNOWN | UNKNOWN (4) |
| `reg_auditoria_texto_sin_claves` | sin claves | UNKNOWN | UNKNOWN (4) |

El caso `d4_01` es **el defecto D4 exacto**: con `checks_fail` ausente, la versión de R1 lo trataba como
cero (`datos.get("checks_fail") not in ("0", None)`); R2 lo declara `UNKNOWN` y deja constancia en
`motivo=checks_fail no utilizable (ausente)`.

Además, B9 no reescribe `registro/estado_c7.txt`: si existe, aborta con `A-C7-17` (código 17). Es la
misma prueba que en R1 y se mantiene.

---

## 4. Lo que la validación encontró en sí misma (y se corrigió)

La validación de R2 no fue decorativa: encontró tres defectos en el propio borrador de R2, antes de
publicar.

| # | Defecto detectado | Cómo se detectó | Corrección |
| --- | --- | --- | --- |
| 1 | Al reescribir el check 14 se perdió el contraste de `by_alternative` contra el detalle por formato: `by_alternative.B2.FLAC="FAIL"` con `by_format.FLAC.B2.status="PASS"` daba `AUDITORIA=OK` | el negativo `r1_08_agregado_incoherente` devolvía `OK` | se reañadió el contraste celda a celda y `overall_status`; ahora devuelve FAIL |
| 2 | Con el JSON ausente o corrupto, cinco comprobaciones (8, 9, 11, 15, 16) decían `FAIL` en lugar de `UNKNOWN`, contra la regla «ausencia ⇒ UNKNOWN» del protocolo | fixtures de JSON ausente y corrupto | `clasificar()` degrada a `UNKNOWN` cuando el JSON no es utilizable: **FAIL exige un valor presente y contrario** |
| 3 | El detalle de la comprobación 15 filtraba `<object object at 0x…>` al citar un campo ausente | lectura de la salida del caso de JSON ausente | `muestra()` imprime `AUSENTE` |

Los tres casos están en el banco (§3.2) y son reproducibles.

---

## 5. Qué demuestra y qué **no** demuestra este informe

**Demuestra**

- Que los documentos son sintácticamente válidos y coherentes entre sí: 14/14 bloques de shell, 10/10
  cuerpos Python, 16/16 nombres de comprobación, 16/16 nombres canónicos de evidencia en los cuatro
  documentos, 85 precondiciones y 33 abortos coherentes.
- Que la sonda se invoca **una sola vez** y sólo en B7, y que ningún bloque previo la ejecuta.
- Que B0.0 se comporta como exige D1 ante fichero preexistente, enlace, ausencia de `HOME` y error de
  creación: cero lecturas, cero continuación y código conservado.
- Que B8 aplica el contrato auténtico de la candidata por alternativa y rechaza las 44 variantes
  probadas sin producir ningún `AUDITORIA=OK` indebido.
- Que B9 no convierte un contador ausente en cero y que `checks_fail ≠ 0` produce `FAIL`.
- Que existe un fixture positivo completo que supera B8 (16/16) y B9 (PASS) con las mismas reglas.

**No demuestra**

- Que C7 se haya ejecutado: **NOT_EXECUTED**. No hay resultados de Android, ni de `/storage/emulated/0`,
  ni de la sonda.
- Que el comportamiento de Termux/Android coincida con el del sandbox Linux: los `errno`, el FUSE del
  almacenamiento compartido y los permisos reales **no** se han ejercitado.
- Que el fixture positivo coincida con lo que la sonda producirá en el dispositivo: reproduce el
  contrato leído del fuente, no una salida real.
- Que exista ganador entre B1 y B2, ni que PC-02 esté completo, ni que la Fase 0 esté validada.

---

## 6. Reproducción

```sh
# 1) manifiesto del paquete (6 documentos; el propio manifiesto no se incluye)
cd AT01_R6_ANDROID_C7_PREP_R2 && sha256sum -c SHA256SUMS.txt

# 2) sintaxis y compilación de todos los bloques
python3 - <<'PY'
import re, subprocess, tempfile, os
t = open("COMANDOS_TERMUX_C7_PROPUESTOS.md", encoding="utf-8").read()
for i, b in enumerate(re.findall(r"```bash\n(.*?)```", t, re.S), 1):
    f = tempfile.NamedTemporaryFile("w", suffix=".sh", delete=False); f.write(b); f.close()
    assert subprocess.run(["bash", "-n", f.name]).returncode == 0, i
    os.unlink(f.name)
for i, c in enumerate([p.split("\nPY\n")[0] for p in re.split(r"<<'PY'\n", t)[1:]], 1):
    compile(c, "<bloque%d>" % i, "exec")
print("shell y python: OK")
PY

# 3) invocación única de la sonda (debe imprimir 1 y la línea de B7)
grep -c -- '--ejecutar-sonda-fase0' COMANDOS_TERMUX_C7_PROPUESTOS.md
grep -n -- '--ejecutar-sonda-fase0' COMANDOS_TERMUX_C7_PROPUESTOS.md

# 4) plantilla válida y sin resultados anticipados
python3 -c "import json;d=json.load(open('PLANTILLA_RESULTADOS_C7.json'));print(d['estado'],d['clasificacion']['global'],d['declaraciones']['ganador_declarado'])"
```

Las pruebas de comportamiento de B0.0, B8 y B9 requieren **fixtures propios**: se construyen con los
datos de §3, se ejecutan en un directorio temporal y se destruyen al terminar. Este informe no publica
los scripts del banco para que nadie los confunda con evidencia de ejecución en el dispositivo; lo que
se publica es el **resultado** de cada caso, que es reproducible a partir del contrato descrito.

---

## 7. Conclusión

R2 corrige los cinco defectos adjudicados (D1–D5), conserva íntegras las precondiciones de R1 y añade
diez condiciones nuevas sin retirar ninguna. Todas las comprobaciones estáticas y los tres bancos de
pruebas terminan en el valor exigido, con **cero PASS indebidos**. El paquete queda listo para la
auditoría de Cris, **no** para ejecutar C7: la ejecución sigue pendiente de auditoría independiente,
adjudicación explícita y autorización expresa del usuario.
