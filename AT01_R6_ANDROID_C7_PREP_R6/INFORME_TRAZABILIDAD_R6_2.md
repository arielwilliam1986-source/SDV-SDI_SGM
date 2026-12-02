# Informe de trazabilidad y procedimientos de reproducción — AT-01-R6.2 — Paquete `AT01_R6_ANDROID_C7_PREP_R6`

**Estado: corrección de trazabilidad documental. C7 sigue `NOT_EXECUTED`.** Esta misión no ha ejecutado nada
en Android ni en Termux, no ha invocado la sonda, no ha accedido a `/storage/emulated/0`, no ha creado ni
procesado ningún WAV/FLAC y **no ha vuelto a ejecutar el banco de 342 casos**. Lo que se publica es (a) el
diagnóstico con evidencia de las tres discrepancias de procedencia detectadas en la auditoría de R6.1, (b) la
separación explícita de dos procedimientos independientes —**A**: reproducción histórica R6 desde `f5fb1a5f`;
**B**: verificación documental desde el commit R6.2— y (c) la corrección de las referencias afectadas.
**Sin cambios técnicos**: ejecutor, casos, expectativas, fixtures y `RESULTADOS_PRUEBAS_C7.json` conservan los
SHA-256 de R6. La procedencia de los 342 casos **no se encontró mal documentada** y se conserva (§2.D).

| Dato | Valor |
| --- | --- |
| Misión | AT-01-R6.2 — reconciliación de trazabilidad y procedimientos de reproducción R6 / R6.1 |
| Repositorio | `arielwilliam1986-source/SDV-SDI_SGM` (`https://github.com/arielwilliam1986-source/SDV-SDI_SGM.git`) |
| Commit base obligatorio (publicación R6.1) | `d8f9e89b3b40501e6ba672fd3b4dceb282fdaabb` |
| Rama de trabajo | `arena/d1cde440-sdv-sdi-sgm`, asignada por Arena a esta sesión (tip = `d8f9e89b` al iniciar) |
| Commit R6.2 | hijo directo de `d8f9e89b3b40501e6ba672fd3b4dceb282fdaabb`. Su hash no puede constar en este informe (formaría parte de su propio contenido): se entrega en la respuesta de Arena y se comprueba con `git log -1 --format='%H %P'` en la rama (el segundo valor debe ser `d8f9e89b…`) |
| Fecha de ejecución (UTC) | 2026-12-02 |
| Entorno | Linux 6.1.158+ x86_64, Python 3.11.2, GNU coreutils 9.1 (`sha256sum`), git y curl del sandbox, uid 1001; sin Android ni Termux |
| Directorio autorizado y único modificado | `AT01_R6_ANDROID_C7_PREP_R6/` |

---

## 1. Control Git previo (registrado antes de modificar nada) — VERIFICADO

| Comprobación | Resultado |
| --- | --- |
| `git remote get-url origin` | `https://github.com/arielwilliam1986-source/SDV-SDI_SGM.git` |
| `git branch --show-current` | `arena/d1cde440-sdv-sdi-sgm` |
| `git rev-parse HEAD` | `d8f9e89b3b40501e6ba672fd3b4dceb282fdaabb` (= commit base obligatorio) |
| `git rev-parse HEAD^` | `f5fb1a5f82faa56c0a633d872ee2ec09885d7819` (padre de R6.1) |
| `git status --short` | vacío (árbol limpio) |
| `git ls-remote --heads origin` | `arena/d1cde440-sdv-sdi-sgm` → `d8f9e89b…`; `arena/745dadaf-sdv-sdi-sgm` → `f5fb1a5f…`; `main` → `b64f15ae…` |

No se cambió de rama, no se creó ninguna, no se hizo checkout, restore ni clean.

---

## 2. Diagnóstico (obligatorio, previo a cualquier modificación)

Fuentes de evidencia usadas: `git ls-remote`; API de GitHub (`commits/<sha>`, `contents/<ruta>?ref=<sha>`);
fechas de commit; marcas de tiempo registradas en las evidencias del paquete (`01_entorno.txt`,
`02_salida_banco_completo.txt`, `04_verificacion_json.txt`); y dos **clones frescos** (`--depth 1 --filter=blob:none
--sparse`, fuera del repositorio de trabajo) de las dos ramas para ejecutar literalmente las instrucciones.

