# Informe de corrección de reproducibilidad histórica R6.2 — AT-01-R6.2b — Paquete `AT01_R6_ANDROID_C7_PREP_R6`

**Estado: corrección documental y de reproducibilidad Git. C7 sigue `NOT_EXECUTED`.** Esta misión corrige
exclusivamente la contradicción de `INFORME_TRAZABILIDAD_R6_2.md` §5: el bloque publicado clonaba la rama de sesión
(con el tip en R6.2a o posterior) pero conservaba los comandos y los inventarios de R6.2, de modo que **no
reproducía R6.2** salvo mientras el tip de la rama **era** R6.2. La reproducción histórica ahora fija
explícitamente el commit R6.2 (`8ad2427…`) antes de comprobar sus archivos. No se ha ejecutado nada en Android ni
en Termux, ni la sonda, ni audio, ni acceso a `/storage/emulated/0`; **no se ha ejecutado el banco de 342 casos ni
`--sintaxis`** (ejecutor, resultados y fixtures sin cambios). Los procedimientos A y B de R6.2a
(`00_comandos.sh`, `README.md`) no se modifican.

| Dato | Valor |
| --- | --- |
| Misión | AT-01-R6.2b — corrección de reproducibilidad histórica R6.2 (sección 5 del informe de trazabilidad) |
| Repositorio | `arielwilliam1986-source/SDV-SDI_SGM` (`https://github.com/arielwilliam1986-source/SDV-SDI_SGM.git`) |
| Commit base obligatorio (publicación R6.2a) | `8d89570beb3ae48821d818f8150d3db5045251e3` |
| Commit histórico R6.2 que fija la reproducción | `8ad2427965ce57d4e7211e3c1d802eb5e58957ec` (padre `d8f9e89b3b40501e6ba672fd3b4dceb282fdaabb`, R6.1) |
| Rama de trabajo | `arena/d1cde440-sdv-sdi-sgm`, asignada por Arena a esta sesión (tip = `8d89570` al iniciar) |
| Commit R6.2b | hijo directo de `8d89570beb3ae48821d818f8150d3db5045251e3`. Su hash no puede constar en este informe (formaría parte de su propio contenido y este informe está cubierto por el manifiesto): se entrega en la respuesta de Arena y se comprueba con `git log -1 --format='%H %P'` en la rama (el segundo valor debe ser `8d89570…`) |
| Autorización | Misión AT-01-R6.2b + decisión sobre la consulta previa: **Q2** para §5 (no sustituir por Q1/Q3) y **D2** como observación literal en este informe, sin modificar `00_comandos.sh` ni `README.md` |
| Fecha de ejecución (UTC) | 2026-12-02 |
| Entorno | Linux 6.1.158+ x86_64, GNU coreutils 9.1 (`sha256sum`), git del sandbox, uid 1001; sin Android ni Termux |

---

## 1. Control Git previo (registrado antes de modificar nada) — VERIFICADO

| Comprobación | Resultado |
| --- | --- |
| `git remote get-url origin` | `https://github.com/arielwilliam1986-source/SDV-SDI_SGM.git` |
| `git branch --show-current` | `arena/d1cde440-sdv-sdi-sgm` |
| `git rev-parse HEAD` | `8d89570beb3ae48821d818f8150d3db5045251e3` (= base exacta) |
| `git rev-parse HEAD^` / `HEAD~2` | `8ad2427965ce57d4e7211e3c1d802eb5e58957ec` (R6.2) / `d8f9e89b3b40501e6ba672fd3b4dceb282fdaabb` (R6.1) |
| `git merge-base --is-ancestor` | `8d89570…`, `8ad2427…` y `d8f9e89b…` son ancestros de HEAD |
| `git status --short` | vacío (árbol limpio), antes de la consulta previa y de nuevo antes de editar |
| `git ls-remote --heads origin` | `arena/d1cde440-sdv-sdi-sgm` → `8d89570…`; `arena/745dadaf-sdv-sdi-sgm` → `f5fb1a5f…`; `main` → `b64f15ae…` |
| Paquete antes de modificar | 23 ficheros; 20 entradas en el manifiesto (estado R6.2a) |

