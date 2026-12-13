# Kaizen — Informe final de la primera entrega funcional

> **Documento histórico (v0.1.0).** Describe la primera entrega. El estado vigente, las correcciones de auditoría y los porcentajes de cumplimiento están en [`docs/auditoria/informe_auditoria.md`](auditoria/informe_auditoria.md) y [`docs/auditoria/matriz_trazabilidad.md`](auditoria/matriz_trazabilidad.md).

**Proyecto:** Kaizen · Gestor académico de finanzas personales
**Contexto:** Seminario de Grado · Universidad ECCI
**Versión entregada:** 0.1.0
**Fecha:** 9 de diciembre de 2026
**Ubicación:** `E:\Kaizen`

---

## 1. Diagnóstico inicial

El directorio `E:\Kaizen` contenía un prototipo académico en **PHP** (`php/`) y **CSS** (`css/`), sin aplicación Python, sin pruebas, sin migraciones y sin configuración de entorno. El prototipo legado incluía credenciales de MySQL escritas directamente en el código (`root`, contraseña vacía, base `finanzas`), lo que impedía considerarlo una base segura o mantenible.

El entorno de desarrollo tenía Python 3.13.14, pero **no tenía MySQL instalado ni un servicio activo**, y tampoco disponía de Docker. Por eso la aplicación se construyó exigiendo MySQL en tiempo de ejecución, mientras que la verificación automatizada se hizo con SQLite temporal únicamente en modo `testing`.

### Problemas detectados y su tratamiento

| Problema | Tratamiento |
|---|---|
| No existía aplicación Python | Se creó una aplicación NiceGUI modular en `app/` |
| Credenciales hardcodeadas en el prototipo PHP | Se conservó el prototipo sin reutilizarlo y se documentó que no debe desplegarse |
| Sin base de datos versionada | Se añadió Alembic con la migración `0001_initial` |
| Sin pruebas | Se añadieron 67 pruebas Pytest |
| MySQL no disponible | Se declaró la limitación; SQLite solo se permite en `testing` |
| Riesgo de secretos en logs o repositorio | `.env`, `.gitignore`, filtro de logging y Argon2id |
| Sin control de acceso multiusuario | Todas las consultas se filtran por `user_id` y se probó el aislamiento |

---

## 2. Arquitectura

La aplicación sigue una arquitectura por capas. La interfaz se construye **íntegramente desde Python con NiceGUI**; no hay frontend separado en React, Vue, Angular ni HTML de aplicación.

```text
NiceGUI (app/ui)
      ↓
Servicios de negocio (app/services)
      ↓
Repositorios (app/repositories)
      ↓
SQLAlchemy 2.x (app/database)
      ↓
MySQL 8.x
```

### Capas

- **UI (`app/ui`):** páginas, layout privado, tema, componentes y guard de autenticación. No ejecuta SQL ni manipula entidades ORM.
- **Servicios (`app/services`):** reglas de negocio, validaciones, transacciones y DTO inmutables.
- **Repositorios (`app/repositories`):** consultas acotadas al usuario autenticado.
- **Base de datos (`app/database`):** engine, fábrica de sesiones, unidad de trabajo y modelos ORM.
- **Núcleo (`app/core`):** seguridad Argon2id, manejo de sesión y excepciones de dominio.
- **Utilidades (`app/utils`):** formato COP, periodos, fechas, logging y validaciones auxiliares.

### Flujo de autenticación

1. El registro valida nombre, correo y contraseña con Pydantic.
2. La contraseña se hashea con **Argon2id** (`time_cost=3`, 64 MiB, paralelismo 4).
3. El usuario se guarda y se crean sus 10 categorías iniciales.
4. El login verifica el hash y escribe únicamente `kaizen_user_id` en `app.storage.user`.
5. NiceGUI firma y cifra ese almacenamiento con `KAIZEN_SECRET_KEY`.
6. Cada página privada vuelve a resolver el usuario en la base de datos y exige que esté activo.
7. El logout limpia la sesión y redirige a `/login`.

### Decisiones técnicas relevantes

- **MySQL obligatorio:** la configuración rechaza SQLite en `development` y `production`.
- **Dinero con `Decimal`:** `NUMERIC(14,2)`, nunca `FLOAT`.
- **Tipo derivado:** la transacción no duplica `income`/`expense`; se obtiene de `categories.kind`.
- **Aislamiento:** un recurso de otro usuario responde como inexistente (`NotFoundError`).
- **Fechas:** `occurred_on` es `DATE`; `created_at`/`updated_at` son `DATETIME` UTC sin zona para compatibilidad con MySQL.
- **Placeholders honestos:** metas, recordatorios y reportes explican su estado real; no simulan funcionamiento.

