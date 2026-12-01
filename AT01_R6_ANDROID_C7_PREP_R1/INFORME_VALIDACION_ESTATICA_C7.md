# Informe de validación estática — PC-02 R6 / C7 — R1

**Naturaleza:** validación **estática y documental**. No se ha ejecutado la sonda, ni ningún bloque
de Termux, ni B1/B2, ni pruebas en Android, ni se ha accedido a `/storage/emulated/0`. No se ha creado
ningún WAV ni FLAC. **No se declara ningún PASS de Android.**

**Objeto validado:** los documentos de `AT01_R6_ANDROID_C7_PREP_R1/` — protocolo, comandos, matriz,
plantilla y su coherencia mutua.

**Método:** extracción automática de los bloques de código de los comandos, comprobación de sintaxis
(`bash -n`, compilación de los cuerpos python), análisis de texto para las prohibiciones, validación
JSON, y ejecución de las piezas de auditoría y clasificación (B7, B8, B9) **contra árboles de sesión
sintéticos y desechables en `/tmp`**, nunca contra un dispositivo.

> **Aviso sobre los datos sintéticos.** Los árboles de `/tmp` usados en §5 son datos de prueba
> generados para verificar que el auditor acepta lo correcto y **rechaza** lo incorrecto. No se
> publican, no forman parte de ninguna evidencia y **no acreditan nada** sobre Android, Termux ni la
> candidata. En particular, el caso etiquetado `good` **no** es un PASS de C7: sólo demuestra que el
> código de B8 produce `AUDITORIA=OK` cuando **todos** los campos están presentes y coinciden con el
> disco, en un árbol ficticio.

---

## 1. Resumen

| Comprobación | Resultado |
| --- | --- |
| Sintaxis de los 14 bloques `bash` | **14/14 OK** |
| Compilación de los 11 cuerpos `python` embebidos | **11/11 OK** |
| Invocaciones de la sonda en el paquete | **1**, ejecutable, en B7 |
| Órdenes destructivas en los bloques de código | **0** |
| `PIPESTATUS` en los bloques de código | **0** |
| `set -e` en los bloques de código | **0** |
| Precondiciones / condiciones de aborto | **75 / 33**, sin huecos |
| Nombres de evidencia coincidentes (protocolo, comandos, matriz, plantilla) | **16/16** |
| Plantilla JSON | válida, `estado=PENDIENTE`, `winner=null`, **0** valores de resultado |
| Pruebas de comportamiento de B7 / B8 / B9 | **11/11**, **22/22**, **9/9** |

---

## 2. Comprobaciones obligatorias (punto 6 de la misión)

Cada fila indica qué se comprobó, con qué y con qué resultado.

