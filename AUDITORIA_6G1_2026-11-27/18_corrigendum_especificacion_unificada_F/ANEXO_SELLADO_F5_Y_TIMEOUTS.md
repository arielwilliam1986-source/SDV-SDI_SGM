# FASE 6G.1 — ANEXO TÉCNICO: SELLADO INDEPENDIENTE DE `F5` Y POLÍTICA DE TIMEOUTS DE BARRERA (`CORRECCIONES B Y C`)

- **Destinatario técnico:** CRIS (ChatGPT)
- **Naturaleza del documento:** `ESPECIFICACIÓN DE PERSISTENCIA Y TEMPORIZACIÓN — SOLO DOCUMENTACIÓN — CERO EJECUCIÓN`
- **Estado actual:** `NOT_EXECUTED` (`PENDIENTE_REVISION_CRIS`)
- **Commit base obligatorio:** `7acb26f53c1077db124697fe5247816744b52dfe`

> **PROPÓSITO:** Garantizar que ningún archivo `.npy` sea eliminado antes de que el supervisor haya persistido atómicamente en disco tanto el registro `H1`–`H5` como el anexo independiente de resultados `F5_DISK_INTEGRITY`, y establecer la política uniforme de timeout monotónico de `30` segundos sin limpieza automática ni uso de `SIGKILL`.

---

## 1. Arquitectura de artefactos inmutables separados por caso

Para impedir que la fase `F5_DISK_INTEGRITY` o la bitácora de limpieza sobrescriban, trunquen o pongan en riesgo el registro ya sellado de las observaciones de memoria y descriptores (`H1`–`H5`), cada ejecución futura autorizada de un caso mantendrá **tres artefactos independientes de solo creación** en el directorio de evidencias del supervisor:

1. **Artefacto 1 — Registro consolidado `H1`–`H5` (`registro_H1_H5.json`):**
   - Creado y sellado atómicamente por el supervisor en el Paso 1 de la secuencia final (mientras el proceso objetivo está detenido en la barrera quiescente de `F4_NATURAL_RELEASE`).
   - Contiene `F0_PRE`..`F4_NATURAL_RELEASE`, `H1a`, `H1b`, `H1c-controlado`, `H1c-observado`, `H1c-global = "NO_OBSERVABLE"`, `H2`, `H3`, `H4`, `H5`, `gc_collections_delta`, tabla de propiedad `inode_key` de `m0..m3` y `mascara_provisional`.
   - **Una vez sellado, este archivo no vuelve a abrirse jamás en modo escritura ni se reemplaza.**
2. **Artefacto 2 — Anexo independiente de integridad en disco (`anexo_F5.json`):**
   - Creado y sellado atómicamente por el supervisor en el Paso 5 (después de recibir los primitivos `F5` del proceso objetivo y **antes** de emitir `F5_REGISTRADO_OK`).
   - Incluye referencia por nombre y digest `SHA-256` al `registro_H1_H5.json` sellado, los resultados primitivos por ranura de `F5_DISK_INTEGRITY` (`lstat` e integridad `SHA-256` sobre `m0..m3`), el cálculo por ranura de `C1..C9` y la `mascara_definitiva`.
   - **No modifica ni reescribe el `registro_H1_H5.json`.**
3. **Artefacto 3 — Bitácora post-salida del supervisor (`bitacora_salida_y_limpieza.json`):**
   - Creada y sellada atómicamente por el supervisor únicamente tras `waitpid` (o tras registrar la imposibilidad de confirmar salida por timeout), documentando código/señal de terminación del objetivo, desvinculaciones selectivas verificadas, limpieza diferida post-`waitpid` (como `m3` en `S8`) y cualquier recurso conservado por `UNKNOWN` o fallo, sin tocar jamás los Artefactos 1 ni 2.

