# Modelo de datos de Kaizen

Persistencia definitiva: **MySQL 8.x/MariaDB 10.x**, charset `utf8mb4`, collation `utf8mb4_unicode_ci`. El esquema se construye con las migraciones `0001_initial.py`, `0002_reminder_payment_links.py` y `0003_privacy_consent.py`.

---

## 1. Diagrama de relaciones

```text
users (1) ────< categories (N)
  │                  │
  │                  └────< transactions (N)
  │
  ├────< transactions (N)
  ├────< savings_goals (N)
  └────< reminders (N)
```

Todas las relaciones usan `ON DELETE CASCADE` desde `users`, salvo `transactions.category_id`, que usa `ON DELETE RESTRICT` para impedir borrar una categoría con movimientos.

---

## 2. `users`

| Columna | Tipo | Restricciones |
|---|---|---|
| `id` | `INT` | PK, autoincremental |
| `full_name` | `VARCHAR(120)` | NOT NULL |
| `email` | `VARCHAR(255)` | NOT NULL, índice único `ix_users_email` |
| `password_hash` | `VARCHAR(255)` | NOT NULL; Argon2id |
| `is_active` | `BOOLEAN` | NOT NULL, por defecto `true` |
| `created_at` | `DATETIME` | NOT NULL, UTC sin zona |
| `updated_at` | `DATETIME` | NULL; se actualiza al editar el perfil (migración `0002`) |
| `privacy_accepted_at` | `DATETIME` | NULL; fecha UTC de aceptación de la política (migración `0003`) |
| `privacy_policy_version` | `VARCHAR(20)` | NULL; versión de la política aceptada (migración `0003`) |

El correo se normaliza a minúsculas en la capa de aplicación antes de guardar o buscar. Las nuevas cuentas solo se crean si `privacy_accepted_at` y `privacy_policy_version` quedan registrados; los usuarios anteriores a la migración no se consideran aceptantes.

---

## 3. `categories`

| Columna | Tipo | Restricciones |
|---|---|---|
| `id` | `INT` | PK |
| `user_id` | `INT` | FK `users.id`, NOT NULL, CASCADE |
| `name` | `VARCHAR(80)` | NOT NULL |
| `kind` | `VARCHAR(16)` | NOT NULL, `CHECK kind IN ('income','expense')` |
| `description` | `VARCHAR(255)` | NULL |
| `created_at` | `DATETIME` | NOT NULL |

Restricciones e índices:

- `uq_categories_user_name_kind (user_id, name, kind)`: evita duplicados por usuario y tipo. La comparación de duplicados en el servicio es insensible a mayúsculas; MySQL con `utf8mb4_unicode_ci` también lo es.
- `ix_categories_user_kind (user_id, kind)`.
- El tipo (`income`/`expense`) es parte de la categoría, no de la transacción.
- El E-R del documento propone `color`, `icono` y `es_predeterminada`; no se implementaron porque ningún RF los exige. Quedan como mejora visual futura.

### Categorías iniciales

Al registrar una cuenta se crean, sin montos ni movimientos:

| Ingresos | Gastos |
|---|---|
| Salario | Alimentación |
| Otros ingresos | Vivienda |
| | Transporte |
| | Servicios |
| | Salud |
| | Educación |
| | Ocio |
| | Otros gastos |

Son editables y eliminables. Representan configuración inicial, no datos financieros ficticios.

---

## 4. `transactions`

| Columna | Tipo | Restricciones |
|---|---|---|
| `id` | `INT` | PK |
| `user_id` | `INT` | FK `users.id`, NOT NULL, CASCADE |
| `category_id` | `INT` | FK `categories.id`, NOT NULL, RESTRICT |
| `amount` | `NUMERIC(14,2)` | NOT NULL, `CHECK amount > 0` |
| `occurred_on` | `DATE` | NOT NULL |
| `description` | `VARCHAR(255)` | NOT NULL |
| `created_at` | `DATETIME` | NOT NULL |
| `updated_at` | `DATETIME` | NOT NULL, actualizado en cada cambio |

Índices:

- `ix_transactions_user_occurred_on (user_id, occurred_on)` para historial y dashboard.
- `ix_transactions_category_id (category_id)` para integridad y conteos.

### Tipo derivado

`transactions` **no** guarda una columna `kind`. El tipo se deriva de `categories.kind` mediante `JOIN`. Esto evita inconsistencias como un gasto asociado a una categoría de ingreso.

Al crear o editar, el servicio valida:

```python
if payload.kind is not None and payload.kind != category.kind:
    raise ConflictError("El tipo del movimiento no coincide con la categoría.")
```

---

## 5. `savings_goals` (modelo listo, trabajo futuro)

| Columna | Tipo | Restricciones |
|---|---|---|
| `id` | `INT` | PK |
| `user_id` | `INT` | FK `users.id`, CASCADE |
| `name` | `VARCHAR(120)` | NOT NULL |
| `description` | `VARCHAR(500)` | NULL |
| `target_amount` | `NUMERIC(14,2)` | NOT NULL, `> 0` |
| `accumulated_amount` | `NUMERIC(14,2)` | NOT NULL, `>= 0`, por defecto `0.00` |
| `start_date` | `DATE` | NOT NULL |
| `deadline` | `DATE` | NULL |
| `status` | `VARCHAR(16)` | `active`, `completed`, `cancelled` |
| `created_at` | `DATETIME` | NOT NULL |

Índice `ix_goals_user_status (user_id, status)`.

La tabla existe desde la migración inicial, pero el CRUD y los indicadores no forman parte de esta entrega. El documento académico difiere explícitamente la interfaz de metas de ahorro a “Trabajo futuro”; por eso no se contabiliza como incumplimiento.

