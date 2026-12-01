# AT-01-R6-ANDROID-C6 — Validación Android 16 / Termux ARM64 de PC-02 R6

**Naturaleza de esta carpeta: exclusivamente documental.** Consolida la evidencia de una ejecución
**ya realizada por el usuario** y **adjudicada por Cris**. Aquí no se ha ejecutado nada: ni la sonda,
ni C4/C5/C6/C7/C8, ni pruebas, ni procesamiento de audio.

| Dato | Valor |
| --- | --- |
| Dictamen adjudicado por Cris | **PC-02 R6 / C6: PASS para almacenamiento privado de Termux en Android 16 ARM64** |
| Candidata ejecutada | `1.5.2-at01r6` |
| SHA-256 de la candidata | `cef96275a0f644549cb7412169e3986c699c034f5b4acfaf62f54b856044709f` |
| Git blob de la candidata | `b986cf3d8c04349bd1128c85fd68ef16e2df0a56` |
| Sesión Termux | `fase0_pc02_R6_20261201T133954Z_16611` |
| Ejecución de la sonda | `2026-12-01T13:48:48Z` |
| Dispositivo | Xiaomi 2311DRK48G · Android 16 (SDK 36) · ARM64/aarch64 |
| Base documental | commit `35ac76c26211d0d42edf7f42cd3ae822c5719834` (AT-01-R6) |

---

## 1. Objetivo

Fijar de forma verificable, y sin ampliarla, la evidencia de la ejecución real de PC-02 R6 en
Termux sobre almacenamiento **privado**: resultados de B1 y B2 en WAV y FLAC, referencias PCM
independientes, validación H3 del anclaje, artefactos sintéticos con sus identidades y códigos de
salida.

## 2. Alcance

- **Sí:** consolidar los datos suministrados, calcular SHA-256 de estos documentos, publicarlos y
  declarar límites.
- **No:** ejecutar la sonda o cualquier prueba; generar WAV/FLAC; descargar o modificar candidatas;
  modificar R4, R5, R6, `PC02_ANDROID_PREP_01/` ni la fuente congelada; ejecutar audio real; tocar
  motores Hardened/EVO/MQR; integrar o hacer merge.

## 3. Resultado en una línea

| Formato | B1 (PreadVirtualIO) | B2 (ReopenVerifiedFD) |
| --- | --- | --- |
| WAV | **PASS** | **PASS** |
| FLAC | **PASS** | **PASS** |

Diferencias PCM máximas: **0.0** en las cuatro celdas. H3 en Termux: **PASS** con
`anclaje_privado_descenso_relativo`. `winner_declared = null`: **no hay ganador entre B1 y B2**.

## 4. Enlaces internos

| Documento | Contenido |
| --- | --- |
| [`INFORME_PC02_R6_C6_ANDROID_TERMUX.md`](INFORME_PC02_R6_C6_ANDROID_TERMUX.md) | informe técnico: entorno, método, resultados, H3, artefactos, límites, dictamen |
| [`EVIDENCIA_CONSOLA_C6.md`](EVIDENCIA_CONSOLA_C6.md) | transcripción estructurada de lo realmente suministrado, separando sonda, verificación posterior e inspección del JSON |
| [`RESULTADOS_ANDROID_C6.json`](RESULTADOS_ANDROID_C6.json) | consolidación estructurada con procedencia, evidencia disponible, estado y límites |
| [`SHA256SUMS.txt`](SHA256SUMS.txt) | SHA-256 de los cuatro documentos anteriores (no se incluye a sí mismo) |

## 5. Qué NO significa este PASS

- No significa que PC-02 completo esté terminado.
- No significa que el **almacenamiento compartido** Android esté validado:
  `android_compartido = NOT_EXECUTED`.
- No declara ganador entre B1 y B2.
- No valida PC-01, PC-03 ni PC-04.
- No valida la Fase 0 completa.
- No autoriza integrar B1 ni B2 en Hardened, EVO o MQR.
- No desbloquea el proyecto 6G.1.
- No elimina los límites de H3: TOCTOU no se elimina, no hay inmunidad frente al mismo UID y no se
  demuestra exclusividad frente a terceros. El PASS corresponde **a esta ruta privada y a este
  dispositivo**.

## 6. Trazabilidad histórica

El resultado histórico de C6 en R4 fue **`NO_PASS`**. Se conserva tal cual, sin borrar ni reescribir:
R6 es una **ejecución distinta** y satisfactoria. Esta carpeta no modifica ni reinterpreta el
registro de R4 ni `PC02_ANDROID_PREP_01/`.

## 7. Evidencia no adjunta

`run.txt`, `run_rc.txt` y `resultado.json` **permanecen en la sesión local de Termux del usuario**;
no fueron suministrados como archivos. Este paquete contiene únicamente los datos estructurados y las
salidas que el usuario transcribió. **No hay logs originales completos aquí y no se fabrican.**

## 8. Verificación de integridad

```sh
cd AT01_R6_ANDROID_C6
sha256sum -c SHA256SUMS.txt
python3 -c "import json;json.load(open('RESULTADOS_ANDROID_C6.json'))"
```
