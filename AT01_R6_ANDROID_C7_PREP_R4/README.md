# AT-01-R6-ANDROID-C7-PREP-R4 — Preparación documental de PC-02 R6 / C7 (cuarta revisión correctiva)

**Estado: propuesta documental. Nada de este paquete se ha ejecutado en Android.**
C7 sigue `NOT_EXECUTED`: no hay JSON de la sonda, ni WAV ni FLAC de audio, ni acceso a
`/storage/emulated/0`. Este paquete se revisa **leyéndolo** y con el banco de pruebas sintético.

| Dato | Valor |
| --- | --- |
| Paquete | `AT01_R6_ANDROID_C7_PREP_R4/` |
| Revisión anterior | `AT01_R6_ANDROID_C7_PREP_R3/` (commit `91284eab3149c56dfeac646730bde9bf3669aaa5`) |
| Base documental de R4 | commit `91284eab3149c56dfeac646730bde9bf3669aaa5` |
| Cadena de revisiones | R0 `bef76dc` → R1 `60d2766` → R2 `3879c12` → R3 `91284ea` → R4 |
| Candidata congelada | `AT01_R6/candidata/sonda_pc02_soundfile_io_at01r6.py`, `1.5.2-at01r6`, SHA-256 `cef96275…709f` |
| Relación con R3 | **fast-forward**, sin rebase, sin reescritura de historia |

R4 es una revisión **correctiva y acotada**: corrige sólo los dos defectos de clasificación por tipo que
la auditoría adjudicó sobre R3 y **no retira, ni rebaja ni reordena** nada de lo ya validado. Los 52 casos
del banco de R3 se conservan íntegros; se añaden 20 nuevos (10 por campo) y el total pasa a **72**.

---

## 1. Qué corrige R4

El defecto común era `valor is not None` como criterio de contradicción: mezclaba dos situaciones que el
protocolo obliga a separar. Un valor de **tipo incorrecto** no se puede interpretar (⇒ `UNKNOWN`); un
valor de **tipo válido que contradice** el estado exigido es un fallo (⇒ `FAIL`).

| Defecto | Corrección en R4 | Precondición | Dónde se ve |
| --- | --- | --- | --- |
| **D1** check 7: `h3_destination_validation.reason` clasificaba como `FAIL` una cadena vacía, una de espacios, un entero, un booleano, una lista o un objeto | contrato de tipo `null \| str` con seis ramas: ausente ⇒ `UNKNOWN`; `null` ⇒ conforme; cadena vacía o de espacios ⇒ `UNKNOWN`; otro tipo ⇒ `UNKNOWN`; texto no vacío ⇒ `FAIL` | `P-94` | `COMANDOS…` check 7, protocolo §8.1, informe §2–§4 |
| **D2** check 16: `winner_declared` con la misma prueba de nulidad y sin contrato de tipo | mismo contrato: `null` es el **estado pendiente admitido** (la sonda no elige ganador); tipos incorrectos ⇒ `UNKNOWN`, nunca `FAIL` por inferencia; texto no vacío ⇒ `FAIL`, sin inventar valores textuales admitidos | `P-95` | `COMANDOS…` check 16, protocolo §8.1, informe §2–§4 |

El contrato **se deriva de la candidata R6**, no se inventa: `reason` se inicializa a `None`, recibe un
texto en cada rechazo y vuelve a `None` en el camino `PASS`; `winner_declared` se escribe literalmente
como `None` porque la sonda no declara ganador.

**Lo que no cambia:** el significado de ningún check, las 95 precondiciones de R3 (sólo se añaden
`P-94`/`P-95`), las 33 condiciones de aborto, las 16 comprobaciones, las 25 evidencias (23 obligatorias) y
la regla de que `UNKNOWN` **nunca** se convierte en `PASS`.

---

## 2. Documentos y artefactos

| Fichero | Contenido |
| --- | --- |
| [`PROTOCOLO_PC02_R6_C7_ANDROID_COMPARTIDO.md`](PROTOCOLO_PC02_R6_C7_ANDROID_COMPARTIDO.md) | protocolo completo; §8.1 con el contrato de tipo de los checks 7 y 16 y §12 con la relación R4→R0 |
| [`COMANDOS_TERMUX_C7_PROPUESTOS.md`](COMANDOS_TERMUX_C7_PROPUESTOS.md) | bloques B0.0–B9 en bash/python; B8 incluye el helper `clasificar_nulo_o_texto` |
| [`MATRIZ_PRECONDICIONES_Y_ABORTO_C7.md`](MATRIZ_PRECONDICIONES_Y_ABORTO_C7.md) | **95 precondiciones**, **33 condiciones de aborto**, cambios de R1/R2/R3/R4 y límites |
| [`PLANTILLA_RESULTADOS_C7.json`](PLANTILLA_RESULTADOS_C7.json) | plantilla de resultados (`1.4-at01r6c7r4`), sin resultados anticipados, estado `PENDIENTE` |
| [`PRUEBAS_REPRODUCIBLES_C7.py`](PRUEBAS_REPRODUCIBLES_C7.py) | banco de **72 casos**; extrae B0.0, B8 y B9 del propio documento |
| [`RESULTADOS_PRUEBAS_C7.json`](RESULTADOS_PRUEBAS_C7.json) | resultado por caso con esperado, observado y **código de salida** |
| [`INFORME_VALIDACION_ESTATICA_C7.md`](INFORME_VALIDACION_ESTATICA_C7.md) | contrato de tipo, trazabilidad, matriz de 72 casos, demostración de la corrección, `NOT_RUN`/`UNKNOWN` |
| [`FIXTURES_C7/`](FIXTURES_C7/) | `positivo_b1.json`, `positivo_b2.json`, `positivo_combinado.json`, `HASHES.txt` |
| [`SHA256SUMS.txt`](SHA256SUMS.txt) | manifiesto SHA-256 de los ficheros del paquete |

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

