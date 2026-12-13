# Kaizen · Finanzas personales

Kaizen es una aplicación web académica de finanzas personales construida **íntegramente en Python** con **NiceGUI**, **SQLAlchemy 2.x** y **MySQL**. Permite registrar ingresos y gastos manuales, organizarlos por categorías, consultar el balance en un dashboard con gráficos, gestionar recordatorios de pago y descargar reportes reales en Excel y PDF.

**Versión actual:** 0.2.0 · **Auditoría:** [`docs/auditoria/informe_auditoria.md`](docs/auditoria/informe_auditoria.md).

> **Proyecto académico — Seminario de Grado · Universidad ECCI.**
> Kaizen no solicita datos bancarios, no sincroniza entidades financieras y no procesa pagos. Todos los movimientos se registran manualmente.

![Dashboard de Kaizen](docs/capturas/dashboard.png)

---

## 1. Estado de esta entrega

La entrega 0.2.0 cubre los requerimientos funcionales del documento académico (RF01–RF10), salvo la interfaz de metas de ahorro, que el propio documento define como trabajo futuro:

| Área | Estado |
|---|---|
| Estructura modular, configuración y logging | ✅ Implementado |
| Registro, inicio y cierre de sesión con bloqueo por intentos | ✅ Implementado |
| Protección de rutas privadas | ✅ Implementado |
| Dashboard con ingresos, gastos, balance, barras y dona | ✅ Implementado |
| CRUD de categorías | ✅ Implementado |
| CRUD de transacciones con filtros | ✅ Implementado |
| Perfil, cambio de contraseña y eliminación de cuenta | ✅ Implementado |
| Recordatorios de pago y conversión a gasto real | ✅ Implementado |
| Reportes con exportación Excel/PDF | ✅ Implementado |
| Términos y consentimiento de tratamiento de datos | ✅ Implementado conforme a la Ley 1581 de 2012 |
| Migraciones de MySQL con Alembic (`0001`, `0002`, `0003`) | ✅ Implementado y aplicado en MariaDB |
| Pruebas automatizadas | ✅ 91 pruebas aprobadas |
| Metas de ahorro | ⚪ Trabajo futuro explícito del documento; sin interfaz |
| Verificación contra un servidor MySQL real | ✅ Verificado con MariaDB 10.11 de XAMPP |

El detalle completo está en [`docs/estado.md`](docs/estado.md), [`docs/auditoria/matriz_trazabilidad.md`](docs/auditoria/matriz_trazabilidad.md) y [`docs/auditoria/informe_auditoria.md`](docs/auditoria/informe_auditoria.md).

---

## 2. Capturas

| Inicio de sesión | Transacciones |
|---|---|
| ![Login](docs/capturas/login.png) | ![Transacciones](docs/capturas/transacciones.png) |

| Categorías | Vista móvil |
|---|---|
| ![Categorías](docs/capturas/categorias.png) | ![Móvil](docs/capturas/movil-dashboard.png) |

| Dashboard con datos (auditoría 0.2.0) | Reportes y exportación |
|---|---|
| ![Dashboard con datos](docs/capturas/audit-dashboard-datos.png) | ![Reportes](docs/capturas/audit-reportes.png) |

Las capturas se generaron durante pruebas reales del flujo registro → login → dashboard → categorías → transacciones → recordatorios → reportes → perfil. Las imágenes `audit-*` corresponden a la verificación de la versión 0.2.0 y usan una cuenta desechable eliminada al finalizar.

---

## 3. Tecnologías

| Componente | Versión validada |
|---|---|
| Python | 3.13.14 |
| NiceGUI | 4.1.0 |
| SQLAlchemy | 2.1.10 |
| PyMySQL | 1.2.4 |
| Alembic | 1.20.1 |
| Pydantic / pydantic-settings | 2.14.4 / 2.16.4 |
| Argon2id (`argon2-cffi`) | 25.1.0 |
| Plotly | 7.2.0 |
| Pytest / pytest-asyncio | 9.2.0 / 1.5.0 |
| OpenPyXL / ReportLab | 3.1.5 / 5.1.3 |

