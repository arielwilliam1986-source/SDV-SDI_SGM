# Protocolo PC-02 R6 / C7 — ejecución en almacenamiento compartido Android

**Estado de este documento:** preparación **documental y estática**. C7 **no se ha ejecutado**.
Ningún comando de este paquete se ha lanzado contra un dispositivo; ninguno ejecuta la sonda.
La ejecución requiere **auditoría de Cris** y **autorización expresa del usuario**.

| Dato | Valor |
| --- | --- |
| Candidata de referencia | `AT01_R6/candidata/sonda_pc02_soundfile_io_at01r6.py` |
| Versión | `1.5.2-at01r6` |
| SHA-256 esperado | `cef96275a0f644549cb7412169e3986c699c034f5b4acfaf62f54b856044709f` |
| Git blob esperado | `b986cf3d8c04349bd1128c85fd68ef16e2df0a56` |
| Dominio evaluado | `android_compartido` = `/storage/emulated/0` |
| Dominio NO evaluado en C7 | `termux_privado` (ya cubierto por R6-C6; **no se repite**) |
| Base documental | commit `b9c5b9e43320b39a1fb129c7d59e21df647976b7` |

---

## 0. Nota de nomenclatura (importante para la auditoría)

En la numeración de **R6**, los puntos de control son:

| Checkpoint | Contenido | Estado |
| --- | --- | --- |
| C6 | ejecución real en **almacenamiento privado** de Termux | **PASS** (adjudicado por Cris, `AT01_R6_ANDROID_C6/`) |
| **C7** | ejecución real en **almacenamiento compartido** `/storage/emulated/0` | **NO EJECUTADO** (este documento lo prepara) |

En `PC02_ANDROID_PREP_01/COMANDOS_TERMUX_PROPUESTOS.md` esa misma operación se llamaba **C8**
(«ejecución en almacenamiento compartido»), mientras que **C7** era el **sellado** de la evidencia.
No son el mismo objeto: **no se mezclan**. Aquí «C7» significa siempre *ejecución en compartido*, y
cuando se cita el sellado se dice «sellado (PREP-C7)».

---

## 1. Objetivo y alcance

**Objetivo:** obtener evidencia reproducible de que la candidata `1.5.2-at01r6` valida H3 y ejecuta
B1/B2 con WAV y FLAC sintéticos en un directorio dedicado del **almacenamiento compartido** Android,
con el JSON y los registros en **almacenamiento privado** de Termux.

**Dentro del alcance**

- creación de una sesión **nueva y exclusiva** para C7 (privada);
- preflight de dispositivo, entorno y dependencias;
- acreditación de la candidata por SHA-256 (sin ejecutarla);
- preparación de un directorio dedicado y vacío bajo `/storage/emulated/0/fase0_...`;
- validación de acceso **efectivo** al compartido sin asumir semántica POSIX del privado;
- verificación de las evidencias C2–C5 necesarias **sin repetir C6 privado**;
- ejecución futura **sólo** con `--dir-compartido`;
- persistencia de JSON y logs en privado;
- captura de stdout, stderr y código de salida sin `PIPESTATUS`;
- auditoría posterior de artefactos, tamaños, hashes, identidades y resultados B1/B2;
- conservación manual de todo, sin borrado automático;
- clasificación PASS / FAIL / UNKNOWN con condiciones de aborto.

**Fuera del alcance (prohibido en C7)**

- ejecutar la sonda en el dominio privado (eso fue C6; no se repite);
- PC-01, PC-03, PC-04 y la Fase 0 completa;
- motores Hardened / EVO / MQR, audio real, música;
- modificar la candidata, R4, R5, R6, `PC02_ANDROID_PREP_01/` o la fuente congelada;
- limpieza automática, `rm`, `truncate`, rotación o renombrado de evidencias;
- declarar ganador entre B1 y B2.

---

## 2. Contrato de la candidata que el protocolo debe respetar

Hechos verificados por **inspección estática** de `sonda_pc02_soundfile_io_at01r6.py` (no ejecutada):

1. **CLI:** `--plan` (por defecto, no ejecuta), `--ejecutar-sonda-fase0` (autoriza), `--dir-privado`,
   `--dir-compartido`, `--json-out`.
2. **Dominio compartido:** con `--dir-compartido`, `allowed_root = /storage/emulated/0`; la ruta debe
   ser **absoluta y canónica** (sin `//`, `.`, `..`), estar **dentro** de esa raíz y su **primer
   componente** debe empezar por `fase0_` (comparación sin distinguir mayúsculas).
