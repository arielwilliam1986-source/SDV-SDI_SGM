# Informe de corrección del procedimiento B — AT-01-R6.2a — Paquete `AT01_R6_ANDROID_C7_PREP_R6`

**Estado: corrección documental y de reproducibilidad Git. C7 sigue `NOT_EXECUTED`.** Esta misión corrige
exclusivamente el defecto detectado tras publicar R6.2: el procedimiento B clonaba con `--depth 1` y después
ejecutaba `git rev-parse HEAD^`, que falla en un clon superficial de profundidad 1 porque el padre no está
disponible. No se ha ejecutado nada en Android ni en Termux, ni la sonda, ni audio, ni acceso a
`/storage/emulated/0`; **no se ha ejecutado el banco de 342 casos ni `--sintaxis`** (no se tocan ejecutor,
resultados ni fixtures). El procedimiento A queda intacto.

| Dato | Valor |
| --- | --- |
| Misión | AT-01-R6.2a — corrección del clon superficial en el procedimiento B |
| Repositorio | `arielwilliam1986-source/SDV-SDI_SGM` (`https://github.com/arielwilliam1986-source/SDV-SDI_SGM.git`) |
| Commit base obligatorio (publicación R6.2) | `8ad2427965ce57d4e7211e3c1d802eb5e58957ec` |
| Padre histórico de R6.2 verificado | `d8f9e89b3b40501e6ba672fd3b4dceb282fdaabb` (R6.1) |
| Rama de trabajo | `arena/d1cde440-sdv-sdi-sgm`, asignada por Arena a esta sesión (tip = `8ad2427` al iniciar) |
| Commit R6.2a | hijo directo de `8ad2427965ce57d4e7211e3c1d802eb5e58957ec`. Su hash no puede constar en este informe (formaría parte de su propio contenido, y este informe está cubierto por el manifiesto): se entrega en la respuesta de Arena y se comprueba con `git log -1 --format='%H %P'` en la rama (el segundo valor debe ser `8ad2427…`) |
| Autorización | Conformidad expresa del usuario a la propuesta previa (P1, P2, P3(b), P4) con las precisiones de alcance 5 y 6 (§2) |
| Fecha de ejecución (UTC) | 2026-12-02 |
| Entorno | Linux 6.1.158+ x86_64, GNU coreutils 9.1 (`sha256sum`), git del sandbox, uid 1001; sin Android ni Termux |

---

## 1. Control Git previo (registrado antes de modificar nada) — VERIFICADO

| Comprobación | Resultado |
| --- | --- |
| `git remote get-url origin` | `https://github.com/arielwilliam1986-source/SDV-SDI_SGM.git` |
| `git branch --show-current` | `arena/d1cde440-sdv-sdi-sgm` |
| `git rev-parse HEAD` | `8ad2427965ce57d4e7211e3c1d802eb5e58957ec` (= commit base exacto) |
| `git rev-parse HEAD^` | `d8f9e89b3b40501e6ba672fd3b4dceb282fdaabb` (= padre histórico de R6.2) |
| `git status --short` | vacío (árbol limpio) |
| `git ls-remote --heads origin` | `arena/d1cde440-sdv-sdi-sgm` → `8ad2427…`; `arena/745dadaf-sdv-sdi-sgm` → `f5fb1a5f…`; `main` → `b64f15ae…` |
| Paquete antes de modificar | 22 ficheros; 19 entradas en el manifiesto |

No se cambió de rama, no se creó ninguna, no se hizo checkout, restore ni clean.

---

## 2. Diagnóstico del defecto y resolución de las contradicciones de la misión

### 2.1 El defecto

En R6.2 (`8ad2427`), el procedimiento B de `00_comandos.sh` (§B), `README.md` (§4) e
`INFORME_TRAZABILIDAD_R6_2.md` (§5) clonaba con `git clone --depth 1 --branch arena/d1cde440-sdv-sdi-sgm …` y a
continuación ejecutaba `git -C SDV-SDI_SGM_R6_2 rev-parse HEAD^`. En un clon superficial de profundidad 1 el
objeto del padre no se descarga y git oculta el padre de todo commit límite, de modo que la orden falla con
`fatal: ambiguous argument 'HEAD^': unknown revision or path not in the working tree`; tampoco sirve
`git log -1 --format=%P`, que imprime una cadena vacía. Ambos extremos fueron **VERIFICADOS** en R6.2 sobre un
clon fresco de `8ad2427` (prueba posterior a la publicación que descubrió el defecto) y reproducidos ahora.
Con `--depth 2`, `git rev-parse HEAD^` resuelve (VERIFICADO sobre `8ad2427`: devuelve `d8f9e89b…`).

