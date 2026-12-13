"""Términos de uso y política de tratamiento de datos personales."""

from __future__ import annotations

from nicegui import ui

from app.core.auth import get_session_user_id
from app.legal import (
    PRIVACY_AUTHORITY_URL,
    PRIVACY_CONTACT_URL,
    PRIVACY_DECREE_URL,
    PRIVACY_LAW_URL,
    PRIVACY_POLICY_EFFECTIVE_DATE,
    PRIVACY_POLICY_PATH,
    PRIVACY_POLICY_TITLE,
    PRIVACY_POLICY_VERSION,
)
from app.ui.theme import apply_theme
from app.utils.formatting import format_date

POLICY_MARKDOWN = f"""
## Parte I. Términos y condiciones de uso

### 1. Objeto de Kaizen
Kaizen es una aplicación académica para registrar ingresos, gastos, categorías,
metas de ahorro y recordatorios de pago. Su propósito es ayudar a organizar y
visualizar información financiera personal; no es una entidad financiera, no
procesa pagos y no ofrece asesoría financiera, tributaria ni legal.

### 2. Cuenta y seguridad
Para usar Kaizen debes crear una cuenta con información veraz y mantener la
confidencialidad de tu contraseña. Eres responsable de la actividad realizada
desde tu cuenta. Si detectas un acceso no autorizado, cambia tu contraseña y
contacta al equipo responsable.

### 3. Uso permitido
Puedes usar Kaizen para fines personales y lícitos. No está permitido intentar
acceder a cuentas ajenas, alterar el funcionamiento del sistema, extraer datos
de otros usuarios ni usar la aplicación para actividades fraudulentas.

### 4. Naturaleza informativa
Los cálculos, reportes y recordatorios se generan a partir de la información
que tú registras. Kaizen no verifica la exactitud de esos datos ni garantiza
resultados financieros. Las decisiones que tomes son de tu responsabilidad.

### 5. Disponibilidad y cambios
Kaizen es un proyecto académico y puede suspenderse, actualizarse o dejar de
estar disponible. El equipo puede corregir errores y modificar funciones para
mejorar la aplicación.

### 6. Propiedad intelectual
El nombre, el diseño y el código de Kaizen pertenecen a sus autores y se usan
con fines académicos. La información que registras sigue siendo tuya.

### 7. Ley aplicable
Estos términos se rigen por las leyes de la República de Colombia.

## Parte II. Política de tratamiento de datos personales

### 1. Responsable del tratamiento
El responsable es el equipo del proyecto Kaizen, proyecto académico de
Seminario de Grado de la Universidad ECCI. El canal de atención para asuntos de
privacidad es el [repositorio oficial del proyecto]({PRIVACY_CONTACT_URL});
indica en el asunto que se trata de una solicitud de protección de datos.

### 2. Datos personales que tratamos
- **Identificación:** nombre completo y correo electrónico.
- **Autenticación:** contraseña almacenada únicamente como hash criptográfico;
  nunca guardamos tu contraseña en texto claro.
- **Información financiera:** movimientos, montos, fechas, descripciones,
  categorías, metas de ahorro y recordatorios que decides registrar.
- **Uso y seguridad:** fecha de creación de la cuenta, fecha y versión de
  aceptación de esta política, estado de la cuenta y registros técnicos
  necesarios para operar y proteger el servicio.

No solicitamos datos sensibles, números de tarjeta, credenciales bancarias ni
acceso a tus cuentas financieras.

### 3. Finalidades del tratamiento
Tus datos se usan para:

1. Crear y administrar tu cuenta.
2. Autenticarte y proteger el acceso a tu información.
3. Registrar, calcular y mostrarte tus finanzas, reportes y recordatorios.
4. Atender solicitudes de soporte y ejercer tus derechos.
5. Cumplir obligaciones legales y prevenir usos fraudulentos.

Tu **nombre y correo** se usan para identificarte, iniciar sesión y comunicarnos
contigo sobre el servicio. Tus **datos financieros** se usan para mostrarte la
información que tú registras. No usamos tus datos para publicidad, no los
vendemos y no tomamos decisiones automatizadas con efectos legales.

### 4. Autorización y evidencia del consentimiento
Al marcar la casilla de aceptación antes de crear la cuenta otorgas una
autorización previa, expresa e informada. Kaizen registra la fecha y hora de la
aceptación y la versión de la política aceptada.

Puedes revocar la autorización o solicitar la eliminación de tu cuenta desde la
sección **Perfil**. Si la revocas, no podremos seguir prestando el servicio que
depende de esos datos y la cuenta podrá ser eliminada.

### 5. Tus derechos como titular
De acuerdo con la Ley 1581 de 2012, puedes:

- Conocer, actualizar y rectificar tus datos personales.
- Solicitar prueba de la autorización otorgada.
- Ser informado sobre el uso que se da a tus datos.
- Presentar quejas ante la Superintendencia de Industria y Comercio (SIC).
- Revocar la autorización y solicitar la supresión de tus datos, cuando sea
  procedente.
- Acceder gratuitamente a tus datos personales.

Para ejercer estos derechos, utiliza el canal de atención indicado. Las
consultas se atienden en un máximo de 10 días hábiles, prorrogables por 5 días
hábiles. Los reclamos se atienden en un máximo de 15 días hábiles, prorrogables
por 8 días hábiles.

### 6. Seguridad de la información
Kaizen aplica medidas razonables de seguridad: contraseñas con hash Argon2id,
control de sesión, separación de la información por usuario y acceso restringido
a la base de datos. Ningún sistema es completamente infalible; si identificas
una vulnerabilidad, repórtala por el canal de atención.

### 7. Conservación y eliminación
Conservamos tus datos mientras tu cuenta esté activa y sean necesarios para las
finalidades descritas. Cuando eliminas tu cuenta, se borran tus datos personales
y financieros asociados. Las copias de seguridad técnicas, si existen, se
conservan solo durante el tiempo necesario para su conservación o recuperación
y luego se eliminan de forma segura.

### 8. Transferencias y encargados
Kaizen no vende, alquila ni cede tus datos a terceros. La base de datos se
aloja en el entorno local del proyecto. Si en el futuro se utiliza un proveedor
de infraestructura, se actualizará esta política y se aplicarán las garantías
exigidas por la ley colombiana.

### 9. Menores de edad y cookies
Kaizen está dirigido a personas mayores de 18 años. Si un menor de edad va a
usar la aplicación, debe contar con la autorización de su representante legal.
Usamos únicamente la cookie de sesión necesaria para mantener tu inicio de
sesión; no usamos cookies publicitarias ni rastreadores de terceros.

### 10. Cambios a esta política
Podemos actualizar esta política para reflejar cambios legales o técnicos. La
versión y la fecha de vigencia aparecen al inicio del documento. Si el cambio es
material, se solicitará una nueva aceptación y se registrará la nueva versión.

### 11. Marco legal y autoridad de control
Esta política se rige, entre otras normas, por la
[Ley 1581 de 2012]({PRIVACY_LAW_URL}), el
[Decreto 1377 de 2013]({PRIVACY_DECREE_URL}) y las instrucciones de la
[Superintendencia de Industria y Comercio]({PRIVACY_AUTHORITY_URL}). Cuando
resulte aplicable, también se considerará la Ley 1266 de 2008 sobre manejo de
información financiera.

Este documento hace parte de un proyecto académico y no sustituye una asesoría
legal profesional.
"""


