# Informe técnico — PC-02 R6 / C6 en Android 16 / Termux ARM64

**Misión:** AT-01-R6-C6 — documentación y publicación de la validación Android
**Dictamen adjudicado por Cris:** **PC-02 R6 / C6 → PASS para el almacenamiento privado de Termux en Android 16 ARM64**
**Carácter del documento:** consolidación documental de una ejecución **realizada por el usuario**. No se ha ejecutado nada para producirlo.

---

## 1. Resumen ejecutivo

La candidata `1.5.2-at01r6` se ejecutó en Termux (Android 16, ARM64) sobre una sesión privada
`fase0_pc02_R6_20261201T133954Z_16611`. En esa ejecución:

- **B1 (PreadVirtualIO)** y **B2 (ReopenVerifiedFD)** devolvieron **PASS** en **WAV** y en **FLAC**;
- las diferencias PCM frente a las referencias independientes fueron **0.0** en las cuatro celdas;
- la validación **H3** del anclaje terminó en **PASS** con la estrategia
  `anclaje_privado_descenso_relativo`, sin abrir `/` y sin seguir enlaces;
- los artefactos sintéticos quedaron en disco, con identidades y SHA-256 verificados en una
  comprobación posterior de sólo lectura;
- `rc_run=0`, `rc_helper=0`, `resultado_sonda=PASS`, `resultado_global=PASS`, `C6_EXIT_CODE=0`,
  `C6=PASS`, sin borrado automático;
- **no se declara ganador** entre B1 y B2 (`winner_declared=null`).

---

## 2. Identidad de la candidata ejecutada

| Campo | Valor |
| --- | --- |
| Fichero | `AT01_R6/candidata/sonda_pc02_soundfile_io_at01r6.py` |
| Versión | `1.5.2-at01r6` |
| SHA-256 | `cef96275a0f644549cb7412169e3986c699c034f5b4acfaf62f54b856044709f` |
| Git blob | `b986cf3d8c04349bd1128c85fd68ef16e2df0a56` |

La candidata **no se ha descargado, modificado ni reconstruido** en esta misión: los tres valores
coinciden con los publicados en `AT01_R6/` (commit `35ac76c`). La candidata **no se incluye** en esta
entrega documental.

---

## 3. Entorno real de ejecución

| Componente | Valor |
| --- | --- |
| Dispositivo | Xiaomi 2311DRK48G |
| Sistema | Android 16 (SDK 36) |
| Arquitectura | ARM64 / aarch64 |
| Termux | `0.119.0-beta.3` |
| UID | `10070` |
| Python | `3.14.6` |
| NumPy | `2.5.4` |
| CFFI | `2.1.0` |
| SoundFile | `0.14.0` |
| libsndfile | `1.2.2` |

| Sesión | Valor |
| --- | --- |
| Nombre | `fase0_pc02_R6_20261201T133954Z_16611` |
| Marca de ejecución de la sonda | `2026-12-01T13:48:48Z` |

> Nota de coherencia: el prefijo `fase0_pc02_` y el patrón `pc02_run_<utc>_<pid>` del directorio
> generado (`pc02_run_20261201T134848Z_18509`) corresponden al protocolo de sesión privada descrito
> en `PC02_ANDROID_PREP_01/COMANDOS_TERMUX_PROPUESTOS.md`, que **no se ha modificado**.

---

## 4. Método

1. **Ejecución única de la sonda** en la sesión privada, invocada a través del helper **C6** del
   protocolo Termux, que captura por separado el código de la sonda (`rc_run`) y el del helper
   (`rc_helper`) y propaga el de la sonda sin normalizarlo.
2. **La sonda** valida H3 el destino, crea el subdirectorio de ejecución, genera los sintéticos WAV y
   FLAC, construye referencias PCM independientes, ejecuta B1 y B2 y escribe el JSON de resultados.
3. **Comprobación posterior, exclusivamente de lectura:** se reabrieron el directorio y los dos
   ficheros para verificar tipo, identidad, tamaño y SHA-256 contra el JSON de la sonda. **No** se
   volvió a ejecutar la sonda.
4. **Persistencia:** `json/resultado.json` fue escrito por la sonda y después abierto y parseado
   correctamente.

Todo lo anterior se documenta **según los datos suministrados**; los logs completos no forman parte
de este paquete (§10).

---

