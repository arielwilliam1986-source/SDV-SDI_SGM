# FASE 6G.1 — ACLARACIÓN ADITIVA SOBRE ALCANCE LOCAL DEL OBJETIVO EN `C9` Y CONFIRMACIÓN OPERATIVA DE EXCLUSIVIDAD DEL MISMO `UID`

- **Destinatario y autoridad de revisión y adjudicación técnica:** CRIS (ChatGPT)
- **Proyecto / Fase:** `SDV-SDI_SGM` — Fase `6G.1`
- **Naturaleza del documento:** `ACLARACIÓN NORMATIVA ADITIVA — SOLO DOCUMENTACIÓN — CERO EJECUCIÓN`
- **Estado del runner y de la Serie S:** `NO AUTORIZADOS` — Serie S permanece en **`NOT_EXECUTED`** (`validacion_dinamica = "PENDIENTE"`)
- **Estado de revisión:** `PENDIENTE_REVISION_CRIS`
- **Repositorio / Rama:** `https://github.com/arielwilliam1986-source/SDV-SDI_SGM` (`arena/745dadaf-sdv-sdi-sgm`)
- **Commit padre obligatorio (padre exacto):** `eacb67113417c5df84fa7461001afc202968775b` (`18B_corrigendum_cierre_C9_F5/`)
- **Fecha:** 2026-11-28 (UTC)

> **ALCANCE VINCULANTE Y NO AUTORIZACIÓN:** Este documento (`18C_aclaracion_C9_y_exclusividad_UID/ACLARACION_CRIS_C9_Y_EXCLUSIVIDAD_UID.md`) cierra de manera aditiva los dos puntos de revisión técnica señalados por CRIS sobre el commit `eacb67113417c5df84fa7461001afc202968775b`, sin modificar ni reescribir ningún archivo anterior (`13`..`18B`), código de producción, motores ni pruebas históricas. En estos dos puntos prevalece lo aquí dispuesto. **No se crea ningún runner y no se autoriza implementación ni ejecución posterior.**

---

## 1. Punto 1 — Frontera exacta de validación local del proceso objetivo en el protocolo `C9`

Se precisa el alcance exacto de la **Etapa 2 (`Proceso objetivo`, Pasos 9–12)** de `18B_corrigendum_cierre_C9_F5/CORRIGENDUM_CRIS_CIERRE_C9_F5.md` (`§2.2`) y `MATRIZ_ESTADOS_CANDIDATURA_Y_AUTORIZACION.md` (`§1–§2`):

1. **Imposibilidad y prohibición de evaluar `H4`/`H5` o sustituir al supervisor desde el proceso objetivo:**
   - Conforme a la `Decisión D4`, el proceso objetivo (`pid_objetivo`) **no lee `/proc/<pid_objetivo>/maps` (`H4`) ni `/proc/<pid_objetivo>/fd` o `fdinfo` (`H5`)**, no accede a los artefactos `"registro_H1_H5.json"` ni `"anexo_F5.json"` del supervisor, no inspecciona contenedores externos fuera de su propio marco y **no puede verificar localmente `H4`/`H5` ni recalcular o sustituir ninguna evaluación externa realizada por el supervisor** (`C1`, componente externo de `C2`, `C5`, `C6`, consolidación global `C7` ni contraste contra `SHA256_esperado_F2` en `C8`).
   - En el Paso 12, el cumplimiento previo de las dimensiones externas integradas en `C1–C8` queda acreditado **exclusivamente por el supervisor externo** al construir `"mascara_candidata"` y emitir `"F5_REGISTRADO_OK(mascara_candidata)"` después de sincronizar `"anexo_F5.json"`.

2. **Alcance estricto y cerrado de la validación local del proceso objetivo al recibir `"F5_REGISTRADO_OK(mascara_candidata)"`:**
   Para considerar satisfecha `C9(m_k)` e incluir `m_k` en `"mascara_autorizada_objetivo"`, la comprobación local de `pid_objetivo` se limita **única y exclusivamente** a lo que el propio objetivo puede observar de forma directa:
   - **a) Integridad, identidad y secuencia del mensaje recibido:** recepción completa de `"F5_REGISTRADO_OK(mascara_candidata)"` antes de vencer el timeout monotónico de `30 s`, formato y delimitador íntegros, coincidencia exacta de `run_id` y `case_id`, y orden estricto de secuencia del protocolo (inmediatamente después de haber recibido `"SELLADO_OK(mascara_provisional)"` y haber enviado el reporte primitivo de `F5`).
   - **b) Pertenencia de la máscara candidata a la provisional:** comprobación conjuntista local `mascara_candidata ⊆ mascara_provisional` (más la invariante estática del caso `S8`: `m3 ∉ mascara_candidata`).
   - **c) Condiciones realmente observables por el propio proceso objetivo sobre cada `m_k ∈ mascara_candidata`:**
     * ausencia de referencias fuertes vivas hacia `m_k` en las variables locales propias del marco del caso (`H1a` local);
     * sondas débiles propias evaluadas a falso en `pid_objetivo`: `arr_alive[k] == False` (`H2`) y `mmap_alive[k] == False` sin haberse invocado `_mmap.close()` ni `mmap.close()` (`H3`);
     * contador local de recolecciones cíclicas en cero (`gc_collections_delta == 0` con `gc.isenabled() == False`);
     * lecturas secuenciales locales 1 y 2 en `F5` completadas sobre `expected_size_bytes[k]` sin `OSError` y con igualdad interna `SHA256_lectura_1[k] == SHA256_lectura_2[k]`; y
     * revalidación inmediata `os.lstat` justo antes de `os.unlink(ruta_m_k)` confirmando directorio e inodo esperados (`inode_key[k]`), `S_ISREG`, `not S_ISLNK`, `st_uid == os.getuid()`, `st_nlink == 1` y `st_size == expected_size_bytes[k]`.