| Hecho | Valor | Evidencia |
| --- | --- | --- |
| Fecha del commit R5 `5410b6ab…` | 2026-12-02T00:48:58Z | API GitHub |
| Ejecución de la reproducción R6 | 2026-12-02T01:11:22Z (entorno), 01:11:26Z (banco), 01:11:42Z (JSON) | `01_entorno.txt`, `02_salida_banco_completo.txt`, `04_verificacion_json.txt` |
| Fecha del commit R6 `f5fb1a5f…` | 2026-12-02T01:13:29Z | API GitHub |
| Fecha del commit R6.1 `d8f9e89b…` | 2026-12-02T02:10:27Z | API GitHub |
| `AT01_R6_ANDROID_C7_PREP_R6/` en `5410b6ab` | **no existe** (HTTP 404) | API GitHub `contents/…?ref=5410b6ab…` |
| `AT01_R6_ANDROID_C7_PREP_R5/` en `5410b6ab` | existe (10 entradas de nivel superior) | idem |
| `AT01_R6_ANDROID_C7_PREP_R6/` en `f5fb1a5f` | existe: 19 ficheros; `EVIDENCIA_REPRODUCCION/` = `00`, `01`, `02`, `04`, `05` (**sin `03`**) | API GitHub y clon fresco |
| `AT01_R6_ANDROID_C7_PREP_R6/` en `d8f9e89b` | existe: 21 ficheros; con `03_sha256sum_c.txt` (868 B) | API GitHub y clon fresco |
| Tip actual de `arena/745dadaf-sdv-sdi-sgm` | `f5fb1a5f…` | `git ls-remote` y clon fresco (`git rev-parse HEAD` = `f5fb1a5f…`) |
| Tip actual de `arena/d1cde440-sdv-sdi-sgm` | `d8f9e89b…` | `git ls-remote` y clon fresco |
| `sha256sum -c SHA256SUMS.txt` en el clon fresco de R6 (`f5fb1a5f`) | 18 `OK`, rc 0 | clon fresco |
| `sha256sum -c SHA256SUMS.txt` en el clon fresco de R6.1 (`d8f9e89b`) | 18 `OK`, rc 0; la salida coincide línea a línea con `03_sha256sum_c.txt` publicado (sin su cabecera) | clon fresco |

### 2.A `00_comandos.sh`: la referencia `5410b6ab…` junto a `git rev-parse HEAD`

Preguntas exigidas por la misión y respuesta con evidencia:

| Pregunta | Respuesta |
| --- | --- |
| ¿Qué rama se clona? | `arena/745dadaf-sdv-sdi-sgm` (rama histórica). |
| ¿A qué commit apunta esa rama en el contexto de R6? | **En el momento de la ejecución R6 (01:11Z), a `5410b6ab…` (R5)**: R5 se publicó a las 00:48Z y R6 a las 01:13Z, dos minutos después de la ejecución; la historia es lineal (`5410b6ab` → `f5fb1a5f` → `d8f9e89b`) y las reglas del proyecto prohíben reescribirla. **Hoy apunta a `f5fb1a5f…`** (VERIFICADO por `ls-remote` y por clon fresco). |
| ¿Qué devuelve realmente `git rev-parse HEAD`? | Hoy: `f5fb1a5f82faa56c0a633d872ee2ec09885d7819` (VERIFICADO en un clon fresco). El 2026-12-02 a las 01:11Z devolvía `5410b6ab…` (inferencia temporal sobre datos verificados; coincide con `commit_base: 5410b6ab` y `rama: arena/745dadaf-sdv-sdi-sgm` de `01_entorno.txt`, declarados por la sesión R6). |
| ¿El comentario describe la base histórica de R5, la base de R6 o el HEAD del clon? | Describe **el HEAD del clon en el momento de la ejecución**, que coincidía con la base de la misión R6 (= R5, `5410b6ab`). Como dato histórico es correcto; como expectativa para quien ejecute el comando hoy, es falso. |
| ¿Es reproducible tal como está escrita? | **No.** (1) Hoy el clon devuelve `f5fb1a5f`, no `5410b6ab`. (2) En `5410b6ab` el directorio `AT01_R6_ANDROID_C7_PREP_R6/` no existe (404), de modo que `cd AT01_R6_ANDROID_C7_PREP_R6` sólo funcionó porque el paquete se había montado en el directorio de trabajo del clon (`/tmp/repro_r6/AT01_R6_ANDROID_C7_PREP_R6`, según `cwd` de `01_entorno.txt`). (3) El comentario «salida en 03_sha256sum_c.txt» citaba un fichero que R6 no publicó. |

### 2.B `INFORME_VALIDACION_REPRODUCIBILIDAD_C7.md` §3: «clon limpio del commit 5410b6a»

**Es una procedencia histórica real, no una referencia heredada incorrecta.** La sostienen: las marcas de
tiempo de las tres evidencias (01:11:22Z–01:11:42Z) frente a las fechas de commit de R5 (00:48:58Z) y R6
(01:13:29Z); los campos `commit_base` y `cwd` de `01_entorno.txt`; la cabecera de `02_salida_banco_completo.txt`
(«Commit base: 5410b6ab»); la identidad byte a byte de los documentos con el manifiesto de R5 (§1 del informe,
9 ficheros, hashes idénticos); y la inexistencia del directorio del paquete en `5410b6ab`. Es decir: la sesión
R6 clonó la rama cuando su tip era R5, montó el paquete en el directorio de trabajo con los documentos de R5 y el
ejecutor corregido, y ejecutó el banco allí.

Lo incorrecto no es la procedencia sino **el bloque de comandos que la sigue**: clona la rama (hoy en
`f5fb1a5f`), entra en `AT01_R6_ANDROID_C7_PREP_R6/` (inexistente en `5410b6ab`) y presenta el conjunto como
«comandos exactos». Ese bloque es una receta válida **sólo desde el commit R6 publicado** (`f5fb1a5f`), que es
donde el paquete existe con el ejecutor corregido, los documentos idénticos a R5 y los resultados regenerados.
R6.2 conserva la procedencia (§3 del informe) y la separa del procedimiento A, que parte de `f5fb1a5f`.

### 2.C README y evidencia R6.1: comprobar `03_sha256sum_c.txt` desde un commit que no lo contiene

