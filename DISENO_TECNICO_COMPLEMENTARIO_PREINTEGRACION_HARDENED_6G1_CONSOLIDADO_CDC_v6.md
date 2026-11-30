# DISEÑO TÉCNICO COMPLEMENTARIO PREINTEGRACIÓN — HARDENED 6G.1 — v6 (CONSOLIDACIÓN DOCUMENTAL CORRECTIVA 6G.1 — ARCHIVO ADITIVO SEPARADO)

- **Autoridad de adjudicación técnica:** CRIS · **Autoridad final del proyecto:** Usuario.
- **Trazabilidad documental (separación historia vs especificación activa, §7):** este archivo (`DISENO_TECNICO_COMPLEMENTARIO_PREINTEGRACION_HARDENED_6G1_CONSOLIDADO_CDC_v6.md`) constituye la **especificación complementaria activa `v6`**, separada en archivo distinto para conservar **100 % intacto byte a byte** el documento histórico `DISENO_TECNICO_COMPLEMENTARIO_PREINTEGRACION_HARDENED_6G1.md` (`v5`, SHA-256 `ecb6535725ac75144a5fef2d3693fc0166431233e49204cf1359b42dbd62a00e`, registrado en `ADJUDICACION_FINAL_DISENO_PREINTEGRACION_HARDENED_6G1.md §1`). Se vincula con `PLAN_INTEGRACION_HARDENED_FLOW1_4_6G1_CONSOLIDADO_CDC_v2_4.md` y con `RECTIFICACION_ADITIVA_SEGUNDA_PASADA_6G1.md`.
- **Árbol normativo de referencia (ancla exacta verificada):** `4fb51f0a66afe362423d43634d35a6f1b838ca1c` (`MOTOR_SEP_SDV-SDI_v3.1.1_Hardened_Final.py` SHA-256 `a4c157e7607f52a229cb35506ca9c5a57b86d30a6da179fec59ad7df445c416a`, `2312` líneas reales; `lectura_segura_6g1.py` SHA-256 `b6f7d7eb2646c37fac0a912b777a83369d9e31d8e50d756f36db213a93690caf`, `1422` líneas reales; inventario completo de los 7 archivos `.py` en `RECTIFICACION_ADITIVA_SEGUNDA_PASADA_6G1.md §2`).
- **Historial conservado intacto (sin sobrescribir antecedentes):** **v1** publicada en `981c29c29367b2f4ec3928f9d3fadd930edb5eb0` (hijo de `1b9f5be…`). **v2 = rectificación documental** (hijo directo de `981c29c…`: D-13, separación `single_pair`, B.7 y A.4.1). **v3 = rectificación documental** (hijo directo de `30b2b0a…`: B.7.0, B.7.1, C.1.1 y A.4.1). **v4 = rectificación documental** (hijo directo de `f7450b9…`: alcance `O_NOFOLLOW` en B.7.0 y cierre de mapeo en B.7.2). **v5 = rectificación documental** (`DISENO_TECNICO_COMPLEMENTARIO_PREINTEGRACION_HARDENED_6G1.md`, preservado intacto en `4fb51f0a66afe362423d43634d35a6f1b838ca1c`). **v6 = Consolidación Documental Correctiva 6G.1 (`[CDC-6G.1]`, segunda pasada correctiva anclada a `4fb51f0a66afe362423d43634d35a6f1b838ca1c`):** (1) **retira toda prescripción activa de `mm._mmap.close()` / cierre manual de `mmap`** en B.7.1, B.7.2 y C.2 (`§3.1`); (2) aplica **`18D` (`EXCLUSIVIDAD_OBSERVADA`, nunca garantizada; supresión de `5bis` destructivo; `0` `unlink`/`rmdir` ante exclusividad `UNKNOWN`)** (`§3.2`); (3) unifica los **5 estados explícitos de FD/`SoundFile` sin reintento automático de `SoundFile.close()` tras excepción y con comportamiento Termux = `UNKNOWN`** (`§3.3`); (4) **amplía `SR-EI-1` a todas las fases y reaperturas de guías vocales e instrumentales** (`probe_file`, `analyze_alignment` en `atribucion_6f.py`, `analyze_guide_scale`, `handles` DSP y auxiliares, dejando `wav_integridad_6f.py` y `audio_integridad_6g.py` sin modificar) (`§3.4`); (5) consolida observación `/proc` sin errores ignorados (`§3.5`), alcance exacto de `fd_padre` y no obligatoriedad universal de `D-19` (`§3.6`), límites de interrupciones (`§3.7`), cobertura completa del ledger incluyendo `write_pngs` y entradas de atribución (`§3.8`), y **separación obligatoria por motor dejando explícitamente pendiente la decisión de alcance de `single_pair` en `Hardened` (`§4`)**.
- **Naturaleza:** documento de **diseño y consolidación documental correctiva exclusivamente**. Cero modificaciones en motores ni auxiliares `.py`; cero ejecución de motores, pruebas, arneses o subprocesos; cero cambios DSP; cero audio real. Todo punto que requeriría tocar código queda **detenido y registrado como pendiente de código**.
- **Informe base:** `INFORME_AUDITORIA_ESTATICA_CORRESPONDENCIA_MOTOR_PLAN_6G1.md` (conservado íntegro en su estado histórico `a32b40cc5be87db0d8ff81018d01d1e0397549284227d4b6543175b3135d8eb4`), `COMPLEMENTO_ADJUDICACION_AUDITORIA_MOTOR_PLAN_6G1.md` (conservado íntegro en su estado histórico `cce9edacc75b4d7f8f4ef0bb778e143472f758fd049a445c038b829015bad646`), `ADJUDICACION_FINAL_DISENO_PREINTEGRACION_HARDENED_6G1.md` (conservado íntegro en `8882e45b4d8bd96cbc1ebb03eb01db89d3c8551f69ae5aed8de7482382806c74`) y rectificación aditiva posterior `RECTIFICACION_ADITIVA_SEGUNDA_PASADA_6G1.md`.
- **Etiquetas:** **DOCUMENTED_FACT** (código vigente verificado en `4fb51f0a66afe362423d43634d35a6f1b838ca1c`) · **ADJUDICACIÓN** (regla normativa obligatoria adjudicada por CRIS) · **PROPOSED** (diseño futuro, no implementado) · **UNKNOWN** (sin evidencia; jamás convertido en `PASS`).
- **Contexto consolidado (`[CDC-6G.1 §4]`):** `Hardened` es el candidato principal de consolidación para `full_processing`. **Respecto de `single_pair` (`H L140, L1622, L2291–2294`), la decisión de alcance (incorporarlo al endurecimiento o bloquearlo fail-closed) queda explícitamente PENDIENTE DE DECISIÓN (`§4`)**; el análisis de la sección `§B` se conserva íntegro como análisis de diseño condicionado a esa decisión pendiente, sabiendo que **si `single_pair` se habilita, `SR-EI-1` ampliado le es exigible sin excepción (`D-13` + `§3.4`)**. Prohibida cualquier extrapolación automática hacia `EVO` o `MQR` (`§E`).

## A. SR-EI-1 AMPLIADO — Adquisición, identidad continua y digest de bytes leídos de guías (`[CDC-6G.1 §3.4]`)

### A.1 Secuencia real completa en `4fb51f0a66afe362423d43634d35a6f1b838ca1c` (DOCUMENTED_FACT, motores y auxiliares sin modificar)

> **Nota correctiva sobre alcance previo (`[CDC-6G.1 §3.4]`):** en v1..v5, `§A.1` describía únicamente el paso de `probe_file` a la reapertura del bucle DSP (`H L1697–1698`), omitiendo dos fases intermedias que **también reabren por ruta las guías vocales e instrumentales** tras cerrarse el descriptor de `probe_file`. La secuencia real íntegra verificada en `Hardened` (`4fb51f0a66afe362423d43634d35a6f1b838ca1c`) consta de **cuatro etapas**:

