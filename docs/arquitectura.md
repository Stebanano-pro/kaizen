# Arquitectura de Kaizen

Documento técnico de la primera entrega funcional. Describe cómo se organiza el código, cómo fluye una petición y qué decisiones estructurales sostienen la aplicación.

---

## 1. Principios

1. **Python como único lenguaje de aplicación.** NiceGUI construye la interfaz, el estado y los eventos. No hay SPA ni backend separado.
2. **Separación por capas.** La interfaz no conoce SQL; los servicios no conocen componentes visuales.
3. **Aislamiento por usuario.** Toda consulta de datos financieros se filtra por `user_id`.
4. **MySQL como persistencia definitiva.** SQLite solo existe en pruebas automatizadas.
5. **Datos reales, sin simulación.** No se crean movimientos, saldos ni reportes ficticios.
6. **Errores controlados.** La UI recibe mensajes en español; los detalles técnicos van al log.

---

## 2. Vista general

```text
┌──────────────────────────────────────────────────────────────┐
│                        Navegador                             │
│  NiceGUI (Vue/Quasar generado) + WebSocket + Plotly          │
└───────────────────────────┬──────────────────────────────────┘
                            │
┌───────────────────────────▼──────────────────────────────────┐
│ app/ui                                                       │
│  pages/ · layout.py · page.py · components/ · theme.py       │
│  - Renderiza páginas                                         │
│  - Valida formularios con Pydantic                           │
│  - Llama servicios dentro de una sesión de BD                │
└───────────────────────────┬──────────────────────────────────┘
                            │
┌───────────────────────────▼──────────────────────────────────┐
│ app/services                                                 │
│  auth · category · transaction · dashboard                   │
│  - Reglas de negocio                                         │
│  - Autorización por propietario                              │
│  - DTO inmutables                                            │
└───────────────────────────┬──────────────────────────────────┘
                            │
┌───────────────────────────▼──────────────────────────────────┐
│ app/repositories                                             │
│  user · category · transaction                               │
│  - Consultas SQLAlchemy                                      │
│  - Filtros por user_id                                       │
└───────────────────────────┬──────────────────────────────────┘
                            │
┌───────────────────────────▼──────────────────────────────────┐
│ app/database                                                 │
│  connection.py · models/ · base.py                           │
│  - Engine, sessionmaker, unidad de trabajo                   │
│  - Modelos ORM y restricciones                               │
└───────────────────────────┬──────────────────────────────────┘
                            │
┌───────────────────────────▼──────────────────────────────────┐
│ MySQL 8.x · utf8mb4 · PyMySQL                                │
└──────────────────────────────────────────────────────────────┘
```

---

## 3. Responsabilidades por módulo

| Módulo | Responsabilidad | No debe hacer |
|---|---|---|
| `app/config.py` | Leer y validar variables `KAIZEN_*`; exigir MySQL fuera de testing | Abrir conexiones |
| `app/core/security.py` | Hash y verificación Argon2id | Guardar sesiones |
| `app/core/auth.py` | Leer/escribir el id de usuario en `app.storage.user`; resolver usuario activo | Consultar datos financieros |
| `app/core/exceptions.py` | Errores de dominio con mensajes seguros | Exponer SQL |
| `app/database/connection.py` | Engine, fábrica de sesiones, commit/rollback, health check | Reglas de negocio |
| `app/database/models/` | Entidades ORM, relaciones, índices, checks | Lógica de presentación |
| `app/schemas/` | Validación y normalización de entrada | Consultas |
| `app/repositories/` | Acceso a datos acotado al usuario | Decidir reglas de negocio |
| `app/services/` | Casos de uso, conflictos, totales, DTO | Renderizar UI |
| `app/ui/pages/` | Composición visual y eventos | SQL directo |
| `app/ui/page.py` | Protección de rutas y manejo de errores de página | Lógica de negocio |
| `app/ui/theme.py` | Paleta, tipografía y CSS responsive | Estado de aplicación |
| `app/utils/` | Formato, fechas, periodos, logging | Persistencia |

---

## 4. Flujo de una petición autenticada

```text
GET /dashboard
  → authenticated_page abre una sesión de BD
  → require_authenticated(session)
      → lee app.storage.user["kaizen_user_id"]
      → UserRepository.get_by_id()
      → valida que el usuario exista y esté activo
  → si no hay usuario: ui.navigate.to("/login")
  → si hay usuario: render_shell(user) + dashboard_page(user)
      → DashboardService.summary(user.id, periodo)
          → TransactionRepository.summary()
          → TransactionRepository.expense_breakdown()
      → componentes NiceGUI + figura Plotly
  → la sesión se cierra y hace commit/rollback automático
```

`expire_on_commit=False` permite construir DTO después del commit; aun así, las páginas trabajan con DTO y no con entidades ORM desadjuntadas.

---

## 5. Autenticación y sesión

### Registro

1. `UserCreate` normaliza nombre, correo y valida fuerza de contraseña.
2. `AuthService.register` comprueba correo duplicado.
3. Se genera hash Argon2id y se crea el usuario.
4. Se crean las 10 categorías iniciales dentro de la misma transacción.
5. Cualquier `IntegrityError` se traduce a `ConflictError`.