En R6.1, README §4 y la cabecera de `00_comandos.sh` indicaban `git clone --branch arena/745dadaf-sdv-sdi-sgm`
y, a continuación, que la salida de `sha256sum -c` «está conservada en `EVIDENCIA_REPRODUCCION/03_sha256sum_c.txt`».
Pero ese clon entrega el estado R6 (`f5fb1a5f`), donde `03_sha256sum_c.txt` **no existe** (VERIFICADO: API 404 en
`f5fb1a5f`; el clon fresco tiene 19 ficheros y `EVIDENCIA_REPRODUCCION/` sin `03`). La rama histórica se
presentaba, por tanto, como si contuviera la corrección R6.1. R6.2 separa el procedimiento A (rama histórica, sin
`03`) del B (rama de sesión, commit R6.2, con `03`) y lo dice expresamente en README §4, `00_comandos.sh` §B y
en el §3 del informe de reproducibilidad.

### 2.D Procedencia de los 342 casos

La misión ordena detenerse si la procedencia del banco estuviera documentada incorrectamente. **No se encontró
inconsistencia**: «ejecutados en un clon de la rama cuando apuntaba a `5410b6ab`, sobre los documentos de R5
idénticos byte a byte, con el ejecutor corregido de R6» es coherente con todas las evidencias (§2.B) y con la
comparación R5/R6 del JSON (`05_comparacion_json_R5_R6.txt`: mismos 342 resultados, sólo cambian metadatos y
rutas temporales). No se modificó ninguna afirmación sobre la procedencia; sólo se contextualizó.

---

## 3. R5, R6, R6.1 y R6.2: qué es cada estado

| Estado | Commit | Rama | Directorio | Ficheros | Contenido | Publicado por |
| --- | --- | --- | --- | --- | --- | --- |
| **R5** | `5410b6ab360d6954c03d2f7e9d8923f3d9d0ebf1` | `arena/745dadaf-sdv-sdi-sgm` (commit anterior en la misma rama) | `AT01_R6_ANDROID_C7_PREP_R5/` | 13 | Paquete validado (documentos auditados, ejecutor sin corregir, resultados `revision R4`); manifiesto de 12 entradas | misión AT-01-R6-C7-PREP-R5 |
| **R6** | `f5fb1a5f82faa56c0a633d872ee2ec09885d7819` | `arena/745dadaf-sdv-sdi-sgm` (tip actual) | `AT01_R6_ANDROID_C7_PREP_R6/` | 19 | Trazabilidad corregida (`revision R5`), resultados regenerados, banco reproducido (342/342), evidencias `00`, `01`, `02`, `04`, `05`; manifiesto de 18 entradas; **sin `03`** | misión AT-01-R6-C7-PREP-R6 |
| **R6.1** | `d8f9e89b3b40501e6ba672fd3b4dceb282fdaabb` | `arena/d1cde440-sdv-sdi-sgm` | `AT01_R6_ANDROID_C7_PREP_R6/` | 21 | R6 + `03_sha256sum_c.txt` (18/18 OK, rc 0) + `INFORME_CORRECCION_DOCUMENTAL_R6_1.md`; `00`, `01`, README e informe de reproducibilidad corregidos; manifiesto de 18 entradas (3 excluidos) | misión AT-01-R6.1 |
| **R6.2** | hijo directo de `d8f9e89b…` | `arena/d1cde440-sdv-sdi-sgm` (tip actual) | `AT01_R6_ANDROID_C7_PREP_R6/` | 22 | R6.1 + este informe; `00_comandos.sh` reestructurado (§0 registro, §A, §B), README §4 e informe de reproducibilidad §3 con procedencia y procedimientos separados; `03` regenerado sobre el manifiesto R6.2 (19/19 OK, rc 0); manifiesto de 19 entradas (3 excluidos) | misión AT-01-R6.2 |

Rama histórica `arena/745dadaf-sdv-sdi-sgm` = R6 (19 ficheros, **sin** `03`). Rama de sesión
`arena/d1cde440-sdv-sdi-sgm` = R6.1 → R6.2 (con `03`). Ningún estado se sobrescribe: cada uno vive en su commit.

---

## 4. Procedimiento A — Reproducción histórica R6

- **Commit R6:** `f5fb1a5f82faa56c0a633d872ee2ec09885d7819`.
- **Rama histórica:** `arena/745dadaf-sdv-sdi-sgm` (su tip es hoy ese commit; se fija con `checkout --detach`).
- **Directorio del paquete:** `AT01_R6_ANDROID_C7_PREP_R6/` (19 ficheros).
- **Archivos y resultados que pertenecen a este estado:** ejecutor corregido `PRUEBAS_REPRODUCIBLES_C7.py`
  (`0614dfab…`), `RESULTADOS_PRUEBAS_C7.json` regenerado (`0ffb315c…`), documentos idénticos a R5
  (`PROTOCOLO`, `COMANDOS`, `MATRIZ`, `PLANTILLA`, `INFORME_VALIDACION_ESTATICA`, 4 ficheros de `FIXTURES_C7/`),
  `README.md`, `INFORME_VALIDACION_REPRODUCIBILIDAD_C7.md` (versión R6) y las evidencias `00` (versión R6),
  `01` (versión R6), `02`, `04`, `05`. Manifiesto de 18 entradas. **No pertenecen a R6:** `03_sha256sum_c.txt`,
  `INFORME_CORRECCION_DOCUMENTAL_R6_1.md`, `INFORME_TRAZABILIDAD_R6_2.md`, ni las correcciones de `00`, `01`,
  README e informe de reproducibilidad hechas en R6.1/R6.2.