1. **Etapa 1 — `probe_file(path, role)` (`H L355–422`, llamadas para Mix en `H L1499` y para guías en `H L1522–1523`):** apertura `fd = os.open(path, os.O_RDONLY | os.O_NONBLOCK)` (**`H L372`**); `st0 = os.fstat(fd)` (**`H L378`**); exigencia de archivo regular `stat.S_ISREG(st0.st_mode)` (**`H L379–382`**); asignación **`info.device, info.inode = st0.st_dev, st0.st_ino` (`H L383`)** (sin conversión explícita `int()`); validación `/proc/self/fd/%d` con `sf.info(proc)` y `_verify_audio_6g(proc, sfi, ext_ref=path)` (**`H L386–390`**, donde `_verify_audio_6g` es el alias de importación en **`H L332–333`** de `audio_integridad_6g.verify_audio`, definida en `A6G L274–306`); doble lectura `_sha_fd_estable_6g1(fd)` (**`H L404`**); `fstat` final de estabilidad `st1` (**`H L411–418`**); y **`os.close(fd)` (`H L420`)** — el descriptor de `probe_file` se cierra antes de las fases siguientes. `validate_guide` (`H L442–452`) conserva `FileInfo` en `p.vocal` y `p.instrumental`.
2. **Etapa 2 — `analyze_alignment(mix_info, info)` (`H L739–743`, invocada en `H L1570` dentro del bucle `H L1567–1576` bajo `if opt.correct_alignment:` `H L1563` → `atribucion_6f.analyze_files` `A6F L434–545`):** para cada par y cada rol (`"vocal"`, `"instrumental"`), `atribucion_6f.py` importa `from audio_integridad_6g import open_audio as open_validated` (`A6F L31`) e invoca **`mx = open_validated(mix_info.path)` (`A6F L455`)** y **`gu = open_validated(guide_info.path)` (`A6F L457`)** pasando **rutas nominales**, nunca descriptores ni `(device, inode)` esperados (sólo contrasta `meta.sha256 != vw.digest` en `A6F L468–470`, sin cotejar `(device, inode)` contra `FileInfo`):
   - en `audio_integridad_6g.py`, `open_audio(path)` (`A6G L309–321`) invoca primero **`container_of(path)` (`A6G L49–65`, llamada en `A6G L311`)**, que abre la ruta nominal con `with open(path, 'rb') as f:` sin `O_NONBLOCK` (`A6G L51–52`); si el contenedor es WAV delega en **`w6.open_validated(path)` (`A6G L316`)** (segunda apertura independiente por ruta) y si es FLAC delega en **`open_validated_flac(path)` (`A6G L268–271`) → `_inspect_flac(path, want_samples=True)` (`A6G L179–244`)**, que ejecuta `fd = os.open(path, os.O_RDONLY)` sin `O_NONBLOCK` (`A6G L180`), lee vía `_sf_from_fd(fd)` sobre `/proc/self/fd/%d` (`A6G L137–143`, invocada en `A6G L154, L191`), cierra `fd` en `finally` (`A6G L244`) y devuelve **`ValidatedFlac` (`A6G L247–266`)** con `self.fd = None` (`A6G L255`), atributo constante `self.unchanged_on_close = True` (`A6G L256`) y `close()` no-op (`A6G L258–259`);
   - en `wav_integridad_6f.py`, **`open_validated(path)` (`W6F L274–316`)** ejecuta `fd = os.open(path, os.O_RDONLY)` sin `O_NONBLOCK` (`W6F L276`), duplica ese descriptor con `os.fdopen(os.dup(fd), 'rb')` para cabecera, muestras y SHA-256 (`W6F L282, L285, L294`) y devuelve **`ValidatedWave` (`W6F L247–266`)**, cuyo método **`ValidatedWave.close()` (`W6F L255–259`)** ejecuta `try: os.close(self.fd) except OSError: pass` **sin asignar `self.fd = None`** (permitiendo `os.close` repetido sobre el mismo entero si se invocara `close()` más de una vez). Asimismo, `check_unchanged` (`W6F L337–355`) y `check_file_unchanged` (`A6G L334–351`) reabren por ruta con `os.stat` y `open(..., 'rb')`.
   *(Nota por motor `§4`: la llamada equivalente a `analyze_alignment` ocurre en `EVO E L1635` —def `E L756–760`— y en `MQR M L2282` —def `M L1037–1041`—, documentadas por separado en `§E`).*
3. **Etapa 3 — `analyze_guide_scale(mix_info, p)` (`H L778–820`, invocada en `H L1590`, resultado registrado en `ctx["guide_scale_diagnostics"]` en `H L1594`):** en **`H L784`** abre el Mix mediante `_abrir_mix_6g1(mix_info.path, mix_info.sha256, identidad_esperada=(mix_info.device, mix_info.inode))`, pero en **`H L785`** abre **por ruta** las dos guías mediante **`handles = {"vocal": sf.SoundFile(pair.vocal_path), "instrumental": sf.SoundFile(pair.instrumental_path)}`** (cerradas en `H L804`), sin `O_NONBLOCK`, sin comprobar `S_ISREG`, sin cotejar `(st_dev, st_ino)` contra `FileInfo` y sin digest de los bytes efectivamente leídos *(la función auxiliar `stream_level_stats` definida en `H L756–776` no se invoca en `Hardened`)*. *(Nota por motor `§4`: en `EVO`, `analyze_guide_scale` `E L773–820` abre el Mix con `_abrir_mix_6g1` en `E L779` y las guías por ruta en `E L780`, invocada en `E L1655`; en `MQR`, `analyze_guide_scale` `M L1091–1125` invocada en `M L2305` abre el Mix con `_abrir_mix_6g1` en `M L1101–1103` y las guías por ruta mediante `stream_level_stats(info.path)` `M L1109` → `sf.SoundFile(path)` en `M L1064`).*
4. **Etapa 4 — Reapertura para el bucle DSP (`handles`, `H L1695–1698`, consumo `read_span` `H L1720–1721`, cierre `H L1878`):** `sf.SoundFile(p.vocal.path)` (`H L1697`) y `sf.SoundFile(p.instrumental.path)` (`H L1698`) abren descriptores propios de `libsndfile` por ruta sin `O_NONBLOCK`, sin cotejar `(st_dev, st_ino)` contra `FileInfo` y sin digest de bytes leídos.
5. **Brecha integral documentada (`[CDC-6G.1 §3.4]`):** entre la Etapa 1 (`probe_file`) y las Etapas 2 (`analyze_alignment`), 3 (`analyze_guide_scale`) y 4 (`handles` DSP) **no existe continuidad de descriptor ni verificación continua de `(st_dev, st_ino)` ni digest de los bytes efectivamente leídos** en ninguna de las tres fases consumidoras de guías vocales e instrumentales. **Por prohibición expresa de esta consolidación (`§3.4` y `§6`), NO se modifican `MOTOR_SEP_SDV-SDI_v3.1.1_Hardened_Final.py`, `atribucion_6f.py`, `wav_integridad_6f.py` ni `audio_integridad_6g.py`; sus limitaciones quedan documentadas aquí y cualquier modificación de código queda fuera de alcance / pendiente.**

### A.2 Contrato normativo obligatorio de `SR-EI-1` ampliado — Secuencia `S1..S9` (ADJUDICACIÓN `§3.4` / PROPOSED diseño)

`SR-EI-1` cubre obligatoriamente **todas las guías (`vocal` e `instrumental`), todas las reaperturas por ruta en auxiliares y todas las fases que consumen guías** (`probe_file`, `analyze_alignment`, `analyze_guide_scale` y bucle DSP `handles`):

