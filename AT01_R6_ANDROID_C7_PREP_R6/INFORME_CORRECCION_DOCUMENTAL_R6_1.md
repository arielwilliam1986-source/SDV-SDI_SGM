# Informe de corrección documental — AT-01-R6.1 — Paquete `AT01_R6_ANDROID_C7_PREP_R6`

**Estado: corrección documental y de reproducibilidad. C7 sigue `NOT_EXECUTED`.** Esta misión no ha
ejecutado nada en Android ni en Termux, no ha invocado la sonda R6, no ha accedido a `/storage/emulated/0`,
no ha creado ni procesado ningún WAV/FLAC y **no ha vuelto a ejecutar el banco de 342 casos**. Lo que se
publica es (a) la evidencia real de la verificación SHA-256 que R6 citaba sin publicar, (b) el manifiesto
regenerado con cobertura y exclusiones documentadas, (c) la definición inequívoca del inventario del
paquete y (d) la corrección de las referencias afectadas. **Sin cambios técnicos**: el ejecutor, los
casos, las expectativas, los fixtures y los resultados son los de R6, con idénticos SHA-256.

| Dato | Valor |
| --- | --- |
| Misión | AT-01-R6.1 — corrección documental y cierre de reproducibilidad de AT-01-R6 |
| Repositorio | `arielwilliam1986-source/SDV-SDI_SGM` (`https://github.com/arielwilliam1986-source/SDV-SDI_SGM.git`) |
| Commit base obligatorio (publicación R6) | `f5fb1a5f82faa56c0a633d872ee2ec09885d7819` |
| Rama que publicó R6 | `arena/745dadaf-sdv-sdi-sgm` (tip remoto = `f5fb1a5f…`) |
| Rama de trabajo | `arena/d1cde440-sdv-sdi-sgm`, asignada por Arena a esta sesión y creada por la plataforma sobre `f5fb1a5f…` |
| Commit correctivo | hijo directo de `f5fb1a5f82faa56c0a633d872ee2ec09885d7819`. Su hash no puede constar en este informe (formaría parte de su propio contenido); se indica en la respuesta de Arena y se verifica con `git log -1 --format='%H %P'` sobre el commit publicado (el segundo valor debe ser `f5fb1a5f…`) |
| Fecha de ejecución (UTC) | 2026-12-02 |
| Entorno | Linux 6.1.158+ x86_64, Python 3.11.2, GNU coreutils 9.1 (`sha256sum`), uid 1001; sin Android ni Termux |
| Directorio autorizado y único modificado | `AT01_R6_ANDROID_C7_PREP_R6/` |

---

## 1. Control Git previo (registrado antes de modificar nada) — VERIFICADO

| Comprobación | Resultado |
| --- | --- |
| `git remote get-url origin` | `https://github.com/arielwilliam1986-source/SDV-SDI_SGM.git` |
| `git branch --show-current` | `arena/d1cde440-sdv-sdi-sgm` |
| `git rev-parse HEAD` | `f5fb1a5f82faa56c0a633d872ee2ec09885d7819` (= commit base obligatorio) |
| `git status --short` | vacío (árbol limpio) |
| `git ls-remote --heads origin` | `refs/heads/arena/745dadaf-sdv-sdi-sgm` → `f5fb1a5f82faa56c0a633d872ee2ec09885d7819`; la rama de sesión no existía aún en el remoto |
| Clon local | *shallow* con límite en `f5fb1a5f…`; el objeto commit de `f5fb1a5f…` declara `parent 5410b6ab360d6954c03d2f7e9d8923f3d9d0ebf1` (R5). El commit correctivo se crea sobre `f5fb1a5f…`, que está completo en el clon y en el remoto |

No se cambió de rama, no se creó ninguna rama, no se hizo checkout, restore, clean ni ninguna otra
operación Git de recuperación.

---

## 2. Objetivo y alcance ejecutado

Corrección documental puntual del paquete publicado en `f5fb1a5f…`, limitada a tres frentes:

