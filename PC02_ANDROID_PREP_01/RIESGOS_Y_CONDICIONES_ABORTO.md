# PC-02-ANDROID-PREP-01 — Riesgos y condiciones de aborto

**Ámbito:** ejecución **futura** de PC-02 en el Poco X6 Pro (Android 16 / HyperOS 3, Termux ARM64).
**Estado:** documento de preparación. No se ejecutó nada. Ningún riesgo se ha materializado ni
descartado por observación en el dispositivo.

Tres categorías que **no** deben confundirse:

| Categoría | Definición | Efecto |
| --- | --- | --- |
| **Aborto técnico** | condición objetiva que invalida la premisa de la prueba (integridad, aislamiento, identidad, permisos, privilegios) | se detiene el protocolo; el resultado no es `PASS` ni `FAIL` de la sonda: es **sesión abortada**, con causa registrada |
| **Detención por seguridad** | riesgo de dañar datos del usuario, del sistema o de terceros | se detiene de inmediato, se conserva todo, se informa a Cris |
| **`UNKNOWN`** | el entorno no permite emitir un juicio (dependencia ausente, medición imposible) | se registra la falta de evidencia y qué haría falta; no es aprobado ni suspenso |

---

## 1. Registro de riesgos

Severidad: **C** crítica (invalida o pone en peligro la prueba), **A** alta, **M** media, **B** baja.