---

## 3. Estructura del proyecto

```text
E:\Kaizen
├── app/
│   ├── main.py
│   ├── config.py
│   ├── core/
│   │   ├── auth.py
│   │   ├── exceptions.py
│   │   └── security.py
│   ├── database/
│   │   ├── base.py
│   │   ├── connection.py
│   │   └── models/
│   │       ├── user.py
│   │       ├── category.py
│   │       ├── transaction.py
│   │       ├── savings_goal.py
│   │       ├── reminder.py
│   │       └── enums.py
│   ├── schemas/
│   │   └── user.py
│   ├── repositories/
│   │   ├── user_repository.py
│   │   ├── category_repository.py
│   │   └── transaction_repository.py
│   ├── services/
│   │   ├── auth_service.py
│   │   ├── category_service.py
│   │   ├── transaction_service.py
│   │   ├── dashboard_service.py
│   │   ├── defaults.py
│   │   └── dto.py
│   ├── ui/
│   │   ├── theme.py
│   │   ├── layout.py
│   │   ├── auth_layout.py
│   │   ├── page.py
│   │   ├── components/
│   │   └── pages/
│   │       ├── login.py
│   │       ├── register.py
│   │       ├── logout.py
│   │       ├── dashboard.py
│   │       ├── categories.py
│   │       ├── transactions.py
│   │       ├── profile.py
│   │       ├── savings_goals.py
│   │       ├── reminders.py
│   │       └── reports.py
│   ├── utils/
│   │   ├── formatting.py
│   │   ├── periods.py
│   │   ├── time.py
│   │   ├── validation.py
│   │   └── logging.py
│   └── ui/static/favicon.svg
├── migrations/
│   ├── env.py
│   ├── script.py.mako
│   └── versions/0001_initial.py
├── tests/
│   ├── conftest.py
│   ├── test_auth_service.py
│   ├── test_categories_transactions.py
│   ├── test_config.py
│   ├── test_formatting.py
│   ├── test_isolation.py
│   ├── test_models_constraints.py
│   ├── test_schemas.py
│   ├── test_security.py
│   └── test_ui_routes.py
├── docs/
│   ├── arquitectura.md
│   ├── decisiones.md
│   ├── estado.md
│   ├── modelo-datos.md
│   ├── pruebas.md
│   ├── informe-final.md
│   └── capturas/
├── php/                         # Prototipo legado, no forma parte de la app
├── css/                         # Prototipo legado, no forma parte de la app
├── .env.example
├── .gitignore
├── alembic.ini
├── pyproject.toml
├── requirements.txt
├── requirements-dev.txt
└── README.md
```

---

## 4. Dependencias

### Ejecución (`requirements.txt`)

| Paquete | Versión |
|---|---|
| nicegui | 4.1.0 |
| SQLAlchemy | 2.1.10 |
| PyMySQL | 1.2.4 |
| cryptography | 51.0.1 |
| alembic | 1.20.1 |
| pydantic | 2.14.4 |
| pydantic-settings | 2.16.4 |
| email-validator | 2.4.0 |
| argon2-cffi | 25.1.0 |
| plotly | 7.2.0 |
| openpyxl | 3.1.5 |
| reportlab | 5.1.3 |

### Desarrollo (`requirements-dev.txt`)

Incluye las dependencias de ejecución más `pytest`, `pytest-asyncio` y las herramientas usadas para validar la entrega.

> OpenPyXL y ReportLab están instalados y declarados, pero la exportación real todavía no está implementada. No se generan archivos vacíos ni se simula esa función.

---

## 5. Configuración de MySQL

### 5.1 Instalar y arrancar

```powershell
winget install --id Oracle.MySQL -e

Get-Service | Where-Object { $_.Name -like '*mysql*' }
Start-Service -Name 'MySQL84'
Test-NetConnection 127.0.0.1 -Port 3306
```

`Test-NetConnection` debe devolver `TcpTestSucceeded : True`.

### 5.2 Crear base y usuario

```powershell
mysql -u root -p
```

Si `mysql` no está en el PATH:

```powershell
& 'C:\Program Files\MySQL\MySQL Server 8.4\bin\mysql.exe' -u root -p
```

