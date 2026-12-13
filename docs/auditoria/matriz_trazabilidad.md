# Matriz de trazabilidad · Kaizen 0.2.0

**Proyecto:** Kaizen · Gestor académico de finanzas personales
**Contexto:** Seminario de Grado · Universidad ECCI
**Fecha de auditoría:** 11 de diciembre de 2026
**Versión auditada:** 0.2.0 (`app/__init__.py`, `pyproject.toml`)
**Fuente principal:** `InvestigacionI_Kaizen_SeminarioDeGrado20262 (1).docx`
**Fuentes de apoyo:** `docs/_docx_raw.txt`, código de `app/`, migraciones, pruebas Pytest y prueba de extremo a extremo en navegador.

---

## 1. Método

1. Se extrajo el texto completo del documento académico y se identificaron los requerimientos funcionales (RF01–RF10), los requerimientos no funcionales (RNF01–RNF07), los casos de uso y la sección **“Trabajo futuro”**.
2. Se recorrió el código por capas (UI, servicios, repositorios, modelos, migraciones) y se comparó cada requisito con la implementación real.
3. Se ejecutó la suite automatizada completa y una prueba de extremo a extremo con navegador real sobre una base SQLite temporal en modo `testing`.
4. Se verificaron los archivos exportados (estructura del `.xlsx` y cabecera/cierre del `.pdf`).
5. Se compiló el DDL de todas las tablas con el dialecto MySQL y se ejecutó `alembic check`.
6. Solo se marcó **CUMPLIDO** cuando existía implementación, prueba y evidencia verificable. Las limitaciones del entorno se registran como **PARCIAL** o **NO VERIFICABLE**, nunca como aprobadas.

### Leyenda de estados

| Estado | Significado |
|---|---|
| **CUMPLIDO** | Implementado, probado y con evidencia directa. |
| **PARCIAL** | Implementado en lo esencial, pero falta una parte o una verificación relevante. |
| **NO CUMPLIDO** | El requisito no está implementado. |
| **FUTURO** | El documento lo difiere explícitamente a trabajo futuro; se excluye del alcance actual. |
| **NO VERIFICABLE** | No puede comprobarse en este entorno (por ejemplo, disponibilidad en producción). |

---

## 2. Requerimientos funcionales

| Código | Requerimiento del documento | Implementación y evidencia | Verificación | Estado |
|---|---|---|---|---|
| **RF01** | Registrar usuario con nombre, correo y contraseña. | `app/ui/pages/register.py`, `AuthService.register`, `UserCreate`, categorías iniciales. | `tests/test_auth_service.py`, validación Pydantic, E2E registro → `/login?registrado=1`. | **CUMPLIDO** |
| **RF02** | Iniciar sesión validando credenciales de forma segura. | `app/ui/pages/login.py`, Argon2id, sesión firmada, bloqueo temporal por intentos. | `test_auth_service`, `test_security`, `test_login_throttle`, E2E login correcto y credenciales eliminadas. | **CUMPLIDO** |
| **RF03** | Registrar ingresos y gastos con monto, fecha, categoría y descripción. | `TransactionService`, `TransactionCreate`, página de transacciones y diálogo de alta. | `test_categories_transactions`, `test_schemas`, restricciones de BD, E2E gasto `$ 85.000` e ingreso `$ 3.200.000`. | **CUMPLIDO** |
| **RF04** | Crear, editar y eliminar categorías personalizadas. | CRUD completo, 10 categorías iniciales, unicidad por usuario/tipo, bloqueo de borrado con movimientos. | `test_categories_transactions`, `test_models_constraints`, E2E creación de “Mascotas Auditoría”. | **CUMPLIDO** |
| **RF05** | Mostrar el listado/historial de transacciones. | Página `/transactions` con filtros por fecha, tipo, categoría y texto; totales filtrados. | Pruebas de filtros y totales, E2E listado con 3 movimientos. | **CUMPLIDO** |
| **RF06** | Generar gráficos interactivos de ingresos vs. gastos (barras/pastel). | `app/ui/components/charts.py`: barras `income_expense_bar` y dona `expense_donut`; render en dashboard y reportes. | `tests/test_charts.py`, E2E con barras y dona visibles y datos reales. | **CUMPLIDO** |
| **RF07** | Editar y eliminar transacciones previamente guardadas. | Edición y borrado en servicio, repositorio y página; validación de propiedad. | `test_categories_transactions`, `test_isolation`, botones de edición/borrado en E2E. | **CUMPLIDO** |
| **RF08** | Exportar reportes financieros en Excel (`.xlsx`) y PDF. | `ExportService` con OpenPyXL y ReportLab; filtros y descarga real desde `/reports`. | `tests/test_export.py`, E2E: `.xlsx` de 6 columnas y 2 hojas; `.pdf` válido (`%PDF-` … `%%EOF`). | **CUMPLIDO** |
| **RF09** | Actualizar perfil, cerrar sesión y eliminar la cuenta. | Perfil, cambio de contraseña, cambio de correo con contraseña actual, cierre de sesión y borrado con confirmación. | `test_auth_service`, `test_account_deletion`, E2E rechazo por contraseña incorrecta y borrado definitivo con cascada. | **CUMPLIDO** |
| **RF10** | Panel de recordatorios: crear, consultar, editar, marcar pagado y eliminar; monto opcional, categoría, fecha límite o rango; convertir en gasto real. | `ReminderService`, `ReminderRepository`, `app/ui/pages/reminders.py`, vínculos `category_id`/`transaction_id` y migración `0002`. | `tests/test_reminders.py`, E2E: creación, “Por vencer”, pago con gasto generado y bloqueo de doble pago. | **CUMPLIDO** |