| # | Paso normativo | Mecanismo exigido (`§3.3` y `§3.4`) | Clasificación |
|---|---|---|---|
| S1 | Fijación inicial en adquisición controlada | apertura controlada con **`O_RDONLY \| O_NONBLOCK`**, comprobación `fstat` de archivo regular (**`stat.S_ISREG`**), registro de identidad **`(st_dev, st_ino)`** y digest inicial en `FileInfo` | DOCUMENTED_FACT en `probe_file` (`H L355–422`) / ADJUDICACIÓN `§3.4` |
| S2 | Prohibición de reapertura libre por ruta nominal en fases consumidoras | o bien **retención continua de un único descriptor controlado por guía** desde la validación inicial hasta el cierre post-DSP (eliminando reaperturas en `analyze_alignment`, `analyze_guide_scale` y `handles`), o bien, en toda adquisición autorizada por fase, apertura controlada con **`O_RDONLY \| O_NONBLOCK`** antes de construir cualquier lector | ADJUDICACIÓN `§3.4` / PROPOSED |
| S3 | Verificación de archivo regular sobre el descriptor adquirido | `st = os.fstat(fd)`; exigir **`stat.S_ISREG(st.st_mode)`** (rechazo inmediato de FIFO/socket/dispositivo sin bloqueo gracias a `O_NONBLOCK`) | ADJUDICACIÓN `§3.4` |
| S4 | Verificación obligatoria de identidad `(st_dev, st_ino)` en TODAS las fases consumidoras | comprobar `(st.st_dev, st.st_ino) == (guide_info.device, guide_info.inode)` tanto antes de `analyze_alignment`, como de `analyze_guide_scale`, como del bucle DSP `handles`, y al finalizar la lectura | ADJUDICACIÓN `§3.4` |
| S5 | Rechazo fail-closed en cualquier fase | desigualdad de `(st_dev, st_ino)`, no-regular o error de apertura/lectura ⇒ aborto fail-closed inmediato (antes de crear `run_dir` si ocurre en pre-fases → `EXIT_VALIDATION`/`EXIT_PROCESSING` sin publicar; después de crear `run_dir` → protocolo único de aborto sin traslado) | ADJUDICACIÓN `§3.4` |
| S6 | Entrega controlada con propietario único (`§3.3`) | uso del descriptor validado mediante `sf.SoundFile(fd, mode="r", closefd=False)` (ruta `int fd` → `sf_open_fd`) bajo el modelo de 5 estados (`NOT_ENTERED` → `OPEN_OWNED`), sin que auxiliares (`atribucion_6f.py`, `audio_integridad_6g.py`, `wav_integridad_6f.py`) reabran rutas por su cuenta *(requiere cambio de código futuro; hoy detenido como pendiente)* | PROPOSED (pendiente de código) |
| S7 | Digest de los bytes efectivamente leídos vs integridad permanente | registrar/verificar el **digest criptográfico de los bytes o muestras crudas efectivamente leídos** a través del descriptor validado (o lectura íntegra verificada sobre el mismo `fd`), **distinguiendo explícitamente entre: (a) identidad del archivo `(st_dev, st_ino)`, (b) digest de los bytes efectivamente leídos en esa pasada, y (c) integridad permanente del contenido en disco, la cual NO queda garantizada frente a modificaciones concurrentes o posteriores de un proceso con el mismo UID (`18D`)** | ADJUDICACIÓN `§3.4` y `§3.2` |
| S8 | Cierre de despacho único sin reintento (`§3.3`) | transición única `OPEN_OWNED → CLOSE_DISPATCHED`: un solo despacho de `rd.close()`; si `rd.close()` lanza excepción ⇒ **`CLOSE_ATTEMPTED_UNCONFIRMED`** (prohibido declarar `CLOSED_CONFIRMED`, **prohibido reintentar automáticamente `SoundFile.close()` tras excepción** y prohibido cerrar por segunda vía un FD transferido o en estado incierto) | ADJUDICACIÓN `§3.3` |
| S9 | Limitaciones documentadas de auxiliares intactos | `wav_integridad_6f.py` (`ValidatedWave.close` `W6F L255–259`, `open_validated` `W6F L274–316`) y `audio_integridad_6g.py` (`container_of` `A6G L49–65`, `_inspect_flac` `A6G L179–244`, `ValidatedFlac` `A6G L247–266`, `open_audio` `A6G L309–321`) **NO se modifican en esta consolidación**; cualquier integración futura de `SR-EI-1` que requiera adaptar o puentear esos auxiliares exige autorización expresa de implementación | ADJUDICACIÓN `§3.4` (parada de código) |

**Aplicabilidad respecto de modos (`D-13` + `[CDC-6G.1 §4]`):** `D-13` establece que ningún modo habilitado puede eludir `SR-EI-1`; al mismo tiempo, conforme a `§4`, **la decisión de si `single_pair` en `Hardened` se mantiene habilitado (bajo endurecimiento completo de `SR-EI-1`) o se bloquea queda explícitamente PENDIENTE**.

### A.3 Semántica de entrega en `soundfile` y estado `UNKNOWN` en Termux (`[CDC-6G.1 §3.3]`)

En la versión `soundfile 0.13.1` inspeccionada estáticamente en Linux (`soundfile.py` L1240–1258):
1. **`str` (ruta):** `sf_open(ruta)` — `libsndfile` abre su propio fd resolviendo la ruta nominal (ruta actual en `H L785`, `H L1697–1698` —mientras que `A6G L191` abre `/proc/self/fd/%d` tras `os.open` por ruta sin `O_NONBLOCK` en `A6G L180`, y `W6F L276` abre `os.open` por ruta sin `O_NONBLOCK` leyendo directamente RIFF/WAVE sin `soundfile`—: en todos esos puntos falta continuidad de `(st_dev, st_ino)` respecto de `probe_file`).
2. **`int` (fd):** `sf_open_fd(file, mode, info, closefd)` — opera directamente sobre el descriptor entero entregado. Con `closefd=False`, `libsndfile` no debe cerrar el descriptor subyacente en condiciones normales; con `closefd=True`, la propiedad del fd se transfiere a `SoundFile`.
3. **file object:** `sf_open_virtual` — callbacks Python sin entrega literal de fd entero.

**Regla obligatoria sobre Termux y versiones instaladas (`[CDC-6G.1 §3.3]`):** **el comportamiento exacto de la versión instalada de `soundfile` y `libsndfile` en Termux/Android (incluyendo el estado interno del descriptor tras un fallo de `sf_close` y la lectura de FLAC por fd) permanece explícitamente como `UNKNOWN`** y jamás puede presentarse como `PASS` ni extrapolarse desde Linux.

### A.4 Modelo obligatorio de 5 estados de propiedad y cierre de FD / `SoundFile` (`[CDC-6G.1 §3.3]`)

Todo descriptor de archivo y todo objeto `SoundFile` (tanto lectores `GuiaHandle` / `MixHandle` / `post_wav_identity` como escritores `CandidateRunner`) se rige obligatoriamente por **cinco estados explícitos y mutuamente excluyentes**:

| Estado normativo (`§3.3`) | Definición exacta | Reglas de transición y prohibiciones |
|---|---|---|
| **`NOT_ENTERED`** | Recurso aún no abierto o constructor no alcanzado | Estado inicial antes de adquirir descriptor; `0` cierres permitidos. |
| **`OPEN_OWNED`** | Recurso abierto con **un único propietario explícito** registrado | Toda transferencia de propiedad (p. ej. `fd → os.fdopen` o `fd → SoundFile(..., closefd=True)`) debe ser **explícita y única**: el cedente pierde inmediatamente la propiedad y tiene prohibido volver a operar o cerrar ese `fd` por su cuenta. |
| **`CLOSE_DISPATCHED`** | Se ha iniciado el **único despacho de cierre** autorizado sobre el recurso | Impide cualquier segundo despacho concurrente o posterior (incluidas interrupciones anidadas en aborto, `§3.7`). |
| **`CLOSED_CONFIRMED`** | El despacho único de cierre finalizó **sin lanzar excepción** y cumpliendo las poscondiciones del propietario | **Prohibido declarar `CLOSED_CONFIRMED` si la operación de cierre lanzó cualquier excepción.** |
| **`CLOSE_ATTEMPTED_UNCONFIRMED`** | El despacho único de cierre lanzó excepción o dejó el estado del descriptor subyacente incierto | **Estado terminal fail-closed:** (1) **prohibido reintentar automáticamente `SoundFile.close()` tras excepción**; (2) **prohibido cerrar por una segunda vía un FD transferido o cuyo estado tras el fallo de `sf_close` sea incierto**; (3) impide incondicionalmente publicar (`EXIT_OK` imposible) y marca `completo=False` en aborto. |

### A.4.1 Contrato corregido de cierre de `GuiaHandle` (`[CDC-6G.1 §3.3]` — reemplaza el reintento condicional de v2/v3)

> **Nota histórica de revocación parcial (`[CDC-6G.1 §3.3]`):** en v2..v5, el punto 1 de `§A.4.1` permitía reintentos posteriores a través de `cerrar_verificado_6g1` (`LS L1176–1201`, despacho en `L1185–1190`) cuando `closed` seguía siendo `False`, y el punto 2 prescribía ejecutar siempre `os.close(fd)` incluso tras fallo ambiguo del lector. Conforme a la adjudicación obligatoria `§3.3`, **queda revocado cualquier reintento automático de `SoundFile.close()` tras excepción y cualquier cierre por segunda vía de un FD transferido o en estado incierto**. *(El docstring actual de `MixHandle._cerrar_6g1` en `LS L203–206` que declara su cierre «seguro de reintentar» y la lógica de `LS L1185–1190` quedan registrados como **PENDIENTES DE CÓDIGO**, sin tocar `lectura_segura_6g1.py` en esta consolidación).*