```sql
CREATE DATABASE kaizen
  CHARACTER SET utf8mb4
  COLLATE utf8mb4_unicode_ci;

CREATE USER 'kaizen_app'@'127.0.0.1' IDENTIFIED BY 'UNA_CLAVE_FUERTE_Y_UNICA';

GRANT SELECT, INSERT, UPDATE, DELETE, CREATE, ALTER, INDEX, REFERENCES, DROP
  ON kaizen.* TO 'kaizen_app'@'127.0.0.1';

FLUSH PRIVILEGES;
```

`DROP` solo es necesario para `alembic downgrade`; en producción puede omitirse.

### 5.3 Variables de entorno

```powershell
cd E:\Kaizen
Copy-Item .env.example .env
.\.venv\Scripts\python.exe -c "import secrets; print(secrets.token_urlsafe(48))"
```

Edita `.env`:

```dotenv
KAIZEN_ENVIRONMENT=development
KAIZEN_DEBUG=false
KAIZEN_LOG_LEVEL=INFO
KAIZEN_SHOW_BROWSER=true
KAIZEN_SECRET_KEY=<clave-generada>
KAIZEN_DATABASE_URL=mysql+pymysql://kaizen_app:TU_CLAVE@127.0.0.1:3306/kaizen?charset=utf8mb4
KAIZEN_HOST=127.0.0.1
KAIZEN_PORT=8080
KAIZEN_SESSION_HTTPS_ONLY=false
KAIZEN_CURRENCY=COP
KAIZEN_TIMEZONE=America/Bogota
```

Si la contraseña tiene caracteres especiales:

```powershell
.\.venv\Scripts\python.exe -c "from urllib.parse import quote_plus; print(quote_plus('mi clave'))"
```

**La aplicación rechaza SQLite fuera de `KAIZEN_ENVIRONMENT=testing`.** SQLite se usa solo en pruebas automatizadas y en la prueba de humo, nunca como persistencia de la aplicación.

---

## 6. Modelo de datos

Persistencia definitiva: MySQL 8.x, `utf8mb4`, `utf8mb4_unicode_ci`. Migración: `migrations/versions/0001_initial.py`.

```text
users (1) ────< categories (N)
  │                  │
  │                  └────< transactions (N)
  │
  ├────< transactions (N)
  ├────< savings_goals (N)
  └────< reminders (N)
```

### `users`

| Columna | Tipo | Restricción |
|---|---|---|
| `id` | INT | PK, autoincremental |
| `full_name` | VARCHAR(120) | NOT NULL |
| `email` | VARCHAR(255) | NOT NULL, único |
| `password_hash` | VARCHAR(255) | NOT NULL, Argon2id |
| `is_active` | BOOLEAN | NOT NULL, default true |
| `created_at` | DATETIME | NOT NULL, UTC |

### `categories`

| Columna | Tipo | Restricción |
|---|---|---|
| `id` | INT | PK |
| `user_id` | INT | FK `users.id`, CASCADE |
| `name` | VARCHAR(80) | NOT NULL |
| `kind` | VARCHAR(16) | `income` / `expense` |
| `description` | VARCHAR(255) | NULL |
| `created_at` | DATETIME | NOT NULL |

- `UNIQUE (user_id, name, kind)`.
- Índice `(user_id, kind)`.
- Al registrarse se crean 10 categorías iniciales editables: Salario, Otros ingresos, Alimentación, Vivienda, Transporte, Servicios, Salud, Educación, Ocio y Otros gastos. No incluyen montos ni movimientos ficticios.

### `transactions`

| Columna | Tipo | Restricción |
|---|---|---|
| `id` | INT | PK |
| `user_id` | INT | FK `users.id`, CASCADE |
| `category_id` | INT | FK `categories.id`, RESTRICT |
| `amount` | NUMERIC(14,2) | `CHECK amount > 0` |
| `occurred_on` | DATE | NOT NULL |
| `description` | VARCHAR(255) | NOT NULL |
| `created_at` | DATETIME | NOT NULL |
| `updated_at` | DATETIME | NOT NULL |

- Índices `(user_id, occurred_on)` y `(category_id)`.
- El tipo se deriva de `categories.kind`; no se duplica en la tabla.
- Una categoría con movimientos no puede eliminarse (`RESTRICT` + `ConflictError`).

### `savings_goals` (modelo listo, UI pendiente)

`id`, `user_id`, `name`, `description`, `target_amount > 0`, `accumulated_amount >= 0`, `start_date`, `deadline`, `status` (`active`/`completed`/`cancelled`), `created_at`.

### `reminders` (modelo listo, UI pendiente)

