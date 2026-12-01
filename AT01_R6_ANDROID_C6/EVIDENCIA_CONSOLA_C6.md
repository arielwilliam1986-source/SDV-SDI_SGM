# Evidencia de C6 — transcripción estructurada de lo suministrado

**Este documento NO contiene logs originales.** Contiene, agrupado por origen, exactamente lo que el
usuario suministró y lo que declaró haber visto en su sesión Termux. No se simula disponer de
salidas completas de consola ni se reconstruyen transcripciones que no fueron entregadas.

**Origen de cada bloque:**

| Bloque | Origen | ¿Es salida literal de consola? |
| --- | --- | --- |
| A | Ficha de entorno declarada por el usuario | No: datos de contexto |
| B | Resultados de la sonda, tal como los suministró el usuario | No: consolidado de valores, no volcado |
| C | Comprobación posterior de sólo lectura, descrita por el usuario | No: resultado descrito |
| D | Inspección estructural del JSON persistido | No: descripción de claves |
| E | Líneas de código de salida transcritas por el usuario | **Sí, tal como fueron transcritas** |
| F | Evidencia local no adjunta | No disponible |

---

## A. Entorno declarado

```
dispositivo      : Xiaomi 2311DRK48G
android          : 16 (SDK 36)
arquitectura     : ARM64 / aarch64
termux           : 0.119.0-beta.3
uid              : 10070
python           : 3.14.6
numpy            : 2.5.4
cffi             : 2.1.0
soundfile        : 0.14.0
libsndfile       : 1.2.2
```

```
sesion           : fase0_pc02_R6_20261201T133954Z_16611
timestamp_sonda  : 2026-12-01T13:48:48Z
candidata        : 1.5.2-at01r6
candidata_sha256 : cef96275a0f644549cb7412169e3986c699c034f5b4acfaf62f54b856044709f
candidata_blob   : b986cf3d8c04349bd1128c85fd68ef16e2df0a56
```

---

## B. Resultados de la sonda (valores suministrados)

### B.1 Estado por alternativa y formato

| Formato | B1 (PreadVirtualIO) | B2 (ReopenVerifiedFD) |
| --- | --- | --- |
| WAV | PASS | PASS |
| FLAC | PASS | PASS |

### B.2 Diferencias PCM

| Formato | Alternativa | Reader 1 | Reader 2 |
| --- | --- | --- | --- |
| WAV | B1 | 0.0 | 0.0 |
| WAV | B2 | 0.0 | 0.0 |
| FLAC | B1 | 0.0 | 0.0 |
| FLAC | B2 | 0.0 | 0.0 |

### B.3 Referencias independientes

| Formato | Método | SHA-256 | `cross_check_max_abs_diff` |
| --- | --- | --- | --- |
| WAV | `pure_python_riff_ieee754_parser_plus_analytic_f32_ground_truth` | `82aca38d16eba3b6f26d86ec5c1c79c296f0111702076ff4dd3d9b8990563fd2` | `0.0` |
| FLAC | `rfc9639_streaminfo_plus_inmemory_bytesio_verified_against_exact_int16` | `1e4d809d25a5c3e62f4c36a0ef2eb9ad50626a50095ea49da9b0598e9d196326` | `0.0` |

### B.4 Observaciones por alternativa

```
B1  partial_read_reassembly_exercised = true
B1  fases OK: referencia, apertura, seek, lectura, EOF, truncamiento,
    integridad, verificacion final, cierre
B1  estados de cierre: r1=CLOSED_CONFIRMED  r2=CLOSED_CONFIRMED
                       rt_trunc=CLOSED_CONFIRMED  anchor=CLOSED_CONFIRMED
```

```
B2  fases OK: referencia, apertura, seek, lectura, EOF, integridad,
    verificacion final, cierre
B2  truncamiento detectado por: VALIDATED_BY_ANCHOR_STAMP_WINDOW
B2  estados de cierre: q1=CLOSED_CONFIRMED  q2=CLOSED_CONFIRMED
                       anchor=CLOSED_CONFIRMED
```

```
teardown_errors = 0   (en las cuatro ejecuciones: WAV/B1, WAV/B2, FLAC/B1, FLAC/B2)
```

### B.5 Validación H3

```
resultado                       : PASS
estrategia                      : anclaje_privado_descenso_relativo
root_slash_used                 : false
symlinks_followed               : false
ancla                           : directorio raiz de la sesion privada
ancla_flags                     : O_RDONLY|O_DIRECTORY|O_NOFOLLOW
ancla_identidad_confirmada      : true
anchor_realpath_matches         : true
anchor_opath_only               : false
descenso_a                      : privado (flags de lectura)
destino_identidad_confirmada    : true
destino_vacio_confirmado        : true
descriptores_cerrados           : true
```

### B.6 Artefactos

```
directorio : privado/pc02_run_20261201T134848Z_18509
             st_dev=65088  st_ino=2385683

WAV        : 32856 bytes
             st_dev=65088  st_ino=2408995
             sha256=82aca38d16eba3b6f26d86ec5c1c79c296f0111702076ff4dd3d9b8990563fd2

FLAC       : 3176 bytes
             st_dev=65088  st_ino=2402701
             sha256=1e4d809d25a5c3e62f4c36a0ef2eb9ad50626a50095ea49da9b0598e9d196326
```

---

## C. Comprobación posterior (sólo lectura, descrita por el usuario)

```
1. el directorio es un directorio real y su identidad coincide          -> OK
2. WAV y FLAC son archivos regulares                                    -> OK
3. tamanos e identidades coinciden con el JSON de la sonda              -> OK
4. los SHA-256 calculados coinciden con las referencias independientes  -> OK
```

No se reejecutó la sonda para obtener esta comprobación: fue una relectura de los artefactos.

---

## D. Inspección de la estructura del JSON persistido

```
fichero          : json/resultado.json
escrito_por      : la sonda
parseado_ok      : true

claves_raiz:
  probe_id
  probe_name
  probe_version
  timestamp_utc
  platform
  dependencies
  cleanup_policy
  locations
  status

clave "json_out" : AUSENTE
```

`json_out_written=true` y la ruta del JSON aparecieron en la **salida de consola** de la sonda, no
como clave del JSON persistido. **No se añade `json_out` al JSON.**

---

## E. Códigos de salida (transcritos por el usuario)

```
rc_run=0
rc_helper=0
resultado_sonda=PASS
resultado_global=PASS
C6_EXIT_CODE=0
C6=PASS
NO_BORRADO_AUTOMATICO=TRUE
```

Interpretación contenida: el código de la sonda y el del helper fueron **0**; C6 propagó el código
de la sonda y terminó en **0**; el resultado global es **PASS**; no hubo borrado automático de
artefactos.

---

## F. Evidencia local no adjunta

| Fichero | Estado | Contenido publicado aquí |
| --- | --- | --- |
| `run.txt` | permanece en la sesión Termux del usuario | **no** (no fue suministrado como archivo) |
| `run_rc.txt` | permanece en la sesión Termux del usuario | **no** (no fue suministrado como archivo) |
| `json/resultado.json` | permanece en la sesión Termux del usuario | **no**; sólo su estructura de claves (§D) |

---

## G. Lo que este documento deliberadamente NO hace

- No reproduce logs completos que no fueron entregados.
- No inventa líneas de salida, marcas de tiempo ni rutas.
- No atribuye al JSON persistido claves que no tiene (`json_out`).
- No declara ganador entre B1 y B2 (`winner_declared=null`).
- No afirma validación del almacenamiento compartido (`NOT_EXECUTED`).
