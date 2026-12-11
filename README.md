# Sistema de Control de Tareas

Proyecto Django con CRUD web y API REST de proyectos, tareas y actividades. Incluye autenticación mediante sesiones, permisos por modelo, administración de grupos y documentación Swagger y ReDoc.

## Requisitos

- Git, Python 3.13 o 3.14 y MySQL Community Server 8.4 LTS nativo.
- Cliente MySQL y bibliotecas de desarrollo para compilar mysqlclient si no existe una rueda compatible.
- Ejecutar los comandos desde la carpeta que contiene manage.py.

```text
git clone https://github.com/MarksZero/DjangoProject.git
cd DjangoProject
```

### Windows (PowerShell)

Instalar Python y MySQL 8.4 con sus instaladores oficiales, iniciar el servicio MySQL y comprobar que mysql está en PATH.

```powershell
py -3.14 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
Copy-Item .env.example .env
```

Si se utiliza Python 3.13, cambiar -3.14 por -3.13. Si la activación está bloqueada por PowerShell, utilizar .\.venv\Scripts\python.exe. Si mysqlclient requiere compilación, instalar las herramientas C++ y las bibliotecas de cliente compatibles. No copiar un entorno virtual entre sistemas operativos.

### CachyOS (Fish)

Instalar MySQL 8.4 nativo y sus bibliotecas desde AUR (mysql84, mysql-clients84 y libmysqlclient84). Revisar los conflictos entre las bibliotecas MySQL y MariaDB antes de confirmar; no forzar dependencias. En una instalación nueva, inicializar el directorio de datos únicamente si está vacío y cambiar la contraseña temporal de root. No reinicializar bases existentes.

```fish
sudo pacman -S --needed base-devel pkgconf
sudo systemctl enable --now mysqld
sudo systemctl status mysqld --no-pager
python -m venv .venv
source .venv/bin/activate.fish
python -m pip install -r requirements.txt
cp -n .env.example .env
```

En Bash, usar source .venv/bin/activate. En otras distribuciones instalar MySQL 8.4 y las bibliotecas de desarrollo correspondientes; el nombre del servicio puede variar.

Si mysqlclient estaba compilado con bibliotecas MariaDB que se reemplazaron por MySQL:

```text
python -m pip install --force-reinstall --no-cache-dir --no-binary=mysqlclient mysqlclient==2.3.0
python -c "import MySQLdb; print('Conector MySQL operativo')"
```

## Base de datos y configuración

Con MySQL activo, ejecutar los scripts una sola vez como administrador, desde la raíz:

```text
mysql -u root -p -e "source 01_crear_base.sql"
mysql -u root -p -e "source 02_crear_usuario.sql"
mysql -u root -p -e "source 03_permisos.sql"
```

El segundo script genera una contraseña aleatoria para control_tareas_app. Guardarla de forma privada. En instalaciones existentes, no recrear la base ni el usuario.

Editar el archivo .env local, creado a partir de .env.example:

```dotenv
DB_ENGINE=mysql
DB_NAME=control_tareas
DB_USER=control_tareas_app
DB_PASSWORD=REEMPLAZAR_CON_CONTRASENA_LOCAL
DB_HOST=localhost
DB_PORT=3306
SECRET_KEY=REEMPLAZAR_CON_CLAVE_SECRETA_LOCAL
DEBUG=false
ALLOWED_HOSTS=127.0.0.1,localhost
```

Generar una clave secreta independiente por instalación:

```text
python -c "import secrets; print(secrets.token_hex(48))"
```

No publicar el .env. Si se actualiza desde una versión anterior, respaldar este archivo fuera del repositorio antes de git pull y restaurarlo localmente. Las credenciales que estuvieron en el historial deben rotarse: retirar el archivo del seguimiento no borra versiones anteriores.

Para cambiar la contraseña de una cuenta existente, ejecutar en una sesión administrativa de MySQL:

```sql
ALTER USER 'control_tareas_app'@'localhost' IDENTIFIED BY RANDOM PASSWORD;
```

Actualizar DB_PASSWORD en .env con la contraseña nueva y generar una SECRET_KEY nueva. El cambio de clave puede invalidar sesiones. Comprobar conexión:

```text
mysql -u control_tareas_app -p control_tareas
```

