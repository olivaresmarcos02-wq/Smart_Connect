# Smart_Connect

## Descripción del proyecto

SmartConnect es un sistema de gestión de terrenos, viviendas, usuarios y puntos de acceso desarrollado mediante una API REST.

El sistema permite administrar registros, asignar residentes a viviendas y controlar los permisos de los usuarios mediante autenticación JWT, gestionar autorizaciones por punto de acceso y registrar intentos permitidos y denegados.

## Tecnologías utilizadas

- Python 3.13
- Django 6.1
- Django REST Framework
- SimpleJWT
- SQLite
- Django Admin
- Apidog
- Git y GitHub

## Funcionalidades implementadas

- CRUD de usuarios.
- CRUD de terrenos.
- CRUD de viviendas.
- CRUD de puntos de acceso.
- Asignación de residentes a viviendas.
- Validación de asignaciones duplicadas.
- Autenticación mediante JWT.
- Obtención y renovación de tokens.
- Control de permisos por terreno y vivienda.
- Protección de registros con relaciones existentes.
- Administración de datos mediante Django Admin.
- Pruebas automatizadas del avance anterior y pruebas manuales mediante Apidog.
- Credenciales RFID y autorizaciones por usuario y punto de acceso.
- Registro de intentos de acceso mediante JWT.
- Historial con permisos, filtros, orden descendente y paginación global.
- Semillas reproducibles para las cuatro tablas maestras y escenarios de acceso.

## Instalación del proyecto

### 1. Clonar el repositorio

```bash
git clone https://github.com/olivaresmarcos02-wq/Smart_Connect.git
cd Smart_Connect
```

### 2. Crear el entorno virtual

```bash
python -m venv venv
```

### 3. Activar el entorno virtual

Windows mediante Git Bash:

```bash
source venv/Scripts/activate
```

Linux o macOS:

```bash
source venv/bin/activate
```

### 4. Instalar las dependencias principales

```bash
python -m pip install Django==6.1 djangorestframework==3.18.3 djangorestframework-simplejwt==5.5.1
```

El archivo requirements.txt contiene las dependencias registradas durante el desarrollo. El comando anterior instala las dependencias principales necesarias para ejecutar SmartConnect.

### 5. Aplicar las migraciones

```bash
python manage.py migrate
```

Este comando crea las tablas correspondientes en la base de datos SQLite.

### 6. Crear un administrador

```bash
python manage.py createsuperuser
```

Ingresar el nombre de usuario, correo electrónico y contraseña solicitados.

### 7. Verificar el proyecto

```bash
python manage.py check
```

### 8. Cargar datos de prueba

```bash
python manage.py seed
python manage.py seed_accesos
```

Ejecutar en ese orden. El primer comando genera 100 registros ficticios por cada tabla maestra (Usuario, Terreno, Vivienda y PuntoAcceso); el segundo crea cuentas y relaciones para los escenarios de acceso. Ambos pueden repetirse sin duplicar los registros de prueba. Se conservan los datos existentes.

### 9. Iniciar el servidor

```bash
python manage.py runserver
```

## Acceso al sistema

| Servicio | Dirección |
| --- | --- |
| Django Admin | http://127.0.0.1:8000/admin/ |
| API REST | http://127.0.0.1:8000/api/ |
| Login JWT | http://127.0.0.1:8000/api/token/ |
| Renovación JWT | http://127.0.0.1:8000/api/token/refresh/ |

## Estructura del proyecto

```text
Smart_Connect/
├── config/
│   ├── settings.py
│   ├── urls.py
│   ├── asgi.py
│   └── wsgi.py
├── inventory/
│   ├── migrations/
│   ├── management/
│   │   ├── __init__.py
│   │   └── commands/
│   │       ├── __init__.py
│   │       ├── seed.py
│   │       └── seed_accesos.py
│   ├── admin.py
│   ├── apps.py
│   ├── models.py
│   ├── serializers.py
│   ├── views.py
│   └── tests.py
├── manage.py
├── requirements.txt
├── .gitignore
└── README.md
```