- **Comprobaciones reproducibles desde ese commit:** (1) `sha256sum -c SHA256SUMS.txt` → 18/18 `OK`, rc 0
  (VERIFICADO en R6.1 sobre el árbol y en R6.2 sobre un clon fresco de la rama); (2) `--sintaxis`; (3) el banco
  completo `--json /tmp/r6.json` → `revision R5`, `base_documental c780273…`, `total 342`, `fuera 0`,
  `pass_indebidos []` (resultado de la ejecución original en `02_salida_banco_completo.txt`; no reejecutado en
  R6.2, §8).

Comandos (también en `00_comandos.sh` §A):

```sh
git clone --depth 1 --branch arena/745dadaf-sdv-sdi-sgm https://github.com/arielwilliam1986-source/SDV-SDI_SGM SDV-SDI_SGM_R6
git -C SDV-SDI_SGM_R6 fetch --depth 1 origin f5fb1a5f82faa56c0a633d872ee2ec09885d7819
git -C SDV-SDI_SGM_R6 checkout --detach f5fb1a5f82faa56c0a633d872ee2ec09885d7819   # git rev-parse HEAD -> f5fb1a5f…, no 5410b6ab
cd SDV-SDI_SGM_R6/AT01_R6_ANDROID_C7_PREP_R6                                       # 19 ficheros, sin EVIDENCIA_REPRODUCCION/03_sha256sum_c.txt
sha256sum -c SHA256SUMS.txt                                                         # 18/18 OK, rc 0
python3 PRUEBAS_REPRODUCIBLES_C7.py --sintaxis
python3 PRUEBAS_REPRODUCIBLES_C7.py --json /tmp/r6.json                            # fuera del paquete: generado_utc cambiaría
python3 -c "import json;d=json.load(open('/tmp/r6.json'));print(d['revision'],d['base_documental'],d['resumen'])"
```

**Alternativa por descarga del árbol (sin git), VERIFICADA en R6.2 para `f5fb1a5f`:**

```sh
curl -sSL -o r6.tar.gz https://github.com/arielwilliam1986-source/SDV-SDI_SGM/archive/f5fb1a5f82faa56c0a633d872ee2ec09885d7819.tar.gz
tar -xzf r6.tar.gz                                   # raíz: SDV-SDI_SGM-f5fb1a5f82faa56c0a633d872ee2ec09885d7819/
cd SDV-SDI_SGM-f5fb1a5f82faa56c0a633d872ee2ec09885d7819/AT01_R6_ANDROID_C7_PREP_R6
sha256sum -c SHA256SUMS.txt                          # 18/18 OK, rc 0 (HTTP 200 vía codeload.github.com, 16 899 595 bytes, 19 ficheros)
```

El registro literal de los comandos de la ejecución original (clon cuando la rama apuntaba a `5410b6ab`, paquete
en `/tmp/repro_r6`) se conserva comentado en `00_comandos.sh` §0: es historia, no un procedimiento ejecutable.

---

## 5. Procedimiento B — Verificación documental R6.2

- **Commit R6.1:** `d8f9e89b3b40501e6ba672fd3b4dceb282fdaabb` (rama `arena/d1cde440-sdv-sdi-sgm`; 21 ficheros;
  manifiesto de 18 entradas; `03` = 18/18 OK).
- **Commit R6.2:** `8ad2427965ce57d4e7211e3c1d802eb5e58957ec`, hijo directo de `d8f9e89b…`, en
  `arena/d1cde440-sdv-sdi-sgm` (hash verificado en R6.2a; al publicar esta misión se indicaba «`git log -1` en la
  rama», porque era el HEAD de la rama en aquel momento).
- **Rama de publicación:** `arena/d1cde440-sdv-sdi-sgm`. La rama histórica `arena/745dadaf-sdv-sdi-sgm` **no**
  contiene R6.1 ni R6.2.
- **Directorio del paquete:** `AT01_R6_ANDROID_C7_PREP_R6/` (22 ficheros en R6.2).
- **Presencia de `EVIDENCIA_REPRODUCCION/03_sha256sum_c.txt`:** sí, desde R6.1 (868 B en `d8f9e89b`); en R6.2
  regenerado sobre el manifiesto R6.2 (19 líneas `OK` + `rc=0`, cabecera con fecha y commit base `d8f9e89b…`).
- **Cobertura y exclusiones del manifiesto R6.2:** 19 entradas = 22 ficheros − 3 excluidos: el propio
  `SHA256SUMS.txt`, `EVIDENCIA_REPRODUCCION/03_sha256sum_c.txt` (salida de la propia verificación) y
  `INFORME_TRAZABILIDAD_R6_2.md` (este informe, que registra el resultado de la verificación).
  `INFORME_CORRECCION_DOCUMENTAL_R6_1.md` pasa a estar **cubierto** (hash `95cf0644…`, idéntico al de R6.1): en R6.1
  se excluyó por ser el informe de aquella verificación; desde R6.2 es un documento histórico congelado en
  `d8f9e89b` y no depende de la verificación actual. Regla aplicada: exclusiones sólo por autorreferencia.
