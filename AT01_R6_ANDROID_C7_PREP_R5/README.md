# AT-01-R6-ANDROID-C7-PREP-R5 — Preparación documental de PC-02 R6 / C7 (quinta revisión correctiva)

**Estado: propuesta documental. Nada de este paquete se ha ejecutado en Android.**
C7 sigue `NOT_EXECUTED`: no hay JSON de la sonda, ni WAV ni FLAC de audio, ni acceso a
`/storage/emulated/0`. Este paquete se revisa **leyéndolo** y con el banco de pruebas sintético.

| Dato | Valor |
| --- | --- |
| Paquete | `AT01_R6_ANDROID_C7_PREP_R5/` |
| Revisión anterior | `AT01_R6_ANDROID_C7_PREP_R4/` (commit `c780273bf99aeb89e6cc68fc3538f2d6471a004e`) |
| Base documental de R5 | commit `c780273bf99aeb89e6cc68fc3538f2d6471a004e` |
| Cadena de revisiones | R0 `bef76dc` → R1 `60d2766` → R2 `3879c12` → R3 `91284ea` → R4 `c780273` → R5 |
| Candidata congelada | `AT01_R6/candidata/sonda_pc02_soundfile_io_at01r6.py`, `1.5.2-at01r6`, SHA-256 `cef96275…709f` |
| Relación con R4 | **fast-forward**, sin rebase, sin reescritura de historia |

R5 es una revisión **correctiva y acotada**: corrige sólo la clasificación por tipo de `close_states` y
`phases` dentro del **check 14** (`validar_cierres()` y `validar_fases()`) y **no retira, ni rebaja ni
reordena** nada de lo ya validado. Los 72 casos del banco de R4 se conservan —con **una** expectativa
revisada de forma explícita, `H02`, justificada más abajo— y se añaden 270 nuevos: **342 casos**.

---

## 1. Qué corrige R5

R4 comparaba cada cierre y cada fase directamente contra su valor esperado. Un valor de **tipo
incorrecto** no es un estado interpretable, pero acababa en `FAIL`; con lista u objeto, además,
`valor not in CIERRES_OK` lanzaba `TypeError` porque una lista no es *hashable*. El ancla se comprobaba
dos veces y podía producir `FAIL` y `UNKNOWN` a la vez.

| Defecto | Corrección en R5 | Precondición | Dónde se ve |
| --- | --- | --- | --- |
| **D1** `validar_cierres()`: `""`, `"   "`, `7`, `true`, `[]`, `{}` ⇒ `FAIL`; `[]`/`{}` ⇒ `TypeError`; ancla con doble comprobación | helper `clasificar_estado_textual` con seis ramas: ausente ⇒ `UNKNOWN`; `null` ⇒ `UNKNOWN`; vacío o de espacios ⇒ `UNKNOWN`; otro tipo ⇒ `UNKNOWN`; texto admitido por `CIERRES_OK` ⇒ conforme; texto fuera ⇒ `FAIL`. Ancla en **una** comprobación con `{CLOSED_CONFIRMED}`: `NOT_ENTERED` ⇒ `FAIL`, tipo incorrecto ⇒ `UNKNOWN` | `P-96` | `COMANDOS…` check 14, protocolo §8.1, informe §2–§5 |
| **D2** `validar_fases()`: los mismos tipos incorrectos ⇒ `FAIL` | mismo helper con `admitidos={esperado}` leído de `FASES_B1`/`FASES_B2`; sin estados nuevos | `P-97` | ídem |
| **D3** clave obligatoria ausente y contenedor de tipo incorrecto confundidos con contradicciones | clave obligatoria ausente ⇒ `UNKNOWN`; contenedor `close_states`/`phases` ausente, `null` o de tipo incorrecto ⇒ `UNKNOWN`; clave **ajena** al contrato de la alternativa ⇒ `FAIL` | `P-96`, `P-97` | ídem |

**Contrato derivado, no inventado:** `CIERRES_OK = {CLOSED_CONFIRMED, NOT_ENTERED}`, B1
`{r1, r2, rt_trunc, anchor}`, B2 `{q1, q2, anchor}`, ancla `CLOSED_CONFIRMED`, y las 9 fases de cada
alternativa con los valores de `FASES_B1`/`FASES_B2`. R5 **no** modifica ninguna de esas estructuras.

