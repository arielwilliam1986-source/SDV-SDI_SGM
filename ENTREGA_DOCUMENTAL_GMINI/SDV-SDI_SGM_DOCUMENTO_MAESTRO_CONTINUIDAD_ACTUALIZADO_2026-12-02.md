# SDV-SDI_SGM --- DOCUMENTO MAESTRO DE CONTINUIDAD TÉCNICA

## Respaldo para migración a un nuevo proyecto de ChatGPT

**Fecha de actualización:** 2 de diciembre de 2026  
**Documento base:** versión del 28 de noviembre de 2026 (`SDV-SDI_SGM_DOCUMENTO_MAESTRO_CONTINUIDAD_ACTUALIZADO_2026-11-28.md`), a su vez basada en el corte original del 24 de noviembre de 2026; ambas se conservan íntegras como historial (secciones 0–21) y se complementan con las secciones 22–27.  
**Proyecto:** `SDV-SDI_SGM`\
**Repositorio oficial:**
https://github.com/arielwilliam1986-source/SDV-SDI_SGM\
**Rama oficial:** `main`\
**Responsable de continuidad y adjudicación técnica:** Cris (ChatGPT)\
**Agente ejecutor externo:** Arena\
**Estado general:** investigación y diseño de seguridad avanzados;
integración en producción NO autorizada.



> **AVISO DE PRECEDENCIA — ACTUALIZACIÓN 02-12-2026**
>
> Este documento conserva íntegro el contenido de la versión del 28-11-2026 (secciones 0–21) como registro
> histórico. Se actualizaron los metadatos de cabecera y se incorporó este aviso de precedencia
> correspondiente al 02-12-2026. Para el estado
> operativo vigente prevalecen las secciones **22–27** añadidas en esta actualización. Todo lo anterior
> (incluidas las referencias a PR, ramas, commits, próximos pasos y estados de colaboradores) debe
> contrastarse con las secciones nuevas y con GitHub antes de utilizarse como estado actual.
>
> **Horizonte del proyecto (sin cambios):** obtener los stems **SDV** y **SDI** desde el Mix original,
> preservando el dominio fuente, la identidad tímbrica, la dinámica y la información estéreo. Los stems
> externos son referencias y guías analíticas, no la salida final. **Ningún motor ha sido declarado ganador.**

> **AVISO DE PRECEDENCIA — ACTUALIZACIÓN 28-11-2026**
>
> Este documento conserva las secciones originales como registro histórico. Para el estado operativo vigente, prevalecen las secciones **17–21** añadidas en esta actualización. En particular, las referencias antiguas a PR #2/#3, ramas, commits, próximos pasos R5-B y estados de colaboradores no deben utilizarse como estado actual sin contrastarlas con las secciones nuevas y GitHub.
>
> **Horizonte del proyecto:** desarrollar, evaluar y validar los motores de extracción de los stems **SDV** (Source Domain Vocals) y **SDI** (Source Domain Instrumental), manteniendo el Mix original como dominio fuente. Las auditorías de seguridad y gestión de recursos son habilitadores de ese objetivo, no el objetivo final.

------------------------------------------------------------------------

# 0. INSTRUCCIONES PARA EL NUEVO PROYECTO

Este documento es la fuente de continuidad de la conversación anterior.
Al comenzar un nuevo proyecto, adjuntar este Markdown y pedir a Cris que
lo lea completo antes de proponer acciones.

Cris debe continuar como auditor y coordinador técnico independiente.
Arena ejecuta las tareas autorizadas y publica evidencia en GitHub. El
usuario actúa como intermediario entre Cris y Arena.

## Reglas de trabajo obligatorias

1.  No dar por completada una tarea porque Arena lo afirme: contrastar
    commits, padres, ramas, archivos, informes y código cuando sea
    posible.
2.  Separar siempre:
    -   hechos observados;
    -   afirmaciones del informe de Arena;
    -   deducciones técnicas;
    -   hipótesis;
    -   UNKNOWN;
    -   adjudicaciones de Cris.
3.  No inventar pruebas, resultados, hashes, identidades ni relaciones
    Git.
4.  Una prueba sintética no demuestra automáticamente comportamiento de
    un motor real.
5.  Una auditoría estática no equivale a una validación empírica.
6.  No interpretar `FAIL=0` como seguridad demostrada si existen UNKNOWN
    o fallos históricos.
7.  No elevar UNKNOWN a PASS por conveniencia.
8.  Toda autorización debe delimitar rama, padre directo, archivos
    permitidos, alcance, prohibiciones y condición de parada.
9.  No asumir que Arena recibió o ejecutó una instrucción hasta que el
    usuario comparta su respuesta.
10. Cris no tiene comunicación directa con Arena: las instrucciones se
    entregan al usuario en un WritingBlock listo para copiar.
11. No hacer merge, cherry-pick, rebase, reset, force push ni
    integración a `main` sin autorización explícita y específica.
12. Mantener las fuentes originales, respaldos y archivos locales del
    usuario intactos salvo autorización expresa.

El usuario delegó las decisiones técnicas en Cris y pidió que Cris tome
las decisiones necesarias, deteniéndose si el usuario detecta algo que
no le convence. Esto no elimina la necesidad de autorización específica
para cambios de producción, integración, audio real o acciones
irreversibles.

------------------------------------------------------------------------

# 1. ROLES Y RESPONSABILIDADES

## Cris

-   Continuidad técnica y memoria de decisiones.
-   Auditoría independiente de informes, código y GitHub.
-   Diseño de pruebas y criterios de aceptación.
-   Adjudicación PASS / FAIL / UNKNOWN.
-   Determinar el siguiente paso y redactar autorizaciones precisas para
    Arena.
-   No afirmar verificaciones que no haya realizado.

## Arena

-   Inspección, diagnóstico, diseño o implementación únicamente dentro
    del alcance autorizado.
-   Publicación de informes y cambios en la rama autorizada.
-   Debe detenerse al completar la tarea solicitada.
-   Sus informes son evidencia declarada por Arena, no verificación
    independiente automática.

## Usuario

-   Intermediario entre Cris y Arena.
-   Comparte instrucciones y devuelve informes/salidas.
-   Puede detener el proceso si algo no le convence.

## Z.ai

-   Colaborador de investigación y auditoría estática en etapas
    anteriores.
-   Su cuota diaria estaba agotada; no contar con su disponibilidad
    salvo confirmación posterior.

------------------------------------------------------------------------

# 2. REPOSITORIO OFICIAL Y ESTADO LOCAL RECUPERADO

## Repositorio

-   Nombre exacto: `arielwilliam1986-source/SDV-SDI_SGM`
-   URL: https://github.com/arielwilliam1986-source/SDV-SDI_SGM
-   Rama fuente oficial: `main`
-   Commit `main` observado durante recuperación local:
    `b64f15ae8b28e46eef3c024dc62c85fe27c69494`
-   PR #2 permanece abierto y no fusionado.
-   PR #2 contiene `AGENTS.md`, reglamento general de agentes v1.1,
    pendiente de revisión/integración. No fusionar sin autorización.

## Recuperación en Termux completada

Se detectó que el error:
`fatal: not a git repository (or any of the parent directories): .git`
se debía a que el usuario estaba fuera de un worktree Git. No indicaba
una caída de GitHub.

Se creó una clonación limpia e independiente:

`$HOME/SDV-SDI_SGM`

Verificaciones realizadas: - raíz:
`/data/data/com.termux/files/home/SDV-SDI_SGM` - `origin`:
`https://github.com/arielwilliam1986-source/SDV-SDI_SGM.git` - rama
inicial: `main` - HEAD inicial: `b64f15a` - `main...origin/main`, árbol
limpio. - `git fetch origin --prune` correcto. - Se descubrieron las
ramas remotas de Arena.

Se creó rama local de seguimiento:

-   Rama local activa: `arena-d18-local`
-   Rama remota seguida: `origin/arena/9a32cda8-sdv-sdi-sgm`
-   HEAD local/remoto observado:
    `ac82b6c3cc46f6f5202c1a14c4aa70c7a67c87e2`
-   Estado limpio: `arena-d18-local...origin/arena/9a32cda8-sdv-sdi-sgm`

`main` quedó intacta en `b64f15a`.

Ramas remotas vistas en Termux tras `fetch`: -
`origin/arena/20d905c7-sdv-sdi-sgm` -
`origin/arena/441a4bf8-sdv-sdi-sgm` -
`origin/arena/532e54a0-sdv-sdi-sgm` -
`origin/arena/89d5c189-sdv-sdi-sgm` -
`origin/arena/91ec2615-sdv-sdi-sgm` -
`origin/arena/9a32cda8-sdv-sdi-sgm` -
`origin/arena/9ce94b15-sdv-sdi-sgm` -
`origin/arena/audioinput-diag-etapa2` -
`origin/arena/ba75a3d5-sdv-sdi-sgm` -
`origin/arena/c7719286-sdv-sdi-sgm` -
`origin/arena/f1c5739f-sdv-sdi-sgm` -
`origin/audioinput-diag-publication` - `origin/main`

La rama `arena/9a32cda8-sdv-sdi-sgm` tiene HEAD `ac82b6c3...`; su padre
directo es `e412d561...`. Termux confirmó que el commit R5 es ancestro
de esa rama.

## Copias locales antiguas preservadas

No son worktrees Git y no deben convertirse en repositorios con
`git init` ni sobrescribirse sin análisis:

-   `~/motor_sdv`
-   `~/SGM_Tools`
-   `~/SGM_Tools_v2_backup`
-   `~/SGM_Tools_backup`
-   `~/sgm_project_v6` (contenido no equivalente al repositorio de
    motores)

Comparaciones Git blob realizadas: -
`~/SGM_Tools/MOTOR_SEP_SDV-SDI_v3.py` coincide exactamente con blob
oficial `72a75f33fc391ae4d9093e2a21b9debfcebdde13`. -
`~/SGM_Tools/mix_delta.py` coincide exactamente con
`cb6e4b75d48781656ad032c8c86e7a3c38d88f8f`. -
`~/SGM_Tools/orquestador_maestro.py` coincide exactamente con
`0cb3c13b4b179ebb265de4466a60dc10d1253baa`. -
`~/motor_sdv/sdv_sdi_mqr_engine.py.bak` difiere de la versión oficial
examinada; no implica por sí mismo corrupción. -
`~/motor_sdv/sdv_sdi_mqr_engine.py` local:
`21ded35df45ef47d83123afec2d8e02cb71788ed`, diferente de blob oficial
conocido `a223b51e380756dc7e41751ed9b3bf01810bdb7c`. -
`~/motor_sdv/mqr_sdi_substem_engine.py`:
`d7577463cb6aafe9a4eaf2d559fc0147069eac89`; no se identificó equivalente
en `main`. - `~/SGM_Tools/preflight_audit.py`:
`cfcb7b7a42c295d8602df5a9b1fc8d7e0c474e29`, diferente de blob oficial
identificado en `main` (`1110e5529ae20fc30568e80ac69b2a807499d58a`) en
una ruta de proyecto; comprobar ruta exacta antes de concluir que se
trata de divergencia del mismo archivo. - `null_test.py` y
`custom_reverb_math.py` locales tienen hashes, pero no se estableció
contraparte oficial exacta en `main`. - No reemplazar los archivos
locales divergentes con los del repositorio. Preservar variantes y
comparar con contexto antes de decidir.

------------------------------------------------------------------------

# 3. REGLAS DSP, AUDIO Y SEGURIDAD

Protección estricta: no modificar sin autorización explícita: - STFT /
ISTFT; - FFT; - hop; - chunking; - máscaras; - fórmulas SDV / SDI; -
consensus; - power / epsilon; - smoothing; - reconstrucción; -
ganancias; - polaridad; - separación o alineación; - parámetros DSP.

No añadir sin autorización: - normalización; - resampling; -
truncamiento; - downmix; - conversión de canales; - autoalineación; -
corrección automática de ganancia/polaridad; - limitación; - EQ; -
dither.

Requisitos y filosofía: - Estéreo completo obligatorio; métricas mono
solo auxiliares. - El Mix original es la referencia fundamental. - Stems
MVSEP pueden orientar, no reemplazar indiscriminadamente el Mix. -
Prioridad: naturalidad, fidelidad al Mix, dinámica, transitorios,
estéreo, timbre y mínima intervención. - Métricas son diagnósticas; la
decisión final perceptual corresponde al usuario. - Arquitecturas A/B/C
son líneas de investigación, sin ganadora adjudicada.

------------------------------------------------------------------------

# 4. ESTADO DE 6G.1 --- CORRECCIÓN DE LECTURA SEGURA DEL MIX

**6G.1 continúa OPEN.** No se ha autorizado integración, implementación
de producción, ejecución con audio real ni Android/Termux.

Referencia histórica de motores: -
`9fedc5b223444e73955d2b899b6a434b0f5c670e`