- **Procedimiento histórico R6.2** (fija explícitamente el commit `8ad2427…` antes de comprobar sus archivos; escribe
  fuera del paquete y compara con el `03` publicado en ese commit):

```sh
git clone --depth 3 --branch arena/d1cde440-sdv-sdi-sgm https://github.com/arielwilliam1986-source/SDV-SDI_SGM SDV-SDI_SGM_R6_2
git -C SDV-SDI_SGM_R6_2 fetch --depth 2 origin 8ad2427965ce57d4e7211e3c1d802eb5e58957ec   # trae el commit R6.2 y su padre (R6.1) sea cual sea el tip de la rama
git -C SDV-SDI_SGM_R6_2 cat-file -t 8ad2427965ce57d4e7211e3c1d802eb5e58957ec             # -> commit (el clon contiene el commit histórico R6.2)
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

- **Procedimiento actual R6.2a (referencia; no se duplica aquí):** `00_comandos.sh` §B y `README.md` §4 B clonan
  el HEAD de la rama de sesión (`--depth 3`, sin fijar commit) y comprueban `HEAD` (commit R6.2a), `HEAD^` =
  `8ad2427…` y `HEAD~2` = `d8f9e89b…`; su inventario 23/20/3 es el del commit R6.2a
  `8d89570beb3ae48821d818f8150d3db5045251e3`. Cuando el tip de la rama es un commit posterior (R6.2b o más), ese
  procedimiento describe el nuevo tip, no R6.2: para reproducir un estado histórico hay que fijar el commit como
  en el bloque anterior.

Comando con el que la misión R6.2 generó el `03` publicado (redirige **dentro** del paquete; sólo para la
sesión que regenera el manifiesto, nunca durante una reproducción):

```sh
{ echo "# sha256sum -c SHA256SUMS.txt | Fecha UTC: $(date -u +%Y-%m-%dT%H:%M:%SZ) | Commit base: d8f9e89b3b40501e6ba672fd3b4dceb282fdaabb (AT-01-R6.2: trazabilidad y procedimientos de reproducción R6 / R6.1)"; sha256sum -c SHA256SUMS.txt; echo "rc=$?"; } > EVIDENCIA_REPRODUCCION/03_sha256sum_c.txt 2>&1
```

**Alternativa sin clon Git:** la descarga del árbol de §4 sustituyendo el hash por `8ad2427…`; parte de un árbol que
contiene los 22 ficheros, incluido `03`. (La variante «`fetch --depth 1 origin <hash>` + `checkout --detach`» que
figuraba aquí reproduce el árbol —22 ficheros, 19 entradas, 19 `OK`—, pero **no** permite verificar `HEAD^`, porque
con profundidad 1 el padre no se descarga; el procedimiento anterior usa `fetch --depth 2` por ese motivo.)

Mecánica del procedimiento B validada en R6.2 sobre el estado R6.1 publicado (clon fresco de `d8f9e89b`): 21
ficheros, 18 `OK`, rc 0, y `diff` vacío entre el `03` publicado (sin cabecera) y la comprobación fresca. Sobre el
estado R6.2 se valida en §7 (árbol de trabajo) y, tras la publicación, en la respuesta de Arena (clon fresco).

**Corrección R6.2b (2026-12-02; §5 es el único apartado modificado de este informe):** el bloque publicado en R6.2
clonaba el tip de la rama y comprobaba los archivos del paquete sin fijar el commit, de modo que sólo reproducía R6.2
mientras el tip **era** R6.2; en R6.2a se cambió sólo la profundidad (`--depth 3`) y las referencias
`HEAD^`/`HEAD~2` al tip, con lo que el bloque mezclaba el clon de la rama actual con los inventarios de R6.2
(22/19). El bloque anterior fija el commit (`fetch --depth 2` + `checkout --detach 8ad2427…`), es independiente del
tip y separa el procedimiento histórico del actual. Diagnóstico, verificación y alcance en
`INFORME_CORRECCION_R6_2B.md`.

---

## 6. Cambios realizados y justificación

| Fichero | Acción | Justificación |
| --- | --- | --- |
| `EVIDENCIA_REPRODUCCION/00_comandos.sh` | modificado | Único sitio donde la instrucción «`git rev-parse HEAD # commit base: 5410b6ab`» era falsa hoy. Reestructurado en tres secciones: §0 registro literal de la ejecución R6 (comentado, conservado como historia y explicado), §A procedimiento A (desde `f5fb1a5f`), §B procedimiento B (desde R6.2, comparación con `03`). Cabecera con la tabla de estados R5/R6/R6.1/R6.2 (commit, rama, directorio, ficheros). |
| `INFORME_VALIDACION_REPRODUCIBILIDAD_C7.md` | modificado | §3: la procedencia «clon cuando la rama apuntaba a `5410b6ab`» se conserva y se contextualiza (§2.B); el bloque de comandos pasa a ser el **procedimiento A** desde `f5fb1a5f` y se añade la referencia al **procedimiento B**; «Verificación del manifiesto» distingue los tres estados (R6 18/18, R6.1 18/18 + 3 excluidos, R6.2 19/19 + 3 excluidos). Tabla inicial: filas «commit de publicación R6», «publicación R6.1», «publicación R6.2» (antes sólo constaba la base `5410b6ab`, lo que inducía a confundir base con publicación). §8.4 acorde. Nota R6.2 bajo el título. |
| `README.md` | modificado | §2: la ejecución original se describe como clon de la rama «cuando apuntaba a `5410b6a`», con el paquete montado en `/tmp/repro_r6`. §3: filas de `EVIDENCIA_REPRODUCCION/` (secciones de `00_comandos.sh`; `03` «no existe en el estado R6»), del manifiesto (19 ficheros) y del nuevo informe. §4: dos procedimientos A y B explícitos, con la advertencia de que la rama histórica no contiene R6.1 ni `03`. Tabla inicial: commit de publicación R6, `d8f9e89b` en la cadena, fila R6.2. |
| `EVIDENCIA_REPRODUCCION/01_entorno.txt` | modificado | Inventario actualizado al estado R6.2: `paquete_ficheros_total 22`, `manifiesto_entradas 19`, `manifiesto_excluidos 3` (lista: manifiesto, `03`, `INFORME_TRAZABILIDAD_R6_2.md`), con el historial R6.1 (21 = 18 + 3) y la nota de que el informe R6.1 pasa a estar cubierto. El registro de entorno de la ejecución R6 no cambia. |
| `SHA256SUMS.txt` | regenerado | 19 entradas (18 de R6.1 + `INFORME_CORRECCION_DOCUMENTAL_R6_1.md`); 4 hashes cambian (`00`, `01`, informe de reproducibilidad, README); 15 se mantienen. Excluidos: él mismo, `03`, `INFORME_TRAZABILIDAD_R6_2.md`. |
| `EVIDENCIA_REPRODUCCION/03_sha256sum_c.txt` | regenerado | Salida real de la comprobación del manifiesto R6.2 (19 `OK`, `rc=0`), generada después de finalizar todas las modificaciones (comando en §5). La versión R6.1 de este fichero permanece en `d8f9e89b`. |
| `INFORME_TRAZABILIDAD_R6_2.md` | **añadido** | Este informe. Excluido del manifiesto (§5). |

