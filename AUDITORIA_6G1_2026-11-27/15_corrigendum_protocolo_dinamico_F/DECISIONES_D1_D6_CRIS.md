# FASE 6G.1 — REGISTRO NORMATIVO DE DECISIONES D1–D6 DE CRIS

- **Naturaleza del documento:** `REGISTRO DE DECISIONES DE AUDITORÍA — SOLO DOCUMENTACIÓN — CERO EJECUCIÓN`
- **Estado de ejecución dinámica:** `NOT_EXECUTED` (`validacion_dinamica = "PENDIENTE"`)
- **Estado de revisión del paquete:** `PENDIENTE_REVISION_CRIS`
- **Autoridad técnica de decisión:** CRIS (ChatGPT)
- **Base R10 inmutable:** `de20e52d3c099d6c3a5e6c14bc7d04ecf4198953`
- **Commit documental previo revisado:** `4e78e848f9f771123d68db8e489d2f778a8dfa73`

> **DECLARACIÓN EXPRESA DE ALCANCE:** Este documento incorpora formalmente las seis decisiones técnicas `D1`–`D6` dictadas por CRIS sobre la entrega `14_preparacion_validacion_dinamica_F/`. Su incorporación fija las reglas obligatorias del protocolo documental corregido, pero **NO constituye autorización para crear un runner ejecutable ni para iniciar pruebas**. Toda acción posterior a este commit depende de una nueva instrucción explícita de CRIS.

---

## 1. Decisiones vinculantes `D1`–`D6`

### Decisión `D1` — Alcance de la eventual primera fase futura (Serie S aislada, sin autorización actual de runner ni ejecución)

- **Resolución adoptada:** Cuando CRIS decida en el futuro autorizar la etapa de implementación y prueba dinámica, su primera fase estará **estrictamente limitada a la Serie S aislada** (los `12` casos canónicos `S1a`, `S1b`, `S2`, `S3`, `S4`, `S5`, `S6a`, `S6b`, `S6c`, `S7a`, `S7b` y `S8` definidos en `MATRIZ_CANONICA_SERIE_S.md`).
- **Exclusiones absolutas en dicha fase:** cero importación o ejecución de los motores `Hardened`, `EVO` o `MQR`; cero procesamiento o lectura de fixtures/archivos de audio; cero inyectores, `sitecustomize` o escenarios `A1–E1`.
- **Bloqueo vigente:** **esta decisión `D1` NO autoriza todavía escribir el runner ni ejecutar ninguna prueba**. El estado actual permanece en `NOT_EXECUTED`.

### Decisión `D2` — Inmutabilidad de `lectura_segura_6g1.py` y registro separado del hallazgo sobre `m.close()` previo a `del mm`

- **Resolución adoptada:**
  1. `ETAPA_6G1_CORRECCION_LECTURA_SEGURA/motores/lectura_segura_6g1.py` se mantiene **100 % intacto** (`0` bytes modificados).
  2. Queda registrado como **hallazgo técnico separado y abierto de auditoría** que en `lectura_segura_6g1.py` (líneas 1289–1300, función `cerrar_recursos_corrida_6g1`) la rama de aborto *anterior* a `del mm` evalúa `refs = sys.getrefcount(arr) - 2`, elimina `arr` y llama explícitamente a `m.close()` sin verificar `sys.getrefcount(m)` (lo que desmapearía prematuramente la región si existiese una referencia directa a `arr._mmap` como `memoryview(arr._mmap)` o `np.frombuffer(arr._mmap)`).
  3. **Condición bloqueante de integración:** **queda prohibido integrar o ejecutar pruebas dinámicas con los motores de producción antes de revisar y resolver específicamente ese hallazgo bajo instrucción expresa de CRIS.**

### Decisión `D3` — Plataforma objetivo principal (`Termux/Android` + `NumPy 1.26.4`) y prohibición de instalar dependencias en Arena

- **Resolución adoptada:**
  1. El **objetivo principal obligatorio** de la validación dinámica del Hallazgo F es **Termux / Android con `NumPy 1.26.4`**; Linux actúa únicamente como entorno auxiliar y no puede cerrar por sí solo el estado dinámico global de 6G.1.
  2. Cualquier ejecución futura sobre una versión de NumPy distinta de `"1.26.4"` (o en ausencia de NumPy) queda clasificada automáticamente como **`UNKNOWN`**, salvo autorización expresa y puntual de CRIS para esa versión concreta.
  3. **Queda prohibido instalar o actualizar NumPy o cualquier otra dependencia en el entorno de Arena.** En este sandbox sin NumPy preinstalado, el estado permanece invariablemente en `NOT_EXECUTED`.

### Decisión `D4` — Tratamiento estricto de `/proc/<pid>/fdinfo` ilegible en fase viva