- **A. Evidencia SHA-256.** Incorporar `EVIDENCIA_REPRODUCCION/03_sha256sum_c.txt` con la salida real de
  `sha256sum -c SHA256SUMS.txt` (cada entrada y código de retorno), con el manifiesto regenerado después
  de las modificaciones y con las exclusiones documentadas (regla contra la autorreferencia).
- **B. Inventario.** Determinar qué miden `paquete_ficheros: 15` (`01_entorno.txt`) y las 18 entradas del
  manifiesto; corregir la ambigüedad sin forzar coincidencias.
- **C. Coherencia documental.** Corregir sólo las referencias a la comprobación SHA-256 y al inventario
  en los documentos afectados.

Nada fuera de `AT01_R6_ANDROID_C7_PREP_R6/` se ha tocado. No se modifica la lógica del ejecutor, los
casos, las expectativas, los fixtures ni `RESULTADOS_PRUEBAS_C7.json`.

---

## 3. Cambios realizados

| Fichero | Acción | Motivo |
| --- | --- | --- |
| `EVIDENCIA_REPRODUCCION/03_sha256sum_c.txt` | **añadido** | Salida real de la comprobación final del manifiesto sobre el estado R6.1: 18 entradas `OK` y `rc=0`. R6 lo citaba en `00_comandos.sh` y en `INFORME_VALIDACION_REPRODUCIBILIDAD_C7.md`, pero no lo publicó. Excluido del manifiesto (§4.3). |
| `INFORME_CORRECCION_DOCUMENTAL_R6_1.md` | **añadido** | Este informe. Excluido del manifiesto (§4.3). |
| `EVIDENCIA_REPRODUCCION/00_comandos.sh` | modificado | La línea del manifiesto decía «salida en 03_sha256sum_c.txt» sin ningún comando que la produjera. Ahora contiene el comando exacto que genera el fichero (cada entrada + código de retorno), la regla de exclusión, la advertencia de ejecutar la comprobación **antes** de regenerar `RESULTADOS_PRUEBAS_C7.json` (el ejecutor actualiza `generado_utc`) y la procedencia del estado R6.1 (rama de sesión, commit base `f5fb1a5f…`). Los comandos de la reproducción R6 se conservan sin cambios como registro. |
| `EVIDENCIA_REPRODUCCION/01_entorno.txt` | modificado | `paquete_ficheros: 15` no corresponde a ningún conjunto identificable del paquete (§5). Sustituido por `paquete_ficheros_total: 21`, `manifiesto_entradas: 18`, `manifiesto_excluidos: 3` (con lista) y conservación del valor original como trazabilidad (`paquete_ficheros_registro_original_R6: 15`). El registro de entorno de la ejecución R6 (fecha, kernel, Python, bash, coreutils, cwd, uid) no cambia. |
| `INFORME_VALIDACION_REPRODUCIBILIDAD_C7.md` | modificado | (1) §2: ruta exacta `EVIDENCIA_REPRODUCCION/03_sha256sum_c.txt`. (2) §3, «Verificación del manifiesto»: cobertura real (18 = 13 + 5), exclusiones, atribución correcta del 18/18 de R6 (declarado, salida no publicada) y orden de ejecución. (3) §8.4: `12/12` → `18/18` (el `12/12` era un residuo del informe de R5, cuyo manifiesto tiene 12 entradas). (4) Nota de corrección bajo el título. No se toca la matriz de 342 casos ni ningún resultado. |
| `README.md` | modificado | Fila «Corrección documental R6.1» y commit R6 en la cadena de revisiones; tabla de contenido con los seis ficheros de `EVIDENCIA_REPRODUCCION/`, cobertura exacta del manifiesto (18 + 3 exclusiones) y el nuevo informe; nota en §4 sobre `03_sha256sum_c.txt` y el orden de comprobación; referencia cruzada «§4 del informe» → «§1 del informe» (donde realmente consta la identidad de SHA-256 con R5). |
| `SHA256SUMS.txt` | regenerado | Mismas 18 rutas en el mismo orden; 4 hashes cambian por las modificaciones anteriores y 14 se mantienen idénticos a R6. Excluye: sí mismo, `EVIDENCIA_REPRODUCCION/03_sha256sum_c.txt` e `INFORME_CORRECCION_DOCUMENTAL_R6_1.md`. |

