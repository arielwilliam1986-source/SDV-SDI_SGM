# FASE 6G.1 — CORRIGENDUM FINAL DE ADJUDICACIÓN CRIS SOBRE LA ESPECIFICACIÓN UNIFICADA F

- **Destinatario y autoridad de revisión y adjudicación técnica:** CRIS (ChatGPT)
- **Proyecto / Fase:** `SDV-SDI_SGM` — Fase `6G.1`
- **Naturaleza del documento:** `CORRIGENDUM NORMATIVO FINAL — SOLO DOCUMENTACIÓN — CERO EJECUCIÓN`
- **Estado del runner y de la Serie S:** `NO AUTORIZADOS` — Serie S en estado **`NOT_EXECUTED`** (`validacion_dinamica = "PENDIENTE"`)
- **Estado de revisión:** `PENDIENTE_REVISION_CRIS`
- **Repositorio / Rama:** `https://github.com/arielwilliam1986-source/SDV-SDI_SGM` (`arena/745dadaf-sdv-sdi-sgm`)
- **Commit base obligatorio (padre exacto):** `7acb26f53c1077db124697fe5247816744b52dfe` (`17_especificacion_unificada_implementacion_F/`)
- **Fecha:** 2026-11-28 (UTC)

> **ALCANCE VINCULANTE Y NO AUTORIZACIÓN:** Este corrigendum incorpora de forma aditiva las cuatro correcciones obligatorias (`A`, `B`, `C` y `D`) y los parámetros operativos adjudicados por CRIS sobre la especificación unificada publicada en `17_especificacion_unificada_implementacion_F/`, sin modificar ni eliminar ningún archivo de las carpetas `13`, `14`, `15`, `16` o `17`. En caso de divergencia puntual con `17_especificacion_unificada_implementacion_F/`, prevalece lo dispuesto en esta carpeta `18_corrigendum_especificacion_unificada_F/`. **Esta entrega no autoriza crear la carpeta `19_runner_serie_S/` ni implementar o ejecutar ningún código.**

---

## 1. Mapa exacto de apartados de `17_especificacion_unificada_implementacion_F/` actualizados por este corrigendum