Reglas vigentes de `GuiaHandle` (PROPOSED sobre adjudicación `§3.3`):
1. **Propietario explícito y despacho único (`OPEN_OWNED → CLOSE_DISPATCHED`):** cada `GuiaHandle` posee un indicador monotónico de despacho; una vez transicionado a `CLOSE_DISPATCHED`, ninguna llamada ulterior (ni en `finally` ni en `preparar_aborto_6g1`) vuelve a despachar `rd.close()`.
2. **Prohibición de reintento tras excepción:** si `rd.close()` lanza excepción, el recurso pasa irreversiblemente a **`CLOSE_ATTEMPTED_UNCONFIRMED`** y **nunca se reintenta `rd.close()`**.
3. **No cierre por segunda vía de FD transferido o incierto:** si el `fd` fue transferido al wrapper (`closefd=True`), queda prohibido llamar a `os.close(fd)`; si se retuvo con `closefd=False`, `os.close(fd)` se ejecuta una sola vez (anulando la referencia `self.fd = None` antes de la syscall) **únicamente cuando la semántica de no-cierre por `libsndfile` esté acreditada y el descriptor no haya quedado en estado incierto** (en Termux este punto es `UNKNOWN` hasta verificación; ante cualquier excepción o incertidumbre el estado global del handle permanece `CLOSE_ATTEMPTED_UNCONFIRMED`, nunca `CLOSED_CONFIRMED`).
4. **Fallo persistente y bloqueo de publicación:** todo estado `CLOSE_ATTEMPTED_UNCONFIRMED` persiste durante toda la corrida, eleva `CierreNoAcreditado6G1` en ruta normal y fija `completo=False` en aborto (cero traslado, cero `EXIT_OK`).

### A.5 Errores y rechazo fail-closed en todas las fases consumidoras (PROPOSED)

| Fase / Fallo | Detección | Consecuencia |
|---|---|---|
| Fallo en `probe_file`, `analyze_alignment` o `analyze_guide_scale` (previos a `create_run_dir`, `H L1521–1594`) | `os.open(O_RDONLY\|O_NONBLOCK)`, `S_ISREG`, desigualdad `(st_dev, st_ino)` contra `FileInfo`, error de lectura o discrepancia de digest | rechazo fail-closed inmediato (`rc != 0`), sin crear directorio de corrida ni publicar nada |
| Fallo al adquirir/verificar guías para el bucle DSP (`H L1695–1698`, después de `create_run_dir`) | `S2..S5` / `S7` | `_FalloCorrida_6g1("GUIA_NO_ABIERTA_O_SUSTITUIDA", detalle, trasladar=False)` → protocolo único de aborto sin traslado (`rc != 0`) |
| `CLOSE_ATTEMPTED_UNCONFIRMED` al cerrar guía (éxito o aborto) | `S8` / `A.4` | `CierreNoAcreditado6G1` → sin publicación (`completo=False`) |

### A.6 Integración con el protocolo de aborto y prevención de cierres duplicados (`§3.3`, `§3.7`)

- Los manejadores de guía registrados en estado `OPEN_OWNED` reciben a lo sumo un despacho de cierre (`CLOSE_DISPATCHED`); si el `finally` del bucle DSP (`H L1878`) ya despachó el cierre, `preparar_aborto_6g1` lee el estado resultante (`CLOSED_CONFIRMED` o `CLOSE_ATTEMPTED_UNCONFIRMED`) **sin volver a invocar `close()`** (`§3.3`, `§3.7`).
- En aborto no se ejecuta ninguna limpieza destructiva (`0` `unlink`, `0` `rmdir`).

### A.7 Invariancia de muestras, canales, formatos, DSP y comportamiento acústico (INVARIANTE de diseño)

- `SR-EI-1` no modifica fórmulas DSP, STFT/ISTFT/FFT, máscaras, ganancias, polaridad ni reconstrucción (`§6`): únicamente exige adquisición controlada, verificación de archivo regular e identidad `(st_dev, st_ino)` y digest de bytes leídos sobre las guías ya consumidas por el motor.

### A.8 Diferenciación epistémica exigida (4 niveles)

1. **Demostrado en arnés aislado Linux (`FEASIBILITY-1`):** `sf_open_fd` sobre WAV sintético en Linux; **no equivale a validación del motor ni a Termux/Android (`UNKNOWN`)**.
2. **Observado estáticamente en `4fb51f0a66afe362423d43634d35a6f1b838ca1c` (DOCUMENTED_FACT):** `probe_file` (`H L355–422`, llamadas `H L1499, L1522–1523`), reaperturas por ruta sin verificar `(device, inode)` en `analyze_alignment` (`H L739–743`, llamada `H L1570` → `A6F L455, L457`), `analyze_guide_scale` (`H L778–820`, `sf.SoundFile` guías `H L785`, llamada `H L1590`) y `handles` (`H L1695–1698`), más limitaciones en `W6F` y `A6G`.
3. **Adjudicado / Propuesto (`ADJUDICACIÓN §3.3–§3.4` + `PROPOSED`):** cobertura obligatoria de todas las fases de guías vocales e instrumentales, modelo de 5 estados sin reintento de `SoundFile.close()`, y no modificación de código en esta fase.
4. **`UNKNOWN` conservados:** comportamiento exacto de `soundfile`/`libsndfile` en Termux, lectura de FLAC por fd, e invariancia ejecutada extremo a extremo en el motor.

## B. Aislamiento de `full_processing` y situación pendiente de `single_pair` en `Hardened` (`[CDC-6G.1 §4, §3.2, §3.6]`)

> **Adjudicación de alcance sobre `single_pair` (`[CDC-6G.1 §4]`):** en `Hardened` (`H L140`, `H L1622`, `H L2291–2294`), `full_processing` es el modo cubierto por el diseño consolidado, mientras que **la decisión de alcance sobre `single_pair` (endurecerlo bajo las reglas consolidadas o bloquearlo fail-closed en preintegración) queda explícitamente PENDIENTE DE ADJUDICACIÓN**. Las subsecciones `B.1..B.7` siguientes se conservan como diseño técnico condicionado para el supuesto en que se decida mantener `single_pair` activo, aplicando ya las correcciones obligatorias `§3.1`–`§3.6` (en particular: **supresión de `5bis` destructivo** en `full_processing` y prohibición de limpieza destructiva sin exclusividad probada, **retiro de `mm._mmap.close()`**, y alcance exacto de `fd_padre` y `D-19`).

### B.1 Punto de separación de modos (DOCUMENTED_FACT base / PROPOSED condicionado a decisión pendiente `§4`)

- Base real verificada en `4fb51f0a66afe362423d43634d35a6f1b838ca1c`: en `main` (`H L2291–2294`), `MODE_SINGLE_PAIR` recorta `pairs = pairs[:1]` y entra en `run_experiment` compartiendo `full_mode = (mode == MODE_FULL_PROCESSING or mode == MODE_SINGLE_PAIR)` (`H L1622`).
- Diseño condicionado (si `single_pair` no se bloquea): un único punto de bifurcación para las compuertas `P-05`/`§8ter` y publicación `P-06` de `full_processing` (**con `5bis` destructivo suprimido conforme a `§3.2` / `18D`**), sin que ninguna rama pueda eludir `SR-EI-1` ampliado (`D-13` + `§3.4`) ni el modelo de 5 estados de cierre (`§3.3`) ni la prohibición de `mm._mmap.close()` (`§3.1`). *(Nota sobre `shutil.rmtree` vigente en `H L1994–2000` —`rmtree` en `L1997`—: en código intacto sigue presente por ruta y queda registrado como **PENDIENTE DE CÓDIGO** frente a `§3.2`).*

### B.2 Clasificación de funciones compartidas (PROPOSED condicionado a decisión sobre `single_pair`)

| Función (`4fb51f0a66…`) | Tratamiento propuesto en `full_processing` | Situación en `single_pair` (decisión de alcance PENDIENTE `§4`) |
|---|---|---|
| `create_run_dir` (`H L1430`) | `P-01` con anclas retenidas (`fd_padre` protege sólo el componente final relativo a `out_base`, `§3.6`) | pendiente de decidir si `single_pair` se bloquea o usa anclas transitorias/retenidas |
| `CandidateRunner.__init__` (`H L1396, L1398`), `_open_memmap` (`H L1456`), `Tee` (`H L173–209`), JSON/TXT (`H L2130, L2180, L1957–1965`), `write_pngs` (`H L2183–2207`) | `P-03`/`P-04`/`P-07` con 5 estados `§3.3` y sin `mm._mmap.close()` (`§3.1`) | condicionado a decisión `§4` |
| `post_wav_identity` (`H L1461`, llamada `L1889`) | `P-04c` por descriptor con despacho único `§3.3` | condicionado a decisión `§4` |
| Compuertas `P-05` (`gate-1`/`gate-2`), hash G1, matriz `§8ter` (**sin `5bis` destructivo**, `§3.2`) | exclusivo de `full_processing` | NO hereda `§8ter` ni `P-05` sin decisión expresa |
| Publicación `P-06` y aborto `P-02` | por anclas retenidas en `full_processing` | condicionado a decisión `§4` (observando `locals().get(...)` en `H L2004–2057`) |
| **`SR-EI-1` ampliado (`§3.4`)** (`probe_file` `H L355–422`, `analyze_alignment` `H L739–743` / llamada `H L1570`, `analyze_guide_scale` `H L778–820` / `L785` / llamada `H L1590`, `handles` `H L1695–1698`) | **OBLIGATORIO (`D-13` + `§3.4`)** | **OBLIGATORIO** si `single_pair` permanece habilitado |

