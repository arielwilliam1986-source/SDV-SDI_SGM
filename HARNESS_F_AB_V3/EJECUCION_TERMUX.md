# Ejecución futura del harness en Termux

> **No ejecutar ahora.** Esta entrega está pendiente de auditoría independiente de Cris y de autorización posterior de Will. Estas instrucciones no prueban compatibilidad ni autorizan ejecución en el dispositivo.

## Requisitos estrictos

El harness sólo inicia el procesamiento si detecta:

- Android API 36 (Android 16) y entorno Termux (`PREFIX` terminado en `/com.termux/files/usr`);
- aarch64 (`aarch64` o `arm64`);
- CPython 3.14.6;
- NumPy 2.5.4;
- SoundFile 0.14.0.

Si alguna comprobación no coincide, el reporte será `NOT_EXECUTED`; no se instalarán ni modificarán dependencias automáticamente. SciPy no se requiere para este escenario, porque `write_wavs=False` evita `true_peak_wav`.

## Obtener el checkout

Después de la auditoría de Cris y la autorización de Will, mantener el checkout en un directorio privado nuevo bajo `$HOME`; ése es sólo el origen del código. Todos los artefactos de ejecución deben quedar bajo `/storage/emulated/0/Download/GitHub Store/lab_sgm/Proyecto SDV-SDI_SGM/Pruebas Diciembre`. El harness sólo admite esa ruta exacta si todavía no existe o un hijo directo nuevo de ella; no admite destinos alternativos. No reutilizar, reemplazar ni borrar ningún contenido existente. El harness rechazará el destino si algún componente es symlink o si hay un ancestro `.git`.

```sh
set -eu
REPO="$HOME/sdv_sdi_sgm_fab_v3"
test ! -e "$REPO"
git clone --depth 1 --single-branch \
  --branch arena/4da09b39-sdv-sdi-sgm \
  https://github.com/arielwilliam1986-source/SDV-SDI_SGM.git \
  "$REPO"
```

El motor y el harness deben corresponder a los archivos publicados en la rama indicada. Antes de ejecutar, comparar los SHA-256 publicados en `HARNESS_F_AB_V3/SHA256SUMS.txt`:

```sh
sha256sum \
  "$REPO/HARNESS_F_AB_V3/harness_f_ab_v3.py" \
  "$REPO/Proyecto SDV-SDI_SGM/MOTOR_SEP_SDV-SDI_v3.py"
```

## Corrida única futura

Usar un nombre de corrida nuevo, de un solo nivel bajo la carpeta autorizada. La carpeta base debe existir; el harness no crea ni modifica sus directorios padres. Si el nombre elegido ya existe, elegir otro: no reutilizar ni borrar el destino. Se conservan el directorio de corrida, los tres WAVs sintéticos y el JSON. No hay limpieza automática ni manual incluida.

```sh
EVIDENCE_ROOT="/storage/emulated/0/Download/GitHub Store/lab_sgm/Proyecto SDV-SDI_SGM/Pruebas Diciembre"
RUN_DIR="$EVIDENCE_ROOT/f_ab_v3_corrida_01"
test -d "$EVIDENCE_ROOT"
test ! -e "$RUN_DIR"
python "$REPO/HARNESS_F_AB_V3/harness_f_ab_v3.py" \
  --engine "$REPO/Proyecto SDV-SDI_SGM/MOTOR_SEP_SDV-SDI_v3.py" \
  --run-dir "$RUN_DIR"
```

El harness genera `synthetic_mix.wav`, `synthetic_vocal.wav` y `synthetic_instrumental.wav` con PCM16 determinista, ejecuta dos pasadas secuenciales del método real `run_processing` con la configuración declarada y escribe `harness_report.json`. No usa audio real, manifiestos ni archivos del usuario, no escribe WAVs de salida SDV/SDI y no elimina artefactos. Si la ejecución se interrumpe, conservar el directorio y todos sus archivos tal como quedaron.

## Lectura del reporte

- Revisar `execution`, `environment`, `fixture`, `processing_runs`, `observation`, `functional_check` y cada dictamen F-A/F-B por separado.
- `NOT_EXECUTED` indica que no comenzó el procesamiento; `UNKNOWN` no se transforma en PASS.
- `PASS_LIMITED` sólo cubre las capturas y cierres Python enumerados en el informe técnico. No implica ausencia global de fugas ni liberación completa de recursos nativos.
- `FAIL` requiere la repetición especificada en la matriz. No es un PASS/FAIL global del motor.
- `global_engine_status` se mantiene `UNKNOWN` por diseño.

La auditoría de Cris y la autorización de Will deben preceder a cualquier ejecución. No se solicita ejecutar antes de esa revisión.