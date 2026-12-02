# AT-01-R6-ANDROID-C7-PREP-R2 — Preparación documental de PC-02 R6 / C7 (segunda revisión correctiva)

**Estado: preparación. C7 NO se ha ejecutado.** Este paquete corrige los defectos que la auditoría de
Cris adjudicó sobre `AT01_R6_ANDROID_C7_PREP_R1/` (publicado en `60d2766`). Contiene protocolo,
comandos, matriz, plantilla vacía, informe de validación estática y manifiesto. **Nada aquí se ha
ejecutado** en Termux ni en Android: no se ha lanzado la sonda, no se ha creado ningún WAV ni FLAC, no
se ha accedido a `/storage/emulated/0`.

| Dato | Valor |
| --- | --- |
| Paquete | `AT01_R6_ANDROID_C7_PREP_R2/` |
| Revisión anterior | `AT01_R6_ANDROID_C7_PREP_R1/` (commit `60d27668b31aa265833ac9b2b69f9c51961974f6`) |
| Base documental de R2 | commit `60d27668b31aa265833ac9b2b69f9c51961974f6` |
| Paquete original (R0) | `AT01_R6_ANDROID_C7_PREP/` (commit `bef76dc3bd1d9161a03aad86386e6012456cbef0`) |
| Candidata de referencia | `AT01_R6/candidata/sonda_pc02_soundfile_io_at01r6.py` |
| Versión | `1.5.2-at01r6` |
| SHA-256 esperado | `cef96275a0f644549cb7412169e3986c699c034f5b4acfaf62f54b856044709f` |
| Git blob esperado | `b986cf3d8c04349bd1128c85fd68ef16e2df0a56` |
| Dominio a evaluar | `android_compartido` = `/storage/emulated/0` |
| Dominio que **no** se repite | `termux_privado` (ya evaluado en R6-C6 → PASS, commit `b9c5b9e`) |
| `android_compartido` | **NOT_EXECUTED** |

---

## 1. Qué corrige R2

R1 conservaba precondiciones y abortos de R0, pero su validación estática dejó pasar cinco defectos
bloqueantes. R2 **no** relaja ninguna precondición: **endurece** B0.0, B8 y B9 y añade el banco de
pruebas que demuestra el endurecimiento.

| Defecto adjudicado | Corrección en R2 | Precondiciones | Dónde se ve |
| --- | --- | --- | --- |
| **D1** B0.0 ocultaba el código de salida: el `cat` de revisión y otros comandos posteriores al heredoc podían enmascarar el `rc` real y se leía la configuración tras un fallo de creación | `rc=$?` en la línea **inmediatamente** posterior al heredoc, `exit "$rc"` sin transformar el código, y ninguna lectura (`cat`/`read`/`source`) antes de ese `exit`; el `cat` de revisión queda **después** del `exit` y por tanto sólo se alcanza si la creación fue correcta | P-76 | §B0.0, reglas 1–6 |
| **D2** B8 imponía un único `close_states` a las dos alternativas: exigía `rt_trunc` a B2 (que no lo tiene) y no verificaba el conjunto exacto de cada una | contrato leído de la candidata R6: B1 = `{r1, r2, rt_trunc, anchor}`; B2 = `{q1, q2, anchor}`; conjunto de claves **exacto** (falta o sobra ⇒ FAIL), todos en `CLOSED_CONFIRMED`/`NOT_ENTERED`, `anchor` obligado a `CLOSED_CONFIRMED`; `close_states` ausente ⇒ UNKNOWN | P-77, P-78 | §B8 check 14 |
| **D3** B8 no verificaba integridad PCM ni fases por alternativa, y `teardown_errors` podía faltar sin penalización | `max_abs_diff_reader1/2` presentes, numéricos, finitos y **exactamente** `0.0`; `partial_read_reassembly_exercised` obligatorio y `true` en B1 y **ajeno** a B2; fases con conjunto exacto por alternativa (`truncation_detection` = `OK` en B1 y `VALIDATED_BY_ANCHOR_STAMP_WINDOW` en B2); `teardown_errors` lista vacía (ausente ⇒ UNKNOWN) | P-79, P-80, P-81 | §B8 checks 10 y 14 |
| **D4** B9 aceptaba `checks_fail` ausente como cero (`None ≈ 0`) | los cuatro contadores son obligatorios y se leen como enteros estrictos: ausente, vacío, `null`/`None` o no numérico ⇒ UNKNOWN; `checks_fail ≠ 0` ⇒ **FAIL** confirmado; `checks_total=16`, `checks_ok=16`, `checks_unknown=0` exigidos y contrastados con el valor declarado de `AUDITORIA` | P-82, P-83, P-84 | §B9 |
| **D5** no existía fixture positivo derivado del contrato: las pruebas sólo demostraban rechazos | fixture positivo completo (B1 y B2 con su contrato propio, fases, cierres, PCM y evidencias) que supera B8 16/16 y B9 con PASS, sin relajar reglas; se documenta qué campo es de la candidata y cuál es metadato del protocolo | P-85 (agregado por formato) | §5 del informe |