### 2.2 Contradicciones detectadas en el texto original de la misión (informadas antes de modificar; resueltas por la autorización)

| # | Contradicción | Resolución autorizada |
| --- | --- | --- |
| C1 | Las pruebas «`HEAD` = commit R6.2a» y «`HEAD^` = `d8f9e89b`» son incompatibles con «padre directo del nuevo commit = `8ad2427`»: con HEAD = R6.2a, `HEAD^` = `8ad2427` y `d8f9e89b` es `HEAD~2`. `--depth 2` sólo resuelve `HEAD^`. | **P1**: clon `--depth 3`; verificar `HEAD` = R6.2a, `HEAD^` = `8ad2427965ce57d4e7211e3c1d802eb5e58957ec` (R6.2) y `HEAD~2` = `d8f9e89b3b40501e6ba672fd3b4dceb282fdaabb` (R6.1). |
| C2 | §7 exige un informe Markdown permanente (fichero nuevo) pero §5 fijaba «22 archivos, 19 entradas, 3 exclusiones». | **P2**: el informe `INFORME_CORRECCION_R6_2A.md` queda **cubierto** por el manifiesto; inventario final **23 = 20 + 3**, exclusiones exactamente las tres indicadas (el manifiesto, `03_sha256sum_c.txt`, `INFORME_TRAZABILIDAD_R6_2.md`). |
| C3 | El tercer fichero autorizado (`INFORME_VALIDACION_REPRODUCIBILIDAD_C7.md`) no contenía el comando de clon de B; la tercera ocurrencia real estaba en `INFORME_TRAZABILIDAD_R6_2.md`, no autorizada. `01_entorno.txt` (inventario) tampoco estaba autorizado. | **Precisión 5**: autorizado corregir en `INFORME_TRAZABILIDAD_R6_2.md` sólo la instrucción de clon de B y las comprobaciones de profundidad. **P3(b)**: autorizado actualizar `01_entorno.txt` al inventario 23/20/3. **P4**: actualizar la prosa de B en el informe de reproducibilidad. |

---

## 3. Corrección aplicada

