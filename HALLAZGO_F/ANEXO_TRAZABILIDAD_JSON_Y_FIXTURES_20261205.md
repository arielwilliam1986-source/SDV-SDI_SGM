Anexo de trazabilidad de informes JSON y fixtures — Hallazgo F

Fecha: 2026-12-05
Rama prevista: "arena/4da09b39-sdv-sdi-sgm"
Alcance: inspección de lectura de siete informes JSON y comprobación de las rutas externas declaradas por Base y Hardened.

1. Método

Se localizaron y leyeron siete informes JSON dentro de "Pruebas Diciembre". El usuario ejecutó un script de solo lectura en Termux que recalculó el SHA-256 de cada archivo y extrajo sus identificadores, rutas, entradas, parámetros y veredictos.

Posteriormente se comprobó la existencia de los workdirs externos declarados por Base y Hardened, así como la presencia de sus tres WAV sintéticos esperados.

No se ejecutaron motores, harnesses ni procesamiento de audio. No se modificaron los archivos originales.

2. Inventario de informes originales

Informe| Bytes| SHA-256
Base| 7,661| "1090fac517ca1c257b3fdf48915332464e795e0ad85e4f9abc307fd6d2407e14"
Hardened| 7,052| "abde65cde96b962ca1c921d2f4897663f7e13b31ea46a50490febb68087de19d"
EVO| 7,530| "3cde63e35651a3f99d0b90b2241a869b674e1404fabf7a97e1e89d799bab92e1"
MQR| 11,881| "d872ce7e92de6f392438c6cbabb83b17e127a7eca5b8f58f1e3f72546717de62"
v3-01| 3,064| "eb48cbd2c2f341008d5e2c45105bf08fcb7f399616507f712272890f41493253"
v3-02| 385,087| "757dbe4462b03984ddf7b0895b590e598bba711576fe486b3292f35c5c8c23d9"
v3-03| 388,384| "32efb480f6a5a6a626916c406274d32665da6832494399b210b8bc0d7487794c"

Los siete informes están archivados dentro de "Pruebas Diciembre". Los hashes corresponden a los JSON, no a los WAV ni a los motores.

3. Discrepancia de procedencia: Base y Hardened

Los informes Base y Hardened están archivados dentro del directorio aprobado, pero sus campos "WORKDIR" e "INPUT_FILE" apuntan fuera de él:

- Base: "/storage/emulated/0/Download/SGM_FA_FB_BASE_SINTETICO/FA_FB_BASE_20261205T115920Z"
- Hardened: "/storage/emulated/0/Download/SGM_FA_FB_HARDENED_SINTETICO/FA_FB_HARDENED_20261205T121259Z"

La comprobación de Termux devolvió:

- "EXISTS=False"
- "IS_DIR=False"
- Los tres WAV esperados de cada motor: "EXISTS=False", "IS_FILE=False".

Consecuencia: los JSON originales y sus hashes permanecen disponibles, pero los WAV no están disponibles en las rutas declaradas. No podemos volver a verificar sus hashes de entrada ni reproducir esas corridas desde esos directorios.

No se afirma que los WAV hayan sido eliminados definitivamente. La comprobación sólo cubrió las rutas declaradas, no una búsqueda global del dispositivo.

Esta situación se clasifica como una brecha de trazabilidad y procedencia, no como un fallo técnico demostrado del motor ni como invalidación automática de sus resultados.

4. Comparabilidad de las fixtures

Los hashes de entrada registrados muestran tres grupos:

Grupo| Motores| Mix SHA-256
A| Base| "9486dcddd7653ac644b67119f94bbbf0cd015f452213b2bfd516da776a40a3ec"
B| Hardened, EVO, MQR| "67345af333bc77ed445cb5dcdf48b500b2140b77b131167cae7f598453ecb743"
C| v3-02, v3-03| "4900f19c648644804e511d63b6e42a3701acb181427eb3496f1aff3e23858966"

Los tres grupos informan 44,100 Hz, dos canales y 66,150 frames.

Hardened, EVO y MQR comparten también los hashes de las guías vocal e instrumental. v3-02 y v3-03 comparten otra pareja de guías. Base utiliza una fixture diferente.

Por tanto, no se utilizó una fixture única común a los cinco motores. Esta serie no debe presentarse como una comparación controlada intermotor con entradas idénticas.

5. Interpretación de los informes v3

- v3-01: entorno no coincidente con el objetivo; ejecución y F-A/F-B "NOT_EXECUTED".
- v3-02: ejecución completada, pero F-A/F-B/global "UNKNOWN"; dos errores de instrumentación. Es un antecedente histórico.
- v3-03: schema "sdv-sdi-f-ab-v3/3"; dos pasadas; 318 grupos de cadenas completos; cero errores de instrumentación, observación, procesamiento o clasificación; F-A/F-B "PASS_LIMITED"; global "UNKNOWN".

En v3-03:

- Motor SHA-256: "a0550a01cefb1095a0086824e1accfe1d7909b717ff1804920ae6c24d8d8487e"
- Harness SHA-256: "95c08b41d6f6f6dba46b68c7d36c460511c45a56b84ae1d64023ac28325349cf"
- Recursos nativos de SoundFile, descriptores y mappings del kernel: "UNKNOWN_NOT_INSPECTED".
- "gc_enabled_during_observation=True"; "gc_collect_called=False".

La métrica funcional interna del harness no equivale a una exportación WAV ni a una reproducción de audio.

6. Matriz de resultados conservados

Motor| F-A| F-B| Global
Base| PASS_LIMITED| PASS_LIMITED| UNKNOWN
v3| PASS_LIMITED| PASS_LIMITED| UNKNOWN
Hardened| PASS_LIMITED| PASS_LIMITED| UNKNOWN
EVO| PASS_LIMITED| PASS_LIMITED| UNKNOWN
MQR| PASS_LIMITED| PASS_LIMITED| UNKNOWN

Los estados "PASS_LIMITED" se conservan como resultados limitados de los informes. No se elevan a "PASS".

7. Dictamen actualizado

1. Los siete JSON originales están localizados y sus SHA-256 fueron recalculados.
2. Base y Hardened presentan una brecha de trazabilidad: sus workdirs y WAV declarados no existen en las rutas comprobadas.
3. Las fixtures no son idénticas entre los cinco motores.
4. v3-03 es el informe autoritativo de v3 para los resultados limitados F-A/F-B; v3-01 y v3-02 no lo sustituyen.
5. No se realizó reproducción independiente de ninguna corrida.
6. No se declara aprobación global ni cierre del Hallazgo F.

Conclusión global: "UNKNOWN".

8. Integridad y no intervención

La inspección fue de solo lectura. No se movieron, regeneraron ni eliminaron JSON, WAV, motores o carpetas. No se ejecutaron motores, harnesses ni procesamiento de audio.

Este anexo registra los resultados proporcionados y examinados durante la auditoría; no constituye una reproducción independiente.