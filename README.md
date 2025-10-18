# JWT Books Client - GUI Tkinter

Cliente GUI para microservicio Flask con JWT, Redis y MariaDB para gestión de libros.

## Características

- **Autenticación JWT**: Login, registro, refresh y logout
- **Gestión de Libros**: CRUD completo con consultas por ISBN, formato y autor
- **Logs en Vivo**: Monitoreo de requests/responses con decodificación JWT
- **Semáforo de Salud**: Monitoreo automático del estado del backend
- **LocalStorage**: Configuración persistente en `~/.jwt_books_gui_config.json`
- **Utilidades**: Copiar cURL, guardar logs, decodificar JWT

## Prerrequisitos

### Backend (Microservicio Flask)

- Flask corriendo en `http://127.0.0.1:5000`
- Redis en puerto 6379
- MariaDB con tablas: Users, Libro, etc.
- Endpoints configurados:
  - `/auth/login`
  - `/auth/register`
  - `/auth/refresh`
  - `/auth/logout`
  - `/api/books` (GET, POST, PUT, DELETE)
  - `/api/books/ISBN?isbn=...`
  - `/api/books/format/?format=...`
  - `/api/books/autor/?name=...`
  - `/health`

### Cliente (GUI)

- Python 3.7+
- Dependencias en `requirements.txt`

## Instalación

### 1. Instalar dependencias

```bash
# En Windows (CMD/PowerShell)
py -3 -m ensurepip --upgrade
py -3 -m pip install --upgrade pip
py -3 -m pip install -r requirements.txt
```

### 2. Ejecutar la aplicación

```bash
py -3 gui_jwt_client.py
```

## Uso

### 1. Configuración

- **Base URL**: Por defecto `http://127.0.0.1:5000`
- **Semáforo**: Verde (saludable), Naranja (problemas), Rojo (inaccesible)

### 2. Autenticación

1. **Register**: Crear nuevo usuario
2. **Login**: Iniciar sesión (guarda tokens automáticamente)
3. **Refresh**: Renovar access token
4. **Logout**: Cerrar sesión

### 3. Gestión de Libros

#### Consultas

- **GET /api/books**: Obtener todos los libros
- **GET /api/books/ISBN**: Buscar libro específico por ISBN
- **GET /api/books/format/**: Filtrar por formato (Físico, Digital, Audiolibro)
- **GET /api/books/autor/**: Buscar por nombre de autor

#### CRUD

- **CREATE**: Crear nuevo libro (requiere ISBN, Título, Autor, Formato)
- **UPDATE**: Actualizar libro existente (requiere ISBN)
- **DELETE**: Eliminar libro (requiere ISBN)

### 4. Logs y Utilidades

- **Logs en Vivo**: Muestra todos los requests/responses
- **Decodificar JWT**: Ver información del token actual
- **Copiar cURL**: Generar comando cURL del último request
- **Guardar Log**: Exportar logs a archivo
- **Limpiar Logs**: Borrar área de logs

## Estructura de Archivos

```
tarea4_tk_gui/
├── gui_jwt_client.py      # Aplicación principal
├── requirements.txt       # Dependencias Python
└── README.md             # Este archivo
```

## Configuración Persistente

La aplicación guarda automáticamente:

- URL base del backend
- Access token y refresh token
- Timestamp de última actualización

Archivo: `~/.jwt_books_gui_config.json`

## Flujo de Prueba Recomendado

1. **Verificar Backend**: El semáforo debe estar verde (GET /health)
2. **Registrar Usuario**: Usar Register con credenciales (POST /auth/register)
3. **Login**: Iniciar sesión con las credenciales (POST /auth/login)
4. **Verificar JWT**: Usar "Decodificar JWT" para ver información del token
5. **Consultar Libros**: Hacer GET /api/books para poblar la tabla
6. **Crear Libro**: Usar CREATE con datos de prueba (POST /api/books/create)
7. **Actualizar**: Modificar libro existente (PUT /api/books/update)
8. **Eliminar**: Borrar libro de prueba (DELETE /api/books/delete)
9. **Refresh Token**: Probar renovación de token (POST /auth/refresh)
10. **Logout**: Cerrar sesión (POST /auth/logout)

## Solución de Problemas

### Error 401 (Unauthorized)

- Verificar que el backend esté corriendo
- Comprobar que Redis esté activo
- Revisar configuración de allowlist/denylist en Redis

### Error de Conexión

- Verificar que el backend esté en `127.0.0.1:5000`
- Comprobar que Redis esté en puerto 6379
- Revisar firewall/antivirus

### Error de Parsing XML

- Verificar estructura de respuesta del backend
- Comprobar nombres de campos en el XML
- Revisar logs para ver respuesta exacta

### Token Expirado

- Usar botón "Refresh" para renovar
- Si falla, hacer logout y login nuevamente

## Dependencias

- `requests`: Cliente HTTP
- `PyJWT`: Manejo de tokens JWT
- `python-dotenv`: Carga de variables de entorno (opcional)

## Notas Técnicas

- La GUI usa threading para monitoreo de salud
- Los tokens se almacenan localmente en formato JSON
- El parsing XML es flexible y maneja diferentes estructuras
- Los logs incluyen timestamps y colores por nivel
- La aplicación es compatible con Windows, Linux y macOS
