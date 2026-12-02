# AT-01-R6-ANDROID-C7-PREP-R3 — Preparación documental de PC-02 R6 / C7 (tercera revisión correctiva)

**Estado: preparación. C7 NO se ha ejecutado.** Este paquete corrige los defectos **residuales** que la
auditoría adjudicó sobre `AT01_R6_ANDROID_C7_PREP_R2/` (publicado en `3879c12`). Contiene protocolo,
comandos, matriz, plantilla, informe, **banco de pruebas reproducible**, fixtures y resultados del
banco. Nada se ha ejecutado en Termux ni en Android: no se ha lanzado la sonda R6, no se ha creado
ningún WAV ni FLAC de audio, no se ha accedido a `/storage/emulated/0`.

| Dato | Valor |
| --- | --- |
| Paquete | `AT01_R6_ANDROID_C7_PREP_R3/` |
| Revisión anterior | `AT01_R6_ANDROID_C7_PREP_R2/` (commit `3879c12dcd5a7572ae698e1a91e6487b18a6a94d`) |
| Base documental de R3 | commit `3879c12dcd5a7572ae698e1a91e6487b18a6a94d` |
| Cadena de revisiones | R0 `bef76dc` → R1 `60d2766` → R2 `3879c12` → R3 |
| Candidata de referencia | `AT01_R6/candidata/sonda_pc02_soundfile_io_at01r6.py` |
| Versión | `1.5.2-at01r6` |
| SHA-256 esperado | `cef96275a0f644549cb7412169e3986c699c034f5b4acfaf62f54b856044709f` |
| Git blob esperado | `b986cf3d8c04349bd1128c85fd68ef16e2df0a56` |
| Dominio a evaluar | `android_compartido` = `/storage/emulated/0` |
| Dominio que **no** se repite | `termux_privado` (ya evaluado en R6-C6 → PASS, commit `b9c5b9e`) |
| `android_compartido` | **NOT_EXECUTED** |

---

## 1. Qué corrige R3

| Defecto residual de R2 | Corrección en R3 | Precondiciones | Dónde se ve |
| --- | --- | --- | --- |
| **D1** B8 podía **omitir** la validación del destino compartido: `if shared and os.path.isdir(shared)` saltaba la enumeración en silencio y `isdir` oculta `EACCES` y no demuestra identidad | B8 relee `control/compartido_pre.txt` y **exige** `ruta` textual, no vacía y absoluta, `estado=PASS`, `sesion` propia y `destino_st_dev`/`destino_st_ino` numéricos; contrasta `lstat`, tipo e **identidad** con el disco y enumera el destino con `scandir` obligatorio. Sin evidencia o sin posibilidad de comprobar ⇒ `UNKNOWN`; ruta inexistente, enlace, no directorio o identidad discordante ⇒ `FAIL`. Nunca `PASS` por omisión | P-86…P-89 | §B8 check 11 |
| **D2** no se demostraba la relación entre el destino acreditado por B5 y `run_dir_path` | `run_dir_path` debe ser **hijo directo** del destino acreditado (no basta el prefijo textual), el destino debe contener **exactamente** ese nombre y la identidad del directorio de ejecución debe coincidir con la declarada en `generated_artifacts`; los artefactos deben pertenecer a esa ejecución | P-90, P-91 | §B8 checks 11 y 13 |
| **D3** los checks 7 y 8 clasificaban igual una **ausencia** y una **contradicción** | regla uniforme: ausente, nulo, vacío o tipo incorrecto ⇒ `UNKNOWN`; presente, del tipo esperado y contrario al contrato ⇒ `FAIL`. Aplicada a los checks 7, 8, 9, 15 y 16, con la **excepción de tipo documentada** de los campos numéricos de diferencia PCM | P-92 | §B8 checks 7, 8, 9, 15 y 16 |
| **D4** las pruebas no eran reproducibles por un tercero | banco publicado que **extrae los bloques del propio documento** y ejecuta 52 casos con resultado por caso: `PRUEBAS_REPRODUCIBLES_C7.py`, `FIXTURES_C7/`, `RESULTADOS_PRUEBAS_C7.json` | P-93 | §5 de este README y el informe |

El check 11 pasa a llamarse **`artefactos_y_destino_exactos`**: sigue habiendo **16** comprobaciones.
**No se retira ninguna precondición ni ninguna condición de aborto** (siguen siendo 33).

---

## 2. Documentos y artefactos