No se cambió de rama, no se creó ninguna, no se hizo checkout, restore ni clean en el repositorio de trabajo.

---

## 2. Diagnóstico (D1) y decisión autorizada (Q2)

### 2.1 La contradicción publicada en §5

En R6.2 (`8ad2427…`) el §5 de `INFORME_TRAZABILIDAD_R6_2.md` documentaba «Comando de verificación desde el estado
R6.2» clonando la rama de sesión y comprobando los archivos del paquete **sin fijar commit**; los recuentos
esperados (22 ficheros / 19 entradas / 19 `OK`) eran los del estado R6.2, que sólo coincidían con el tip de la rama
mientras éste **era** R6.2. En R6.2a se cambió únicamente la profundidad (`--depth 1` → `--depth 3`) y las
referencias `HEAD^`/`HEAD~2` al tip (`8ad2427…`/`d8f9e89b…`), con lo que el bloque pasó a mezclar el clon de la rama
actual (R6.2a: 23/20) con los inventarios de R6.2 (22/19). **VERIFICADO** leyendo el fichero en `8d89570…`.

### 2.2 Discrepancia detectada en el procedimiento prescrito (consultada antes de modificar)

La misión prescribía: clon `--depth 3` → `checkout --detach 8ad2427…` → `HEAD = 8ad2427…`, `HEAD^ = d8f9e89b…`.
Los tres pasos sólo se cumplen mientras el tip de la rama es `8d89570…`. Tras publicar R6.2b, el tip es hijo de
`8d89570…` y `--depth 3` contiene `[R6.2b, R6.2a, R6.2]`: `8ad2427…` queda como **commit límite** (shallow
boundary) sin padre, de modo que el checkout y `HEAD` son correctos pero `git rev-parse HEAD^` **falla**
(`fatal: ambiguous argument 'HEAD^'`; `log -1 --format=%P` vacío). Es la misma clase de defecto que R6.2: la prueba
pasa antes de publicar y el procedimiento publicado falla para quien clone después.

Evidencia (simulación desechable en `/tmp`, clon local + commit vacío sobre `8d89570…`, nunca publicado; borrada):

| Topología del tip | `--depth 3` → `checkout --detach 8ad2427…` | `HEAD` | `HEAD^` |
| --- | --- | --- | --- |
| A) tip = `8d89570…` (estado actual al diagnosticar) | OK | `8ad2427…` | `d8f9e89b…` **OK** |
| B) tip = hijo de `8d89570…` (estado tras publicar R6.2b) | OK | `8ad2427…` | **FALLA** (`shallow` = `[8ad2427…]`) |

### 2.3 Opciones evaluadas y decisión

| Opción | Cadena `HEAD`/`HEAD^` en la topología B | 22/19, 19 `OK`, rc 0, `03` == fresco | Independiente del tip |
| --- | --- | --- | --- |
| Q1 `--depth 4` | OK | OK | No (fallaría de nuevo al avanzar el tip) |
| **Q2 `--depth 3` + `fetch --depth 2 origin 8ad2427…` + `checkout --detach`** | **OK** | **OK** | **Sí**: verificada también con el tip simulado a distancia 5 (commit ausente tras el clon) y contra GitHub real (clon `--depth 1` sin `8ad2427…` → `fetch --depth 2` → `HEAD^` = `d8f9e89b…`) |
| Q3 `--depth 3` + `fetch --deepen=1` | OK | OK | No |
| `fetch --depth 1 origin d8f9e89b…` (descartada) | **FALLA** (ambos quedan como límite) | OK | — |

**Decisión autorizada: Q2, en exclusiva** («La solución debe seguir funcionando aunque la rama reciba commits
posteriores. No sustituirla por Q1 o Q3»). `fetch --depth 2` del commit R6.2 garantiza la presencia del commit y de
su padre sea cual sea el tip; en GitHub la descarga por SHA alcanzable está permitida (ya usada por el procedimiento
A de R6 con `fetch --depth 1 origin f5fb1a5f…`).

