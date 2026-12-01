# AT-01-R6-ANDROID-C7-PREP-R1 — Preparación documental de PC-02 R6 / C7 (revisión correctiva)

**Estado: preparación. C7 NO se ha ejecutado.** Este paquete es la revisión correctiva del paquete
`AT01_R6_ANDROID_C7_PREP/` (R0) tras la auditoría de Cris. Contiene protocolo, comandos, matriz,
plantilla vacía, informe de validación estática y manifiesto. **Nada aquí se ha ejecutado** en Termux
ni en Android: no se ha lanzado la sonda, no se ha creado ningún WAV ni FLAC, no se ha accedido a
`/storage/emulated/0`.

| Dato | Valor |
| --- | --- |
| Paquete | `AT01_R6_ANDROID_C7_PREP_R1/` |
| Candidata de referencia | `AT01_R6/candidata/sonda_pc02_soundfile_io_at01r6.py` |
| Versión | `1.5.2-at01r6` |
| SHA-256 esperado | `cef96275a0f644549cb7412169e3986c699c034f5b4acfaf62f54b856044709f` |
| Git blob esperado | `b986cf3d8c04349bd1128c85fd68ef16e2df0a56` |
| Dominio a evaluar | `android_compartido` = `/storage/emulated/0` |
| Dominio que **no** se repite | `termux_privado` (ya evaluado en R6-C6 → PASS, commit `b9c5b9e`) |
| Base documental | commit `bef76dc3bd1d9161a03aad86386e6012456cbef0` |
| `android_compartido` | **NOT_EXECUTED** |

---

## 1. Qué corrige R1

| Defecto auditado | Corrección aplicada | Dónde se ve |
| --- | --- | --- |
| D1 sobrescritura potencial de la configuración en B0.0 | creación con `O_CREAT\|O_EXCL\|O_NOFOLLOW`, `umask 077`, modo `0600`, relectura comparada byte a byte, aborto sin leer ni tocar si ya existe | §B0.0, P-45…P-47 |
| D2 falsos positivos en B3 | `getprop` con tres estados separados (comando inutilizable / valor ausente o inválido / valor correcto) y validación de formato; arquitectura y UID con su propio código | §B3, P-49…P-52, A-C7-21…23 |
| D2 falsos positivos en B4 | tres dependencias obligatorias con aborto; `O_DIRECTORY` y `O_NOFOLLOW` obligatorias y separadas; `B4=OK` sólo si no hubo ningún fallo; prohibido inferir B1/B2 de una importación | §B4, P-53…P-57, A-C7-24 |
| D2 falsos positivos en B5 | `errno` por operación y siete clasificaciones separadas; `UNKNOWN` o aborto cuando no se puede concluir; sin ficheros de prueba en el destino; sin afirmar exclusividad | §B5, P-58…P-61, A-C7-25…28 |
| D3 estado de shell y auxiliares en B6 | ningún `set -e` en el paquete, invocación en subshell, tres auxiliares creados en exclusiva, verificación explícita de rc/JSON/versión/`NOT_EXECUTED` | §B6, P-62…P-65, A-C7-29…30 |
| D4 barreras insuficientes en B7 | registros de bloque con SHA-256 por evidencia, reacreditación de la candidata, re-verificación en vivo de B0, `json/` vacío, sin salidas previas, destino idéntico y vacío | §B7, P-66…P-69, A-C7-31…32 |
| D5 auditoría incompleta en B8 | 16 comprobaciones estrictas; campo ausente ⇒ `UNKNOWN`; `null`/lista vacía/clave inexistente nunca favorables; artefactos contrastados contra el disco | §B8, P-70…P-74 |
| D6 clasificación incompleta en B9 | clasificación en python (no `grep`) con auditoría 16/16, `rc_run=0` y evidencias completas; nunca PASS por existir un JSON | §B9, P-75 |

El detalle condición a condición está en
[`MATRIZ_PRECONDICIONES_Y_ABORTO_C7.md`](MATRIZ_PRECONDICIONES_Y_ABORTO_C7.md) §2.

---

## 2. Documentos