`id`, `user_id`, `title`, `description`, `amount` (NULL o `> 0`), `due_date`, `status` (`pending`/`completed`/`dismissed`), `created_at`.

---

## 7. Funcionalidad implementada y verificada

### Implementado

- Registro con validación de nombre, correo y contraseña.
- Login, logout y sesión firmada.
- Protección de rutas privadas con resolución del usuario en base de datos.
- Dashboard por periodo: mes actual, mes anterior, últimos 30 días y año actual.
- Tarjetas de ingresos, gastos, balance y número de movimientos.
- Dona Plotly de gastos por categoría.
- CRUD de categorías con control de duplicados y bloqueo si tienen movimientos.
- CRUD de transacciones con fecha, descripción, monto y categoría.
- Filtros por fecha, tipo, categoría y texto, con totales filtrados.
- Perfil: nombre, correo y cambio de contraseña.
- Diseño responsive con drawer móvil.
- Migración inicial de Alembic.
- Documentación técnica y capturas reales.

### Verificación funcional en navegador

Se ejecutó una prueba de humo completa con una base SQLite temporal en modo `testing`:

1. Registro de la cuenta `ana.smoke@example.com`.
2. Login y llegada al dashboard.
3. Confirmación de las 10 categorías iniciales.
4. Gasto de `$ 45.000` en Alimentación.
5. Ingreso de `$ 1.500.000` en Salario.
6. Dashboard con ingresos `$ 1.500.000`, gastos `$ 45.000`, balance `$ 1.455.000` y 2 movimientos.
7. Dona Plotly con la categoría Alimentación.
8. Periodo "Mes anterior" con totales en cero y estado vacío.
9. Actualización de perfil y cambio de contraseña.
10. Nuevo login con la contraseña cambiada.
11. Logout y redirección de ruta privada sin sesión.
12. Layout móvil a 390 × 844 con drawer funcional.

Capturas disponibles en `docs/capturas/` (`login.png`, `dashboard.png`, `categorias.png`, `transacciones.png`, `movil-dashboard.png`).

### No implementado (declarado, no simulado)

- CRUD de metas de ahorro y aportes.
- CRUD de recordatorios y avisos.
- Exportación real a Excel y PDF.
- Reportes históricos y comparación entre periodos.
- Recuperación de contraseña y verificación de correo.
- Limitación de intentos de login y segundo factor.
- Datos de demostración precargados.
- API pública.
- Despliegue con HTTPS.

---

## 8. Resultados de pruebas

```text
$ .\.venv\Scripts\python.exe -m pytest -q
...................................................................      [100%]
67 passed in 4.65s
```

```text
$ .\.venv\Scripts\python.exe -m alembic check
No new upgrade operations detected.
```

### Distribución

| Archivo | Casos | Cobertura |
|---|---:|---|
| `test_auth_service.py` | 7 | Registro, login, cuenta inactiva, perfil, contraseña, sesión |
| `test_categories_transactions.py` | 5 | CRUD, duplicados, totales, filtros, dashboard |
| `test_config.py` | 8 | Configuración, secretos, SQLite fuera de testing, HTTPS |
| `test_formatting.py` | 13 | COP, decimales, fechas, periodos, bisiesto |
| `test_isolation.py` | 3 | Aislamiento entre usuarios y recursos ajenos |
| `test_models_constraints.py` | 6 | Restricciones reales de base de datos |
| `test_schemas.py` | 16 | Validación Pydantic de entradas |
| `test_security.py` | 7 | Argon2id, sales, rehash, filtro de logs |
| `test_ui_routes.py` | 2 | Registro de rutas y guard de autenticación |
| **Total** | **67** | |

### Alcance y límite de las pruebas

- Las pruebas usan SQLite en archivo temporal **solo dentro de pytest**.
- `alembic check` se ejecutó contra SQLite en modo testing.
- **No se ejecutó la aplicación ni las migraciones contra un MySQL real**, porque el servidor no está instalado en este equipo.
- No hay pruebas de navegador automatizadas permanentes; la prueba de humo fue manual/asistida.
- No hay medición de cobertura, carga, concurrencia ni accesibilidad automatizada.

---

## 9. Comandos exactos en Windows PowerShell

### Instalación

```powershell
cd E:\Kaizen
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install --upgrade pip
.\.venv\Scripts\python.exe -m pip install -r requirements-dev.txt
Copy-Item .env.example .env
.\.venv\Scripts\python.exe -c "import secrets; print(secrets.token_urlsafe(48))"
```

### Base de datos y migraciones

