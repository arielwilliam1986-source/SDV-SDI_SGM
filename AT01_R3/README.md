# AT01_R3 — corrección del ciclo de vida de recursos B2 (H3-A / H3-B)

Artefacto de laboratorio de la misión **AT-01-R3**, derivado de **AT-01-R2**
(`ffcf841dbbb8cfb59b8d5f39fa3e851c1c23c4a9`, conservado como evidencia inmutable en `../AT01_R2/`).
**No** es una sonda de Fase 0, **no** se integra en `main`, **no** modifica la fuente congelada y
**no** sustituye a `herramientas/fase0_termux_6g1/sonda_pc02_soundfile_io.py`.

## Contenido

| Ruta | Qué es |
| --- | --- |
| `INFORME_AT01_R3.md` | Informe ejecutivo y dictamen de H3-A / H3-B |
| `ANALISIS_H3A_NATIVE_HANDLE.md` | Ciclo de vida del `SNDFILE*`: hechos, medición, política y límites |
| `ANALISIS_H3B_FD_REUSE.md` | Qué identifica `(st_dev, st_ino)`, escenarios de reutilización y garantías |
| `candidata/sonda_pc02_soundfile_io_at01r3.py` | Candidata (`PROBE_VERSION = "1.4.0-at01r3"`, 2840 líneas) |
| `tests/` | Suite (43 casos), utilidades, línea base, reproductores e inspecciones |
| `logs/` | Logs completos: matriz CFFI, defectos, línea base, suite en 3 entornos, inspección de `close()`, identidad de inodo, medición de fuga, entorno |
| `RESULTADOS.json` | Resultado por caso, tres corridas, procedencia, hashes y veredicto |
| `SHA256SUMS.txt` | Huellas de todos los artefactos |

## Reproducción

```bash
# desde la raíz del repositorio
python3 -B AT01_R3/tests/run_all.py \
    --json AT01_R3/RESULTADOS.json \
    --log  AT01_R3/logs/06_suite_cffi_2.0.0_soundfile_0.12.1.log

# evidencias específicas de esta misión
python3 -B AT01_R3/tests/inspect_soundfile_close.py    # DOCUMENTED_FACT de H3-A
python3 -B AT01_R3/tests/identity_probe_h3b.py         # identidad de inodo y kcmp(KCMP_FILE)
python3 -B AT01_R3/tests/leak_probe_h3a.py --iters 300 \
    --module AT01_R3/candidata/sonda_pc02_soundfile_io_at01r3.py --mode flush_fail
python3 -B AT01_R3/tests/leak_probe_h3a.py --iters 300 \
    --module AT01_R3/candidata/sonda_pc02_soundfile_io_at01r3.py --mode close_raise
```

`-B` evita escribir bytecode. La suite sólo requiere `numpy`, `soundfile` y `cffi`; si faltan, los
casos afectados se marcan `NOT_RUN` con su motivo. `leak_probe_h3a.py` requiere además glibc con
`mallinfo2`.

## Límites

No se ejecutó `main()`, ni PC-01/PC-02/PC-03 completos, ni ninguna ruta Android/Termux, ni audio
real, ni motores SDV/SDI. PC-02 **no** se declara validado y la Fase 0 **no** está autorizada.
La política H3-B sólo es válida bajo propiedad exclusiva en un proceso mono-hilo
(`ownership_discipline = "EXCLUSIVA_EN_PROCESO_MONOHILO"`).
