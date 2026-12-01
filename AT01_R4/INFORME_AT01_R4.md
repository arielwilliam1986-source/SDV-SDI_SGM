# AT-01-R4 — Informe: doble flush y atribución del cierre nativo H3-A

**Misión:** ARENA — AT-01-R4, corrección del doble flush y de la atribución del cierre nativo en
`_release_native_sndfile()`.
**Base obligatoria:** `b602c0a44a2529fbf2eb1fbce2867aa8b1fb1fa6` (AT-01-R3, evidencia histórica inmutable).
**Rama de trabajo:** `arena/745dadaf-sdv-sdi-sgm`. `main` no se modifica; sin PR ni merge.
**Fuente congelada:** `herramientas/fase0_termux_6g1/sonda_pc02_soundfile_io.py`,
SHA-256 `428f43e6…5081f`, blob `6a07dbdc…8618`, re-verificada al cerrar este informe. **Sin cambios.**

---

## 1. Hallazgo que se corrige

AT-01-R3 ejecutaba un `sf_obj.flush()` preventivo y, si tenía éxito, `sf_obj.close()`. Pero
`SoundFile.close()` ejecuta **otro** `flush()` antes de `sf_close()`. Un primer flush correcto no
demuestra nada sobre el segundo: si el segundo fallaba, el fallo era indistinguible de un fallo dentro
de `sf_close()` y R3 lo trataba como ambiguo —sin liberar— dejando ≈ 10.9 KB por handle.

Medición del defecto (`logs/13_conteo_flush_por_cierre.log`, libsndfile real): **2 llamadas a flush
por cierre** en R3 frente a **1** en R4.

## 2. Cambio aplicado

`candidata/sonda_pc02_soundfile_io_at01r4.py` — `PROBE_VERSION = "1.5.0-at01r4"`, 2921 líneas,
SHA-256 `a340b099630ebb5ba6884a698a934d2040b666e4dac1effb14cb545e6dd7b266`.
Diff frente a R3: **153 líneas añadidas / 77 eliminadas**, 10 hunks, todos en la cabecera y en la
región `_release_native_sndfile` (+ docstrings de la clase B2). H1, H2 y H3-B **no** cambian.

1. **Se elimina el flush preventivo.** El único flush es el interno de `close()`.
2. **Se instrumenta `flush` en la instancia** durante el cierre: envoltura que delega en
   `SoundFile.flush`, registra `flush_called`/`flush_outcome` y se retira en `finally`
   (`instrumentation_restored`). No se modifica soundfile: ni la clase, ni el módulo, ni `_snd`.
3. **Atribución explícita** del resultado de `close()`:

| Observación | Política | `sf_close` | Estado |
| --- | --- | --- | --- |
| `close()` retorna | `sf_close_por_soundfile` | 1 (soundfile, rc 0) | `CLOSED_CONFIRMED` |
| lanza y el flush observado lanzó | `sf_close_por_propietario_python` + `rc` | 1 (propietario) | confirmado si `rc == 0` |
| lanza, flush `ok`, `_file is None` | `sf_close_despachado_por_soundfile_sin_confirmar` | 1 (soundfile, error) | `CLOSE_ATTEMPTED_UNCONFIRMED` |
| lanza, flush `ok`, `_file` vinculado | `sf_close_no_atribuible_sin_reintento` | 1 (liberación incierta) | `CLOSE_ATTEMPTED_UNCONFIRMED` |
| `_file is None` al intervenir | `handle_ausente_antes_del_cierre` | 0 | `CLOSED_CONFIRMED` |

En ninguna rama se ejecuta `sf_close` dos veces. La rama propia sólo se alcanza cuando el flush
observado prueba que la etapa `sf_close` no ocurrió (y `flush()` no puede liberar el handle: en
lectura es un no-op documentado). Ver `ANALISIS_DOUBLE_FLUSH.md` y `ANALISIS_CIERRE_NATIVO.md`.

