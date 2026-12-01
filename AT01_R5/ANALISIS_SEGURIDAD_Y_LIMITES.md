# AT-01-R5 — Análisis de seguridad y límites del anclaje H3

**Candidata:** `AT01_R5/candidata/sonda_pc02_soundfile_io_at01r5.py` (`1.5.1-at01r5`)
**Ámbito:** validación del directorio destino y del directorio de `--json-out` antes de crear cualquier objeto, y emisión del informe cuando alguna validación falla.
**Alcance de la evidencia:** pruebas **en Linux**. Android 16/Termux queda **`UNKNOWN`/`NOT_RUN`**; ver §7.

---

## 1. Modelo de amenaza considerado

| # | Amenaza | Relevancia en este contexto |
| --- | --- | --- |
| T1 | Ruta relativa, con `.`/`..`, `//`, o fuera de la raíz permitida | error de configuración del usuario |
| T2 | Enlace simbólico (vivo o **roto**) en cualquier componente | redirección de la escritura a otro lugar |
| T3 | Sustitución de un componente entre la comprobación y el uso (TOCTOU) | otro proceso, o el propio usuario, cambia el directorio |
| T4 | Destino no vacío o ya utilizado | mezcla de evidencia entre ejecuciones |
| T5 | Escritura sobre un artefacto existente | pérdida de evidencia previa |
| T6 | Error de acceso interpretado como «no hay nada» | falsos `PASS` por ausencia silenciosa |
| T7 | Confusión de identidad entre objetos distintos con el mismo nombre | `lstat` frente a `fstat` |
| T8 | Fallo de escritura del JSON que oculta el diagnóstico | pérdida del motivo real de un `FAIL` |
| T9 | Escritura en un directorio protegido (el del propio módulo, la raíz de la sesión) | corrupción de la evidencia o del código |
| T10 | Modificación concurrente por otro proceso **con el mismo UID** | no defendible en el modelo POSIX |

Fuera de alcance declarado: adversario con el **mismo UID** que ya controla el árbol (T10), kernel o sistema de archivos comprometidos, y ataques de canal lateral.

---

## 2. Defensas y límites, comprobación por comprobación

