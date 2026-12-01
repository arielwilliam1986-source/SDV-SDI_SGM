# AT-01-R3 — H3-B: reutilización del descriptor y límites de la identidad de inodo

**Ámbito.** `B2ReopenVerifiedReader` cierra el descriptor que abrió (`fd_r`) con una verificación
previa de identidad `(st_dev, st_ino)`. La pregunta de esta misión es doble: **¿qué garantiza
realmente esa verificación?** y **¿puede el cierre afectar a un descriptor que ya no es del
propietario?**

Clasificación: `DOCUMENTED_FACT`, `EXPERIMENTAL_RESULT`, `THEORETICAL_DEDUCTION`, `HYPOTHESIS`, `UNKNOWN`.

---

## 1. Qué identifica `(st_dev, st_ino)` — `DOCUMENTED_FACT` + `EXPERIMENTAL_RESULT`

`(st_dev, st_ino)` identifica un **inodo** dentro de un dispositivo, no una **descripción de archivo
abierta** (OFD). Dos `open()` del mismo path producen OFDs distintas con la misma identidad; `dup()`
produce dos descriptores que comparten OFD.

Medición en este contenedor (`tests/identity_probe_h3b.py`, `logs/10_h3b_identidad_inodo.log`):

```
identidad f1      : (65024, 541717)
identidad f2      : (65024, 541717) (otro open() del mismo archivo)
identidad f3=dup  : (65024, 541717) (dup de f1)
identidad g1      : (65024, 541718) (otro archivo)
¿(st_dev, st_ino) distingue f1 de f2?      -> False
¿(st_dev, st_ino) distingue f1 de dup(f1)? -> False
¿(st_dev, st_ino) distingue f1 de otro?    -> True
```

`EXPERIMENTAL_RESULT`: la identidad sólo separa **archivos distintos**. La única forma estándar de
discriminar OFDs en Linux es `kcmp(KCMP_FILE)`, que en este sandbox devuelve `ENOSYS` (errno 38):

```
kcmp(KCMP_FILE, f1, f2): {'available': False, 'return': -1, 'errno': 38, 'errno_name': 'Function not implemented'}
kcmp(KCMP_FILE, f1, f3): idem      kcmp(KCMP_FILE, f1, g1): idem
```

En consecuencia, cualquier afirmación del tipo “este descriptor sigue siendo mío porque `fstat`
coincide” es **falsa en general**: sólo dice “este número apunta hoy a un inodo con la misma
identidad que el que abrí”. `UNKNOWN` en dispositivo (disponibilidad de `kcmp` en Android/Termux:
`NOT_RUN`).

Alternativas de discriminación consideradas y descartadas como prueba:
`/proc/self/fdinfo/<fd>` (`pos`, `flags`, `mnt_id`) es una **heurística** (dos OFDs del mismo inodo
pueden coincidir en `pos` y `flags`); `pidfd_getfd`/`kcmp` requieren capacidades que este entorno no
tiene. Se registran como `HYPOTHESIS` de endurecimiento futuro, no como garantía.

---

## 2. Escenarios exigidos y resultado medido

Todos con libsndfile real (`EXPERIMENTAL_RESULT`), en directorios temporales, sin audio real.

| Caso | Escenario | Resultado observado |
| --- | --- | --- |
| `H3-B-01` | cierre externo de `fd_r`, número reciclado vía `dup2` con **otro inodo** | `fd_close_info.policy = identidad_divergente`; **no** se cierra; el descriptor reciclado sigue abierto y legible; estado `CLOSE_ATTEMPTED_UNCONFIRMED` |
| `H3-B-02` | cierre externo de `fd_r`, número reciclado vía `dup2` con el **mismo inodo** (OFD distinta) | identidad idéntica ⇒ **se cierra el número**; estado `CLOSED_CONFIRMED`; el dueño real de esa OFD (`same_b`) sigue usable ⇒ **límite declarado**, no garantía |
| `H3-B-03` | cierre externo concurrente controlado de `fd_r` | `fstat` previo falla (`EBADF`) ⇒ `fd_close_info.policy = fstat_previo_fallido`; estado `CLOSE_ATTEMPTED_UNCONFIRMED`; no se “confirma” un cierre que no se hizo |
| `H3-B-04` | segundo y tercer `close()` de la clase propietaria | `sf_close` 1 vez, `close()` de kernel 1 vez (contador sobre `_os_close`), estado estable |
| `H3-B-05` | descriptor ajeno vivo durante el cierre | intacto y legible tras el cierre; no se cierra ningún descriptor que la clase no haya abierto |