### B.3 Evitar herencia inadvertida de `§8ter`/`P-05` y supresión de `5bis` destructivo (`§3.2`)

- `L_acept` (`§8ter`) pertenece exclusivamente a `full_processing`; **el antiguo paso `5bis` de borrado destructivo de `masks/` queda suprimido en `full_processing` (`0` `unlink`, `0` `rmdir` ante exclusividad same-UID `UNKNOWN`, `18D`)**, y tampoco se introduce ninguna limpieza destructiva nueva en `single_pair`.
- En los manejadores de excepción (`H L2004–2057`), el uso actual de `locals().get("runners")`, `locals().get("mm")`, `locals().get("hmix")` y `locals().get("handles")` se complementa en diseño con el ledger `P-07` para cubrir recursos adquiridos antes de asignarse a variables locales (`§3.8`, `§4`).

### B.4 Comportamiento de `single_pair` (si se habilita tras la decisión pendiente `§4`)

1. **Escenarios ordinarios:** equivalencia de artefactos y contenido científico (`analysis.json`), sujeto a la política que se adjudique sobre `shutil.rmtree` (`H L1994–2000`, pendiente de código bajo `§3.2`).
2. **Escenarios adversariales de sustitución de guía (en `analyze_alignment`, `analyze_guide_scale` o `handles`):** rechazo fail-closed obligatorio en virtud de `D-13` y `§3.4`.

### B.5 Riesgos de bifurcación o bloqueo de `single_pair`

| Riesgo | Mitigación documental |
|---|---|
| Indefinición sobre si `single_pair` debe endurecerse o bloquearse | **registrado explícitamente como decisión de alcance PENDIENTE (`§4`)**; prohibido dar `single_pair` por cerrado |
| `shutil.rmtree` vigente por ruta (`H L1994–2000`) bajo falta de exclusividad same-UID (`18D`) | registrado como **PENDIENTE DE CÓDIGO** (`R-28`); en diseño consolidado se suprime `5bis` destructivo |
| Captura incompleta por `locals().get(...)` si falla una adquisición antes de ligar el nombre local | cubierto en diseño por el ledger `P-07` desde la apertura (`§3.8`) |

### B.6 Verificación comparativa pre/post para `single_pair` (PROPOSED — **PENDIENTE DE DECISIÓN DE ALCANCE `§4` Y DE AUTORIZACIÓN `D-16`; NO EJECUTADA**)

No se ejecuta ninguna prueba ni regresión. Permanece doble compuerta previa: (1) decisión de alcance sobre `single_pair` (`§4`) y (2) autorización expresa `D-16`.

### B.7 Recursos transitorios e interpretación exacta del anclaje de rutas (`[CDC-6G.1 §3.6]`)

En caso de optarse por anclas transitorias o retenidas, rigen estrictamente los **límites exactos de anclaje de rutas (`§3.6`)**:

**B.7.0 Alcance exacto de `fd_padre`, `O_NOFOLLOW` y `D-19` (`v3/v4 + [CDC-6G.1 §3.6]`):**
1. **Alcance real de `fd_padre` (`§3.6`):** **`fd_padre` protege únicamente la resolución del componente final inmediatamente relativo al directorio padre anclado (`dir_fd=fd_padre`), y NO protege la cadena completa de directorios desde `/`** (cualquier renombrado o sustitución en componentes ancestros superiores a `fd_padre` queda fuera de lo que `fd_padre` acredita sobre la ruta absoluta nominal).
2. **Límite frente a same-UID (`§3.2` / `18D`):** ni `0700`, ni `O_EXCL`, ni `flock`, ni `fd_padre` garantizan exclusividad frente a otros procesos del mismo UID (`EXCLUSIVIDAD_OBSERVADA`, nunca `EXCLUSIVIDAD_GARANTIZADA`).
3. **Identidad ≠ integridad de contenido:** `fstat` acredita `(st_dev, st_ino)` del directorio o archivo abierto en ese descriptor, no inmutabilidad permanente de sus bytes.
4. **Fail-closed:** cualquier discrepancia de identidad, tipo no esperado o error falla cerrado sin usar el descriptor.
5. **`O_NOFOLLOW`:** protege únicamente el componente final pasado a `open`/`openat`, nunca los componentes intermedios de una ruta multi-componente.
6. **Comparación `(st_dev, st_ino)`:** acredita la identidad del objeto final abierto, pero no demuestra pureza histórica de componentes intermedios si se usó una ruta de varios segmentos.
7. **`D-19` NO es requisito universal obligatorio (`[CDC-6G.1 §3.6]`):** el recorrido componente a componente desde raíces superiores (`D-19`) **NO constituye un requisito universal obligatorio sin justificación adicional expresa**, permaneciendo como opción `PROPOSED` no universal.
8. **`_anclar_dir_aborto_6g1` (`LS L331–364`):** acredita únicamente `O_NOFOLLOW` sobre el componente final + `fstat` contra `_DIR_6G1[ruta]`.

**Aplicación por recurso (todo PROPOSED, condicionado en `single_pair` a la decisión pendiente `§4`):**

| Recurso | Secuencia con ancla transitoria (si `single_pair` se habilita) | Descriptor que sobrevive |
|---|---|---|
| `candidates/` y grupos (con flag) | `fd_run_t` (re-acreditado) → `mkdir("candidates", dir_fd=fd_run_t)` → `fd_cand_t = openat` + fstat → `mkdir(grupo, dir_fd=fd_cand_t)` → `fd_grupo_t = openat` + fstat → `openat(WAV, O_CREAT\|O_EXCL\|O_NOFOLLOW, dir_fd=fd_grupo_t)` → **fd entregado bajo modelo de 5 estados (`§3.3`, sin reintento de `SoundFile.close()`)** → cierre inmediato de dirfds transitorios | fd del WAV (`OPEN_OWNED`) |
| `masks/` y memmaps | `fd_run_t` → `mkdir("masks", dir_fd=fd_run_t)` → `fd_masks_t = openat` + fstat → `openat(npy, O_CREAT\|O_EXCL\|O_NOFOLLOW, dir_fd=fd_masks_t)` → construcción por alternativa A o C de B.7.1 (**sin `mm._mmap.close()` manual, `§3.1`**) → cierre de dirfds transitorios | según alternativa B.7.1: `fd_mm` del motor (A y C) |
| `write_pngs` y mapeos RO (`§3.8`) | `fd_run_t` → `mkdir("png", dir_fd=fd_run_t)` → `fd_png_t = openat` + fstat → lectura `.npy` controlando `arr = np.load(..., mmap_mode="r")` y vista `data` → `savefig` sobre fd exclusivo → `data = None; arr = None` → cierres | ninguno tras finalizar `write_pngs` |
| Tee / `engine_log.txt`, `analysis.json/.txt`, `input_integrity_6g.json` | `fd_run_t` → `openat(O_CREAT\|O_EXCL\|O_NOFOLLOW)` → transferencia única `os.fdopen(fd)` (`§3.3`) → cierre de `fd_run_t` | file object (`OPEN_OWNED`) |
| `post_wav_identity` (P-04c) | `fd_run_t` → `openat(nombre, O_RDONLY\|O_NOFOLLOW, dir_fd=fd_run_t)` + fstat → despacho único `SoundFile` (`§3.3`) | ninguno |
| `SR-EI-1` ampliado (guías, `§3.4`) | cubre `probe_file`, `analyze_alignment`, `analyze_guide_scale` y `handles` con `O_NONBLOCK`, `S_ISREG`, `(st_dev, st_ino)` y digest de bytes leídos | descriptor controlado durante consumo |

**B.7.1 Memmaps: alternativas de construcción, propiedad de descriptores y liberación SIN cierre manual (`v3 + [CDC-6G.1 §3.1]`):**

> **Revocación normativa obligatoria (`[CDC-6G.1 §3.1]`):** en las versiones v3..v5 de esta tabla y de `B.7.2` se prescribía *«cierre del mmap (`mm._mmap.close()`)»* antes de cerrar `fd_mm`. **Queda totalmente RETIRADA y REVOCADA toda prescripción de `mm._mmap.close()` y cualquier intento de cierre manual de `mmap`** (riesgo de fallo nativo `SIGSEGV` demostrado históricamente en `D18-R1 C5` y prohibido en `Serie S D2`). Asimismo, **no se usa `gc.collect()` como garantía de liberación (`D5`)**. La liberación del lado Python consiste exclusivamente en `mm.flush()` seguido de **soltar las referencias propias** (`arr = None`, `del mm`, vistas/slices derivados y mapeos auxiliares de `write_pngs`), **sin afirmar que ello produzca liberación inmediata garantizada de la VMA en el kernel**. *(El `m.close()` actualmente existente en `lectura_segura_6g1.py` `LS L1283–1306` queda detenido y registrado como **PENDIENTE DE CÓDIGO**).*