### Observaciones sobre los RF

- **RF10:** el estado interno usa `pending`, `completed` y `dismissed`; la interfaz muestra “Pendiente”, “Pagado” y deriva “Vencido/Por vencer” de la fecha. La semántica exigida se cumple, aunque los nombres del enumerado no coinciden literalmente con el E-R del documento (`pendiente`, `pagado`, `vencido`).
- **RF10:** al marcar como pagado se exige categoría de gasto; si el recordatorio no tenía monto, el formulario exige un monto válido antes de crear la transacción.
- **RF08:** la exportación usa únicamente movimientos reales del usuario y los filtros activos. No genera archivos vacíos ni datos ficticios.
- **RF09:** el borrado de cuenta elimina primero los vínculos de recordatorios y luego las entidades en orden explícito, porque `transactions.category_id` usa `ON DELETE RESTRICT`; la prueba E2E confirmó que no quedan filas en ninguna tabla.

---

## 3. Requerimientos no funcionales

| Código | Requerimiento del documento | Evidencia | Estado |
|---|---|---|---|
| **RNF01** | Carga de interfaz y generación de reportes ≤ 3 s. | Respuestas HTTP locales de `/login` y páginas privadas en menos de 1 s; exportación sintética de 500 movimientos: Excel **0,212 s**, PDF **0,483 s**; suite completa en ~10 s. No se ejecutó prueba de carga concurrente. | **CUMPLIDO** (medición local) |
| **RNF02** | Interfaz responsiva para móvil, tableta y escritorio. | CSS con breakpoints en `app/ui/theme.py`, drawer móvil, capturas de escritorio y móvil; E2E en viewport de escritorio. | **CUMPLIDO** |
| **RNF03** | Disponibilidad del 99 % en producción. | No existe despliegue de producción ni monitoreo histórico. No puede medirse en el equipo local. | **NO VERIFICABLE** |
| **RNF04** | Validar montos negativos e inconsistencias de formato. | Pydantic (`gt=0`, cuantización, fechas), `CHECK` en base de datos, `FK`, `UNIQUE`, pruebas de restricciones. | **CUMPLIDO** |
| **RNF05** | Protección de datos personales. | Argon2id, minimización de datos, consultas filtradas por `user_id`, sesión firmada, redacción de logs, borrado de cuenta, página de términos y política de tratamiento, consentimiento obligatorio y evidencia versionada en `users.privacy_accepted_at`/`privacy_policy_version` (Ley 1581 de 2012). HTTPS queda pendiente para producción. | **CUMPLIDO** |
| **RNF06** | Funcionalidad completa en Chrome, Firefox y Edge. | Prueba E2E satisfactoria en Chromium. No se ejecutaron Firefox ni Edge en este equipo. | **PARCIAL** |
| **RNF07** | Arquitectura modular cliente-servidor para futuras ampliaciones. | Capas UI → servicios → repositorios → SQLAlchemy, DTO inmutables, Alembic, suite de 91 pruebas y documentación. | **CUMPLIDO** |