La interfaz se construye y administra desde Python. No existe un frontend separado en React, Vue, Angular ni archivos HTML de aplicación. NiceGUI genera el HTML, el estado y los eventos del navegador.

---

## 4. Estructura del proyecto

```text
E:\Kaizen
├── app/
│   ├── main.py                  # Arranque, logging, chequeo de BD y ui.run
│   ├── config.py                # Settings con variables KAIZEN_*
│   ├── core/                    # Seguridad, sesión, throttling y excepciones
│   ├── database/
│   │   ├── connection.py        # Engine, sesiones y unidad de trabajo
│   │   └── models/              # User, Category, Transaction, SavingsGoal, Reminder
│   ├── schemas/                 # Entradas Pydantic
│   ├── repositories/            # Consultas acotadas al usuario
│   ├── services/
│   │   ├── reminder_service.py  # Reglas de recordatorios y pago (RF10)
│   │   └── export_service.py    # Generación real de Excel y PDF (RF08)
│   ├── ui/
│   │   ├── theme.py             # Paleta y CSS responsive
│   │   ├── layout.py            # Shell privado: drawer, header y logout
│   │   ├── page.py              # Decorador authenticated_page
│   │   ├── components/          # Tarjetas, gráficos, feedback
│   │   └── pages/               # Login, registro, legal, dashboard, CRUD, perfil, recordatorios, reportes
│   ├── legal.py                 # Constantes de la política y versión de consentimiento
│   └── utils/                   # Fechas, periodos, formato, logging
├── migrations/
│   ├── env.py
│   └── versions/
│       ├── 0001_initial.py
│       ├── 0002_reminder_payment_links.py
│       └── 0003_privacy_consent.py
├── tests/                       # 91 pruebas automatizadas
├── docs/                        # Arquitectura, modelo, decisiones, estado, pruebas, auditoría
├── php/                         # Prototipo legado (no forma parte de la app Python)
├── css/                         # Prototipo legado (no forma parte de la app Python)
├── .env.example
├── alembic.ini
├── pyproject.toml
├── requirements.txt
└── requirements-dev.txt
```

### Capas

```text
NiceGUI (app/ui)
      ↓
Servicios (app/services)
      ↓
Repositorios (app/repositories)
      ↓
SQLAlchemy (app/database)
      ↓
MySQL
```

Las páginas no ejecutan SQL ni manipulan entidades ORM fuera de una sesión. Los servicios aplican reglas de negocio y devuelven DTO inmutables. Los repositorios siempre filtran por `user_id`.

Más detalle: [`docs/arquitectura.md`](docs/arquitectura.md) y [`docs/modelo-datos.md`](docs/modelo-datos.md).

---

## 5. Requisitos previos

- Windows 10/11 con PowerShell.
- Python 3.13 instalado y disponible como `python`.
- MySQL Server 8.x o MariaDB 10.x (obligatorio para la aplicación). XAMPP incluye MariaDB y es válido para desarrollo local.
- Git opcional.

Verifica Python:

```powershell
python --version
```

---

## 6. Instalación en Windows PowerShell

```powershell
cd E:\Kaizen

python -m venv .venv
.\.venv\Scripts\python.exe -m pip install --upgrade pip
.\.venv\Scripts\python.exe -m pip install -r requirements-dev.txt

Copy-Item .env.example .env
```

Genera una clave de sesión segura:

```powershell
.\.venv\Scripts\python.exe -c "import secrets; print(secrets.token_urlsafe(48))"
```

Copia el resultado en `KAIZEN_SECRET_KEY` dentro de `.env`. Nunca versiones `.env`.

---

## 7. Configuración de MySQL