---

## 3. Corrección aplicada

| Fichero | Cambio |
| --- | --- |
| `INFORME_TRAZABILIDAD_R6_2.md` (**sólo §5**) | (1) Viñeta «Commit R6.2»: hash explícito `8ad2427965ce57d4e7211e3c1d802eb5e58957ec` (antes «`git log -1` en la rama»). (2) Bloque de comandos: «Comando de verificación desde el estado R6.2» → **«Procedimiento histórico R6.2»** con Q2 (`clone --depth 3` → `fetch --depth 2 origin 8ad2427…` → `cat-file -t` → `checkout --detach 8ad2427…` → `HEAD` = `8ad2427…`, `HEAD^` = `d8f9e89b…` → paquete: 22 / 19 / 19 `OK` + `rc=0` → comparación con `03` sin cabecera). (3) Viñeta nueva «Procedimiento actual R6.2a (referencia)»: `00_comandos.sh` §B / `README.md` §4 B clonan el HEAD de la rama sin fijar commit; inventario 23/20/3 **en el commit R6.2a `8d89570…`**; con un tip posterior describen el nuevo tip, no R6.2. (4) «Alternativa» reducida a la descarga del árbol de §4 (la variante `fetch --depth 1` reproduce el árbol pero no permite verificar `HEAD^`). (5) Nota «Corrección R6.2b» al final de §5. **Ninguna otra sección cambia** (§1–§4, §6–§12 idénticos, incluidos los resultados originales de R6.2 en §7–§8). |
| `EVIDENCIA_REPRODUCCION/01_entorno.txt` | Inventario 23/20/3 → **24/21/3**; historial ampliado con R6.2a (23 = 20 + 3); `INFORME_CORRECCION_R6_2B.md` cubierto desde R6.2b; remisión a su §4. Campos de entorno de la ejecución R6 (líneas 1–9) **sin cambios**. |
| `INFORME_CORRECCION_R6_2B.md` | Este informe (nuevo; **cubierto** por el manifiesto). |
| `SHA256SUMS.txt` | Regenerado: **21 entradas** (20 de R6.2a + este informe). Exclusiones exactamente: `SHA256SUMS.txt`, `EVIDENCIA_REPRODUCCION/03_sha256sum_c.txt`, `INFORME_TRAZABILIDAD_R6_2.md`. |
| `EVIDENCIA_REPRODUCCION/03_sha256sum_c.txt` | Regenerado con la salida real de la comprobación final (§5): 21 líneas `OK` + `rc=0`, cabecera con fecha UTC y commit base `8d89570…`. La versión R6.2a permanece en `8d89570…`. |

**No modificados:** `EVIDENCIA_REPRODUCCION/00_comandos.sh` y `README.md` (procedimientos A y B de R6.2a, por
decisión expresa; véase §7), `INFORME_VALIDACION_REPRODUCIBILIDAD_C7.md`, `INFORME_CORRECCION_R6_2A.md`,
`PRUEBAS_REPRODUCIBLES_C7.py`, `RESULTADOS_PRUEBAS_C7.json`, `FIXTURES_C7/*`, los documentos auditados
(`PROTOCOLO…`, `COMANDOS…`, `MATRIZ…`, `PLANTILLA…`, `INFORME_VALIDACION_ESTATICA_C7.md`),
`02_salida_banco_completo.txt`, `04_verificacion_json.txt`, `05_comparacion_json_R5_R6.txt`,
`INFORME_CORRECCION_DOCUMENTAL_R6_1.md`, la candidata R6 y cualquier fichero fuera del paquete.

SHA-256 de los ficheros modificados (R6.2a `8d89570…` → R6.2b):

