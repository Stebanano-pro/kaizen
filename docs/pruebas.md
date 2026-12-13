# Estrategia y resultados de pruebas

Kaizen usa **Pytest** con SQLite temporal exclusivamente dentro de la suite. La aplicación real exige MySQL.

---

## 1. Comando

```powershell
cd E:\Kaizen
.\.venv\Scripts\python.exe -m pytest -q
```

Resultado de la entrega 0.2.0:

```text
91 passed in 9.10s
```

Para ver nombres y duraciones:

```powershell
.\.venv\Scripts\python.exe -m pytest -v
```

Para un archivo concreto:

```powershell
.\.venv\Scripts\python.exe -m pytest tests/test_reminders.py -v
```

---

## 2. Configuración de pruebas

`tests/conftest.py` establece, antes de importar la aplicación:

```python
KAIZEN_ENVIRONMENT=testing
KAIZEN_SECRET_KEY=<clave-de-prueba-de-más-de-32-caracteres>
KAIZEN_DATABASE_URL=sqlite+pysqlite:///:memory:
```

Fixtures principales:

| Fixture | Uso |
|---|---|
| `database` | Crea un `Database` SQLite en archivo temporal y todas las tablas |
| `register_user` | Registra una cuenta con categorías iniciales y devuelve `UserDTO` |
| `user_entity` | Devuelve la entidad ORM para pruebas que modifican estado interno |

Cada prueba recibe una base nueva en `tmp_path`, por lo que no hay contaminación entre casos.

`pyproject.toml` configura:

```toml
[tool.pytest.ini_options]
testpaths = ["tests"]
addopts = "-ra"
asyncio_mode = "auto"
asyncio_default_fixture_loop_scope = "function"
markers = ["mysql: pruebas de integración que requieren un MySQL de prueba configurado"]
filterwarnings = ["error::DeprecationWarning:app.*"]
```

---

## 3. Distribución de las 91 pruebas

| Archivo | Casos | Qué cubre |
|---|---:|---|
| `test_account_deletion.py` | 3 | Borrado con contraseña, contraseña incorrecta y cascada ordenada de datos |
| `test_auth_service.py` | 8 | Registro con consentimiento, rechazo sin consentimiento, categorías iniciales, correo duplicado, login, cuenta inactiva, perfil, contraseña, guard de sesión |
| `test_categories_transactions.py` | 5 | CRUD de categorías, duplicados, categoría con movimientos, CRUD de transacciones, totales, filtros, dashboard, categoría ajena |
| `test_charts.py` | 3 | Estructura del gráfico de barras y de la dona, y datos vacíos |
| `test_config.py` | 8 | Configuración válida, secreto corto/placeholder, SQLite fuera de testing, producción con HTTPS, URL segura, lectura de entorno |
| `test_export.py` | 6 | Excel y PDF no vacíos, hojas, metadatos, filtros, aislamiento y nombres de archivo |
| `test_formatting.py` | 13 | Formato COP, centavos, negativos, monedas, redondeo, fechas, periodos, iniciales, año bisiesto |
| `test_isolation.py` | 3 | Aislamiento de categorías/transacciones/dashboard, recursos ajenos, nombres repetidos entre usuarios |
| `test_login_throttle.py` | 3 | Bloqueo tras fallos, expiración de ventana y reinicio tras login correcto |
| `test_models_constraints.py` | 6 | Correo único, monto positivo, categoría única, tipo válido, FK de categoría, enum |
| `test_reminders.py` | 7 | CRUD, fechas/monto, categoría de gasto propia, pago con gasto vinculado, doble pago, aislamiento y borrado conservando el gasto |
| `test_schemas.py` | 17 | Normalización, aceptación obligatoria de la política, correo inválido, contraseñas débiles, montos inválidos, fechas futuras, descripción, filtros, cambio de contraseña |
| `test_security.py` | 7 | Argon2id, sales distintas, hashes inválidos, rehash, hash dummy, filtro de logs |
| `test_ui_routes.py` | 2 | Registro de las 12 rutas (incluida `/tratamiento-de-datos`) y uso de `authenticated_page` en páginas privadas |
| **Total** | **91** | |