| # | Comprobación exigida | Cómo se comprobó | Resultado |
| --- | --- | --- | --- |
| 1 | Ningún bloque previo a B7 invoca la sonda | recuento de la invocación en los bloques 1…8 (B0.0, B0, B1, B2, B3, B4, B5, B6) | **0 ocurrencias** |
| 2 | Exactamente una invocación textual y funcional | recuento del literal completo en los seis documentos y localización del bloque | **1 en todo el paquete**, en el bloque bash #9 (B7); 0 en el resto |
| 3 | B7 no avanza si falla una precondición | pruebas §5.1 (registro ausente, registro en `FAIL`, sesión ajena, hash de evidencia distinto, `json/` sucio, salida previa, destino con entradas, plan incoherente, candidata alterada, configuración ausente) y orden de líneas del bloque | **11/11 rechazos correctos**; la barrera se evalúa **antes** del aborto, y el aborto **antes** de crear salidas y de invocar |
| 4 | B8 no acepta `rc_run != 0` | prueba con `rc_run=1` | `AUDITORIA=**FAIL**`, salida 1 |
| 5 | B8 rechaza campos obligatorios ausentes | pruebas sin `status`, sin `h3_destination_validation`, con `status=null`, con `json_out.written=false` | **UNKNOWN** en los cuatro casos |
| 6 | B8 exige los artefactos esperados y sus hashes | pruebas con artefacto extra en el JSON, artefacto ausente en el JSON, fichero ausente en disco, tamaño distinto | **FAIL** en los cuatro casos |
| 7 | B9 no declara PASS con auditoría `UNKNOWN` o `FAIL` | pruebas con `AUDITORIA=FAIL`, `AUDITORIA=UNKNOWN`, `AUDITORIA=OK` con 15/16, sin auditoría, con evidencia ausente, con `rc_run=1` | **UNKNOWN/FAIL** en los seis casos; PASS sólo con 16/16, 0 fallos, 0 desconocidos, `rc_run=0` y evidencias completas |
| 8 | No hay redirecciones destructivas sobre configuración o evidencia | inventario de las 16 líneas con `>` en los bloques de código | 9 a `/dev/null`, 2 creaciones con `noclobber`, 2 salidas a ficheros **creados vacíos por el propio bloque**, 1 comparación python, 2 comentarios. **0** sobre la configuración de rutas |
| 9 | No hay órdenes de borrado, vaciado, truncado ni renombrado | búsqueda de los verbos destructivos (patrón escrito con clase de caracteres para no auto-detectarse) en los bloques de código | **0 líneas**; `-delete`: **0** |
| 10 | No se usa `PIPESTATUS` | recuento en los bloques de código | **0**; las 8 menciones del paquete son prohibiciones explícitas en prosa |
| 11 | No se repite el dominio privado | recuento de la opción del dominio privado en los bloques de código y revisión de la línea de invocación | **0 en código**; 1 mención descriptiva en la lista de opciones del protocolo; la invocación **no** la pasa |
| 12 | No se afirma que la identidad inode equivalga a exclusividad | revisión manual de las 15 menciones de «exclusividad» en los seis documentos | todas son **negaciones**, **límites** o entradas de la lista `no_afirmar`; la evidencia de B5 registra `exclusividad_frente_a_terceros=NO_DEMOSTRADA` y `identidad_inode_es_exclusividad=False` |
| 13 | No se afirma durabilidad universal por `fsync` | revisión de las 9 menciones de `fsync`/«durabilidad» | todas declaran el límite; ninguna afirma durabilidad del compartido |
| 14 | Coherencia de nombres de evidencia en protocolo, comandos, matriz y plantilla | comparación de los 16 nombres canónicos en los cuatro documentos | **16/16 presentes en los cuatro**; los registros `control/bloques/B1…B9.txt` están declarados en la plantilla y citados en los comandos |

---

## 3. Comprobaciones complementarias

| Comprobación | Resultado |
| --- | --- |
| Sintaxis `bash -n` de cada bloque, incluidos los que contienen heredocs | 14 bloques, **0 errores** |
| Compilación de los 11 cuerpos python (incluido el del bloque B1, declarado en la línea de invocación) | **0 errores** |
| `set +e` explícito al inicio de cada bloque | 13 ocurrencias; ningún bloque activa `set -e` |
| Invocaciones encapsuladas en subshell | 2 (B6 para el plan, B7 para la sonda) |
| Redirecciones `>` sobre ficheros preexistentes | **0**; todas las escrituras usan `O_EXCL`, `noclobber` o van a ficheros creados vacíos por el mismo bloque |
| Cobertura de precondiciones | 75 filas únicas, **sin huecos** (`P-01`…`P-75`) |
| Condiciones de aborto | 33 definidas y únicas (`A-C7-00`…`A-C7-32`); 4 heredadas de R0 quedan **reservadas** y así se documenta (`A-C7-14`, `A-C7-18`, `A-C7-19`, `A-C7-20`) |
| Abortos citados en los comandos que no existan en la matriz | **ninguno** |
| Valores `PASS`/`FAIL` en la plantilla | **0** fuera de `clasificacion.posibles` (que es la lista de resultados posibles, no un resultado) |
| Estructura de la plantilla | 16 comprobaciones declaradas, 25 evidencias, `ganador_declarado=null`, `android_compartido=NOT_EXECUTED` |