| Comprobación | Amenazas | Defensa efectiva | Límite declarado |
| --- | --- | --- | --- |
| Validación léxica (absoluta, canónica, sin `//`, sin `.`/`..`, bajo la raíz permitida, primer subdirectorio `fase0_`, segmentos prohibidos) | T1 | rechazo **antes** de tocar el sistema de archivos | no verifica el árbol real; para eso están los pasos siguientes |
| Ancla = ancestro accesible más profundo (**nunca `/`**) | T2, T3 | minimiza el prefijo que resuelve el núcleo; el ancla se abre con `O_NOFOLLOW` | los componentes **por encima** del ancla no se abren uno a uno |
| Contraste `realpath(ancla) == ancla` | T2 | detecta enlaces en el prefijo y **rechaza** | `realpath` se usa sólo como contraste, **nunca** como mecanismo de anclaje; en sistemas de archivos con rutas sintéticas puede no ser concluyente (se trataría como rechazo, nunca como aceptación) |
| `O_DIRECTORY \| O_NOFOLLOW` en cada componente | T2, T7 | el núcleo falla si el componente es un enlace o no es directorio | protege el **último** componente de cada `openat`, no los intermedios del prefijo ya resueltos |
| `os.lstat(comp, dir_fd=…)` + `S_ISLNK` + `S_ISDIR` | T2, T7 | rechazo explícito, mensaje con rol y nombre | ventana entre `lstat` y `open` |
| `fstat(fd)` == `lstat(comp)` en `(st_dev, st_ino)` | T3, T7 | detecta que el objeto abierto no es el observado | no detecta sustitución **posterior** al `fstat` |
| Relectura del componente tras abrirlo | T3 | testigo adicional: si la identidad cambia entre las dos lecturas ⇒ rechazo | reduce, **no elimina**, la ventana TOCTOU |
| Cierre del descriptor anterior y transferencia explícita | fuga de recursos | un solo descriptor vivo por nivel | verificado con `/proc/self/fd` (`R5-A-09`, `R5-B-08`) |
| Reapertura del destino con `O_RDONLY \| O_DIRECTORY \| O_NOFOLLOW` | T3, T6 | acredita que el destino se puede **leer**; con `O_PATH` no se puede enumerar | si la reapertura falla ⇒ `FAIL`, nunca `PASS` |
| Verificación de identidad tras la reapertura | T3 | el descriptor de enumeración es el mismo objeto que el alcanzado | misma ventana que el punto anterior |
| `scandir` vacío | T4 | impide mezclar evidencia | no comprueba el contenido de los objetos, sólo la ausencia de entradas |
| Inodo protegido (`.` y directorio del módulo) al llegar a componentes en o bajo la raíz permitida | T9 | impide usar como destino el propio código o el directorio actual protegido | compara `(st_dev, st_ino)` observados en el momento de la validación |
| `_write_json_exclusive` con `O_CREAT\|O_EXCL\|O_NOFOLLOW` | T5 | no sobrescribe; falla con `EEXIST` | `O_EXCL` cubre el **nombre final**, no los componentes intermedios |
| Directorio de `--json-out` validado con el mismo anclaje | T1…T4, T9 | mismas garantías que el destino | añade la exigencia heredada de R4: el directorio debe estar **vacío** |
| `_attempt_json_out` captura `Exception` y **re-propaga** `BaseException` | T8 | el diagnóstico se conserva; `KeyboardInterrupt`/`SystemExit` intactos | no convierte un fallo de escritura en éxito |
| Estado degradado a `UNKNOWN` si falla la escritura exigida | T8 | nunca `PASS` sin evidencia canónica persistida | `PASS` de la sonda puede coexistir con `UNKNOWN` del conjunto: es deliberado |

---

## 3. Propiedades fail-closed verificadas

1. **Sin ancla accesible ⇒ `FAIL`.** No se recurre a `/` ni se asume el prefijo.
2. **Sin `O_RDONLY` en el destino ⇒ `FAIL`.** `O_PATH` no acredita contenido.
3. **Error de `lstat`, `fstat`, `open` o `scandir` ⇒ `FAIL` con motivo.** Nunca se traduce en «no existe», «vacío» ni `PASS` (caso `R5-A-08`).
4. **Discrepancia de identidad o sustitución ⇒ `FAIL`** (casos `R5-A-05`, `R5-A-06`).
5. **Enlace en cualquier componente ⇒ `FAIL`** (caso `R5-A-04`, cuatro variantes).
6. **Fallo de la escritura canónica ⇒ no `PASS`** (caso `R5-B-06`: `UNKNOWN` + `status_reason`, rc=1).
7. **`BaseException` no se captura** (caso `R5-B-07`).
8. **Ningún artefacto se sobrescribe** (caso `R5-B-01`); la política de conservación sigue siendo `MANUAL_ONLY_CONSERVED_FOR_INSPECTION`.

---

## 4. Higiene de descriptores

- Cada `open` exitoso tiene un único propietario; el descenso transfiere la propiedad nivel a nivel y cierra el anterior **antes** de continuar.
- `_h3_descender` cierra todos los descriptores que abrió si falla, también ante excepción (`finally` con bandera de transferencia).
- La validación completa cierra el destino si algo falla después de alcanzarlo (`finally` sobre el descriptor de salida).
- `_attempt_json_out` no retiene descriptores: `_write_json_exclusive` cierra `fd` (fichero) y `fd_parent` (directorio) en `finally`.
- Medición: `/proc/self/fd` antes/después de recorrer los caminos válido, no vacío, inexistente, enlace y sustituido ⇒ **sin variación** (`R5-A-09`), y tras tres ejecuciones de `main()` con doble fallo ⇒ **sin variación** (`R5-B-08`).

---

## 5. Concurrencia y modificaciones del mismo UID

