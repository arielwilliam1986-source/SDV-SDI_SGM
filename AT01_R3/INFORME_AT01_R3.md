# AT-01-R3 — Informe de corrección del ciclo de vida de recursos B2 (H3-A / H3-B)

**Misión:** ARENA — AT-01-R3, corrección puntual del ciclo de vida de recursos B2, alcance
exclusivamente H3 de AT-01-R2.
**Base:** `ffcf841dbbb8cfb59b8d5f39fa3e851c1c23c4a9` (AT-01-R2, evidencia histórica inmutable).
**Rama autorizada:** `arena/745dadaf-sdv-sdi-sgm`. `main` no se modifica; no hay PR ni merge.
**Fuente canónica congelada:** `herramientas/fase0_termux_6g1/sonda_pc02_soundfile_io.py`,
SHA-256 `428f43e6…5081f`, re-verificada al cerrar este informe. **Sin cambios.**

---

## 1. Objeto

AT-01-R2 dejó dos preguntas abiertas sobre el cierre de `B2ReopenVerifiedReader`:

- **H3-A.** Si `soundfile.SoundFile.close()` falla antes de despachar `sf_close`, la candidata R2
  fijaba `_file = None` y cerraba `fd_r`. ¿Queda un `SNDFILE*` abierto? ¿Con qué consecuencias?
- **H3-B.** Si el número de `fd_r` se reutiliza, ¿qué garantiza la verificación
  `(st_dev, st_ino)` antes de cerrar? ¿Puede el cierre afectar a un descriptor ajeno?

La prioridad fijada fue explícita: **no cambiar una fuga de descriptor por una fuga de handle
nativo**, ni convertir la identidad de inodo en una garantía de propiedad.

## 2. Qué cambia en la candidata

`candidata/sonda_pc02_soundfile_io_at01r3.py` — `PROBE_VERSION = "1.4.0-at01r3"`,
2840 líneas, SHA-256 `60a1decf750c7cbdcadb06f9a72da4416d9a0957c9eec4379cd37317fbb227ec`.

Los cambios están confinados a dos zonas (diff completo: 222 líneas añadidas / 28 eliminadas, 10 hunks,
ninguno por debajo de la cabecera):

| Zona | Cambio |
| --- | --- |
| cabecera | `PROBE_VERSION` 1.4.0-at01r3; `CANDIDATE_PROVENANCE` con padre `ffcf841d…` y sha de la candidata R2; nota de alcance en el docstring del módulo |
| clase `B2ReopenVerifiedReader` (L1016+) | docstring con la política H3-A/H3-B; nuevos campos `native_release`, `native_close_calls`, `identity_strength`, `ownership_discipline`; `close()` reescrito (liberación nativa antes del descriptor, blindaje `base_exc`) |
| helpers nuevos (L1544–1720) | `_release_native_sndfile()` y `_native_release_confirmed()`; `_append_error()` |
| docstring | `_neutralize_sf_object()` declara que **no** libera el handle nativo |

**H1 y H2 no se tocan.** Prueba: los 20 casos `R2-H1-*` y `R2-H2-*` se ejecutan **sin modificar**
contra la candidata R3 y pasan en los tres entornos; el diff no contiene ningún hunk en las regiones
de evaluación de H1/H2. Los cinco estados canónicos se conservan sin añadir ninguno
(`R2-H3-07`).

## 3. H3-A — dictamen

**Hecho central (`DOCUMENTED_FACT`).** En soundfile 0.12.1 y 0.14.0 el cuerpo de `close()` es el
mismo: `flush()` → `sf_close(self._file)` → `self._file = None` → `_error_check(err)`. Y `sf_close`
de libsndfile 1.2.0/1.2.2 termina siempre en `free (psf)` (`psf_close` no tiene retornos tempranos).
Por tanto `_file = None` **no libera** el handle: sólo evita que `close()`/`__del__` vuelvan a
entrar. La “neutralización” de R2 era, en realidad, una fuga.

**Medición (`EXPERIMENTAL_RESULT`, 300 iteraciones × 3 entornos, `logs/11_leak_h3a.log`).**

| vía | retención de heap | `sf_close` | estado |
| --- | --- | --- | --- |
| R2 (neutralizar + cerrar fd) | ≈ **10 914 B/iteración** | 0 | `CLOSE_ATTEMPTED_UNCONFIRMED` ×300 |
| R3 (liberación propia única) | ≈ **9–13 B/iteración** | 300 (1/iter) | `CLOSED_CONFIRMED` ×300 |

**Política adoptada.** `close()` delega en `_release_native_sndfile()`, que garantiza **una sola
liberación** con atribución explícita del fallo:

1. pre-flush protegido (no-op demostrable en modo lectura: `psf_fsync` sólo hace `fsync` en
   escritura). Si falla, el fallo es **anterior** a `sf_close` ⇒ liberación propia única
   (`sf_close_por_propietario_python`, confirmada sólo con `rc == 0`);
