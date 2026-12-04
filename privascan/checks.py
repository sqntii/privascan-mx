"""Compliance checks for PrivaScan MX.

Each check receives the final URL, the response headers and the parsed HTML,
and returns a Finding. Checks are pure functions so they can be tested offline.
"""
from dataclasses import dataclass, field
from urllib.parse import urljoin, urlparse

from bs4 import BeautifulSoup

PASS, WARN, FAIL = "PASS", "WARN", "FAIL"

PRIVACY_KEYWORDS = (
    "aviso de privacidad",
    "aviso-de-privacidad",
    "politica de privacidad",
    "política de privacidad",
    "privacy policy",
    "privacy notice",
)

SECURITY_HEADERS = {
    "strict-transport-security": "ISO 27002 8.24 (uso de criptografía)",
    "content-security-policy": "ISO 27002 8.28 (codificación segura)",
    "x-content-type-options": "ISO 27002 8.28 (codificación segura)",
    "x-frame-options": "ISO 27002 8.28 (codificación segura)",
}

PERSONAL_DATA_FIELDS = ("email", "tel", "password")
PERSONAL_DATA_NAMES = ("nombre", "name", "correo", "email", "telefono", "phone", "rfc", "curp")


@dataclass
class Finding:
    check: str
    status: str
    message: str
    reference: str = ""
    details: list = field(default_factory=list)


def check_https(url: str) -> Finding:
    if urlparse(url).scheme == "https":
        return Finding("https", PASS, "El sitio se sirve por HTTPS.", "ISO 27002 8.24")
    return Finding("https", FAIL, "El sitio no usa HTTPS; los datos viajan sin cifrar.", "ISO 27002 8.24")


def check_privacy_notice(url: str, soup: BeautifulSoup) -> Finding:
    ref = "LFPDPPP: obligación de poner a disposición el aviso de privacidad"
    for a in soup.find_all("a"):
        text = (a.get_text(" ", strip=True) + " " + (a.get("href") or "")).lower()
        if any(k in text for k in PRIVACY_KEYWORDS):
            link = urljoin(url, a.get("href") or "")
            return Finding("privacy_notice", PASS, "Se encontró un enlace al aviso de privacidad.", ref, [link])
    return Finding("privacy_notice", FAIL, "No se encontró un enlace visible al aviso de privacidad.", ref)


def check_security_headers(headers: dict) -> Finding:
    lower = {k.lower() for k in headers}
    missing = [f"{h} → {ref}" for h, ref in SECURITY_HEADERS.items() if h not in lower]
    if not missing:
        return Finding("security_headers", PASS, "Todos los encabezados de seguridad revisados están presentes.")
    return Finding("security_headers", WARN, f"Faltan {len(missing)} encabezados de seguridad.", "ISO 27002", missing)


def _collects_personal_data(form) -> bool:
    for inp in form.find_all(["input", "textarea"]):
        if (inp.get("type") or "").lower() in PERSONAL_DATA_FIELDS:
            return True
        if any(n in (inp.get("name") or "").lower() for n in PERSONAL_DATA_NAMES):
            return True
    return False


def check_forms(url: str, soup: BeautifulSoup) -> Finding:
    ref = "LFPDPPP: medidas de seguridad técnicas / ISO 27002 8.24"
    insecure = []
    for form in soup.find_all("form"):
        if not _collects_personal_data(form):
            continue
        action = urljoin(url, form.get("action") or url)
        if urlparse(action).scheme != "https":
            insecure.append(action)
    if insecure:
        return Finding("forms", FAIL, "Hay formularios que envían datos personales sin HTTPS.", ref, insecure)
    return Finding("forms", PASS, "Los formularios con datos personales usan HTTPS (o no se encontraron).", ref)


def run_all(url: str, headers: dict, html: str) -> list[Finding]:
    soup = BeautifulSoup(html, "html.parser")
    return [
        check_https(url),
        check_privacy_notice(url, soup),
        check_security_headers(headers),
        check_forms(url, soup),
    ]