SHA-256 de los ficheros cubiertos que cambian (R6 `f5fb1a5f…` → R6.1):

| Fichero | SHA-256 en R6 | SHA-256 en R6.1 |
| --- | --- | --- |
| `EVIDENCIA_REPRODUCCION/00_comandos.sh` | `c166fedc63a07e973947b834629adb42d37e099d564df613e32ae579bd7847f9` | `c935080c995a40569371bc0e0f36eb4977a7162200f0748490441307bfbb7511` |
| `EVIDENCIA_REPRODUCCION/01_entorno.txt` | `e6d8c8886d0c65ec441f82fced384fd04b897f03ae68e96ca2a0b8d16f304bf2` | `0d738baceeab90d458e2b6369253967ffe6532af90c9353d534e9ed47967c8e5` |
| `INFORME_VALIDACION_REPRODUCIBILIDAD_C7.md` | `a9fd72377cabe6314ccdbf675b3ceffd42af98c3e6c6d55780cbbf4aa6d5afd5` | `3114dbed2031fa46cc77d0865128dac4405580943127ffd14dd901932d5a6fc2` |
| `README.md` | `58b45adc071012487a4bc5600d9010b6bfd58b8622f5fac0dee33f5c55a37439` | `accf453635f541ade89808b8620d4874cb8d510bf1fb04071f5c4a8d2f01e106` |

Los otros 14 ficheros cubiertos (`COMANDOS_TERMUX_C7_PROPUESTOS.md`, `02`, `04`, `05`, los cuatro de
`FIXTURES_C7/`, `INFORME_VALIDACION_ESTATICA_C7.md`, `MATRIZ_PRECONDICIONES_Y_ABORTO_C7.md`,
`PLANTILLA_RESULTADOS_C7.json`, `PROTOCOLO_PC02_R6_C7_ANDROID_COMPARTIDO.md`, `PRUEBAS_REPRODUCIBLES_C7.py`
y `RESULTADOS_PRUEBAS_C7.json`) conservan exactamente el hash de R6. En particular, los nueve documentos
«idénticos a R5» siguen coincidiendo con el manifiesto de `AT01_R6_ANDROID_C7_PREP_R5/`.

SHA-256 del manifiesto final (calculado tras su generación; no puede constar dentro de sí mismo):
`SHA256SUMS.txt` = `7445bb3ebd43f9cf40968bf43c29f1dac06d3e7c73a9808b30e5331a83707910`.

---

## 4. Evidencia de verificación SHA-256 (apartado A)

### 4.1 Qué cubre realmente el manifiesto

El manifiesto de R6 (y el regenerado) cubre **18 ficheros**, que son **todos** los del paquete R6
publicado (19) salvo el propio `SHA256SUMS.txt`:

- 13 ficheros de contenido: `COMANDOS_TERMUX_C7_PROPUESTOS.md`, `FIXTURES_C7/HASHES.txt`,
  `FIXTURES_C7/positivo_b1.json`, `FIXTURES_C7/positivo_b2.json`, `FIXTURES_C7/positivo_combinado.json`,
  `INFORME_VALIDACION_ESTATICA_C7.md`, `INFORME_VALIDACION_REPRODUCIBILIDAD_C7.md`,
  `MATRIZ_PRECONDICIONES_Y_ABORTO_C7.md`, `PLANTILLA_RESULTADOS_C7.json`,
  `PROTOCOLO_PC02_R6_C7_ANDROID_COMPARTIDO.md`, `PRUEBAS_REPRODUCIBLES_C7.py`, `README.md`,
  `RESULTADOS_PRUEBAS_C7.json`.