No modificados: `PRUEBAS_REPRODUCIBLES_C7.py`, `RESULTADOS_PRUEBAS_C7.json`, `FIXTURES_C7/*`,
`COMANDOS_TERMUX_C7_PROPUESTOS.md`, `PROTOCOLO…`, `MATRIZ…`, `PLANTILLA…`, `INFORME_VALIDACION_ESTATICA_C7.md`,
`02`, `04`, `05` (hashes idénticos a R6), `INFORME_CORRECCION_DOCUMENTAL_R6_1.md` (hash `95cf0644…`, idéntico a
R6.1; se conserva como registro histórico de aquella misión), la candidata R6 y cualquier fichero fuera del
directorio autorizado.

SHA-256 de los ficheros cubiertos que cambian (R6.1 `d8f9e89b` → R6.2):

| Fichero | SHA-256 en R6.1 | SHA-256 en R6.2 |
| --- | --- | --- |
| `EVIDENCIA_REPRODUCCION/00_comandos.sh` | `c935080c995a40569371bc0e0f36eb4977a7162200f0748490441307bfbb7511` | `a5a18b5828107ce17b31c3f36a8b333055eff519ad3cd8b272a6fd794917a8eb` |
| `EVIDENCIA_REPRODUCCION/01_entorno.txt` | `0d738baceeab90d458e2b6369253967ffe6532af90c9353d534e9ed47967c8e5` | `2f39475efd00946f8f09a23c4a19ec6f4dd8f24aafeda8603e7a3eff5b42c66b` |
| `INFORME_VALIDACION_REPRODUCIBILIDAD_C7.md` | `3114dbed2031fa46cc77d0865128dac4405580943127ffd14dd901932d5a6fc2` | `4c53281c6e13583acdefb92d5e3b1be5c0e67e9c784dbb9e56d38c477300e25a` |
| `README.md` | `accf453635f541ade89808b8620d4874cb8d510bf1fb04071f5c4a8d2f01e106` | `ef90648eb60b985c79d13760a293233b96e7ac7d3dcfafbe65a6b7bc51c20a03` |

SHA-256 del manifiesto R6.2 (calculado tras su generación; no puede constar dentro de sí mismo):
`SHA256SUMS.txt` = `60885696c1ef07e947e056fb47640c015f4ba70299ace6d56c8930536499fec0`.

---

## 7. Pruebas ejecutadas y resultados — VERIFICADO por esta sesión