**Procedimiento obligatorio de sellado atómico para cada artefacto:**
1. Crear un archivo temporal nuevo y exclusivo en el mismo directorio de evidencias del supervisor.
2. Escribir la totalidad de los bytes UTF-8 del documento JSON y vaciar buffers de usuario.
3. Ejecutar `os.fsync(fd_temp)` y cerrar `fd_temp`.
4. Ejecutar renombrado atómico POSIX `os.replace(ruta_temp, ruta_final)` (verificando previamente que `ruta_final` no exista aún, para garantizar inmutabilidad estricta).
5. Abrir el directorio contenedor en modo lectura (`O_RDONLY | O_DIRECTORY`), ejecutar `os.fsync(fd_dir)` y cerrar `fd_dir`.
Si cualquiera de estas cinco operaciones falla, el sellado se considera fallido (`UNKNOWN` / error de persistencia) y **no se envía confirmación de avance ni autorización de limpieza**.

---

## 2. Secuencia corregida de 9 pasos para `F4` -> `F5` -> confirmación -> `unlink` (`Corrección B`)

### SECUENCIA CONCEPTUAL — NO EJECUTABLE

1. **Paso 1 (`SUPERVISOR` en barrera `F4_NATURAL_RELEASE`):** tras completar las lecturas `H4` (`/proc/<pid_objetivo>/maps`) y `H5` (`/proc/<pid_objetivo>/fd` + `fdinfo`) sobre `pid_objetivo` quiescente, el supervisor evalúa `C1..C7` por ranura y **sella atómicamente `registro_H1_H5.json`**.
2. **Paso 2 (`SUPERVISOR -> PROCESO_OBJETIVO`):** sólo tras persistir `registro_H1_H5.json`, el supervisor envía `SELLADO_OK` junto con `mascara_provisional` (subconjunto de ranuras que cumplen `C1..C7` hasta `F4`).
3. **Paso 3 (`PROCESO_OBJETIVO` en `F5_DISK_INTEGRITY`):** al recibir `SELLADO_OK`, el proceso objetivo ejecuta las comprobaciones de `F5_DISK_INTEGRITY` (`os.lstat` de tipo `S_ISREG`, `st_uid`, `inode_key`, `st_size` y doble lectura secuencial `SHA-256`) sobre los archivos `m0..m3` todavía existentes en disco, **sin desvincular ninguno**.
4. **Paso 4 (`PROCESO_OBJETIVO -> SUPERVISOR`):** el proceso objetivo transmite por la tubería preexistente `canal_obj_a_sup` **exclusivamente resultados primitivos de `F5`** por ranura (booleanos, enteros de `lstat`, cadena hexadecimal `SHA-256` y códigos `errno` primitivos si hubo error) y **se detiene en nueva barrera de espera** leyendo `canal_sup_a_obj` con reloj monotónico de `30 s`.
5. **Paso 5 (`SUPERVISOR` persiste anexo `F5`):** el supervisor recibe los primitivos `F5`, construye el **anexo independiente `anexo_F5.json`** (sin tocar `registro_H1_H5.json`), calcula por ranura `mascara_definitiva` exigiendo conjuntamente `C1..C9`, y **sella atómicamente `anexo_F5.json`** (`archivo temporal -> fsync -> renombrado atómico -> fsync directorio`).
6. **Paso 6 (`SUPERVISOR -> PROCESO_OBJETIVO`):** únicamente después de completar el `fsync` de directorio del Paso 5, el supervisor responde `F5_REGISTRADO_OK(mascara_definitiva)` por `canal_sup_a_obj`.
7. **Paso 7 (`PROCESO_OBJETIVO` ejecuta limpieza selectiva autorizada):** sólo tras recibir un mensaje íntegro `F5_REGISTRADO_OK(mascara_definitiva)`, el proceso objetivo recorre las ranuras de `mascara_definitiva` que superaron todas sus condiciones individuales `C1..C9`, re-verifica inmediatamente con `os.lstat` que la ruta mantiene su `inode_key` y `S_ISREG`, y ejecuta `os.unlink` sobre ellas (en `S8`, como máximo `m0, m1, m2`; **jamás `m3`**).
8. **Paso 8 (`PROCESO_OBJETIVO` ante ausencia de `F5_REGISTRADO_OK`):** si el proceso objetivo recibe error, `ABORTAR_SIN_LIMPIEZA`, `EOF` o alcanza el timeout monotónico de `30 s` sin recibir `F5_REGISTRADO_OK`, **no ejecuta ningún `os.unlink`**, conserva intactos todos los archivos y termina naturalmente (`exit`) si puede.
9. **Paso 9 (`SUPERVISOR` tras salida del objetivo):** el supervisor recoge la terminación natural del objetivo mediante `waitpid` y, sólo cuando ésta queda confirmada y no existe `UNKNOWN` sobre el recurso diferido (p. ej. `m3` en `S8`), verifica propiedad e identidad por `os.lstat`, realiza la limpieza diferida correspondiente y sella `bitacora_salida_y_limpieza.json` sin alterar jamás `registro_H1_H5.json` ni `anexo_F5.json`.

