# FASE 6G.1 — GRAFO CONCEPTUAL DE REFERENCIAS Y CONDICIONES DE CONTROL DEL CASO `S8`

- **Naturaleza del documento:** `ESPECIFICACIÓN CONCEPTUAL DE GRAFO DE REFERENCIAS — SOLO DOCUMENTACIÓN — CERO EJECUCIÓN`
- **Caso regulado:** `S8` (control negativo de ciclo deliberado, complementario de `SECUENCIA_SEGURA_S8.md`)
- **Destinatario técnico:** CRIS (ChatGPT)
- **Estado de ejecución actual:** `NOT_EXECUTED`
- **Estado de revisión:** `PENDIENTE_REVISION_CRIS`
- **Commit base obligatorio:** `0eabc76227582a7b48f858e191caec54030c2e20`

> **PROPÓSITO:** Representar de manera inequívoca la topología de referencias del control negativo `S8` separando tres niveles distintos —(1) referencias locales del caso, (2) contenedores externos que deben quedar libres del objeto objetivo y (3) el contenedor cíclico deliberado—, fijando las condiciones necesarias para atribuir la retención observada al ciclo deliberado y acotando estrictamente los límites de inferencia sobre `H1c`.

---

## 1. Los tres niveles estructurales del grafo en `S8`

| Nivel | Nombre del estrato | Elementos comprendidos | Estado exigido en `F4_NATURAL_RELEASE` de `S8` | Efecto sobre `m0, m1, m2` vs `m3` |
|---|---|---|---|---|
| **Nivel 1** | **Referencias locales del caso** | Nombres léxicos del marco de ejecución del caso en el proceso objetivo: `arr` (variable del bucle de `flush`, que había quedado apuntando a `m3`), el nombre local `mm` (que apuntaba al diccionario de trabajo), el nombre local del contenedor cíclico y cualquier variable temporal local. | **Todas desvinculadas (`None` o `del`)**: ningún nombre local del marco apunta a `m0..m3`, a sus `_mmap`, al diccionario de trabajo ni al contenedor cíclico. | Retira las raíces léxicas directas, pero **desvincular un nombre local no destruye por sí solo un objeto si aún recibe referencias desde los Niveles 2 o 3**. |
| **Nivel 2** | **Contenedores y estructuras externas al ciclo deliberado** | (a) Listas de trabajo; (b) diccionarios de trabajo o resultados (incluido el diccionario `mm` que alojaba `m0..m3`); (c) registros o snapshots de fases; (d) variables de instrumentación (`weakref` sin referencias fuertes); (e) cierres o callbacks (`__closure__`, `__defaults__`, `gc.callbacks`); (f) estructuras auxiliares del supervisor externo. | **Libres de toda referencia fuerte a `m0..m3` y a sus `_mmap` (demostrado y verificable)**: el diccionario `mm` se vacía/libera y ninguna estructura externa conserva punteros al objeto objetivo `m3`. | Al no existir referencias en Nivel 1 ni en Nivel 2 hacia `m0`, `m1` y `m2` (ni pertenecer éstos al Nivel 3), **`m0`, `m1` y `m2` caen a `ob_refcnt == 0` y se liberan naturalmente**. |
| **Nivel 3** | **Contenedor cíclico deliberado (control negativo `S8`)** | Un único contenedor mutable `C_ciclo` construido expresamente por el caso con exactamente dos aristas salientes fuertes: (1) una **autorreferencia `C_ciclo -> C_ciclo`**, y (2) una **referencia hacia el objeto objetivo `C_ciclo -> m3`** (que a su vez sostiene `m3 -> mmap_3`). | **Activo y aislado en el heap sin raíz local ordinaria**: aunque se eliminó el nombre local que apuntaba a `C_ciclo`, la arista `C_ciclo -> C_ciclo` mantiene `ob_refcnt(C_ciclo) >= 1` bajo `gc.disable()`, sosteniendo vivo `m3`. | **`m3` permanece retenido** (`arr_alive[3] == True`, `mmap_alive[3] == True`, `vma_count[3] >= 1` en `H4`). |

---

## 2. Evolución paso a paso del grafo conceptual de `S8`

### 2.1. Estado en `F1_OPEN_ALIVE` (apertura inicial sin ciclo)

- **Nivel 1 (locales):** el nombre local `mm` apunta al diccionario de trabajo `D_mm`.
- **Nivel 2 (contenedores externos):** `D_mm` contiene cuatro referencias fuertes `D_mm["m0"] -> m0`, `D_mm["m1"] -> m1`, `D_mm["m2"] -> m2`, `D_mm["m3"] -> m3`. Las sondas de instrumentación emplean únicamente referencias débiles (`weakref.ref` sobre `m_k` y `mmap_k`), que no incrementan `ob_refcnt`.
- **Nivel 3 (contenedor cíclico):** aún no existe.

### 2.2. Estado en `F2_POST_FLUSH_ARR_ALIVE` (creación del ciclo deliberado sobre `m3`)

