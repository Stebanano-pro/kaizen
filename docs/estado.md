# Estado de la entrega

**Versión:** 0.2.0
**Fecha de cierre:** 13 de diciembre de 2026
**Alcance:** requerimientos funcionales RF01–RF10 del documento académico, salvo la interfaz de metas de ahorro, que el documento define como trabajo futuro.
**Auditoría:** [`informe_auditoria.md`](auditoria/informe_auditoria.md) · [`matriz_trazabilidad.md`](auditoria/matriz_trazabilidad.md)

---

## 1. Resumen ejecutivo

Kaizen es una aplicación ejecutable con autenticación, dashboard, categorías, transacciones, perfil, recordatorios de pago, reportes con exportación real a Excel/PDF y aceptación obligatoria de la política de tratamiento de datos. La arquitectura modular en Python se mantiene y las migraciones `0002` y `0003` añaden los vínculos de recordatorios y la evidencia del consentimiento.

La suite automatizada tiene **91 pruebas aprobadas**. El flujo completo se verificó en navegador Chromium con una base SQLite temporal en modo `testing`, incluida la descarga de un `.xlsx` y un `.pdf` válidos y la eliminación de cuenta con cascada.

La aplicación se verificó contra **MariaDB 10.11 de XAMPP** en `127.0.0.1:3306`; la base `kaizen` quedó migrada a `0003_privacy_consent` y sin datos de demostración.

---

## 2. Matriz implementado / pendiente

| Módulo | Modelo | Migración | Servicio | Interfaz | Pruebas | Estado |
|---|---|---|---|---|---|---|
| Configuración y logging | — | — | — | — | ✅ | ✅ Implementado |
| Seguridad de contraseñas | — | — | — | — | ✅ | ✅ Implementado |
| Registro / login / logout | `users` | ✅ | ✅ | ✅ | ✅ | ✅ Implementado |
| Términos y consentimiento de datos | `users` | ✅ `0003` | ✅ | ✅ | ✅ | ✅ Implementado (Ley 1581 de 2012) |
| Bloqueo de intentos de login | — | — | ✅ | ✅ | ✅ | ✅ Implementado (en memoria) |
| Protección de rutas | — | — | ✅ | ✅ | ✅ | ✅ Implementado |
| Dashboard y gráficos | — | — | ✅ | ✅ | ✅ | ✅ Implementado |
| Categorías | `categories` | ✅ | ✅ | ✅ | ✅ | ✅ Implementado |
| Transacciones | `transactions` | ✅ | ✅ | ✅ | ✅ | ✅ Implementado |
| Perfil, contraseña y borrado | `users` | ✅ | ✅ | ✅ | ✅ | ✅ Implementado |
| Recordatorios y pago | `reminders` | ✅ `0002` | ✅ | ✅ | ✅ | ✅ Implementado |
| Reportes Excel/PDF | — | — | ✅ | ✅ | ✅ | ✅ Implementado |
| Metas de ahorro | `savings_goals` | ✅ | ❌ | ❌ | ❌ | ⚪ Trabajo futuro explícito |
| MySQL/MariaDB real | — | ✅ | ✅ | ✅ | ✅ | ✅ Verificado con XAMPP |

Leyenda: ✅ implementado y probado · ⚪ diferido por el documento · ⛔ bloqueado por el entorno.

---

## 3. Funcionalidad verificada en navegador

Prueba ejecutada con:

- `KAIZEN_ENVIRONMENT=testing`
- `KAIZEN_DATABASE_URL=sqlite+pysqlite:///E:/Kaizen/.audit-smoke.db`
- `KAIZEN_PORT=8099`
- `KAIZEN_SHOW_BROWSER=false`
- Navegador Chromium mediante `agent-browser`

Flujo comprobado:

1. Abrir `/register` y crear una cuenta desechable.
2. Iniciar sesión y llegar a `/dashboard` con estado vacío honesto.
3. Confirmar las 10 categorías iniciales en `/categories`.
4. Crear la categoría de gasto “Mascotas Auditoría”.
5. Registrar un gasto de `$ 85.000` y un ingreso de `$ 3.200.000`.
6. Verificar el dashboard: ingresos `$ 3.200.000`, gastos `$ 85.000`, balance `$ 3.115.000`, 2 movimientos.
7. Confirmar el gráfico de barras de ingresos vs. gastos y la dona por categoría.
8. Crear un recordatorio con monto y categoría; verlo como “Por vencer”.
9. Marcarlo como pagado y confirmar el gasto real de `$ 120.000` vinculado.
10. Abrir `/reports`, revisar filtros y gráficos.
11. Descargar Excel y PDF; validar ambos archivos.
12. Intentar cambiar el correo sin contraseña actual y confirmar el rechazo.
13. Intentar eliminar la cuenta con contraseña incorrecta y confirmar el rechazo.
14. Eliminar la cuenta con la contraseña correcta; confirmar redirección y cascada en base.
15. Intentar iniciar sesión con la cuenta eliminada; confirmar mensaje genérico.

Capturas en [`docs/capturas/`](capturas/) con prefijo `audit-`.

---

## 4. Evidencias de pruebas

```text
$ .\.venv\Scripts\python.exe -m pytest -q
91 passed in 9.10s
```

```text
$ .\.venv\Scripts\python.exe -m alembic check
No new upgrade operations detected.
```

```text
Migración aplicada: 0001_initial → 0002_reminder_links → 0003_privacy_consent
Revisión actual: 0003_privacy_consent (head)
DDL MySQL: aplicado sobre MariaDB 10.11 de XAMPP
```

La comprobación de Alembic se ejecutó contra MariaDB real y también contra SQLite temporal en modo testing.

Exportaciones verificadas:

| Archivo | Resultado |
|---|---|
| `kaizen_reporte_20261211_1925.xlsx` | OpenPyXL: hojas `Movimientos` y `Resumen por categoría`, 16 filas, 6 columnas. |
| `kaizen_reporte_20261211_1925.pdf` | 3.248 bytes, cabecera `%PDF-` y cierre `%%EOF`. |

Rendimiento local de exportación con 500 movimientos sintéticos: Excel `0,212 s`, PDF `0,483 s`.

---

## 5. Qué no está implementado

- Interfaz de metas de ahorro y aportes (trabajo futuro explícito del documento).
- Recuperación de contraseña y verificación de correo.
- Segundo factor de autenticación.
- Bloqueo de login compartido entre procesos.
- Datos de demostración precargados.
- API pública para integraciones.
- Despliegue en producción con HTTPS y monitoreo.

Metas de ahorro no se simula: la página informa su estado real. El resto de puntos no forma parte de los RF del documento.

---

## 6. Limitaciones del entorno

1. **MySQL no instalado.** `Test-NetConnection 127.0.0.1 -Port 3306` no establece conexión; no hay servicio MySQL ni Docker disponible.
2. **Compatibilidad parcial.** El E2E se ejecutó en Chromium; Firefox y Edge no se probaron.
3. **Disponibilidad no medible.** No hay despliegue ni histórico para evaluar el 99 % de RNF03.
4. **HTTPS no configurado en local.** El demo usa HTTP; producción exige `KAIZEN_SESSION_HTTPS_ONLY=true`.
5. **Prototipo legado.** `php/conexion.php` contiene credenciales hardcodeadas y debe sanearse antes de publicar.
6. **Pruebas en SQLite.** Cubren servicios, restricciones y rutas, pero no el DDL exacto de MySQL ni su collation.
7. **Sesión local.** No hay revocación global ni lista de dispositivos.

---

## 7. Siguientes pasos recomendados

1. Instalar MySQL 8.x, crear la base y el usuario, y ejecutar `alembic upgrade head` contra el servidor real.
2. Ejecutar la suite y una prueba de humo contra MySQL, sin `KAIZEN_ENVIRONMENT=testing`.
3. Añadir una prueba de integración MySQL marcada con `@pytest.mark.mysql`.
4. Probar el flujo completo en Firefox y Edge.
5. Configurar HTTPS, `KAIZEN_SESSION_HTTPS_ONLY=true` y monitoreo de disponibilidad.
6. Añadir recuperación de contraseña y verificación de correo.
7. Añadir aviso de privacidad y consentimiento si se requiere cumplimiento formal.
8. Sanear o eliminar el prototipo `php/` antes de publicar el repositorio.
9. Implementar la UI de metas de ahorro solo si se autoriza el siguiente incremento.
