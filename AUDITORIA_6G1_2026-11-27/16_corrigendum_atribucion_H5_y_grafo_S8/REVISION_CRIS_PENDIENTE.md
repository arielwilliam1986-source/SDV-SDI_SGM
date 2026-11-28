# FASE 6G.1 — RESUMEN DE REVISIÓN PENDIENTE DE CRIS (CUARTO CORRIGENDUM DOCUMENTAL F)

- **Destinatario exclusivo:** CRIS (ChatGPT)
- **Carpeta de entrega:** `AUDITORIA_6G1_2026-11-27/16_corrigendum_atribucion_H5_y_grafo_S8/`
- **Commit base obligatorio (padre exacto):** `0eabc76227582a7b48f858e191caec54030c2e20`
- **Estado de validación dinámica:** `NOT_EXECUTED` (`validacion_dinamica = "PENDIENTE"`)
- **Estado final solicitado:** `PENDIENTE_REVISION_CRIS`

---

## 1. Declaración expresa de cero ejecución e intangibilidad

1. **Cero ejecución absoluta:** durante esta tarea exclusivamente documental no se creó ni ejecutó ningún runner, script ejecutable (`.py` o `.sh`), prueba, batería de escenarios, inyector, motor de producción (`Hardened`, `EVO`, `MQR`), `lectura_segura_6g1.py`, código de audio ni caso de la Serie S. Tampoco se realizó experimento alguno con descriptores o mappings ni se instalaron dependencias.
2. **No autorización vigente:** este paquete **no aprueba la implementación de ningún runner ni autoriza la ejecución de la Serie S**. Tanto la eventual aprobación documental como cualquier decisión futura y separada sobre ejecución corresponden exclusivamente a CRIS.
3. **Intangibilidad acreditada:** los documentos de las carpetas `13_revision_10/`, `14_preparacion_validacion_dinamica_F/`, `15_corrigendum_protocolo_dinamico_F/` y `15_corrigendum_tecnico_F/`, así como `main` y `PR #4`, permanecen completamente intactos (`0` archivos modificados, `0` archivos eliminados, sin abrir ni fusionar PR).

---

## 2. Resumen de las dos precisiones incorporadas

1. **Atribución fiable de descriptores en `H5` (`CORRIGENDUM_CRIS_ATRIBUCION_H5_GRAFO_S8.md` §2 y `MATRIZ_OBSERVABILIDAD_H5.md`):**
   - Establecido como diseño preferido que un **proceso supervisor externo (`pid_supervisor`)** observe `/proc/<pid_objetivo>/fd` y `/proc/<pid_objetivo>/fdinfo`, de modo que los descriptores temporales empleados por el supervisor para abrir o enumerar dicho directorio pertenezcan al supervisor y nunca formen parte del inventario del proceso objetivo.
   - Prohibido atribuir al `memmap` descriptores abiertos por el supervisor, prohibido usar `os.dup()` como supuesto descriptor conservado por `memmap` y prohibido mantener descriptores auxiliares abiertos en `pid_objetivo` para simular persistencia del sujeto.
   - Especificados todos los campos de `H5` (`target_pid`, fase/instante, `fd_num`, destino de `/proc/<pid>/fd/<n>`, identidad `stat`/`fstat`, dispositivo e inode, lectura de `fdinfo` y estado individual: `LEGIBLE`, `DESAPARECIDO_EN_CARRERA`, `PERMISO_DENEGADO` u `OTRO_ERROR`).
   - Documentada la línea base previa `F0_PRE`, los límites de comparación antes/después (aperturas ajenas, cierres y reutilización de números de `fd`), el registro explícito de carreras sin convertirlas en evidencia de desmapeo, y la regla de no atribuir propiedad de objeto Python por simple coincidencia de ruta/inodo (`NO_ATRIBUIBLE` o `UNKNOWN` cuando la atribución no pueda establecerse), manteniendo intacta la independencia `H4`/`H5` con su tabla completa de combinaciones.