## Migraciones y ejecución

Con MySQL activo y el entorno virtual activado:

```text
python -m pip check
python manage.py check
python manage.py migrate
python manage.py showmigrations
python manage.py createsuperuser
python manage.py runserver 127.0.0.1:8000 --insecure
```

Crear superusuario solo si no existe. Para volver a ejecutar, activar el entorno, iniciar MySQL y aplicar las migraciones pendientes. El parámetro --insecure sirve los archivos estáticos con DEBUG=false en desarrollo local; no utilizar runserver en producción.

| Interfaz | URL local |
|---|---|
| Inicio | http://127.0.0.1:8000/ |
| Login | http://127.0.0.1:8000/login/ |
| Administración | http://127.0.0.1:8000/admin/ |
| Proyectos | http://127.0.0.1:8000/proyectos/ |
| Tareas | http://127.0.0.1:8000/tareas/ |
| Actividades | http://127.0.0.1:8000/actividades/ |
| Grupos | http://127.0.0.1:8000/grupos/ |
| API | http://127.0.0.1:8000/api/ |
| Swagger | http://127.0.0.1:8000/swagger/ |
| ReDoc | http://127.0.0.1:8000/redoc/ |
| Esquema JSON | http://127.0.0.1:8000/swagger.json |

Detener el servidor con Ctrl+C.

## Autenticación y autorización

LoginView autentica usuarios mediante sesiones de Django almacenadas en la base de datos. Las sesiones se configuran con una duración de 3600 segundos y expiración al cerrar el navegador. El cierre de sesión de la aplicación utiliza POST con protección CSRF.

El CRUD web utiliza LoginRequiredMixin y PermissionRequiredMixin. Los visitantes sin sesión son redirigidos al login y las cuentas autenticadas sin el permiso requerido reciben HTTP 403. El control se aplica en el servidor.

Crear usuarios ordinarios en /admin/ y asignar grupos y permisos mediante /grupos/. Ejemplos de grupos:

| Grupo | Permisos |
|---|---|
| Lectores | view_proyecto, view_tarea, view_actividad |
| Gestores | view, add, change y delete de los tres modelos |
| Superusuario | Acceso completo |

Los grupos se crean desde la interfaz, no vienen preinstalados. Para gestionar grupos se requieren los permisos view_group, add_group, change_group y delete_group según la operación. Un gestor delegado solo puede asignar permisos de la aplicación que ya posee y usuarios permitidos por el formulario. La autorización es por modelo, no por registro.

## CRUD web y API

Cada sección permite listar, crear, consultar, editar y eliminar según permisos. Desde un proyecto se accede a sus tareas y desde una tarea a sus actividades. El borrado en cascada conserva las reglas del modelo.

| Recurso | Colección | Detalle |
|---|---|---|
| Proyectos | /api/proyectos/ | /api/proyectos/{id}/ |
| Tareas | /api/tareas/ | /api/tareas/{id}/ |
| Actividades | /api/actividades/ | /api/actividades/{id}/ |

GET requiere view; POST, add; PUT/PATCH, change; DELETE, delete. La API utiliza autenticación por sesión o Basic Authentication. Las escrituras mediante sesión requieren CSRF. En un despliegue real utilizar HTTPS.

Swagger y ReDoc utilizan drf-yasg y requieren autenticación. Consultar el esquema no concede acceso a los recursos de la API.

## Pruebas sobre MySQL

Para ejecutar la suite en desarrollo, conceder como administrador permisos únicamente sobre la base independiente de pruebas:

```sql
GRANT ALL PRIVILEGES ON test_control_tareas.* TO 'control_tareas_app'@'localhost';
```

Django crea y elimina la base de pruebas; no usar la base de producción como base de pruebas.

```text
python -m pip check
python manage.py check
python manage.py makemigrations --check --dry-run
python manage.py test sistema_control --verbosity 2
```

La suite incluye CRUD, validación de datos, restricciones, sesiones, permisos, grupos, CSRF y documentación. Verificar también en el navegador login, logout, acceso permitido y denegado, gestión de grupos, Swagger y ReDoc.

## Evidencias

[Evidencias de la Evaluación 3](Evidencias.pdf). Las evidencias de la Evaluación 4 se incorporarán por separado.
