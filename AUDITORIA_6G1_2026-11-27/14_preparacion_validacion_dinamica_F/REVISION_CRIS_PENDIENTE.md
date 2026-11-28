# FASE 6G.1 — REVISIÓN CRIS PENDIENTE (PREPARACIÓN DE VALIDACIÓN DINÁMICA DEL HALLAZGO F)

- **Estado obligatorio de cierre:** `PENDIENTE_REVISION_CRIS`
- **Estado de la validación dinámica del Hallazgo F:** `NOT_EXECUTED` (`PENDIENTE`)
- **Destinatario:** CRIS (ChatGPT)
- **Repositorio:** `https://github.com/arielwilliam1986-source/SDV-SDI_SGM`
- **Commit base inmutable (R10):** `de20e52d3c099d6c3a5e6c14bc7d04ecf4198953`
- **Commit padre de R10 (R9):** `95e15e226b7ae3a34e897d2211278f034b81e2cf`
- **Fecha:** 2026-11-28 (UTC)

---

## 1. Declaración expresa y verificable de NO ejecución

Se deja constancia formal y auditable de que durante esta tarea:

1. **NO se ejecutó ninguna prueba dinámica ni estática adicional:** cero ejecuciones de `main()`, `bateria()`, `ejecutar()`, `pruebas_auditoria_cierre_6g1.py`, `pruebas_auditoria_cierre_6g1.PROPUESTA.py`, escenarios `A1–E1`, batería de 27 escenarios, arneses históricos `D18-R1`/`D18-R2` ni scripts de ningún tipo.
2. **NO se importó ni ejecutó ningún motor de producción:** `Hardened` (`MOTOR_SEP_SDV-SDI_v3.1.1_Hardened_Final.py`), `EVO` (`MOTOR_SEP_SDV-SDI_EVO.py`), `MQR` (`sdv_sdi_mqr_engine.py`) y `lectura_segura_6g1.py` permanecieron sin importar, sin ejecutar y con `0` bytes modificados.
3. **NO se ejecutaron inyectores, `sitecustomize` ni pruebas de audio**, ni se invocó `mmap.close()` en ningún contexto.
4. **NO se creó ningún runner ejecutable ni script `.py`/`.sh`:** la carpeta `AUDITORIA_6G1_2026-11-27/14_preparacion_validacion_dinamica_F/` contiene exclusivamente los cuatro documentos Markdown solicitados y su manifiesto `SHA256SUMS.txt`.
5. **NO se instaló ni actualizó NumPy ni ninguna otra dependencia.**
6. **NO se modificó ni eliminó ningún archivo previo del repositorio:** las revisiones `R1–R10`, `PR #4` (`fcc27923fd41d5fd708543306a0d54ad685bc1b8`), `main` (`b64f15ae8b28e46eef3c024dc62c85fe27c69494`), `R6-R4` y el **`FAIL` histórico `D18-R1 C5`** permanecen 100 % intactos.
7. **NO se convirtió ningún `UNKNOWN`, `NOT_EXECUTED` ni `PENDIENTE` en `PASS`.**

---

## 2. Decisiones de diseño y preguntas técnicas que requieren aprobación explícita de CRIS

Antes de implementar cualquier runner ejecutable o de iniciar una corrida dinámica, se someten a dictamen y decisión expresa de CRIS los seis puntos siguientes:

### Decisión D1 — Alcance exacto de la primera ejecución dinámica si CRIS la autoriza

- **Contexto:** El protocolo diseñado en `PROTOCOLO_VALIDACION_DINAMICA_F.md` define la **Serie S (`S1`–`S8`)**, que ejercita de forma completamente aislada el ciclo de vida de diccionarios `mm` de `np.lib.format.open_memmap` (incluyendo el patrón exacto `Hardened`/`EVO` en `S1`, el patrón `MQR` con `ctx["_recursos_6g1"].pop("memmaps", None)` en `S1b`, la reproducción del defecto histórico F sin `arr = None` en `S2`, alias en `S3`, vistas simples/encadenadas en `S4`, retención directa de `_mmap` con `H2` cumplido en `S5`, generadores/cierres R9 en `S6`, `dtype.metadata` R10 en `S7` y ciclos bajo `gc.disable()` en `S8`), **sin importar ni ejecutar los motores reales ni tocar fixtures de audio**.
- **Pregunta para CRIS:** ¿Apruebas que una eventual primera fase de ejecución dinámica se limite estrictamente a esta **Serie S aislada de mecanismo** (cero motores, cero inyectores, cero audio), dejando cualquier re-ejecución integrada sobre `Hardened`/`EVO`/`MQR` (escenarios `A1–E1` con el runner propuesto R10) para una autorización separada y posterior?