| Fichero | En R6.2a | En R6.2b |
| --- | --- | --- |
| `EVIDENCIA_REPRODUCCION/01_entorno.txt` (cubierto) | `e3761f5cac0ff37f03a2099c338e71f66b4a8cd3bc646befa3ed31a5f1395223` | `45cb504e607aa182fffe5bc096369b9c01887f4dddd7118158d61c1534df3114` |
| `INFORME_TRAZABILIDAD_R6_2.md` (excluido) | `e95a6d3980952bf2b419a63f3366cb835ae008d2ea4a45cb3c41bdefc18d17c2` | `1bd199b2954d1336f6387ef6e711c306cdc5f79d953f66bff8d318b449fca3cc` |

El hash del manifiesto final, el de `03` y el de este informe constan en la respuesta de Arena (este informe está
cubierto por el manifiesto y no puede contenerlo).

---

## 4. Inventarios claramente diferenciados

| Estado | Commit | Ficheros | Entradas | Excluidos | ¿Qué procedimiento lo reproduce? |
| --- | --- | --- | --- | --- | --- |
| R6 | `f5fb1a5f…` | 19 | 18 | el manifiesto | §4 del informe de trazabilidad (procedimiento A) |
| R6.1 | `d8f9e89b…` | 21 | 18 | manifiesto, `03`, `INFORME_CORRECCION_DOCUMENTAL_R6_1.md` | §4 / histórico |
| **R6.2 (histórico)** | `8ad2427965ce57d4e7211e3c1d802eb5e58957ec` | **22** | **19** | manifiesto, `03`, `INFORME_TRAZABILIDAD_R6_2.md` | **§5 corregido (Q2): `checkout --detach 8ad2427…`** |
| **R6.2a (anterior)** | `8d89570beb3ae48821d818f8150d3db5045251e3` | **23** | **20** | los mismos tres | `00_comandos.sh` §B / `README.md` §4 B **mientras el tip sea `8d89570…`**; después, `checkout --detach 8d89570…` |
| **R6.2b (final, HEAD)** | hijo directo de `8d89570…` (hash en la respuesta) | **24** | **21** | los mismos tres | Clon del HEAD de la rama de sesión (sin fijar commit) mientras el tip sea el commit R6.2b |

24 = 21 + 3. Las tres exclusiones son exactamente las de R6.2/R6.2a (autorreferencia: el manifiesto no puede
incluirse; `03` es la salida de la verificación del manifiesto; el informe de trazabilidad registra aquella
verificación). El informe R6.2b queda cubierto por decisión de la misión.

---

## 5. Procedimiento histórico R6.2 corregido (Q2) y procedimiento de verificación R6.2b

### 5.1 Reproducción histórica R6.2 (idéntico al bloque de `INFORME_TRAZABILIDAD_R6_2.md` §5)

```sh
git clone --depth 3 --branch arena/d1cde440-sdv-sdi-sgm https://github.com/arielwilliam1986-source/SDV-SDI_SGM SDV-SDI_SGM_R6_2
git -C SDV-SDI_SGM_R6_2 fetch --depth 2 origin 8ad2427965ce57d4e7211e3c1d802eb5e58957ec
git -C SDV-SDI_SGM_R6_2 cat-file -t 8ad2427965ce57d4e7211e3c1d802eb5e58957ec             # -> commit
git -C SDV-SDI_SGM_R6_2 checkout --detach 8ad2427965ce57d4e7211e3c1d802eb5e58957ec
git -C SDV-SDI_SGM_R6_2 rev-parse HEAD                        # -> 8ad2427965ce57d4e7211e3c1d802eb5e58957ec (R6.2)
git -C SDV-SDI_SGM_R6_2 rev-parse HEAD^                       # -> d8f9e89b3b40501e6ba672fd3b4dceb282fdaabb (R6.1)
cd SDV-SDI_SGM_R6_2/AT01_R6_ANDROID_C7_PREP_R6
find . -type f | wc -l                                         # -> 22
wc -l SHA256SUMS.txt                                           # -> 19
sha256sum -c SHA256SUMS.txt > /tmp/r6_2_check.txt; echo "rc=$?" >> /tmp/r6_2_check.txt   # -> 19 líneas OK + rc=0
tail -n +2 EVIDENCIA_REPRODUCCION/03_sha256sum_c.txt > /tmp/r6_2_03_sin_cabecera.txt
diff /tmp/r6_2_03_sin_cabecera.txt /tmp/r6_2_check.txt && echo "03 publicado == comprobación actual"
```

