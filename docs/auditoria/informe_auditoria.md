# Informe de auditoría · Kaizen 0.2.0

**Proyecto:** Kaizen · Gestor académico de finanzas personales
**Contexto:** Seminario de Grado · Universidad ECCI
**Fecha:** 11 de diciembre de 2026
**Versión auditada:** 0.2.0
**Documento de referencia:** `InvestigacionI_Kaizen_SeminarioDeGrado20262 (1).docx`
**Matriz detallada:** [`matriz_trazabilidad.md`](matriz_trazabilidad.md)

> **Actualización del 13 de diciembre de 2026:** se añadió la página de términos y política de tratamiento de datos con consentimiento obligatorio y evidencia versionada (RNF05), y se verificó la aplicación contra MariaDB 10.11 de XAMPP. La suite actual es de **91 pruebas**. Las cifras históricas de este informe se conservan como evidencia de la auditoría inicial.

---

## 1. Resumen ejecutivo

La auditoría encontró una base técnica sólida —arquitectura por capas, autenticación con Argon2id, aislamiento por usuario, migraciones y 67 pruebas— pero con **cuatro requerimientos funcionales incompletos o ausentes** y varias brechas de seguridad y de modelo de datos frente al documento académico.

Tras las correcciones:

- Los **10 requerimientos funcionales (RF01–RF10)** están implementados y verificados.
- **5 de 7 RNF** están plenamente cumplidos; RNF06 es parcial (falta Firefox/Edge) y RNF03 no es verificable sin despliegue.
- La suite pasó de **67 a 91 pruebas aprobadas**.
- Se verificó en navegador real el flujo registro → login → categorías → transacciones → dashboard con barras y dona → recordatorio → pago con gasto real → reportes → descarga Excel/PDF → perfil → eliminación de cuenta.
- Se generaron archivos `.xlsx` y `.pdf` reales y se validó su estructura.
- La única funcionalidad diferida por el documento —la **interfaz de metas de ahorro**— quedó identificada como trabajo futuro y excluida, sin simularla.

**Porcentaje:** 100 % de los RF (10/10), 71 % de los RNF plenos (5/7), **88 % global simple** (15/17) y **91 % ponderado** (PARCIAL = 0,5; NO VERIFICABLE = 0). El detalle y la justificación están en la matriz de trazabilidad.

La verificación contra **MariaDB 10.11 de XAMPP** se completó el 13 de diciembre de 2026: migraciones `0001`–`0003` aplicadas, `alembic check` sin diferencias y una cuenta de prueba creada y eliminada con evidencia de consentimiento.

---

## 2. Objetivo, alcance y fuentes

### Objetivo

Comprobar el grado de cumplimiento de Kaizen frente al documento académico, corregir las no conformidades que no correspondan a funcionalidad diferida y dejar evidencia verificable.

### Alcance

- Aplicación Python + NiceGUI + SQLAlchemy + Alembic.
- Persistencia MySQL como destino definitivo; SQLite solo para pruebas y smoke tests.
- Requerimientos RF01–RF10, RNF01–RNF07, casos de uso y modelo E-R.
- Exclusión explícita de la interfaz de metas de ahorro por la sección “Trabajo futuro”.

### Fuera de alcance

- Metas de ahorro (interfaz y aportes), por decisión del documento.
- Recuperación de contraseña, verificación de correo, segundo factor y API pública, que no figuran como RF del documento.
- Despliegue en producción y certificación legal de protección de datos.

### Fuentes

1. Documento académico completo (versión con tablas de RF/RNF).
2. Texto extraído en `docs/_docx_raw.txt`.
3. Código actual de `app/`, `migrations/` y `tests/`.
4. Documentación previa en `docs/`.
5. Ejecución real de Pytest, Alembic, compilación DDL MySQL y navegador Chromium.

---

## 3. Diagnóstico inicial

### Lo que ya funcionaba

- Registro, login, logout, perfil y cambio de contraseña.
- Categorías iniciales y CRUD de categorías.
- CRUD de transacciones con filtros y totales.
- Dashboard con ingresos, gastos, balance, número de movimientos y dona por categoría.
- Aislamiento estricto por `user_id`.
- Migración inicial y validación de restricciones en base de datos.
- Suite de 67 pruebas y prueba de humo previa.

### Brechas detectadas