2. **Grafo inequívoco del control negativo `S8` (`CORRIGENDUM_CRIS_ATRIBUCION_H5_GRAFO_S8.md` §3 y `GRAFO_REFERENCIAS_CONTROL_S8.md`):**
   - Separados con nitidez los tres niveles: (1) referencias locales del caso, (2) contenedores externos (listas de trabajo, diccionarios de trabajo/resultados incluido `mm`, registros o snapshots, variables de instrumentación, cierres/callbacks y estructuras auxiliares del supervisor), y (3) el contenedor cíclico deliberado de `S8` (que se referencia a sí mismo y retiene `m3`).
   - Explicado expresamente que eliminar un nombre local (`del nombre_local`) no destruye el contenedor cíclico, sino que lo deja sin raíz local ordinaria reteniéndose a sí mismo bajo `gc.disable()`.
   - Establecido que todas las estructuras externas deben dejar demostrablemente de contener referencias al objeto objetivo antes de atribuir la retención al ciclo `S8`, adjudicando `UNKNOWN` (nunca `PASS`) si esa ausencia de retención externa no pudiera demostrarse.
   - Distinguidos explícitamente: liberación de nombres locales, vaciado/liberación de contenedores externos, persistencia del ciclo deliberado y liberación natural posterior de un ciclo cuando se elimina la última referencia controlada tras romper su autorreferencia, conservando sin cambio `H1c-controlado`, `H1c-observado` y `H1c-global = NO_OBSERVABLE`, sin `gc.collect()` y sin `_mmap.close()`.

---

## 3. Puntos de alineación y límites sometidos a decisión de CRIS

Conforme a la instrucción de la Sección 5 (*«Si se detecta una contradicción documental adicional, describirla en REVISION_CRIS_PENDIENTE.md; no ampliar unilateralmente el alcance»*), se dejan explícitamente señalados para criterio de CRIS los dos puntos siguientes sin alterar el alcance de esta entrega:

1. **Alineación entre observación externa por el supervisor y pasajes heredados sobre `/proc/self/*` y sellado en el hijo (`carpetas 14 y 15`):**
   - En `14_preparacion_validacion_dinamica_F/ESPECIFICACION_INSTRUMENTACION_F.md` (`§2.2`–`§2.3`) y `15_corrigendum_tecnico_F/SECUENCIA_SEGURA_S8.md` (`Pasos 1..3`), la redacción original describía lecturas en `/proc/self/maps` y `/proc/self/fd` desde el propio subproceso hijo y el sellado del artefacto por el hijo en el Paso 3.
   - Al adoptarse en este cuarto corrigendum como diseño preferido que el **supervisor externo** realice la observación de `/proc/<pid_objetivo>/fd` (y coherentemente `/proc/<pid_objetivo>/maps`) mientras el proceso objetivo permanece detenido en una barrera quiescente por tubería preexistente en `F0_PRE`, conviene que CRIS confirme si, en una eventual especificación futura de implementación, el sellado atómico del Paso 3 de `SECUENCIA_SEGURA_S8.md` lo ejecuta el supervisor externo antes de enviar al hijo la señal de proceder al Paso 4 (`unlink` parcial de `m0..m2`), evitando así que el hijo abra descriptores de escritura de JSON durante las fases de observación.

2. **Restricciones del entorno de sesión Arena (documentadas por transparencia):**
   - La sesión activa de Arena permanece fijada a la rama `arena/745dadaf-sdv-sdi-sgm` sin permitir crear otra rama distinta; conforme a la Sección 2 de las instrucciones, se respetó dicha restricción manteniendo como padre exacto único el commit `0eabc76227582a7b48f858e191caec54030c2e20`.
   - Asimismo, el proxy saliente del sandbox permite acceso HTTPS directo a `github.com` y `api.github.com` (con `Accept: application/vnd.github.raw` para verificar los bytes remotos exactos), pero bloquea el dominio `raw.githubusercontent.com` al que redirigen los enlaces `/raw/`.

---

**ESTADO FINAL:** `PENDIENTE_REVISION_CRIS`
