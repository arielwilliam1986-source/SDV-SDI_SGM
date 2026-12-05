# MATRIZ COMPARATIVA F-A / F-B — HALLAZGO F

## Desglose Detallado por Motor

### 1. Motor Base
- Dictamen F-A: PASS_LIMITED_TO_INSTRUMENTED_OBJECTS
- Dictamen F-B: PASS_LIMITED_TO_CAPTURED_BASE_CHAINS
- Estado Global: UNKNOWN
- SHA-256: 1090fac517ca1c257b3fdf48915332464e795e0ad85e4f9abc307fd6d2407e14
- Observaciones: Presenta TRACEABILITY_GAP. Workdir declarado fuera de ruta aprobada; archivos WAV no disponibles localmente.

### 2. Motor Hardened
- Dictamen F-A: PASS_LIMITED_TO_INSTRUMENTED_OBJECTS
- Dictamen F-B: PASS_LIMITED_TO_CAPTURED_BASE_CHAINS
- Estado Global: UNKNOWN
- SHA-256: abde65cde96b962ca1c921d2f4897663f7e13b31ea46a50490febb68087de19d
- Observaciones: Presenta TRACEABILITY_GAP idéntico al motor Base.

### 3. Motor EVO
- Dictamen F-A: PASS_LIMITED_TO_INSTRUMENTED_OBJECTS
- Dictamen F-B: PASS_LIMITED_TO_CAPTURED_BASE_CHAINS
- Estado Global: UNKNOWN
- SHA-256: 3cde63e35651a3f99d0b90b2241a869b674e1404fabf7a97e1e89d799bab92e1
- Observaciones: Workdir localizado dentro de Pruebas Diciembre. Comparte set de fixtures con Hardened y MQR.

### 4. Motor MQR
- Dictamen F-A: PASS_LIMITED_TO_INSTRUMENTED_OBJECTS
- Dictamen F-B: PASS_LIMITED_TO_CAPTURED_BASE_CHAINS_AND_LAST_SPAN_CTX
- Estado Global: UNKNOWN
- SHA-256: d872ce7e92de6f392438c6cbabb83b17e127a7eca5b8f58f1e3f72546717de62
- Observaciones: Extiende F-B al último contexto de span. Workdir dentro de Pruebas Diciembre.

### 5. Motor v3-01
- Dictamen F-A: NOT_EXECUTED
- Dictamen F-B: NOT_EXECUTED
- Estado Global: UNKNOWN
- SHA-256: eb48cbd2c2f341008d5e2c45105bf08fcb7f399616507f712272890f41493253
- Observaciones: Schema sdv-sdi-f-ab-v3/2. API Android 24 observada; requisito de API 36 no satisfecho (target_environment_match=false).

### 6. Motor v3-02
- Dictamen F-A: UNKNOWN
- Dictamen F-B: UNKNOWN
- Estado Global: UNKNOWN
- SHA-256: 757dbe4462b03984ddf7b0895b590e598bba711576fe486b3292f35c5c8c23d9
- Observaciones: Schema sdv-sdi-f-ab-v3/2. API 36 satisfecha (execution=COMPLETED). Dos corridas. File descriptors, mapeos de kernel y recursos nativos marcados como UNKNOWN_NOT_INSPECTED.

### 7. Motor v3-03
- Dictamen F-A: PASS_LIMITED
- Dictamen F-B: PASS_LIMITED
- Estado Global: UNKNOWN
- SHA-256: 32efb480f6a5a6a626916c406274d32665da6832494399b210b8bc0d7487794c
- Observaciones: Schema sdv-sdi-f-ab-v3/3. 318 grupos completos. Cero errores de instrumentación. Recursos nativos declarados UNKNOWN_NOT_INSPECTED.
