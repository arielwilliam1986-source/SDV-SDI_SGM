# AT-01-R6 — Análisis de seguridad y límites de la coherencia del plan

**Candidata:** `AT01_R6/candidata/sonda_pc02_soundfile_io_at01r6.py` (`1.5.2-at01r6`)
**Ámbito:** la descripción que `--plan` publica antes de ejecutar cualquier operación, y su
correspondencia con el código que después se ejecuta.
**Evidencia:** Linux (tres entornos). **Android/Termux: `UNKNOWN`/`NOT_RUN`.**

---

## 1. Por qué un plan deshonesto es un problema de seguridad

`--plan` es el artefacto con el que un usuario (o un auditor) **decide si autoriza la ejecución**.
No es documentación decorativa: es la base de una autorización informada. Si el plan describe
operaciones distintas de las que el programa realiza, se rompen tres propiedades:

| Propiedad | Qué se pierde cuando el plan no coincide con el código |
| --- | --- |
| **Autorización informada** | se autoriza A creyendo que se ejecuta A, y se ejecuta B |
| **Trazabilidad** | el registro de la decisión (`--plan` archivado) no documenta la ejecución real |
| **Auditabilidad** | quien revisa el plan valida un modelo de amenaza que no es el del código |

En AT-01-R5 el desajuste era material: el plan afirmaba que se abría `/` como descriptor de
directorio —una operación que el código **ya no hacía** y que en el dispositivo objetivo devuelve
**EACCES**—. Quien leyera el plan habría entendido un anclaje global inexistente.

---

## 2. Qué garantiza R6 (y cómo)

| Garantía | Mecanismo | Prueba |
| --- | --- | --- |
| El plan no describe abrir `/` como ancla | texto de las operaciones + `h3_anchor.root_slash_used: false`; patrón de búsqueda sobre todos los textos (salvo `limits`, que **cita** la denegación del dispositivo como dato) | `R6-P-02` |
| El plan describe el anclaje y el descenso reales | `h3_anchor` derivado de `H3_R5_STRATEGY`, `H3_FLAGS_*_LABEL` y `H3_R5_LIMITS` | `R6-P-03`, `R6-P-08` |
| `O_PATH` no se presenta con capacidades que no tiene | `opath_policy` explícito; el destino nunca se describe abierto con `O_PATH` | `R6-P-04`, `R6-P-10` |
| La reapertura `O_RDONLY` obligatoria está declarada y ocurre | texto + comprobación de que la etiqueta corresponde a los flags reales + observación de la llamada `.` final | `R6-P-05`, `R6-P-09` |
| `realpath` no se vende como anclaje | `realpath_role` + `anchor_validation[1]` («el resultado NO se usa para abrir nada») | `R6-P-06` |
| Los límites declarados son los reales | `limits` es **la misma lista** que usa el informe de validación | `R6-P-07`, `R6-P-08` |
| El plan no muta el sistema | `main(["--plan"])` sin aperturas de directorio ni de `/` | `R6-P-13` |

**Coherencia por construcción, no por revisión manual:** el bloque del plan se genera a partir de
las mismas constantes que la implementación. Si alguien cambia la estrategia, las etiquetas de
flags o los límites, el plan cambia con el código y las pruebas P-08 fallan si la derivación se
rompe. Si alguien cambia el comportamiento sin tocar las constantes, falla P-09 (observación real
de `os.open`) y P-10 (inyección de fallo).

---

## 3. Qué NO cambia R6

| Elemento | Estado |
| --- | --- |
| Comprobaciones de validación (léxicas, de dominio, `O_NOFOLLOW`, `lstat`/`fstat`, relectura, inodo protegido, vacío) | **idénticas** a R5 |
| Estrategia de anclaje | **idéntica** (`anclaje_privado_descenso_relativo`) |
| Política de `O_PATH` | **idéntica** (tránsito; el destino exige `O_RDONLY`) |
| Manejo de errores e informe (`json_out`, `O_EXCL`, degradación a `UNKNOWN`) | **idéntico** a R5 |
| Vectores TOCTOU / mismo UID | **los mismos límites**, sin mejoras ni promesas nuevas |
| Contratos H1, H2, H3, H3-A, H3-B | **intactos** (70 casos de regresión) |

Las dos únicas líneas ejecutables modificadas sustituyen literales por constantes **con el mismo
contenido**; no hay cambio de comportamiento (ver `DIFF_R5_R6.patch` y §3 del informe técnico).

---

## 4. Límites explícitos

1. **Todo lo demostrado es Linux.** `--plan` no se ha ejecutado en Android 16/Termux. Que el texto
   describa el código no demuestra que el código funcione en el dispositivo: sigue siendo
   `UNKNOWN`.
2. **El plan describe, no garantiza.** La coherencia es entre lo que el plan dice y lo que el
   código hace; no convierte ninguna comprobación en infalible.
3. **La verificación es por muestreo de comportamiento**: P-09 observa una validación completa
   (ancla + descenso + reapertura) sobre un HOME temporal; no agota todas las ramas de error, que
   cubren los casos A-01…A-09 heredados.
4. **El plan no es un contrato firmado.** Nada impide modificar el binario ni el módulo entre la
   lectura del plan y la ejecución; el plan informa de lo que hace *esta* versión, identificada por
   `probe_version` y `candidate_provenance` (con sha256 y blob del padre).
5. **Un cambio futuro del anclaje sin actualizar `H3_PLAN_CLAIMS`/`H3_R5_LIMITS` haría fallar las
   pruebas**, no «pasar en silencio». Eso es lo buscado: el fallo es el mecanismo de control.

---

## 5. Declaraciones que este documento NO hace

- No afirma que el anclaje H3 sea seguro en Android: no se ha medido allí.
- No afirma atomicidad, exclusividad ni inmunidad frente a procesos del mismo UID (siguen
  declaradas como no garantizadas, igual que en R5).
- No declara R6 aceptada: la adjudicación corresponde a Cris tras auditoría independiente.
- No declara PC-02 validado ni Fase 0 validada.