## 5. Resultados de las alternativas

### 5.1 Estado por formato

| Formato | B1 — PreadVirtualIO | B2 — ReopenVerifiedFD |
| --- | --- | --- |
| WAV | **PASS** | **PASS** |
| FLAC | **PASS** | **PASS** |

### 5.2 Diferencias PCM

| Formato | Alternativa | Reader 1 | Reader 2 |
| --- | --- | --- | --- |
| WAV | B1 | 0.0 | 0.0 |
| WAV | B2 | 0.0 | 0.0 |
| FLAC | B1 | 0.0 | 0.0 |
| FLAC | B2 | 0.0 | 0.0 |

### 5.3 Referencias independientes

| Formato | Método | SHA-256 | `cross_check_max_abs_diff` |
| --- | --- | --- | --- |
| WAV | `pure_python_riff_ieee754_parser_plus_analytic_f32_ground_truth` | `82aca38d16eba3b6f26d86ec5c1c79c296f0111702076ff4dd3d9b8990563fd2` | `0.0` |
| FLAC | `rfc9639_streaminfo_plus_inmemory_bytesio_verified_against_exact_int16` | `1e4d809d25a5c3e62f4c36a0ef2eb9ad50626a50095ea49da9b0598e9d196326` | `0.0` |

Ninguna de las dos alternativas se apoya en la otra para construir su referencia.

### 5.4 Observaciones por alternativa (tal como fueron suministradas)

**B1 — PreadVirtualIO**

- `partial_read_reassembly_exercised = true` (se ejercitó el reensamblado de lecturas parciales).
- Fases OK: referencia, apertura, seek, lectura, EOF, truncamiento, integridad, verificación final y cierre.
- Estados de cierre `r1`, `r2`, `rt_trunc`, `anchor`: `CLOSED_CONFIRMED`.

**B2 — ReopenVerifiedFD**

- Fases OK: referencia, apertura, seek, lectura, EOF, integridad, verificación final y cierre.
- Truncamiento detectado mediante `VALIDATED_BY_ANCHOR_STAMP_WINDOW`.
- Estados de cierre `q1`, `q2`, `anchor`: `CLOSED_CONFIRMED`.

**Común:** errores de teardown **cero** en las cuatro ejecuciones (WAV/FLAC × B1/B2).

---

## 6. Validación H3 en Termux

**Resultado: PASS** · Estrategia: **`anclaje_privado_descenso_relativo`**

| Comprobación | Resultado |
| --- | --- |
| `root_slash_used` | `false` |
| `symlinks_followed` | `false` |
| Ancla seleccionada | directorio raíz de la sesión privada |
| Flags del ancla | `O_RDONLY\|O_DIRECTORY\|O_NOFOLLOW` |
| Identidad del ancla | confirmada |
| `anchor_realpath_matches` | `true` |
| `anchor_opath_only` | `false` (el ancla se abrió en modo lectura, no con `O_PATH`) |
| Descenso al directorio `privado` | con flags de lectura |
| Identidad del destino | confirmada |
| Directorio destino vacío | confirmado |
| Descriptores | cerrados |

**Es evidencia de dispositivo de que el anclaje H3 de R5/R6 funciona en Android 16:** el
plan y la implementación dejaron de depender de abrir `/`, y en esta ejecución el ancla se obtuvo en
la sesión privada sin tocar la raíz.

### Límites que se conservan (sin rebajar)

- **No se elimina TOCTOU**: queda la ventana entre la última comprobación y el uso.
- **No hay inmunidad frente a procesos del mismo UID.**
- **No se demuestra exclusividad** frente a terceros.
- La validación corresponde **a esta ruta privada y a este dispositivo**; **no se extrapola** al
  almacenamiento compartido (`android_compartido = NOT_EXECUTED`).

---

## 7. Artefactos sintéticos e integridad

**Directorio generado:** `privado/pc02_run_20261201T134848Z_18509`

| Artefacto | Tamaño | `st_dev` | `st_ino` | SHA-256 |
| --- | --- | --- | --- | --- |
| Directorio | — | `65088` | `2385683` | — |
| WAV sintético | `32856` bytes | `65088` | `2408995` | `82aca38d16eba3b6f26d86ec5c1c79c296f0111702076ff4dd3d9b8990563fd2` |
| FLAC sintético | `3176` bytes | `65088` | `2402701` | `1e4d809d25a5c3e62f4c36a0ef2eb9ad50626a50095ea49da9b0598e9d196326` |