Formato documentado: `03_sha256sum_c.txt` lleva una línea de cabecera (`# sha256sum -c … | Fecha UTC … | Commit
base …`); `tail -n +2` la descarta para la comparación. El procedimiento escribe fuera del paquete y no lo
modifica.

### 5.2 Verificación separada del estado R6.2a (23/20/3), sin modificarlo

En el mismo clon (o en uno nuevo): `git -C SDV-SDI_SGM_R6_2 fetch --depth 2 origin 8d89570…` (ya presente tras el
clon `--depth 3` si el tip es R6.2b) y `git -C SDV-SDI_SGM_R6_2 checkout --detach 8d89570…`; en el paquete:
`find . -type f | wc -l` → 23, `wc -l SHA256SUMS.txt` → 20, `sha256sum -c` → 20 `OK` + `rc=0`, y `03` de ese
commit (sin cabecera) == comprobación fresca.

### 5.3 Comando con el que esta misión generó el `03` publicado (redirige dentro del paquete; sólo para la sesión que regenera el manifiesto)

```sh
{ echo "# sha256sum -c SHA256SUMS.txt | Fecha UTC: $(date -u +%Y-%m-%dT%H:%M:%SZ) | Commit base: 8d89570beb3ae48821d818f8150d3db5045251e3 (AT-01-R6.2b: reproducción histórica R6.2 fijada en 8ad2427; procedimiento independiente del tip)"; sha256sum -c SHA256SUMS.txt; echo "rc=$?"; } > EVIDENCIA_REPRODUCCION/03_sha256sum_c.txt 2>&1
```

Orden aplicado para evitar dependencias circulares: (1) `INFORME_TRAZABILIDAD_R6_2.md` §5 (excluido del manifiesto);
(2) `01_entorno.txt`; (3) este informe (cubierto); (4) generación del manifiesto (21 entradas, sin `03` ni el
informe de trazabilidad); (5) ejecución del comando anterior → `03`; (6) verificación final y comparación con `03`.
El manifiesto se genera con `find . -type f ! -name SHA256SUMS.txt ! -path ./EVIDENCIA_REPRODUCCION/03_sha256sum_c.txt
! -name INFORME_TRAZABILIDAD_R6_2.md | sed 's|^\./||' | LC_ALL=C sort | xargs sha256sum > SHA256SUMS.txt`.

---

## 6. Pruebas ejecutadas y resultados — VERIFICADO por esta sesión (antes de la publicación)