### Decisión D2 — Hallazgo documental detectado por lectura pasiva en `lectura_segura_6g1.py` (líneas 1283–1302)

- **Contexto observado (sólo lectura, sin tocar el archivo):**
  En `ETAPA_6G1_CORRECCION_LECTURA_SEGURA/motores/lectura_segura_6g1.py` (líneas 1289–1300), la función `cerrar_recursos_corrida_6g1` (invocada en caso de aborto cuando `mm` aún no ha sido eliminado) calcula `refs = sys.getrefcount(arr) - 2`, ejecuta `del arr` y, si `refs == 0`, llama explícitamente a **`m.close()`** (`arr._mmap.close()`).
  - En el camino normal (y en todo aborto posterior al bucle de `flush()` + `arr = None` + `del mm`, que es el punto del Hallazgo F), `mm` ya no existe y ese bloque **no se ejecuta**.
  - Sin embargo, si ocurriera un aborto *durante* el bucle DSP *antes* de `del mm` y existiese en memoria un objeto que referencie directamente `m` (`mmap.mmap`) sin referenciar `arr` (p. ej. `memoryview(arr._mmap)` o `np.frombuffer(arr._mmap)`), `sys.getrefcount(arr) - 2` sería `0` mientras `m` aún tendría consumidores activos, por lo que `m.close()` desmapearía la región prematuramente. Además, en ausencia de otras referencias, `del arr; del m` ya desencadenaría por sí solo `mmap_object_dealloc` sin necesidad de llamar a `m.close()`.
- **Pregunta para CRIS:**
  1. Para la validación dinámica del Hallazgo F en Serie S aislada (que no importa `lectura_segura_6g1.py` y prohíbe `m.close()`), ¿confirmas mantener `lectura_segura_6g1.py` intacto?
  2. De cara a etapas posteriores de integración 6G.1, ¿deseas abrir un ítem de auditoría específico para evaluar sustituir `m.close()` en `lectura_segura_6g1.py:1300` por liberación natural + verificación en `/proc`, o comprobar también `sys.getrefcount(m)`?

### Decisión D3 — Entorno de ejecución y disponibilidad de `NumPy 1.26.4`

- **Contexto:** En el sandbox actual de Arena donde se redacta este diseño, `numpy` no está instalado (`importlib.util.find_spec("numpy") is None`) y rige la prohibición estricta de no instalar paquetes. Por otra parte, el objetivo principal definido en el Bloque E es **Termux / Android** (con `NumPy 1.26.4`), siendo Linux únicamente plataforma auxiliar.
- **Pregunta para CRIS:** Cuando decidas autorizar la implementación y ejecución del runner de la Serie S:
  1. ¿Se preparará el script únicamente para ser ejecutado por el operador en el dispositivo **Termux/Android real** (y/o en un entorno Linux donde `numpy==1.26.4` ya venga preinstalado), manteniendo en este sandbox `NOT_EXECUTED` / `UNKNOWN` sin instalar dependencias?
  2. Si en el dispositivo Termux/Android la versión instalada de NumPy difiriese en parche menor respecto de `1.26.4`, ¿debe clasificarse automáticamente como `UNKNOWN` salvo autorización puntual tuya para esa versión exacta?

### Decisión D4 — Criterio ante eventuales restricciones parciales de `/proc/self/fdinfo` en Android/Termux