> Si usas el XAMPP que acompaña al proyecto, sigue la guía específica
> [`docs/configuracion-mysql-xampp.md`](docs/configuracion-mysql-xampp.md).
> Allí están las rutas, comandos, credenciales de desarrollo, migraciones y
> recuperación de errores de MariaDB.

### 7.1 Instalar y arrancar MySQL

Si aún no está instalado, puedes usar MySQL Installer u obtener MySQL Server con `winget`:

```powershell
winget install --id Oracle.MySQL -e
```

Localiza el servicio y arráncalo (el nombre puede variar):

```powershell
Get-Service | Where-Object { $_.Name -like '*mysql*' }
Start-Service -Name 'MySQL84'
Test-NetConnection 127.0.0.1 -Port 3306
```

`Test-NetConnection` debe devolver `TcpTestSucceeded : True`.

### 7.2 Crear base de datos y usuario

Abre la consola de MySQL como administrador:

```powershell
mysql -u root -p
```

Si `mysql` no está en el PATH:

```powershell
& 'C:\Program Files\MySQL\MySQL Server 8.4\bin\mysql.exe' -u root -p
```

Ejecuta (cambia la contraseña de ejemplo):

```sql
CREATE DATABASE kaizen
  CHARACTER SET utf8mb4
  COLLATE utf8mb4_unicode_ci;

CREATE USER 'kaizen_app'@'127.0.0.1' IDENTIFIED BY 'UNA_CLAVE_FUERTE_Y_UNICA';

GRANT SELECT, INSERT, UPDATE, DELETE, CREATE, ALTER, INDEX, REFERENCES, DROP
  ON kaizen.* TO 'kaizen_app'@'127.0.0.1';

FLUSH PRIVILEGES;
```

`DROP` solo es necesario para ejecutar `alembic downgrade`. En un despliegue real puede omitirse y aplicarse una política de privilegios mínimos.

### 7.3 Configurar `.env`

```dotenv
KAIZEN_ENVIRONMENT=development
KAIZEN_DEBUG=false
KAIZEN_LOG_LEVEL=INFO
KAIZEN_SHOW_BROWSER=true
KAIZEN_SECRET_KEY=<clave-generada-de-48-bytes>
KAIZEN_DATABASE_URL=mysql+pymysql://kaizen_app:TU_CLAVE@127.0.0.1:3306/kaizen?charset=utf8mb4
KAIZEN_HOST=127.0.0.1
KAIZEN_PORT=8080
KAIZEN_SESSION_HTTPS_ONLY=false
KAIZEN_CURRENCY=COP
KAIZEN_TIMEZONE=America/Bogota
```

Si la contraseña contiene caracteres especiales (`@`, `:`, `/`, `#`, `%`), codifícala para URL:

```powershell
.\.venv\Scripts\python.exe -c "from urllib.parse import quote_plus; print(quote_plus('mi clave'))"
```

La aplicación **rechaza SQLite** en desarrollo y producción. SQLite solo se permite con `KAIZEN_ENVIRONMENT=testing` para pruebas automatizadas y smoke tests.

---

## 8. Migraciones

```powershell
# Aplicar el esquema inicial
.\.venv\Scripts\python.exe -m alembic upgrade head

# Ver la revisión actual
.\.venv\Scripts\python.exe -m alembic current

# Comprobar que los modelos y la base de datos están sincronizados
.\.venv\Scripts\python.exe -m alembic check
```

La migración `0001_initial` crea `users`, `categories`, `transactions`, `savings_goals` y `reminders`, con claves foráneas, restricciones `CHECK`, índices y collation `utf8mb4_unicode_ci`. La migración `0002_reminder_payment_links` añade de forma aditiva `users.updated_at`, `reminders.category_id`, `reminders.transaction_id` (único, `ON DELETE SET NULL`) y `reminders.start_date`. La migración `0003_privacy_consent` añade `users.privacy_accepted_at` y `users.privacy_policy_version` para conservar evidencia del consentimiento.

