# AT-01-R5 — H3 Android Anchor + Reporting

**Estado global:** corrección aplicada y **verificada en Linux**. Android 16 / Termux: **`UNKNOWN` / `NOT_RUN`**.
**PC-02 validado:** **NO**. **Fase 0 validada:** **NO**. **Ganador B1/B2:** ninguno declarado.
**Aceptación:** pendiente de auditoría independiente de Cris.

---

## 1. Qué corrige

| Alcance | Defecto | Corrección |
| --- | --- | --- |
| **A — Anclaje H3** | R4 abría `/` con `O_RDONLY\|O_DIRECTORY\|O_NOFOLLOW` y descendía desde ahí; en Android 16 esa apertura devuelve **EACCES**, así que la validación del destino era imposible | **Anclaje privado**: ancla = ancestro accesible más profundo del destino (nunca `/`), descenso relativo componente a componente con `O_DIRECTORY\|O_NOFOLLOW`, `lstat`/`fstat` de `(st_dev, st_ino)` y tipo, relectura de cada componente (testigo de sustitución) y reapertura del destino con `O_RDONLY` para acreditar que está vacío |
| **B — Informe** | si la validación de una ubicación fallaba y luego fallaba la escritura de `--json-out`, la excepción escapaba de `main()`: **traceback** y diagnóstico perdido | `_attempt_json_out()` captura el fallo, lo registra en `json_out`, **conserva** el resultado de cada ubicación, imprime siempre el informe y **no declara PASS** sin evidencia canónica persistida; `BaseException` se re-propaga |

H1, H2, H3-A y H3-B **no cambian**. R4 y la fuente congelada **no se tocan**.

---

## 2. Entregables

| Fichero | Contenido |
| --- | --- |
| `candidata/sonda_pc02_soundfile_io_at01r5.py` | candidata R5 completa (`1.5.1-at01r5`) |
| `DIFF_R4_R5.patch` | diff unificado R4 → R5 (12 hunks, +399/−102) |
| `INFORME_TECNICO_H3_R5.md` | decisiones H3, alternativas evaluadas, ALANCE B, resultados |
| `ANALISIS_SEGURIDAD_Y_LIMITES.md` | modelo de amenaza, defensas, límites, no-declaraciones |
| `RESULTADOS.json` | consolidado de las tres ejecuciones + veredicto y separación Linux/Android |
| `SHA256SUMS.txt` | identidades de todos los entregables |
| `tests/` | suite (17 casos nuevos + 53 de regresión) y herramientas |
| `logs/01_entorno.log` | kernel, distro, glibc y `pip freeze` de los tres entornos |
| `logs/02_suite_env_A_…log` | suite completa, entorno A (numpy 2.4.6 / soundfile 0.14.0 / libsndfile 1.2.2) |
| `logs/03_suite_env_B_…log` | suite completa, entorno B (numpy 1.26.4 / soundfile 0.12.1 / libsndfile 1.2.0) |
| `logs/04_suite_env_C_…log` | entorno mínimo sin numpy/soundfile |
| `logs/05_diff_r4_r5.log` | resumen del diff e identidades R4/R5 |

---

## 3. Identidades

| Artefacto | SHA-256 | Git blob |
| --- | --- | --- |
| R5 `sonda_pc02_soundfile_io_at01r5.py` | `ffe79ba1e03d5168f9481684a325eb70ed1f3ecda60f4b5e69d56fae6f001013` | `f6c3c905277a5246078d856a3682d2fbaf5c9124` |
| R4 `sonda_pc02_soundfile_io_at01r4.py` (**intacta**) | `a340b099630ebb5ba6884a698a934d2040b666e4dac1effb14cb545e6dd7b266` | `e62f5530cd1a6b5238120c52e00e9125029d0c51` |
| Fuente congelada `sonda_pc02_soundfile_io.py` (**intacta**) | `428f43e669471504a7e53d2ca57869c300f23659e113fc3f5f49479c7105081f` | `6a07bdbc208aaf14ad5ba78c9c9ad7df08f08618` |

> La comprobación de la fuente congelada la realiza la propia suite (`R2-X-03`) en cada ejecución; la igualdad se registra en `logs/02`–`04` (`frozen_match : True`).

---

## 4. Cómo reproducir

```sh
# Entorno con pila de audio (ejemplo: venv propio)
python3 -m venv /tmp/venv_r5 && /tmp/venv_r5/bin/pip install numpy soundfile
python3 -B AT01_R5/tests/run_all.py \
        --verbose --json /tmp/res_r5.json --log /tmp/log_r5.log

# Consolidación de las tres ejecuciones en RESULTADOS.json
python3 -B AT01_R5/tests/consolidar_resultados.py \
        --a /tmp/res_A.json --b /tmp/res_B.json --c /tmp/res_C.json \
        --out AT01_R5/RESULTADOS.json

# Verificación de identidades
cd AT01_R5 && sha256sum -c SHA256SUMS.txt
```

No hace falta ningún dispositivo Android. **Las ejecuciones son Linux; no producen evidencia de Android.**

---

## 5. Resultados

| Entorno | Casos | PASS | FAIL | ERROR | NOT_RUN |
| --- | --- | --- | --- | --- | --- |
| A (numpy 2.4.6, soundfile 0.14.0, libsndfile 1.2.2, cffi 2.1.1) | 70 | **70** | 0 | 0 | 0 |
| B (numpy 1.26.4, soundfile 0.12.1, libsndfile 1.2.0, cffi 2.0.0) | 70 | **70** | 0 | 0 | 0 |
| C (sin numpy/soundfile) | 70 | 11 | 0 | 0 | 59 (sin pila de audio) |
| Android 16 / Termux | 70 | — | — | — | **70** |

---

## 6. Límites y prohibiciones respetadas

- No se ejecutó la sonda PC-02 completa: `main()` sólo se invoca con ubicaciones inválidas o con la ejecución de ubicación inyectada.
- No se accedió al teléfono, no se procesó audio real, no se ejecutaron motores SDV/SDI, ni PC-01/PC-03.
- No se modificó R4, ni la fuente congelada, ni `main`, ni el repositorio oficial; no hubo merge ni integración.
- No se publica nada fuera del repositorio de trabajo de esta sesión: la entrega son estos artefactos.
- No se declara PASS de Android por simulación Linux; no se declara PC-02 validado.