- **Contexto:** En la mayoría de builds de Android/Termux, el propio proceso puede leer `/proc/self/maps`, `/proc/self/fd` (vía `os.scandir(dirfd)`) y `/proc/self/fdinfo/<fd>`. No obstante, algunas ROMs con políticas SELinux endurecidas podrían restringir `fdinfo` permitiendo sí `maps` y `stat` en `/proc/self/fd`.
- **Propuesta sometida a CRIS:** El protocolo propuesto mantiene el criterio **más conservador**: si falla `fdinfo` de un descriptor coincidente en fases vivas (`F1`–`F3`), marca la observación como incompleta -> **`UNKNOWN`** (nunca `PASS`). En `F4`–`F5` (tras la liberación natural), como `matched_fds == []` sobre un inventario `scandir(dirfd)` completo (`complete == True`), no queda ningún `fd` coincidente cuyo `fdinfo` consultar.
- **Pregunta para CRIS:** ¿Confirmas este criterio estricto (`fdinfo` ilegible en fase viva -> `UNKNOWN`, sin relajación)?

### Decisión D5 — Sonda diagnóstica final con `gc.collect()` exclusivamente en el caso negativo cíclico `S8`

- **Contexto:** Todos los casos `S1`–`S8` corren de principio a fin con `gc.disable()` y `gc.callbacks` verificando `0` colecciones durante `F0..F5`. En `S8` (ciclo deliberado), tras verificar en `F4` que bajo `gc.disable()` el mapeo **permanece retenido** (`maps_count >= 1`, probando que un ciclo no se libera por `refcount`), realizar un único `gc.collect()` en una subfase diagnóstica separada `F6_DIAG_GC` antes de terminar el subproceso permite (a) confirmar experimentalmente que la retención en `S8` provenía exclusivamente del ciclo y (b) permitir que el archivo temporal de `S8` quede con `maps == 0` para poder limpiarse de forma segura en `finally`.
- **Pregunta para CRIS:** ¿Apruebas incluir esa subfase final `F6_DIAG_GC` **únicamente en el control negativo `S8` y después de haber registrado y cerrado el veredicto de `F4` bajo `gc.disable()`**, manteniendo la prohibición absoluta de `gc.collect()` en `S1`, `S1b` y `S2`–`S7`?

### Decisión D6 — Trazabilidad de rama en el entorno de sesión de Arena

- **Nota transparente de plataforma:** La instrucción solicita crear una rama nueva basada exactamente en R10 (`de20e52d3c099d6c3a5e6c14bc7d04ecf4198953`). El entorno de sesión de Arena fija por arquitectura la rama activa del workspace en `arena/745dadaf-sdv-sdi-sgm` e impide crear, cambiar o empujar a otra rama distinta dentro de la misma sesión. Dado que la cabeza de `arena/745dadaf-sdv-sdi-sgm` era exactamente el commit inmutable R10 (`de20e52d3c099d6c3a5e6c14bc7d04ecf4198953`), esta entrega se publica como **un único commit puramente aditivo (`5 A / 0 M / 0 D`)** cuyo padre directo es exactamente R10 (`de20e52d3c099d6c3a5e6c14bc7d04ecf4198953`), sin reescribir historia ni tocar `main` ni `PR #4`.

---

## 3. Riesgos residuales que no pueden resolverse mediante diseño documental puro

1. **Comportamiento real del kernel y SELinux en el dispositivo Android/Termux objetivo:** hasta que CRIS autorice la ejecución en el hardware/ROM real de destino, la legibilidad efectiva de `/proc/self/{maps,fd,fdinfo}` y el tamaño de página (`4 KiB` vs `16 KiB`) en dicho dispositivo permanecen empíricamente no observados (`NOT_EXECUTED`).
2. **Alcance intraprocedural frente a corrida completa de motores:** la Serie S valida de forma exhaustiva la mecánica de `open_memmap` + `flush()` + `arr = None` + `del mm` (+ `.pop("memmaps")` en `MQR`), pero la acreditación integrada de los 27 escenarios `A1–E1` sobre `Hardened`, `EVO` y `MQR` requerirá en su momento una autorización independiente de CRIS.

---

**ESTADO FINAL:** `PENDIENTE_REVISION_CRIS`