| Fichero | Cambio |
| --- | --- |
| `EVIDENCIA_REPRODUCCION/00_comandos.sh` | §B: `git clone --depth 1 … SDV-SDI_SGM_R6_2` → **`--depth 3`**; se añade `rev-parse HEAD` (commit R6.2a), la línea `rev-parse HEAD^` pasa a esperar `8ad2427…` (R6.2) y se añade `rev-parse HEAD~2` → `d8f9e89b…` (R6.1); recuentos esperados 23 ficheros / 20 entradas / 20 `OK`; comentario explicativo del clon superficial; cabecera: título R6.2a, fila R6.2 con su hash y fila R6.2a; remisión del comando de generación de `03` a este informe. **§0 y §A no cambian** (los `--depth 1` de §A son correctos: §A no usa `HEAD^` y fija `f5fb1a5f` con `fetch` + `checkout --detach`). |
| `README.md` | §4 B: bloque con `--depth 3`, `HEAD^` → `8ad2427…`, `HEAD~2` → `d8f9e89b…`, 23 ficheros, 20/20 `OK`, manifiesto de 20 entradas, nota sobre el defecto; tabla inicial: hash de R6.2 en la cadena y fila R6.2a; §3: filas de `INFORME_TRAZABILIDAD_R6_2.md`, nuevo `INFORME_CORRECCION_R6_2A.md`, `EVIDENCIA_REPRODUCCION/`, `SHA256SUMS.txt` (20 ficheros) y de este informe. Procedimiento A sin cambios. |
| `INFORME_VALIDACION_REPRODUCIBILIDAD_C7.md` | Nota R6.2a bajo el título; filas «Publicación R6.2» (con hash) y «Publicación R6.2a»; §3 «Procedimiento B»: R6.2/R6.2a, `--depth 3`, `HEAD^`/`HEAD~2`; «Verificación del manifiesto»: cuarta viñeta R6.2a (20 entradas, 20/20); §8.4 con los tres estados (18/18, 19/19, 20/20). |
| `INFORME_TRAZABILIDAD_R6_2.md` (autorizado, alcance limitado) | §5: línea de clon `--depth 1` → `--depth 3` (con nota); línea `rev-parse HEAD^` → espera `8ad2427…` (R6.2; con HEAD = R6.2a), anotando que R6.2 indicaba `d8f9e89b`; nueva línea `rev-parse HEAD~2` → `d8f9e89b…`. **Ningún otro contenido cambia**; en particular los comentarios «22»/«19» de ese bloque describen el estado R6.2 en `8ad2427` y se conservan como tales (los valores actuales, 23/20, están en `00_comandos.sh` §B). |
| `EVIDENCIA_REPRODUCCION/01_entorno.txt` (autorizado, P3(b)) | Inventario 23 / 20 / 3 (lista de exclusiones sin cambios), notas de que `INFORME_CORRECCION_R6_2A.md` queda cubierto, historial R6.1 y R6.2. El registro de entorno de la ejecución R6 no cambia. |
| `SHA256SUMS.txt` | Regenerado tras finalizar las modificaciones: **20 entradas** (19 de R6.2 + `INFORME_CORRECCION_R6_2A.md`); exclusiones: él mismo, `03_sha256sum_c.txt`, `INFORME_TRAZABILIDAD_R6_2.md`. |
| `EVIDENCIA_REPRODUCCION/03_sha256sum_c.txt` | Regenerado con la salida real de la comprobación final (§5): 20 líneas `OK` + `rc=0`, cabecera con fecha UTC y commit base `8ad2427…`. La versión R6.2 permanece en `8ad2427`. |
| `INFORME_CORRECCION_R6_2A.md` | Este informe (nuevo; cubierto por el manifiesto). |

No modificados: `PRUEBAS_REPRODUCIBLES_C7.py`, `RESULTADOS_PRUEBAS_C7.json`, `FIXTURES_C7/*`, documentos
auditados (`PROTOCOLO…`, `COMANDOS…`, `MATRIZ…`, `PLANTILLA…`, `INFORME_VALIDACION_ESTATICA_C7.md`),
`02_salida_banco_completo.txt`, `04_verificacion_json.txt`, `05_comparacion_json_R5_R6.txt`,
`INFORME_CORRECCION_DOCUMENTAL_R6_1.md`, la candidata R6 y cualquier fichero fuera del paquete.

SHA-256 de los ficheros modificados cubiertos por el manifiesto (R6.2 `8ad2427` → R6.2a), calculados antes de
generar el manifiesto:

| Fichero | SHA-256 en R6.2 | SHA-256 en R6.2a |
| --- | --- | --- |
| `EVIDENCIA_REPRODUCCION/00_comandos.sh` | `a5a18b5828107ce17b31c3f36a8b333055eff519ad3cd8b272a6fd794917a8eb` | `671689ab720548ebe44ce6c1c08fa6df05cdf6d36bef01f6587f726448bcbbf5` |
| `EVIDENCIA_REPRODUCCION/01_entorno.txt` | `2f39475efd00946f8f09a23c4a19ec6f4dd8f24aafeda8603e7a3eff5b42c66b` | `e3761f5cac0ff37f03a2099c338e71f66b4a8cd3bc646befa3ed31a5f1395223` |
| `INFORME_VALIDACION_REPRODUCIBILIDAD_C7.md` | `4c53281c6e13583acdefb92d5e3b1be5c0e67e9c784dbb9e56d38c477300e25a` | `e83a1a657703c09e987244df9d9a1b4d782c9dcb73a8abc38e7e191bd1720887` |
| `README.md` | `ef90648eb60b985c79d13760a293233b96e7ac7d3dcfafbe65a6b7bc51c20a03` | `2341ac2cff3a34062b3e7515980333ecdc6c7b6aadf3ab4f593d8e3f050ba222` |