## Modelo de datos

| Entidad | Descripción |
| --- | --- |
| Usuario | Almacena los datos personales y su vínculo con una cuenta de Django. |
| Terreno | Representa una propiedad y sus administradores. |
| Vivienda | Representa una vivienda perteneciente a un terreno. |
| PuntoAcceso | Representa una entrada asociada a un terreno y sus horarios. |
| Residente | Relaciona un usuario con una vivienda y su tipo de participación. |
| Equipment | Modelo de equipos conservado del avance anterior. |
| Credencial | Vincula un código RFID único con un usuario y un terreno. |
| AutorizacionAcceso | Vincula un usuario con un punto de acceso y su estado de autorización. |
| RegistroAcceso | Guarda usuario, acceso, credencial opcional, fecha, medio, resultado y motivo. |

Un terreno puede tener varios administradores y un usuario puede administrar varios terrenos (N:M). La autorización es independiente de la credencial y no requiere una vivienda. El diagrama ER actualizado debe acompañar la entrega.


## Endpoints de la API REST

| Recurso | Endpoint |
| --- | --- |
| Usuarios | /api/usuarios/ |
| Terrenos | /api/terrenos/ |
| Viviendas | /api/viviendas/ |
| Puntos de acceso | /api/puntos-acceso/ |
| Residentes | /api/residentes/ |
| Equipos | /api/equipos/ |
| Intentos de acceso e historial | /api/intentos-acceso/ |
| Login JWT | /api/token/ |
| Renovación JWT | /api/token/refresh/ |

### Métodos HTTP

| Método | Descripción |
| --- | --- |
| GET | Listar registros o consultar un registro específico. |
| POST | Crear un registro. |
| PUT | Actualizar completamente un registro. |
| PATCH | Actualizar parcialmente un registro. |
| DELETE | Eliminar un registro. |

Los cuatro CRUD maestros permiten utilizar estos métodos según los permisos del usuario autenticado.

El recurso Residentes permite listar, consultar y crear asignaciones mediante la API.

El recurso Intentos de acceso permite POST para registrar intentos y GET para consultar el historial o un registro específico. No admite PUT, PATCH ni DELETE. Credenciales y autorizaciones se gestionan mediante Django Admin y las semillas; no se documentan rutas CRUD independientes para ellas.

Para consultar un registro específico se debe agregar su identificador al endpoint.

Ejemplo:

```http
GET /api/viviendas/3/
```

## Autenticación JWT

El sistema utiliza JSON Web Token (JWT) para identificar a los usuarios que realizan peticiones a la API.

### Obtener token

Realizar una petición POST desde Apidog:

```http
POST http://127.0.0.1:8000/api/token/
```

Body en formato JSON:

```json
{
    "username": "usuario_prueba",
    "password": "tu_contraseña"
}
```

La respuesta contiene dos tokens:

```json
{
    "refresh": "token_de_renovacion",
    "access": "token_de_acceso"
}
```

### Utilizar el token

En Apidog, seleccionar:

Auth → Bearer Token

Ingresar el contenido del token access.

También se puede utilizar el encabezado:

```http
Authorization: Bearer TOKEN_ACCESS
```

### Renovar el token

```http
POST http://127.0.0.1:8000/api/token/refresh/
```

Body:

```json
{
    "refresh": "TOKEN_REFRESH"
}
```

La configuración actual establece una duración de una hora para el token de acceso y un día para el token de renovación.

## Roles y permisos

El sistema controla las operaciones según la cuenta autenticada y sus relaciones con los terrenos y viviendas.

### Administrador general

- Crear, consultar, modificar y eliminar registros maestros.
- Consultar todos los terrenos y viviendas.
- Asignar residentes.
- Conceder el tipo de participación Propietario administrador.
- El superusuario (`is_superuser`) puede consultar el historial global.

### Administrador de terreno

- Consultar los intentos de los terrenos asignados y sus propios intentos.
- No puede consultar intentos ajenos a su alcance.

### Residente y trabajador