3. **Segmentos prohibidos** (rechazo explícito): `storage`, `emulated`, `0`, `sdcard`, `dcim`, `music`,
   `download`, `downloads`, `documents`, `pictures`, `movies`, `whatsapp`, `telegram`,
   `sdv-sdi_sgm`, `proyecto sdv-sdi_sgm`, `etapa_6g1_correccion_lectura_segura`, `herramientas`, `.git`.
   → El nombre de la carpeta compartida **no debe contener** ninguno de ellos como segmento exacto.
4. **El directorio `--dir-compartido` debe existir y estar VACÍO**; la sonda crea dentro
   `pc02_run_<UTC>_<pid>/` con `sintetico_pc02.wav` y `sintetico_pc02.flac`.
5. **`--json-out`**: ruta absoluta `.json`, canónica, y su **directorio padre debe estar vacío** y ser
   válido para H3. En C7 el JSON va a **privado**: `$HOME/fase0_pc02_c7_<UTC>/json/resultado.json`.
6. **H3:** con `--dir-compartido` el ancla se busca entre los ancestros del destino hasta
   `/storage/emulated` (padre de la raíz permitida), **nunca `/`**; la identidad se comprueba con
   `lstat`/`fstat` y `(st_dev, st_ino)`; el destino se reabre con `O_RDONLY` y debe estar vacío.
7. **`locations`:** la sonda rellena siempre ambas claves. Sin `--dir-privado`, `termux_privado`
   queda `{"status": "NOT_EXECUTED"}` — es lo esperado en C7 y **no** es un fallo.
8. **`status` global:** se agrega de las ubicaciones ejecutadas; `PASS` sólo si todas son `PASS`.
9. **JSON persistido:** contiene `probe_id`, `probe_name`, `probe_version`, `timestamp_utc`,
   `platform`, `dependencies`, `cleanup_policy`, `locations`, `status`. El bloque `json_out`
   **no** forma parte del fichero: sólo aparece por consola (observado en C6).
10. **Política de conservación:** `cleanup_policy = MANUAL_ONLY_CONSERVED_FOR_INSPECTION`.

Cualquier divergencia entre estos hechos y el fichero acreditado por SHA-256 ⇒ **abortar**
(A-C7-03), no reinterpretar.

---

## 3. Arquitectura de la sesión C7

Todo lo que se escribe queda en **privado**. En el compartido sólo se crea el directorio dedicado y,
durante la ejecución futura, los artefactos que genera la sonda.

```
$HOME/
└── fase0_pc02_c7_<UTC>/                     ← sesión privada, hija directa de $HOME
    ├── registro/
    │   ├── sesion.txt                       ← B1: sesión, base, hora UTC
    │   ├── entrada.txt                      ← B2: candidata, SHA-256, versión, blob
    │   └── estado_c7.txt                    ← B9: PASS / FAIL_* / UNKNOWN / NOT_RUN
    ├── logs/
    │   ├── preflight.txt                    ← B3: dispositivo y entorno
    │   ├── dependencias.txt                 ← B4: python, numpy, cffi, soundfile, libsndfile, flags
    │   ├── plan.txt / plan_rc.txt           ← B6: salida de --plan (no ejecuta la sonda)
    │   ├── run.txt / run_err.txt            ← B7: stdout y stderr separados
    │   └── run_rc.txt                       ← B7: rc_run, rc_plan
    ├── control/                             ← B5/B8: comprobaciones del compartido
    │   ├── compartido_pre.txt               ← estado antes de la ejecución
    │   ├── compartido_post.txt              ← estado después
    │   └── auditoria.txt                    ← resultado de la auditoría posterior
    └── json/                                ← VACÍO antes de la ejecución
        └── resultado.json                   ← lo escribe la sonda (B7)

/storage/emulated/0/
└── fase0_pc02_c7_<UTC>/                     ← prefijo fase0_ obligatorio
    └── compartido/                          ← --dir-compartido (debe estar VACÍO)
        └── pc02_run_<UTC>_<pid>/            ← lo crea la sonda
            ├── sintetico_pc02.wav
            └── sintetico_pc02.flac
```

**Prohibiciones estructurales:** no se crea nada bajo `/storage/emulated/0` fuera de la carpeta
`fase0_pc02_c7_<UTC>/`; no se escribe JSON ni log alguno en el compartido; no se borra nada, ni
siquiera en caso de aborto.

---

## 4. Fases del protocolo