**Cambio de expectativa declarado:** `H02_b1_sin_rt_trunc` esperaba `FAIL` y ahora espera `UNKNOWN`,
porque el contrato de esta misión clasifica una clave obligatoria ausente como dato ausente. El caso
sigue en el banco, con la misma mutación y el mismo id. Las claves ajenas siguen siendo `FAIL` (`H01`,
`CE14_B1_extra_q1`, `CE14_B2_extra_r1`).

**Lo que no cambia:** el significado de ningún check, las precondiciones de R4 (se añaden `P-96`/`P-97`),
las 33 condiciones de aborto, las 16 comprobaciones, las 25 evidencias (23 obligatorias) y la regla de
que `UNKNOWN` **nunca** se convierte en `PASS`.

---

## 2. Documentos y artefactos

| Fichero | Contenido |
| --- | --- |
| [`PROTOCOLO_PC02_R6_C7_ANDROID_COMPARTIDO.md`](PROTOCOLO_PC02_R6_C7_ANDROID_COMPARTIDO.md) | protocolo completo; §8.1 con los contratos de tipo de los checks 7, 14 y 16 y §12 con la relación R5→R0 |
| [`COMANDOS_TERMUX_C7_PROPUESTOS.md`](COMANDOS_TERMUX_C7_PROPUESTOS.md) | bloques B0.0–B9; B8 con `clasificar_estado_textual`, `validar_cierres` y `validar_fases` corregidos |
| [`MATRIZ_PRECONDICIONES_Y_ABORTO_C7.md`](MATRIZ_PRECONDICIONES_Y_ABORTO_C7.md) | **97 precondiciones**, **33 condiciones de aborto**, cambios de R1/R2/R3/R4/R5 y límites |
| [`PLANTILLA_RESULTADOS_C7.json`](PLANTILLA_RESULTADOS_C7.json) | plantilla `1.5-at01r6c7r5`, sin resultados anticipados, estado `PENDIENTE` |
| [`PRUEBAS_REPRODUCIBLES_C7.py`](PRUEBAS_REPRODUCIBLES_C7.py) | banco de **342 casos**; extrae B0.0, B8 y B9 del propio documento |
| [`RESULTADOS_PRUEBAS_C7.json`](RESULTADOS_PRUEBAS_C7.json) | resultado por caso con esperado, observado y **código de salida** |
| [`INFORME_VALIDACION_ESTATICA_C7.md`](INFORME_VALIDACION_ESTATICA_C7.md) | contratos, trazabilidad, matriz de casos, demostración de la corrección, `NOT_RUN`/`UNKNOWN` |
| [`FIXTURES_C7/`](FIXTURES_C7/) | `positivo_b1.json`, `positivo_b2.json`, `positivo_combinado.json`, `HASHES.txt` (idénticas a R4) |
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
cd AT01_R6_ANDROID_C7_PREP_R5
python3 PRUEBAS_REPRODUCIBLES_C7.py                       # 342 casos
python3 PRUEBAS_REPRODUCIBLES_C7.py --caso CE14            # cierres del check 14 (82)
python3 PRUEBAS_REPRODUCIBLES_C7.py --caso FA14            # fases del check 14 (188)
python3 PRUEBAS_REPRODUCIBLES_C7.py --sintaxis             # bash -n + compile
python3 PRUEBAS_REPRODUCIBLES_C7.py --json /tmp/r5.json    # resultados
```

El banco **no ejecuta la sonda**: crea directorios sintéticos en `/tmp` con dos ficheros de bytes fijos
(sin audio), sustituye los marcadores `@@...@@` de `FIXTURES_C7/positivo_combinado.json` por datos
reales de `lstat` y ejecuta los bloques B8 y B9 **extraídos del documento publicado**.

**Composición (342 casos):**

| Grupo | Casos | Qué prueba |
| --- | --- | --- |
| `positivo`, `D1`, `D2`, `D3`, `check7`, `check16`, `heredado`, `json`, `B9` | 72 | todo lo validado en R3 y R4, sin eliminar ni debilitar nada |
| `check14` (`CE14_*`) | 82 | contrato de tipo de `close_states`: 5 cierres ordinarios × 9 supuestos, ancla × 2 alternativas × 10 supuestos, claves ausentes, contenedor (ausente/`null`/lista/texto) y claves ajenas |
| `check14` (`FA14_*`) | 188 | contrato de tipo de `phases`: 9 fases × 2 alternativas × 10 supuestos, contenedor (ausente/`null`/lista/objeto anidado) |

Resultado registrado en `RESULTADOS_PRUEBAS_C7.json`: **342/342 en el valor esperado, 0 fuera, 0 PASS
indebidos, 14/14 bloques bash y 10/10 cuerpos Python sin error**.

Los mismos casos de check 14, ejecutados contra el **B8 de R4**, dan **49 fuera de 82** (`CE14`) y
**128 fuera de 188** (`FA14`): 14 de ellos con `TypeError` por comparar una lista o un objeto contra el
conjunto `CIERRES_OK`. La corrección es observable, no retórica.

---

## 6. Decisiones de diseño que conviene revisar

1. **Una sola invocación de la sonda**, en B7. El banco no la invoca en ningún caso.
2. **Sin `set -e`** en ningún bloque; cada paso comprueba su código y aborta con su condición.
3. **Creación exclusiva** en configuración, registros, auxiliares y clasificación.
4. **El contrato no se inventa**: cierres, fases y valores esperados se leen de `CIERRES_OK`,
   `FASES_B1`/`FASES_B2` y la candidata `1.5.2-at01r6`.
5. **Ausente ≠ cero ≠ favorable**: los contadores de B9 y los campos de B8 se tipan antes de comparar.
6. **Tres contratos de tipo explícitos y documentados**: `null | str` en los checks 7 y 16 y estado
   textual de cierre/fase en el check 14 (R5).
7. **Clave ajena ≠ clave ausente** (R5): lo que el informe declara y el contrato no admite es
   contradicción (`FAIL`); lo que el contrato exige y el informe no trae es ausencia (`UNKNOWN`).
8. **El destino no se da por bueno**: identidad, tipo y enumeración obligatorios (R3).
9. **Las pruebas son parte del paquete**: sin banco reproducible, una afirmación de endurecimiento no es
   verificable por terceros (R3).

---

## 7. Qué NO hace este paquete

- No ejecuta la sonda, ni C7, ni pruebas en Android, ni crea WAV/FLAC de audio, ni procesa audio real.
- No accede al almacenamiento compartido ni al privado del dispositivo.
- No modifica la candidata R6, R4, R5, R6-C6, `PC02_ANDROID_PREP_01/`, R0, R1, R2, R3 ni R4.
- No declara ganador B1/B2 (`winner_declared: null`), ni PC-02 completo, ni Fase 0 validada.
- No toca `main`, no hace merge ni integración.
- No corrige defectos fuera de los checks 7, 14 y 16; si aparece alguno, se registra en el informe §6.

---

## 8. Cómo revisar (sin ejecutar nada en Android)

```sh
cd AT01_R6_ANDROID_C7_PREP_R5
sha256sum -c SHA256SUMS.txt
python3 -c "import json;d=json.load(open('PLANTILLA_RESULTADOS_C7.json'));print(d['estado'],d['clasificacion']['global'],d['declaraciones']['ganador_declarado'])"
python3 PRUEBAS_REPRODUCIBLES_C7.py
```

Debe imprimir `PENDIENTE PENDIENTE None`, `OK` en todas las líneas del manifiesto y `342/342` con
`PASS indebidos: 0` en el banco.

---

## 9. Condición de cierre

El paquete queda cerrado al publicarse en la rama autorizada. Esta misión **no** ejecuta C7 y **no**
realiza ninguna operación en el dispositivo. La ejecución queda pendiente de: (1) auditoría independiente
de Cris sobre este paquete; (2) adjudicación explícita de aceptación; (3) autorización expresa posterior
del usuario.
