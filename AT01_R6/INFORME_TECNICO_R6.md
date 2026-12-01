# AT-01-R6 — Informe técnico: coherencia del plan de ejecución H3

**Misión:** AT-01-R6 — corrección de coherencia del plan de ejecución H3
**Candidata:** `AT01_R6/candidata/sonda_pc02_soundfile_io_at01r6.py` (`1.5.2-at01r6`), sha256 `cef96275…709f`, blob `b986cf3d…0a56`
**Base:** `AT01_R5/candidata/sonda_pc02_soundfile_io_at01r5.py` (`1.5.1-at01r5`, `ffe79ba1…1013`, blob `f6c3c905…9124`), commit `44f42d6b18cd8684d1d260e18200f7efd2cb5566`
**Fuente congelada (no modificada):** `herramientas/fase0_termux_6g1/sonda_pc02_soundfile_io.py`, `428f43e6…5081f`
**Evidencia:** Linux, tres entornos. **Android/Termux: `NOT_RUN`.** **R6 no está aceptada**: la adjudicación es de Cris.

---

## 1. Defecto que corrige R6

R5 cambió el anclaje H3 —de abrir `/` a anclar en un ancestro accesible y descender con
descriptores relativos— pero **no actualizó `build_plan_description()`**, la función que produce
la salida de `--plan`. El resultado era una contradicción verificable:

| | R5 |
| --- | --- |
| Código (`_validate_and_open_isolated_empty_dir`) | ancla = ancestro accesible; descenso con `dir_fd`; `O_PATH` sólo de tránsito; reapertura `O_RDONLY` obligatoria |
| `--plan` (`operations_if_authorized[0]`) | «Abrir '/' como descriptor de directorio y recorrer componente a componente (lstat + open O_DIRECTORY\|O_NOFOLLOW + comparación lstat/fstat)…» |

El texto describía una operación que el código ya no realiza y que, además, **es imposible en el
dispositivo** (`open("/")` ⇒ EACCES). Cualquier auditor que leyera `--plan` habría concluido algo
falso sobre lo que hace la sonda; y un usuario que autorizara la ejecución a partir del plan habría
autorizado una operación distinta de la real.

**Decisión de alcance:** se corrige la descripción y se añaden pruebas que la atan al código; **no**
se toca la implementación del anclaje. La inspección no reveló ningún defecto de implementación,
así que no se amplió el alcance (§3 del encargo).

---

## 2. Qué se ha cambiado

Diff completo: `DIFF_R5_R6.patch` (9 hunks, `+145/−17`; R5 3250 líneas → R6 3384). Resumen:

| # | Cambio | Tipo |
| --- | --- | --- |
| 1 | `PROBE_VERSION` → `1.5.2-at01r6` | metadato |
| 2 | `CANDIDATE_PROVENANCE`: padre = R5 (ruta, sha256, blob, commit `44f42d6`); `scope` reescrito al alcance real de R6 | metadato |
| 3 | Docstring de cabecera: bloque de alcance de R6 | documentación |
| 4 | `operations_if_authorized[0]` sustituida por **tres** operaciones fieles (ancla accesible, descenso relativo, reapertura `O_RDONLY` + vacío + papel de `realpath`) | descripción |
| 5 | Nuevo bloque `h3_anchor` en el plan: estrategia, orden de candidatas, validación del ancla, descenso, comprobaciones por componente, política de `O_PATH`, reapertura, vacío, papel de `realpath`, TOCTOU, mismo UID, `fail_closed`, `limits` y 12 `claims` | descripción estructurada |
| 6 | Constantes `H3_FLAGS_READONLY_LABEL` / `H3_FLAGS_OPATH_LABEL` y uso de ellas en `_h3_open_component` (las cadenas eran literales idénticos) | coherencia por construcción |
| 7 | `H3_PLAN_CLAIMS` + `_h3_plan_block()`: el plan se deriva de las **mismas** constantes que la implementación | coherencia por construcción |

**Cambio de comportamiento: ninguno.** Las dos únicas líneas de código de ejecución modificadas
(`_h3_open_component`) sustituyen un literal por una constante con **el mismo contenido exacto**:

```
-        return fd, "O_RDONLY|O_DIRECTORY|O_NOFOLLOW", None
+        return fd, H3_FLAGS_READONLY_LABEL, None            # == "O_RDONLY|O_DIRECTORY|O_NOFOLLOW"
-            return fd, "O_PATH|O_DIRECTORY|O_NOFOLLOW", None
+            return fd, H3_FLAGS_OPATH_LABEL, None           # == "O_PATH|O_DIRECTORY|O_NOFOLLOW"
```

Las 70 pruebas heredadas de R5 siguen pasando **sin modificarlas** (salvo el cambio de import y la
versión esperada), lo que es la prueba directa de que el comportamiento no cambió.

---

## 3. Contenido del plan corregido (extracto literal)