Riesgos históricos reproducidos: - sustitución de directorios; -
redirección de escrituras; - artefactos incompletos; - symlinks; -
aborto reabriendo ruta nominal; - carreras de archivos; - cierre de
recursos; - otros casos de TOCTOU.

Diseños PDA-1, EA, C/D, E1, F1 y G1 aceptados solo en alcances expresos,
como prototipos o arquitectura de referencia, no como integración de
producción.

G1 limitado a `analysis.json` y `mix SDV.wav` para Hardened/EVO. No
ampliado a MQR.

Distinciones fundamentales: - Identidad de directorio: `fstat(fd_pub)`
comparado con identidad acreditada `(dev, ino)`. - Identidad de archivo
abierto: regular/no symlink/euid; no demuestra integridad de
contenido. - Integridad: hash independiente. - Un proceso del mismo UID
puede modificar contenido incluso si el descriptor y el inode permanecen
iguales. Sin hash independiente, clasificar como lectura anclada, no
como contenido inmutable. - Registry/hash bajo el mismo UID también
puede ser manipulable. - Escrituras simultáneas generalmente no
detectables con los mecanismos descritos.

MQR tiene relectura de `analysis.json` post-publicación (T7), que
requiere lectura anclada y attestation `(dev, ino)`. G1 no cubre
automáticamente archivos MQR `SDV.wav`/`SDI.wav`.

------------------------------------------------------------------------

# 5. RG-FLOW Y BASELINE HARDENED

Commits relevantes: - Auditoría estática por motor:
`28b91187dda1bd79b701970fdede87641044acae` - Rectificaciones A/B/C:
`504e2b9c6d35c1fb24b979c75aab0bec1ccb52a3` - Última adjudicación RG-FLOW
diseño: `92b7c0829978945a90fc082c8b0db43f8a8e534f`

Matriz: - FLOW-1..4: Hardened sin adaptación, inicialmente. - EVO:
verificación empírica de receta pendiente. - MQR: todo bloqueado por
R-14-MQR. - FLOW-5..8: bloqueados por falta de
autorización/dependencias. - FLOW-6-MQR/T7: bloqueado sin attestation
desde `run_experiment`. - R-12 PNG opcional no bloquea flujos
obligatorios. - Integración de motores, ejecución RG-FLOW e integración
a `main` no autorizadas.

Ejecución autorizada RG-FLOW-1..4 Hardened, fixtures sintéticos: -
Commit: `292274b28dd4bef4b68055d5f0d1869c0aa0a02f` - Padre directo:
`92b7c0829978945a90fc082c8b0db43f8a8e534f` - FLOW-1 PASS. - FLOW-2
PASS. - FLOW-3 PASS. - FLOW-4 UNKNOWN como seguridad; D1 y C
reproducidos. - FLOW-4 a1: swap durante procesamiento, rc=2, excepción
LibsndfileError en ruta nominal, no ABORT en ambos árboles; fail-closed
pero D1. - a2 post-publicación rc=0 y `_partial` recreado en árbol
atacante. - b inyección entry final: rc=0, symlink `analysis.json` a
impostor, conjunto mixto; C demostrado. - F1/F2/F3 baselines aceptadas;
F4 solo caracterización insegura.

------------------------------------------------------------------------

# 6. PLAN HARDENED FLOW-1..4 --- CONSOLIDACIÓN DOCUMENTAL

Secuencia de commits: - `cea6652893b3f790b3c47aaab430ef99554c9d00`: plan
inicial P-01..P-09, solo documentos. -
`d7ed220c2c6a1680ece978afaaf242e0a132b965`: rectificación A-D. -
`fc399ece21d59bfe598c3c4058f59ced999f31bd`: consolidación v2.1. -
`84fa356d8261c9be7c4d57783f389898f522bc1b`: v2.2. -
`372a1ce96c6c0933831ace4ecd425d1587c3d6fe`: correcciones. -
`22748622830d1579d7814c51b1f048c58b121110`: plan v2.3.

Plan v2.3 aceptado como diseño consolidado, sin autorización de
implementación.

Hallazgos corregidos: A. Cerrar writers/memmaps/readers ANTES del gate,
conservando anchors. B. Evitar crear archivo, cerrar y reabrir por ruta;
usar FD-passthrough o alternativa documentada por biblioteca. C.
Subdirectorios mediante descriptors anclados. D. `renameat2` con `dirfd`
no garantiza identidad del origen; `RENAME_NOREPLACE` + `fstat`
post-rename de `fd_pub` comparado con `I_run`; fail closed. Límites
same-UID explícitos.

Matriz de obligatoriedad: - `full_processing` solamente. -
`analysis.json`, `analysis.txt`, `engine_log.txt`,
`input_integrity_6g.json`, WAVs SDV/SDI con nombre dinámico:
obligatorios. - `masks/` provisional, prohibido publicado; limpieza
post-rename obligatoria para EXIT_OK. - `masks/*.npy` condicionales con
`--png` o `--keep-masks`. - `png/` y dos PNG condicionales con `--png` y
Matplotlib disponible. - `candidates/` exacto dos niveles solo con
`--write-all-candidates`. - Extras no previstos prohibidos. - R-13
(subdirectorios a dos niveles) seguía pendiente de validación real. -
R-35 incluido en v2.3.

P-08 ciclo: 1. terminar escrituras; 2. cerrar/acreditar writers WAV,
memmaps, readers, Tee y FDs; 3. retener `fd_run`, `fd_padre`,
`fd_masks`, `fd_candidates` y descriptores de grupos; 4. gate 1; 5.
publicar; 6. limpiar `masks/` mediante descriptors; 7. gate 2; 8. cerrar
descriptors en orden inverso; 9. EXIT_OK.

Plan v2.3 aceptado documentalmente. No se implementó.

------------------------------------------------------------------------

# 7. FEASIBILITY-1 --- VALIDACIÓN AISLADA DE MECANISMOS

Autorizada como experimentación aislada con fixtures sintéticos, no
producción.

Padre obligatorio: `22748622830d1579d7814c51b1f048c58b121110`. Rama
original de Arena: `arena/f1c5739f-sdv-sdi-sgm`.

Alcance: - F1: R-13 recorrido de candidatos a dos niveles por dirfd. -
F2: procfs `/proc/self/fd/`, comportamiento y alternativa. - F3:
soundfile 0.13.1 `sf_open_fd`/`closefd=False`; NumPy 1.26.4 memmap. -
F4: limpieza masks mediante FD relativo. - F5: Linux `renameat2`,
`RENAME_NOREPLACE`, colisiones y sustitución. - F6: ciclo de vida y
cierre de recursos.

Primera ejecución: - Commit `a94f50793dfa97bb7074bb3e20fe2d42c3306596`,
padre directo `227486...`. - Dos archivos nuevos: arnés e informe. -
Arena reportó F1-F6 PASS, pero Cris detectó defectos metodológicos en
agregación, ledger, ausencia real de procfs, cleanup nominal y
comparación de muestras.

R1: - Commit `71d928bbf3a7ee9ebed92a94da005d120ed42de7`, padre
`a94f507...`. - Corregía agregación, ledger, alternativa procfs,
muestras y cleanup. - Cris detectó precedencia UNKNOWN antes de FAIL,
aperturas negativas no registradas y rama renameat2 no disponible mal
gestionada.

R2: - Commit `ef90a45ceeeaa02be0c1d1a9f647a9490219e0cf`, padre
`71d928bb...`. - Cris auditó y aceptó FEASIBILITY-1-R2 como validación
empírica aislada F1-F6 en el entorno Linux documentado. - Reportó 48/48
obligatorias, sin fugas observadas, dos corridas equivalentes. -
Evidencia aceptada solo para el entorno aislado descrito. -
Limitaciones: R-13 real motor, R-15 performance, hash G1,
Android/Termux, procfs realmente ausente y renameat2 realmente ausente.

No implica integración ni autorización de motores.

------------------------------------------------------------------------

# 8. AUDITORÍA ESTÁTICA DEL MOTOR HARDENED Y DISEÑO COMPLEMENTARIO

Auditoría estática: - Commit de informe:
`2438559092c1970b99c069987cc30dad9ab0d689`, padre `ef90a45...`. -
Complemento de adjudicación: `1b9f5be554860d36ab274bf23514bfe8de380d93`,
padre `243855...`. - Diseño técnico complementario:
`981c29c29367b2f4ec3928f9d3fadd930edb5eb0`, padre `1b9f5be...`. -
Rectificación v2: `30b2b0aebdd46480aee30a3f5e6e86cac1447052`. - v3:
`f7450b9d0220a947692154507d02e6ccc986cb9d`. - v4:
`4feccd86806202eb723461287fa60da3a71f3654`. - v5:
`e4eec2e9283b6b9551ca09ead03af99d185803f8`. - Adjudicación final v1:
`739877abdadb4e523ba8b9762d5e9dcb48a2dae7`. - Adjudicación final v2:
`15b0b82f8a066a74f514df3d505fe70748b8d744`.

Correspondencia estática encontró P-01..P-09 no integrados en el motor
real: - `create_run_dir()` devuelve rutas y cierra descriptors de
acreditación; diseño requiere conservar `fd_run`/`fd_padre`. -
`CandidateRunner` entrega paths a `sf.SoundFile`; diseño requiere FD
passthrough. - `_open_memmap()` abre por paths; diseño requiere anchors
y estrategia validada. - `post_wav_identity()` reabre WAVs por paths. -
Informes JSON/TXT escritos por paths. - `publicar_dir_6g1()` usa paths
absolutos, `_AT_FDCWD`, sin acreditación `fd_pub`. - `shutil.rmtree()`
limpia masks por path y advierte si falla. - Memmaps liberados por
referencias (`del mm`) sin cierre explícito inequívoco. - Inputs guía
reabiertos por path tras `probe_file`, sin continuidad de identidad.

Adjudicaciones: - P-01..P-09 y FLOW-1..4 aplican solo a
`full_processing`; `single_pair` excluido de los gates P-01..P-09. -
SR-EI-1 (identidad de entradas guía) aplica tanto a `full_processing`
como a `single_pair`: reapertura controlada, `fstat`, comparar
`(dev,ino)` con FileInfo, fail-closed, entregar mismo descriptor a
soundfile. - SR-EI-1 propuesto, no integrado. - Mecanismo técnico
propuesto: `sf.SoundFile(fd, mode="r", closefd=False)` con soundfile
0.13.1; no confundir con prueba del motor. - `GuiaHandle` propuesto;
cerrar reader y FD independientemente incluso si el cierre reader falla;
conservar primer error. - Identidad del inode no garantiza contenido
inmutable frente a mismo UID. - FLAC vía FD UNKNOWN. - D-16: regresión
comparativa de `single_pair` pendiente de autorización. - D-18:
acreditación de identidad de mapping real pendiente. - D-19: traversal
de componentes de path y symlink purity propuesta, no adjudicada como
obligatoria. - Alternativas memmap A/B/C propuestas, no validadas en
motor. - `/proc/self/maps` debe parsear `dev` comparable con `st_dev`. -
No-leak single_pair UNKNOWN. - Android/Termux no validado.

Diseño de preintegración cerrado documentalmente. No es permiso para
implementar.

------------------------------------------------------------------------

# 9. FEASIBILITY-D18 --- INVESTIGACIÓN DE NUMPY.MEMMAP Y /proc/self/maps

## 9.1 D18 inicial

Autorización: solo arnés aislado y fixtures sintéticos. No tocar motores
ni ejecutar audio real/Android.

Commit: - `91ebfd0358db1796373320bf4818b377ea9eddf0` - Padre directo:
`15b0b82...` - Dos archivos nuevos: arnés D18 y reporte.

Resultado reportado por Arena: - 22 PASS, 1 FAIL, 2 UNKNOWN (25
pruebas). - C5 FAIL: `_mmap.close()` con array NumPy vivo causó SIGSEGV
(`rc=-11`) reproducido según el informe. - E1/E2 UNKNOWN: procfs
ausente/ilegible simulado. - E5 PermissionError al leer
`/proc/1/maps`. - Cris encontró que el informe afirmaba tres
reproducciones C5, pero el arnés inicial solo ejecutaba un subproceso;
también encontró problemas en comprobación de offset, OpenRecorder y
parser de maps.

## 9.2 D18-R1

Commit: - `b4eee7d5bd6620d58643e6a6627943a24687c037` - Padre:
`91ebfd...` - Dos archivos modificados.

Correcciones: - C8 verifica offset compartido con `lseek`. -
OpenRecorder corregido para `builtins.open`. - C5 ejecutado en tres
subprocesos independientes; SIGSEGV 3/3 según informe. - Parser verifica
líneas no interpretables y no acredita sweep incompleto.

Resultado: - 24 PASS, 1 FAIL, 2 UNKNOWN, 27 pruebas. - Cris aceptó las
correcciones, pero C5 permanece FAIL histórico.

## 9.3 D18-R2 --- ciclo de vida seguro de numpy.memmap

