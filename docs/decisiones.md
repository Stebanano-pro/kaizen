# Decisiones técnicas

Registro de las decisiones que más afectan la estructura de Kaizen, con su contexto y consecuencias. El objetivo es que otra persona pueda entender por qué el código es como es.

---

## ADR-01 · NiceGUI como única capa de interfaz

**Estado:** aceptada.

**Contexto:** el documento académico exige que la interfaz se construya y administre desde Python, sin un frontend separado en React, Vue o Angular.

**Decisión:** usar NiceGUI 4.1.0. Las páginas, layouts, formularios, diálogos y gráficos se declaran en Python. NiceGUI genera el HTML, el estado reactivo y la comunicación WebSocket.

**Consecuencias:**

- Un solo lenguaje y un solo repositorio.
- Menos infraestructura que una SPA + API.
- La lógica de presentación queda acoplada al ciclo de vida de NiceGUI.
- No hay API REST pública; una integración externa requeriría añadir endpoints.

---

## ADR-02 · MySQL como persistencia definitiva

**Estado:** aceptada.

**Contexto:** el requisito académico exige MySQL y prohíbe sustituirlo por SQLite o PostgreSQL en ejecución.

**Decisión:** `KAIZEN_DATABASE_URL` debe empezar por `mysql+pymysql://` o `mysql://` en desarrollo y producción. SQLite solo se admite cuando `KAIZEN_ENVIRONMENT=testing`.

**Consecuencias:**

- La validación falla al arrancar si la URL no es MySQL fuera de testing.
- Las pruebas pueden usar SQLite temporal sin comprometer la aplicación.
- La verificación real contra MySQL depende de tener el servidor instalado.

---

## ADR-03 · SQLAlchemy 2.x con repositorios y servicios

**Estado:** aceptada.

**Contexto:** se necesita una base mantenible, no un conjunto de consultas dispersas en las páginas.

**Decisión:** separar modelos ORM, repositorios (acceso a datos) y servicios (reglas de negocio). Las páginas consumen servicios y reciben DTO inmutables.

**Consecuencias:**

- El aislamiento por usuario se concentra en los repositorios.
- Los tests de servicios no necesitan levantar la interfaz.
- Hay más archivos, pero cada uno tiene una responsabilidad clara.

---

## ADR-04 · Argon2id para contraseñas

**Estado:** aceptada.

**Contexto:** se requiere almacenamiento seguro y verificación resistente a fuerza bruta.

**Decisión:** `argon2-cffi` con `time_cost=3`, `memory_cost=64 MiB`, `parallelism=4`, `hash_len=32`, `salt_len=16`.

**Consecuencias:**

- Cada hash incluye sal aleatoria.
- El login es deliberadamente costoso.
- `needs_rehash` permite actualizar parámetros en el futuro.
- Se usa un hash de relleno cuando el correo no existe para reducir diferencias de tiempo.

---

## ADR-05 · Sesión basada en id de usuario firmado

**Estado:** aceptada.

**Contexto:** se necesita una sesión simple, sin construir un sistema completo de identidad.

**Decisión:** guardar solo `kaizen_user_id` en `app.storage.user`. NiceGUI firma y cifra ese almacenamiento con `KAIZEN_SECRET_KEY`. Cada página privada resuelve el usuario contra la base de datos y comprueba `is_active`.

**Consecuencias:**

- No se guardan contraseñas, tokens ni datos financieros en la cookie.
- Desactivar un usuario invalida su acceso en la siguiente carga.
- La sesión depende de la clave secreta; cambiarla invalida sesiones existentes.
- No hay revocación global ni lista de sesiones activas.

---

## ADR-06 · El tipo de movimiento se deriva de la categoría

**Estado:** aceptada.

**Contexto:** guardar `kind` en `transactions` permitiría contradicciones con `categories.kind`.

**Decisión:** no duplicar el tipo en `transactions`. El `JOIN` con `categories` aporta `kind`. Al crear o editar, el servicio valida el tipo esperado si el formulario lo envía.

**Consecuencias:**

- Una sola fuente de verdad.
- Los filtros y agregados hacen `JOIN` con categorías.
- Cambiar el tipo de una categoría con movimientos está bloqueado para no reinterpretar el historial.

---

## ADR-07 · Dinero con `Decimal` y `NUMERIC(14,2)`

**Estado:** aceptada.

**Contexto:** los montos financieros no deben usar punto flotante.

**Decisión:** `Decimal` en Python y `NUMERIC(14,2)` en la base de datos. La entrada se cuantiza a dos decimales y se exige positiva.

**Consecuencias:**

- Se evitan errores de redondeo binario.
- Los totales se cuantizan a dos decimales.
- El formato de presentación es explícito y no depende del locale del sistema.

---

## ADR-08 · Fechas UTC ingenuas y fecha civil para movimientos

**Estado:** aceptada.

**Contexto:** MySQL `DATETIME` no conserva zona horaria y el dashboard agrupa por fecha civil.

**Decisión:** `created_at`/`updated_at` se guardan en UTC sin `tzinfo`. `occurred_on` es un `DATE` civil. Los periodos se calculan con la fecha del servidor.

**Consecuencias:**

- Compatibilidad directa con MySQL.
- No hay ambigüedad en la fecha del movimiento.
- Un despliegue multizona requeriría parametrizar la zona por usuario.

---

## ADR-09 · SQLite solo para pruebas y smoke tests

**Estado:** aceptada.

**Contexto:** el equipo de desarrollo no tenía MySQL instalado al construir esta entrega.

**Decisión:** permitir SQLite únicamente con `KAIZEN_ENVIRONMENT=testing`. Los tests usan un archivo temporal; el smoke test usó una base temporal eliminada al terminar.

