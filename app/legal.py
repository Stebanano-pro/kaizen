"""Constantes legales y de consentimiento de Kaizen.

La versión de la política se guarda junto con la fecha de aceptación para
conservar evidencia del consentimiento. Si el texto cambia de forma material,
se debe incrementar ``PRIVACY_POLICY_VERSION`` y solicitar una nueva
aceptación.
"""

from __future__ import annotations

from datetime import date

PRIVACY_POLICY_PATH = "/tratamiento-de-datos"
PRIVACY_POLICY_TITLE = "Términos y tratamiento de datos personales"
PRIVACY_POLICY_VERSION = "1.0"
PRIVACY_POLICY_EFFECTIVE_DATE = date(2026, 12, 13)

# Fuentes oficiales del marco colombiano de protección de datos personales.
PRIVACY_LAW_URL = (
    "https://www.secretariasenado.gov.co/senado/basedoc/ley_1581_2012.html"
)
PRIVACY_DECREE_URL = (
    "https://www.funcionpublica.gov.co/eva/gestornormativo/norma.php?i=53646"
)
PRIVACY_AUTHORITY_URL = "https://www.sic.gov.co/tema/proteccion-de-datos-personales"
PRIVACY_CONTACT_URL = "https://github.com/Stebanano-pro/kaizen/issues"

__all__ = [
    "PRIVACY_AUTHORITY_URL",
    "PRIVACY_CONTACT_URL",
    "PRIVACY_DECREE_URL",
    "PRIVACY_LAW_URL",
    "PRIVACY_POLICY_EFFECTIVE_DATE",
    "PRIVACY_POLICY_PATH",
    "PRIVACY_POLICY_TITLE",
    "PRIVACY_POLICY_VERSION",
]