Commit: - `f206980f9279e5793756496b2ceb563d92859b30` - Padre directo:
`b4eee7d...` - Dos archivos nuevos.

Resultados reportados: - 16 PASS, 0 FAIL, 3 UNKNOWN, 19 pruebas; global
UNKNOWN. - A1-A6 PASS: liberar referencias raíz, slices, views,
contenedores y referencias exportadas. - B1-B5 PASS, B6 UNKNOWN:
referencia externa retenida. - A/B/C: alternativas de ownership; A y C
conservan FD motor, B no ofrece las mismas garantías. - D1/D2 UNKNOWN
con referencias retenidas. - `gc.collect()` observación de CPython
3.11.2 / NumPy 1.26.4, no garantía universal. - El cierre del mmap
ocurre al finalizar referencias y finalizador; no llamar `_mmap.close()`
con arrays vivos. - C5 histórico FAIL preservado.

Cris encontró que `count_maps()` descartaba líneas no parseadas y
`fds_with_identity()` ignoraba errores de inspección de `/proc/self/fd`.

## 9.4 D18-R2-R1

Commit: - `709991589255239208340d0db6907d1cbb91609e` - Padre:
`f206980...` - Dos archivos modificados. - Se corrigió parsing de maps y
registro de errores de descriptores. - Resultado reportado: 12 PASS, 13
UNKNOWN (25 subpruebas), global UNKNOWN. - Los `fd3`/ghosts generaron
UNKNOWN en vez de ignorarse. - Cris encontró que `os.listdir(fd_dir)`
podía escapar de la captura y faltaba clasificación detallada de
errores.

## 9.5 D18-R2-R2

Commit: - `66978202fb6f9211d71b6114614ae38254adac6a` - Padre:
`7099915...` - Dos archivos modificados. - Resultado reportado: 18 PASS,
0 FAIL, 16 UNKNOWN, 34 subpruebas, global UNKNOWN. - Cris detectó
errores de clasificación de ENOENT/fdinfo, tests que no validaban el
resultado que afirmaban y uso de path en vez de descriptor relativo.

## 9.6 D18-R2-R3

Commit: - `03422d6b69b83b590cead24e6aaba9c9c46c1e23` - Padre:
`6697820...` - Dos archivos modificados. - Resultado reportado: 18 PASS,
0 FAIL, 17 UNKNOWN, 35 subpruebas. - Se corrigió propagación UNKNOWN,
clasificación conservadora de ENOENT+fdinfo ausente como UNKNOWN_CAUSE y
se ejecutaron escenarios A/B/C reales para propagación con inventario
incompleto/completo. - Cris encontró que el cierre final de dirfd podía
fallar silenciosamente y que la inspección no estaba anclada realmente.

## 9.7 D18-R2-R4

Commit: - `e412d561b50cf358d21609d76646fc4a361cd0fb` - Padre:
`03422d6...` - Dos archivos modificados. - Resultado reportado: 20 PASS,
0 FAIL, 17 UNKNOWN, 37 subpruebas. - R4-B aceptado:
`os.stat(name, dir_fd=dirfd)` para inspección anclada; modo path
explícitamente no anclado. - R4-A parcialmente aceptado: cierre tras
error de listdir; pero el cierre final normal todavía podía descartar
silenciosamente un error. - Cris pidió R5.

## 9.8 D18-R2-R5 --- estado actual

Commit: - **`ac82b6c3cc46f6f5202c1a14c4aa70c7a67c87e2`** - Padre
directo: `e412d561b50cf358d21609d76646fc4a361cd0fb` - Rama:
`arena/9a32cda8-sdv-sdi-sgm` - Exactamente dos archivos modificados: -
`ETAPA_6G1_CORRECCION_LECTURA_SEGURA/scripts/arnes_feasibility_d18_r2_numpy_6g1.py` -
`INFORME_FEASIBILITY_D18_R2_NUMPY_6G1.md` - GitHub compare verificado:
un commit ahead, dos archivos, sin motores. - Termux confirmó HEAD
exacto y que R5 es ancestro de la rama. - SHA-256 reportados por
Arena: - arnés:
`c4c4c5307e80505935b6ae3506eb69045c8583e97ac85013050362f95e3275d7` -
informe:
`f3f0bb9d8f800b8e1e26e4dd6b39f943246211f29324963c61001eafc8cb2786` Cris
no recalculó esos hashes de forma independiente.

### R5-A: implementación inspeccionada

En `fds_with_identity()`: - El inventario se construye como
`FdInventory(matched, errors, complete, dirfd, enum_mode)`. - En
`finally`, se intenta `os.close(dirfd)`. - Si `close()` falla, se agrega
registro con fase `cierre`, descriptor, tipo, errno, contexto y nota. -
`complete=False`. - Se modifica `inv.complete=False`. - No se reintenta
`close()` a ciegas. - No se afirma que descriptor quedó cerrado.

La implementación inspeccionada parece coherente para el manejo del
fallo final de cierre. R5-A aceptado técnicamente, sujeto a completar la
adjudicación de extremo a extremo.

### R5-B: prueba R2-C13

Arena reporta que fuerza `OSError(EBADF)` en el `os.close(dirfd)` del
`finally` después de enumeración e inspección correctas.

Verifica: 1. modo `dirfd`; 2. cierre intentado; 3. error registrado con
contexto; 4. `complete=False`; 5. controlador dependiente UNKNOWN; 6. no
se afirma PASS ni cierre efectivo; 7. diferencia respecto de R2-C11.

**Hallazgo metodológico de Cris:** en el código R2-C13, P5 no ejecuta el
controlador real. Calcula el resultado directamente:
`v_contr = "UNKNOWN" if not inv.complete else "PASS"`. Por tanto P5 no
prueba propagación de extremo a extremo; solo reproduce la regla
esperada dentro de la propia prueba.

R2-C10 sí ejecuta escenarios A/B/C reales (`test_a1`, `test_b1`,
`test_b5`, `test_c_b`) con inventario simulado completo/incompleto y
comprueba que producen UNKNOWN cuando `complete=False`. Pero R2-C10 no
inyecta un fallo real de `close()` dentro de esos escenarios. No
sustituye la prueba específica R5 de cierre final.

### R5-C: regresión y conteos

Informe Arena: - PASS=21 - FAIL=0 - UNKNOWN=17 - Total=38 subpruebas -
Veredicto global: UNKNOWN (precedencia FAIL \> UNKNOWN \> PASS).

PASS:
`A2,A3,A4,A5,A6,B3,B4,D3,D4,R2-C1,R2-C4,R2-C6,R2-C7,R2-C9,R2-C10,R2-C11,R2-C12,R2-C13,R1-A1,R1-A2,R1-B1`

UNKNOWN:
`A1,B1,B2,B5,B6,C-A,C-B,C-C,D1,D2,R2-C2,R2-C3,R2-C5,R2-C8,R1-A3,R1-A4,R1-B2`

Los 37 escenarios anteriores conservan sus veredictos; R5 agrega R2-C13
PASS.

C5 histórico SIGSEGV 3/3 se conserva como FAIL y no se reejecuta. No se
fuerza `_mmap.close()` con referencias vivas. No se promete garantía
universal de `gc.collect()`.

### Adjudicación actual de Cris

-   R5-A: **aceptada técnicamente** según código inspeccionado.
-   R5-B: **parcialmente aceptada**; P1-P4/P6-P7 son evidencia útil,
    pero P5 no ejecuta controlador real.
-   R5-C: regresión aceptada según informe y trazabilidad, con las
    limitaciones declaradas; Cris no reprodujo localmente la ejecución
    completa.
-   R5: **parcialmente aceptado; no cerrado**.
-   FEASIBILITY-D18: **global UNKNOWN** en D18-R2. C5 permanece como
    FAIL histórico de D18-R1.
-   No hay autorización de integración.

------------------------------------------------------------------------

# 10. PRÓXIMA ACCIÓN EXACTA --- RECTIFICACIÓN R5-B / D18-R2-R6

La próxima acción recomendada por Cris es una corrección metodológica
focalizada, no una nueva investigación amplia.

## Objetivo

Demostrar que un fallo real inyectado de `os.close(dirfd)` dentro de
`fds_with_identity()` produce: - inventario `complete=False`; - error de
cierre registrado; - propagación a escenarios reales A/B/C; - veredicto
UNKNOWN; - nunca PASS a partir del inventario incompleto; - sin
convertir automáticamente el caso en FAIL artificial.

## Qué debe corregirse

1.  No calcular manualmente
    `v_contr = "UNKNOWN" if not inv.complete else "PASS"` y presentarlo
    como prueba del controlador.
2.  Inyectar el fallo de cierre final en el punto real de adquisición
    del inventario.
3.  Ejecutar el flujo real de los escenarios A/B/C que consumen el
    inventario y producen veredicto.
4.  Comprobar que el mismo inventario afectado por el fallo de cierre
    llega al escenario/controlador, sin sustituir posteriormente el
    resultado por un inventario fabricado.
5.  Comprobar UNKNOWN en cada escenario que dependa de esa acreditación.
6.  Incluir contraste completo cuando sea válido, para demostrar que el
    UNKNOWN depende de la incompletitud y no está hardcodeado.
7.  Si la arquitectura del arnés no permite inyectar el fallo en esos
    escenarios sin alterar su semántica, documentarlo como UNKNOWN y no
    afirmar que se ha demostrado.
8.  Preservar todos los veredictos históricos, incluido C5 FAIL.
9.  Reejecutar el conjunto completo solo si puede hacerse sin tocar el
    comportamiento prohibido; no volver a forzar `_mmap.close()` con
    referencias vivas.
10. Mantener precedencia FAIL \> UNKNOWN \> PASS.

## Alcance sugerido de autorización para Arena

-   Rama: `arena/9a32cda8-sdv-sdi-sgm`.
-   Padre directo obligatorio:
    `ac82b6c3cc46f6f5202c1a14c4aa70c7a67c87e2`.
-   Solo modificar:
    -   `ETAPA_6G1_CORRECCION_LECTURA_SEGURA/scripts/arnes_feasibility_d18_r2_numpy_6g1.py`
    -   `INFORME_FEASIBILITY_D18_R2_NUMPY_6G1.md`
-   Un único commit hijo directo.
-   Exactamente dos archivos modificados.
-   No tocar motores, `lectura_segura_6g1.py`, plan v2.3, diseño v5 ni
    adjudicación final.
-   No ejecutar audio real, Android/Termux, DSP ni pruebas de
    producción.
-   No tocar EVO/MQR, D-16, FLOW-5..8, `main` ni PR #2.
-   No merge, cherry-pick, rebase, reset, force push.
-   No cambiar la rama por conveniencia ni reescribir historia.
-   Detenerse después de publicar e informar commit, padre, diff,
    archivos, evidencia y limitaciones.

**Cris debe redactar la autorización final en un WritingBlock para que
el usuario la entregue a Arena.** No afirmar que Arena la recibió hasta
ver su respuesta.

------------------------------------------------------------------------

# 11. PENDIENTES MAYORES DE 6G.1

-   D-16: regresión comparativa `single_pair`, pendiente de
    autorización.
-   D-18: identidad de mappings `/proc/self/maps` y ciclo de vida mmap
    en el motor real, UNKNOWN/no integrado.
-   D-19: recorrido completo de componentes de path y pureza symlink,
    propuesto.
-   FLAC por descriptor: UNKNOWN.
-   Alternativas memmap A/B/C: diseño propuesto, no validado en motor.
-   Acreditación real de mappings `(dev,ino)` en motor: no integrada.
-   Retención/liberación de referencias single_pair: no-leak UNKNOWN.
-   Anchors transitorios single_pair: propuestos, no validados.
-   Android/Termux: no hay validación del motor.
-   R-15 rendimiento: no medido.
-   R-13 recorrido real de candidates a dos niveles: no validado en
    motor.
-   R-05 MQR bifásico: pendiente.
-   R-06 Hardened/EVO gestión de recursos: pendiente.
-   R-11 SIGTERM/SIGKILL: pendiente.
-   R-12 PNG opcional: pendiente, no bloquea flujos obligatorios.
-   R-14-MQR recipe: pendiente.
-   R-18 compatibilidad `fileobj-dup` harness: pendiente.
-   R-28/R-35: requisitos documentales del plan, no asumir
    implementación.
-   MQR T7 lectura anclada: no resuelta.

------------------------------------------------------------------------

# 12. REGLAS DE AUTORIZACIÓN Y SEGURIDAD GIT

-   `main` está protegida por ruleset `Proteger main`: prohíbe delete y
    force push, exige PR, 0 approvals, sin bypass observado.
-   PR #2 abierto, no fusionado.
-   El conector GitHub de Cris es de lectura para las operaciones
    probadas; no asumir que puede escribir.
-   No pedir ni compartir PAT, contraseñas o secretos.
-   Termux debe trabajar desde `~/SDV-SDI_SGM` o usando `git -C`.
-   La rama local `arena-d18-local` sigue a
    `origin/arena/9a32cda8-sdv-sdi-sgm`.