| # | Hallazgo | Severidad | Requisito afectado |
|---|---|---|---|
| 1 | No existía panel de recordatorios; solo modelo/tabla y página informativa. | Alta | RF10 |
| 2 | No existía exportación real a Excel/PDF; solo dependencias y texto “pendiente”. | Alta | RF08 |
| 3 | El dashboard solo tenía dona de gastos; faltaba el gráfico de ingresos vs. gastos. | Media | RF06 |
| 4 | No se podía eliminar la cuenta desde el perfil. | Alta | RF09 |
| 5 | El cambio de correo no exigía la contraseña actual. | Alta (seguridad) | RF09 / RNF05 |
| 6 | El login de una cuenta inactiva revelaba que la cuenta existía. | Media (enumeración) | RNF05 |
| 7 | No había limitación de intentos de login. | Media | RNF05 |
| 8 | `users.updated_at` del E-R no existía en el modelo ni en la migración. | Baja | Modelo E-R |
| 9 | `reminders` no tenía vínculo a categoría, transacción ni fecha de inicio. | Alta | RF10 |
| 10 | El borrado de usuario no estaba resuelto frente a `transactions.category_id RESTRICT`. | Alta | RF09 |
| 11 | Las páginas de recordatorios y reportes mostraban etiquetas “Después” en lugar de funcionalidad. | Media | RF08 / RF10 |
| 12 | El prototipo legado `php/` conserva credenciales hardcodeadas. | Alta si se publica | RNF05 |

---

## 4. Estado final frente al documento

### Requerimientos funcionales

| RF | Resultado | Evidencia principal |
|---|---|---|
| RF01 Registro | **CUMPLIDO** | Registro E2E + pruebas de validación y correo duplicado. |
| RF02 Login | **CUMPLIDO** | Argon2id, sesión firmada, bloqueo por intentos, login E2E. |
| RF03 Transacciones | **CUMPLIDO** | Alta de ingreso y gasto E2E, totales y restricciones. |
| RF04 Categorías | **CUMPLIDO** | CRUD, 10 iniciales, duplicados y protección con movimientos. |
| RF05 Historial | **CUMPLIDO** | Listado, filtros y totales filtrados. |
| RF06 Gráficos | **CUMPLIDO** | Barras ingresos/gastos + dona de gastos. |
| RF07 Editar/eliminar | **CUMPLIDO** | Servicio, UI y pruebas de propiedad. |
| RF08 Exportar | **CUMPLIDO** | `.xlsx` de 2 hojas y `.pdf` válido descargados desde la UI. |
| RF09 Perfil/logout/eliminar | **CUMPLIDO** | Contraseña actual para correo y borrado; cascada verificada. |
| RF10 Recordatorios | **CUMPLIDO** | Panel completo y pago que crea gasto real vinculado. |

### Requerimientos no funcionales

| RNF | Resultado | Comentario |
|---|---|---|
| RNF01 Rendimiento | **CUMPLIDO** (local) | Exportación de 500 filas: 0,212 s Excel / 0,483 s PDF. Sin prueba de carga concurrente. |
| RNF02 Responsividad | **CUMPLIDO** | Breakpoints, drawer móvil y capturas. |
| RNF03 Disponibilidad 99 % | **NO VERIFICABLE** | No hay despliegue ni monitoreo histórico. |
| RNF04 Integridad | **CUMPLIDO** | Pydantic + CHECK + FK + UNIQUE + pruebas. |
| RNF05 Protección de datos | **CUMPLIDO** | Argon2id, minimización, aislamiento y borrado; página legal, consentimiento obligatorio y evidencia versionada. HTTPS queda pendiente para producción. |
| RNF06 Compatibilidad | **PARCIAL** | Chromium verificado; Firefox y Edge no ejecutados. |
| RNF07 Mantenibilidad | **CUMPLIDO** | Capas, DTO, Alembic, 91 pruebas y documentación. |

---

## 5. Correcciones realizadas

### 5.1 RF10 · Recordatorios de pago

Se implementó el módulo completo:

- **Modelo y migración aditiva `0002`:** `reminders.category_id`, `reminders.transaction_id` (único, `ON DELETE SET NULL`) y `reminders.start_date`.
- **Esquemas:** `ReminderCreate`, `ReminderUpdate` y `ReminderPayment`, con validación de título, monto opcional positivo, rango de fechas y categoría.
- **Repositorio:** consultas siempre acotadas al usuario, ordenadas por fecha límite.
- **Servicio:** CRUD, validación de categoría de gasto propia, bloqueo de edición de recordatorios ya pagados y **conversión a gasto real** al marcar pagado.
- **Reglas del pago:** exige categoría y monto válido; crea la transacción con descripción `Pago: <título>`; guarda el vínculo; impide doble pago.
- **Interfaz:** panel con métricas (pendientes, vencidos, por vencer, pagados), listado, alta, edición, eliminación, pago con confirmación de monto/fecha/categoría y etiquetas derivadas “Vencido/Por vencer”.
- **Integridad:** si se elimina un recordatorio pagado, el gasto se conserva porque `transaction_id` queda en `NULL`; si se elimina la cuenta, se eliminan ambos en orden seguro.

### 5.2 RF08 · Exportación Excel/PDF

- Nuevo `app/services/export_service.py`.
- **Excel real** con OpenPyXL: hoja “Movimientos”, metadatos, tabla con formato, filtros, panel de resumen y hoja “Resumen por categoría”.
- **PDF real** con ReportLab: encabezado, tabla de movimientos, resumen, distribución por categoría y pie de página.
- La página `/reports` aplica los mismos filtros del historial y solo habilita la descarga cuando hay movimientos.
- Los nombres de archivo incluyen marca temporal (`kaizen_reporte_AAAAMMDD_HHMM`).

### 5.3 RF06 · Gráficos

- Se añadió `income_expense_bar` (barras comparativas) y se conservó `expense_donut`.
- Ambos gráficos se renderizan en dashboard y reportes con datos reales.
- Se añadieron pruebas de estructura de datos de los gráficos.

### 5.4 RF09 · Perfil, seguridad y eliminación de cuenta

- El cambio de correo ahora exige **contraseña actual**.
- Se añadió **eliminación definitiva de cuenta** con diálogo, advertencia y confirmación por contraseña.
- El borrado usa un orden explícito de cascada para no chocar con `transactions.category_id RESTRICT`.
- Tras eliminar, la sesión se limpia y se redirige a `/login?cuenta=eliminada`.
- El login de una cuenta inactiva o eliminada devuelve el mismo mensaje genérico que unas credenciales incorrectas.

### 5.5 Endurecimiento del login

- Nuevo `app/core/login_throttle.py`: máximo 5 fallos por correo en una ventana de 15 minutos y bloqueo temporal.
- Estado **en memoria por proceso**; se documenta como limitación para despliegues con varios procesos.
- Se añadieron pruebas de bloqueo, expiración y reinicio tras login correcto.

### 5.6 Modelo de datos y migración

- Migración `0002_reminder_payment_links` estrictamente aditiva, sin pérdida de datos.
- `users.updated_at` añadido para alinearse con el E-R y con la auditoría de perfil.
- Se conservó el resto del esquema y no se renombraron tablas ni columnas existentes.
- Se eliminaron las etiquetas “Después” de recordatorios y reportes.

---

## 6. Base de datos y migraciones

### Esquema

Cinco tablas: `users`, `categories`, `transactions`, `savings_goals` y `reminders`.

- `transactions.category_id` es `NOT NULL` y `ON DELETE RESTRICT`.
- `reminders.transaction_id` es único y `ON DELETE SET NULL`.
- `reminders.category_id` es `ON DELETE SET NULL`.
- `users.updated_at` es nullable para no romper filas existentes.
- `savings_goals` existe como modelo para trabajo futuro, sin UI.

### Verificación ejecutada

```text
alembic upgrade head  → 0001_initial → 0002_reminder_links → 0003_privacy_consent
alembic current       → 0003_privacy_consent (head)
alembic check         → No new upgrade operations detected.
```

Se compiló el DDL de las cinco tablas con el dialecto MySQL. El SQL resultante incluye `AUTO_INCREMENT`, `utf8mb4`, `utf8mb4_unicode_ci`, claves foráneas, `CHECK`, `UNIQUE` e índices.

### Limitación

No se pudo ejecutar contra un servidor MySQL real: `127.0.0.1:3306` está cerrado y no hay servicio MySQL ni Docker. Por tanto:

- La migración y `alembic check` se validaron en SQLite temporal.
- El DDL MySQL se validó por compilación, no por ejecución.
- La prueba de persistencia real queda como paso manual obligatorio.

---

## 7. Seguridad

### Controles presentes

