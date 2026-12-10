# Estado de la entrega

**Versión:** 0.1.0
**Fecha de cierre:** 9 de diciembre de 2026
**Alcance:** primera base funcional de Kaizen (incrementos 1 y 2 del documento, más dashboard y perfil).

---

## 1. Resumen ejecutivo

Kaizen ya es una aplicación ejecutable con autenticación, dashboard, categorías y transacciones sobre una arquitectura modular en Python. La migración inicial de MySQL está escrita con Alembic. La suite automatizada tiene **67 pruebas aprobadas**. El flujo completo de interfaz se verificó en navegador con una base SQLite temporal en modo `testing`.

La verificación contra un servidor MySQL real **no se pudo completar en este equipo** porque MySQL no está instalado ni existe un servicio activo. Esta limitación se declara explícitamente y no se presenta como si estuviera resuelta.

---

## 2. Matriz implementado / pendiente

| Módulo | Modelo | Migración | Servicio | Interfaz | Pruebas | Estado |
|---|---|---|---|---|---|---|
| Configuración y logging | — | — | — | — | ✅ | ✅ Implementado |
| Seguridad de contraseñas | — | — | — | — | ✅ | ✅ Implementado |
| Registro / login / logout | `users` | ✅ | ✅ | ✅ | ✅ | ✅ Implementado |
| Protección de rutas | — | — | ✅ | ✅ | ✅ | ✅ Implementado |
| Dashboard | — | — | ✅ | ✅ | ✅ | ✅ Implementado |
| Categorías | `categories` | ✅ | ✅ | ✅ | ✅ | ✅ Implementado |
| Transacciones | `transactions` | ✅ | ✅ | ✅ | ✅ | ✅ Implementado |
| Perfil y contraseña | `users` | ✅ | ✅ | ✅ | ✅ | ✅ Implementado |
| Metas de ahorro | `savings_goals` | ✅ | ❌ | Placeholder | ❌ | 🟡 Modelo listo |
| Recordatorios | `reminders` | ✅ | ❌ | Placeholder | ❌ | 🟡 Modelo listo |
| Reportes Excel/PDF | — | — | ❌ | Placeholder | ❌ | 🟡 Dependencias listas |
| MySQL real | — | ✅ | ✅ | ✅ | ⛔ | ⛔ No verificable aquí |

Leyenda: ✅ implementado y probado · 🟡 preparado pero no funcional · ⛔ bloqueado por el entorno.

---

## 3. Funcionalidad verificada en navegador

Prueba de humo ejecutada con:

- `KAIZEN_ENVIRONMENT=testing`
- `KAIZEN_DATABASE_URL=sqlite+pysqlite:///E:/Kaizen/.smoke.db`
- `KAIZEN_PORT=8099`
- `KAIZEN_SHOW_BROWSER=false`

Flujo comprobado:

1. Abrir `/login` y ver el diseño de escritorio.
2. Navegar a `/register` y crear la cuenta `ana.smoke@example.com`.
3. Iniciar sesión y llegar a `/dashboard`.
4. Confirmar las 10 categorías iniciales en `/categories`.
5. Crear un gasto de `45.000` en Alimentación.
6. Crear un ingreso de `1.500.000` en Salario.
7. Verificar el dashboard: ingresos `$ 1.500.000`, gastos `$ 45.000`, balance `$ 1.455.000`, 2 movimientos.
8. Verificar la dona Plotly de gastos por categoría.
9. Cambiar el periodo a **Mes anterior** y confirmar totales en cero y estado vacío.
10. Abrir `/profile`, actualizar el nombre y cambiar la contraseña.
11. Confirmar el cierre de sesión y el login con la nueva contraseña.
12. Abrir `/dashboard` sin sesión y confirmar la redirección a `/login`.
13. Reducir el viewport a 390 × 844 y comprobar el layout móvil y el drawer.

Capturas en [`docs/capturas/`](capturas/).

---

## 4. Evidencias de pruebas

```text
$ .\.venv\Scripts\python.exe -m pytest -q
...................................................................      [100%]
67 passed in 4.65s
```

```text
$ .\.venv\Scripts\python.exe -m alembic check
No new upgrade operations detected.
```

La comprobación de Alembic se ejecutó contra una base SQLite temporal en modo testing. No sustituye la validación contra MySQL.

---

## 5. Qué no está implementado

- CRUD de metas de ahorro y aportes.
- CRUD de recordatorios, estados y avisos.
- Exportación real a `.xlsx` y `.pdf`.
- Reportes históricos y comparación entre periodos.
- Recuperación de contraseña y verificación de correo.
- Limitación de intentos de login.
- Segundo factor de autenticación.
- Datos de demostración precargados.
- API pública para integraciones.
- Despliegue en producción con HTTPS.

Ninguno de estos puntos se simula en la interfaz. Las páginas correspondientes explican el estado real.

---

## 6. Limitaciones del entorno

1. **MySQL no instalado.** `Test-NetConnection 127.0.0.1 -Port 3306` devolvió `False`; no hay servicio MySQL ni Docker disponible.
2. **Sin Git.** El directorio no es un repositorio; no se hicieron commits ni push.
3. **Prototipo legado.** `php/conexion.php` contiene credenciales hardcodeadas y debe sanearse antes de publicar.
4. **Pruebas en SQLite.** Cubren servicios, restricciones y rutas, pero no el DDL exacto de MySQL ni su collation.
5. **Sesión local.** No hay revocación global ni lista de dispositivos.

---

## 7. Siguientes pasos recomendados

1. Instalar MySQL 8.x, crear la base y el usuario, y ejecutar `alembic upgrade head` contra el servidor real.
2. Ejecutar la suite y una prueba de humo contra MySQL, sin `KAIZEN_ENVIRONMENT=testing`.
3. Añadir una prueba de integración MySQL marcada con `@pytest.mark.mysql`.
4. Implementar el CRUD de metas de ahorro sobre el modelo ya migrado.
5. Implementar recordatorios y avisos de vencimiento.
6. Implementar exportación Excel/PDF con OpenPyXL y ReportLab.
7. Añadir recuperación de contraseña y limitación de intentos.
8. Sanear o eliminar el prototipo `php/` antes de publicar el repositorio.
9. Configurar HTTPS y `KAIZEN_SESSION_HTTPS_ONLY=true` en producción.
10. Inicializar Git y crear el primer commit solo con autorización expresa.