## 5. Banco de pruebas reproducible

```sh
cd AT01_R6_ANDROID_C7_PREP_R4
python3 PRUEBAS_REPRODUCIBLES_C7.py                       # 72 casos
python3 PRUEBAS_REPRODUCIBLES_C7.py --caso CH              # los 20 casos nuevos
python3 PRUEBAS_REPRODUCIBLES_C7.py --sintaxis             # bash -n + compile
python3 PRUEBAS_REPRODUCIBLES_C7.py --caso D2_ --detalle   # un grupo de R3
python3 PRUEBAS_REPRODUCIBLES_C7.py --json /tmp/r.json     # resultados
```

El banco **no ejecuta la sonda**: crea directorios sintéticos en `/tmp` con dos ficheros de bytes fijos
(sin audio), sustituye los marcadores `@@...@@` de `FIXTURES_C7/positivo_combinado.json` por datos
reales de `lstat` y ejecuta los bloques B8 y B9 **extraídos del documento publicado**.

**Composición:** 52 casos de R3 sin cambios + 20 nuevos:

| Grupo | Casos | Qué prueba |
| --- | --- | --- |
| `positivo`, `D1`, `D2`, `D3`, `heredado`, `json`, `B9` | 52 | lo validado en R3 (fixtures, destino, `run_dir_path`, clasificación, contrato B1/B2, JSON, contadores) |
| `check7` | 10 | `h3.reason`: ausente, `null`, `""`, `"   "`, entero, booleano, lista, objeto, texto contradictorio, texto conforme |
| `check16` | 10 | los mismos diez supuestos sobre `winner_declared` |

Resultado registrado en `RESULTADOS_PRUEBAS_C7.json`: **72/72 en el valor esperado, 0 fuera, 0 PASS
indebidos, 14/14 bloques bash y 10/10 cuerpos Python sin error**.

Los mismos 20 casos, ejecutados contra el **B8 de R3**, dan **12 fuera** (los seis de tipo incorrecto y
los dos de cadena vacía/de espacios, por check): la corrección es observable, no retórica.

---

## 6. Decisiones de diseño que conviene revisar

1. **Una sola invocación de la sonda**, en B7. El banco no la invoca en ningún caso.
2. **Sin `set -e`** en ningún bloque; cada paso comprueba su código y aborta con su condición.
3. **Creación exclusiva** en configuración, registros, auxiliares y clasificación.
4. **El contrato no se inventa**: cierres y fases por alternativa y tipos de `reason`/`winner_declared`
   se leen de `1.5.2-at01r6`.
5. **Ausente ≠ cero ≠ favorable**: los contadores de B9 y los campos de B8 se tipan antes de comparar.
6. **Regla uniforme de clasificación** y su única excepción de tipo, documentada en protocolo y matriz.
7. **El destino no se da por bueno**: identidad, tipo y enumeración obligatorios (R3).
8. **Una sola implementación del contrato de tipo** (R4): `clasificar_nulo_o_texto` la usan los dos
   checks, para que no puedan divergir.
9. **Las pruebas son parte del paquete**: sin banco reproducible, una afirmación de endurecimiento no es
   verificable por terceros (R3).

---

## 7. Qué NO hace este paquete

- No ejecuta la sonda, ni C7, ni pruebas en Android, ni crea WAV/FLAC de audio, ni procesa audio real.
- No accede al almacenamiento compartido ni al privado del dispositivo.
- No modifica la candidata R6, R4, R5, R6-C6, `PC02_ANDROID_PREP_01/`, R0, R1, R2 ni R3.
- No declara ganador B1/B2 (`winner_declared: null`), ni PC-02 completo, ni Fase 0 validada.
- No toca `main`, no hace merge ni integración.
- No corrige defectos fuera de los checks 7 y 16; si aparece alguno, se registra en el informe §6.

---

## 8. Cómo revisar (sin ejecutar nada en Android)

```sh
cd AT01_R6_ANDROID_C7_PREP_R4
sha256sum -c SHA256SUMS.txt
python3 -c "import json;d=json.load(open('PLANTILLA_RESULTADOS_C7.json'));print(d['estado'],d['clasificacion']['global'],d['declaraciones']['ganador_declarado'])"
python3 PRUEBAS_REPRODUCIBLES_C7.py
```

Debe imprimir `PENDIENTE PENDIENTE None`, `OK` en todas las líneas del manifiesto y `72/72` con
`PASS indebidos: 0` en el banco.

---

## 9. Condición de cierre

El paquete queda cerrado al publicarse en la rama autorizada. Esta misión **no** ejecuta C7 y **no**
realiza ninguna operación en el dispositivo. La ejecución queda pendiente de: (1) auditoría independiente
de Cris sobre este paquete; (2) adjudicación explícita de aceptación; (3) autorización expresa posterior
del usuario.