- Tras iterar sobre los valores de `D_mm` para ejecutar `flush()`, el nombre local `arr` (Nivel 1) queda apuntando a `m3`.
- Se construye el contenedor `C_ciclo` (Nivel 3) ligado inicialmente a un nombre local temporal (Nivel 1), insertando en `C_ciclo` una referencia a `m3` (`C_ciclo -> m3`) y una referencia a sí mismo (`C_ciclo -> C_ciclo`).
- En este instante, `C_ciclo` recibe **dos** referencias fuertes: una desde el nombre local en el marco (Nivel 1) y otra desde sí mismo (`C_ciclo -> C_ciclo`, Nivel 3). Por su parte, `m3` recibe referencias desde `arr` (Nivel 1), desde `D_mm["m3"]` (Nivel 2) y desde `C_ciclo` (Nivel 3).

### 2.3. Transición de limpieza controlada en `F3_RETENTION_CHECK` / entrada a `F4_NATURAL_RELEASE`

1. **Limpieza explícita del Nivel 2 (contenedores externos):** el diccionario de trabajo `D_mm` deja de retener `m0..m3` (vaciado explícito de entradas y eliminación de su referencia local `del mm`), y ningún registro, snapshot, lista de trabajo, variable de instrumentación ni cierre guarda referencias fuertes a `m0..m3`.
2. **Limpieza explícita del Nivel 1 (nombres locales):** `arr` se reasigna a `None` y el nombre local que apuntaba a `C_ciclo` se elimina del marco (`del nombre_local` o asignación a `None`).
3. **Por qué `del nombre_local` NO destruye `C_ciclo`:** eliminar el nombre local únicamente suprime la arista `marco_local -> C_ciclo`, reduciendo el contador de referencias de `C_ciclo` en una unidad, pero la arista interna `C_ciclo -> C_ciclo` impide que `ob_refcnt(C_ciclo)` llegue a `0`. En consecuencia, `C_ciclo` sobrevive sin raíz local ordinaria y su arista saliente `C_ciclo -> m3` impide que `ob_refcnt(m3)` llegue a `0`.
4. **Resultado diferencial en `F4_NATURAL_RELEASE` (con `gc.disable()` activo y `0` colecciones GC):**
   - `m0`, `m1` y `m2` quedan con `0` referencias entrantes en los Niveles 1, 2 y 3 -> se destruyen determinísticamente (`H2`, `H3`, `H4` y `H5` liberados).
   - `m3` conserva la única arista entrante `C_ciclo -> m3` del Nivel 3 -> continúa vivo y mapeado hasta que, tras `F5_DISK_INTEGRITY`, el sellado del Paso 3 y el `unlink` parcial de `m0..m2` del Paso 4 (`SECUENCIA_SEGURA_S8.md`), el proceso hijo termina naturalmente sin `gc.collect()` ni `_mmap.close()`.

---

## 3. Auditoría obligatoria de contenedores externos antes de atribuir retención al ciclo `S8`

Para evitar atribuir falsamente al ciclo deliberado una retención causada en realidad por una estructura externa olvidada, cada categoría externa debe cumplir su condición de liberación verificable:

| Categoría de contenedor externo (Nivel 2) | Qué significaría que retuviese el objeto objetivo | Qué significa liberarlo / mantenerlo limpio en `S8` | Consecuencia si NO puede demostrarse que dejó de retener `m3` |
|---|---|---|---|
| **Listas de trabajo** | Haber guardado instancias `memmap`, vistas o `_mmap` en una lista auxiliar viva. | No almacenar objetos `memmap` en listas auxiliares (operar sólo con claves/rutas `str`), o vaciar explícitamente la lista (`clear()`) y eliminar su referencia antes de `F4`. | Atribución inválida -> **`UNKNOWN`** (nunca `PASS`). |
| **Diccionarios de trabajo o resultados (`mm`, contextos)** | Mantener vivo `D_mm` (por un segundo alias tipo `ctx`) o guardar `arr` dentro de un diccionario de resultados. | Vaciar/eliminar `mm`, no crear alias no liberados y almacenar en resultados exclusivamente tipos primitivos (`bool`, `int`, `str`, `None`). La liberación efectiva de `m0..m2` en `F4` actúa además como testigo directo de que `D_mm` ya no retiene sus valores. | Si `m0..m2` siguen retenidos -> **`FAIL`**; si el estado de un diccionario externo es incierto -> **`UNKNOWN`** (nunca `PASS`). |
| **Registros o snapshots de fases (`F0`..`F5`)** | Incluir en un snapshot una referencia al array, a su `dtype` mutable con `metadata`, a un `frame` o a una `Exception`. | Serialización/construcción estrictamente primitiva y captura de errores en funciones hoja sin conservar `Exception` ni `__traceback__`. | **`UNKNOWN`** (nunca `PASS`). |
| **Variables de instrumentación** | Conservar una referencia fuerte `m = arr._mmap` o un objeto sonda con atributo fuerte hacia `arr`. | Emplear únicamente `weakref.ref` sin callbacks que capturen al referente y sin variables fuertes en el observador. | **`UNKNOWN`** o **`FAIL`** por contaminación del instrumento (nunca `PASS`). |
| **Cierres o callbacks** | Capturar `arr`, `mm` o `C_ciclo` en `__closure__` o `__defaults__` de funciones o en `gc.callbacks`. | Definir `gc.callbacks` y funciones auxiliares en ámbito separado que sólo toque contadores enteros primitivos, sin acceso léxico al marco de `arr`/`mm`. | **`UNKNOWN`** (nunca `PASS`). |
| **Estructuras auxiliares del supervisor** | En un diseño monoproceso, compartir espacio de objetos con el observador. | En el diseño preferido de procesos separados (`MATRIZ_OBSERVABILIDAD_H5.md`), el supervisor corre en otro proceso (`pid_supervisor != pid_objetivo`) y sólo maneja enteros y cadenas, siendo físicamente incapaz de retener objetos en el heap de `pid_objetivo`. | Si se empleara cualquier estructura auxiliar compartida cuya limpieza no pudiera acreditarse -> **`UNKNOWN`** (nunca `PASS`). |

