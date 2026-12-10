# Estrategia y resultados de pruebas

Kaizen usa **Pytest** con SQLite temporal exclusivamente dentro de la suite. La aplicación real exige MySQL.

---

## 1. Comando

```powershell
cd E:\Kaizen
.\.venv\Scripts\python.exe -m pytest -q
```

Resultado de la entrega:

```text
67 passed in 4.65s
```

Para ver nombres y duraciones:

```powershell
.\.venv\Scripts\python.exe -m pytest -v
```

Para un archivo concreto:

```powershell
.\.venv\Scripts\python.exe -m pytest tests/test_isolation.py -v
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

## 3. Distribución de las 67 pruebas

| Archivo | Casos | Qué cubre |
|---|---:|---|
| `test_auth_service.py` | 7 | Registro, categorías iniciales, correo duplicado, login correcto/incorrecto, cuenta inactiva, perfil, contraseña, guard de sesión |
| `test_categories_transactions.py` | 5 | CRUD de categorías, duplicados, categoría con movimientos, CRUD de transacciones, totales, filtros, dashboard, categoría ajena |
| `test_config.py` | 8 | Configuración válida, secreto corto/placeholder, SQLite fuera de testing, producción con HTTPS, URL segura, lectura de entorno |
| `test_formatting.py` | 13 | Formato COP, centavos, negativos, monedas, redondeo, fechas, periodos, iniciales, año bisiesto |
| `test_isolation.py` | 3 | Aislamiento de categorías/transacciones/dashboard, recursos ajenos, nombres repetidos entre usuarios |
| `test_models_constraints.py` | 6 | Correo único, monto positivo, categoría única, tipo válido, FK de categoría, enum |
| `test_schemas.py` | 16 | Normalización, correo inválido, contraseñas débiles, montos inválidos, fechas futuras, descripción, filtros, cambio de contraseña |
| `test_security.py` | 7 | Argon2id, sales distintas, hashes inválidos, rehash, hash dummy, filtro de logs |
| `test_ui_routes.py` | 2 | Registro de las 11 rutas y uso de `authenticated_page` en páginas privadas |
| **Total** | **67** | |

---

## 4. Casos críticos

### Aislamiento multiusuario

`test_isolation.py` crea dos cuentas y comprueba que:

- Cada usuario ve solo sus categorías y movimientos.
- Los totales y el dashboard no mezclan datos.
- Editar o eliminar un recurso ajeno lanza `NotFoundError`.
- El recurso ajeno sigue intacto después del intento.
- Dos usuarios pueden tener una categoría con el mismo nombre.

### Restricciones de base de datos

`test_models_constraints.py` inserta datos inválidos directamente, sin pasar por los servicios, para verificar que la base de datos también protege:

- Correo duplicado.
- Monto negativo.
- Categoría duplicada por usuario y tipo.
- Tipo de categoría inválido.
- Transacción con categoría inexistente.

### Seguridad

- El hash no contiene la contraseña y empieza por `$argon2id$`.
- La misma contraseña genera hashes distintos por sal aleatoria.
- Hashes inválidos no lanzan excepciones.
- El filtro de logs redacta `password=` y conserva mensajes normales.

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
$env:KAIZEN_DATABASE_URL='sqlite+pysqlite:///E:/Kaizen/.smoke.db'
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
| Gasto | `Mercado semanal`, `$ 45.000`, Alimentación |
| Ingreso | `Salario diciembre`, `$ 1.500.000`, Salario |
| Dashboard | Ingresos `$ 1.500.000`, gastos `$ 45.000`, balance `$ 1.455.000`, 2 movimientos |
| Gráfico | Dona con Alimentación y total `$ 45.000` |
| Periodo anterior | Totales en `$ 0`, sin gráfico de gastos |
| Perfil | Nombre actualizado y contraseña cambiada |
| Re-login | Correcto con la nueva contraseña |
| Logout | Sesión limpiada |
| Ruta privada sin sesión | Redirección a `/login` tras conectar el cliente |
| Móvil 390 × 844 | Layout de una columna y drawer funcional |

La base `.smoke.db` y los archivos temporales se eliminaron al finalizar. Las capturas se conservan en `docs/capturas/`.

---

## 6. Migraciones

```powershell
.\.venv\Scripts\python.exe -m alembic upgrade head
.\.venv\Scripts\python.exe -m alembic check
```

Resultado de `alembic check` en la base temporal:

```text
No new upgrade operations detected.
```

Esto confirma que los modelos y la migración coinciden en el dialecto probado. **No confirma** el comportamiento exacto de MySQL.

---

## 7. Prueba pendiente contra MySQL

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

## 8. Limitaciones de la estrategia actual

- SQLite no reproduce collation, tipos ni DDL de MySQL.
- No hay pruebas de navegador automatizadas permanentes; el smoke test fue manual con `agent-browser`.
- No hay medición de cobertura configurada.
- No hay pruebas de carga ni de concurrencia.
- No hay pruebas de accesibilidad automatizadas.
- Las pruebas de UI verifican registro de rutas, no cada interacción visual.

Estas limitaciones son aceptables para la primera entrega, pero deben cerrarse antes de un despliegue real.