| Fichero | Contenido |
| --- | --- |
| [`PROTOCOLO_PC02_R6_C7_ANDROID_COMPARTIDO.md`](PROTOCOLO_PC02_R6_C7_ANDROID_COMPARTIDO.md) | objetivo, contrato de la candidata (cierres y fases por alternativa), arquitectura de sesión, evidencias canónicas, seguridad del FUSE, captura sin `PIPESTATUS`, barrera, auditoría (16 comprobaciones), regla uniforme de clasificación, límites |
| [`COMANDOS_TERMUX_C7_PROPUESTOS.md`](COMANDOS_TERMUX_C7_PROPUESTOS.md) | bloques B0.0, B0–B9 completos; B0.0 con propagación del código, B8 con destino acreditado y contrato por alternativa, B9 con contadores estrictos |
| [`MATRIZ_PRECONDICIONES_Y_ABORTO_C7.md`](MATRIZ_PRECONDICIONES_Y_ABORTO_C7.md) | **93 precondiciones**, **33 condiciones de aborto**, cambios de R1/R2/R3 y límites |
| [`PLANTILLA_RESULTADOS_C7.json`](PLANTILLA_RESULTADOS_C7.json) | plantilla **sin resultados** (todo `null`, estado `PENDIENTE`), 16 comprobaciones, 25 evidencias y bloque `resultados.destino_compartido` |
| [`INFORME_VALIDACION_ESTATICA_C7.md`](INFORME_VALIDACION_ESTATICA_C7.md) | validación estática, banco de pruebas con resultado por caso, trazabilidad defecto → corrección → precondición → check → aborto → prueba → evidencia y límites |
| [`PRUEBAS_REPRODUCIBLES_C7.py`](PRUEBAS_REPRODUCIBLES_C7.py) | banco de pruebas autónomo (sólo biblioteca estándar): extrae B0.0/B8/B9 del documento, monta fixtures sintéticos y publica el resultado por caso |
| [`FIXTURES_C7/`](FIXTURES_C7/) | `positivo_b1.json`, `positivo_b2.json`, `positivo_combinado.json` y `HASHES.txt` |
| [`RESULTADOS_PRUEBAS_C7.json`](RESULTADOS_PRUEBAS_C7.json) | resultado del banco: 52 casos con esperado, observado, códigos de salida y motivos |
| [`SHA256SUMS.txt`](SHA256SUMS.txt) | SHA-256 de todos los ficheros del paquete excepto el propio manifiesto |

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
autorización expresa del usuario. Sin eso, B7 no se ejecuta (código 90).

---

## 4. Qué se puede y qué no se puede concluir del destino compartido

**Se puede concluir** que el destino que B5 acreditó es el mismo objeto que B8 examina (misma identidad
`(st_dev, st_ino)`), que es un directorio real y enumerable, que contiene exactamente el directorio de
ejecución declarado, y que ese directorio de ejecución es hijo directo suyo y tiene la identidad que el
informe declara.

**No se puede concluir** que el destino sea exclusivo, que otro proceso del mismo UID no pueda
intervenir, que la ventana TOCTOU desaparezca, ni que el contenido sea durable. La correspondencia de
identidad **reconoce** objetos; no demuestra propiedad ni aislamiento.

---

## 5. Banco de pruebas reproducible (D4)

```sh
cd AT01_R6_ANDROID_C7_PREP_R3
python3 PRUEBAS_REPRODUCIBLES_C7.py                       # 52 casos
python3 PRUEBAS_REPRODUCIBLES_C7.py --sintaxis            # bash -n + compile
python3 PRUEBAS_REPRODUCIBLES_C7.py --caso D2_ --detalle  # un grupo
python3 PRUEBAS_REPRODUCIBLES_C7.py --json /tmp/r.json    # resultados
```

El banco **no ejecuta la sonda**: crea directorios sintéticos en `/tmp` con dos ficheros de bytes fijos
(sin audio), sustituye los marcadores `@@...@@` de `FIXTURES_C7/positivo_combinado.json` por datos
reales de `lstat` y ejecuta los bloques B8 y B9 **extraídos del documento publicado**. Resultado de la
ejecución registrada en `RESULTADOS_PRUEBAS_C7.json`: **52/52 casos en el valor esperado, 0 PASS
indebidos, 14/14 bloques bash y 10/10 cuerpos Python sin error**.

---

## 6. Decisiones de diseño que conviene revisar

1. **Una sola invocación de la sonda**, en B7. El banco no la invoca en ningún caso.
2. **Sin `set -e`** en ningún bloque; cada paso comprueba su código y aborta con su condición.
3. **Creación exclusiva** en configuración, registros, auxiliares y clasificación.
4. **El contrato no se inventa**: cierres y fases por alternativa se leen de `1.5.2-at01r6`.
5. **Ausente ≠ cero ≠ favorable**: los contadores de B9 y los campos de B8 se tipan antes de comparar.
6. **Regla uniforme de clasificación** y su única excepción de tipo, documentada en protocolo y matriz.
7. **El destino no se da por bueno**: identidad, tipo y enumeración obligatorios (R3).
8. **Las pruebas son parte del paquete**: sin banco reproducible, una afirmación de endurecimiento no es
   verificable por terceros (R3).

---

## 7. Qué NO hace este paquete

- No ejecuta la sonda, ni C7, ni pruebas en Android, ni crea WAV/FLAC de audio, ni procesa audio real.
- No accede al almacenamiento compartido ni al privado del dispositivo.
- No modifica la candidata R6, R4, R5, R6-C6, `PC02_ANDROID_PREP_01/`, R0, R1 ni R2.
- No declara ganador B1/B2 (`winner_declarado: null`), ni PC-02 completo, ni Fase 0 validada.
- No toca `main`, no hace merge ni integración.

---

## 8. Cómo revisar (sin ejecutar nada en Android)

```sh
cd AT01_R6_ANDROID_C7_PREP_R3
sha256sum -c SHA256SUMS.txt
python3 -c "import json;d=json.load(open('PLANTILLA_RESULTADOS_C7.json'));print(d['estado'],d['clasificacion']['global'],d['declaraciones']['ganador_declarado'])"
python3 PRUEBAS_REPRODUCIBLES_C7.py
```

Debe imprimir `PENDIENTE PENDIENTE None` y `OK` en todas las líneas del manifiesto, y `52/52` con
`PASS indebidos: 0` en el banco.

---

## 9. Condición de cierre

El paquete queda cerrado al publicarse en la rama autorizada. Esta misión **no** ejecuta C7 y **no**
realiza ninguna operación en el dispositivo. La ejecución queda pendiente de: (1) auditoría independiente
de Cris sobre este paquete; (2) adjudicación explícita de aceptación; (3) autorización expresa posterior
del usuario.