| # | Prueba | Método | Resultado |
| --- | --- | --- | --- |
| 1 | Commits y ramas mencionados | `git ls-remote`; API `commits/<sha>` (fechas y padres); `git log` local | **PASS**: `5410b6ab` (00:48:58Z, padre `c780273b`), `f5fb1a5f` (01:13:29Z, padre `5410b6ab`), `d8f9e89b` (02:10:27Z, padre `f5fb1a5f`); rama histórica → `f5fb1a5f`, rama de sesión → `d8f9e89b` |
| 2 | Existencia de directorios y ficheros en cada commit | API `contents/…?ref=` y clones frescos sparse de ambas ramas | **PASS**: paquete R6 ausente en `5410b6ab` (404); 19 ficheros en `f5fb1a5f` sin `03`; 21 en `d8f9e89b` con `03` (868 B) |
| 3 | Inspección de los procedimientos de reproducción | Lectura de `00_comandos.sh`, README §4 e informe §3 en `d8f9e89b`; ejecución literal de `git clone --branch arena/745dadaf-sdv-sdi-sgm` + `git rev-parse HEAD` en clon fresco | **PASS (diagnóstico)**: HEAD = `f5fb1a5f` (no `5410b6ab`); `sha256sum -c` → 18 `OK`, rc 0; `03` ausente → discrepancias A, B y C confirmadas |
| 4 | Mecánica del procedimiento B sobre el estado R6.1 publicado | Clon fresco de `d8f9e89b`: `sha256sum -c` a `/tmp` y `diff` con `03` sin cabecera | **PASS**: 18 `OK`, rc 0, `diff` vacío |
| 5 | Alternativa por descarga del árbol (R6) | `curl` del tarball de `f5fb1a5f` (vía `codeload.github.com`), extracción, `sha256sum -c` | **PASS**: HTTP 200, 16 899 595 bytes, raíz `SDV-SDI_SGM-f5fb1a5f…/`, 19 ficheros, 18 `OK`, rc 0 |
| 6 | Validez del manifiesto tras las modificaciones | Regeneración (§6) y `sha256sum -c` sobre el estado R6.2; salida real a `03` | **PASS**: 19/19 `OK`, `rc=0` (ver §5 para el comando de generación) |
| 7 | Recuento independiente | `find . -type f \| wc -l`; `wc -l SHA256SUMS.txt`; diferencia de conjuntos ficheros − excluidos vs entradas | **PASS**: 22 ficheros; 19 entradas; diferencia vacía |
| 8 | Referencias y enlaces locales | Extracción de las rutas entre acentos graves de README, informe de reproducibilidad, `00`, `01` y este informe (30 referencias distintas); `test -f` relativo a la raíz del paquete, a `EVIDENCIA_REPRODUCCION/`, a `FIXTURES_C7/` y a la raíz del repositorio | **PASS**: 30/30 resueltas a ficheros existentes; 0 sin resolver |
| 9 | Integridad de resultados y fixtures | `git diff --name-only d8f9e89b…` filtrado por ejecutor, JSON, fixtures, documentos auditados | **PASS**: ninguno modificado (hashes idénticos a R6 en el manifiesto) |
| 10 | Diff limitado al directorio autorizado | `git status --short` y `git diff --name-only d8f9e89b…` desde la raíz del repositorio | **PASS**: 6 modificados + 1 añadido, todos bajo `AT01_R6_ANDROID_C7_PREP_R6/`; ningún cambio fuera; ningún fichero protegido en la lista (prueba 9) |
| 11 | Padre directo del commit nuevo y publicación | `git rev-parse HEAD^`, `git ls-remote --heads origin arena/d1cde440-sdv-sdi-sgm`, API `commits/<sha>`; después, procedimiento B sobre un clon fresco del commit R6.2 | Se consigna en la respuesta de Arena (el commit no existe al escribir este informe) |

---

## 8. Pruebas no ejecutadas y motivo

| Prueba | Estado | Motivo |
| --- | --- | --- |
| Banco de 342 casos (`--json`) y `--sintaxis` | `NOT_EXECUTED` | No ejecutar por rutina (§6 de la misión); la corrección no toca ejecutor, fixtures ni lógica (prueba 9) |
| C7 (B0.0–B9), sonda PC-02 / R6, Android, Termux | `NOT_EXECUTED` | No autorizado |
| Almacenamiento compartido, `/storage/emulated/0`, audio, DSP, WAV/FLAC | `NOT_EXECUTED` | No autorizado |
| Verificación de `03` e `INFORME_TRAZABILIDAD_R6_2.md` dentro del manifiesto | `NOT_APPLICABLE` | Excluidos por autorreferencia (§5); su integridad queda amparada por el commit |
| Inclusión de `INFORME_CORRECCION_DOCUMENTAL_R6_1.md` en la comprobación de referencias | `NOT_APPLICABLE` | Documento congelado; sus referencias describen el estado R6.1 en `d8f9e89b` |

---

## 9. Límites respetados — confirmación

- **C7: `NOT_EXECUTED`.** Nada de lo publicado acredita ejecución en Android, no valida PC-02, no declara
  ganador B1/B2 y no cierra PC-02.
- No se ejecutaron pruebas Android, Termux, de audio ni de almacenamiento compartido.
- **No se modificaron los resultados ni los fixtures**: `PRUEBAS_REPRODUCIBLES_C7.py` (`0614dfab…`),
  `RESULTADOS_PRUEBAS_C7.json` (`0ffb315c…`), `FIXTURES_C7/*`, `COMANDOS_TERMUX_C7_PROPUESTOS.md` y el resto de
  documentos auditados conservan los hashes de R6 (prueba 9). Ningún `UNKNOWN`/`NOT_EXECUTED`/`NOT_RUN` se ha
  convertido en `PASS`.
- No se modificó R1–R5 ni sus evidencias; `INFORME_VALIDACION_ESTATICA_C7.md` (idéntico a R5) no se tocó; el
  informe R6.1 se conserva byte a byte.
- No se tocó `main` ni la rama histórica `arena/745dadaf-sdv-sdi-sgm` (sigue en `f5fb1a5f`); no se hizo merge,
  PR, rebase, cherry-pick, reset ni force-push. Los commits R6 y R6.1 permanecen intactos; el R6.2 se publica
  como descendiente directo de `d8f9e89b` exclusivamente en `arena/d1cde440-sdv-sdi-sgm`.

