# AT-01-R6-ANDROID-C7-PREP-R6 — Trazabilidad y reproducción independiente del banco C7

**Estado: misión documental y de reproducibilidad. C7 sigue `NOT_EXECUTED`.**
No hay ejecución en Android/Termux, ni sonda R6 invocada, ni audio real, ni acceso a
`/storage/emulated/0`. Todo lo que se publica aquí se ejecutó en Linux, sobre fixtures sintéticos.

| Dato | Valor |
| --- | --- |
| Paquete | `AT01_R6_ANDROID_C7_PREP_R6/` |
| Revisión validada | **R5** (`AT01_R6_ANDROID_C7_PREP_R5/`, commit `5410b6ab360d6954c03d2f7e9d8923f3d9d0ebf1`) |
| Base documental del paquete validado | commit `c780273bf99aeb89e6cc68fc3538f2d6471a004e` (R4) |
| Commit base de esta misión | `5410b6ab360d6954c03d2f7e9d8923f3d9d0ebf1` |
| Cadena de revisiones | R0 `bef76dc` → R1 `60d2766` → R2 `3879c12` → R3 `91284ea` → R4 `c780273` → R5 `5410b6a` → R6 `f5fb1a5f` → R6.1 (corrección documental) |
| Candidata congelada | `AT01_R6/candidata/sonda_pc02_soundfile_io_at01r6.py`, `1.5.2-at01r6`, SHA-256 `cef96275…709f` |
| Relación con R5 | **fast-forward**; los documentos auditados son **byte a byte** los de R5 |
| Corrección documental R6.1 | AT-01-R6.1 sobre el commit R6 `f5fb1a5f82faa56c0a633d872ee2ec09885d7819`: evidencia `EVIDENCIA_REPRODUCCION/03_sha256sum_c.txt`, manifiesto regenerado e inventario con definiciones inequívocas; **sin cambios técnicos** (ver [`INFORME_CORRECCION_DOCUMENTAL_R6_1.md`](INFORME_CORRECCION_DOCUMENTAL_R6_1.md)) |

R6 **no cambia el contenido técnico** del paquete: corrige la **identificación de revisión** del banco de
pruebas, **regenera** los resultados con el ejecutor corregido y **reproduce íntegramente** el banco de
342 casos en un clon limpio, publicando la evidencia. El protocolo, los comandos, la matriz, la plantilla
y las fixtures se conservan **idénticos** a R5 (mismos SHA-256), de modo que la reproducción es
exactamente sobre el texto publicado en R5.

---

## 1. Qué corrige R6

R5 declaraba en su ejecutor una revisión que no era la suya: el CLI se anunciaba como «R4» y el JSON de
resultados escribía `"revision": "R4"`, cuando el paquete validado es R5. Además, los directorios
temporales del banco llevaban el prefijo histórico `c7r3`.

| # | Defecto | Corrección en R6 | Dónde |
| --- | --- | --- | --- |
| 1 | `argparse` anunciaba el banco como «C7 (R4)» | `"Banco de pruebas reproducible C7 (paquete R5, ejecutor R6)"` | `PRUEBAS_REPRODUCIBLES_C7.py` |
| 2 | El JSON declaraba `"revision": "R4"` | `"revision": "R5"` (revisión validada) | idem |
| 3 | `base_documental` debía seguir apuntando a R4 | **sin cambios**: `c780273bf99aeb89e6cc68fc3538f2d6471a004e` | idem |
| 4 | Prefijos temporales `c7r3bash-` / `c7r3-` | `c7r5bash-` / `c7r5-` (artefactos temporales de esta reproducción) | idem |
| 5 | El resultado publicado procedía de una ejecución previa | **regenerado** con el ejecutor corregido; el JSON **no** se editó a mano | `RESULTADOS_PRUEBAS_C7.json` |