- 5 ficheros de evidencia de la reproducción: `EVIDENCIA_REPRODUCCION/00_comandos.sh`,
  `EVIDENCIA_REPRODUCCION/01_entorno.txt`, `EVIDENCIA_REPRODUCCION/02_salida_banco_completo.txt`,
  `EVIDENCIA_REPRODUCCION/04_verificacion_json.txt`, `EVIDENCIA_REPRODUCCION/05_comparacion_json_R5_R6.txt`.

13 + 5 = 18 = 19 − 1 (el manifiesto). Lista exacta (18, en el orden del manifiesto):
`COMANDOS_TERMUX_C7_PROPUESTOS.md`, `EVIDENCIA_REPRODUCCION/00_comandos.sh`,
`EVIDENCIA_REPRODUCCION/01_entorno.txt`, `EVIDENCIA_REPRODUCCION/02_salida_banco_completo.txt`,
`EVIDENCIA_REPRODUCCION/04_verificacion_json.txt`, `EVIDENCIA_REPRODUCCION/05_comparacion_json_R5_R6.txt`,
`FIXTURES_C7/HASHES.txt`, `FIXTURES_C7/positivo_b1.json`, `FIXTURES_C7/positivo_b2.json`,
`FIXTURES_C7/positivo_combinado.json`, `INFORME_VALIDACION_ESTATICA_C7.md`,
`INFORME_VALIDACION_REPRODUCIBILIDAD_C7.md`, `MATRIZ_PRECONDICIONES_Y_ABORTO_C7.md`,
`PLANTILLA_RESULTADOS_C7.json`, `PROTOCOLO_PC02_R6_C7_ANDROID_COMPARTIDO.md`, `PRUEBAS_REPRODUCIBLES_C7.py`,
`README.md`, `RESULTADOS_PRUEBAS_C7.json`.

### 4.2 Comprobación previa del estado R6 publicado (antes de cualquier modificación) — VERIFICADO

Ejecutada sobre el árbol limpio en `f5fb1a5f…` (`git status --short` del paquete: 0 ficheros modificados),
el 2026-12-02T02:05:02Z, desde `AT01_R6_ANDROID_C7_PREP_R6/`:

```
sha256sum -c SHA256SUMS.txt ; echo "rc=$?"
```

Resultado: **18 líneas `<fichero>: OK`**, 0 `FAILED`, 0 `WARNING`, **`rc=0`**. Es decir, las 18 entradas del
manifiesto publicado en R6 verifican contra los 18 ficheros publicados en R6. Con ello la afirmación
«18/18 OK» de la sesión R6 —que publicó el resultado pero no la salida— queda confirmada por esta sesión
sobre el estado publicado. Esta comprobación no sustituye a la evidencia que faltaba: la evidencia
publicada es la del estado final (§4.4).

### 4.3 Regla contra la autorreferencia: exclusiones del manifiesto

| Excluido | Motivo |
| --- | --- |
| `SHA256SUMS.txt` | El manifiesto no puede incluirse a sí mismo (su hash depende de su contenido). |
| `EVIDENCIA_REPRODUCCION/03_sha256sum_c.txt` | Su contenido es la salida de la verificación del manifiesto: depende de la ejecución que él mismo verifica. |
| `INFORME_CORRECCION_DOCUMENTAL_R6_1.md` | Registra el resultado de la verificación del manifiesto (§4.4 y §7), por lo que también depende de esa ejecución. |

Los tres excluidos son ficheros de evidencia **sobre** la verificación, no objetos verificados. El
manifiesto se genera con:

```
find . -type f ! -name SHA256SUMS.txt ! -path ./EVIDENCIA_REPRODUCCION/03_sha256sum_c.txt \
  ! -name INFORME_CORRECCION_DOCUMENTAL_R6_1.md | sed 's|^\./||' | LC_ALL=C sort | xargs sha256sum > SHA256SUMS.txt
```

(`LC_ALL=C sort` reproduce el orden del manifiesto de R6: mismas 18 rutas, misma posición.)

### 4.4 Comprobación final sobre el estado R6.1 — VERIFICADO

Comando exacto (el que figura en `EVIDENCIA_REPRODUCCION/00_comandos.sh`), ejecutado desde
`AT01_R6_ANDROID_C7_PREP_R6/` **después** de terminar todas las modificaciones y de regenerar el manifiesto:

```
{ echo "# sha256sum -c SHA256SUMS.txt | Fecha UTC: $(date -u +%Y-%m-%dT%H:%M:%SZ) | Commit base: f5fb1a5f82faa56c0a633d872ee2ec09885d7819 (AT-01-R6.1: corrección documental R6.1)"; sha256sum -c SHA256SUMS.txt; echo "rc=$?"; } > EVIDENCIA_REPRODUCCION/03_sha256sum_c.txt 2>&1
```

Resultado conservado en `EVIDENCIA_REPRODUCCION/03_sha256sum_c.txt`: cabecera con fecha UTC y commit base,
**18 líneas `<fichero>: OK`** (una por entrada del manifiesto, en su orden) y **`rc=0`**. Recuento
independiente sobre el fichero: `grep -c ': OK$'` = 18; líneas que no son `: OK` ni cabecera = 1 (la
línea `rc=0`). La evidencia corresponde, por tanto, a la versión final del manifiesto
(`7445bb3e…`) y de los 18 ficheros cubiertos. Ninguna salida se ha reconstruido a mano: el fichero es la
redirección real del comando anterior.

---

## 5. Reconciliación del inventario (apartado B)

| Cifra | Qué representa | ¿Verificable sobre el paquete? |
| --- | --- | --- |
| `15` (`paquete_ficheros`, registro original de `01_entorno.txt`) | No identifica ningún conjunto del paquete R6 publicado (19 ficheros) ni del R6.1 final (21). La explicación más plausible es un recuento intermedio tomado cuando `EVIDENCIA_REPRODUCCION/` sólo contenía un fichero (13 de contenido + `SHA256SUMS.txt` + 1 de evidencia), pero su origen exacto **no es verificable** (NO_VERIFICADO) desde el estado publicado. | **No** |
| `18` | Entradas de `SHA256SUMS.txt` = ficheros verificados por `sha256sum -c` (§4.1). | Sí: `wc -l SHA256SUMS.txt` |
| `19` | Ficheros del paquete R6 publicado en `f5fb1a5f…` (= 18 + el propio manifiesto). | Sí: `find AT01_R6_ANDROID_C7_PREP_R6 -type f \| wc -l` en `f5fb1a5f…` |
| `21` | Ficheros del paquete R6.1 final = 18 entradas + 3 excluidos (§4.3). | Sí: `find . -type f \| wc -l` |

**Conclusión:** `15` y `18` **no** describen dos conjuntos distintos válidos: `18` está definido con
precisión y es reproducible; `15` es un valor obsoleto, no reproducible desde el paquete y sin definición.
Se corrige sustituyéndolo por los tres recuentos definidos (`paquete_ficheros_total`, `manifiesto_entradas`,
`manifiesto_excluidos`) y conservando el valor original como trazabilidad. No se ha modificado ninguna
cifra «para que coincida»: `21 = 18 + 3` se cumple por construcción y se comprueba en §7 (prueba 2).

---

## 6. Coherencia documental (apartado C)