- Registrar intentos y consultar su propio historial.
- El trabajador puede recibir autorización sin vivienda asociada.
- El rol general de Usuario no concede por sí solo permisos de acceso; se utilizan las relaciones y autorizaciones existentes.

### Propietario administrador

- Consultar los terrenos y viviendas que tiene autorizados.
- Consultar residentes de las viviendas que administra.
- Asignar residentes dentro de su alcance.
- No puede administrar viviendas ajenas.
- No puede conceder el tipo de participación Propietario administrador.

### Arrendatario

- Consultar las viviendas donde se encuentra registrado.
- Consultar los terrenos y puntos de acceso asociados.
- Consultar su información personal.
- No puede asignar residentes.
- No puede modificar los registros maestros.

### Matriz de permisos

| Funcionalidad | Administrador general | Propietario administrador | Arrendatario |
| --- | --- | --- | --- |
| CRUD de maestros | Sí | No | No |
| Consultar terrenos | Todos | Autorizados | Asociados |
| Consultar viviendas | Todas | Autorizadas | Asociadas |
| Asignar residentes | Sí | Dentro de su alcance | No |
| Conceder rol administrativo | Sí | No | No |

## Ejemplos de peticiones en Apidog

### Crear usuario

```http
POST /api/usuarios/
```

```json
{
    "rut": "12345678-5",
    "nombre": "Pedro",
    "apellido": "Gonzalez",
    "telefono": "+56912345678",
    "correo": "pedro@example.com",
    "estado": true,
    "rol": "RESIDENTE"
}
```

### Crear terreno

```http
POST /api/terrenos/
```

```json
{
    "nombre": "Condominio Norte",
    "direccion": "Avenida Norte 100",
    "estado": true
}
```

### Crear vivienda

```http
POST /api/viviendas/
```

```json
{
    "terreno": 1,
    "numero": 101,
    "estado": true
}
```

### Crear punto de acceso

```http
POST /api/puntos-acceso/
```

```json
{
    "terreno": 1,
    "nombre": "Entrada principal",
    "hora_desde": "08:00",
    "hora_hasta": "22:00",
    "estado": true
}
```

Los identificadores utilizados en los ejemplos deben reemplazarse por los correspondientes a cada base de datos.

## Operación del negocio

La operación de asignación de una persona a una vivienda mediante el modelo Residente se conserva del avance anterior. En este avance se incorpora además el registro de intentos de acceso.

Los tipos de participación disponibles son:

- PROPIETARIO_ADMIN
- PROPIETARIO
- ARRENDATARIO

### Asignar residente

```http
POST /api/residentes/
```

```json
{
    "usuario": 6,
    "vivienda": 3,
    "rol_residente": "ARRENDATARIO"
}
```

### Reglas del negocio

- La persona debe existir y encontrarse activa.
- La vivienda debe existir y encontrarse activa.
- El terreno debe encontrarse activo.
- El solicitante debe tener autorización sobre la vivienda.
- No se permite asignar dos veces a la misma persona a una misma vivienda.
- Un arrendatario no puede realizar asignaciones si no tiene funciones administrativas.
- Los propietarios administradores no pueden asignar residentes fuera de su alcance.
- Las asignaciones de residentes rechazadas no deben generar registros en la base de datos. Los intentos de acceso válidos pero denegados sí se registran.
- No se permite eliminar registros cuando existen relaciones protegidas.

## Registro de intentos de acceso

```http
POST /api/intentos-acceso/
```

Enviar el Bearer Token de una cuenta vinculada a una persona activa y el siguiente Body JSON:

```json
{
    "acceso": 1
}
```

El servidor identifica a la persona mediante `request.user`, comprueba el estado del punto de acceso y del terreno y verifica si existe una autorización activa para esa persona y acceso. Genera la fecha, el resultado y el motivo sin confiar en valores enviados por el cliente. Tanto los intentos permitidos como los denegados se guardan y devuelven HTTP 201. Un acceso inexistente devuelve 404; una solicitud inválida, 400; y una solicitud sin token, 401. Una cuenta sin persona activa vinculada no puede registrar intentos (403).