-   No hacer push desde esa rama hasta que exista autorización expresa.
-   Mantener `main` limpia.
-   Nunca asumir que un commit publicado en rama Arena está listo para
    producción.

------------------------------------------------------------------------

# 13. FORMATO RECOMENDADO PARA INFORMES DE ARENA

Cada informe debe incluir: 1. Objetivo y alcance autorizado. 2. Rama,
HEAD inicial y árbol limpio. 3. Padre directo obligatorio y verificado.
4. Commit resultante y padre directo. 5. `git diff --stat` y lista
exacta de archivos. 6. Evidencia de que no se tocaron archivos
prohibidos. 7. Procedimientos reproducibles, comandos, versiones y
entorno. 8. Fixtures y condiciones exactas. 9. Resultados PASS / FAIL /
UNKNOWN por subprueba. 10. Evidencia cruda y errores, sin ocultar
excepciones. 11. Hashes SHA-256 y procedimiento de cálculo. 12.
Limitaciones y afirmaciones no demostradas. 13. Confirmación de que se
detuvo tras publicar. 14. No atribuir a Cris una adjudicación que Cris
no haya emitido.

------------------------------------------------------------------------

# 14. GLOSARIO DE ADJUDICACIÓN

-   **PASS:** evidencia suficiente de que la condición especificada se
    cumple dentro del alcance y entorno probados.
-   **FAIL:** evidencia reproducible de incumplimiento de una condición
    obligatoria.
-   **UNKNOWN:** no se pudo acreditar ni refutar la condición; no
    equivale a PASS.
-   **FAIL \> UNKNOWN \> PASS:** precedencia para veredictos agregados.
-   **Lectura anclada:** operaciones relativas a descriptor acreditado;
    no garantiza por sí sola contenido inmutable.
-   **Identidad `(dev,ino)`:** identifica un objeto filesystem dentro de
    los límites del mecanismo; no acredita integridad del contenido.
-   **Same-UID adversary:** proceso con el mismo UID que puede modificar
    contenido/artefactos bajo ciertos límites; no sobreprometer
    resistencia.
-   **Fixture sintético:** entorno controlado que prueba un mecanismo,
    no la integración del motor.
-   **Adjudicación:** decisión explícita de Cris sobre qué evidencia
    acepta y con qué límites.

------------------------------------------------------------------------

# 15. MENSAJE DE ARRANQUE PARA EL NUEVO PROYECTO

Al adjuntar este archivo en el nuevo proyecto, el usuario puede
escribir:

> Cris, este es el documento maestro de continuidad del proyecto
> SDV-SDI_SGM. Léelo completo y adopta su estado, reglas, decisiones y
> restricciones como contexto operativo. No reinicies la investigación
> ni des por cerradas fases que aquí figuran abiertas. Nuestra base
> local en Termux está recuperada: rama `arena-d18-local`, HEAD
> `ac82b6c3...`, siguiendo `origin/arena/9a32cda8-sdv-sdi-sgm`; `main`
> permanece intacta. La última adjudicación de D18-R2-R5 es parcial:
> R5-A aceptada, R5-B parcial por P5 no ejecutar el controlador real,
> R5-C aceptada según informe; global D18 sigue UNKNOWN y C5 permanece
> FAIL histórico. Tu siguiente tarea es preparar la autorización
> estrictamente acotada para Arena que corrija la demostración de
> propagación del fallo de cierre final a escenarios A/B/C reales, sin
> tocar motores ni producción. Antes de ordenar nada, confirma que has
> comprendido el documento y resume el estado y el siguiente paso.

------------------------------------------------------------------------

**FIN DEL DOCUMENTO MAESTRO DE CONTINUIDAD**

Este archivo es un respaldo del estado conocido al 24-11-2026. Los
commits, ramas y resultados deben volver a verificarse en GitHub antes
de ejecutar nuevas acciones.

---

# 16. ADDENDA — EQUIPO DE COLABORADORES Y ROTACIÓN OPERATIVA

**Fecha:** 24 de noviembre de 2026.
**Estado:** principio organizativo adoptado para la continuidad del proyecto.

Esta sección establece la estructura de colaboradores, sus responsabilidades y el procedimiento de sustitución cuando una plataforma no esté disponible.

## 16.1. Estructura del equipo

### Cris — ChatGPT
**Coordinación y autoridad técnica principal.**

- Mantiene la continuidad técnica del proyecto.
- Audita informes, código, commits y evidencias de GitHub.
- Define criterios de aceptación y adjudica PASS / FAIL / UNKNOWN.
- Determina el siguiente paso técnico.
- Prepara instrucciones y autorizaciones delimitadas.
- Decide si los resultados de los colaboradores son aceptables.
- No debe afirmar que verificó una acción que no pudo inspeccionar.

### Arena.ai — ejecutor principal

Responsabilidades habituales:

- Inspección y diagnóstico.
- Diseño y ejecución de pruebas autorizadas.
- Implementación únicamente cuando exista autorización expresa.
- Publicación de resultados e informes dirigidos a:

**ChatGPT (Cris), auditor técnico y coordinador del proyecto SDV-SDI_SGM.**

Arena debe detenerse al completar la tarea autorizada. No puede ampliar el alcance ni interpretar una autorización de pruebas como permiso de integración en producción.

### Z.ai — suplente operativo de Arena

Cuando Arena no esté disponible, Z.ai podrá asumir tareas de ejecución, siempre que sus capacidades y herramientas permitan realizar la tarea concreta.

- Recibirá el mismo alcance y restricciones que Arena.
- No tendrá autorizaciones adicionales.
- Deberá identificar rama, commit padre y archivos permitidos.
- Sus informes estarán dirigidos a Cris.
- No se presume equivalencia completa entre las capacidades de ambas plataformas.

### Google AI Studio — Gemini

Colaborador habitual para:

- Investigación.
- Análisis técnico.
- Asistencia especializada.
- Evaluación de documentación y problemas compatibles con sus herramientas.

### Qwen.ai — suplente de Gemini y auditora estática

Qwen superó favorablemente una primera evaluación de admisión basada en inspección del repositorio y análisis metodológico de FEASIBILITY-D18-R2-R5.

Capacidades observadas:

- Acceso declarado y referencias verificables al repositorio, rama y commit evaluados.
- Identificación correcta de la insuficiencia metodológica de P5 en R2-C13.
- Distinción entre comprobar una regla de clasificación y demostrar su propagación por el flujo real.
- Reconocimiento de que su análisis era estático y no una ejecución dinámica.

Límites de la evaluación:

- Su propuesta de pasar directamente el inventario al controlador necesitaba respetar la arquitectura real del arnés.
- No se demostró que pueda ejecutar todas las tareas de Gemini o Arena.
- Su incorporación inicial es como colaboradora de auditoría estática e investigación.

Cuando Gemini no esté disponible, Qwen podrá asumir tareas compatibles con sus capacidades verificadas. No se presume equivalencia universal.

## 16.2. Principio de redundancia operativa

El proyecto adopta un esquema de redundancia y sustitución controlada:

| Función | Principal | Suplente |
|---|---|---|
| Ejecución de pruebas y tareas técnicas | Arena.ai | Z.ai |
| Investigación y análisis complementario | Gemini | Qwen.ai |
| Coordinación y auditoría principal | Cris — ChatGPT | No delegada automáticamente |

La existencia de un suplente reduce la dependencia de una sola plataforma, pero no garantiza que pueda reproducir todas las herramientas o capacidades del colaborador principal.

Si ningún colaborador disponible puede cumplir una tarea con el rigor necesario, la tarea se detiene y permanece pendiente o UNKNOWN.

## 16.3. Protocolo obligatorio de sustitución

1. **Detectar indisponibilidad:** documentar si se debe a cuota, fallo de sesión, error de plataforma o limitación técnica.
2. **Evaluar al suplente:** comprobar que dispone de las herramientas necesarias para la tarea concreta.
3. **Transferir el contexto:** entregar el documento maestro, objetivo, estado, rama, commit padre, archivos permitidos y restricciones.
4. **Conservar la autorización:** el suplente recibe exactamente el mismo alcance autorizado.
5. **Un solo ejecutor principal:** no permitir modificaciones simultáneas de los mismos archivos o del mismo estado de una rama.
6. **Exigir documentación:** el suplente debe producir un informe técnico dirigido a Cris.
7. **Auditar el resultado:** Cris contrasta el informe con el código, GitHub y las evidencias disponibles.
8. **Registrar la sustitución:** documentar quién ejecutó la tarea, quién lo sustituyó, motivo y resultado.

## 16.4. Requisitos mínimos de los informes

Todos los informes técnicos deben incluir:

- Destinatario: ChatGPT (Cris), auditor técnico y coordinador del proyecto SDV-SDI_SGM.
- Objetivo y alcance autorizado.
- Plataforma que realizó el trabajo.
- Rama, HEAD inicial y commit padre obligatorio.
- Commit resultante y padre directo, si hubo publicación autorizada.
- Lista exacta de archivos modificados.
- Evidencia de que no se modificaron archivos prohibidos.
- Comandos, procedimientos y versiones del entorno.
- Pruebas ejecutadas y resultados PASS / FAIL / UNKNOWN.
- Errores, excepciones y evidencia relevante.
- Limitaciones y cuestiones no demostradas.
- Confirmación de que se detuvo al completar la tarea.

Los colaboradores deben distinguir entre inspección estática, ejecución real, deducciones e información recibida de terceros.

## 16.5. Límites de autoridad

La sustitución de un colaborador nunca amplía las autorizaciones.

Permanecen vigentes todas las restricciones del proyecto:

- No modificar motores ni DSP sin autorización específica.
- No alterar parámetros ni fórmulas de audio.
- No ejecutar audio real ni Android/Termux si la autorización no lo contempla.
- No integrar cambios en producción sin autorización.
- No hacer merge, cherry-pick, rebase, reset o force push sin permiso específico.
- No modificar main sin autorización expresa.
- No tocar archivos fuera de la lista autorizada.
- No borrar respaldos ni sobrescribir fuentes originales.
- No solicitar ni compartir contraseñas, tokens o secretos.
- No convertir resultados sintéticos en afirmaciones sobre motores reales.
- Mantener la precedencia FAIL > UNKNOWN > PASS.
- No elevar UNKNOWN a PASS por conveniencia.
- No declarar fases cerradas sin adjudicación expresa de Cris.

Cada autorización debe identificar rama, padre directo, archivos permitidos, objetivo, pruebas, prohibiciones y condición de parada.

## 16.6. Mensaje de continuidad para nuevos proyectos

Al iniciar un nuevo proyecto de ChatGPT, el usuario puede añadir:

> Cris, incorpora la sección 16 de este documento como regla operativa vigente.
>
> El equipo trabaja con redundancia y sustitución controlada:
>
> - Arena.ai es el ejecutor habitual y Z.ai puede suplirlo si sus capacidades se verifican.
> - Gemini es colaborador de investigación y Qwen puede suplirlo en tareas compatibles con sus capacidades verificadas.
> - Qwen fue evaluada favorablemente como auditora estática, pero no ha demostrado capacidad para sustituir completamente a Arena o Gemini.
>
> Si un colaborador está indispuesto, transfiere al suplente el contexto, commit, alcance y restricciones exactas.
>
> Mantén un solo ejecutor por tarea. Exige informes dirigidos a ti y audita cada resultado antes de continuar.
>
> La sustitución nunca amplía autorizaciones.
>
> Si ningún colaborador puede cumplir el estándar requerido, detén la tarea y conserva su estado como pendiente o UNKNOWN.
>
> Tú mantienes la coordinación, auditoría principal y adjudicación técnica.

---

**FIN DE LA ADDENDA — EQUIPO Y ROTACIÓN OPERATIVA**



------------------------------------------------------------------------

# 17. ESTADO OPERATIVO VIGENTE — ACTUALIZACIÓN 28-11-2026

Esta sección prevalece sobre los estados históricos incompatibles de las secciones anteriores. Los hechos de GitHub que aquí se describen corresponden a las verificaciones y adjudicaciones registradas en la continuidad del proyecto hasta el 28-11-2026; deben refrescarse antes de una operación Git futura.

## 17.1 PR #3 — fusionado con autorización expresa

PR #3:
https://github.com/arielwilliam1986-source/SDV_SDI_SGM/pull/3

- Estado: **CLOSED / MERGED**.
- Merge commit: `3e56256944119e4ce293b07c224905b132bf2cfe`.
- Padres: `ac82b6c3cc46f6f5202c1a14c4aa70c7a67c87e2` y `c80f7f11651e08267a4929527b3035ae40c39e13`.
- El usuario autorizó expresamente el merge manual mediante “Create a merge commit”.
- El merge quedó integrado en `arena/9a32cda8-sdv-sdi-sgm`.
- `main` no fue modificada.