---

## 10. Puntos abiertos y observaciones

1. El commit R6.2 vive en `arena/d1cde440-sdv-sdi-sgm` (rama de sesión), no en la rama histórica; el
   procedimiento B lo dice expresamente. Si ChatGPT decide que R6.1/R6.2 deben integrarse en la rama histórica,
   requerirá una misión específica (esta no autoriza integración).
2. Este informe no puede contener el hash de su propio commit (§0 y §11); los enlaces de §11 usan el marcador
   `<hash R6.2>` y la respuesta de Arena entrega los enlaces resueltos.
3. En `INFORME_VALIDACION_REPRODUCIBILIDAD_C7.md` y README se conserva la afirmación «clon limpio del commit
   `5410b6a`» como **procedencia** de la ejecución R6 (dato histórico correcto, §2.B), no como procedimiento.
4. La cobertura del manifiesto cambia de 18 (R6.1) a 19 (R6.2) entradas porque el informe R6.1 pasa a ser un
   documento histórico cubierto; las exclusiones se mantienen en 3 por el mismo principio (autorreferencia).
5. Observación menor no corregida (fuera de alcance): `FIXTURES_C7/HASHES.txt` conserva la cabecera
   «fixtures de AT01_R6_ANDROID_C7_PREP_R3»; es una etiqueta histórica en un fichero byte a byte idéntico a R5.

---

## 11. Enlaces permanentes

- Commit base R6.1: `https://github.com/arielwilliam1986-source/SDV-SDI_SGM/commit/d8f9e89b3b40501e6ba672fd3b4dceb282fdaabb`
- Commit R6 (estado histórico, procedimiento A): `https://github.com/arielwilliam1986-source/SDV-SDI_SGM/commit/f5fb1a5f82faa56c0a633d872ee2ec09885d7819`
- Commit R5: `https://github.com/arielwilliam1986-source/SDV-SDI_SGM/commit/5410b6ab360d6954c03d2f7e9d8923f3d9d0ebf1`
- Commit R6.2: `https://github.com/arielwilliam1986-source/SDV-SDI_SGM/commit/<hash R6.2>`
- Directorio actualizado: `https://github.com/arielwilliam1986-source/SDV-SDI_SGM/tree/<hash R6.2>/AT01_R6_ANDROID_C7_PREP_R6`
- `00_comandos.sh`: `…/blob/<hash R6.2>/AT01_R6_ANDROID_C7_PREP_R6/EVIDENCIA_REPRODUCCION/00_comandos.sh`
- `03_sha256sum_c.txt`: `…/blob/<hash R6.2>/AT01_R6_ANDROID_C7_PREP_R6/EVIDENCIA_REPRODUCCION/03_sha256sum_c.txt`
- `01_entorno.txt`: `…/blob/<hash R6.2>/AT01_R6_ANDROID_C7_PREP_R6/EVIDENCIA_REPRODUCCION/01_entorno.txt`
- `SHA256SUMS.txt`: `…/blob/<hash R6.2>/AT01_R6_ANDROID_C7_PREP_R6/SHA256SUMS.txt`
- `README.md`: `…/blob/<hash R6.2>/AT01_R6_ANDROID_C7_PREP_R6/README.md`
- `INFORME_VALIDACION_REPRODUCIBILIDAD_C7.md`: `…/blob/<hash R6.2>/AT01_R6_ANDROID_C7_PREP_R6/INFORME_VALIDACION_REPRODUCIBILIDAD_C7.md`
- Estado R6 del paquete (procedimiento A): `https://github.com/arielwilliam1986-source/SDV-SDI_SGM/tree/f5fb1a5f82faa56c0a633d872ee2ec09885d7819/AT01_R6_ANDROID_C7_PREP_R6`

---

## 12. Criterio de cierre (misión AT-01-R6.2)

| Condición | Estado al escribir este informe |
| --- | --- |
| Discrepancias de procedencia resueltas con evidencia | cumplida (§2) |
| R6 y R6.1/R6.2 con procedimientos diferenciados | cumplida (§4, §5; `00_comandos.sh` §A/§B; README §4; informe de reproducibilidad §3) |
| Cada procedimiento parte de un estado que contiene los ficheros que utiliza | cumplida (A: `f5fb1a5f`, clon fresco y tarball; B: R6.2, validado sobre R6.1 y sobre el árbol final) |
| Referencias de commit, rama y directorio coherentes | cumplida (§3, §6) |
| Resultados y fixtures intactos | cumplida (prueba 9) |
| Manifiesto válido cuando corresponde | cumplida: regenerado y 19/19 `OK` (pruebas 6 y 7) |
| Diff limitado al directorio autorizado | cumplida (prueba 10, sobre el árbol final) |
| Padre directo del commit nuevo = `d8f9e89b…` | por construir (HEAD = `d8f9e89b` al hacer commit); respuesta de Arena |
| Publicación y enlaces permanentes | respuesta de Arena |

**C7 sigue `NOT_EXECUTED`.** Este informe no acredita ninguna ejecución en Android, no declara ganador entre B1
y B2, no cierra PC-02 y no sustituye la auditoría de Cris.