---

## 4. Revisión del contrato de la candidata

Se releyó `AT01_R6/candidata/sonda_pc02_soundfile_io_at01r6.py` (SHA-256 `cef96275…709f`) sin
ejecutarla, para que el protocolo describa el esquema **real** del informe. Comprobado:

- `--plan` devuelve `status=NOT_EXECUTED` y las claves `probe_id`, `probe_name`, `probe_version`,
  `candidate_provenance`, `platform`, `purpose`, `operations_if_authorized`, `h3_anchor`.
- El informe de ejecución trae `json_out` (con `written`) y `locations.{termux_privado,
  android_compartido}`; sin dominio privado, `termux_privado` queda `{"status": "NOT_EXECUTED"}`.
- `h3_destination_validation` usa `destination_identity_confirmed` y `empty_dir_confirmed`
  —**no** `destino_*`—, más `anchor_*`, `opath_used_for_traversal`, `descriptors_closed`, `limits`.
- `generated_artifacts` trae `kind`, `path`, `identity_confirmed`, `st_dev`, `st_ino`, `size_bytes`,
  `write_complete` —**sin `sha256`**—, por lo que B8 **mide** el hash y lo registra como medición
  propia en lugar de compararlo con un campo inexistente.
- No existe bloque `teardown` de nivel superior: el teardown se audita por alternativa
  (`teardown_errors`, `close_states`) con los estados `NOT_ENTERED`…`CLOSED_CONFIRMED`.
- Código de salida: `0` sólo con `status=PASS`; `1` en cualquier otro caso ejecutado.

Estas comprobaciones **corrigen** suposiciones de R0 (que B8 buscaba `destino_*` y daba por hecha la
presencia de `sha256` en los artefactos).

---

## 5. Pruebas de comportamiento (datos sintéticos, `/tmp`, no publicados)

### 5.1 Barrera B7 — 11/11

| Caso | Entrada | Resultado esperado | Obtenido |
| --- | --- | --- | --- |
| sesión coherente | seis registros `PASS`, hashes correctos, destino vacío | barrera `PASS`, salida 0 | `PASS`, 0 |
| registro ausente | falta `control/bloques/B4.txt` | `A-C7-31` (31) | 31 |
| registro en `FAIL` | `B2` con `estado=FAIL` | 31 | 31 |
| sesión ajena | registro con `sesion` distinta | 31 | 31 |
| hash de evidencia alterado | `B3` con SHA-256 inventado | `A-C7-32` (32) | 32 |
| `json/` con restos | fichero en `json/` | `A-C7-15` (15) | 15 |
| salida previa | `logs/run.txt` existente | 15 | 15 |
| destino con entradas | fichero dentro del destino | `A-C7-12` (12) | 12 |
| plan incoherente | `status=PASS` en el plan | `A-C7-13` (13) | 13 |
| candidata alterada | SHA-256 distinto del acreditado | `A-C7-03` (3) | 3 |
| configuración ausente | sin fichero de rutas | `A-C7-01` (1) | 1 |

### 5.2 Auditoría B8 — 22/22