---

## 4. Distinción conceptual entre los cuatro mecanismos de liberación y persistencia

| Concepto | Qué ocurre exactamente en el grafo de referencias | ¿Destruye `m3` bajo `gc.disable()`? | ¿Ocurre dentro de `S8`? |
|---|---|---|---|
| **1. Liberación de nombres locales** | Se eliminan o ponen a `None` los identificadores locales del marco (`arr`, `mm`, nombre local del ciclo). Sólo desaparecen las aristas del Nivel 1. | **NO**, mientras subsista al menos una arista en Nivel 2 o en Nivel 3. | **SÍ** (antes de medir `F4_NATURAL_RELEASE`). |
| **2. Vaciado o liberación de contenedores externos** | Se vacían y sueltan los contenedores del Nivel 2 (`mm`, listas, registros, cierres), suprimiendo todas las aristas externas acíclicas hacia `m0..m3`. | Destruye **`m0`, `m1` y `m2`** (que carecen de aristas en Nivel 3), pero **NO destruye `m3`** porque `C_ciclo` (Nivel 3) sigue vivo. | **SÍ** (condición indispensable previa a `F4_NATURAL_RELEASE`). |
| **3. Persistencia del ciclo deliberado** | Aun sin raíces en Nivel 1 ni en Nivel 2, la autorreferencia `C_ciclo -> C_ciclo` mantiene `ob_refcnt(C_ciclo) == 1` y sostiene `C_ciclo -> m3 -> mmap_3` mientras la recolección cíclica permanece deshabilitada. | **NO**: `m3` permanece retenido de forma predecible. | **SÍ**: constituye la observación central del control negativo `S8` en `F4` y `F5`, sellada antes de salir el subproceso. |
| **4. Liberación natural posterior del ciclo al eliminar la última referencia controlada** | En ausencia de `gc.collect()`, un contenedor que formaba ciclo sólo caería determinísticamente por conteo de referencias si, conservando todavía una referencia controlada hacia `C_ciclo`, se rompiese primero su arista interna autorreferente (convirtiéndolo de nuevo en acíclico) y después se eliminase esa última referencia controlada (`ob_refcnt == 0`). | **SÍ** cuando se ejecuta esa ruptura controlada; **NO** cuando se pierde la referencia local dejando intacta la autorreferencia interna. | **NO se ejecuta en `S8`**: en `S8` la autorreferencia se mantiene intacta deliberadamente, **no se añade `gc.collect()` y no se fuerza `_mmap.close()`**; el proceso hijo termina naturalmente tras sellar su observación y el sistema operativo reclama el espacio de direcciones del proceso extinguido (lo cual no es liberación Python del ciclo ni otorga `PASS`). |

---

## 5. Alcance invariable de `H1c` en `S8`

1. **`H1c-controlado`:** evalúa exclusivamente el grafo controlado construido por el caso (en `S8`, presencia deliberada del ciclo `C_ciclo -> C_ciclo` que retiene `m3` tras vaciar y soltar los Niveles 1 y 2).
2. **`H1c-observado`:** verifica que la retención observada de `m3` (junto con la liberación simultánea de `m0..m2`) bajo `gc.disable()` y `0` colecciones es compatible con el ciclo deliberado construido.
3. **`H1c-global`:** permanece invariablemente como **`NO_OBSERVABLE`**. `S8` demuestra únicamente que el ciclo deliberado concreto construido sobre `m3` impide su liberación al limpiar referencias locales y contenedores externos bajo `gc.disable()`; **no demuestra detección exhaustiva de todos los ciclos posibles del heap ni puede producir jamás un `PASS` para ausencia global de ciclos.**
