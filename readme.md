# ETL de listas ONU y OFAC

El proyecto integra la lista consolidada de sanciones de la ONU y la lista SDN de OFAC. Descarga ambos XML, homologa los registros en Python, carga el corte en PostgreSQL y exporta seis CSV para el análisis y el monitoreo en Power BI.

## Requisitos

- Python 3 con `pip` y `venv`. El entorno local verificado usa Python 3.15.2 en macOS.
- PostgreSQL en ejecución y los comandos `createdb` y `psql` en el PATH.
- Un rol de PostgreSQL que pueda crear la base y sus tablas, o una base preparada por un administrador con permisos para consultar, insertar, actualizar y truncar las tablas y usar sus secuencias.
- Acceso a Internet para descargar los XML. Para enviar notificaciones, se necesita un servidor SMTP con STARTTLS, credenciales y un destinatario.

## Instalación y configuración

Ejecuta los comandos desde la raíz del repositorio. Usa una terminal en Linux o macOS y PowerShell en Windows. Crea `.venv` en cada equipo y usa su intérprete directamente. [Documentación de Python sobre entornos virtuales](https://docs.python.org/3/library/venv.html)

### Linux y macOS

```bash
python3 -m venv .venv
./.venv/bin/python -m pip install -r requirements.txt
if [ ! -f .env ]; then cp .env.example .env; fi
```

En Linux, si el sistema indica que falta `venv`, instala el paquete correspondiente a tu distribución. En Debian y Ubuntu suele llamarse `python3-venv`.

### Windows (PowerShell)

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
if (-not (Test-Path .env)) { Copy-Item .env.example .env }
```

Si tu instalación de Windows ofrece el comando `py`, también puedes usar `py -3 -m venv .venv` en el primer paso. Si PowerShell no encuentra `psql` o `createdb`, agrega al `PATH` la carpeta `bin` de tu instalación de PostgreSQL y abre una terminal nueva.

### Correo y conexión a PostgreSQL

Completa `SMTP_HOST`, `SMTP_PORT`, `SMTP_USER`, `SMTP_PASSWORD` y `SMTP_DESTINATARIO` en `.env` para habilitar el envío. El ETL intenta enviar un correo al terminar con éxito. Si el envío falla, registra el error en el log y conserva los resultados.

`src/carga.py` usa el nombre fijo `onu_ofac_db`. Si la conexión predeterminada de PostgreSQL no coincide con tu instalación, indica el servidor, el puerto y el rol antes de crear la base o ejecutar el ETL. Los valores siguientes son ejemplos. Usa un rol que exista en tu servidor.

**Linux y macOS**

```bash
export PGHOST=localhost PGPORT=5432 PGUSER=postgres
```

**Windows (PowerShell)**

```powershell
$env:PGHOST = 'localhost'
$env:PGPORT = '5432'
$env:PGUSER = 'postgres'
```

Si PostgreSQL pide contraseña, configura el archivo de contraseñas de la cuenta que ejecuta el ETL. En Linux y macOS es `~/.pgpass` con permisos `0600`. En Windows es `%APPDATA%\postgresql\pgpass.conf`. Guarda ese archivo fuera del repositorio. [Documentación de PostgreSQL sobre el archivo de contraseñas](https://www.postgresql.org/docs/current/libpq-pgpass.html)

## Crear la base y las tablas

Los comandos son los mismos en Linux, macOS y Windows.

```bash
createdb onu_ofac_db
psql -X -v ON_ERROR_STOP=1 -d onu_ofac_db -f sql/crear_tablas.sql
```

Ejecuta `createdb` solo si la base todavía no existe. El script crea `sujetos`, cinco tablas relacionadas y `bitacora_ejecucion`. Las sentencias `CREATE TABLE IF NOT EXISTS` permiten repetir la creación con el mismo esquema.

## Ejecutar el ETL

**Linux y macOS**

```bash
./.venv/bin/python main.py
```

**Windows (PowerShell)**

```powershell
.\.venv\Scripts\python.exe main.py
```

**Usa una base destinada a este ETL.** Cada carga exitosa reemplaza los datos de las seis tablas de negocio y reinicia sus secuencias. La ejecución también puede enviar correo.

## Programar la ejecución automática en macOS

La tarea de `launchd` ejecuta el ETL todos los días a las **7:00 a. m., hora local del Mac**. Necesitas una sesión de macOS iniciada, PostgreSQL disponible con la base y las tablas creadas, el entorno `.venv` preparado y acceso a Internet. Ejecuta los comandos desde la raíz del proyecto. [Guía de tareas programadas de Apple](https://developer.apple.com/library/archive/documentation/MacOSX/Conceptual/BPSystemStartup/Chapters/ScheduledJobs.html)

### 1. Preparar la configuración

Crea `local.onu-ofac.etl.plist` con las rutas absolutas del proyecto. El archivo indica a `launchd` que use el Python de `.venv` y la raíz del repositorio como directorio de trabajo. Los respaldos, CSV y logs se escriben en las mismas carpetas que en una ejecución manual.

```bash
.venv/bin/python - <<'PY'
import plistlib
from pathlib import Path

proyecto = Path.cwd().resolve()
configuracion = {
    "Label": "local.onu-ofac.etl",
    "ProgramArguments": [
        str(proyecto / ".venv" / "bin" / "python"),
        str(proyecto / "main.py"),
    ],
    "WorkingDirectory": str(proyecto),
    "StartCalendarInterval": {"Hour": 7, "Minute": 0},
    "StandardOutPath": str(proyecto / "logs" / "launchd.stdout.log"),
    "StandardErrorPath": str(proyecto / "logs" / "launchd.stderr.log"),
}

with (proyecto / "local.onu-ofac.etl.plist").open("wb") as archivo:
    plistlib.dump(configuracion, archivo)
PY
```

Si tu conexión a PostgreSQL depende de `PGHOST`, `PGPORT` o `PGUSER`, configura esos valores en el diccionario `EnvironmentVariables` del plist. La tarea se ejecuta fuera de la terminal donde exportaste las variables.

### 2. Instalar y activar la tarea

```bash
mkdir -p "$HOME/Library/LaunchAgents" logs
plist="$HOME/Library/LaunchAgents/local.onu-ofac.etl.plist"
cp ./local.onu-ofac.etl.plist "$plist" &&
  plutil -lint "$plist" &&
  launchctl bootstrap "gui/$(id -u)" "$plist"
```

### 3. Comprobar la tarea y la bitácora

```bash
launchctl print "gui/$(id -u)/local.onu-ofac.etl"
```

El comando muestra si la tarea quedó registrada. Después de una corrida, revisa la [bitácora del ETL](#verificar-una-ejecución). Si la tarea falla, consulta `logs/launchd.stderr.log`. La salida de consola queda en `logs/launchd.stdout.log`.

### 4. Probar la tarea de forma manual (opcional)

**Este comando inicia una corrida real.** Descarga los XML, reemplaza los datos de las tablas de negocio, actualiza los CSV y puede enviar el correo configurado.

```bash
launchctl kickstart "gui/$(id -u)/local.onu-ofac.etl"
```

### 5. Cambiar la hora o desactivar la programación

Para cambiar el horario, descarga la tarea, edita la copia instalada y vuelve a cargarla. El siguiente ejemplo cambia la hora a las 8:30 a. m.

```bash
dominio="gui/$(id -u)"
plist="$HOME/Library/LaunchAgents/local.onu-ofac.etl.plist"
launchctl bootout "$dominio/local.onu-ofac.etl" &&
  plutil -replace StartCalendarInterval.Hour -integer 8 "$plist" &&
  plutil -replace StartCalendarInterval.Minute -integer 30 "$plist" &&
  plutil -lint "$plist" &&
  launchctl bootstrap "$dominio" "$plist"
```

Para desactivar la programación, descarga la tarea y mueve el archivo fuera de `LaunchAgents`, de modo que macOS no lo cargue en el próximo inicio de sesión.

```bash
launchctl bootout "gui/$(id -u)/local.onu-ofac.etl" &&
  mv "$HOME/Library/LaunchAgents/local.onu-ofac.etl.plist" \
     "$HOME/Library/local.onu-ofac.etl.plist.disabled"
```

## Programar la ejecución automática en Linux

Con el servicio `cron` activo, prepara la carpeta de logs, copia la ruta que imprime `pwd -P` y abre el crontab de tu usuario. [Manual de crontab](https://man7.org/linux/man-pages/man5/crontab.5.html)

```bash
mkdir -p logs
pwd -P
crontab -e
```

Pega esta línea en el editor y reemplaza `/ruta/absoluta/al/proyecto` por la ruta que copiaste. El ETL se ejecutará todos los días a las 7:00 a. m. según la hora del sistema. Si tu conexión requiere `PGHOST`, `PGPORT` o `PGUSER`, añade sus valores al crontab antes de la línea de la tarea.

```cron
0 7 * * * cd "/ruta/absoluta/al/proyecto" && ./.venv/bin/python main.py >> logs/cron.log 2>&1
```

Verifica la entrada con `crontab -l`. Usa `crontab -e` para cambiar la hora o quitar esa línea. Consulta `logs/cron.log` si la tarea falla.

## Programar la ejecución automática en Windows

Desde la raíz del proyecto, abre PowerShell y registra una tarea diaria a las 7:00 a. m., hora local. Esta configuración usa tu cuenta de Windows y requiere que tu sesión esté iniciada. Si necesitas `PGHOST`, `PGPORT` o `PGUSER`, configúralas como variables de entorno de usuario de Windows para que estén disponibles fuera de la consola. [Acciones del Programador de tareas](https://learn.microsoft.com/en-us/powershell/module/scheduledtasks/new-scheduledtaskaction) · [Desencadenadores del Programador de tareas](https://learn.microsoft.com/en-us/powershell/module/scheduledtasks/new-scheduledtasktrigger)

```powershell
$proyecto = (Get-Location).Path
$python = Join-Path $proyecto '.venv\Scripts\python.exe'
$usuario = [System.Security.Principal.WindowsIdentity]::GetCurrent().Name
$accion = New-ScheduledTaskAction -Execute $python -Argument 'main.py' -WorkingDirectory $proyecto
$horario = New-ScheduledTaskTrigger -Daily -At ((Get-Date).Date.AddHours(7))
$cuenta = New-ScheduledTaskPrincipal -UserId $usuario -LogonType Interactive
Register-ScheduledTask -TaskName 'ONU-OFAC-ETL' -Action $accion -Trigger $horario -Principal $cuenta
```

Comprueba la última ejecución y la próxima hora programada con `Get-ScheduledTaskInfo -TaskName 'ONU-OFAC-ETL'`. Puedes cambiar el horario o deshabilitar la tarea desde el Programador de tareas. Si falla, consulta el resultado de la tarea y el log del ETL.

## Verificar una ejecución

Esta consulta sirve en las tres plataformas. Muestra la hora de finalización, el estado y la cantidad de sujetos cargados por fuente.

```bash
psql -X -v ON_ERROR_STOP=1 -d onu_ofac_db -c "SELECT fuente, fecha_inicio, fecha_fin, estado, registros_cargados FROM bitacora_ejecucion ORDER BY fecha_inicio DESC, id DESC LIMIT 10;"
```

Busca las filas de ONU y OFAC de la misma corrida. Si tienen `fecha_fin` y estado `EXITOSO`, la carga terminó. Para confirmar también la exportación, revisa el mensaje de cierre en `logs/etl_*.log`.

## Etapas y archivos generados

| Etapa | Qué hace |
| --- | --- |
| Extracción | Descarga los XML, quita los espacios de nombres de las etiquetas en memoria y valida las estructuras esperadas. Para OFAC compara los registros leídos con el total declarado. |
| Transformación | Homologa identificadores, tipos y nombres. Separa alias, direcciones, nacionalidades o ciudadanías, fechas de nacimiento y programas. Valida y concilia los sujetos de entrada y registra los rechazos por separado. |
| Carga | Requiere sujetos válidos de ambas fuentes. En una transacción, trunca las seis tablas, reinicia sus secuencias, inserta los datos y compara los conteos en PostgreSQL con los esperados. Si falla esa transacción, revierte la carga. |
| Exportación y control | Registra la ejecución por fuente en PostgreSQL, exporta los CSV y escribe el log de la corrida. El envío SMTP se intenta después de exportar en una corrida exitosa. |

| Ubicación | Archivos y comportamiento al repetir |
| --- | --- |
| `data/raw/` | Respaldos `onu_*.xml` y `ofac_*.xml` con marca UTC. Cada descarga validada genera un respaldo nuevo. |
| `data/output/` | `sujetos.csv`, `alias.csv`, `direcciones.csv`, `nacionalidades.csv`, `fechas_nacimiento.csv` y `programas.csv`. Se reemplazan uno por uno mediante archivos temporales. Si la exportación se interrumpe, pueden quedar CSV de corridas distintas. |
| `data/rejects/` | `sujetos_rechazados_*.csv` y `elementos_rechazados_*.csv`, según haya rechazos de cada clase. Los archivos anteriores se conservan. |
| `logs/` | Un archivo nuevo `etl_*.log` por corrida. |
| `bitacora_ejecucion` | Conserva el historial por fuente. Los contadores de rechazados y duplicados se refieren a sujetos principales. |

Para relacionar los CSV en Power BI, conserva los identificadores como texto y usa la combinación de `fuente` e `id_origen` en sujetos y de `fuente` e `id_sujeto_origen` en las tablas relacionadas.

### Actualización del modelo semántico

Después de completar la exportación, el ETL intenta enviar al buzón configurado en `SMTP_DESTINATARIO` un correo con el asunto `ETL ONU - OFAC | Ejecución exitosa`. El flujo de Power Automate vigila ese buzón y usa el asunto para solicitar la actualización del modelo semántico de Power BI. El historial de Power Automate y el historial de actualizaciones del modelo permiten comprobar que se ejecutaron ambos pasos.

## Consultas SQL

Usa el mismo comando en Linux, macOS y Windows.

```bash
psql -X -v ON_ERROR_STOP=1 -d onu_ofac_db -f sql/querys.sql
```

El script consulta los sujetos por tipo y país de dirección, los sujetos con más alias por tipo de alias, los sujetos sin alias, los países con más registros y los nombres, apellidos o alias repetidos. Un sujeto con direcciones en varios países puede contar en más de un grupo. El ranking por tipo usa AKA, FKA y NKA. Los alias de ONU se cargan con `tipo_alias` nulo.

## Pruebas unitarias

**Linux y macOS**

```bash
LC_ALL=C ./.venv/bin/python -B -m unittest discover -s tests -p 'test*.py' -v
```

**Windows (PowerShell)**

```powershell
.\.venv\Scripts\python.exe -B -m unittest discover -s tests -p 'test*.py' -v
```

La suite de `tests/test.py` usa fragmentos XML en memoria y cubre reglas de transformación sin conectarse a PostgreSQL, descargar archivos ni enviar correo. Consulta la [salida de las pruebas](docs/resultados_pruebas.txt).

## Alcance y resultados

El ETL identifica sujetos por fuente e identificador de origen. La coincidencia de un nombre o alias entre listas requiere revisión. La carga incluye cinco clases de datos relacionados. Campos del XML como los documentos de identidad de OFAC quedan fuera del modelo. Si una etapa falla, el ETL intenta enviar un correo de error aunque PostgreSQL no esté disponible. Si el envío también falla, registra ese fallo y vuelve a lanzar el error original.

El [informe de resultados](docs/Informe_resultados.docx) documenta la corrida local del 8 de diciembre de 2026, las reglas de calidad y las limitaciones observadas.
