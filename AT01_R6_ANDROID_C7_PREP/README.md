# AT-01-R6-ANDROID-C7-PREP — Preparación documental de PC-02 R6 / C7 (almacenamiento compartido)

**Estado: preparación. C7 NO se ha ejecutado.** Este paquete contiene un protocolo revisable, sus
comandos propuestos, la matriz de precondiciones y aborto, y una plantilla de resultados **vacía**.
Nada aquí toca un dispositivo Android.

| Dato | Valor |
| --- | --- |
| Candidata de referencia | `AT01_R6/candidata/sonda_pc02_soundfile_io_at01r6.py` |
| Versión | `1.5.2-at01r6` |
| SHA-256 esperado | `cef96275a0f644549cb7412169e3986c699c034f5b4acfaf62f54b856044709f` |
| Git blob esperado | `b986cf3d8c04349bd1128c85fd68ef16e2df0a56` |
| Dominio a evaluar | `android_compartido` = `/storage/emulated/0` |
| Dominio que **no** se repite | `termux_privado` (ya evaluado en R6-C6 → PASS) |
| Base documental | commit `b9c5b9e43320b39a1fb129c7d59e21df647976b7` |
| `android_compartido` | **NOT_EXECUTED** |

---

## 1. Objetivo

Dejar listo, revisado y sin ambigüedades el protocolo para ejecutar PC-02 R6 contra el
**almacenamiento compartido** de Android con `--dir-compartido` **exclusivamente**, manteniendo el
JSON y los registros en el **almacenamiento privado** de Termux.

## 2. Documentos

| Documento | Contenido |
| --- | --- |
| [`PROTOCOLO_PC02_R6_C7_ANDROID_COMPARTIDO.md`](PROTOCOLO_PC02_R6_C7_ANDROID_COMPARTIDO.md) | objetivo, contrato de la candidata, arquitectura de sesión, fases, seguridad del FUSE, captura sin `PIPESTATUS`, clasificación PASS/FAIL/UNKNOWN, reglas de evidencia y no-afirmaciones |
| [`COMANDOS_TERMUX_C7_PROPUESTOS.md`](COMANDOS_TERMUX_C7_PROPUESTOS.md) | bloques B0–B9 completos y ordenados: preparación, preflight, planificación, ejecución futura (bloqueada) y auditoría posterior |
| [`MATRIZ_PRECONDICIONES_Y_ABORTO_C7.md`](MATRIZ_PRECONDICIONES_Y_ABORTO_C7.md) | 44 precondiciones con su comprobación, 21 condiciones de aborto (`A-C7-00…A-C7-20`), clasificación final y límites |
| [`PLANTILLA_RESULTADOS_C7.json`](PLANTILLA_RESULTADOS_C7.json) | plantilla **sin resultados**: todos los valores `null`, estado `PENDIENTE`, criterios de cierre y no-afirmaciones |
| [`SHA256SUMS.txt`](SHA256SUMS.txt) | SHA-256 de los cuatro documentos anteriores (no se incluye a sí mismo) |

## 3. Orden de ejecución (cuando se autorice)

| Fase | Bloques | Ejecuta la sonda | Toca el compartido |
| --- | --- | --- | --- |
| Preparación | B0, B1, B2 | no | no |
| Preflight | B3, B4, B5 | no | sí (crear y leer) |
| Planificación | B6 (`--plan`) | no | no |
| **Ejecución** | **B7** | **sí** (bloqueada por `C7_AUTORIZADO=SI`) | sí |
| Auditoría | B8, B9 | no | sólo lectura |

**Condición de entrada a B7:** auditoría de Cris sobre este protocolo **y** autorización expresa del
usuario. Sin ambas, B7 no se ejecuta (código 90).

## 4. Decisiones de diseño que conviene revisar

1. **Nomenclatura.** En R6, «C7» = ejecución en **compartido**. En
   `PC02_ANDROID_PREP_01/` esa operación se llamaba **C8**, y «C7» era el **sellado**. Se documenta
   el mapeo y no se mezclan.
2. **Sin `PIPESTATUS`.** La sonda se invoca con redirecciones (`> run.txt 2> run_err.txt`) y `$?`
   inmediato: no hay tubería, no hay arreglo que capturar y no existe la clase de defecto H-02.
3. **Sólo `--dir-compartido`.** El dominio privado no se repite; la sonda marcará
   `termux_privado: NOT_EXECUTED`, que es lo **esperado**, no un fallo.
4. **JSON en privado, en un directorio vacío.** `--json-out` exige que su directorio padre esté vacío:
   `$HOME/fase0_pc02_c7_<UTC>/json/` se crea vacío y sólo recibe `resultado.json`.
5. **Prueba de escritura sin borrar.** No se crean ficheros de prueba en `compartido/` (debe quedar
   vacío): la prueba de escritura es el propio `mkdir` exitoso de la carpeta dedicada.
6. **Errores de acceso ≠ ausencia.** Cada comprobación distingue `EACCES`/`EPERM` de `ENOENT` y lo
   registra con su `errno`.
7. **Identidad inode ≠ exclusividad; `fsync` ≠ durabilidad.** Se declaran como límites, no como
   garantías.
8. **Nada se borra.** No hay `rm`, `rmdir`, `find -delete`, `truncate` ni reescritura de ficheros
   existentes en ningún bloque.

## 5. Qué NO hace este paquete

- No ejecuta la sonda, ni C7, ni pruebas en Android, ni crea WAV/FLAC, ni procesa audio.
- No modifica la candidata R6, R4, R5, `PC02_ANDROID_PREP_01/` ni la fuente congelada.
- No declara ganador B1/B2 (la plantilla fija `winner_declarado: null`).
- No valida el almacenamiento compartido: `android_compartido = NOT_EXECUTED`.
- No toca `main`, no hace merge ni integración.

## 6. Cómo revisar antes de autorizar

```sh
cd AT01_R6_ANDROID_C7_PREP
sha256sum -c SHA256SUMS.txt
python3 -c "import json;json.load(open('PLANTILLA_RESULTADOS_C7.json'))"

# Que ningún bloque ejecute la sonda salvo B7 (y B7 exige C7_AUTORIZADO=SI)
grep -n "ejecutar-sonda-fase0" COMANDOS_TERMUX_C7_PROPUESTOS.md

# Que no haya instrucciones de borrado
grep -nE "(^|[^a-z])(rm|rmdir|find .*-delete|truncate)([^a-z]|$)" COMANDOS_TERMUX_C7_PROPUESTOS.md
```

La primera búsqueda debe devolver **una sola** ocurrencia, dentro de B7. La segunda **no** debe
devolver ninguna.

## 7. Condición de cierre de esta preparación

El paquete queda cerrado al publicarse en la rama autorizada. La misión **no** ejecuta C7 y no
realiza ninguna operación en el dispositivo.