| Documento de `17_especificacion_unificada_implementacion_F/` (intacto) | Apartado / líneas de referencia | Formulación en `17` que queda corregida | Regla vigente establecida en `18_corrigendum_especificacion_unificada_F/` |
|---|---|---|---|
| `ESPECIFICACION_UNIFICADA_VALIDACION_DINAMICA_F.md` y `SECUENCIA_SUPERVISOR_PROCESO_OBJETIVO.md` | `§4` (`F4`/`F5`, L75–76) y `§3` (`Pasos 4–5`, L49–58; diagrama L84–87) | Autorizaba `os.unlink` de una ranura basándose principalmente en `H4 == PASS` y `H5 == PASS` más `F5`, sin exigir conjuntamente en la compuerta de borrado `H1a`, `H1b`, `H2 == PASS`, `H3 == PASS`, cero `UNKNOWN` y confirmación persistida del anexo `F5`. | **Corrección A (`§2` y `MATRIZ_AUTORIZACION_LIMPIEZA_POR_RECURSO.md`):** la autorización de limpieza se evalúa **por ranura individual (`m0..m3`)** y exige conjuntamente **las 9 condiciones obligatorias**, sin inferir jamás `H2` ni `H3` a partir de `H4`/`H5`. |
| `ESPECIFICACION_UNIFICADA_VALIDACION_DINAMICA_F.md` y `SECUENCIA_SUPERVISOR_PROCESO_OBJETIVO.md` | `§4` (`F5`, L76), `§5.12` (L184) y `§3` (`Paso 5`, L54–58) | El proceso objetivo enviaba los resultados primitivos `F5` al supervisor pero ejecutaba `os.unlink` sin esperar confirmación de persistencia atómica del anexo `F5`. | **Corrección B (`§3` y `ANEXO_SELLADO_F5_Y_TIMEOUTS.md`):** protocolo obligatorio de 9 pasos donde el supervisor persiste un **anexo `F5` independiente** (`write` temporal + `fsync` + renombrado atómico + `fsync` directorio, sin tocar el registro `H1`–`H5`) y responde `F5_REGISTRADO_OK(mascara_definitiva)` **antes** de que el proceso objetivo pueda ejecutar ningún `unlink`. |
| `REVISION_CRIS_PENDIENTE.md` y `SECUENCIA_SUPERVISOR_PROCESO_OBJETIVO.md` | `§3.2` (L38, consulta sobre `10 s`) y `§5` (tabla de incidentes, L97) | El valor del timeout de barrera estaba pendiente de adjudicación y faltaba explicitar la prohibición de `SIGKILL` automático de recuperación. | **Corrección C (`§4` y `ANEXO_SELLADO_F5_Y_TIMEOUTS.md`):** timeout inicial adjudicado de **`30` segundos** por espera de barrera con reloj monotónico -> vencimiento = **`UNKNOWN`**, intento de `ABORTAR_SIN_LIMPIEZA` si el canal sigue disponible, cero limpieza automática y **prohibido usar `SIGKILL` automático**. |
| `ESPECIFICACION_UNIFICADA_VALIDACION_DINAMICA_F.md` y `MATRIZ_CRITERIOS_Y_RESULTADOS_F.md` | `§5.11` (`S7b`, L169) y `§4` fila `S7b` (L66) | Abreviaba la cadena como `m3 -> saved_dt -> metadata -> slice_m2 -> m2 -> mmap_2`, pudiendo sugerir erróneamente que `saved_dt` era propiedad apuntada por `m3`. | **Corrección D (`§5`):** tanto `m3.dtype` como la variable local `saved_dt` apuntan al **mismo `dtype_descriptor` compartido**, cuyos metadatos retienen `slice_m2 -> m2 -> mmap_2`, explicando con rigor por qué `m3` cae en `F3` mientras `saved_dt` sostiene `m2` hasta `F4`. |
| `REVISION_CRIS_PENDIENTE.md` | `§3.2` (L37–39: ubicación de futuro runner y ruta ejemplificada `/data/data/com.termux/...`) | Consultaba la ruta futura de un eventual runner y mencionaba una ruta fija de paquete Android. | **Parámetros adjudicados (`§6`):** ubicación futura reservada `"AUDITORIA_6G1_2026-11-27/19_runner_serie_S/"` (sin crearla ahora y siempre fuera de `motores/`); en Termux/Android, uso exclusivo de `"$TMPDIR"` validado dinámicamente dentro del espacio privado real de `"$PREFIX"`, sin rutas fijas de paquete y sin fallback a almacenamiento compartido. |

Todo el resto de `17_especificacion_unificada_implementacion_F/` (las decisiones `D1`–`D6`, las 6 fases canónicas `F0_PRE`..`F5_DISK_INTEGRITY`, los 12 casos `S1a`–`S8`, las 6 propiedades no colapsables y las definiciones `PASS`/`FAIL`/`UNKNOWN`/`NOT_EXECUTED`/`NO_OBSERVABLE`) permanece íntegramente vigente.

---

## 2. Corrección obligatoria A — Regla conjunta de 9 condiciones para autorizar limpieza por recurso

Queda revocada cualquier autorización de `os.unlink` basada únicamente en `H4 == PASS`, `H5 == PASS` y `F5`. La autorización de limpieza por el proceso objetivo se calcula **de forma individual por cada ranura `m_k` (`k ∈ {0, 1, 2, 3}`)** —no como un booleano global único del caso— y exige que se cumplan **conjuntamente las nueve condiciones siguientes**:

1. **Expectativa normativa de liberación en `F4`:** el diseño canónico del caso exige que esa ranura `m_k` esté liberada al alcanzar `F4_NATURAL_RELEASE`.
2. **Limpieza controlada en `H1a` y `H1b`:** para esa ranura `m_k`, `H1a` y `H1b` acreditan ausencia de referencias locales y de contenedores externos controlados que la retengan.
3. **`H2 == PASS` (propio, no inferido):** la sonda débil en el proceso objetivo acredita la desaparición efectiva del objeto `numpy.memmap` correspondiente a `m_k` (`arr_alive[k] == False`).
4. **`H3 == PASS` (propio, no inferido):** la sonda débil en el proceso objetivo acredita la desaparición natural del objeto `mmap.mmap` subyacente de `m_k` (`mmap_alive[k] == False`, sin haberse invocado `_mmap.close()` ni `mmap.close()`).
5. **`H4 == PASS`:** el supervisor externo completó una lectura íntegra de `/proc/<pid_objetivo>/maps` con `0` regiones VMA coincidentes con el `inode_key` de `m_k`.
6. **`H5 == PASS`:** el supervisor externo completó una lectura íntegra de `/proc/<pid_objetivo>/fd` y `fdinfo` aplicable con `0` descriptores abiertos coincidentes con el `inode_key` de `m_k`.
7. **Ausencia total de `UNKNOWN` en dimensiones obligatorias de la ranura:** ninguna dimensión obligatoria aplicable a `m_k` permanece en estado `UNKNOWN` (una observación `UNKNOWN` impide borrar el recurso afectado en cualquier circunstancia).
8. **`F5_DISK_INTEGRITY == PASS`:** sobre la ruta aún existente de `m_k`, `F5` acredita identidad (`os.lstat`: archivo regular `S_ISREG`, coincidencia exacta de `(dev_major, dev_minor, st_ino)` y `st_size`) e integridad de bytes (`SHA-256` estable en doble lectura secuencial).
9. **Registro persistido y confirmación explícita `F5_REGISTRADO_OK` por el supervisor:** el supervisor persistió atómicamente el anexo `F5` independiente y confirmó la inclusión de `m_k` dentro de la máscara definitiva mediante el protocolo de la Corrección B.

**Prohibición de inferencia cruzada:** queda prohibido inferir `H2` o `H3` a partir de `H4` o `H5` (por ejemplo, una VMA ausente o `0` descriptores nunca suple una sonda `weakref` viva o no evaluada).

**Aplicación específica a `S8`:**
- `m0`, `m1` y `m2` podrán autorizarse en `mascara_definitiva` **únicamente** si cada una de ellas satisface individualmente las condiciones `1..9`.
- `m3` permanece deliberadamente retenido por el contenedor cíclico autorreferente (`Condición 1` falsa, `H2/H3/H4` retenidos por diseño) y **jamás se autoriza para limpieza por el proceso objetivo**.
- El supervisor sólo podrá limpiar `m3` **después de `waitpid`** confirmando la terminación natural del proceso objetivo, previa verificación de propiedad e identidad (`os.lstat` coincidente con `inode_key[3]` y `S_ISREG`), y siempre que no pese ningún `UNKNOWN` sobre `m3`.
- `H1c-global` continúa invariablemente como **`NO_OBSERVABLE`** (no es una condición booleana de ranura, sino el límite permanente de observabilidad del heap completo).

---

## 3. Corrección obligatoria B — Sellado atómico independiente del anexo `F5` y confirmación `F5_REGISTRADO_OK`

Se sustituye la transición entre `F4_NATURAL_RELEASE`, `F5_DISK_INTEGRITY` y `unlink` por la secuencia estricta de **9 pasos**:

1. En la barrera quiescente de `F4_NATURAL_RELEASE`, el supervisor consolida y **sella atómicamente el registro `H1`–`H5`** (`archivo temporal -> fsync archivo -> renombrado atómico -> fsync directorio`).
2. El supervisor envía `SELLADO_OK` junto con la **máscara provisional de ranuras candidatas** (`mascara_provisional`, evaluada por ranura con las condiciones `1..7` de la Corrección A). Este mensaje habilita pasar a `F5_DISK_INTEGRITY`, pero **aún NO autoriza ningún `unlink`**.
3. El proceso objetivo ejecuta `F5_DISK_INTEGRITY` sobre los archivos todavía existentes en disco.
4. El proceso objetivo envía **exclusivamente resultados primitivos de `F5`** al supervisor por la tubería preexistente (`canal_obj_a_sup`) y queda detenido esperando respuesta en `canal_sup_a_obj`.
5. El supervisor construye un **anexo `F5` independiente** (sin modificar ni reescribir jamás el registro `H1`–`H5` ya sellado en el Paso 1), lo escribe en un archivo temporal propio, ejecuta `fsync` del archivo, lo renombra atómicamente a su ruta definitiva y ejecuta `fsync` del directorio.
6. **Sólo después de persistir el anexo `F5`**, el supervisor responde `F5_REGISTRADO_OK` con la **máscara definitiva de ranuras autorizadas** (`mascara_definitiva`: ranuras de `mascara_provisional` cuyo `F5` individual es `PASS` y sin ningún `UNKNOWN`).
7. El proceso objetivo ejecuta `os.unlink` **únicamente** sobre las ranuras incluidas en `mascara_definitiva` que hayan superado todas sus condiciones individuales `1..9` (verificando `os.lstat` justo antes de cada `unlink`).
8. Si el proceso objetivo **no recibe `F5_REGISTRADO_OK`** (por fallo del supervisor, cierre de canal, error o vencimiento del timeout de `30 s`), **no ejecuta ningún `unlink`**, termina naturalmente si puede y conserva intactos los recursos.
9. El anexo `F5` coexiste como artefacto inmutable separado y jamás altera ni sobrescribe el registro `H1`–`H5` previamente sellado.

---

## 4. Corrección obligatoria C — Timeout de barrera adjudicado (`30 segundos`)

Se incorpora como regla obligatoria del protocolo de barreras:

1. **Plazo inicial adjudicado:** `30` segundos por cada espera individual de barrera entre supervisor y proceso objetivo, medido exclusivamente mediante **reloj monotónico** (`time.monotonic()` / `time.monotonic_ns()`).
2. **Clasificación en caso de vencimiento:** el agotamiento de los `30` segundos clasifica la operación y el caso en **`UNKNOWN`** (nunca `PASS`).
3. **Actuación segura ante vencimiento:**
   - intentar enviar `ABORTAR_SIN_LIMPIEZA` cuando el canal siga disponible sin bloqueo indefinido;
   - **prohibida toda limpieza automática ante timeout** (ni en el proceso objetivo ni en el supervisor);
   - **prohibido utilizar `SIGKILL` como mecanismo automático de recuperación**;
   - si no puede confirmarse la terminación natural del proceso objetivo, conservar intactos todos los archivos temporales y toda la evidencia registrada.
4. **Límite interpretativo expreso:** el valor de `30` segundos es un umbral prudencial de control de espera; **no se presenta como garantía de rendimiento ni como prueba de que cualquier dispositivo Android/Termux responderá siempre dentro de ese plazo**.

---

## 5. Corrección obligatoria D — Representación exacta del grafo de referencias de `S7b`

Sin modificar retrospectivamente los archivos históricos de carpetas anteriores y manteniendo inalteradas todas las expectativas observacionales de `S7b`, se precisa la topología conceptual exacta del caso `S7b`:

1. **Descriptor `dtype` compartido, no propiedad subordinada de `saved_dt` bajo `m3`:**
   Cuando sobre `arr` (`m3`) se asigna un descriptor cuyos metadatos contienen una vista/slice de `m2` (`slice_m2 = mm["m2"][0:4]`) y se ejecuta `saved_dt = arr.dtype`, tanto el campo interno de descriptor de `m3` como la variable local `saved_dt` apuntan a la **misma instancia `dtype_descriptor` (`PyArray_Descr`)**:
   - `m3.dtype -> dtype_descriptor`
   - `saved_dt -> dtype_descriptor`
   - `dtype_descriptor.metadata -> slice_m2`
   - `slice_m2.base -> m2` (y `slice_m2._mmap -> mmap_2`)
   - `m2 -> mmap_2`
   *(Por su parte, `m3` sostiene únicamente `m3 -> mmap_3` y su referencia saliente `m3.dtype -> dtype_descriptor`; **no existe la arista `m3 -> saved_dt`** ni existe ninguna arista desde `dtype_descriptor`, `slice_m2` o `m2` hacia `m3`).*