| ID | Riesgo | Causa | Efecto | Detección | Sev. | Mitigación |
| --- | --- | --- | --- | --- | --- | --- |
| R-01 | `cffi` no está empaquetado en Termux y no compila | falta de toolchain o de cabeceras de `libffi` | `import soundfile` falla ⇒ `UNKNOWN` de dependencia | C4: `cffi_import=FALLO`, `soundfile_import=FALLO` | C | no ejecutar C6; registrar versiones; proponer instalación autorizada aparte |
| R-02 | Se instala la rueda `manylinux` de `soundfile` (libsndfile enlazada a glibc) | `pip` elige mal la rueda | `OSError` al cargar el `.so`, o peor: carga con ABI incompatible | C4: `soundfile_data_empaquetada=SI` y `soundfile_lib` vacío/erróneo | C | detectar y **no** ejecutar; reinstalar la rueda pura en sesión autorizada aparte |
| R-03 | libsndfile sin soporte FLAC | paquete distinto del de Termux | B1/B2 FLAC = `FAIL` o `UNKNOWN` | C4: `soundfile_lib` y prueba de apertura FLAC; JSON con `failure_category` | A | usar el paquete `libsndfile` de Termux (deps `libflac`); registrar versión |
| R-04 | `fsync` falla en el almacenamiento compartido (FUSE) | `EINVAL`/`EIO` en el JSON o en el fixture | escritura del informe falla ⇒ `UNKNOWN` | log con `OSError` de `os.fsync` | M | ejecución primaria en `$HOME`; compartido sólo como bloque opcional |
| R-05 | `(st_dev, st_ino)` inestables en `/storage/emulated/0` | inodos sintéticos del montaje | identidad no acreditable ⇒ `UNKNOWN` | `identity_confirmed: false`, `limitation` en `generated_artifacts` | M | idem; no interpretar como defecto de la sonda |
| R-06 | El sistema mata el proceso (phantom process killer / Doze) | proceso en segundo plano | `NOT_RUN`, sin JSON, evidencia parcial | proceso desaparece; log truncado | M | mantener Termux en primer plano; ejecución corta; conservar log |
| R-07 | Se elige un directorio con contenido del usuario | error humano | riesgo de mezclar artefactos con datos reales | C1/C6: `privado/` no vacío ⇒ aborto; validación de la sonda | C | directorio creado expresamente, vacío, con prefijo `fase0_` |
| R-08 | Se reutiliza una sesión anterior | prisa o confusión | resultados mezclados; la sonda rechaza el destino | C0/C1/C6: existencia previa ⇒ aborto | A | timestamp UTC en cada raíz; nunca reutilizar |
| R-09 | Uso accidental de audio real, MIDI o proyectos del usuario | ruta mal elegida | contaminación de la evidencia y riesgo para datos | validación de la sonda (`_ALLOWED`/`_FORBIDDEN` de segmentos) | C | sólo WAV/FLAC sintéticos generados por la propia sonda |
| R-10 | Ejecución con privilegios elevados | `su`/root por costumbre | invalida el entorno y puede romper el sistema | C0: `id -u` = 0 ⇒ aborto | C | nunca root |
| R-11 | Interrupción manual (Ctrl+C) a mitad | operador | evidencia parcial; sin JSON | log con `KeyboardInterrupt` | B | se conserva todo; se repite en **raíz nueva** |
| R-12 | Fugas de heap no medibles | no hay `mallinfo2` en Bionic | criterio M-13 `UNKNOWN` | C4/JSON: ausencia de instrumentación válida | A | declarar `UNKNOWN`; no inferir ausencia de fugas |
| R-13 | Memoria insuficiente al importar `numpy`/`soundfile` | OpenBLAS + Android | `MemoryError`/`OSError` ⇒ `UNKNOWN` | log de importación | M | cerrar otras apps; ejecución corta; registrar el error |
| R-14 | Termux desactualizado o de origen distinto (Play/F-Droid) | instalación previa | comportamiento distinto al documentado | C3: `TERMUX_VERSION`, `python -VV` | M | registrar y no actualizar durante la prueba |
| R-15 | Sin acceso al almacenamiento compartido | falta `termux-setup-storage` | bloque C8 imposible | C8: `sin acceso` | B | bloque opcional; ejecutar sólo en privado |
| R-16 | Sobrescritura por redirección del shell | `>` sobre fichero existente | pérdida de evidencia previa | C2–C7: comprobación previa de existencia | A | todas las redirecciones precedidas de `[ ! -e … ]` |
| R-17 | Candidata modificada o copiada | edición accidental | la prueba no corresponde a R4 | C2: hash distinto ⇒ aborto | C | verificación obligatoria antes de ejecutar |
| R-18 | Intérprete distinto del de Termux (venv, `python2`, otro binario) | entorno con varias instalaciones | versiones incoherentes con el preflight | C3/C4 + `dependencies` del JSON | A | usar `python` de `$PREFIX`; registrar `sys.executable` |
| R-19 | Reloj del dispositivo desajustado | configuración | timestamps no comparables | C0/C3 muestran hora UTC | B | registrar hora UTC y no interpretar diferencias como fallo |
| R-20 | Instrumentación de `flush` no disponible (versión de soundfile distinta) | `SoundFile` sin `__dict__` o `flush` no invocable | cierres quedan `CLOSE_ATTEMPTED_UNCONFIRMED` ⇒ no `PASS` | campo `native_release.instrumentation` en el informe | M | se documenta como limitación; nunca se convierte en `PASS` |
| R-21 | La candidata no está en el dispositivo o la ruta declarada es errónea | ruta inventada o repositorio ausente en Termux | la prueba no puede empezar | C0: `NOT_READY` (código 3) | A | nunca descargar ni instalar automáticamente; el usuario declara `PC02_CAND` en `$HOME/.pc02_rutas.env` |
| R-22 | Manifiesto incompleto o autorreferente | sellar sólo parte del árbol, comparar universos distintos o incluir los propios hashes | la integridad no sería verificable y podría declararse `PASS` sin base | C7: lista congelada, `registro/control/` fuera del universo, comparación byte a byte, `FAIL_*` explícitos | A | C7 sella `privado/ json/ logs/ registro/`; todo su aparato vive en `registro/control/` (excluido por construcción); sin `\|\| true` |
| R-24 | Enlace simbólico roto o preexistente provoca truncado/sobrescritura | confiar en `[ ! -e ]`, que no detecta enlaces rotos | pérdida de evidencia o escritura fuera del destino | C0-PREP, C2–C8: `[ -e ] \|\| [ -L ]` informativo y creación con `O_CREAT\|O_EXCL` | A | toda creación es exclusiva (`EEXIST` si el nombre existe, aunque sea enlace roto); no se usa `>`, `>>`, `tee`, `cat >`, `cp` ni `mv` sobre evidencia |
| R-26 | Ejecución fuera de Termux o como root | sin barrera, cualquier shell POSIX podría iniciar el protocolo | evidencia no representativa del dispositivo y riesgo de escribir con privilegios elevados | barrera §A.5 en los diez bloques (`PREFIX`, `HOME`, `id -u`) | C | barrera **obligatoria** antes de leer configuración o crear nada; aborta con A-22/A-23 |
| R-27 | Cambios concurrentes que un sellado de dos pasadas no detecta | otro proceso escribe entre la última comprobación y la publicación del estado | `sellado=OK` podría convivir con un cambio posterior | inventario final + campos `snapshot_atomico=false` y `exclusividad_frente_a_terceros=false` en `sellado_estado.txt` | M | comprobación final lo más tarde posible; limitación declarada; no se simula exclusividad |
| R-28 | Metadatos de directorio dependientes del sistema de archivos | asumir que `st_size` de un directorio identifica su contenido | comparaciones espurias o directorios vacíos indistinguibles | C7: para directorios se registran `mtime_ns` y `mode`, y **no** `size`; la identidad la da la ruta relativa | M | documentado en C7 (tabla de metadatos); la detección se apoya en existencia + metadatos, y el contenido de los ficheros se cubre con SHA-256 aparte |
| R-25 | Enumeración silenciada por `os.walk`/`find` | `os.walk` ignora errores por defecto | ficheros omitidos del manifiesto sin aviso | C7: `onerror` que produce `FAIL_ENUMERACION`; sin `find \|\| true` | A | todo error de enumeración, lectura o `lstat` termina en `FAIL_*` y código 1 |
| R-23 | Confundir importación, CLI, `--plan` y ejecución real | afirmar «no se invoca `main()`» cuando `--plan` entra en él | conclusión falsa sobre los efectos del bloque C5 | §B de `COMANDOS_TERMUX_PROPUESTOS.md`: acreditación estática + comprobación de que `privado/`/`json/` siguen vacíos | M | C5 declara que entra en `main()`; si no se acredita, queda `NOT_RUN` |