| Referencia | Antes | Después |
| --- | --- | --- |
| `00_comandos.sh`, línea del manifiesto | Comentario «salida en 03_sha256sum_c.txt» sin comando que la generara | Comando exacto que produce `EVIDENCIA_REPRODUCCION/03_sha256sum_c.txt` (cada entrada + rc), exclusiones, orden respecto al JSON y procedencia |
| `INFORME_VALIDACION_REPRODUCIBILIDAD_C7.md` §2 | `03_sha256sum_c.txt` | `EVIDENCIA_REPRODUCCION/03_sha256sum_c.txt` |
| idem §3 «Verificación del manifiesto» | «cubre los 18 ficheros entregados» (el paquete tenía 19) y 18/18 presentado como evidenciado | Cobertura exacta (13 + 5), tres exclusiones, 21 = 18 + 3, atribución correcta (R6: declarado; R6.1: salida publicada) y orden de ejecución |
| idem §8.4 | «verifica 12/12 OK» (residuo de R5, manifiesto de 12 entradas) | «cubre 18 ficheros … verifica 18/18 OK (salida real: `EVIDENCIA_REPRODUCCION/03_sha256sum_c.txt`)» |
| idem, título | — | Nota de corrección R6.1 bajo el título |
| `01_entorno.txt` | `paquete_ficheros: 15` | `paquete_ficheros_total: 21`, `manifiesto_entradas: 18`, `manifiesto_excluidos: 3` + lista; original conservado |
| `README.md` §3 | `EVIDENCIA_REPRODUCCION/` descrito genéricamente; manifiesto «de todos los ficheros entregados (no de sí mismo)» | Los seis ficheros de evidencia nombrados; manifiesto «de 18 ficheros: todo el paquete salvo él mismo, `03_sha256sum_c.txt` e `INFORME_CORRECCION_DOCUMENTAL_R6_1.md`»; fila del informe R6.1 |
| `README.md` §4 | — | Salida conservada en `03_sha256sum_c.txt`, comando exacto en `00_comandos.sh`, comprobar antes de regenerar el JSON |
| `README.md` §3, última línea | «ver §4 del informe» | «ver §1 del informe de reproducibilidad» (donde consta la identidad de SHA-256 con R5) |

Todas las referencias anteriores distinguen explícitamente la **verificación documental** (hashes,
manifiesto, inventario) de la **ejecución de C7**, que sigue `NOT_EXECUTED` (§9).

---

## 7. Pruebas ejecutadas y resultados individuales — VERIFICADO por esta sesión

| # | Prueba | Método | Resultado |
| --- | --- | --- | --- |
| 0 | Verificación del estado R6 publicado antes de corregir | `sha256sum -c SHA256SUMS.txt` sobre `f5fb1a5f…` limpio (§4.2) | **PASS**: 18/18 `OK`, `rc=0` |
| 1 | Existencia de todos los ficheros referenciados | Extracción de las rutas entre acentos graves de `README.md`, `INFORME_VALIDACION_REPRODUCIBILIDAD_C7.md`, `00_comandos.sh`, `01_entorno.txt` y este informe (33 referencias distintas); resolución relativa a la raíz del paquete, a `EVIDENCIA_REPRODUCCION/`, a `FIXTURES_C7/` y a la raíz del repositorio; `test -f` | **PASS**: 32 referencias resueltas a ficheros existentes (incluida `AT01_R6/candidata/sonda_pc02_soundfile_io_at01r6.py`, relativa a la raíz del repositorio, con SHA-256 `cef96275…709f` igual al declarado). La única no resuelta es `/tmp/r6.json`, que es el argumento de **salida** del comando de reproducción de `README.md` §4, no un fichero del paquete |
| 2 | Recuento independiente de ficheros del paquete y de entradas del manifiesto | `find . -type f \| wc -l`; `wc -l SHA256SUMS.txt`; diferencia de conjuntos entre ficheros del paquete y (entradas ∪ excluidos) | **PASS**: 21 ficheros; 18 entradas; conjunto vacío de ficheros ni cubiertos ni excluidos y vacío de entradas sin fichero |
| 3 | Comprobación final de SHA-256 con salida real conservada | Comando de §4.4 → `EVIDENCIA_REPRODUCCION/03_sha256sum_c.txt` | **PASS**: 18 `OK`, `rc=0` |
| 4 | Todas las entradas cubiertas verifican | `grep -c ': OK$'` sobre el fichero de salida; búsqueda de `FAILED`/`WARNING`; línea `rc=` | **PASS**: 18 `OK`; 0 `FAILED`; 0 `WARNING`; `rc=0` |
| 5 | Revisión de las referencias documentales modificadas | `grep` de `03_sha256sum_c`, `12/12`, `paquete_ficheros`, «18 ficheros entregados» y «ver §4» en los documentos del paquete | **PASS**: `03_sha256sum_c.txt` aparece siempre identificado como fichero de `EVIDENCIA_REPRODUCCION/` (ruta completa o nombre simple dentro de la lista de contenido de ese directorio); `12/12` ausente de los documentos de R6; `paquete_ficheros` sólo en `01_entorno.txt` con las claves definidas; «18 ficheros entregados» y «ver §4» ausentes. Las cadenas antiguas sólo se citan en este informe como estado «antes» |
| 6 | Diff limitado al directorio autorizado | `git status --short` y `git diff --name-only f5fb1a5f82faa56c0a633d872ee2ec09885d7819` | **PASS**: todos los cambios bajo `AT01_R6_ANDROID_C7_PREP_R6/` (2 añadidos, 5 modificados); ningún cambio fuera |
| 7 | Padre directo del commit nuevo = commit base | `git rev-parse HEAD^` / `git log -1 --format=%P` sobre el commit correctivo, y `git ls-remote --heads origin arena/d1cde440-sdv-sdi-sgm` tras la publicación | Se consigna en la respuesta de Arena (el commit no existe al escribir este informe): debe dar `f5fb1a5f82faa56c0a633d872ee2ec09885d7819` y el hash remoto debe coincidir con el local |