- **No se afirma exclusividad.** El anclaje no toma bloqueos, no usa `O_EXCL` para directorios y no impide que otro proceso cree o borre entradas.
- La ventana TOCTOU se **reduce** (ancla profunda, `O_NOFOLLOW`, doble lectura por componente, identidad verificada tras la reapertura) pero **no se elimina**.
- Un proceso con el **mismo UID** que ya controla `$HOME` puede, en teoría, sustituir un directorio entre la última comprobación y el primer `mkdir`/`open` de creación. Ese escenario queda **fuera del modelo**: no hay primitiva POSIX portátil que lo cierre, y no se simula.
- Lo que sí queda garantizado: **si** la sustitución ocurre en el momento de la comprobación, el proceso **falla** en lugar de escribir; y **si** la escritura de evidencia falla, no hay `PASS`.

---

## 6. ¿Se ha debilitado algo de R4?

No. Comparación explícita:

| Comprobación de R4 | R4 | R5 |
| --- | --- | --- |
| Ruta absoluta/canónica, sin `//`, `.`/`..` | sí | **sí (idéntica)** |
| Raíz permitida y primer subdirectorio `fase0_` | sí | **sí (idéntica)** |
| Segmentos prohibidos | sí | **sí (idéntica)** |
| Rechazo de symlinks | sí, desde `/` | **sí**, en el ancla y en **cada** componente del descenso |
| `lstat`/`fstat` y `(st_dev, st_ino)` | sí | **sí**, y además relectura por componente |
| Tipo de directorio | sí | **sí** |
| Inodo protegido | sí | **sí** |
| Directorio vacío | sí | **sí** (con reapertura `O_RDONLY` obligatoria) |
| Anclaje en `/` | **sí (falla en Android)** | **eliminado**; sustituido por anclaje privado |
| `realpath` como sustituto de anclaje | no | **no** (sólo contraste) |
| Errores de acceso → ausencia | no | **no** (`FAIL` explícito) |
| `O_EXCL` y no sobrescritura | sí | **sí** |

Añadidos: `anchor_report` con trazabilidad por candidato y por componente, `opath` marcado por componente, y el bloque de transporte `json_out` en el informe.

---

## 7. Android 16 / Termux: lo que sigue sin demostrarse

| Punto | Estado | Qué faltaría |
| --- | --- | --- |
| `open`/`openat` con estos flags en bionic (Termux ARM64) | **UNKNOWN** | ejecución autorizada en el dispositivo |
| `O_PATH` disponible y utilizable como `dir_fd` en bionic | **UNKNOWN** | idem |
| `realpath` sobre `$HOME`, `$PREFIX` y `/storage/emulated/0` | **UNKNOWN** | idem (hoy se usa sólo como contraste; un resultado inesperado provoca rechazo, no aceptación) |
| Estabilidad de `(st_dev, st_ino)` en `/storage/emulated/0` (FUSE) | **UNKNOWN** (heredado de R3/R4: `R-05`) | idem |
| Coste real (número de `openat`) del descenso por componente | **UNKNOWN** | idem |
| Cierre de descriptores bajo el gestor de actividades de Android | **UNKNOWN** | idem |

Lo único que aporta esta misión sobre Android es: **el diseño ya no requiere abrir `/` ni atravesar `/data` desde un descriptor `O_PATH` de la raíz**, que son exactamente las dos operaciones que el dispositivo deniega.

---

## 8. Declaraciones que este documento NO hace

- No afirma que el anclaje sea **universalmente** seguro ni inmune a un atacante con el mismo UID.
- No afirma que el anclaje sustituya a la comprobación de contenido del directorio (vacío) ni a la de inodo protegido: son complementarias.
- No afirma atomicidad, ni exclusividad, ni ausencia de TOCTOU.
- No declara `PASS` de Android/Termux a partir de pruebas Linux.
- No declara PC-02 validado, ni Fase 0 validada, ni ganador entre B1 y B2.
- No declara aceptada esta revisión: la aceptación es de Cris tras auditoría independiente.