| Fase | Bloques | Qué hace | ¿Toca el compartido? | ¿Ejecuta la sonda? |
| --- | --- | --- | --- | --- |
| **Preparación** | B0, B1, B2 | barrera de entorno, sesión privada, acreditación de la candidata | no | no |
| **Preflight** | B3, B4, B5 | dispositivo, dependencias, directorio compartido dedicado | **sí (crear y leer)** | no |
| **Planificación** | B6 | `--plan` y su verificación | no | no |
| **Ejecución futura** | B7 | la sonda con `--dir-compartido` **exclusivamente** | sí | **sí** (sólo con autorización) |
| **Auditoría posterior** | B8, B9 | artefactos, hashes, identidades, clasificación | **sí (sólo lectura)** | no |

Secuencia estricta: **B0 → B1 → B2 → B3 → B4 → B5 → B6 → [auditoría de Cris + autorización] → B7 →
B8 → B9**. Ningún bloque se salta; ningún bloque se reordena.

---

## 5. Puntos críticos de seguridad del compartido

### 5.1 Los permisos POSIX del compartido NO son los del privado

`/storage/emulated/0` es un punto de montaje **FUSE** (almacenamiento emulado). Consecuencias que el
protocolo **no** puede dar por supuestas:

| Suposición del privado | En el compartido |
| --- | --- |
| bits `rwx` de `$HOME` describen el acceso efectivo | los permisos efectivos dependen del demonio FUSE y de la política de Android, no de los bits POSIX |
| `st_dev`/`st_ino` estables y significativos | pueden tener semántica distinta y no son un identificador global |
| `O_NOFOLLOW`/`O_DIRECTORY` con el mismo comportamiento | deben **comprobarse**, no asumirse |
| `fsync` garantiza durabilidad | un `fsync` correcto **no** garantiza durabilidad universal del compartido |

Por eso **B5 comprueba acceso efectivo** (crear, leer, enumerar) en lugar de inferirlo de los bits.

### 5.2 Errores de acceso ≠ ausencia de archivos

Toda comprobación distingue, en su mensaje y en su código de salida:

- **EACCES/EPERM** → `FAIL_ACCESO` (el objeto puede existir; no se ha podido comprobar),
- **ENOENT** → `FAIL_AUSENTE` (no existe),
- **tipo incorrecto o enlace** → `FAIL_TIPO`.

Nunca se escribe «no existe» a partir de un error de permisos. Los comandos del protocolo usan
`stat`/`lstat` con captura separada de `errno` y **no** usan `[ -e ]` como prueba de existencia
(tampoco detecta enlaces rotos).

### 5.3 Identidad `(st_dev, st_ino)` no es exclusividad

La identidad sirve para **reconocer** el mismo objeto entre dos comprobaciones. **No** demuestra que
nadie más pueda modificarlo, ni exclusividad, ni atomicidad. Documentarlo no es un formalismo: en el
compartido puede haber terceros procesos.

### 5.4 `fsync` no es durabilidad universal

La sonda hace `os.fsync` del JSON. En C7 eso acredita que la llamada no falló, **no** que el
contenido sea durable frente a reinicios, desmontajes o comportamiento del FUSE. No se declarará
durabilidad.

### 5.5 TOCTOU, mismo UID y terceros

Siguen vigentes los límites de R5/R6: la ventana TOCTOU se reduce pero **no se elimina**; no hay
inmunidad frente al mismo UID; no se demuestra exclusividad frente a terceros. En el compartido,
además, hay otras aplicaciones con acceso potencial.

### 5.6 Sin borrado automático

**Ningún bloque borra.** No se usa `rm`, `rmdir`, `find -delete`, `truncate` ni `> fichero_existente`.
Un aborto deja todo como está y lo documenta. La limpieza es **manual, posterior y fuera del
protocolo**.

---

## 6. Captura de stdout, stderr y código de salida sin `PIPESTATUS`

El protocolo **no usa tuberías** para invocar la sonda: redirige a ficheros y lee `$?` directamente.

```sh
set +e
"$PY" "$CAND" --ejecutar-sonda-fase0 --dir-compartido "$SHARED_DIR" --json-out "$JSON" \
      > "$SESION/logs/run.txt" 2> "$SESION/logs/run_err.txt"
rc_run=$?
set -e
```

Motivos, explícitos:

1. **No hay `PIPESTATUS` que capturar**, así que no existe la clase de defecto H-02 (una asignación
   reemplaza el arreglo y se pierde el segundo código).
2. **stdout y stderr quedan separados**: un diagnóstico en stderr no contamina el JSON de stdout.
3. `$?` es el código **real** de la sonda, sin normalizar; se escribe tal cual en `logs/run_rc.txt`.
4. `set +e`/`set -e` envuelve **sólo** la invocación, con restauración explícita.
5. `pipefail` no interviene porque no hay pipeline; no se desactiva nada ni se usa `|| true`.