---

## 2. Condiciones de aborto técnico (objetivas, verificables)

Se detiene el protocolo **antes** de ejecutar la sonda, o se interrumpe la sesión en curso, cuando
se cumple cualquiera de estas condiciones. En todos los casos: **no se borra nada**.

| # | Condición | Fase | Comprobación |
| --- | --- | --- | --- |
| A-01 | SHA-256 de la candidata ≠ `a340b099…b266` | P0 | `sha256sum` |
| A-02 | SHA-256 de la fuente congelada ≠ `428f43e6…5081f` | P0 | `sha256sum` |
| A-03 | `id -u` = 0 | P0 | `id -u` |
| A-04 | No es Termux (`PREFIX` ausente) | P0 | C0 |
| A-05 | El directorio de sesión ya existe | P1 | `[ -e … ]` |
| A-06 | `privado/`, `json/` o `compartido/` no están vacíos | P1/P2 | `ls -A` |
| A-07 | El destino no está bajo `$HOME/fase0_*` o `/storage/emulated/0/fase0_*` | P1 | validación de la sonda |
| A-08 | Algún componente de la ruta es un enlace simbólico | P1 | `_validate_and_open_isolated_empty_dir` |
| A-09 | El destino coincide con el directorio del script, `.git`, `herramientas`, música, proyectos o descargas | P1 | validación de la sonda |
| A-10 | `--json-out` ya existe o su directorio padre no está vacío | P2 | validación de la sonda |
| A-11 | El hash de un artefacto cambia entre dos lecturas sin causa conocida | P4 | dos pasadas de `sha256sum` |
| A-12 | Un artefacto desaparece entre el cierre y la recolección | P4 | listado vs JSON |
| A-13 | Se detecta escritura fuera de la raíz de sesión | P2/P4 | listado del árbol |
| A-14 | Aparece contenido ajeno (música, proyectos, `.git`) dentro de la raíz | P1/P4 | listado |
| A-15 | Ruta no acreditada: ruta relativa, `PC02_BASE` distinta de `$HOME`/`/storage/emulated/0`, enlace simbólico, o sesión ambigua/inexistente | P0/P1 | C0 y prólogo de C1–C8 |
| A-16 | Falta un directorio requerido (`privado/ json/ logs/ registro/`) o se resuelve fuera de la sesión | P2 | C6 (no se crea ni se corrige) |
| A-17 | Hay entradas no contempladas en la raíz de sesión | P4 | C7 (`registro/control/raiz_inesperada.txt`) |
| A-18 | Falla el sellado: enumeración, lectura, `lstat`, universo vacío o hashes inestables | P4 | C7 (`registro/control/errores.txt`, `sellado_estado.txt`, `hashes.diff`) |
| A-19 | Secuencia incompleta o repetida: `registro/control/` ya existe, o falta `python` para crear evidencia | P2/P4 | C6, C7 |
| A-20 | Falta evidencia previa o no es legible en C6 (`sesion.txt`, `entrada.txt`, `preflight.txt`, `dependencias.txt`, `plan.txt`, `plan_rc.txt`) | P2 | C6 |
| A-21 | La verificación de identidad (SHA-256 o blob Git) no puede realizarse | P0 | C0 |
| A-22 | El entorno no es Termux o es contradictorio (`PREFIX` ausente/forma/HOME incoherente) | P0 | barrera §A.5, todos los bloques |
| A-23 | Root (`id -u` = 0) o UID indeterminable | P0 | barrera §A.5, todos los bloques |
| A-24 | No se pudieron capturar los dos códigos del pipeline en C6 | P2 | C6 |