Excluido del manifiesto y modificado (informativo): `INFORME_TRAZABILIDAD_R6_2.md`
`368c3332e4669b2a757f1a0ed7eaa317980129332408ad1f4723b5433b0e8c73` →
`e95a6d3980952bf2b419a63f3366cb835ae008d2ea4a45cb3c41bdefc18d17c2`.

El hash del manifiesto final y el de este informe no pueden constar aquí (el informe está cubierto por el
manifiesto y el manifiesto depende de él); se entregan en la respuesta de Arena.

---

## 4. Inventario

| Estado | Ficheros | Entradas | Excluidos |
| --- | --- | --- | --- |
| R6 (`f5fb1a5f`) | 19 | 18 | el manifiesto |
| R6.1 (`d8f9e89b`) | 21 | 18 | el manifiesto, `03_sha256sum_c.txt`, `INFORME_CORRECCION_DOCUMENTAL_R6_1.md` |
| R6.2 (`8ad2427`) | 22 | 19 | el manifiesto, `03_sha256sum_c.txt`, `INFORME_TRAZABILIDAD_R6_2.md` |
| **R6.2a (HEAD)** | **23** | **20** | el manifiesto, `03_sha256sum_c.txt`, `INFORME_TRAZABILIDAD_R6_2.md` |

23 = 20 + 3. Las tres exclusiones son las mismas de R6.2 (autorreferencia: el manifiesto no puede incluirse; `03`
es la salida de la verificación del manifiesto; el informe R6.2 registró aquella verificación). El informe R6.2a
está cubierto por decisión expresa de la autorización.

---

## 5. Procedimiento B corregido (desde el commit R6.2a publicado)

```sh
git clone --depth 3 --branch arena/d1cde440-sdv-sdi-sgm https://github.com/arielwilliam1986-source/SDV-SDI_SGM SDV-SDI_SGM_R6_2
git -C SDV-SDI_SGM_R6_2 rev-parse HEAD           # -> commit R6.2a publicado (hijo directo de 8ad2427…)
git -C SDV-SDI_SGM_R6_2 rev-parse HEAD^          # -> 8ad2427965ce57d4e7211e3c1d802eb5e58957ec (R6.2)
git -C SDV-SDI_SGM_R6_2 rev-parse HEAD~2         # -> d8f9e89b3b40501e6ba672fd3b4dceb282fdaabb (R6.1, padre histórico de R6.2)
cd SDV-SDI_SGM_R6_2/AT01_R6_ANDROID_C7_PREP_R6
find . -type f | wc -l                           # -> 23
wc -l SHA256SUMS.txt                             # -> 20
sha256sum -c SHA256SUMS.txt > /tmp/r6_2_check.txt; echo "rc=$?" >> /tmp/r6_2_check.txt   # -> 20 líneas OK + rc=0
tail -n +2 EVIDENCIA_REPRODUCCION/03_sha256sum_c.txt > /tmp/r6_2_03_sin_cabecera.txt
diff /tmp/r6_2_03_sin_cabecera.txt /tmp/r6_2_check.txt && echo "03 publicado == comprobación actual"
```

Diferencia de formato documentada: `03_sha256sum_c.txt` lleva una línea de cabecera (`# sha256sum -c … | Fecha
UTC … | Commit base …`); `tail -n +2` la descarta para la comparación. El resto (20 líneas `<fichero>: OK` y
`rc=0`) debe ser idéntico. El procedimiento escribe fuera del paquete y no lo modifica.

Comando con el que la misión generó el `03` publicado (redirige dentro del paquete; sólo para la sesión que
regenera el manifiesto):

```sh
{ echo "# sha256sum -c SHA256SUMS.txt | Fecha UTC: $(date -u +%Y-%m-%dT%H:%M:%SZ) | Commit base: 8ad2427965ce57d4e7211e3c1d802eb5e58957ec (AT-01-R6.2a: corrección del clon superficial del procedimiento B)"; sha256sum -c SHA256SUMS.txt; echo "rc=$?"; } > EVIDENCIA_REPRODUCCION/03_sha256sum_c.txt 2>&1
```