`H3-B-02` está escrito **para fijar el límite**, no para ocultarlo: si el número se recicla con el
mismo inodo, la verificación no puede distinguirlo y el cierre ocurre. El daño queda acotado al
número (la OFD propietaria sigue viva), pero el número deja de ser utilizable por quien lo recicló.

---

## 3. Garantías que sí se declaran

`THEORETICAL_DEDUCTION` a partir de los hechos §1 y de las pruebas §2, bajo la disciplina
`ownership_discipline = "EXCLUSIVA_EN_PROCESO_MONOHILO"`:

1. **No cierre a ciegas.** Si el `fstat` previo falla o la identidad diverge, no se llama a
   `close()`: el número no se toca. (`H3-B-01`, `H3-B-03`)
2. **Cierre único.** El descriptor se cierra como máximo una vez por instancia, y sólo si el handle
   nativo ya no puede usarlo (la liberación de §H3-A precede al `close`). (`H3-B-04`)
3. **Nada de cierres globales.** La clase sólo cierra el número que ella misma abrió; no recorre
   descriptores ni cierra por path. (`H3-B-05`)
4. **Sin confirmación sin evidencia.** `CLOSED_CONFIRMED` exige `close()` del kernel verificado; un
   cierre externo deja el estado en `CLOSE_ATTEMPTED_UNCONFIRMED` con el motivo. (`H3-B-03`)
5. **Propiedad declarada, no supuesta.** La política sólo es válida mientras `fd_r` no salga del
   objeto y no haya un tercero cerrando/reasignando descriptores del mismo proceso.

## 4. Lo que NO se garantiza (y por qué)

| Afirmación prohibida | Estado real |
| --- | --- |
| “`(st_dev, st_ino)` identifica una OFD” | **Falso** (§1). `EXPERIMENTAL_RESULT` |
| “`fstat` + `close` elimina la carrera TOCTOU” | **Falso**: entre el `fstat` y el `close` el número puede cerrarse y reciclarse. La ventana es de dos syscalls y no es atómica. `THEORETICAL_DEDUCTION` |
| “el caso mismo-inodo queda cubierto por la prueba de otro inodo” | **No**: se prueba aparte (`H3-B-02`) y el resultado es el límite, no la cobertura |
| “propiedad inequívoca frente a un tercero que reutiliza el mismo inodo” | **No garantizada**. Requeriría identidad de OFD (`kcmp`), no disponible aquí (`UNKNOWN`) |
| “seguridad multi-hilo” | **No**. `close()` concurrente sobre el mismo lector no está soportado (`NOT_RUN`) |

Riesgos residuales aceptados y su consecuencia:

- **Reciclaje con el mismo inodo** ⇒ se cierra un número ajeno. Mitigación disponible: transferir la
  propiedad del descriptor a libsndfile (`closefd=True`) y no cerrarlo en Python, o no exponer `fd_r`.
  Se documenta como alternativa; **no** se implementa en R3 porque cambiaría el contrato de propiedad
  de R2 y de la sonda congelada (fuera del alcance autorizado).
- **Cierre externo** ⇒ el lector queda inutilizable y el cierre no se confirma. Es el comportamiento
  correcto: informar en vez de adivinar.
- **Carrera `fstat`→`close`** ⇒ sólo explotable por un participante del mismo proceso que reasigne
  descriptores de forma concurrente; excluido por la disciplina declarada.

---

## 5. Evidencia por caso

| Caso | Clase de evidencia |
| --- | --- |
| `H3-B-01` | `REAL_LIBSNDFILE` + `dup2` (kernel), inodo distinto |
| `H3-B-02` | `REAL_LIBSNDFILE` + `dup2` (kernel), mismo inodo — límite |
| `H3-B-03` | `REAL_LIBSNDFILE` + cierre externo controlado (`EBADF`) |
| `H3-B-04` | `REAL_LIBSNDFILE` + contador en el seam `_os_close` |
| `H3-B-05` | `REAL_LIBSNDFILE` (kernel), descriptor ajeno vivo |
| identidad de inodo | `EXPERIMENTAL_RESULT` (log 10), no forma parte de la suite |

Ninguno de estos casos se apoya en fakes de libsndfile: todos usan `soundfile` y libsndfile reales;
las inyecciones se limitan a forzar el escenario (cierre externo, `dup2`) sin sustituir el stack.