**Consecuencia de un aborto técnico:** la sesión se marca `ABORTADA` con el identificador A-xx; **no**
se emite juicio sobre B1/B2 (ni `PASS` ni `FAIL`); se conserva toda la evidencia existente.

---

## 3. Condiciones de detención por seguridad

| # | Condición | Acción |
| --- | --- | --- |
| S-01 | Cualquier operación requeriría root o cambiar configuración global | detener; informar |
| S-02 | Se requiere instalar/actualizar paquetes | detener; pedir autorización a Cris |
| S-03 | La ruta elegida contiene datos del usuario (música, documentos, proyectos) | detener sin tocar; elegir otra raíz |
| S-04 | El dispositivo muestra temperatura, batería crítica o mal funcionamiento | detener |
| S-05 | `termux-setup-storage` o permisos del sistema piden cambios no previstos | detener; consultar |
| S-06 | Cualquier mensaje del sistema sugiere daño potencial (p. ej. corrupción de almacenamiento) | detener |

---

## 4. Condiciones que producen `UNKNOWN` (no aborto)

| # | Condición | Qué queda `UNKNOWN` | Evidencia faltante |
| --- | --- | --- | --- |
| U-01 | `cffi`/`soundfile`/`libsndfile` no disponibles | todo PC-02 | instalación autorizada y versiones registradas |
| U-02 | `soundfile` importa pero no localiza libsndfile | todo PC-02 | diagnóstico C4 (`dlopen_*`, `find_library_*`) |
| U-03 | Identidad `(st_dev, st_ino)` no acreditable en el destino | M-14, M-15 | ejecución en `$HOME`; o explicación del montaje |
| U-04 | `fsync` no verificable | M-14 (durabilidad) | prueba en el FS privado; o documentación del FS |
| U-05 | Fugas no medibles (`mallinfo2` ausente) | M-13 | instrumentación alternativa aceptada por Cris |
| U-06 | Idempotencia no intentada (la suite no está en el dispositivo) | M-12 (estado `NOT_RUN`, **no** `UNKNOWN`) | ejecución autorizada de la suite R4 en Termux |
| U-09 | Rutas del dispositivo no acreditadas | C0 completo | el usuario declara `PC02_CAND`/`PC02_BASE` reales y C0 los acredita |
| U-10 | Comportamiento en ejecución de C7 (sellado) | no verificado | ejecución autorizada de C7 sobre una sesión de prueba; hoy sólo hay validación sintáctica (`NOT_RUN`) |
| U-11 | Semántica de `O_EXCL` frente a enlaces en el FS del dispositivo (ext4/FUSE) | `DOCUMENTED_FACT` POSIX, no verificado en el equipo | prueba autorizada en `$HOME` y en `/storage/emulated/0` |
| U-12 | Comportamiento real de la barrera en el dispositivo (`PREFIX`/`HOME`/UID) | no ejecutada | ejecución autorizada de cualquier bloque en Termux; hoy sólo validación sintáctica |
| U-07 | Interrupción externa antes de terminar | resultados parciales | repetición en raíz nueva |
| U-08 | `KeyboardInterrupt`/`SystemExit` no provocados | M-08, M-09 | prueba específica autorizada |

