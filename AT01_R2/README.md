# AT01_R2 — versión candidata correctiva de PC-02 H2 (SoundFile / libsndfile)

Artefacto de laboratorio de la misión **AT-01-R2**. **No** es una sonda de Fase 0, **no** se integra en `main` y
**no** sustituye a la fuente congelada.

## Contenido

| Ruta | Qué es |
| --- | --- |
| `INFORME_AT01_R2.md` | Informe ejecutivo y dictamen de H1/H2/H3 |
| `ANALISIS_H1_CFFI.md` | Análisis de la declaración CFFI de `SF_VIRTUAL_IO` |
| `ANALISIS_H2_EXCEPTIONS.md` | Contrato de excepciones en la frontera C |
| `ANALISIS_H3_RESOURCE_OWNERSHIP.md` | Propiedad y cierre de `fd_r` (y del ancla) |
| `candidata/sonda_pc02_soundfile_io_at01r2.py` | Versión candidata (`PROBE_VERSION = "1.3.0-at01r2"`) |
| `tests/` | Suite sintética (30 casos) + utilidades + reproductores de defectos |
| `logs/` | Logs completos de ejecución (matriz CFFI, defectos, línea base, suite en 3 entornos) |
| `RESULTADOS.json` | Resultado por caso, entorno, hashes y veredicto |
| `SHA256SUMS.txt` | Huellas de todos los artefactos |

## Reproducción

```bash
# desde la raíz del repositorio
python3 -B AT01_R2/tests/run_all.py \
    --json AT01_R2/RESULTADOS.json \
    --log  AT01_R2/logs/06_suite_cffi_2.0.0_soundfile_0.12.1.log

# experimentos auxiliares
python3 -B AT01_R2/tests/h1_matrix_probe.py            # matriz ABI vs API de cffi
python3 -B AT01_R2/tests/reproduce_frozen_defects.py   # defectos sobre la fuente congelada
python3 -B AT01_R2/tests/baseline_report.py            # línea base B1/B2 completa
```

`-B` evita escribir bytecode. La suite sólo requiere `numpy`, `soundfile` y `cffi`; si faltan, los casos afectados
se marcan `NOT_RUN` con su motivo.

## Límites

No se ejecutó `main()`, ni PC-01/PC-02/PC-03 completos, ni ninguna ruta Android/Termux, ni audio real.
PC-02 **no** se declara validado y la Fase 0 **no** está autorizada.