El detalle condición a condición está en
[`MATRIZ_PRECONDICIONES_Y_ABORTO_C7.md`](MATRIZ_PRECONDICIONES_Y_ABORTO_C7.md) §2 y §2bis.

**Lo que R2 no hace:** no añade ni retira condiciones de aborto (siguen siendo 33), no rebaja ninguna
precondición de R1 y no convierte ningún `UNKNOWN` en `PASS`.

---

## 2. Documentos

| Documento | Contenido |
| --- | --- |
| [`PROTOCOLO_PC02_R6_C7_ANDROID_COMPARTIDO.md`](PROTOCOLO_PC02_R6_C7_ANDROID_COMPARTIDO.md) | objetivo, contrato verificado de la candidata (esquema real del JSON, cierres y fases por alternativa), arquitectura de sesión, evidencias canónicas, seguridad del FUSE, captura sin `PIPESTATUS`, barrera, auditoría, clasificación y no-afirmaciones |
| [`COMANDOS_TERMUX_C7_PROPUESTOS.md`](COMANDOS_TERMUX_C7_PROPUESTOS.md) | bloques B0.0, B0–B9 completos y ordenados; configuración con creación exclusiva y propagación del código, preflight, planificación, ejecución futura bloqueada y auditoría posterior |
| [`MATRIZ_PRECONDICIONES_Y_ABORTO_C7.md`](MATRIZ_PRECONDICIONES_Y_ABORTO_C7.md) | 85 precondiciones con evidencia, éxito, error, aborto y clasificación; 33 condiciones de aborto; cambios de R1 y de R2; límites |
| [`PLANTILLA_RESULTADOS_C7.json`](PLANTILLA_RESULTADOS_C7.json) | plantilla **sin resultados**: todo `null`, estado `PENDIENTE`, 16 comprobaciones con sus nombres canónicos, 25 evidencias declaradas y el mapa de procedencia de cada campo |
| [`INFORME_VALIDACION_ESTATICA_C7.md`](INFORME_VALIDACION_ESTATICA_C7.md) | comprobaciones estáticas y banco de pruebas (B0.0, B8 y B9), con trazabilidad defecto → corrección → precondición → aborto → prueba negativa → prueba positiva → evidencia |
| [`SHA256SUMS.txt`](SHA256SUMS.txt) | SHA-256 de los otros seis documentos del paquete (no se incluye a sí mismo) |

---

## 3. Orden de ejecución (cuando se autorice)

| Fase | Bloques | Ejecuta la sonda | Toca el compartido |
| --- | --- | --- | --- |
| Configuración | B0.0 | no | no |
| Preparación | B0, B1, B2 | no | no |
| Preflight | B3, B4, B5 | no | sí (crear y leer) |
| Planificación | B6 (`--plan`) | no | no |
| **Ejecución** | **B7** | **sí** (barrera `C7_AUTORIZADO=SI`) | sí |
| Auditoría | B8 | no | sólo lectura |
| Clasificación | B9 | no | no |

**Condición de entrada a B7:** auditoría de Cris sobre este protocolo, adjudicación explícita y
autorización expresa del usuario. Sin eso, B7 no se ejecuta (código 90). Y aunque se escriba la
variable, B7 **tampoco** invoca la sonda si la barrera de precondiciones no está en `PASS`.

**B0.0 se ejecuta una sola vez y a mano.** Si la configuración ya existe, el bloque aborta con
`A-C7-30` (código 30): no la lee, no la sobrescribe, no la borra y no continúa. No hay forma de
«repararla» desde el paquete; se revisa a mano.