@ui.page(PRIVACY_POLICY_PATH, title=f"{PRIVACY_POLICY_TITLE} · Kaizen")
def privacy_page() -> None:
    apply_theme()
    logged_in = get_session_user_id() is not None
    back_path = "/dashboard" if logged_in else "/register"
    back_label = "Volver al panel" if logged_in else "Volver al registro"

    with ui.element("div").classes("kz-legal-shell"):
        with ui.element("header").classes("kz-legal-header"):
            with ui.row().classes("items-center gap-3 no-wrap"):
                with ui.element("div").classes("kz-logo"):
                    ui.label("K")
                with ui.element("div"):
                    ui.label("Kaizen").classes("kz-brand-name")
                    ui.label("Finanzas personales").classes("kz-brand-tag")
            ui.link(back_label, back_path).classes("kz-auth-link")

        with ui.element("main").classes("kz-legal-main"):
            with ui.element("article").classes("kz-legal-doc"):
                ui.label("Marco legal colombiano").classes("kz-eyebrow")
                ui.label(PRIVACY_POLICY_TITLE).classes("kz-legal-title")
                ui.label(
                    f"Versión {PRIVACY_POLICY_VERSION} · Vigente desde el "
                    f"{format_date(PRIVACY_POLICY_EFFECTIVE_DATE)}"
                ).classes("kz-legal-meta")

                with ui.element("div").classes("kz-legal-callout"):
                    ui.label("Aceptación obligatoria").classes(
                        "kz-legal-callout-title"
                    )
                    ui.label(
                        "Para crear una cuenta debes aceptar estos términos y "
                        "autorizar el tratamiento de tu nombre, correo electrónico "
                        "y datos financieros. Sin esa aceptación no se crea la cuenta."
                    ).classes("kz-legal-callout-text")

                ui.markdown(POLICY_MARKDOWN).classes("kz-legal-markdown")

                with ui.element("div").classes("kz-legal-actions"):
                    ui.button(
                        back_label,
                        on_click=lambda: ui.navigate.to(back_path),
                    ).props("unelevated no-caps").classes("kz-legal-back")

        with ui.element("footer").classes("kz-legal-footer"):
            ui.label(
                "Kaizen · Proyecto académico de Seminario de Grado · Universidad ECCI"
            )


__all__ = ["privacy_page"]