`operations_if_authorized` (ahora 10 entradas; las tres primeras son las del anclaje):

1. «Validar la ruta destino y elegir un ancla ACCESIBLE: se prueban como ancla los ancestros del
   destino, del más profundo al más superficial, terminando en el padre de la raíz permitida
   ($HOME o /storage/emulated/0). '/' nunca se abre ni se usa como ancla.»
2. «Descender desde esa ancla componente a componente con dir_fd y O_DIRECTORY|O_NOFOLLOW,
   comprobando en cada paso que el componente no es un enlace, que es un directorio real y que
   (st_dev, st_ino) coincide entre lstat y fstat, y releyendo el componente para detectar
   sustituciones. Si la apertura con O_RDONLY se deniega se atraviesa con O_PATH, que no permite
   leer ni enumerar.»
3. «Reabrir el directorio destino con O_RDONLY|O_DIRECTORY|O_NOFOLLOW sobre el descriptor
   alcanzado (si la reapertura falla, la validación es FAIL; O_PATH no acredita el contenido) y
   comprobar con os.scandir que está vacío antes de crear objetos. os.path.realpath se usa sólo
   para contrastar la canonicidad del ancla.»

Bloque `h3_anchor` (claves principales):

| Clave | Contenido |
| --- | --- |
| `strategy` | `anclaje_privado_descenso_relativo` (la constante del código) |
| `root_slash_used` | `false` |
| `anchor_selection` | ancestros del destino, del más profundo al más superficial, terminando en el padre de la raíz permitida; `/` nunca es candidata |
| `anchor_candidates_order` | `padre_del_destino -> … -> raiz_permitida -> padre_de_la_raiz_permitida` |
| `anchor_validation` | 4 pasos: `lstat` (real, no enlace), `realpath` como **contraste** («el resultado NO se usa para abrir nada»), apertura `O_RDONLY\|O_DIRECTORY\|O_NOFOLLOW` con respaldo `O_PATH`, `fstat` + identidad |
| `descent` | componente a componente con `dir_fd` (`openat`), «sin suponer que '/' pueda abrirse como directorio» |
| `per_component_checks` | `lstat` con `dir_fd`, rechazo de enlaces/no-directorios, apertura, `fstat` e identidad, **relectura** del componente, cierre del padre, inodo protegido |
| `flags.readonly` / `flags.opath` | `O_RDONLY\|O_DIRECTORY\|O_NOFOLLOW` / `O_PATH\|O_DIRECTORY\|O_NOFOLLOW` |
| `opath_policy` | tránsito únicamente; «no permite leer ni enumerar»; «nunca se acepta como descriptor del destino» |
| `destination_reopen` + `destination_reopen_flags` | reapertura **obligatoria** con `O_RDONLY\|O_DIRECTORY\|O_NOFOLLOW`; si falla ⇒ FAIL, «porque O_PATH no basta para acreditar el contenido» |
| `empty_dir_check` | `os.scandir` sobre el descriptor `O_RDONLY`; debe estar vacío |
| `realpath_role` | «sólo contrasta la canonicidad…; no es mecanismo de anclaje ni sustituye a las comprobaciones con descriptores» |
| `toctou` | «se reduce con la relectura por componente, pero no se elimina» |
| `same_uid` | «no hay inmunidad frente a otro proceso con el mismo UID…» |
| `limits` | las 6 limitaciones de R5 (`H3_R5_LIMITS`), sin rebajar ninguna |
| `claims` | 12 afirmaciones identificadas (`no_root_open`, `anchor_selection`, `relative_descent`, `identity_lstat_fstat`, `substitution_reread`, `opath_traversal_only`, `destination_readonly_reopen`, `empty_dir_scan`, `realpath_crosscheck_only`, `fail_closed`, `toctou_not_eliminated`, `same_uid_not_immune`) |

Ninguna afirmación del plan describe una comprobación que el código no realice: cada `claim` está
atada por prueba (P-08 a las constantes, P-09 al comportamiento observado con `os.open`
instrumentado, P-10 a la inyección de fallo).

---

## 4. Pruebas

### 4.1 Casos nuevos (`test_plan_coherence.py`, 14)