3. **Efecto ante fallo en cualquiera de las comprobaciones `a)`, `b)` o `c)` (o ante `EOF`/error/timeout):**
   - `C9` **no se cumple** para ninguna ranura afectada (`mascara_autorizada_objetivo = ∅` ante fallo de mensaje/secuencia/máscara, o exclusión inmediata de la ranura si falla una condición local en `c)`).
   - Se ejecutan **cero llamadas no autorizadas a `os.unlink`**, se conservan los archivos y el resultado se clasifica como **`UNKNOWN`** cuando corresponda (salvo `FAIL` determinista ya establecido).

---

## 2. Punto 2 — Confirmación operativa explícita de exclusividad del entorno frente a otros procesos del mismo `UID`

Se precisa `18B_corrigendum_cierre_C9_F5/ESPECIFICACION_HASH_ESPERADO_Y_EXCLUSIVIDAD.md` (`§2.2–§2.4`) estableciendo un **procedimiento operativo explícito y verificable** para confirmar la exclusividad frente a otros procesos del mismo `UID` antes de permitir cualquier operación de limpieza:

1. **Cuatro controles acumulativos obligatorios (ejecutados exclusivamente por `pid_supervisor`, sin abrir descriptores en `pid_objetivo`):**
   - **Control `E1` — Declaración explícita de entorno dedicado y candado exclusivo por `UID`:**
     * exigir confirmación/bandera explícita de ejecución en sesión dedicada sin trabajos paralelos, sincronizadores ni limpiadores automáticos operando sobre `"$TMPDIR"`; y
     * adquirir en `"$TMPDIR"` un archivo centinela global de corrida mediante apertura exclusiva y candado no bloqueante (`O_CREAT | O_EXCL` + `fcntl.flock(..., LOCK_EX | LOCK_NB)`), impidiendo materialmente dos instancias simultáneas del supervisor bajo el mismo `UID`.
   - **Control `E2` — Auditoría activa y concluyente de procesos del mismo `UID` en `/proc` (`pre-F0`, Paso 6 pre-`"mascara_candidata"` y pre-limpieza diferida post-`waitpid`):**
     * el supervisor enumera todos los PIDs visibles en `/proc` cuyo propietario sea `st_uid == os.getuid()` (excluyendo únicamente `pid_supervisor` y el `pid_objetivo` activo del caso) e inspecciona de forma pasiva `cmdline`, `cwd` y `/proc/<otro_pid>/fd/*`;
     * **condición de superación de `E2`:** (i) la inspección de procesos del mismo `UID` en `/proc` debe ser **efectivamente legible y concluyente** (si el kernel Android/Termux oculta procesos propios mediante `hidepid` o devuelve `EACCES`/`EPERM` impidiendo verificar los `cwd`/`fd` de otros procesos del mismo `UID`, **`E2` se declara NO superado / inconcluso**); y (ii) **ningún otro proceso del mismo `UID`** mantiene `cwd`, descriptor abierto ni argumento en `cmdline` que apunte a la raíz de la corrida o a sus subdirectorios, ni corresponde a otra sesión/proceso auxiliar operando sobre `"$TMPDIR"`.
   - **Control `E3` — Raíz impredecible de un solo uso e invariantes estructurales del directorio:**
     * crear la raíz de la corrida con modo `0700` y sufijo aleatorio criptográfico de `128` bits (no predecible), registrando su `(dev_major, dev_minor, st_ino)` inicial; y
     * verificar en cada punto de control que cada `dir_caso` conserva su inodo original, `S_ISDIR`, `not S_ISLNK`, `st_uid == os.getuid()`, `st_nlink == 2` (cero subdirectorios imprevistos), que sus entradas son exclusivamente subconjunto de `{m0.npy, m1.npy, m2.npy, m3.npy}` sin archivos temporales ni ocultos extraños, y que cada archivo vivo mantiene `st_nlink == 1`, `inode_key[k]` y `expected_size_bytes[k]`.
   - **Control `E4` — Campo auditable obligatorio `exclusividad_mismo_uid`:**
     * el supervisor registra en `"registro_H1_H5.json"`, `"anexo_F5.json"` y `"bitacora_salida_y_limpieza.json"` el estado `exclusividad_mismo_uid = "CONFIRMADA"` **sí y sólo sí** `E1`, `E2` y `E3` resultaron íntegramente satisfactorios; en cualquier otro supuesto registra `"NO_GARANTIZADA"`.

2. **Regla taxativa de degradación segura cuando la exclusividad no pueda garantizarse:**
   - Si cualquiera de los controles `E1`, `E2` o `E3` falla, resulta incompleto o inconcluso (incluida la falta de visibilidad completa sobre procesos del mismo `UID` en `/proc` en Android/Termux), se detecta cualquier otro proceso del mismo `UID` no descartable sobre el ámbito temporal, o aparece cualquier discrepancia estructural en el directorio:
     * `exclusividad_mismo_uid` queda en **`"NO_GARANTIZADA"`**;
     * la protección de identidad y el resultado del caso se clasifican obligatoriamente como **`UNKNOWN`** (salvo `FAIL` determinista previamente establecido);
     * `"mascara_candidata"` se fija en **`∅`**; y
     * se ejecutan **cero operaciones de limpieza** (`0` llamadas a `os.unlink` y `0` llamadas a `os.rmdir`, tanto en el proceso objetivo como en el supervisor tras `waitpid`), conservándose íntegros todos los archivos y directorios.

---

**ESTADO FINAL:** `PENDIENTE_REVISION_CRIS`