| Caso | Resultado esperado | Obtenido |
| --- | --- | --- |
| estructura completa y coherente (árbol ficticio) | `OK` (0) | `OK` (0) |
| `rc_run=1` | `FAIL` (1) | `FAIL` (1) |
| `status` ausente | `UNKNOWN` (4) | `UNKNOWN` (4) |
| `status=null` | `UNKNOWN` | `UNKNOWN` |
| `probe_version` distinta | `FAIL` | `FAIL` |
| `cross_check_max_abs_diff=0.5` | `FAIL` | `FAIL` |
| `winner_declared="B1"` | `FAIL` | `FAIL` |
| `teardown_errors` no vacío | `FAIL` | `FAIL` |
| artefacto extra en el JSON | `FAIL` | `FAIL` |
| artefacto ausente en el JSON | `FAIL` | `FAIL` |
| fichero ausente en disco | `FAIL` | `FAIL` |
| tamaño distinto del JSON | `FAIL` | `FAIL` |
| `termux_privado.status="PASS"` | `FAIL` | `FAIL` |
| `root_slash_used=true` | `FAIL` | `FAIL` |
| `limits=[]` | `FAIL` | `FAIL` |
| `cleanup_policy` distinta | `FAIL` | `FAIL` |
| `sealed_sha256` no hexadecimal de 64 | `FAIL` | `FAIL` |
| `close_states` incompleto | `FAIL` | `FAIL` |
| `by_alternative.B1` no `PASS` | `FAIL` | `FAIL` |
| `json_out.written=false` | `UNKNOWN` | `UNKNOWN` |
| `h3_destination_validation` ausente | `UNKNOWN` | `UNKNOWN` |
| `termux_privado` con claves extra | `OK` con aviso (no es fallo) | `OK` (0) |

### 5.3 Clasificación B9 — 9/9

| Caso | Resultado esperado | Obtenido |
| --- | --- | --- |
| auditoría `OK` 16/16, `rc_run=0`, 23 evidencias | `PASS` (0) | `PASS` (0) |
| auditoría `FAIL` | `FAIL` (1) | `FAIL` (1) |
| auditoría `UNKNOWN` | `UNKNOWN` (4) | `UNKNOWN` (4) |
| `AUDITORIA=OK` con `checks_ok=15` | `UNKNOWN` | `UNKNOWN` |
| `AUDITORIA=OK` con una evidencia ausente | `UNKNOWN` | `UNKNOWN` |
| `AUDITORIA=OK` con `rc_run=1` | `UNKNOWN` | `UNKNOWN` |
| sin fichero de auditoría | `UNKNOWN` | `UNKNOWN` |
| `estado_c7.txt` ya existente | no se reescribe, salida 17 | 17, fichero intacto |
| `run_err.txt` y `plan_err.txt` vacíos (stderr legítimamente vacío) | `PASS` | `PASS` (0) |

### 5.4 Preflight B3 / B4 / B5 en este Linux (comportamiento ante fallo, no evidencia)

| Bloque | Condición simulada | Resultado |
| --- | --- | --- |
| B5 | `/storage/emulated/0` inexistente en el entorno de validación | `raiz_lstat=errno=2(ENOENT)`, `raiz_clasificacion=FAIL_AUSENTE`, `aborto=A-C7-09`, salida 9, `destino_creado=False`. **No** se escribe «sin permisos» ni se crea nada |
| B3 | `getprop` inexistente (no hay Android aquí) | `prop_android_sdk_estado=AUSENTE_COMANDO`, `aborto=A-C7-21`, salida 21. **No** se acepta un valor vacío como identificación |
| B4 | `numpy`, `cffi` y `soundfile` ausentes en el intérprete de validación | tres `fallo=A-C7-08`, `aborto=A-C7-08`, salida 8, `libsndfile=NO_VERIFICABLE`. **No** se imprime `B4=OK` |

Estos tres casos confirman que los bloques **distinguen** fallo de comando, ausencia, valor inválido y
error de acceso, y que **abortan** en lugar de declarar OK. Nada de esto es evidencia de Android.

---

## 6. Defectos encontrados durante esta validación (y corregidos antes de publicar)

La validación no fue decorativa: encontró tres defectos reales en el borrador de R1.