El estado OPEN que aparece en el informe R6-R4 del ZIP es un antecedente documental anterior y queda supersedido por este registro posterior. No volver a describir PR #3 como abierto.

## 17.2 PR #4 — sigue abierto; no fusionar

PR #4:
https://github.com/arielwilliam1986-source/SDV_SDI_SGM/pull/4

- Estado operativo registrado: **OPEN / UNMERGED**.
- Base posterior a PR #3: rama `arena/9a32cda8-sdv-sdi-sgm`, commit `3e56256944119e4ce293b07c224905b132bf2cfe`.
- Head registrado: rama `arena/a2d9ac2e-sdv-sdi-sgm`, commit `fcc27923fd41d5fd708543306a0d54ad685bc1b8`.
- Última auditoría: 9 commits, 9 archivos, +2486/-56; `mergeable=true`, `behind_by=1` por el merge de PR #3, sin conflictos reportados.
- No había reviews, threads ni workflow runs/status checks. El repositorio no tenía `.github/workflows` / CI.
- Se revisaron metadatos, archivos, patches y los nueve archivos del PR en modo de solo lectura.
- Conclusión documental de auditoría: **APTO CON RESERVAS**. No es certificación del sistema ni autorización de merge.
- Existe una sección `ALCANCE DE ACEPTACIÓN — R6-R4` en el cuerpo de PR #4; delimita el alcance, invariantes, reservas y exclusiones, pero no autoriza integración.

**Prohibición vigente:** no fusionar PR #4 sin autorización expresa y específica del usuario. No interpretar la aceptación documental de R6-R4 como autorización de merge.

## 17.3 R6-R4 — referencia de trabajo preservada

La referencia R6-R4 se conserva como validación reproducible de la fase del arnés en Android/Termux, no como validación del motor de separación ni como PASS global D18-R2.

El ZIP contiene tres evidencias JSON independientes:

- `R6R4_repeat_1.json`
- `R6R4_repeat_2.json`
- `R6R4_repeat_3.json`

En los tres registros constan:
- Android 16 / ARM64 / Termux.
- Python 3.14.6.
- NumPy 2.5.4.
- 39 subpruebas: **30 PASS / 0 FAIL / 9 UNKNOWN**.
- Los mismos nueve UNKNOWN semánticos: `R2-B6`, `R2-D1`, `R2-D2`, `R2-C2`, `R2-C3`, `R2-C5`, `R1-A3`, `R1-A4`, `R1-B2`.
- Los hashes de los JSON difieren entre repeticiones, de forma compatible con rutas temporales, inodes y otros valores variables del entorno.

Las tres repeticiones respaldan reproducibilidad del comportamiento observado. No convierten el veredicto global en PASS.

### Adjudicación de los nueve UNKNOWN

- `R2-B6`, `R2-D1`, `R2-D2`: el probe independiente T1/T2 reportó que las referencias externas/vistas mantienen vivo el mapeo y que este desaparece al liberar la última referencia. Resultado del probe: 3/3 PASS. Esto explica el comportamiento, pero no reescribe los UNKNOWN originales.
- `R2-C2`: desaparición de entrada y cierre concurrente; el caso concurrente conserva `ENOENT` y `UNKNOWN_CAUSE`, con inventario incompleto.
- `R2-C3`: `EACCES` / `PermissionError`, inventario incompleto.
- `R2-C5`: clasificación unitaria sintética 4/4, pero no ocurrió un error real de procfs compatible que permitiera validar el escenario ambiental completo.
- `R1-A3`: líneas de `maps` no interpretables; recuento incompleto.
- `R1-A4`: `FileNotFoundError` / fuente ilegible.
- `R1-B2`: symlink roto / `ENOENT`, inventario incompleto.

Adjudicación: los nueve UNKNOWN son conservadores y están explicados documentalmente. No hay base para elevarlos artificialmente a PASS.

### Correcciones críticas verificadas en las tres repeticiones

- `R2-C9`: identidad del descriptor tras eliminar la ruta, mediante `fstat` antes/después; evita depender de `os.listdir(dirfd)` tras eliminar el directorio.
- `R2-C10`: propagación de inventario incompleto a UNKNOWN y contraste con inventario completo.
- `R2-C13`: 13 llamadas/identificadores/inyecciones por repetición; siete escenarios UNKNOWN ante fallos reales inyectados de cierre final y contraste completo 7/7 PASS.
- `R2-C14`: precedencia `FAIL > UNKNOWN > PASS`, ocho casos por repetición.
- Probe T1/T2: tres escenarios de retención/liberación, sin forzar `_mmap.close()`.

`D18-R2` global permanece **UNKNOWN**. El C5 de D18-R1 que provocó SIGSEGV 3/3 permanece como **FAIL histórico** y está prohibido volver a ejecutarlo. Nunca forzar `_mmap.close()` con arrays/vistas vivos.

## 17.4 Auditoría R6-R4 y límites de integridad

El informe de cierre y la adjudicación final de UNKNOWN incluidos en el ZIP son documentos fuente de esta actualización. Sus hashes de evidencia JSON coinciden con los valores registrados en el informe.

La validación de hashes que el usuario realizó localmente en Termux (`sha256sum -c`) fue reportada como correcta para los seis elementos de la auditoría R6-R4. No afirmar que Cris recalculó esos seis hashes desde GitHub: la verificación por conector no fue concluyente por normalización/encoding de texto.

Los tres JSON del ZIP se analizaron localmente en esta sesión. No se reejecutaron las pruebas. Los valores de los JSON y los informes son evidencia aportada por el usuario; la inspección del contenido no equivale a haber ejecutado Android/Termux.

## 17.5 No-regresión DSP 6G.1

Existe en el repositorio la adjudicación `ETAPA_6G1_CORRECCION_LECTURA_SEGURA/ADJUDICACION_CRIS_NO_REGRESION_DSP_6G1.md`.

Conclusiones registradas:
- Las llamadas DSP comparadas son idénticas.
- Los hashes PCM WAV/FLAC comparados son idénticos.
- La geometría DSP se mantiene.
- Las diferencias en `FileInfo` y `create_run_dir` corresponden a gestión de archivos/infraestructura, no a cambios DSP.
- El comprobador automático `dsp_ok` es demasiado estricto al rechazar diferencias en definiciones de infraestructura y literales numéricos no DSP.

Esta adjudicación explica el falso rechazo del comparador; no borra el resultado automático `REJECTED` ni demuestra por sí sola que toda la implementación sea correcta. No repetir esta comparación ni modificar el test 10 por iniciativa propia: la adjudicación ya existe.

## 17.6 Hallazgo F de 6G.1 — estado estático y pendiente dinámico

La auditoría integral histórica `ETAPA_6G1_CORRECCION_LECTURA_SEGURA/AUDITORIA_INTEGRAL_CIERRE_6G1.md` registra una batería de 27 escenarios: 18 PASS / 9 FAIL, atribuidos al hallazgo F (retención de la última referencia `arr` después de `del mm`). Es una fotografía histórica y no debe borrarse ni describirse como el estado de código más reciente.

En el head de PR #4 `fcc27923fd41d5fd708543306a0d54ad685bc1b8`, la revisión estática posterior encontró `arr = None` antes de `del mm` en los tres motores:
- Hardened, alrededor de la línea 1880.
- EVO, alrededor de la línea 1991.
- MQR, alrededor de la línea 2715.

Secuencia observada estáticamente:
```python
for arr in mm.values():
    arr.flush()
arr = None
del mm
```

Esto libera la referencia de la variable del bucle en la ruta examinada, pero **no demuestra dinámicamente** que todas las referencias estén liberadas ni que el hallazgo F esté cerrado.

La inspección estática de `last_span_ctx` en MQR no identificó un segundo alias evidente a los memmaps en las variables examinadas; tampoco equivale a ejecución.

### Incidencia separada: `analysis_only`

`INFORME_VALIDACION_6G1.md` §7.1 registra que Hardened `analysis_only` falla con `AttributeError` en `write_reports`, porque `ctx["post_wav_validation"]` es `None` cuando `full_mode` es falso. La misma condición se reprodujo en 6G y 6F: es preexistente, no una regresión introducida por 6G.1. Afecta los escenarios 1, 2, 3 y 9 en modo `analysis_only`, que quedan `NOT_EXECUTED`.

No mezclar esta incidencia con el hallazgo F. No corregirla fuera de un alcance autorizado. Puede afectar futuras validaciones en `analysis_only`, pero no debe asumirse que bloquea automáticamente cualquier piloto `full_processing`.

## 17.7 Detector estático F — revisiones R5 a R10

Las revisiones R5–R10 son trabajo de auditoría del detector de retención de referencias; no son cambios de producción ni validación dinámica del hallazgo F.

- **R5:** commit `8a414c7ee55cfd97fa40dec7f99e8f28366ced38`. 23 archivos nuevos bajo `08_revision_5/`. Reportó 211/211; no aprobado por whitelist incorrecta de `ravel` y `astype(copy=False)`.
- **R6:** commit `68ea16ce87ef0c6a498d017ca8b0dc56719968e5`. 27 archivos nuevos bajo `09_revision_6/`. Reportó 244/244; no aprobado porque reducciones con `out=` pueden devolver alias al buffer.
- **R7:** commit `294780185617469304df2bee79ee34659638f630`. 31 archivos nuevos bajo `10_revision_7/`. Reportó 288/288; Cris encontró índice posicional incorrecto para `astype(copy=...)`.
- **R8:** commit `04fbe5d98cba06ec4f27e18fc5b91fcd0de76bc5`. Corrigió el índice posicional de `astype`; R9 tiene como padre R8.
- **R9:** commit `95e15e226b7ae3a34e897d2211278f034b81e2cf`. 37 archivos nuevos bajo `12_revision_9/`. Corrigió resolución de scopes Python y reportó 65/65 para T10 y 20/20 para reproducción de scopes. Cris encontró que la whitelist de `dtype` podía producir falsos seguros, por lo que el detector general R9 no fue aprobado.
- **R10:** commit `de20e52d3c099d6c3a5e6c14bc7d04ecf4198953`, hijo directo de R9. 37 archivos nuevos bajo `13_revision_10/`. Eliminó `dtype` de la whitelist de metadatos y exige contexto `Load`; `Store`/`Del` y cadenas `arr.dtype` se clasifican conservadoramente. Cris verificó por comparación GitHub que R10 añade 37 archivos y no modifica/elimina archivos previos, y revisó el código central.

**Adjudicación R10:** aceptada específicamente para corregir el defecto de whitelist `dtype`. Sigue siendo análisis estático; no prueba cierre dinámico de F, no ejecuta la batería 27 escenarios y no autoriza PR #4 ni producción.

## 17.8 Preparación documental Series S — revisiones 14 a 18D

Objetivo: preparar una validación aislada del ciclo de vida de referencias y liberación natural del memmap, sin ejecutar motores, sin audio y sin forzar cierres.

Hitos documentales:
- **14:** commit `4e78e848f9f771123d68db8e489d2f778a8dfa73`. Cinco documentos de preparación. Decisiones D1–D6: Series S aislada; preservar `lectura_segura_6g1.py`; NumPy 1.26.4 como objetivo Termux; no instalar dependencias; lectura fdinfo no disponible con fd vivo => UNKNOWN; no usar `gc.collect()` en S8.
- **15:** commit `ef230069504d3a1c23bf049797132330cbd1d7d1`. Cuatro documentos. Define fases F0_PRE a F5_DISK_INTEGRITY y 12 casos S1a, S1b, S2, S3, S4, S5, S6a, S6b, S6c, S7a, S7b y S8. H4/H5 pertenecen al supervisor externo; no usar `os.dup()` como observador.
- **17:** commit `7acb26f53c1077db124697fe5247816744b52dfe`. Cinco documentos de especificación unificada. Supervisor externo observa H4/H5, sella evidencia y coordina fases. Cris exigió C1–C9 para limpieza, apéndice F5 independiente, acuse `F5_REGISTRADO_OK`, barreras con timeout monotónico de 30 s, sin SIGKILL automático ni cleanup ante timeout.
- **18:** commit `6d5c1b3f8c54cfc936948fab1295a6f6da907a19`. Cinco documentos. Cris detectó circularidad de C9, falta de hash esperado independiente y riesgo TOCTOU entre `lstat` y `unlink`; preparó correcciones.
- **18B:** commit `eacb67113417c5df84fa7461001afc202968775b`. Cinco documentos. Resolvió C9 en dos etapas y definió SHA esperado sobre bytes exactos del `.npy`, ligado a slot/inode/tamaño, más condiciones de exclusividad.
- **18C:** commit `8512d5a66f22e628a13ad97c71e96fdfb7741aa4`. Un documento. Aclaró C9 y controles E1–E4. Cris aceptó C9 documentalmente, pero determinó que locks cooperativos y muestreos `/proc` no garantizan exclusividad frente a procesos del mismo UID.
- **18D:** commit `4fb51f0a66afe362423d43634d35a6f1b838ca1c`. Un documento. Distingue `EXCLUSIVIDAD_OBSERVADA` de `EXCLUSIVIDAD_GARANTIZADA`; prohíbe declarar garantía con locks cooperativos, bandera de sesión, permisos 0700 o muestreo puntual de `/proc`.