---

## 3. Especificación de timeouts de barrera (`Corrección C`: `30 segundos`)

### 3.1. Parámetros y ámbito de aplicación

| Parámetro | Valor / Regla obligatoria adjudicada por CRIS |
|---|---|
| **Duración inicial de cada espera de barrera** | **`30.0` segundos** (`30_000_000_000` nanosegundos). |
| **Fuente de tiempo** | Exclusivamente **reloj monotónico** (`time.monotonic_ns()` / `time.monotonic()`), inmune a ajustes del reloj de pared del sistema. |
| **Puntos donde rige el timeout de `30 s`** | Todas las esperas de mensajes por tubería entre supervisor y proceso objetivo: espera del supervisor por cada reporte de fase (`F0_PRE`, `F1_OPEN_ALIVE`, `F2_POST_FLUSH_ARR_ALIVE`, `F3_RETENTION_CHECK`, `F4_NATURAL_RELEASE` y reporte primitivo `F5`), espera del proceso objetivo por `CONTINUAR_FASE`, por `SELLADO_OK` y por `F5_REGISTRADO_OK`, así como la espera acotada de terminación natural tras cierre de fases. |
| **Clasificación al vencer el plazo** | **`UNKNOWN`** obligatorio para la espera vencida y para el caso (salvo `FAIL` determinista ya acreditado con evidencia completa previa). |
| **Acción sobre el canal de control** | Si expira una espera en el supervisor y `canal_sup_a_obj` continúa abierto y escribible sin bloqueo, intentar enviar una sola vez `ABORTAR_SIN_LIMPIEZA` y cerrar ordenadamente el extremo del supervisor. |
| **Acción sobre limpieza de archivos** | **Prohibida toda limpieza automática ante timeout** tanto en el proceso objetivo como en el supervisor (`0` llamadas a `unlink`, `0` llamadas a `rmdir`). |
| **Política sobre señales al proceso objetivo** | **Prohibido enviar `SIGKILL` como mecanismo automático de recuperación.** Si tras agotar la espera acotada de recogida no puede confirmarse la terminación natural del proceso objetivo (`waitpid(..., WNOHANG)`), el supervisor registra `target_termination_confirmed = False`, conserva intactos todos los archivos y directorios temporales y sella la bitácora forense para intervención manual posterior. |

### 3.2. Alcance metodológico del valor de `30 segundos`

El umbral de `30` segundos constituye únicamente un límite prudencial de ingeniería para impedir bloqueos indefinidos de comunicación entre procesos sin precipitar falsos vencimientos por pausas transitorias del planificador. **No debe interpretarse ni presentarse como una garantía de tiempo real ni como demostración de que Android/Termux responderá siempre en menos de `30` segundos bajo cualquier condición de carga o gestión energética del dispositivo.**