Orden aplicado para evitar dependencias circulares: (1) modificaciones de los cinco ficheros cubiertos; (2) este
informe (cubierto); (3) generación del manifiesto (20 entradas, sin incluir `03` ni el informe R6.2); (4)
ejecución del comando anterior → `03`; (5) verificación final del manifiesto y comparación con `03`. El manifiesto
se genera con `find . -type f ! -name SHA256SUMS.txt ! -path ./EVIDENCIA_REPRODUCCION/03_sha256sum_c.txt
! -name INFORME_TRAZABILIDAD_R6_2.md | sed 's|^\./||' | LC_ALL=C sort | xargs sha256sum > SHA256SUMS.txt`.

---

## 6. Pruebas ejecutadas y resultados — VERIFICADO por esta sesión (antes de la publicación)

| # | Prueba | Método | Resultado |
| --- | --- | --- | --- |
| 1 | Precondiciones Git | §1 | **PASS** |
| 2 | Reproducción del defecto | Clon `--depth 1` de `8ad2427` (R6.2): `rev-parse HEAD^` y `log -1 --format=%P` | **DEFECTO REPRODUCIDO**: `fatal: ambiguous argument 'HEAD^'`; `%P` vacío. Con `--depth 2`, `HEAD^` = `d8f9e89b…` |
| 3 | Mecánica de `--depth 3` (pre-publicación, tip `8ad2427`) | `git clone --depth 3 --filter=blob:none --no-checkout` | **PASS**: 3 commits; `HEAD` = `8ad2427…`, `HEAD^` = `d8f9e89b…`, `HEAD~2` = `f5fb1a5f…` (HEAD~2 resuelve) |
| 4 | Ocurrencias tras la corrección | `grep -- '--depth'` y `grep 'HEAD^\|HEAD~2'` | **PASS**: el clon de B usa `--depth 3` en los tres documentos; §A conserva `--depth 1` (correcto en su contexto); `HEAD^` de B espera `8ad2427…` y se añade `HEAD~2` = `d8f9e89b…` |
| 5 | Sintaxis del script | `sh -n EVIDENCIA_REPRODUCCION/00_comandos.sh` | **PASS** |
| 6 | Manifiesto regenerado y verificado | `sha256sum -c SHA256SUMS.txt` sobre el árbol final | **PASS**: 20/20 `OK`, rc 0 |
| 7 | Evidencia `03` coherente | `diff <(tail -n +2 03) <(comprobación fresca)` | **PASS**: sin diferencias (20 `OK` + `rc=0`) |
| 8 | Inventario | `find . -type f \| wc -l`; `wc -l SHA256SUMS.txt`; diferencia de conjuntos | **PASS**: 23 / 20 / 3; diferencia vacía |
| 9 | Referencias y enlaces locales | Rutas entre acentos graves de los documentos del paquete; `test -f` | **PASS**: todas resueltas |
| 10 | Resultados, fixtures y ejecutor intactos | `git diff --name-only 8ad2427…` filtrado; hashes frente al manifiesto R6 | **PASS**: ninguno modificado |
| 11 | Diff limitado al alcance autorizado | `git status --short` desde la raíz | **PASS**: sólo los 5 documentos autorizados + `SHA256SUMS.txt` + `03` + este informe, todos bajo el paquete |
| 12 | Padre directo del commit nuevo y publicación | `git rev-parse HEAD^`, `git ls-remote`, API | Se consigna en la respuesta de Arena (el commit no existe al escribir este informe) |
| 13 | Procedimiento B completo desde un clon fresco `--depth 3` del commit publicado (HEAD, HEAD^, HEAD~2, 23, 20, 20/20, `03` == comprobación) | Ejecución literal de §5 tras la publicación | Se consigna en la respuesta de Arena |

---

## 7. Pruebas no ejecutadas y motivo

| Prueba | Estado | Motivo |
| --- | --- | --- |
| Banco de 342 casos y `--sintaxis` | `NOT_EXECUTED` | No ejecutar por rutina (misión §4); ejecutor, resultados y fixtures sin cambios (prueba 10) |
| C7, sonda R6, Android, Termux, audio, `/storage/emulated/0` | `NOT_EXECUTED` | No autorizado |
| Procedimiento A (clon de la rama histórica) | `NOT_EXECUTED` en R6.2a | Sin cambios (verificado en R6.2 sobre clon fresco y tarball); fuera del alcance de esta corrección |
| Hash de `03` y de este informe dentro del manifiesto | `NOT_APPLICABLE` | `03` excluido por autorreferencia; este informe está cubierto, por lo que no puede contener el hash del manifiesto que lo incluye |