**Adjudicación:** 18D aceptada documentalmente. En Termux/Android estándar sin privilegios no se ha demostrado aislamiento obligatorio continuo frente a procesos del mismo UID. Si no puede garantizarse la exclusividad durante la ventana crítica, resultado UNKNOWN, máscaras candidata/autorizada vacías y cero `unlink`/`rmdir`.

**Estado actual de Series S:** NOT_EXECUTED. No existe runner autorizado, no hay implementación aprobada y no se han ejecutado pruebas dinámicas de Series S.

### Próxima cuestión técnica pendiente

Antes de implementar o ejecutar Series S, Cris debe analizar si el hallazgo F puede validarse mediante una variante no destructiva que no dependa de borrar archivos ni directorios:
- observar liberación natural de referencias, weakrefs y desaparición de mappings/fds mientras el proceso objetivo sigue vivo;
- mantener los artefactos en un directorio único y persistente, sin `unlink` ni `rmdir` automático;
- separar la observación de recursos de la integridad de bytes;
- tratar cualquier mutación externa no descartable como límite o UNKNOWN;
- no confundir la salida del proceso (que cierra recursos por terminación) con la liberación natural de referencias mientras el proceso permanece vivo.

Esta es una línea de análisis conceptual/documental; no autoriza runner, implementación ni pruebas.

------------------------------------------------------------------------

# 18. OBJETIVO CIENTÍFICO Y FAMILIAS DE MOTORES SDV / SDI

El objetivo final del proyecto no es cerrar auditorías de archivos: es obtener dos stems maestros a partir del Mix original:

- **SDV — Source Domain Vocals:** salida vocal que conserve el material vocal contenido en el Mix.
- **SDI — Source Domain Instrumental:** salida instrumental complementaria.

La filosofía común expresada en los motores del ZIP es tratar los stems externos (por ejemplo, MVSEP) como **guías analíticas**, no como audio final. La reconstrucción debe realizarse en el dominio fuente del Mix original, aplicando máscaras al STFT complejo del Mix y preservando su fase. En el diseño MQR, `SDI_STFT = Mix_STFT * (1 - Mv_consensus)` y `SDV_STFT = Mix_STFT * Mv_consensus`.

La identidad matemática de reconstrucción (SDV + SDI ≈ Mix, dentro del coste numérico/OLA/cuantización) no equivale a calidad de separación. Una reconstrucción con identidad alta puede seguir teniendo bleeding, pérdida de fuentes, transitorios dañados o una distribución vocal/instrumental deficiente. La evaluación necesita métricas diagnósticas y escucha crítica del usuario.

## 18.1 Inventario de motores y utilidades aportados en el ZIP

Los archivos del ZIP son **copias de trabajo aportadas por el usuario**. En esta revisión se inspeccionaron estáticamente; no se compararon contra el HEAD actual de GitHub ni se ejecutaron. No asumir que son idénticos a las versiones oficiales del repositorio o a las copias locales de Termux.

### A. `MOTOR_SEP_SDV-SDI.py`

Cabecera: motor maestro de separación espectro-temporal, v3.1.0. Arquitectura con guías parciales vocal/instrumental, análisis de alineación/escala, máscaras, consenso, STFT y escritura por streaming. Define modos `full_processing`, `analysis_only`, `dry_run` y `single_pair`.

Es una referencia de la familia del motor A. No se declara ganador ni validado.

### B. `MOTOR_SEP_SDV-SDI_v3.1.1_Hardened_Final.py`

Cabecera: motor A, versión `3.1.1-Sfumato-Calibrated`. Expone principios de dominio fuente, guías analíticas, consenso `magnitudes_first` por defecto, residuos físicos opcionales, suavizado 2D, máscaras estéreo por canal y renormalización por bin. Contiene infraestructura de lectura/validación, `CandidateRunner`, memmaps, modos de ejecución e informes.

La palabra “Hardened_Final” del nombre del archivo no significa que esté aprobado para producción. La auditoría 6G.1 y el hallazgo F siguen abiertos.

### C. `MOTOR_SEP_SDV-SDI_EVO.py`

Variante EVO de la misma familia general, con configuración y modos de ejecución adicionales, validaciones de parámetros/calibración y opciones de consenso, incluyendo `hybrid_asymmetric`. Debe evaluarse como motor independiente en cuanto a comportamiento, gestión de recursos, resultados y regresiones. La similitud textual con Hardened no demuestra equivalencia funcional.

### D. `MOTOR_SEP_SDV-SDI_v3.py`

Motor de consenso SDV/SDI `v3.0.0 Consensus-Complete`. Su cabecera describe guías residuales:
- `SDV_guia = mix - stem_instrumental`
- `SDI_guia = mix - stem_vocal`

Incluye ramas `normal`, `ratio` e `identity`; métodos de consenso `magnitudes_first`, `mean`, `median` y `median_ri`; STFT compleja estéreo y OLA streaming. Es una arquitectura diferenciada de la familia Hardened/EVO, no una simple copia reducida.

### E. `sdv_sdi_mqr_engine.py`

Motor MQR v1.0.0, declarado experimental/calibration. Su contrato describe:
1. guías externas MVSEP;
2. máscaras TF individuales y métricas de concordancia;
3. consenso multi-modelo/multi-variante;
4. reconstrucción exclusiva desde el Mix original.

La cabecera documenta tres métodos de consenso (`weighted_mean`, `median`, `confidence_weighted_mean`), análisis pairwise, confianza/desacuerdo y métricas MQR. Declara que no ejecuta MVSEP, no descarga modelos, no hace inferencia neuronal, no normaliza ni aplica gain/limiter/compressor/EQ/noise reduction, y no resamplea en esa versión. Usa procesamiento por chunks y memmaps para limitar memoria.

El estado “experimental_calibration” es explícito. MQR no está validado ni adjudicado como ganador.

### F. `mix_delta.py`

Utilidad auxiliar para calcular/investigar un híbrido a partir de `SDI_identity - SDI_normal`. Su propia documentación rechaza afirmar que el delta sea universalmente “información vocal recuperada”. La equivalencia con diferencia de estimadores requiere complementariedad verificada; la rama `normal + magnitudes_first` puede tener un término de error `e_norm`. Incluye chequeos de compatibilidad y procedencia.

No es un motor de separación independiente y no debe usarse para alterar fórmulas o generar conclusiones sin un protocolo específico.

### G. `orquestador_maestro.py`

Script auxiliar corto que carga Mix y busca directorios de máscaras/stems para crear residuales. No sustituye a los motores principales ni tiene evidencia de validación equivalente. Debe tratarse como herramienta heredada/auxiliar pendiente de inspección funcional antes de usarla.

## 18.2 Qué no demuestra el inventario del ZIP

- No demuestra que ninguno de estos motores produzca la mejor separación.
- No demuestra que SDV/SDI sean perceptualmente correctos.
- No demuestra que las métricas de identidad/reconstrucción midan calidad de separación.
- No demuestra compatibilidad actual con NumPy/SciPy/soundfile instalados en Termux.
- No demuestra que las copias sean idénticas a los archivos versionados en GitHub.
- No autoriza pruebas con audio real, cambios DSP, integración ni producción.
- No resuelve el hallazgo F ni la auditoría de seguridad 6G.1.

## 18.3 Criterios científicos para futuras comparaciones de motores

Toda comparación futura debe conservar:
- mismo Mix de referencia y mismas condiciones de entrada;
- guías, manifest y hashes identificados;
- configuración efectiva completa y versionada;
- misma geometría de audio y canales, sin normalizaciones o conversiones ocultas;
- separación clara entre identidad de reconstrucción y calidad de separación;
- métricas objetivas como diagnóstico, no como sustituto de escucha;
- comparación estéreo completa;
- inspección de transitorios, fase, imagen estéreo, bleeding, timbre, dinámica y naturalidad;
- artefactos originales y resultados inmutables para poder reproducir;
- evaluación separada por motor/variante, sin declarar ganador por un único indicador.

No cambiar STFT/ISTFT, FFT, hop, chunking, máscaras, fórmulas SDV/SDI, consensus, power/epsilon, smoothing, reconstrucción, ganancias o polaridad sin autorización expresa y justificación técnica.

------------------------------------------------------------------------

# 19. PROTOCOLO UNIVERSAL DE COLABORACIÓN CON IA Y HERRAMIENTAS

Este protocolo aplica a Arena.ai, Google AI Studio/Gemini, Z.ai, DeepSeek-V4, Qwen y cualquier colaborador futuro. No presupone que todas las plataformas tengan las mismas herramientas ni acceso a GitHub.

## 19.1 Principio de capacidad comprobada

Antes de asignar una tarea se determina si la plataforma puede:
- leer el repositorio y el commit exacto;
- inspeccionar archivos completos y diffs;
- crear/editar archivos;
- ejecutar comandos o pruebas en un entorno adecuado;
- publicar ramas/commits;
- devolver enlaces GitHub verificables;
- preservar sus archivos entre sesiones.

No asumir acceso a GitHub por el nombre de la plataforma. Si no hay acceso, usar Termux o el mecanismo disponible. No compartir PAT, tokens, claves privadas ni contraseñas.

## 19.2 Modalidad A — colaborador con acceso directo a GitHub

Cuando el agente tenga acceso real al repositorio:
1. Identificar repositorio exacto `arielwilliam1986-source/SDV-SDI_SGM`.
2. Identificar rama, HEAD inicial y padre directo exigido.
3. Verificar árbol limpio/estado inicial cuando la tarea implique cambios.
4. Leer solo los archivos necesarios para el objetivo.
5. Respetar lista exacta de archivos permitidos y prohibidos.
6. Ejecutar únicamente las pruebas autorizadas y dentro del entorno indicado.
7. Si hay cambios autorizados, publicar un commit hijo directo cuando así se especifique.
8. Entregar enlaces directos a commit, compare, blob/raw e informe cuando existan.
9. Informar exactamente qué se cambió y qué no se pudo demostrar.
10. Detenerse al alcanzar el resultado solicitado.

La IA ejecutora no se auto-adjudica la aceptación final. Cris revisa el diff/código/evidencia mediante GitHub cuando sea posible.

## 19.3 Modalidad B — Termux/Android con apoyo de Gemini u otra IA

Cuando la prueba deba realizarse en el dispositivo:
1. Cris define objetivo, comandos, directorio, precondiciones, archivos y límites.
2. Gemini u otra IA puede guiar la interfaz y explicar comandos, pero no se presume que vea el dispositivo ni que haya ejecutado nada.
3. El usuario ejecuta los comandos en Termux y comparte salidas/evidencias.
4. El informe debe identificar claramente qué ejecutó el usuario, qué observó la IA y qué verificó Cris.
5. Para diagnósticos de solo lectura, no modificar archivos versionados ni generar bytecode si no es necesario.
6. Si se requiere una prueba, especificar versión de Python/NumPy/SciPy/soundfile, arquitectura, Android/kernel, ruta y condiciones.
7. Guardar los artefactos en una ubicación persistente verificada; no depender de sandboxes que puedan reprovisionarse.
8. No ejecutar audio real, baterías, pruebas destructivas o comandos de limpieza sin autorización expresa.

Ejemplo de contexto de repositorio Termux:
```bash
cd "$HOME/SDV_SDI_SGM" || exit 1
git status --short --branch
git rev-parse HEAD
git remote -v
```
Los comandos concretos se adaptan a cada tarea; no ejecutar este bloque automáticamente si la solicitud es solo conceptual.

## 19.4 Modalidad C — investigación/análisis sin acceso al repositorio

Una IA puede analizar un documento o archivo aportado, pero debe:
- identificar exactamente el archivo y versión analizados;
- distinguir lectura de fuente, inferencia y conocimiento general;
- citar secciones/rutas/líneas cuando sea posible;
- declarar qué no pudo inspeccionar;
- no afirmar que comprobó GitHub, Termux o pruebas que no ejecutó.

## 19.5 Formato breve obligatorio de informes dirigidos a CRIS

Los informes deben ser claros, cortos y centrados en lo que cambia la decisión técnica. No pedir informes extensos ni copiar documentos completos al chat cuando Cris pueda abrirlos directamente.

Formato recomendado:

**Para CRIS — SDV-SDI_SGM**
- **Resultado:** PASS / FAIL / UNKNOWN / BLOQUEADO / SOLO ESTÁTICO.
- **Evidencia:** commit/compare/blob/raw o comando y salida esencial.
- **Archivos:** añadidos / modificados / eliminados (lista exacta).
- **Pruebas:** cuáles se ejecutaron y conteos relevantes.
- **SHA-256:** solo cuando sea necesario para integridad o transferencia.
- **Límites/bloqueos:** únicamente lo que requiere decisión o intervención.
- **Detención:** confirmar que no se amplió el alcance.