```powershell
Get-Service | Where-Object { $_.Name -like '*mysql*' }
Start-Service -Name 'MySQL84'
Test-NetConnection 127.0.0.1 -Port 3306
.\.venv\Scripts\python.exe -m alembic upgrade head
.\.venv\Scripts\python.exe -m alembic current
.\.venv\Scripts\python.exe -m alembic check
```

### Ejecución

```powershell
.\.venv\Scripts\python.exe -m app.main
```

Abrir `http://127.0.0.1:8080`.

### Pruebas

```powershell
.\.venv\Scripts\python.exe -m pytest -q
.\.venv\Scripts\python.exe -m pytest -v
```

### Solo para pruebas o smoke test (nunca producción)

```powershell
$env:KAIZEN_ENVIRONMENT='testing'
$env:KAIZEN_SECRET_KEY='clave-de-prueba-con-mas-de-32-caracteres-0123456789'
$env:KAIZEN_DATABASE_URL='sqlite+pysqlite:///E:/Kaizen/.smoke.db'
$env:KAIZEN_PORT='8099'
$env:KAIZEN_SHOW_BROWSER='false'

.\.venv\Scripts\python.exe -m alembic upgrade head
.\.venv\Scripts\python.exe -m app.main
```

Al terminar, elimina la base temporal:

```powershell
Remove-Item E:\Kaizen\.smoke.db
```

### Revertir la migración (entorno de prueba)

```powershell
.\.venv\Scripts\python.exe -m alembic downgrade base
```

---

## 10. Trabajo pendiente

1. Instalar MySQL 8.x y ejecutar `alembic upgrade head` contra el servidor real.
2. Ejecutar la suite y un smoke test contra MySQL, sin `KAIZEN_ENVIRONMENT=testing`.
3. Añadir una prueba de integración marcada con `@pytest.mark.mysql`.
4. Implementar CRUD de metas de ahorro y aportes.
5. Implementar recordatorios y avisos de vencimiento.
6. Implementar exportación Excel/PDF con OpenPyXL y ReportLab.
7. Añadir recuperación de contraseña y limitación de intentos.
8. Configurar HTTPS y `KAIZEN_SESSION_HTTPS_ONLY=true` en producción.
9. Sanear o retirar el prototipo `php/` antes de publicar.
10. Inicializar Git y crear el primer commit solo con autorización expresa.

> No se inicializó Git, no se hicieron commits y no se hizo push. El repositorio sigue sin control de versiones.

---

## 11. Riesgos y limitaciones técnicas

| Riesgo | Impacto | Mitigación / estado |
|---|---|---|
| MySQL no verificado en runtime | Alto | Pendiente de instalar y ejecutar migración real |
| SQLite no reproduce DDL/collation de MySQL | Medio | Pruebas cubren lógica; falta integración real |
| Sin límite de intentos de login | Medio | Argon2id encarece fuerza bruta; falta rate limiting |
| Sin recuperación de contraseña | Medio | Documentado; no hay flujo de soporte |
| Sesión local sin revocación global | Medio | Solo se guarda el id; falta gestión de dispositivos |
| Zona horaria única del servidor | Bajo | Fechas de negocio como fecha civil |
| Prototipo PHP con credenciales | Alto si se publica | No se despliega; debe sanearse o eliminarse |
| Reportes/metas/recordatorios pendientes | Medio | Placeholders honestos, sin simulación |
| Sin Git | Bajo para ejecución | Se recomienda inicializar con autorización |
| Dependencias fijadas a versiones recientes | Bajo | `requirements*.txt` reproducible |

---

## 12. Conclusión

Kaizen queda como una **primera base funcional real y ejecutable**: autenticación, dashboard, categorías, transacciones y perfil funcionan sobre una arquitectura modular, con migración inicial, 67 pruebas aprobadas y documentación verificable.

La entrega no oculta sus límites: **MySQL no pudo validarse en ejecución porque no está instalado en este equipo**, y las funciones de metas, recordatorios y reportes están preparadas a nivel de modelo o dependencias, pero no implementadas. La siguiente acción técnica debe ser instalar MySQL, aplicar la migración real y repetir la suite y el flujo completo contra esa base.

---

### Documentos relacionados

- `README.md` — instalación, uso y resumen.
- `docs/arquitectura.md` — capas y flujo de autenticación.
- `docs/modelo-datos.md` — tablas, columnas y restricciones.
- `docs/decisiones.md` — decisiones técnicas y motivos.
- `docs/estado.md` — matriz implementado/pendiente.
- `docs/pruebas.md` — estrategia, comandos y resultados.