- **Resolución adoptada:** Si durante cualquier fase donde exista al menos un descriptor coincidente con el inodo monitorizado (`matched_fds != []`, p. ej. en `F1_OPEN_ALIVE`, `F2_POST_FLUSH_ARR_ALIVE`, `F3_RETENTION_CHECK` de casos con retención o `F4_NATURAL_RELEASE` de `S8`) la lectura de `/proc/<pid>/fdinfo/<fd>` falla o resulta ilegible (`PermissionError`, `OSError` o formato irreconocible), la observación se declara incompleta y el caso recibe obligatoriamente el veredicto **`UNKNOWN`** (nunca `PASS`), aplicándose además el bloqueo de limpieza ante `UNKNOWN` (`Sección 2.F` de `CORRIGENDUM_CRIS_PROTOCOLO_F.md`).

### Decisión `D5` — Prohibición absoluta de `gc.collect()` en `S8` (y en toda la Serie S)

- **Resolución adoptada:**
  1. **NO se ejecutará `gc.collect()` dentro de `S8`** ni en ninguna subfase diagnóstica; queda suprimida la propuesta previa `F6_DIAG_GC` / `S9`.
  2. `S8` construye el ciclo deliberado sobre `m3`, elimina todas las referencias locales y de registros (`H1a = True`, `H1b = True`, `H1c = False`), comprueba bajo `gc.disable()` (`0` colecciones en `gc.callbacks`) que `m3` permanece retenido en `F4_NATURAL_RELEASE` mientras `m0..m2` quedan liberados, **sella su resultado en disco antes de finalizar el subproceso**, omite `unlink` sobre `m3` dentro del hijo y deja que el subproceso termine naturalmente.
  3. El supervisor padre sólo puede desvincular `m3` **después** de confirmada la salida del proceso hijo (`waitpid`) y previa comprobación de propiedad acreditada `(st_dev, st_ino)` vía `os.lstat` (siempre que las lecturas de `/proc` previas a la salida del hijo hayan sido completas; si fueron incompletas -> `UNKNOWN` y limpieza diferida).
  4. El resultado del control negativo `S8` se basa exclusivamente en la retención observada **antes** de la terminación del hijo; la liberación de recursos por el sistema operativo al morir el proceso no acredita jamás liberación en Python ni otorga `PASS`.

### Decisión `D6` — Limitación de rama en Arena e intangibilidad de `main` y `PR #4`

- **Resolución adoptada:** Se acepta la restricción arquitectónica de rama fija de sesión en Arena (`arena/745dadaf-sdv-sdi-sgm`) **exclusivamente para publicar esta entrega documental aditiva** encima del commit `4e78e848f9f771123d68db8e489d2f778a8dfa73` (cuyo padre es R10 `de20e52d3c099d6c3a5e6c14bc7d04ecf4198953`), sin reescribir commits anteriores y manteniendo completamente intactos `main` (`b64f15ae8b28e46eef3c024dc62c85fe27c69494`), `PR #4` (`fcc27923fd41d5fd708543306a0d54ad685bc1b8`), `R1–R10`, `R6-R4`, los motores de producción y el `FAIL` histórico `D18-R1 C5`.

---

## 2. Tabla resumen de trazabilidad de las decisiones `D1`–`D6`

| ID | Estado | Efecto normativo inmediato en `15_corrigendum_protocolo_dinamico_F/` | ¿Habilita crear runner o ejecutar pruebas ahora? |
|---|---|---|---|
| **`D1`** | Cerrada por CRIS | Acota la futura primera fase dinámica a los `12` casos aislados `S1a`–`S8` (sin motores, audio ni inyectores). | **NO** (`NOT_EXECUTED`) |
| **`D2`** | Cerrada por CRIS | Mantiene `lectura_segura_6g1.py` intacto y bloquea toda integración futura con motores hasta revisar su `m.close()` de L1289–1300. | **NO** (`NOT_EXECUTED`) |
| **`D3`** | Cerrada por CRIS | Fija `Termux/Android + NumPy 1.26.4` como objetivo principal; otra versión -> `UNKNOWN`; cero instalaciones en Arena. | **NO** (`NOT_EXECUTED`) |
| **`D4`** | Cerrada por CRIS | `fdinfo` ilegible en descriptor coincidente vivo -> `UNKNOWN` estricto y limpieza diferida. | **NO** (`NOT_EXECUTED`) |
| **`D5`** | Cerrada por CRIS | Prohibido `gc.collect()` en `S8`; sellado previo a `exit()`, sin `PASS` por muerte de proceso y limpieza post-hijo acreditada. | **NO** (`NOT_EXECUTED`) |
| **`D6`** | Cerrada por CRIS | Autoriza commit documental aditivo en `arena/745dadaf-sdv-sdi-sgm` sin tocar `main`, `PR #4` ni entregas anteriores. | **NO** (`NOT_EXECUTED`) |

---

**ESTADO FINAL:** `PENDIENTE_REVISION_CRIS`