---

## 6. `reminders` (RF10 implementado)

| Columna | Tipo | Restricciones |
|---|---|---|
| `id` | `INT` | PK |
| `user_id` | `INT` | FK `users.id`, CASCADE |
| `category_id` | `INT` | FK `categories.id`, NULL, `ON DELETE SET NULL` |
| `transaction_id` | `INT` | FK `transactions.id`, NULL, `UNIQUE`, `ON DELETE SET NULL` |
| `title` | `VARCHAR(120)` | NOT NULL |
| `description` | `VARCHAR(500)` | NULL |
| `amount` | `NUMERIC(14,2)` | NULL, `CHECK amount IS NULL OR amount > 0` |
| `start_date` | `DATE` | NULL; inicio opcional del rango de pago |
| `due_date` | `DATE` | NOT NULL; fecha límite |
| `status` | `VARCHAR(16)` | `pending`, `completed`, `dismissed` |
| `created_at` | `DATETIME` | NOT NULL |

Índices:

- `ix_reminders_user_due_date (user_id, due_date)`.
- `ix_reminders_user_status (user_id, status)`.
- `uq_reminders_transaction_id (transaction_id)`: impide que dos recordatorios apunten al mismo gasto.

### Ciclo de vida

1. El recordatorio nace en `pending`.
2. Al marcar pagado se exige monto y categoría de gasto; se crea una transacción real, se guarda `transaction_id` y el estado pasa a `completed`.
3. La interfaz deriva “Vencido” o “Por vencer” comparando `due_date` con la fecha actual.
4. Si se elimina el recordatorio pagado, el gasto **se conserva** y `transaction_id` queda en `NULL`.
5. Si se elimina la cuenta, `AuthService` borra primero los vínculos y luego las entidades en orden explícito, evitando el `RESTRICT` de `transactions.category_id`.

---

## 7. Decisiones de tipos

### Dinero

- `NUMERIC(14,2)` / `Decimal` en Python.
- Nunca `FLOAT`, para evitar errores de redondeo.
- El servicio cuantiza a dos decimales con `Decimal("0.01")`.
- La validación Pydantic exige `> 0`, máximo 14 dígitos y 2 decimales.
- El formato de presentación usa separador de miles `.` y decimal `,` para COP.

### Fechas

- `occurred_on` es una fecha civil (`DATE`), no un instante.
- `created_at` y `updated_at` son `DATETIME` en UTC sin `tzinfo`, por compatibilidad con MySQL.
- El dashboard usa la fecha civil del servidor; no hay zona horaria por usuario.

### Enumeraciones

- `TransactionType`: `income`, `expense`.
- `GoalStatus`: `active`, `completed`, `cancelled`.
- `ReminderStatus`: `pending`, `completed`, `dismissed`.

Se persisten como cadenas controladas, no como `ENUM` nativo de MySQL, para facilitar migraciones y pruebas.

Equivalencias con el documento:

| Documento | Implementación | Etiqueta de interfaz |
|---|---|---|
| `pendiente` | `pending` | Pendiente / Por vencer / Vencido |
| `pagado` | `completed` | Pagado |
| `vencido` (derivado) | `pending` con `due_date` pasada | Vencido |
| — | `dismissed` | Omitido (reservado) |

El estado “vencido” no se almacena: se deriva de la fecha para que no quede obsoleto al pasar el tiempo.

---

## 8. Integridad y borrado

| Acción | Efecto |
|---|---|
| Borrar usuario | Orden explícito en `AuthService`: vínculos de recordatorios → recordatorios → transacciones → categorías → usuario |
| Borrar categoría con movimientos | RESTRICT en BD + `ConflictError` en servicio |
| Borrar categoría sin movimientos | Permitido |
| Borrar categoría asociada a un recordatorio | `category_id` queda en `NULL` (`SET NULL`) |
| Borrar recordatorio pagado | El gasto se conserva; `transaction_id` queda en `NULL` |
| Cambiar tipo de categoría con movimientos | Bloqueado por el servicio |
| Insertar monto ≤ 0 | Rechazado por Pydantic y por `CHECK` |
| Insertar categoría duplicada | Rechazado por `UNIQUE` y por servicio |
| Insertar transacción con categoría inexistente | Rechazado por FK |
| Marcar pagado dos veces | Rechazado por estado y por prueba de servicio |

Las pruebas `tests/test_models_constraints.py` insertan datos inválidos directamente para comprobar que la base de datos también rechaza lo que el servicio ya valida.

---

## 9. Migración y verificación

Comandos:

```powershell
.\.venv\Scripts\python.exe -m alembic upgrade head
.\.venv\Scripts\python.exe -m alembic current
.\.venv\Scripts\python.exe -m alembic check
```

En este equipo las migraciones `0001`, `0002` y `0003` se aplicaron sobre MariaDB 10.11 de XAMPP. La base `kaizen` quedó con el esquema actualizado y sin datos. Las pruebas automatizadas usan SQLite temporal con `KAIZEN_ENVIRONMENT=testing`.

### Diferencias deliberadas frente al E-R del documento

| E-R | Implementación | Motivo |
|---|---|---|
| `categorias.color/icono/es_predeterminada` | No existen | Ningún RF los exige; mejora visual futura. |
| `movimientos.tipo` | Se deriva de `categories.kind` | Evita contradicciones entre movimiento y categoría. |
| `movimientos.categoria_id` nullable | `NOT NULL` | Todo movimiento debe estar clasificado. |
| `recordatorios.estado` con `vencido` | `pending` + fecha | El vencimiento se calcula y no se desactualiza. |