| | **A — fd del motor + magic-link** (`/proc/self/fd/<fd_mm>`) | **B — `open_memmap` por ruta (vigente hoy en `H L1456`, SIN anclaje)** | **C — sin procfs** (cabecera manual + `np.memmap(file object)`) |
|---|---|---|---|
| Quién abre el descriptor EFECTIVO | el motor abre `fd_mm` (`openat`); `NumPy` abre sus propios fds resolviendo el magic-link y los cierra al construir el mapeo | `NumPy` abre y cierra sus fds internos por ruta nominal | el motor abre `fd_mm` (`openat`); `np.memmap(file object)` invoca `mmap.mmap(fid.fileno())` sobre el fd entregado |
| Quién posee cada descriptor | `fd_mm`: motor; fds internos de `NumPy`: `NumPy` (cerrados tras construir `mmap`) | sólo `NumPy` | `fd_mm` y file object (`closefd=False`): motor |
| ¿El mapeo usa literalmente el fd del motor? | **NO** — `NumPy` abre otros fds sobre el mismo inodo designado por `fd_mm` | NO | **SÍ** (`fid.fileno()`) |
| Qué mantiene vivo el mapeo | la región VMA en el kernel mientras vivan referencias Python al `numpy.memmap`, vistas/slices derivadas o `mmap.mmap` (incluidos ciclos no observables `H1c-global = NO_OBSERVABLE`) | ídem | ídem |
| **Secuencia consolidada (`§3.1`, sin `mm._mmap.close()`)** | `mm.flush()` → soltar vistas derivadas + `arr = None; del mm` (**prohibido `mm._mmap.close()` y prohibido `gc.collect()`**) → `os.close(fd_mm)` único del motor (en POSIX/Linux cerrar el fd propio no invalida una VMA viva ni causa `SIGSEGV`) → observación externa `/proc/self/maps` por `(st_dev, st_ino)` | `mm.flush()` → soltar vistas + `arr = None; del mm` (**prohibido `mm._mmap.close()`**) → observación `/proc/self/maps` por `(st_dev, st_ino)` | `mm.flush()` → soltar vistas + `arr = None; del mm` (**prohibido `mm._mmap.close()`**) → cierre único del file object (`closefd=False`) → `os.close(fd_mm)` único → observación `/proc/self/maps` por `(st_dev, st_ino)` |
| Si falla `flush` o la observación | fallo de `flush` ⇒ excepción → aborto fail-closed; si `/proc/self/maps` no está disponible o falla ⇒ **`UNKNOWN`** (**prohibida cualquier limpieza destructiva basada en liberación no demostrada**, `§3.1`) | ídem | ídem |
| Estado | observado sólo como mecanismo aislado en Linux; en el motor y en Termux/Android: **PROPOSED / `UNKNOWN`** (`Serie S NOT_EXECUTED`) | comportamiento vigente sin anclaje en `H L1456` | observado sólo en espacio aislado Linux; integración y Termux: **PROPOSED / `UNKNOWN`** |

**B.7.2 Observación verificable de mapeos y prohibición de limpieza destructiva sin prueba (`v4/v5 + [CDC-6G.1 §3.1, §3.5]`):**

1. **Caída de referencias propias sin promesa de liberación inmediata (`§3.1`):** el motor debe inventariar en el ledger (`P-07`) y soltar todas sus referencias propias al finalizar el uso de cada mapeo: el diccionario `mm`, la variable de bucle `arr` (`H L1881`), cualquier slice o vista derivada, y los mapeos de solo lectura abiertos en `write_pngs` (`arr = np.load(..., mmap_mode="r")` en `H L2193` y `data = arr[::step_r, ::step_c]` en `H L2196`, `§3.8`). **Soltar referencias propias NO se presenta como prueba de liberación inmediata de la VMA** (`H1c-global = NO_OBSERVABLE`; comportamiento dinámico en Termux = `NOT_EXECUTED` / `UNKNOWN`).
2. **Reglas obligatorias de observación en `/proc` (`v5 + [CDC-6G.1 §3.5]`):**
   - **(a) Distinción estricta `/proc/self/fd` vs `/proc/self/maps`:** `/proc/self/fd` observa descriptores abiertos y `/proc/self/maps` observa regiones VMA mapeadas; ninguno sustituye al otro (`0` descriptores abiertos no implica `0` VMAs activas).
   - **(b) Identificación por `(st_dev, st_ino)`:** tanto en `/proc/self/fd` (`stat` sobre la entrada) como en `/proc/self/maps` (columnas dispositivo e inodo de **todas** las líneas del proceso), la comparación se realiza por `(st_dev, st_ino)`, **nunca confiando sólo en texto de ruta** (un archivo renombrado o `(deleted)` sigue mapeado). `os.scandir()` puede mencionarse como alternativa de implementación frente a `os.listdir()`, pero **no constituye una garantía por sí sola**.
   - **(c) Prohibición absoluta de ignorar errores (`§3.5`):** cualquier error de enumeración, lectura, parseo o identificación en `/proc` (`OSError`, `PermissionError`, `ENOENT` inesperado, `/proc` no montado) **produce obligatoriamente estado `UNKNOWN`, jamás evidencia de ausencia ni `PASS`**. *(El código actual de `lectura_segura_6g1.py` `LS L1063–1127` devuelve `None` colapsado a `[]` vía `or []` en `LS L1119, L1124`, ignora errores por entrada en `LS L1076–1077, L1087–1088` y casa `maps` por prefijo textual; su corrección queda detenida como **PENDIENTE DE CÓDIGO**).*
3. **Si `mm.flush()` falla:** excepción → protocolo de aborto fail-closed sin publicación y con `0` llamadas a `unlink`/`rmdir`.
4. **Prohibición de cierre manual y de limpieza destructiva basada en liberación no demostrada (`§3.1` y `§3.2`):** queda prohibido invocar `mm._mmap.close()` o `mmap.close()` para forzar desmapeo, y **queda terminantemente prohibido ejecutar cualquier limpieza destructiva (`unlink`, `rmdir`, `rmtree`) apoyándose en una liberación de mapeo o exclusividad que esté en estado `UNKNOWN` o no demostrada**.
5. **Propiedad de recursos por alternativa (mantenido de v5 sin `mm._mmap.close()`):** en **A**, `fd_mm` pertenece al motor y los fds internos de `NumPy` ya fueron cerrados al construir el mapeo; en **B**, el motor no posee `fd_mm`; en **C**, el motor posee `fd_mm` y el file object (`closefd=False`). No se atribuyen a **B** garantías de **A** o **C**.
6. **Bloqueo de publicación ante `UNKNOWN` o residuo incompatible:** en `full_processing`, cualquier `UNKNOWN` de `/proc` o VMA de escritura persistente impide superar la compuerta `P-05` → aborto fail-closed (`rc != 0`, `0` `unlink`/`rmdir`). Respecto de `single_pair`, rige la decisión de alcance pendiente `§4`.
7. **Secuencia consolidada tras el DSP (sustituye la tabla v5 de B.7.2.7 eliminando `cerrar mmap`):**
   - **Alternativa A:** `mm.flush()` → soltar vistas derivadas + `arr = None; del mm` → `os.close(fd_mm)` único del motor → observar `/proc/self/maps` y `/proc/self/fd` por `(st_dev, st_ino)` (error/indisponibilidad ⇒ `UNKNOWN` fail-closed).
   - **Alternativa B (vigente sin anclaje):** `mm.flush()` → soltar vistas + `arr = None; del mm` → observar `/proc/self/maps` por `(st_dev, st_ino)` (error/indisponibilidad ⇒ `UNKNOWN`).
   - **Alternativa C:** `mm.flush()` → soltar vistas + `arr = None; del mm` → cierre único del file object (`closefd=False`) → `os.close(fd_mm)` único → observar `/proc/self/maps` y `/proc/self/fd` por `(st_dev, st_ino)` (error/indisponibilidad ⇒ `UNKNOWN` fail-closed).

**Tabla comparativa consolidada `single_pair` vs `full_processing` en `Hardened` (`[CDC-6G.1 §3.2, §4]`):**