Si no hubo cambios, decirlo explícitamente. Si el enlace directo no está disponible, entregar ruta y commit exactos. No inventar hashes ni resultados.

## 19.6 Responsabilidades y autoridad

- **Cris:** coordinación técnica, diseño de criterios, auditoría independiente y adjudicación final.
- **Agente ejecutor:** tarea concreta dentro de la autorización; no amplía alcance ni decide integración.
- **Gemini / IA de apoyo visual:** guía de interfaz/Termux e investigación compatible con sus capacidades; no se le atribuye ejecución local no observada.
- **Usuario:** comparte instrucciones, ejecuta pasos locales cuando corresponda, aporta evidencias y puede detener el trabajo.

La sustitución de Arena por Z.ai/DeepSeek u otro agente, o de Gemini por otro modelo, no amplía la autorización. Un solo ejecutor modifica una rama/tarea a la vez. Si la capacidad del suplente no está demostrada, se limita su función a investigación o análisis estático.

## 19.7 Autorizaciones y prohibiciones que no cambian

Toda autorización de código debe especificar:
- repositorio y rama;
- HEAD inicial y padre directo obligatorio;
- objetivo;
- archivos permitidos y prohibidos;
- pruebas autorizadas y entorno;
- resultados esperados;
- acciones explícitamente prohibidas;
- condición de parada;
- entregable y evidencia mínima.

Siguen prohibidos sin autorización específica:
- merge de PR #4;
- cambios en `main`;
- integración Hardened/producción;
- audio real;
- pruebas destructivas o baterías;
- modificaciones DSP;
- reescritura de historia Git;
- `reset`, `rebase`, `cherry-pick`, `force push`;
- borrado de respaldos o artefactos;
- repetición de D18-R1 C5;
- cierre forzado de `_mmap` con referencias vivas;
- convertir UNKNOWN en PASS.

## 19.8 Conservación de entregables

Antes de iniciar trabajo sustancial:
- confirmar dónde quedará el artefacto;
- preferir repositorio/rama autorizada o almacenamiento persistente verificado;
- no dejar entregables importantes solo en sandbox efímero;
- copiar a una ubicación persistente inmediatamente después de generarlos;
- verificar ruta, tamaño y hash cuando corresponda;
- no sobrescribir fuentes originales.

------------------------------------------------------------------------

# 20. ORDEN DE CONTINUIDAD Y SIGUIENTE PASO

## Estado actual resumido

| Área | Estado |
|---|---|
| Objetivo SDV/SDI | Vigente; evaluación comparativa de motores pendiente |
| PR #3 | Fusionado con autorización expresa; `main` intacta |
| PR #4 | Abierto; no fusionar |
| R6-R4 | Referencia reproducible; 30 PASS / 0 FAIL / 9 UNKNOWN |
| D18-R2 global | UNKNOWN |
| D18-R1 C5 | FAIL histórico; no repetir |
| 6G.1 | OPEN; no producción |
| No-regresión DSP 6G.1 | Adjudicación documental existente; PCM/DSP sin diferencias observadas |
| Detector F R10 | Corrección `dtype` aceptada para análisis estático; no prueba dinámica |
| Hallazgo F | Corrección `arr=None` observada estáticamente; cierre dinámico pendiente |
| Series S | Especificación documental 18D aceptada; NOT_EXECUTED |
| Exclusividad same-UID Termux | No garantizada por controles cooperativos; UNKNOWN/no cleanup |
| Motores del ZIP | Inspección estática de copias aportadas; no equivalencia Git verificada ni pruebas |
| Audio real | No autorizado |
| Producción/integración | No autorizada |
| PR #4 merge | No autorizado |

## Siguiente paso técnico exacto

1. Analizar conceptualmente y contra la especificación 18D si existe una vía no destructiva para observar la liberación natural de referencias del hallazgo F, sin `unlink`/`rmdir` ni suponer exclusividad same-UID.
2. No implementar ni ejecutar runner hasta cerrar ese análisis y obtener autorización específica.
3. Después, ordenar el inventario de motores SDV/SDI por familias y dependencias, verificando las copias aportadas contra GitHub/Termux antes de escoger un baseline.
4. Diseñar una matriz de evaluación por motor que separe seguridad de archivos, integridad, memoria, DSP, calidad objetiva y escucha crítica.
5. Solo cuando los gates de seguridad y autorizaciones lo permitan, planificar pruebas controladas de los motores; no usar audio real ni alterar DSP antes de la autorización correspondiente.

La prioridad no es acumular auditorías sin fin. Es cerrar cada incertidumbre necesaria para avanzar hacia una comparación válida de los motores y, finalmente, obtener SDV y SDI de alta fidelidad.

------------------------------------------------------------------------

# 21. INVENTARIO Y TRAZABILIDAD DEL ZIP RECIBIDO

Archivo recibido: `Proyecto SDV-SDI_SGM Diciembre.zip`.

SHA-256 del ZIP calculado en la sesión de revisión:
`25c9dfc5c14e9a1612853efc1f4559cbcd3e82e63343e325b3fa605c00a65b05`

El ZIP contiene 13 archivos:

| Archivo | SHA-256 |
|---|---|
| `SDV-SDI_SGM_DOCUMENTO_MAESTRO_CONTINUIDAD_2026-11-24.md` | `aec11b1b1e466b57b3620f876996b0d3953e99843733501952ae3ff15e5ccd4d` |
| `R6R4_repeat_1.json` | `e438b19c1ffd15945538132392e5b62f274d8aee4a58074d8ed0129e6a32f653` |
| `R6R4_repeat_2.json` | `7bef8eb2d474b920ef558128ed8efcccd32af81ad7a07aa659ed8c147226407e` |
| `R6R4_repeat_3.json` | `e5c9cab23ec32d7125405a2863d8ab9ebe6b6e0feb278ccd990b75518123fd23` |
| `MOTOR_SEP_SDV-SDI.py` | `896d3b32446ad8a8fab95506acc38a5ef60ec828162e88fe097b912b8d1bf9e0` |
| `MOTOR_SEP_SDV-SDI_v3.py` | `a0550a01cefb1095a0086824e1accfe1d7909b717ff1804920ae6c24d8d8487e` |
| `MOTOR_SEP_SDV-SDI_v3.1.1_Hardened_Final.py` | `5141fb5005656db1f6b2ede6165dbc77e6f74375a77e9db2570e69d8c6409dbd` |
| `MOTOR_SEP_SDV-SDI_EVO.py` | `003e698e187b6d6286c39a4f461e924420544ee4bf59c0b66a72258efc35774f` |
| `sdv_sdi_mqr_engine.py` | `5990ebe41177b62c57290a7b95a4a0408774878a7217341c40ab87d53737a479` |
| `mix_delta.py` | `e373c8354b13cb8615ceeece8940ddfe6d6ad8aed6e0e37989b077455c06b9fb` |
| `orquestador_maestro.py` | `ea16344ae64eea4ee0ce931b43ee1377dfa1bbb037024aa456b495c2c8db373d` |
| `INFORME DE CIERRE DOCUMENTAL — R6-R4.md` | `64eadf61a07094d9fb876f30128a0ff7b9fc5062b4b875cd241d649f6c3011d3` |
| `ADJUDICACIÓN FINAL DE UNKNOWN R6-R4.md` | `2d660f0b3b62c62279a82adfd9c03079bfd47b7ddb607f50784324c2d02dfba2` |

**Nota de integridad:** la tabla contiene SHA-256 completos calculados sobre los bytes extraídos del ZIP en esta sesión. El inventario local del ZIP no acredita por sí mismo que estos archivos sean idénticos a blobs del repositorio remoto.

**Alcance de revisión del ZIP:** se leyó el documento maestro, los dos informes R6-R4, los tres JSON y se hizo inspección estática de cabeceras, arquitectura declarada, funciones y diferencias generales de los scripts. No se ejecutó ningún motor, no se procesó audio, no se instalaron dependencias y no se modificó GitHub ni el repositorio local.

---

**FIN DE LA ACTUALIZACIÓN 28-11-2026**

------------------------------------------------------------------------

# 22. AVANCE GLOBAL DEL PROYECTO — ACTUALIZACIÓN 02-12-2026

Esta sección prevalece sobre los estados históricos incompatibles de las secciones anteriores (0–21), que se conservan íntegras como registro. Describe el estado real del proyecto a 2 de diciembre de 2026 y separa lo verificado por Arena en GitHub (sólo lectura, misma fecha), lo informado en la misión documental y lo que sigue pendiente.

## 22.1 Objetivo y restricciones vigentes

-   **Objetivo final (sin cambios):** obtener **SDV** (Source Domain Vocals) y **SDI** (Source Domain Instrumental) a partir del **Mix original**, preservando el dominio fuente, la identidad tímbrica, la dinámica y la información estéreo (§18).
-   Los **stems externos** (por ejemplo MVSEP, o los resultados de Reverb Removal de la biblioteca de referencia, §26) son **referencias y guías analíticas**; **no deben confundirse con la salida final**. La salida se reconstruye en el dominio del Mix original.
-   **No se declara ningún motor ganador.** Hardened, EVO, MQR y v3 son líneas de investigación (§18.1). Las auditorías de seguridad e infraestructura (6G.1, D18, R6-R4, C6, C7-PREP) son habilitadores del objetivo, no adjudican calidad de separación.
-   **Restricciones que no cambian** (§3, §16.5, §19.7): sin audio real ni cambios DSP sin autorización expresa; sin integración en producción; sin merge de PR #4; `main` protegida y sin cambios; precedencia `FAIL > UNKNOWN > PASS`; ninguna UNKNOWN se eleva a PASS por conveniencia.
-   La actividad reciente (R6.x, C6, C7-PREP, R7, R7.1) se ha desarrollado en la **rama de sesión de Arena** `arena/d1cde440-sdv-sdi-sgm` y en el paquete `AT01_R6_ANDROID_C7_PREP_R6/`. No se ha integrado nada en `main`.

## 22.2 Estado resumido (fuente indicada por fila)

| Área | Estado al 02-12-2026 | Fuente |
|---|---|---|
| Objetivo SDV/SDI | Vigente; comparación de motores pendiente; sin ganador | §18; vigente |
| `main` de SDV-SDI_SGM | `b64f15ae8b28e46eef3c024dc62c85fe27c69494`, sin cambios; PR #1, #2 y #4 abiertos; PR #3 fusionado en `arena/9a32cda8-sdv-sdi-sgm`, no en `main` (§17.1) | Observado por Arena (ls-remote / API) 02-12-2026 |
| R6 (banco de 342 casos) | Reproducción independiente trazabilizada en R6.1, R6.2, R6.2a y R6.2b | Commits verificados por Arena (§23.3) |
| C6 (PC-02, Termux) | Ejecutado por el usuario con autorización; PASS limitado al almacenamiento privado de Termux; `android_compartido=NOT_EXECUTED`; PC-02 global no validado | Informado (misión documental 02-12-2026) |
| C7 (almacenamiento compartido) | `NOT_EXECUTED`; preparación documental R7/R7.1 publicada; **B0–B6 NO aprobados para ejecución** | Informado (dictamen de Cris, §24); commits verificados |
| R7 | `18a1d620410379b59b975938d9769a0bacae18b3`; 28/28 PASS sintéticos informado por Arena (Linux x86_64, CPython 3.11.2) | Informado; commit verificado por Arena |
| R7.1 | `31642db5585587e388b05464d7138218de1ae92c`; 12/12 PASS sintéticos informado por Arena (Linux x86_64, CPython 3.11.2) | Informado; commit verificado por Arena |
| R7.2 | Propuesta correctiva; **no autorizada, no ejecutada, no aprobada** | Informado (misión documental 02-12-2026) |
| Repositorio principal | 155237 KB (≈ 151,6 MiB); 90 blobs en `main` sin archivos de audio en las extensiones revisadas; 18 ramas | Informado; tamaño y número de ramas observados por Arena 02-12-2026 |
| Biblioteca de audio de referencia | Independiente del repositorio de motores; dos referencias documentadas (§26) | Informado; existencia y estructura observadas por Arena (sólo lectura) |
| CodeRabbit | PR #1 de laboratorio abierto; revisión exploratoria; sin correcciones autorizadas (§27) | Informado; estado del PR observado por Arena |
| Series S / Hallazgo F / D18-R2 | Sin cambios respecto a §17.8, §17.6 y §9.8: NOT_EXECUTED / cierre dinámico pendiente / UNKNOWN | Histórico conservado |
| Audio real / producción / merge PR #4 | No autorizados | Vigente |

## 22.3 Mensaje de arranque sugerido para un nuevo proyecto