**Comprobación posterior de sólo lectura**, resultado confirmado:

1. el directorio es un **directorio real** y su identidad coincide;
2. WAV y FLAC son **archivos regulares**;
3. **tamaños e identidades** coinciden con el JSON de la sonda;
4. los **SHA-256** calculados coinciden con las referencias independientes.

> Observación literal: los SHA-256 de los artefactos coinciden con los SHA-256 declarados para sus
> referencias independientes, tal como fueron suministrados. Se documenta la coincidencia; no se le
> atribuye aquí un significado adicional.

Los binarios **no se incluyen** en esta entrega documental.

---

## 8. Códigos y persistencia

Salida registrada por el usuario:

```
rc_run=0
rc_helper=0
resultado_sonda=PASS
resultado_global=PASS
C6_EXIT_CODE=0
C6=PASS
NO_BORRADO_AUTOMATICO=TRUE
```

- El JSON `json/resultado.json` fue escrito por la sonda y **abierto y parseado correctamente** después.
- **Claves raíz del JSON persistido** (inspección estructural): `probe_id`, `probe_name`,
  `probe_version`, `timestamp_utc`, `platform`, `dependencies`, `cleanup_policy`, `locations`,
  `status`.
- **No existe una clave raíz `json_out`.** La información `json_out_written=true` y la ruta
  aparecieron en la **salida de consola** de la sonda. No se añade ni se inventa esa clave en el JSON.

---

## 9. Qué no significa este dictamen

El PASS adjudicado **no** significa que:

- PC-02 completo esté terminado;
- el almacenamiento **compartido** Android esté validado (`android_compartido = NOT_EXECUTED`);
- exista ganador entre B1 y B2 (`winner_declared = null`; los tiempos de esta muestra no justifican
  una selección);
- PC-01, PC-03 o PC-04 estén validados;
- la Fase 0 completa esté validada;
- exista autorización para integrar B1 o B2 en Hardened, EVO o MQR;
- el proyecto 6G.1 esté desbloqueado.

---

## 10. Evidencia disponible y evidencia no adjunta

| Evidencia | Estado |
| --- | --- |
| Resultados B1/B2, diferencias PCM, referencias, observaciones, H3, artefactos, códigos | **suministrados** como datos estructurados por el usuario → consolidados aquí |
| `run.txt`, `run_rc.txt`, `resultado.json` | **permanecen en la sesión local de Termux**; **no suministrados como archivos** |
| Logs originales completos de consola | **no disponibles** en este paquete; no se transcriben ni se fabrican |

---

## 11. Trazabilidad histórica

- El resultado histórico de **C6 en R4** fue **`NO_PASS`**. Se **conserva** sin borrar ni reescribir.
- **R6 es una ejecución distinta**, con otra candidata (`1.5.2-at01r6`) y otro resultado (PASS en
  privado). No se reescribe el histórico ni se reinterpreta.
- `PC02_ANDROID_PREP_01/` no se ha modificado.

---

## 12. Comprobaciones pendientes (documentadas, **no ejecutadas**)

Por indicación expresa de la misión, ninguna de estas comprobaciones se ha ejecutado:

1. **Almacenamiento compartido** (`/storage/emulated/0`): `C6` sobre `android_compartido` →
   `NOT_EXECUTED`.
2. **C7 / C8**: inventario y barrera posteriores → no ejecutados.
3. **Repetición con la muestra de tiempos** necesaria para valorar B1 frente a B2: no realizada; por
   eso no hay ganador.
4. **Incorporación de `run.txt`, `run_rc.txt` y `resultado.json`** como adjuntos: pendiente de que el
   usuario los aporte; hoy son evidencia local no adjunta.
5. **Validación de PC-01, PC-03, PC-04 y de la Fase 0 completa**: fuera del alcance de C6.

---

## 13. Declaración final

Se documenta un **PASS** de PC-02 R6 / C6 **para el almacenamiento privado de Termux**, adjudicado por
Cris, sobre un único dispositivo Android 16 ARM64, con la candidata `1.5.2-at01r6` intacta. Esta
carpeta no añade garantías, no declara ganador, no valida el almacenamiento compartido y no modifica
ningún artefacto previo.