## 3. Evidencia

**Instrumentación fiable** (`logs/14_instrumentacion_flush.log`, 0.12.1 y 0.14.0 con libsndfile
real): `close()` invoca `self.flush()` exactamente una vez y la envoltura lo captura; la envoltura
delega en el método real; al retirarla, `flush` vuelve a resolverse por clase y el objeto queda
cerrado normalmente; `__del__` posterior no entra en libsndfile. `SoundFile.__setattr__` sólo
intercepta meta-datos de texto (`DOCUMENTED_FACT`), de modo que el atributo de instancia es legítimo
y no altera la clase.

**El caso que R3 no resolvía** (`logs/11_leak_h3a.log`, modo `class_flush_fail`: falla el flush
interno, 300 iteraciones × 3 entornos):

| candidata | estado | `sf_close` | flush/iter | heap retenido |
| --- | --- | --- | --- | --- |
| R3 | 300 × `CLOSE_ATTEMPTED_UNCONFIRMED` | 0 | 2.00 | 10 913.8 / 10 913.1 / 10 913.2 B/iter |
| R4 | 300 × `CLOSED_CONFIRMED` | 300 | 1.00 | 9.0 / 7.9 / 8.4 B/iter |

**Cierre normal** (`logs/13`): 1 flush, 1 `sf_close`, `CLOSED_CONFIRMED`, en los tres entornos.

**Rama conservadora que se mantiene** (fallo dentro de `sf_close`, `close_raise`): R3 y R4 idénticas,
sin reintento, `CLOSE_ATTEMPTED_UNCONFIRMED`, ≈ 10.9 KB/handle como coste máximo declarado. Se
prefiere esa retención acotada a una doble liberación silenciosa (`VALIDATE_SNDFILE_AND_ASSIGN_PSF`
devuelve 0 sobre un handle liberado).

## 4. Pruebas

**Suite completa: 53/53 PASS** (0 FAIL, 0 ERROR, 0 NOT_RUN) en los tres entornos
(`RESULTADOS.json`; logs `06`, `07`, `08`): cffi 2.0.0/soundfile 0.12.1/libsndfile 1.2.0;
cffi 2.1.0/0.14.0/1.2.2; cffi 2.1.1/0.12.1/1.2.0.

- **Regresión R3: los 43 casos se conservan** (`test_h1_cffi` 6, `test_h2_exceptions` 10,
  `test_h3_ownership` 10, `test_h3_r3_lifecycle` 13, `test_shared_contract` 4). Modificaciones
  estrictamente necesarias y documentadas:
  - `R2-H3-09` y `H3-A-02`: el campo `pre_flush_ok` desaparece con el flush preventivo; se comprueba
    `flush_outcome == "exception"`. La expectativa de estado no cambia.
  - `test_shared_contract`: versión esperada 1.4.0 → 1.5.0.
  - H3-B-01..05, R2-H1-*, R2-H2-*: sin cambios de expectativa.
- **Casos nuevos R4** (`test_r4_double_flush.py`, 10): `R4-A01` normal · `A02` flush del binding
  falla · `A03` flush interno falla (atribución) · `A04` `sf_close` con error · `A05a/b`
  `KeyboardInterrupt`/`SystemExit` durante el flush (identidad de la excepción preservada, una sola
  liberación, propagación por `_safe_close_handle`) · `A06a/b` interrupción durante `sf_close` (no se
  infiere liberación ni vida del handle; sin reintento) · `A07` `__del__` tras cinco rutas · `A08`
  idempotencia (1 `sf_close`, 1 `close()` de kernel, 5 llamadas).

**Separación de evidencia:** `REAL_LIBSNDFILE` (soundfile y libsndfile reales, con `SndSpy` que
**delega** en el binding y sólo falla en la función forzada), `injección` (fallo provocado en un
punto concreto) y `ESTÁTICO` (función pura `_native_release_confirmed`). Ningún fake se presenta como
comportamiento nativo; `sf_obj.closed` no se usa como prueba de liberación.