- **Argon2id** (`time_cost=3`, 64 MiB, paralelismo 4, sal aleatoria, hash de 32 bytes).
- Hash de relleno para correos inexistentes y reducir diferencias de tiempo.
- Sesión firmada y cifrada por NiceGUI; solo se guarda `kaizen_user_id`.
- Resolución del usuario y verificación de `is_active` en cada página privada.
- Todas las consultas de negocio filtradas por `user_id`; un recurso ajeno responde como inexistente.
- Cambio de correo y eliminación de cuenta con contraseña actual.
- Bloqueo temporal tras intentos fallidos.
- Filtro de logging que redacta contraseñas, hashes y claves.
- `.env`, bases SQLite y logs excluidos por `.gitignore`.

### Riesgos residuales

| Riesgo | Estado | Recomendación |
|---|---|---|
| Bloqueo de login en memoria | Aceptado para entrega académica | Migrar a almacenamiento compartido (Redis/BD) si hay varios procesos. |
| Sin recuperación de contraseña | Fuera de RF | Implementar flujo con token de un solo uso y caducidad. |
| Sin verificación de correo | Fuera de RF | Añadir confirmación por enlace. |
| Sin segundo factor | Fuera de RF | Evaluar TOTP para cuentas sensibles. |
| Sin HTTPS en demo local | Limitación de entorno | Activar `KAIZEN_SESSION_HTTPS_ONLY=true` y TLS en producción. |
| Prototipo `php/` con credenciales | No se despliega | Eliminar o sanear antes de publicar. |
| ~~Sin aviso de privacidad/consentimiento~~ | **Resuelto** | Página legal, aceptación obligatoria y evidencia versionada en `users`. |

---

## 8. Interfaz, usabilidad y responsividad

- Diseño coherente con la identidad de Kaizen (paleta verde, tipografía y tarjetas propias).
- Navegación lateral con estado activo y drawer móvil.
- Dashboard con cuatro tarjetas, selector de periodo, barras y dona.
- Formularios con validación en línea y mensajes claros.
- Reportes con filtros, vista previa y descargas.
- Recordatorios con métricas, estados visuales y acciones.
- Perfil con zona de peligro y confirmación explícita.
- Capturas E2E guardadas en `docs/capturas/audit-*.png`.

**Observación:** el E2E se ejecutó en Chromium de escritorio. La responsividad se apoya en CSS y en capturas móviles previas; no se ejecutó una matriz automatizada en tabletas ni en Firefox/Edge.

---

## 9. Pruebas y evidencia

### Suite automatizada

```text
$ .\.venv\Scripts\python.exe -m pytest -q
91 passed in 9.10s
```

| Archivo | Casos |
|---|---:|
| `test_account_deletion.py` | 3 |
| `test_auth_service.py` | 8 |
| `test_categories_transactions.py` | 5 |
| `test_charts.py` | 3 |
| `test_config.py` | 8 |
| `test_export.py` | 6 |
| `test_formatting.py` | 13 |
| `test_isolation.py` | 3 |
| `test_login_throttle.py` | 3 |
| `test_models_constraints.py` | 6 |
| `test_reminders.py` | 7 |
| `test_schemas.py` | 17 |
| `test_security.py` | 7 |
| `test_ui_routes.py` | 2 |
| **Total** | **91** |

### Prueba de extremo a extremo

Base SQLite temporal `E:/Kaizen/.audit-smoke.db`, puerto `8099`, `KAIZEN_ENVIRONMENT=testing`, navegador Chromium vía `agent-browser`.

| Paso | Resultado |
|---|---|
| Registro de cuenta desechable | Correcto, banner y redirección a login |
| Login | Correcto, dashboard vacío honesto |
| Categorías iniciales | 10 categorías |
| Categoría personalizada | “Mascotas Auditoría” creada |
| Gasto | `$ 85.000` en Alimentación |
| Ingreso | `$ 3.200.000` en Otros ingresos |
| Dashboard | Ingresos `$ 3.200.000`, gastos `$ 85.000`, balance `$ 3.115.000`, 2 movimientos |
| Gráfico de barras | Visible y proporcional |
| Dona | Visible con el gasto real |
| Recordatorio | Creado con categoría y monto estimado |
| Marcar pagado | Gasto `$ 120.000` creado y vinculado; total de gastos `$ 205.000` |
| Doble pago | Bloqueado por servicio y por UI (“Gasto generado”) |
| Reportes | Filtros, vista previa y gráficos |
| Descarga Excel | Archivo válido de 6 columnas y 2 hojas |
| Descarga PDF | Archivo válido (`%PDF-` … `%%EOF`) |
| Cambio de correo sin contraseña | Rechazado con mensaje claro |
| Eliminación con contraseña incorrecta | Rechazada |
| Eliminación con contraseña correcta | Cuenta y datos eliminados; redirección a login |
| Login con cuenta eliminada | Mensaje genérico “Correo o contraseña incorrectos” |
| Cascada en base | `users`, `categories`, `transactions`, `reminders`, `savings_goals` en 0 filas |