| Aspecto | `single_pair` (**alcance PENDIENTE DE DECISIÓN `§4`**) | `full_processing` (candidato principal `Hardened`) |
|---|---|---|
| Estado normativo del modo | **PENDIENTE** decidir si entra en alcance de endurecimiento o se bloquea fail-closed | **EN ALCANCE DE DISEÑO** (sin implementación hoy) |
| Anclas (`fd_padre`/`fd_run`/`fd_masks`/`fd_png*`/`fd_candidates*`) | pendiente de decisión `§4` (`fd_padre` sólo protege componente final relativo al padre, `§3.6`) | **RETENIDAS** hasta el paso 7 de `P-08` |
| Compuertas `P-05` / matriz `§8ter` / hashes G1 | NO hereda `P-05` salvo decisión futura | **SÍ** (`gate-1` y `gate-2`; **`5bis` destructivo SUPRIMIDO por `§3.2` / `18D`**) |
| Limpieza destructiva de `masks/` | prohibida si depende de exclusividad `UNKNOWN` (`H L1994–2000` `rmtree` pendiente de código) | **SUPRIMIDA (`0` `unlink`, `0` `rmdir`; `masks/` conservado en `gate-2`)** |
| `SR-EI-1` ampliado (`§3.4`: `probe`, `alignment`, `scale`, `handles`) | **OBLIGATORIO si `single_pair` se habilita (`D-13` + `§3.4`)** | **OBLIGATORIO (`D-13` + `§3.4`)** |
| Modelo de 5 estados FD/`SoundFile` sin reintento (`§3.3`) y prohibición de `mm._mmap.close()` (`§3.1`) | **OBLIGATORIO** | **OBLIGATORIO** |

## C. Integración con P-01..P-10 (secuencia coherente consolidada)

### C.1 Orden de dependencias actualizado (PROPOSED; sin implementación)

1. **Decisión previa de alcance sobre `single_pair` en `Hardened` (`§4`)** + fijación inicial en ledger `P-07` de entradas de atribución (`__file__`, `manifest_path`, `§3.8`).
2. **`SR-EI-1` ampliado (`§3.4`)** sobre todas las fases consumidoras de guías vocales e instrumentales (`probe_file`, `analyze_alignment`, `analyze_guide_scale`, `handles` DSP), coordinado con revisión futura autorizada de auxiliares.
3. **P-01 + P-07** (anclas retenidas con alcance exacto `§3.6` + ledger completo `§3.8` incluyendo `write_pngs` y pre-registro).
4. **P-03 + P-04** (fd-passthrough y lecturas post-escritura bajo los 5 estados `§3.3`, sin reintento de `SoundFile.close()` y sin `mm._mmap.close()` `§3.1`).
5. **P-09** (subanclas `masks/`, `png/`, `candidates/<grupo>/` y orden de cierre).
6. **P-06 + P-08 + P-05** (gate-1 → publicación → **`5bis` destructivo suprimido (`§3.2`)** → gate-2 → cierre de anclas → `EXIT_OK`, con observación `/proc` `§3.5`).
7. **P-02** (aborto por descriptor retenido con límites expresos de interrupción/terminación `§3.7`).

### C.1.1 Dependencias reales P-03 ↔ P-09 ↔ SR-EI-1

- `P-09` consume la infraestructura `P-03`; `P-03` no consume `P-09`.
- `SR-EI-1` ampliado (`§3.4`) gobierna las entradas de audio desde antes de `create_run_dir` (`analyze_alignment` `H L1570`, `analyze_guide_scale` `H L1590`) hasta el cierre del bucle DSP (`H L1878`).

### C.2 Ciclo de vida completo de descriptores y mapeos en `Hardened` (`full_processing`, consolidado `[CDC-6G.1]`)

| Recurso / Descriptor | Creación / Adquisición | Uso | Cierre / Liberación consolidada (`§3.1`–`§3.8`) |
|---|---|---|---|
| Entradas de atribución (`__file__`, `manifest_path`) | arranque de corrida (`P-07` / `§3.8`, sustituyendo `H L2082–2083`) | fijar `(st_dev, st_ino)` + digest inicial leído (sin afirmar bloqueo ante mutación same-UID posterior) | cierre único inmediato tras lectura inicial |
| Guías vocales e instrumentales (`SR-EI-1` ampliado, `§3.4`) | `O_RDONLY\|O_NONBLOCK` + `S_ISREG` + `(st_dev, st_ino)` + digest leído | `probe_file`, `analyze_alignment`, `analyze_guide_scale` y `handles` DSP | despacho único `OPEN_OWNED → CLOSE_DISPATCHED` sin reintento (`§3.3`) |
| `hmix.fd` (`MixHandle`) | `H L1687` (`LS L142`) | DSP + guarda final `H L1938` | despacho único verificable (`§3.3`; docstring `LS L203–206` pendiente de código) |
| `fd_padre` | `P-01` (`_v2`, retenido; protege sólo componente final relativo a `out_base`, `§3.6`) | creación provisional, `renameat2` `P-06` | paso 7 (último) |
| `fd_run` | `P-01` | ancla del provisional; gate-1 | paso 7 (antes de `fd_padre`) |
| `fd_masks` | `P-01` (subancla) | creación `.npy`; descenso en **gate-1 y gate-2** (**suprimido `5bis` destructivo**, `§3.2`) | **paso 7** (junto con el resto de subanclas; ya NO en `5bis`) |
| `fd_png` + mapeos RO de `write_pngs` (`§3.8`) | si `--png ∧ MATPLOTLIB_OK`: `fd_png` + `arr = np.load(..., mmap_mode="r")` (`H L2193`) + vista `data` (`H L2196`) | renderizado de 2 PNGs | `data = None; arr = None` en paso 1 (sin `_mmap.close()`); `fd_png` cierra en paso 7 |
| `fd_candidates` + `fd_cand_<grupo>` | `P-09` (si `--write-all-candidates`) | WAVs de grupo; descenso en gate-1 y gate-2 (R-13 `UNKNOWN`) | paso 7 (`fd_cand_<grupo>` → `fd_candidates`) |
| Writers WAV (`CandidateRunner`) | `P-03` (`H L1396, L1398`; `_runner_parcial_6g1` `H L1400–1402` cubre adquisición previa al registro completo, `§3.8`) | escritura DSP `OlaStream` | paso 2: **1 solo despacho `SoundFile.close()`** (`CLOSED_CONFIRMED` vs `CLOSE_ATTEMPTED_UNCONFIRMED`; prohibido reintentar tras excepción, `§3.3`) |
| Memmaps de escritura (`mm`, `open_memmap`) | `P-03` (`H L1456, L1628–1639`) | escritura de máscaras | paso 2: `mm.flush()` + `arr = None; del mm` (**prohibido `mm._mmap.close()` y `gc.collect()`**, `§3.1`) + cierre único de `fd_mm` propio si aplica + observación `/proc/self/maps` (`UNKNOWN` si falla, `§3.5`) |
| `engine_log.txt` (`Tee`) | `P-03` (`os.fdopen`, transferencia única) | log de corrida | paso 2 (`close_tee` despacho único) |
| JSON/TXT (`input_integrity_6g.json`, `analysis.json`, `analysis.txt`) | `P-03`/`P-04` (`os.fdopen` + `os.pread`) | reportes e integridad | cierre único antes de gate-1 |
| `fd_h` (hash G1) | dentro de gate-1 y gate-2 | lectura `analysis.json` y `<track_base> SDV.wav` | cierre único inmediato dentro de cada compuerta |
| `fd_pub` | `P-06` (post-rename) | gate-2 y eventual `ABORT_6G1.json` si gate-2 falla | paso 7 |

### C.3 Relación SR-EI-1 ↔ P-03/P-04/P-07

| Aspecto | P-03 / P-04 | P-07 (`§3.8`) | SR-EI-1 ampliado (`§3.4`) |
|---|---|---|---|
| Objeto | Salidas creadas y releídas en el directorio de corrida | Ledger completo de recursos propios, vistas/memmaps (incl. `write_pngs`) y atribución inicial (`__file__`, `manifest_path`) | Guías vocales e instrumentales en **todas** las fases consumidoras (`probe`, `alignment`, `scale`, `handles`) |
| Garantía exacta | Identidad del inodo creado/releído bajo descriptor y 5 estados de cierre (`§3.3`) | Trazabilidad completa de propietarios y referencias vivas | `O_NONBLOCK` + `S_ISREG` + continuidad `(st_dev, st_ino)` + digest de bytes leídos (sin afirmar inmutabilidad permanente frente a same-UID, `18D`) |

## D. Matriz consolidada de decisiones (`v5 + [CDC-6G.1]`)