| # | Prueba | Método | Resultado |
| --- | --- | --- | --- |
| 1 | Precondiciones Git | §1 | **PASS** |
| 2 | Diagnóstico de la contradicción de §5 | Lectura de `INFORME_TRAZABILIDAD_R6_2.md` en `8d89570…` | **CONFIRMADA** (clon del tip + inventarios 22/19) |
| 3 | Discrepancia D1 del procedimiento prescrito | Simulación de topologías A y B en `/tmp` (§2.2) | **CONFIRMADA**: `--depth 3` + `checkout --detach 8ad2427…` falla en `HEAD^` cuando el tip es hijo de `8d89570…` |
| 4 | Alternativas Q1–Q4 sobre la topología B | Simulación (§2.3) | Q1, Q2, Q3 **PASS**; `fetch --depth 1 origin d8f9e89b…` **FALLA** |
| 5 | Q2 contra GitHub real y con el commit ausente tras el clon | Clon `--depth 1` de origin → `fetch --depth 2 origin 8ad2427…` → `checkout --detach` | **PASS**: `HEAD` = `8ad2427…`, `HEAD^` = `d8f9e89b…`, 22/19, 19 `OK`, rc 0, `03` de R6.2 == fresco |
| 6 | Q2 con el tip a distancia 5 (commit ausente tras el clon) | Simulación local (§2.3) | **PASS** |
| 7 | Alcance de la edición de §5 | `git diff -U0`: todas los hunks entre las líneas 172 y 237 (§5 = 169–237; §6 empieza en 238) | **PASS**: sólo §5 |
| 8 | Sintaxis de los bloques `sh` de §5 | Inspección + ejecución literal de §5.1 en clon fresco (prueba 13) | **PASS** |
| 9 | Manifiesto regenerado y verificado | `sha256sum -c SHA256SUMS.txt` | **PASS**: 21/21 `OK`, rc 0 |
| 10 | Evidencia `03` coherente | `diff <(tail -n +2 03) <(comprobación fresca)` | **PASS**: sin diferencias |
| 11 | Inventario final R6.2b | `find`, `wc -l`, diferencia de conjuntos | **PASS**: 24 / 21 / 3 |
| 12 | Nuevo informe cubierto por el manifiesto | `grep -c ' INFORME_CORRECCION_R6_2B.md$' SHA256SUMS.txt` | **PASS**: 1 entrada |
| 13 | Procedimiento histórico completo desde un clon fresco `--depth 3` del commit publicado (Q2): `HEAD` = `8ad2427…`, `HEAD^` = `d8f9e89b…`, 22/19/3, 19/19 `OK`, rc 0, `03` == fresco | Ejecución literal de §5.1 tras la publicación | Respuesta de Arena |
| 14 | Estado R6.2a por separado (`checkout --detach 8d89570…`): 23/20/3, 20/20 `OK` | §5.2 tras la publicación | Respuesta de Arena |
| 15 | Padre directo del commit nuevo y publicación | `git rev-parse HEAD^`, `git ls-remote`, API | Respuesta de Arena |

---

## 7. Observación D2 — punto abierto (redacción autorizada, literal; no corregida en esta misión)

> El procedimiento B documentado en `00_comandos.sh` §B y `README.md` §4 B corresponde al estado histórico R6.2a, commit `8d89570beb3ae48821d818f8150d3db5045251e3`. En ese commit, el inventario es 23 archivos totales, 20 entradas en el manifiesto y 3 exclusiones (23/20/3). Tras publicar R6.2b, el tip de la rama de sesión pasará a ser el nuevo commit R6.2b, cuyo inventario será 24/21/3. Por tanto, los recuentos 23/20/3 describen R6.2a y no deben interpretarse como inventario del nuevo tip. Queda pendiente decidir en una misión futura si se actualizan `00_comandos.sh` y `README.md` o si el procedimiento B se hace independiente del tip.

`00_comandos.sh` y `README.md` **no se han modificado** en R6.2b (hashes idénticos a R6.2a: `671689ab…` y
`2341ac2c…`). La misma consideración afecta a la viñeta «Procedimiento actual R6.2a» del §5 del informe de
trazabilidad, que por eso fija sus recuentos al commit `8d89570…`.

---

## 8. Pruebas no ejecutadas y motivo

| Prueba | Estado | Motivo |
| --- | --- | --- |
| Banco de 342 casos y `--sintaxis` | `NOT_EXECUTED` | Misión §5: no forman parte de esta corrección; ejecutor, resultados y fixtures sin cambios |
| C7, sonda R6, Android, Termux, audio, `/storage/emulated/0` | `NOT_EXECUTED` | No autorizado |
| Procedimiento A (clon de la rama histórica) | `NOT_EXECUTED` en R6.2b | Sin cambios; validado en R6.2 sobre clon fresco y tarball |
| Procedimiento B de R6.2a literal (clon del tip, sin fijar commit) sobre el commit R6.2b | Ejecutado sólo como lectura de inventario (respuesta de Arena) | Sus recuentos 23/20/3 corresponden a `8d89570…` (D2); en el tip R6.2b el inventario es 24/21/3 |

---

## 9. Límites respetados — confirmación

- **C7: `NOT_EXECUTED`.** Nada de lo publicado acredita ejecución en Android, no valida PC-02, no declara
  ganador B1/B2 y no autoriza avanzar a la ejecución Android.
