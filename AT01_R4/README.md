# AT01_R4 — doble flush y atribución del cierre nativo (H3-A)

Artefacto de laboratorio de la misión **AT-01-R4**, derivado de **AT-01-R3**
(`b602c0a44a2529fbf2eb1fbce2867aa8b1fb1fa6`), que se conserva íntegro en `../AT01_R3/`.
**No** es una sonda de Fase 0, **no** se integra en `main`, **no** modifica la fuente congelada
(`herramientas/fase0_termux_6g1/sonda_pc02_soundfile_io.py`) y **no** sustituye a R2/R3.

## Contenido

| Ruta | Qué es |
| --- | --- |
| `INFORME_AT01_R4.md` | Informe ejecutivo, evidencia y dictamen |
| `ANALISIS_DOUBLE_FLUSH.md` | Orden de etapas, excepciones posibles, atribución y medición del doble flush |
| `ANALISIS_CIERRE_NATIVO.md` | Propiedad del `SNDFILE*`, ruta única de liberación y obligaciones de la liberación propia |
| `candidata/sonda_pc02_soundfile_io_at01r4.py` | Candidata (`PROBE_VERSION = "1.5.0-at01r4"`, 2921 líneas) |
| `tests/` | Suite de 53 casos (43 de regresión R3 + 10 nuevos R4) y sondas de evidencia |
| `logs/` | 14 logs: matriz CFFI, defectos, línea base, suites, inspección de `close()`, identidad de inodo, medición de heap, entorno, conteo de flush, instrumentación |
| `RESULTADOS.json` | 53 casos, tres entornos, procedencia, evidencia de H3-A y regresión declarada |
| `SHA256SUMS.txt` | Huellas de todos los artefactos |

## Reproducción

```bash
# desde la raíz del repositorio
python3 -B AT01_R4/tests/run_all.py \
    --json AT01_R4/RESULTADOS.json \
    --log  AT01_R4/logs/06_suite_cffi_2.0.0_soundfile_0.12.1.log

# evidencias específicas
python3 -B AT01_R4/tests/flush_count_probe.py \
    AT01_R3/candidata/sonda_pc02_soundfile_io_at01r3.py \
    AT01_R4/candidata/sonda_pc02_soundfile_io_at01r4.py      # 2 flush vs 1 flush
python3 -B AT01_R4/tests/instrumentation_probe.py            # envoltura de instancia + fuentes
python3 -B AT01_R4/tests/leak_probe_h3a.py --iters 300 --mode class_flush_fail \
    --fail-flush-call 1 --module AT01_R4/candidata/sonda_pc02_soundfile_io_at01r4.py
python3 -B AT01_R4/tests/identity_probe_h3b.py               # H3-B, sin cambios
```

`-B` evita escribir bytecode. La suite requiere `numpy`, `soundfile` y `cffi`; `leak_probe_h3a.py`
requiere además glibc con `mallinfo2`.

## Límites

No se ejecutó `main()`, ni PC-01/PC-02/PC-03, ni rutas Android/Termux, ni audio real, ni motores
SDV/SDI. PC-02 **no** se declara validado y la Fase 0 **no** está autorizada. La adjudicación de H3-A
corresponde a Cris. La rama "no atribuible" de `sf_close` permanece `UNKNOWN` y sin reintento;
la garantía H3-B sigue siendo la de un proceso mono-hilo con propiedad exclusiva.
