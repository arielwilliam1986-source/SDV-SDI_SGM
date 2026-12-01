# AT-01-R4 — Propiedad y cierre del handle nativo `SNDFILE*`

**Objeto.** Fijar quién es el propietario del `SNDFILE*`, cuál es la única ruta de liberación, bajo
qué condiciones esta clase puede invocar `sf_close()` directamente, y qué queda fuera de garantía.
Clasificación: `DOCUMENTED_FACT`, `EXPERIMENTAL_RESULT`, `THEORETICAL_DEDUCTION`, `HYPOTHESIS`,
`UNKNOWN`.

---

## 1. Hechos de partida

| Hecho | Clase | Fuente |
| --- | --- | --- |
| `SoundFile.close()`: `flush()` → `sf_close(self._file)` → `_file = None` → `_error_check(err)` (0.12.1 y 0.14.0, cuerpo idéntico) | `DOCUMENTED_FACT` | `logs/09*`, `logs/14` |
| `closed` es `self._file is None`; `__del__` llama a `self.close()` | `DOCUMENTED_FACT` | `logs/09*` |
| `sf_close` valida el puntero y llama a `psf_close`, que libera `SF_PRIVATE` **siempre** (sin retornos tempranos) | `DOCUMENTED_FACT` | upstream 1.2.0 / 1.2.2, `src/sndfile.c` |
| `VALIDATE_SNDFILE_AND_ASSIGN_PSF` devuelve **0** si el puntero es inválido o el `Magick` no coincide, **sin liberar** | `DOCUMENTED_FACT` | ídem |
| `psf_fclose` respeta `do_not_close_descriptor` (`closefd=False`): no cierra `fd_r` | `DOCUMENTED_FACT` | ídem, `src/file_io.c` |
| `sf_write_sync` en modo lectura es un no-op (`psf_fsync` sólo hace `fsync` en escritura) | `DOCUMENTED_FACT` | ídem |
| Neutralizar `_file` sin `sf_close` retiene ≈ 10.9 KB por handle | `EXPERIMENTAL_RESULT` | `logs/11_leak_h3a.log` |

Consecuencia central (`THEORETICAL_DEDUCTION`): **un segundo `sf_close` sobre un handle ya liberado
puede devolver 0** (validación fallida ⇒ 0) tras leer memoria liberada. Un `rc == 0` sólo es evidencia
de liberación si la llamada es la primera y única. De ahí la disciplina de una sola liberación.

## 2. Propietario y ruta única

- **Mientras el lector está abierto:** el propietario es el `SoundFile` de soundfile; el descriptor
  `fd_r` es de Python (`closefd=False`) y lo cierra esta clase.
- **En el cierre:** la propiedad se decide por evidencia, no por convención:
  - si el flush interno terminó y `close()` retornó, liberó soundfile;
  - si `close()` lanzó con el flush **observado como fallido o interrumpido**, soundfile no llegó a
    la etapa `sf_close` y el propietario libera;
  - si `close()` lanzó con el flush correcto, no se sabe si liberó soundfile: **no se libera**.
- **Ruta única de liberación:** en cada cierre hay exactamente **una** ejecución de `sf_close`. Las
  ramas son mutuamente excluyentes (`ANALISIS_DOUBLE_FLUSH.md` §7) y la rama propia sólo se alcanza
  cuando el flush observado demuestra que no hubo despacho.

## 3. Obligaciones para invocar `sf_close()` directamente

R4 sólo lo hace en la rama compensatoria (flush fallido/interrumpido antes de `sf_close`). Cada
obligación exigida por la misión, con su prueba:

| Obligación | Cómo se cumple | Prueba |
| --- | --- | --- |
| **Propiedad exclusiva del handle** | El handle sólo lo referencia `sf_obj._file`; el descriptor es de Python; la clase no comparte el objeto | `R4-A02`, `R4-A03` (una sola liberación, `by_us=True`, `rc=0`) |
| **No hubo despacho anterior** | El orden documentado pone `flush()` antes de `sf_close`; el flush observado lanzó, y `flush()` no puede liberar el handle (no-op en lectura) | `R4-A02`, `R4-A03` + hecho §1 |
| **No existe ruta de doble liberación** | `sf_obj.close()` ya propagó y no volverá a ejecutarse sobre este handle: `_file` se neutraliza inmediatamente después; `__del__` y cualquier `close()` posterior son no-ops | `R4-A07` (cinco rutas distintas) |
| **El `SoundFile` no volverá a operar sobre el handle** | Tras neutralizar, `closed` es `True` y todas las rutas de soundfile llaman a `_check_if_closed()` antes de usar `_file` | `R4-A07`, `H3-A-04` |
| **Comportamiento estable en las versiones examinadas** | Orden y semántica verificados en soundfile 0.12.1 y 0.14.0 y en libsndfile 1.2.0 y 1.2.2; la atribución no depende de detalles internos de C | `logs/09*`, `logs/13`, `logs/14` |