- **No se modificaron ejecutor, resultados, fixtures ni candidata R6** (`PRUEBAS_REPRODUCIBLES_C7.py`
  `0614dfab…`, `RESULTADOS_PRUEBAS_C7.json` `0ffb315c…`, `FIXTURES_C7/*`: hashes idénticos a R6).
- **Procedimientos A y B de R6.2a sin cambios** (`00_comandos.sh`, `README.md`, `INFORME_VALIDACION_REPRODUCIBILIDAD_C7.md`
  intactos). Del informe de trazabilidad sólo cambia §5; los resultados originales de R6.2 no se reescriben.
- Commit R6.2 (`8ad2427…`) y commit R6.2a (`8d89570…`) intactos como antecedentes históricos; el R6.2b se
  publica como hijo directo de `8d89570…`, exclusivamente en `arena/d1cde440-sdv-sdi-sgm`. Sin merge, PR, rebase,
  cherry-pick, reset ni force-push; `main` y `arena/745dadaf-sdv-sdi-sgm` sin cambios.

---

## 10. Enlaces permanentes

- Commit base R6.2a: `https://github.com/arielwilliam1986-source/SDV-SDI_SGM/commit/8d89570beb3ae48821d818f8150d3db5045251e3`
- Commit histórico R6.2 (fijado por el procedimiento): `https://github.com/arielwilliam1986-source/SDV-SDI_SGM/commit/8ad2427965ce57d4e7211e3c1d802eb5e58957ec`
- Commit R6.1: `https://github.com/arielwilliam1986-source/SDV-SDI_SGM/commit/d8f9e89b3b40501e6ba672fd3b4dceb282fdaabb`
- Commit R6.2b: `https://github.com/arielwilliam1986-source/SDV-SDI_SGM/commit/<hash R6.2b>`
- Directorio actualizado: `https://github.com/arielwilliam1986-source/SDV-SDI_SGM/tree/<hash R6.2b>/AT01_R6_ANDROID_C7_PREP_R6`
- Ficheros modificados: `…/blob/<hash R6.2b>/AT01_R6_ANDROID_C7_PREP_R6/` seguido de `INFORME_TRAZABILIDAD_R6_2.md`,
  `EVIDENCIA_REPRODUCCION/01_entorno.txt`, `SHA256SUMS.txt`, `EVIDENCIA_REPRODUCCION/03_sha256sum_c.txt`,
  `INFORME_CORRECCION_R6_2B.md`.

---

## 11. Criterio de cierre (misión AT-01-R6.2b)

| Condición | Estado al escribir este informe |
| --- | --- |
| Clon fresco `--depth 3` permite `checkout` de R6.2 | verificado en simulación y contra GitHub real (pruebas 4–6); sobre el commit publicado: respuesta de Arena |
| `HEAD = 8ad2427…` y `HEAD^ = d8f9e89b…` | ídem |
| Procedimiento histórico completo: 22, 19/19, `03` == fresco | ídem |
| Estado R6.2a por separado: 23/20/3, sin modificar | ídem |
| Inventario final R6.2b: 24/21/3 | cumplida (prueba 11) |
| `sha256sum -c`: 21/21 `OK`, rc 0 | cumplida (prueba 9) |
| `03` == comprobación real (sin cabecera) | cumplida (prueba 10) |
| Nuevo informe cubierto por el manifiesto | cumplida (prueba 12) |
| Diff y referencias dentro del alcance autorizado | cumplida (pruebas 7, 9–12; diff completo en la respuesta de Arena) |
| Padre directo del nuevo commit = `8d89570…` | por construir (HEAD = `8d89570…` al hacer commit); respuesta de Arena |
| Publicación y enlaces verificados | respuesta de Arena |

**C7 sigue `NOT_EXECUTED`.** Este informe no acredita ninguna ejecución en Android, no declara ganador entre B1
y B2, no cierra PC-02 y no sustituye la auditoría de Cris.