| Documento | Contenido |
| --- | --- |
| [`PROTOCOLO_PC02_R6_C7_ANDROID_COMPARTIDO.md`](PROTOCOLO_PC02_R6_C7_ANDROID_COMPARTIDO.md) | objetivo, contrato verificado de la candidata (esquema real del JSON), arquitectura de sesión, evidencias canónicas, fases, seguridad del FUSE, captura sin `PIPESTATUS`, barrera, auditoría, clasificación y no-afirmaciones |
| [`COMANDOS_TERMUX_C7_PROPUESTOS.md`](COMANDOS_TERMUX_C7_PROPUESTOS.md) | bloques B0.0, B0–B9 completos y ordenados; preparación, preflight, planificación, ejecución futura bloqueada y auditoría posterior |
| [`MATRIZ_PRECONDICIONES_Y_ABORTO_C7.md`](MATRIZ_PRECONDICIONES_Y_ABORTO_C7.md) | 75 precondiciones con evidencia, éxito, error, aborto y clasificación; 33 condiciones de aborto; cambios respecto a R0; límites |
| [`PLANTILLA_RESULTADOS_C7.json`](PLANTILLA_RESULTADOS_C7.json) | plantilla **sin resultados**: todo `null`, estado `PENDIENTE`, 16 comprobaciones y 25 evidencias declaradas |
| [`INFORME_VALIDACION_ESTATICA_C7.md`](INFORME_VALIDACION_ESTATICA_C7.md) | resultado de las comprobaciones estáticas obligatorias, con los comandos reproducibles y sus salidas |
| [`SHA256SUMS.txt`](SHA256SUMS.txt) | SHA-256 de los otros seis documentos del paquete: README, protocolo, comandos, matriz, plantilla e informe de validación estática (no se incluye a sí mismo) |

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

---

## 4. Decisiones de diseño que conviene revisar

1. **Nomenclatura.** En R6, «C7» = ejecución en **compartido**. En `PC02_ANDROID_PREP_01/` esa
   operación se llamaba **C8** y «C7» era el **sellado**. Se documenta el mapeo y no se mezclan.
2. **Una única invocación de la sonda.** Está en B7 y sólo ahí. El protocolo describe el patrón de
   captura con un marcador (`$ARGV_SONDA`) para no duplicar la invocación textual. El informe de
   validación estática lo comprueba y publica el recuento exacto.
3. **Sin `PIPESTATUS` por construcción.** No hay tuberías al invocar la sonda: redirección a ficheros
   y `$?` inmediato. La clase de defecto H-02 no puede reproducirse.
4. **Sin `set -e` en ningún bloque.** Cada paso comprueba su código y aborta con su condición. Las
   invocaciones van en subshell, así que ninguna opción de shell sobrevive al bloque.
5. **Creación exclusiva en todo.** Configuración, registros, auxiliares y clasificación se crean con
   `O_CREAT|O_EXCL`/`noclobber`; si existe, se aborta sin leer ni sobrescribir.
6. **Sólo `--dir-compartido`.** El dominio privado no se repite: la sonda marcará
   `termux_privado: NOT_EXECUTED`, que es lo **esperado**, no un fallo.
7. **El esquema no trae `sha256` por artefacto.** B8 **mide** el hash de cada fichero y lo registra;
   no compara contra un campo inexistente. Está escrito en el protocolo y en la plantilla.
8. **Errores de acceso ≠ ausencia.** Cada operación del compartido registra su `errno` y se clasifica
   por separado; una comprobación que no concluye es `UNKNOWN`, nunca PASS.
9. **Identidad inode ≠ exclusividad; `fsync` ≠ durabilidad; `C7_AUTORIZADO` ≠ autorización.** Se
   declaran como límites explícitos, no como garantías.

---

## 5. Qué NO hace este paquete

- No ejecuta la sonda, ni C7, ni pruebas en Android, ni crea WAV/FLAC, ni procesa audio.
- No accede al almacenamiento compartido ni al privado del dispositivo.
- No modifica la candidata R6, R4, R5, `PC02_ANDROID_PREP_01/`, el paquete R0 ni la fuente congelada.
- No declara ganador B1/B2 (`winner_declarado: null`).
- No declara PC-02 completo ni Fase 0 validada.
- No toca `main`, no hace merge ni integración.

---

## 6. Cómo revisar (sin ejecutar nada)

```sh
cd AT01_R6_ANDROID_C7_PREP_R1
sha256sum -c SHA256SUMS.txt
python3 -c "import json;d=json.load(open('PLANTILLA_RESULTADOS_C7.json'));print(d['estado'],d['clasificacion']['global'],d['declaraciones']['ganador_declarado'])"
```

Debe imprimir `PENDIENTE PENDIENTE None` y `OK` en las seis líneas del manifiesto. Las comprobaciones
estáticas completas (invocación única de la sonda, ausencia de órdenes destructivas, captura sin
tuberías, coherencia de nombres de evidencia entre documentos, JSON válido y sin PASS anticipados)
están en [`INFORME_VALIDACION_ESTATICA_C7.md`](INFORME_VALIDACION_ESTATICA_C7.md), con el comando de
cada una y su resultado.

---

## 7. Condición de cierre de esta preparación

El paquete queda cerrado al publicarse en la rama autorizada. Esta misión **no** ejecuta C7, **no**
prepara una ejecución real y **no** realiza ninguna operación en el dispositivo. La ejecución queda
pendiente de: (1) auditoría independiente de Cris; (2) adjudicación explícita de aceptación; (3)
autorización expresa posterior del usuario.