2. con el pre-flush verificado, `sf_obj.close()`: si retorna, liberó soundfile
   (`sf_close_por_soundfile`); si lanza con `_file is None`, soundfile ya liberó y devolvió error
   (`sf_close_despachado_por_soundfile_sin_confirmar`); si lanza con `_file` vinculado, el fallo
   ocurrió **dentro** de `sf_close` y **no se reintenta**
   (`sf_close_no_atribuible_sin_reintento`);
3. en todos los casos el handle se neutraliza **antes** de cerrar `fd_r`, para que ninguna ruta
   posterior use un descriptor reciclado;
4. `CLOSED_CONFIRMED` exige `_native_release_confirmed()` **y** descriptor cerrado **y** ninguna
   `BaseException` pendiente.

**Residual declarado (`UNKNOWN` acotado).** La rama “no atribuible” deja el cierre sin confirmar y
cuesta ≈ 10.9 KB por handle si llegara a ocurrir. Se prefiere esa fuga acotada a una doble liberación
silenciosa: sobre un handle ya liberado, `VALIDATE_SNDFILE_AND_ASSIGN_PSF` devuelve 0 sin liberar
nada (lectura de memoria liberada), de modo que un segundo `sf_close` podría “confirmar” un cierre
que no hizo. Con el binding inspeccionado, esa rama no se reprodujo (`H3-A-03b` la fuerza con un
proxy para fijar el comportamiento).

**Dictamen H3-A:** *política inequívoca adoptada con evidencia*; la fuga del escenario crítico queda
eliminada y el único caso no demostrable está delimitado, medido y probado (no se reintenta).
No se afirma liberación microscópica por objeto: la evidencia es la medición agregada de heap.

## 4. H3-B — dictamen

**Hecho central (`DOCUMENTED_FACT` + `EXPERIMENTAL_RESULT`).** `(st_dev, st_ino)` identifica un
**inodo**, no una descripción de archivo abierta. Medido en `logs/10_h3b_identidad_inodo.log`: dos
`open()` del mismo archivo y `dup()` dan identidad **idéntica**; otro archivo da identidad distinta.
`kcmp(KCMP_FILE)` —única discriminación de OFD en Linux— devuelve **`ENOSYS` (38)** en este entorno.

**Escenarios medidos** (`H3-B-01..05`, libsndfile real):

| Escenario | Resultado |
| --- | --- |
| número reciclado con **otro** inodo | `identidad_divergente` ⇒ **no se cierra**; el descriptor reciclado sigue legible; estado `CLOSE_ATTEMPTED_UNCONFIRMED` |
| número reciclado con el **mismo** inodo | identidad idéntica ⇒ **se cierra el número**; `CLOSED_CONFIRMED`; la OFD dueña sigue viva ⇒ **límite declarado**, probado explícitamente (no se cubre con la prueba de otro inodo) |
| cierre externo controlado | `fstat` previo falla ⇒ estado `CLOSE_ATTEMPTED_UNCONFIRMED`; no se confirma lo que no se hizo |
| segundo/tercer `close()` | `sf_close` 1 vez, `close()` de kernel 1 vez, estado estable |
| descriptor ajeno vivo | intacto y legible |

**Garantías declaradas** (`ownership_discipline = "EXCLUSIVA_EN_PROCESO_MONOHILO"`): no cerrar a
ciegas si el `fstat` falla o la identidad diverge; cierre único; ningún cierre global; ninguna
confirmación sin `close()` verificado; propiedad válida sólo mientras `fd_r` no salga del objeto.

**Lo que no se garantiza:** que `(st_dev, st_ino)` identifique una OFD; que `fstat` + `close` elimine
la carrera TOCTOU; la propiedad frente a un reciclaje con el mismo inodo; seguridad multi-hilo.
`UNKNOWN` en dispositivo (disponibilidad de `kcmp`).

**Dictamen H3-B:** *garantías delimitadas y probadas*; la exposición por mismo inodo queda
documentada y acotada al número de descriptor, sin prometer una propiedad que el proceso no puede
demostrar sin cooperación de todos los participantes.

## 5. Pruebas

Suite: **43 casos, 43 PASS, 0 FAIL, 0 ERROR, 0 NOT_RUN** en los tres entornos
(`RESULTADOS.json`, logs `06`, `07`, `08`). Distribución: `test_h1_cffi` 6, `test_h2_exceptions` 10,
`test_h3_ownership` 10, `test_h3_r3_lifecycle` 13, `test_shared_contract` 4.

Casos nuevos de esta misión (`test_h3_r3_lifecycle.py`):