> Cris, este es el documento maestro de continuidad del proyecto SDV-SDI_SGM actualizado a 02-12-2026. Léelo completo. Prevalecen las secciones 22–27; las secciones 0–21 son historial conservado. Estado: `main` intacta; C6 fue ejecutado por el usuario en Termux con autorización y su PASS está limitado al almacenamiento privado de Termux; C7 sigue `NOT_EXECUTED` y el protocolo C7 (B0–B6) NO está aprobado para ejecución según tu auditoría de R7.1 (bloqueos en B0.0, B6 y B5; inconsistencias de matriz y de `--plan`); R7.2 es sólo una propuesta. No hay motor ganador. Antes de ordenar nada, confirma que has comprendido el documento, resume el estado y, si procede, redacta la siguiente autorización delimitando repositorio, rama, padre directo, archivos, alcance, prohibiciones y condición de parada.

------------------------------------------------------------------------

# 23. EVOLUCIÓN R6, C6, C7, R7 Y R7.1

## 23.1 C6 — PC-02 en almacenamiento privado de Termux (ejecutado por el usuario)

Datos registrados según la información aportada en la misión documental del 02-12-2026. Arena no los ha verificado en esta sesión y los conserva tal cual:

-   C6 fue **ejecutado por el usuario en Termux con autorización**.
-   Veredicto: **PASS limitado al almacenamiento privado de Termux**.
-   `B1 PreadVirtualIO`: WAV **PASS**, FLAC **PASS**.
-   `B2 ReopenVerifiedFD`: WAV **PASS**, FLAC **PASS**.
-   Diferencias máximas de PCM: **0.0**.
-   **Sin errores de teardown.**
-   `H3 private anchor`: **PASS**.
-   `android_compartido=NOT_EXECUTED`.
-   **PC-02 global: no validado.**
-   **C7: `NOT_EXECUTED`.**

Deducción documental: el PASS de C6 cubre únicamente el comportamiento observado en el almacenamiento privado de Termux para las comprobaciones ejecutadas. No se extiende al almacenamiento compartido (`/storage/emulated/0`), no valida PC-02 de forma global y **no constituye autorización para ejecutar C7**.

## 23.2 C7 — preparación documental (R6.1 → R7.1)

Trabajo documental y de pruebas sintéticas realizado por Arena, autorizado misión a misión, en el repositorio `arielwilliam1986-source/SDV-SDI_SGM`, rama de sesión `arena/d1cde440-sdv-sdi-sgm`, paquete `AT01_R6_ANDROID_C7_PREP_R6/`. **Nada de C7 se ha ejecutado en Android/Termux; C7 permanece `NOT_EXECUTED`.**

-   **R7 (AT-01-R6-C7-PREP-R7), commit `18a1d620410379b59b975938d9769a0bacae18b3`.** Corrige los dos bloqueos de la auditoría estática del protocolo C7: **C1**, exportación explícita de `CAND` y `PY` en B0 para que B7 las reciba a través del entorno; **C2**, validación de la ruta compartida antes de crear nada, sin seguir enlaces simbólicos en la raíz ni en los antecesores (B5), con operaciones relativas a descriptores. Incluye **C3**, corrección documental del intervalo de códigos `A-C7-08`…`A-C7-32` en la matriz. Pruebas sintéticas: **28/28 PASS informado por Arena**, en Linux x86_64 y CPython 3.11.2, sobre directorios temporales aislados y shell limpia, sin ejecutar B7 ni la sonda.
-   **R7.1 (AT-01-R6-C7-PREP-R7.1), commit `31642db5585587e388b05464d7138218de1ae92c`.** Corrige el defecto residual señalado por la auditoría independiente de R7: la comprobación de la capacidad `scandir_fd` en B5 sólo confirmaba la existencia de `os.scandir`, no que admitiera un descriptor de directorio. Ahora se comprueba contra `os.supports_fd` antes de crear nada y los fallos `TypeError`/`NotImplementedError` en el uso real abortan con `A-C7-24`. Pruebas sintéticas: **12/12 PASS informado por Arena**, en Linux x86_64 y CPython 3.11.2.
-   **Regla de lectura:** la auditoría estática independiente de Cris **no equivale a ejecución del harness ni a validación Android**; los PASS sintéticos informados por Arena **no constituyen validación en dispositivo ni aceptación final** (§0, reglas 1, 4 y 5). El dictamen de la auditoría de R7.1 se registra en §24.

## 23.3 Trazabilidad de commits

Cadena verificada por Arena en GitHub (API de commits, sólo lectura) el 02-12-2026; padre directo de cada misión entre paréntesis:

| Misión | Commit | Padre directo |
|---|---|---|
| AT-01-R6-C7-PREP-R6 | `f5fb1a5f82faa56c0a633d872ee2ec09885d7819` | `5410b6ab360d6954c03d2f7e9d8923f3d9d0ebf1` |
| AT-01-R6.1 | `d8f9e89b3b40501e6ba672fd3b4dceb282fdaabb` | `f5fb1a5f…` |
| AT-01-R6.2 | `8ad2427965ce57d4e7211e3c1d802eb5e58957ec` | `d8f9e89b…` |
| AT-01-R6.2a | `8d89570beb3ae48821d818f8150d3db5045251e3` | `8ad24279…` |
| AT-01-R6.2b | `bf14d894a4cff2cecb611d9a85b8ffa44d1f7e49` | `8d89570b…` |
| **AT-01-R6-C7-PREP-R7** | **`18a1d620410379b59b975938d9769a0bacae18b3`** | `bf14d894…` |
| **AT-01-R6-C7-PREP-R7.1** | **`31642db5585587e388b05464d7138218de1ae92c`** | `18a1d620…` |

Enlace permanente a un commit: `https://github.com/arielwilliam1986-source/SDV-SDI_SGM/commit/<sha>`. Paquete en el estado R7.1: `https://github.com/arielwilliam1986-source/SDV-SDI_SGM/tree/31642db5585587e388b05464d7138218de1ae92c/AT01_R6_ANDROID_C7_PREP_R6`.

------------------------------------------------------------------------

# 24. AUDITORÍA R7.1 — B0 A B6

Fuente: dictamen de la auditoría estática independiente de Cris, aportado en la misión documental del 02-12-2026. Arena lo transcribe sin reinterpretarlo y no ha ejecutado el protocolo.

## 24.1 Dictamen

**NO APROBADO PARA EJECUCIÓN B0–B6.**

## 24.2 Bloqueos identificados

1.  **B0.0:** serialización de `CAND` insegura / no escapada al generar el fichero de rutas, y ausencia de rechazo de *symlink* antes de ejecutar `source` sobre él.
2.  **B6:** enumeración del destino mediante ruta normal, susceptible a *symlink*; además, si falta `ruta=`, la comprobación puede omitirse.
3.  **B5:** las consultas de `os.supports_dir_fd` y `os.supports_follow_symlinks` no están protegidas ante la ausencia de esos conjuntos o ante la imposibilidad de consultarlos.

## 24.3 Inconsistencias adicionales

-   La matriz no refleja las precondiciones R7/R7.1 y conserva el valor 97.
-   Discrepancia entre el comportamiento documentado y el real de `--plan`.

## 24.4 Propuesta correctiva R7.2

La propuesta correctiva **R7.2 es solamente una propuesta**. No está autorizada, no se ha ejecutado y no está aprobada. No debe registrarse ni tratarse de otro modo, y no debe iniciarse trabajo alguno sobre ella sin una autorización expresa que delimite repositorio, rama, padre directo, archivos, alcance, prohibiciones y condición de parada.

------------------------------------------------------------------------

# 25. AUDITORÍA DEL REPOSITORIO PRINCIPAL

Repositorio: `arielwilliam1986-source/SDV-SDI_SGM`. Datos del inventario aportado en la misión documental (02-12-2026), indicando lo que Arena pudo observar de nuevo, en modo de sólo lectura, en la misma fecha:

-   **Tamaño informado por GitHub API:** 155237 KB, aproximadamente **151,6 MiB**. Observado por Arena el 02-12-2026: `size = 155237` KB (coincidente).
-   **Inventario de `main`:** 90 *blobs* y **ningún archivo de audio** en las extensiones revisadas. No rehecho por Arena en esta sesión.
-   **Archivo de mayor tamaño identificado:** `alineacion_curvas_reducidas.json`, aproximadamente **8,94 MiB**. No rehecho por Arena en esta sesión.
-   **18 ramas** y los PR correspondientes en el inventario realizado. Observado por Arena el 02-12-2026: 18 ramas remotas; PR #1, #2 y #4 abiertos; PR #3 cerrado/fusionado.
-   Se localizaron **fixtures de audio en ramas técnicas**, que **no deben confundirse con los audios originales de referencia del usuario**. Éstos se describen en §26 y se encuentran en una biblioteca independiente.
-   Los **archivos de evidencia S5** y otros **JSON voluminosos** contribuyen al tamaño del repositorio.

**Pendiente:** el análisis completo del historial de objetos Git para determinar si los audios originales de 30 segundos estuvieron alguna vez versionados. Hasta realizarlo, la cuestión es **UNKNOWN**.

**Prohibición vigente:** no eliminar ramas, archivos, fixtures ni evidencias. Cualquier reducción de tamaño o limpieza requeriría análisis previo y autorización expresa; no forma parte de esta actualización.

------------------------------------------------------------------------

# 26. BIBLIOTECA INDEPENDIENTE DE AUDIO DE REFERENCIA

Repositorio: `arielwilliam1986-source/SDV-SDI_SGM_AUDIO_REFERENCE`. Ubicación: `ChatGpt_pruebas`.

-   La biblioteca es **independiente del repositorio de motores** (`SDV-SDI_SGM`).
-   Se documentaron **dos referencias** (observado por Arena el 02-12-2026, sólo lectura, por los nombres de los directorios):
    -   **Theatre Of Tragedy — Highlights** (`Theatre Of Tragedy - Highlights_30s_extracted`).
    -   **Tristania — Lethean River** (`Tristania - Lethean River_30s_extracted`).
-   Contenido documentado de **cada referencia**: un **audio original de 30 segundos**, los resultados de **Reverb Removal anvuew v2 mt3** y de **Reverb Removal sucial mt4**, y **cuatro archivos SDV parciales**. Observado por Arena: en cada referencia hay un fichero `.wav` y los subdirectorios `01_Reverb_Removal_anvuew_v2_mt3`, `02_Reverb_Removal_sucial_mt4` y `03_SDV_Parciales`. Arena no abrió ni procesó ningún audio.
-   **No afirmar que Cris ha escuchado o procesado estos audios.** Nada de lo aquí registrado implica escucha, procesamiento ni adjudicación de calidad por parte de Cris.
-   Arena no modificó este repositorio.

**Orientación futura (no es autorización):** las pruebas comparativas de motores deberían utilizar **las mismas referencias**, con **parámetros documentados**, **identificación SHA-256** de cada entrada y salida, **análisis estéreo** completo y **escucha crítica** del usuario, en coherencia con §18.3. Cualquier prueba con estos audios requiere autorización expresa.

------------------------------------------------------------------------

# 27. ESTADO DE CODERABBIT

Repositorio de laboratorio: `arielwilliam1986-source/SDV-SDI_SGM_CODERABBIT_LAB`.

-   **PR #1:** prueba de configuración con archivo sintético. Estado observado por Arena el 02-12-2026 (sólo lectura): **abierto, no fusionado**; 1 commit y 1 archivo cambiado. La rama `main` del laboratorio contiene `.coderabbit.yaml` (1110 bytes) y `README.md`.
-   **Configuración `.coderabbit.yaml` inspeccionada.** Se informó una **revisión completa sin comentarios accionables** y con un **riesgo de merge mínimo**. Es un resumen informado por la herramienta: no es adjudicación de Cris ni autorización de merge.
-   **Análisis estático de `MOTOR_SEP_SDV-SDI_v3.py`** (motor D de §18.1), con **ocho hallazgos** clasificados por Cris:
    -   **Confirmados:** 1, 2, 3, 5, 6 y 8.
    -   **Plausible:** 4.
    -   **Parcialmente confirmado:** 7.
-   La revisión fue **exploratoria**. **No se autorizó implementar correcciones derivadas de esos hallazgos**; quedan registrados como pendientes de decisión de Cris.
-   **No confundir CodeRabbit Review con Coding Agent** ni asumir autorización para **reparaciones automáticas**: ninguna corrección automática propuesta por la herramienta ha sido autorizada, aplicada o revisada.

Observación adicional de Arena (02-12-2026, sólo lectura; no consta en el inventario aportado): existe también un **PR #2** abierto en el laboratorio, creado desde la rama del bot `coderabbit/use-preferred-name/…` sobre la rama de PR #1 («Document the CodeRabbit configuration probe»). No se ha revisado ni fusionado; se registra únicamente para que no pase desapercibido.

---

**FIN DE LA ACTUALIZACIÓN 02-12-2026**

Este archivo es un respaldo del estado conocido al 02-12-2026. Los commits, ramas, PR y resultados deben volver a verificarse en GitHub antes de ejecutar nuevas acciones. Este documento no autoriza la ejecución de C7, audio real, cambios DSP, merge ni producción.
