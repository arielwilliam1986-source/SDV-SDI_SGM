# FASE 6G.1 — ACLARACIÓN ADITIVA SOBRE `E1–E4`: EXCLUSIVIDAD OBSERVADA VS EXCLUSIVIDAD EFECTIVAMENTE GARANTIZADA

- **Destinatario y autoridad de revisión técnica:** CRIS (ChatGPT)
- **Proyecto / Fase:** `SDV-SDI_SGM` — Fase `6G.1`
- **Naturaleza del documento:** `ACLARACIÓN NORMATIVA BREVE — SOLO DOCUMENTACIÓN — CERO EJECUCIÓN`
- **Estado del runner y de la Serie S:** `NO AUTORIZADOS` — Serie S permanece en **`NOT_EXECUTED`**
- **Estado de revisión:** `PENDIENTE_REVISION_CRIS`
- **Repositorio / Rama:** `https://github.com/arielwilliam1986-source/SDV-SDI_SGM` (`arena/745dadaf-sdv-sdi-sgm`)
- **Commit padre obligatorio:** `8512d5a66f22e628a13ad97c71e96fdfb7741aa4` (`18C_aclaracion_C9_y_exclusividad_UID/`)
- **Fecha:** 2026-11-28 (UTC)

> **ALCANCE VINCULANTE:** Este documento corrige de forma aditiva únicamente la afirmación de exclusividad `E1–E4` de `18C_aclaracion_C9_y_exclusividad_UID/ACLARACION_CRIS_C9_Y_EXCLUSIVIDAD_UID.md` (`§2`), sin modificar `18B`, `18C`, carpetas anteriores, código, motores ni pruebas. **No autoriza implementación ni ejecución.**

---

## 1. Límite técnico real de `E1–E4` y persistencia de la ventana TOCTOU

Bajo un mismo `UID` efectivo en POSIX/Linux/Android:
- un candado `flock` es meramente cooperativo (*advisory*) y `O_EXCL` sobre un centinela sólo coordina procesos que decidan consultarlo;
- una bandera de sesión dedicada es una declaración operativa y no una restricción forzosa del kernel;
- un barrido de `/proc` es una observación instantánea discreta que **no impide que un proceso arbitrario del mismo `UID` ignore el candado cooperativo o aparezca y actúe después del barrido**; y
- `os.lstat` seguido de `os.unlink` **no es atómico** y conserva una ventana TOCTOU frente a cualquier proceso concurrente del mismo `UID`.

---

## 2. Reglas normativas obligatorias (Corrección de `E1–E4`)

1. **Distinción estricta entre exclusividad observada y exclusividad efectivamente garantizada:**
   - **`EXCLUSIVIDAD_OBSERVADA`:** significa únicamente que en los muestreos puntuales realizados (`E1`–`E3`: centinela cooperativo `O_EXCL`/`flock`, sesión declarada dedicada, directorio `0700` con nombre aleatorio, invariantes estructurales de `inodo`/`st_nlink`/entradas y barridos discretos de `/proc`) no se detectó interferencia concurrente. **No equivale a exclusividad garantizada ni elimina la ventana TOCTOU.**
   - **`EXCLUSIVIDAD_GARANTIZADA`:** exige un mecanismo forzoso (*mandatory*) de aislamiento impuesto por el sistema operativo durante **toda la ventana crítica (incluida la transición `lstat` -> `unlink`)** que impida materialmente a cualquier otro proceso del mismo `UID` acceder o mutar el directorio de la corrida.

2. **Prohibición de registrar `exclusividad_mismo_uid = "CONFIRMADA"` con solos controles cooperativos y barridos puntuales:**
   - Queda **expresamente prohibido** registrar `exclusividad_mismo_uid = "CONFIRMADA"` cuando únicamente se disponga de candados cooperativos (`flock`/`O_EXCL`), bandera de sesión dedicada, permisos `0700` e inspecciones puntuales de `/proc` (`E1`–`E3`). En tal situación sólo puede consignarse `"SOLO_OBSERVADA_NO_GARANTIZADA"` (o `"NO_GARANTIZADA"` si falló algún muestreo).

3. **Efecto obligatorio ante ausencia de garantía efectiva continua (`UNKNOWN`, máscara vacía y cero limpieza):**
   - Siempre que no exista una garantía efectiva y forzosa de exclusividad mantenida durante toda la ventana crítica:
     * la condición de exclusividad e identidad frente a TOCTOU (y el veredicto dependiente de ella) se clasifica obligatoriamente como **`UNKNOWN`**;
     * **`"mascara_candidata"` queda vacía (`∅`)** (y por ende `"mascara_autorizada_objetivo" = ∅`); y
     * se ejecutan **cero operaciones de limpieza (`0` llamadas a `os.unlink` y `0` llamadas a `os.rmdir`, tanto en el proceso objetivo como en el supervisor tras `waitpid`)**, conservando intactos todos los archivos y directorios.

4. **No proposición de mecanismos no disponibles o no verificados en Termux / Android:**
   - En una instalación estándar no privilegiada de Termux/Android, todos los procesos de la aplicación comparten el mismo `UID` de Android y no se dispone de un mecanismo verificado de espacio de usuario que imponga aislamiento forzoso frente al mismo `UID`. Conforme a la `Decisión D3`, **no se propone, introduce ni presupone ningún mecanismo de aislamiento de Linux/kernel no disponible o no verificado en Termux/Android** (como espacios de nombres `CLONE_NEWUSER`/`CLONE_NEWNS`, `chroot`, cambios de `UID`, políticas `SELinux` ad-hoc o bloqueos obligatorios de kernel); en consecuencia, bajo ese entorno rige directamente la regla del apartado `3` (`UNKNOWN`, `"mascara_candidata" = ∅` y `0` llamadas a `unlink`/`rmdir`).

---

**ESTADO FINAL:** `PENDIENTE_REVISION_CRIS`