## 5. Dictamen

- **Doble flush:** investigado y eliminado con evidencia (2 → 1 flush por cierre).
- **Atribución:** el fallo del flush interno se distingue del fallo de `sf_close` observando la única
  llamada a `flush`, sin modificar soundfile; el caso del flush ya no queda ambiguo ni fuga.
- **Rutas ambiguas:** permanecen `CLOSE_ATTEMPTED_UNCONFIRMED` (`sf_close` con error, `sf_close`
  interrumpido, instrumentación no disponible) y están delimitadas y medidas.
- **Doble liberación:** no demostrada en ninguna ruta; las ramas son mutuamente excluyentes.
- **Propiedad:** el propietario del handle se decide por evidencia (§2) y la rama de liberación
  propia cumple las cinco obligaciones exigidas (`ANALISIS_CIERRE_NATIVO.md` §3).
- **Límite declarado:** si `sf_close` lanza tras entrar en C, no hay observador fiable: `UNKNOWN`,
  sin reintento.

**No se declara H3-A aceptado por esta misión.** La adjudicación final corresponde a Cris tras
revisar el commit, el código, las pruebas y los registros. Tampoco se declara PC-02 validado, ni
Fase 0 autorizada, ni comportamiento demostrado en Android/Termux.

## 6. Evidencia reproducible

| Log | Contenido |
| --- | --- |
| `01`–`03` | matriz CFFI/ABI por entorno |
| `04` | defectos sobre la fuente congelada (idéntico a R2/R3) |
| `05` | línea base B1/B2 de la candidata |
| `06`–`08` | suite completa (53 casos) por entorno |
| `09`, `09b` | código instalado de `close`/`__del__`/`flush`/`closed` |
| `10` | identidad de inodo y `kcmp(KCMP_FILE)` (H3-B, sin cambios) |
| `11` | retención de heap: R2/R3/R4 en `flush_fail`, `close_raise` y `class_flush_fail` |
| `12` | inventario de entorno |
| `13` | conteo de flush por cierre: R3 = 2, R4 = 1 |
| `14` | instrumentación de instancia: mecanismo, delegación, restauración y fuentes |

## 7. Reproducción

```bash
# desde la raíz del repositorio; -B evita escribir bytecode
python3 -B AT01_R4/tests/run_all.py \
    --json AT01_R4/RESULTADOS.json \
    --log  AT01_R4/logs/06_suite_cffi_2.0.0_soundfile_0.12.1.log

python3 -B AT01_R4/tests/flush_count_probe.py \
    AT01_R3/candidata/sonda_pc02_soundfile_io_at01r3.py \
    AT01_R4/candidata/sonda_pc02_soundfile_io_at01r4.py

python3 -B AT01_R4/tests/leak_probe_h3a.py --iters 300 --mode class_flush_fail \
    --fail-flush-call 2 --module AT01_R3/candidata/sonda_pc02_soundfile_io_at01r3.py
python3 -B AT01_R4/tests/leak_probe_h3a.py --iters 300 --mode class_flush_fail \
    --fail-flush-call 1 --module AT01_R4/candidata/sonda_pc02_soundfile_io_at01r4.py

python3 -B AT01_R4/tests/instrumentation_probe.py
```

## 8. Límites y prohibiciones respetadas

`NOT_RUN`: Android/Termux, dispositivo real, `kcmp` en dispositivo, concurrencia multi-hilo, versiones
de soundfile/libsndfile distintas de 0.12.1/0.14.0 y 1.2.0/1.2.2. No se ejecutó `main()`, ni PC-01,
ni PC-02 completo, ni PC-03, ni audio real, ni motores SDV/SDI, ni integración en producción. No se
modificó la fuente congelada, ni `main`, ni AT-01-R2/AT-01-R3.