Si necesitas revertir todo:

```powershell
.\.venv\Scripts\python.exe -m alembic downgrade base
```

---

## 9. Ejecutar Kaizen

```powershell
.\.venv\Scripts\python.exe -m app.main
```

Abre `http://127.0.0.1:8080`. El navegador se abre automáticamente si `KAIZEN_SHOW_BROWSER=true`.

Flujo inicial:

1. Crea una cuenta desde **Crear una cuenta**.
2. Inicia sesión con el correo y la contraseña registrados.
3. Kaizen crea 10 categorías iniciales editables (2 de ingreso y 8 de gasto), sin movimientos ni montos ficticios.
4. Registra tu primer ingreso o gasto en **Transacciones**.
5. Consulta el balance y la distribución por categoría en **Dashboard**.

---

## 10. Pruebas

```powershell
.\.venv\Scripts\python.exe -m pytest -q
```

Resultado de esta entrega:

```text
91 passed
```

Las pruebas usan SQLite en un archivo temporal **solo dentro de pytest**. No cambian la configuración de la aplicación ni la persistencia MySQL.

Cobertura funcional:

- Configuración y validación de secretos/URL de base de datos.
- Hashing Argon2id, verificación, rehash y filtro de logs sensibles.
- Esquemas Pydantic: correo, contraseña, montos, fechas, filtros y recordatorios.
- Registro, login, cuentas inactivas, perfil, cambio de contraseña y borrado de cuenta.
- Bloqueo temporal de login tras intentos fallidos.
- Categorías y transacciones: CRUD, duplicados, totales, filtros y dashboard.
- Recordatorios: CRUD, validación de categoría, pago con gasto real y doble pago.
- Exportación Excel/PDF y estructura de los gráficos.
- Aislamiento estricto entre dos usuarios.
- Restricciones de base de datos: correo único, monto positivo, categoría única, tipo válido, FK de categoría.
- Formato de dinero/fechas, periodos y años bisiestos.
- Registro de las rutas NiceGUI y uso de `authenticated_page`.

Detalle: [`docs/pruebas.md`](docs/pruebas.md).

---

## 11. Seguridad

- Contraseñas con **Argon2id** (`time_cost=3`, 64 MiB, paralelismo 4), sal aleatoria y hash de 32 bytes.
- Nunca se almacenan ni registran contraseñas en texto plano.
- La sesión guarda solo `kaizen_user_id`; NiceGUI firma y cifra el almacenamiento con `KAIZEN_SECRET_KEY`.
- Cada página privada vuelve a resolver el usuario en la base de datos y exige que esté activo.
- Todas las consultas de categorías y transacciones se filtran por `user_id`; un recurso ajeno responde como inexistente.
- Los mensajes al usuario no exponen trazas, SQL ni credenciales.
- Un filtro de logging redacta mensajes que contengan contraseñas, hashes o claves.
- `KAIZEN_SESSION_HTTPS_ONLY=true` es obligatorio en producción.
- El cambio de correo y la eliminación de cuenta exigen la contraseña actual.
- El login bloquea temporalmente un correo tras 5 fallos en 15 minutos.
- Una cuenta inactiva o eliminada devuelve el mismo mensaje genérico que unas credenciales incorrectas.
- `.env`, bases SQLite, logs y cachés están excluidos por `.gitignore`.

Pendientes de seguridad para siguientes fases: recuperación de contraseña, verificación de correo, segundo factor, auditoría de eventos, política de rotación de secretos y bloqueo de login compartido entre procesos.

---

## 12. Prototipo legado `php/` y `css/`

La carpeta `php/` contiene un prototipo anterior con credenciales de base de datos escritas directamente en el código (usuario `root`, contraseña vacía, base `finanzas`). **No debe desplegarse ni reutilizarse tal cual.**