La apertura es simulada: un resultado permitido no demuestra la apertura de un dispositivo físico. En las pruebas JWT la credencial puede ser nula y el medio es API.

## Historial, filtros y paginación

```http
GET /api/intentos-acceso/
GET /api/intentos-acceso/?resultado=denegado
GET /api/intentos-acceso/?persona=103
GET /api/intentos-acceso/?acceso=1
GET /api/intentos-acceso/?desde=2026-12-01&hasta=2026-12-03
GET /api/intentos-acceso/?persona=103&resultado=permitido
GET /api/intentos-acceso/?page=2
```

Los identificadores son ejemplos y deben adaptarse a la base de datos. Los filtros se aplican después de limitar los registros según los permisos. El residente y el trabajador consultan sus propios intentos; el administrador de terreno consulta los de sus terrenos y los propios; el superusuario consulta todos. Ser propietario administrador de una vivienda no concede acceso al historial completo del terreno.

El historial se ordena por `-fecha_hora` y `-id`. La paginación global muestra hasta 10 registros por página en los listados de la API. La respuesta incluye `count`, `next`, `previous` y `results`. Para acceder a la segunda página deben existir al menos 11 registros visibles tras aplicar los filtros.

## Preparación de datos de prueba

```bash
python manage.py seed
python manage.py seed_accesos
```

| Tabla maestra | Registros generados |
| --- | ---: |
| Usuario | 100 |
| Terreno | 100 |
| Vivienda | 100 |
| PuntoAcceso | 100 |

El segundo comando crea los siguientes escenarios locales:

| Cuenta de prueba | Contraseña local | Escenario |
| --- | --- | --- |
| residente_demo | SmartDemo2026! | Residente propietario autorizado |
| sin_permiso_demo | SmartDemo2026! | Residente arrendatario sin autorización |
| trabajador_demo | SmartDemo2026! | Trabajador autorizado sin vivienda |
| administrador_demo | SmartDemo2026! | Administrador del terreno asignado |

La contraseña es ficticia y exclusivamente para desarrollo local. El superusuario se crea por separado con `createsuperuser`. El comando `seed_accesos` informa el ID del terreno y del acceso de prueba; utilizar esos identificadores en Apidog. En la instalación utilizada para las pruebas ambos fueron 1. Las semillas de acceso no generan intentos automáticamente.

## Pruebas automatizadas

Para ejecutar las pruebas del proyecto:

```bash
python manage.py test inventory
```

Las pruebas se encuentran en:

```text
inventory/tests.py
```

| Prueba | Descripción |
| --- | --- |
| test_crud | Comprueba las operaciones de los cuatro CRUD maestros y la eliminación protegida. |
| test_asignacion | Comprueba las asignaciones válidas, duplicados y permisos. |
| test_jwt | Comprueba la autenticación, acceso protegido y renovación de tokens. |

Durante el avance anterior se reportó la aprobación de las tres pruebas automatizadas. Este resultado histórico no acredita una nueva ejecución después de incorporar el control de accesos.

Resultado obtenido:

```text
Found 3 test(s).
System check identified no issues (0 silenced).

Ran 3 tests

OK
```

## Pruebas manuales en Apidog

Se realizaron pruebas manuales para comprobar el funcionamiento de los siguientes criterios:

### Criterio 1: Cuatro CRUD maestros integrados

- Crear registros.
- Listar registros.
- Consultar registros específicos.
- Actualizar registros.
- Eliminar registros.
- Comprobar la persistencia de los datos.
- Comprobar la protección de registros relacionados.

### Criterio 2: Operación del negocio

- Asignación correcta de un residente.
- Consulta de la asignación.
- Rechazo de asignaciones duplicadas.
- Rechazo de asignaciones fuera del alcance autorizado.
- Rechazo de asignaciones realizadas por un arrendatario sin funciones administrativas.
- Comprobación de que las operaciones rechazadas no modifican la base de datos.

### Criterio 3: Token JWT y permisos

