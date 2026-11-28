# FASE 6G.1 — REVISIÓN FINAL PENDIENTE DE CRIS (CORRIGENDUM DE ADJUDICACIÓN ESPECIFICACIÓN F)

- **Destinatario exclusivo:** CRIS (ChatGPT), responsable de revisión y adjudicación técnica
- **Carpeta de entrega:** `AUDITORIA_6G1_2026-11-27/18_corrigendum_especificacion_unificada_F/`
- **Commit base obligatorio (padre exacto):** `7acb26f53c1077db124697fe5247816744b52dfe`
- **Estado del runner y de la Serie S:** `NO AUTORIZADOS` — Serie S permanece **`NOT_EXECUTED`** (`validacion_dinamica = "PENDIENTE"`)
- **Estado final:** `PENDIENTE_REVISION_CRIS`

---

## 1. Declaración expresa de cero ejecución e intangibilidad absoluta

1. **Cero ejecución realizada:** durante esta tarea exclusivamente documental no se creó ningún runner ni script ejecutable y no se ejecutó absolutamente nada: ni pruebas, ni motores (`Hardened`, `EVO`, `MQR`), ni `main()`, ni la batería `A1–E1`, ni experimentos con `memmap`, ni pruebas de audio, ni instalaciones de dependencias, ni `gc.collect()`, ni cierres manuales `_mmap.close()` o `mmap.close()`.
2. **No creación de carpeta de runner ni autorización posterior:** no se ha creado la carpeta `"AUDITORIA_6G1_2026-11-27/19_runner_serie_S/"` (únicamente queda documentada como ubicación reservada en caso de futura autorización independiente de CRIS). La Serie S continúa íntegramente en estado **`NOT_EXECUTED`**.
3. **Intangibilidad verificada:** permanecen `100 %` intactos (`0` archivos modificados, `0` archivos eliminados) `lectura_segura_6g1.py`, los motores `Hardened`, `EVO` y `MQR`, las pruebas históricas, todas las carpetas anteriores (`13`, `14`, ambas `15`, `16` y `17`), la rama `main` y el `PR #4` (abierto y sin fusionar, sin haberse abierto ningún PR nuevo).

---

## 2. Resumen de verificación de los cinco puntos incorporados

1. **Corrección A — Compuerta conjunta de 9 condiciones por ranura (`CORRIGENDUM_CRIS_ADJUDICACION_ESPECIFICACION_F.md` §2 y `MATRIZ_AUTORIZACION_LIMPIEZA_POR_RECURSO.md`):**
   - La autorización de `unlink` se evalúa por ranura individual (`m0..m3`) exigiendo simultáneamente `C1..C9`: expectativa de liberación en `F4`, `H1a`/`H1b` limpios, `H2 == PASS` propio, `H3 == PASS` propio (prohibido inferir `H2`/`H3` desde `H4`/`H5`), `H4 == PASS`, `H5 == PASS`, cero `UNKNOWN` en dimensiones obligatorias, `F5 == PASS` y confirmación persistida `F5_REGISTRADO_OK`.
   - En `S8`, `m0..m2` sólo se autorizan si cumplen las 9 condiciones, `m3` jamás se autoriza en el proceso objetivo y sólo el supervisor puede limpiarlo tras `waitpid` verificando propiedad e identidad, mientras `H1c-global` permanece siempre como `NO_OBSERVABLE`.

2. **Corrección B — Sellado independiente del anexo `F5` y confirmación `F5_REGISTRADO_OK` (`CORRIGENDUM_CRIS_ADJUDICACION_ESPECIFICACION_F.md` §3 y `ANEXO_SELLADO_F5_Y_TIMEOUTS.md` §1–§2):**
   - Incorporada la secuencia estricta de 9 pasos: sellado atómico de `registro_H1_H5.json` -> `SELLADO_OK(mascara_provisional)` -> ejecución de `F5` sobre archivos existentes -> envío de primitivos `F5` -> escritura temporal + `fsync` + renombrado atómico + `fsync` de directorio del anexo independiente `anexo_F5.json` (sin modificar jamás `registro_H1_H5.json`) -> envío de `F5_REGISTRADO_OK(mascara_definitiva)` -> `unlink` exclusivo sobre `mascara_definitiva` (o `0` borrados si no llega `F5_REGISTRADO_OK`).

3. **Corrección C — Timeout monotónico de `30 segundos` (`CORRIGENDUM_CRIS_ADJUDICACION_ESPECIFICACION_F.md` §4 y `ANEXO_SELLADO_F5_Y_TIMEOUTS.md` §3):**
   - Adoptado plazo inicial de `30 s` por espera de barrera con reloj monotónico, vencimiento clasificado como `UNKNOWN`, intento de `ABORTAR_SIN_LIMPIEZA` si el canal sigue disponible, prohibición total de limpieza automática ante timeout, prohibición de `SIGKILL` automático de recuperación y conservación de archivos/evidencia si no puede confirmarse la terminación natural (sin presentar `30 s` como garantía de rendimiento en Android/Termux).

4. **Corrección D — Topología exacta del grafo `S7b` (`CORRIGENDUM_CRIS_ADJUDICACION_ESPECIFICACION_F.md` §5):**
   - Representado conceptualmente `m3.dtype -> dtype_descriptor`, `saved_dt -> dtype_descriptor`, `dtype_descriptor.metadata -> slice_m2`, `slice_m2.base -> m2` y `m2 -> mmap_2` (eliminando la notación imprecisa `m3 -> saved_dt`), explicando por qué `m3` cae a `0` referencias en `F3` al limpiar `arr` y `mm` mientras `saved_dt` sostiene el descriptor compartido y la vista de `m2` hasta `saved_dt = None` en `F4`, conservando intactas las expectativas de `S7b`.

5. **Parámetros operativos adjudicados (`CORRIGENDUM_CRIS_ADJUDICACION_ESPECIFICACION_F.md` §6):**
   - Reservada documentalmente la ruta futura `"AUDITORIA_6G1_2026-11-27/19_runner_serie_S/"` siempre fuera de `"ETAPA_6G1_CORRECCION_LECTURA_SEGURA/motores/"` (sin crearla).
   - Fijado el uso exclusivo de `"$TMPDIR"` validado dinámicamente dentro del espacio privado real de `"$PREFIX"` en Termux (`st_uid == os.getuid()`, directorio real no enlace simbólico, exclusión de `/sdcard` y `/storage`, raíz `0700`, identidad y propiedad por recurso, y aborto sin fallback ni ejecución si el entorno incumple).

---

## 3. Punto sometido a dictamen de CRIS

1. **Cierre documental definitivo de la especificación de validación dinámica F (`carpetas 17 + 18`):** confirmar si con las cuatro correcciones obligatorias (`A`–`D`) y los parámetros operativos adjudicados en esta carpeta `18_corrigendum_especificacion_unificada_F/` queda cerrado el diseño documental de la Serie S, quedando cualquier eventual autorización posterior de implementación o ejecución sujeta a decisión separada e independiente de CRIS.

---

**ESTADO FINAL:** `PENDIENTE_REVISION_CRIS`
