# INFORME CONSOLIDADO — HALLAZGO F (ACTUALIZACIÓN DICIEMBRE 2026)

## 1. Estado y Dictamen Global
- **Dictamen Global del Hallazgo F:** `UNKNOWN`
- **Estado Técnico:** Abierto / Investigación en curso. No se declara cierre técnico ni equivalencia de cobertura global entre motores.

## 2. Actualización de Evidencia Primaria (05-12-2026)
Con base en la recuperación y examen local de siete informes JSON primarios (verificados mediante hash SHA-256 por el usuario en Termux), se actualiza el registro documental del Hallazgo F. Los informes no corresponden a una única fixture común, por lo que no constituyen una comparativa controlada de cinco motores sobre entradas idénticas.

### Tabla Ejecutiva de Dictámenes y Trazabilidad
| Motor | Dictamen F-A | Dictamen F-B | Estado Global | Brecha / Observación |
| :--- | :--- | :--- | :--- | :--- |
| **Base** | `PASS_LIMITED_TO_INSTRUMENTED_OBJECTS` | `PASS_LIMITED_TO_CAPTURED_BASE_CHAINS` | `UNKNOWN` | `TRACEABILITY_GAP` (Workdir fuera de ruta y archivos WAV ausentes) |
| **Hardened** | `PASS_LIMITED_TO_INSTRUMENTED_OBJECTS` | `PASS_LIMITED_TO_CAPTURED_BASE_CHAINS` | `UNKNOWN` | `TRACEABILITY_GAP` (Workdir fuera de ruta y archivos WAV ausentes) |
| **EVO** | `PASS_LIMITED_TO_INSTRUMENTED_OBJECTS` | `PASS_LIMITED_TO_CAPTURED_BASE_CHAINS` | `UNKNOWN` | Workdir dentro de "Pruebas Diciembre" |
| **MQR** | `PASS_LIMITED_TO_INSTRUMENTED_OBJECTS` | `PASS_LIMITED_TO_CAPTURED_BASE_CHAINS_AND_LAST_SPAN_CTX` | `UNKNOWN` | Workdir dentro de "Pruebas Diciembre" |
| **v3-01** | `NOT_EXECUTED` | `NOT_EXECUTED` | `UNKNOWN` | API observada: 24 (Target API 36 no satisfecho, execution=NOT_EXECUTED) |
| **v3-02** | `UNKNOWN` | `UNKNOWN` | `UNKNOWN` | API 36 satisfecha, execution=COMPLETED (Descriptores/kernel no inspeccionados) |
| **v3-03** | `PASS_LIMITED` | `PASS_LIMITED` | `UNKNOWN` | API 36 satisfecha, 318 grupos completos, cero errores de instrumentación |

## 3. Limitaciones y Hallazgos Específicos
- **Brecha de Trazabilidad (Base y Hardened):** Los informes declaran workdirs fuera de "Pruebas Diciembre" que no existen localmente y cuyos seis WAV esperados no están disponibles. Esto se clasifica estrictamente como `TRACEABILITY_GAP` (sin implicar eliminación maliciosa, fallo de motor ni invalidación automática).
- **Alcance de los Objetos v3 (v3-02 y v3-03):** Las weakrefs muertas y los cierres observados (como `soundfile_close_returns_closed_true=true`) solo respaldan las capturas y cadenas seleccionadas; no prueban liberación completa de recursos nativos ni ausencia de aliases fuera del alcance instrumentado (`file_descriptor_state`, `kernel_mappings` y `native_soundfile_resource` marcados como `UNKNOWN_NOT_INSPECTED`).