## 4. Por qué no se libera en los casos dudosos

| Situación | Liberar nosotros | Riesgo | Política |
| --- | --- | --- | --- |
| flush fallido/interrumpido | sí | ninguno identificado: el handle no se tocó | `sf_close_por_propietario_python` (confirma sólo con `rc == 0`) |
| `close()` lanzó con `_file is None` | no | doble liberación: soundfile ya llamó a `sf_close` | `sf_close_despachado_por_soundfile_sin_confirmar` |
| `close()` lanzó con `_file` vinculado y flush correcto | no | doble liberación (posible `free` ya ejecutado) | `sf_close_no_atribuible_sin_reintento` |
| sin instrumentación disponible | no | no hay evidencia de la etapa | `sf_close_no_atribuible_sin_reintento` |

`THEORETICAL_DEDUCTION`: el coste del criterio conservador es una retención acotada (≈ 10.9 KB) en
una rama que, con el binding instalado, sólo se alcanza si el propio `sf_close` falla al convertir
argumentos o si llega una interrupción asíncrona en esa llamada. El coste del criterio agresivo sería
un `free` doble sobre memoria de libsndfile, con corrupción silenciosa.

## 5. Qué demuestran las pruebas (y qué no)

`EXPERIMENTAL_RESULT` en los tres entornos (`RESULTADOS.json`, 53/53 PASS):

- `R4-A01` cierre normal: 1 flush, 1 `sf_close` despachado por soundfile, `_file` desvinculado por
  soundfile, `fd_r` cerrado, `CLOSED_CONFIRMED`.
- `R4-A02`/`R4-A03` flush fallido (binding y método interno): liberación propia única con `rc == 0`,
  `CLOSED_CONFIRMED`, descriptor cerrado; sin fuga medible (`logs/11`, ≈ 8–9 B/iter).
- `R4-A04` `sf_close` con error: no se repite la llamada; estado no confirmado; descriptor cerrado.
- `R4-A05a/b` `KeyboardInterrupt`/`SystemExit` durante el flush: se conserva **el mismo objeto** de
  excepción (`close_pending_exc is exc`, propagación por `_safe_close_handle`), una sola liberación y
  descriptor cerrado.
- `R4-A06a/b` interrupción durante `sf_close`: no se infiere ni liberación ni vida del handle; no se
  reintenta; estado no confirmado; misma excepción preservada.
- `R4-A07` `__del__` y `close()` posteriores en cinco rutas: sin nuevas llamadas a `sf_close` ni a
  `sf_write_sync`.
- `R4-A08` cinco `close()` consecutivos: 1 `sf_close`, 1 `close()` de kernel, estado estable.

No se demuestra —ni se afirma— que el bloque nativo se libere “por objeto”: la evidencia de la
liberación es la política registrada (`native_release`) más la medición agregada de heap
(`logs/11_leak_h3a.log`). `sf_obj.closed` **no** se usa como prueba.

## 6. Residual declarado

1. **`UNKNOWN`**: liberación real cuando `sf_close` lanza tras entrar en C. No hay observador fiable
   y no se reintenta; retención máxima acotada al handle.
2. **`UNKNOWN` en dispositivo**: comportamiento en Android/Termux (`NOT_RUN`).
3. **`HYPOTHESIS`**: que versiones no examinadas mantengan el orden `flush → sf_close`; las pruebas
   `R4-A01..A03` lo detectarían al ejecutarse en ese entorno.
4. **Fuera de alcance**: concurrencia multi-hilo sobre el mismo lector; cooperación de terceros que
   reasignen descriptores (`ANALISIS_H3B` de AT-01-R3 sigue vigente sin cambios).

## 7. Estado de la adjudicación

AT-01-R4 **no declara H3-A aceptado**. Presenta: política única, atribución instrumentada y medida,
ausencia de doble liberación en las rutas probadas, y límites explícitos. La adjudicación final
corresponde a Cris tras revisar el commit, el código, las pruebas y los registros.