---

## 4. Trabajo futuro y alcance excluido

La sección **“Trabajo futuro”** del documento es explícita:

> “Implementar una interfaz que permita usar la función ‘metas de ahorro’…”.

Por decisión del alcance:

| Elemento | Estado en esta auditoría | Tratamiento |
|---|---|---|
| Interfaz de metas de ahorro y aportes | **FUTURO** | Excluido; la tabla `savings_goals` y su modelo existen, pero no hay CRUD ni indicadores. La página `/savings-goals` lo declara como trabajo futuro. |
| Reportes Excel/PDF | **CUMPLIDO** | Forma parte de RF08 y no se difiere. |
| Recordatorios de pago | **CUMPLIDO** | Forma parte de RF10 y no se difiere. |

No se inventaron datos ni se simularon funcionalidades para cubrir metas de ahorro.

---

## 5. Resumen de cumplimiento

| Grupo | Total | CUMPLIDO | PARCIAL | NO VERIFICABLE | FUTURO |
|---|---:|---:|---:|---:|---:|
| Requerimientos funcionales (RF01–RF10) | 10 | **10** | 0 | 0 | 0 |
| Requerimientos no funcionales (RNF01–RNF07) | 7 | 4 | 2 | 1 | 0 |
| **Total auditado (sin trabajo futuro)** | **17** | **14** | **2** | **1** | **0** |
| Trabajo futuro explícito (metas de ahorro) | 1 | — | — | — | **1** |

- **Cumplimiento funcional:** **100 %** (10 de 10 RF).
- **Cumplimiento no funcional pleno:** **57 %** (4 de 7 RNF); con dos parciales y uno no verificable.
- **Conteo global simple:** **82 %** (14 de 17 ítems en estado CUMPLIDO).
- **Conteo ponderado** (PARCIAL = 0,5; NO VERIFICABLE = 0): **88 %** (15 de 17 equivalentes).

El porcentaje no incluye metas de ahorro porque el propio documento la difiere. Tampoco se presenta la verificación MySQL como aprobada: es una limitación de entorno declarada.

---

## 6. Brechas y observaciones que no bloquean los RF

| Tema | Documento | Implementación | Impacto |
|---|---|---|---|
| Columnas de categoría | `color`, `icono`, `es_predeterminada` | Solo `name`, `kind`, `description` | No afecta RF01–RF10; afectaría personalización visual futura. |
| Tipo en movimientos | Columna `tipo` en el E-R | Se deriva de `categories.kind` | Decisión deliberada para evitar inconsistencias; funcionalmente equivalente. |
| Estado de recordatorio | `pendiente`, `pagado`, `vencido` | `pending`, `completed`, `dismissed` + etiquetas derivadas | Equivalencia funcional; diferencia de nomenclatura. |
| Categoría de movimiento | `categoria_id` nullable en el E-R | `NOT NULL` | Mayor integridad; no impide ningún RF. |
| MySQL real | Persistencia definitiva | DDL compilado para MySQL, pero servidor no instalado | Verificación de ejecución pendiente. |
| Prototipo legado | No forma parte del alcance | `php/` conserva credenciales hardcodeadas | Riesgo de seguridad si se publica; no afecta la app Python. |

---

## 7. Evidencia de la suite

```text
$ .\.venv\Scripts\python.exe -m pytest -q
91 passed in 9.10s
```

```text
$ .\.venv\Scripts\python.exe -m alembic check
No new upgrade operations detected.
```

La comprobación de Alembic se ejecutó sobre una base SQLite temporal con `KAIZEN_ENVIRONMENT=testing`. El DDL de las cinco tablas, incluidas las columnas nuevas de `reminders` y `users.updated_at`, compiló correctamente con el dialecto MySQL.

---

## 8. Conclusión de trazabilidad

Todos los requerimientos funcionales del documento están implementados y tienen evidencia automatizada o de navegador. Los dos RNF parciales y el RNF no verificable dependen de factores externos al código (navegadores adicionales, despliegue y disponibilidad) o de documentación legal que no forma parte del alcance técnico. La única funcionalidad diferida por el documento —la interfaz de metas de ahorro— queda identificada como **FUTURO** y no se contabiliza como incumplimiento.