---

## 4. Casos críticos

### Aislamiento multiusuario

`test_isolation.py` crea dos cuentas y comprueba que:

- Cada usuario ve solo sus categorías y movimientos.
- Los totales y el dashboard no mezclan datos.
- Editar o eliminar un recurso ajeno lanza `NotFoundError`.
- El recurso ajeno sigue intacto después del intento.
- Dos usuarios pueden tener una categoría con el mismo nombre.

Los recordatorios también están aislados: `test_reminders.py` comprueba que un usuario no puede leer ni pagar un recordatorio ajeno.

### Restricciones de base de datos

`test_models_constraints.py` inserta datos inválidos directamente, sin pasar por los servicios, para verificar que la base de datos también protege:

- Correo duplicado.
- Monto negativo.
- Categoría duplicada por usuario y tipo.
- Tipo de categoría inválido.
- Transacción con categoría inexistente.

### Recordatorios y pago

`test_reminders.py` verifica:

- Creación con título, monto opcional, rango de fechas y categoría de gasto.
- Rechazo de categoría de ingreso o de otro usuario.
- “Marcar pagado” crea una transacción de gasto real y la vincula.
- Un segundo pago del mismo recordatorio falla.
- Un recordatorio sin monto exige monto al pagar.
- Borrar el recordatorio pagado conserva el gasto (`transaction_id` queda en `NULL`).
- Las etiquetas de estado y vencimiento se generan correctamente.

### Exportación

`test_export.py` valida:

- El Excel contiene las hojas “Movimientos” y “Resumen por categoría”.
- El PDF es un archivo válido y no vacío.
- Los filtros y metadatos llegan al reporte.
- El nombre de archivo incluye la extensión y la marca temporal.

### Seguridad y cuenta

- El hash no contiene la contraseña y empieza por `$argon2id$`.
- La misma contraseña genera hashes distintos por sal aleatoria.
- Hashes inválidos no lanzan excepciones.
- El filtro de logs redacta `password=` y conserva mensajes normales.
- El cambio de correo exige la contraseña actual.
- La eliminación de cuenta exige la contraseña actual y borra todas las tablas dependientes.
- El login bloquea tras 5 fallos dentro de 15 minutos.

### Formato financiero

- `$ 1.250.000` para COP sin centavos.
- `-$ 45.900,50` para valores negativos con centavos.
- Redondeo `ROUND_HALF_UP` en `to_decimal`.
- Periodos: mes actual, mes anterior, últimos 30 días, año actual y fallback.
- Año bisiesto y aritmética de meses.

---

## 5. Prueba de humo en navegador

Se ejecutó con SQLite temporal porque MySQL no estaba disponible:

```powershell
$env:KAIZEN_ENVIRONMENT='testing'
$env:KAIZEN_SECRET_KEY='smoke-test-secret-key-with-more-than-32-characters-0123456789'
$env:KAIZEN_DATABASE_URL='sqlite+pysqlite:///E:/Kaizen/.audit-smoke.db'
$env:KAIZEN_PORT='8099'
$env:KAIZEN_SHOW_BROWSER='false'

.\.venv\Scripts\python.exe -m alembic upgrade head
.\.venv\Scripts\python.exe -m app.main
```

Resultados observados:

| Paso | Resultado |
|---|---|
| Registro | Redirección a `/login?registrado=1` |
| Login | Redirección a `/dashboard` |
| Categorías iniciales | 10 categorías |
| Categoría personalizada | “Mascotas Auditoría” creada |
| Gasto | `$ 85.000` en Alimentación |
| Ingreso | `$ 3.200.000` en Otros ingresos |
| Dashboard | Ingresos `$ 3.200.000`, gastos `$ 85.000`, balance `$ 3.115.000`, 2 movimientos |
| Gráfico de barras | Ingresos vs. gastos, proporcional |
| Dona | Gasto real por categoría |
| Recordatorio | Creado y visible como “Por vencer” |
| Marcar pagado | Gasto `$ 120.000` creado y vinculado; gastos totales `$ 205.000` |
| Reportes | Filtros, vista previa y gráficos |
| Descarga Excel | `.xlsx` válido, 2 hojas, 6 columnas |
| Descarga PDF | `.pdf` válido (`%PDF-` … `%%EOF`) |
| Cambio de correo sin contraseña | Rechazado con mensaje claro |
| Borrado con contraseña incorrecta | Rechazado, cuenta intacta |
| Borrado con contraseña correcta | Cuenta y datos eliminados; redirección a login |
| Login con cuenta eliminada | Mensaje genérico “Correo o contraseña incorrectos” |
| Cascada en base | 0 filas en `users`, `categories`, `transactions`, `reminders`, `savings_goals` |

La base `.audit-smoke.db` y la cuenta de prueba se eliminaron al finalizar. Las capturas se conservan en `docs/capturas/` con prefijo `audit-`.

---

## 6. Migraciones

```powershell
.\.venv\Scripts\python.exe -m alembic upgrade head
.\.venv\Scripts\python.exe -m alembic check
```

Resultado en MariaDB 10.11 de XAMPP:

```text
0001_initial → 0002_reminder_links → 0003_privacy_consent
0003_privacy_consent (head)
No new upgrade operations detected.
```

Columnas nuevas verificadas:

- `users.updated_at`
- `users.privacy_accepted_at`
- `users.privacy_policy_version`
- `reminders.category_id`
- `reminders.transaction_id` (único, `SET NULL`)
- `reminders.start_date`

---

## 7. Rendimiento observado

Medición local de generación de reportes con 500 movimientos sintéticos:

| Formato | Tiempo |
|---|---:|
| Excel | 0,212 s |
| PDF | 0,483 s |

Las páginas respondieron por HTTP en menos de un segundo en el entorno local. No se ejecutó una prueba de carga concurrente, por lo que RNF01 se marca cumplido con medición local, no con una prueba de estrés.

---

## 8. Prueba pendiente contra MySQL

No se ejecutó porque el servidor no estaba instalado. Cuando esté disponible:

```powershell
$env:KAIZEN_ENVIRONMENT='development'
$env:KAIZEN_SECRET_KEY='<clave-real-de-32-o-mas-caracteres>'
$env:KAIZEN_DATABASE_URL='mysql+pymysql://kaizen_app:TU_CLAVE@127.0.0.1:3306/kaizen?charset=utf8mb4'

.\.venv\Scripts\python.exe -m alembic upgrade head
.\.venv\Scripts\python.exe -m alembic check
.\.venv\Scripts\python.exe -m pytest -q
.\.venv\Scripts\python.exe -m app.main
```

Además, conviene añadir una prueba marcada:

```python
@pytest.mark.mysql
def test_mysql_schema_and_roundtrip() -> None:
    ...
```

Esa prueba debe leer `KAIZEN_DATABASE_URL`, omitirse si no es MySQL y limpiar sus datos al terminar. No debe reutilizar la base de producción.

---

## 9. Limitaciones de la estrategia actual

- SQLite no reproduce collation, tipos ni DDL de MySQL.
- No hay pruebas de navegador automatizadas permanentes; el smoke test fue manual con `agent-browser`.
- No hay medición de cobertura configurada.
- No hay pruebas de carga ni de concurrencia.
- No hay pruebas de accesibilidad automatizadas.
- La compatibilidad solo se verificó en Chromium; Firefox y Edge quedan pendientes.
- Las pruebas de UI verifican registro de rutas, no cada interacción visual.

Estas limitaciones deben cerrarse antes de un despliegue real.