---

## 4. Decisiones de diseño que conviene revisar

1. **Nomenclatura.** En R6, «C7» = ejecución en **compartido**. En `PC02_ANDROID_PREP_01/` esa
   operación se llamaba **C8** y «C7» era el **sellado**. Se documenta el mapeo y no se mezclan.
2. **Una única invocación de la sonda.** Está en B7 y sólo ahí (línea 1397 del fichero de comandos).
   El protocolo describe el patrón de captura con un marcador (`$ARGV_SONDA`) para no duplicar la
   invocación textual. El informe de validación estática publica el recuento exacto.
3. **Sin `PIPESTATUS` por construcción.** No hay tuberías al invocar la sonda: redirección a ficheros
   y `$?` inmediato, capturado en la línea siguiente al comando.
4. **Sin `set -e` en ningún bloque.** Cada paso comprueba su código y aborta con su condición. Las
   invocaciones van en subshell, así que ninguna opción de shell sobrevive al bloque.
5. **Creación exclusiva en todo.** Configuración, registros, auxiliares y clasificación se crean con
   `O_CREAT|O_EXCL`/`noclobber`; si existe, se aborta sin leer ni sobrescribir.
6. **El contrato no se inventa: se lee de la candidata.** Los conjuntos de cierres y el valor esperado
   de cada fase salen de `1.5.2-at01r6`, no de un fixture. B2 no tiene `rt_trunc` ni
   `partial_read_reassembly_exercised`, y el protocolo no se los exige.
7. **Sólo `--dir-compartido`.** El dominio privado no se repite: la sonda marcará
   `termux_privado: NOT_EXECUTED`, que es lo **esperado**, no un fallo.
8. **El esquema no trae `sha256` por artefacto.** B8 **mide** el hash de cada fichero y lo registra;
   no compara contra un campo inexistente.
9. **Errores de acceso ≠ ausencia.** Cada operación del compartido registra su `errno` y se clasifica
   por separado; una comprobación que no concluye es `UNKNOWN`, nunca PASS.
10. **Ausente, nulo y cero son estados distintos.** Un campo que falta no vale como cero, como lista
    vacía ni como `true`. Vale `UNKNOWN`. Está aplicado en los contadores de B9 y en los campos de B8.
11. **Identidad inode ≠ exclusividad; `fsync` ≠ durabilidad; `C7_AUTORIZADO` ≠ autorización.** Se
    declaran como límites explícitos, no como garantías.

---

## 5. Qué NO hace este paquete

- No ejecuta la sonda, ni C7, ni pruebas en Android, ni crea WAV/FLAC, ni procesa audio.
- No accede al almacenamiento compartido ni al privado del dispositivo.
- No modifica la candidata R6, R4, R5, R6-C6, `PC02_ANDROID_PREP_01/`, el paquete R0 ni R1.
- No declara ganador B1/B2 (`winner_declarado: null`).
- No declara PC-02 completo ni Fase 0 validada.
- No toca `main`, no hace merge ni integración.

---

## 6. Cómo revisar (sin ejecutar nada)

```sh
cd AT01_R6_ANDROID_C7_PREP_R2
sha256sum -c SHA256SUMS.txt
python3 -c "import json;d=json.load(open('PLANTILLA_RESULTADOS_C7.json'));print(d['estado'],d['clasificacion']['global'],d['declaraciones']['ganador_declarado'])"
```

Debe imprimir `PENDIENTE PENDIENTE None` y `OK` en las seis líneas del manifiesto. Las comprobaciones
estáticas y el banco de pruebas completo (B0.0 preexistente, B8 positivo y negativos, B9 contadores e
invocación única de la sonda) están en
[`INFORME_VALIDACION_ESTATICA_C7.md`](INFORME_VALIDACION_ESTATICA_C7.md), con el comando de cada una y
su resultado.

---

## 7. Condición de cierre de esta preparación

El paquete queda cerrado al publicarse en la rama autorizada. Esta misión **no** ejecuta C7, **no**
prepara una ejecución real y **no** realiza ninguna operación en el dispositivo. La ejecución queda
pendiente de: (1) auditoría independiente de Cris sobre este paquete; (2) adjudicación explícita de
aceptación; (3) autorización expresa posterior del usuario.