**Regla:** `UNKNOWN` se registra con la evidencia que falta, nunca se convierte en `PASS`.

---

## 5. Preservación de evidencia ante fallo

1. **No borrar, no mover, no renombrar** nada dentro de la raíz de sesión.
2. Calcular `sha256sum` de todos los ficheros (C7) **incluso** si la ejecución falló o se interrumpió.
3. Guardar el listado (`find -ls`) con marcas de tiempo.
4. Conservar `logs/` completo, incluido el código de salida anotado.
5. Si el proceso murió, conservar el directorio `pc02_run_*` tal como quedó, aunque esté incompleto.
6. Si el JSON no se escribió, **no** fabricarlo ni reconstruirlo a mano: se documenta la ausencia.
7. Entregar a Cris: raíz de sesión, hashes, listado, logs y una nota con la causa del fallo.
8. Sólo después de la revisión de Cris se decide qué hacer con los artefactos; el protocolo no
   incluye ninguna destrucción.
9. El sellado (`registro/control/`) se conserva íntegro, incluidos los `FAIL_*` y `errores.txt`.

---

## 6. Matriz de decisión tras la ejecución

```
si aborto técnico (A-xx)        -> sesión ABORTADA, sin juicio B1/B2, evidencia conservada
si rc = 0 y matriz completa     -> PASS agregado de lo ejecutado (con los UNKNOWN que existan)
si rc = 1                       -> aplicar matriz fila a fila; FAIL sólo con evidencia
si rc = 2                       -> uso incorrecto del comando; repetir en raíz nueva (no es FAIL de la sonda)
si código 3 / NOT_READY         -> falta la candidata o la configuración; no se descarga nada; no hay juicio
si A-22 / A-23 (barrera)        -> no se inició nada; no hay evidencia creada; no hay juicio
si C7 devuelve FAIL_*           -> integridad NO acreditada; no se declara PASS; se conserva todo
si dependencia ausente          -> UNKNOWN de entorno; no se declara nada sobre B1/B2
en todos los casos              -> no se declara ganador; adjudica Cris con el usuario
```

---

## 7. Lo que este documento **no** autoriza

- No autoriza ejecutar PC-02, la sonda, su `main()` ni el modo `--plan`.
- No autoriza instalar ni actualizar dependencias.
- No autoriza tocar el teléfono.
- No autoriza PC-01 ni PC-03.
- No autoriza usar audio real ni motores SDV/SDI.
- No autoriza modificar la fuente congelada, la candidata R4 ni los artefactos AT01_R2/R3/R4.
- No declara PC-02 validado ni abre la Fase 0.