| # | Decisión / Punto | Estado normativo vigente (`[CDC-6G.1]`) |
|---|---|---|
| D-1 | Brecha de reapertura de guías por ruta en `analyze_alignment` (`H L739–743`, llamada `H L1570` → `A6F L455, L457`), `analyze_guide_scale` (`H L778–820`, `sf.SoundFile` guías `H L785`, llamada `H L1590`) y `handles` (`H L1695–1698`), más limitaciones en `W6F` y `A6G` | **DOCUMENTED_FACT** (`4fb51f0a66afe362423d43634d35a6f1b838ca1c`) |
| D-2 | **`SR-EI-1` ampliado (`§3.4`):** cubre obligatoriamente `analyze_alignment`, `analyze_guide_scale`, `handles`, guías vocales e instrumentales y auxiliares (`O_NONBLOCK`, `S_ISREG`, `(st_dev, st_ino)`, digest de bytes leídos); `W6F`/`A6G` sin tocar hoy | **ADJUDICACIÓN OBLIGATORIA (`§3.4`)** — implementación pendiente de código |
| D-3 | Modelo de 5 estados FD/`SoundFile` (`NOT_ENTERED`, `OPEN_OWNED`, `CLOSE_DISPATCHED`, `CLOSED_CONFIRMED`, `CLOSE_ATTEMPTED_UNCONFIRMED`), cero reintento de `SoundFile.close()` tras excepción y Termux = `UNKNOWN` | **ADJUDICACIÓN OBLIGATORIA (`§3.3`)** |
| D-4..D-6 | `GuiaHandle` sin reintento tras excepción, taxonomía fail-closed y prevención de cierres duplicados en aborto | **PROPOSED** bajo `§3.3` y `§3.7` |
| D-7 | Invariancia DSP/acústica estricta (`0` cambios DSP/STFT/máscaras/ganancias/polaridad) | **INVARIANTE OBLIGATORIA (`§6`)**; `UNKNOWN` como prueba ejecutada |
| D-8 | Comportamiento exacto de `soundfile`/`libsndfile` (incl. FLAC por fd) en Termux/Android | **`UNKNOWN` CONSERVADO (`§3.3`)** |
| D-9..D-12 | **Alcance de `single_pair` en `Hardened` (`H L140, L1622, L2291–2294`)** | **PENDIENTE DE DECISIÓN EXPLÍCITA (`§4`)**; regresión B.6 **NO EJECUTADA** (`D-16` pendiente) |
| D-13 | Ningún modo habilitado puede eludir `SR-EI-1` ampliado | **ADJUDICACIÓN (`D-13` + `§3.4`)** |
| D-14..D-16 | Firma final de `GuiaHandle`, textos finales y autorización de pruebas dinámicas | **PENDIENTE** (`0` ejecución en esta fase) |
| D-17 | Retiro total de `mm._mmap.close()` / cierre manual de `mmap` y no uso de `gc.collect()` como garantía (`§3.1`); **supresión de `5bis` destructivo bajo `18D` (`§3.2`)** | **ADJUDICACIÓN OBLIGATORIA (`§3.1`, `§3.2`)** (`LS L1283–1306` y `H L1994–2000` pendientes de código) |
| D-18 | Observación de `/proc/self/fd` y `/proc/self/maps` por `(st_dev, st_ino)` sin ignorar errores (`error ⇒ UNKNOWN`, nunca ausencia) | **ADJUDICACIÓN OBLIGATORIA (`§3.5`)** (`LS L1063–1127` pendiente de código; ejecución en motor/Termux = `UNKNOWN`) |
| D-19 | `fd_padre` protege sólo el componente final relativo al padre anclado, no la cadena desde `/`; **`D-19` NO es requisito universal obligatorio sin justificación adicional** | **ADJUDICACIÓN OBLIGATORIA (`§3.6`)** |
| D-20 | Límites de interrupciones y terminación (`SIGKILL`/`SIGSEGV`/`SIGBUS`/energía sin promesa; `SIGTERM` fuera de garantía; 2.º `SIGINT` en aborto incierto; sin `SIGKILL` automático como prueba) | **ADJUDICACIÓN OBLIGATORIA (`§3.7`)** |
| D-21 | Ledger completo (`write_pngs`, `np.load(..., mmap_mode="r")`, vistas, pre-registro y fijación inicial de `__file__`/`manifest_path`/spec) y separación estricta `Hardened` / `EVO` / `MQR` | **ADJUDICACIÓN OBLIGATORIA (`§3.8`, `§4`)** |

## E. Separación obligatoria por motor — Prohibición de extrapolación cruzada (`[CDC-6G.1 §4]`)

Este documento técnico complementario está diseñado **exclusivamente para `Hardened`** (`MOTOR_SEP_SDV-SDI_v3.1.1_Hardened_Final.py`, SHA-256 `a4c157e7607f52a229cb35506ca9c5a57b86d30a6da179fec59ad7df445c416a`). Conforme a `§4`:
1. **`Hardened`:** candidato principal de consolidación para `full_processing`, dejando **pendiente la decisión de alcance sobre `single_pair`**, y cubriendo documentalmente guías por ruta (`probe_file` `H L355–422` llamadas `H L1522–1523`, `analyze_alignment` `H L739–743` llamada `H L1570`, `analyze_guide_scale` `H L778–820` `sf.SoundFile` guías `H L785` llamada `H L1590`, `handles` `H L1695–1698`), cierres de 5 estados, `locals().get(...)` (`H L2004–2057`) y mapeos auxiliares de `write_pngs` (`H L2193, L2196`).
2. **`EVO` (`MOTOR_SEP_SDV-SDI_EVO.py`, SHA-256 `25ababfa4a177e46ce93460d937045795f8f2b0c75241d9b7ba71a8889f0e1e1`, `2440` líneas):** **mantiene adjudicación propia e independiente; NO hereda automáticamente nada de `Hardened`** (posee `analyze_guide_scale` en `E L773–820` con apertura de guías por ruta en `E L780` y decisión aritmética de polaridad sin apertura de archivos en `E L807–817`, suite `[INJERTO 1]` en `E L1495–1557`, `run_experiment` en `E L1559`, llamadas propias en `E L1635, L1655, L1767–1768, L1991–1993, L2095, L2105–2111, L2193–2194, L2304` y su propia evaluación de riesgo).
3. **`MQR` (`sdv_sdi_mqr_engine.py`, SHA-256 `0c6a6d32b3702d87c2e5be52edb16a58b9c2fa56aa2dbd39a7c37c2fe789d372`, `3840` líneas):** **mantiene adjudicación propia e independiente**, con diferencias estructurales específicas verificadas en `4fb51f0a66afe362423d43634d35a6f1b838ca1c`: (a) ventana de registro tardío de `hmix` abierto en `M L2549` y registrado en `ctx["_mix_handle_6g1"]` recién en `M L2557`; (b) apertura incondicional de `open_memmap` en `M L2462–2486` **también en modo `single_file`** (`full_mode` en `M L2457`); (c) `masks/` **permanente** por diseño (nunca se borra, `R-04`); (d) cierre acreditado `close_tee()` **antes de publicar** en `M L2829` (previo a `_publicar_dir_6g1` en `M L2838`); (e) `write_pngs` (`M L3618–3676`, llamada en `M L2778`) que ejecuta `arr = np.load(..., mmap_mode="r")` (`M L3629`) + `a = np.asarray(arr, dtype=np.float32)` (`M L3630`, que sobre `float32` conserva vista sobre el `memmap`) + slice `a[::step_r, ::step_c]` (`M L3633`) y captura `Exception` degradando a `[WARN]` (`M L3674–3676`); y (f) diferencias de ledger/aborto (`ctx["_recursos_6g1"]` con `.pop("memmaps", None)` en `M L2719` antes de `runner.close()` en `M L2724`, bucle `M L2723–2725`; `spec_sha256` leído por ruta en `M L3819`, y ausencia de `engine_sha256`/`manifest_sha256` en `M L2914–2922`).

## Declaración expresa y condición final

Consolidación documental correctiva sobre `4fb51f0a66afe362423d43634d35a6f1b838ca1c`: **cero modificaciones en motores Python ni auxiliares Python (`lectura_segura_6g1.py`, `wav_integridad_6f.py`, `audio_integridad_6g.py`, `atribucion_6f.py`); cero ejecución de motores, pruebas o subprocesos; cero cambios DSP; cero `UNKNOWN` convertido en `PASS`**. Todos los puntos que requieren modificar código quedan detenidos y registrados como pendientes de código.

`CORRECCIÓN DOCUMENTAL PREPARADA — PENDIENTE DE AUDITORÍA INDEPENDIENTE`