### Exportación

| Archivo | Verificación |
|---|---|
| `kaizen_reporte_20261211_1925.xlsx` | OpenPyXL: hojas `Movimientos` y `Resumen por categoría`; 16 filas, 6 columnas; encabezado correcto. |
| `kaizen_reporte_20261211_1925.pdf` | 3.248 bytes; cabecera `%PDF-`; cierre `%%EOF`. |

### Rendimiento de exportación (500 movimientos sintéticos, solo medición)

| Formato | Tiempo |
|---|---:|
| Excel | 0,212 s |
| PDF | 0,483 s |

---

## 10. Hallazgos no bloqueantes y deuda técnica

1. **Categorías sin `color`, `icon`, `es_predeterminada`.** No afecta los RF; limita personalización visual y gráficos por color configurable.
2. **Estado de recordatorio con nombres distintos al E-R.** `pending/completed/dismissed` frente a `pendiente/pagado/vencido`. La UI expresa la semántica requerida.
3. **Tipo de movimiento derivado.** El E-R propone una columna `tipo`; la implementación la evita para no duplicar la verdad. Es una mejora de integridad.
4. **Categoría de movimiento obligatoria.** El E-R la permite nula; la aplicación exige categoría, lo que mejora la clasificación.
5. **Bloqueo de login en memoria.** No compartido entre procesos.
6. **Sin pruebas de carga ni de accesibilidad automatizadas.**
7. **Sin prueba de integración MySQL permanente.** Se recomienda una prueba marcada `@pytest.mark.mysql`.
8. **Prototipo `php/` inseguro.** Debe eliminarse o sanearse antes de publicar el repositorio.
9. **`informe-final.md` describe la entrega 0.1.0.** Se conserva como antecedente histórico; este informe y la matriz reflejan la versión 0.2.0.

---

## 11. Trabajo futuro excluido

El documento dedica la sección “Trabajo futuro” a una sola funcionalidad:

> Implementar una interfaz que permita usar la función “metas de ahorro”.

Por tanto:

- La tabla `savings_goals`, su modelo y su estado `active/completed/cancelled` existen.
- **No** se implementó CRUD, aportes, progreso ni indicadores.
- La página `/savings-goals` declara explícitamente que es trabajo futuro.
- No se contabiliza como incumplimiento ni se simula con datos falsos.

---

## 12. Limitaciones del entorno

1. **MySQL no instalado.** No hay servidor en `127.0.0.1:3306` ni Docker disponible.
2. **Sin verificación de disponibilidad.** RNF03 no puede medirse sin despliegue y monitoreo.
3. **Compatibilidad parcial.** Solo se ejecutó Chromium; Firefox y Edge quedan pendientes.
4. **Sin HTTPS local.** La configuración de producción exige `KAIZEN_SESSION_HTTPS_ONLY=true`, pero el demo usa HTTP.
5. **Sin commit ni push.** No se crearon confirmaciones; los cambios quedan en el árbol de trabajo.
6. **Datos de prueba.** La cuenta E2E y la base temporal se eliminaron; las capturas son evidencia de auditoría, no datos financieros reales.

---

## 13. Archivos modificados y creados

### Código y configuración

- `app/__init__.py`, `pyproject.toml` — versión 0.2.0.
- `app/core/login_throttle.py` — **nuevo**, bloqueo de intentos.
- `app/database/models/enums.py`, `reminder.py`, `user.py` — estados, vínculos y `updated_at`.
- `app/repositories/__init__.py`, `transaction_repository.py`, `reminder_repository.py` — **nuevo** repositorio de recordatorios y consultas de exportación.
- `app/schemas/user.py` — esquemas de recordatorios y contraseña actual.
- `app/services/__init__.py`, `auth_service.py`, `dto.py`, `transaction_service.py`, `reminder_service.py` — **nuevo** servicio de recordatorios; perfil y borrado.
- `app/services/export_service.py` — **nuevo**, Excel/PDF.
- `app/ui/components/charts.py`, `layout.py`, `theme.py` — gráfico de barras y estilos.
- `app/ui/pages/dashboard.py`, `login.py`, `profile.py`, `reminders.py`, `reports.py`, `savings_goals.py`, `transactions.py` — funcionalidad y textos.
- `app/utils/validation.py` — mensajes de validación.
- `migrations/versions/0002_reminder_payment_links.py` — **nueva** migración aditiva.