- Obtención del token.
- Utilización del token.
- Renovación del token.
- Rechazo de peticiones sin autenticación.
- Rechazo de operaciones sin autorización.
- Filtrado de viviendas según los permisos del usuario.

### Criterio 4: Semillas, intentos e historial (Clase 4)

| Comprobación | Resultado observado o confirmado |
| --- | --- |
| Segunda ejecución de seed | 0 nuevos y 100 reutilizados por cada tabla maestra |
| Repetición de seed_accesos | Cantidades estables: 4 usuarios demo, 4 residentes totales, 2 credenciales, 3 autorizaciones y 12 intentos |
| Residente autorizado | 201, permitido |
| Residente sin autorización | 201, denegado |
| Trabajador autorizado sin vivienda | 201, permitido |
| Sin token e historial propio | Rechazo 401 y consulta limitada al usuario |
| Historial del administrador de terreno | Consulta de los intentos del terreno asignado |
| Filtros por resultado, persona, acceso y fechas | Resultados esperados; combinación básica comprobada |
| Orden del historial | Más reciente primero |
| Paginación | Segunda página con un registro en la prueba de 11 intentos visibles |
| Restricción por terreno | 200 con count 0 al consultar el acceso 2 desde el administrador del terreno 1 |

Para reproducir las pruebas, obtener un token con cada cuenta local, enviar el POST de intento de acceso y consultar el historial con GET. Para demostrar dos páginas, generar al menos 11 intentos visibles para el administrador. Los registros de prueba creados directamente para paginación no sustituyen las pruebas de autorización por API. Guardar la colección de Apidog sin tokens ni credenciales reales.

## Códigos de respuesta HTTP

| Código | Descripción |
| --- | --- |
| 200 OK | Consulta, modificación o autenticación exitosa. |
| 201 Created | Registro creado correctamente, incluido un intento denegado registrado. |
| 204 No Content | Registro eliminado correctamente. |
| 400 Bad Request | Datos incorrectos o incumplimiento de una regla del negocio. |
| 401 Unauthorized | Autenticación inexistente o token inválido. |
| 403 Forbidden | Usuario autenticado sin autorización. |
| 404 Not Found | Registro, recurso o página inexistente. |
| 405 Method Not Allowed | Método HTTP no permitido. |

## Base de datos

SmartConnect utiliza SQLite como base de datos local.

Django Admin y Apidog trabajan sobre la misma base de datos, permitiendo comprobar la persistencia de los registros.

La base de datos se genera mediante las migraciones de Django.

El archivo db.sqlite3 no se incluye en la versión actual del repositorio.

## Archivos excluidos del repositorio

El archivo .gitignore permite excluir archivos generados automáticamente, entornos virtuales y archivos locales.

```gitignore
__pycache__/
*.pyc
*.pyo
venv/
.venv/
db.sqlite3
.env
```

Las migraciones de Django se mantienen en el repositorio para permitir la instalación del proyecto en otros equipos.

## Alcance del avance actual (Clase 4)

Se mantienen los cuatro CRUD maestros, la asignación de residentes, la autenticación JWT y las restricciones del avance anterior. Se incorporan semillas reproducibles, credenciales RFID como datos, autorizaciones activas por punto de acceso, registro persistente de intentos permitidos y denegados e historial con filtros, paginación y permisos.

No se implementa la apertura física de una barrera ni la lectura RFID real mediante este endpoint. Los horarios se almacenan, pero no intervienen en la decisión de acceso de la operación JWT actual.

## Consideraciones de seguridad

El proyecto está configurado para desarrollo y demostración académica en un entorno local.

Antes de realizar un despliegue en producción se debe:

- Configurar y renovar la clave secreta mediante variables de entorno.
- Desactivar el modo DEBUG.
- Configurar los hosts permitidos.
- Implementar HTTPS.
- Revisar los permisos de todas las rutas.
- Evitar publicar contraseñas y tokens JWT.

El recurso Equipment conserva la autenticación del avance anterior, pero no aplica las restricciones por terreno y vivienda de los CRUD maestros.

## Repositorio

https://github.com/olivaresmarcos02-wq/Smart_Connect