| Caso | Escenario exigido | Evidencia |
| --- | --- | --- |
| `H3-A-01` | cierre normal y liberación | libsndfile real + contador en el binding |
| `H3-A-02` | excepción **antes** de `sf_close` (fallo de `flush`) | inyección en `sf_write_sync` sobre binding real |
| `H3-A-03` | excepción **durante/después** de `sf_close` (retorna error) | libsndfile real |
| `H3-A-03b` | `sf_close` levanta sin liberar: un solo intento, sin reintento | inyección |
| `H3-A-04` | destrucción posterior al cierre (`__del__`, segundo `close()`) | libsndfile real |
| `H3-A-05` | ausencia de doble liberación (soundfile + propietario) | libsndfile real |
| `H3-A-06` | `CLOSED_CONFIRMED` exige liberación demostrada | estático (función pura) |
| `H3-A-07` | fallo inesperado de la liberación no filtra el descriptor | inyección |
| `H3-B-01` | reutilización con **otro** inodo | `dup2` (kernel) |
| `H3-B-02` | reutilización con el **mismo** inodo (límite) | `dup2` (kernel) |
| `H3-B-03` | cierre externo concurrente controlado | `EBADF` |
| `H3-B-04` | segundo `close()` de la clase | contador en `_os_close` |
| `H3-B-05` | ausencia de cierre de descriptor ajeno | kernel |

Separación de evidencia declarada en cada caso (`REAL_LIBSNDFILE`, `injección`, `ESTÁTICO`). Ningún
fake se presenta como evidencia nativa. `sf_obj.closed` **no** se usa como prueba de liberación
(`H3-A-02` la considera insuficiente y exige `native_release["rc"] == 0`).

**Cambio de expectativa en un caso heredado:** `R2-H3-09` esperaba
`CLOSE_ATTEMPTED_UNCONFIRMED` en el escenario de fallo antes de `sf_close`. Con la política R3 ese
escenario ahora libera el handle una vez y confirma el cierre; el caso se actualizó y se documentó
en el propio test. Los otros 29 casos de R2 pasan sin modificar.

## 6. Evidencia reproducible (logs)

| Log | Contenido |
| --- | --- |
| `01`–`03` | matriz CFFI/ABI por entorno (`h1_matrix_probe.py`) |
| `04` | reproducción de defectos sobre la fuente congelada (idéntico a R2: H1 abre con `FAIL`, H3-F1 fuga, H2-F2 asimetría) |
| `05` | línea base B1/B2 de la candidata |
| `06`–`08` | suite completa en cada entorno (43 casos) |
| `09`, `09b` | inspección del `close()`/`__del__`/`flush()`/`closed` instalados |
| `10` | identidad de inodo y `kcmp(KCMP_FILE)` |
| `11` | retención de heap H3-A: R2 vs R3, modos `flush_fail` y `close_raise`, 300 iteraciones × 3 entornos |
| `12` | inventario de entorno (kernel, glibc, versiones, `kcmp`) |

## 7. Dictamen final

- **H3-A:** corregido con política única y verificable; la fuga de `SNDFILE*` está medida y
  eliminada en el escenario crítico. Residual no atribuible: declarado, medido y sin reintento.
- **H3-B:** límites de la identidad de descriptor demostrados y probados; garantías acotadas a un
  proceso mono-hilo con propiedad exclusiva. Exposición por mismo inodo documentada.
- Candidata **trazable**: padre `ffcf841d…`, fuente congelada intacta, hashes en `SHA256SUMS.txt`.

**No se declara:** PC-02 validado, Fase 0 aprobada ni comportamiento demostrado en Android/Termux.
No se ejecutó `main()`, ni PC-01/PC-02/PC-03, ni audio real, ni motores SDV/SDI, ni Fase 0.
La candidata queda a revisión de Cris antes de cualquier validación dinámica.

## 8. Reproducción

```bash
# desde la raíz del repositorio; -B evita escribir bytecode
python3 -B AT01_R3/tests/run_all.py \
    --json AT01_R3/RESULTADOS.json \
    --log  AT01_R3/logs/06_suite_cffi_2.0.0_soundfile_0.12.1.log

python3 -B AT01_R3/tests/inspect_soundfile_close.py   # evidencia DOCUMENTED_FACT de H3-A
python3 -B AT01_R3/tests/identity_probe_h3b.py        # identidad de inodo + kcmp
python3 -B AT01_R3/tests/leak_probe_h3a.py --iters 300 \
    --module AT01_R3/candidata/sonda_pc02_soundfile_io_at01r3.py --mode flush_fail
```

## 9. Limitaciones

`NOT_RUN`: Android/Termux, dispositivo real, `kcmp` en dispositivo, concurrencia multi-hilo,
versiones de soundfile/libsndfile distintas de las inspeccionadas (0.12.1/0.14.0 y 1.2.0/1.2.2).
`UNKNOWN`: liberación nativa observable por objeto; atribución de una excepción lanzada **dentro**
de `sf_close` con el handle aún vinculado. Ambas quedan declaradas en los análisis H3-A/H3-B.