---

## 7. Clasificación del resultado

### 7.1 PASS — requiere **todas** las condiciones

| # | Condición |
| --- | --- |
| 1 | `rc_run == 0` |
| 2 | `json/resultado.json` escrito, parseable y con `probe_version == "1.5.2-at01r6"` |
| 3 | `locations.android_compartido.status == "PASS"` |
| 4 | `locations.termux_privado.status == "NOT_EXECUTED"` (C7 no ejecuta privado) |
| 5 | `status` global `== "PASS"` |
| 6 | B1 y B2 `PASS` en WAV **y** en FLAC |
| 7 | referencias independientes: `cross_check_max_abs_diff == 0.0` en WAV y en FLAC |
| 8 | H3: `status == PASS`, `strategy == "anclaje_privado_descenso_relativo"`, `root_slash_used == false`, `symlinks_followed == false`, `destination_identity_confirmed == true`, `empty_dir_confirmed == true` |
| 9 | artefactos: directorio + WAV + FLAC presentes, del tipo correcto, tamaños > 0, `sha256` y `(st_dev, st_ino)` **iguales** a los del JSON |
| 10 | auditoría B8 sin discrepancias |
| 11 | `cleanup_policy == "MANUAL_ONLY_CONSERVED_FOR_INSPECTION"` |

### 7.2 FAIL

Cualquier condición de §7.1 falsa; `status` del JSON `== "FAIL"`; o **error de acceso** en cualquier
comprobación (EACCES/EPERM ⇒ `FAIL_ACCESO`, nunca PASS y nunca «no existe»).

### 7.3 UNKNOWN

- JSON no escrito o no parseable, con `rc_run == 0` (evidencia canónica incompleta);
- `rc_run != 0` sin diagnóstico concluyente;
- falta cualquier evidencia del registro (`sesion.txt`, `entrada.txt`, `preflight.txt`,
  `dependencias.txt`, `plan.txt`);
- el entorno observado no coincide con el declarado (versión de Python, dependencias, UID, rutas);
- la ubicación compartida quedó `NOT_EXECUTED` por un error de invocación.

### 7.4 NOT_RUN

C7 no ejecutado (estado de **esta** preparación) o abortado antes de B7 por precondición
(A-C7-xx): se registra el motivo exacto y **no** se convierte en PASS ni en UNKNOWN.

---

## 8. Reglas de evidencia

1. **Nada se reconstruye a posteriori.** Los ficheros de `logs/` y `registro/` los escriben los
   bloques, en el momento, con `>` **sólo sobre nombres que no existen** (el protocolo aborta si
   existen: A-C7-05).
2. **La sesión es única por ejecución** (`fase0_pc02_c7_<UTC>`): la unicidad del nombre es la que
   evita colisiones, no los sufijos.
3. **Los artefactos del compartido no se copian al privado** en esta fase; se referencian por ruta,
   tamaño, hash e identidad. Copiar sería crear evidencia nueva, no auditarla.
4. **El JSON de la sonda es la evidencia canónica**; el estado del protocolo (`estado_c7.txt`) es una
   clasificación derivada y siempre cita el JSON.
5. **Los logs no se editan**: si un bloque falla, se añade un fichero nuevo de error, no se reescribe
   el existente.

---

## 9. Qué NO se afirmará nunca al cerrar C7

- que el almacenamiento compartido esté **validado en general** (sólo se valida esta carpeta dedicada);
- que PC-02 esté completo, ni que la Fase 0 lo esté;
- que exista **ganador** entre B1 y B2;
- que `(st_dev, st_ino)` garantice **exclusividad** o inmunidad;
- que `fsync` garantice **durabilidad** del compartido;
- que PC-01, PC-03 o PC-04 estén validados;
- que exista **autorización de integración** en Hardened, EVO o MQR;
- que el proyecto 6G.1 esté desbloqueado.

---

## 10. Autorización y trazabilidad

| Requisito | Estado |
| --- | --- |
| Auditoría de Cris sobre este protocolo | **PENDIENTE** |
| Autorización expresa del usuario para ejecutar C7 | **PENDIENTE** |
| Ejecución de C7 | **NO REALIZADA** |
| `android_compartido` en esta misión | **NOT_EXECUTED** |

El bloque B7 exige la variable `C7_AUTORIZADO=SI`; sin ella **no se ejecuta** (código 90). Es un
cerrojo deliberado: el paquete se puede revisar y copiar sin riesgo de lanzar la sonda por accidente.