### Login

1. `UserLogin` normaliza el correo.
2. `AuthService.authenticate` busca al usuario.
3. Si no existe, verifica un hash de relleno para reducir diferencias de tiempo.
4. Si existe, verifica Argon2id; si el hash quedó obsoleto, lo rehashifica.
5. Rechaza cuentas inactivas.
6. La página guarda únicamente `kaizen_user_id` en `app.storage.user`.

### Protección de rutas

- `authenticated_page` se aplica a todas las páginas privadas.
- El id de sesión se valida contra la base de datos en cada carga.
- Si el usuario fue desactivado o eliminado, se limpia la sesión y se redirige a login.
- El cierre de sesión vacía el almacenamiento y navega a `/login`.

NiceGUI firma y cifra `app.storage.user` con `KAIZEN_SECRET_KEY`; el navegador no puede modificar el id sin invalidar la firma.

---

## 6. Unidad de trabajo

`Database.session()` es un context manager:

```python
with get_database().session() as session:
    ...
# commit si no hay excepción; rollback si la hay; close siempre
```

Consecuencias:

- Cada operación de UI es atómica.
- Un error de validación o de base de datos no deja escrituras parciales.
- Las páginas capturan `SQLAlchemyError` para mostrar un estado de error sin filtrar detalles.

---

## 7. Aislamiento multiusuario

El aislamiento no depende de la interfaz:

- `CategoryRepository.get_for_user` filtra por `category_id` **y** `user_id`.
- `TransactionRepository.get_for_user` filtra por `transaction_id` **y** `user_id`.
- `TransactionService._owned_category` valida que la categoría pertenezca al usuario antes de crear o editar.
- Los listados y agregados incluyen `Transaction.user_id == user_id`.
- Una categoría o movimiento ajeno se trata como inexistente (`NotFoundError`), no como prohibido, para no revelar su existencia.

Las pruebas `tests/test_isolation.py` verifican este comportamiento con dos cuentas.

---

## 8. Interfaz NiceGUI

- `ui.run` configura host, puerto, favicon, idioma español y almacenamiento firmado.
- `render_shell` crea un `ui.left_drawer` con `breakpoint=1100`, header y contenido.
- El CSS de `theme.py` define la paleta verde/dorada, tarjetas, tablas, formularios y breakpoints en 1180, 1100, 980, 760 y 430 px.
- Las páginas usan componentes reutilizables (`page_header`, `stat_card`, `empty_state`, `kind_badge`, `error_label`).
- Los formularios muestran errores inline; los errores de base de datos muestran un panel de conexión.
- Plotly se integra con `ui.plotly`; no requiere JavaScript propio.

---

## 9. Manejo de errores

| Situación | Comportamiento |
|---|---|
| Datos inválidos | `PydanticValidationError` → mensaje inline en español |
| Correo duplicado | `ConflictError` → mensaje inline |
| Recurso ajeno/inexistente | `NotFoundError` → mensaje genérico |
| Contraseña incorrecta | `AuthenticationError` → mensaje genérico |
| MySQL caído | `SQLAlchemyError` → panel de error de conexión |
| Error inesperado | Log con tipo de excepción; panel genérico |

El logging usa un filtro que reemplaza mensajes con `password=`, `password_hash`, `contraseña=`, `secret_key` o `kaizen_secret_key`.

---

## 10. Migraciones

- Alembic es la única vía para crear el esquema en MySQL.
- `0001_initial` crea las cinco tablas y sus índices.
- `0002_reminder_payment_links` añade los vínculos de recordatorios y `users.updated_at` sin pérdida de datos.
- `0003_privacy_consent` añade `users.privacy_accepted_at` y `users.privacy_policy_version` para conservar la evidencia del consentimiento.
- `alembic check` compara modelos y base de datos.
- La aplicación no llama `create_all` en producción; solo las pruebas crean tablas directamente en SQLite temporal.

---

## 11. Configuración de ejecución

| Variable | Efecto |
|---|---|
| `KAIZEN_ENVIRONMENT` | `development`, `testing` o `production` |
| `KAIZEN_SECRET_KEY` | Firma del almacenamiento de sesión; mínimo 32 caracteres |
| `KAIZEN_DATABASE_URL` | URL SQLAlchemy; MySQL obligatorio salvo testing |
| `KAIZEN_SESSION_HTTPS_ONLY` | Debe ser `true` en producción |
| `KAIZEN_SHOW_BROWSER` | Abre el navegador al iniciar |
| `KAIZEN_DEBUG` | Incluye trazas adicionales en errores de página |
| `KAIZEN_DB_ECHO` | Eco SQL de SQLAlchemy; no usar en producción |

---

## 12. Límites deliberados de esta entrega

- No hay API REST pública; NiceGUI gestiona la interacción.
- No hay sincronización bancaria ni procesamiento de pagos.
- Los reportes Excel/PDF se generan en memoria y se descargan; no se almacenan en disco.
- No hay tareas en segundo plano ni envío de correos.
- No hay caché distribuida; cada página abre su propia sesión de base de datos.