### Pruebas

- `tests/test_account_deletion.py` — **nuevo**.
- `tests/test_charts.py` — **nuevo**.
- `tests/test_export.py` — **nuevo**.
- `tests/test_login_throttle.py` — **nuevo**.
- `tests/test_reminders.py` — **nuevo**.
- `tests/test_auth_service.py`, `tests/test_ui_routes.py` — actualizados.

### Documentación

- `docs/auditoria/informe_auditoria.md` — **nuevo**.
- `docs/auditoria/matriz_trazabilidad.md` — **nuevo**.
- `docs/estado.md`, `docs/modelo-datos.md`, `docs/pruebas.md`, `docs/decisiones.md`, `docs/arquitectura.md`, `README.md` — actualizados.
- `docs/_docx_raw.txt` — texto extraído del documento académico.
- `docs/capturas/audit-*.png` — evidencia visual del E2E.

---

## 14. Pasos manuales pendientes

1. **Instalar MySQL 8.x** y crear la base `kaizen` con `utf8mb4_unicode_ci`.
2. Copiar `.env.example` a `.env` y configurar una URL `mysql+pymysql://...` real.
3. Ejecutar `alembic upgrade head` contra MySQL y comprobar `alembic current` / `alembic check`.
4. Ejecutar la suite (`pytest -q`) y una prueba de humo con `KAIZEN_ENVIRONMENT=development` sobre MySQL.
5. Probar el flujo completo en **Firefox** y **Edge** para cerrar RNF06.
6. Configurar HTTPS, `KAIZEN_SESSION_HTTPS_ONLY=true` y monitoreo para poder evaluar RNF03.
7. Añadir aviso de privacidad y consentimiento si se requiere cumplimiento formal (RNF05).
8. Sanear o eliminar `php/` antes de publicar.
9. Si se aprueba el siguiente incremento, implementar la UI de metas de ahorro sobre el modelo existente.

---

## 15. Conclusiones y recomendaciones priorizadas

### Conclusión

Kaizen 0.2.0 cumple todos los requerimientos funcionales del documento académico y corrige las brechas críticas de seguridad, de modelo y de privacidad detectadas. La deuda restante es acotada y está identificada: compatibilidad multi-navegador, disponibilidad y la interfaz de metas de ahorro, que el propio documento difiere.

### Prioridad alta

1. Probar Firefox y Edge.
2. Sanear/eliminar el prototipo `php/`.
3. Configurar HTTPS y política de sesión segura en producción.

### Prioridad media

4. Añadir recuperación de contraseña y verificación de correo.
5. Migrar el bloqueo de login a almacenamiento compartido.
6. Incorporar una prueba de integración MySQL marcada.
7. Sustituir el canal de contacto legal por el correo institucional definitivo antes de producción.

### Prioridad baja

9. Implementar la UI de metas de ahorro cuando se autorice.
10. Añadir color/icono a categorías si se desea personalización visual.
11. Automatizar pruebas de accesibilidad y carga.

---

## 16. Comandos reproducibles

```powershell
cd E:\Kaizen

# Suite completa
.\.venv\Scripts\python.exe -m pytest -q

# Migraciones en base temporal de pruebas
$env:KAIZEN_ENVIRONMENT='testing'
$env:KAIZEN_DATABASE_URL='sqlite+pysqlite:///E:/Kaizen/.tmp-check.db'
.\.venv\Scripts\python.exe -m alembic upgrade head
.\.venv\Scripts\python.exe -m alembic check

# Aplicación en modo demo local
$env:KAIZEN_SHOW_BROWSER='false'
$env:KAIZEN_PORT='8099'
.\.venv\Scripts\python.exe -m app.main

# MySQL real (cuando esté disponible)
$env:KAIZEN_ENVIRONMENT='development'
$env:KAIZEN_DATABASE_URL='mysql+pymysql://kaizen_app:TU_CLAVE@127.0.0.1:3306/kaizen?charset=utf8mb4'
.\.venv\Scripts\python.exe -m alembic upgrade head
.\.venv\Scripts\python.exe -m pytest -q
```