**Revisión ≠ base documental.** El ejecutor es de R6, el paquete validado es R5 y la base documental de
ese paquete es R4. El JSON declara por eso `revision: "R5"` y `base_documental: c780273…`, que son datos
distintos y así se documentan en el propio código.

**Lo que R6 no hace:** no cambia ningún resultado esperado, no añade ni quita casos, no relaja B8 ni B9, no
toca `CIERRES_OK`, `CONTRATO`, `FASES_B1` ni `FASES_B2`, y no modifica los documentos auditados.

---

## 2. Resultado de la reproducción

Ejecutada en un **clon limpio** del commit base `5410b6a`, con el ejecutor corregido de R6:

```
Total: 342 | en el valor esperado: 342 | fuera: 0
PASS indebidos: 0
Sintaxis: OK
```

- **342/342** casos ejecutados, **0 discrepancias** entre observado y esperado.
- **72** casos heredados de R4 (conservados sin cambios de expectativa, salvo `H02_b1_sin_rt_trunc`,
  que R5 clasificó `UNKNOWN` en lugar de `FAIL`).
- **270** casos de check 14 añadidos en R5 (82 de cierres, 188 de fases).
- Casos positivos (`P01`, `P02`, `P03`) y negativos (D1, D2, D3, check 7, check 16, heredados, JSON, B9)
  presentes; B8 y B9 ejecutados en todos los casos.
- `revision: "R5"`, `base_documental: "c780273…"`, `pass_indebidos: []`.

El detalle por caso —esperado, observado y código de salida— está en `RESULTADOS_PRUEBAS_C7.json`; el
informe [`INFORME_VALIDACION_REPRODUCIBILIDAD_C7.md`](INFORME_VALIDACION_REPRODUCIBILIDAD_C7.md) resume la
matriz y distingue lo **reproducido**, lo **estático**, lo **heredado** y lo **no ejecutado**.

---

## 3. Contenido del paquete

| Fichero | Estado | Contenido |
| --- | --- | --- |
| [`README.md`](README.md) | nuevo en R6; referencias corregidas en R6.1 | este documento |
| [`INFORME_VALIDACION_REPRODUCIBILIDAD_C7.md`](INFORME_VALIDACION_REPRODUCIBILIDAD_C7.md) | nuevo en R6; referencias al manifiesto corregidas en R6.1 | informe de reproducibilidad y trazabilidad |
| [`INFORME_CORRECCION_DOCUMENTAL_R6_1.md`](INFORME_CORRECCION_DOCUMENTAL_R6_1.md) | nuevo en R6.1 | informe de la corrección documental: evidencia SHA-256, cobertura y exclusiones del manifiesto, inventario, pruebas ejecutadas y no ejecutadas |
| [`PRUEBAS_REPRODUCIBLES_C7.py`](PRUEBAS_REPRODUCIBLES_C7.py) | **corregido en R6** | banco de 342 casos; declara `revision R5` y base R4 |
| [`RESULTADOS_PRUEBAS_C7.json`](RESULTADOS_PRUEBAS_C7.json) | **regenerado en R6** | resultado por caso con esperado, observado y rc |
| `EVIDENCIA_REPRODUCCION/` | nuevo en R6; `00` y `01` corregidos y `03` añadido en R6.1 | `00_comandos.sh` (comandos exactos), `01_entorno.txt` (entorno e inventario), `02_salida_banco_completo.txt` (salida del banco), `03_sha256sum_c.txt` (salida real de `sha256sum -c`), `04_verificacion_json.txt` (verificación del JSON), `05_comparacion_json_R5_R6.txt` (comparación con R5) |
| [`SHA256SUMS.txt`](SHA256SUMS.txt) | regenerado en R6.1 | manifiesto de **18 ficheros**: todo el paquete salvo él mismo, `EVIDENCIA_REPRODUCCION/03_sha256sum_c.txt` e `INFORME_CORRECCION_DOCUMENTAL_R6_1.md` (exclusiones documentadas en el informe R6.1) |
| [`PROTOCOLO_PC02_R6_C7_ANDROID_COMPARTIDO.md`](PROTOCOLO_PC02_R6_C7_ANDROID_COMPARTIDO.md) | idéntico a R5 | protocolo (contratos de tipo de los checks 7, 14 y 16) |
| [`COMANDOS_TERMUX_C7_PROPUESTOS.md`](COMANDOS_TERMUX_C7_PROPUESTOS.md) | idéntico a R5 | bloques B0.0–B9 |
| [`MATRIZ_PRECONDICIONES_Y_ABORTO_C7.md`](MATRIZ_PRECONDICIONES_Y_ABORTO_C7.md) | idéntico a R5 | 97 precondiciones, 33 abortos |
| [`PLANTILLA_RESULTADOS_C7.json`](PLANTILLA_RESULTADOS_C7.json) | idéntico a R5 | plantilla sin resultados anticipados |
| [`INFORME_VALIDACION_ESTATICA_C7.md`](INFORME_VALIDACION_ESTATICA_C7.md) | idéntico a R5 | informe estático de R5, conservado como evidencia histórica |
| `FIXTURES_C7/` | idéntico a R5 | `positivo_b1.json`, `positivo_b2.json`, `positivo_combinado.json`, `HASHES.txt` |