| # | Defecto | Cómo se detectó | Corrección |
| --- | --- | --- | --- |
| 1 | `emit()` de B8 estaba definido con dos argumentos obligatorios y `check()` lo llamaba con uno | primera ejecución de la auditoría contra el árbol sintético: `TypeError` | firma `emit(clave, valor=None)`; se admiten líneas sin `clave=valor` |
| 2 | B9 daba `PASS` con `AUDITORIA=OK` aunque `checks_ok` fuese 15: sólo comprobaba `checks_total` | prueba `OK_incompleto` → devolvía `PASS` | B9 exige además `checks_ok=16`, `checks_fail=0`, `checks_unknown=0` y `rc_run=0` |
| 3 | B9 habría clasificado `UNKNOWN` una ejecución correcta cuyo `stderr` fuese vacío (fichero de 0 bytes) | revisión de la lista de evidencias + prueba `stderr_vacio` | `regular(…, permite_vacio=True)` para `logs/run_err.txt` y `logs/plan_err.txt`; el resto sigue exigiendo contenido |

Los tres quedan cerrados en los documentos publicados, y las pruebas §5 se ejecutaron **después** de
las correcciones.

---

## 7. Reproducibilidad

Todo lo anterior se reproduce sin tocar un dispositivo:

```sh
cd AT01_R6_ANDROID_C7_PREP_R1

# JSON válido, plantilla vacía y sin ganador
python3 -c "import json;d=json.load(open('PLANTILLA_RESULTADOS_C7.json'));\
print(d['estado'],d['clasificacion']['global'],d['declaraciones']['ganador_declarado'],len(d['evidencias_esperadas']),len(d['auditoria']['checks']))"

# Una sola invocación de la sonda en todo el paquete (patrón con clase de caracteres:
# así el propio comando no se cuenta a sí mismo)
grep -rn -- '--ejecutar[-]sonda-fase0' . | wc -l      # debe dar 1

# Ningún bloque activa set -e
python3 - <<'PY'
import re
t = open("COMANDOS_TERMUX_C7_PROPUESTOS.md", encoding="utf-8").read()
codigo = "\n".join(re.findall(r"```bash\n(.*?)```", t, re.S))
print("set -e:", len(re.findall(r"(?m)^\s*set -e\s*$", codigo)))
print("PIPESTATUS:", codigo.count("PIPE" + "STATUS"))
PY
```

Para las pruebas de comportamiento basta extraer los cuerpos python de los heredocs del bloque
correspondiente y ejecutarlos contra un árbol de sesión ficticio; los comandos concretos se omiten
aquí porque su único fin es probar el auditor, no producir evidencia.

---

## 8. Límites de esta validación

1. **No sustituye a la auditoría de Cris.** Comprueba coherencia interna y comportamiento del código
   de auditoría; no adjudica nada.
2. **No acredita Android.** `getprop`, FUSE, `/storage/emulated/0`, `O_DIRECTORY`, `O_NOFOLLOW`,
   `scandir` sobre el compartido y el comportamiento de `soundfile` sólo se podrán observar en la
   ejecución autorizada.
3. **La semántica de los datos sintéticos es ficticia.** Que B8 acepte un árbol coherente no dice
   nada del árbol que producirá la sonda; sólo prueba que el auditor no aprueba lo incompleto.
4. **Los límites del protocolo siguen vigentes**: TOCTOU, mismo UID, terceros, identidad inode sin
   exclusividad, `fsync` sin durabilidad universal y la barrera `C7_AUTORIZADO` como protección
   accidental, no como autorización verificable.

---

## 9. Conclusión

El paquete es **internamente coherente, sintácticamente válido y estáticamente verificado** contra las
comprobaciones exigidas. **C7 sigue `NOT_EXECUTED`**: no se ha ejecutado la sonda, no se ha accedido
al dispositivo y no se declara ningún resultado de `android_compartido`.

La ejecución queda pendiente de: (1) auditoría independiente de Cris sobre este paquete; (2)
adjudicación explícita de aceptación; (3) autorización expresa posterior del usuario.