Determinación sobre la reejecución del banco (§5 de la misión): `PRUEBAS_REPRODUCIBLES_C7.py` lee
únicamente `COMANDOS_TERMUX_C7_PROPUESTOS.md` y los tres fixtures de `FIXTURES_C7/` (comprobado por
inspección del código: constantes `COMANDOS`, `NODO_B1`, `NODO_B2`, `PLANTILLA`); ninguno se ha
modificado (hashes idénticos a R6). La corrección no afecta al ejecutor, a los resultados, a los fixtures
ni a la lógica de evaluación, por lo que **no procede** reejecutar los 342 casos.

---

## 8. Pruebas no ejecutadas y motivo

| Prueba | Estado | Motivo |
| --- | --- | --- |
| Banco de 342 casos (`PRUEBAS_REPRODUCIBLES_C7.py --json`) | `NOT_EXECUTED` | No autorizado por rutina (§5 de la misión) y no procede: la corrección no toca ejecutor, fixtures ni lógica (§7) |
| `PRUEBAS_REPRODUCIBLES_C7.py --sintaxis` | `NOT_EXECUTED` | Fuera de las pruebas de R6.1; el ejecutor conserva el hash de R6 (`0614dfab…`), ya validado en R6 |
| C7 (B0.0–B9) en Android/Termux | `NOT_EXECUTED` | Prohibido |
| Sonda PC-02 / sonda R6 (`--ejecutar-sonda-fase0`) | `NOT_EXECUTED` | Prohibido |
| Pruebas de almacenamiento compartido, `/storage/emulated/0` | `NOT_EXECUTED` | Prohibido; sin dispositivo |
| Pruebas de audio, DSP, WAV/FLAC | `NOT_EXECUTED` | Prohibido |
| Verificación del hash del propio `INFORME_CORRECCION_DOCUMENTAL_R6_1.md` y de `03_sha256sum_c.txt` dentro del manifiesto | `NOT_APPLICABLE` | Excluidos por la regla contra la autorreferencia (§4.3); su integridad queda amparada por el commit de Git |
| Verificación remota del commit correctivo | `NOT_EXECUTED` al escribir este informe | El commit no existe todavía; se ejecuta tras la publicación y se consigna en la respuesta de Arena (prueba 7) |

---

## 9. Límites respetados — confirmación

- **C7: `NOT_EXECUTED`.** Esta misión no acredita ninguna ejecución en Android, no valida PC-02, no
  declara ganador B1/B2 y no cierra PC-02.
- No se ejecutaron pruebas Android, Termux, de audio ni de almacenamiento compartido; no se accedió a
  `/storage/emulated/0`; no se creó ni procesó ningún WAV/FLAC.
- No se modificó la lógica del ejecutor, los casos, las expectativas, los fixtures ni
  `RESULTADOS_PRUEBAS_C7.json`; no se convirtió ningún `UNKNOWN`/`NOT_EXECUTED`/`NOT_RUN` en `PASS`.