**Consecuencias:**

- La suite se ejecuta sin infraestructura externa.
- La aplicación real sigue exigiendo MySQL.
- Algunas diferencias de MySQL (collation, tipos, DDL) no quedan cubiertas hasta probar contra el servidor real.

---

## ADR-10 · Categorías iniciales sin datos ficticios

**Estado:** aceptada.

**Contexto:** el documento prohíbe presentar datos financieros falsos como reales.

**Decisión:** al registrar una cuenta se crean 10 categorías editables, pero ningún movimiento, monto ni saldo.

**Consecuencias:**

- El usuario puede registrar su primer movimiento sin configurar todo.
- El dashboard muestra un estado vacío honesto.
- No se simula historial para capturas o demostraciones.

---

## ADR-11 · Placeholder honesto solo para metas de ahorro

**Estado:** aceptada.

**Contexto:** la sección “Trabajo futuro” del documento difiere únicamente la interfaz de metas de ahorro. Recordatorios y reportes forman parte de los RF y debían implementarse.

**Decisión:** implementar recordatorios (RF10) y reportes con exportación real (RF08). Mantener la página de metas de ahorro como declaración explícita de trabajo futuro, sin CRUD ni datos simulados.

**Consecuencias:**

- El alcance queda claro para el usuario y el evaluador.
- No hay deuda oculta de funcionalidad simulada.
- El siguiente incremento puede implementar el CRUD de metas sobre el modelo ya migrado.

---

## ADR-12 · CSS propio sobre la paleta de NiceGUI

**Estado:** aceptada.

**Contexto:** se busca una identidad visual sobria y académica, sin depender de plantillas externas.

**Decisión:** definir variables CSS, tipografía y breakpoints en `app/ui/theme.py`, y usar clases propias (`kz-*`) sobre componentes NiceGUI/Quasar.

**Consecuencias:**

- Control total de la apariencia y del responsive.
- No se añaden frameworks CSS adicionales.
- Los cambios visuales requieren mantener el CSS junto con las páginas.

---

## ADR-13 · Logging con redacción de datos sensibles

**Estado:** aceptada.

**Contexto:** un log no debe convertirse en una fuga de credenciales.

**Decisión:** configurar consola y archivo rotativo, y aplicar un filtro que reemplaza mensajes con fragmentos como `password=`, `password_hash`, `contraseña=`, `secret_key` o `kaizen_secret_key`.

**Consecuencias:**

- Menos riesgo de filtrar secretos por error.
- El filtro es defensivo, no un análisis semántico completo.
- La URL de base de datos se registra siempre con la contraseña oculta.

---

## ADR-14 · Sin commits ni despliegue en esta auditoría

**Estado:** aceptada.

**Contexto:** el directorio ya es un repositorio Git con historial previo, pero no hubo autorización para confirmar ni publicar los cambios de la auditoría.

**Decisión:** no ejecutar commits, push ni despliegue. Tampoco se hicieron cambios destructivos en la base de datos.

**Consecuencias:**

- El trabajo queda en el árbol de trabajo para revisión.
- La publicación requiere una revisión previa del prototipo legado y de `.env`.

---

## ADR-15 · Recordatorio pagado genera una transacción real

**Estado:** aceptada.

**Contexto:** RF10 exige convertir un recordatorio completado en un gasto del historial, no solo cambiar su estado.

**Decisión:** `ReminderService.mark_paid` valida monto y categoría de gasto, crea la transacción mediante `TransactionService`, guarda `reminders.transaction_id` y cambia el estado a `completed`. El vínculo es único y `ON DELETE SET NULL`.

**Consecuencias:**

- El gasto aparece de inmediato en dashboard, historial y reportes.
- No se puede pagar dos veces el mismo recordatorio.
- Borrar el recordatorio no borra el gasto ya causado.
- El borrado de cuenta debe ordenar las operaciones para respetar `transactions.category_id RESTRICT`.

---

## ADR-16 · Exportación construida en memoria

**Estado:** aceptada.

**Contexto:** RF08 exige descargar Excel y PDF sin introducir almacenamiento de archivos ni trabajos en segundo plano.

**Decisión:** generar los archivos con OpenPyXL y ReportLab en memoria y servirlos como descarga desde NiceGUI. No se guardan reportes en disco ni en la base de datos.

**Consecuencias:**

- No hay archivos huérfanos ni limpieza programada.
- El costo de generación es proporcional a los movimientos filtrados.
- Reportes muy grandes podrían requerir streaming o un job asíncrono en el futuro.

---

## ADR-17 · Bloqueo de login en memoria

**Estado:** aceptada con limitación.

**Contexto:** se requiere frenar fuerza bruta sin añadir infraestructura (Redis) en una entrega académica.

**Decisión:** `LoginThrottle` mantiene en memoria los fallos por correo: máximo 5 en 15 minutos, con bloqueo temporal. Un login correcto reinicia el contador.

**Consecuencias:**

- Protege un proceso único.
- No se comparte entre varios workers o instancias.
- Un despliegue real debe migrarlo a un almacén compartido.

---

## ADR-18 · Borrado de cuenta con contraseña y orden explícito

**Estado:** aceptada.

**Contexto:** RF09 exige eliminar la cuenta y sus datos, pero `transactions.category_id` usa `ON DELETE RESTRICT`.

**Decisión:** solicitar contraseña actual, desvincular recordatorios, borrar recordatorios, transacciones, categorías y finalmente el usuario, dentro de una sola transacción.

**Consecuencias:**

- La operación es atómica y no deja datos huérfanos.
- El usuario recibe confirmación explícita y la sesión se limpia.
- La prueba E2E confirmó cero filas en todas las tablas dependientes.