Los SHA-256 de los documentos idénticos coinciden con los del manifiesto de R5 (ver §1 del informe de
reproducibilidad).

---

## 4. Cómo reproducir (sin ejecutar nada en Android)

```sh
git clone --branch arena/745dadaf-sdv-sdi-sgm https://github.com/arielwilliam1986-source/SDV-SDI_SGM
cd SDV-SDI_SGM/AT01_R6_ANDROID_C7_PREP_R6
sha256sum -c SHA256SUMS.txt
python3 PRUEBAS_REPRODUCIBLES_C7.py --sintaxis
python3 PRUEBAS_REPRODUCIBLES_C7.py --json /tmp/r6.json
python3 -c "import json;d=json.load(open('/tmp/r6.json'));print(d['revision'],d['base_documental'],d['resumen'])"
```

Debe imprimir `R5 c780273bf99aeb89e6cc68fc3538f2d6471a004e` y un resumen con `total: 342`,
`fuera: 0`, `pass_indebidos: []`.

La salida de `sha256sum -c` (18 líneas `: OK` y `rc=0`) está conservada en
`EVIDENCIA_REPRODUCCION/03_sha256sum_c.txt`; el comando exacto que la produce, en
`EVIDENCIA_REPRODUCCION/00_comandos.sh`. Comprobar el manifiesto **antes** de regenerar el JSON dentro del
paquete: el ejecutor actualiza `generado_utc` y `RESULTADOS_PRUEBAS_C7.json` dejaría de coincidir con el
manifiesto (arriba se escribe en `/tmp/r6.json` precisamente para no tocar el paquete).

---

## 5. Qué NO hace este paquete

- No ejecuta C7, ni la sonda R6, ni B1/B2 en el dispositivo, ni crea WAV/FLAC de audio.
- No accede a `/storage/emulated/0` ni al almacenamiento privado del dispositivo.
- No modifica la candidata R6, R1–R5, `main` ni ninguna otra rama.
- No declara ganador B1/B2, ni PC-02 completo, ni Fase 0 validada.
- No cambia resultados esperados: `H02_b1_sin_rt_trunc` sigue siendo el **único** cambio de expectativa
  respecto a R4, y viene heredado de R5.

---

## 6. Condición de cierre

R6 queda cerrada al publicarse en la rama autorizada, con el banco de 342 casos reproducido en clon limpio,
los resultados regenerados coherentes con `revision R5` / base `c780273`, y el manifiesto verificado. La
publicación **no** equivale a aceptación, **no** autoriza C7 y **no** cierra PC-02: la ejecución sigue
pendiente de auditoría independiente de Cris y de autorización expresa posterior.
