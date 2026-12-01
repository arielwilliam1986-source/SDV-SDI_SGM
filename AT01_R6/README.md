# AT-01-R6 — Coherencia del plan de ejecución H3

**Estado:** corrección aplicada y verificada **en Linux**. **Android/Termux: `NOT_RUN`**.
**R6 no está aceptada:** la adjudicación corresponde a Cris tras auditoría independiente.
**PC-02 no validado. Fase 0 no validada. Ganador B1/B2: ninguno.**

---

## 1. Qué corrige

R5 cambió el anclaje H3 (de abrir `/` a anclar en un ancestro accesible con descenso relativo) pero
dejó intacta la descripción de `--plan`, que seguía diciendo:

> «Abrir '/' como descriptor de directorio y recorrer componente a componente…»

Esa operación **no la ejecuta el código** y, además, **es imposible en el dispositivo**
(`open("/")` ⇒ EACCES). R6 sustituye esa descripción por lo que el código hace de verdad y añade
pruebas que impiden que vuelva a divergir. **No se toca la implementación del anclaje.**

| | R5 (`1.5.1-at01r5`) | R6 (`1.5.2-at01r6`) |
| --- | --- | --- |
| `--plan` / `operations_if_authorized` | «Abrir '/' como descriptor de directorio…» | ancla accesible + descenso relativo + reapertura `O_RDONLY` |
| Bloque estructurado del anclaje | no existe | `h3_anchor` con 12 `claims` verificados |
| Constantes compartidas | etiquetas literales duplicadas | `H3_FLAGS_*_LABEL` usadas por código y plan |
| Pruebas de coherencia | ninguna | 14 (`R6-P-01…P-14`) |
| Comportamiento de validación | — | **idéntico** (70/70 pruebas heredadas) |

---

## 2. Entregables

| Fichero | Contenido |
| --- | --- |
| `candidata/sonda_pc02_soundfile_io_at01r6.py` | candidata R6 (`1.5.2-at01r6`) |
| `DIFF_R5_R6.patch` | diff unificado (9 hunks, `+145/−17`) |
| `INFORME_TECNICO_R6.md` | defecto, cambios, contenido del plan, pruebas, incidencias |
| `ANALISIS_SEGURIDAD_Y_LIMITES.md` | por qué importa un plan deshonesto, garantías, límites |
| `RESULTADOS.json` | consolidado de las tres ejecuciones (84 casos) + veredicto |
| `SHA256SUMS.txt` | identidades de todos los entregables |
| `tests/` | `test_plan_coherence.py` (14) + 8 módulos heredados (70) |
| `logs/01_entorno.log` | kernel, distro, glibc y `pip freeze` de los tres entornos |
| `logs/02_suite_env_A_…log` | suite completa, entorno A (numpy 2.4.6 / soundfile 0.14.0 / libsndfile 1.2.2) |
| `logs/03_suite_env_B_…log` | suite completa, entorno B (numpy 1.26.4 / soundfile 0.12.1 / libsndfile 1.2.0) |
| `logs/04_suite_env_C_…log` | entorno mínimo sin numpy/soundfile |
| `logs/05_diff_r5_r6.log` | resumen del diff, identidades y comparación de los dos planes |

---

## 3. Procedencia

| Artefacto | SHA-256 | Git blob |
| --- | --- | --- |
| **R6** `sonda_pc02_soundfile_io_at01r6.py` | `cef96275a0f644549cb7412169e3986c699c034f5b4acfaf62f54b856044709f` | `b986cf3d8c04349bd1128c85fd68ef16e2df0a56` |
| **R5** (padre, intacta) `sonda_pc02_soundfile_io_at01r5.py` | `ffe79ba1e03d5168f9481684a325eb70ed1f3ecda60f4b5e69d56fae6f001013` | `f6c3c905277a5246078d856a3682d2fbaf5c9124` |
| **R4** (histórica, intacta) `sonda_pc02_soundfile_io_at01r4.py` | `a340b099630ebb5ba6884a698a934d2040b666e4dac1effb14cb545e6dd7b266` | `e62f5530cd1a6b5238120c52e00e9125029d0c51` |
| Fuente congelada (`herramientas/fase0_termux_6g1/…`) | `428f43e669471504a7e53d2ca57869c300f23659e113fc3f5f49479c7105081f` | `6a07bdbc208aaf14ad5ba78c9c9ad7df08f08618` |

Base de la misión: commit `44f42d6b18cd8684d1d260e18200f7efd2cb5566` de
`arielwilliam1986-source/SDV-SDI_SGM`, rama `arena/745dadaf-sdv-sdi-sgm`.

---

## 4. Reproducción

```sh
# Entorno con pila de audio
python3 -m venv /tmp/venv_r6 && /tmp/venv_r6/bin/pip install numpy soundfile

# Suite completa
python3 -B AT01_R6/tests/run_all.py --verbose --json /tmp/res_A.json --log /tmp/log_A.log

# Sólo coherencia del plan (no requiere audio)
python3 -B -m unittest discover -s AT01_R6/tests -p "test_plan_coherence.py" -v

# Consolidación en RESULTADOS.json
python3 -B AT01_R6/tests/consolidar_resultados.py \
        --a /tmp/res_A.json --b /tmp/res_B.json --c /tmp/res_C.json \
        --out AT01_R6/RESULTADOS.json

# Verificación de integridad
cd AT01_R6 && sha256sum -c SHA256SUMS.txt

# El plan, tal cual lo ve un usuario antes de autorizar nada
python3 -B AT01_R6/candidata/sonda_pc02_soundfile_io_at01r6.py --plan
```

---

## 5. Resultados

| Entorno | Casos | PASS | FAIL | ERROR | NOT_RUN |
| --- | --- | --- | --- | --- | --- |
| A (numpy 2.4.6, soundfile 0.14.0, libsndfile 1.2.2, cffi 2.1.1) | 84 | **84** | 0 | 0 | 0 |
| B (numpy 1.26.4, soundfile 0.12.1, libsndfile 1.2.0, cffi 2.0.0) | 84 | **84** | 0 | 0 | 0 |
| C (sin numpy/soundfile) | 84 | 25 | 0 | 0 | 59 (sin pila de audio) |
| Android 16 / Termux | 84 | — | — | — | **84** |

Composición: 14 casos nuevos de coherencia + 70 heredados (anclaje R5-A, informe R5-B, H1, H2,
H3-A, H3-B, doble flush y contrato compartido).

---

## 6. Límites y prohibiciones respetadas

- No se modificó `AT01_R5/`, ni `AT01_R4/`, ni la fuente congelada, ni `main`.
- No se ejecutó PC-02 completo, ni B1/B2 sobre audio real, ni sondas de Fase 0, ni Android/Termux.
- No se procesó música real ni se ejecutaron motores SDV/SDI.
- No se hicieron merges ni integraciones; la publicación se limita a `AT01_R6/`.
- **Todo lo demostrado es Linux.** Android 16/Termux sigue `UNKNOWN`: el plan describe el código,
  no demuestra el comportamiento en el dispositivo.
- No se declara R6 aceptada técnicamente: eso es competencia de Cris.