| Caso | Comprueba | Evidencia |
| --- | --- | --- |
| `R6-P-01` | `--plan` por CLI: JSON válido, rc 0, `status: NOT_EXECUTED`, versión `1.5.2-at01r6` | REAL (subproceso) |
| `R6-P-02` | el plan **no** describe abrir `/` como ancla (operaciones y bloque `h3_anchor`, salvo `limits`) | ESTÁTICO |
| `R6-P-03` | describe ancla accesible + descenso relativo con `dir_fd`/`openat`/componente a componente | ESTÁTICO |
| `R6-P-04` | `O_PATH` sólo tránsito; no permite leer/enumerar; nunca descriptor del destino | ESTÁTICO |
| `R6-P-05` | reapertura obligatoria con `O_RDONLY` y FAIL si no se logra; la etiqueta coincide con los flags reales | ESTÁTICO + flags |
| `R6-P-06` | `realpath` como contraste de canonicidad, no como mecanismo de anclaje | ESTÁTICO |
| `R6-P-07` | TOCTOU no eliminado y sin inmunidad frente al mismo UID; `limits` idénticos a los del código | ESTÁTICO |
| `R6-P-08` | estrategia, etiquetas de flags, `claims` y `limits` del plan **son** las constantes del módulo | ESTÁTICO |
| `R6-P-09` | comportamiento: no se abre `/`; sólo el ancla sin `dir_fd`; cada componente una vez con `dir_fd`; **una** reapertura final `.` con `O_RDONLY` y sin `O_PATH` | REAL (`os.open` instrumentado, HOME temporal) |
| `R6-P-10` | sin `O_RDONLY` en el destino ⇒ **FAIL** («O_PATH no basta»), nunca PASS | INYECCIÓN |
| `R6-P-11` | el plan no promete atomicidad, exclusividad, inmunidad ni protección universal | ESTÁTICO |
| `R6-P-12` | diferencial: el plan de R5 contenía «Abrir '/'» y el de R6 no; R5 intacta (sha256) | DIFERENCIAL |
| `R6-P-13` | `main(["--plan"])` no abre directorios ni `/`; salida JSON parseable; rc 0 | REAL |
| `R6-P-14` | el plan es determinista entre invocaciones | REAL |

### 4.2 Regresión (70 casos heredados, sin cambios de contrato)

`R5-A-01…A-09` (anclaje H3), `R5-B-01…B-08` (informe y errores), `H1 CFFI`, `H2 KeyboardInterrupt/SystemExit`,
`H3-A` cierre nativo, `H3-B` identidad y límites, `R4 doble flush`, contrato compartido (WAV y FLAC sintéticos):
**70/70 PASS** en los dos entornos con pila de audio.

### 4.3 Entornos y resultados

| Entorno | Pila | Resultado |
| --- | --- | --- |
| **A** | Python 3.11.2, cffi 2.1.1, numpy 2.4.6, soundfile 0.14.0, libsndfile 1.2.2 | **84/84 PASS** |
| **B** | Python 3.11.2, cffi 2.0.0, numpy 1.26.4, soundfile 0.12.1, libsndfile 1.2.0 | **84/84 PASS** |
| **C** | Python 3.11.2 del sistema, sin numpy ni soundfile | 25 PASS + 59 `NOT_RUN` (sin pila de audio) |
| **Android/Termux** | — | **`NOT_RUN`** (84) |

Kernel `Linux 6.1.158+ x86_64`, Debian 12, glibc 2.36. Los 14 casos de coherencia del plan **sí**
se ejecutan en el entorno mínimo: no dependen de la pila de audio.

### 4.4 Incidencias reales durante la construcción (no ocultadas)

1. `R6-P-06`, `R6-P-07`, `R6-P-11` fallaron en la primera ejecución por **desajustes de redacción**
   entre la prueba y el texto (`contrasta` vs `contraste`; `no hay inmunidad` vs `sin inmunidad`).
   Se ajustaron las expectativas al texto real, no al revés.
2. `R6-P-10` falló y **destapó una laguna real**: `destination_reopen` no decía que `O_PATH` no
   acredita el contenido, aunque el código sí lo rechaza con ese motivo. Se corrigió **el plan**
   (añadido «porque O_PATH no basta para acreditar el contenido»), no la prueba.

Que las pruebas detecten redacción y destapen lagunas es exactamente su función.

---

## 5. Límites

- **Android/Termux no se ha medido.** `--plan` es texto: no se ha ejecutado en el dispositivo, y la
  coherencia demostrada es entre el texto y el código **en Linux**.
- La coherencia se comprueba contra el código de esta candidata; si en el futuro se cambia el
  anclaje, las pruebas P-02…P-10 fallarán, que es el objetivo.
- No se demuestra nada nuevo sobre el anclaje: R6 **no añade ni quita garantías** (§`ANALISIS_SEGURIDAD_Y_LIMITES.md`).
- No se ha ejecutado la sonda PC-02, ni B1/B2 sobre audio, ni sondas de Fase 0, ni nada en el teléfono.

## 6. Declaración de estados

| Elemento | Estado |
| --- | --- |
| Coherencia plan ⇄ código (Linux) | **PASS** (14/14) |
| Regresión R5 + H1/H2/H3-A/H3-B (Linux) | **PASS** (70/70 en A y B) |
| Coherencia plan ⇄ comportamiento en **Android 16/Termux** | **NOT_RUN / UNKNOWN** |
| PC-02 validado | **NO** |
| Fase 0 validada | **NO** |
| R6 aceptada | **NO** (adjudicación de Cris) |
