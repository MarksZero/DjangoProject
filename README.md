# Sistema de Control de Tareas

Proyecto Django con CRUD web y API REST para gestionar proyectos, tareas y actividades.

## Requisitos

Git y Python 3.13. SQLite permite ejecutar el proyecto sin instalar un servidor de base de datos.
Ejecutar los comandos desde la carpeta que contiene `manage.py`.

## Instalación

### Windows · PowerShell

```powershell
cd C:\Users\pablo\PycharmProjects\DjangoProject
py -3.13 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

Si PowerShell bloquea la activación, usar `.\.venv\Scripts\python.exe` en lugar de `python`.

### CachyOS · Bash

```bash
sudo pacman -Syu --needed python python-pip git base-devel pkgconf mariadb-libs
cd DjangoProject
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

Entrar a la ubicación real del proyecto antes de crear el entorno. Si la terminal usa Fish, ejecutar `bash`.
Crear `.venv` en cada equipo; no copiarlo entre Windows y Linux.

## Configuración

Crear `.env` junto a `manage.py`; si ya existe, conservarlo. Generar una clave:

```text
python -c "from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())"
```

Guardar lo siguiente en `.env`, reemplazando el valor de la clave por el resultado:

```dotenv
DJANGO_SECRET_KEY='PEGAR_LA_CLAVE_GENERADA'
DJANGO_DEBUG=false
DJANGO_ALLOWED_HOSTS=127.0.0.1,localhost
DB_ENGINE=sqlite
```

No subir `.env`, `.venv` ni `db.sqlite3` a Git.

## Levantar la web

Con el entorno activo, ejecutar la primera vez:

```text
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver 127.0.0.1:8000 --insecure
```

`createsuperuser` crea las credenciales del administrador y de la API.
`--insecure` permite cargar sus estilos con `DEBUG=false`; usarlo solo para desarrollo local.

- Web: http://127.0.0.1:8000/
- Administración: http://127.0.0.1:8000/admin/
- API: http://127.0.0.1:8000/api/
- Iniciar sesión: http://127.0.0.1:8000/api-auth/login/?next=/proyectos/

La gestión web y la API requieren autenticación. Detener el servidor con Ctrl+C.

Para volver a ejecutar, entrar a la carpeta del proyecto y activar el entorno:

```powershell
# Windows
.\.venv\Scripts\Activate.ps1
```

```bash
# CachyOS con Bash
source .venv/bin/activate
```

Después, en ambos sistemas:

```text
python manage.py runserver 127.0.0.1:8000 --insecure
```

No es necesario recrear el entorno ni el usuario. Ejecutar `migrate` cuando haya migraciones nuevas.

## MySQL opcional

Con MySQL 8.4 instalado y activo, ejecutar una sola vez desde la raíz del proyecto:

```text
mysql -u root -p -e "source sql/01_crear_base.sql"
mysql -u root -p -e "source sql/02_crear_usuario.sql"
mysql -u root -p -e "source sql/03_permisos.sql"
```

El segundo script devuelve la contraseña del usuario creado. Reemplazar `DB_ENGINE=sqlite` en `.env` y añadir los datos de conexión:

```dotenv
DB_ENGINE=mysql
DB_NAME=control_tareas
DB_USER=control_tareas_app
DB_PASSWORD='PEGAR_LA_CONTRASEÑA_DEL_USUARIO_SQL'
DB_HOST=localhost
DB_PORT=3306
```

Ejecutar `migrate` y `createsuperuser` en esa base. Cambiar de motor no copia los datos de SQLite.
El script `02_crear_usuario.sql` es específico de MySQL y no se ejecuta directamente en MariaDB.

## CRUD web

Iniciar sesión y abrir [Proyectos](http://127.0.0.1:8000/proyectos/), [Tareas](http://127.0.0.1:8000/tareas/) o [Actividades](http://127.0.0.1:8000/actividades/). Cada sección permite listar, crear, ver el detalle, editar y eliminar con confirmación.

En el detalle de un proyecto, **Ver tareas** abre su listado. En el detalle de una tarea, **Ver actividades** abre el suyo. Si creas un registro desde uno de esos listados, el proyecto o la tarea queda preseleccionado.

[Evidencias de la Evaluación 3](Evidencias.pdf).


## API

| Recurso | Listar y crear | Consultar, editar y eliminar |
|---|---|---|
| Proyectos | `/api/proyectos/` | `/api/proyectos/{id}/` |
| Tareas | `/api/tareas/` | `/api/tareas/{id}/` |
| Actividades | `/api/actividades/` | `/api/actividades/{id}/` |

Las colecciones admiten GET/POST; el detalle, GET/PUT/PATCH/DELETE.
Eliminar un proyecto elimina sus tareas y actividades. Los usuarios autenticados comparten el acceso a los registros.

## Pruebas

```text
python manage.py check
python manage.py test sistema_control
python -m pip check
```