- No se modificó R1–R5 ni sus evidencias; `INFORME_VALIDACION_ESTATICA_C7.md` (idéntico a R5) no se tocó.
- No se tocó `main` ni ninguna otra rama; no se hizo merge, PR, rebase, cherry-pick, reset ni force-push.
  El commit R6 `f5fb1a5f…` permanece intacto; la corrección se publica como commit descendiente
  exclusivamente en la rama asignada a esta sesión. No se abrió PR ni se integró nada.

---

## 10. Observaciones fuera de alcance (no corregidas; requieren decisión de ChatGPT)

1. `00_comandos.sh`: el comentario `git rev-parse HEAD # commit base: 5410b6ab…` nombra la base de la
   misión R6 (R5), pero un clon actual de `arena/745dadaf-sdv-sdi-sgm` devuelve `f5fb1a5f…`. No es una
   referencia al manifiesto ni al inventario; se conserva tal cual.
2. `INFORME_VALIDACION_REPRODUCIBILIDAD_C7.md` §3, primera frase y bloque de comandos: «clon limpio del
   commit 5410b6a» frente a un bloque que clona la rama (hoy en `f5fb1a5f…`) y entra en
   `AT01_R6_ANDROID_C7_PREP_R6/`, directorio inexistente en `5410b6ab…`. Mismo tipo de imprecisión que la
   anterior; no corregida.
3. `FIXTURES_C7/HASHES.txt`: la cabecera dice «fixtures de AT01_R6_ANDROID_C7_PREP_R3». Etiqueta
   histórica; el fichero es byte a byte el de R5 y su hash está en el manifiesto. No corregida.
4. `INFORME_VALIDACION_ESTATICA_C7.md` §9: `cd AT01_R6_ANDROID_C7_PREP_R5`. Correcto como registro de
   R5; conservado byte a byte (hash idéntico al manifiesto de R5).

---

## 11. Enlaces permanentes

- Commit base (publicación R6): `https://github.com/arielwilliam1986-source/SDV-SDI_SGM/commit/f5fb1a5f82faa56c0a633d872ee2ec09885d7819`
- Commit correctivo: `https://github.com/arielwilliam1986-source/SDV-SDI_SGM/commit/<hash del commit correctivo>`
  (el hash se entrega en la respuesta de Arena; no puede constar en este fichero).
- Directorio actualizado: `https://github.com/arielwilliam1986-source/SDV-SDI_SGM/tree/<hash del commit correctivo>/AT01_R6_ANDROID_C7_PREP_R6`
- Evidencia SHA-256: `…/blob/<hash del commit correctivo>/AT01_R6_ANDROID_C7_PREP_R6/EVIDENCIA_REPRODUCCION/03_sha256sum_c.txt`
- Inventario corregido: `…/blob/<hash del commit correctivo>/AT01_R6_ANDROID_C7_PREP_R6/EVIDENCIA_REPRODUCCION/01_entorno.txt`

---

## 12. Criterio de cierre (misión AT-01-R6.1)

| Condición | Estado al escribir este informe |
| --- | --- |
| `03_sha256sum_c.txt` existe y contiene una ejecución real de la verificación final | cumplida (§4.4) |
| El manifiesto cubre los ficheros definidos y todas sus entradas verifican | cumplida (18/18, `rc=0`) |
| El inventario es coherente y sus cifras están explicadas | cumplida (§5) |
| Las referencias documentales son correctas | cumplida (§6) |
| El diff está limitado al directorio autorizado | cumplida (§7, prueba 6) |
| El commit tiene el padre obligatorio | por construir (HEAD = `f5fb1a5f…` al hacer commit); se verifica en la respuesta de Arena |
| El trabajo está publicado en la rama asignada a la sesión | se verifica en la respuesta de Arena |
| Enlaces permanentes entregados | se entregan en la respuesta de Arena |

**C7 sigue `NOT_EXECUTED`.** Este informe no acredita ninguna ejecución en Android, no declara ganador
entre B1 y B2, no cierra PC-02 y no sustituye la auditoría de Cris.