- No forma parte de la aplicación Python.
- No se eliminó para conservar el historial del trabajo académico.
- Kaizen no importa esos archivos ni reutiliza sus credenciales.
- Antes de cualquier publicación, ese prototipo debe eliminarse o sanearse.

---

## 13. Funcionalidades implementadas y pendientes

### Implementadas

- Registro con validación de nombre, correo y contraseña.
- Login/logout con sesión firmada.
- Dashboard por periodo: mes actual, mes anterior, últimos 30 días y año actual.
- Tarjetas de ingresos, gastos, balance y número de movimientos.
- Gráfico de barras de ingresos vs. gastos y dona de gastos por categoría.
- CRUD de categorías con protección ante duplicados y categorías con movimientos.
- CRUD de transacciones con fecha, descripción, monto y categoría.
- Filtros por fecha, tipo, categoría y texto; totales filtrados.
- Perfil: nombre, correo, cambio de contraseña y eliminación de cuenta.
- Recordatorios de pago: creación, edición, borrado, estados y pago que genera un gasto real.
- Reportes con filtros, vista previa y descarga real en Excel/PDF.
- Bloqueo temporal tras intentos fallidos de login.
- Diseño responsive con drawer móvil.
- Términos de uso y política de tratamiento de datos personales con aceptación obligatoria y evidencia en base de datos.
- Migraciones `0001`, `0002` y `0003`, y 91 pruebas automatizadas.

### Pendientes

- Interfaz de metas de ahorro y aportes (trabajo futuro del documento).
- Recuperación de contraseña y verificación de correo.
- Compatibilidad verificada en Firefox y Edge.
- Datos de demostración opcionales para docencia (hoy no se crean datos ficticios).
- Despliegue con HTTPS y configuración de producción.

---

## 14. Riesgos y limitaciones conocidas

1. **Entorno local con MariaDB de XAMPP.** La base `kaizen` está migrada y vacía; para producción se requiere HTTPS, credenciales robustas y un respaldo automatizado.
2. **Zona horaria.** Las fechas de negocio usan la fecha civil del servidor; no hay zona horaria por usuario.
3. **Sesión en memoria de NiceGUI.** El almacenamiento de usuario está firmado, pero no es un sistema de identidad federada.
4. **Sin recuperación de cuenta.** Si se pierde la contraseña, no existe flujo de restablecimiento.
5. **Bloqueo de login en memoria.** Protege un proceso; no se comparte entre varias instancias.
6. **Prototipo legado inseguro.** `php/conexion.php` contiene credenciales; no debe publicarse.
7. **Metas de ahorro es trabajo futuro.** El modelo existe, pero no la interfaz; no se simula funcionalidad.
8. **Sin verificación plena de compatibilidad.** El E2E se ejecutó en Chromium; Firefox y Edge quedan pendientes.

---

## 15. Documentación

- [`docs/arquitectura.md`](docs/arquitectura.md) — capas, flujo de autenticación y decisiones de diseño.
- [`docs/modelo-datos.md`](docs/modelo-datos.md) — tablas, columnas, relaciones y restricciones.
- [`docs/decisiones.md`](docs/decisiones.md) — decisiones técnicas y sus motivos.
- [`docs/estado.md`](docs/estado.md) — matriz implementado/pendiente y evidencias.
- [`docs/pruebas.md`](docs/pruebas.md) — estrategia, comandos y resultados.
- [`docs/auditoria/matriz_trazabilidad.md`](docs/auditoria/matriz_trazabilidad.md) — trazabilidad RF/RNF y porcentajes.
- [`docs/auditoria/informe_auditoria.md`](docs/auditoria/informe_auditoria.md) — hallazgos, correcciones y pendientes.

---

## 16. Contexto académico

Kaizen se desarrolla como proyecto de Seminario de Grado en la Universidad ECCI. El objetivo es demostrar una base técnica real, mantenible y verificable para un gestor de finanzas personales, priorizando la claridad del código, la seguridad de las credenciales y la honestidad sobre el alcance entregado.