---

## 8. Límites respetados — confirmación

- **C7: `NOT_EXECUTED`.** Nada de lo publicado acredita ejecución en Android, no valida PC-02, no declara
  ganador B1/B2 y no cierra PC-02.
- No se ejecutaron pruebas Android, Termux, de audio ni de almacenamiento compartido.
- **No se modificaron los resultados ni los fixtures**: `PRUEBAS_REPRODUCIBLES_C7.py` (`0614dfab…`),
  `RESULTADOS_PRUEBAS_C7.json` (`0ffb315c…`), `FIXTURES_C7/*` y los documentos auditados conservan los hashes
  de R6. La candidata R6 y sus hashes no se tocan.
- Documentos históricos R5, R6 y R6.1 intactos; la evidencia histórica de la ejecución original (`01_entorno.txt`
  en sus campos de entorno, `02`, `04`, `05`) intacta; `INFORME_TRAZABILIDAD_R6_2.md` modificado sólo en la
  instrucción de clon de B y sus comprobaciones de profundidad (autorización, precisión 5).
- Commit R6.2 (`8ad2427`) intacto como antecedente histórico; el R6.2a se publica como hijo directo suyo,
  exclusivamente en `arena/d1cde440-sdv-sdi-sgm`. Sin merge, PR, rebase, cherry-pick, reset ni force-push; `main`
  y `arena/745dadaf-sdv-sdi-sgm` sin cambios.

---

## 9. Enlaces permanentes

- Commit base R6.2: `https://github.com/arielwilliam1986-source/SDV-SDI_SGM/commit/8ad2427965ce57d4e7211e3c1d802eb5e58957ec`
- Commit R6.1: `https://github.com/arielwilliam1986-source/SDV-SDI_SGM/commit/d8f9e89b3b40501e6ba672fd3b4dceb282fdaabb`
- Commit R6.2a: `https://github.com/arielwilliam1986-source/SDV-SDI_SGM/commit/<hash R6.2a>`
- Directorio actualizado: `https://github.com/arielwilliam1986-source/SDV-SDI_SGM/tree/<hash R6.2a>/AT01_R6_ANDROID_C7_PREP_R6`
- Documentos corregidos: `…/blob/<hash R6.2a>/AT01_R6_ANDROID_C7_PREP_R6/` seguido de
  `EVIDENCIA_REPRODUCCION/00_comandos.sh`, `README.md`, `INFORME_VALIDACION_REPRODUCIBILIDAD_C7.md`,
  `INFORME_TRAZABILIDAD_R6_2.md`, `EVIDENCIA_REPRODUCCION/01_entorno.txt`, `SHA256SUMS.txt`,
  `EVIDENCIA_REPRODUCCION/03_sha256sum_c.txt`, `INFORME_CORRECCION_R6_2A.md`.

---

## 10. Criterio de cierre (misión AT-01-R6.2a)

| Condición | Estado al escribir este informe |
| --- | --- |
| Procedimiento B funciona desde un clon fresco | por verificar sobre el commit publicado (respuesta de Arena); mecánica `--depth 3` validada (prueba 3) |
| `HEAD^` devuelve el padre exacto (`8ad2427…`) y `HEAD~2` el histórico (`d8f9e89b…`) | por verificar sobre el commit publicado (respuesta de Arena) |
| Manifiesto verifica 20/20 | cumplida (prueba 6) |
| Evidencia publicada = comprobación real | cumplida (prueba 7) |
| Diff respeta el alcance autorizado | cumplida (prueba 11) |
| Resultados, fixtures y ejecutor intactos | cumplida (prueba 10) |
| Padre directo del nuevo commit = `8ad2427…` | por construir (HEAD = `8ad2427` al hacer commit); respuesta de Arena |
| Publicación y enlaces permanentes verificados | respuesta de Arena |

**C7 sigue `NOT_EXECUTED`.** Este informe no acredita ninguna ejecución en Android, no declara ganador entre B1
y B2, no cierra PC-02 y no sustituye la auditoría de Cris.