2. **Por qué `m3` desaparece en `F3_RETENTION_CHECK` mientras `m2` continúa retenido hasta `F4_NATURAL_RELEASE`:**
   - En `F2_POST_FLUSH_ARR_ALIVE`, `dtype_descriptor` recibe dos referencias fuertes independientes (`m3.dtype` y `saved_dt`), mientras que `m3` sólo recibe referencias desde `mm["m3"]` y `arr`.
   - En `F3_RETENTION_CHECK`, al ejecutar `arr = None; del mm`, el contador de referencias de `m3` cae inmediatamente a **`0`** (porque nadie apunta a `m3`). Al destruirse `m3`, se liberan `mmap_3` y la VMA de `m3`, y `m3` descuenta en `1` el contador de `dtype_descriptor`.
   - Pese a haberse destruido `m3`, **`dtype_descriptor` sigue vivo gracias a la arista independiente `saved_dt -> dtype_descriptor`**, manteniendo activa toda la cadena `dtype_descriptor.metadata -> slice_m2 -> m2 -> mmap_2` (`m2` retenido en `F3_RETENTION_CHECK`).
   - En `F4_NATURAL_RELEASE`, al ejecutar `saved_dt = None`, desaparece la última referencia hacia `dtype_descriptor`, destruyéndose en cascada `dtype_descriptor`, su diccionario `metadata`, `slice_m2`, `m2` y `mmap_2` sin intervención del recolector cíclico.

---

## 6. Parámetros operativos adjudicados por CRIS (`Sección 7`)

### 6.1. Ubicación futura reservada para un eventual runner (no creada ni autorizada ahora)

- Si y sólo si CRIS llegara a autorizar en una fase futura e independiente la implementación de un runner para la Serie S, dicho instrumento se alojará exclusivamente en:
  `"AUDITORIA_6G1_2026-11-27/19_runner_serie_S/"`
- Permanecerá **siempre fuera** de:
  `"ETAPA_6G1_CORRECCION_LECTURA_SEGURA/motores/"`
- **En la presente tarea no se crea esa carpeta ni ningún archivo ejecutable.**

### 6.2. Validación estricta del directorio temporal en Termux / Android (`$PREFIX` y `$TMPDIR`)

En una eventual ejecución futura autorizada sobre Termux/Android (`Decisión D3`), el supervisor usará **exclusivamente `"$TMPDIR"` ubicado dentro del espacio privado de `"$PREFIX"` de Termux**, sin codificar rutas rígidas de paquete Android que puedan variar entre instalaciones o perfiles, verificando obligatoriamente antes de iniciar cualquier caso:

1. **Existencia y contención canónica:** tanto `$PREFIX` como `$TMPDIR` están definidos, existen y la ruta real canónica resuelta (`realpath`) de `$TMPDIR` queda estrictamente contenida bajo la ruta real canónica del espacio privado de `$PREFIX`.
2. **Propiedad efectiva del usuario actual:** `st_uid == os.getuid()` comprobado sobre `$PREFIX`, sobre `$TMPDIR` y sobre la raíz creada para la corrida.
3. **Directorio real sin enlaces simbólicos:** comprobación `os.lstat` acreditando directorio real (`S_ISDIR`) y ausencia de enlaces simbólicos (`not S_ISLNK`) en `$TMPDIR` y en la raíz de ejecución.
4. **Exclusión tajante de almacenamiento compartido:** rechazo absoluto de cualquier ruta nominal o canónica situada en o bajo `/sdcard` o `/storage` (y montajes FUSE/compartidos equivalentes).
5. **Creación exclusiva con permisos restringidos:** creación nueva de la raíz única de la ejecución con modo estricto `0700` (fallando sin borrar si la ruta ya existiera).
6. **Trazabilidad de identidad y propiedad por recurso:** registro y verificación `(dev_major, dev_minor, st_ino)` + `st_uid` para cada subdirectorio y cada archivo `.npy` creado.

**Regla de aborto cerrado:** si el entorno incumple cualquiera de las seis comprobaciones anteriores, el supervisor **aborta de inmediato con estado `UNKNOWN` (precondición de entorno no cumplida), sin realizar jamás fallback a almacenamiento compartido y sin ejecutar ningún caso de la Serie S.**
